# L1 Storage

## Hierarchy (p.6-17)

- Registers → L1/L2/L3 → DRAM → disk
- HW: caches · SW/OS: storage
- Words 4-8 B · lines 64 B · pages 4 KB
- HDD on SATA · SSD on PCIe
- Local memory faster than remote
- Uses: persistence, memory extension, exchange

## HDD (p.19-21)

- Platters, tracks, cylinders, sectors
- Seek + rotation + transfer
- 2-10 ms · 100-200 IOPS
- Sequential pays seek once

## SSD (p.22-25)

- Erase before write
- FTL: mapping, GC, wear leveling
- Write amplification ≥ 1
- Needs many requests in flight
- Controller: remap, cache, forced write

## NVMe (p.26-30)

- AHCI: 1 queue × 32
- NVMe: 64K queues × 64K
- SQ + CQ per core, no locks
- Doorbell (MMIO) · MSI-X
- Under 10 µs · PCIe5 x4 ≈ 14 GB/s
- Little: depth = IOPS × latency

## Software cost (p.31-33)

- Syscall path ≈ device latency
- POSIX sync · libaio · io_uring
- SPDK: user space, no FS
- Bypass OS = duplicate OS features

## Beyond one device (p.35-39)

- NVMe-oF: RDMA/TCP, JBOF
- CXL: coherent, memory expanders
- ZNS: sequential zones, no GC
- Computational storage, KV-SSD

## File systems (p.40-53)

- Disk mgmt, naming, security, durability
- Boot block, superblock, bitmap, inodes
- VFS over EXT, ZFS, NFS
- Buffer cache in DRAM

## Data formats (p.54-59)

- Serialize: text vs binary
- CSV: no metadata, 10s of MB/s
- Parquet: columnar, 100s of MB/s per core
- Arrow: in-memory columnar
- Parquet decoding costs compute
