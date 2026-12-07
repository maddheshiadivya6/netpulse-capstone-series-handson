import asyncio
from time import perf_counter

from app.services.probe import simulate_device_probe


async def main() -> None:
    device_ids = ["RTR-101", "SWT-201", "SRV-301"]

    started = perf_counter()
    sequential = []
    for device_id in device_ids:
        sequential.append(await simulate_device_probe(device_id))
    sequential_seconds = perf_counter() - started

    started = perf_counter()
    concurrent = await asyncio.gather(*(simulate_device_probe(item) for item in device_ids))
    concurrent_seconds = perf_counter() - started

    print(f"Sequential ({sequential_seconds:.3f}s): {sequential}")
    print(f"Concurrent ({concurrent_seconds:.3f}s): {concurrent}")


if __name__ == "__main__":
    asyncio.run(main())