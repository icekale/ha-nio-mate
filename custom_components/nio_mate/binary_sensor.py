"""Readings that are on or off."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass as Kind,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NioMateEntry
from .entity import NioMateEntity, Reading, add_entities

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class CarFlag(Reading, BinarySensorEntityDescription):
    """A reading that is on or off; `test` is only asked when the car said something."""

    test: Callable[[Any], bool] = bool


def _diagnostic(key: str, path: str, kind: Kind, **more: Any) -> CarFlag:
    category = EntityCategory.DIAGNOSTIC
    return CarFlag(
        key=key, path=path, device_class=kind, entity_category=category, **more
    )


SIDES = ("front_left", "front_right", "rear_left", "rear_right")

FLAGS: tuple[CarFlag, ...] = (
    # Home Assistant reads "on" of this class as unlocked.
    CarFlag(
        key="locked",
        path="locked",
        device_class=Kind.LOCK,
        test=lambda locked: not locked,
    ),
    CarFlag(
        key="charging",
        path="state",
        device_class=Kind.BATTERY_CHARGING,
        test=lambda state: state == "charging",
    ),
    CarFlag(key="doors_open", path="open_doors", device_class=Kind.DOOR),
    CarFlag(key="windows_open", path="open_windows", device_class=Kind.WINDOW),
    *(
        CarFlag(key=f"door_{side}", path=f"doors.{side}", device_class=Kind.DOOR)
        for side in SIDES
    ),
    CarFlag(key="hood", path="doors.hood", device_class=Kind.DOOR),
    CarFlag(key="trunk", path="doors.trunk", device_class=Kind.DOOR),
    CarFlag(key="charge_port", path="doors.charge_port", device_class=Kind.OPENING),
    *(
        CarFlag(key=f"window_{side}", path=f"windows.{side}", device_class=Kind.WINDOW)
        for side in SIDES
    ),
    CarFlag(key="sunroof", path="windows.sunroof", device_class=Kind.WINDOW),
    CarFlag(key="guard_mode", path="modes.guard", device_class=Kind.RUNNING),
    CarFlag(key="camping_mode", path="modes.camping", device_class=Kind.RUNNING),
    CarFlag(key="pet_mode", path="modes.pet", device_class=Kind.RUNNING),
    CarFlag(key="power_hold", path="modes.power_hold", device_class=Kind.RUNNING),
    CarFlag(key="climate", path="climate_on", device_class=Kind.RUNNING),
    CarFlag(
        key="battery_preheating", path="battery_preheating", device_class=Kind.RUNNING
    ),
    CarFlag(key="battery_warming", path="battery_warming", device_class=Kind.RUNNING),
    _diagnostic("update_available", "fota.status", Kind.UPDATE),
    _diagnostic("fetch_problem", "fetch.ok", Kind.PROBLEM, test=lambda ok: not ok),
    _diagnostic("connected", "connected", Kind.CONNECTIVITY),
    _diagnostic("awake", "awake", Kind.CONNECTIVITY),
)


class NioMateFlag(NioMateEntity, BinarySensorEntity):
    """A reading that is on or off."""

    entity_description: CarFlag

    @property
    def is_on(self) -> bool | None:
        """Return None when the car does not say, which is not the same as off."""
        value = self.reading
        return None if value is None else self.entity_description.test(value)


class NioMateProblem(NioMateFlag):
    """Whether the last reading failed, and why there are no more if there are none."""

    @property
    def is_on(self) -> bool | None:
        """Return True as well when the sign-in to NIO has expired."""
        return self._stopped == "login" or super().is_on

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Say why: "login" when the sign-in has expired, "paused" when the owner wants it so."""
        car = self.coordinator.data.get(self.car_id, {})
        return {
            "stopped": self._stopped,
            "error": (car.get("fetch") or {}).get("error"),
        }

    @property
    def _stopped(self) -> str | None:
        return self.coordinator.data.get(self.car_id, {}).get("stopped")


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NioMateEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add what is on or off for every car."""
    add_entities(
        entry,
        async_add_entities,
        FLAGS,
        lambda coordinator, car_id, flag: (
            NioMateProblem if flag.key == "fetch_problem" else NioMateFlag
        )(coordinator, car_id, flag),
    )
