"""Security tests for PloneTool.deleteObjectsByPaths and renameObjectsByPaths.

These methods are public and take paths from the request.  They must only
act on content inside the portal on which the user has the needed
permission: containers that are not Plone content (the Zope root, portal
tools) do no permission checks of their own when called from Python.
"""

from AccessControl import Unauthorized
from io import BytesIO
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from plone.app.testing import TEST_USER_PASSWORD
from Products.CMFPlone.PloneTool import PloneTool
from Products.CMFPlone.tests import PloneTestCase
from zExceptions import NotFound
from ZPublisher import zpublish_mark

import transaction
import warnings


class TestByPathsSecurity(PloneTestCase.PloneTestCase):
    def afterSetUp(self):
        self.utils = self.portal.plone_utils
        self.portal_id = self.portal.getId()
        # A plain OFS folder at the Zope root, outside the portal.
        self.app.manage_addProduct["OFSP"].manage_addFolder("outside")
        # A document owned by someone else than the test user.
        self.loginAsPortalOwner()
        self.portal.invokeFactory("Document", "doc")
        self.login()
        self.setRoles(["Member"])
        transaction.commit()

    def _delete(self, paths, **kw):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            return self.utils.deleteObjectsByPaths(paths, **kw)

    def _rename(self, paths, new_ids, **kw):
        return self.utils.renameObjectsByPaths(paths, new_ids, [""] * len(paths), **kw)

    def _post(self, method, query, basic=None):
        """POST to plone_utils with a valid token.

        Without basic credentials, this is done as an anonymous visitor.
        """
        token = (
            self.publish(f"/{self.portal_id}/@@authenticator/token", basic=basic)
            .getBody()
            .decode()
            .strip()
        )
        self.assertTrue(token)
        data = BytesIO(f"{query}&_authenticator={token}".encode())
        return self.publish(
            f"/{self.portal_id}/plone_utils/{method}",
            basic=basic,
            env={},
            request_method="POST",
            stdin=data,
        )

    def _anonymous_post(self, method, query):
        return self._post(method, query)

    def _targets(self):
        return {
            "/outside": lambda: "outside" in self.app.objectIds(),
            f"/{self.portal_id}": lambda: self.portal_id in self.app.objectIds(),
            "portal_actions/object": lambda: "object"
            in self.portal.portal_actions.objectIds(),
            "doc": lambda: "doc" in self.portal.objectIds(),
            "news": lambda: "news" in self.portal.objectIds(),
        }

    # These methods are only for use from Python, not through the web.

    def test_not_publishable(self):
        for method in (
            "deleteObjectsByPaths",
            "renameObjectsByPaths",
            "acquireLocalRoles",
        ):
            with self.subTest(method=method):
                self.assertIs(zpublish_mark(getattr(PloneTool, method)), False)

    def test_not_publishable_for_manager(self):
        self.setRoles(["Manager"])
        credentials = f"{TEST_USER_NAME}:{TEST_USER_PASSWORD}"
        for method, query in (
            ("deleteObjectsByPaths", "paths:list=news"),
            (
                "renameObjectsByPaths",
                "paths:list=news&new_ids:list=renamed&new_titles:list=",
            ),
            ("acquireLocalRoles", "obj=news&status:int=0"),
        ):
            with self.subTest(method=method):
                response = self._post(method, query, basic=credentials)
                # The publisher raises Forbidden, which it reports as
                # 404 Not Found, so as not to reveal that the method exists.
                self.assertEqual(response.getStatus(), 404)
                transaction.begin()
                self.assertIn("news", self.portal.objectIds())

    # deleteObjectsByPaths

    def test_delete_anonymous_through_the_web(self):
        for path, exists in self._targets().items():
            with self.subTest(path=path):
                self._anonymous_post("deleteObjectsByPaths", f"paths:list={path}")
                self._anonymous_post(
                    "deleteObjectsByPaths",
                    f"paths:list={path}&handle_errors:boolean=",
                )
                transaction.begin()
                self.assertTrue(exists(), f"{path} was deleted by anonymous")

    def test_delete_anonymous(self):
        self.logout()
        paths = list(self._targets())
        success, failure = self._delete(paths)
        self.assertEqual(success, [])
        self.assertEqual(sorted(failure), sorted(paths))
        for path, exists in self._targets().items():
            self.assertTrue(exists(), path)

    def test_delete_anonymous_raises_without_handle_errors(self):
        self.logout()
        with self.assertRaises(Unauthorized):
            self._delete(["/outside"], handle_errors=False)
        self.assertIn("outside", self.app.objectIds())

    def test_delete_manager_only_content_inside_portal(self):
        self.setRoles(["Manager"])
        success, failure = self._delete(
            ["/outside", f"/{self.portal_id}", "portal_actions/object"]
        )
        self.assertEqual(success, [])
        self.assertEqual(len(failure), 3)
        for error in failure.values():
            self.assertIsInstance(error, Unauthorized)
        self.assertIn("outside", self.app.objectIds())
        self.assertIn(self.portal_id, self.app.objectIds())
        self.assertIn("object", self.portal.portal_actions.objectIds())

    def test_delete_manager_content(self):
        self.setRoles(["Manager"])
        success, failure = self._delete(["doc", f"/{self.portal_id}/news"])
        self.assertEqual(failure, {})
        self.assertEqual(len(success), 2)
        self.assertNotIn("doc", self.portal.objectIds())
        self.assertNotIn("news", self.portal.objectIds())

    def test_delete_member_without_permission(self):
        success, failure = self._delete(["doc"])
        self.assertEqual(success, [])
        self.assertIsInstance(failure["doc"], Unauthorized)
        self.assertIn("doc", self.portal.objectIds())

    def test_delete_owner_in_folder_of_someone_else(self):
        # The owner of an item may delete it even without
        # 'Delete objects' on the folder that contains it.
        self.setRoles(["Manager"])
        self.portal.invokeFactory("Folder", "shared")
        shared = self.portal.shared
        shared.manage_setLocalRoles(TEST_USER_ID, ["Contributor"])
        self.setRoles(["Member"])
        shared.invokeFactory("Document", "mine")
        success, failure = self._delete(["shared/mine", "shared"])
        self.assertEqual(len(success), 1)
        self.assertNotIn("mine", shared.objectIds())
        self.assertIsInstance(failure["shared"], Unauthorized)
        self.assertIn("shared", self.portal.objectIds())

    # renameObjectsByPaths

    def test_rename_anonymous_through_the_web(self):
        for path, exists in self._targets().items():
            with self.subTest(path=path):
                self._anonymous_post(
                    "renameObjectsByPaths",
                    f"paths:list={path}&new_ids:list=renamed&new_titles:list=",
                )
                transaction.begin()
                self.assertTrue(exists(), f"{path} was renamed by anonymous")

    def test_rename_manager_only_content_inside_portal(self):
        self.setRoles(["Manager"])
        paths = ["/outside", f"/{self.portal_id}", "portal_actions/object"]
        success, failure = self._rename(paths, ["r1", "r2", "r3"])
        self.assertEqual(success, {})
        self.assertEqual(len(failure), 3)
        for error in failure.values():
            self.assertIsInstance(error, Unauthorized)
        self.assertIn("outside", self.app.objectIds())
        self.assertIn("object", self.portal.portal_actions.objectIds())

    def test_rename_manager_content(self):
        self.setRoles(["Manager"])
        success, failure = self._rename(["doc"], ["doc-renamed"])
        self.assertEqual(failure, {})
        self.assertIn("doc-renamed", self.portal.objectIds())

    def test_rename_missing_path(self):
        # A path that does not exist is reported as not found,
        # not as refused.
        self.setRoles(["Manager"])
        success, failure = self._rename(["missing"], ["renamed"])
        self.assertEqual(success, {})
        self.assertIsInstance(failure["missing"], NotFound)
        with self.assertRaises(NotFound):
            self._rename(["missing"], ["renamed"], handle_errors=False)

    def test_rename_member_without_permission(self):
        success, failure = self._rename(["doc"], ["doc-renamed"])
        self.assertEqual(success, {})
        self.assertIsInstance(failure["doc"], Unauthorized)
        self.assertIn("doc", self.portal.objectIds())
