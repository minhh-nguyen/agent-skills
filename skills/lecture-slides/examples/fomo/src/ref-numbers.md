---
kind: page
section: Reference
course: FOMO
lecture: 01–07
topic: Numbers to know
title: Numbers and formulas to know
subtitle: Every latency, bandwidth, size and formula the seven decks give, on one page, each with its slide.
out: reference/numbers.html
---

## 1. Latency ladder

| Where | Latency |
| --- | --- |
| Register | 1 cycle |
| L1 | ~4 cycles |
| L2 | ~10 cycles |
| L3 / LLC | ~30–60 cycles |
| DRAM | ~100–200 cycles, ~60 ns |
| Local DRAM (NUMA slide) | ~80 ns |
| Remote DRAM (other socket) | ~160 ns |
| NVMe SSD | <10 µs |
| SSD (generic) | 10–100s of µs |
| HDD | 2–10 ms |

[[L01 pp.6, 19, 22, 30]] [[L03 p.14]]

## 2. Coordination costs

| Mechanism | Cost |
| --- | --- |
| ILP, SIMD | 0 cycles |
| Uncontended lock (futex, user space) | ~20 ns |
| Cross-socket cache line | ~100–300 ns |
| Contended lock, context switch | ~1–10 µs |
| Network RPC | ~50–1000 µs |
| CPU thread scheduling | 1–5 µs |
| GPU thread scheduling | <20 ns |
| Kernel call / PCIe transfer | ≅ 10s of µs |

[[L06 p.6]] [[L07 pp.11, 41]]

## 3. Capacities and units

| Item | Value |
| --- | --- |
| Registers | 16 × 8 B |
| L1 / L2 / L3 | 32 KB each (I, D) / 256 KB / 10s of MB |
| Cache line | 64 B (GPU: 128 B) |
| Page | 4 KB default; huge pages MBs or 1 GB |
| File-system block | 4 KB typical, 512 B minimum |
| Warp | 32 threads |

[[L01 pp.7, 10, 48]] [[L02 pp.21, 29]] [[L07 pp.19, 34]]

## 4. Bandwidth

| Link or device | Bandwidth |
| --- | --- |
| HDD | 100s of MB/s |
| SSD | several GB/s |
| PCIe 4.0 / 5.0 / 6.0 ×4 | ≈7 / 14 / 32 GB/s |
| PCIe 5 / PCIe 6 x16 | 63 / 256 GB/s |
| DDR3 / DDR4 DIMM | 12–15 / 12–25 GB/s |
| Local / remote memory | 60–90 / 20–30 GB/s |
| CPU memory per socket | ≈0.5 TB/s |
| GPU HBM | 0.9 (V100) → 8 TB/s (B200); 3.35–20 TB/s range |
| NVLink (Hopper) | 900 GB/s per GPU |
| NVLink-C2C | 900 GB/s → 1.8 TB/s |

[[L01 pp.19, 22, 30]] [[L02 p.12]] [[L03 p.15]] [[L07 pp.8–10, 36–37, 41]]

## 5. IOPS and queues

| Item | Value |
| --- | --- |
| HDD | ~100–200 IOPS |
| NVMe SSD | 100 Ks to millions of IOPS |
| AHCI/SATA | 1 queue × 32 commands |
| NVMe | 64 K queues × 64 K commands |

[[L01 pp.27, 29]]

## 6. Rules of thumb

| Rule | Value |
| --- | --- |
| Remote vs local latency | 1:2 |
| Local vs remote bandwidth | 2:1 to 3:1 |
| Cross-die cache-line transfer | >2x on-die |
| CPU–GPU memory bandwidth gap | ≈7–40x for the GPU |
| DRAM too slow for SIMD peak | ~38x (2010), ~680x (2026) |

[[L03 pp.14–15, 22]] [[L05 p.52]] [[L07 p.10]]

## 7. Formulas

```math
HDD random:     n × (seek + rotation + transfer)
HDD sequential: (seek + rotation) + n × transfer
Little's Law:   queue depth = throughput × latency
Write amplification = physical writes / logical writes ≥ 1
DRAM latency = A + B + C + D + E + F
Amdahl:         Speedup = 1 / ((1 − p) + p/s)
SIMD lanes = register bits / element bits
dot product:    split_point = n − (n % 4)
GPU:            warps to hide latency = latency / 4 cycles
GPU:            warps per block = ceil(threads per block / 32)
```

[[L01 pp.21, 23, 30]] [[L02 p.14]] [[L06 p.8]] [[L05 pp.15, 43]] [[L07 pp.27–28]]
