"""Command line entry point: `deckhand <command>`."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from deckhand.config import ConfigError, load_config
from deckhand.demo import SCENARIOS, render_scenarios


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="deckhand", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="render layout scenarios to PNG (no hardware needed)")
    demo.add_argument("--out", type=Path, default=Path("docs/img"), help="output directory")
    demo.add_argument("--scale", type=int, default=2, help="pixel scale factor")
    demo.add_argument("scenario", nargs="*", choices=list(SCENARIOS), help="default: all")

    check = sub.add_parser("check-config", help="validate a configuration file")
    check.add_argument("path", nargs="?", type=Path)

    sub.add_parser("devices", help="list connected Stream Deck devices")

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    if args.command == "demo":
        for path in render_scenarios(args.out, args.scenario or None, args.scale):
            print(path)
        return 0

    if args.command == "check-config":
        try:
            config = load_config(args.path)
        except ConfigError as exc:
            print(f"invalid configuration: {exc}", file=sys.stderr)
            return 1
        print(f"configuration OK ({len(config.pinned)} pinned application(s))")
        return 0

    if args.command == "devices":
        from deckhand.devices.elgato import enumerate_decks

        try:
            decks = enumerate_decks()
        except RuntimeError as exc:
            print(exc, file=sys.stderr)
            return 1
        for deck in decks:
            print(f"{deck.spec.model}  serial={deck.serial}")
            deck.close()
        if not decks:
            print("no Stream Deck found (is the udev rule installed?)")
        return 0

    return 2  # unreachable: argparse enforces the command


if __name__ == "__main__":
    raise SystemExit(main())
