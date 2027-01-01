# Contracts without the official host

`stellar.machine` runs contracts in Blood alone: their code, all functions that the network offers them, and the count of instructions and memory that decides what a call costs. It does calls of protocol 20 to 30, each version with its own rules and prices.

Ledgers are closed with it, and the tests and the network of `sdk` run on it. The official host in Rust, `stellar.host`, is still here, but only to compare with.

## Its parts

- `stellar.engine` reads and runs WebAssembly. It refuses the same files as the engine of the network, and counts the same instructions. What a program asks of its surroundings goes through the trait `Env<W>`, so it can be used without the rest.
- `stellar.machine` has the functions for contracts: values, storage and lifetimes, contracts that call each other and make new ones, assets, permissions, random numbers and cryptography.
- `stellar.machine.Trials` tries calls, and finds out which entries, permissions and work they need.
- `stellar.curves` and `stellar.lattice` do the mathematics of BLS12-381, BN254 and ML-DSA. Use them for public data only, as how long they take depends on the numbers.

## See both at work

The official host has to be built for this, which needs Rust. Then `both` builds futurenet anew from its first ledger with the official host, and gives each contract call to the machine too. It fails if the two differ anywhere. The ledgers are those from [How it is checked](verification.md#on-the-public-networks).

```sh
sh host/native/build.sh
blood build both.main -o out/both --release --opt 2
out/both replay data/futurenet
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

Ledgers were closed with the machine alone, too:

| Ledgers | Compared with | Differences |
|---|---|---|
| futurenet, 1 to 602,239 | the headers of the network | none |
| testnet, 1 to 100,000 | the headers of the network | none |
| 124 made-up networks with every version from 0 to 30, 15,748 ledgers | the same networks made with the official host, byte for byte | none |
| 30 made-up networks with every step between two versions | what stellar-core 30.0.0 wrote down about each transaction | none |

Calls of mainnet that read something which is not shown any more cannot be judged, and are not in these numbers. For the two oldest versions little is left: 17 calls of version 20 and 45 of version 21.

How fast it is, and where it is slower than the official host, is in [Benchmarks](benchmarks.md#contracts). What to be careful about is in [Limits](../limits.md#contracts-without-the-official-host).
