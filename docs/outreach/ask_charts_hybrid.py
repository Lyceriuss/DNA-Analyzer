"""Charts for the hybrid outreach PDF (ask_pdf_hybrid.py), in the deck's colours:
  img/v2/cancer_digest.png  XY_1's eight cancer scores as Ask's my_scores tool returns them (cluster_analysis/agent/
                            providers.cancers), each placed on one shared scale, labelled "Top N% · higher risk" or
                            "Bottom N% · lower risk" from the exact percentile. XY_1 consents to outreach (CLAUDE.md).
  img/v2/child_digest.png   what a child of XX_1 and XY_1 could inherit on the traits Ask was asked about: each parent's
                            place, the child's most likely place and the fields 8 in 10 and 98 in 100 children land in,
                            with each score's impact, from the pair's predictions (inheritance/predict.py). XX_1 and XY_1
                            consent; never XX_2.
  img/v2/report_fan.png     the first pages of Ask's "Save as PDF" for XY_1's cancer conversation, fanned out.
  img/v2/trio_digest.png    the sealed forecast checked on a public 1000 Genomes trio (CEU: NA12892, NA12891, daughter
                            NA12878), all three imputed as strangers (DNA_IMPUTE_EXCLUDE): forecast and actual place.
    python docs/outreach/ask_charts_hybrid.py"""
import json
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from cluster_analysis.agent import providers  # noqa: E402

for f in ("segoeui.ttf", "segoeuib.ttf", "seguisb.ttf"):
    p = os.path.join(r"C:\Windows\Fonts", f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
INK, MUTED, BLUE, LINE, PALE = "#14182b", "#5c6378", "#3451c6", "#d8dcea", "#eef1fb"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "text.color": INK, "axes.edgecolor": LINE,
                     "xtick.color": MUTED, "ytick.color": INK})
WHO = "XY_1"


def label(p):
    """The results rule: "Top N%" or "Bottom N%" with the trait's direction, from the exact percentile."""
    return f"Top {100 - p:g}% \u00b7 higher risk" if p >= 50 else f"Bottom {p:g}% \u00b7 lower risk"


def cancer_digest(out):
    cards = providers.cancers(WHO)
    rows = []
    for c in cards:
        m = re.search(r"from (\d+) of (\d+) variants", " ".join(c["known"]))
        rows.append((c["title"], c["value"], c["level"], (int(m.group(1)), int(m.group(2))) if m else None))
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=170)
    ax.axvspan(0, 100, color=PALE, zorder=0)
    ax.axvline(50, color=MUTED, linewidth=0.9, linestyle=(0, (3, 3)), zorder=1)
    for i, (title, p, level, read) in enumerate(rows):
        hot = level in ("high", "raised")
        col = BLUE if hot else "#9aa3b8"
        ax.plot([50, p], [i, i], color=col, linewidth=2.2, solid_capstyle="round", zorder=2)
        ax.scatter([p], [i], s=150 if hot else 95, color=col, edgecolor="white", linewidth=1.5, zorder=3)
        ax.text(103, i + 0.08, label(p), va="center", ha="left", fontsize=11.5,
                fontweight="bold" if hot else "normal", color=INK if hot else MUTED)
        if read:
            ax.text(103, i - 0.32, f"{read[0]} of {read[1]} variants read", va="center", ha="left", fontsize=8.6, color=MUTED)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xticks([0, 50, 100], ["lower risk", "average", "higher risk"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=12)
    ax.tick_params(axis="x", length=0, labelsize=10.5)
    ax.scatter([], [], s=90, color=BLUE, label="worth attention in the answer")
    ax.scatter([], [], s=60, color="#9aa3b8", label="in the usual range")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5, handletextpad=0.3,
              borderaxespad=0.2, labelcolor=MUTED)
    fig.subplots_adjust(left=0.2, right=0.74, top=0.92, bottom=0.08)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return rows


PAIR = os.path.join("data", "output", "cluster_analysis_GRCh38", "pairs", "XX_1__XY_1", "inh_predictions.json")
# (study id, name on the chart, words for the low and high side)
CHILD = [("OBA_VT0001253", "Height", "shorter", "taller"),
         ("EFO_0004995", "Lean mass", "less lean mass", "more lean mass"),
         ("EFO_0004611", "LDL cholesterol", "lower LDL", "higher LDL"),
         ("EFO_0004340", "Body mass index", "lower BMI", "higher BMI"),
         ("EFO_0004338", "Body weight", "lower", "higher"),
         ("MONDO_0002898", "Skin cancer, non-epithelial", "lower risk", "higher risk"),
         ("EFO_0004344", "Birth weight", "lower", "higher"),
         ("MONDO_0004992", "Cancer (general)", "lower risk", "higher risk"),
         ("MONDO_0001187", "Bladder cancer", "lower risk", "higher risk")]
XXC, XYC = "#e0a243", "#4fb3a9"   # the explorer's colours for the XX and XY parent


def place(p, low, high):
    return f"Top {round(100 - p)}% · {high}" if p >= 50 else f"Bottom {round(p)}% · {low}"


def child_digest(out):
    rows = {r["id"]: r for r in json.load(open(PAIR, encoding="utf-8"))}
    data = [(rows[i], name, lo, hi) for i, name, lo, hi in CHILD]
    fig, ax = plt.subplots(figsize=(9.6, 6.2), dpi=170)
    n = len(data)
    for k, (r, name, lo, hi) in enumerate(data):
        y = n - 1 - k
        ax.plot([r["child_lo98"], r["child_hi98"]], [y, y], color="#c9d0e6", linewidth=9, solid_capstyle="butt", zorder=1)
        ax.plot([r["child_lo"], r["child_hi"]], [y, y], color="#7f93dc", linewidth=9, solid_capstyle="butt", zorder=2)
        ax.scatter([r["child_pct"]], [y], s=90, color=BLUE, edgecolor="white", linewidth=1.5, zorder=4)
        ax.scatter([r["XX_pct"]], [y + 0.3], marker="v", s=55, color=XXC, zorder=3)
        ax.scatter([r["XY_pct"]], [y - 0.3], marker="^", s=55, color=XYC, zorder=3)
        imp = r["impact"]
        lvl = "high" if imp >= 8 else "modest" if imp >= 3 else "little"
        ax.text(103, y + 0.13, place(r["child_pct"], lo, hi), va="center", fontsize=10.5, fontweight="bold", color=INK)
        ax.text(103, y - 0.25, f"impact {imp:.1f}%, {lvl}", va="center", fontsize=8.8,
                color=BLUE if lvl == "high" else MUTED)
    ax.axvline(50, color=MUTED, linewidth=0.9, linestyle=(0, (3, 3)), zorder=0)
    ax.set_yticks(range(n), [d[1] for d in data][::-1])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xticks([0, 50, 100], ["lower", "average", "higher"])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=11.5)
    ax.tick_params(axis="x", length=0, labelsize=10)
    ax.scatter([], [], marker="v", s=45, color=XXC, label="XX_1")
    ax.scatter([], [], marker="^", s=45, color=XYC, label="XY_1")
    ax.scatter([], [], s=60, color=BLUE, label="a child, most likely")
    ax.plot([], [], color="#7f93dc", linewidth=7, label="8 in 10 children")
    ax.plot([], [], color="#c9d0e6", linewidth=7, label="98 in 100")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=5, frameon=False, fontsize=9.5, handletextpad=0.6, handlelength=1.6,
              columnspacing=1.2, borderaxespad=0.2, labelcolor=MUTED)
    fig.subplots_adjust(left=0.24, right=0.74, top=0.93, bottom=0.07)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return data


TRIO = os.path.join("data", "output", "cluster_analysis_GRCh38", "pairs", "XX_NA12892__XY_NA12891")
TRIO_CALLS = "check-XX_NA12878-forecast-20261127T201004.json"   # the sealed forecast in the app's default scoring
TRIO_ALL = {"calls": TRIO_CALLS, "second": "check-XX_NA12878-forecast-20261127T201346.json",
            "dosage": "check-XX_NA12878-forecast-20261127T201707.json"}


def trio_check(scoring="calls"):
    return json.load(open(os.path.join(TRIO, TRIO_ALL[scoring]), encoding="utf-8"))


def trio_digest(out):
    """The public CEU trio (1000 Genomes; NA12892 and NA12891, daughter NA12878), imputed as strangers: the forecast
    sealed from the parents alone, then the daughter's actual place on the same traits."""
    rows = {r["id"]: r for r in trio_check()["traits"]["rows"]}
    data = [(rows[i], name, lo, hi) for i, name, lo, hi in CHILD if i in rows]
    fig, ax = plt.subplots(figsize=(9.6, 6.2), dpi=170)
    n = len(data)
    for k, (r, name, lo, hi) in enumerate(data):
        y = n - 1 - k
        ax.plot(r["range98"], [y, y], color="#c9d0e6", linewidth=9, solid_capstyle="butt", zorder=1)
        ax.plot(r["range80"], [y, y], color="#7f93dc", linewidth=9, solid_capstyle="butt", zorder=2)
        ax.scatter([r["predicted_pct"]], [y], s=70, color="white", edgecolor=BLUE, linewidth=1.8, zorder=4)
        ax.scatter([r["actual_pct"]], [y], marker="D", s=62, color=INK, edgecolor="white", linewidth=1.2, zorder=5)
        a = r["actual_pct"]
        inside = "inside 8 in 10" if r["range80"][0] <= a <= r["range80"][1] else             "inside 98 in 100" if r["range98"][0] <= a <= r["range98"][1] else "outside"
        ax.text(103, y + 0.13, place(a, lo, hi), va="center", fontsize=10.5, fontweight="bold", color=INK)
        ax.text(103, y - 0.25, inside, va="center", fontsize=8.8, color=BLUE if inside == "inside 8 in 10" else MUTED)
    ax.axvline(50, color=MUTED, linewidth=0.9, linestyle=(0, (3, 3)), zorder=0)
    ax.set_yticks(range(n), [d[1] for d in data][::-1])
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xticks([0, 50, 100], ["lower", "average", "higher"])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=11.5)
    ax.tick_params(axis="x", length=0, labelsize=10)
    ax.scatter([], [], s=55, color="white", edgecolor=BLUE, linewidth=1.6, label="forecast, most likely")
    ax.plot([], [], color="#7f93dc", linewidth=7, label="8 in 10 children")
    ax.plot([], [], color="#c9d0e6", linewidth=7, label="98 in 100")
    ax.scatter([], [], marker="D", s=45, color=INK, label="the daughter, actual")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=9.5, handletextpad=0.6,
              handlelength=1.6, columnspacing=1.2, borderaxespad=0.2, labelcolor=MUTED)
    fig.subplots_adjust(left=0.24, right=0.74, top=0.93, bottom=0.07)
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return data


REPORT_SESSION = "20261127-094225-6b97e2"   # XY_1's cancer conversation, the one the deck's cancer slides show


def report_fan(out, pages=(1, 2, 3)):
    """Ask's "Save as PDF" for that conversation (agent/report.py, made on this computer from the saved conversation),
    its first pages fanned out as one picture."""
    import tempfile
    import pypdfium2
    from PIL import Image, ImageFilter
    pdf = os.path.join(tempfile.mkdtemp(), "ask_report.pdf")
    import subprocess
    subprocess.run([sys.executable, "-m", "cluster_analysis.agent.report", REPORT_SESSION, "--out", pdf], check=True,
                   capture_output=True)
    doc = pypdfium2.PdfDocument(pdf)
    ims = [doc[i - 1].render(scale=2.2).to_pil().convert("RGB") for i in pages]
    w, h = ims[0].size
    dx, dy = int(w * 0.42), int(h * 0.06)
    pad = 60
    W, H = w + dx * (len(ims) - 1) + 2 * pad, h + dy * (len(ims) - 1) + 2 * pad
    canvas = Image.new("RGB", (W, H), "white")
    for k, im in reversed(list(enumerate(ims))):   # the first page in front
        x, y = pad + dx * k, pad + dy * (len(ims) - 1 - k)
        sh = Image.new("L", (W, H), 0)
        sh.paste(70, (x + 14, y + 18, x + w + 14, y + h + 18))
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        canvas = Image.composite(Image.new("RGB", (W, H), "#9aa3b8"), canvas, sh)
        canvas.paste(im, (x, y))
        Image.Image.paste(canvas, Image.new("RGB", (w, 2), "#d8dcea"), (x, y + h - 2))
    canvas.save(out)
    return len(doc)


if __name__ == "__main__":
    print("report pages", report_fan(os.path.join(HERE, "img", "v2", "report_fan.png")))
    for r, name, lo, hi in trio_digest(os.path.join(HERE, "img", "v2", "trio_digest.png")):
        print("trio", name, r["predicted_pct"], r["actual_pct"], r["range80"], r["range98"])
    for r, name, lo, hi in child_digest(os.path.join(HERE, "img", "v2", "child_digest.png")):
        print(name, place(r["child_pct"], lo, hi), r["child_lo"], r["child_hi"], r["impact"])
    for r in cancer_digest(os.path.join(HERE, "img", "v2", "cancer_digest.png")):
        print(r[0], r[1], label(r[1]), r[3])
