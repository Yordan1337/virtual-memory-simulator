"""
Trace Generator
===============
Generates synthetic memory access traces for simulation and testing.
"""

import random


def generate_trace(
    num_accesses: int = 1000,
    num_pages: int = 20,
    page_size: int = 4096,
    locality: float = 0.8,
    write_ratio: float = 0.3,
    seed: int | None = None,
) -> tuple[list[int], list[str]]:
    """
    Generate a synthetic virtual memory access trace.

    Args:
        num_accesses : Total number of memory accesses to generate.
        num_pages    : Number of distinct virtual pages in the address space.
        page_size    : Size of each page in bytes (default 4 KB).
        locality     : Probability [0,1] of re-accessing a recent page
                       (simulates temporal locality).
        write_ratio  : Fraction of accesses that are WRITEs.
        seed         : Random seed for reproducibility.

    Returns:
        (addresses, access_types) — two parallel lists.
    """
    rng = random.Random(seed)
    addresses: list[int] = []
    access_types: list[str] = []

    recent_pages: list[int] = []
    working_set_size = max(1, num_pages // 4)

    for _ in range(num_accesses):
        # Choose page with locality bias
        if recent_pages and rng.random() < locality:
            page = rng.choice(recent_pages[-working_set_size:])
        else:
            page = rng.randint(0, num_pages - 1)

        offset = rng.randint(0, page_size - 1)
        va = page * page_size + offset

        atype = "WRITE" if rng.random() < write_ratio else "READ"

        addresses.append(va)
        access_types.append(atype)
        recent_pages.append(page)

    return addresses, access_types


def load_trace_from_file(path: str) -> tuple[list[int], list[str]]:
    """
    Load a trace from a plain-text file.

    File format (one access per line):
        <hex_or_decimal_address> [READ|WRITE]

    Lines starting with '#' are treated as comments.
    """
    addresses: list[int] = []
    access_types: list[str] = []

    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            addr_str = parts[0]
            atype = parts[1].upper() if len(parts) > 1 else "READ"

            # Accept both hex (0x...) and decimal
            addr = int(addr_str, 16) if addr_str.startswith("0x") else int(addr_str)
            addresses.append(addr)
            access_types.append(atype)

    return addresses, access_types


def save_trace_to_file(path: str, addresses: list[int], access_types: list[str]):
    """Save a trace to a plain-text file (human-readable hex format)."""
    with open(path, "w") as f:
        f.write("# Virtual Memory Access Trace\n")
        f.write("# Format: <virtual_address_hex> <READ|WRITE>\n")
        for va, atype in zip(addresses, access_types):
            f.write(f"{hex(va)} {atype}\n")
