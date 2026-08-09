# Living Positioning Framework — Replication Package

> **Version 2026-08-09.** This package was refreshed on 9 August 2026 to match the
> submitted thesis. The previous version (13 July) predated five corrections made
> after hand-in and reproduced **Sovereign / Regulated Cloud at 81.86** rather than
> the correct **75.35**. If you cloned before 9 August, re-pull. The corrections are
> listed under [Corrections](#corrections) below; none of them changed which
> archetype wins which customer segment.

Companion to the EPFL SMT master's thesis *A living positioning framework for GPU compute business models* (Skifter, 2026). This package makes the framework's artefacts and the code that operates on them available for external reproduction, extension, and re-scoring under alternative parameterisations.

## How it works (data flow)

```
   ┌──────────────────────────────────────────────┐
   │  SOURCE OF TRUTH — framework/                │
   │                                              │
   │  A1_stack.md       10 stack layers L-2..L7   │
   │  A2_archetypes.md  6 archetypes × coverage   │
   │  A3_icps.md        6 ICPs + fit matrix       │
   │  C3_scoring.md     scoring formula spec      │
   │  D1_update_playbook.md   LLM update protocol │
   │  trends/T-*.md     21 trend records          │
   │  (also mirrored as CSV in  data/)            │
   └───────────────────┬──────────────────────────┘
                       │
                       │  Python reads the markdown source
                       ▼
   ┌──────────────────────────────────────────────┐
   │  SCORING PASS — scripts/                     │
   │                                              │
   │  score.py         contribution(t, A, h)      │
   │                   per trend × archetype ×    │
   │                   horizon; sum & normalise;  │
   │                   ICP-conditioning           │
   │  sensitivity.py   ±1 ordinal-step flex bands │
   │  robustness.py    alternative proxies + α    │
   │  plot_results.py  matplotlib figures         │
   │  export_excel.py  analyst workbook           │
   └───────────────────┬──────────────────────────┘
                       │
                       │  writes back into  framework/  (regeneratable)
                       ▼
   ┌──────────────────────────────────────────────┐
   │  OUTPUTS — framework/                        │
   │                                              │
   │  _scored_results.md / .json                  │
   │  _sensitivity_results.md / .json             │
   │  _robustness_results.md / .json              │
   │  _framework.xlsx    (interactive workbook)   │
   │                                              │
   │  Figures land in  figures/  (PNG)            │
   └──────────────────────────────────────────────┘

   Update loop:
      new evidence  ──▶  edit the affected trend record in  framework/trends/
                    ──▶  log the change with source pointer
                    ──▶  re-run the scripts above  ──▶  refresh outputs

   Human review gate is mandatory. LLM-proposed edits (via the
   D1 update playbook) land as PROPOSALS; a human accepts, refines,
   or rejects each one before it enters the trend record.
```

**Design choice.** The scoring formula lives in Python, not in the workbook. The workbook is a downstream snapshot — an enriched output for analyst inspection, not a live model. Every edit to the framework goes through the markdown source in `framework/` (or the CSV mirrors in `data/`), then the Python scorer regenerates the outputs. This keeps a single source of truth and a diffable audit trail.

## Contents

```
replication_package/
├── README.md                         (you are here)
├── framework/                        source-of-truth markdown
│   ├── A1_stack.md                   10-layer stack: L-2 through L7
│   ├── A2_archetypes.md              6 archetypes × stack-coverage matrix
│   ├── A3_icps.md                    6 Ideal Customer Profiles + fit matrix
│   ├── B1_trend_schema.md            YAML frontmatter schema for trend records
│   ├── C3_scoring.md                 scoring formula and proxy tables
│   ├── D1_update_playbook.md         LLM-in-the-loop update protocol
│   └── trends/T-*.md                 21 trend records
├── data/                             machine-readable CSV mirrors
│   ├── stack_layers.csv
│   ├── archetypes.csv
│   ├── icps.csv
│   ├── archetype_icp_fit.csv
│   ├── trends.csv
│   └── S1_source_registry.csv        citation-key registry per trend
├── scripts/                          Python 3.11+
│   ├── score.py                      scoring aggregation (thesis equation 1)
│   ├── sensitivity.py                ±1 ordinal-step flex → min–max bands
│   ├── robustness.py                 alternative proxies and α weight
│   ├── case_verda.py                 the worked case from thesis §6
│   ├── layer_priority.py             marginal value of acquiring each layer
│   ├── plot_results.py               matplotlib figures
│   └── export_excel.py               produces the interactive Excel workbook
├── outputs/                          runtime scratch (gitignored)
├── requirements.txt                  Python dependencies
└── .gitignore
```

## Running the framework

**Prereqs.** Python 3.11+ and one-time `pip install -r requirements.txt`.

**Reproduce the thesis baseline.**
```bash
python scripts/score.py           # scoring pass
python scripts/sensitivity.py     # per-archetype flex-bands
python scripts/robustness.py      # ordinal-proxy and α-weight robustness
python scripts/case_verda.py      # the worked case from thesis §6
python scripts/layer_priority.py  # which layer is worth acquiring next
python scripts/plot_results.py    # regenerate the figures under figures/
python scripts/export_excel.py    # regenerate _framework.xlsx
```

The first five are pure-Python and need no dependencies beyond the standard
library; `plot_results.py` and `export_excel.py` need the packages in
`requirements.txt`.

**What you should get.** `framework/_scored_results.md` must show Sovereign /
Regulated Cloud at `+58.85 / +68.05 / +75.35 / +75.84` across the four horizons,
and Hyperscaler at `+53.50 / +65.39 / +74.98 / +75.79`. Anything else means you
are running a stale clone.

Outputs land alongside the source markdown under `framework/`:
- `_scored_results.md` and `_scored_results.json` — headline scores and per-archetype top-driver breakdown.
- `_sensitivity_results.md` and `_sensitivity_results.json` — the flex-band per archetype × horizon.
- `_robustness_results.md` and `_robustness_results.json` — how the ordering shifts under alternative proxy tables and α values.
- `_case_verda_results.md` / `.json` — the worked case: coverage vector, scores, migration deltas.
- `_layer_priority.md` / `.json` — marginal score gain from acquiring each stack layer.
- `_framework.xlsx` — an analyst-facing workbook with README, Parameters, Trends, Archetypes, ICPs, Scores Unconditioned, Scores ICP Conditioned, What-if — Divergence, What-if — Parameters, Charts, and Top Drivers sheets.

## Re-scoring under alternative parameterisations

Three structural characteristics can be tuned:

- **Trend field values.** Edit `framework/trends/T-*.md` frontmatter (timeline, probability, confidence, stack effect, archetype-effect override, ICP relevance). Re-run `python scripts/score.py`.
- **Operating region.** The baseline reflects a European operating-region assumption in its primary evidence and interview base. Users targeting a different region should reweight the region-sensitive trends (`T-xa-eu-sovereignty-demand`, `T-hw-energy-wall`, `T-hw-behind-the-meter-generation`, `T-hw-non-nvidia-frontier`) before re-scoring. See the workbook's "What-if — Parameters" sheet for the how-to.
- **Neocloud upstream-ownership.** The Neocloud archetype covers both colocation-only operators (no upstream moat) and vertically-integrated operators (own transformers, grid interconnect, and generation). Baseline reflects the partially-integrated case; edit the Neocloud row of `framework/A2_archetypes.md` to reflect an alternative (colocated: L1 P→S; fully integrated: L-2 —→P).

The divergence-resolution parameter is already exposed pre-computed in the workbook's "What-if — Divergence" sheet across H / M / L settings.

## Scoring formula (from thesis §5.3)

```
c(t, A, h) = p(t) · γ(t) · τ(t, h) · π(t) · [ Σ_L  s_t(L)·w_A(L)  +  α · a_t(A) ]
S(A, h)   = Σ_t c(t, A, h)
S^ICP(A, I, h) = f(A, I) · Σ_t c(t, A, h) · r(t, I)
```

- `p(t)`, `γ(t)`, `τ(t, h)`, `π(t)`: probability, confidence, timeline-decay, and contested-view penalty proxies (defined in `framework/C3_scoring.md` and `scripts/score.py`).
- `s_t(L)`: trend `t`'s stack-effect ordinal at layer `L` in {++, +, 0, -, --}.
- `w_A(L)`: archetype `A`'s coverage at layer `L` (1.00 primary, 0.50 secondary, 0.15 residual exposure).
- `a_t(A)`: optional per-archetype override (used sparingly; each carries a written justification in the trend record).
- `α = 3.0`: weight applied to the override so it can materially move scores.
- `f(A, I)`: base-rate archetype-to-ICP fit from `A3_icps.md`.
- `r(t, I)`: trend's ICP-relevance weight from the trend record.

## Update protocol

The thesis specifies an LLM-in-the-loop update protocol (`framework/D1_update_playbook.md`) for keeping the trend records current as new industry evidence arrives:

1. Extract claims relevant to any listed trend from a new source.
2. Classify each as confirming, conflicting, refining, novel, or retiring.
3. Propose specific field-level revisions to the affected trend records.
4. Emit a change-log entry with source pointers.
5. Land proposals in a pending-updates file.
6. **Human review gate (mandatory).** The author reviews, accepts, refines, or rejects each proposal before any change is applied to the trend records.

Step 6 is non-negotiable. The LLM's output is a structured proposal, not a decision.

## Corrections

Five defects were found and fixed after the thesis was submitted on 1 August 2026.
**None changed which archetype wins which customer segment.** They are recorded here
because this package is the artefact a reader would use to check the thesis.

| Found | Fault | Effect |
|---|---|---|
| 6 Aug | ICP fit-matrix keys did not match the archetype names, so three of six columns silently fell back to a 0.6 default | Segment tally corrected to Inference-first 3, Sovereign 2, Hyperscaler 1 |
| 7 Aug | Layers an archetype *buys from* were scored as faint holdings rather than sign-inverted | Ordering unchanged; narrow-coverage archetypes fall slightly |
| 8 Aug | Sovereign / Regulated Cloud was credited with silicon design (`L-1a`) and full aggregation (`L4`) | Sovereign 81.86 → **75.35**, level with Hyperscaler |
| 8 Aug | Two of the four scenarios restated probabilities trends already held, so they reproduced the baseline | All four now perturb the inventory |
| 9 Aug | `sensitivity.py`, `robustness.py` and `layer_priority.py` resolved paths against the thesis repo layout only | They now run in this package; previously they could not |


## Citation

If you use or extend this package, please cite the thesis:

```
Skifter, J. (2026). A living positioning framework for GPU compute business models:
stack-parameterised archetypes, trend-conditioned scoring, and an LLM-in-the-loop
update protocol. Master's thesis, EPFL SMT programme.
```

## Licence

TBD. A permissive licence (MIT for code, CC BY 4.0 for data) will be applied at repository split-out. Until then, treat as academic reference material.
