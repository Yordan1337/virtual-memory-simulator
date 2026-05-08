"""
Clock (Second-Chance) Page Replacement Algorithm
==================================================
A practical approximation of LRU using a circular buffer and a reference bit.

On access  : sets the reference bit of the page to 1.
On eviction: scans clockwise; if reference bit == 1, clears it and moves on
             (giving a second chance); evicts the first page with bit == 0.

Pros : O(1) amortised eviction; much simpler than true LRU.
Cons : Slightly worse than LRU; order-sensitive.
"""


class ClockReplacer:
    """Clock (second-chance) page replacer."""

    def __init__(self, num_frames: int, **_kwargs):
        self.num_frames = num_frames
        self._frames: list[int | None] = [None] * num_frames  # page numbers
        self._ref_bit: list[int] = [0] * num_frames           # reference bits
        self._hand: int = 0                                     # clock hand position

    def _find_slot(self, page: int) -> int | None:
        """Return the frame index that holds *page*, or None."""
        try:
            return self._frames.index(page)
        except ValueError:
            return None

    def on_load(self, page: int):
        """Place the new page at the current clock hand position."""
        self._frames[self._hand] = page
        self._ref_bit[self._hand] = 1
        self._hand = (self._hand + 1) % self.num_frames

    def on_access(self, page: int):
        """Set the reference bit for the accessed page."""
        slot = self._find_slot(page)
        if slot is not None:
            self._ref_bit[slot] = 1

    def evict(self) -> int:
        """
        Advance the clock hand until a frame with reference bit == 0 is found.
        Clear bits along the way (second-chance logic).
        Returns the evicted page number.
        """
        while True:
            if self._ref_bit[self._hand] == 0:
                victim = self._frames[self._hand]
                self._frames[self._hand] = None
                # hand stays here; on_load will fill this slot next
                return victim
            else:
                self._ref_bit[self._hand] = 0
                self._hand = (self._hand + 1) % self.num_frames

    def __repr__(self):
        pairs = list(zip(self._frames, self._ref_bit))
        return f"ClockReplacer(hand={self._hand}, frames={pairs})"
