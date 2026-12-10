from DateTime import DateTime
from plone.app.contentlisting.interfaces import IContentListing
from plone.app.testing import applyProfile
from plone.app.testing import FunctionalTesting
from plone.app.testing import IntegrationTesting
from plone.app.testing import login
from plone.app.testing import PLONE_FIXTURE
from plone.app.testing import PloneSandboxLayer
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from plone.app.textfield import RichTextValue
from plone.base.interfaces import ISearchSchema
from plone.registry.interfaces import IRegistry
from plone.testing.zope import Browser
from z3c.form.interfaces import IFormLayer
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.configuration import xmlconfig
from zope.interface import alsoProvides
from zope.publisher.browser import setDefaultSkin
from ZPublisher.HTTPRequest import HTTPRequest
from ZPublisher.HTTPResponse import HTTPResponse

import json
import sys
import time
import unittest


def test_request():
    """
    make request suitable for browser views and Zope2 security.
    """
    response = HTTPResponse(stdout=sys.stdout)
    request = HTTPRequest(
        sys.stdin,
        {
            "SERVER_NAME": "localhost",
            "SERVER_PORT": "80",
            "REQUEST_METHOD": "GET",
        },
        response,
    )
    request["ACTUAL_URL"] = "http://nohost/plone"
    setDefaultSkin(request)
    alsoProvides(request, IFormLayer)  # suitable for testing z3c.form views
    return request


class SearchLayer(PloneSandboxLayer):
    defaultBases = (PLONE_FIXTURE,)

    def setUpZope(self, app, configurationContext):
        import plone.app.contentlisting

        xmlconfig.file(
            "configure.zcml", plone.app.contentlisting, context=configurationContext
        )

    def setUpPloneSite(self, portal):
        # Install into Plone site using portal_setup
        if "Document" not in portal.portal_types:
            applyProfile(portal, "plone.app.contenttypes:default")
        setRoles(portal, TEST_USER_ID, ["Manager"])
        login(portal, TEST_USER_NAME)
        for i in range(0, 12):
            portal.invokeFactory(
                "Document",
                "my-page" + str(i),
                text=RichTextValue(
                    "spam spam ham eggs", "text/html", "text/x-html-safe"
                ),
            )
            # Sleep before creating the next one, otherwise ordering by date is
            # not deterministic.
            time.sleep(0.1)
        setRoles(portal, TEST_USER_ID, ["Member"])

        # Commit so that the test browser sees these objects
        import transaction

        transaction.commit()


SEARCH_FIXTURE = SearchLayer()
SEARCH_INTEGRATION_TESTING = IntegrationTesting(
    bases=(SEARCH_FIXTURE,), name="Search:Integration"
)
SEARCH_FUNCTIONAL_TESTING = FunctionalTesting(
    bases=(SEARCH_FIXTURE,), name="Search:Functional"
)


class SearchTestCase(unittest.TestCase):
    """We use this base class for all tahe tests in this package. If necessary,
    we can put common utility or setup code in here. This applies to unit
    test cases.
    """

    layer = SEARCH_INTEGRATION_TESTING


class TestSection(SearchTestCase):
    """The name of the class should be meaningful. This may be a class that
    tests the installation of a particular product.
    """

    def test_breadcrumbs(self):
        portal = self.layer["portal"]
        setRoles(portal, TEST_USER_ID, ["Manager"])
        login(portal, TEST_USER_NAME)

        portal.invokeFactory("Document", "first_level_document")
        portal.invokeFactory("Folder", "first_level_folder", title="First Level Folder")
        first_level_folder = portal.first_level_folder
        first_level_folder.invokeFactory("Document", "second_level_document")
        first_level_folder.invokeFactory("Folder", "second_level_folder")
        second_level_folder = first_level_folder.second_level_folder
        second_level_folder.invokeFactory("Document", "third_level_document")

        view = portal.restrictedTraverse("@@search")

        def crumbs(item):
            return view.breadcrumbs(IContentListing([item])[0])

        # return None for first_level objects
        title = crumbs(portal.first_level_document)
        self.assertEqual(title, None)

        title = crumbs(first_level_folder)
        self.assertEqual(title, None)

        # return section for objects deeper in the hierarchy
        title = crumbs(first_level_folder.second_level_document)[0]["Title"]
        self.assertEqual(title, "First Level Folder")

        title = crumbs(second_level_folder)[0]["Title"]
        self.assertEqual(title, "First Level Folder")

        title = crumbs(second_level_folder.third_level_document)[0]["Title"]
        self.assertEqual(title, "First Level Folder")

    def test_Denylisted_types_in_results(self):
        """Make sure we don't break types' Denylisting in the new search
        results view.
        """
        portal = self.layer["portal"]
        registry = getUtility(IRegistry)
        search_settings = registry.forInterface(ISearchSchema, prefix="plone")
        q = {"SearchableText": "spam"}
        res = portal.restrictedTraverse("@@search").results(query=q, batch=False)
        self.assertTrue(
            "my-page1" in [r.getId() for r in res],
            "Test document is not found in the results.",
        )

        # Now let's exclude 'Document' from the search results:
        search_settings.types_not_searched = ("Document",)
        res = portal.restrictedTraverse("@@search").results(query=q, batch=False)
        self.assertFalse(
            "my-page1" in [r.getId() for r in res],
            'Denylisted type "Document" has been found in search results.',
        )

    def test_default_search_order_relevance(self):
        """Test default order as relevance."""
        portal = self.layer["portal"]
        registry = getUtility(IRegistry)
        search_settings = registry.forInterface(ISearchSchema, prefix="plone")
        self.assertEqual(search_settings.sort_on, "relevance")

        q = {"SearchableText": "spam"}
        view = portal.restrictedTraverse("@@search")
        self.assertEqual(view.default_sort_on, "relevance")
        res = view.results(query=q)
        ids = [r.getId() for r in res]
        expected = [
            "my-page11",
            "my-page10",
            "my-page9",
            "my-page8",
            "my-page7",
            "my-page6",
            "my-page5",
            "my-page4",
            "my-page3",
            "my-page2",
        ]
        self.assertEqual(ids, expected)

    def test_default_search_order_date(self):
        """Test default order as date."""
        portal = self.layer["portal"]

        # Change one object date to see if order change works
        mp5 = portal["my-page5"]
        mp5.setEffectiveDate(DateTime() + 1)
        mp5.reindexObject()

        registry = getUtility(IRegistry)
        search_settings = registry.forInterface(ISearchSchema, prefix="plone")
        search_settings.sort_on = "Date"
        q = {"SearchableText": "spam"}
        view = portal.restrictedTraverse("@@search")
        self.assertEqual(view.default_sort_on, "Date")
        res = view.results(query=q)
        ids = [r.getId() for r in res]
        expected = [
            "my-page11",
            "my-page10",
            "my-page9",
            "my-page8",
            "my-page7",
            "my-page6",
            "my-page4",
            "my-page3",
            "my-page2",
            "my-page1",
        ]
        self.assertEqual(ids, expected)

    def test_default_search_order_alphabetic(self):
        """Test default order as alphabetic."""
        portal = self.layer["portal"]

        registry = getUtility(IRegistry)
        search_settings = registry.forInterface(ISearchSchema, prefix="plone")
        search_settings.sort_on = "sortable_title"
        q = {"SearchableText": "spam"}
        view = portal.restrictedTraverse("@@search")
        self.assertEqual(view.default_sort_on, "sortable_title")
        res = view.results(query=q)
        ids = [r.getId() for r in res]
        expected = [
            "my-page0",
            "my-page1",
            "my-page2",
            "my-page3",
            "my-page4",
            "my-page5",
            "my-page6",
            "my-page7",
            "my-page8",
            "my-page9",
        ]
        self.assertEqual(ids, expected)

    def test_filter_empty(self):
        """Test filtering for empty query"""
        portal = self.layer["portal"]
        req = test_request()
        # Search.filter_query() will get SearchableText from form if not
        # passed in explicit query argument:
        req.form["SearchableText"] = "spam"
        view = getMultiAdapter((portal, req), name="search")
        res = view.results(batch=False)
        self.assertTrue(
            "my-page1" in [r.getId() for r in res],
            "Test document is not found in the results.",
        )
        # filter_query() will return None on invalid query (no real indexes):
        req = test_request()
        req.form["garbanzo"] = "chickpea"  # just noise, no index for this
        view = getMultiAdapter((portal, req), name="search")
        self.assertIsNone(view.filter_query({"b_start": 0, "b_size": 10}))
        # resulting empty query, ergo no search performed, empty result:
        self.assertFalse(view.results(batch=False))
        # filter_query() succeeds if 1+ real index name added to request:
        req.form["portal_type"] = "Document"
        self.assertIsNotNone(view.filter_query({"b_start": 0, "b_size": 10}))
        res = view.results(batch=False)
        self.assertTrue(
            "my-page1" in [r.getId() for r in res],
            "Test document is not found in the results.",
        )

    def test_filter_with_plone3_query(self):
        """Filter should ignore obsolete query parameters, not error."""
        portal = self.layer["portal"]
        req = test_request()
        # Search.filter_query() will get SearchableText from form if not
        # passed in explicit query argument:
        req.form["SearchableText"] = "jobs"
        req.form["Title"] = "Human resource"
        req.form["Description"] = ""
        req.form["created"] = [DateTime("1970/02/01 00:00:00 GMT+0")]
        req.form["created_usage"] = "range:min"
        req.form["submit"] = "Search"
        view = getMultiAdapter((portal, req), name="search")
        res = view.results(batch=False)
        self.assertEqual([], [*res])

    def test_quoted_phrase(self):
        portal = self.layer["portal"]
        # searching for ""
        view = portal.restrictedTraverse("@@search")
        # unqoted
        self.assertEqual(
            view.results(query=dict(SearchableText="spam ham")).sequence_length, 12
        )
        # quoted -> same result
        self.assertEqual(
            view.results(query=dict(SearchableText='"spam ham"')).sequence_length, 12
        )
        # unquoted reverse order -> all results
        self.assertEqual(
            view.results(query=dict(SearchableText="ham spam")).sequence_length, 12
        )
        # quoted reverse order -> no results!
        self.assertEqual(
            view.results(query=dict(SearchableText='"ham spam"')).sequence_length, 0
        )

        # arbitrary words within index
        self.assertEqual(
            view.results(query=dict(SearchableText="spam eggs")).sequence_length, 12
        )
        # arbitrary words within index quoted -> no results
        self.assertEqual(
            view.results(query=dict(SearchableText='"spam eggs"')).sequence_length, 0
        )

        # unquoted substring search
        self.assertEqual(
            view.results(query=dict(SearchableText="egg")).sequence_length, 12
        )
        # quoted substring search -> exact match
        self.assertEqual(
            view.results(query=dict(SearchableText='"egg"')).sequence_length, 0
        )

        # unquoted multi substring search
        # munged to "egg* AND spa*" - both get wildcard, matches "eggs" + "spam"
        self.assertEqual(
            view.results(query=dict(SearchableText="egg spa")).sequence_length, 12
        )

        # weird input
        self.assertEqual(
            view.results(query=dict(SearchableText='"eggs" ham spam')).sequence_length,
            12,
        )
        self.assertEqual(
            view.results(query=dict(SearchableText='"eggs ham spam')).sequence_length,
            12,
        )
        self.assertEqual(
            view.results(query=dict(SearchableText='eggs ham spam"')).sequence_length,
            12,
        )


class TestWrongShapedParameters(unittest.TestCase):
    """The client chooses the shape of request parameters.

    Parameters the search views cannot use are ignored instead of
    causing a server error.
    https://github.com/plone/Products.CMFPlone/issues/4410
    """

    layer = SEARCH_FUNCTIONAL_TESTING

    query_strings = (
        "SearchableText=spam&b_start=10&b_start=20",
        "SearchableText=spam&b_start=text",
        "SearchableText=spam&b_start:int=-5",
        "created=text",
        "SearchableText=spam&created=text",
        "SearchableText=spam&created:list=text",
        "SearchableText=spam&created.query:record=text&created.range:record=min",
        "SearchableText=spam&SearchableText=eggs",
        "SearchableText.text:record=spam",
        "Subject.text:record=spam",
        "SearchableText=spam&perPage=text&page=text",
        "SearchableText=spam&perPage=1&perPage=2&page=1&page=2",
        "SearchableText=spam&perPage=0&page=0",
        "SearchableText=spam&perPage=-1&page=-1",
        "modified=text",
        "SearchableText=spam&effective=text",
        "SearchableText=spam&effective.query:record=text&effective.range:record=min",
        "Subject.query:record=spam&Subject.operator:record=text",
        "SearchableText=spam&sort_on=text",
        "SearchableText=spam&sort_on=SearchableText",
        "SearchableText=spam&sort_limit=text",
        "SearchableText=spam&path.query:record=/&path.depth:record=text",
        "start=text",
    )

    def setUp(self):
        self.browser = Browser(self.layer["app"])
        self.browser.handleErrors = False

    def test_search(self):
        portal_url = self.layer["portal"].absolute_url()
        for view in ("@@search", "@@ajax-search"):
            for query_string in self.query_strings:
                with self.subTest(view=view, query_string=query_string):
                    self.browser.open(f"{portal_url}/{view}?{query_string}")
                    self.assertEqual(self.browser.headers["status"], "200 OK")

    def test_b_start_falls_back_to_zero(self):
        self.browser.open(
            self.layer["portal"].absolute_url()
            + "/@@search?SearchableText=spam&b_start=10&b_start=20"
        )
        self.assertIn('name="b_start:int" value="0"', self.browser.contents)
        self.assertIn('<ol class="searchResults', self.browser.contents)
        self.assertIn('start="1"', self.browser.contents)

    def test_unusable_query_is_logged(self):
        # A query the catalog cannot use gives no results and one line in the
        # log, so that a bug in an index does not go unnoticed.
        with self.assertLogs("Products.CMFPlone.browser.search", "INFO") as logs:
            self.browser.open(
                self.layer["portal"].absolute_url()
                + "/@@ajax-search?SearchableText=spam&sort_limit=text"
            )
        self.assertEqual(json.loads(self.browser.contents)["total"], 0)
        self.assertEqual(len(logs.records), 1)
        self.assertIn("the catalog cannot use the query", logs.output[0])
        self.assertIsNone(logs.records[0].exc_info)

    def test_valid_created_query_still_filters(self):
        portal_url = self.layer["portal"].absolute_url()
        self.browser.open(
            f"{portal_url}/@@ajax-search?SearchableText=spam"
            "&created.query:record:date=2000-01-01&created.range:record=max"
        )
        self.assertEqual(json.loads(self.browser.contents)["total"], 0)
        self.browser.open(
            f"{portal_url}/@@ajax-search?SearchableText=spam"
            "&created.query:record:date=2000-01-01&created.range:record=min"
        )
        self.assertEqual(json.loads(self.browser.contents)["total"], 12)


def test_suite():
    """This sets up a test suite that actually runs the tests in the class
    above
    """
    suite = unittest.TestSuite()
    suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(TestSection))
    suite.addTest(
        unittest.defaultTestLoader.loadTestsFromTestCase(TestWrongShapedParameters)
    )
    return suite
