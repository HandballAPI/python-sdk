"""Today's results in several countries at once. Works on the free key.

Run: HANDBALL_API_KEY=... python examples/results_async.py dk no se
"""

import asyncio
import sys

from handballapi import AsyncClient

countries = sys.argv[1:] or ["dk", "no", "se"]


async def main() -> None:
    async with AsyncClient() as handball:
        pages = await asyncio.gather(*(handball.results.today(c) for c in countries))
        for country, page in zip(countries, pages):
            print(country, len(page), "finished")
            async for m in page.items():
                print(f"  {m['home']['name']} {m['home']['goals']} - {m['away']['goals']} {m['away']['name']}")


asyncio.run(main())
