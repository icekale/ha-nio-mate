"""The card comes along and leaves again."""

from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nio_mate.card import ADDRESS
from custom_components.nio_mate.const import CONF_CARD_ONLY, DOMAIN


def _addresses(hass: HomeAssistant) -> list[str]:
    return [item["url"] for item in hass.data["lovelace"].resources.async_items()]


async def test_dashboards_load_the_card(
    hass: HomeAssistant,
    answer: Callable[..., None],
    car: dict[str, Any],
    entry: MockConfigEntry,
    hass_client: Any,
) -> None:
    """One resource, with an address for this version, next to those of others."""
    assert await async_setup_component(hass, "lovelace", {})
    resources = hass.data["lovelace"].resources
    await resources.async_create_item({"res_type": "module", "url": "/local/other.js"})
    for old in ("1", "2"):
        await resources.async_create_item(
            {"res_type": "module", "url": f"{ADDRESS}?v={old}"}
        )
    answer(car)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    other, ours = _addresses(hass)
    assert other == "/local/other.js"
    assert ours.startswith(f"{ADDRESS}?v=") and ours[-2:] not in ("=1", "=2")
    client = await hass_client()
    served = await client.get(ours)
    assert served.status == 200
    assert "nio-mate-card" in await served.text()

    card_only = MockConfigEntry(domain=DOMAIN, data={CONF_CARD_ONLY: True})
    card_only.add_to_hass(hass)
    assert await hass.config_entries.async_setup(card_only.entry_id)
    await hass.config_entries.async_remove(entry.entry_id)
    assert _addresses(hass) == [other, ours], "still needed"
    await hass.config_entries.async_remove(card_only.entry_id)
    assert _addresses(hass) == [other]


async def test_added_again_without_a_restart(hass: HomeAssistant) -> None:
    """Also by two entries at the same moment, which list it once."""
    assert await async_setup_component(hass, "lovelace", {})
    entries = [
        MockConfigEntry(domain=DOMAIN, data={CONF_CARD_ONLY: True}) for _ in range(3)
    ]
    for entry in entries:
        entry.add_to_hass(hass)
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    first = _addresses(hass)
    assert len(first) == 1
    for entry in entries:
        await hass.config_entries.async_remove(entry.entry_id)
    assert _addresses(hass) == []
    again = MockConfigEntry(domain=DOMAIN, data={CONF_CARD_ONLY: True})
    again.add_to_hass(hass)
    assert await hass.config_entries.async_setup(again.entry_id)
    assert _addresses(hass) == first


async def test_resources_written_in_yaml(hass: HomeAssistant) -> None:
    """They are not ours to change, so the page loads the card itself."""
    config = {"lovelace": {"mode": "yaml", "resources": []}}
    assert await async_setup_component(hass, "lovelace", config)
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_CARD_ONLY: True})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    urls = hass.data["frontend_extra_module_url"].urls
    assert [url.split("?")[0] for url in urls] == [ADDRESS]
