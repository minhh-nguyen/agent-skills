---
kind: page
section: Lectures
course: FOMO
lecture: 01
topic: Storage
title: Lecture 01 — Storage
subtitle: From registers to remote disks: what each level costs, how HDDs and SSDs behave, and why the software stack now matters as much as the device.
win: You can place any device in the storage hierarchy with its latency, estimate HDD and SSD read times, size an NVMe queue with Little's Law, and say when to bypass the OS. This is the base of lessons 0001 and 0008.
out: lectures/01-storage.html
---

## 1. Learning goals

The deck covers five topics: the storage and memory hierarchy, when storage matters, spinning disks vs flash, NVMe, and OS file systems vs app-managed storage [[p.2]].

| Goal | Where it is tested |
| --- | --- |
| Place each level of the hierarchy with latency and capacity | exam question 2 [[p.61]] |
| Compute HDD access time, random vs sequential | lesson 0001, calculations |
| Explain flash rules: erase-before-write, GC, write amplification | lesson 0001, section 3 |
| Size NVMe queues with Little's Law | exam question 2 [[p.61]] |
| Choose between POSIX I/O, libaio, io_uring and SPDK | exam question 3 [[p.61]] |

## 2. The storage hierarchy

Each level down is larger, slower and cheaper [[p.3]].

| Level | Latency | Capacity | Managed by |
| --- | --- | --- | --- |
| Registers | 1 cycle | 16 x 8 B | hardware |
| L1 (I and D) | ~4 cycles | 32 KB each | hardware |
| L2 | ~10 cycles | 256 KB | hardware |
| L3 / LLC | ~30–60 cycles | 10s of MB | hardware |
| DRAM | ~100–200 cycles / 60 ns | GB–TB | hardware ↔ software |
| SSD / HDD | µs–ms | TBs | software |

[[pp.6–8]]

We do not write code to move data into registers or caches, but we do for moving data between memory and persistent storage [[p.8]].
Data moves in different units: 4–8 B words into registers, 64 B cache lines between caches, and pages of typically 4 KB between memory and disk [[p.10]].
Persistent storage can itself be a hierarchy: SSD above HDD, or local disk above remote disk in a cluster [[pp.4–5]].

### 2.1 Interconnects

HDDs use storage-specific buses such as IDE or SATA; modern SSDs use PCIe [[p.9]].
A PCIe link is made of lanes: x1 moves 1 bit per cycle, x2 two, x12 twelve [[p.28]].

### 2.2 From one core to many sockets

A multicore CPU shares the L3 and main memory; a multi-socket machine has memory next to each CPU, and local memory access is faster than remote [[pp.13–15]].

## 3. Why and when storage matters

Storage serves three purposes [[p.16]]:

- **Persistence**: fault tolerance through logging and checkpointing; sequential access, write bandwidth matters.
- **Extension of main memory**: swapping data out (Linux swap, LSM trees); mixed sequential and random, read and write.
- **Data exchange between processing steps**: loose coupling (files in S3, Kafka); coarse-grained, mixed operations.

Storage performance matters when its latency is a large share of response time, or when its access rate limits throughput [[p.17]].
To find out, emulate storage with no media cost using a RamFS in Linux [[p.17]].

## 4. Hard disks

Platters spin under a head on an arm; tracks of the same diameter form a cylinder, tracks are made of blocks, and blocks of fixed-size sectors [[p.19]].
An HDD has 2–10 ms latency and 100s of MB/s bandwidth [[p.19]].

| Cost | What it is | Typical |
| --- | --- | --- |
| Seek time | move the arm to the track | ~1–20 ms |
| Rotational delay | wait for the block to rotate under the head | ~0–10 ms |
| Transfer time | read or write the block | <1 ms for 4 KB |

[[p.20]]

With a = seek + rotation, 100 random blocks cost 100 x (a + transfer), but 100 sequential blocks cost a + 100 x transfer [[p.21]].
Sequential access is much faster than random access, and this trade-off appears in many places, not only HDDs [[p.21]].

## 5. Flash SSDs

An SSD is a set of flash chips behind a controller with its own CPU and memory, offering a hard-disk-compatible API [[p.22]].
It has 10–100s of µs latency and several GB/s bandwidth, but needs several outstanding requests (10s or more) to reach that bandwidth because of internal parallelism over channels [[p.22]].

### 5.1 The rules of flash

- A unit cannot be overwritten before it is erased; the unit of write is smaller than the unit of erase [[p.23]].
- Garbage collection frees unused blocks so they can be rewritten [[p.23]].
- Write amplification = data physically written / data logically written ≥ 1 [[p.23]].
- Wear leveling handles cells and blocks that become faulty over time [[p.23]].
- Latency is unpredictable when a request is stuck behind garbage collection [[p.23]].

The disk controller maps logical to physical addresses, remaps bad blocks and caches data; a forced-write option ensures persistence [[p.24]].
In SSDs the flash translation layer (FTL) also handles garbage collection and wear leveling [[p.24]].
As generic block I/O, SSDs and HDDs are interchangeable: SSDs give high bandwidth and low latency at a higher price, HDDs the opposite [[p.25]].

### 5.2 Opening up flash

Zoned Namespace SSDs (ZNS) expose zones that must be written sequentially and reset before rewrite; there is no GC within a zone, so write amplification is near zero and latency predictable [[p.38]].
Part of the FTL logic moves into the host (DBMS or file system) [[p.38]].
Computational storage moves work to the data: in-device filtering, scanning, decompression, or KV-SSDs that store key-value pairs instead of LBAs [[p.39]].

## 6. NVMe

AHCI/SATA assumed a slow mechanical disk: 1 command queue of 32 commands and deep OS involvement; an HDD does ~100–200 IOPS [[p.27]].
A modern NVMe SSD does hundreds of thousands to millions of IOPS, so the software stack became the bottleneck [[p.27]].

| Feature | NVMe |
| --- | --- |
| Transport | PCIe, point-to-point packets |
| Queues | 64 K I/O queues of 64 K commands each |
| Queue pair | submission queue + completion queue in host memory |
| Notification | doorbell registers via memory-mapped I/O |
| Interrupts | MSI-X, one vector per queue, pinned to cores |
| Typical setup | admin queue + one queue pair per core, no locks |

[[p.29]]

NVMe latency is below 10 µs, about 1000x lower than an HDD; PCIe 4.0 x4 gives ≈7 GB/s, 5.0 x4 ≈14 GB/s, 6.0 x4 ≈32 GB/s [[p.30]].

```math
L = λ · W   ⇒   queue depth = throughput × latency
```

[[p.30]]

### 6.1 The cost of software

Device latency is ~10 µs, but a syscall plus interrupt-driven kernel path (copies, block layer, context switches) can cost as much or more [[p.31]].
Two options: make the kernel path cheaper with async APIs, or bypass the kernel with user-space drivers [[p.31]].

| API | Style | Notes |
| --- | --- | --- |
| POSIX I/O | synchronous | fine for HDDs: no real parallelism |
| libaio | async | user-space buffers, pinned by the kernel on each I/O |
| io_uring | async | user-space buffers |
| SPDK | user space | no file system |

[[p.32]]

### 6.2 Beyond one machine

NVMe-oF carries NVMe over a network (RDMA, TCP) and enables disaggregated flash pools (JBOF) [[p.35]].
CXL is a cache-coherent interconnect over the PCIe PHY; Type-3 devices are memory expanders that make compute, memory and storage appear as one machine [[p.37]].
CXL usages: Type 1 caching devices (CXL.io + CXL.cache), Type 2 accelerators with memory (adds CXL.mem), Type 3 memory buffers (CXL.io + CXL.mem) [[p.36]].

## 7. OS view: file systems

Most applications rely on the OS, which gives reasonable performance for all apps but optimizes for none [[p.33]].
A DBMS may create its own hierarchy inside a few large files, or bypass the OS entirely (SPDK), but then duplicates OS features [[p.33]].

A file system provides disk management, naming, security and durability [[p.34]].
On disk: boot block, superblock, free-block bitmap, inode table and file blocks [[p.47]].

| Part | Holds |
| --- | --- |
| Superblock | metadata of the file-system instance: sizes, offsets, type |
| Bitmap | 1 bit per block: occupied or free (some use a B-tree) |
| Inode table | maps inode number → inode with the file's metadata |
| File blocks | the data; 4 KB on most modern systems |

[[pp.48–51]]

Reads do not hit the disk every time: data is cached in the buffer cache in main memory [[p.53]].

## 8. Laying out data in files

Data in memory has pointers and implicit structure, so it must be serialized; the choices (text vs binary, seekable vs linear, compression, encryption) affect performance greatly [[p.55]].

| | CSV | Parquet |
| --- | --- | --- |
| Encoding | text, lines | binary, page-based, columnar |
| Metadata | none | rich |
| Parse speed | 10s of MB/s, hard to parallelize | >100s of MB/s per core |
| Access | linear | direct column access, pages |

[[pp.56–57]]

Parquet focuses on compression on storage; Arrow is the in-memory columnar layout focused on access speed; loading means decoding and decompressing [[p.58]].
Systems parsing Parquet at very high rates spend a large share of compute on it; newer formats such as Vortex and BtrBlocks reduce but do not remove this [[p.59]].

## 9. Exercises

These are the deck's exam-style questions [[p.61]]; answer them before opening the lesson.

```exam
Argue | True or false: with the advent of flash, Linux retired the block device interface.
Explain | Reading 100 MB in 4 KB sequential pages: how long on a SATA-II HDD vs a PCIe 5 x4 SSD? Explain your thinking.
Argue | True or false: io_uring allows asynchronous disk access with buffers located in kernel space.
Argue | Do applications need fundamentally different interfaces for local and remote storage? Why or why not?
```

## 10. Quick check

```mcq
Q: Which unit moves between main memory and disk?
- A 64 B cache line
- A page of one or more disk blocks, typically 4 KB
- A 4–8 B word
A: 2
Why: Pages of typically 4 KB move between memory and disk [[p.10]].

Q: Why does an NVMe SSD at queue depth 1 not reach its bandwidth?
- Its internal parallelism needs many outstanding requests
- PCIe only allows one request at a time
- Flash must be erased before every read
A: 1
Why: Several outstanding requests (10s or more) are required for high bandwidth [[pp.22, 30]].

Q: Which option bypasses the kernel entirely?
- io_uring
- SPDK
- POSIX read()
A: 2
Why: SPDK runs in user space with no file system [[p.32]].
```

## 11. Further reading

Slides: Lecture 01 Storage, pp.1–61. Practice: lesson 0001 and practice lesson 0008. Reference: numbers to know, glossary, slide checklist.
