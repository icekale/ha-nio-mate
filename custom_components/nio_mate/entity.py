"""What all entities of a car share."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from homeassistant.core import callback
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Car
from .coordinator import NioMateCoordinator, NioMateEntry


@dataclass(frozen=True, kw_only=True)
class Reading(EntityDescription):
    """One reading. The keys are those of the MQTT entities, so that the card knows both."""

    # Where it is in the answer, such as "doors.hood".
    path: str
    # Not every car has it, so the entity only appears with the first reading.
    optional: bool = False

    def of(self, car: Car) -> Any:
        """Return the reading; None when the car does not say."""
        value: Any = car
        for step in self.path.split("."):
            value = value.get(step) if isinstance(value, dict) else None
        return value


class NioMateEntity(CoordinatorEntity[NioMateCoordinator]):
    """One reading of one car."""

    _attr_has_entity_name = True
    entity_description: Reading

    def __init__(
        self, coordinator: NioMateCoordinator, car_id: str, description: Reading
    ) -> None:
        """Set up for a car the server has just told about."""
        super().__init__(coordinator)
        self.car_id = car_id
        self.entity_description = description
        self._attr_translation_key = description.key
        self._attr_unique_id = f"{car_id}_{description.key}"
        self._attr_device_info = coordinator.device_info(coordinator.data[car_id])

    @property
    def available(self) -> bool:
        """A car that has left the account is not there any more."""
        return super().available and self.car_id in self.coordinator.data

    @property
    def reading(self) -> Any:
        """Return what the car last said."""
        return self.entity_description.of(self.coordinator.data.get(self.car_id, {}))


@callback
def add_entities[DescriptionT: Reading](
    entry: NioMateEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    descriptions: Iterable[DescriptionT],
    entity: Callable[[NioMateCoordinator, str, DescriptionT], NioMateEntity],
) -> None:
    """Add the entities of every car, also of those and with those readings that come later."""
    coordinator = entry.runtime_data
    descriptions = tuple(descriptions)
    added: set[tuple[str, str]] = set()

    @callback
    def look() -> None:
        new = []
        for car_id, car in coordinator.data.items():
            for description in descriptions:
                if (car_id, description.key) in added:
                    continue
                if description.optional and description.of(car) is None:
                    continue
                added.add((car_id, description.key))
                new.append(entity(coordinator, car_id, description))
        if new:
            async_add_entities(new)

    look()
    entry.async_on_unload(coordinator.async_add_listener(look))
