"""What can be attached to a report without giving anybody away."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant

from .const import CONF_CARD_ONLY
from .coordinator import NioMateEntry

PRIVATE = {
    CONF_API_KEY,
    CONF_URL,
    "car_id",
    "geofence",
    "latitude",
    "longitude",
    "name",
    "position_at",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: NioMateEntry
) -> dict[str, Any]:
    """Return the settings and the last readings without names and places."""
    if entry.data.get(CONF_CARD_ONLY):
        return {"entry": dict(entry.data)}
    coordinator = entry.runtime_data
    return {
        "entry": async_redact_data(dict(entry.data), PRIVATE),
        "last_update_success": coordinator.last_update_success,
        "cars": [async_redact_data(car, PRIVATE) for car in coordinator.data.values()],
    }
