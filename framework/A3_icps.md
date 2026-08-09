# A3 — Ideal Customer Profile (ICP) Catalog

**Status:** Locked 2026-07-03. Adapted from `gpu_industry/strategy/icn_positioning_baseline.md` §5 and refactored to be archetype-agnostic (dropped sponsor-specific fit ratings).

Different archetypes serve different customer segments. Scoring an archetype without conditioning on target ICP produces artefacts (e.g., a Hyperscaler that "wins" every trend simply because it covers every stack layer — see `C3_scoring.md` §Known limitation). ICP conditioning fixes this by weighting trends according to which segments care about them.

**Six ICPs.** Each defined by procurement profile (what they buy), decision drivers (why), typical workload mix (which GPU workloads dominate), and which archetypes are natural fits for their needs.

The scoring pass (C3) produces both an unconditioned baseline (weighted equally across ICPs) *and* a per-ICP score matrix showing how each archetype fits each ICP.

---

## ICP catalog

### ICP-A · Regulated Enterprise

Finance, healthcare, pharma, defence, public sector. Moving pilots to production for RAG, agentic workflows, and compliance-controlled inference.

- **Procurement profile:** committee-led purchases, 6-18 month cycles, VPC / air-gap requirements, SLA + audit-trail non-negotiable
- **Decision drivers:** data sovereignty, regulatory compliance (SOC 2, ISO 27001, HIPAA, EU AI Act), egress control, vendor stability
- **Typical workloads:** inference-heavy (RAG, document QA, agentic workflows), light fine-tuning, batch analytics
- **Natural archetypes:** Sovereign / Regulated Cloud, Hyperscaler (with in-region tenancy), Neocloud (with SOC 2)
- **Poor fits:** Aggregator (compliance perimeter problem across heterogeneous supply), Inference-first Specialist without in-region option

### ICP-B · Frontier AI Lab

Foundation-model labs and top-tier research institutions running frontier training, alignment, and multi-thousand-GPU experiments. OpenAI, Anthropic, Google DeepMind, Mistral, Aleph Alpha, national research labs.

- **Procurement profile:** direct silicon procurement, multi-year offtake agreements, custom cluster specs, single-vendor relationships
- **Decision drivers:** cluster scale, interconnect topology (non-blocking IB / NVLink), MFU %, throughput at scale, first access to new silicon
- **Typical workloads:** pre-training, RLHF, reasoning post-training, alignment research; tightly-coupled synchronous compute
- **Natural archetypes:** Hyperscaler (custom silicon programmes), Neocloud (SUNK-style bare-metal + IB fabric)
- **Poor fits:** Aggregator (fragmented supply useless for cluster-coupled training), Inference-first Specialist (wrong optimisation), Sovereign (typically insufficient scale)

### ICP-C · AI-Native Startup

Coding copilots, vertical AI applications, open-weight fine-tuning shops, agentic-app developers. Iteration-heavy, price-sensitive, developer-experience-driven.

- **Procurement profile:** self-serve, docs-first, credit-card / month-to-month, no procurement committee
- **Decision drivers:** zero egress, transparent pricing, one-click deploy, dev tooling (vLLM / Axolotl / ComfyUI), community
- **Typical workloads:** fine-tuning (LoRA/QLoRA), inference for iteration + production, occasional multi-GPU experimentation
- **Natural archetypes:** Inference-first Specialist, Orchestrator (dev-experience-led), Neocloud (Lambda-style DX), Aggregator (price-led supply arbitrage suits a burn-rate-sensitive buyer with no compliance perimeter to defend)
- **Poor fits:** Hyperscaler (egress + friction), Sovereign (over-compliance for scrappy iteration)

### ICP-D · Knowledge-Intensive Firm (fine-tuning SME)

Professional services, legal, biotech, consulting, enterprise software vendors. Hiring ML engineers to fine-tune open-weight models on proprietary data. Mid-market, not Fortune 500.

- **Procurement profile:** ML-engineer-led with IT sign-off, medium-length cycles (3-6 months), data-residency + IP-in-house non-negotiable, sensitivity to storage costs at PB scale
- **Decision drivers:** proprietary data protection, competitive TCO vs. hyperscaler, managed fine-tuning ergonomics, high-throughput storage adjacent to compute
- **Typical workloads:** QLoRA / LoRA fine-tuning on 8-64 GPU clusters, hosted inference of fine-tuned models, batch processing
- **Natural archetypes:** Sovereign / Regulated Cloud (data-residency-first), Inference-first Specialist (fine-tune-and-serve flywheel), Neocloud (mid-cluster sweet spot), Orchestrator (managing many small fine-tuned variants is a scheduling problem before it is a capacity problem)
- **Poor fits:** Hyperscaler (data-egress + hyperscaler-API concern for proprietary training), Aggregator (compliance + reproducibility gaps)

### ICP-E · Consumer / Media Application

Film studios, marketing agencies, generative-video, image-generation, simulation, gaming. Bursty, high-VRAM, tolerant of imperfect SLA.

- **Procurement profile:** creative-team-led, mixed self-serve + committed capacity, per-generation or hourly pricing, tolerant of provider heterogeneity
- **Decision drivers:** high-VRAM GPUs (H200 / B200 / B300), fast provisioning, per-generation pricing, storage for footage / model weights
- **Typical workloads:** diffusion video generation (HunyuanVideo, Wan), image gen at scale (SDXL, FLUX), rendering, batch inference
- **Natural archetypes:** Aggregator (bursty batch fits spot / distributed supply), Inference-first Specialist (video-specific serving), Neocloud (high-VRAM specialists)
- **Poor fits:** Sovereign (over-compliance for consumer-tolerable workloads), Hyperscaler (unit economics unfavourable), Orchestrator (a single high-volume serving path needs throughput, not cross-cluster scheduling)

### ICP-F · Agentic Application Developer

Firms building long-context agentic products: coding agents (Cursor, Cognition), research agents (Elicit), enterprise workflow automators, autonomous business processes. New category emerging 2025-27.

- **Procurement profile:** technical-founder-led, cloud-native, DevOps-mature, aggressive iteration
- **Decision drivers:** long-context serving (128k-1M tokens), KV cache tiering, low-latency + high-throughput inference, agentic orchestration primitives, tool-use infrastructure
- **Typical workloads:** long-horizon inference (multi-hour), tool-call idle time management, memory-tiered serving, high concurrency
- **Natural archetypes:** Inference-first Specialist (agentic serving primitives), Orchestrator (trajectory-aware scheduling), Aggregator (route across supply that offers different KV cache tiers)
- **Poor fits:** Hyperscaler (opaque agentic optimisation), Sovereign (typically over-provisioned for the segment)

---

## ICP × archetype natural-fit matrix (a priori, informed by market observation)

Independent of trend scoring — this is the base-rate "how well does this archetype's product profile match this ICP's needs?" assessment. Multiplies the per-trend score in the ICP-conditioned aggregation.

| Archetype | Regulated Enterprise | Frontier AI Lab | AI-Native Startup | Knowledge-Intensive Firm | Consumer / Media | Agentic App Developer |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Hyperscaler | H | H | M | L | L | M |
| Neocloud | M | H | M | M | M | M |
| Orchestrator | M | M | H | H | L | H |
| Aggregator | L | L | H | M | H | M |
| Inference-first Specialist | M | L | H | H | H | H |
| Sovereign / Regulated Cloud | H | L | L | H | L | M |

Numeric proxies: `H = 1.0`, `M = 0.6`, `L = 0.2`.

---

## How ICP conditioning enters the score

The C3 formula gains an ICP dimension:

```
score(A, ICP, h) =
    fit(A, ICP)                                # base natural-fit weight
  × Σ over trends t:
       contribution(t, A, h)                   # per C3 base formula
     × icp_relevance(t, ICP)                   # H/M/L → 1.0 / 0.6 / 0.2
```

Where `icp_relevance` comes from the trend file's optional `icp_relevance` block, defaulting to `M` if omitted. This means trends the ICP cares less about are downweighted, and archetypes that don't fit an ICP have their whole score dragged down by the `fit` multiplier.

Two summary outputs:
1. **ICP-conditioned matrix**: archetype × ICP × horizon (6 × 6 × 3 = 108 scores). Cross-shows which archetype wins which ICP at each horizon.
2. **Unconditioned baseline**: archetype × horizon (6 × 3 = 18 scores), computed by averaging across ICPs with equal weight. The 2026-07-03 baseline pass numbers were unconditioned; ICP-conditioning refines them.

---

## Not in the ICP layer

- **Segment sizing.** The framework doesn't weight ICPs by market size. Every ICP counts equally in the unconditioned baseline. If you want a market-weighted view (e.g., ICP-A being $50B/yr while ICP-F is $500M), that lives in Ch 6/7 interpretation, not the scoring maths.
- **ICP substitution dynamics.** If Regulated Enterprise buyers start behaving like AI-Native Startups over time (unlikely but possible), the ICP catalog itself needs updating via the D1 playbook. ICP profiles are treated as stable within a scoring pass but reviewable across passes.
- **Geographic segmentation within an ICP.** EU Regulated Enterprise vs. US Regulated Enterprise may score differently; framework treats them as one ICP in v1.

---

## References

- `gpu_industry/strategy/icn_positioning_baseline.md` §5 (source ICP catalog; adapted here to be archetype-agnostic)
- `A2_archetypes.md` (archetype catalog referenced in fit matrix)
- `C3_scoring.md` (how ICP conditioning enters the aggregation)
- `trends/*.md` (each trend's `icp_relevance` field feeds the conditioning)
