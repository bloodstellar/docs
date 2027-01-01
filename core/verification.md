# How it is checked

`stellar.apply` closes ledgers by the rules that stellar-core 30.0.0 has for each protocol version from 0 to 30. The hash of a header covers the results of a ledger and the state after it, so one number tells if all of it is right. The result does not depend on the computer.

It is checked in three ways: on the public networks, by stellar-core itself, and on single ledgers of mainnet. [Limits](../limits.md) says what none of them covers.

## On the public networks

This builds futurenet anew from its first ledger, with nothing but its transactions and the decisions of its validators, and compares every header with the one that the network has. Contracts run in Blood too, so it needs no Rust. It downloads 230 MB and then takes 21 to 25 s on an Apple M5 Pro:

```sh
blood build apply_bench.main -o out/apply-bench --release --opt 2
sh bench/history.sh data/futurenet 602239
out/apply-bench replay data/futurenet
```

A directory with `testnet` in its name does the same for testnet, any other one for mainnet. `bench/state.sh` fetches the state of a later ledger, and `apply-bench resume` goes on from there. All headers have been the same:

| Network | Ledgers | Protocol versions | Transactions |
|---|---|---|---|
| futurenet, from its first ledger to 2026-12-30 | 1 to 602,239 | 0 and 30 | 120,226, with 3,916 contract calls |
| testnet, from its first ledger | 1 to 100,000 | 0 and 24 | 222,014, with 34,337 contract calls |
| testnet, from a state in the archive | 365,120 to 370,000 | 24 and 25 | 20,402, with 2,371 contract calls |
| mainnet, from its first ledger | 1 to 1,000,000 | 0 and 1 | 85,302 |
| mainnet, from twelve states in the archive | 12 times 5,000 | 1 to 9 | 27,867 |

[The node](node.md#how-it-was-checked) does the same with the newest ledgers of mainnet as they come, in version 30. It began with the state of 2027-01-01 and closed 1,414 of them in its first hours, all with the right hash.

## By stellar-core itself

No public network shows every version with everything in it, and what is in a public ledger has mostly gone well. `bench/town` makes up small towns instead, with ledgers of any version and any upgrade in between. People there trade, sponsor each other, take permissions away, call contracts and vote, and they get wrong whatever can be got wrong. The official stellar-core 30.0.0 then goes through what the engine wrote. It stops at the first ledger whose hash is not its own, and it writes down what every transaction did.

```sh
blood build town.main -o out/town --release
out/town data/towns/first 1 60 29 30              # a folder, a seed, and 60 ledgers each in version 29 and 30
RECORDS=1 LIVE=1 sh bench/town.sh data/towns      # goes through all towns in that folder
```

This needs Docker, and runs core from the official image `stellar/quickstart` in a container without a network. With `RECORDS=1` all that core writes down is compared too, and with `LIVE=1` core then runs as a node that is sent transactions, says what it thinks of them, and closes ledgers of its own. 3,026 towns, with every version from 0 to 30 and every step from one to the next, came out the same:

| What was compared | How many |
|---|---|
| Hashes of ledgers | 272,597 |
| Transactions: result, fee, refund, each change and each event | 3,003,417, with 461,795 contract calls |
| Ledgers with upgrades, and what these changed | 26,545 |
| Answers of the running node to a transaction, many of them refusals | 172,201 |
| Ledgers that the node made by itself, and the engine closed after it | 10,967 |

Five more answers had to do with the clock of the node or with its full queue, which the engine knows nothing about. Every result code of transactions and operations occurred, except for three that nothing leads to.

Three more things were compared:

- **What holds only on mainnet.** `sh bench/town/public.sh FOLDER` makes towns that carry the name of mainnet. Some begin just before ledger 34,793,621, where an offer lost its sponsor, and some at about the ledger that took it to version 24, with the 478 entries in their archive that version 23 had damaged. Core and the engine repair both in the same way.
- **Beginning in the middle.** With `STATE=1` core does not replay anything, but begins with the last state that the engine wrote, and goes on from there. It did so for every version and every step between two of them.
- **The arithmetic of trades.** `sh bench/apply/trades.sh 1000` takes the functions that work out trades unchanged out of the source of core, and gives a billion random trades to them and to the engine. All came out the same.

If core disagrees, `out/apply-bench against DIR CORE` shows what each of the two has, and `LAST=N` lets core stop at ledger N.

## On single ledgers of mainnet

Most later states of mainnet were never put together here. What is recorded about single ledgers shows if their transactions do the same, entry by entry:

- **Contract calls.** `bench/calls.py` gathers 64 ledgers, the upper part of the bucket list and what contracts read from a public RPC server, and `apply-bench calls` runs every call for which all of that is known. 52,707 calls from 15 such stretches gave the same results, events and fees and the same record of what changed, and two more differ only in rent that depends on a lifetime nobody shows any more. 7,150 did not run, because something that they read is missing or has changed since. Another 1,240 ran without an entry that is gone by now, and came out differently for that. In the versions 27 and 28, which had 372 of those, all of them turned out the same or did not run once one more level of buckets showed what was gone.
- **Everything else.** In 255 ledgers of 2026-12-28, 27,871 transactions did the same and none did anything else. Another 8,469 meet entries that these ledgers do not show.
- **Upgrades.** All 20 upgrades of the protocol from version 10 to 30 changed the same settings and entries.
- **Who paid whom.** Since version 23 the network tells every payment as an event. For 377,707 operations in 1,344 ledgers, from ledger 2 to 66,240,255, `apply-bench check` made the same events out of what the operations had changed.

| Protocol version | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Same contract calls on mainnet | 17 | 52 | 3,776 | 4,666 | 5,521 | 6,490 | 8,427 | 9,129 | 4,490 | 6,298 | 3,841 |

`blood test` replays the first 127 ledgers of futurenet and a town that lives through all versions, with all that stellar-core wrote down about it. The tests of `sdk` take a contract that was written in Blood through its whole life in each version from 20 to 30: upload it, create it, call it, let it expire, restore it and call it again.
