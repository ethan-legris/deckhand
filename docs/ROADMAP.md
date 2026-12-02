# Roadmap

Each step ends with a demonstrable result and explicit acceptance criteria.

## Step 1: Foundation (done)

Domain model, pagination, roster, both layout engines, renderer, virtual deck, config
validation, event bus, CLI demo, CI.

**Accepted when:** all layout rules in `DESIGN.md` are covered by passing tests; `deckhand demo`
produces the README screenshots.

## Step 2: Hardware bring-up and controller loop

- Install the udev rule; open both devices through `ElgatoDeck`; `deckhand devices` lists them.
- Bridge device threads to asyncio (`call_soon_threadsafe`); implement the controller
  (state, press resolution, diff-based rendering).
- `deckhand run` shows a static roster on the MK.2 and the global list on the Stream Deck +.
- Replace placeholder glyphs with real icons (SVG sources rasterised to PNG at build time).
- Reconnection handling.

**Accepted when:** pressing keys on real hardware scrolls pages and selects applications;
unplugging and replugging a deck restores the display without restarting.

## Step 3: Media, volume and the "now playing" strip

- MPRIS client (D-Bus) publishing track, cover, position and play state.
- Media actions (play/pause, previous, next) on the contextual deck.
- Per-application volume on the four dials (PipeWire through `pulsectl`), with a configurable
  stream-to-dial mapping; dial press resets to 100 %.
- Touch strip normal and extended views, tap and drag gestures.

**Accepted when:** controls work with Firefox and Chrome playing YouTube Music; the strip
redraws without visible flicker; seeking by drag works.

## Step 4: Focus tracking

- Finish and validate the GNOME extension (D-Bus `FocusChanged`, `ListApps`, `Activate`).
- Python client turning signals into `FocusChanged` / `RunningAppsChanged` events.
- Controller builds the live roster from `desktop_ids`.

**Accepted when:** the contextual deck follows the focused application on Wayland, and
"bring to front" works.

## Step 5: Pinned launchers and global controls

- Launch via `Gio.AppInfo`; "starting" state between press and window appearance.
- Global controls: lock (`loginctl lock-session`), screenshot (portal), unified brightness
  (`ddcutil` with debounce, deck brightness, inactivity dimming).

**Accepted when:** a closed pinned application launches from its icon exactly once even if
pressed repeatedly; brightness keys move decks and screen together.

## Step 6: Telemetry

- PC: CPU, RAM (`psutil`), GPU (`pynvml`), CPU temperature, speed test on press (async, with busy state).
- Raspberry Pi: small agent (FastAPI or MQTT) reporting temperature, load, disk.
- Clock and weather (Open-Meteo).

**Accepted when:** tiles refresh at their own cadence; a lost Pi connection greys its tile.

## Step 7: Discord module

- Register a Discord application; local IPC client (`$XDG_RUNTIME_DIR/discord-ipc-N`,
  several locations probed for Snap/Flatpak).
- OAuth (client secret kept outside the repository), `SET_VOICE_SETTINGS` for mute/deafen,
  events for state.
- Stretch: status change and ping count (limited by what the API exposes).

**Accepted when:** mute/deafen toggle and the key reflects the real state, including changes made in Discord.

## Step 8: Steam module (Flatpak)

- Parse `libraryfolders.vdf`, `appmanifest_*.acf` and `localconfig.vdf` under
  `~/.var/app/com.valvesoftware.Steam/`.
- Download progress tile; launch last game; status change through `steam://` URLs.

**Accepted when:** progress matches Steam's own UI; launching works with Steam open and closed.

## Step 9: Packaging and release

- systemd user service, installation script for the udev rule and the extension.
- Demo GIF in the README, `CHANGELOG`, version `0.1.0`, optional PyPI release.

## Hardware verification checklist (used from step 2 on)

- [ ] Both decks detected with the udev rule, without root
- [ ] Keys render crisp at native size on each model
- [ ] Press and release events arrive once each
- [ ] Unplug/replug recovers
- [ ] Brightness changes apply immediately
