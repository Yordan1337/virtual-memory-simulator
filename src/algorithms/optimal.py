"""
Optimal (OPT / Belady) Page Replacement Algorithm
===================================================
Evicts the page whose NEXT use is farthest in the future.

This algorithm is theoretically optimal but requires future knowledge
of the access sequence — it is only usable in simulation/benchmarking.

Pros : Minimum possible page-fault rate (theoretical lower bound).
Cons : Cannot be implemented in a real OS (requires future knowledge).
"""


class OptimalReplacer:
    """Optimal (clairvoyant) page replacer."""

    def __init__(self, num_frames: int, future: list[int], **_kwargs):
        """
        Args:
            num_frames: number of physical frames available.
            future   : the complete page-number trace (used to look ahead).
        """
        self.num_frames = num_frames
        self._future = future          # full page access sequence
        self._current_step = 0         # tracks how far we are in the trace
        self._loaded: set[int] = set() # pages currently in memory

    def on_load(self, page: int):
        self._loaded.add(page)
        self._current_step += 1

    def on_access(self, page: int):
        self._current_step += 1

    def _next_use(self, page: int) -> int:
        """Return the index of the next access to *page*, or ∞ if never."""
        start = self._current_step
        for i in range(start, len(self._future)):
            if self._future[i] == page:
                return i
        return float("inf")

    def evict(self) -> int:
        """Return the page whose next use is farthest in the future."""
        if not self._loaded:
            raise RuntimeError("OPT structure is empty — nothing to evict.")
        victim = max(self._loaded, key=self._next_use)
        self._loaded.discard(victim)
        return victim

    def __repr__(self):
        return f"OptimalReplacer(loaded={self._loaded}, step={self._current_step})"
