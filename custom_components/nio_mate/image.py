"""The picture of each car, in its own color and with its own wheels."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import NioMateError
from .coordinator import NioMateCoordinator, NioMateEntry
from .entity import NioMateEntity, Reading, add_entities

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class CarPicture(Reading):
    """The reading is the version of the picture; None stands for that of the model."""


PICTURES = (CarPicture(key="picture", path="picture"),)


class NioMatePicture(NioMateEntity, ImageEntity):
    """A picture that goes through Home Assistant, so that it also shows away from home."""

    _attr_content_type = "image/webp"

    def __init__(
        self, coordinator: NioMateCoordinator, car_id: str, description: CarPicture
    ) -> None:
        """Nothing is loaded until somebody looks."""
        NioMateEntity.__init__(self, coordinator, car_id, description)
        ImageEntity.__init__(self, coordinator.hass)
        self._attr_image_last_updated = dt_util.utcnow()
        self._version = self.reading
        self._bytes: bytes | None = None

    async def async_image(self) -> bytes | None:
        """Return the picture, asked for once per version."""
        if self._bytes is None:
            try:
                self._bytes = await self.coordinator.server.picture(self.car_id)
            except NioMateError:
                return None
        return self._bytes

    @callback
    def _handle_coordinator_update(self) -> None:
        if self.car_id in self.coordinator.data and self.reading != self._version:
            self._version, self._bytes = self.reading, None
            self._attr_image_last_updated = dt_util.utcnow()
        super()._handle_coordinator_update()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NioMateEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the picture of every car."""
    add_entities(entry, async_add_entities, PICTURES, NioMatePicture)
