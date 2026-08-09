# D1 — Update Playbook

**Status:** Drafted 2026-07-03. Demo script location: `tools/update_demo.py` (pending).

The update playbook is the mechanism that keeps the framework's trend inventory current as new industry signals arrive. Designed to be executable by an LLM (Claude, GPT, GLM) reading fresh sources and revising the trend records in `trends/*.md` with full audit trail.

The playbook is the thesis's methodological novelty: the framework is not a snapshot, it is a designed instrument for continuous market interpretation.

---

## When to run

**Regular cadence.**
- Weekly light pass — scan the source pipeline (`B3_source_pipeline.md`) for new inputs; flag which trend records they touch.
- Monthly deep pass — review each trend whose `next_review` date has passed; run the full update procedure on flagged trends.
- Quarterly framework re-score — after trend updates, re-run C3 aggregation to produce refreshed archetype scores.

**Event triggers** (run immediately, not on cadence).
- Major NVIDIA / hyperscaler / neocloud announcement (product, financial, acquisition)
- New ClusterMAX or equivalent authoritative analyst report
- Public disclosure of neocloud financial distress
- New frontier open-weight release
- Regulatory change (EU AI Act enforcement, US export controls)
- Any single-source claim that could shift a trend's `probability` by one ordinal step

---

## Procedure (LLM playbook)

The LLM is given: (i) a new source (transcript, article, post, filing), (ii) the current `trends/*.md` directory, (iii) `A1_stack.md`, `A2_archetypes.md`, `B1_trend_schema.md`. It follows these steps.

### Step 1 — Extract claims

From the new source, extract:

- All **factual claims** relevant to any listed trend (fact-level, not opinion)
- All **forward-looking claims** — timeline predictions, probability signals
- All **novel claims** that do not map to any existing trend

Format extraction as a structured list. Each claim carries a source pointer (paragraph or timestamp).

### Step 2 — Classify each claim

For each extracted claim, classify:

| Class | Meaning | Action |
|---|---|---|
| **Confirming** | Aligns with an existing trend's current fields | Add source to that trend's evidence base; increment `last_updated`; possibly raise `confidence` |
| **Conflicting** | Contradicts an existing trend's fields | Add to `contested_by`; write section 7 (contested view) if not already present; consider `probability` or `timeline` revision |
| **Refining** | Adds nuance without contradicting | Update the affected section (usually 2, 3, or 4); increment `last_updated` |
| **Novel** | Not covered by any existing trend | Draft a new trend entry using B1 schema; assign a stable `T-{axis}-{slug}` ID |
| **Retiring** | Existing trend is no longer valid | Move the trend file to `trends/_retired/` with a final entry explaining why |

### Step 3 — Propose trend record changes

For each affected trend, propose specific field-level changes:

- Frontmatter changes (timeline, probability, confidence, stack_effect, primary_sources, contested_by, last_updated, next_review, tags)
- Body section changes (which sections need edits, what the edit is)
- Rationale for each change referencing the extracted claim

Do **not** apply changes yet. Emit them as a **diff proposal**.

### Step 4 — Propagate to stack effects

If a `stack_effect` field changed, verify:

- The Δ signs are consistent with the trend's mechanism (rerun step 4 of the trend body)
- Any downstream archetype-score change would be non-trivial (flag for the C3 aggregation pass)

If a `probability`, `timeline`, or `confidence` field changed, verify:

- The trend's evidence base (section 6) actually supports the new value
- The contested view (section 7) is re-evaluated

### Step 5 — Emit change log

Write a change-log entry (see format below). Every change carries: (i) source pointer, (ii) affected trend ID, (iii) fields changed, (iv) rationale, (v) versioned pre/post values.

### Step 6 — Human review gate

The LLM does **not** commit changes to `trends/*.md` autonomously. It emits the change proposal + log to a review file (`_pending_updates.md`) for J. to review. J. either accepts, rejects, or refines the proposal before it lands in the repo.

Rationale: the update playbook augments judgment, does not replace it. E3 (AI-use disclosure) requires the human to remain the decision-maker for every trend record change.

### Step 7 — Apply

Once J. accepts a change proposal, the changes are applied to the trend files. `_pending_updates.md` is archived under `_pending_updates/<date>.md`. The change log is appended to `CHANGELOG.md` in the framework root.

---

## Change-log format

Every change lives in `05_framework/CHANGELOG.md` (top-of-file wins; newest entries at top):

```markdown
## 2026-07-03 — Session initial framework build
- **NEW** T-hw-energy-wall — created from `gpu_industry/manual_notes/trends*.md` Force 1 + Chang LinkedIn June 2026
- **NEW** T-hw-financialisation — created from Solanki 2026 + Market-analyst C3 + Financing-exec C1-C2
- [... other trends listed ...]
- **NEW** archetype catalog A2 — 6 archetypes locked (DePIN + storage-adjacent excluded)
- **PIVOT** thesis reframed from the sponsoring firm case study to framework-first (see `README.md` decisions log 2026-07-03)

## 2026-07-15 (hypothetical) — GLM-5.2 verification pass
- **UPDATE** T-am-glm-52-self-hosted:
  - `confidence: L → M` — corroborated by Z.ai public release + Anthropic geo-restriction disclosure
  - `primary_sources`: added `zai2026glm52`, `anthropic2026georestriction`
  - Body §6 updated with public sources
- **UPDATE** T-am-open-weight-frontier:
  - `last_updated: 2026-07-03 → 2026-07-15`
  - Section 6 appended with GLM-5.2 benchmarks
- **PROMOTE** section 5 archetype effects: Inference-first ↑↑ retained; Sovereign ↑↑ retained
- **RE-SCORE** aggregation pass pending (C3): archetype scores likely shift under `<1yr` timeline
```

Each entry links the affected trend files by ID. `git log` on the `trends/` directory + this changelog together provide the full audit trail.

---

## Validation checks the playbook enforces

Every update proposal is checked against these rules before J. reviews. Failures block the proposal.

1. All modified trend files still pass B1 schema validation (frontmatter fields, allowed values, required sections).
2. `last_updated` is set to today's date.
3. `next_review` is at least one cadence bucket into the future.
4. `primary_sources` list is non-empty.
5. If `contested_by` was added, section 7 exists.
6. Change-log entry exists and references the correct trend IDs.
7. Source pointer (URL, bibkey, or internal ID) accompanies every claim in the extraction step.

---

## LLM prompt template (playbook execution)

```
You are updating the GPU-compute positioning framework's trend inventory.

Context files loaded:
- 05_framework/README.md (master plan)
- 05_framework/A1_stack.md (stack layers L-1..L7)
- 05_framework/A2_archetypes.md (6 archetypes + coverage matrix)
- 05_framework/B1_trend_schema.md (trend entry format)
- 05_framework/trends/*.md (current inventory)

New source: <path or content>
Source metadata: <URL, author, date, type>

Execute D1 procedure:
1. Extract all thesis-relevant claims from the new source.
2. For each claim, classify as Confirming, Conflicting, Refining, Novel, or Retiring.
3. For each affected trend, propose specific field-level changes with rationale.
4. Verify stack-effect propagation is consistent.
5. Emit change-log entry.
6. Write the proposal to 05_framework/_pending_updates.md.

Do NOT modify any file in 05_framework/trends/ directly. Emit only a diff proposal
for human review.

Uncertainty policy: if a claim's classification is ambiguous, list both candidate
classifications and their implications. Do not pick one silently.

Confidence policy: if a proposed change would move `probability` or `timeline`
by more than one ordinal step in a single update, flag it as high-magnitude
and require an explicit rationale referencing multiple independent sources.
```

---

## Sample run — hypothetical

**Source:** Z.ai official release blog for GLM-5.2 (hypothetical, dated 2026-07-15).

**LLM output:**

```
## Claims extracted (5)

C1 [conf] GLM-5.2 released as open-weight (Apache 2.0), 892B MoE, 48B active. 200k context.
C2 [conf] Benchmarks: SWE-Bench Pro 61.2 (up from GLM-5.1's 58.4); AIME 96.4%.
C3 [conf] Trained on Huawei Ascend + domestic silicon; no NVIDIA.
C4 [novel] Announced enterprise self-hosting package with quantised inference containers.
C5 [conf] Anthropic Fable geographic restriction (US-only) confirmed via footnote.

## Classifications and proposals

C1, C2 → CONFIRMING for T-am-open-weight-frontier (open-weight closing the gap accelerates)
  - Update §6 evidence base with GLM-5.2 benchmarks
  - `last_updated` → 2026-07-15
  - Keep `probability: H`, `confidence: H`

C3 → CONFIRMING for T-hw-non-nvidia-frontier
  - Update §6 with second-generation non-NVIDIA frontier data point
  - Consider raising `probability` M → H if this reaches broader adoption
  - Currently: propose keep M; flag for re-review in 3 months

C4, C5 → CONFIRMING + REFINING for T-am-glm-52-self-hosted
  - `confidence: L → M` (now corroborated by public Z.ai release + Anthropic disclosure)
  - `primary_sources`: append `zai2026glm52`, `anthropic2026georestriction`
  - §6 evidence base updated with public sources (was previously single-source recruiter)
  - `last_updated` → 2026-07-15
  - No re-score change (was already `<1yr` / `M` / `L`)

## Change log entry

2026-07-15 — GLM-5.2 release verification pass
[see above format]

## Pending review file emitted to: 05_framework/_pending_updates.md
```

J. reviews the pending file, either approves or requests refinement, and the changes land.

---

## Demo script (tools/update_demo.py)

**Status:** To build.

Minimal Python script that:
1. Loads all `trends/*.md`, parses frontmatter.
2. Accepts a new source (URL or file path) as input.
3. Uses Anthropic API (Sonnet or Opus) with the prompt template above.
4. Writes `_pending_updates.md` with the proposal.
5. Prints a human-readable summary of proposed changes.

The script is illustrative — the playbook can be executed by any LLM interface, but a scripted version demonstrates operability for the thesis (F3 update-protocol demonstration).

---

## Not in D1

- **Automated commit to repo** — human review gate is mandatory. Never bypass step 6.
- **Score-level changes** — D1 updates trend records only. C3 aggregation is a separate re-run.
- **Retroactive edits** — trends that were misclassified in prior updates are corrected via new update proposals, not by silently rewriting history. `CHANGELOG.md` is append-only.
- **Bulk-import** — D1 processes one source at a time. Multi-source imports are chained calls, one per source.

---

## References

- `B1_trend_schema.md` — trend format
- `A1_stack.md`, `A2_archetypes.md` — reference definitions
- `README.md` — decisions log, plan
- `sources/` (in `gpu_industry` repo) — source library structure and frontmatter conventions
