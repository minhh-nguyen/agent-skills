---
kind: page
section: Practice lessons
course: FOMO
lecture: 01
topic: Storage I/O math
title: How long does the read take?
subtitle: One win: estimate any HDD or SSD read in under a minute — seeks, transfers, queue depth and the software path.
win: You can compute random vs sequential HDD time, the IOPS and bandwidth of an SSD at a given queue depth, and say which part of the stack is the bottleneck.
out: lessons/0008-storage-io-math.html
---

## 1. The HDD formula

Every HDD access pays a = seek time + rotational delay, then a transfer time per block [[L01 pp.20–21]].

```math
random:     n × (a + t_transfer)
sequential: a + n × t_transfer
```

[[L01 p.21]]

```steps
Step 1: 6 ms seek, 4 ms rotation, 0.1 ms per 4 KB block. What is a? | a = 6 + 4 = 10 ms [[L01 p.20]].
Step 2: 100 random blocks? | 100 × 10.1 = 1 010 ms [[L01 p.21]].
Step 3: 100 sequential blocks? | 10 + 100 × 0.1 = 20 ms [[L01 p.21]].
Key: Random reads pay a every time; sequential reads pay it once.
```

**Common trap.** The transfer time of 4 KB (<1 ms) is tiny; seek and rotation (ms each) dominate a random read [[L01 p.20]].

## 2. IOPS, bandwidth and Little's Law

```math
bandwidth = IOPS × request size        queue depth = IOPS × latency
```

[[L01 p.30]]

```steps
Step 1: An NVMe SSD has 10 µs latency. IOPS at queue depth 1? | 1 / 10 µs = 100 000 IOPS [[L01 p.30]].
Step 2: Bandwidth with 4 KB requests? | 100 000 × 4 KB = 400 MB/s [[L01 p.30]].
Step 3: Queue depth for 1 M IOPS? | 10⁶ × 10⁻⁵ = 10 [[L01 p.30]].
Key: An SSD needs many requests in flight; one synchronous read() at a time wastes it.
```

**Common trap.** IOPS are spread across channels, so in practice you need a larger queue depth than Little's Law alone gives [[L01 p.30]].

## 3. Where the time goes

| Path | Typical cost |
| --- | --- |
| NVMe device | ~10 µs |
| syscall + interrupt kernel path | as much or more |
| HDD access | 2–10 ms |

[[L01 pp.19, 31]]

With a device at ~10 µs, the OS path can cost as much as the device, so async APIs (io_uring) or user-space drivers (SPDK) pay off; for an HDD, synchronous POSIX I/O is fine [[L01 pp.31–32]].

## 4. Formats change the bytes

CSV parses at 10s of MB/s and cannot be parallelized easily; Parquet parses at >100s of MB/s per core and allows column access [[L01 pp.56–57]].
Reading fewer bytes often beats a faster device: projection pushdown of a 4 B column from 64 B tuples cuts I/O 16x [[L06 p.17]].

## 5. Exercises

```calc
Q: 50 random 4 KB reads on an HDD with a = 8 ms and 0.1 ms transfer. Total time in ms?
S: 50 × 8.1 = **405 ms** [[L01 p.21]].
N: 405 | 1

Q: The same 50 reads, sequential. Total time in ms?
S: 8 + 50 × 0.1 = **13 ms** [[L01 p.21]].
N: 13 | 0.1

Q: An HDD does 200 IOPS of 4 KB random reads. Bandwidth in KB/s?
S: 200 × 4 = **800 KB/s** [[L01 p.27]].
N: 800 | 1

Q: An SSD has 20 µs latency. IOPS at queue depth 1?
S: 1 / 20 µs = **50 000** IOPS [[L01 p.30]].
N: 50000 | 100

Q: Queue depth for 2 M IOPS at 20 µs?
S: 2·10⁶ × 2·10⁻⁵ = **40** [[L01 p.30]].
N: 40 | 0

Q: 100 MB read sequentially at PCIe 5.0 x4 (≈14 GB/s). Time in ms?
S: 100 / 14 000 s ≈ **7.1 ms** [[L01 p.30]].
N: 7.1 | 0.2

Q: 100 MB on an HDD at an assumed 100 MB/s, sequential, one initial a = 10 ms. Time in ms?
S: 10 + 1 000 = **1 010 ms**; the seek barely matters for one long sequential read [[L01 pp.19, 21]].
N: 1010 | 5

Q: A 1 GB CSV parsed at 50 MB/s. Parse time in s?
S: 1 000 / 50 = **20 s**, slower than reading it from an HDD at an assumed 150 MB/s (≈6.7 s) [[L01 p.56]].
N: 20 | 0.1

Q: Logical writes 4 TB/day, write amplification 1.5, SSD rated 1 200 TB written. Days of life?
S: 4 × 1.5 = 6 TB/day ⇒ 1 200 / 6 = **200 days** [[L01 p.23]].
N: 200 | 0

Q: Projection pushdown reads a 8 B column from 64 B rows. By what factor does I/O drop?
S: 64 / 8 = **8x** [[L06 p.17]].
N: 8 | 0
```

## 6. Quick check

```mcq
Q: Your app reads 4 KB at a time with blocking read() from an NVMe SSD and gets 400 MB/s. What is the first fix?
- Keep many requests in flight with an async API
- Buy a bigger SSD
- Switch to SATA
A: 1
Why: Queue depth 1 at 10 µs gives ~400 MB/s; more outstanding requests reach the bandwidth [[L01 pp.30, 32]].

Q: Which access is cheapest per byte on an HDD?
- One long sequential read
- Many random 4 KB reads
- Alternating reads and writes
A: 1
Why: Sequential access pays seek and rotation once [[L01 p.21]].
```

Next: practice lesson 0009 · Lecture 01 notes · lesson 0001.
