<!--
   This file should contain the changes for the last release only, which
   will be included on the package's page on pypi. All older entries are
   kept in docs/HISTORY.rst
-->

# Changelog

<!--
   You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst
-->

<!-- towncrier release notes start -->

## 6.2.4 (2026-12-15)


### Breaking changes

- Require 3.11 as minimum Python version to align with Zope 6.4.
  Python 3.10 reached is EOL, so 3.11 is the oldest release still receiving security patches.
  @ale-rt #4326


### New features

- Require Zope 6.4+ and AccessControl 7.6+ to freeze security declarations when Zope has started.
  After this, no code can make more modules, classes or types accessible from restricted code, for example with `allow_module` or `allow_class`.
  Dangerous modules like `os` and `subprocess` that are fully accessible from restricted code are logged as a warning.
  Besides the dangerous modules that `AccessControl` checks, Plone also checks `plone.api.env`, which can switch to another user or roles, and `plone.protect`, which can disable CSRF protection.
  @mauritsvanrees 


### Bug fixes

- Check permissions in `plone_utils.deleteObjectsByPaths` and `plone_utils.renameObjectsByPaths`: they now only act on content inside the site on which the current user has the `Delete objects` or `Modify portal content` permission.
  These methods and `plone_utils.acquireLocalRoles` can no longer be called through the web: they are only meant to be called from Python code.  @mamico 
- Prevent bypassing the access control for restricted catalog queries.
  This fixes https://github.com/plone/Products.CMFPlone/security/advisories/GHSA-r838-823j-rv6g
  @davisagli 


### Internal

- Remove module security declarations for `urllib.unquote` and `StringIO.StringIO`.
  These only existed in Python 2.
  @mauritsvanrees 
- Update configuration files @plone 
- Updated metadata version to 6207.  @mauritsvanrees 


### Tests

- Split the robot scenario "Change default content item of a folder overlay closes" into three tests, so a page reload after saving no longer interrupts the next navigation.  @petschki #4401
- Make the image scales metadata test pass both with and without the larger scale that plone.namedfile keeps since plone/plone.namedfile#238.
  [jladage] 
- Run restricted Python security declaration tests in the functional test layer so they can initialize products before Zope 6.4 freezes security declarations at WSGI startup.
  @ale-rt 

## 6.2.3 (2026-11-10)


### Bug fixes:

- In the Site Setup warn when the Python version is out of security support.
  Also warn when Plone 6.2 is out of maintenance or security support.
  [maurits] 
- Restrict the security declarations of `Products.CMFPlone.utils` and `Products.CMFPlone.browser.navtree` to explicit public names, and stop opening `OFS.ObjectManager` as a whole module. Also make sure `AccessControl.allow_class` can't be called from restricted code. 


### Internal:

- Updated metadata version to 6206.  @mauritsvanrees 

## 6.2.2 (2026-09-10)


### Bug fixes:

- Only send mail from contact-info on POST requests.  @mauritsvanrees #4360


### Internal:

- Updated metadata version to 6205. @thet 

## 6.2.1 (2026-06-26)


### Bug fixes:

- Always allow access to the scripts and styles viewlets.
  Otherwise the site may look ugly when you don't have access to the context.
  @mauritsvanrees #4239
- Import from `plone.base.utils` instead of `Products.CMFPlone.utils` where possible.  @mauritsvanrees 


### Internal:

- Replace BBB ``getAdapter`` calls with ``registry.forInterface()`` in usergroups control panel.
  @jensens #1050
- Updated metadata version to 6204.  @mauritsvanrees 

## 6.2.0 (2026-05-19)


### Bug fixes:

- Use feed logo in the RSS template @erral #4321


### Internal:

- Updated metadata version to 6203.  @mauritsvanrees 

## 6.2.0rc2 (2026-05-08)


### Bug fixes:

- Preserve query parameters in redirect after login.
  URLs with query strings (e.g. ``?foo=bar``) no longer redirect to the portal root.
  @jensens #4201
- Fix multi-word search so all word parts get wildcard prefix matching, not just the last one.
  Move `munge_search_term` and helpers to `plone.base.utils`, deprecate old import paths.
  @jensens #4205


### Internal:

- Updated metadata version to 6202.  @mauritsvanrees #6202

## 6.2.0rc1 (2026-03-27)


### New features:

- `MigrationTool`: Prepare support for custom base profiles without subclassing.
  Make `AddonList` a named utility and register ours under the name `Products.CMFPlone`.
  The utility must have an `addon_list` property and optionally may have a `pre_addon_list`, which gets upgraded before the base profile upgrade.
  Add `MigrationTool.get_profile` method, returning the base profile id that was set, by default `Products.CMFPlone:plone`.
  Add `MigrationTool.get_package_name` method, taking the package name from the profile, so by default `Products.CMFPlone`.
  In `MigrationTool.coreVersions` return `core_package` and `core_version`.  If `core_package` is not `Products.CMFPlone`, show this version in the overview control panel.
  @rohnsha0 @ericof @mauritsvanrees #4155
- Resource registry: Allow to use `*` dependencies.

  In #4076, #4077 and #4054 we added the `all` keyword for the `depends`
  attribute of resource registry entries to define a resource which should be
  loaded after all other. In Plone < 6 we had the `*` keyword for exactly that.
  This brings now back `*` in addition to `all` for the same purpose. This might
  also allow for a smoother upgrade experience.
  [thet]


### Bug fixes:

- Fix broken link and outdated buildout references in add-ons control panel and site overview.
  Fixes: https://github.com/plone/Products.CMFPlone/issues/1607
  [jensens] #1607
- Replace outdated jstz library with native `Intl.DateTimeFormat` API for timezone detection on site creation form. Fixes incorrect default timezone (e.g., Europe/Berlin instead of Europe/Paris for French users).
  @jensens #2951
- Set no-cache headers on login and failsafe login views to prevent proxy caches from serving stale ``came_from`` values.
  Fixes: https://github.com/plone/Products.CMFPlone/issues/3403
  [jensens] #3403
- Fix broken links in accessibility-info page: VPAT PDF and state.gov reference.
  Fixes: https://github.com/plone/Products.CMFPlone/issues/3697
  [jensens] #3697
- Fix history action permission from "Modify portal content" to "CMFEditions: Access previous versions".
  Fixes: https://github.com/plone/Products.CMFPlone/issues/4059
  [jensens] #4059
- Iconresolver: Return strings instead of bytes.
  Fixes: https://github.com/plone/Products.CMFPlone/issues/4258
  [thet] #4258
- Do not use the remote url of a link item in navigation.  [maurits] #4269
- Avoid a plone.protect warning on `index_html` documents in portal root.

  `index_html` are often used to create default pages in containers. On the
  portal root this was prevented by a problem in a name collision checker in
  plone.base, fixed in https://github.com/plone/plone.base/pull/107 and a
  plone.protect warning issued by a write-on-read by setting the
  `__replaceable__` attribute on the `index_html` object.

  Fixes: https://github.com/plone/Products.CMFPlone/issues/4279
  [thet] #4279
- Allow a Site Administrator to manage the users roles if there are users that have the Manager role set through the portal_role plugin.
  [ale-rt] #4287
- When viewing Zope root, activate each Plone site before checking if it is outdated.  @mauritsvanrees #4307
- Fix `pat-contentbrowser` markup changes in robottests.  @petschki
- Fix deprecated `plone_view.pattern_settings()` call.
  @petschki
- Fix flaky robot tests: replace ``Get Text //body`` with ``Wait For Condition Text //body`` to properly wait for page content after navigation.
  @jensens


### Internal:

- Updated metadata version to 6201.  @mauritsvanrees #6201
- Remove utility functions which were already moved to plone.base.

  The following utility functions were already moved to plone.base.utils and are
  removed from CMFPlone:

  - `transaction_note`
  - `check_id`
  - `_check_for_collision`

  [thet]
- Update configuration files, add Python 3.14 to testing matrix and announce Python 3.14 in Trove classifiers. @plone


### Tests:

- Skip security tests for `string._re` on Python 3.14, as it does not exist.  @mauritsvanrees

## 6.2.0a1 (2026-01-15)


### Breaking changes:

- Replace ``pkg_resources`` namespace with PEP 420 native namespace.
  Support only Plone 6.2 and Python 3.10+. #3928


### New features:

- Start the Plone 6.2 development cycle by fixing the profile version, adding the `plone-62` zcml feature, and defining `PLONE62MARKER` as True. #3861
- RegistrationTool: add method `principal_id_or_login_name_exists`.
  This is factored out from the `isMemberIdAllowed` method, which now calls this after checking the allowed member id pattern.
  [maurits] #4120
- Add configurable license key to TinyMCE options.  @petschki
- When enabled, use the ajax main template for XHR requests.

  If the ``plone.use_ajax_main_template`` registry setting is set to ``True``,
  and an XHR request is detected where the ``ajax_load`` query string parameter
  does not evaluate to ``False``, the system will automatically use the AJAX main
  template for that request.

  This can improve performance on sites that handle a large number of AJAX requests.


### Bug fixes:

- Make resource registry more robust against broken resources.

  Don't break the resource registry when a resource error happens (missing
  dependency, circular dependency, file not found, etc). Admins will see a
  warning badge and can fix the problem in the resource registry user interface.
  Previously such errors broke the rendering of the whole site, making fixes very
  fiddly.
  [thet] dont-break-resource-registry
- Fix moving portal actions between categories.
  [petschki] #3029
- In catalog queries, make sure `show_inactive=False` hides inactive items even for admins who have the `Access inactive portal content` permission. @gyst #4098
- Update broken GNU GPLv2 license link in footer. @rohnsha0 #4108
- Replace `pkg_resources` with `importlib.metadata` and `packaging`. @gforcada #4126
- Use contentbrowser options for TinyMCE image/link browser.
  This also fixes the basePath calculation for uploading.
  [petschki] #4133
- Fix `redirect_after_login` in VHM environments. @ale-rt, @petschki #4151
- Harden condition of external editor action to not fail when the `externalEditorEnabled` script is not available.
  [maurits] #4179
- add login to the list of button names that showbmit button @erral #4180
- Drop workaround for #2666 - a bug in Python (bugs.python.org/issue46110) which was fixed in 3.9.10. @pbauer #4196
- Remove the alias that links the searchResults method to the call of the portal catalog #4248
- Fix robottest for `pat-contentbrowser` update. @petschki


### Internal:

- Move distribution to src layout [gforcada] #4217
- Update `PLIP.md` issue template to assign `type=PLIP`. @tisto #4221
- Updated metadata version to 6108.
  [maurits] #6108
- Register the IClassicUISchema registry entries from plone.base.

  [thet]
- Update configuration files @plone
- Update dependencies for plone.base and plone.app.layout.

  - Raise minimum version of plone.base to 4.0.0a1 to register the new ``IClassicUISchema``.
  - Raise minimum version of plone.app.layout to 6.0.0a3 to get the new ``is_ajax`` function.

  Ref: https://github.com/plone/Products.CMFPlone/pull/4169

  [thet]


### Tests:

- Fix robottests for contentbrowser.
  [1letter] #4113
- Fix `pat-contentbrowser` robottests for latest changes in mockup=5.4.5 @petschki
- Fix deprecated robot keyword [Return] -> RETURN.  @petschki
- Fix robottests for plone.staticresources 2.3.3  @petschki
- fix robot test "folder_contents" with the new multiselection @1letter

## 6.1.0 (2025-02-07)


### Bug fixes:

- fixes modal behaviour after form submission in 404 page
  [rohnsha0] #1636

## 6.1.0rc1 (2025-01-31)


### Bug fixes:

- Remove deferred import for `INavigationRoot`.
  We said we would remove this in Plone 5.0 because it was moved to `plone.app.layout`.
  Meanwhile it has been moved to `plone.base`.
  Should be fine to remove: a Plone Site that still has this location as a persistent marker interface, needs to be migrated to Plone 5.2 and then go through `zodbupdate` for Python 3, so the persistent interface location will be updated.
  @mauritsvanrees #4090
- Fix DeprecationWarnings. [maurits] #4090


### Internal:

- Updated metadata version to 6107.
  [maurits] #6107

## 6.1.0b2 (2024-12-19)


### Breaking changes:

- Officially drop support for Python 3.8 and 3.9.
  This was always the case for Plone 6.1, but we did not yet say this in the changelog.
  See [PLIP 3926](https://github.com/plone/Products.CMFPlone/issues/3926).
  [maurits] #3926


### New features:

- Support Python 3.13.  You need at least Python 3.13.1.
  [maurits] #313
- Allow bundles to be rendered after all others.

  JS and CSS resources can now be rendered after all other resources in their
  resource group including the theme (e.g. the Barceloneta theme CSS).

  There is an exception for custom CSS which can be defined in the theming
  controlpanel. This one is always rendered as last style resource.

  To render resources after all others, give them the "depends" value of "all".
  For each of these resources, "all" indicates that the resource depends on all other resources, making it render after its dependencies.
  If you set multiple resources with "all", then they will render alphabetically after all other.

  This lets you override a theme with custom CSS from a bundle instead of having
  to add the CSS customizations to the registry via the "custom_css" settings.
  As a consequence, theme customization can now be done in the filesystem in
  ordinary CSS files instead of being bound to a time consuming workflow which
  involves upgrading the custom_css registry after every change.
  [thet, petschki] #4054


### Bug fixes:

- Fix more unstable robottests with "Wait For Condition" when clicking modal links.
  [petschki] #4045
- Fix resources with relative URI in registry.
  [petschki] #4049
- Fix removed `unittest.makeSuite` in python 3.13
  [petschki] #4066
- Grant permission plone.ModifyConstrainTypes (Modify constrain types) to Manager, Site Administrator and Owner.
  The change applies to new sites but is not applied automatically to upgraded sites.
  [pbauer] #4072


### Internal:

- Updated metadata version to 6106.
  [maurits] #6106


### Tests

- add robot test scenario for contentbrowser widget
  [1letter] #4043
- Fix more unstable robottests with "Wait For Condition" when rendering tinymce editor.
  [1letter] #4052
- Update for `pat-contentbrowser` with new component registry.
  [petschki] #4082

## 6.1.0b1 (2024-10-31)


### Breaking changes:

- Only register the add site form and root Zope overview if `plone.distribution` is not available.
  [maurits] #3961
- Remove advanced options from Add Plone Site form.
  If you need more options, you should add a Plone Distribution to your packages.
  The main ones are `plone.volto` and `plone.classicui`.
  We now only create a basic Plone site without default example content.
  [maurits] #3961
- `factory.addPloneSite`: remove `setup_content` and `content_profile_id` keyword arguments.
  We no longer load default content. Use a Plone Distribution if you need this.
  Or pass an extra profile id in the `extension_ids` keyword argument.
  [maurits] #3961


### New features:

- make robot tests more robust
  [1letter] #3813
- Port robot tests to playwright based tests, use robotframework browser library

  Remove obsolete robodocs
  [1letter, petschki] #3813
- You can pass a `distribution_name` to `factory.addPloneSite`.
  We then pass all other arguments and keyword arguments to the `plone.distribution` site api.
  [maurits] #3961
- Redirection control panel: Added support for start and end filters. @Faakhir30 #4009
- URL Management control panel: Find substring matches when querying aliases. @davisagli #4031


### Bug fixes:

- No longer hide plone.app.caching from Add-ons control panel.
  It is a core add-on, so you should be able to activate it if you add the package later.
  [maurits] #139
- Update robot tests for new `pat-contentbrowser` pattern.
  [petschki]

  - Make tests more robust for new `pat-contentbrowser` pattern.
  - add more robot tests for `pat-contentbrowser` pattern.
  [1letter] #3980
- Update `pat-structureupdater` selectors.
  [petschki] #4011
- Do not warn about missing profiles when they are registered in submodules of packages.
  [petschki] #4015
- Update for strict parsing in `email.utils.getaddresses` newest versions.
  [petschki] #4020
- Resource registry: Support OFS.Image.File objects.
  [ale-rt, thet] #4022
- Avoid POSKeyError when commit occurs and we have savepoint that involves Plone Site. @wesleybl #4026
- move all permission definitions for controlpanels to unified file from controlpanel directory
  [jackahl] #4028
- Robottest fixes for latest `pat-contentbrowser` updates.
  [petschki] #4037
- Fix uploading themes with large resources in theming control panel.
  [petschki] #4038


### Internal:

- Updated metadata version to 6105.
  [maurits] #6105

## 6.1.0a5 (2024-09-05)


### Breaking changes:

- Use `Products.isurlinportal` directly, instead of relying on it patching our `URLTool`.
  This solves a cyclic dependency.
  [maurits] #12
- Turn plone.app.discussion in a core-addon.
  [@jensens] #3782


### Bug fixes:

- Sort portal types in search filter according to `ReallyUserFriendlyTypes` using `unidecode` in `plone.app.vocabularies`. @rohnsha0 #3860
- Do not use deprecated `base_hasattr` in `utils.py`.
  [maurits] #3998
- Use `five.registerPackage` so an editable install with `pip` works.
  [maurits] #4002
- Fix help text for redirect target path. @davisagli #4007


### Internal:

- Updated metadata version to 6104.
  [maurits] #6104

## 6.1.0a4 (2024-08-01)


### Breaking changes:

- Remove `propertiestool` import step and usage of `portal_properties`.
  Remove `site_properties` from `main_template.pt` and ajax template.
  Remove `PropertiesTool` module.
  [maurits] #125


### Internal:

- Update the link to the PLIPs page for Plone 6 Documentation. @stevepiercy #3988

## 6.1.0a4.dev0 (2024-07-08)


### Bug fixes:

- Mockup TinyMCE settings: Remove unused loadingBaseUrl option. 3765-1
- Mockup TinyMCE settings: Remove deprecated AtD plugin settings. 3765-2
- Mockup TinyMCE settings: Remove unused AtD related views. 3765-3
- Mockup TinyMCE settings: Remove unused ITinyMCESpellCheckerSchema and ITinyMCESpellCheckerForm. 3765-4
- Fix deprecation warnings in "navtree" code + some micro optimizations
  [jensens] #3756
- Use details element for collapsibles in the resource registry.
  Makes it possible to toggle elements even with broken or missing javascript.
  Also properly connect form labels with their inputs.
  Fixes #3942
- Import INavigationRoot from plone.base, removes DeprecationWarning.
  [@jensens] #3945
- Use `context` instead of `here` in templates.
  Call `@@main_template` (with prefix `@@`) to optimize lookup.
  [@jensens] #3946
- Reduce DeprecationWarnings. [@jensens] #3949
- Fix TypeError in getGroups sorting
  [@rohnsha0] #3952
- Remove queryCatalog and getFolderContents skins script.
  This includes a refactoring in the search RSS and updates to soe tests
  [@jensens] #3960
- Products.CMFPlone  must not depend on plone.api [@jensens] #3962
- Removes duplicate `<article id="content">` in controlpanel templates
  [@szakitibi] #3964
- Do not test types_not_searched for a element that is not part of the underlying vocabulary.
  [@jensens] #3965
- Remove unused leftover reference to the Zope2 package from test. [@jensens] #3966
- Fix: Traceback in maintenance control panel on shutdown if feature is not available.
  Hide button if action is not possible.
  [@jensens] #3967
- Fixed RegistrationTool to take user email with `__+__@abc.com`.
  [@rohnsha0] #3968
- Plone upgrade page: show error when upgrade is needed but no upgrades are available.
  Especially show a note when the `plone.app.upgrade` package is not available.
  [maurits] #3975
- Plone upgrade page: show list of previously installed packages that are currently missing.
  For example: `plone.app.discussion` may be missing in Plone 6.1, unless you explicitly add it, or depend on the `Plone` package.
  [maurits] #3975


### Internal:

- Resourceregistry controlpanel: zprettify template.
  [thet] #3942
- Automatically set the label to `03 type: feature (plip)` for PLIPs. @stevepiercy #3982
- Automatically add a PLIP issue to the PLIP project board. @stevepiercy #3984
- Updated metadata version to 6103.
  [maurits] #6103

## 6.1.0a3 (2024-04-26)


### New features:

- Extends `SMTPMailer.__init__` patch to allow to use other arguments.
  [mamico] #3941


### Bug fixes:

- Cleanup `viewlets.xml` to not mention viewlets that no longer exist.
  [maurits] #3911
- When indexing for `getIcon`, check that the returned `image` is an instance of `plone.namedfile.interfaces.IImage`
  [frapell] #3916
- Fixes case where empty links would be present in the search results for content that does not have an icon. @ewohnlich #3919


### Internal:

- Fix test Scenario: Select All items. @wesleybl #3929
- Updated metadata version to 6102.
  [maurits] #6102

## 6.1.0a2 (2024-02-27)


### Bug fixes:

- Remove volatile cached resource viewlet content to fix context aware expressions.
  [petschki] #3789
- Adapt tests after plone.app.iterate permissions use rolemap.xml
  See https://github.com/plone/plone.app.iterate/pull/120
  [pbauer] #3907
- Updated metadata version to 6101.
  [maurits] #6101


### Internal:

- Fix robot test "When page is linked show warning". @wesleybl #3902

## 6.1.0a1 (2024-01-26)


### Bug fixes:

- Make PloneSite have IContentish again. @Akshat2Jain @jaroel #3833
- Fix problem when adding a Plone site with a custom INonInstallable utility without a getNonInstallableProfiles method.

  Fixes: #3862. #3862
- Update `@@test-rendering-cheatsheet` to Bootstrap 5.3 features including color mode switcher.
  [petschki] #3870
- Corrected the name in a button and help text to "Classic UI" when creating a Plone site. @1letter #3873
- Correct the behavior interface for lead image in the syndication adapter.
  [thet] #3875
- Change adapts to @adapter decorator.
  [thet] #3876
- Handle catalog queries with parenthesis inside quotes
  [erral] #3879
- Deprecate `get_production_resource_directory` since it is not used anywhere in core.
  [@jensens] #3887
- Add data-bundle="diazo" back, for backward compatibility with backend.xml (Classic UI).
  Add a data-bundle="plonecustomcss" also for @@custom.css stylesheet
  [yurj] #3890

## 6.1.0a1.dev0 (2023-10-18)


### New features:

- Remove deprecated ``plone.app.widgets``
  [petschki] #3686
- Add `plone-61` as zcml feature, and define `PLONE61MARKER` as True.
  [maurits] #6100


### Bug fixes:

- Explicitly disable ``Products.CMFCore.explicitacquisition`` in Plone 6.
  [jaroel] explicitacquisition
- Register site syndication settings from plone.base instead of CMFPlone.
  [maurits] #315
- Remove the plone.app.multilingual dependency
  [@folix-01] #3779
- Do not use `UniqueObject` class for `PlonePortal`
  [petschki] #3823
- Fix deprecated imports.
  [petschki] #3830
- avoid searching all users after group editing, when many_users is flagged @mamico #3845
- Updated metadata version to 6019.
  [maurits] #6019
- Updated metadata version to 6100.
  [maurits] #6100


### Internal:

- cleanup: remove `mock` from test dependencies. @jairhenrique #3857


## 6.0.7 (2023-09-21)


### Bug fixes:

- Register site syndication settings from plone.base instead of CMFPlone.
  [maurits] #315


## 6.0.7rc1 (2023-09-14)


### Bug fixes:

- Explicitly disable ``Products.CMFCore.explicitacquisition`` in Plone 6.
  [jaroel] explicitacquisition
- Update `plone.app.z3cform` dependency version and deprecate `plone.app.widgets`
  [petschki] #3821
- Updated metadata version to 6018.
  [maurits] #6018


### Tests

- Fix unstable robot test scenario Reorder Folder Contents.
  [maurits] #3811


## 6.0.6 (2023-06-27)


### Internal:

- Prepare 6.0.6 final release.  No changes since the release candidate.
  [maurits] #606


## 6.0.6rc1 (2023-06-22)


### Bug fixes:

- Fix repairing relations.
  [ksuess] #3457
- Fix alerts to follow Bootstrap convention.
  [petschki] #3806
- Updated metadata version to 6017.  [maurits] #6017


## 6.0.5 (2023-05-30)


### Bug fixes:

- Fix password validation tests. [tschorr] #3784
- membershipSearch in UsersGroupsControlPanelView should respect many_groups, many_users Option and empty Searchstring |1letter #3790


## 6.0.5rc1 (2023-05-25)


### Bug fixes:

- Do not truncate the sortable_title index
  [erral] #3690
- Fix password validation tests. [tschorr] #3784
- Updated metadata version to 6016.
  [maurits] #6016


### Internal:

- Update configuration files.
  [plone devs] 2a5f5557


## 6.0.4 (2023-04-24)


### Bug fixes:

- Prepare 6.0.4 final. No changes compared to the release candidate.
  [maurits] #604


## 6.0.4rc1 (2023-04-21)


### Bug fixes:

- Prepare 6.0.3 final. No changes compared to the release candidate.
  [maurits] #603
- Add a last modification time of the resource registry.
  We update this when changing anything related: when changing the resource registry in its control panel or activating an add-on.
  This avoids needing a restart before seeing changes when you run in production mode.
  Fixes [issue 3505](https://github.com/plone/Products.CMFPlone/issues/3505).
  [maurits] #3505
- Removed path query from search view when context is site root.
  [malthe] #3753
- Fixed encoding issue on Python 3 for some mail servers.
  This could result in missing characters in an email body.
  [maurits] #3754
- Mockup TinyMCE settings: Fix URLs in TinyMCE external_plugins settings.

  Add the portal URL to external_plugins values for relative and absolute
  URLs.

  Before this fix external plugins could not be found if they were not added with
  the full path or a full URL. The path is different for virtual hosted sites and
  sites directly served from Zope. #3767
- Updated metadata version to 6015.
  [maurits] #6015


## 6.0.3 (2023-03-27)


### Bug fixes:

- Prepare 6.0.3 final. No changes compared to the release candidate.
  [maurits] #603


## 6.0.3rc1 (2023-03-23)


### Bug fixes:

- Remove unused template send_feedback_confirm.pt.
  [jensens] #3122
- Moved the assignment of Plone Site Setup permissions from zcml to GenericSetup
  rolemap.xml. This assigns the permissions on site creation instead of Zope root
  where the `Site Administrator` role does not actually exist
  [ewohnlich] #3223
- Fix deprecated imports. [jensens] #3733
- Fix userlisting batch/showAll in group membership template.
  [petschki] #3738
- Implement `pat-checklist` for groupuser management.
  [petschki] #3740
- Import PloneMessageFactory from plone.base. Removes deprecation warnings.
  [jensens] #3742
- Fix circular dependency in `plone.app.theming` on ZCML level.
  Move permission over there.
  [jensens] #3747
- Updated metadata version to 6014.  [maurits] #6014


## 6.0.2 (2023-02-27)


### Bug fixes:

- Apply Barceloneta upgrades when upgrading Plone.
  [maurits] #3726


## 6.0.2rc1 (2023-02-23)


### Bug fixes:

- Fix editing `modal` property of an action in `@@actions-controlpanel`.
  [petschki] #3709
- Updated metadata version to 6013.  [maurits] #6013


## 6.0.1 (2023-01-31)


### Bug fixes:

- Prepare 6.0.1 final. No changes compared to the release candidate.
  [maurits] #601


## 6.0.1rc1 (2023-01-30)


### New features:

- Add data-bundle attributes on javascript and styles resources.  [aormazabal] #3707


### Bug fixes:

- During login, when login_time is invalid, warn and reset it to 2000/01/01.
  Fixes [issue 3656](https://github.com/plone/Products.CMFPlone/issues/3656>).
  [maurits] #3656
- When autologin after password reset is enabled, use the same adapters as during normal login.
  Specifically: the ``IInitialLogin`` and ``IRedirectAfterLogin`` adapters.
  Autologin is enabled by default.
  Fixes [issue 3713](https://github.com/plone/Products.CMFPlone/issues/3713).
  [maurits] #3713
- Updated metadata version to 6012.  [maurits] #6012


## 6.0.0 (2022-12-12)


### Bug fixes:

- Add help label to create Plone site page for difference between Volto and ClassicUI with link to docs. [fredvd] #3072
- Change the search control panel to select types not searched instead of searchable types. This fixes an inconsistency with Volto. [danalvrz] #3694
- Update default home page for installers for Plone 6 final release. [stevepiercy] #3700
- Updated metadata version to 6011.  [maurits] #6011


## 6.0.0rc2 (2022-12-05)

### Bug fixes:


- Fix duplicated ``<article id="content">`` in login form.
  [petschki] (#3680)
- Fix caching of rendered resources.
  [petschki] (#3683)
- Update package metadata in pypi.
  [ericof] (#3687)
- Updated metadata version to 6010.  [maurits] (#6010)


## 6.0.0rc1 (2022-11-18)

### Bug fixes:


- Don't create news, events, and users folders for Volto sites. [davisagli] (#3628)
- Fix password used in a test. [davisagli] (#3653)
- Bootstrap fix for numbering `.list-group-numbered`.
  See suggestions here https://github.com/twbs/bootstrap/issues/37345
  [petschki] (#3661)
- Fix 'KeyError: file' in browser tests on Python 3.11.
  [maurits] (#3663)
- Updated metadata version to 6009.  [maurits] (#6009)


## 6.0.0b3 (2022-10-04)

### Bug fixes:


- Deprecate the portal_properties tool, remove obsolete code (#125)
- Require Python 3.8 or higher.  [maurits] (#3635)
- Actually load theme-specified styles CSS in TinyMCE. [Rudd-O] (#3638)
- Minor visual fixes in admin UI [jensens] (#3640)
- Fix aliased helpers
  [ale-rt] (#3641)
- Fix tests to work with longer minimum password length. [davisagli] (#3646)
- Improve tinymce table settings [MrTango] (#3650)
- Make add classic Plone site button better visible [MrTango] (#3651)
- Updated metadata version to 6008.  [maurits] (#6008)


## 6.0.0b2 (2022-09-10)

### Breaking changes:


- Officially drop Python 3.7 support and add 3.10 support.
  Currently everything still work in 3.7, all tests pass, but beta 2 is the last release where this is the case.
  See discussion in `this issue <https://github.com/plone/Products.CMFPlone/issues/3635>`_ and especially `this community poll <https://community.plone.org/t/plone-6-0-drop-support-for-python-3-7-and-3-8/15549>`_.
  [maurits] (#3635)


### Bug Fixes:


- Moved CSFR patches addressing CMFPlone itself to decorators.
  [jensens] (3614-2)
- Fixed an issue that prevented the user to select the preferred timezone (#1290)
- Fixed adding control panel action via ZMI.
  [maurits] (#1959)
- Changed 'Powered by' text
  [rohnsha0] (#3382)
- Fix active tab in ``@@test-rendering-icons``.
  [petschki] (#3475)
- Do not create title tag for svg icons when tag_alt is not given.
  [agitator] (#3536)
- Fixed all known instances of plone.com in plone/Products.CMFPlone
  [rohnsha0] (#3568)
- Allow access to the macros of the main_template, also from skin templates.
  [maurits] (#3581)
- Robot tests: be more specific when clicking some elements.
  [maurits] (#3582)
- Set portal title in registry when creating a new Plone site
  [erral] (#3584)
- Change test to make sure e-mail is sent in utf-8
  [erral] (#3587)
- Fixed 'Site Setup' link appearing on various parts of Control Panel
  [rohnsha0] (#3599)
- Fixed Inconsistent font issues in Control Panel
  [rohnsha0] (#3600)
- Fix visual issue with long action name in @@actions-controlpanel.
  [petschki] (#3601)
- Fixed an error where Main Template (line: 42) referenced plone.com instead of plone.org
  [rohnsha0] (#3605)
- In traversal.py remove a Zope 4 BBB code, add a comment about bundle traverser and apply black.isort on the file.
  [jensens] (#3609)
- Suppress warning of intentional deprecated import for BBB.
  [jensens] (#3610)
- Use plone.base and reduce deprecation warnings.
  In utils remove functions already moved to plone.base and add deferred import with message.
  Deprecate correct, where prior only comments or old logging.
  Some black/isort where touched.
  [jensens] (#3614)
- Move utils.getQuality and utils.getAllowedSizes to plone.namedfile.utils.
  This helps untangling circular dependencies.
  [jensens] (#3615)
- Do not use deprecated calls in actions expressions.
  ActionsTool and PloneBasetool got an code style overhaul.
  [jensens] (#3616)
- Updated metadata version to 6007.
  [maurits] (#6007)


## 6.0.0b1 (2022-07-23)

### Breaking changes:


- Removed our expressions patch.
  This was a patch to avoid some too strict checks by Zope / Products.PageTemplates.
  But in Plone 6 it should be fine to be stricter.
  The ``STRICT_TRAVERSE_CHECK`` environment variable is no longer read.
  [maurits] (#3567)


### New features:


- Initially open accordions in resource registry. Hide via JS when no errors occur.
  [petschki] (#3560)
- Resource bundle dependency on multiple comma separated names.
  [petschki] (#3570)


### Bug Fixes:


- Reduce dependencies in setup.py here, when already fulfilled in the packages where in use.
  [jensens] (#3572)
- Fix more plone.base related deprecation warnings.
  [jensens] (#3573)
- Fix adding/renaming resources TTW.
  [petschki] (#3574)
- More i18n fixes
  [erral] (#3575)
- Updated metadata version to 6006.
  [maurits] (#6006)


## 6.0.0a6 (2022-06-27)

### Bug Fixes:


- Remove the use of f-strings for translations
  [erral] (#3564)
- Fix several i18n bugs
  [erral] (#3565)
- Fix tests for `image_scale` download url update.
  [petschki] (#3566)


## 6.0.0a5 (2022-06-24)

### Breaking changes:


- Remove Archetypes specific ``isIDAutoGenerated`` helper.
  This was dead code not used anywhere in Plone 6.
  [jensens] (#3487)
- ``PloneFolder`` was once used with early Archetypes.
  This code is dead now and got removed.
  [jensens] (#3492)
- ``DublinCore.py`` was once used with Archetypes.
  This code is dead now and got removed.
  [jensens] (#3493)
- Move discussion Key to ``plone.app.discussion``.
  [jensens] (#3520)


### New features:


- Added customisable batch_size for redirects controlpanel
  [iulianpetchesi] (#1178)
- Add option to use TinyMCE in inline-mode.
  [pbauer] (#3465)
- Add image srcset's configuration to TinyMCE pattern settings [MrTango] (#3477)
- Add support for images in default search page.
  [agitator] (#3495)
- Enable auto include of styles to the TinyMCE formats menu. The file has to be named ``tinymce-formats.css`` and known by TinyMCE.
  [agitator] (#3510)
- Add ``image_scales`` to catalog metadata.
  [cekk, maurits] (#3521)
- Sort addons by title
  [erral] (#3523)
- Show more information of broken relations
  [pbauer] (#3527)
- Show link to the Volto-migration (``@@migrate_to_volto``) in the view ``@@plone-upgrade`` when the option is available.
  [pbauer] (#3528)
- SVG image as default Plone logo.
  [petschki] (#3558)


### Bug Fixes:


- Make compatible with robotframework 3-5.
  [maurits] (#5)
- Explicitly include zcml of more packages.
  Reorder the zcml loading.
  Require ``plone.resource``.
  [maurits] (#3188)
- Remove date range search fix, which was done in Products.ZCatalog.
  [wesleybl] (#3432)
- fix `@@iconresolver` to resolve names with "/" correctly (eg. "contenttype/document")
  [petschki] (#3500)
- Bugfix: Resource viewlet cache took not enough factors into account (like base url).
  [jnsens] (#3503)
- Moved ``recently_modified`` and ``recently_published`` skin templates to browser views.
  [maurits] (#3515)
- Fix for quoted search terms
  [petschki] (#3517)
- Fix robot tests for updated toolbar
  [petschki] (#3522)
- Fix rendering viewlet.resourceregistries.js when there are missing resources.
  [petschki] (#3533)
- Fix tests for updated module federation bundles.
  [thet] (#3539)
- Remove modal from login and join action.
  [agitator] (#3555)
- Fix reporting of exceptions in Products.CMFPlone.factory.addPloneSite.
  [davisagli] (#3561)
- Updated metadata version to 6005.
  [maurits] (#6005)


## 6.0.0a4 (2022-04-08)

### Breaking changes:


- PLIP 3211:

  - Remove RequireJS.
  - Remove default resource jQuery. It is added to the global namespace via the bundle.
  - Remove support for conditional comments in script and style tags.
    It's not supported since IE10.
    See: https://en.wikipedia.org/wiki/Conditional_comment

  [MrTango, thet] (#3247)
- Remove dependency on mockup. Mockup is now a npm package only and as such a dependency of plone.staticresources.
  [thet] (#3247)
- New resource registry to simplify CSS/JS registration.

  - Completely (almost) rewritten ResourceRegistry based on the "webresource" project.
  - removed >1600LOC.
  - Sane dependency resolution using "webresource".
  - Only "bundles" are registered - support of "resources" and "bundle resources" is removed.
  - Some of the old bundle registry properties are deprecated and unused.
  - Removed TTW compilation of bundles via r.js and less.js.
  - Property ``merge_with`` is no longer needed in HTTP/2 times and merging here unsupported.
  - Unique key for delivery is based on hash of bundle file, ``last_compilation`` property is deprecated.
  - A new traverser ensures uniqueness.
  - Other related bundle properties are also deprecated.
  - Comes with new, server side generated control panel.

  [jensens] (#3325)
- Remove ``deprecated.zcml`` and ``meta-bbb.zcml``.
  [jensens, pbauer] (#3485)


### New features:


- PLIP #3279: Implement modern images scales. Add huge (1600px), great (1200px), larger (1000px), teaser (600px). Amend preview and mini (remove height constraint).
  [tisto] (#3279)
- Add TinyMCE template plugin to the plugins vocabulary [MrTango] (#3351)
- Implement `PLIP 3395 <https://github.com/plone/Products.CMFPlone/issue/3395>`_.
  Moves all interfaces, whole defaultpage, i18nl10, batch, permissions and parts of utils to ``plone.base``.
  For all imports are in place with deprecation warnings.
  Along with this a bunch of long deprecated functions, imports and similar in above packages were removed.
  [jensens] (#3395)
- Add TinyMCE alignment classes, to avoid style usage [MrTango] (#3440)
- Compatibility with z3c.form >= 4
  [petschki] (#3459)
- Added support for images in liveSearch results.
  [agitator] (#3489)


### Bug Fixes:


- Fixed evaluating expressions on resources, and especially loading ``plone.session`` resources.
  Fixes `plone.session issue 23 <https://github.com/plone/plone.session/issues/23>`_.
  [maurits] (#23)
- MigrationTool: use more standard ``listUpgrades`` code from GenericSetup 2.2.0.
  I ported our special logic there.
  [maurits] (#220)
- Handle /favicon.ico accesses on Plone sites. (#282)
- Fixed tests when run with ``zope.component`` 5+.
  [maurits] (#500)
- Remove Configlets, Change Member Password and Member Prefs not needed in Overview Controlpanel
  both Views available via User Control Panel

  the deleton of "Change Member Password" Configlet remove also the issue #3031
  [1letter] (#3031)
- Removed no longer used ``password_form.pt`` and ``plone_change_password.py``.
  No longer register now empty skin layers ``plone_prefs`` and ``plone_form_scripts``.
  [maurits] (#3240)
- Fix TinyMCE configuration JSON serialization and cast entity_encoding to a list. (#3247)
- Make author template barceloneta/bs5 ready. Add some CSS classes to Markup.
  [1letter] (#3290)
- Use behavior-names instead of python-paths in types-controlpanel
  [pbauer] (#3294)
- Fix broken link in the RelationsInspectControlpanel
  prepend absolute portal url to links
  add RelationsControlPanelFunctionalTest
  [1letter] (#3322)
- Fix missing closing BODY tag in insufficient_privileges.pt
  [1letter] (#3374)
- Reorganize viewlets after removing the plone.header viewlet in plone.app.layout
  [erral] (#3416)
- Fix ``login-help`` validation
  [petschki] (#3422)
- Fix info message (char left over) in quickinstaller template
  [laulaz] (#3430)
- Fix overview-controlpanel view for Gunicorn WSGI HTTP Server.
  [bsuttor] (#3442)
- Fix detection of initial login time [MrTango] (#3447)
- Updated the list of core profiles that are upgraded during a Plone upgrade.
  Added ``Products.PlonePAS`` and ``plone.session``, and the optional ``plone.restapi`` and ``plone.volto``.
  [maurits] (#3453)
- Remove obsolete css files previously used in tinymce.
  [pbauer] (#3463)
- Add missing i18n:translate tags
  [erral] (#3467)
- Remove obsolete combine_bundles and related code.
  [pbauer] (#3468)
- Enhanced folder_contents robot tests
  [petschki] (#3478)
- Updated metadata version to 6004.
  [maurits] (#6004)


## 6.0.0a3 (2022-01-28)

### New features:


- add a new entry in site-controlpanel to change the favicon and its MIME-type
  The favicon can be a .ico/png or SVG-file
  [talarias] (plip-barceloneta_lts_favicon)
- The @@plone view exposes the human_readable_size helper
  [ale-rt] (#3146)
- Allow ``from warnings import warn`` and ``warn("message", DeprecationWarning)`` TTW, like in Python Scripts.
  [jensens] (#3376)
- Customize breadcrumbs hook ``customize_entry`` for subclasses (like already in global navigation).
  [jensens] (#3377)


### Bug Fixes:


- Cleanup Error Log Form after Review
  [jmevissen] (#3241)
- Removed management_page_charset support from usergroup-groupdetails page.
  This is related to deprecated unicode property types, like ustring.
  Part of `issue 3305 <https://github.com/plone/Products.CMFPlone/issues/3305>`_.
  [maurits] (#3305)
- Update Controlpanel Error Log Form Layout
  Rename ControlPanel Error Log Form View prefs_error_log_form -> error-log-form
  [jmevissen] (#3393)
- Use label_site_administration instead of label_site_admin in error and mail_password_form templates (#3397)
- Updated metadata version to 6003.  [maurits] (#6003)


## 6.0.0a2 (2021-12-03)

### Breaking changes:


- PLIP 3339: Replace ``z3c.autoinclude`` with ``plone.autoinclude``.
  Note: ``includeDependencies`` is no longer supported.
  [maurits, tschorr] (#3339)


### New features:


- On Zope root, create Volto site by default.
  [maurits] (#3344)


### Bug Fixes:


- Move prefs_error_log* from skins to browser views
  [jmevissen] (#3241)
- The Plone site root is cataloged (#3314)
- Fix #3323DX-Site-Root: ZMI Nav-Tree is no longer expandable.
  [jensens] (#3323)
- Fixes #3337:
  Remove dead code that won't work in Py 3 anyway if called (cmp).
  [jensens] (#3337)
- Remove DYNAMIC_CONTENT from translation files
  [erral] (#3342)
- Remove adapter for index location. [wesleybl] (#3347)
- Use document_view as default for site root.
  [agitator] (#3354)
- Add missing lxml dependency [MrTango] (#3356)
- Fixes #3352 - dependency indirection on plone.app.iterate [jensens] (#3357)
- In Portal: use security decorators
  [jensens] (#3366)
- Updated metadata version to 6002.  [maurits] (#6002)


## 6.0.0a1 (2021-10-22)

### Bug Fixes:


- Release Plone 6.0.0a1.
  No changes since previous release.
  [maurits] (#3341)


## 6.0.0a1.dev1 (2021-10-16)

### Bug Fixes:


- Use HTML5 meta charset.
  [malthe] (#2025)
- add icon_expr to view/edit action for @@iconresolver
  [petschki] (#3327)
- Set the "Show excluded items" (``show_excluded_items``) to False per default.
  Setting it to ``True`` can introduce a performance problem.
  ``False`` should be the default, also from user expectation for the ``exclude_from_nav`` setting on content items.
  No upgrade step!
  Previous behavior is just kept, unless you override it manually.
  See: #3055, first comment.
  Use this registry snippet to set it false::

      <?xml version="1.0"?>
      <registry>
        <records prefix="plone" interface="Products.CMFPlone.interfaces.controlpanel.INavigationSchema">
          <value key="show_excluded_items">False</value>
        </records>
      </registry>

  Fixes: #3035
  [thet] (#3329)
- Remove typo in ajax_main_template
  [petschki] (#3333)
- Fix some template issues to have properly translated messages (#3334)
- Updated metadata version to 6001.
  [maurits] (#6001)


## 6.0.0a1.dev0 (2021-09-15)

### Breaking changes:


- Removed our CMFQuickInstallerTool code completely.
  See `PLIP 1775 <https://github.com/plone/Products.CMFPlone/issues/1775>`_.
  [maurits] (#1775)
- Use Dexterity for the Plone Site root object.
  This is `PLIP 2454 <https://github.com/plone/Products.CMFPlone/issues/2454>`_.
  [jaroel, ale-rt] (#2454)
- Removed dependency on ``Products.TemporaryFolder``.
  Note: in your ``plone.recipe.zope2instance`` buildout part, you must set ``zodb-temporary-storage = off``,
  otherwise you get errors when starting Plone.
  See `issue 2957 <https://github.com/plone/Products.CMFPlone/issues/2957>`_.
  [maurits] (#2957)
- A part of "Drop Python 2 Support for Plone 6" #2812:
  Reflect dropping of Python 2 support in setup.py.
  Bump version to 6.0
  [jensens] (#3041)
- Removed ``folder_publish.cpy`` script.
  Replaced with folder_publish browser view in ``plone.app.content``.
  Removed deprecated transitionObjectsByPaths.
  [maurits] (#3057)
- Removed Products.CMFFormController dependency.
  [maurits] (#3057)
- Removed ``content_status_modify.cpy`` script and its validator ``validate_content_status_modify.vpy``.
  Replaced with ``content_status_modify`` browser view in ``plone.app.content``.
  [maurits] (#3057)
- Barceloneta LTS theming (#3061)
- Remove six at all places where used. [jensens] (#3183)
- Remove ``portal_utf8`` and it twin ``utf8_portal`` from ``utils`` and ``PloneTool`` since its never used nowhere. [jensens] (#3183)
- Remove `meta_type` index and metadata from catalog.
  Both were unused in Plone core and rarely used in addons.
  [jensens] (#3208)
- Plone 6 with markup update for Bootstrap.
  Extensive overhaul of Plone ui elements based on Bootstrap components.
  Introduction of icon resolver with use of icon_epr definitions.
  [1letter, agitator, ale-rt, balavec, ericof, erral, frapell, fredvd, fulv, gomez, jensens, krissik,
  mauritsvanrees,  mrtango, nilshofer, petschki, santonelli, thet, thomasmassmann, tkimngyuen,
  tschorr] (#3249)


### New features:


- Custom date format strings from registry can be in the ``${}`` format as in the locales files.
  If there's a day or month name used, this will be translated.
  For bbb the classic strftime ``%`` strings are still behaving like before.
  [jensens] (#3084)
- Add icon resolver to return url or tag for given icon.
  [santonelli] (#3192)
- Include a controlpanel to inspect and rebuild relations.
  [pbauer] (#3231)
- Add PLONE60MARKER (and PLONE52MARKER) Python marker
  [sneridagh] (#3257)
- Protect @@historyview with Modify portal content permission. Fixes #3297
  [pbauer] (#3297)


### Bug Fixes:


- Add ``plone.app.caching`` to the list of add-ons that is upgraded when upgrading Plone.
  [maurits] (#82)
- Change control panel item sorting and sort them by title
  [erral] (#721)
- No longer doubly undo a response Content-Type change when combining bundles.
  [maurits] (#1924)
- Removed dependency on Products.Sessions.
  It is still pulled in by Products.PluggableAuthService though.
  See also `CMFPlacefulWorkflow issue 35 <https://github.com/plone/Products.CMFPlacefulWorkflow/issues/35>`_.
  [maurits] (#2957)
- Fix issue with @@search view when filtering by creation date
  [frapell] (#3007)
- Merge Hotfix20200121: isURLInPortal could be tricked into accepting malicious links. (#3021)
- Merge Hotfix20200121 Check of the strength of password could be skipped. (#3021)
- Improve tests for the workflow tool method listWFStatesByTitle (#3032)
- A default WSGI configuration requires Paste which is only installed with the Zope[wsgi] extra..
  [tschorr] (#3039)
- Fixed deprecation warning for zope.site.hooks.
  [maurits] (#3130)
- Fixed use of own ``utils.isDefaultPage``, which should be ``defaultpage.check_default_page_via_view``.
  [maurits] (#3130)
- Fixed invalid escape sequences in regular expressions.
  [maurits] (#3130)
- PloneBatch: define ``__bool__`` as copy of ``__nonzero__``.
  Python 3 calls ``__bool__`` when doing ``bool(batch)``.
  [maurits] (#3175)
- No longer consider calling ``len(batch)`` as deprecated.
  The deprecation warning is unvoidable with current ``Products.PageTemplates`` code.
  Fixes `issue 3176 <https://github.com/plone/Products.CMFPlone/issues/3176>`_.
  maurits (#3176)
- Fix tests with Products.MailHost 4.10.
  [maurits] (#3178)
- Applied: `find . -name "*.py" |grep -v skins|xargs pyupgrade --py36-plus --py3-only`.
  This auto-rewrites Python 2.7 specific syntax and code to Python 3.6+.
  [jensens] (#3185)
- Robot tests: Do not use jQuery.size() but use ``.length`` instead.
  ``.size()`` is deprecated since 1.8.
  [thet] (#3195)
- Remove traces of Archetypes
  [pbauer] (#3214)
- Fix problem to remove username and password from email settings if there was already one set.
  [jensens] (#3224)
- Fix migration when we have broken objects in the app root (e.g. the temp_folder) (#3245)
- Fixed tests in combination with Products.PluggableAuthService 2.6.0.
  [maurits] (#3251)
- Fix closing curly brace in search.pt template.
  [balavec] (#3252)
- Add the remote code execution fix from the `Products.PloneHotfix20210518 expressions patch <https://plone.org/security/hotfix/20210518/remote-code-execution-via-traversal-in-expressions>`_.
  We need this because Zope 4.6.2 is too strict for us.
  [maurits] (#3274)
- Removed the docstring from various methods to avoid making them available via a url.
  From the `Products.PloneHotfix20210518 reflected XSS fix <https://plone.org/security/hotfix/20210518/reflected-xss-in-various-spots>`_.
  [maurits] (#3274)
- Remove unused imports. [jensens] (#3299)
- Fix TypeError when adding a portlet. [daggelpop] (#3303)
- The portal catalog will not try to index itself anymore [ale-rt] (#3312)
