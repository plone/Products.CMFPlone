from plone.app.layout.controlpanels.registry import ControlPanelFormWrapper
from plone.app.layout.controlpanels.registry import RegistryEditForm
from plone.base import PloneMessageFactory as _
from plone.base.interfaces import ISocialMediaSchema


class SocialControlPanelForm(RegistryEditForm):
    id = "SocialControlPanel"
    label = _("Social Media Settings")
    description = _("Social media sharing settings.")
    schema = ISocialMediaSchema
    schema_prefix = "plone"


class SocialControlPanel(ControlPanelFormWrapper):
    form = SocialControlPanelForm
