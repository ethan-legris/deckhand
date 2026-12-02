"""Typed events exchanged on the bus."""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class FocusChanged:
    """The focused window changed. `app_id` is a .desktop file id (may be empty)."""

    app_id: str
    title: str = ""


@dataclass(frozen=True, slots=True)
class RunningAppsChanged:
    """The set of running applications changed."""

    app_ids: frozenset[str]


@dataclass(frozen=True, slots=True)
class KeyPressed:
    """A physical key was pressed or released."""

    device: str
    index: int
    pressed: bool


Handler = Callable[[Any], Awaitable[None] | None]


class EventBus:
    """Minimal asyncio publish/subscribe bus.

    Handlers may be sync or async. They run concurrently; one failing handler never
    prevents the others from receiving the event.
    """

    def __init__(self) -> None:
        self._handlers: dict[type, list[Handler]] = defaultdict(list)

    def subscribe(self, event_type: type, handler: Handler) -> Callable[[], None]:
        """Register a handler. Returns a function that removes it."""
        self._handlers[event_type].append(handler)

        def unsubscribe() -> None:
            if handler in self._handlers[event_type]:
                self._handlers[event_type].remove(handler)

        return unsubscribe

    async def publish(self, event: object) -> None:
        handlers = list(self._handlers.get(type(event), ()))
        if not handlers:
            return
        results = await asyncio.gather(
            *(self._call(handler, event) for handler in handlers), return_exceptions=True
        )
        for result in results:
            if isinstance(result, BaseException):
                log.error("event handler failed for %s", type(event).__name__, exc_info=result)

    @staticmethod
    async def _call(handler: Handler, event: object) -> None:
        outcome = handler(event)
        if inspect.isawaitable(outcome):
            await outcome
