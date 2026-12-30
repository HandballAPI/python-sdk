from __future__ import annotations

import pytest

from handballapi import QuotaExceededError


@pytest.mark.asyncio
async def test_pages_and_filters(ahandball, q):
    q.page([1], next_cursor="c_2")
    q.page([2], next_cursor=None)
    page = await ahandball.matches.list(country="dk")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"country": "dk", "cursor": "c_2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(ahandball, q):
    q.page([1, 2, 3], next_cursor="c_2")
    page = await ahandball.results.yesterday()
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_waits_out_the_minute_but_not_the_quota(ahandball, q, slept):
    q.error(429, "rate_limited", {"retry-after": "2"})
    q.page({"name": "Bruno Levak"})
    assert (await ahandball.players.get("pl_4z90kfn7"))["name"] == "Bruno Levak"
    q.error(429, "quota_exceeded", {"retry-after": "2"})
    with pytest.raises(QuotaExceededError):
        await ahandball.players.get("pl_4z90kfn7")
    assert slept == [2.0]
