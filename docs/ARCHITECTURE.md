# Architecture

## Goals

1. The rules that decide *what is on each key* must be testable without hardware.
2. Adding support for an application must not require touching the core.
3. Hardware, D-Bus and network failures must degrade gracefully (greyed icons), never crash.

## Overview

```mermaid
flowchart LR
    subgraph Sources
        GN[GNOME extension<br/>D-Bus: FocusChanged]
        MP[MPRIS / PipeWire]
        DC[Discord local IPC]
        ST[Steam files]
        TM[Telemetry<br/>psutil, Pi agent, weather]
    end

    subgraph Core
        BUS((Event bus))
        CTRL[Controller<br/>state + intents]
        LAY[Layout engines<br/>pure]
        REN[Renderer<br/>Pillow]
    end

    subgraph Hardware
        MK2[Stream Deck MK.2]
        PLUS[Stream Deck +]
    end

    MOD[Application modules<br/>execute actions]

    GN --> BUS
    MP --> BUS
    DC --> BUS
    ST --> BUS
    TM --> BUS
    BUS --> CTRL
    CTRL --> LAY --> REN --> MK2
    REN --> PLUS
    MK2 -- key events --> CTRL
    PLUS -- key / dial / touch --> CTRL
    CTRL -- intents --> MOD
    MOD -- publish state --> BUS
```

## Layers

| Layer | Package | Rules |
| --- | --- | --- |
| Domain | `core` | Immutable dataclasses, no I/O, no third-party imports. |
| Layout | `layout` | Pure functions of (apps, navigation state). Depends only on `core`. |
| Rendering | `render` | Layout + app info in, images out. No device knowledge. |
| Devices | `devices` | `DeckDevice` protocol; `VirtualDeck` and `ElgatoDeck` implement it. |
| Modules | `modules` | One per application; the only place that talks to external programs. |

Dependencies point inward: `modules` and `devices` know `core`; `core` knows nobody.

## Data flow for one key press

1. The device reports `(index, pressed)` from its reader thread; the adapter hands it to
   the asyncio loop with `loop.call_soon_threadsafe`.
2. The controller calls `resolve_press(layout, index)` on the layout **currently displayed**,
   which returns an intent (`Launch`, `Select`, `Scroll`, `RunAction`, `Noop`).
3. UI-only intents (`Select`, `Scroll`) update `LayoutState`; others go to the matching module.
4. The controller recomputes the layout, renders only the keys whose slot changed, and
   pushes those images to the device.

Resolving presses against the displayed layout (not a recomputed one) avoids a race where
the roster changes between render and press.

## The application module contract

A module owns one application. It exposes an `AppDefinition` (what is offered, consumed by
the layout) and implements `run_action`. It publishes state changes on the event bus (for
example "Discord is muted") and must not raise when its application is absent.

## Concurrency model

- One asyncio loop owns all state. No locks needed.
- Blocking calls (USB writes, `ddcutil`, subprocesses) run in an executor.
- Device libraries call back from their own threads; adapters are the only code that
  crosses the thread boundary.
- Slow actions (a speed test takes 20-30 s) show a "busy" state on their key and never
  block the loop.

## Failure handling

| Failure | Behaviour |
| --- | --- |
| Deck unplugged | Adapter reports it; controller waits and reopens on reconnect. |
| Application not running | Its module stays idle; its icon is a launcher or is hidden. |
| Discord IPC unavailable | Discord actions are disabled (dimmed), retried periodically. |
| Handler raises | Logged; other handlers and the loop continue. |

## Testing strategy

- **Unit tests** cover pagination, roster, both layout engines, the event bus and config
  validation, plus smoke tests for rendering. No hardware, no display.
- **Visual check**: `deckhand demo` renders scenarios to PNG; the README images come from it.
- **Hardware adapters** are thin on purpose and verified manually (checklist in the roadmap).
- CI runs `ruff`, `mypy --strict` and `pytest` on Python 3.11 and 3.12.
