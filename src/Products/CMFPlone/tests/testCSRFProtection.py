from AccessControl.requestmethod import postonly
from io import BytesIO
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from plone.app.testing import TEST_USER_PASSWORD
from plone.app.testing.bbb import PloneTestCase
from plone.keyring.interfaces import IKeyManager
from plone.protect.authenticator import AuthenticatorView
from zope.component import queryUtility


class AuthenticatorTestCase(PloneTestCase):
    def afterSetUp(self):
        self.setRoles(("Manager",))

    def test_KeyManager(self):
        self.assertTrue(queryUtility(IKeyManager), "key manager not found")

    def checkAuthenticator(self, path, query="", status=200):
        credentials = f"{TEST_USER_NAME}:{TEST_USER_PASSWORD}"
        path = "/" + self.portal.absolute_url(relative=True) + path
        data = BytesIO(query.encode("utf8"))
        # without authenticator...
        response = self.publish(
            path=path, basic=credentials, env={}, request_method="POST", stdin=data
        )
        self.assertEqual(response.getStatus(), 403)
        # with authenticator...
        tag = AuthenticatorView("context", "request").authenticator()
        token = tag.split('"')[5]
        query = query + "&_authenticator=%s" % token
        data = BytesIO(query.encode("utf8"))
        response = self.publish(
            path=path, basic=credentials, env={}, request_method="POST", stdin=data
        )
        self.assertEqual(response.getStatus(), status)

    def test_RegistrationTool_editMember(self):
        self.checkAuthenticator(
            "/portal_registration/editMember",
            "member_id=%s&password=correct+horse+battery+staple&properties.foo:record="
            % (TEST_USER_ID),
        )

    def test_MembershipTool_setPassword(self):
        self.checkAuthenticator(
            "/portal_membership/setPassword",
            "password=correct+horse+battery+staple",
            status=204,
        )

    def test_MembershipTool_deleteMemberArea(self):
        self.checkAuthenticator(
            "/portal_membership/deleteMemberArea", "member_id=%s" % TEST_USER_ID
        )

    def test_MembershipTool_deleteMembers(self):
        self.checkAuthenticator(
            "/portal_membership/deleteMembers", "member_ids:list=%s" % TEST_USER_ID
        )

    def test_userFolderAddUser(self):
        # This method has no docstring, so it is not published.
        # Before AccessControl 7.9, the postonly decorator gave it the
        # docstring "None", so it was published, with CSRF protection.
        def no_docstring(REQUEST=None):
            pass

        if postonly(no_docstring).__doc__ is not None:
            self.checkAuthenticator(
                "/acl_users/userFolderAddUser",
                "login=foo&password=bar&domains=&roles:list=Manager",
                status=204,
            )
            return
        credentials = f"{TEST_USER_NAME}:{TEST_USER_PASSWORD}"
        path = "/" + self.portal.absolute_url(relative=True)
        path += "/acl_users/userFolderAddUser"
        tag = AuthenticatorView("context", "request").authenticator()
        token = tag.split('"')[5]
        query = "login=foo&password=bar&domains=&roles:list=Manager"
        query += f"&_authenticator={token}"
        response = self.publish(
            path=path,
            basic=credentials,
            env={},
            request_method="POST",
            stdin=BytesIO(query.encode("utf8")),
        )
        self.assertEqual(response.getStatus(), 404)
        self.assertIsNone(self.portal.acl_users.getUserById("foo"))

    def test_userFolderEditUser(self):
        self.checkAuthenticator(
            "/acl_users/userFolderEditUser",
            "principal_id=%s&password=bar&domains=&roles:list=Manager" % TEST_USER_ID,
        )

    def test_userFolderDelUsers(self):
        self.checkAuthenticator(
            "/acl_users/userFolderDelUsers", "names:list=%s" % TEST_USER_ID, status=204
        )
