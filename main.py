"""
Virtual Memory Simulator
========================
Entry point — launches the GUI or runs a quick CLI demo.

Usage:
    python main.py           # launch GUI
    python main.py --demo    # run CLI benchmark (no display needed)
"""

import sys


def run_demo():
    """Command-line benchmark: compare all 4 algorithms and print results."""
    from src.simulator import VirtualMemorySimulator, ALGORITHMS
    from src.trace_generator import generate_trace

    print("=" * 60)
    print("  Virtual Memory Simulator — CLI Benchmark")
    print("=" * 60)

    num_frames   = 4
    num_pages    = 16
    num_accesses = 500
    page_size    = 4096

    trace, atypes = generate_trace(
        num_accesses=num_accesses,
        num_pages=num_pages,
        page_size=page_size,
        seed=99,
    )

    print(f"\nTrace  : {num_accesses} accesses, {num_pages} pages, {num_frames} frames\n")

    for algo in ALGORITHMS:
        sim    = VirtualMemorySimulator(num_frames=num_frames, page_size=page_size, algorithm=algo)
        result = sim.run(trace, atypes)
        print(f"[{algo:5s}]  Faults={result.page_faults:4d}  "
              f"Fault Rate={result.fault_rate:.2%}  "
              f"Hit Rate={result.hit_rate:.2%}")

    print("\n" + "=" * 60)


def run_gui():
    from src.gui.app import launch
    launch()


if __name__ == "__main__":
    if "--demo" in sys.argv:
        run_demo()
    else:
        run_gui()
