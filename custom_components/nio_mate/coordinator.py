"""Keeps the last reading of every car."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import device_registry as dr, issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Car, NioMate, NioMateError, TurnedOff, WrongKey
from .const import DOMAIN, UPDATE_INTERVAL

_LOGGER = logging.getLogger(__name__)

type NioMateEntry = ConfigEntry[NioMateCoordinator]


def car_name(car: Car) -> str:
    """Return what the owner calls a car."""
    return car.get("name") or car.get("model") or f"NIO Mate {car['car_id'][:6]}"


class NioMateCoordinator(DataUpdateCoordinator[dict[str, Car]]):
    """Asks the server for all cars at once."""

    config_entry: NioMateEntry

    def __init__(self, hass: HomeAssistant, entry: NioMateEntry) -> None:
        """Set up for the server of this entry."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.server = NioMate(
            async_get_clientsession(hass),
            entry.data[CONF_URL],
            entry.data[CONF_API_KEY],
        )

    def device_info(self, car: Car) -> DeviceInfo:
        """Describe the car to Home Assistant."""
        return DeviceInfo(
            identifiers={(DOMAIN, car["car_id"])},
            name=car_name(car),
            manufacturer="NIO",
            model=car.get("model"),
            sw_version=car.get("software_version"),
            configuration_url=self.server.url,
        )

    async def _async_update_data(self) -> dict[str, Car]:
        try:
            cars = await self.server.cars()
        except (TurnedOff, WrongKey) as err:
            # Either way it takes a new key from the owner.
            raise ConfigEntryAuthFailed(
                translation_domain=DOMAIN, translation_key=err.key
            ) from err
        except NioMateError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key=err.key,
                translation_placeholders={"error": str(err)},
            ) from err
        self._describe(cars)
        self._tell_about_logins(cars)
        return cars

    def _describe(self, cars: dict[str, Car]) -> None:
        """Pass on a new name or new software; the entities only say it when they are added."""
        devices = dr.async_get(self.hass)
        for car_id, car in cars.items():
            before = (self.data or {}).get(car_id)
            fields = ("name", "model", "software_version")
            if before and any(before.get(field) != car.get(field) for field in fields):
                devices.async_get_or_create(
                    config_entry_id=self.config_entry.entry_id, **self.device_info(car)
                )

    def _tell_about_logins(self, cars: dict[str, Car]) -> None:
        """Only the owner can sign in to NIO again, and only in NIO Mate."""
        issue = f"login_ended_{self.config_entry.entry_id}"
        ended = [
            car_name(car) for car in cars.values() if car.get("stopped") == "login"
        ]
        if not ended:
            ir.async_delete_issue(self.hass, DOMAIN, issue)
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            issue,
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="login_ended",
            translation_placeholders={"cars": ", ".join(ended)},
            learn_more_url=self.server.url,
        )
