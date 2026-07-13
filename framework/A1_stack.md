# A1 — GPU Compute Stack Decomposition (10 layers)

**Status:** Refactored 2026-07-05 (v2 — added upstream layers L-2 energy and L-1a/L-1b silicon design/fabrication split; renumbered nothing above L1). Source: `gpu_industry/strategy/icn_positioning_baseline.md` §2 plus the strategy value-chain master analysis, extended with explicit upstream layers per J. review.

Ten layers. The upstream layers (L-2 energy, L-1a silicon design, L-1b silicon fabrication) capture forces that were previously collapsed into L-1 or absorbed into L1. Each archetype's stack coverage vector references these ten layers. Each trend's effect is scored per layer.

---

## Layer definitions and technical examples

| Layer | Name | What it produces | Who buys from it | Canonical incumbents | Primary defensibility mechanism |
|---|---|---|---|---|---|
| **L-2** | Energy generation + grid | Wholesale electric power, PPAs, grid interconnect capacity, transmission | Data-centre operators, hyperscalers, sovereign clouds, national grid operators | Utility operators (Vistra, NextEra, EDF, Vattenfall); IPPs (Talen Energy); nuclear operators (Constellation, EDF); hydro operators (Statkraft); grid transmission (National Grid); nuclear SMR startups (Oklo, X-energy) | Grid interconnect queue position; PPA duration and cost; siting rights (proximity to hydroelectric, nuclear baseload); regulatory approvals; carbon intensity of the mix |
| **L-1a** | Silicon design (fabless) | GPU/ASIC architecture specifications, RTL, verification kits, developer toolchains, driver stacks | Foundries (for fabrication), hyperscalers (for co-design), OEMs (for packaging) | NVIDIA, AMD, Google (TPU), Amazon (Trainium/Inferentia), Microsoft (Maia), Meta (MTIA), Broadcom (co-design partner), Cerebras, Groq, Tenstorrent, Etched | Proprietary architecture IP; developer ecosystem depth (CUDA is the canonical case); interconnect topology patents (NVLink, UALink); talent concentration in chip design |
| **L-1b** | Silicon fabrication (foundry) | Manufactured wafers, packaged chips, HBM stacks, advanced packaging (CoWoS, EUV lithography output) | Fabless designers (NVIDIA, AMD, hyperscaler custom-silicon programmes) | TSMC (dominant on leading-edge nodes); Samsung Foundry (memory + logic); Intel Foundry Services; SMIC (China); HBM producers: SK Hynix, Samsung, Micron; packaging: Amkor, ASE | Access to advanced nodes (2nm and below); EUV lithography capacity (ASML monopoly); HBM allocation; capex intensity (billions per fab); geopolitical concentration in Taiwan |
| **L1** | Physical Data Center | Buildings, power distribution, cooling infrastructure, racks, network backhaul | Cloud operators, colocation tenants, sovereign programmes | Equinix (colo), Digital Realty; hyperscaler-owned campuses (AWS, Google, Microsoft); neocloud-owned (CoreWeave, Nebius, FluidStack); sovereign national programmes | Real estate + zoning; power density per rack; cooling capacity (liquid-cooling readiness); network fabric backhaul; siting relative to L-2 grid access |
| **L2** | Cloud Compute + Networking | Bare-metal GPU nodes, virtualised instances, InfiniBand / RoCE fabrics, storage adjacency, provisioning primitives | Neoclouds, orchestrators, direct enterprise buyers | AWS EC2 P/G/UltraServer instances; Google Cloud A3 / TPU pods; Azure ND-series; CoreWeave; Lambda Labs; Nebius; FluidStack; Voltage Park | MFU (Model FLOP Utilisation); interconnect topology (non-blocking IB); single-tenant isolation; provisioning speed |
| **L3** | Orchestration + Resource Management | Kubernetes GPU scheduling, Slurm, MIG slicing, cluster autoscaling, hybrid orchestrators | Neoclouds, enterprises running training | Kubernetes (with GPU operator); Slurm; CoreWeave SUNK (Slurm-on-Kubernetes); Nebius Soperator; Run:ai (NVIDIA-owned); SkyPilot; Anyscale Ray | Scheduler efficiency (Pollux, Gandiva-style workload-aware allocation); integration depth; hypervisor-tax elimination |
| **L4** | Distributed Frameworks + Aggregation | PyTorch/JAX runtimes, cross-provider marketplaces, unified API routing, spot markets, resale mechanisms | Developers, AI startups, price-sensitive enterprise workloads | PyTorch (Meta), JAX (Google); Vast.ai (P2P marketplace); Shadeform (unified API); SF Compute (forward market); Foundry / Mithril (institutional); io.net (DePIN) | Supply breadth; price transparency; routing intelligence; matching heterogeneous supply to heterogeneous demand |
| **L5** | Model-as-a-Service | Fine-tuning platforms, inference endpoints, token APIs, serving engines (vLLM, TensorRT-LLM, SGLang) | Enterprise developers, application builders | OpenAI API; Anthropic API; Google Vertex AI; AWS Bedrock; Azure OpenAI; Baseten; Fireworks AI; Together AI; Modal; Fal; Groq; Cerebras Inference | Serving efficiency (tokens/watt); model coverage; latency SLA; endpoint reliability; fine-tune-and-serve flywheel |
| **L6** | Middleware + DePIN | Cross-cloud routing, decentralised compute, agentic middleware, memory tiering, tool orchestration | Agentic applications, multi-cloud enterprises | LangChain / LlamaIndex (framework layer); vector DBs (Pinecone, Weaviate); DePIN: io.net, Akash, Salad, Spheron; agentic middleware: Tensormesh, LMCache | Cross-provider abstraction; agentic-workload primitives; memory-tiering intelligence; workload-aware routing |
| **L7** | End-User Applications | SaaS AI products, enterprise tools, vertical applications, agentic workflows | End users (consumer + enterprise) | ChatGPT, Claude.ai, Gemini apps; enterprise agents (Cursor, Cognition, Elicit); vertical SaaS (Harvey, Hippocratic AI); consumer apps (Perplexity, Character.AI) | Product experience; workflow lock-in; data feedback loops; brand; enterprise integrations |

---

## Interface points (where one layer buys from the layer below)

- **L-2 → L1**: power purchase agreements (PPAs), grid connection contracts, on-site generation (batteries, backup)
- **L-1a → L-1b**: wafer fabrication contracts; foundry allocation (TSMC 5nm/3nm capacity is the current binding scarcity)
- **L-1b → L1/L2**: silicon procurement contracts (NCP-style relationships with NVIDIA; direct with foundries for hyperscaler custom silicon); 2-5 year offtake commitments; look-through credit underwriting
- **L1 → L2**: bare-metal server offtake contracts; power-per-rack tariffs
- **L2 → L3**: node-hours (or reserved capacity)
- **L3 → L4**: exposed compute primitives (jobs, pods, allocations)
- **L4 → L5**: routed compute capacity, spot/reserved instances
- **L5 → L6**: inference APIs, fine-tuning endpoints
- **L6 → L7**: agent runtimes, RAG pipelines, multi-cloud abstractions

The **operator/software divergence** (Deschapell TSMC-moment thesis; `analytical_framing.md`) is a bet that L1–L2 (operator side) and L3–L5 (software/routing/serving side) become durably separate businesses run by different firms. The **fabless/foundry semiconductor analogy** now maps directly onto the L-1a/L-1b split: NVIDIA (fabless) and TSMC (foundry) are the canonical instances, and hyperscaler custom silicon programmes (Google TPU, AWS Trainium) are exclusively fabless plays that outsource to TSMC or Samsung.

---

## Conventions

- **Coverage** is a P (primary) / S (secondary) / — (none) assignment per archetype per layer, converted to numeric weight 1.00 / 0.50 / 0.15 respectively.
- **"Primary"** = archetype must own or deeply control this layer to deliver its value proposition.
- **"Secondary"** = archetype touches this layer via partnership or standardised interface.
- **"None"** = archetype does not participate directly; the 0.15 residual weight acknowledges that trends at non-covered layers still shift entry cost / substitution pressure.
- Multiple archetypes can cover the same layer. The framework's job is to distinguish who captures value at each layer under which trend conditions.
- Layer indexing is not consecutive integers (L-2, L-1a, L-1b, L1, L2, ...L7). This preserves numerical continuity for the "core stack" L1..L7 while making the upstream layers explicit as prefixed inserts. Scoring scripts iterate over the ordered list, not the numeric label.

---

## Excluded from scoring

Two things sit outside the stack decomposition:

1. **DePIN networks** (io.net, Akash, Salad, Spheron) — excluded from archetype scoring because the framework focuses on enterprise-facing business models. DePIN is consumer/prosumer supply-side and does not clear the B2B feasibility gates. Retained in the L6 layer table above as market context; not an archetype.
2. **Orbital compute** (Starcloud, DC-in-space, SpaceX Starship-enabled orbital data centres) — excluded per 2026-07-05 scoping decision. Orbital compute is genuinely emerging but has not achieved commercial recognition at scale, and the framework is delimited to terrestrial deployments. See Ch 5 §5.6 for the scoping rationale.
3. **Storage-adjacent compute** as a stack-agnostic overlay — dropped 2026-07-03. Was case-study specific; not generalisable.

---

## Relationship to the appendix

This file is the canonical reference for the stack decomposition. The thesis appendix should include a condensed version of this table (with the same layer definitions and one representative incumbent per layer) plus one paragraph of context per layer. That gives a reader who is unfamiliar with the industry enough to read the framework results without needing to hold the ten layers in memory.

---

## References

- `gpu_industry/strategy/icn_positioning_baseline.md` §2 (source decomposition for L-1..L7)
- `gpu_industry/strategy_value_chain_master.html` (upstream L-2 and L-1a/L-1b breakouts)
- `sources/reports/clustermax-2-0.md` (SemiAnalysis ClusterMAX tier definitions inform L1--L4 dimension weights)
- `latex/chapters/03_background.tex` §3.1.1 (canonical thesis-side reference)
