"""
LRU Page Replacement Algorithm
================================
Evicts the page that has not been used for the longest time.

Implementation: OrderedDict gives O(1) move-to-end on hit
and O(1) popitem(last=False) on eviction.

Pros : Closely approximates OPT; no Belady's anomaly.
Cons : Requires tracking access order.
"""

from collections import OrderedDict


class LRUReplacer:
    """Least Recently Used page replacer."""

    def __init__(self, num_frames: int, **_kwargs):
        self.num_frames = num_frames
        # Key = page number, value = dummy (order encodes recency)
        self._order: OrderedDict[int, None] = OrderedDict()

    def on_load(self, page: int):
        """Record a newly loaded page as the most recently used."""
        self._order[page] = None
        self._order.move_to_end(page)

    def on_access(self, page: int):
        """Move the accessed page to the most-recently-used end."""
        if page in self._order:
            self._order.move_to_end(page)

    def evict(self) -> int:
        """Remove and return the least recently used page."""
        if not self._order:
            raise RuntimeError("LRU structure is empty — nothing to evict.")
        page, _ = self._order.popitem(last=False)  # oldest = front
        return page

    def __repr__(self):
        return f"LRUReplacer(order={list(self._order.keys())})"
