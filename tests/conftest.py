"""A server with two cars, and what it answers."""

from collections.abc import Callable, Iterator
from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.util.json import json_loads_object
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.nio_mate.const import DOMAIN

SERVER = "http://192.168.1.10:17861"
KEY = "nm_0123"
CARS = f"{SERVER}/home-assistant/cars"
# The same example the server and its MQTT entities are tested with.
CAR = json_loads_object((Path(__file__).parent / "fixtures" / "car.json").read_text())
CAR_ID = CAR["car_id"]


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations: None) -> None:
    """Load this integration."""


@pytest.fixture
def car() -> dict[str, Any]:
    """Return a car that can be changed."""
    return deepcopy(CAR) | {"stopped": None}


@pytest.fixture
def answer(aioclient_mock: AiohttpClientMocker) -> Callable[..., None]:
    """Have the server answer with these cars, or with something else."""

    def _answer(*cars: dict[str, Any], **other: Any) -> None:
        aioclient_mock.clear_requests()
        body = {"schema_version": 1, "app_version": "2.15.0", "cars": list(cars)}
        given = {"json": body} | other
        kind = "application/json" if "json" in given else "text/html"
        if other:
            given.pop("json", None) if "json" not in other else None
        aioclient_mock.get(CARS, headers={"Content-Type": kind}, **given)

    return _answer


@pytest.fixture
def entry(hass: HomeAssistant) -> Iterator[MockConfigEntry]:
    """Return an entry for the server."""
    entry = MockConfigEntry(
        domain=DOMAIN, title="NIO Mate", data={CONF_URL: SERVER, CONF_API_KEY: KEY}
    )
    entry.add_to_hass(hass)
    return entry
