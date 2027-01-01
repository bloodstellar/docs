# How it fits together

Each package does one thing and knows only the ones below it, so you can take a single one, such as `stellar.xdr`, without the rest.

```mermaid
flowchart TB
  apply["apply: closes ledgers"] --> buckets["buckets: hashes the state"]
  apply --> tx["tx: transactions and signatures"]
  host["host: contracts in the official host"] --> apply
  machine["machine: contracts in Blood"] --> apply
  machine --> engine["engine: runs WebAssembly"]
  buckets --> state["state: entries of the ledger"]
  scp["scp: consensus"] --> xdr
  live["live: shows what a node tells"] --> overlay["overlay: talks to nodes"]
  live --> scp
  overlay --> xdr
  archive["archive: checks history files"] --> xdr
  rpc["rpc: serves ledgers"] --> ledger["ledger: walks through the bytes"]
  tx --> xdr["xdr: the wire format"]
  state --> xdr
  ledger --> xdr
```

## The way of a ledger

1. `stellar.scp` agrees with other nodes on what goes into the next ledger. `watch` does not take part, and only listens.
2. `stellar.apply` takes the transactions of that ledger, charges their fees, and runs them in the order of the network, with the rules that the protocol version of this ledger has. Then it makes the upgrades that the validators agreed on.
3. Calls of contracts go to `stellar.host`. It links ten versions of the official host, since a call from two years ago has to do what it did then.
4. `stellar.buckets` puts what has changed into the bucket list. The hash of that list goes into the header of the ledger.
5. The hash of the header sums up everything, so one number tells if all of it was right.

## What is not written in Blood

When ledgers are applied, contracts run in `soroban-env-host`, the official host in Rust, as they do in stellar-core. There is [a machine for them in Blood](machine.md) too, which is only used if you ask for it. What happens around a call is in Blood: footprints, limits, fees, rent, stages, restoring, and the search for entries that nobody pays for. Blood's own TLS and cryptography do the rest.

## Generated code

`tools/generate.py` writes `xdr/types.blood` from the definitions inside the official `stellar-xdr` crate. It writes the same for Rust, to compare the two languages with the same steps.
