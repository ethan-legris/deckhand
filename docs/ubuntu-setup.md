# Ubuntu setup

Tested target: Ubuntu 24.04 LTS (GNOME 46, Wayland). Other versions should work; the GNOME
extension may need its `shell-version` list updated.

## 1. System packages

```bash
sudo apt install libudev-dev libusb-1.0-0-dev libhidapi-libusb0 python3-venv
```

## 2. Device permissions

Without this rule, only root can talk to the decks.

```bash
sudo cp packaging/udev/70-deckhand.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
```

Unplug and replug the decks, then:

```bash
pip install -e ".[hardware]"
deckhand devices
```

The official Elgato software does not exist on Linux, so nothing competes for the device.
Close any other tool that drives the decks (for example `streamdeck-ui`).

## 3. Window tracking (GNOME extension)

Wayland forbids applications from reading the focused window, so Deckhand ships a tiny
GNOME Shell extension. See [gnome-extension/README.md](../gnome-extension/README.md).

## 4. Optional tools used by later steps

| Feature | Needs |
| --- | --- |
| Screen brightness | `ddcutil` (user in group `i2c`, module `i2c-dev` loaded) |
| Screen lock | `loginctl` (already present) |
| Screenshot | xdg-desktop-portal (already present on GNOME) |
| Media info | any MPRIS player (Firefox, Chrome, ...) |
| Steam | Flatpak install: data under `~/.var/app/com.valvesoftware.Steam/` |
