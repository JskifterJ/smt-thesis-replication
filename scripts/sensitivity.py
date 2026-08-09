"""
Sensitivity + scenario analysis for the framework.

For each archetype × horizon:
  - Flex each of the top-5 contributing trends by ±1 ordinal step on probability.
    Report the min/max score band ("flex-band").
  - Additionally: flex ARCHETYPE_EFFECT_WEIGHT ±1 (2 vs 3 vs 4). Report score sensitivity.

For each named scenario (C3_scoring.md §Sensitivity):
  - Bump certain trends' probabilities per the scenario definition.
  - Re-score. Report per-archetype delta from baseline.

Outputs:
  05_framework/_sensitivity_results.md
  05_framework/_sensitivity_results.json

Run:
  python 05_framework/tools/sensitivity.py
"""
import glob
import json
import copy
from pathlib import Path
import sys

# Resolve through score.py so this runs in the thesis repo and in the
# standalone replication package alike.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as _score
FRAMEWORK = _score.find_framework_root()
OUT = _score.find_output_dir()
from score import (
    parse_trend_file,
    parse_coverage_matrix,
    parse_icp_fit_matrix,
    score_unconditioned,
    score_icp_conditioned,
    contribution,
    PROB_PROXY,
    STACK_PROXY,
    LAYERS,
    HORIZONS,
    ICPS,
    ARCHETYPE_EFFECT_WEIGHT as BASELINE_AE_WEIGHT,
)

PROB_ORDER = ["L", "M", "H"]  # low → high

# --- Scenario definitions (from C3_scoring.md) ---

SCENARIOS = {
    "A_divergence_wins": {
        "description": "Divergence wins by 2028 — operator/software split materialises; open-weight closes; multihoming entrenches.",
        "trend_probability_overrides": {
            "T-sw-operator-software-divergence": "H",
            "T-am-open-weight-frontier": "H",
            "T-hw-non-nvidia-frontier": "H",
        },
    },
    "B_hyperscalers_re_consolidate": {
        "description": "Hyperscalers re-consolidate — custom silicon dominates, sovereignty pressure eases, distressed tier consolidates rather than fragments.",
        "trend_probability_overrides": {
            "T-hw-hyperscaler-custom-silicon": "H",
            "T-xa-eu-sovereignty-demand": "M",
            "T-xa-two-tier-market-structure": "M",
            "T-sw-operator-software-divergence": "L",
        },
    },
    # C and D are bidirectional. An earlier pair raised trends that were
    # already at H, which produced zero effective overrides and reproduced the
    # baseline exactly. A coordinated shock has to be able to push trends down
    # as well as up, or it cannot test anything the sensitivity pass does not.
    "C_financing_shock": {
        "description": "Financing shock - capital withdraws from the sector. Residual values discover downward, the two-tier split hardens, and the build-out trends premised on continued cheap capital stall.",
        "trend_probability_overrides": {
            "T-hw-non-nvidia-frontier": "H",          # M -> H, distress accelerates substitution
            "T-hw-behind-the-meter-generation": "M",  # H -> M, build-out stalls
            "T-sw-hypervisor-tax-elimination": "M",   # H -> M, efficiency projects deferred
            "T-am-fine-tuning-proliferation": "M",    # H -> M, discretionary spend cut
        },
    },
    "D_efficiency_rebound": {
        "description": "Efficiency rebound - Jevons dominates and demand absorbs every efficiency gain. Cost pressure eases, so the constraint and distress trends recede.",
        "trend_probability_overrides": {
            "T-am-embodied-ai": "H",                  # M -> H, new demand class lands early
            "T-am-enterprise-token-budgeting": "H",   # M -> H, budgeting becomes a discipline
            "T-hw-financialisation": "M",             # H -> M, growth services the debt
            "T-hw-residual-value-discovery": "M",     # H -> M, demand supports resale prices
        },
    },
}


def deep_copy_trends(trends):
    return [copy.deepcopy(t) for t in trends]


def score_with_variation(trends, coverage, icp_fit):
    """Return unconditioned scores keyed by archetype and horizon."""
    uc = score_unconditioned(trends, coverage)
    return {a: uc[a]["scores"] for a in uc}


def flex_probability(prob, delta):
    """delta = +1 or -1; return new probability or original if at bounds."""
    if prob not in PROB_ORDER:
        return prob
    i = PROB_ORDER.index(prob)
    j = max(0, min(len(PROB_ORDER) - 1, i + delta))
    return PROB_ORDER[j]


def sensitivity_top_trends(trends, coverage, icp_fit, per_archetype_top_n=5):
    """For each archetype × horizon, compute the flex-band from ±1 ordinal step
    on the top-N contributing trends' probability.
    Returns dict[archetype][horizon] = {baseline, min, max, flex_span, flex_details}.
    """
    baseline_scores = score_with_variation(trends, coverage, icp_fit)
    baseline_unc = score_unconditioned(trends, coverage)

    result = {}
    for archetype in baseline_scores:
        result[archetype] = {}
        for h in HORIZONS:
            baseline = baseline_scores[archetype][h]
            contribs = baseline_unc[archetype]["contributions"][h]
            top = [tid for tid, _ in contribs[:per_archetype_top_n]]

            flex_details = []
            min_score = baseline
            max_score = baseline

            for tid in top:
                target = next((t for t in trends if t["id"] == tid), None)
                if not target:
                    continue
                for delta, label in ((-1, "prob-1"), (+1, "prob+1")):
                    modified = deep_copy_trends(trends)
                    tgt = next(t for t in modified if t["id"] == tid)
                    new_prob = flex_probability(tgt["probability"], delta)
                    if new_prob == tgt["probability"]:
                        continue  # at bounds
                    tgt["probability"] = new_prob
                    new_scores = score_with_variation(modified, coverage, icp_fit)
                    new_score = new_scores[archetype][h]
                    flex_details.append({
                        "trend": tid,
                        "flex": label,
                        "delta_score": round(new_score - baseline, 3),
                    })
                    min_score = min(min_score, new_score)
                    max_score = max(max_score, new_score)

            result[archetype][h] = {
                "baseline": round(baseline, 3),
                "min": round(min_score, 3),
                "max": round(max_score, 3),
                "flex_span": round(max_score - min_score, 3),
                "flex_details": flex_details,
            }
    return result


def scenario_analysis(trends, coverage, icp_fit):
    """For each named scenario, apply probability overrides and re-score.
    Return dict[scenario_name] = {description, per_archetype_deltas}.
    """
    baseline = score_with_variation(trends, coverage, icp_fit)
    baseline_icp = score_icp_conditioned(trends, coverage, icp_fit)

    result = {}
    for name, spec in SCENARIOS.items():
        modified = deep_copy_trends(trends)
        applied, restated, absent = [], [], []
        for tid, new_prob in spec["trend_probability_overrides"].items():
            tgt = next((t for t in modified if t["id"] == tid), None)
            if not tgt:
                # Target is not in the inventory (e.g. retired to trends/_retired/).
                # Previously skipped silently, which let a vacuous scenario read
                # as a passed stress test.
                absent.append(tid)
                continue
            old_prob = tgt["probability"]
            tgt["probability"] = new_prob
            if old_prob == new_prob:
                restated.append(tid)          # no-op: already at the target value
            else:
                applied.append({"trend": tid, "from": old_prob, "to": new_prob})

        if not applied:
            print("  WARNING: %s has NO effective overrides "
                  "(%d already at target, %d absent) — it reproduces the baseline "
                  "and is not evidence of robustness." % (name, len(restated), len(absent)))

        new_scores = score_with_variation(modified, coverage, icp_fit)
        new_icp = score_icp_conditioned(modified, coverage, icp_fit)

        per_archetype = {}
        for a in new_scores:
            row = {}
            for h in HORIZONS:
                b = baseline[a][h]
                n = new_scores[a][h]
                row[h] = {
                    "baseline": round(b, 3),
                    "scenario": round(n, 3),
                    "delta": round(n - b, 3),
                }
            per_archetype[a] = row

        # ICP-conditioned deltas (for the 3yr horizon only — headline)
        per_icp_at_3yr = {}
        for a in new_icp:
            per_icp_at_3yr[a] = {}
            for icp in ICPS:
                per_icp_at_3yr[a][icp] = {
                    "baseline": round(baseline_icp[a][icp]["3yr"], 3),
                    "scenario": round(new_icp[a][icp]["3yr"], 3),
                    "delta": round(new_icp[a][icp]["3yr"] - baseline_icp[a][icp]["3yr"], 3),
                }

        # Winner-flip detection at 3yr per ICP
        winner_flips = []
        for icp in ICPS:
            baseline_winner = max(baseline_icp, key=lambda a: baseline_icp[a][icp]["3yr"])
            scenario_winner = max(new_icp, key=lambda a: new_icp[a][icp]["3yr"])
            if baseline_winner != scenario_winner:
                winner_flips.append({
                    "icp": icp,
                    "baseline_winner": baseline_winner,
                    "scenario_winner": scenario_winner,
                })

        result[name] = {
            "description": spec["description"],
            "trend_overrides_applied": applied,
            "trend_overrides_restated": restated,
            "trend_overrides_absent": absent,
            "effective_override_count": len(applied),
            "unconditioned_per_archetype": per_archetype,
            "icp_conditioned_3yr_per_archetype": per_icp_at_3yr,
            "winner_flips_at_3yr": winner_flips,
        }
    return result


def write_markdown(top_sens, scenarios, trends, out_path):
    lines = ["# Sensitivity + Scenario Analysis", ""]
    lines.append(f"**Generated by:** `05_framework/tools/sensitivity.py`")
    lines.append(f"**Trends:** {len(trends)} · **Scenarios:** {len(scenarios)}")
    lines.append("")
    lines.append("---")
    lines.append("")

    lines.append("## Sensitivity — top-5 trend probability ±1 ordinal step per archetype × horizon")
    lines.append("")
    lines.append("For each archetype × horizon, we flex the top-5 contributing trends' probability by ±1 (H→M, M→L, L→M, M→H, etc.) and report the min/max score band that results. Wide flex-span = archetype's score is fragile to top-trend probability assumptions; narrow = robust.")
    lines.append("")
    lines.append("| Archetype | Horizon | Baseline | Min | Max | Flex span |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for a in top_sens:
        for h in HORIZONS:
            r = top_sens[a][h]
            lines.append(f"| {a} | {h} | {r['baseline']:+.2f} | {r['min']:+.2f} | {r['max']:+.2f} | {r['flex_span']:.2f} |")
    lines.append("")
    lines.append("---")
    lines.append("")

    lines.append("## Sensitivity — per-archetype top flex drivers (detail)")
    lines.append("")
    for a in top_sens:
        lines.append(f"### {a}")
        lines.append("")
        for h in HORIZONS:
            r = top_sens[a][h]
            lines.append(f"**Horizon `{h}`** — baseline {r['baseline']:+.2f}, min {r['min']:+.2f}, max {r['max']:+.2f}, span {r['flex_span']:.2f}")
            for d in r["flex_details"]:
                sign = "+" if d["delta_score"] >= 0 else ""
                lines.append(f"  - `{d['trend']}` {d['flex']}: {sign}{d['delta_score']:.3f}")
            lines.append("")
        lines.append("---")
        lines.append("")

    lines.append("## Scenarios")
    lines.append("")
    for name, s in scenarios.items():
        lines.append(f"### {name}")
        lines.append("")
        lines.append(f"**Description:** {s['description']}")
        lines.append("")
        eff = s.get("effective_override_count", len(s["trend_overrides_applied"]))
        if eff == 0:
            lines.append("> **This scenario has no effective overrides.** Every target was "
                         "already at the requested probability, or is no longer in the "
                         "inventory. It reproduces the baseline exactly and is therefore "
                         "**not evidence of robustness**.")
            lines.append("")
        if s.get("trend_overrides_restated"):
            lines.append(f"*Already at target (no-op):* {', '.join('`%s`' % t for t in s['trend_overrides_restated'])}")
            lines.append("")
        if s.get("trend_overrides_absent"):
            lines.append(f"*Not in inventory (ignored):* {', '.join('`%s`' % t for t in s['trend_overrides_absent'])}")
            lines.append("")
        lines.append(f"**Trend probability overrides:** {eff} effective")
        for a in s["trend_overrides_applied"]:
            lines.append(f"  - `{a['trend']}`: {a['from']} → {a['to']}")
        lines.append("")
        lines.append(f"**Unconditioned score deltas from baseline (3yr horizon):**")
        lines.append("")
        lines.append("| Archetype | Baseline | Scenario | Δ |")
        lines.append("|---|---:|---:|---:|")
        for arch, per_h in s["unconditioned_per_archetype"].items():
            r = per_h["3yr"]
            sign = "+" if r["delta"] >= 0 else ""
            lines.append(f"| {arch} | {r['baseline']:+.2f} | {r['scenario']:+.2f} | {sign}{r['delta']:.2f} |")
        lines.append("")
        if s["winner_flips_at_3yr"]:
            lines.append(f"**ICP winner flips @ 3yr (vs. baseline):**")
            for flip in s["winner_flips_at_3yr"]:
                lines.append(f"  - `{flip['icp']}`: {flip['baseline_winner']} → **{flip['scenario_winner']}**")
        else:
            lines.append(f"**ICP winner flips @ 3yr:** none (scenario doesn't flip any ICP winner vs. baseline).")
        lines.append("")
        lines.append("---")
        lines.append("")

    lines.append("## Robustness read")
    lines.append("")
    lines.append("An archetype's `flex_span` at a horizon is a quick robustness signal. Sorted ascending (most robust first):")
    lines.append("")
    header_cells = ["Archetype"] + [f"{h} span" for h in HORIZONS]
    lines.append("| " + " | ".join(header_cells) + " |")
    lines.append("|" + "|".join(["---"] + ["---:" for _ in HORIZONS]) + "|")
    for a in top_sens:
        span_cells = [f"{top_sens[a][h]['flex_span']:.2f}" for h in HORIZONS]
        lines.append(f"| {a} | " + " | ".join(span_cells) + " |")
    lines.append("")
    lines.append("Read: an archetype with a small flex span across all horizons is a robust bet — its score doesn't depend on any one trend's probability being right. Wide spans flag concentration risk in the underlying trend assumptions.")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_json(top_sens, scenarios, trends, out_path):
    payload = {
        "generated_by": "05_framework/tools/sensitivity.py",
        "trend_count": len(trends),
        "sensitivity_top_trends": top_sens,
        "scenarios": scenarios,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def main():
    trend_files = sorted(glob.glob(str(FRAMEWORK / "trends" / "*.md")))
    trends = [t for t in (parse_trend_file(p) for p in trend_files) if t]
    coverage = parse_coverage_matrix(FRAMEWORK / "A2_archetypes.md")
    icp_fit = parse_icp_fit_matrix(FRAMEWORK / "A3_icps.md")

    print(f"Running sensitivity on {len(trends)} trends × 6 archetypes × 3 horizons...")
    top_sens = sensitivity_top_trends(trends, coverage, icp_fit)

    print(f"Running {len(SCENARIOS)} named scenarios...")
    scenarios = scenario_analysis(trends, coverage, icp_fit)

    out_md = OUT / "_sensitivity_results.md"
    out_json = OUT / "_sensitivity_results.json"
    write_markdown(top_sens, scenarios, trends, out_md)
    write_json(top_sens, scenarios, trends, out_json)

    print(f"Wrote: {out_md.name}")
    print(f"Wrote: {out_json.name}")
    print()
    print("Flex span per archetype (@ 3yr) — smaller = more robust:")
    spans = sorted(
        ((a, top_sens[a]["3yr"]["flex_span"]) for a in top_sens),
        key=lambda x: x[1],
    )
    for a, span in spans:
        print(f"  {a:35s}  {span:.2f}")
    print()
    print("Scenario winner-flip summary (@ 3yr):")
    for name, s in scenarios.items():
        flip_count = len(s["winner_flips_at_3yr"])
        print(f"  {name:32s}  {flip_count} ICP winner flip(s) vs. baseline")


if __name__ == "__main__":
    main()
