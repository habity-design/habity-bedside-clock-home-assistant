"""Binary sensor platform -- charging and snooze state."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, ENTITY_CHARGING, ENTITY_SNOOZED
from .coordinator import HabityCoordinator


def _device_info(entry: ConfigEntry) -> dict:
    return {
        "identifiers": {(DOMAIN, entry.entry_id)},
        "name": "Habity",
        "manufacturer": "Habity",
        "model": "Bedside Clock",
    }


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: HabityCoordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    async_add_entities(
        [
            HabityStatusBinarySensor(
                coordinator, entry, ENTITY_CHARGING, "Charging", "charging",
                device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
            ),
            HabityStatusBinarySensor(
                coordinator, entry, ENTITY_SNOOZED, "Snoozed", "snoozed", icon="mdi:alarm-snooze",
            ),
        ]
    )


class HabityStatusBinarySensor(CoordinatorEntity, RestoreEntity, BinarySensorEntity):
    """An on/off value from the clock's status.

    Stays available while the clock sleeps on battery, showing the last known
    value (also across Home Assistant restarts), like the button sensors.
    """

    def __init__(
        self,
        coordinator: HabityCoordinator,
        entry: ConfigEntry,
        unique_suffix: str,
        name: str,
        key: str,
        device_class: BinarySensorDeviceClass | None = None,
        icon: str | None = None,
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_unique_id = f"{entry.entry_id}_{unique_suffix}"
        self._attr_name = name
        self._attr_device_class = device_class
        if icon:
            self._attr_icon = icon
        self._attr_device_info = _device_info(entry)
        self._restored: bool | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in ("on", "off"):
            self._restored = last.state == "on"

    @property
    def available(self) -> bool:
        return True

    @property
    def is_on(self) -> bool | None:
        data = self.coordinator.data
        if data is not None and self._key in data:
            value = data.get(self._key)
            return None if value is None else bool(value)
        return self._restored
