# Deckhand Focus (GNOME Shell extension)

Lets Deckhand know which application is focused, on Wayland, without polling.

**Status:** skeleton, not yet validated on a running shell (see roadmap step 4).

## Interface

Bus name `dev.deckhand.Focus`, object `/dev/deckhand/Focus`:

| Member | Description |
| --- | --- |
| `FocusChanged(app_id, title)` signal | Emitted when the focused window changes. `app_id` is a `.desktop` id. |
| `GetFocused() -> (app_id, title)` | Current focus. |
| `ListApps() -> as` | `.desktop` ids of running applications. |
| `Activate(app_id) -> b` | Bring a running application to the front. |

## Install (development)

```bash
ln -s "$PWD/deckhand-focus@deckhand" ~/.local/share/gnome-shell/extensions/
```

On Wayland a newly installed extension is only picked up after logging out and in. For
iteration, test in a nested shell instead (the exact command varies by GNOME version, for
example `dbus-run-session -- gnome-shell --nested --wayland`), and read errors with
`journalctl -f -o cat /usr/bin/gnome-shell`. Then enable it:

```bash
gnome-extensions enable deckhand-focus@deckhand
```

## Manual check

```bash
gdbus monitor --session --dest dev.deckhand.Focus
```

Focus other windows: `FocusChanged` lines should appear.

## Supported versions

Listed in `metadata.json` (`shell-version`). Extension APIs change between GNOME releases:
re-check after each Ubuntu upgrade.
