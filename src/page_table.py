"""
Page Table
==========
Manages the mapping between virtual page numbers and physical frame numbers.
"""


class PageTable:
    """
    Simple inverted page table.

    Internal state:
        _page_to_frame : dict  page_number -> frame_number  (only valid entries)
        _frame_to_page : list  index = frame, value = page or None
    """

    def __init__(self, num_frames: int):
        self.num_frames = num_frames
        self._page_to_frame: dict[int, int] = {}
        self._frame_to_page: list[int | None] = [None] * num_frames

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def is_present(self, page: int) -> bool:
        """True if the page is currently loaded in a frame."""
        return page in self._page_to_frame

    def get_frame(self, page: int) -> int:
        """Return the frame that holds *page* (raises if not present)."""
        return self._page_to_frame[page]

    def has_free_frame(self) -> bool:
        return None in self._frame_to_page

    def _find_free_frame(self) -> int:
        return self._frame_to_page.index(None)

    # ------------------------------------------------------------------
    # Mutation helpers
    # ------------------------------------------------------------------

    def allocate_free_frame(self, page: int) -> int:
        """Load *page* into the first free frame. Returns frame index."""
        frame = self._find_free_frame()
        self._frame_to_page[frame] = page
        self._page_to_frame[page] = frame
        return frame

    def evict_page(self, victim_page: int) -> int:
        """
        Remove *victim_page* from its frame and return that frame index
        (ready for a new page to be loaded into it).
        """
        frame = self._page_to_frame.pop(victim_page)
        self._frame_to_page[frame] = None
        return frame

    def load_page(self, page: int, frame: int):
        """Record that *page* now lives in *frame*."""
        self._frame_to_page[frame] = page
        self._page_to_frame[page] = frame

    # ------------------------------------------------------------------
    # Snapshot / display helpers
    # ------------------------------------------------------------------

    def frames_snapshot(self) -> list:
        """Return a copy of the frame list (None = empty frame)."""
        return list(self._frame_to_page)

    def __repr__(self):
        rows = [f"  Frame {i}: page {p}" for i, p in enumerate(self._frame_to_page)]
        return "PageTable(\n" + "\n".join(rows) + "\n)"
