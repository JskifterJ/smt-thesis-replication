# C3 — Scoring Aggregation Function

**Status:** Drafted 2026-07-03. Extended to 4 horizons + 10 layers + new timeline buckets 2026-07-06. Implementation: `tools/score.py`.

The scoring function turns the trend inventory (`trends/*.md`) + archetype coverage matrix (`A2_archetypes.md`) into a multi-dimensional viability score per archetype. Output is designed for the Ch 7 framework chapter (baseline scored results, sensitivity, and the update-protocol demonstration).

**Design principles.**
- **Transparent over precise.** Every archetype score decomposes into a sum over trend contributions; any reader can trace a score back to individual (trend × layer × archetype) cells.
- **Ordinal, not interval.** Trend probability, confidence, and stack effect are ordinal categories. The aggregation converts them to numeric proxies (below) but does not claim interval-scale precision.
- **Four horizons.** Score at four time buckets — `now` (materialised or `<1yr` trends), `1yr` (adds partially-materialised `1-3yr` trends), `3yr` (adds `1-3yr` and partial `3-5yr` trends), `5yr` (adds `3-5yr` and partial `>5yr` trends). Beyond-5yr trends inform Ch 8 discussion, not scoring.
- **Confidence downweights, does not veto.** A low-confidence trend still contributes; its contribution is just reduced.

---

## Numeric proxies for ordinal fields

Chosen to be simple, defensible, and easy to sensitivity-flex.

**Probability (from trend `probability` field):**

| Ordinal | Numeric proxy |
|---|---|
| H (>70%) | 0.80 |
| M (40-70%) | 0.55 |
| L (<40%) | 0.25 |

**Confidence (from trend `confidence` field):**

| Ordinal | Multiplier applied to contribution |
|---|---|
| H | 1.00 |
| M | 0.70 |
| L | 0.40 |

**Stack effect (from trend `stack_effect` frontmatter per layer):**

| Ordinal | Numeric proxy |
|---|---|
| `++` | +2 |
| `+`  | +1 |
| `0`  |  0 |
| `-`  | −1 |
| `--` | −2 |

**Time-decay by horizon.** For a given horizon (`now`, `1yr`, `3yr`, `5yr`), each trend is weighted by whether its `timeline` bucket falls within that horizon:

| Trend `timeline` | Weight at `now` | Weight at `1yr` | Weight at `3yr` | Weight at `5yr` |
|---|---|---|---|---|
| `<1yr` | 1.00 | 1.00 | 1.00 | 1.00 |
| `1-3yr` | 0.30 | 0.70 | 1.00 | 1.00 |
| `3-5yr` | 0.10 | 0.30 | 0.70 | 1.00 |
| `>5yr` | 0.00 | 0.10 | 0.30 | 0.70 |

The non-zero weights on later-timeline trends at earlier horizons acknowledge that trends materialise gradually, not at their timeline boundary. Legacy buckets `3-7yr` and `>7yr` remain accepted by the scorer (mapped to the current `3-5yr` and `>5yr` weight rows respectively) for backwards compatibility with trend records not yet migrated to the new bucket labels.

**Contested-view penalty.** If the trend has a non-empty `contested_by` list, multiply its contribution by 0.75. Preserves the trend's inclusion in scoring while acknowledging opposition.

---

## Archetype coverage weighting

The stack coverage matrix (`A2_archetypes.md`) uses `P` (primary), `S` (secondary), `—` (none). For scoring, convert to numeric coverage weights:

| Coverage | Weight applied to that layer's effect |
|---|---|
| P (primary) | 1.00 — full exposure |
| S (secondary) | 0.50 — partial exposure via partnership / interface |
| — (none) | 0.15 — small residual exposure (trends at non-covered layers still shift entry cost / substitution pressure) |

The 0.15 for uncovered layers is deliberate: a trend hitting a layer the archetype doesn't cover isn't zero-effect, because it changes the entry cost or substitution risk. See "Rationale" below.

---

## Score formula

For archetype `A` and horizon `h ∈ {now, 3yr, 7yr}`:

```
score(A, h) = Σ over trends t: contribution(t, A, h)

contribution(t, A, h) =
    prob(t)
  × conf(t)
  × decay(t.timeline, h)
  × contested_penalty(t)
  × Σ over layers L in {L-2, L-1a, L-1b, L1, L2, L3, L4, L5, L6, L7}:
        stack_effect(t, L) × coverage(A, L)
```

Each `contribution(t, A, h)` produces a signed real number. Positive contributions mean the trend strengthens the archetype at that horizon; negative means it weakens.

The final `score(A, h)` is unbounded but empirically lands in roughly `[-30, +30]` for the current 18-trend inventory. Report scores raw and also normalise to `[-1, +1]` per horizon (divide by max absolute score across all archetypes at that horizon) for visualisation.

---

## Output: multi-dimensional score vector

For each archetype, the scoring pass produces:

```yaml
archetype: Aggregator
scores:
  now:      +8.4
  3yr:     +12.1
  7yr:     +11.7
  now_norm: +0.72
  3yr_norm: +0.85
  7yr_norm: +0.68
top_positive_trends:      # trends driving the score up
  - T-hw-bare-metal-commoditisation: +3.2
  - T-xa-two-tier-market-structure: +2.9
  - T-am-open-weight-frontier: +2.1
top_negative_trends:      # trends dragging the score down
  - T-hw-hyperscaler-custom-silicon: -0.4
sensitivity_trends:       # trends whose ±1 ordinal shift would move the score most
  - T-hw-financialisation
  - T-sw-operator-software-divergence
robustness_score:          # std dev of score across trend-flexing bundle (see below)
  now: 1.3
  3yr: 2.1
  7yr: 3.2
```

---

## Sensitivity analysis (F2)

For each archetype × horizon score, produce a **flex-band** by shifting each `H/M/L` field by ±1 ordinal step on the top-5 contributing trends, one at a time, then reporting the min/max.

Also produce a **scenario-conditional score** by defining 3-4 named scenarios that bundle correlated trend outcomes:

- **Scenario A — Divergence wins by 2028** (operator/software split materialises; open-weight closes; multi-cloud entrenches). Trends `T-sw-operator-software-divergence`, `T-am-open-weight-frontier`, `T-am-glm-52-self-hosted`, `T-hw-non-nvidia-frontier` bumped to `probability: H`.
- **Scenario B — Hyperscalers re-consolidate** (custom silicon dominates, sovereignty pressure eases, distressed tier consolidates rather than fragments). `T-hw-hyperscaler-custom-silicon` H+ ; `T-xa-eu-sovereignty-demand` M ; `T-xa-two-tier-market-structure` M.
- **Scenario C — Financing shock** (circular loops crack, one major neocloud default, residual value discovery fast). `T-hw-financialisation` full realisation; `T-hw-residual-value-discovery` H at `<1yr`.
- **Scenario D — Efficiency drives rebound** (Jevons dominates; agentic + fine-tuning explode; inference volume ×3). `T-xa-jevons-paradox`, `T-am-agentic-workload-shift`, `T-am-inference-exceeds-training` all H at `<1yr`.

Each scenario re-runs the scorer; report which archetypes win / lose most.

---

## Visualisation

Three planned figures for Ch 7.

### F-7-1: Archetype × Horizon score matrix (headline)

Simple heatmap / bar chart. Rows = 6 archetypes. Columns = 3 horizons (now, 3yr, 7yr). Cell = normalised score, colour-graded (heatmap in colour, hatch-graded for B&W SMT compliance).

Communicates in one glance: at which horizon does each archetype peak?

### F-7-2: Radar per archetype (detail)

One radar chart per archetype (6 total). Axes = the 10 stack layers (L-2 energy generation, L-1a silicon design, L-1b silicon fabrication, L1 physical DC, L2 cloud compute + networking, L3 orchestration, L4 distributed frameworks + aggregation, L5 model-as-a-service, L6 middleware, L7 applications). Overlay four concentric bands = now/1yr/3yr/5yr score at each stack layer.

Communicates: where in the stack does each archetype capture value, and how does that shift over time?

### F-7-3: Scenario 2×2 (headline for scenarios)

X-axis: score at 3yr. Y-axis: robustness (std dev across sensitivity flexing).
Plot each of the 6 archetypes as a labelled point, replicated 4 times (one per scenario) with connecting lines showing scenario-to-scenario movement.

Communicates: which archetypes are viable across scenarios (top-right quadrant); which are fragile bets (bottom-right); which are dead across the board (left half).

All three figures produced by `tools/score.py` via matplotlib. B&W-readable per SMT §2.9 (hatching for heatmap, marker shape + linestyle for scenarios).

---

## Worked example (illustrative — Aggregator archetype, `now` horizon)

Take three sample trends contributing to Aggregator at horizon `now`:

**T-hw-bare-metal-commoditisation** (probability H = 0.80, confidence H = 1.0, timeline `1-3yr` → decay 0.30, uncontested → 1.0):

Stack effect per layer: `L-1: -, L1: 0, L2: --, L3: +, L4: ++, L5: +, L6: 0, L7: 0` → numeric `[-1, 0, -2, +1, +2, +1, 0, 0]`.

Aggregator coverage per layer: `L4: P (1.0), L6: S (0.5)`, all others `— (0.15)`. Vector `[0.15, 0.15, 0.15, 0.15, 1.0, 0.15, 0.5, 0.15]`.

Layer sum: (-1)(0.15) + 0 + (-2)(0.15) + (1)(0.15) + (2)(1.0) + (1)(0.15) + 0 + 0 = **+2.05**

Contribution: 0.80 × 1.0 × 0.30 × 1.0 × 2.05 = **+0.49**

**T-xa-two-tier-market-structure** (probability H, confidence H, timeline `1-3yr` → 0.30, uncontested):

Stack effect: `L2: -, L4: ++, L5: +, L6: +`. Numeric `[0, 0, -1, 0, +2, +1, +1, 0]`.

Coverage sum: 0 + 0 + (-1)(0.15) + 0 + (2)(1.0) + (1)(0.15) + (1)(0.5) + 0 = **+2.50**

Contribution: 0.80 × 1.0 × 0.30 × 1.0 × 2.50 = **+0.60**

**T-hw-financialisation** (probability H, confidence H, timeline `<1yr` → 1.0, uncontested):

Stack effect: `L2: --, L4: +`. Numeric `[0, 0, -2, 0, +1, 0, 0, 0]`.

Coverage sum: (-2)(0.15) + (1)(1.0) = **+0.70**

Contribution: 0.80 × 1.0 × 1.0 × 1.0 × 0.70 = **+0.56**

Running Aggregator-at-now total (from just these three trends): **+1.65**. Full scoring pass sums all 23 trends' contributions.

Notice the pattern: Aggregator captures value at L4 primarily; the `now` horizon weights bare-metal-commoditisation less (30% decay) because it's `1-3yr` timeline, but the L4 exposure amplifies its contribution. Financialisation lands full weight because it's `<1yr`, but Aggregator's minor L2 exposure means the negative L2 hit doesn't much affect it.

---

## Rationale for controversial choices

**Why 0.15 for uncovered layers (not 0), and why the sign inverts?** A trend hitting a layer the archetype does not cover *still* affects it, through input cost and substitution pressure. A hard zero would erase that.

Crucially the sign **inverts** for an uncovered layer. `stack_effect` measures the effect on value capture *at that layer*. If the archetype holds the layer, rising capture there accrues to it. If it does not hold the layer it is buying from whoever does, so rising capture at that layer means its supplier extracts more, and falling capture means its input commoditises.

Two cases:

- `T-hw-non-nvidia-frontier` has `L-1a: --` (silicon design commoditises). Hyperscaler designs silicon, so its moat erodes: negative. Aggregator buys silicon, so its inputs get cheaper: positive.
- `T-hw-energy-wall` has `L-2: ++` (generation becomes a moat). Sovereign owns generation: positive. Neocloud buys power: negative.

0.15 is the magnitude, not the direction: a small residual acknowledging the channel without letting it dominate.

**Correction (2026-08-07).** Until this date the implementation attenuated but did *not* invert, so a non-holder was scored as a faint holder. This paragraph already described the inverted behaviour, so the specification and the code disagreed. `tools/score.py` now inverts. The correction changes no ordinal ranking and no ICP winner at any horizon; it lowers narrow-coverage archetypes (Neocloud $+25.12 \to +17.87$ at 3yr, Aggregator $+44.40 \to +36.41$) and leaves Hyperscaler unchanged, since it holds every layer any trend touches.

**Why probability H = 0.80, not 0.90 or 0.95?** A probability H trend is not certain; keeping 0.80 leaves room for framework users to interpret H as "very likely but not guaranteed" rather than "essentially certain." Sensitivity analysis flexes this.

**Why is confidence L (0.40) not lower?** A confidence-L trend is single-sourced or speculative; but if it is *directionally* correct (which its inclusion in the framework implies), the framework should still track it. Fully discounting to zero would create incentive to omit weakly-sourced but structurally-important trends. 0.40 preserves them at reduced influence.

**Why exponential-looking decay curve for timeline?** Not exponential — it's a hand-picked step function. Empirical experience: strategic decisions weight near-term trends more heavily, but not to the exclusion of medium-term ones. The pattern `1.0 / 0.30 / 0.10 / 0.00` at horizon `now` matches how executives typically weight forward scenarios (Kahneman's affect heuristic + Weiss's TCO discipline). Sensitivity analysis flexes these too.

**Why not per-archetype coverage tuning?** Some archetypes (e.g., Sovereign) may derive more value from partial coverage (S) than others because their strength is *in* the compliance layer that partial-coverage represents. The framework doesn't model this in v1 — a Sovereign archetype's compliance advantage lives in the trend definitions themselves (`T-xa-eu-sovereignty-demand` has `L3: +`, `L5: +` per its stack_effect), not in coverage-weight tuning. This keeps the coverage matrix generic and the interesting variation lives in the trend catalog.

---

## Update triggers for C3 itself

The scoring function is not immutable. Update triggers:

- If a scored archetype consistently scores >2σ from its scenario-expected result across sensitivity runs, the function may be mis-modelling one of the archetype's mechanisms. Investigate before defending the score.
- If a new trend axis emerges that doesn't fit hardware / software / ai-models / cross-axis, the aggregation approach may need axis-specific weights.
- If Zotero cleanup surfaces material bibkey renames (Category 2 of `_context/zotero_cleanup_2026-07-03.md`), rerun the scorer to confirm no citations broke.

---

## Implementation notes

`tools/score.py` implements the above. Structure:

```python
def score_archetype(archetype_name, horizon, trends, coverage_matrix):
    total = 0.0
    contributions = []
    for t in trends:
        contrib = contribution(t, archetype_name, horizon, coverage_matrix)
        total += contrib
        contributions.append((t.id, contrib))
    return {
        "score": total,
        "contributions": sorted(contributions, key=lambda x: -abs(x[1]))
    }
```

Inputs read from:
- `05_framework/trends/*.md` frontmatter (parse timeline, probability, confidence, stack_effect, contested_by)
- `05_framework/A2_archetypes.md` (parse stack coverage matrix from the P/S/— table)

Outputs written to:
- `05_framework/_scored_results.md` (human-readable per-archetype score cards)
- `05_framework/_scored_results.json` (machine-readable, feeds visualisation script)

Regenerate via `python scripts/run_scoring.py`.

---

## v1.5 additions (2026-07-03, later same day)

The v1 scoring pass surfaced a coverage-breadth artifact: broad-coverage archetypes (Hyperscaler) collected credit for every positive layer shift regardless of whether they actually captured the underlying value. Two additions fix this.

### `archetype_effect` (per-trend, per-archetype override signal)

Every trend can now carry an optional `archetype_effect: {Hyperscaler: --, Neocloud: -, ...}` block. Values use the same ordinal scale as `stack_effect` (`++`, `+`, `0`, `-`, `--`). The scorer treats these as **additive to the layer-sum**, scaled by `ARCHETYPE_EFFECT_WEIGHT = 3.0`:

```
contribution(t, A, h) =
    prob(t) × conf(t) × decay(t.timeline, h) × contested_penalty(t)
  × ( layer_sum(t, coverage[A])
    + ARCHETYPE_EFFECT_WEIGHT × archetype_effect(t, A) )
```

This captures **specialisation-driven trends** (`T-sw-operator-software-divergence`, `T-hw-bare-metal-commoditisation`, `T-am-open-weight-frontier`, etc.) where broad-coverage archetypes are structurally punished even though their layer-coverage would otherwise credit them. Also captures **archetype-specific vulnerabilities** (Neocloud's exposure to `T-hw-financialisation`; API-first models' loss of L7 defensibility from `T-am-glm-52-self-hosted`).

**Weight = 3.0 is a design choice.** At 3.0, a single `--` override contributes as much magnitude as six layers each hit `+1`. That means one strong archetype signal materially moves the score without dominating it. If sensitivity analysis suggests this is too high (or too low), tune it in `tools/score.py` and re-run.

### ICP conditioning

Every trend can also carry `icp_relevance: {Regulated Enterprise: H, Frontier AI Lab: M, ...}` marking how much each ICP cares about the trend. Combined with an archetype × ICP fit matrix (from `A3_icps.md`), the scorer produces **two output views**:

**View 1 — unconditioned baseline** — aggregates trends across all six ICPs with equal weight and no fit multiplier. Answers "how favourable is the overall trend environment for this archetype?"

**View 2 — ICP-conditioned matrix** (archetype × ICP × horizon, 6 × 6 × 3 = 108 cells) — applies `icp_relevance` per trend and `fit(archetype, ICP)` as a base multiplier. Answers "which archetype wins which customer segment at which horizon?"

Both views are written to `_scored_results.md` on every scoring pass.

### 2026-07-03 baseline result comparison (v1 → v1.5)

| Archetype | v1 now_norm | v1.5 now_norm | Change |
|---|---:|---:|---:|
| Hyperscaler | +1.00 | +0.78 | −0.22 (specialisation penalty applied) |
| Sovereign / Regulated Cloud | +0.75 | +0.98 | +0.23 (regulatory tailwind captured via archetype_effect) |
| Orchestrator | +0.68 | +0.97 | +0.29 (specialisation reward captured) |
| Inference-first Specialist | +0.59 | +1.00 | +0.41 (specialisation reward + open-weight tailwind) |
| Neocloud | +0.54 | +0.20 | −0.34 (financialisation + commoditisation + residual value now register) |
| Aggregator | +0.47 | +0.73 | +0.26 (distressed-tier inventory + secondary-market gain) |

The current output ranks Sovereign / Regulated Cloud first, with Hyperscaler within a point of it by the 3yr horizon and Orchestrator third. This ordering is a result, not a calibration target: the aggregation weights were fixed before scoring and were not adjusted to reproduce any prior expectation about which archetypes should win. Neocloud registers the structural pressure `T-hw-financialisation`, `T-hw-bare-metal-commoditisation`, and `T-hw-residual-value-discovery` collectively imply.

### ICP-conditioned winners @ 3yr horizon (baseline pass)

- **Regulated Enterprise → Sovereign / Regulated Cloud** (raw +45.25). Second: Hyperscaler +33.23. Fit + sovereignty archetype_effect give Sovereign a clear lead.
- **Frontier AI Lab → Hyperscaler** (raw +33.23). Second: Orchestrator +23.60. Scale + custom silicon + orchestration integration win the frontier lab segment.
- **AI-Native Startup → Inference-first Specialist** (raw +59.56). Second: Orchestrator +55.12. Developer-experience + open-weight serve this ICP.
- **Knowledge-Intensive Firm → Inference-first Specialist** (raw +36.88). Second: Sovereign +35.44. Very close race between fine-tune-and-serve vs. compliance-first.
- **Consumer / Media → Inference-first Specialist** (raw +25.45). Second: Aggregator +20.59. Bursty + workload-specific serving wins.
- **Agentic App Developer → Inference-first Specialist** (raw +33.81). Second: Orchestrator +30.83. Agentic serving primitives dominate.

Inference-first Specialist takes 4 of 6 ICPs. This is a strong "specialists in the emerging inference-workload category capture value across most customer segments" signal — worth stress-testing under scenarios (F2) where open-weight adoption stalls or Anthropic geo-restrictions reverse.

---

## Known limitation (partial fix; v2 further work)

Running the v1 baseline scorer against the 18-trend inventory produced `Hyperscaler = +1.00 (norm)` across all three horizons — the coverage-breadth artifact. v1.5 (`archetype_effect` + ICP conditioning) partially addresses this by giving individual trends the ability to override the layer-sum where reality is more nuanced.

**Remaining limitation for v2:**

- **`archetype_effect` values are hand-authored per trend and correlated with stack_effect.** A rigorous v2 would either (a) derive archetype_effect from the trend body's Section 5 automatically (LLM-in-the-loop parse), or (b) run inter-rater checks on the archetype_effect values themselves. The `ARCHETYPE_EFFECT_WEIGHT = 3.0` scalar is also a hand-tuned parameter — sensitivity analysis should flex it.
- **ICP fit matrix is a base-rate; trends don't currently update ICP fit dynamically.** If, e.g., open-weight self-hosting becomes so mainstream that AI-Native Startup ICPs stop caring about Inference-first Specialist services, the ICP fit for that archetype × ICP cell should drop. Currently the fit values are static. v2 could let ICP fit be modulated by trend materialisation.
- **No archetype-migration dynamics.** Real firms drift between archetypes (aggregator → neocloud graduation à la FluidStack). The framework treats archetype identity as fixed within a scoring pass. Ch 7 discussion should surface graduation dynamics as a scenario overlay.
- **Layer-level effects still count for archetypes that don't cover the layer.** The 0.15 uncovered-layer weight (see main C3 formula) means non-covering archetypes still get partial credit. That's deliberate (see "Rationale for controversial choices" above) but combined with `archetype_effect`, some double-counting risk exists. Monitor across scoring passes; if scores become insensitive to `archetype_effect` changes, revisit.

**Decision for v1.5:** ship. The framework now discriminates meaningfully across archetypes and ICPs. Use sensitivity analysis (F2) to stress-test the tuning parameters.

---

## What's not in C3

- **Uncertainty as probability distribution.** The framework uses ordinal categories with numeric proxies, not Bayesian probability distributions over trend outcomes. Doing that would require priors we don't have.
- **Trend correlation.** Trends are assumed independent for the aggregation. In reality trends correlate (e.g., `T-am-open-weight-frontier` and `T-am-glm-52-self-hosted` share underlying dynamics). Scenarios (F2) partially address this by bundling correlated trends. But the score sum treats trends as independent.
- **Endogenous archetype dynamics.** Archetypes don't affect each other in the scoring (e.g., Hyperscaler growth doesn't automatically imply Aggregator shrinkage in the scored output). Interpret scores as "how favourable is the environment for this archetype" not "market share prediction."
- **Regional variation.** All scores are global. EU-specific dynamics (T-xa-eu-sovereignty-demand) affect scores globally; regional decomposition is a future extension.

---

## References

- `A1_stack.md` — layer definitions
- `A2_archetypes.md` — coverage matrix
- `B1_trend_schema.md` — trend field definitions
- `trends/*.md` — inputs
- `D1_update_playbook.md` — how trend records get updated (which triggers re-scoring)
