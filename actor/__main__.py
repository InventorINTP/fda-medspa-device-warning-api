"""Apify Actor entry point."""
import asyncio
import os

from apify import Actor

from app import engine

ENV = {"fdaDashboardUser": "FDA_DASHBOARD_USER", "openFdaApiKey": "OPENFDA_API_KEY", "fdaDashboardKey": "FDA_DASHBOARD_KEY"}


async def main() -> None:
    async with Actor:
        data = await Actor.get_input() or {}
        for field, env in ENV.items():
            if data.get(field):
                os.environ[env] = data[field]
        try:
            result = await asyncio.to_thread(lambda: engine.lookup(data["query"], data.get("firm", ""), data.get("limit", 10)))
        except (KeyError, ValueError) as exc:
            await Actor.fail(status_message=f"Invalid input: {exc}")
            return
        await Actor.push_data(result)


asyncio.run(main())
