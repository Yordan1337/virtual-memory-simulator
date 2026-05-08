# Virtual Memory Simulator

A fully interactive simulator for virtual memory management, demonstrating virtual-to-physical address translation and four classic page replacement algorithms.

## Features

- **Four page replacement algorithms**: FIFO, LRU, Optimal (OPT), Clock
- **Interactive GUI** built with Tkinter — step through accesses one at a time or run the full trace
- **Real-time frame visualisation** — see which pages occupy which physical frames
- **Full access log** with virtual address, physical address, page fault indicator, and more
- **Statistics**: fault rate, hit rate, total accesses
- **Trace generator** — synthetic traces with configurable locality and write ratio
- **File loader** — import your own `.txt` trace files
- **Benchmark mode** — CLI comparison of all algorithms without a display

---

## Project Structure

```
virtual-memory-simulator/
├── main.py                  # Entry point (GUI or --demo)
├── requirements.txt
├── .gitignore
├── data/
│   └── sample_trace.txt     # Example trace file
├── src/
│   ├── simulator.py         # Core simulation engine
│   ├── page_table.py        # Page table (virtual → physical mapping)
│   ├── trace_generator.py   # Synthetic trace generation & file I/O
│   ├── visualizer.py        # Matplotlib/Seaborn charts
│   ├── algorithms/
│   │   ├── fifo.py
│   │   ├── lru.py
│   │   ├── optimal.py
│   │   └── clock.py
│   └── gui/
│       └── app.py           # Tkinter GUI
└── tests/
    └── test_simulator.py    # Pytest unit & integration tests
```

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/virtual-memory-simulator.git
cd virtual-memory-simulator

# 2. (Optional) create a virtual environment
python -m venv venv
venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Launch the GUI
```bash
python main.py
```

### Run the CLI benchmark (no display required)
```bash
python main.py --demo
```

### Run tests
```bash
pytest tests/ -v
```

---

## Algorithms

| Algorithm | Eviction Policy | Notes |
|-----------|----------------|-------|
| **FIFO** | Oldest loaded page | Simple; susceptible to Belady's anomaly |
| **LRU** | Least recently accessed | Approximates OPT well; no Belady's anomaly |
| **OPT** | Page with farthest next use | Theoretical optimum; requires future knowledge |
| **Clock** | First unreferenced in circular scan | Practical LRU approximation; O(1) amortised |

---

## Trace File Format

One access per line:
```
# Comments start with #
0x00001000 READ
0x00002000 WRITE
0x00001010 READ
```

---

## License

MIT License. See `LICENSE` for details.
