"""Contract every application module implements.

Not used by the layout code (which only needs `AppDefinition`); it is the extension point
for steps 3 and later of the roadmap.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from deckhand.core.events import EventBus
from deckhand.core.model import AppDefinition


class AppModule(ABC):
    """Behaviour behind one application: executes its actions, publishes its state."""

    definition: AppDefinition

    async def start(self, bus: EventBus) -> None:  # noqa: B027 - optional hook
        """Connect to the application (IPC, D-Bus...). Must not raise if it is absent."""

    async def stop(self) -> None:  # noqa: B027 - optional hook
        """Release connections."""

    @abstractmethod
    async def run_action(self, action_id: str) -> None:
        """Execute one of `definition.actions`."""
