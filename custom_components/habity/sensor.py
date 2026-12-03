"""Sensor platform — next alarm time + UDP-driven button/event sensors."""
from __future__ import annotations

import logging

from datetime import datetime

from homeassistant.components.sensor import RestoreSensor, SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE
from homeassistant.util import dt as dt_util
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ALARM_MODES,
    DOMAIN,
    ENTITY_ALARM_EVENT,
    ENTITY_ALARM_MODE,
    ENTITY_BATTERY,
    ENTITY_NEXT_ALARM_AT,
    ENTITY_NEXT_ALARM,
    ENTITY_SNOOZE_BTN,
    ENTITY_STOP_BTN,
    UDP_TYPE_EVENT,
    UDP_TYPE_SNOOZE_BTN,
    UDP_TYPE_STOP_BTN,
)
from .coordinator import HabityCoordinator

_LOGGER = logging.getLogger(__name__)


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

    next_alarm_sensor = NextAlarmSensor(coordinator, entry)

    snooze_sensor = UDPButtonSensor(
        entry,
        unique_suffix=ENTITY_SNOOZE_BTN,
        name="Snooze Button",
        icon="mdi:alarm-snooze",
        udp_type=UDP_TYPE_SNOOZE_BTN,
    )
    stop_sensor = UDPButtonSensor(
        entry,
        unique_suffix=ENTITY_STOP_BTN,
        name="Stop Button",
        icon="mdi:alarm-off",
        udp_type=UDP_TYPE_STOP_BTN,
    )
    event_sensor = UDPButtonSensor(
        entry,
        unique_suffix=ENTITY_ALARM_EVENT,
        name="Alarm Event",
        icon="mdi:bell-ring",
        udp_type=UDP_TYPE_EVENT,
    )

    hass.data[DOMAIN][entry.entry_id]["udp_sensors"] = {
        UDP_TYPE_SNOOZE_BTN: snooze_sensor,
        UDP_TYPE_STOP_BTN: stop_sensor,
        UDP_TYPE_EVENT: event_sensor,
    }

    async_add_entities(
        [
            next_alarm_sensor,
            NextAlarmAtSensor(coordinator, entry),
            BatterySensor(coordinator, entry),
            AlarmModeSensor(coordinator, entry),
            snooze_sensor,
            stop_sensor,
            event_sensor,
        ]
    )


class NextAlarmSensor(CoordinatorEntity, SensorEntity):
    """Next alarm time of day (HH:MM).

    Daily and weekday schedules: the set time. Custom schedule: the time of
    the next alarm that will ring. Empty when there is nothing to show.
    """

    _attr_name = "Next Alarm"
    _attr_icon = "mdi:clock-time-eight-outline"

    def __init__(self, coordinator: HabityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{ENTITY_NEXT_ALARM}"
        self._attr_device_info = _device_info(entry)

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.get("next_alarm")


class _StatusSensor(CoordinatorEntity, RestoreSensor):
    """A value from the clock's status that stays available while the clock sleeps.

    On battery the clock is only reachable now and then, so -- like the button
    and alarm-event sensors -- these keep showing the last known value (also
    across Home Assistant restarts) instead of going unavailable.
    """

    _status_key: str = ""

    def __init__(self, coordinator: HabityCoordinator, entry: ConfigEntry | None = None) -> None:
        super().__init__(coordinator)
        self._restored = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_sensor_data()
        if last is not None:
            self._restored = last.native_value

    @property
    def available(self) -> bool:
        return True

    def _status_value(self):
        data = self.coordinator.data
        if data is not None and self._status_key in data:
            return data.get(self._status_key)
        return self._restored


class NextAlarmAtSensor(_StatusSensor):
    """Date and time of the next alarm that will ring (any schedule).

    Unlike "Next Alarm" (time of day only), this includes the date, which
    matters for custom schedules where the next alarm may be days away.
    Empty when no alarm is set to ring. A pending snooze is not included.
    """

    _attr_name = "Next Alarm Date and Time"
    _attr_icon = "mdi:alarm"
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, coordinator: HabityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{ENTITY_NEXT_ALARM_AT}"
        self._attr_device_info = _device_info(entry)

    _status_key = "next_alarm_at"

    @property
    def native_value(self) -> datetime | None:
        value = self._status_value()
        if isinstance(value, datetime):
            return value  # restored after a restart
        if not value:
            return None
        parsed = dt_util.parse_datetime(value)
        if parsed is None:
            return None
        if parsed.tzinfo is None:
            # The clock reports its local time; assume it matches Home Assistant's.
            parsed = parsed.replace(tzinfo=dt_util.DEFAULT_TIME_ZONE)
        return parsed


class BatterySensor(_StatusSensor):
    """Battery level as shown on the clock."""

    _attr_name = "Battery"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: HabityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{ENTITY_BATTERY}"
        self._attr_device_info = _device_info(entry)

    _status_key = "battery"

    @property
    def native_value(self) -> int | None:
        return self._status_value()

    @property
    def extra_state_attributes(self) -> dict | None:
        if self.coordinator.data is None or "battery_exact" not in self.coordinator.data:
            return None
        # Some clocks report the level in steps (as shown by the battery icon).
        return {"estimated": not self.coordinator.data.get("battery_exact")}


class AlarmModeSensor(_StatusSensor):
    """Which alarm schedule the clock uses: daily, weekdays or custom."""

    _attr_name = "Alarm Schedule"
    _attr_icon = "mdi:calendar-clock"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ALARM_MODES

    def __init__(self, coordinator: HabityCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{ENTITY_ALARM_MODE}"
        self._attr_device_info = _device_info(entry)

    _status_key = "alarm_mode"

    @property
    def native_value(self) -> str | None:
        value = self._status_value()
        return value if value in ALARM_MODES else None


class UDPButtonSensor(RestoreEntity, SensorEntity):
    """
    A sensor updated in real-time by UDP broadcasts.

    States for button sensors: pressed | hold | released
    States for event sensor:   active | snoozed | stopped
    """

    def __init__(
        self,
        entry: ConfigEntry,
        unique_suffix: str,
        name: str,
        icon: str,
        udp_type: str,
    ) -> None:
        self._attr_unique_id = f"{entry.entry_id}_{unique_suffix}"
        self._attr_name = name
        self._attr_icon = icon
        self._attr_device_info = _device_info(entry)
        self._udp_type = udp_type
        self._state: str | None = None

    @property
    def native_value(self) -> str | None:
        return self._state

    def handle_udp_update(self, state: str) -> None:
        """Called by the UDP listener when a matching packet arrives."""
        _LOGGER.debug("UDP update for %s: %s", self._attr_name, state)
        self._state = state
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Restore last known state on restart."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None:
            self._state = last_state.state

    @property
    def should_poll(self) -> bool:
        return False
