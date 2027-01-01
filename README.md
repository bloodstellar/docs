<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bloodstellar/.github/main/brand/logo-dark.svg">
    <img alt="Blood Stellar" src="https://raw.githubusercontent.com/bloodstellar/.github/main/brand/logo.svg" width="420">
  </picture>
</p>

# docs

Guides for [Blood Stellar](https://github.com/bloodstellar), how it is checked, and what was measured. These pages describe release 0.5.0 of `core` and 0.3.0 of `sdk`.

## Contracts

1. [Your first contract](sdk/first-contract.md): from an empty folder to testnet
2. [Writing contracts](sdk/writing-contracts.md): storage, permission, events, errors, and calling others
3. [Testing](sdk/testing.md): a network in memory
4. [A network of your own](sdk/local-network.md): on your computer, for the official tools too
5. [The program `contract`](sdk/contract-program.md): all its commands
6. [Costs](sdk/costs.md): measured against the same contracts in Rust

## The protocol

1. [How it fits together](core/architecture.md)
2. [Reading ledgers](core/reading.md)
3. [A node that follows mainnet](core/node.md)
4. [An RPC server](core/rpc.md)
5. [Consensus, and listening to the network](core/consensus.md)
6. [Checking the archive](core/archive.md)
7. [Contracts without the official host](core/machine.md): the engine and the machine in Blood
8. [How it is checked](core/verification.md): closing ledgers, against the public networks and stellar-core
9. [Benchmarks](core/benchmarks.md)

## For both

- [Versions](versions.md): what a number promises, and how we follow Blood and Stellar
- [Limits](limits.md): what is missing, and what to be careful about

## Changing these pages

`python3 tools/check.py` checks the links, and that code shown here is the code in `core` and `sdk`, which it expects next to this repository. `python3 tools/check.py project hello` compares the first page with a project that `contract new hello` has made. See [CONTRIBUTING](https://github.com/bloodstellar/.github/blob/main/CONTRIBUTING.md).

## License

[Apache 2.0](LICENSE). Blood Stellar is an independent project. It is not affiliated with or endorsed by the Stellar Development Foundation or the makers of Blood.
