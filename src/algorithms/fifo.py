"""
FIFO Page Replacement Algorithm
================================
Evicts the page that was loaded into memory first (oldest page).

Pros : Very simple to implement.
Cons : Susceptible to Belady's anomaly.
"""

from collections import deque


class FIFOReplacer:
    """First-In First-Out page replacer."""

    def __init__(self, num_frames: int, **_kwargs):
        self.num_frames = num_frames
        self._queue: deque[int] = deque()  # front = oldest

    def on_load(self, page: int):
        """Called when a new page is loaded into a frame."""
        self._queue.append(page)

    def on_access(self, page: int):
        """Called on a cache hit — FIFO ignores access order."""
        pass  # FIFO does not update on hit

    def evict(self) -> int:
        """Remove and return the victim page (oldest loaded)."""
        if not self._queue:
            raise RuntimeError("FIFO queue is empty — nothing to evict.")
        return self._queue.popleft()

    def __repr__(self):
        return f"FIFOReplacer(queue={list(self._queue)})"
