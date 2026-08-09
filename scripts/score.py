"""
Framework scoring pass (C3 aggregation, v1.5 with archetype_effect + ICP conditioning).

Reads:
  05_framework/trends/*.md         (frontmatter: probability, confidence, timeline, stack_effect,
                                    optional archetype_effect, optional icp_relevance, contested_by)
  05_framework/A2_archetypes.md    (stack coverage matrix P/S/—)
  05_framework/A3_icps.md          (ICP catalog + archetype×ICP fit matrix)

Writes:
  05_framework/_scored_results.md   (headline + per-archetype cards + ICP-conditioned matrix)
  05_framework/_scored_results.json (machine-readable, feeds any visualisation)

Design details: see C3_scoring.md and A3_icps.md.

Run from repo root:  python 05_framework/tools/score.py
"""
import re
import glob
import json
from pathlib import Path


# --- Layout autodetection: works in both the in-thesis-repo layout
#     (smt-thesis/05_framework/) and the standalone replication package
#     layout (smt-thesis-replication/framework/). ---

def find_framework_root() -> Path:
    """Return the directory containing A2_archetypes.md, A3_icps.md, and trends/*.md.

    Searches the following candidates in order, relative to this file's location:
    1. ../../05_framework  (thesis working repo layout)
    2. ../framework        (standalone replication repo layout)
    3. FRAMEWORK_ROOT env var (explicit override)
    Raises RuntimeError if none found.
    """
    import os
    here = Path(__file__).resolve().parent
    env = os.environ.get("FRAMEWORK_ROOT")
    if env:
        p = Path(env).resolve()
        if (p / "A2_archetypes.md").exists():
            return p
    candidates = [
        here.parent / "framework",                  # standalone: scripts at scripts/, source at framework/  (preferred if present)
        here.parent.parent / "05_framework",       # thesis-repo: scripts at 05_framework/tools/
    ]
    for c in candidates:
        if (c / "A2_archetypes.md").exists() and (c / "A3_icps.md").exists() and (c / "trends").exists():
            return c.resolve()
    raise RuntimeError(
        "Could not locate framework source (A2_archetypes.md, A3_icps.md, trends/). "
        f"Tried: {candidates}. Set FRAMEWORK_ROOT env var to override."
    )


def find_output_dir() -> Path:
    """Return where to write outputs. Same-directory-as-source (05_framework/ or framework/)."""
    return find_framework_root()

# --- Numeric proxies (mirror C3_scoring.md; edit the doc first when changing) ---

PROB_PROXY = {"H": 0.80, "M": 0.55, "L": 0.25}
CONF_PROXY = {"H": 1.00, "M": 0.70, "L": 0.40}
STACK_PROXY = {"++": 2, "+": 1, "0": 0, "-": -1, "--": -2}
COVERAGE_PROXY = {"P": 1.00, "S": 0.50, "—": 0.15, "-": 0.15, "": 0.15}
ICP_RELEVANCE_PROXY = {"H": 1.00, "M": 0.60, "L": 0.20}
ICP_FIT_PROXY = {"H": 1.00, "M": 0.60, "L": 0.20}
ARCHETYPE_EFFECT_WEIGHT = 3.0  # scale applied to per-archetype override so it can materially move scores

DECAY = {
    "<1yr":  {"now": 1.00, "1yr": 1.00, "3yr": 1.00, "5yr": 1.00},
    "1-3yr": {"now": 0.30, "1yr": 0.70, "3yr": 1.00, "5yr": 1.00},
    "3-5yr": {"now": 0.10, "1yr": 0.30, "3yr": 0.70, "5yr": 1.00},
    ">5yr":  {"now": 0.00, "1yr": 0.10, "3yr": 0.30, "5yr": 0.70},
    # Legacy timeline values (for trend records not yet updated to new schema)
    "3-7yr": {"now": 0.10, "1yr": 0.30, "3yr": 0.70, "5yr": 1.00},
    ">7yr":  {"now": 0.00, "1yr": 0.10, "3yr": 0.30, "5yr": 0.60},
}

CONTESTED_PENALTY = 0.75
LAYERS = ["L-2", "L-1a", "L-1b", "L1", "L2", "L3", "L4", "L5", "L6", "L7"]
HORIZONS = ["now", "1yr", "3yr", "5yr"]
ICPS = [
    "Regulated Enterprise",
    "Frontier AI Lab",
    "AI-Native Startup",
    "Knowledge-Intensive Firm",
    "Consumer / Media",
    "Agentic App Developer",
]


# --- Frontmatter parsing helpers ---


def parse_ordinal_block(fm_text, field_name):
    """Parse either inline `field: {A: v, B: v}` or block form. Returns dict of str: str."""
    inline = re.search(rf"^{field_name}:\s*\{{(.+?)\}}\s*$", fm_text, re.M | re.S)
    result = {}
    if inline:
        for pair in inline.group(1).split(","):
            m = re.match(r"\s*([^:]+?)\s*:\s*(\S+?)\s*$", pair)
            if m:
                result[m.group(1).strip()] = m.group(2).strip()
        return result
    # block form: lines indented under the field
    block = re.search(
        rf"^{field_name}:\s*\n((?:\s+[^\n]+\n)+)", fm_text, re.M
    )
    if block:
        for line in block.group(1).splitlines():
            m = re.match(r"\s+(.+?)\s*:\s*(\S+)\s*$", line)
            if m:
                key = m.group(1).strip()
                val = m.group(2).strip()
                # Skip if this looks like an unrelated field or trailing comment
                if val.startswith("#"):
                    continue
                result[key] = val
    return result


def parse_trend_file(path):
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    fm_match = re.search(r"^---\n(.*?)\n---\n", s, re.S)
    if not fm_match:
        return None
    fm = fm_match.group(1)

    def field(name, default=None):
        m = re.search(rf"^{name}:\s*(.+)$", fm, re.M)
        return m.group(1).strip() if m else default

    tid = field("id")
    if not tid:
        return None

    # stack_effect
    stack_raw = parse_ordinal_block(fm, "stack_effect")
    stack = {L: STACK_PROXY.get(stack_raw.get(L, "0"), 0) for L in LAYERS}

    # archetype_effect (optional)
    ae_raw = parse_ordinal_block(fm, "archetype_effect")
    archetype_effect = {a: STACK_PROXY.get(v, 0) for a, v in ae_raw.items()}

    # icp_relevance (optional)
    icp_raw = parse_ordinal_block(fm, "icp_relevance")
    icp_relevance = {icp: ICP_RELEVANCE_PROXY.get(icp_raw.get(icp, "M"), 0.60) for icp in ICPS}

    # contested_by
    cb_line = re.search(r"^contested_by:\s*(.+?)$", fm, re.M)
    contested = False
    if cb_line and cb_line.group(1).strip() not in ("[]", "", "-"):
        contested = True
    cb_block = re.search(r"^contested_by:\s*\n(\s*-.*\n)+", fm, re.M)
    if cb_block:
        contested = True

    return {
        "id": tid,
        "name": field("name", ""),
        "axis": field("axis", ""),
        "timeline": field("timeline", ""),
        "probability": field("probability", ""),
        "confidence": field("confidence", ""),
        "stack_effect": stack,
        "archetype_effect": archetype_effect,
        "icp_relevance": icp_relevance,
        "contested": contested,
    }


def parse_coverage_matrix(path):
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    header_match = re.search(r"^\|\s*Archetype\s*\|.*$", s, re.M)
    if not header_match:
        raise RuntimeError("Could not locate '| Archetype |' header in A2_archetypes.md")
    start = header_match.start()
    tail = s[start:]
    end = tail.find("\n\n")
    block = tail[:end] if end != -1 else tail
    lines = [ln for ln in block.splitlines() if ln.strip().startswith("|")]

    header_cells = [c.strip() for c in lines[0].strip("|").split("|")]
    coverage = {}
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < len(header_cells):
            continue
        archetype = cells[0]
        if not archetype or set(archetype) <= set("-"):
            continue
        row = {}
        for i, L in enumerate(header_cells[1:], start=1):
            val = cells[i] if i < len(cells) else ""
            if val in ("—", "–", "-"):
                val = "—"
            row[L] = COVERAGE_PROXY.get(val, 0.15)
        coverage[archetype] = row
    return coverage


# Historic short column headings used in A3_icps.md before 2026-08-06. The
# canonical names are ICPS above. These are accepted so older copies of the
# framework still parse, but they are normalised on read rather than being
# allowed to become distinct keys.
#
# NOTE: a mismatch between these headings and ICPS silently voided three of the
# six fit-matrix columns from the moment ICP conditioning was introduced
# (commit 8bae9c8) until 2026-08-06. The lookup used a .get(..., 0.6) default,
# so the failure produced plausible numbers instead of an error. Hence the
# strict validation at the end of this function: an unmatched column is now a
# hard failure, not a silent substitution.
ICP_HEADER_ALIASES = {
    "Knowledge Firm": "Knowledge-Intensive Firm",
    "Consumer/Media": "Consumer / Media",
    "Agentic Dev": "Agentic App Developer",
}


def canonical_icp(name):
    """Map a fit-matrix column heading onto the canonical ICP name."""
    n = name.strip()
    if n in ICPS:
        return n
    if n in ICP_HEADER_ALIASES:
        return ICP_HEADER_ALIASES[n]
    squash = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    for canon in ICPS:
        if squash(canon) == squash(n):
            return canon
    return None


def parse_icp_fit_matrix(path):
    """Parse the archetype × ICP fit matrix from A3_icps.md.

    Raises if any column heading cannot be resolved to a canonical ICP, or if
    any canonical ICP is missing from the table. Silence here corrupts every
    ICP-conditioned result downstream.
    """
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    # Locate the header row: "| Archetype | Regulated Enterprise | ..."
    header_match = re.search(r"^\|\s*Archetype\s*\|\s*Regulated Enterprise.*$", s, re.M)
    if not header_match:
        raise RuntimeError("Could not locate ICP fit matrix header in A3_icps.md")
    start = header_match.start()
    tail = s[start:]
    end = tail.find("\n\n")
    block = tail[:end] if end != -1 else tail
    lines = [ln for ln in block.splitlines() if ln.strip().startswith("|")]
    header_cells = [c.strip() for c in lines[0].strip("|").split("|")]
    raw_headings = header_cells[1:]

    icps_ordered, unresolved = [], []
    for h in raw_headings:
        c = canonical_icp(h)
        if c is None:
            unresolved.append(h)
        icps_ordered.append(c or h)
    if unresolved:
        raise RuntimeError(
            "ICP fit matrix in %s has column heading(s) that do not match any "
            "canonical ICP: %s.\nExpected one of: %s"
            % (path, ", ".join(repr(u) for u in unresolved), ", ".join(ICPS))
        )
    missing = [i for i in ICPS if i not in icps_ordered]
    if missing:
        raise RuntimeError(
            "ICP fit matrix in %s is missing column(s) for: %s"
            % (path, ", ".join(missing))
        )

    fit = {}
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < len(header_cells):
            continue
        archetype = cells[0]
        if not archetype or set(archetype) <= set("-"):
            continue
        row = {}
        for i, icp in enumerate(icps_ordered, start=1):
            val = cells[i] if i < len(cells) else "M"
            row[icp] = ICP_FIT_PROXY.get(val, 0.60)
        fit[archetype] = row
    return fit


# --- Overrides (for what-if scenarios) ---


def apply_probability_overrides(trends, overrides):
    """Return a copy of `trends` with the probability field of specific trend IDs replaced.

    Parameters
    ----------
    trends : list of dict
        Trend records parsed via parse_trend_file.
    overrides : dict, {trend_id: probability_value}
        e.g. {"T-sw-operator-software-divergence": "H"} to force H probability.
        Values not in {"H", "M", "L"} are ignored with a warning.

    Returns
    -------
    list of dict (shallow-copied trend records with overridden probability field)
    """
    if not overrides:
        return trends

    # A scenario that targets a trend ID no longer in the inventory (e.g. one
    # retired to trends/_retired/) used to be a silent no-op, which made a
    # vacuous scenario look like a passed stress test. Surface it instead.
    known = {t["id"] for t in trends}
    unknown = sorted(set(overrides) - known)
    if unknown:
        print("  WARNING: override targets not in the trend inventory (ignored): %s"
              % ", ".join(unknown))

    # Likewise, an override that restates a trend's existing value changes
    # nothing. Report the count so a no-op scenario is visible in the log.
    restated = sorted(t["id"] for t in trends
                      if t["id"] in overrides and t["probability"] == overrides[t["id"]])
    effective = [tid for tid in overrides if tid in known and tid not in restated]
    if not effective:
        print("  WARNING: scenario has NO effective overrides — it reproduces the "
              "baseline exactly and is not evidence of robustness.")
    elif restated:
        print("  note: %d of %d targets already at the requested value (%s)"
              % (len(restated), len(overrides), ", ".join(restated)))

    result = []
    valid = {"H", "M", "L"}
    for t in trends:
        override_val = overrides.get(t["id"])
        if override_val is None:
            result.append(t)
            continue
        if override_val not in valid:
            print(f"  [warn] apply_probability_overrides: skipping invalid value {override_val!r} for {t['id']}")
            result.append(t)
            continue
        new_t = dict(t)  # shallow copy is fine — we only mutate the top-level probability
        new_t["probability"] = override_val
        result.append(new_t)
    return result


# --- Scoring ---


def contribution(trend, archetype, horizon, coverage):
    p = PROB_PROXY.get(trend["probability"], 0.55)
    c = CONF_PROXY.get(trend["confidence"], 0.70)
    d = DECAY.get(trend["timeline"], {}).get(horizon, 0.5)
    penalty = CONTESTED_PENALTY if trend["contested"] else 1.0
    cov = coverage.get(archetype, {})

    # Layers the archetype HOLDS and layers it BUYS FROM are different economic
    # positions, and stack_effect points the opposite way for each.
    #
    # stack_effect measures the trend's effect on value capture AT that layer.
    # If you hold the layer, rising capture there is yours. If you do not hold
    # it, you are buying from whoever does: rising capture at that layer means
    # your supplier extracts more from you, and falling capture means your
    # input commoditises. So for an uncovered layer the sign inverts.
    #
    # Two worked cases:
    #   T-hw-non-nvidia-frontier  L-1a: --  silicon design commoditises.
    #     Hyperscaler designs silicon -> its moat erodes -> negative.
    #     Aggregator buys silicon     -> cheaper inputs   -> positive.
    #   T-hw-energy-wall          L-2: ++  generation becomes a moat.
    #     Sovereign owns generation -> positive.
    #     Neocloud buys power       -> pays more -> negative.
    #
    # Before 2026-08-07 this term was attenuated but NOT inverted, so a
    # non-holder was scored as a faint holder. C3_scoring.md's own rationale
    # described the inverted behaviour while the code did the opposite.
    # Corrected here; magnitude (the 0.15 residual weight) is unchanged.
    uncovered_w = COVERAGE_PROXY["—"]
    layer_sum = 0.0
    for L in LAYERS:
        effect = trend["stack_effect"].get(L, 0)
        w = cov.get(L, uncovered_w)
        holds = abs(w - uncovered_w) > 1e-9
        layer_sum += (effect * w) if holds else (-effect * w)
    ae = trend["archetype_effect"].get(archetype, 0) * ARCHETYPE_EFFECT_WEIGHT
    combined = layer_sum + ae
    return p * c * d * penalty * combined


def score_unconditioned(trends, coverage):
    results = {}
    for archetype in coverage:
        results[archetype] = {"scores": {}, "contributions": {}}
        for h in HORIZONS:
            contribs = [
                (t["id"], contribution(t, archetype, h, coverage)) for t in trends
            ]
            total = sum(c for _, c in contribs)
            results[archetype]["scores"][h] = round(total, 3)
            results[archetype]["contributions"][h] = sorted(
                [(tid, round(c, 3)) for tid, c in contribs], key=lambda x: -abs(x[1])
            )
    for h in HORIZONS:
        vals = [results[a]["scores"][h] for a in results]
        m = max(abs(v) for v in vals) or 1.0
        for a in results:
            results[a]["scores"][f"{h}_norm"] = round(results[a]["scores"][h] / m, 3)
    return results


def score_icp_conditioned(trends, coverage, icp_fit):
    """Produce archetype × ICP × horizon score matrix."""
    matrix = {}
    for archetype in coverage:
        matrix[archetype] = {}
        for icp in ICPS:
            matrix[archetype][icp] = {}
            fit = icp_fit.get(archetype, {}).get(icp, 0.6)
            for h in HORIZONS:
                total = 0.0
                for t in trends:
                    base = contribution(t, archetype, h, coverage)
                    total += base * t["icp_relevance"].get(icp, 0.6)
                matrix[archetype][icp][h] = round(fit * total, 3)
    # normalise per (ICP, horizon) column: for each (ICP, horizon), the top-absolute score = 1.0
    for icp in ICPS:
        for h in HORIZONS:
            vals = [matrix[a][icp][h] for a in matrix]
            m = max(abs(v) for v in vals) or 1.0
            for a in matrix:
                matrix[a][icp][f"{h}_norm"] = round(matrix[a][icp][h] / m, 3)
    return matrix


# --- Writers ---


def write_markdown(unconditioned, icp_matrix, trends, out_path):
    lines = ["# Scored Results (baseline pass, v1.5 with archetype_effect + ICP conditioning)", ""]
    lines.append("**Generated by:** `05_framework/tools/score.py`")
    lines.append(f"**Aggregation spec:** `C3_scoring.md` · **ICP layer:** `A3_icps.md`")
    lines.append(f"**Trends scored:** {len(trends)} · **Archetypes:** {len(unconditioned)} · **ICPs:** {len(ICPS)}")
    lines.append("")
    lines.append("**Reading key:** raw scores are unbounded; `_norm` is normalised to `[-1, +1]` per column (per-horizon in unconditioned; per (ICP × horizon) in conditioned).")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Unconditioned headline
    lines.append("## Unconditioned baseline (all ICPs weighted equally)")
    lines.append("")
    lines.append("Aggregates across ICPs with `icp_relevance` weights but without the ICP fit multiplier. This is the \"how favourable is the overall trend environment for this archetype\" view.")
    lines.append("")
    header_parts = ["Archetype"] + [f"{h}" for h in HORIZONS] + [f"{h}_norm" for h in HORIZONS]
    lines.append("| " + " | ".join(header_parts) + " |")
    lines.append("|" + "|".join(["---"] + ["---:" for _ in range(2 * len(HORIZONS))]) + "|")
    for a, r in unconditioned.items():
        s = r["scores"]
        row_vals = [f"{s[h]:+.2f}" for h in HORIZONS] + [f"{s[f'{h}_norm']:+.2f}" for h in HORIZONS]
        lines.append(f"| {a} | " + " | ".join(row_vals) + " |")
    lines.append("")
    lines.append("---")
    lines.append("")

    # ICP-conditioned matrices, one table per horizon
    for h in HORIZONS:
        lines.append(f"## ICP-conditioned scores @ `{h}` horizon (normalised per column)")
        lines.append("")
        header = "| Archetype |" + "|".join(f" {icp} " for icp in ICPS) + "|"
        sep = "|---|" + "|".join(":---:" for _ in ICPS) + "|"
        lines.append(header)
        lines.append(sep)
        for a in icp_matrix:
            row = [f"| {a} |"]
            for icp in ICPS:
                v = icp_matrix[a][icp][f"{h}_norm"]
                row.append(f" {v:+.2f} |")
            lines.append("".join(row))
        lines.append("")
        # Winner per ICP at this horizon
        lines.append(f"**Winner per ICP @ `{h}`:**")
        for icp in ICPS:
            winner = max(icp_matrix, key=lambda a: icp_matrix[a][icp][h])
            score = icp_matrix[winner][icp][h]
            lines.append(f"- {icp}: **{winner}** (raw {score:+.2f})")
        lines.append("")
        lines.append("---")
        lines.append("")

    # Per-archetype score cards
    lines.append("## Per-archetype detail cards (unconditioned)")
    lines.append("")
    for a, r in unconditioned.items():
        lines.append(f"### {a}")
        lines.append("")
        s = r["scores"]
        score_parts = [f"{h}={s[h]:+.2f} (norm {s[f'{h}_norm']:+.2f})" for h in HORIZONS]
        lines.append(f"**Scores:** " + " · ".join(score_parts))
        lines.append("")
        for h in HORIZONS:
            contribs = r["contributions"][h]
            top_positive = [c for c in contribs if c[1] > 0][:5]
            top_negative = [c for c in contribs if c[1] < 0][:5]
            lines.append(f"**Top positive at `{h}`:**")
            for tid, c in top_positive:
                lines.append(f"  - `{tid}`: +{c:.3f}")
            if top_negative:
                lines.append(f"**Top negative at `{h}`:**")
                for tid, c in top_negative:
                    lines.append(f"  - `{tid}`: {c:.3f}")
            else:
                lines.append(f"**Top negative at `{h}`:** (none — all contributions non-negative)")
            lines.append("")
        lines.append("---")
        lines.append("")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def write_json(unconditioned, icp_matrix, trends, out_path):
    payload = {
        "generated_by": "05_framework/tools/score.py",
        "spec": "C3_scoring.md (v1.5 with archetype_effect + ICP conditioning)",
        "trend_count": len(trends),
        "icps": ICPS,
        "unconditioned": unconditioned,
        "icp_conditioned": icp_matrix,
        "trend_meta": [
            {
                "id": t["id"],
                "axis": t["axis"],
                "timeline": t["timeline"],
                "probability": t["probability"],
                "confidence": t["confidence"],
                "contested": t["contested"],
                "has_archetype_effect": bool(t["archetype_effect"]),
            }
            for t in trends
        ],
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


# --- Main ---


def main():
    fw = find_framework_root()
    trend_files = sorted(glob.glob(str(fw / "trends" / "*.md")))
    trends = [t for t in (parse_trend_file(p) for p in trend_files) if t]
    coverage = parse_coverage_matrix(fw / "A2_archetypes.md")
    icp_fit = parse_icp_fit_matrix(fw / "A3_icps.md")

    unconditioned = score_unconditioned(trends, coverage)
    icp_matrix = score_icp_conditioned(trends, coverage, icp_fit)

    out_md = fw / "_scored_results.md"
    out_json = fw / "_scored_results.json"
    write_markdown(unconditioned, icp_matrix, trends, out_md)
    write_json(unconditioned, icp_matrix, trends, out_json)

    print(f"Scored {len(trends)} trends × {len(coverage)} archetypes × {len(ICPS)} ICPs.")
    print(f"Wrote: {out_md}")
    print(f"Wrote: {out_json}")
    print()
    print("Unconditioned headline (normalised to [-1, +1] per horizon):")
    for a, r in unconditioned.items():
        s = r["scores"]
        norm_parts = "   ".join(f"{h}={s[f'{h}_norm']:+.2f}" for h in HORIZONS)
        print(f"  {a:35s}  {norm_parts}")
    print()
    headline_horizon = "3yr" if "3yr" in HORIZONS else HORIZONS[-1]
    print(f"Winner per ICP @ {headline_horizon} horizon:")
    for icp in ICPS:
        winner = max(icp_matrix, key=lambda a: icp_matrix[a][icp][headline_horizon])
        score = icp_matrix[winner][icp][headline_horizon]
        print(f"  {icp:30s}  ->  {winner:35s}  (raw {score:+.2f})")


if __name__ == "__main__":
    main()
