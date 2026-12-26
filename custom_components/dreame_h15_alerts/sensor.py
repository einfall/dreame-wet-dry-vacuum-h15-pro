"""German H15 Pro status message."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from . import SOURCE


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([H15ProMessage(entry.runtime_data)])


def h15_pro_message(props):
    """Only bit 12 was confirmed on w2448e. Tank data may lag behind."""
    def code(index):
        value = props.get((4, index))
        if type(value) in (str, int) and str(value).isascii() and str(value).isdigit() and len(str(value)) <= 10:
            return int(value)
        return None

    warn, error, tank = code(1), code(2), code(6)
    parts = []
    if (error is not None and error & 4096) or (error is None and tank == 81):
        parts.append("Schmutzwasserbehälter voll – bitte leeren und reinigen")
    if error is not None and error & ~4096:
        parts.append(f"Fehlercode {error} – Dreamehome prüfen")
    if warn:
        parts.append(f"Warncode {warn} – Dreamehome prüfen")
    if parts:
        return " · ".join(parts)
    if error == warn == 0:
        return "Keine aktive Meldung"
    return None


class H15ProMessage(CoordinatorEntity, SensorEntity):
    """Read-only w2448e message from the same feed as the status sensor."""

    _attr_has_entity_name = True
    _attr_name = "Aktuelle Meldung"
    _attr_icon = "mdi:message-alert-outline"

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(identifiers={(SOURCE, str(coordinator.device_id))})
        self._attr_unique_id = f"{coordinator.device_id}_w2448e_message"

    @property
    def native_value(self):
        return h15_pro_message(self.coordinator.props)

    @property
    def extra_state_attributes(self):
        p = self.coordinator.props
        return {"warncode": p.get((4, 1)), "fehlercode": p.get((4, 2)),
                "tankstatus": p.get((4, 6))}
