# Ideation Memory

Last Updated: 2026-12-04
Total Cycles: 4

## Index

- Strong-model-labeled, cache-friendly demonstrations for cheap-model semantic operators | feasible | `### [Cycle 3] Strong-Model-Labeled, Cache-Friendly Demonstrations for Semantic Operators`
- Retrieve-then-select semantic joins (RAG over the database) | feasible | `### [Cycle 3] Retrieve-Then-Select Semantic Joins`
- Prompting strategy as a physical-operator choice in a cost-accuracy optimizer | feasible | `### [Cycle 3] Prompting Strategy as a Physical-Operator Choice`
- External-knowledge RAG for self-contained benchmark semantic operators | fundamental failure | `### External-knowledge RAG for self-contained semantic query benchmarks`
- Benchmark ground truth as few-shot demonstrations | fundamental failure | `### Benchmark ground truth as few-shot demonstrations`
- Per-row kNN-retrieved demonstrations as the main contribution | implementation-level prune | `### Per-row kNN-retrieved demonstrations as main contribution`
- This is the research for `AIDM` course with semantic database. It does not relate to other ideas about `data-movement`.

- Tier-Aware Fetch Planning Across Azure Blob Price Structures | selected by user | `### [Cycle 2] Tier-Aware Fetch Planning Across Azure Blob Price Structures`
- Column-Granular Storage Tiering + Local-Cache Break-Even | feasible | `### [Cycle 2] Column-Granular Storage Tiering + Local-Cache Break-Even`
- io_uring Guidelines Re-validated on Cloud Ephemeral NVMe (Azure L-series) | feasible-conditional | `### [Cycle 2] io_uring Guidelines Re-validated on Cloud Ephemeral NVMe (Azure L-series)`
- Telemetry-Driven Adaptive I/O-Path Controller for OLTP Storage Engines | selected by user for proposal expansion | `### Telemetry-Driven Adaptive I/O-Path Controller for OLTP Storage Engines`
- Minimal-Attack-Surface, Portable io_uring Storage Engines | feasible | `### Minimal-Attack-Surface, Portable io_uring Storage Engines`
- io_uring-Native Cloud WAL with Placement-Aware Batching | feasible | `### io_uring-Native Cloud WAL with Placement-Aware Batching`
- io_uring experiments on macOS host | fundamental failure | `### io_uring experiments on macOS host`
- Cross-cloud price comparison as main contribution | fundamental failure | `### Cross-cloud price comparison as main contribution`
- Learned column-tiering policy | implementation-level prune | `### Learned column-tiering policy`
- Request-priced compaction / write-side layout break-even for lakehouse tables | feasible | `### [Cycle 4] Request-Priced Compaction for Lakehouse Tables`
- Cross-probe byte-range sharing for agent query bursts on object storage | feasible | `### [Cycle 4] Cross-Probe Byte-Range Sharing for Agent Bursts`
- GPU data-movement playbook re-examined on unified-memory SoCs (Apple M-series) | feasible-conditional | `### [Cycle 4] Relational Operators on Unified-Memory SoCs`
- Token-efficient result serialization / result budgets for LLM data agents | implementation-level prune | `### Token-efficient result transfer to LLM agents`
- CXL / RDMA disaggregated-memory DB experiments on MacBook | fundamental failure (hardware) | `### CXL or RDMA experiments on MacBook`

## Feasible Directions

### [Cycle 3] Strong-Model-Labeled, Cache-Friendly Demonstrations for Semantic Operators - AIDM idea

- **Summary**: At query time a strong LLM labels a small sample; rows where the cheap LLM disagrees or is unsure become few-shot demonstrations in one fixed (prompt-cacheable) prefix, so the cheap model approaches strong-model quality at near-cheap cost without ground truth.
- **Why Promising**: SemBench reports few-shot prompts raise quality but cost input tokens; a static prefix turns that cost into cached tokens (10x cheaper on the course proxy). Active selection of ambiguous examples (APE 2024; inconsistency-driven sampling for EM 2026) targets decision boundaries.
- **Requirements**: Course API proxy (gpt-6-luna / gpt-6.1-sol), SemBench Movie/Animals/MMQA/E-Comm at small scale factor, prompt-cache hit check via usage.prompt_tokens_details.cached_tokens.
- **Validation Plan**: Per query compare luna zero-shot, luna+random demos, luna+boundary demos, sol zero-shot on F1 and $; ablate k, static vs per-row demos, text vs image demos; 3+ runs for variance.
- **Evidence**: Cycle 3 ELO winner, 1531 (N7 F8 R9 C8). Details: `~/.claude/research-report/direction-summary-fewshot-rag-semantic-operators-2026-11-27.md`.
- **Status**: feasible (awaiting user selection)
- **Related Entries**: Retrieve-Then-Select Semantic Joins; Prompting Strategy as a Physical-Operator Choice
- **Retrieval Tags**: few-shot, in-context learning, demonstration selection, prompt caching, model cascade, semantic operators, SemBench, LLM query processing
- **Date Added**: 2026-11-27
- **Last Updated**: 2026-11-27

### [Cycle 3] Retrieve-Then-Select Semantic Joins - AIDM idea

- **Summary**: Replace |L|x|R| pairwise LLM join calls with embedding retrieval of top-k candidates per left row plus one "select the match or none" LLM call; k tuned for recall on a strong-model-labeled sample.
- **Why Promising**: Match, Compare, or Select? (2024) shows selecting among candidates often beats pairwise matching; joins dominate semantic query cost.
- **Requirements**: Text embeddings; captions or local CLIP for image sides (proxy embeddings are text-only).
- **Validation Plan**: MMQA q2a/q7 and E-Comm joins: calls, $, recall/F1 vs nested-loop join across k.
- **Evidence**: Cycle 3 ELO rank 2, 1500 (N6 F8 R9 C8). Threats: LOTUS sim-join, DASE, Trummer block join.
- **Status**: feasible
- **Retrieval Tags**: semantic join, entity matching, retrieval, blocking, cross-modal join, RAG
- **Date Added**: 2026-11-27
- **Last Updated**: 2026-11-27

### [Cycle 3] Prompting Strategy as a Physical-Operator Choice - AIDM idea

- **Summary**: Treat {cheap zero-shot, cheap + k demos, strong zero-shot} as alternative physical implementations of a semantic operator; choose per operator on the cost-accuracy frontier using sample estimates.
- **Why Promising**: Directly yields Pareto plots; extends Abacus-style optimizers with a prompting dimension.
- **Requirements**: Same as cycle 3 D1, plus a small optimizer over per-operator configurations.
- **Evidence**: Cycle 3 ELO rank 3, 1469 (N6 F7 R8 C7). Threats: Abacus, Stretto, DSPy/MIPRO; sample noise (IBM run-to-run variance study 2026).
- **Status**: feasible
- **Retrieval Tags**: cost-based optimization, Pareto frontier, physical operators, few-shot, model routing
- **Date Added**: 2026-11-27
- **Last Updated**: 2026-11-27

### [Cycle 2] Tier-Aware Fetch Planning Across Azure Blob Price Structures

- **Summary**: Extends RQ1 (price/concurrency-aware coalescing for Parquet scans) — validate one cost model c_req·R + c_byte·Y + λ·T against 5 real price structures in one provider (Azure Premium/Hot/Cool/Cold/HNS + egress). Predicts the optimal gap ranges ~6 KiB→7.7 MiB while the latency-only L·B rule (DuckDB v2.0, Arrow) gives ~1.5 MiB everywhere.
- **Why Promising**: Runs fully on Mac (GET/bytes/$ deterministic from logs); Azure trial only for cheap calibration; single-provider multi-tier design removes cross-cloud confounds; Azure prices verified via prices.azure.com 2026-11-26.
- **Requirements**: moto/Garage + delay proxy, DuckDB v2.0.1, PyArrow, one Azure storage account (4 tiers) + Premium account, small in-region Linux VM for TTFB calibration.
- **Validation Plan**: Mac sweep σ × clustering × TTFB × N × gap; compute $ per tier; measure per-tier TTFB/BW on Azure; check measured-optimal g vs predicted g*; verify HNS read billing granularity (per-4MiB? unverified).
- **Evidence**: Cycle 2 ELO winner, 1531 (N7 F9 R9 C9). Details: `~/.claude/research-report/direction-summary-2026-11-26-mac-azure.md`.
- **Status**: selected by user (2026-11-27); reading list at `~/.claude/research-report/idea1-reading-list.md`; next = Step 7 proposal
- **Related Entries**: RQ1 remote fetch planning (repo report); Column-Granular Tiering
- **Retrieval Tags**: object storage, range GET coalescing, Parquet, Azure Blob tiers, request pricing, MacBook-feasible
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### [Cycle 2] Column-Granular Storage Tiering + Local-Cache Break-Even

- **Summary**: Store hot vs cold Parquet column chunks as separate blobs on different tiers (Hot vs Cool/Cold) plus optional local cache; closed-form per-column break-even extending the cloud five-minute rule to tier choice.
- **Why Promising**: Column-level tiering for analytics not found in search; Mac-feasible via trace-driven simulator.
- **Requirements**: query traces (TPC-H/DS, ClickBench), simulator, small Azure lifecycle validation.
- **Validation Plan**: simulate storage+op+retrieval $ vs latency per policy; validate on Azure small scale.
- **Evidence**: Cycle 2 ELO rank 2, 1500 (N8 F7 R7 C6). Threats: Five-Minute Rule for Data Analytics in the Cloud (2026); Cache Replacement in Direct-Access Cloud OLAP (arXiv 2611.33977).
- **Status**: feasible
- **Retrieval Tags**: storage tiering, column chunks, five-minute rule, caching, Azure Cool/Cold
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### [Cycle 2] io_uring Guidelines Re-validated on Cloud Ephemeral NVMe (Azure L-series)

- **Summary**: Re-test Jasny et al. (PVLDB 19) io_uring guidelines on virtualised Azure local NVMe; derive cloud corrections; revives cycle-1 adaptive controller on real Linux NVMe.
- **Why Promising**: Only route to credible io_uring numbers without bare metal.
- **Requirements**: L-series VM (free-trial vCPU quota/SKU availability unverified — likely blocker), liburing.
- **Evidence**: Cycle 2 ELO rank 3, 1469 (N6 F5 R8 C7).
- **Status**: feasible-conditional (needs quota check)
- **Retrieval Tags**: io_uring, Azure Lsv3, ephemeral NVMe, reproducibility
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### Telemetry-Driven Adaptive I/O-Path Controller for OLTP Storage Engines

- **Summary**: Runtime controller that routes each storage-engine I/O (sync pread/pwrite, io_uring buffered, io_uring+O_DIRECT) per request class using live completion-latency/queue-depth telemetry instead of a static hand-picked policy.
- **Why Promising**: Highest relevance (targets a gap Oracle's own production io_uring integration paper documents but leaves unsolved — sync reads, the dominant OLTP I/O, see no io_uring benefit) and highest feasibility (software-only policy layer, no exotic hardware).
- **Requirements**: An open storage engine to instrument (LeanStore/Umbra-class or a Postgres io_uring build), eBPF/uringscope-style telemetry hooks, TPC-C/TPC-H-class benchmarks, mixed on-prem + cloud block-storage test environments.
- **Validation Plan**: (1) Reproduce the Oracle paper's finding that sync reads don't benefit from io_uring on a target engine; (2) instrument per-path completion latency; (3) build a simple hysteresis-based router; (4) compare against the static hybrid baseline and against an oracle (offline-optimal) policy.
- **Evidence**: Research-ideation cycle 2026-11-26; ELO tournament winner, Elo 1531 (Novelty 7, Feasibility 8, Relevance 9, Clarity 8). User selected this direction (Idea 1) for full proposal expansion.
- **Status**: selected by user for proposal expansion (2026-11-26); proposal write-up (Step 7) deferred by user to a later session
- **Related Entries**: Minimal-Attack-Surface, Portable io_uring Storage Engines; io_uring-Native Cloud WAL with Placement-Aware Batching
- **Retrieval Tags**: io_uring, adaptive I/O scheduling, OLTP storage engine, kernel write-back stalls, buffer manager, eBPF telemetry
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### Minimal-Attack-Surface, Portable io_uring Storage Engines

- **Summary**: Analyze a storage engine's actual io_uring call-site patterns to synthesize a minimal io_uring_restrictions()/BPF sandbox profile plus an xNVMe-style portability shim, reducing both io_uring's kernel attack surface and interface fragmentation as adoption barriers.
- **Why Promising**: Highest novelty — no DB-side paper addresses io_uring's security/adoption cost despite active OS-security research disclosing new io_uring kernel exploits.
- **Requirements**: Static/dynamic call-site analysis tooling, a target storage engine, io_uring_restrictions()/seccomp-BPF test harness, reproduction of at least one known io_uring CVE/exploit class for attack-surface measurement.
- **Validation Plan**: (1) Catalog the io_uring opcodes/features a real storage engine actually uses; (2) synthesize a minimal restriction profile; (3) measure attack-surface reduction against known vulnerability classes; (4) measure runtime overhead of the sandbox.
- **Evidence**: Research-ideation cycle 2026-11-26; ELO tournament rank 2, Elo 1501 (Novelty 9, Feasibility 8, Relevance 6, Clarity 8).
- **Status**: feasible
- **Related Entries**: Telemetry-Driven Adaptive I/O-Path Controller
- **Retrieval Tags**: io_uring security, attack surface reduction, io_uring_restrictions, xNVMe portability, DBMS adoption barriers
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### io_uring-Native Cloud WAL with Placement-Aware Batching

- **Summary**: Fuse quorum-replicated SSD-backed log nodes (BtrLog-style) with io_uring's own batching primitives (linked SQEs/multishot) to implement the greedy-pipelined optimal group-commit policy natively in the ring, attaching NVMe FDP placement hints per physical write burst.
- **Why Promising**: First combination of ring-native batching + FDP placement + quorum log replication; strong fit to the WAL/commit sub-focus of this cycle.
- **Requirements**: A quorum log-replication service (or BtrLog-like reference), io_uring linked-SQE/multishot support, FDP-capable NVMe hardware (specialized, harder to source) or an FDP emulator.
- **Validation Plan**: (1) Build/adapt a BtrLog-style log node with io_uring linked-SQE batching; (2) validate the greedy-pipelined policy's self-clocking claim holds when implemented ring-natively; (3) add FDP Reclaim-Unit hints and measure write-amplification change; (4) end-to-end OLTP commit-latency/throughput comparison.
- **Evidence**: Research-ideation cycle 2026-11-26; ELO tournament rank 3, Elo 1468 (Novelty 8, Feasibility 6, Relevance 8, Clarity 7).
- **Status**: feasible
- **Related Entries**: Telemetry-Driven Adaptive I/O-Path Controller
- **Retrieval Tags**: io_uring, write-ahead log, group commit, NVMe FDP, cloud OLTP, quorum replication
- **Date Added**: 2026-11-26
- **Last Updated**: 2026-11-26

### [Cycle 4] Request-Priced Compaction for Lakehouse Tables

- **Summary**: Write-side dual of the cycle 2 fetch planner. Compaction moves bytes once (GET+PUT+compute) to save requests on future reads; derive a closed-form break-even with c_req, c_byte, tier, early-deletion and target file size S*, and map where WAIR's stated assumption "S3 request costs are minor" fails (small files, Cool/Cold tiers, egress readers, merge-on-read delete files).
- **Why Promising**: WAIR (SIGMOD'26) models CPU time only; AutoComp weighs file count vs compute GB-hours; Smart Compaction (2608.08639) lists cloud-pricing cost-benefit as future work and shows compaction can slow full scans (0.45x). Reuses cycle 2 cost model; Mac-feasible, GET/PUT/bytes exact from logs.
- **Requirements**: pyiceberg, MinIO/moto, DuckDB, request logging; Azure tier prices (cycle 2); optional Azure TTFB calibration.
- **Validation Plan**: sweep write patterns x read workload (frequency, selectivity) x tier; compare measured-optimal compaction decision and S* with the model; baselines Iceberg defaults, AutoComp MOOP, WAIR-style CPU-only rule, Smart Compaction threshold, oracle grid.
- **Evidence**: Cycle 4 ELO winner, 1531 (N7 F9 R9 C9). Details: `~/.claude/research-report/direction-summary-data-movement-new-topics-2026-12-04.md`.
- **Status**: proposed (awaiting user selection)
- **Related Entries**: [Cycle 2] Tier-Aware Fetch Planning; Column-Granular Tiering
- **Retrieval Tags**: lakehouse, Iceberg, compaction, small files, request pricing, file size, break-even, MacBook-feasible
- **Date Added**: 2026-12-04
- **Last Updated**: 2026-12-04

### [Cycle 4] Cross-Probe Byte-Range Sharing for Agent Bursts

- **Summary**: LLM agents issue bursts of redundant exploratory queries (agent-first vision 2509.00997: distinct sub-plans <10-20% of all across 50 attempts). On Parquet in object storage this becomes repeated GETs; measure byte-range redundancy and test a burst-window range union + shared range cache, planned with the cycle 2 cost model.
- **Why Promising**: agent workloads are a fast-growing DB workload; object-store + $ framing of the redundancy is unmeasured (search found no paper); local LLM traces via MLX make it free on the Mac.
- **Requirements**: MLX + local coder model, BIRD databases exported to Parquet on MinIO, DuckDB, request logging.
- **Validation Plan**: GETs/bytes/$ per task vs per-query fetching and DuckDB's own cache; redundancy vs number of attempts.
- **Evidence**: Cycle 4 rank 2, ELO 1500 (N7 F6 R8 C7). Pivoted from token-efficient result transfer (crowded).
- **Status**: proposed
- **Related Entries**: [Cycle 2] Tier-Aware Fetch Planning
- **Retrieval Tags**: LLM agents, agentic speculation, shared scans, multi-query optimization, object storage, caching
- **Date Added**: 2026-12-04
- **Last Updated**: 2026-12-04

### [Cycle 4] Relational Operators on Unified-Memory SoCs

- **Summary**: GPU-DB data-movement work (ZipFlow, Vortex, tile decompression, SYCLDB) assumes PCIe is the bottleneck. On unified memory (Apple M-series) there is no transfer, but CPU and GPU share DRAM bandwidth; test when GPU or CPU+GPU decompress-filter-aggregate beats CPU-only DuckDB and whether compressing to save transfer still pays.
- **Why Promising**: runs on the user's M5; relational ops on Apple UMA appear unstudied (prior: libumsh 2610.13125 generic UMA, Liu et al. TPDS'22 Jetson, FusionML for LLM ops).
- **Requirements**: Metal kernels (C++/Swift), DuckDB baseline, bandwidth counters.
- **Validation Plan**: roofline with shared bandwidth vs measured speedups for 3 operators.
- **Evidence**: Cycle 4 rank 3, ELO 1469 (N5 F6 R6 C8). Risk: re-validation novelty; heavy kernel engineering.
- **Status**: proposed (conditional)
- **Retrieval Tags**: unified memory, Apple Silicon, Metal, GPU database, co-processing, compression
- **Date Added**: 2026-12-04
- **Last Updated**: 2026-12-04

### Seeds for a future cycle (not pursued this cycle — recorded, not scored)

- **GPU-resident analytical storage engines via GPU io_uring**: cross-domain transfer of the GPU-direct io_uring pattern from LLM KV-cache serving (Tutti, arXiv:2605.03375) into GPU-accelerated OLAP buffer pools. Not scored — judged less feasible/aligned for this cycle's storage-engine/WAL focus; worth a dedicated cycle if the user's next goal shifts toward GPU-accelerated analytics.
- **TEE/confidential-computing DBMS storage engines bridged by io_uring**: cross-domain transfer from Ringmaster (arXiv:2601.16448), which uses io_uring to let TrustZone TEEs access untrusted OS services asynchronously. Not scored — same reason as above.

## Unsuccessful Directions

### External-knowledge RAG for self-contained semantic query benchmarks

- **Failure type**: fundamental (task fit) — SemBench-style queries are answerable from the table/text/image itself; UQE notes RAG is not directly applicable to analytical tasks with aggregation, and Task Cascades found naive chunk RAG often fails on complex long-context tasks. Retrieval is useful only as candidate/demonstration retrieval inside the database.
- **Date**: 2026-11-27

### Benchmark ground truth as few-shot demonstrations

- **Failure type**: fundamental (validity) — using benchmark labels as demos leaks the answer and is unavailable for held-out queries; labels must come from a strong model or the user.
- **Date**: 2026-11-27

### Per-row kNN-retrieved demonstrations as main contribution

- **Failure type**: implementation-level prune — per-row demos change the prompt prefix and lose prompt caching; kNN/diversity demo selection is well studied (Revisiting Demonstration Selection 2024; IDS 2023; CoDR 2025). Keep only as an ablation.
- **Date**: 2026-11-27

### io_uring experiments on macOS host

- **Failure type**: fundamental (hardware/OS) — XNU has no io_uring; POSIX AIO = 4 kernel threads doing sync reads; Linux VM disks = virtio over APFS RAW image. Cycle-1 io_uring directions are NOT Mac-feasible; need Linux NVMe (cloud VM or bare metal).
- **Date**: 2026-11-26

### Cross-cloud price comparison as main contribution

- **Failure type**: fundamental (novelty/confounds) — differing networks confound timing; price comparison alone not research.
- **Date**: 2026-11-26

### Learned column-tiering policy

- **Failure type**: implementation-level prune — crowded learned-cache space; keep closed-form rule instead.
- **Date**: 2026-11-26

### Token-efficient result transfer to LLM agents

- **Failure type**: implementation-level prune (crowded) — result-size budgeting for agentic text-to-SQL is done by BAP-SQL (2608.02876); token-efficient tabular formats by ONTO, JTON, Notation Matters, TABVERSE (2026). Revisit only with a data-system mechanism none of these cover.
- **Date**: 2026-12-04

### CXL or RDMA experiments on MacBook

- **Failure type**: fundamental (hardware) — no CXL memory or RDMA NIC on a MacBook; disaggregated-memory DB work (REMOP, xTier, DDR-CXL indexing) needs server hardware. Same class as io_uring on macOS.
- **Date**: 2026-12-04

## Archive

_Nothing archived yet._
