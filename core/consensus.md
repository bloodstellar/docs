# Consensus, and listening to the network

`scp/` is the Stellar Consensus Protocol: nomination, the three ballot phases, the quorum-set rules, the timers and restoring a node from its own last messages. It is the part of a node that agrees with the others on each ledger, written from stellar-core v30.0.0. A watcher can run it to see for itself that the validators agreed, without trusting any single one of them.

It is checked against the official C++ in three ways, with the program `scp_bench`:

```sh
blood build scp_bench.main -o out/scp-bench --release --opt 2
```

**Replaying recordings.** `bench/scp/official.sh` builds the unchanged consensus code of stellar-core with a recorder around it, runs its own test suite and random runs of nodes and liars, and writes down every call, every answer the driver gave and every result. `out/scp-bench replay` gives the Blood code the same inputs and compares what it does and the whole state it ends in, byte for byte. More than 600,000 runs and 12 million steps, built from the official tests and from random seeds, replay with no difference; where the official code stops on a crafted message, the Blood code stops at the same step. A small set of these recordings is kept in `bench/scp/testdata` and replayed by `blood test`.

**Exhaustive exploration.** `out/scp-bench explore NAME` runs a small layout of nodes over every order of every message and timer, folding away states that differ only in the node names. For honest layouts it checks that no two nodes ever decide differently, that no node invents or takes back a value, and that from every state it can reach the nodes still come to one decision once the messages arrive. For a layout that is not fault tolerant, a single liar can drive a node to stop; the same messages stop the official code on the same invariant, so this is a faithful match, not a flaw found in Stellar. When a run breaks, the command prints the exact events and replays them on fresh nodes to prove the trace.

**Real votes.** `out/scp-bench votes ARCHIVE` reads an SCP history file from the public archive and checks the ed25519 signature of every vote against the mainnet network id, over the same preimage stellar-core signs. All 1,920 votes of checkpoint 66264511, from 30 validators, verify. Because the preimage holds the re-encoded statement, this also proves the codec gives back each statement's exact original bytes.

`blood test` covers a small layout of each kind, the recordings and the real votes; the three commands run the larger searches. This is not a second validator for the network.

## Listening to the network

`overlay/` is the peer-to-peer layer that lets a node join and read the network: the authenticated handshake (a Curve25519 key exchange, an ed25519 certificate, then an HMAC on every message) and the message framing, written from stellar-core v30.0.0. `watch/` uses it to listen.

```sh
blood build watch.main -o out/watch --release --opt 2
out/watch core-testnet1.stellar.org 11625 testnet 20
```

The listener opens one connection with a throwaway identity, finishes the handshake, asks for flow control, and then reads for the given seconds. It never votes and never signs anything that reaches the network. For every consensus vote it hears, it checks the ed25519 signature against the network id, the same way `out/scp-bench votes` checks the archive.

Against a live node this tells the handshake is right (the node completes it and starts flooding) and the codec is right (every signature verifies over the re-encoded statement):

- A mainnet node, 15 seconds: 200 votes from 30 validators, all 200 signatures verified.
- A testnet node, 18 seconds: 54 votes from 3 validators, all verified.

The handshake matches stellar-core down to the bytes: the node accepts our certificate and we verify the code on its authenticated reply. A node passes a `PEERS` list of other nodes, which the listener prints. The public seed cores at `core-live-a.stellar.org` are usually full and answer with an `ERR_LOAD` drop after the handshake; point the listener at a full node or a testnet core to hear votes. It takes a host name or an IP; name resolution needs the host to be reachable by name.

## See the network live

`live` shows a public network in a terminal as one of its nodes tells of it, without an RPC server: transactions that wait, votes of validators, and ledgers as soon as the usual validators have signed them. It connects by itself, and `q` leaves.

```sh
blood build view.main -o out/live --release --opt 2
out/live                    # mainnet
out/live testnet
out/live text mainnet 60    # one line for each piece of news, for 60 seconds
```

It listens only: it never votes, and passes nothing on. Hosts with their ports after the name of the network take the place of the public nodes that it tries. In a program, `stellar.live.Feed` gives the same news one by one.
