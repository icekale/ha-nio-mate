"""Numbers, times and names."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfLength,
    UnitOfPower,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import NioMateEntry
from .entity import NioMateEntity, Reading, add_entities

PARALLEL_UPDATES = 0

MEASUREMENT = SensorStateClass.MEASUREMENT
DIAGNOSTIC = EntityCategory.DIAGNOSTIC


@dataclass(frozen=True, kw_only=True)
class CarSensor(Reading, SensorEntityDescription):
    """A reading that is not just on or off."""


def _percent(key: str, path: str, **more: object) -> CarSensor:
    return CarSensor(
        key=key,
        path=path,
        native_unit_of_measurement=PERCENTAGE,
        state_class=MEASUREMENT,
        suggested_display_precision=0,
        **more,
    )


def _distance(key: str, path: str, state_class: SensorStateClass) -> CarSensor:
    return CarSensor(
        key=key,
        path=path,
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=state_class,
        suggested_display_precision=0,
    )


def _temperature(key: str, path: str, **more: object) -> CarSensor:
    return CarSensor(
        key=key,
        path=path,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=MEASUREMENT,
        **more,
    )


def _time(key: str, path: str, **more: object) -> CarSensor:
    return CarSensor(
        key=key, path=path, device_class=SensorDeviceClass.TIMESTAMP, **more
    )


BATTERY = SensorDeviceClass.BATTERY
CORNERS = ("front_left", "front_right", "rear_left", "rear_right")

SENSORS: tuple[CarSensor, ...] = (
    _percent("soc", "soc", device_class=BATTERY),
    _distance("range", "range_km", MEASUREMENT),
    _distance("actual_range", "actual_range_km", MEASUREMENT),
    _percent("range_achieved", "range_achieved_percent"),
    _distance("mileage", "mileage_km", SensorStateClass.TOTAL_INCREASING),
    CarSensor(
        key="state",
        path="state",
        device_class=SensorDeviceClass.ENUM,
        options=["driving", "charging", "parked", "swap"],
    ),
    _time("state_since", "state_since"),
    CarSensor(key="geofence", path="geofence.name"),
    _temperature("inside_temp", "inside_temp_c", suggested_display_precision=1),
    _temperature("outside_temp", "outside_temp_c", suggested_display_precision=1),
    CarSensor(
        key="charging_power",
        path="charging_power_w",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        suggested_unit_of_measurement=UnitOfPower.KILO_WATT,
        suggested_display_precision=1,
        state_class=MEASUREMENT,
    ),
    CarSensor(
        key="charging_voltage",
        path="charging_voltage_v",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=MEASUREMENT,
    ),
    CarSensor(
        key="charging_current",
        path="charging_current_a",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=MEASUREMENT,
    ),
    CarSensor(
        key="charge_minutes_left",
        path="charge_minutes_left",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=MEASUREMENT,
    ),
    _time("charge_full_at", "charge_full_at"),
    _percent("charge_limit", "charge_limit_soc"),
    CarSensor(
        key="charge_energy_added",
        path="charge_energy_added_kwh",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
    ),
    *(
        CarSensor(
            key=f"tyre_{corner}",
            path=f"tyre_bar.{corner}",
            device_class=SensorDeviceClass.PRESSURE,
            native_unit_of_measurement=UnitOfPressure.BAR,
            state_class=MEASUREMENT,
            suggested_display_precision=1,
            optional=True,
        )
        for corner in CORNERS
    ),
    *(
        _temperature(
            f"tyre_temp_{corner}",
            f"tyre_temp_c.{corner}",
            suggested_display_precision=0,
            optional=True,
        )
        for corner in CORNERS
    ),
    _time("sampled_at", "sampled_at", entity_category=DIAGNOSTIC),
    *(
        _percent(
            f"lv_battery_{end}",
            f"lv_battery_{end}_soc",
            device_class=BATTERY,
            entity_category=DIAGNOSTIC,
            optional=True,
        )
        for end in ("front", "rear")
    ),
    CarSensor(
        key="software_version", path="software_version", entity_category=DIAGNOSTIC
    ),
    _percent("update_download", "fota.download_percent", entity_category=DIAGNOSTIC),
    _percent("update_install", "fota.install_percent", entity_category=DIAGNOSTIC),
)


class NioMateSensor(NioMateEntity, SensorEntity):
    """A reading that is not just on or off."""

    entity_description: CarSensor

    @property
    def native_value(self) -> StateType | datetime:
        """Return the reading; times come in milliseconds."""
        value = self.reading
        if value is not None and self.device_class is SensorDeviceClass.TIMESTAMP:
            return datetime.fromtimestamp(value / 1000, UTC)
        return value


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NioMateEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors of every car."""
    add_entities(entry, async_add_entities, SENSORS, NioMateSensor)
