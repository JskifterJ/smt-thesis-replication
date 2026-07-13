"""
Generate matplotlib chart figures for the framework outputs.

Reads:
  05_framework/_scored_results.json          (from tools/score.py)
  05_framework/_sensitivity_results.json     (from tools/sensitivity.py)
  05_framework/A2_archetypes.md              (coverage matrix)
  05_framework/A3_icps.md                    (fit matrix)

Emits (PNG figures for Ch 7 and Excel embedding):
  assets/figures/F-7-1-scores-heatmap.png             (archetype x horizon)
  assets/figures/F-7-2-sensitivity-bars.png           (per-archetype scores with flex-band error bars)
  assets/figures/F-7-3a-icp-heatmap-now.png           (archetype x ICP @ now)
  assets/figures/F-7-3b-icp-heatmap-3yr.png           (archetype x ICP @ 3yr)
  assets/figures/F-7-3c-icp-heatmap-7yr.png           (archetype x ICP @ 7yr)
  assets/figures/F-7-4-archetype-layer-radar.png      (per-archetype stack-layer coverage radar, 6-panel)
  assets/figures/F-7-5-scenario-comparison.png        (archetype scores across baseline + 4 scenarios)

All B&W-friendly per SMT §2.9 (grayscale + hatch patterns + distinct markers/linestyles).

Run:
  python 05_framework/tools/plot_results.py
"""
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FIG_DIR = REPO_ROOT / "assets" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# B&W-friendly style
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linestyle": ":",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 120,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
})

# Hatch patterns for B&W discrimination
HATCH_PATTERNS = ["", "///", "\\\\\\", "xxx", "...", "+++"]
LINESTYLES = ["-", "--", "-.", ":"]
MARKERS = ["o", "s", "^", "D", "v", "P"]
GRAYS = ["#2c2c2c", "#525252", "#737373", "#969696", "#bdbdbd", "#e0e0e0"]

LAYERS = ["L-2", "L-1a", "L-1b", "L1", "L2", "L3", "L4", "L5", "L6", "L7"]


def load_scores():
    with open(REPO_ROOT / "05_framework" / "_scored_results.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_sensitivity():
    with open(REPO_ROOT / "05_framework" / "_sensitivity_results.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_coverage_matrix():
    """Parse the P/S/— coverage matrix from A2_archetypes.md into a numeric dict."""
    text = (REPO_ROOT / "05_framework" / "A2_archetypes.md").read_text(encoding="utf-8")
    proxy = {"P": 1.0, "S": 0.5, "—": 0.15, "-": 0.15, "": 0.15}
    header_match = re.search(r"^\|\s*Archetype\s*\|.*$", text, re.M)
    start = header_match.start()
    tail = text[start:]
    end = tail.find("\n\n")
    block = tail[:end] if end != -1 else tail
    lines = [ln for ln in block.splitlines() if ln.strip().startswith("|")]
    header_cells = [c.strip() for c in lines[0].strip("|").split("|")]
    coverage = {}
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells[0] or set(cells[0]) <= set("-"):
            continue
        arch = cells[0]
        row = {}
        for i, L in enumerate(header_cells[1:], start=1):
            val = cells[i] if i < len(cells) else ""
            if val in ("—", "–", "-"):
                val = "—"
            row[L] = proxy.get(val, 0.15)
        coverage[arch] = row
    return coverage


# --- Figure 7-1: Archetype × Horizon heatmap ---

def fig_scores_heatmap(scores):
    archetypes = list(scores["unconditioned"].keys())
    horizons = ["now", "1yr", "3yr", "5yr"]
    data = np.array([
        [scores["unconditioned"][a]["scores"][f"{h}_norm"] for h in horizons]
        for a in archetypes
    ])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    im = ax.imshow(data, aspect="auto", cmap="Greys_r", vmin=-1, vmax=1)

    # Add value annotations with high-contrast text
    for i in range(len(archetypes)):
        for j in range(len(horizons)):
            v = data[i, j]
            colour = "white" if abs(v) > 0.5 and v < 0.4 else "black"
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=11, color=colour, fontweight="bold")

    ax.set_xticks(range(len(horizons)))
    ax.set_xticklabels(horizons)
    ax.set_yticks(range(len(archetypes)))
    ax.set_yticklabels(archetypes)
    ax.set_xlabel("Horizon")
    ax.set_title("Archetype × horizon score (unconditioned, normalised to [-1, +1])", fontweight="bold")
    ax.grid(False)

    cbar = plt.colorbar(im, ax=ax, shrink=0.7)
    cbar.set_label("Normalised score", rotation=270, labelpad=15)

    out = FIG_DIR / "F-7-1-scores-heatmap.png"
    plt.savefig(out)
    plt.close()
    return out


# --- Figure 7-2: Sensitivity bars ---

def fig_sensitivity_bars(scores, sens):
    archetypes = list(scores["unconditioned"].keys())
    horizons = ["now", "1yr", "3yr", "5yr"]

    fig, ax = plt.subplots(figsize=(12, 5.5))
    x = np.arange(len(archetypes))
    n_h = len(horizons)
    width = 0.85 / n_h
    grays_stride = max(1, len(GRAYS) // n_h)

    for i, h in enumerate(horizons):
        baselines = [sens["sensitivity_top_trends"][a][h]["baseline"] for a in archetypes]
        mins = [sens["sensitivity_top_trends"][a][h]["min"] for a in archetypes]
        maxs = [sens["sensitivity_top_trends"][a][h]["max"] for a in archetypes]
        err_lower = [b - m for b, m in zip(baselines, mins)]
        err_upper = [M - b for M, b in zip(maxs, baselines)]

        bars = ax.bar(
            x + (i - (n_h - 1) / 2) * width, baselines, width,
            color=GRAYS[min(i * grays_stride, len(GRAYS) - 1)], edgecolor="black", linewidth=0.6,
            hatch=HATCH_PATTERNS[i % len(HATCH_PATTERNS)],
            label=f"{h}",
            yerr=[err_lower, err_upper], capsize=3,
            error_kw={"ecolor": "black", "elinewidth": 0.8},
        )

    ax.set_xticks(x)
    ax.set_xticklabels(archetypes, rotation=20, ha="right")
    ax.set_ylabel("Score (raw units)")
    ax.set_title("Baseline score with sensitivity flex-band per archetype × horizon", fontweight="bold")
    ax.axhline(0, color="black", linewidth=0.8, linestyle="-")
    ax.legend(title="Horizon", loc="upper right")

    out = FIG_DIR / "F-7-2-sensitivity-bars.png"
    plt.savefig(out)
    plt.close()
    return out


# --- Figure 7-3: ICP heatmap per horizon ---

def fig_icp_heatmap(scores, horizon):
    archetypes = list(scores["icp_conditioned"].keys())
    icps = list(scores["icp_conditioned"][archetypes[0]].keys())
    data = np.array([
        [scores["icp_conditioned"][a][icp][f"{horizon}_norm"] for icp in icps]
        for a in archetypes
    ])

    fig, ax = plt.subplots(figsize=(11, 5.5))
    im = ax.imshow(data, aspect="auto", cmap="Greys_r", vmin=-1, vmax=1)

    for i in range(len(archetypes)):
        for j in range(len(icps)):
            v = data[i, j]
            colour = "white" if v < 0.4 else "black"
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=10, color=colour, fontweight="bold")

    # Bold-outline the winner per column
    for j, icp in enumerate(icps):
        winner_i = int(np.argmax(data[:, j]))
        rect = mpatches.Rectangle(
            (j - 0.5, winner_i - 0.5), 1, 1,
            linewidth=2.5, edgecolor="black", facecolor="none",
        )
        ax.add_patch(rect)

    ax.set_xticks(range(len(icps)))
    ax.set_xticklabels(icps, rotation=25, ha="right", fontsize=9)
    ax.set_yticks(range(len(archetypes)))
    ax.set_yticklabels(archetypes)
    ax.set_title(f"Archetype × ICP scores @ `{horizon}` horizon (normalised per column; winner outlined)", fontweight="bold")
    ax.grid(False)

    cbar = plt.colorbar(im, ax=ax, shrink=0.7)
    cbar.set_label("Normalised score", rotation=270, labelpad=15)

    horizon_letters = {"now": "a", "1yr": "b", "3yr": "c", "5yr": "d"}
    out = FIG_DIR / f"F-7-3{horizon_letters.get(horizon, 'x')}-icp-heatmap-{horizon}.png"
    plt.savefig(out)
    plt.close()
    return out


# --- Figure 7-4: Radar per archetype (6-panel) ---

def fig_archetype_layer_radar(coverage):
    archetypes = list(coverage.keys())
    n_layers = len(LAYERS)
    angles = np.linspace(0, 2 * np.pi, n_layers, endpoint=False).tolist()
    angles += angles[:1]  # close the polygon

    fig, axes = plt.subplots(2, 3, figsize=(13, 8.5), subplot_kw=dict(polar=True))
    axes = axes.flatten()

    for idx, arch in enumerate(archetypes):
        ax = axes[idx]
        values = [coverage[arch][L] for L in LAYERS]
        values += values[:1]

        ax.plot(angles, values, color="black", linewidth=1.5, marker=MARKERS[idx], markersize=6)
        ax.fill(angles, values, color="#666666", alpha=0.25)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(LAYERS, fontsize=8)
        ax.set_ylim(0, 1.1)
        ax.set_yticks([0.15, 0.5, 1.0])
        ax.set_yticklabels(["—", "S", "P"], fontsize=7, color="#666")
        ax.set_title(arch, fontweight="bold", fontsize=10, pad=15)

    fig.suptitle("Archetype × stack-layer coverage (—=none, S=secondary, P=primary)", fontweight="bold", fontsize=12, y=1.00)
    plt.tight_layout()

    out = FIG_DIR / "F-7-4-archetype-layer-radar.png"
    plt.savefig(out)
    plt.close()
    return out


# --- Figure 7-5: Scenario comparison ---

def fig_scenario_comparison(sens):
    scenarios = list(sens["scenarios"].keys())
    archetypes = list(next(iter(sens["scenarios"].values()))["unconditioned_per_archetype"].keys())

    # baseline scores (3yr)
    baseline = np.array([
        sens["scenarios"][scenarios[0]]["unconditioned_per_archetype"][a]["3yr"]["baseline"]
        for a in archetypes
    ])
    scenario_scores = {
        sc: np.array([
            sens["scenarios"][sc]["unconditioned_per_archetype"][a]["3yr"]["scenario"]
            for a in archetypes
        ])
        for sc in scenarios
    }

    n_groups = len(archetypes)
    n_bars = 1 + len(scenarios)
    width = 0.9 / n_bars
    x = np.arange(n_groups)

    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.bar(x - (n_bars - 1) * width / 2, baseline, width, color="white", edgecolor="black", linewidth=1.0, label="baseline")

    scenario_labels = {
        "A_divergence_wins": "A: Divergence wins",
        "B_hyperscalers_re_consolidate": "B: Hyperscalers re-consolidate",
        "C_financing_shock": "C: Financing shock",
        "D_efficiency_rebound": "D: Efficiency rebound",
    }
    for i, sc in enumerate(scenarios):
        ax.bar(
            x - (n_bars - 1) * width / 2 + (i + 1) * width,
            scenario_scores[sc], width,
            color=GRAYS[i + 1], edgecolor="black", linewidth=0.6,
            hatch=HATCH_PATTERNS[(i + 1) % len(HATCH_PATTERNS)],
            label=scenario_labels.get(sc, sc),
        )

    ax.set_xticks(x)
    ax.set_xticklabels(archetypes, rotation=20, ha="right")
    ax.set_ylabel("Score (raw units, @ 3yr horizon)")
    ax.set_title("Archetype scores under baseline and four named scenarios (@ 3yr horizon)", fontweight="bold")
    ax.axhline(0, color="black", linewidth=0.7)
    ax.legend(loc="upper right", ncol=1, fontsize=8, framealpha=0.9)

    out = FIG_DIR / "F-7-5-scenario-comparison.png"
    plt.savefig(out)
    plt.close()
    return out


# --- Main ---


def main():
    scores = load_scores()
    sens = load_sensitivity()
    coverage = load_coverage_matrix()

    outs = []
    outs.append(fig_scores_heatmap(scores))
    outs.append(fig_sensitivity_bars(scores, sens))
    outs.append(fig_icp_heatmap(scores, "now"))
    outs.append(fig_icp_heatmap(scores, "1yr"))
    outs.append(fig_icp_heatmap(scores, "3yr"))
    outs.append(fig_icp_heatmap(scores, "5yr"))
    outs.append(fig_archetype_layer_radar(coverage))
    outs.append(fig_scenario_comparison(sens))

    print(f"Wrote {len(outs)} figures to {FIG_DIR.relative_to(REPO_ROOT)}:")
    for o in outs:
        print(f"  {o.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
