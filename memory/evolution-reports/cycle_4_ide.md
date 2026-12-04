# Evolution report — cycle 4, IDE (2026-12-04)

Trigger: research-ideation tournament on "new research topics for data movement in databases".
Source: `~/.claude/research-report/direction-summary-data-movement-new-topics-2026-12-04.md`.

## Added (feasible)

- Request-priced compaction for lakehouse tables (ELO 1531). Evidence: WAIR (SIGMOD'26) explicitly
  assumes S3 request costs are minor; AutoComp and Smart Compaction lack request/byte pricing.
- Cross-probe byte-range sharing for agent bursts on object storage (ELO 1500).
- Relational operators on unified-memory SoCs (ELO 1469, conditional).

## Added (unsuccessful)

- Token-efficient result transfer to LLM agents: implementation-level prune (crowded).
- CXL/RDMA experiments on MacBook: fundamental (hardware).

## Unchanged

- [Cycle 2] Tier-Aware Fetch Planning stays "selected by user". The cycle 4 winner is its
  write-side companion, not a replacement.

## Expected impact

Future data-movement cycles can extend the cycle 2 cost model to write-side decisions, and they
should skip agent result-format and CXL directions while working on a Mac.
