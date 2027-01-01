"""NIO, ONVO and Firefly cars from your own NIO Mate server."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, issue_registry as ir
from homeassistant.helpers.device_registry import DeviceEntry
from homeassistant.helpers.typing import ConfigType

from .card import async_add_card, async_remove_card, async_serve_card
from .const import CONF_CARD_ONLY, DOMAIN
from .coordinator import NioMateCoordinator, NioMateEntry

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.DEVICE_TRACKER,
    Platform.IMAGE,
    Platform.SENSOR,
]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the card, whichever way the cars arrive."""
    await async_serve_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: NioMateEntry) -> bool:
    """Read the cars of one server."""
    await async_add_card(hass)
    if entry.data.get(CONF_CARD_ONLY):
        return True
    coordinator = NioMateCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: NioMateEntry) -> bool:
    """Stop reading."""
    if entry.data.get(CONF_CARD_ONLY):
        return True
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: NioMateEntry) -> None:
    """Take back what was said about this server, and the card with the last one."""
    ir.async_delete_issue(hass, DOMAIN, f"login_ended_{entry.entry_id}")
    if not hass.config_entries.async_entries(DOMAIN):
        await async_remove_card(hass)


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: NioMateEntry, device: DeviceEntry
) -> bool:
    """Let a car that has left the account be deleted by hand.

    Never on its own: signing out of NIO Mate for a moment would take names and areas along.
    """
    return not any(
        domain == DOMAIN and car_id in entry.runtime_data.data
        for domain, car_id in device.identifiers
    )
