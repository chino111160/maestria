"""Read the configured OPC UA variables without sending commands."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mes.config import Settings
from mes.multitank import read_snapshot


async def main():
    settings = Settings()
    async with asyncio.timeout(settings.opcua_timeout * 6):
        snapshot = await read_snapshot(settings)
        print(snapshot.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
