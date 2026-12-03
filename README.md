# Habity Bedside Clock — Home Assistant Integration

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2023.1%2B-blue.svg)](https://www.home-assistant.io)

A Home Assistant integration for the [Habity Bedside Clock](https://habity.design), exposing alarm time and button presses via local HTTP & UDP.

---

## Features

- 📡 Local polling — no cloud, no account required
- 🕐 Exposes next alarm time, and the next alarm's date and time
- ⏰ Set the alarm time (daily and weekday schedules)
- ⚙️ Toggle the alarm on/off — on a custom schedule this pauses or resumes all custom alarms
- 💡 Toggle the nightlight
- 🔋 Battery level and charging state
- 📅 Alarm schedule (daily, weekdays or custom) and snooze state
- ⚡ Instant updates on button presses and alarm events

### Custom alarm schedules

When the clock uses a custom schedule, its alarms are set on the clock itself:

- **Alarm** switch: pauses or resumes all custom alarms. Each alarm keeps its own settings.
- **Next Alarm** / **Next Alarm Date and Time**: the alarm that will ring next.
- **Alarm Time**: shows the next alarm; changing it from Home Assistant isn't possible on a custom schedule.

Battery, schedule, snooze and the next alarm's date require recent clock firmware. With older firmware these entities stay unknown.


🔋 Features that works on battery alone:

To use all features of this integration, the Habity Bedside Clock must be connected to power. On battery alone, the clock disconnects from Wi-Fi to save power and only reconnects briefly to broadcast events such as button presses, active alarms, and the next alarm time.
Sending commands to the clock (for example, toggling the light or changing the alarm time) requires constant power.


---

## Requirements

- Home Assistant 2023.1 or newer
- Habity Bedside Clock connected to your local network

---

## Installation

### Via HACS (recommended)

Available in HACS. Search for "Habity bedside clock" to download.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=habity-design&repository=habity-bedside-clock-home-assistant&category=integration)



### Manual

1. Copy the `custom_components/habity` folder into your `config/custom_components/` directory
2. Restart Home Assistant

---

## Setup

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Habity**
3. Enter the IP address of your clock
4. Done

---

## Support

Found a bug or have a question? [Open an issue](https://github.com/habity-design/habity-bedside-clock-home-assistant/issues) on GitHub.

Learn more about the Habity Bedside Clock at [habity.design](https://habity.design).
