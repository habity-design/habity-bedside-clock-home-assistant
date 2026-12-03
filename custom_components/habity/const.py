DOMAIN = "habity"

# Config entry keys
CONF_HOST = "host"
CONF_USE_SSL = "use_ssl"

# UDP
UDP_PORT = 12345
UDP_DEDUP_WINDOW_MS = 200

# REST polling interval (seconds)
POLL_INTERVAL = 30

# UDP event types
UDP_TYPE_SNOOZE_BTN = "snooze_btn"
UDP_TYPE_STOP_BTN = "stop_btn"
UDP_TYPE_EVENT = "event"
UDP_TYPE_LIGHT = "light"
UDP_TYPE_ALARM_ENABLED = "alarm_enabled"

# Button states
BTN_PRESSED = "pressed"
BTN_HOLD = "hold"
BTN_RELEASED = "released"

# Alarm event states
ALARM_ACTIVE = "active"
ALARM_SNOOZED = "snoozed"
ALARM_STOPPED = "stopped"

# Entity unique ID suffixes
ENTITY_ALARM_SWITCH = "alarm_enabled"
ENTITY_NEXT_ALARM = "next_alarm"
ENTITY_ALARM_TIME = "alarm_time"
ENTITY_SNOOZE_BTN = "snooze_btn"
ENTITY_STOP_BTN = "stop_btn"
ENTITY_ALARM_EVENT = "alarm_event"
ENTITY_LIGHT_SWITCH = "light_switch"
ENTITY_BATTERY = "battery"
ENTITY_CHARGING = "charging"
ENTITY_NEXT_ALARM_AT = "next_alarm_at"
ENTITY_ALARM_MODE = "alarm_mode"
ENTITY_SNOOZED = "snoozed"

# Alarm modes reported by the clock
ALARM_MODES = ["daily", "weekdays", "custom", "none"]
ALARM_MODE_CUSTOM = "custom"

# Status fields the clock includes in GET /state and in every UDP message.
# Packets from older firmware simply don't carry them.
STATUS_KEYS = (
    "alarm_enabled",
    "next_alarm",
    "next_alarm_at",
    "alarm_mode",
    "snoozed",
    "light_on",
    "battery",
    "battery_exact",
    "charging",
)
