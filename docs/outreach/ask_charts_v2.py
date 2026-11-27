"""New charts for the 2026-11-27 outreach PDF, from person-free data only:
  img/v2/impact.png  how much each trait's score says (GWAS impact, cluster_analysis/inheritance/gwas_impact.py), by level
    python docs/outreach/ask_charts_v2.py"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from cluster_analysis.inheritance import gwas_impact  # noqa: E402

for f in ("segoeui.ttf", "segoeuib.ttf"):
    p = os.path.join(r"C:\Windows\Fonts", f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10.5, "axes.edgecolor": "#c9d1da", "axes.labelcolor": "#4a5462",
                     "xtick.color": "#4a5462", "ytick.color": "#4a5462", "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlecolor": "#1d2430", "axes.titlelocation": "left", "axes.titlepad": 12})
TEAL, SAND, GREY, GRID = "#0f766e", "#e0b25b", "#9aa5b1", "#e6eaef"


def impact():
    imp = gwas_impact.load()
    vals = np.array([100 * r["r2_lead"] for r in imp.values() if not r.get("flag") and r.get("r2_lead") is not None])
    s = gwas_impact.summary()["all"]
    fig, ax = plt.subplots(figsize=(10, 3.7), dpi=160)
    bins = np.arange(0, 20.5, 0.5)
    n, edges, patches = ax.hist(np.clip(vals, 0, 20), bins=bins, edgecolor="white", linewidth=0.6)
    for p, left in zip(patches, edges[:-1]):
        p.set_facecolor(GREY if left < 3 else SAND if left < 8 else TEAL)
    for x in (3, 8):
        ax.axvline(x, color="#4a5462", linewidth=0.8, linestyle=(0, (3, 3)))
    top = n.max()
    ax.text(1.5, top * 0.95, f"little\n{s['levels']['little']:,} traits", ha="center", va="top", fontsize=9.5, color="#4a5462")
    ax.text(5.5, top * 0.95, f"modest\n{s['levels']['modest']:,} traits", ha="center", va="top", fontsize=9.5, color="#8a6418")
    ax.text(14, top * 0.95, f"high\n{s['levels']['high']:,} traits", ha="center", va="top", fontsize=9.5, color=TEAL, fontweight="bold")
    ax.annotate(f"median {s['median']}%", xy=(s["median"], top * 0.62), xytext=(s["median"] + 2.6, top * 0.72), fontsize=9,
                arrowprops={"arrowstyle": "-", "color": "#4a5462", "lw": 0.8})
    ax.set_xlim(0, 20)
    ax.set_xticks([0, 3, 5, 8, 10, 15, 20])
    ax.set_xticklabels(["0%", "3%", "5%", "8%", "10%", "15%", "20%+"])
    ax.set_xlabel("share of the differences between people that the study's strongest variants explain")
    ax.set_ylabel("traits")
    ax.set_title(f"How much each of {s['traits']:,} trait scores says")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    out = os.path.join(HERE, "img", "v2", "impact.png")
    fig.savefig(out)
    print(out)


if __name__ == "__main__":
    impact()
