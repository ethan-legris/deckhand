import asyncio

from deckhand.core.events import EventBus, FocusChanged, KeyPressed


def test_sync_and_async_handlers_both_receive_events():
    seen = []

    async def scenario():
        bus = EventBus()

        async def async_handler(event):
            seen.append(("async", event.app_id))

        bus.subscribe(FocusChanged, async_handler)
        bus.subscribe(FocusChanged, lambda e: seen.append(("sync", e.app_id)))
        await bus.publish(FocusChanged("discord.desktop"))

    asyncio.run(scenario())
    assert sorted(seen) == [("async", "discord.desktop"), ("sync", "discord.desktop")]


def test_events_are_routed_by_type():
    seen = []

    async def scenario():
        bus = EventBus()
        bus.subscribe(KeyPressed, seen.append)
        await bus.publish(FocusChanged("x"))

    asyncio.run(scenario())
    assert seen == []


def test_failing_handler_does_not_block_others():
    seen = []

    def boom(_event):
        raise RuntimeError("boom")

    async def scenario():
        bus = EventBus()
        bus.subscribe(FocusChanged, boom)
        bus.subscribe(FocusChanged, seen.append)
        await bus.publish(FocusChanged("x"))

    asyncio.run(scenario())
    assert len(seen) == 1


def test_unsubscribe():
    seen = []

    async def scenario():
        bus = EventBus()
        unsubscribe = bus.subscribe(FocusChanged, seen.append)
        unsubscribe()
        await bus.publish(FocusChanged("x"))

    asyncio.run(scenario())
    assert seen == []
