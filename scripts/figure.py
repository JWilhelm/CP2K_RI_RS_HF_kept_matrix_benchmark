"""Time of the Hartree-Fock exchange and of the whole calculation before and after the pull request.
Usage: python3 figure.py results.csv figure.png [shortest run time (s) of the calculations shown]"""
import csv, re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "custom",
                     "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic"})
NAMES = {"alkane_10": "C$_{10}$H$_{22}$", "alkane_20": "C$_{20}$H$_{42}$", "alkane_40": "C$_{40}$H$_{82}$", "alkane_80": "C$_{80}$H$_{162}$",
         "diamond_0": "C$_{10}$H$_{16}$", "diamond_1": "C$_{26}$H$_{32}$", "diamond_2": "C$_{84}$H$_{64}$", "diamond_3": "C$_{148}$H$_{96}$"}
BASIS = {"D": "DZ", "T": "TZ"}

def label(test):
    if test.startswith("PBE0_H2O64"): return "64 H$_2$O, periodic, PBE0"
    if test.startswith("HSE06_Si216"): return "Si$_{216}$, periodic, HSE06"
    kind, size, basis = re.match(r"HF_(\w+?)_(\d+)_(\w)", test).groups()
    name = f"{size} H$_2$O" if kind == "water" else NAMES[f"{kind}_{size}"]
    return f"{name}, {BASIS[basis]}"

data = {}
for row in csv.DictReader(open(sys.argv[1])):
    data.setdefault(row["test"], {})[row["version"]] = row
done = [t for t, d in data.items() if len(d) == 2 and all(d[v]["exit_code"] == "0" and d[v]["time_s"] for v in d)]
for test in data:
    if test not in done: print("not in the figure:", test, {v: d["exit_code"] for v, d in data[test].items()})
done.sort(key=lambda t: float(data[t]["before"]["time_s"]))
smallest_time = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0  # s
groups = [[t for t in done if low <= float(data[t]["before"]["time_s"]) < high]
          for low, high in ((smallest_time, 20.0), (max(20.0, smallest_time), 200.0), (200.0, 1.0E9))]
groups = [g for g in groups if g]
panels = [("exchange_s", "Hartree-Fock exchange, all SCF steps (s)"), ("time_s", "whole calculation (s)")]
versions = [(0.2, "before", "0.55", "current CP2K master"), (-0.2, "after", "tab:blue", "this pull request")]

def tick_spacing(longest):
    """largest of 1, 2, 5, 10, ... that gives at least four intervals"""
    return max(m*10**p for p in range(4) for m in (1, 2, 5) if m*10**p <= max(longest/4, 1))

fig, axes = plt.subplots(len(groups), 2, figsize=(7.0, 0.25*sum(map(len, groups)) + 0.75*len(groups)), sharey="row",
                         gridspec_kw=dict(height_ratios=[len(g) + 0.2 for g in groups]))
for irow, group in enumerate(groups):
    for icol, (key, title) in enumerate(panels):
        ax = axes[irow][icol]
        for shift, version, color, name in versions:
            ax.barh([i + shift for i in range(len(group))], [float(data[t][version][key]) for t in group], 0.4,
                    color=color, label=name)
        longest = max(float(data[t][v][key]) for t in group for v in ("before", "after"))
        ax.xaxis.set_major_locator(MultipleLocator(tick_spacing(longest))); ax.set_xlabel(title)
        ax.grid(True, axis="x", color="0.85", linewidth=0.5); ax.set_axisbelow(True)
        ax.set_title(f"({'abcdef'[2*irow + icol]})", loc="left", fontsize=9)
    axes[irow][0].set_yticks(range(len(group)), [label(t) for t in group]); axes[irow][0].set_ylim(-0.6, len(group) - 0.4)
axes[0][0].legend(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1, loc="lower right")
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=250)
