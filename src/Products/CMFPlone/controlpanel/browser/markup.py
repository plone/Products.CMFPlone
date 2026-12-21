from plone.app.layout.controlpanels.registry import ControlPanelFormWrapper
from plone.app.layout.controlpanels.registry import RegistryEditForm
from plone.base import PloneMessageFactory as _
from plone.base.interfaces import IMarkupSchema
from z3c.form.browser.checkbox import CheckBoxFieldWidget


class MarkupControlPanelForm(RegistryEditForm):
    id = "MarkupControlPanel"
    label = _("Markup Settings")
    schema = IMarkupSchema
    schema_prefix = "plone"

    def updateFields(self):
        super().updateFields()
        self.fields["allowed_types"].widgetFactory = CheckBoxFieldWidget


class MarkupControlPanel(ControlPanelFormWrapper):
    form = MarkupControlPanelForm
