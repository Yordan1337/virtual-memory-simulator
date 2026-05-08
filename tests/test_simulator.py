"""
Unit & Integration Tests — Virtual Memory Simulator
====================================================
Run with:  pytest tests/ -v
"""

import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.simulator import VirtualMemorySimulator
from src.page_table import PageTable
from src.trace_generator import generate_trace
from src.algorithms.fifo import FIFOReplacer
from src.algorithms.lru import LRUReplacer
from src.algorithms.optimal import OptimalReplacer
from src.algorithms.clock import ClockReplacer


# ─────────────────────────────────────────────────────────────────────────────
# Page Table Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestPageTable:
    def test_initially_empty(self):
        pt = PageTable(4)
        assert pt.has_free_frame()
        assert not pt.is_present(0)

    def test_allocate_and_lookup(self):
        pt = PageTable(4)
        frame = pt.allocate_free_frame(page=7)
        assert pt.is_present(7)
        assert pt.get_frame(7) == frame

    def test_evict_frees_frame(self):
        pt = PageTable(2)
        pt.allocate_free_frame(5)
        pt.allocate_free_frame(6)
        assert not pt.has_free_frame()
        frame = pt.evict_page(5)
        assert not pt.is_present(5)
        assert pt.has_free_frame()

    def test_full_then_evict_load(self):
        pt = PageTable(2)
        f0 = pt.allocate_free_frame(0)
        f1 = pt.allocate_free_frame(1)
        freed = pt.evict_page(0)
        pt.load_page(2, freed)
        assert pt.is_present(2)
        assert not pt.is_present(0)

    def test_snapshot_length(self):
        pt = PageTable(3)
        assert len(pt.frames_snapshot()) == 3


# ─────────────────────────────────────────────────────────────────────────────
# FIFO Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestFIFO:
    def test_evicts_oldest(self):
        r = FIFOReplacer(3)
        r.on_load(1); r.on_load(2); r.on_load(3)
        assert r.evict() == 1   # 1 was loaded first

    def test_hit_does_not_change_order(self):
        r = FIFOReplacer(3)
        r.on_load(1); r.on_load(2); r.on_load(3)
        r.on_access(1)          # hit on 1 — FIFO ignores this
        assert r.evict() == 1   # still evicts 1

    def test_empty_raises(self):
        r = FIFOReplacer(2)
        with pytest.raises(RuntimeError):
            r.evict()


# ─────────────────────────────────────────────────────────────────────────────
# LRU Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestLRU:
    def test_evicts_least_recently_used(self):
        r = LRUReplacer(3)
        r.on_load(1); r.on_load(2); r.on_load(3)
        r.on_access(1)          # 1 is now most recent
        assert r.evict() == 2   # 2 is least recent

    def test_multiple_evictions(self):
        r = LRUReplacer(3)
        r.on_load(10); r.on_load(20); r.on_load(30)
        r.on_access(10); r.on_access(30)
        assert r.evict() == 20

    def test_empty_raises(self):
        r = LRUReplacer(2)
        with pytest.raises(RuntimeError):
            r.evict()


# ─────────────────────────────────────────────────────────────────────────────
# Optimal Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestOptimal:
    def test_evicts_page_not_used_in_future(self):
        # future: pages 1 and 2 appear again; page 3 never appears
        future = [0, 0, 0, 1, 0, 2, 0]
        r = OptimalReplacer(3, future=future)
        r.on_load(1); r.on_load(2); r.on_load(3)
        # After 3 on_load calls, _current_step == 3
        # future[3:] = [1, 0, 2, 0] → page 3 never appears → evict 3
        victim = r.evict()
        assert victim == 3

    def test_evicts_farthest_next_use(self):
        future = [0, 1, 2, 3, 0, 2]  # page 1 is used next at index 1, page 3 at index 3
        r = OptimalReplacer(3, future=future)
        r._current_step = 4    # we are at step 4
        r._loaded = {0, 2, 3}
        victim = r.evict()
        assert victim == 3     # 3 is never used after step 4


# ─────────────────────────────────────────────────────────────────────────────
# Clock Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestClock:
    def test_second_chance_logic(self):
        r = ClockReplacer(3)
        r.on_load(1); r.on_load(2); r.on_load(3)
        # ref bits: all 1 after loading (hand has wrapped)
        # First evict should clear bits and wrap before finding 0
        # Reset hand and ref bits manually for predictable test
        r._hand = 0
        r._ref_bit = [0, 1, 1]  # frame 0 has no ref bit → evict immediately
        victim = r.evict()
        assert victim == 1

    def test_evict_then_load(self):
        r = ClockReplacer(2)
        r.on_load(10); r.on_load(20)
        r._ref_bit = [0, 0]
        r._hand = 0
        v = r.evict()
        assert v == 10
        r.on_load(30)
        assert r._frames[0] == 30


# ─────────────────────────────────────────────────────────────────────────────
# Simulator Integration Tests
# ─────────────────────────────────────────────────────────────────────────────

class TestSimulator:
    def _make_trace(self, pages, page_size=4096):
        """Build a simple virtual-address trace from a page-number list."""
        return [p * page_size for p in pages], ["READ"] * len(pages)

    def test_no_faults_when_all_fit(self):
        trace, atypes = self._make_trace([0, 1, 2])
        sim = VirtualMemorySimulator(num_frames=4, algorithm="LRU")
        r = sim.run(trace, atypes)
        assert r.page_faults == 3      # cold misses only
        assert r.hits == 0

    def test_repeated_access_no_extra_faults(self):
        pages = [0, 1, 2, 0, 1, 2]
        trace, atypes = self._make_trace(pages)
        sim = VirtualMemorySimulator(num_frames=4, algorithm="LRU")
        r = sim.run(trace, atypes)
        assert r.page_faults == 3     # only initial cold misses
        assert r.hits == 3

    def test_total_accesses_correct(self):
        trace, atypes = generate_trace(num_accesses=300, seed=1)
        sim = VirtualMemorySimulator(num_frames=8, algorithm="FIFO")
        r = sim.run(trace, atypes)
        assert r.total_accesses == 300
        assert r.page_faults + r.hits == 300

    def test_opt_le_lru_fault_rate(self):
        """OPT must have fault rate <= LRU (it is the theoretical optimum)."""
        trace, atypes = generate_trace(num_accesses=500, num_pages=12, seed=7)
        sim_lru = VirtualMemorySimulator(num_frames=4, algorithm="LRU")
        sim_opt = VirtualMemorySimulator(num_frames=4, algorithm="OPT")
        r_lru = sim_lru.run(trace, atypes)
        r_opt = sim_opt.run(trace, atypes)
        assert r_opt.fault_rate <= r_lru.fault_rate

    def test_all_algorithms_run_without_error(self):
        trace, atypes = generate_trace(num_accesses=200, seed=42)
        for algo in ["FIFO", "LRU", "OPT", "Clock"]:
            sim = VirtualMemorySimulator(num_frames=4, algorithm=algo)
            r = sim.run(trace, atypes)
            assert r.total_accesses == 200

    def test_invalid_algorithm_raises(self):
        with pytest.raises(ValueError):
            VirtualMemorySimulator(num_frames=4, algorithm="RANDOM")

    def test_invalid_frames_raises(self):
        with pytest.raises(ValueError):
            VirtualMemorySimulator(num_frames=0, algorithm="LRU")

    def test_access_log_fields(self):
        trace, atypes = self._make_trace([0, 1, 0])
        sim = VirtualMemorySimulator(num_frames=4, algorithm="LRU")
        r = sim.run(trace, atypes)
        required = {"step", "virtual_address", "page", "offset",
                    "frame", "physical_address", "access_type", "fault", "frames_in_use"}
        for entry in r.access_log:
            assert required.issubset(entry.keys())
