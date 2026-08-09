---
id: T-hw-hyperscaler-custom-silicon
name: Hyperscaler custom silicon (TPU, Trainium, Maia, MTIA) reduces NVIDIA dependence
axis: hardware
timeline: 1-3yr
probability: H
confidence: H
stack_effect: {L-2: 0, L-1a: -, L-1b: 0, L1: 0, L2: 0, L3: 0, L4: 0, L5: -, L6: 0, L7: +}
archetype_effect:
  Hyperscaler: ++
  Neocloud: --
  Orchestrator: -
  Aggregator: 0
  Inference-first Specialist: -
  Sovereign / Regulated Cloud: -
icp_relevance:
  Regulated Enterprise: L
  Frontier AI Lab: H
  AI-Native Startup: L
  Knowledge-Intensive Firm: L
  Consumer / Media: L
  Agentic App Developer: L
primary_sources:
  - bibkey: korinek_concentrating_2025
  - bibkey: tan_cloud_2026
  - bibkey: nvidia2026gtc
  - bibkey: patel2026datacenter
  - internal: gpu_industry_trends_notes  # manual_notes/trends.md §5
contested_by: []
last_updated: 2026-07-03
next_review: 2026-10-01
tags: [nvidia, tpu, trainium, maia, mtia, custom-silicon, hyperscaler-lock-in]
---

## 1. Summary
Google (TPU v7p), AWS (Trainium 2, Inferentia 3), Microsoft (Maia), Meta (MTIA), and OpenAI-Broadcom collaboration are building proprietary silicon programmes to escape NVIDIA pricing and create hyperscaler-specific lock-in. These chips are optimised for internal workloads and require matching proprietary software stacks. The trend reduces NVIDIA's leverage but simultaneously deepens hyperscaler moats.

## 2. Timeline reasoning
`1-3yr` because programmes are shipping (TPU v7p in production; Trainium 2 GA 2025) but revenue-material substitution takes longer. Real inflection: 2027-2028 as second-generation custom parts hit volume production.

## 3. Probability reasoning
`H` — custom silicon programmes are well-funded, publicly disclosed, and part of stated strategy. Failure mode is not "programmes don't ship" but "programmes ship but don't materially displace NVIDIA at scale," which is a lesser concern.

## 4. Stack effect reasoning
- **L-1a -**: NVIDIA's monopoly pricing power erodes
- **L7 +**: applications built against a hyperscaler's proprietary stack inherit its switching costs, which is the commercial purpose of the silicon programme
- **L5 -**: model-serving inside hyperscaler ecosystems locks to hyperscaler silicon, harder for third-party inference platforms to compete on hyperscaler-hosted workloads

## 5. Effect on archetypes
- Hyperscaler ↑↑ — deepens ecosystem lock-in; reduces silicon cost as a bottleneck
- Neocloud ↓↓ — customers using hyperscaler custom silicon leave neoclouds' addressable market
- Orchestrator ↓ — cross-silicon complexity increases (must support TPU + Trainium + NVIDIA at minimum)
- Aggregator 0 — hyperscaler custom silicon doesn't reach aggregator supply
- Inference-first ↓ — TPU / Trainium-hosted inference eats into third-party inference-platform market
- Sovereign − — sovereign clouds buy merchant silicon exactly as neoclouds do, so hyperscaler custom programmes erode their relative cost position too. Rated − rather than −− because their buyers select on jurisdiction rather than price, which blunts a competitor's cost advantage. (Was 0 until 2026-08-08; that rating described a merchant-silicon dependency both archetypes share and then scored only one of them for it.)

## 6. Evidence base
- Korinek 2025 §Vertical integration: hyperscaler moves into upstream silicon
- Tan 2026 p. 197: hyperscalers "modular semi-vertical integration" — custom silicon as strategic layer
- `gpu_industry/manual_notes/trends*.md` §5: "Macro-trend: hyperscaler custom silicon... further lock-in through proprietary hardware which requires matching proprietary software stack"
- Google Cloud AI Hypercomputer + TPU v7p (2026); AWS Trainium 2 disclosures (2025-26)
- UALink consortium (custom-silicon interconnect standard) as counterweight to NVLink

## 8. Update triggers
- NVIDIA's data-centre revenue growth flattens
- Public disclosure of hyperscaler workload % on custom silicon (currently opaque)
- Enterprise migration case studies of TPU / Trainium at scale
- New entrant joining custom-silicon programmes (Oracle? Alibaba?)
- ROCm / AMD MI400 ecosystem maturity milestone
