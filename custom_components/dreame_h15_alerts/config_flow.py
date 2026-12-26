"""Select the existing H15 Pro entry."""
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow
from . import DOMAIN, MODEL, SOURCE


class H15Flow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        sources = {e.entry_id: e.title for e in self.hass.config_entries.async_entries(SOURCE)
                   if getattr(getattr(e, "runtime_data", None), "model", None) == MODEL}
        if not sources:
            return self.async_abort(reason="no_source")
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=vol.Schema({
                vol.Required("source", default=next(iter(sources))): vol.In(sources)}))
        source = user_input["source"]
        if source not in sources:
            return self.async_abort(reason="no_source")
        await self.async_set_unique_id(source)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=sources[source] + " Meldungen", data={"source": source})
