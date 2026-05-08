"""
Visualization Module
====================
Produces charts and statistics from simulation results.
Requires: matplotlib, seaborn, numpy
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
from src.simulator import SimulatorResult


# -------------------------------------------------------------------------
# Colour palette (consistent across all charts)
# -------------------------------------------------------------------------
COLORS = {
    "FIFO":  "#E74C3C",
    "LRU":   "#2E75B6",
    "OPT":   "#27AE60",
    "Clock": "#F39C12",
}


# -------------------------------------------------------------------------
# 1. Page fault rate bar chart (algorithm comparison)
# -------------------------------------------------------------------------

def plot_fault_rate_comparison(results: dict[str, SimulatorResult], title: str = "Page Fault Rate Comparison"):
    """Bar chart comparing fault rates across algorithms."""
    names = list(results.keys())
    rates = [results[n].fault_rate * 100 for n in names]
    colors = [COLORS.get(n, "#888888") for n in names]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(names, rates, color=colors, edgecolor="white", linewidth=1.2, width=0.5)

    for bar, rate in zip(bars, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                f"{rate:.1f}%", ha="center", va="bottom", fontsize=11, fontweight="bold")

    ax.set_ylabel("Page Fault Rate (%)", fontsize=12)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_ylim(0, max(rates) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    return fig


# -------------------------------------------------------------------------
# 2. Cumulative page fault timeline
# -------------------------------------------------------------------------

def plot_fault_timeline(results: dict[str, SimulatorResult], title: str = "Cumulative Page Faults Over Time"):
    """Line chart of cumulative page faults for each algorithm."""
    fig, ax = plt.subplots(figsize=(10, 5))

    for name, result in results.items():
        cumulative = []
        count = 0
        for entry in result.access_log:
            if entry["fault"]:
                count += 1
            cumulative.append(count)
        ax.plot(cumulative, label=name, color=COLORS.get(name, "#888888"), linewidth=2)

    ax.set_xlabel("Memory Access Number", fontsize=12)
    ax.set_ylabel("Cumulative Page Faults", fontsize=12)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    return fig


# -------------------------------------------------------------------------
# 3. Page access frequency heat map
# -------------------------------------------------------------------------

def plot_access_heatmap(addresses: list[int], page_size: int = 4096,
                        num_pages: int = 20, title: str = "Page Access Frequency Heat Map"):
    """Heat map of how often each page was accessed."""
    page_counts = np.zeros(num_pages, dtype=int)
    for va in addresses:
        pg = va // page_size
        if 0 <= pg < num_pages:
            page_counts[pg] += 1

    matrix = page_counts.reshape(1, -1)
    fig, ax = plt.subplots(figsize=(14, 2))
    sns.heatmap(matrix, ax=ax, cmap="Blues", annot=True, fmt="d",
                xticklabels=[f"P{i}" for i in range(num_pages)],
                yticklabels=["Accesses"], linewidths=0.5, cbar_kws={"label": "Count"})
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.tight_layout()
    return fig


# -------------------------------------------------------------------------
# 4. Multi-frame comparison (fault rate vs frame count)
# -------------------------------------------------------------------------

def plot_frames_vs_faults(frame_results: dict[str, dict[int, float]],
                          title: str = "Page Fault Rate vs. Number of Frames"):
    """
    Line chart: x-axis = number of frames, y-axis = fault rate.
    frame_results = { algorithm_name: { num_frames: fault_rate, ... }, ... }
    """
    fig, ax = plt.subplots(figsize=(9, 5))

    for name, frame_data in frame_results.items():
        frames = sorted(frame_data.keys())
        rates = [frame_data[f] * 100 for f in frames]
        ax.plot(frames, rates, marker="o", label=name,
                color=COLORS.get(name, "#888888"), linewidth=2, markersize=7)

    ax.set_xlabel("Number of Physical Frames", fontsize=12)
    ax.set_ylabel("Page Fault Rate (%)", fontsize=12)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.legend(fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    return fig


# -------------------------------------------------------------------------
# 5. Frame state timeline (visual page table)
# -------------------------------------------------------------------------

def plot_frame_timeline(result: SimulatorResult, num_frames: int,
                        title: str = "Frame State Over Time"):
    """
    Grid chart: rows = frames, columns = accesses.
    Each cell shows which page is in that frame at that step.
    Page faults are highlighted.
    """
    steps = len(result.access_log)
    grid = np.full((num_frames, steps), fill_value=-1, dtype=int)

    for col, entry in enumerate(result.access_log):
        for row, page in enumerate(entry["frames_in_use"]):
            grid[row, col] = -1 if page is None else page

    fig, ax = plt.subplots(figsize=(max(10, steps * 0.4), num_frames + 1))
    cmap = plt.cm.get_cmap("tab20", 20)

    for row in range(num_frames):
        for col in range(steps):
            page = grid[row, col]
            color = cmap(page % 20) if page >= 0 else "#F0F0F0"
            rect = plt.Rectangle([col, row], 1, 1, color=color, ec="white", lw=0.5)
            ax.add_patch(rect)
            if page >= 0:
                ax.text(col + 0.5, row + 0.5, str(page), ha="center", va="center",
                        fontsize=7, fontweight="bold")

    # Mark page faults with a red dot on top
    for col, entry in enumerate(result.access_log):
        if entry["fault"]:
            ax.plot(col + 0.5, num_frames + 0.2, "rv", markersize=6)

    ax.set_xlim(0, steps)
    ax.set_ylim(0, num_frames + 0.6)
    ax.set_xlabel("Access Step", fontsize=11)
    ax.set_ylabel("Frame", fontsize=11)
    ax.set_yticks([i + 0.5 for i in range(num_frames)])
    ax.set_yticklabels([f"Frame {i}" for i in range(num_frames)])
    ax.set_title(title, fontsize=13, fontweight="bold")

    fault_patch = mpatches.Patch(color="red", label="Page Fault")
    ax.legend(handles=[fault_patch], loc="upper right", fontsize=9)
    plt.tight_layout()
    return fig


# -------------------------------------------------------------------------
# Convenience: save any figure
# -------------------------------------------------------------------------

def save_figure(fig, path: str, dpi: int = 150):
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")
