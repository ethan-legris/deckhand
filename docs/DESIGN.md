# Design specification

User-facing behaviour. Every rule below is covered by a test in `tests/`.

## Roles

| Device | Role | Content |
| --- | --- | --- |
| Stream Deck MK.2 (5x3 keys) | Contextual | Features of the applications currently relevant |
| Stream Deck + (4x2 keys, 4 dials, touch strip) | Global | Same controls whatever is open, telemetry, volume, now playing |

Every feature key shows a simple glyph plus the logo of its application, so a key is never
ambiguous about which application it controls.

## Contextual deck

### Which applications are shown

An application is shown when it is **pinned** or **running**. Pinned applications come first,
in configured order; running ones follow. Unknown pinned ids are ignored.

### Inline mode: up to 3 applications

One row per application, features left-aligned.

- 5 features or fewer: they fit the row.
- More than 5: the first and last key of the row become previous/next arrows and the row
  shows 3 features per page. Arrows are dimmed at the ends and ignore presses.
- Page position is remembered per application.

### Picker mode: 4 applications or more

- Upper rows hold one icon per application (up to 10 on a 5x3 deck; extra applications
  are counted, not shown).
- The bottom row shows the features of the **selected** application, with the same
  scrolling rule as above.
- Selecting an application replaces the bottom row.

### Selection

The selected application is the one the user chose, if it is visible and running; otherwise
the first running one. A closed application can never be selected.

### Closed pinned applications

Shown as a lone, dimmed icon with a play badge. Pressing it launches the application.
Once it runs, its icon becomes selectable (picker mode) or its row fills with features (inline mode).

### Summary of press behaviour

| Key | Closed app icon | Running app icon | Feature | Scroll arrow | Empty / dimmed |
| --- | --- | --- | --- | --- | --- |
| Result | Launch | Select | Run action | Change page | Nothing |

## Global deck

- Items (controls and telemetry tiles) fill the 8 keys.
- If there are more than 8, the two top corner keys become scroll keys and 6 items show per page.
- Dials: application volume (desktop, game, Discord, YouTube Music). Pressing a dial resets its volume to 100 %.

## Touch strip: "now playing" (two levels)

The strip is one 800x100 display split into four 200x100 zones, one per dial.

**Normal view.** Zone 4 (media) shows a 100x100 cover, the scrolling title and a thin
progress bar. Dial 4 controls volume.

**Extended view.** A long press on the media zone switches the whole strip to a single
panel: cover on the left, title and artist, a wide progress bar. In this view:

- tap left / centre / right: previous / play-pause / next;
- drag on the bar: seek;
- a long press, or about 10 seconds without interaction, returns to the normal view.

Rendering rules: only redraw regions that changed; progress at 1 Hz, title scrolling at
about 10 fps; cover art cached with a default image while loading. The background may be
tinted with the cover's dominant colour.

## Brightness

One control adjusts the decks and the screens together, in 10 % steps. Each device keeps its
own offset (a deck at 100 % is far brighter than a monitor at 100 %). A long press cycles
the scope: everything, screens only, decks only. If a screen does not support DDC/CI, only
the decks change and the key shows an indicator. The decks also dim after inactivity.

## Open questions

- What should the contextual deck show when no supported application is open and nothing is pinned?
- Should focus changes auto-select an application in picker mode, or only explicit presses?
