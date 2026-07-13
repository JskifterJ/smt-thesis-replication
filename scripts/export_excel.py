"""
Export the framework to an editable Excel workbook.

Reads the framework's canonical markdown artifacts (trends, archetypes, ICPs, scoring params)
and produces `05_framework/_framework.xlsx` with editable input sheets and computed score sheets.

Design notes: see `_context/tooling_architecture.md` (tbd) for the markdown-canonical /
Excel-analyst-view rationale. Regenerate on every framework change via:

    python 05_framework/tools/export_excel.py

Requires: openpyxl (`pip install openpyxl`).

Colour convention:
  YELLOW  = editable input (user can change; requires re-run to propagate to score sheets)
  BLUE    = computed value (from Python; treat as read-only)
  GREY    = metadata / fixed
  BOLD    = header row / section title

To live-edit assumptions and see recomputed scores without re-running Python: edit the
input cells, then either (a) re-run this script or (b) manually recompute using the
formula documented in the README sheet.
"""
import glob
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.drawing.image import Image as XLImage

# Reuse the parsing + scoring logic
import sys
# Add this script's own directory to sys.path so `import score` works
# from both thesis-repo layout (05_framework/tools/) and standalone
# replication-repo layout (scripts/).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import (
    find_framework_root,
    parse_trend_file,
    parse_coverage_matrix,
    parse_icp_fit_matrix,
    score_unconditioned,
    score_icp_conditioned,
    apply_probability_overrides,
    PROB_PROXY,
    CONF_PROXY,
    STACK_PROXY,
    COVERAGE_PROXY,
    ICP_RELEVANCE_PROXY,
    ICP_FIT_PROXY,
    ARCHETYPE_EFFECT_WEIGHT,
    CONTESTED_PENALTY,
    DECAY,
    LAYERS,
    HORIZONS,
    ICPS,
    contribution,
)


# --- Styling helpers ---

YELLOW = PatternFill("solid", fgColor="FFF2CC")
BLUE = PatternFill("solid", fgColor="D9E1F2")
GREY = PatternFill("solid", fgColor="EDEDED")
DARK_HEADER = PatternFill("solid", fgColor="305496")
LIGHT_HEADER = PatternFill("solid", fgColor="8EA9DB")
BOLD = Font(bold=True)
WHITE_BOLD = Font(bold=True, color="FFFFFF")
THIN_BORDER = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)
CENTER = Alignment(horizontal="center", vertical="center")
WRAP = Alignment(horizontal="left", vertical="top", wrap_text=True)


GUIDANCE_FILL = PatternFill("solid", fgColor="FFF9C4")   # pale yellow, distinct from YELLOW
GUIDANCE_BORDER = Border(
    left=Side(style="medium", color="B58900"),
    right=Side(style="medium", color="B58900"),
    top=Side(style="medium", color="B58900"),
    bottom=Side(style="medium", color="B58900"),
)


def write_guidance_box(ws, title, body_lines, column_span=6, start_row=1):
    """Write a guidance banner at the top of a sheet.

    Args:
        ws: worksheet
        title: string, shown in bold as the banner heading
        body_lines: list of strings, rendered one per row under the title
        column_span: how many columns the banner should span horizontally
        start_row: row to start the banner at (default 1)

    Returns:
        row index of the first line AFTER the banner (i.e., where content can begin).
    """
    row = start_row
    tc = ws.cell(row=row, column=1, value=f"▶ Guidance — {title}")
    tc.font = Font(bold=True, size=11, color="704A00")
    tc.fill = GUIDANCE_FILL
    tc.alignment = Alignment(vertical="center")
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=column_span)
    row += 1
    for line in body_lines:
        c = ws.cell(row=row, column=1, value=line)
        c.font = Font(size=10, color="333333")
        c.fill = GUIDANCE_FILL
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=column_span)
        # Auto-fit row height for wrapped content
        ws.row_dimensions[row].height = max(18, 15 + 5 * (len(line) // (column_span * 15)))
        row += 1
    # Blank spacer row
    row += 1
    return row


def apply_header_row(ws, row, cols, style_fill=DARK_HEADER, font=WHITE_BOLD):
    for col_idx in range(1, cols + 1):
        cell = ws.cell(row=row, column=col_idx)
        cell.fill = style_fill
        cell.font = font
        cell.alignment = CENTER
        cell.border = THIN_BORDER


def set_column_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


# --- Sheet writers ---


def write_readme(wb, trend_count):
    ws = wb.create_sheet("README", 0)
    lines = [
        ("SMT Thesis · GPU Compute Positioning Framework · Analyst Workbook", 16, True, None),
        ("", None, False, None),
        (f"Generated by: 05_framework/tools/export_excel.py", 10, False, None),
        (f"Trends included: {trend_count}", 10, False, None),
        (f"Archetypes: 6 · ICPs: 6 · Horizons: 3 (now, 3yr, 7yr)", 10, False, None),
        ("", None, False, None),
        ("How to use this workbook", 12, True, None),
        ("", None, False, None),
        ("Sheets in reading order:", 10, True, None),
        ("  Parameters — numeric proxies for ordinal ratings (probability, confidence, coverage, decay, weights)", 10, False, None),
        ("  Trends — one row per trend, all frontmatter fields flattened; edit here to explore what-ifs", 10, False, None),
        ("  Archetypes — 6 archetypes × 8 stack layers coverage matrix", 10, False, None),
        ("  ICPs — 6 archetypes × 6 ICPs fit matrix", 10, False, None),
        ("  Scores Unconditioned — headline scores per archetype × horizon (baseline)", 10, False, None),
        ("  Scores ICP Conditioned — per archetype × ICP × horizon (108 cells)", 10, False, None),
        ("  Top Drivers — the specific trend contributions that drive each archetype's score", 10, False, None),
        ("", None, False, None),
        ("Cell colour convention", 12, True, None),
        ("", None, False, None),
        ("  YELLOW = editable input (probability, coverage, weights, etc.)", 10, False, YELLOW),
        ("  BLUE   = computed value (from the Python scorer)", 10, False, BLUE),
        ("  GREY   = metadata / fixed structural cells", 10, False, GREY),
        ("", None, False, None),
        ("How to propagate an assumption change", 12, True, None),
        ("", None, False, None),
        ("This workbook is regenerated from markdown source files each run. Values in editable cells", 10, False, None),
        ("are exported for reference and local what-if exploration only. To PERSIST a change:", 10, False, None),
        ("", None, False, None),
        ("  1. Locate the underlying markdown file in 05_framework/ (trends/, A1_stack.md, A2_archetypes.md,", 10, False, None),
        ("     A3_icps.md, or C3_scoring.md).", 10, False, None),
        ("  2. Edit the frontmatter field, matrix cell, or parameter directly in that file.", 10, False, None),
        ("  3. Log the change in 05_framework/CHANGELOG.md with rationale + source.", 10, False, None),
        ("  4. Re-run  python 05_framework/tools/export_excel.py  to regenerate this workbook.", 10, False, None),
        ("", None, False, None),
        ("To explore locally without persisting: edit the input cells, save this file under a", 10, False, None),
        ("different name (e.g. _framework_scenario_bear.xlsx), and re-run the scorer manually", 10, False, None),
        ("in Excel using the formula documented on the Scores Unconditioned sheet.", 10, False, None),
        ("", None, False, None),
        ("Scoring formula (see C3_scoring.md for full spec)", 12, True, None),
        ("", None, False, None),
        ("  contribution(trend, archetype, horizon) =", 10, False, None),
        ("     PROB × CONF × DECAY × CONTESTED_PENALTY ×", 10, False, None),
        ("     ( Σ over layers L: stack_effect(L) × coverage(archetype, L)", 10, False, None),
        ("       + ARCHETYPE_EFFECT_WEIGHT × archetype_effect(archetype) )", 10, False, None),
        ("", None, False, None),
        ("  score(archetype, horizon) = Σ contribution over all trends", 10, False, None),
        ("  score(archetype, ICP, horizon) = fit(archetype, ICP) × Σ contribution × icp_relevance(trend, ICP)", 10, False, None),
        ("", None, False, None),
        ("Sensitivity analysis", 12, True, None),
        ("", None, False, None),
        ("For robust sensitivity: run  python 05_framework/tools/sensitivity.py  which flexes the top", 10, False, None),
        ("contributing trends by ±1 ordinal step per archetype and reports a flex-band.", 10, False, None),
        ("Output: 05_framework/_sensitivity_results.md and _sensitivity_results.json.", 10, False, None),
        ("", None, False, None),
        ("Named scenarios (see C3_scoring.md §Sensitivity)", 12, True, None),
        ("", None, False, None),
        ("  A — Divergence wins by 2028 (operator/software split materialises, open-weight closes)", 10, False, None),
        ("  B — Hyperscalers re-consolidate (custom silicon dominates, sovereignty pressure eases)", 10, False, None),
        ("  C — Financing shock (one major neocloud default; residual value discovery fast)", 10, False, None),
        ("  D — Efficiency drives rebound (Jevons dominates; agentic + fine-tuning explode)", 10, False, None),
        ("", None, False, None),
        ("Provenance & audit trail", 12, True, None),
        ("", None, False, None),
        ("  Every trend record traces to bibkeys in 02_lit_review/references.bib or internal source IDs in", 10, False, None),
        ("  02_lit_review/internal_sources.md.", 10, False, None),
        ("  Every framework change is logged in 05_framework/CHANGELOG.md with source pointer.", 10, False, None),
        ("  Every trend has a next_review date; the D1 update playbook processes new evidence.", 10, False, None),
    ]
    for i, (text, size, bold, fill) in enumerate(lines, start=1):
        cell = ws.cell(row=i, column=1, value=text)
        if size:
            cell.font = Font(size=size, bold=bold)
        if fill:
            cell.fill = fill
    set_column_widths(ws, [120])


def write_parameters(wb):
    ws = wb.create_sheet("Parameters")
    row = write_guidance_box(ws, "Parameters sheet", [
        "This sheet documents every ordinal-to-numeric proxy the scoring aggregation uses. Ordinal ratings (H / M / L / P / S / '—' / ++ / + / 0 / − / −−) are converted to numeric values via the tables below and then combined in the scoring formula (see README for the full equation).",
        "How to read: each block shows the ordinal label, its numeric proxy, and a short description. YELLOW cells are the numeric values the scorer reads. GREY cells are the ordinal labels.",
        "How to edit: this workbook is a snapshot output of the Python scorer. Editing values here does NOT change downstream results in this file. To persist a change, edit 05_framework/C3_scoring.md, then re-run  python 05_framework/tools/export_excel.py.",
        "For local exploration only, edit here and manually recompute using the formula on the README sheet.",
    ], column_span=4)
    ws.cell(row=row, column=1, value="Numeric proxies and weights (editable to explore what-ifs; re-run script to persist)").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    row += 2
    # Section: probability
    ws.cell(row=row, column=1, value="Probability proxy (H/M/L → numeric)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Ordinal").font = BOLD
    ws.cell(row=row, column=2, value="Numeric").font = BOLD
    ws.cell(row=row, column=3, value="Description").font = BOLD
    row += 1
    for k, v in PROB_PROXY.items():
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        desc = {"H": ">70% probability the trend plays out as described",
                "M": "40-70%", "L": "<40%"}
        ws.cell(row=row, column=3, value=desc[k])
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Confidence proxy (H/M/L → multiplier)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Ordinal").font = BOLD
    ws.cell(row=row, column=2, value="Multiplier").font = BOLD
    ws.cell(row=row, column=3, value="Description").font = BOLD
    row += 1
    for k, v in CONF_PROXY.items():
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        desc = {"H": "multiple independent primary sources",
                "M": "limited or contested",
                "L": "single source or speculative"}
        ws.cell(row=row, column=3, value=desc[k])
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Stack effect proxy (ordinal → numeric Δ)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Ordinal").font = BOLD
    ws.cell(row=row, column=2, value="Numeric").font = BOLD
    row += 1
    for k, v in STACK_PROXY.items():
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Coverage weight (archetype × layer)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Coverage").font = BOLD
    ws.cell(row=row, column=2, value="Weight").font = BOLD
    ws.cell(row=row, column=3, value="Description").font = BOLD
    row += 1
    coverage_desc = {"P": "Primary — archetype must own/control this layer",
                     "S": "Secondary — via partnership or standard interface",
                     "—": "Uncovered — residual exposure (entry cost / substitution)",
                     "-": "Uncovered (alt dash)",
                     "": "Uncovered (blank)"}
    for k, v in COVERAGE_PROXY.items():
        if k == "":
            continue
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        ws.cell(row=row, column=3, value=coverage_desc.get(k, ""))
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Timeline × Horizon decay table").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Timeline").font = BOLD
    for i, h in enumerate(HORIZONS, start=2):
        ws.cell(row=row, column=i, value=h).font = BOLD
    row += 1
    for timeline, hs in DECAY.items():
        ws.cell(row=row, column=1, value=timeline).fill = GREY
        for i, h in enumerate(HORIZONS, start=2):
            c = ws.cell(row=row, column=i, value=hs[h])
            c.fill = YELLOW
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="Global weights").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="ARCHETYPE_EFFECT_WEIGHT")
    c = ws.cell(row=row, column=2, value=ARCHETYPE_EFFECT_WEIGHT)
    c.fill = YELLOW
    ws.cell(row=row, column=3, value="Scale applied to per-archetype override in each contribution")
    row += 1
    ws.cell(row=row, column=1, value="CONTESTED_PENALTY")
    c = ws.cell(row=row, column=2, value=CONTESTED_PENALTY)
    c.fill = YELLOW
    ws.cell(row=row, column=3, value="Multiplier when trend has non-empty contested_by list")
    row += 1

    row += 1
    ws.cell(row=row, column=1, value="ICP relevance proxy (per trend)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Ordinal").font = BOLD
    ws.cell(row=row, column=2, value="Weight").font = BOLD
    row += 1
    for k, v in ICP_RELEVANCE_PROXY.items():
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="ICP fit proxy (archetype × ICP base rate)").font = BOLD
    row += 1
    ws.cell(row=row, column=1, value="Ordinal").font = BOLD
    ws.cell(row=row, column=2, value="Weight").font = BOLD
    row += 1
    for k, v in ICP_FIT_PROXY.items():
        ws.cell(row=row, column=1, value=k).fill = GREY
        c = ws.cell(row=row, column=2, value=v)
        c.fill = YELLOW
        row += 1

    set_column_widths(ws, [30, 12, 60])


def write_trends(wb, trends):
    ws = wb.create_sheet("Trends")
    guidance_end = write_guidance_box(ws, "Trends sheet", [
        "Every row is one trend from the 21-trend inventory. Columns split into three groups: metadata (ID, Name, Axis, Timeline, Probability, Confidence, Contested), per-stack-layer effect (SE:L-2 through SE:L7), per-archetype override (AE:...), and per-ICP relevance (ICP:...).",
        "Probability / Confidence use H / M / L ordinals (proxies on the Parameters sheet). Timeline uses <1yr / 1-3yr / 3-5yr / >5yr. Stack effect (SE:) uses ++ / + / 0 / − / −− to indicate how the trend shifts defensibility at that layer. Archetype effect (AE:) uses the same ordinals as an OPTIONAL override when the pure layer-sum would under- or over-represent a trend's real signal for a specific archetype.",
        "Editing here is for local what-if only; source of truth is the per-trend markdown files in 05_framework/trends/. To persist a change: edit the corresponding trend record, log the change in 05_framework/CHANGELOG.md, then re-run  python 05_framework/tools/export_excel.py.",
    ], column_span=8, start_row=1)
    headers = (
        ["ID", "Name", "Axis", "Timeline", "Probability", "Confidence", "Contested"]
        + [f"SE:{L}" for L in LAYERS]
        + [f"AE:{a}" for a in ["Hyperscaler", "Neocloud", "Orchestrator", "Aggregator", "Inference-first Specialist", "Sovereign / Regulated Cloud"]]
        + [f"ICP:{icp}" for icp in ICPS]
    )
    header_row = guidance_end
    for i, h in enumerate(headers, start=1):
        ws.cell(row=header_row, column=i, value=h)
    apply_header_row(ws, header_row, len(headers))
    ws.freeze_panes = f"C{header_row + 1}"

    # Reverse-map numeric back to ordinal for display
    stack_rev = {v: k for k, v in STACK_PROXY.items() if k in ("++", "+", "0", "-", "--")}
    icp_rev = {v: k for k, v in ICP_RELEVANCE_PROXY.items()}

    for t in trends:
        row = [
            t["id"], t["name"], t["axis"], t["timeline"],
            t["probability"], t["confidence"], "TRUE" if t["contested"] else "FALSE",
        ]
        for L in LAYERS:
            row.append(stack_rev.get(t["stack_effect"].get(L, 0), "0"))
        # Archetype effects — order must match header
        for a in ["Hyperscaler", "Neocloud", "Orchestrator", "Aggregator", "Inference-first Specialist", "Sovereign / Regulated Cloud"]:
            v = t["archetype_effect"].get(a, 0)
            row.append(stack_rev.get(v, "0"))
        for icp in ICPS:
            v = t["icp_relevance"].get(icp, 0.6)
            row.append(icp_rev.get(v, "M"))
        ws.append(row)

    # Style: yellow for editable columns, grey for ID/name
    n_cols = len(headers)
    trend_first_row = header_row + 1
    trend_last_row = header_row + len(trends)
    for row_idx in range(trend_first_row, trend_last_row + 1):
        for col_idx in range(1, n_cols + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = THIN_BORDER
            if col_idx <= 3:  # ID, Name, Axis — grey (metadata)
                cell.fill = GREY
            else:
                cell.fill = YELLOW
            if col_idx > 7:
                cell.alignment = CENTER

    widths = [35, 60, 12, 10, 12, 12, 10] + [7] * 8 + [12] * 6 + [22] * 6
    set_column_widths(ws, widths)


def write_archetypes(wb, coverage):
    ws = wb.create_sheet("Archetypes")
    guidance_end = write_guidance_box(ws, "Archetypes sheet", [
        "This matrix defines each of the six business-model archetypes by their coverage across the ten stack layers (L-2 through L7). It is the framework's central structural input.",
        "P = Primary coverage (archetype must own or control this layer; coverage weight = 1.00 in the scoring formula).  S = Secondary coverage (touches via partnership or standard interface; weight = 0.50).  '—' = uncovered residual (weight = 0.15, capturing exposure to substitution / entry-cost effects at layers the archetype does not itself own).",
        "Read a row as: this archetype's stack-coverage vector. The framework scores each archetype by summing per-layer trend effects weighted by these coverage values (see scoring formula on README).",
        "Editing here does not persist. Source of truth: 05_framework/A2_archetypes.md. To change an archetype's coverage, edit that file, log the change in CHANGELOG, and re-run export_excel.py.",
    ], column_span=len(LAYERS) + 1)
    title_row = guidance_end
    ws.cell(row=title_row, column=1, value="Archetype × Stack Layer Coverage Matrix (edit; re-run to propagate)").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=title_row, start_column=1, end_row=title_row, end_column=len(LAYERS) + 1)

    header_row = title_row + 2
    header = ["Archetype"] + LAYERS
    for i, h in enumerate(header, start=1):
        ws.cell(row=header_row, column=i, value=h)
    apply_header_row(ws, header_row, len(header))

    coverage_rev = {1.0: "P", 0.5: "S", 0.15: "—"}
    data_first = header_row + 1
    for i, (a, row) in enumerate(coverage.items()):
        r = data_first + i
        ws.cell(row=r, column=1, value=a)
        for j, L in enumerate(LAYERS, start=2):
            ws.cell(row=r, column=j, value=coverage_rev.get(row.get(L, 0.15), "—"))

    # Style
    data_last = data_first + len(coverage) - 1
    for row_idx in range(data_first, data_last + 1):
        cell = ws.cell(row=row_idx, column=1)
        cell.fill = GREY
        cell.font = BOLD
        cell.border = THIN_BORDER
        for col_idx in range(2, len(LAYERS) + 2):
            c = ws.cell(row=row_idx, column=col_idx)
            c.fill = YELLOW
            c.alignment = CENTER
            c.border = THIN_BORDER

    set_column_widths(ws, [30] + [8] * len(LAYERS))


def write_icps(wb, icp_fit):
    ws = wb.create_sheet("ICPs")
    guidance_end = write_guidance_box(ws, "ICPs (Ideal Customer Profiles) sheet", [
        "This matrix rates how well each archetype's product profile (stack coverage, pricing model, compliance posture, sales motion) matches each ICP's procurement needs. It is the base-rate fit factor f(A, I) in the ICP-conditioned score formula.",
        "H = Natural fit (proxy 1.00); M = Adequate fit (0.60); L = Poor fit (0.20). See Parameters sheet.",
        "Note: this fit is DISTINCT from per-trend ICP relevance (r(t, I), which sits in the Trends sheet columns ICP:*). Fit answers 'does this archetype's product match this ICP?' independent of trends; relevance answers 'does this specific trend affect this ICP's decision?'.",
        "Editing here does not persist. Source of truth: 05_framework/A3_icps.md. To change fit, edit that file and re-run export_excel.py.",
    ], column_span=len(ICPS) + 1)
    title_row = guidance_end
    ws.cell(row=title_row, column=1, value="Archetype × ICP Base-rate Fit Matrix (edit; re-run to propagate)").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=title_row, start_column=1, end_row=title_row, end_column=len(ICPS) + 1)

    header_row = title_row + 2
    header = ["Archetype"] + ICPS
    for i, h in enumerate(header, start=1):
        ws.cell(row=header_row, column=i, value=h)
    apply_header_row(ws, header_row, len(header))

    fit_rev = {1.0: "H", 0.6: "M", 0.2: "L"}
    data_first = header_row + 1
    for i, (a, row) in enumerate(icp_fit.items()):
        r = data_first + i
        ws.cell(row=r, column=1, value=a)
        for j, icp in enumerate(ICPS, start=2):
            ws.cell(row=r, column=j, value=fit_rev.get(row.get(icp, 0.6), "M"))

    data_last = data_first + len(icp_fit) - 1
    for row_idx in range(data_first, data_last + 1):
        cell = ws.cell(row=row_idx, column=1)
        cell.fill = GREY
        cell.font = BOLD
        cell.border = THIN_BORDER
        for col_idx in range(2, len(ICPS) + 2):
            c = ws.cell(row=row_idx, column=col_idx)
            c.fill = YELLOW
            c.alignment = CENTER
            c.border = THIN_BORDER

    set_column_widths(ws, [30] + [22] * len(ICPS))


def write_scores_unconditioned(wb, unconditioned):
    ws = wb.create_sheet("Scores Unconditioned")
    guidance_end = write_guidance_box(ws, "Scores Unconditioned sheet", [
        "This sheet is a COMPUTED OUTPUT of the scoring aggregation (blue cells). Each row is an archetype, each pair of columns is a horizon: 'raw' is the un-normalised sum of contributions, 'norm' is normalised to [-1, +1] per horizon (the top-scoring archetype at each horizon receives +1.00 by construction).",
        "Editing values here has NO effect on downstream cells because this workbook is a static snapshot; the formula lives in Python (see README for full equation and the 'Scoring formula' section).",
        "Interpret ordinally: scores rank archetypes within a horizon; small numeric differences between adjacent scores may be within noise. See Ch 6 §6.1 in the thesis and the sensitivity flex-bands in the Charts sheet.",
        "To regenerate: edit source files (trends/*.md, A2/A3), then re-run  python 05_framework/tools/export_excel.py.",
    ], column_span=9)
    title_row = guidance_end
    ws.cell(row=title_row, column=1, value="Unconditioned scores — computed by Python scorer (blue cells; re-run to update)").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=title_row, start_column=1, end_row=title_row, end_column=9)

    header_row = title_row + 2
    header = ["Archetype",
              "now (raw)", "now (norm)",
              "1yr (raw)", "1yr (norm)",
              "3yr (raw)", "3yr (norm)",
              "5yr (raw)", "5yr (norm)"]
    for j, h in enumerate(header, start=1):
        ws.cell(row=header_row, column=j, value=h)
    apply_header_row(ws, header_row, len(header))

    data_first = header_row + 1
    for i, (a, r) in enumerate(unconditioned.items()):
        s = r["scores"]
        r_idx = data_first + i
        vals = [a, s["now"], s["now_norm"], s["1yr"], s["1yr_norm"], s["3yr"], s["3yr_norm"], s["5yr"], s["5yr_norm"]]
        for j, v in enumerate(vals, start=1):
            ws.cell(row=r_idx, column=j, value=v)

    data_last = data_first + len(unconditioned) - 1
    for row_idx in range(data_first, data_last + 1):
        c = ws.cell(row=row_idx, column=1)
        c.fill = GREY
        c.font = BOLD
        c.border = THIN_BORDER
        for col_idx in range(2, 10):
            cc = ws.cell(row=row_idx, column=col_idx)
            cc.fill = BLUE
            cc.alignment = CENTER
            cc.border = THIN_BORDER
            cc.number_format = "+0.00;-0.00"

    for col_letter in ("C", "E", "G", "I"):
        rng = f"{col_letter}{data_first}:{col_letter}{data_last}"
        ws.conditional_formatting.add(
            rng,
            ColorScaleRule(
                start_type="num", start_value=-1, start_color="F8696B",
                mid_type="num", mid_value=0, mid_color="FFEB84",
                end_type="num", end_value=1, end_color="63BE7B",
            ),
        )

    set_column_widths(ws, [35, 12, 12, 12, 12, 12, 12, 12, 12])


def write_scores_icp_conditioned(wb, icp_matrix):
    ws = wb.create_sheet("Scores ICP Conditioned")
    guidance_end = write_guidance_box(ws, "Scores ICP Conditioned sheet", [
        "This sheet shows the ICP-conditioned scoring output: one block per horizon (now, 1yr, 3yr, 5yr), each block a 6-archetype × 6-ICP matrix normalised per ICP column so the winning archetype for each ICP receives +1.00. The winner in each ICP × horizon is bold.",
        "The formula: S_ICP(A, I, h) = fit(A, I) × Σ_trends [ contribution(t, A, h) × icp_relevance(t, I) ], then normalised per ICP column.",
        "Use this sheet to answer 'which archetype should I be if my target is this specific customer?' — a materially different question from the unconditioned ordering. Reading tip: compare across ICPs (rows within a block) for the same archetype to see where that archetype wins; compare across archetypes (columns) for the same ICP to see the choice space.",
        "COMPUTED — editing here does not persist. Source: Python scorer. Re-run export_excel.py after changing inputs.",
    ], column_span=8)
    title_row = guidance_end
    ws.cell(row=title_row, column=1, value="ICP-conditioned scores (normalised per column). Winner in each ICP × horizon in bold.").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=title_row, start_column=1, end_row=title_row, end_column=8)

    row = title_row + 2
    for h in HORIZONS:
        ws.cell(row=row, column=1, value=f"Horizon: {h}").font = Font(bold=True, size=12)
        row += 1
        header = ["Archetype"] + ICPS
        for j, h_ in enumerate(header, start=1):
            c = ws.cell(row=row, column=j, value=h_)
            c.fill = DARK_HEADER
            c.font = WHITE_BOLD
            c.alignment = CENTER
            c.border = THIN_BORDER
        row += 1

        # find winner per ICP for bold-highlighting
        winners = {}
        for icp in ICPS:
            winner = max(icp_matrix, key=lambda a: icp_matrix[a][icp][h])
            winners[icp] = winner

        for a in icp_matrix:
            c = ws.cell(row=row, column=1, value=a)
            c.fill = GREY
            c.font = BOLD
            c.border = THIN_BORDER
            for j, icp in enumerate(ICPS, start=2):
                val = icp_matrix[a][icp][f"{h}_norm"]
                cc = ws.cell(row=row, column=j, value=val)
                cc.fill = BLUE
                cc.alignment = CENTER
                cc.border = THIN_BORDER
                cc.number_format = "+0.00;-0.00"
                if a == winners[icp]:
                    cc.font = Font(bold=True)
            row += 1

        # conditional formatting per ICP column
        col_start = row - len(icp_matrix)
        col_end = row - 1
        for j, icp in enumerate(ICPS, start=2):
            col_letter = get_column_letter(j)
            rng = f"{col_letter}{col_start}:{col_letter}{col_end}"
            ws.conditional_formatting.add(
                rng,
                ColorScaleRule(
                    start_type="num", start_value=-1, start_color="F8696B",
                    mid_type="num", mid_value=0, mid_color="FFEB84",
                    end_type="num", end_value=1, end_color="63BE7B",
                ),
            )

        row += 2  # spacer

    set_column_widths(ws, [35] + [22] * len(ICPS))


def write_charts_sheet(wb):
    """Embed the standalone PNG charts on a dedicated sheet."""
    ws = wb.create_sheet("Charts")
    ws["A1"] = "Framework figures (regenerated by tools/plot_results.py)"
    ws["A1"].font = Font(bold=True, size=13)

    charts = [
        ("F-7-1-scores-heatmap.png", "Fig 1 — Archetype × horizon score heatmap"),
        ("F-7-2-sensitivity-bars.png", "Fig 2 — Sensitivity flex-band per archetype × horizon"),
        ("F-7-3c-icp-heatmap-3yr.png", "Fig 3 — Archetype × ICP heatmap @ 3yr (headline horizon)"),
        ("F-7-3a-icp-heatmap-now.png", "Fig 3a — Archetype × ICP heatmap @ now"),
        ("F-7-3b-icp-heatmap-1yr.png", "Fig 3b — Archetype × ICP heatmap @ 1yr"),
        ("F-7-3d-icp-heatmap-5yr.png", "Fig 3d — Archetype × ICP heatmap @ 5yr"),
        ("F-7-4-archetype-layer-radar.png", "Fig 4 — Archetype × stack-layer coverage radar (6-panel)"),
        ("F-7-5-scenario-comparison.png", "Fig 5 — Archetype scores under baseline + 4 scenarios"),
    ]

    guidance_end = write_guidance_box(ws, "Charts sheet", [
        "Embedded PNGs of the framework figures generated by plot_results.py. Kept in-workbook for offline analyst use so a reader does not have to hunt for the figures.",
        "Regenerate: run  python 05_framework/tools/plot_results.py  to refresh the PNGs, then re-run export_excel.py to update this sheet.",
    ], column_span=1, start_row=2)
    # Look for figures next to the framework source (either 05_framework/../assets/figures
    # in the thesis repo, or replication_package/figures/ in the standalone repo)
    _fw = find_framework_root()
    candidate_fig_dirs = [
        _fw.parent / "assets" / "figures",  # thesis-repo: 05_framework/../assets/figures
        _fw.parent / "figures",              # standalone: framework/../figures
    ]
    fig_dir = next((d for d in candidate_fig_dirs if d.exists()), candidate_fig_dirs[0])
    row = guidance_end
    for fname, title in charts:
        fpath = fig_dir / fname
        if not fpath.exists():
            ws.cell(row=row, column=1, value=f"{title} — MISSING (run plot_results.py)").font = Font(italic=True, color="AA0000")
            row += 2
            continue
        title_cell = ws.cell(row=row, column=1, value=title)
        title_cell.font = Font(bold=True, size=11)
        row += 1
        img = XLImage(str(fpath))
        # Downscale to fit within a reasonable width in Excel
        img.width = int(img.width * 0.65)
        img.height = int(img.height * 0.65)
        ws.add_image(img, f"A{row}")
        # advance rows by height-in-cells (~15px per row)
        row += int(img.height / 15) + 3

    set_column_widths(ws, [90])


def write_top_drivers(wb, unconditioned):
    ws = wb.create_sheet("Top Drivers")
    guidance_end = write_guidance_box(ws, "Top Drivers sheet", [
        "For each archetype × horizon, this sheet shows the top five positive and top five negative trend contributions to that archetype's unconditioned score. Values in blue are the raw contribution c(t, A, h) — the term the aggregation sums over trends.",
        "Read this sheet to identify which trends are LOAD-BEARING for a given archetype: high positive contributions mean the archetype benefits from that trend's direction; high absolute negative contributions mean the archetype is exposed if the trend materialises. This is the underlying data behind the Load-Bearing Trends table in Ch 6 §6.7 of the thesis.",
        "The trend-level probability / confidence / stack-effect that generate each contribution live on the Trends sheet; the archetype's coverage vector that scales layer-effects lives on Archetypes.",
    ], column_span=5)
    title_row = guidance_end
    ws.cell(row=title_row, column=1, value="Top +/- trend contributions per archetype × horizon (unconditioned)").font = Font(bold=True, size=13)
    ws.merge_cells(start_row=title_row, start_column=1, end_row=title_row, end_column=5)

    row = title_row + 2
    for a, r in unconditioned.items():
        ws.cell(row=row, column=1, value=a).font = Font(bold=True, size=12)
        row += 1
        for h in HORIZONS:
            ws.cell(row=row, column=1, value=f"  @ {h}").font = Font(bold=True, italic=True)
            row += 1
            contribs = r["contributions"][h]
            pos = [c for c in contribs if c[1] > 0][:5]
            neg = [c for c in contribs if c[1] < 0][:5]

            ws.cell(row=row, column=1, value="    Positive:").font = BOLD
            ws.cell(row=row, column=2, value="Trend ID").font = BOLD
            ws.cell(row=row, column=3, value="Contribution").font = BOLD
            row += 1
            for tid, c in pos:
                ws.cell(row=row, column=2, value=tid)
                cc = ws.cell(row=row, column=3, value=c)
                cc.number_format = "+0.000;-0.000"
                cc.fill = BLUE
                row += 1

            if neg:
                ws.cell(row=row, column=1, value="    Negative:").font = BOLD
                ws.cell(row=row, column=2, value="Trend ID").font = BOLD
                ws.cell(row=row, column=3, value="Contribution").font = BOLD
                row += 1
                for tid, c in neg:
                    ws.cell(row=row, column=2, value=tid)
                    cc = ws.cell(row=row, column=3, value=c)
                    cc.number_format = "+0.000;-0.000"
                    cc.fill = BLUE
                    row += 1
            row += 1  # spacer between horizons
        row += 1  # spacer between archetypes

    set_column_widths(ws, [24, 45, 14])


# --- Main ---


def write_whatif_divergence(wb, trends, coverage, icp_fit):
    """What-if sheet: re-score under three settings of the operator/software divergence trend.

    Runs the scoring pass three times with probability of T-sw-operator-software-divergence
    forced to H, M, and L in turn, and emits a side-by-side comparison of archetype scores
    at the 3yr horizon (unconditioned) and the ICP winners.
    """
    ws = wb.create_sheet("What-if — Divergence")
    ws.cell(row=1, column=1, value="What-if analysis: operator/software divergence").font = Font(bold=True, size=14)
    ws.cell(row=2, column=1, value=(
        "Re-scores the framework three times with the probability of "
        "T-sw-operator-software-divergence set to H (divergence wins), M (contested "
        "baseline), and L (divergence fails). Shows how each archetype's 3yr score "
        "and each ICP's winning archetype move under the three settings. Use as a "
        "stress-test on the load-bearing software-axis assumption."
    ))
    ws.cell(row=2, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 60
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=6)

    divergence_id = "T-sw-operator-software-divergence"
    settings = [
        ("H", "Divergence wins"),
        ("M", "Baseline / Contested"),
        ("L", "Divergence fails"),
    ]

    # Precompute all three scoring runs
    runs = {}
    for prob, label in settings:
        overridden = apply_probability_overrides(trends, {divergence_id: prob})
        uncond = score_unconditioned(overridden, coverage)
        icp_mat = score_icp_conditioned(overridden, coverage, icp_fit)
        runs[prob] = (uncond, icp_mat)

    # --- Block 1: 3yr unconditioned scores side-by-side ---
    row = 4
    ws.cell(row=row, column=1, value="3-year horizon: unconditioned scores").font = BOLD
    row += 1
    header = ["Archetype"] + [f"{lbl}  (p={p})" for p, lbl in settings]
    for i, h in enumerate(header, start=1):
        ws.cell(row=row, column=i, value=h)
    apply_header_row(ws, row, len(header))
    row += 1
    archetypes = list(coverage.keys())
    for archetype in archetypes:
        ws.cell(row=row, column=1, value=archetype)
        for i, (prob, _) in enumerate(settings):
            uncond, _ = runs[prob]
            score = uncond[archetype]["scores"].get("3yr_norm", 0.0)
            c = ws.cell(row=row, column=2 + i, value=round(score, 3))
            c.alignment = CENTER
        row += 1

    # Conditional formatting on score columns
    from openpyxl.formatting.rule import ColorScaleRule
    for i in range(len(settings)):
        col = get_column_letter(2 + i)
        top = 6
        bot = 5 + len(archetypes)
        rng = f"{col}{top}:{col}{bot}"
        rule = ColorScaleRule(
            start_type="num", start_value=-1.0, start_color="F8696B",
            mid_type="num", mid_value=0.0, mid_color="FFEB84",
            end_type="num", end_value=1.0, end_color="63BE7B",
        )
        ws.conditional_formatting.add(rng, rule)

    row += 2

    # --- Block 2: ICP winner per setting ---
    ws.cell(row=row, column=1, value="3-year horizon: ICP winner").font = BOLD
    row += 1
    header = ["ICP"] + [f"{lbl}  (p={p})" for p, lbl in settings]
    for i, h in enumerate(header, start=1):
        ws.cell(row=row, column=i, value=h)
    apply_header_row(ws, row, len(header))
    row += 1
    for icp in ICPS:
        ws.cell(row=row, column=1, value=icp)
        for i, (prob, _) in enumerate(settings):
            _, icp_mat = runs[prob]
            winner = max(icp_mat, key=lambda a: icp_mat[a][icp]["3yr"])
            winner_score = icp_mat[winner][icp]["3yr_norm"]
            ws.cell(row=row, column=2 + i, value=f"{winner} ({winner_score:+.2f})").alignment = CENTER
        row += 1

    row += 2

    # --- Block 3: usage note ---
    ws.cell(row=row, column=1, value="How to interpret").font = BOLD
    row += 1
    note = (
        "The three columns show how the framework's ordering shifts as the "
        "operator/software divergence resolves. Sensitivity of a given archetype's "
        "score to this assumption is visible as the range across the three columns; "
        "an archetype whose scores barely move (near-zero range) is insensitive to "
        "the divergence question, while one with a wide range depends heavily on it. "
        "The ICP winner block flags which ICPs shift assignment under alternative "
        "divergence outcomes; ICPs whose winner is the same across all three columns "
        "are robust, and ICPs with different winners are contested."
    )
    ws.cell(row=row, column=1, value=note).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[row].height = 80
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=len(settings) + 1)

    set_column_widths(ws, [28, 22, 22, 22])


def write_whatif_parameters_note(wb):
    """Documents the user-facing parameters that alter framework outputs.

    Rendered as a stand-alone sheet so users know the levers exist. Only the
    divergence toggle is fully wired to a live re-scoring pass at this stage;
    the other two are informative for now.
    """
    ws = wb.create_sheet("What-if — Parameters")
    ws.cell(row=1, column=1, value="User-facing framework parameters").font = Font(bold=True, size=14)
    ws.cell(row=2, column=1, value=(
        "Three structural parameters materially change the framework's outputs. "
        "They are documented here so users know the levers exist. The divergence "
        "toggle is implemented via the 'What-if: Divergence' sheet in this workbook; "
        "the other two are informative for now and require the underlying scripts "
        "to be re-run under adjusted inputs (see the replication repository README)."
    ))
    ws.cell(row=2, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 60
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=4)

    row = 4
    header = ["Parameter", "Values", "Wired?", "How to apply"]
    for i, h in enumerate(header, start=1):
        ws.cell(row=row, column=i, value=h)
    apply_header_row(ws, row, len(header))
    row += 1
    rows = [
        (
            "Operator/software divergence",
            "H (wins) / M (baseline) / L (fails)",
            "Yes",
            "See 'What-if: Divergence' sheet for pre-computed comparison across all three settings.",
        ),
        (
            "Operating region",
            "US / EU / APAC / Sovereign-critical",
            "Documented, not yet parameterised",
            "Baseline reflects EU assumptions. To reweight for another region, adjust the probability on region-sensitive trends (T-xa-eu-sovereignty-demand, T-hw-energy-wall, T-hw-behind-the-meter-generation, T-hw-non-nvidia-frontier) in the 'Trends' sheet and re-run scoring.",
        ),
        (
            "Neocloud upstream-ownership",
            "colocated / partially-integrated / integrated",
            "Documented, not yet parameterised",
            "Baseline reflects partially-integrated. For a fully-integrated Neocloud (owns generation and grid interconnect), reweight the Neocloud row of the 'Archetypes' sheet: L-2 from '—' to 'P' and L1 from 'P' to 'P'. Colocated-only reduces L1 from 'P' to 'S'.",
        ),
    ]
    for r in rows:
        for i, val in enumerate(r):
            c = ws.cell(row=row, column=1 + i, value=val)
            c.alignment = WRAP
        ws.row_dimensions[row].height = 70
        row += 1

    set_column_widths(ws, [30, 30, 20, 60])


def main():
    fw = find_framework_root()
    trend_files = sorted(glob.glob(str(fw / "trends" / "*.md")))
    trends = [t for t in (parse_trend_file(p) for p in trend_files) if t]
    coverage = parse_coverage_matrix(fw / "A2_archetypes.md")
    icp_fit = parse_icp_fit_matrix(fw / "A3_icps.md")

    unconditioned = score_unconditioned(trends, coverage)
    icp_matrix = score_icp_conditioned(trends, coverage, icp_fit)

    wb = Workbook()
    wb.remove(wb.active)  # remove default sheet; we'll create README first

    write_readme(wb, len(trends))
    write_parameters(wb)
    write_trends(wb, trends)
    write_archetypes(wb, coverage)
    write_icps(wb, icp_fit)
    write_scores_unconditioned(wb, unconditioned)
    write_scores_icp_conditioned(wb, icp_matrix)
    write_whatif_parameters_note(wb)
    write_whatif_divergence(wb, trends, coverage, icp_fit)
    write_charts_sheet(wb)
    write_top_drivers(wb, unconditioned)

    out = fw / "_framework.xlsx"
    wb.save(out)
    print(f"Wrote: {out}")
    print(f"  Sheets: README, Parameters, Trends, Archetypes, ICPs,")
    print(f"          Scores Unconditioned, Scores ICP Conditioned,")
    print(f"          What-if: Parameters, What-if: Divergence, Charts, Top Drivers")
    print(f"  Trends: {len(trends)} - Archetypes: {len(coverage)} - ICPs: {len(ICPS)}")


if __name__ == "__main__":
    main()
