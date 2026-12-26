"""Read existing Dreame coordinator data without additional cloud access."""
from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import callback

DOMAIN = "dreame_h15_alerts"
SOURCE = "dreame_wet_dry_vacuum"
MODEL = "dreame.hold.w2448e"


async def async_setup_entry(hass, entry):
    source = hass.config_entries.async_get_entry(entry.data["source"])
    if not source or source.domain != SOURCE or source.state != ConfigEntryState.LOADED:
        raise ConfigEntryNotReady("Dreame ist noch nicht bereit")
    entry.runtime_data = source.runtime_data

    @callback
    def changed(hass, updated):
        if updated.state == ConfigEntryState.LOADED and updated.runtime_data is not entry.runtime_data:
            hass.config_entries.async_schedule_reload(entry.entry_id)

    entry.async_on_unload(source.async_on_state_change(changed))
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR])
