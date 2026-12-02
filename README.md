# Deckhand

**A context-aware control surface for Elgato Stream Deck devices on Linux.**

Deckhand turns two Stream Decks into one coherent cockpit:

- a **Stream Deck MK.2** that follows what you are doing: its keys show the features of the
  applications you have open (Discord, Steam, YouTube Music, your IDE...);
- a **Stream Deck +** that stays the same whatever is running: global controls, live
  telemetry, per-application volume on the dials, and a "now playing" display on the touch strip.

> **Status: early development (foundation done).** The layout engine, rendering and test
> suite are complete and run without hardware; hardware integration and application modules
> are being built step by step. See the [roadmap](docs/ROADMAP.md).

## What it looks like

Rendered by `deckhand demo`, no hardware required.

| Inline mode (up to 3 apps) | Picker mode (4+ apps) |
| --- | --- |
| ![inline](docs/img/layout-inline.png) | ![picker](docs/img/layout-picker.png) |

| Scrolling a long feature list | Global deck (Stream Deck +) |
| --- | --- |
| ![scroll](docs/img/layout-scroll.png) | ![global](docs/img/layout-global.png) |

Pinned applications that are not running appear as a bare icon (dimmed, with a play badge):
pressing it launches the application.

## Design highlights

- **Pure, testable layout core.** Deciding *what each key shows* is a pure function of the
  open applications and the navigation state. It never touches USB, D-Bus or the screen, so
  every rule in [the design spec](docs/DESIGN.md) is covered by unit tests.
- **One pagination rule for both decks**, so scrolling behaves identically everywhere.
- **Hardware abstraction with a virtual deck**: develop, test and take screenshots without a device.
- **Wayland-native window tracking** through a small GNOME Shell extension that emits a D-Bus
  signal on focus change (no polling, no X11 dependency). See [ADR 0002](docs/adr/0002-gnome-extension-for-focus.md).
- **Decisions are written down** in [Architecture Decision Records](docs/adr/).

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full picture.

## Getting started

Requires Python 3.11+ (developed on Ubuntu with GNOME on Wayland).

```bash
git clone https://github.com/ethan-legris/deckhand.git && cd deckhand
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

pytest                       # run the test suite
deckhand demo --out docs/img # render the layout scenarios to PNG
deckhand check-config config/deckhand.example.toml
```

First time only, format the code to match the project's `ruff` settings:
`ruff check --fix . && ruff format .`

To use real hardware, see [docs/ubuntu-setup.md](docs/ubuntu-setup.md) (udev rule, system
packages, `pip install -e ".[hardware]"`), then `deckhand devices`.

## Project layout

```
src/deckhand/
  core/       domain model, intents, event bus (pure)
  layout/     layout engines and pagination (pure)
  render/     key images (Pillow)
  devices/    DeviceSpec, VirtualDeck, Elgato adapter
  modules/    application catalogue and module contract
  config.py   TOML configuration with strict validation
gnome-extension/   focus-tracking extension for GNOME Shell
packaging/udev/    device permissions
docs/              architecture, design spec, roadmap, ADRs
tests/
```

## Roadmap

| Step | Goal | State |
| --- | --- | --- |
| 1 | Foundation: model, layout engines, renderer, virtual deck, tests, CI | done |
| 2 | Hardware bring-up and controller loop | next |
| 3 | Media (MPRIS), dials volume, two-level "now playing" strip | |
| 4 | GNOME focus extension and live application roster | |
| 5 | Pinned launchers, global controls, unified brightness | |
| 6 | Telemetry (PC, Raspberry Pi, weather) | |
| 7 | Discord module (local RPC) | |
| 8 | Steam module (Flatpak) | |
| 9 | Packaging (systemd user service) and first release | |

Details and acceptance criteria for each step: [docs/ROADMAP.md](docs/ROADMAP.md).

## License

MIT, see [LICENSE](LICENSE). Not affiliated with Elgato or Corsair; "Stream Deck" is their trademark.
