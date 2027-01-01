# Benchmarks

All times on this page were measured on one computer: Apple M5 Pro with 15 cores and 24 GB of memory, macOS 26, on mains power, with Blood 0.0.28 and Rust 1.101, on 2026-12-31. Yours will differ, but the proportions should be similar. Compare only what was measured on the same computer.

The input is the same everywhere: 256 ledgers of mainnet from 2026-12-28, from 66,240,000 on.

## Reading, against Rust

```sh
blood build bench.main -o out/bench-blood --release --lto full --opt 3
(cd bench/rust && RUSTFLAGS="-C target-cpu=native" cargo build --release)
python3 bench/run.py data/recent
```

The same 256 ledgers have 16,303 contract calls, 32 MB packed and 328 MB unpacked. Median milliseconds.

| Work | Blood | Rust, same steps | `stellar-xdr` crate |
|---|---|---|---|
| Unpack zstd | 52 | 57 | 71 |
| Decode into values | 243 | 158 | 341 |
| Encode again | 60 | 43 | 84 |
| Decode, then collect the calls | 242 | 163 | 342 |
| Walk the bytes and collect the calls | 24 | 23 | |
| Packed file to calls, one core | 76 | 80 | 413 |
| Packed file to calls, all 15 cores | 7 | 7 | 44 |

The generator writes the second column too, with the same steps as the first, so those two compare the languages. The third is the official crate used the usual way: decode everything, then read the values.

- **Walking is as fast in Blood as in Rust.** From file to calls, both are more than 5 times as fast as decoding with the official crate, and about 6 times on all cores. That gain comes from not building values, not from the language.
- **Decoding into values takes Blood 1.5 times as long as Rust.** About half of the difference is memory management: with the allocator of macOS instead of mimalloc, Rust needs 207 ms. The rest is mostly copying, since Blood moves a finished value more often than Rust does.
- **Blood's own zstd is faster than the C library** that the Rust programs use.

## The server

Answers per second on the 256 ledgers above, with random questions. The official server is the original code with its database, but without stellar-core. With 32 connections, each server had four cores.

| Request | Blood, 1 connection | Official | Blood, 32 connections | Official |
|---|---|---|---|---|
| `getTransaction` | 2,420 | 1,398 | 9,297 | 2,970 |
| `getTransaction`, unknown hash | 53,778 | 15,702 | 156,978 | 51,361 |
| `getTransactions`, 50 in a page | 2,286 | 1,104 | 8,192 | 2,758 |
| `getLedgers`, one ledger | 1,370 | 416 | 5,494 | 1,369 |
| `getEvents`, newest 6 ledgers | 38,033 | 8,182 | 145,224 | 21,856 |
| `getEvents`, all ledgers | 552 | 279 | 1,462 | 437 |
| Mixed | 2,447 | 1,227 | 9,259 | 2,761 |

- **The gain comes from the design, not from the language.** Reading ledgers this way is as fast in Rust, see above. A server in Rust was not measured.
- **Rare events are the weak spot.** Each ledger that may hold one has to be unpacked again, which takes about 0.4 ms. On one connection, 1 of 100 searches through all ledgers took 16 ms or longer, against 7 ms on the official server.
- **It is ready at once.** 256 ledgers take 0.02 s and 8,192 take 0.5 s on 15 cores. The official server needed 5 to 6 s to write the 256 into a database of 410 MB. The ledger files have 32 MB.
- **It takes 164 MB of memory with 8,192 ledgers.** At this rate a week would take about 1.4 GB, and 7 s to start.

To repeat this, with git, jq, Go, Rust and Python 3.9 or newer:

```sh
sh bench/rpc/official.sh
out/rpc data/recent 8000 &
out/official-rpc data/recent out/recent.db 8001 &
```

When both say that they serve:

```sh
python3 bench/rpc/compare.py 8000 8001   # are the answers the same?
python3 bench/rpc/run.py 8000 8001       # how fast are they?
```

For 32 connections, start the servers with `out/rpc data/recent 8000 4` and `GOMAXPROCS=4 out/official-rpc ...`, and add `32` to the last command.

## Contracts

One call of a small counter, in `stellar.machine` and in the official host of the same version, measured on 2027-01-01 with Blood 0.0.30. Microseconds.

| Protocol | Blood | Official |
|---|---|---|
| 20 | 4.9 | 15.9 |
| 25 | 3.7 | 10.8 |
| 30 | 3.5 | 11.2 |

- **This is one small contract.** Others were not measured, and larger ones may look different.
- **Not everything is faster.** In contracts that do one thing over and over, searching a list and reading a map took about 1.6 times as long as in the official host, and extending lifetimes 1.2 times.

To repeat this:

```sh
out/machine speed bench/town/contracts/counter.wasm 30
out/machine unpaid all
```
