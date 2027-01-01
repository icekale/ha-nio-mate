# NIO Mate for Home Assistant

Brings your NIO, ONVO and Firefly cars from [NIO Mate](https://github.com/icekale/nio-mate) into Home Assistant, with a card for your dashboards. [中文](README.md)

![The card in light and dark, and the overview behind it](docs/cards-en.webp)

It only reads from your own NIO Mate. It does not connect to NIO, needs no NIO account and can't control the car.

NIO Mate currently supports accounts in mainland China only.

## What you need

- The Docker version of NIO Mate, v2.15.0 or later. For the Mac app, see [Cars over MQTT](#cars-over-mqtt).
- Home Assistant 2025.12 or later.

## Install

**Home Assistant 2026.11 or later**: go to **Settings → Marketplace**, choose **Add from link** at the top right and enter `https://github.com/icekale/ha-nio-mate`. Restart Home Assistant after installing. The first time, you are asked to sign in to GitHub.

**Earlier versions with [HACS](https://hacs.xyz)**: open HACS, choose **Custom repositories** in the menu at the top right, enter the address above and choose **Integration** as the type. Download it and restart.

**By hand**: copy `custom_components/nio_mate` into the `custom_components` folder of your Home Assistant configuration and restart.

## Connect

1. In NIO Mate, open **Settings → Sync & settings → Home Assistant** and make a key. It is shown only once.
2. In Home Assistant, go to **Settings → Devices & services → Add integration**, choose NIO Mate and then **Connect to NIO Mate (Docker version)**.
3. Enter the address and the key. The address is the one you open NIO Mate with in the browser, such as `192.168.1.10:17861`. Don't use `localhost` when the two run on different devices.

Every car in your accounts becomes a device, and cars you add later appear on their own.

## The card

Edit a dashboard, choose **Add card** and search for `NIO Mate`. One car can take a whole row, or two or three can sit side by side.

The card shows battery level, range and state. When something needs your attention, it says that instead: the car is unlocked, a door or window is open, a tyre is low, when charging will be done, or that the reading is old. Tap it for an overview, and tap any line there for its history.

In the editor you can choose the car, its name, whether to show the rated or the actual range, and a background color or picture. In YAML:

```yaml
type: custom:nio-mate-card
device_id: the last part of the address of the device page
range: actual        # optional, cltc (default) or actual
name: My ES9         # optional
background: teal     # optional, a color name or #1e3a5c
```

## Entities

| Group | What is in it |
|---|---|
| Battery and range | Battery level, rated range, actual range, range achieved, odometer |
| Charging | Charging or not, power, voltage, current, time to full, full at, charge limit, energy of the last charge |
| State | Driving, charging, parked or swapping, and since when; geofence; position on the map |
| Lock, doors and windows | Door lock, each door, hood, tailgate, charge port, each window, sunroof |
| Tyres | Pressure and temperature of all four |
| Other | Inside and outside temperature, climate, guard, camping, pet and stay-powered modes, battery preheating and warming, software version and update progress, 12 V batteries, picture of the car |

What the car does not report is unknown. It is never shown as closed or as 0.

Home Assistant picks up the latest reading every 30 seconds, which means no more requests to NIO. NIO Mate reads the car at its own intervals, by default every minute while driving and every 5 minutes otherwise, and less often when trip recording is turned off there.

## An automation

A reminder in the evening when the car is at home, low and not charging. Use the names of your own entities:

```yaml
alias: Time to charge
triggers:
  - trigger: time
    at: "21:30:00"
conditions:
  - condition: state
    entity_id: device_tracker.my_es9_location
    state: home
  - condition: numeric_state
    entity_id: sensor.my_es9_battery
    below: 30
  - condition: state
    entity_id: binary_sensor.my_es9_charging
    state: "off"
actions:
  - action: persistent_notification.create
    data:
      message: "The ES9 is at {{ states('sensor.my_es9_battery') }}% and not charging."
```

## Cars over MQTT

The Mac app of NIO Mate only answers its own Mac, so its cars arrive over MQTT. Enter your MQTT server in NIO Mate under **Settings → Sync & settings → Home Assistant**, in the MQTT part (v2.16.0 and earlier have a separate **MQTT** page). Once Home Assistant uses the same server, the cars appear on their own.

To use the card with them, add the NIO Mate integration and choose **Only the card, my cars arrive over MQTT**.

Use either the direct connection or MQTT. With both, every car shows up twice.

## If something is wrong

- **This address can't be reached**: the device that runs Home Assistant must be able to open the page of NIO Mate.
- **A new key is needed**: the key was replaced in NIO Mate, or access was turned off. Make a new one and enter it with **Reconfigure** on the page of the integration.
- **The NIO sign-in has expired**: open NIO Mate and sign in again. The notice goes away on its own.
- **The card can't be found**: reload the page first. If you manage dashboard resources in YAML, restart Home Assistant once as well.
- **Another car or another name**: names are updated on their own. A car that has left your accounts is not removed. You can delete it on its device page.

When you report a problem, you can attach **Download diagnostics** from the page of the integration. The address, key, names and position are taken out.

## Privacy

It only connects to the NIO Mate you enter and makes no other requests. If Home Assistant should not know where the car is, turn off **Share the position too** on the same page in NIO Mate.

## Development

```sh
pip install -r requirements_test.txt
pytest
node --test "tests/*.test.mjs"
```

The readings in the tests are made up. They are the same example the API of NIO Mate is documented with.

## License

[AGPL-3.0-or-later](LICENSE). This project is for personal learning and the exchange of ideas and is not affiliated with NIO or the Home Assistant project.
