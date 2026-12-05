"""
Entry point for the checkout job workers (structure from the DESD practical).

The SDK reads the cluster address and OAuth credentials from the environment;
nothing secret is stored in this repository. See ../README.md.
"""

import asyncio

from camunda_orchestration_sdk import CamundaAsyncClient

from workers import register_workers


async def main() -> None:
    async with CamundaAsyncClient() as client:
        register_workers(client)
        print("Checkout workers registered. Waiting for Camunda jobs...")
        await client.run_workers()


if __name__ == "__main__":
    asyncio.run(main())
