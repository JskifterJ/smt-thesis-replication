---
id: T-am-agentic-workload-shift
name: Workload-mix shift — inference dominance and agentic emergence
axis: ai-models
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-2: 0, L-1a: +, L-1b: 0, L1: 0, L2: 0, L3: ++, L4: +, L5: ++, L6: ++, L7: +}
archetype_effect:
  Hyperscaler: +
  Neocloud: -
  Orchestrator: ++
  Aggregator: +
  Inference-first Specialist: ++
  Sovereign / Regulated Cloud: +
icp_relevance:
  Regulated Enterprise: H
  Frontier AI Lab: L
  AI-Native Startup: H
  Knowledge-Intensive Firm: H
  Consumer / Media: H
  Agentic App Developer: H
primary_sources:
  - bibkey: niu_tokenpowerbench_2026
  - bibkey: kasian_disaggregated_2026
  - bibkey: qin_prefill-as--service_2026
  - bibkey: nvidia2026gtc
  - bibkey: epochai2025capacitydoubling
  - bibkey: kim_cost_2026
  - bibkey: mirpuri_nvidia_2026            # backstopped capacity access for inference-first providers
  - bibkey: zhang_heddle_2026
  - bibkey: hassabis2026agibottlenecks
  - bibkey: patel2026datacenter
  - bibkey: semianalysis2026rlsystems
  - bibkey: latentspace2026codextokens
  - internal: gpu_industry_trends_notes
contested_by: []
last_updated: 2026-07-28
next_review: 2026-09-01
tags: [inference-dominance, agentic, tool-use, kv-cache, workload-mix, gartner, trajectory-aware-scheduling]
---

## 1. Summary
Two related workload-mix dynamics combine into one trend. **Volume shift**: inference has overtaken training in total GPU compute consumption. Inference accounts for >90 percent of total LLM energy per AWS operational data (Niu et al. 2026); Gartner projects >80 percent of data-centre workload accelerators dedicated to inference by 2028. Inference is memory-bandwidth-bound (decode phase), bursty, latency-sensitive, and amenable to distributed execution across smaller facilities --- a fundamentally different infrastructure profile from training's compute-bound, tightly-coupled synchronous clusters. **Workload-class shift**: within the inference envelope, tool-using AI agents create fundamentally different compute patterns from single-turn inference. Kim et al. (2026) measure 54.5 percent GPU idle time during tool calls, 3.0--5.4x memory per request vs. single-turn inference, and 62--137x energy per query relative to conventional inference. Zhang et al. (2026, Heddle) demonstrate trajectory-aware scheduling produces 1.4--2.5x higher rollout throughput than step-centric processing. GLM-5.1's 8-hour autonomous coding execution loops (April 2026) exemplify the new workload class. OpenAI's own internal Codex adoption (Nov 2025 to June 2026: Research 56x, Customer Support 32x, Engineering 27x) is a leading indicator for external enterprise adoption. Together the two dynamics reshape how infrastructure is provisioned and where value accrues.

## 2. Timeline reasoning
`<1yr` --- both dynamics are already realised in production (Claude computer use, GLM-5.1 8-hour loops, agentic coding IDEs on the workload-class side; AWS >90 percent inference share on the volume side). Framework treats this as materialised.

## 3. Probability reasoning
`H` --- the trend is deterministic on both legs given deployed model base + user base growth (volume side) and continued capability improvement + enterprise pilot expansion (workload-class side). Only reversal path: a new training paradigm requiring continuous online training at massive scale (would slow the volume shift), or a hallucination / reliability plateau that limits enterprise agentic deployment (would slow the workload-class shift). Neither is on the horizon.

## 4. Stack effect reasoning
- **L-1a +**: memory-heavy GPU configurations (H200 141GB, B200) gain preference over compute-heavy; silicon-design side of the memory-bandwidth constraint
- **L2 0**: CPU-GPU ratio rebalancing on the agentic side (+) is offset by training-optimised bare-metal disadvantage on the volume-shift side (-); net neutral
- **L3 ++**: trajectory-aware scheduling (Heddle) and inference-aware scheduling (prefill/decode disaggregation) become new dimensions of orchestration
- **L4 +**: routing across heterogeneous supply matches trajectory class to hardware class; aggregators serving inference workloads route across providers
- **L5 ++**: agentic serving primitives (long context, KV cache management, tool-call orchestration) plus inference-serving efficiency are the primary product-differentiation surface
- **L6 ++**: agentic middleware (memory tiering, vector DB, tool routing) becomes a distinct layer; inference-routing middleware (LMCache, Tensormesh, PrfaaS) is adjacent
- **L7 +**: agentic apps as a new consumer/enterprise app class

## 5. Effect on archetypes
- Hyperscaler ↑ --- cross-service integration (LLM + vector DB + tool APIs) leverages ecosystem lock-in; inference-first APIs (Bedrock, Vertex, Azure OpenAI) reinforce
- Neocloud ↓ --- training-optimised bare-metal doesn't naturally serve inference; must build L5 or lose relevance to workload mix
- Orchestrator ↑↑ --- trajectory-aware and inference-aware scheduling is a durable moat
- Aggregator ↑ --- inference is price-sensitive and route-able; agentic state-locality dampens the effect but does not eliminate it
- Inference-first ↑↑ --- the primary beneficiary on both legs
- Sovereign ↑ --- inference data-residency requirements + enterprise-agent proprietary-data workloads favour sovereign compliance

## 6. Evidence base
- Niu et al. 2026 §Table 3: inference >90 percent of total LLM energy per AWS operational data
- Gartner projection: >80 percent of DC workload accelerators dedicated to inference by 2028
- Kasian 2026: prefill/decode split makes phase-specific hardware economically viable
- Qin et al. 2026: cross-DC inference transfer feasible over commodity Ethernet with hybrid-attention models
- Kim et al. 2026 §5.2: tool calls cause 54.5 percent GPU idle time; 3-5.4x memory per request; 62-137x energy per query
- Kim et al. 2026 §Table 4: Reflexion agent 70B model 348.41 Wh/query vs. 2.55 Wh baseline single-turn (136.5x)
- Zhang et al. 2026 §Heddle: trajectory-centric design + heterogeneous GPU per trajectory class + KV cache migration produces 1.4-2.5x higher rollout throughput; existing frameworks "strip away critical metadata required for trajectory orchestration"; long-tail max completion 4x median
- GLM-5.1 (April 2026): sustains 8-hour autonomous coding execution loops
- OpenAI internal Codex adoption report (June 2026, via `latentspace2026codextokens`): pre-August 2025 OpenAI employees spent <10 percent of tokens on Codex; November 2025 to June 2026 median growth Research 56x, Customer Support 32x, Engineering 27x, Legal 13x
- SemiAnalysis "RL Systems" (2026-06-16, `semianalysis2026rlsystems`): coding-assistant B2B SaaS market at USD 30B+ ARR across six largest players, on track for USD 100B by end-2026
- Independent industry analyst written exchange (June 2026, C10): "aggregator's addressable market is price-sensitive inference and fine-tuning, not the frontier training demand"

## 8. Update triggers
- Public breakdown of GPU-hours by workload type (training vs. inference) from major provider
- New training paradigm requiring perpetual online training at scale (would slow the volume-shift leg)
- Inference-specific ClusterMAX tier
- New agentic benchmark (tau-bench, MCP-Atlas evolution) revealing capability shift
- Enterprise Claude / GLM / GPT agent deployment case study with cost data
- KV cache tiering (G1-G4) reference architecture from NVIDIA / hyperscaler
- Multi-hour autonomous execution model from OpenAI / Anthropic / Google
- Agentic-specific inference platform emerges (beyond current Together / Fireworks / Baseten)

## History note
This trend was folded on 2026-07-06 by absorbing `T-am-inference-exceeds-training` (moved to `_retired/`). The Ch 6 prose had already merged the two dynamics into a single subsection ("The workload-mix shift: inference dominance and agentic emergence") because they interlock: inference dominance is the volume side; agentic emergence is the workload-class side within that inference envelope. The previous separate trend records double-counted the Ch 6 subsection's evidence and understated the archetype-level correlation between the two dynamics.
