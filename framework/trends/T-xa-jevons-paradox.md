---
id: T-xa-jevons-paradox
name: Jevons paradox — efficiency gains drive total compute consumption up
axis: cross-axis
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-2: +, L-1a: 0, L-1b: 0, L1: +, L2: +, L3: +, L4: +, L5: +, L6: +, L7: 0}
archetype_effect:
  Hyperscaler: +
  Neocloud: +
  Orchestrator: ++
  Aggregator: ++
  Inference-first Specialist: ++
  Sovereign / Regulated Cloud: +
icp_relevance:
  Regulated Enterprise: M
  Frontier AI Lab: H
  AI-Native Startup: H
  Knowledge-Intensive Firm: H
  Consumer / Media: H
  Agentic App Developer: H
primary_sources:
  - bibkey: tan_cloud_2026
  - bibkey: google2026gemma4  # Gemma-4-on-iPhone → local inference expands total volume; canonical Jevons rebound signal
  - bibkey: icn2026edgecompute
  - internal: gpu_industry_trends_notes  # manual_notes/trends.md Jevons section
contested_by: []
last_updated: 2026-07-03
next_review: 2026-11-01
tags: [jevons, efficiency, demand-elasticity, meta-trend, quantization, sparse-moe]
---

## 1. Summary
Meta-trend affecting every axis: efficiency gains in hardware, software, and model architecture drive *total* compute consumption up, not down. FP8 quantisation cuts energy/token 30% (Niu 2026); MoE architectures reduce active-parameter inference cost; Gemma 4 E2B runs on iPhone. Each efficiency win expands the addressable use case space faster than it reduces per-unit demand. Google TurboQuant (March 2026), MoE sparse routing, KV cache compression — each triggers new demand growth. Framework recognises this as the base rate: no efficiency trend is deflationary at market level.

## 2. Timeline reasoning
`<1yr` — meta-trend, always active. Framework flags this as a persistent dynamic modulating other trends' interpretation.

## 3. Probability reasoning
`H` — historically consistent across every technology efficiency cycle (Jevons's original coal argument through PC / smartphone / cloud). No credible mechanism for reversal at current market maturity.

## 4. Stack effect reasoning
- Every layer `+` **except silicon design, fabrication and end applications**: efficiency at any layer expands the total addressable market at every layer above it.
- **L-1a 0** and **L-1b 0**: demand growth is absorbed by fab capacity already committed years ahead; the elasticity does not reach design or fabrication inside the horizon.
- **L7 0**: applications capture the volume gain as lower input cost rather than as additional defensibility.
- The specific magnitude of `+` depends on which layer's efficiency drove the gain, but the direction is uniformly positive across the stack.

## 5. Effect on archetypes
- All archetypes ↑ on absolute compute demand
- **Differential effect**: efficiency gains typically favour asset-light archetypes (Orchestrator, Aggregator, Inference-first) because they can capture demand growth without matching capex
- Neoclouds and Hyperscalers must reinvest efficiency gains into more capacity to hold share — the treadmill compounds
- Sovereign clouds benefit from demand-side rebound (regulated buyers scale their AI use as unit cost falls)

## 6. Evidence base
- `gpu_industry/manual_notes/trends*.md` Jevons section: "as technology increases the efficiency with which a resource is used, the total consumption of that resource increases rather than decreases → what's happening to AI compute"
- Niu et al. 2026: FP8 quantisation 30% energy reduction — followed by 3-5× workload growth
- Tan 2026: cloud efficiency compounds — hyperscaler energy consumption grew despite PUE improvements
- Google TurboQuant (March 2026 release) — quantisation optimisation at scale
- Gemma 4 E2B on iPhone: efficiency enables edge deployment which expands total inference volume

## 8. Update triggers
- Extended period (>12 months) where efficiency gains coincide with total demand decline (would falsify)
- Regulatory-driven demand cap (EU AI Act carbon limits or equivalent)
- Rebound-effect measurement study from IEA / academic literature specific to AI
- Major model-efficiency milestone (10× inference cost reduction) — expect demand rebound to follow within 3-6 months
