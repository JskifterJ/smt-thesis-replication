---
id: T-hw-residual-value-discovery
name: GPU residual value discovered via default on the first H100 cohort (2026-27)
axis: hardware
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-2: 0, L-1a: -, L-1b: 0, L1: 0, L2: --, L3: 0, L4: ++, L5: +, L6: 0, L7: 0}
archetype_effect:
  Hyperscaler: +
  Neocloud: --
  Orchestrator: +
  Aggregator: ++
  Inference-first Specialist: +
  Sovereign / Regulated Cloud: 0
icp_relevance:
  Regulated Enterprise: L
  Frontier AI Lab: H
  AI-Native Startup: M
  Knowledge-Intensive Firm: L
  Consumer / Media: M
  Agentic App Developer: L
primary_sources:
  - internal: FIRM-INT-2026-06-05-market-analyst
  - internal: FIRM-INT-2026-06-02-financing-exec
  - bibkey: solanki_ai_2026
  - bibkey: golden_gpu_2026
  - bibkey: coreweave2025nvidiaorderform   # take-or-pay floor through April 2032
contested_by:
  - bibkey: harrison2026computeetfs   # compute-futures ETFs suggest forward-curve pricing may arrive faster than default-driven discovery
  - bibkey: semianalysis2026nvidiabackstop  # backstop-floor thesis: NVIDIA take-or-pay establishes a vendor pricing floor, so discovery may occur against that floor rather than via default. Probability HELD at H on human review 2026-07-28: a floor changes the mechanism of discovery, not whether it occurs, and is contingent on NVIDIA continuing to absorb it. Downgrade requires realised clearing-price evidence.
last_updated: 2026-07-28
next_review: 2026-08-15
tags: [residual-value, secondary-market, insurance, futures, forward-curve]
---

## 1. Summary
Market-analyst C1-C2: two curves are conflated. A forward curve on compute *rental* rates is emerging via the nascent futures complex. A residual value curve on physical *hardware* is a distinct object arriving 2026-27 through realised clearing prices on off-lease and distressed H100s. "Price discovery via default." Simultaneously, residual value insurance products (Financing-exec C3) transfer risk from lenders to reinsurers — creating the first liquid mechanism to price the risk without waiting for default.

## 2. Timeline reasoning
`<1yr` because the first cohort of 3-year H100 paper (2023-24 vintage) reaches term now. The wave has begun; the framework treats it as materialising over the next 6-18 months.

## 3. Probability reasoning
`H` on price discovery happening. `M` on the mechanism (default vs. futures markets vs. insurance clearing) being predominantly default-driven; the contested view (Harrison ETF filings) suggests futures may lead. Framework preserves the tension.

## 4. Stack effect reasoning
- **L-1a -**: NVIDIA loses pricing opacity on prior-generation hardware
- **L2 --**: asset-heavy operators exposed to collateral write-downs
- **L4 ++**: aggregators access newly priced supply at cleared rates; forward markets create hedging instruments
- **L5 +**: inference platforms benefit from cheaper amortised hardware feeding compute rentals

## 5. Effect on archetypes
- Hyperscaler ↑ — self-insured against residual risk via corporate cash flow (Market-analyst C4)
- Neocloud ↓↓ — collateral bifurcation exposure; refinancing at newly discovered residuals
- Orchestrator ↑ — software layer decoupled
- Aggregator ↑↑ — orphaned capacity is the aggregator's primary inventory
- Inference-first ↑ — cheaper amortised compute
- Sovereign 0 — government cost of capital insulates from market-based discovery

## 6. Evidence base
- Market-analyst Q1: "Two curves people conflate... rental curve doesn't rescue the lender who underwrote a 2023-24 H100 deal, because the mechanism prices the wrong variable"
- Market-analyst Q1: "Price discovery via default, essentially"
- Financing-exec C3: residual value insurance products guarantee resale value after ~3 years, backed by reinsurance
- Solanki 2026 §7: depreciation time bomb — GPU 3-year economic life vs. 6-year accounting
- Golden 2026: "higher for longer" regime driven by persistent demand exceeding supply — contingent, could flip

## 7. Contested view
Harrison (Architect CEO, June 2026): six ETF issuers filed preliminary prospectuses for compute-futures ETFs "before the underlying futures trade" — indicates forward-curve pricing may materialise ahead of default-driven discovery. If ETFs launch and gain volume, price discovery flips from ex-post (default) to ex-ante (futures curve). Framework should re-score if this happens.

## 8. Update triggers
- First compute-futures ETF approval / trading launch
- Realised clearing prices published on distressed H100 lots
- NVIDIA GTC 2027 signals on B200/B300 pricing that reprice prior-generation
- Any major GPU-backed private credit facility default / write-down
- ClusterMAX 3.0 secondary-market pricing data
