"""
Virtual Memory Simulator - Core Engine
=======================================
Simulates virtual-to-physical address translation and page replacement algorithms.
"""

from src.page_table import PageTable
from src.algorithms.fifo import FIFOReplacer
from src.algorithms.lru import LRUReplacer
from src.algorithms.optimal import OptimalReplacer
from src.algorithms.clock import ClockReplacer


ALGORITHMS = {
    "FIFO": FIFOReplacer,
    "LRU": LRUReplacer,
    "OPT": OptimalReplacer,
    "Clock": ClockReplacer,
}


class SimulatorResult:
    """Holds the outcome of one simulation run."""

    def __init__(self):
        self.total_accesses = 0
        self.page_faults = 0
        self.hits = 0
        self.access_log = []   # list of dicts per access

    @property
    def fault_rate(self):
        if self.total_accesses == 0:
            return 0.0
        return self.page_faults / self.total_accesses

    @property
    def hit_rate(self):
        return 1.0 - self.fault_rate

    def summary(self):
        return (
            f"Total Accesses : {self.total_accesses}\n"
            f"Page Faults    : {self.page_faults}\n"
            f"Hits           : {self.hits}\n"
            f"Fault Rate     : {self.fault_rate:.2%}\n"
            f"Hit Rate       : {self.hit_rate:.2%}"
        )


class VirtualMemorySimulator:
    """
    Simulates virtual memory with configurable:
      - Page size (must be a power of 2)
      - Number of physical frames
      - Replacement algorithm (FIFO, LRU, OPT, Clock)
    """

    def __init__(self, num_frames: int, page_size: int = 4096, algorithm: str = "LRU"):
        if algorithm not in ALGORITHMS:
            raise ValueError(f"Unknown algorithm '{algorithm}'. Choose from: {list(ALGORITHMS)}")
        if num_frames < 1:
            raise ValueError("num_frames must be >= 1")
        if page_size < 1 or (page_size & (page_size - 1)) != 0:
            raise ValueError("page_size must be a power of 2")

        self.num_frames = num_frames
        self.page_size = page_size
        self.algorithm_name = algorithm
        self.page_table = PageTable(num_frames)
        self.replacer = None  # initialised in run()

    # ------------------------------------------------------------------
    # Address translation helpers
    # ------------------------------------------------------------------

    def translate(self, virtual_address: int):
        """Return (page_number, offset) for a given virtual address."""
        page_number = virtual_address // self.page_size
        offset = virtual_address % self.page_size
        return page_number, offset

    def physical_address(self, frame: int, offset: int) -> int:
        return frame * self.page_size + offset

    # ------------------------------------------------------------------
    # Main simulation loop
    # ------------------------------------------------------------------

    def run(self, trace: list[int], access_types: list[str] | None = None) -> SimulatorResult:
        """
        Run the simulation over a list of virtual addresses.

        Args:
            trace: list of integer virtual addresses in access order.
            access_types: parallel list of "READ"/"WRITE" strings (optional).

        Returns:
            SimulatorResult with full statistics.
        """
        if access_types is None:
            access_types = ["READ"] * len(trace)

        # Optimal needs the full future trace at init time
        if self.algorithm_name == "OPT":
            pages = [va // self.page_size for va in trace]
            self.replacer = ALGORITHMS["OPT"](self.num_frames, future=pages)
        else:
            self.replacer = ALGORITHMS[self.algorithm_name](self.num_frames)

        self.page_table = PageTable(self.num_frames)
        result = SimulatorResult()

        for step, (va, atype) in enumerate(zip(trace, access_types)):
            page_num, offset = self.translate(va)
            result.total_accesses += 1

            if self.page_table.is_present(page_num):
                # ---- HIT ----
                result.hits += 1
                frame = self.page_table.get_frame(page_num)
                self.replacer.on_access(page_num)
                fault = False
            else:
                # ---- PAGE FAULT ----
                result.page_faults += 1
                fault = True

                if self.page_table.has_free_frame():
                    frame = self.page_table.allocate_free_frame(page_num)
                    self.replacer.on_load(page_num)
                else:
                    victim_page = self.replacer.evict()
                    frame = self.page_table.evict_page(victim_page)
                    self.page_table.load_page(page_num, frame)
                    self.replacer.on_load(page_num)

            pa = self.physical_address(frame, offset)
            result.access_log.append({
                "step": step + 1,
                "virtual_address": hex(va),
                "page": page_num,
                "offset": offset,
                "frame": frame,
                "physical_address": hex(pa),
                "access_type": atype,
                "fault": fault,
                "frames_in_use": self.page_table.frames_snapshot(),
            })

        return result
