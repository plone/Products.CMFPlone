from DateTime import DateTime
from DateTime.interfaces import DateTimeError
from plone.app.contentlisting.interfaces import IContentListing
from plone.base.batch import Batch
from plone.base.interfaces import INavigationRoot
from plone.base.interfaces import ISearchSchema
from plone.base.interfaces.siteroot import IPloneSiteRoot
from plone.base.navigationroot import get_navigation_root
from plone.base.utils import munge_search_term as _munge_search_term
from plone.base.utils import safe_int
from plone.registry.interfaces import IRegistry
from Products.CMFCore.utils import getToolByName
from Products.ZCatalog.Catalog import CatalogError
from Products.ZCTextIndex.ParseTree import ParseError
from zope.cachedescriptors.property import Lazy as lazy_property
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.component import queryUtility
from zope.deferredimport import deprecated
from zope.i18nmessageid import MessageFactory
from zope.publisher.browser import BrowserView
from zope.schema.interfaces import IVocabularyFactory
from ZTUtils import make_query

import json
import logging

_ = MessageFactory("plone")
logger = logging.getLogger(__name__)

EVER = DateTime("1970-01-03")

# Raised by the catalog and its indexes for query values they cannot use.
QUERY_ERRORS = (
    AttributeError,
    CatalogError,
    DateTimeError,
    ParseError,
    TypeError,
    ValueError,
)

deprecated(
    "Moved to plone.base.utils. Import from there instead "
    "(will be removed in Plone 7).",
    BAD_CHARS="plone.base.utils:BAD_CHARS",
    MULTISPACE="plone.base.utils:MULTISPACE",
    quote_chars="plone.base.utils:_search_quote_chars",
    quote="plone.base.utils:_search_quote",
    munge_search_term="plone.base.utils:munge_search_term",
)


class Search(BrowserView):
    valid_keys = ("sort_on", "sort_order", "sort_limit", "fq", "fl", "facet")

    def results(
        self, query=None, batch=True, b_size=10, b_start=0, use_content_listing=True
    ):
        """Get properly wrapped search results from the catalog.
        Everything in Plone that performs searches should go through this view.
        'query' should be a dictionary of catalog parameters.
        """
        if query is None:
            query = {}
        if batch:
            query["b_start"] = b_start = max(safe_int(b_start), 0)
            query["b_size"] = b_size
        query = self.filter_query(query)

        if query is None:
            results = []
        else:
            catalog = getToolByName(self.context, "portal_catalog")
            try:
                results = catalog(**query)
            except QUERY_ERRORS as error:
                # Usually a malformed request, but it could be a bug in an index:
                # one line in the log, without a traceback.
                logger.info(
                    "No search results, the catalog cannot use the query: %s: %s",
                    type(error).__name__,
                    error,
                )
                return []

        if use_content_listing:
            results = IContentListing(results)
        if batch:
            results = Batch(results, b_size, b_start)
        return results

    def _filter_query(self, query):
        request = self.request

        catalog = getToolByName(self.context, "portal_catalog")
        valid_indexes = tuple(catalog.indexes())
        valid_keys = self.valid_keys + valid_indexes

        # The client chooses the shape of the request parameters.
        # Ignore the ones the catalog cannot handle.
        form = {
            k: v
            for k, v in request.form.items()
            if self._valid_form_value(catalog, k, v)
        }

        text = query.get("SearchableText", None)
        if text is None:
            text = form.get("SearchableText", "")
        if not text:
            # Without text, must provide a meaningful non-empty search
            valid = set(valid_indexes).intersection(form.keys()) or set(
                valid_indexes
            ).intersection(query.keys())
            if not valid:
                return

        for k, v in form.items():
            if v and ((k in valid_keys) or k.startswith("facet.")):
                query[k] = v
        if text:
            query["SearchableText"] = _munge_search_term(text)

        # don't filter on created at all if we want all results
        created = query.get("created")
        if created:
            try:
                if created.get("query", EVER) <= EVER:
                    del query["created"]
            except (AttributeError, TypeError):
                # created not a mapping, or its query not a date
                del query["created"]

        # respect `types_not_searched` setting
        types = query.get("portal_type", [])
        if "query" in types:
            types = types["query"]
        query["portal_type"] = self.filter_types(types)
        # respect effective/expiration date
        query["show_inactive"] = False
        # respect navigation root if we're not at the site root.
        if "path" not in query and not IPloneSiteRoot.providedBy(self.context):
            query["path"] = get_navigation_root(self.context)

        if "sort_order" in query and not query["sort_order"]:
            del query["sort_order"]
        return query

    @staticmethod
    def _valid_form_value(catalog, key, value):
        """Is this request parameter usable in a catalog query?"""
        if key == "SearchableText":
            return isinstance(value, str)
        index = catalog.Indexes.get(key)
        if index is None or not hasattr(value, "keys"):
            return True
        # A record, for example ``created.query:record``.
        # The catalog raises an error for options the index does not know.
        options = set(getattr(index, "query_options", ())) | {"query"}
        return set(value.keys()) <= options

    @property
    def b_start(self):
        """The batch start from the request, 0 when it is not usable."""
        return max(safe_int(self.request.form.get("b_start", 0)), 0)

    def created_query(self, default=None):
        """The query of the ``created`` filter in the request."""
        created = self.request.form.get("created")
        try:
            return created.get("query", default)
        except AttributeError:
            return default

    @lazy_property
    def default_sort_on(self):
        registry = getUtility(IRegistry)
        search_settings = registry.forInterface(ISearchSchema, prefix="plone")
        return search_settings.sort_on

    def filter_query(self, query):
        query = self._filter_query(query)
        if query is None:
            query = {}
        # explicitly set a sort; if no `sort_on` is present, the catalog sorts
        # by relevance
        if "sort_on" not in query:
            self.default_sort_on
            if self.default_sort_on != "relevance":
                query["sort_on"] = self.default_sort_on
        elif query["sort_on"] == "relevance":
            del query["sort_on"]
        if query.get("sort_on", "") == "Date":
            query["sort_order"] = "reverse"
        elif "sort_order" in query:
            del query["sort_order"]
        if not query:
            return None
        return query

    def filter_types(self, types):
        plone_utils = getToolByName(self.context, "plone_utils")
        if not isinstance(types, list):
            types = [types]

        # We want to have the configured types to be exposed in the search sorted for humans (by translated Title).
        # Those are stored in the Plone registry. They are called here UserFriendlyTypes.
        #
        # Confusingly, on the other hand we have the ReallyUserFriendlyTypes vocabulary from
        # plone.app.vocabularies, which is already sorted accordingly and contain all possible types,
        # except "Temp Folder", "Plone Site" and deprecated types.

        # fetch the sorted ReallyUserFriendlyTypes vocabulary
        vocab_factory = queryUtility(
            IVocabularyFactory, "plone.app.vocabularies.ReallyUserFriendlyTypes"
        )
        vocab = vocab_factory(self.context)

        # get the configured values from the registry and pass the input types to be reduced to possible values
        user_friendly_types = plone_utils.getUserFriendlyTypes(types)

        # Filter the sorted ReallyUserFriendlyTypes down to the configured values from the registry,
        #  but keep the order.
        sorted_types = [
            term.value for term in vocab if term.value in user_friendly_types
        ]

        return sorted_types

    def types_list(self):
        # only show those types that have any content
        catalog = getToolByName(self.context, "portal_catalog")
        used_types = catalog._catalog.getIndex("portal_type").uniqueValues()
        return self.filter_types(list(used_types))

    def sort_options(self):
        """Sorting options for search results view."""
        if "sort_on" not in self.request.form:
            self.request.form["sort_on"] = self.default_sort_on
        return (
            SortOption(self.request, _("relevance"), "relevance"),
            SortOption(self.request, _("date (newest first)"), "Date", reverse=True),
            SortOption(self.request, _("alphabetically"), "sortable_title"),
        )

    def show_advanced_search(self):
        """Whether we need to show advanced search options a.k.a. filters?"""
        show = self.request.get("advanced_search", None)
        if not show or show == "False":
            return False
        return True

    def advanced_search_trigger(self):
        """URL builder for show/close advanced search filters."""
        query = self.request.get("QUERY_STRING", None)
        url = self.request.get("ACTUAL_URL", self.context.absolute_url())
        if not query:
            return url
        if "advanced_search" in query:
            if "advanced_search=True" in query:
                query = query.replace("advanced_search=True", "")
            if "advanced_search=False" in query:
                query = query.replace("advanced_search=False", "")
        else:
            query = query + "&advanced_search=True"
        return url + "?" + query

    def breadcrumbs(self, item):
        obj = item.getObject()
        view = getMultiAdapter((obj, self.request), name="breadcrumbs_view")
        # cut off the item itself
        breadcrumbs = list(view.breadcrumbs())[:-1]
        if len(breadcrumbs) == 0:
            # don't show breadcrumbs if we only have a single element
            return None
        if len(breadcrumbs) > 3:
            # if we have too long breadcrumbs, emit the middle elements
            empty = {"absolute_url": "", "Title": "…"}
            breadcrumbs = [breadcrumbs[0], empty] + breadcrumbs[-2:]
        return breadcrumbs

    def navroot_url(self):
        if not hasattr(self, "_navroot_url"):
            state = self.context.unrestrictedTraverse("@@plone_portal_state")
            self._navroot_url = state.navigation_root_url()
        return self._navroot_url

    @property
    def show_images(self):
        registry = queryUtility(IRegistry)
        return registry.get("plone.search_show_images")

    @property
    def search_image_scale(self):
        registry = queryUtility(IRegistry)
        return registry.get("plone.search_image_scale")


class AjaxSearch(Search):
    def __call__(self):
        items = []
        per_page = safe_int(self.request.form.get("perPage"), 10)
        if per_page < 1:
            per_page = 10
        page = max(safe_int(self.request.form.get("page"), 1), 1)

        results = self.results(batch=False, use_content_listing=False)
        batch = Batch(results, per_page, start=(page - 1) * per_page)

        registry = queryUtility(IRegistry)
        length = registry.get("plone.search_results_description_length")
        show_images = registry.get("plone.search_show_images")
        if show_images:
            image_scale = registry.get("plone.search_image_scale")
            # image_scaling = getMultiAdapter((self.context, self.request), name='image_scale')
            self.image_scaling = getMultiAdapter(
                (INavigationRoot(self.context), self.request), name="image_scale"
            )
        plone_view = getMultiAdapter((self.context, self.request), name="plone")
        view_action_types = registry.get("plone.types_use_view_action_in_listings", [])
        for item in batch:
            url = item.getURL()
            if item.portal_type in view_action_types:
                url = "%s/view" % url
            img_tag = None
            if show_images:
                img_tag = self.get_image_tag(item, image_scale)
            items.append(
                {
                    "id": item.UID,
                    "title": item.Title,
                    "description": plone_view.cropText(item.Description, length),
                    "url": url,
                    "state": item.review_state if item.review_state else None,
                    "img_tag": img_tag,
                }
            )
        return json.dumps({"total": len(results), "items": items})

    def get_image_tag(self, item, image_scale):
        return self.image_scaling.tag(item, "image", scale=image_scale)


class SortOption:
    def __init__(self, request, title, sortkey="", reverse=False):
        self.request = request
        self.title = title
        self.sortkey = sortkey
        self.reverse = reverse

    def selected(self):
        sort_on = self.request.get("sort_on", "")
        return sort_on == self.sortkey and sort_on != ""

    def url(self):
        q = {}
        q.update(self.request.form)
        if "sort_on" in q.keys():
            del q["sort_on"]
        if "sort_order" in q.keys():
            del q["sort_order"]
        q["sort_on"] = self.sortkey
        if self.reverse:
            q["sort_order"] = "reverse"

        base_url = self.request.URL
        return base_url + "?" + make_query(q)
