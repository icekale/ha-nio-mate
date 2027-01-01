"""Puts the cars on the map."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NioMateCoordinator, NioMateEntry
from .entity import NioMateEntity, Reading, add_entities

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class CarPlace(Reading):
    """Where the car is, already in the coordinates Home Assistant uses."""


# The owner can keep the position to NIO Mate, and then there is no tracker.
PLACES = (CarPlace(key="location", path="latitude", optional=True),)


class NioMateTracker(NioMateEntity, TrackerEntity):
    """A car on the map."""

    _attr_source_type = SourceType.GPS

    def __init__(
        self, coordinator: NioMateCoordinator, car_id: str, description: CarPlace
    ) -> None:
        """Start where the car is now."""
        super().__init__(coordinator, car_id, description)
        self._place()

    def _place(self) -> None:
        car = self.coordinator.data.get(self.car_id, {})
        self._attr_latitude = car.get("latitude")
        self._attr_longitude = car.get("longitude")

    @callback
    def _handle_coordinator_update(self) -> None:
        self._place()
        super()._handle_coordinator_update()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NioMateEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a tracker for every car that says where it is."""
    add_entities(entry, async_add_entities, PLACES, NioMateTracker)
