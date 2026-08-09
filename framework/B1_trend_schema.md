# B1 — Trend Entry Schema

**Status:** Locked 2026-07-03.

Every trend in `trends/` follows this schema. Machine-readable frontmatter + structured body. Designed so the update playbook (D1) can revise fields programmatically while preserving the reasoning chain.

---

## File naming

`trends/T-{axis}-{slug}.md`

- `axis`: `hw` (hardware) / `sw` (software / stack) / `am` (ai-models / workloads) / `xa` (cross-axis)
- `slug`: kebab-case, stable — do not rename after creation

Example: `T-hw-energy-wall.md`, `T-sw-operator-software-divergence.md`, `T-am-open-weight-frontier.md`, `T-xa-jevons-paradox.md`.

---

## Frontmatter

```yaml
---
id: T-hw-energy-wall
name: Datacenter power supersedes silicon as primary bottleneck
axis: hardware
timeline: <1yr            # <1yr | 1-3yr | 3-5yr | >5yr — when this trend materially affects business models (legacy 3-7yr / >7yr also accepted by scorer)
probability: H            # H (>70%) | M (40-70%) | L (<40%) — likelihood the trend as described plays out
confidence: H             # H (multiple independent primary sources) | M (limited or contested) | L (single source or speculative)
stack_effect:             # Δ defensibility per stack layer L-2 through L7 (10 layers); scale: ++ | + | 0 | - | --
  L-1: 0
  L1:  ++
  L2:  +
  L3:  +
  L4:  0
  L5:  0
  L6:  0
  L7:  0
archetype_effect:         # OPTIONAL: per-archetype override / additive signal.
  Hyperscaler: +          # Same scale as stack_effect. Applied AFTER layer-sum, before probability×confidence.
  Neocloud: +              # Use this when a trend's archetype-level effect diverges from what the pure
  Orchestrator: 0          # layer-coverage sum would produce — e.g., trends where specialisation wins.
  Aggregator: +
  Inference-first Specialist: 0
  Sovereign / Regulated Cloud: ++
                          # Omit archetype_effect entirely if the layer-sum captures the effect correctly.
icp_relevance:            # OPTIONAL: which ICPs care about this trend.
  Regulated Enterprise:   H    # H = trend directly shapes this ICP's procurement / vendor choice
  Frontier AI Lab:        M    # M = trend affects this ICP but not first-order
  AI-Native Startup:      L    # L = trend barely matters for this ICP
  Knowledge-Intensive Firm: H
  Consumer / Media:       L
  Agentic App Developer:  M
                          # Omit icp_relevance to default all ICPs to M (neutral).
primary_sources:
  - bibkey:  patel2026energywall              # from references.bib
  - internal: FIRM-INT-2026-06-02-financing-exec    # from 02_lit_review/internal_sources.md
contested_by: []          # bibkeys or internal IDs of opposing sources; empty if uncontested
last_updated: 2026-07-03
next_review: 2026-08-15
tags: [power, datacenter, sovereignty, capex]
---
```

### Field notes

- **`timeline`** is the *materialisation window* — when the trend meaningfully changes business-model viability. Not the same as "when the trend started."
- **`probability`** is qualitative ordinal with numeric proxies for aggregation. Do not push to false precision (0.72 is theatre; H/M/L is honest).
- **`confidence`** is a *methodological* rating — how well-sourced the trend is, independent of its probability. A high-probability low-confidence trend is a red flag needing more evidence.
- **`stack_effect`** uses ordinal Δ per layer (same scale as `archetype_effect`):
  - `++` = strongly strengthens defensibility at this layer
  - `+`  = strengthens
  - `0`  = neutral (no meaningful effect)
  - `-`  = weakens
  - `--` = strongly weakens
- **`archetype_effect`** (optional) — per-archetype signal used when the pure layer-sum under-captures reality. Common case: **specialisation-driven trends** where broad coverage is a *liability*, not an asset. Example: `T-sw-operator-software-divergence` should give Hyperscaler `--` (integration is punished when the stack disintegrates) even though the layer-sum would give Hyperscaler a positive from L3-L5 gains. The scorer applies `archetype_effect` as an *additive* override on top of the layer-sum (see `C3_scoring.md`). Omit the field if unnecessary.
- **`icp_relevance`** (optional) — per-ICP importance rating. Used to condition scores when the framework is evaluated for a specific target segment (see `A3_icps.md`). Values `H` / `M` / `L` map to numeric weights 1.0 / 0.6 / 0.2. Omit to default all ICPs to `M`.
- **`primary_sources`** must include at least one bibkey OR one internal source ID. Trends with zero primary sources cannot enter scoring.
- **`contested_by`** is not optional — if opposing sources exist, list them. Silent uncontested claims are suspect.
- **`next_review`** default cadence: 6 weeks for `<1yr` and `1-3yr` trends; 3 months for `3-5yr`; 6 months for `>5yr`.

### When to use `archetype_effect`

Use it (add the field) when at least one of the following is true:
- The trend's mechanism explicitly rewards *specialisation* or punishes *integration* (any of the divergence / disaggregation trends).
- The trend structurally attacks a specific archetype's moat regardless of which layer it hits (e.g., API-model-substitution attacks Inference-first Specialist).
- The archetype captures the layer shift through a mechanism the layer coverage doesn't represent (regulatory tailwind for Sovereign/Regulated that is disproportionate to their L1-L3 coverage).

Do **not** use it as a shortcut when stack_effect can already express the direction — the layer-first design is deliberate and keeps the framework auditable.

---

## Body sections

Every trend file has these sections in this order.

### 1. Summary
One paragraph, ~5 sentences. States the trend, what it changes, why it matters for GPU compute business models.

### 2. Timeline reasoning
Why the assigned timeline bucket. What signals would move it into an earlier or later bucket. If the trend is already partially materialised, explain which components are in progress and which are still forward-looking.

### 3. Probability reasoning
Why the assigned probability. What has to be true for the trend to play out as described. Counterfactual: what would falsify this trend?

### 4. Stack effect reasoning
Per non-zero layer: one sentence explaining why that layer's defensibility increases or decreases. Do not repeat obvious layers; explain the mechanism, not the direction.

### 5. Effect on archetypes
Bulleted list. For each of the six archetypes, note whether the trend strengthens (↑), weakens (↓), or is neutral (0). Include a phrase on the mechanism.

Example:
- Hyperscaler ↑ — power capex advantage compounds; PPAs already locked
- Neocloud ↓ — new capacity blocked by grid queues; cost of siting escalates
- Orchestrator 0 — layer above the physical constraint
- Aggregator ↑ — existing capacity becomes more valuable to route
- Inference-first ↓ — higher variable cost passes through
- Sovereign ↑ — locational advantage (Nordic, French) becomes primary differentiator

### 6. Evidence base
Bulleted. Each bullet: source label + one-sentence claim + specific page/section pointer where relevant. Cite bibkeys or internal source IDs — same as `primary_sources` but with claim-level detail.

### 7. Contested view (only if `contested_by` non-empty)
One paragraph articulating the opposing position. Do not straw-man. If the opposing view has partial merit, note the conditions under which it holds.

### 8. Update triggers
Bulleted. What specific news / data would prompt a review of this trend? Written as observable events, not vague ("if things change"). Examples:
- New NVIDIA generation announcement changes generational-obsolescence timing
- Grid connection queue policy change in EU
- ClusterMAX 3.0 report contradicts current tier rankings
- Major sovereign AI announcement (nation-state or EU)

---

## Example (short-form)

```markdown
---
id: T-hw-energy-wall
name: Datacenter power supersedes silicon as primary bottleneck
axis: hardware
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-1: 0, L1: ++, L2: +, L3: +, L4: 0, L5: 0, L6: 0, L7: 0}
primary_sources:
  - bibkey: patel2026energywall
  - internal: FIRM-INT-2026-06-02-financing-exec
contested_by: []
last_updated: 2026-07-03
next_review: 2026-08-15
tags: [power, datacenter, sovereignty]
---

## 1. Summary
Datacenter grid interconnect queues have replaced silicon procurement as the binding constraint on new GPU compute capacity...

## 2. Timeline reasoning
Already materialised in the US (Chang, June 2026: grid queues into 2030s; power prices 3x)...

[etc.]
```

---

## Validation checks (the update playbook enforces these)

Before a trend enters scoring, D1 verifies:

1. All required frontmatter fields are populated.
2. `stack_effect` values are within `{++, +, 0, -, --}`.
3. At least one `primary_sources` entry exists.
4. `timeline`, `probability`, `confidence` are one of the allowed values.
5. If `contested_by` is non-empty, section 7 exists.
6. `last_updated` ≤ today.
7. Body sections 1-6 and 8 are present (7 only if contested).

Trends failing validation are flagged in the D1 change log and excluded from the next scoring pass until repaired.

---

## References

- `sources/README.md` (parent frontmatter conventions — `axis` replaces `sphere`)
- `A1_stack.md` (layer definitions used in `stack_effect`)
- `A2_archetypes.md` (archetype names used in section 5)
- `D1_update_playbook.md` (how trends get created, updated, retired)
