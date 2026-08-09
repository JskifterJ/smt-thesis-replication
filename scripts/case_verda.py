"""
Defense case study: apply the framework's scoring pass to Verda (rebranded
Datacrunch, European GPU cloud) — a mid-tier European colocated Neocloud
visibly executing a Sovereign migration and picking up Orchestrator surface.

Reuses score.py's parsers and contribution math. Adds:
  - Verda's own coverage vector (colocated Neocloud with L3+L5 extensions)
  - Comparative scoring: Verda-Today vs. Neocloud vs. Sovereign vs. Orchestrator
  - Per-trend contribution breakdown ("support" vs. "contradict" current strategy)
  - Anchor-vs-current-cycle trend split for slide visualisation

Writes:
  05_framework/_case_verda_results.json  (machine-readable, feeds plot script)
  05_framework/_case_verda_results.md    (human-readable summary)

Run from repo root:  python 05_framework/tools/case_verda.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as sc


VERDA_COVERAGE = {
    # Verda's public stack posture as of mid-2026:
    # - Colocates today (no L1 ownership); Sundsvall owned build from Mar 2026 -> L1: S
    # - No own generation (L-2 —); no silicon programme (L-1a/L-1b —)
    # - Bare metal GPU compute + InfiniBand clusters -> L2: P
    # - Slurm mature, K8s in development, managed orchestration, Serverless
    #   Containers -> L3: P
    # - No marketplace / aggregation position -> L4: —
    # - LLM Gateway (Siili sovereign LLM-as-a-Service) + Serverless Containers
    #   compete at L5 but are secondary product surface -> L5: S
    "L-2":  "—",
    "L-1a": "—",
    "L-1b": "—",
    "L1":   "S",
    "L2":   "P",
    "L3":   "P",
    "L4":   "—",
    "L5":   "S",
    "L6":   "—",
    "L7":   "—",
}


def resolve_coverage_vector(raw_row: dict) -> dict:
    """Convert Verda's ordinal coverage row to numeric proxies, matching score.py."""
    return {L: sc.COVERAGE_PROXY.get(raw_row.get(L, "—"), 0.15) for L in sc.LAYERS}


ANCHOR_TIMELINES = {"3-5yr", ">5yr", "3-7yr", ">7yr"}
CURRENT_CYCLE_TIMELINES = {"<1yr", "1-3yr"}


def classify_trend_bucket(timeline: str) -> str:
    if timeline in ANCHOR_TIMELINES:
        return "anchor"
    if timeline in CURRENT_CYCLE_TIMELINES:
        return "current-cycle"
    return "mid"


def compute_verda(trends, verda_cov_ordinal):
    verda_cov = resolve_coverage_vector(verda_cov_ordinal)
    coverage_pkg = {"Verda-Today": verda_cov}

    scores = {}
    all_contribs_by_horizon = {}
    for h in sc.HORIZONS:
        contribs = []
        for t in trends:
            c = sc.contribution(t, "Verda-Today", h, coverage_pkg)
            contribs.append({
                "id": t["id"],
                "name": t["name"],
                "axis": t["axis"],
                "timeline": t["timeline"],
                "bucket": classify_trend_bucket(t["timeline"]),
                "contribution": round(c, 4),
            })
        total = sum(c["contribution"] for c in contribs)
        scores[h] = round(total, 3)
        all_contribs_by_horizon[h] = sorted(contribs, key=lambda x: -abs(x["contribution"]))

    return scores, all_contribs_by_horizon


def compare_archetypes(trends, coverage_all, archetypes):
    """Return {archetype: {horizon: raw_score}}."""
    out = {}
    for a in archetypes:
        if a not in coverage_all:
            continue
        out[a] = {}
        for h in sc.HORIZONS:
            total = sum(sc.contribution(t, a, h, coverage_all) for t in trends)
            out[a][h] = round(total, 3)
    return out


def support_contradict_split(contribs, top_n=8):
    """Split top-|c| contributions into positive (support) and negative (contradict)."""
    positive = [c for c in contribs if c["contribution"] > 0][:top_n]
    negative = [c for c in contribs if c["contribution"] < 0][:top_n]
    return positive, negative


def bucket_summary(contribs):
    """Aggregate contributions by (bucket, sign) so we can render an anchor-vs-current-cycle chart."""
    out = {
        "anchor": {"support": 0.0, "contradict": 0.0},
        "current-cycle": {"support": 0.0, "contradict": 0.0},
        "mid": {"support": 0.0, "contradict": 0.0},
    }
    for c in contribs:
        b = c["bucket"]
        v = c["contribution"]
        if v > 0:
            out[b]["support"] += v
        elif v < 0:
            out[b]["contradict"] += v
    for b in out:
        out[b]["support"] = round(out[b]["support"], 3)
        out[b]["contradict"] = round(out[b]["contradict"], 3)
    return out


def main():
    root = sc.find_framework_root()
    trend_files = sorted((root / "trends").glob("*.md"))
    trends = [t for t in (sc.parse_trend_file(p) for p in trend_files) if t]
    coverage_all = sc.parse_coverage_matrix(root / "A2_archetypes.md")

    verda_scores, verda_contribs = compute_verda(trends, VERDA_COVERAGE)

    # Comparators: Verda's current archetype (Neocloud), and the two archetypes
    # its public moves point at (Sovereign / Regulated Cloud, Orchestrator).
    # Include Inference-first as a hedge comparator, Hyperscaler as an outer bound.
    comparators = ["Neocloud", "Sovereign / Regulated Cloud", "Orchestrator",
                   "Inference-first Specialist", "Hyperscaler", "Aggregator"]
    comparator_scores = compare_archetypes(trends, coverage_all, comparators)

    # For each horizon, run the support/contradict + bucket summary
    per_horizon = {}
    for h in sc.HORIZONS:
        pos, neg = support_contradict_split(verda_contribs[h])
        per_horizon[h] = {
            "score": verda_scores[h],
            "top_support": pos,
            "top_contradict": neg,
            "all_contribs": verda_contribs[h],
            "bucket_summary": bucket_summary(verda_contribs[h]),
        }

    # Migration delta: how much score does Verda gain by migrating to Sovereign?
    migration = {}
    for h in sc.HORIZONS:
        v = verda_scores[h]
        deltas = {a: round(comparator_scores[a][h] - v, 3) for a in comparators}
        migration[h] = deltas

    out = {
        "verda_coverage": VERDA_COVERAGE,
        "verda_scores": verda_scores,
        "comparator_scores": comparator_scores,
        "migration_deltas_vs_verda": migration,
        "per_horizon": per_horizon,
    }

    out_root = sc.find_output_dir()
    out_json = out_root / "_case_verda_results.json"
    out_json.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # Human-readable summary
    lines = ["# Verda case study — framework scoring", ""]
    lines.append(f"**Generated by:** `05_framework/tools/case_verda.py`")
    lines.append(f"**Trends scored:** {len(trends)}")
    lines.append("")
    lines.append("## Verda coverage vector")
    lines.append("| " + " | ".join(sc.LAYERS) + " |")
    lines.append("|" + "|".join(["---" for _ in sc.LAYERS]) + "|")
    lines.append("| " + " | ".join(VERDA_COVERAGE[L] for L in sc.LAYERS) + " |")
    lines.append("")
    lines.append("## Verda-Today vs comparators — raw scores per horizon")
    header = "| Archetype |" + "|".join(f" {h} " for h in sc.HORIZONS) + "|"
    sep = "|---|" + "|".join(":---:" for _ in sc.HORIZONS) + "|"
    lines.append(header)
    lines.append(sep)
    lines.append(f"| **Verda-Today** |" + "|".join(f" {verda_scores[h]:+.3f} " for h in sc.HORIZONS) + "|")
    for a in comparators:
        lines.append(f"| {a} |" + "|".join(f" {comparator_scores[a][h]:+.3f} " for h in sc.HORIZONS) + "|")
    lines.append("")
    lines.append("## Migration deltas (score gain if Verda migrates to archetype X)")
    lines.append(header)
    lines.append(sep)
    for a in comparators:
        lines.append(f"| {a} |" + "|".join(f" {migration[h][a]:+.3f} " for h in sc.HORIZONS) + "|")
    lines.append("")
    lines.append("## Top support / contradict at 3yr horizon")
    pos = per_horizon["3yr"]["top_support"]
    neg = per_horizon["3yr"]["top_contradict"]
    lines.append("**Support (top 8 positive contributions):**")
    for c in pos:
        lines.append(f"  - `{c['id']}` (`{c['bucket']}`, {c['timeline']}): +{c['contribution']:.3f}")
    lines.append("")
    lines.append("**Contradict (top 8 negative contributions):**")
    for c in neg:
        lines.append(f"  - `{c['id']}` (`{c['bucket']}`, {c['timeline']}): {c['contribution']:.3f}")
    lines.append("")
    lines.append("## Bucket summary at 3yr (anchor vs current-cycle)")
    bs = per_horizon["3yr"]["bucket_summary"]
    lines.append("| Bucket | Support | Contradict |")
    lines.append("|---|---:|---:|")
    for b, vals in bs.items():
        lines.append(f"| {b} | +{vals['support']:.3f} | {vals['contradict']:.3f} |")

    out_md = out_root / "_case_verda_results.md"
    out_md.write_text("\n".join(lines), encoding="utf-8")

    print(f"Wrote {out_json.name}")
    print(f"Wrote {out_md.name}")
    print()
    print(f"Verda-Today raw score by horizon:")
    for h in sc.HORIZONS:
        print(f"  {h:>4}: {verda_scores[h]:+.3f}")
    print()
    print("Sovereign / Regulated Cloud at 3yr: {:+.3f}  (delta vs Verda-Today: {:+.3f})".format(
        comparator_scores["Sovereign / Regulated Cloud"]["3yr"],
        migration["3yr"]["Sovereign / Regulated Cloud"],
    ))


if __name__ == "__main__":
    main()
