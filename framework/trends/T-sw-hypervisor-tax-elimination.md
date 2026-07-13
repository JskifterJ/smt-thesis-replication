---
id: T-sw-hypervisor-tax-elimination
name: Bare-metal + optimised orchestration wins the training workload from hyperscalers
axis: software
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-2: 0, L-1a: 0, L-1b: 0, L1: 0, L2: ++, L3: ++, L4: +, L5: 0, L6: 0, L7: 0}
archetype_effect:
  Hyperscaler: -
  Neocloud: ++
  Orchestrator: +
  Aggregator: 0
  Inference-first Specialist: 0
  Sovereign / Regulated Cloud: +
icp_relevance:
  Regulated Enterprise: L
  Frontier AI Lab: H
  AI-Native Startup: L
  Knowledge-Intensive Firm: M
  Consumer / Media: L
  Agentic App Developer: L
primary_sources:
  - bibkey: fernandez_hardware_2024
  - bibkey: verma2015borg
  - bibkey: patel2026datacenter
  - bibkey: shi2025gpucloudspodcast
  - internal: gpu_industry_trends_notes  # manual_notes/trends.md §3
contested_by: []
last_updated: 2026-07-03
next_review: 2026-10-01
tags: [bare-metal, orchestration, slurm, kubernetes, sunk, mfu, training]
---

## 1. Summary
Frontier training labs will not accept the 15-20% MFU (Model FLOP Utilisation) tax that virtualisation imposes. Neoclouds offering bare-metal + optimised Slurm-on-Kubernetes orchestration (CoreWeave's SUNK is the reference architecture) capture training workloads that hyperscalers cannot serve efficiently. Orchestration integration depth becomes a tier-1 technical differentiator.

## 2. Timeline reasoning
`<1yr` because the trend has already materialised in CoreWeave's revenue trajectory ($5.13B FY2025, +168% YoY) and offtake contracts explicitly demanding bare-metal (Anthropic-FluidStack $50B deal, Meta-CoreWeave $35.2B).

## 3. Probability reasoning
`H` — trend is realised. Only reversal path: hyperscalers close the MFU gap through in-house orchestration (Google AI Hypercomputer + TPU is the closest). That closes the gap on TPU workloads, not NVIDIA-hosted training.

## 4. Stack effect reasoning
- **L2 ++**: bare-metal access is now a baseline requirement, not a premium feature
- **L3 ++**: orchestration quality (SUNK-equivalent hybrid Slurm+K8s) is where training workloads go
- **L4 +**: routing training capacity across bare-metal providers becomes a defensible position

## 5. Effect on archetypes
- Hyperscaler ↓ — loses frontier training workloads to bare-metal neoclouds
- Neocloud ↑↑ — the trend's primary beneficiary; orchestration + bare-metal is the winning combination
- Orchestrator ↑↑ — SUNK-style hybrid orchestration is a durable software moat above commoditising bare-metal
- Aggregator 0 — training workloads don't route across aggregators (frontier labs procure direct)
- Inference-first 0 — orthogonal (inference not affected by training-orientation)
- Sovereign ↑ — sovereign clouds that bake in bare-metal + orchestration compete for regulated-industry training workloads

## 6. Evidence base
- Fernandez et al. 2024: scaling distributed training beyond 128 H100 GPUs becomes communication-bound; throughput -37% at 128→2048 scale
- Verma 2015 (Borg): 50-60% utilisation ceiling on integrated orchestration
- `gpu_industry/manual_notes/trends*.md` §3: "hypervisor virtualization tax imposed by legacy hyperscalers is no longer acceptable to top-tier AI laboratories"
- `gpu_industry/manual_notes/SUNK_&_Soperator_notes.md` (CoreWeave SUNK architecture)
- CoreWeave revenue growth vs. hyperscaler GPU offerings

## 8. Update triggers
- Google AI Hypercomputer / TPU workflow closes MFU gap on NVIDIA-hosted training
- New open-source SUNK-equivalent that neutralises CoreWeave's orchestration moat
- Hyperscaler bare-metal offering with parity SLA (already happening: AWS UltraServer)
- Slurm foundation governance changes / competing orchestrator adoption
- Nebius Soperator adoption metrics
