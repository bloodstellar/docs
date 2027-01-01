# How it fits together

Each package does one thing and knows only the ones below it, so you can take a single one, such as `stellar.xdr`, without the rest.

```mermaid
flowchart TB
  node["node: follows a network"] --> apply
  apply["apply: closes ledgers"] --> buckets["buckets: hashes the state"]
  apply --> tx["tx: transactions and signatures"]
  host["host: the official host, to compare"] --> apply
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
3. Calls of contracts go to `stellar.machine`. It knows the rules and prices of each version from 20 to 30, since a call from two years ago has to do what it did then.
4. `stellar.buckets` puts what has changed into the bucket list. The hash of that list goes into the header of the ledger.
5. The hash of the header sums up everything, so one number tells if all of it was right.

[`follow`](node.md) does all of this with mainnet, except for the first step: it waits for the validators to agree.

## Where contracts run

`stellar.apply` does not say what runs a contract. It asks the service `Contracts`, and the program provides one: `stellar.machine.Machine`, which is [written in Blood](machine.md), or `stellar.host.Hosts`, the official host in Rust that stellar-core uses too. Here the second is only for comparing. All that happens around a call is the same code with both: footprints, limits, fees, rent, stages, restoring, and the search for entries that nobody pays for.

## Generated code

`tools/generate.py` writes `xdr/types.blood` from the definitions inside the official `stellar-xdr` crate. It writes the same for Rust, to compare the two languages with the same steps.
