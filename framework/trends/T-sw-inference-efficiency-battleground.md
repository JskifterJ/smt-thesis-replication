---
id: T-sw-inference-efficiency-battleground
name: Inference efficiency (tokens/watt) becomes primary revenue battleground; sticky enterprise OpEx
axis: software
timeline: <1yr
probability: H
confidence: H
stack_effect: {L-2: 0, L-1a: 0, L-1b: 0, L1: 0, L2: -, L3: +, L4: 0, L5: ++, L6: +, L7: -}
archetype_effect:
  Hyperscaler: +
  Neocloud: -
  Orchestrator: +
  Aggregator: 0
  Inference-first Specialist: ++
  Sovereign / Regulated Cloud: 0
icp_relevance:
  Regulated Enterprise: H
  Frontier AI Lab: L
  AI-Native Startup: H
  Knowledge-Intensive Firm: H
  Consumer / Media: H
  Agentic App Developer: H
primary_sources:
  - bibkey: niu_tokenpowerbench_2026
  - bibkey: qin_prefill-as--service_2026
  - bibkey: kasian_disaggregated_2026
  - bibkey: nvidia2026gtc
  - internal: gpu_industry_trends_notes  # manual_notes/trends.md §7, §9
contested_by: []
last_updated: 2026-07-03
next_review: 2026-09-01
tags: [inference, tokens-per-watt, disaggregated-inference, vllm, tensorrt, mig, batching]
---

## 1. Summary
As inference exceeds training in total compute consumption (~2:1 by 2028 Gartner projection; already >90% of LLM energy per AWS operational data), the revenue battleground shifts from raw hardware aggregation to serving efficiency. Providers with proprietary inference serving platforms (Together Kernel, Fireworks Fireworks-hosted, Baseten Model Serve, Groq ASICs) capture durable sticky enterprise OpEx. Metric evolution: tokens-per-watt replaces TFLOPS or card-hour as the KPI.

## 2. Timeline reasoning
`<1yr` — trend is realised. Jensen's GTC 2026 keynote elevated "tokens/watt" as the operational KPI. Enterprise buyers already evaluate on TCO including egress, not card-hour.

## 3. Probability reasoning
`H` — inference volume growth is the least-contested trend in GPU compute. Only reversal path: local/edge inference eats enterprise API demand faster than expected (see `T-am-local-first-inference.md`).

## 4. Stack effect reasoning
- **L3 +**: inference-aware scheduling (prefill/decode split, KV cache tiering) becomes orchestration-layer differentiator
- **L2 -**: raw capacity commoditises as the margin migrates to the serving layer above it
- **L7 -**: applications capture less of the token economics once serving efficiency, not application logic, sets the price
- **L5 ++**: model-serving is where the margin lives; proprietary kernels + quantisation stacks capture value
- **L6 +**: cross-provider inference routing valuable when providers compete on tokens/watt

## 5. Effect on archetypes
- Hyperscaler ↑ — Bedrock, Vertex AI, Azure OpenAI already inference-first; custom silicon reinforces
- Neocloud ↓ — training-optimised infrastructure doesn't naturally serve inference; must build L5 or lose share
- Orchestrator ↑ — inference-aware scheduling as new dimension of orchestration value
- Aggregator 0 — inference-serving typically happens on dedicated infrastructure, not spot routing
- Inference-first ↑↑ — the trend's primary beneficiary
- Sovereign 0 — inference-serving compliance requirements (data residency for token generation) favour sovereign clouds

## 6. Evidence base
- Niu et al. 2026 §Table 3: inference >90% of total LLM energy per AWS operational data
- Niu et al. 2026 §5: FP8 quantisation reduces energy/token ~30%; batching 32→256 cuts energy/token ~25%
- Qin et al. 2026 §12: disaggregated PrfaaS achieves 54% higher throughput; scheduling-critical
- Kasian 2026: prefill (compute-bound) vs. decode (memory-bandwidth-bound) drives phase-specific hardware
- Jensen GTC 2026: "AI factory = tokens/watt as the performance KPI"
- SemiAnalysis LinkedIn (June 2026): "Inference Production is likely a more scale oriented game than even steel manufacturing"
- `gpu_industry/manual_notes/trends*.md` §7: proprietary L5 serving captures sticky enterprise OpEx

## 8. Update triggers
- Major open-source inference engine matches Together Kernel / Fireworks proprietary performance
- New quantisation standard achieves parity FP16 output at INT4 memory footprint
- ClusterMAX inference-specific tier launched
- Groq / Cerebras / SambaNova ASIC revenue disclosures
- Baseten / Fireworks / Together IPO or major fundraise revealing inference-serving margins
