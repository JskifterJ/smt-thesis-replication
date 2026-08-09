# A2 — Business Model Archetype Catalog

**Status:** Updated 2026-07-05 (extended to 10-layer stack per A1 refactor). Source: `gpu_industry/strategy/icn_positioning_baseline.md` §2, extended with §4 emerging models plus upstream L-2 / L-1a / L-1b coverage per J. review.

**Excluded from scoring:** DePIN networks (enterprise-incompatible; retained as market context in Ch 3), storage-adjacent overlay (was sponsor-specific), orbital compute (delimited to terrestrial per 2026-07-05).

Six archetypes. Each defined by: stack coverage vector, capital posture, revenue model, supply commitment structure, defensibility mechanisms. Exemplars are illustrative — a firm may drift between archetypes or occupy transitional positions.

Legend for coverage: **P** = primary (must own/control), **S** = secondary (touches via partnership or standard interface), **—** = not participating.

---

## Stack coverage matrix

| Archetype | L-2 | L-1a | L-1b | L1 | L2 | L3 | L4 | L5 | L6 | L7 |
|---|---|---|---|---|---|---|---|---|---|---|
| Hyperscaler | S | P | — | P | P | P | P | P | P | P |
| Neocloud | — | — | — | P | P | P | S | — | — | — |
| Orchestrator | — | — | — | — | S | P | P | S | S | — |
| Aggregator | — | — | — | — | — | S | P | — | S | — |
| Inference-first Specialist | — | — | — | — | S | S | S | P | S | — |
| Sovereign / Regulated Cloud | P | — | — | P | P | P | S | S | — | — |

**Rationale for upstream-layer assignments:**
- **L-2 Energy:** Hyperscalers increasingly acquire generation directly (Google Intersect Power \$4.75B, Meta / MSFT direct energy deals, AWS Talen nuclear PPA) — rated S rather than P since it is not yet universal. Sovereign clouds anchor on national grid programmes (French EDF nuclear, Nordic hydro, UAE Stargate) — rated P as this is a definitional feature of the archetype.
- **L-1a Silicon design (fabless):** Hyperscalers all run custom-silicon programmes (Google TPU, AWS Trainium, Microsoft Maia, Meta MTIA) — rated P. **Sovereign is rated — (2026-08-08).** It was previously S on the strength of national chip initiatives, but a sovereign *cloud operator* does not design silicon; state-level chip programmes are a different actor in the same jurisdiction. Rating the operator for its government's chip policy conflated the two, and it was doing real work in the scores.
- **L-1b Silicon fabrication (foundry):** No archetype covers L-1b directly. Foundries (TSMC, Samsung, Intel Foundry, SMIC) are their own industry; all archetypes buy from them. Uncovered residual weight (0.15) captures the substitution and geopolitical pressure trends still exert.

**Rationale for secondary (S) assignments.** `P` and `—` are largely definitional — a neocloud holds L1–L3 because that is what a neocloud is. `S` is always a judgement that the archetype touches a layer without owning it, so each is stated here.

- **Hyperscaler L-2 S:** direct generation deals exist (Google Intersect Power, AWS Talen) but are not yet universal across the archetype — see the upstream note above.
- **Neocloud L4 S** and **Sovereign L4 S:** both run distributed frameworks over their own fleet without brokering third-party supply — see the L4 note below.
- **Orchestrator L2 S:** schedules against compute it does not own; it needs a compute abstraction, not a fleet.
- **Orchestrator L5 S:** serves models as a consequence of scheduling them, without owning the serving stack as a product.
- **Orchestrator L6 S**, **Aggregator L6 S**, **Inference-first L6 S:** all three route across providers, but routing is a feature of their primary product rather than the product itself.
- **Aggregator L3 S:** brokers capacity that is already orchestrated; it does not run the scheduler.
- **Inference-first L2 S:** rents or reserves bare metal to serve on, without operating it.
- **Inference-first L3 S:** schedules its own serving fleet only, not general workloads.
- **Inference-first L4 S:** uses distributed serving frameworks internally rather than offering them.
- **Sovereign L5 S:** offers managed model endpoints as a compliance wrapper, not as a serving product in its own right.

**L4 note (2026-08-08).** Sovereign was rated P at L4 and is now S, matching Neocloud. L4 bundles distributed frameworks with aggregation: an operator running tenant training exposes the former, but a sovereign cloud does not run a marketplace. P implied a marketplace position it does not hold.

Every archetype is scored against every trend regardless of whether the trend hits a layer the archetype covers — this is deliberate. Trends that hit uncovered layers change the *cost of entry* to that layer or the *value of not covering* it, both of which alter defensibility.

---

## Archetype specifications

### 1. Hyperscaler

**Definition.** Fully vertically integrated cloud operator that owns or long-leases hardware, operates the DC layer, runs proprietary orchestration and inference stacks, and serves customers through their own SaaS/PaaS APIs and application layers.

**Capital posture.** Asset-heavy. Corporate cash flow funds capex; residual value diversified across a heterogeneous fleet; hyperscaler is itself the marginal buyer of next-gen capacity ("internalising a clock they also set" — industry analyst written exchange C4).

**Revenue model.** Consumption-based (per-hour, per-token, per-API-call); egress fees; enterprise commitments (RIs, EDPs).

**Supply commitment structure.** Multi-year silicon procurement contracts direct with NVIDIA / AMD; increasingly own custom silicon (Trainium, TPU, Maia).

**Defensibility mechanisms.**
- Data gravity (egress fees + ecosystem lock-in)
- Cost-of-capital advantage (funded from operating cash flow, not credit)
- Global compliance footprint (SOC 2, ISO 27001, HIPAA, FedRAMP, regional)
- Custom silicon lock-in

**Exemplars.** AWS (ClusterMAX Gold), Google Cloud (Gold), Azure (Silver), OCI (Gold).

**Vulnerability profile.** Data-sovereignty pressure (esp. EU); custom-silicon divergence from NVIDIA ecosystem; enterprise egress-fee backlash.

---

### 2. Neocloud

**Definition.** Asset-heavy specialist cloud built for GPU workloads. Owns DC space (or long leases), operates bare-metal + orchestration, does not build custom silicon or applications.

**Capital posture.** Asset-heavy, debt-financed. Typical stack 70% senior debt / 15% mezzanine / 15% equity (interview: US-based financing executive, June 2026, C2). Look-through credit underwriting; existential dependence on offtake quality.

**Revenue model.** Reserved capacity contracts (2–5 year commitments to hyperscalers or frontier labs); some spot / on-demand for tail demand.

**Supply commitment structure.** Direct NVIDIA allocations (often NCP); DC leases 5–15 year; interconnect (InfiniBand fabric) capex.

**Defensibility mechanisms.**
- Bare-metal performance (no hypervisor tax; 20%+ MFU vs. hyperscalers on training)
- InfiniBand fabric scale
- OEM partnerships (Dell, Lenovo, Supermicro, HPE)
- Brand for offtake-contract underwriting

**Exemplars.** CoreWeave (ClusterMAX Platinum), Lambda Labs (Gold), Nebius (Silver), Voltage Park (NR), FluidStack (Gold; graduated from aggregator).

**Vulnerability profile.** Circular financing exposure (Solanki `T-hw-circular-financing.md`); residual value collapse if demand contracts (industry analyst written exchange, "price discovery via default"); refinancing risk on 3-year debt against 3-year economic life hardware; concentrated customer risk (CoreWeave: 67% Microsoft).

---

### 3. Orchestrator

**Definition.** Software-layer specialist providing GPU pooling, scheduling, cross-cloud abstraction, and workload optimisation. Does not own hardware; sits above one or more compute providers.

**Capital posture.** Asset-light. Balance sheet risk is refinancing / burn, not hardware residual.

**Revenue model.** Software licences, take-rate on managed compute spend, professional services.

**Supply commitment structure.** Partnerships with neoclouds and hyperscalers; typically no take-or-pay commitments upstream.

**Defensibility mechanisms.**
- Scheduler efficiency (Pollux-style workload-aware allocation; Gandiva-style dynamic scaling)
- Developer velocity (managed K8s + Slurm; one-click endpoints for vLLM, Axolotl, etc.)
- Cross-cloud abstraction
- Integration depth with major ML frameworks

**Exemplars.** Run:ai (ClusterMAX Gold, NVIDIA-owned), Together AI (Gold), Anyscale (Silver), SkyPilot (Preferred), Northflank (SOC 2 Type II PaaS).

**Vulnerability profile.** Hardware commoditisation compresses take rate; hyperscalers may bundle orchestration (as Google does with GKE + TPU); pure-software plays get squeezed between hyperscalers above and neoclouds building own orchestration below.

---

### 4. Aggregator

**Definition.** Marketplace or brokering platform matching heterogeneous supply (many providers) to heterogeneous demand (many buyers). Owns no hardware.

**Capital posture.** Asset-light on the balance sheet — but position on the industry analyst's asset-light spectrum determines actual risk:
- **Pure broker:** thin, substance-free, no moat (industry analyst written exchange C9). Disintermediated once sides learn each other's names.
- **Marketplace with light commitments:** routing layer + SLA guarantees + pre-committed buffer. Real product, real moat, but still not a balance-sheet business.
- **Take-or-pay platform:** signs long-term reservations upstream, sells short-term downstream. Maturity transformation — bank-like risk without bank assets or regulatory backstop (industry analyst written exchange C9).

The three sub-positions are **not** scored as separate archetypes — they are variants within Aggregator with different exposure profiles. The framework flags which trends push aggregators toward or away from each sub-position.

**Revenue model.** Take-rate on transactions (~10% is the benchmark from SF Compute). Some add forward-market / futures spreads.

**Supply commitment structure.** Varies by sub-position: none (pure broker), buffered (marketplace with commitments), long-term reservations (take-or-pay).

**Defensibility mechanisms.**
- Supply breadth (which providers listed)
- Price transparency
- Routing intelligence (matching workload class → capacity → SLA)
- Financialisation features (forward market, limit orders, resale)
- Network effects on both sides once critical mass reached (weaker than software network effects — Asoni et al. 2025)

**Exemplars.** SF Compute (forward market + limit orders), Mithril / ex-Foundry (Sequoia + Lightspeed), Shadeform (unified API gateway), Vast.ai (P2P bidding), PaleBlueDot.AI (marketplace + managed clusters).

**Vulnerability profile.** Pure-broker mode is genuinely substance-free (industry analyst written exchange C9). Aggregators graduate to Neocloud at scale (FluidStack). Distressed-tier fragmentation *provides inventory* (industry analyst written exchange C7) — treadmill helps, not hurts. But the addressable market is price-sensitive inference / fine-tuning, not frontier training (industry analyst written exchange C10).

---

### 5. Inference-first Specialist

**Definition.** Software-layer specialist focused on model-serving efficiency (tokens/watt, latency, throughput). Owns proprietary inference engines, model registries, and API surfaces. May colocate GPUs (partnership or lease) but does not lead with hardware.

**Capital posture.** Asset-light to moderate (some own colocation for latency SLAs).

**Revenue model.** Per-token pricing, subscription tiers, enterprise contracts for dedicated capacity.

**Supply commitment structure.** Partnerships with neoclouds (Baseten runs on CoreWeave; Fireworks + Together maintain hardware pool relationships). Some own hardware for latency-critical workloads.

**Defensibility mechanisms.**
- Serving efficiency (proprietary kernels, speculative decoding, quantisation stacks, continuous batching)
- Model coverage breadth (open-weight support: Llama, Mistral, DeepSeek, Qwen, GLM, Gemma)
- Enterprise integrations (SDKs, VPCs)
- Fine-tuning + serving flywheel

**Exemplars.** Baseten (~$5B), Fireworks AI ($4B), Together AI ($7.5B), Modal ($2.5B), Fal ($4.5B), Groq (ASICs). Deschapell's "fabless winners" cohort in the April 2026 Substack.

**Vulnerability profile.** Open-source inference engines (vLLM, SGLang, TensorRT-LLM) commoditise the software layer; edge/local inference (Gemma 4 on iPhone) erodes low-end demand; direct enterprise self-deployment of open-weight models (GLM 5.2 dynamic) bypasses the API layer entirely.

---

### 6. Sovereign / Regulated Cloud

**Definition.** GPU compute operator positioned around jurisdictional / regulatory differentiation. Owns DC and compute in-region, meets sovereignty and compliance requirements as first-class product features.

**Capital posture.** Asset-heavy, often part-financed by government (national AI initiatives, EU IPCEI funding, sovereign wealth funds).

**Revenue model.** Multi-year enterprise contracts with regulated buyers (finance, defence, healthcare, public sector); often mixed with commercial cloud.

**Supply commitment structure.** Direct silicon procurement in-region; DC leases with regional operators; compliance certifications baked in from day one.

**Defensibility mechanisms.**
- Regulatory moat (jurisdictional data residency, compliance certifications, EU Data Act, GAIA-X alignment)
- Government / sovereign backing (cost-of-capital advantage relative to pure-commercial neoclouds)
- Locational advantages (Nordic hydro, French nuclear — lower Scope 2 emissions)
- Enterprise sales motion built for regulated buyers

**Exemplars.** Nebius (EU / infrastructure play), Hetzner Cloud (Germany, EU-focused), OVHcloud (France), CoreWeave-scale sovereign initiatives (Stargate UAE, national AI clouds in KSA, UK compute programme). Nebius sits between Neocloud and this archetype.

**Vulnerability profile.** Political / geopolitical shifts change the regulatory tailwind; performance gap to hyperscalers on latency and ecosystem breadth; enterprise workloads increasingly want hybrid (sovereign + hyperscaler burst) — pure sovereign may be too narrow.

---

## Variants noted but not scored separately

| Variant | Sits within | Notes |
|---|---|---|
| Take-or-pay platform | Aggregator | industry analyst written exchange C9 spectrum end; maturity transformation risk. Some Aggregators evolve into this. |
| Storage-adjacent compute | (dropped) | sponsor-specific; not generalisable |
| DePIN | (excluded) | Enterprise-incompatible; retained as market context |
| Physical AI / robotics cloud | Neocloud (Sovereign in EU) | Nebius 2028 Missouri facility; medium-term emerging |
| Hyperscaler custom-silicon programme | Hyperscaler | TPU / Trainium / MTIA — variant on Hyperscaler, not separate archetype |
| Graduated Aggregator | (Aggregator → Neocloud transition) | FluidStack trajectory; framework flags conditions triggering the graduation |

---

## ClusterMAX tier tables (retained data — from `icn_positioning_baseline.md` §3)

Included here since the user retained these as relevant data even after the pivot. Use as archetype exemplars in Ch 6 / Ch 7 illustrations. New ClusterMAX report expected in the coming months; the update playbook (D1) is designed to auto-refresh these tables.

### Hyperscalers

| Provider | ClusterMAX | Differentiator |
|---|---|---|
| AWS | Gold | Ecosystem breadth, SageMaker, P6/B200 instances |
| Google Cloud | Gold | AI Hypercomputer, TPU v7p, Vertex AI |
| Azure | Silver | OpenAI partnership, enterprise base |
| OCI | Gold | RDMA networking, aggressive pricing, 131K GPU clusters |

### Neoclouds

| Provider | ClusterMAX | Differentiator |
|---|---|---|
| CoreWeave | Platinum | SUNK, 20%+ MFU, $66.8B backlog |
| Lambda Labs | Gold | Developer DX, 1-Click Clusters, transparent pricing |
| Nebius | Silver | InfiniBand-first, European focus, $4.3B financing |
| Voltage Park | NR | Non-profit, long-term reserved, cost-first |

### Orchestrators

| Provider | ClusterMAX | Differentiator |
|---|---|---|
| Run:ai (NVIDIA) | Gold | GPU pooling/slicing in K8s; NVIDIA integration |
| Together AI | Gold | Together Kernel, data transformation |
| Anyscale | Silver | Ray, Global Resource Scheduler, multi-cloud |
| SkyPilot | Preferred | Open-source cross-cloud CLI |

### Aggregators

| Provider | ClusterMAX | Differentiator |
|---|---|---|
| Vast.ai | Gold | Largest P2P GPU marketplace |
| Foundry / Mithril | Silver | Institutional capacity search, enterprise portability |
| Shadeform | Silver | Unified API across 20+ providers |
| Salad | Silver | Consumer GPU network, batch/async |

---

## References

- `gpu_industry/strategy/icn_positioning_baseline.md` §2 (core archetypes + tier tables), §4 (emerging models)
- `04_empirical/gpu platform competitor mapping.csv` (20+ platform rows with feature-level detail)
- `04_empirical/interviews/2026-06-05_market-analyst.md` C9 (asset-light spectrum → Aggregator sub-positions)
- `04_empirical/interviews/2026-06-02_financing-exec.md` C2, C5 (Neocloud capital structure, consolidation thesis)
- `_context/analytical_framing.md` (three analogies, aggregator role, two-tier market — all consistent with this catalog)
- `sources/reports/clustermax-2-0.md` (SemiAnalysis tier definitions)
