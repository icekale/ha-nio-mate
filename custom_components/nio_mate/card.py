"""Brings the card along, so that there is nothing else to install.

The card has to be a dashboard resource. Modules added with `add_extra_js_url` run before the
frontend has replaced the browser's registry of elements, and a card that wins that race is not
found afterwards ("Configuration error" until the page is loaded again).
"""

from __future__ import annotations

import asyncio
import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.core import HomeAssistant
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN

FILE = Path(__file__).parent / "www" / "nio-mate-card.js"
ADDRESS = "/nio_mate/nio-mate-card.js"


@dataclass
class Card:
    """What dashboards load. Servers added at the same moment must not list it twice."""

    url: str
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


CARD: HassKey[Card] = HassKey(f"{DOMAIN}_card")


def _resources(hass: HomeAssistant) -> ResourceStorageCollection | None:
    """Return the list of resources; None when it is written in YAML and not ours to change."""
    resources = getattr(hass.data.get("lovelace"), "resources", None)
    return resources if isinstance(resources, ResourceStorageCollection) else None


def _ours(resources: ResourceStorageCollection) -> list[dict]:
    return [
        item for item in resources.async_items() if item["url"].split("?")[0] == ADDRESS
    ]


async def async_serve_card(hass: HomeAssistant) -> None:
    """Answer for the file, once while Home Assistant runs."""
    content = await hass.async_add_executor_job(FILE.read_bytes)
    # Browsers keep the file for a month, so each version needs an address of its own.
    hass.data[CARD] = Card(f"{ADDRESS}?v={hashlib.sha256(content).hexdigest()[:8]}")
    await hass.http.async_register_static_paths(
        [StaticPathConfig(ADDRESS, str(FILE), cache_headers=True)]
    )


async def async_add_card(hass: HomeAssistant) -> None:
    """Have every dashboard load the card in this version."""
    card = hass.data[CARD]
    if (resources := _resources(hass)) is None:
        add_extra_js_url(hass, card.url)
        return
    async with card.lock:
        await resources.async_get_info()  # Loads them if nobody has yet.
        item = {"res_type": "module", "url": card.url}
        present, *extra = _ours(resources) or [None]
        if present is None:
            await resources.async_create_item(item)
        elif present["url"] != card.url:
            await resources.async_update_item(present["id"], item)
        for other in extra:
            await resources.async_delete_item(other["id"])


async def async_remove_card(hass: HomeAssistant) -> None:
    """Leave no address behind that answers nothing."""
    if (resources := _resources(hass)) is None:
        return
    async with hass.data[CARD].lock:
        await resources.async_get_info()
        for item in _ours(resources):
            await resources.async_delete_item(item["id"])
