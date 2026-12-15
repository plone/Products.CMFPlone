Check permissions in `plone_utils.deleteObjectsByPaths` and `plone_utils.renameObjectsByPaths`: they now only act on content inside the site on which the current user has the `Delete objects` or `Modify portal content` permission.
These methods and `plone_utils.acquireLocalRoles` can no longer be called through the web: they are only meant to be called from Python code.  @mamico
