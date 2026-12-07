"""Tiny helper to run independent (I/O-bound, e.g. LLM) calls concurrently."""
from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")
R = TypeVar("R")

# Gemini calls are network-bound; keep modest to stay under rate limits.
MAX_WORKERS = int(os.getenv("LLM_MAX_WORKERS", "6"))


def pmap(fn: Callable[[T], R], items: Iterable[T], workers: int | None = None) -> list[R]:
    """Like ``[fn(x) for x in items]`` but concurrent. Order is preserved and
    exceptions propagate exactly as they would sequentially."""
    items = list(items)
    if len(items) <= 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=min(workers or MAX_WORKERS, len(items))) as ex:
        return list(ex.map(fn, items))
