"""
Virtual Memory Simulator — Graphical User Interface
====================================================
Built with Tkinter (Python standard library).

Run:
    python -m src.gui.app
or:
    python main.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading

from src.simulator import VirtualMemorySimulator, ALGORITHMS
from src.trace_generator import generate_trace, load_trace_from_file


# ─────────────────────────────────────────────────────────────────────────────
# Colour scheme
# ─────────────────────────────────────────────────────────────────────────────
BG       = "#F4F6FB"
HEADER   = "#1F3864"
ACCENT   = "#2E75B6"
HIT_CLR  = "#27AE60"
FAULT_CLR= "#E74C3C"
EMPTY_CLR= "#CCCCCC"
TEXT_CLR = "#1A1A2E"


class VirtualMemoryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Virtual Memory Simulator")
        self.geometry("1100x700")
        self.configure(bg=BG)
        self.resizable(True, True)

        self._trace   = []
        self._atypes  = []
        self._result  = None
        self._step    = 0

        self._build_header()
        self._build_controls()
        self._build_main_area()
        self._build_status_bar()

    # ─────────────────────────────────────────────────────────────────────────
    # Layout builders
    # ─────────────────────────────────────────────────────────────────────────

    def _build_header(self):
        hdr = tk.Frame(self, bg=HEADER, height=56)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Virtual Memory Simulator", font=("Arial", 18, "bold"),
                 bg=HEADER, fg="white").pack(side="left", padx=20, pady=10)
        tk.Label(hdr, text="FIFO · LRU · OPT · Clock", font=("Arial", 11),
                 bg=HEADER, fg="#A0C4E8").pack(side="right", padx=20, pady=14)

    def _build_controls(self):
        ctrl = tk.Frame(self, bg=BG, pady=8)
        ctrl.pack(fill="x", padx=16)

        # ── Row 1: simulation parameters ──────────────────────────────────
        row1 = tk.Frame(ctrl, bg=BG)
        row1.pack(fill="x", pady=4)

        self._add_label_combo(row1, "Algorithm:", list(ALGORITHMS.keys()),
                              "LRU", "_algo_var", width=8)
        self._add_label_spinbox(row1, "Frames:", 1, 32, 4, "_frames_var")
        self._add_label_spinbox(row1, "Pages:", 2, 64, 16, "_pages_var")
        self._add_label_spinbox(row1, "Accesses:", 10, 10000, 200, "_accesses_var")
        self._add_label_spinbox(row1, "Page Size (B):", 256, 65536, 4096,
                                "_psize_var", step=256)

        # ── Row 2: action buttons ─────────────────────────────────────────
        row2 = tk.Frame(ctrl, bg=BG)
        row2.pack(fill="x", pady=4)

        btn_cfg = dict(font=("Arial", 10, "bold"), relief="flat",
                       cursor="hand2", padx=12, pady=4)

        tk.Button(row2, text="▶  Generate & Run", bg=ACCENT, fg="white",
                  command=self._run_simulation, **btn_cfg).pack(side="left", padx=4)
        tk.Button(row2, text="📂  Load Trace File", bg="#555", fg="white",
                  command=self._load_file, **btn_cfg).pack(side="left", padx=4)
        tk.Button(row2, text="⏮  Reset", bg="#888", fg="white",
                  command=self._reset_step, **btn_cfg).pack(side="left", padx=4)
        tk.Button(row2, text="⏭  Step", bg=HEADER, fg="white",
                  command=self._next_step, **btn_cfg).pack(side="left", padx=4)

    def _build_main_area(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=16, pady=4)

        # Left: frame grid + stats
        left = tk.Frame(main, bg=BG, width=260)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="Physical Frames", font=("Arial", 11, "bold"),
                 bg=BG, fg=HEADER).pack(anchor="w", pady=(0, 4))
        self._frame_canvas = tk.Canvas(left, bg="white", highlightthickness=1,
                                       highlightbackground="#CCC")
        self._frame_canvas.pack(fill="both", expand=True)

        tk.Label(left, text="Statistics", font=("Arial", 11, "bold"),
                 bg=BG, fg=HEADER).pack(anchor="w", pady=(8, 2))
        self._stats_text = tk.Text(left, height=8, font=("Courier", 10),
                                   bg="#EEF3FA", relief="flat", state="disabled")
        self._stats_text.pack(fill="x")

        # Right: access log table
        right = tk.Frame(main, bg=BG)
        right.pack(side="right", fill="both", expand=True, padx=(12, 0))

        tk.Label(right, text="Access Log", font=("Arial", 11, "bold"),
                 bg=BG, fg=HEADER).pack(anchor="w", pady=(0, 4))

        cols = ("Step", "Virtual Addr", "Page", "Offset", "Frame",
                "Physical Addr", "Type", "Result")
        self._tree = ttk.Treeview(right, columns=cols, show="headings", height=22)
        widths = [50, 110, 60, 70, 60, 110, 60, 80]
        for col, w in zip(cols, widths):
            self._tree.heading(col, text=col)
            self._tree.column(col, width=w, anchor="center")

        self._tree.tag_configure("fault", background="#FDECEA")
        self._tree.tag_configure("hit",   background="#EAF7EC")

        vsb = ttk.Scrollbar(right, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self._tree.pack(fill="both", expand=True)

    def _build_status_bar(self):
        self._status_var = tk.StringVar(value="Ready — configure parameters and click Generate & Run.")
        bar = tk.Frame(self, bg="#DDE4EF", height=24)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self._status_var, font=("Arial", 9),
                 bg="#DDE4EF", fg=TEXT_CLR, anchor="w").pack(fill="x", padx=10)

    # ─────────────────────────────────────────────────────────────────────────
    # Widget factory helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _add_label_combo(self, parent, label, values, default, varname, width=10):
        tk.Label(parent, text=label, bg=BG, font=("Arial", 10)).pack(side="left", padx=(8, 2))
        var = tk.StringVar(value=default)
        setattr(self, varname, var)
        ttk.Combobox(parent, textvariable=var, values=values, width=width,
                     state="readonly").pack(side="left", padx=(0, 8))

    def _add_label_spinbox(self, parent, label, from_, to, default, varname, step=1):
        tk.Label(parent, text=label, bg=BG, font=("Arial", 10)).pack(side="left", padx=(8, 2))
        var = tk.IntVar(value=default)
        setattr(self, varname, var)
        tk.Spinbox(parent, from_=from_, to=to, textvariable=var,
                   increment=step, width=7, font=("Arial", 10)).pack(side="left", padx=(0, 8))

    # ─────────────────────────────────────────────────────────────────────────
    # Core actions
    # ─────────────────────────────────────────────────────────────────────────

    def _run_simulation(self):
        try:
            algo     = self._algo_var.get()
            frames   = int(self._frames_var.get())
            pages    = int(self._pages_var.get())
            accesses = int(self._accesses_var.get())
            psize    = int(self._psize_var.get())
        except (ValueError, tk.TclError) as e:
            messagebox.showerror("Invalid Input", str(e))
            return

        self._status_var.set("Running simulation…")
        self.update_idletasks()

        if not self._trace:
            self._trace, self._atypes = generate_trace(
                num_accesses=accesses, num_pages=pages,
                page_size=psize, seed=42
            )

        sim = VirtualMemorySimulator(num_frames=frames, page_size=psize, algorithm=algo)
        self._result = sim.run(self._trace, self._atypes)
        self._step = 0

        self._refresh_table_full()
        self._refresh_frame_grid(self._result.access_log[-1]["frames_in_use"])
        self._refresh_stats()
        self._status_var.set(
            f"Done — {self._result.total_accesses} accesses | "
            f"{self._result.page_faults} faults | "
            f"Fault rate: {self._result.fault_rate:.2%}"
        )

    def _load_file(self):
        path = filedialog.askopenfilename(filetypes=[("Trace files", "*.txt"), ("All", "*.*")])
        if not path:
            return
        try:
            from src.trace_generator import load_trace_from_file
            self._trace, self._atypes = load_trace_from_file(path)
            self._status_var.set(f"Loaded {len(self._trace)} accesses from {path}")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _reset_step(self):
        self._step = 0
        if self._result:
            self._refresh_table_up_to(0)
            empty = [None] * len(self._result.access_log[0]["frames_in_use"])
            self._refresh_frame_grid(empty)

    def _next_step(self):
        if not self._result:
            messagebox.showinfo("No simulation", "Run a simulation first.")
            return
        if self._step >= len(self._result.access_log):
            messagebox.showinfo("Done", "End of trace reached.")
            return
        entry = self._result.access_log[self._step]
        self._append_row(entry)
        self._refresh_frame_grid(entry["frames_in_use"])
        self._step += 1
        self._status_var.set(
            f"Step {self._step}/{len(self._result.access_log)} — "
            f"{'PAGE FAULT' if entry['fault'] else 'HIT'} — "
            f"VA={entry['virtual_address']}  PA={entry['physical_address']}"
        )

    # ─────────────────────────────────────────────────────────────────────────
    # Rendering helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _refresh_table_full(self):
        for row in self._tree.get_children():
            self._tree.delete(row)
        for entry in self._result.access_log:
            self._append_row(entry)
        # Scroll to top
        if self._tree.get_children():
            self._tree.see(self._tree.get_children()[0])

    def _refresh_table_up_to(self, step):
        for row in self._tree.get_children():
            self._tree.delete(row)
        for entry in self._result.access_log[:step]:
            self._append_row(entry)

    def _append_row(self, entry):
        tag = "fault" if entry["fault"] else "hit"
        result_str = "FAULT" if entry["fault"] else "HIT"
        values = (
            entry["step"],
            entry["virtual_address"],
            entry["page"],
            entry["offset"],
            entry["frame"],
            entry["physical_address"],
            entry["access_type"],
            result_str,
        )
        iid = self._tree.insert("", "end", values=values, tags=(tag,))
        self._tree.see(iid)

    def _refresh_frame_grid(self, frames_in_use):
        c = self._frame_canvas
        c.delete("all")
        c.update_idletasks()
        w = c.winfo_width() or 240
        h = c.winfo_height() or 400
        n = len(frames_in_use)
        if n == 0:
            return
        cell_h = min(40, h // n)
        cell_w = w - 20

        for i, page in enumerate(frames_in_use):
            y0 = 8 + i * (cell_h + 4)
            y1 = y0 + cell_h
            color = ACCENT if page is not None else EMPTY_CLR
            c.create_rectangle(10, y0, 10 + cell_w, y1, fill=color,
                                outline="white", width=2)
            label = f"Frame {i}:  {'—' if page is None else f'Page {page}'}"
            c.create_text(14 + cell_w // 2, (y0 + y1) // 2, text=label,
                          fill="white", font=("Arial", 9, "bold"))

    def _refresh_stats(self):
        r = self._result
        text = (
            f"Algorithm   : {self._algo_var.get()}\n"
            f"Frames      : {self._frames_var.get()}\n"
            f"Accesses    : {r.total_accesses}\n"
            f"Page Faults : {r.page_faults}\n"
            f"Hits        : {r.hits}\n"
            f"Fault Rate  : {r.fault_rate:.2%}\n"
            f"Hit Rate    : {r.hit_rate:.2%}"
        )
        self._stats_text.configure(state="normal")
        self._stats_text.delete("1.0", "end")
        self._stats_text.insert("end", text)
        self._stats_text.configure(state="disabled")


# ─────────────────────────────────────────────────────────────────────────────

def launch():
    app = VirtualMemoryApp()
    app.mainloop()


if __name__ == "__main__":
    launch()
