---
kind: lesson
course: FOMO
lecture: 01
topic: Storage
deck: Storage
lesson: 0001
title: Storage, in 16 keywords
subtitle: Learn the keywords, then use them to estimate how long it takes to read data from an HDD or an SSD.
win: You can explain all 16 keywords in one sentence each, and use them to answer the exam question on Storage p.61 — reading 100 MB in 4 KB sequential pages on a SATA-II HDD vs. a PCIe 5 x4 SSD: how long, and why?
minutes: 30
cheat: l01-storage.html
next: 0002-memory-and-caches.html
next_title: Memory and caches
---

## 1 · Hierarchy

```keywords
hier | memory hierarchy | Registers → L1/L2/L3 → DRAM → SSD/HDD | Each level down is bigger, slower and cheaper: 1 cycle, ~4, ~10, ~30–60, then DRAM ~60 ns, then storage at µs–ms [[p.6]]. | The step from DRAM to storage is about 1000x slower. That step is what this lecture is about.
sw | software-managed | DRAM ↔ storage | Hardware moves data into the caches for you. Moving data between DRAM and storage is done by software: the OS or your program [[p.8]]. | Because software does this step, a data system can be designed to do it well or badly.
```

| Level | Latency | Capacity | Unit moved |
| --- | --- | --- | --- |
| Registers | 1 cycle | 16 x 8 B | 4–8 B word |
| L1 / L2 / L3 | ~4 / ~10 / ~30–60 cy | 32 KB / 256 KB / 10s MB | 64 B cache line |
| DRAM | ~100–200 cy (~60 ns) | GB–TB | 4 KB page |
| SSD / HDD | µs – ms | TBs | disk block(s) |

[[pp.6, 7, 10]]

```mcq
Q: Which data movement is managed by software rather than hardware?
- Moving lines between the L1, L2 and L3 caches
- Moving pages between DRAM and the disk
- Moving words between registers and the L1
A: 2
Why: Caches are hardware-managed; DRAM ↔ storage is done by the OS or the application [[p.8]].

Q: What is the unit moved between DRAM and the disk?
- A 64 B cache line
- A 4–8 B word
- A page of one or more disk blocks, typically 4 KB
A: 3
Why: Words move into registers and cache lines between caches; pages (typically 4 KB) move between memory and disk [[p.10]].

Q: Which level of the hierarchy is typically 32 KB per core?
- L1 (instruction and data each)
- L3 / LLC
- L2
A: 1
Why: L1-I and L1-D are 32 KB each; L2 is 256 KB; L3 is tens of MB [[p.7]].

Q: A system writes a log to survive crashes. Which access pattern matters most for that storage purpose?
- Random reads of small records
- Sequential writes and write bandwidth
- Coarse-grained data exchange between steps
A: 2
Why: For persistence (logging, checkpointing), access is sequential and write bandwidth is important [[p.16]].
```

```mcq
Q: Roughly how much slower is a DRAM access than an L1 hit?
- About 2–3 times slower
- About 1000 times slower
- About 25–50 times slower
A: 3
Why: L1 ≈ 4 cycles, DRAM ≈ 100–200 cycles, so about 25–50x [[p.6]].
```

## 2 · HDD: you pay for moving parts

```math
I/O time = seek + rotational delay + transfer
```

```keywords
seek | seek time | 1–20 ms | Time for the arm to move the head to the right track [[p.20]]. | This is the biggest cost, and it is mechanical.
rot | rotational delay | 0–10 ms | Waiting for the block you want to spin under the head [[p.20]]. | Seek plus rotational delay together are called `a`, the cost of reaching a block.
xfer | transfer time | <1 ms / 4 KB | The time to actually read or write the block's bytes [[p.20]]. | It is tiny compared with `a`.
seq | sequential vs random access | n·(a+t) vs a+n·t | `n random = n·(a + t)`, but `n sequential = a + n·t` [[p.21]]. | Random access pays `a` for every block; sequential pays it once. The same idea comes back with cache lines, prefetching and SIMD.
```

```mcq
Q: Why is sequential access so much faster than random access on an HDD?
- Seek and rotation are paid once, not for every block.
- The controller compresses runs of adjacent disk blocks.
- Sequential blocks are kept in the CPU's last-level cache.
A: 1
Why: After the first block, the head is already on the right track and the next block spins under it. Only the transfer time repeats [[p.21]].

Q: What is a cylinder on an HDD?
- The set of tracks with the same diameter on all platters
- The smallest fixed-size unit on a track
- The arm assembly that moves the heads
A: 1
Why: Tracks with the same diameter make a cylinder; tracks are made of blocks, and blocks of fixed-size sectors [[p.19]].

Q: Which latency and bandwidth range fits an HDD?
- 10–100s of µs, several GB/s
- 2–10 ms, 100s of MB/s
- <10 µs, ~14 GB/s
A: 2
Why: An HDD has 2–10 ms latency and 100s of MB/s; the SSD and NVMe figures are the others [[pp.19, 22, 30]].

Q: How many IOPS does a typical HDD deliver?
- Hundreds of thousands
- About 100–200
- Millions
A: 2
Why: An HDD does ~100–200 IOPS; a modern NVMe SSD does hundreds of thousands to millions [[p.27]].
```

```mcq
Q: For one random 4 KB read on an HDD, which cost dominates?
- Seek time plus rotational delay
- Transfer time of the 4 KB block
- Copying the block into the cache
A: 1
Why: a = seek (1–20 ms) + rotation (0–10 ms) dwarfs the <1 ms transfer [[p.20]].
```

## 3 · SSD: no moving parts, but new rules

```keywords
chan | channels | internal parallelism | An SSD is many flash chips behind a controller, connected in parallel channels. Latency is 10–100s of µs, bandwidth several GB/s [[p.22]]. | A single request keeps only one channel busy. Full bandwidth needs "10s or more" requests outstanding at once.
ebw | erase-before-write | | Flash cannot be overwritten in place. The erase unit is bigger than the write unit [[p.23]]. | Garbage collection and write amplification both come from this rule.
gc | garbage collection (GC) | | To free a block, the SSD copies the pages that are still valid somewhere else, then erases the block [[p.23]]. | GC causes extra writes and sudden latency spikes.
wa | write amplification | physical ÷ logical, ≥1 | Data physically written divided by data logically written, always at least 1 [[p.23]]. | A higher value means the SSD wears out faster.
ftl | FTL | flash translation layer | Firmware in the SSD that maps logical addresses to physical ones. It hides GC and wear leveling from the host [[p.24]]. | To the host, the SSD looks just like an HDD, but the host also can't see or control what it does.
zns | ZNS | zoned namespaces | The device is split into zones. Each zone is written sequentially and reset (erased) before it is rewritten [[p.38]]. | There is no GC inside a zone, so write amplification is close to 1 and latency is predictable. The host takes over the FTL's work.
```

```mcq
Q: An application logically writes 1 GB; the SSD physically writes 3 GB. What happened?
- The OS buffer cache wrote each page three separate times.
- NVMe split each write into three queue-pair submissions.
- Garbage collection relocated live data so blocks could be erased.
A: 3
Why: Write amplification = 3 GB ÷ 1 GB = 3. The extra writes came from GC copying still-valid pages before an erase [[p.23]].

Q: Why does an SSD need many outstanding requests (10s or more) to reach its bandwidth?
- Its flash chips must be erased before every read
- It has internal parallelism across channels
- Its seek time must be hidden
A: 2
Why: Interconnected flash chips work in parallel over channels, so several requests must be in flight [[p.22]].

Q: Where would a database best push a filter predicate to avoid moving unneeded data over PCIe?
- Into computational storage inside the device
- Into the buffer cache
- Into the NVMe doorbell register
A: 1
Why: Computational storage moves computation to the data, e.g. in-device filtering, so scans are pruned before crossing the bus [[p.39]].
```

```mcq
Q: Why can an SSD's latency spike unpredictably?
- The disk arm has to seek to a new track
- A write triggered garbage collection
- The OS buffer cache was flushed early
A: 2
Why: A request stuck behind GC sees a latency spike [[p.23]].
```

```mcq
Q: What does a ZNS SSD move from the device to the host?
- The PCIe link and its doorbells
- The error correction of each cell
- Part of the FTL's management work
A: 3
Why: With ZNS, FTL logic moves partly into the host (DBMS or file system) [[p.38]].
```

## 4 · Interface and software

```keywords
iops | IOPS | | I/O operations per second. An HDD manages ~100–200; an NVMe SSD hundreds of thousands to millions [[p.27]]. | With an SSD, the bottleneck moves from the device to the software stack.
nvme | NVMe queue pair | SQ + CQ, doorbell | A submission queue (SQ) plus a completion queue (CQ) in host memory, rung with a doorbell register. NVMe allows 64 K queues x 64 K commands, typically one queue pair per core, so no locks are needed. The old AHCI/SATA interface had 1 queue x 32 [[pp.27, 29]]. | Deep queues are what let NVMe keep all the SSD's channels busy.
little | Little's Law | L = λ·W | Queue depth = IOPS x latency. Slide example: 1 M IOPS x 10 µs = 10 [[p.30]]. | It tells you how many requests must be in flight to reach a target throughput.
async | io_uring / libaio / SPDK | kernel bypass | A syscall and an interrupt cost about as much as a ~10 µs device access. Two ways out: an async kernel API (io_uring with user-space buffers, or libaio), or bypassing the kernel entirely (SPDK: user-space driver, no file system) [[pp.31–32]]. | Plain synchronous POSIX `read()` is fine for an HDD, because the HDD has no internal parallelism to use anyway.
```

```mcq
Q: You want 2 M IOPS from an SSD with 10 µs latency. Minimum queue depth?
- 2 requests
- 20 requests
- 200 requests
A: 2
Why: 2·10⁶/s x 10·10⁻⁶ s = 20. In practice you need more, because the IOPS are spread over several channels [[p.30]].

Q: How many command queues does AHCI/SATA offer, with how many outstanding commands?
- 64 K queues of 64 K commands
- One queue per core
- 1 queue of 32 commands
A: 3
Why: AHCI was designed for slow mechanical disks: 1 queue, 32 commands; NVMe has 64 K x 64 K [[pp.27, 29]].

Q: What does CXL add compared with NVMe-oF?
- A network transport over TCP
- A cache-coherent interconnect over the PCIe PHY, e.g. for memory expanders
- A zoned interface for flash
A: 2
Why: CXL is a (cache-coherent) interconnect over PCIe PHY; Type-3 devices are memory expanders [[p.37]].
```

```mcq
Q: Why does NVMe typically use one queue pair per core?
- Cores submit I/O without taking locks
- Each core gets its own flash channel
- Interrupts are avoided completely
A: 1
Why: Per-core SQ/CQ pairs mean cores submit and complete without locks [[p.29]].
```

```mcq
Q: An app issues one synchronous 4 KB `read()` at a time to a fast NVMe SSD. What limits it?
- The PCIe 5 x4 link bandwidth
- Queue depth 1 and per-request latency
- The SSD's erase-before-write rule
A: 2
Why: At QD 1 you get 1/latency IOPS; the channels sit idle. Little's Law says you need more requests in flight [[pp.22, 30]].
```

## 5 · Use the keywords: the exam question

*Read 100 MB in 4 KB sequential pages: SATA-II HDD vs. PCIe 5 x4 SSD* [[p.61]]. Try it on paper first, then open each step to check.

```steps
Step 1: number of pages | 100 MB ÷ 4 KB = **25 600 pages**.
Step 2: HDD, sequential access | You pay `a` ≈ 10 ms once. After that the disk streams at the platter's rate ("100s of MB/s" [[p.19]]). SATA-II's link (~300 MB/s) is not the bottleneck; the platter is. At ~150 MB/s: ≈ 0.67 s + 10 ms ⇒ **≈ 0.7 s**. The same pages in random order instead: 25 600 x ~10 ms ≈ **256 s**.
Step 3: SSD, best case | PCIe 5 x4 ≈ 14 GB/s [[p.30]], so ≈ **7 ms**.
Step 4: catch — the best case needs a deep queue | With one synchronous `read()` at a time (queue depth 1): 25 600 x 10 µs ≈ **256 ms**. To reach 14 GB/s you need 14·10⁹ ÷ 4096 ≈ 3.4 M IOPS. Little's Law then gives 3.4·10⁶ x 10·10⁻⁶ ≈ **34 requests in flight**. That is why io_uring or SPDK matter here.
Key: Formula → plug in the numbers with units → result → name the bottleneck (platter, PCIe link, queue depth, or software stack) → one sentence on what would change it.
```

## 6 · Keyword recall drill

```recall
```

## 7 · True / False

```tf
F | With the arrival of flash, Linux retired the block device interface. | False. SSDs still offer an HDD-compatible block API through the FTL, so the two are interchangeable as generic block I/O [[pp.22, 25, 61]].
F | io_uring allows async disk access with buffers located in kernel space. | False. io_uring is async with user-space buffers [[pp.32, 61]].
F | AHCI/SATA supports thousands of queues, just like NVMe. | False. AHCI has 1 queue of 32 commands; NVMe has 64 K queues of 64 K commands each [[pp.27, 29]].
T | For an HDD, synchronous POSIX I/O is acceptable because the disk has no real internal parallelism. | True [[p.32]].
F | Every `read()` of a file goes to the disk. | False. The buffer cache in DRAM serves repeated reads [[p.53]].
T | In a ZNS SSD, a zone must be written sequentially and reset before it can be rewritten. | True [[p.38]].
F | Parquet is a text-based, row-oriented format like CSV. | False. Parquet is binary, columnar and page-based, with rich metadata [[p.57]].
T | With NVMe SSDs, the OS software stack can become the bottleneck instead of the device. | True. The device takes ~10 µs, and a syscall plus interrupt path can cost as much or more [[pp.27, 31]].
F | A bigger file-system block size is always better. | False. Too big wastes space on small files; too small means too many blocks to track. 4 KB is typical [[p.48]].
T | Moving data between DRAM and persistent storage is typically managed by software. | True. Hardware manages registers and caches; software manages persistent storage [[p.8]].
F | An SSD can overwrite a unit in place, just like an HDD. | False. It cannot overwrite a unit before erasing it first [[p.23]].
T | Write amplification is always at least 1. | True. It is data physically written divided by data logically written, and it is ≥ 1 [[p.23]].
F | Modern SSDs are usually attached over IDE or SATA. | False. HDDs use storage-specific buses like IDE/SATA; modern SSDs use PCIe [[p.9]].
T | In NVMe, cores can submit and complete I/O without locks. | True. Each core gets its own queue pair [[p.29]].
F | CSV files carry rich metadata about field types and value ranges. | False. CSV has no metadata; the application must know how to interpret it [[p.56]].
T | Parsing Parquet at very high rates can use a large share of compute. | True. Newer formats like Vortex and BtrBlocks improve but do not eliminate this [[p.59]].
F | SPDK accesses the device through the kernel file system. | False. SPDK runs in user space with no file system [[p.32]].
T | You can emulate storage with no media cost by using a RamFS in Linux. | True. This helps find out how much storage matters [[p.17]].
```

## 8 · What is …?

```whatis
an inode, and what the inode table does | An index node holding a file's metadata. The inode table maps an inode number to its inode [[p.49]].
the superblock | Metadata about the file-system instance: bitmap size, number of inodes and file blocks, offsets of the components, file-system type [[p.51]].
the free-block bitmap | One bit per block, 1 = occupied and 0 = free. Some file systems use a B-tree instead [[p.50]].
the virtual file system (VFS) | The OS layer that gives one common interface over different file systems (EXT*, ZFS, NFS…) [[p.43]].
a doorbell register in NVMe | A memory-mapped register that is written to signal new entries in a submission or completion queue [[p.29]].
NVMe-oF | The NVMe protocol carried over a network (RDMA, TCP) instead of PCIe. It enables disaggregated flash pools (JBOF) [[p.35]].
wear leveling | Spreading writes over the flash cells, because cells and blocks wear out and become faulty over time [[p.23]].
the difference between Parquet and Arrow | Both are columnar. Parquet is a storage format focused on compression; Arrow is an in-memory format focused on access speed. Loading means decoding and decompressing Parquet into Arrow [[p.58]].
the boot block | The block that starts (boots) the OS [[p.52]].
the buffer cache | Main memory that caches file data, so the file system does not access the disk on every read [[p.53]].
an NVMe queue pair | A submission queue (SQ) plus a completion queue (CQ) in host memory [[p.29]].
MSI-X in NVMe | Message Signaled Interrupts with one vector per queue, so interrupts are pinned to cores [[p.29]].
the job of a disk controller | It maps logical to physical addresses, remaps bad blocks and caches data in internal memory [[p.24]].
a forced write | An option that makes the disk persist data instead of keeping it only in its internal cache [[p.24]].
a KV-SSD | An NVMe SSD that stores and gets key-value pairs instead of logical block addresses [[p.39]].
the four jobs of a file system | Disk management, naming, security (permissions) and durability [[p.45]].
```

## 9 · Calculations

```calc
Q: An HDD has 6 ms seek, 4 ms rotation and 0.1 ms transfer per 4 KB block. How long do 50 random reads take, and 50 sequential reads? What is the speedup?
S: Random: 50 x (10 + 0.1) = **505 ms**. Sequential: 10 + 50 x 0.1 = **15 ms**. Speedup ≈ **34x** [[p.21]].

Q: An SSD has 20 µs latency, and you want 500 K IOPS. What queue depth do you need?
S: Little's Law: 5·10⁵ x 2·10⁻⁵ = **10** requests in flight [[p.30]].

Q: An SSD is rated for 600 TB written. The application writes 2 TB/day logically, and the write amplification is 2.5. How many days until the SSD is worn out?
S: Physical = 2 x 2.5 = 5 TB/day ⇒ 600 / 5 = **120 days**. With WA = 1 (e.g. ZNS) it would be 300 days [[pp.23, 38]].

Q: 10 GB of data is stored on an HDD (150 MB/s). Parsing CSV runs at 50 MB/s; Parquet at 500 MB/s per core. Ignoring compression, where is the bottleneck in each case?
S: Reading: 10 000 / 150 ≈ 67 s. CSV parsing: 10 000 / 50 = **200 s** ⇒ CPU-bound on parsing. Parquet: 20 s ⇒ the **disk** (67 s) is the bottleneck [[pp.56–57]].

Q: On an SSD with 10 µs latency, at queue depth 1, what bandwidth do you get with 4 KB requests?
S: 1 / 10 µs = 100 K IOPS x 4 KB ≈ **400 MB/s**, a small fraction of the 14 GB/s PCIe 5 x4 link [[p.30]].

Q: An HDD has a = 8 ms (seek + rotation) and 0.2 ms transfer per block. How long do 100 random blocks take, and 100 sequential blocks?
S: Random: 100 x (8 + 0.2) = **820 ms**. Sequential: 8 + 100 x 0.2 = **28 ms** [[p.21]].
N: 820 | 1

Q: An NVMe SSD should deliver 1 M IOPS at 10 µs latency. What queue depth does Little's Law require?
S: L = λ · W = 10⁶ x 10⁻⁵ = **10** outstanding requests [[p.30]].
N: 10 | 0

Q: How long does it take to read 100 MB at the PCIe 4.0 x4 bandwidth of ≈ 7 GB/s?
S: 100 MB / 7000 MB/s ≈ **14 ms** [[p.30]].
N: 14 | 1

Q: An HDD does 150 IOPS of 4 KB random reads. What bandwidth is that?
S: 150 x 4 KB = **600 KB/s**, far below its 100s of MB/s sequential bandwidth [[pp.19, 27]].
N: 600 | 10

Q: An app writes 1 TB logically and the SSD writes 3 TB physically. What is the write amplification?
S: WA = physical / logical = 3 / 1 = **3** [[p.23]].
N: 3 | 0
```

## 10 · Exam-style questions (written)

```exam
Explain | Explain why an NVMe SSD at queue depth 1 can deliver only a fraction of its rated bandwidth [[p.30]].
Compare | Compare an FTL-managed SSD and a ZNS SSD: who does garbage collection, and what happens to write amplification and to latency [[pp.23, 38]]?
Argue | Do applications require fundamentally different interfaces for accessing local and remote storage? Why or why not [[p.61]]?
Explain | Give two reasons a DBMS might bypass the OS file system, and one cost of doing so [[p.33]].
Explain | Explain why the OS I/O stack, designed to hide slow disks, became expensive with NVMe SSDs, and name the two ways to make it cheaper [[pp.27, 31]].
Compare | Compare CSV and Parquet for a dataset that is loaded once and then processed for a long time [[pp.56–57]].
Argue | Argue whether HDDs still have a place next to SSDs, using bandwidth, latency and cost per TB [[p.25]].
Transfer | Why is sequential access faster than random access, and where else besides HDDs does this trade-off appear [[p.21]]?
```

## Read next

[OSTEP ch. 37, Hard Disk Drives](https://pages.cs.wisc.edu/~remzi/OSTEP/file-disks.pdf) · [OSTEP ch. 44, Flash-based SSDs](https://pages.cs.wisc.edu/~remzi/OSTEP/file-ssd.pdf) · review with the L01 cheat sheet (also covers file systems and CSV vs Parquet).
