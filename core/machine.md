# Contracts without the official host

`stellar.machine` runs contracts in Blood alone: their code, all functions that the network offers them, and the count of instructions and memory that decides what a call costs. It does calls of protocol 20 to 30, each version with its own rules and prices.

It is new. Ledgers are still applied with the official host, `stellar.host`, and so are the tests of `sdk`. Nothing uses the machine unless you ask for it.

## Its parts

- `stellar.engine` reads and runs WebAssembly. It refuses the same files as the engine of the network, and counts the same instructions. What a program asks of its surroundings goes through the trait `Env<W>`, so it can be used without the rest.
- `stellar.machine` has the functions for contracts: values, storage and lifetimes, contracts that call each other and make new ones, assets, permissions, random numbers and cryptography.
- `stellar.curves` and `stellar.lattice` do the mathematics of BLS12-381, BN254 and ML-DSA. Use them for public data only, as how long they take depends on the numbers.

## See both at work

This builds futurenet anew from its first ledger with the official host, and gives each contract call to the machine too. It fails if the two differ anywhere. The ledgers are those from [How it is checked](verification.md#on-the-public-networks).

```sh
blood build apply_bench.main -o out/apply-bench --release --opt 2
out/apply-bench both replay data/futurenet
```

Futurenet has 3,916 such calls. For calls that are made up, with a number to begin from, how many scripts to make, and the version:

```sh
cargo build --release --locked --manifest-path bench/engine/official/Cargo.toml
blood build machine_bench.main -o out/machine --release --opt 2
out/machine random 1 5000 30
```

Each script runs up to seven times, all but the first with less to spend, since a call that stops halfway has to stop at the same place. What is compared are errors, instructions and memory, and for calls that end well also results, changes and rent.

## What was compared

| Calls | Number | Differences |
|---|---|---|
| Made up, protocol 20 to 29 | Between 2,037,129 and 2,107,332 for each version | none |
| Made up, protocol 30 | 15,000,000 | none |
| Mainnet, protocol 20 to 29 | 69,882 | none |
| Mainnet, protocol 30 | 158,762 | 21 in the rent, which depends on a lifetime that nobody shows any more |

Calls of mainnet that read something which is not shown any more cannot be judged, and are not in these numbers. For the two oldest versions little is left: 17 calls of version 20 and 45 of version 21.

How fast it is, and where it is slower than the official host, is in [Benchmarks](benchmarks.md#contracts). What to be careful about is in [Limits](../limits.md#contracts-without-the-official-host).
