from logging import getLogger
from plone.app.layout.controlpanels.registry import ControlPanelFormWrapper
from plone.app.layout.controlpanels.registry import RegistryEditForm
from plone.base import PloneMessageFactory as _
from plone.base.interfaces.controlpanel import IImagingSchema

log = getLogger("Plone")


class ImagingControlPanelForm(RegistryEditForm):
    id = "ImagingSettings"
    label = _("Image Handling Settings")
    schema = IImagingSchema
    schema_prefix = "plone"


class ImagingControlPanel(ControlPanelFormWrapper):
    form = ImagingControlPanelForm
