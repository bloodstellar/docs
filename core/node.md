# A node that follows mainnet

`follow` keeps the whole state of a public network on your computer and closes each new ledger by itself, seconds after the validators have agreed on it. It also answers programs that ask for that state. It needs no database and no stellar-core.

It only follows: it does not vote, and it passes nothing on.

## Start it

```sh
blood build follow.main -o out/follow --release --opt 2
out/follow mainnet data/mainnet 8000
```

The first start downloads the newest state from Stellar's public archive, about 4.7 GB, and unpacks it into the folder while it comes in. If the connection breaks, it goes on where it was. Here that took three minutes. Later starts only fetch what has changed since. Have 40 GB free: the folder has about 24 GB, and the largest files are there twice while they are merged.

The archive is a few minutes behind the network. At first the node may therefore wait up to six minutes for the ledgers in between, and says so. Then it prints a line for each ledger:

```
66303668  664 transactions in 245774 us, 3.2 s after its time. The network has the same ledger 66303667
```

Without a port it only follows. A number of seconds after the port ends it by itself. `out/follow futurenet 8000` does the same for futurenet, which is so small that it stays in memory and needs no folder.

## How it knows that it is right

A node that is told the wrong thing, or that gets a single entry wrong, should notice:

1. Two nodes of the network tell it what the validators agreed on. It counts only if [the usual validators](../limits.md#the-live-view) have signed it.
2. It applies the transactions itself, contracts too, and works out the hash of the ledger, which sums up the results and the whole state.
3. What the validators agree on next names the ledger before it. If that is not the hash from step 2, the node stops and says so.

The line above means that ledger 66303667 came out the same. Each file of the first state is checked against its hash as well.

If it misses a ledger, it asks its peers for it, who remember about the last twelve. What they have forgotten comes from the archive, within about six minutes. `getHealth` says meanwhile that the state is old.

## Ask it

It answers JSON-RPC like the official server, for programs on the same computer only, and always in `base64`:

| Method | What is different from the official server |
|---|---|
| `getHealth` | An error if the state is more than 20 s old. The oldest ledger is the first that `getLedgers` can tell |
| `getLedgers` | Only the last 72 ledgers, which are about six minutes, and only those since the start. See [the whole record](#the-whole-record) |
| `getNetwork` | Has no `friendbotUrl` |
| `getLatestLedger` | Without the header and the metadata |
| `getLedgerEntries` | Nothing |
| `simulateTransaction` | Tries the call as part of the next ledger, see below. Only transactions that call a contract, and not those that only extend or restore entries |
| `getClosedLedger` | Only here: a ledger with all its transactions in short, for programs that show what happens |

Clients for the official server work as they are:

```js
const server = new rpc.Server("http://localhost:8000", { allowHttp: true });
const account = await server.getAccount("G...");
const estimate = await server.simulateTransaction(transaction);
```

It cannot send transactions, and it knows no more history than that. For that there is [the RPC server](rpc.md), or any public one.

**The next ledger.** The official server tries a call as if it were in the last ledger again. This one tries it as part of the next, where a real call would be at the earliest. A contract that looks at the time sees one that is some seconds later, and a call that makes an entry last longer may have to pay for one more ledger.

## The whole record

`getLedgers` gives each ledger with its `metadataXdr`: every transaction with its result, all entries that it changed as they were before and after, its events, and what contracts reported on the way. Programs that index the network read exactly this.

It is the same as from a server that runs stellar-core, with two exceptions. Rare failures may be explained in fewer words, as not every message of the official host is written here yet. And the official core can add `core_metrics`, which are measurements of the server that wrote them, such as the nanoseconds that a call took there. This node leaves those out.

A program that reads from here should be able to read from somewhere else too. After a restart the node has only the ledgers since then.

## How it differs from the official node

The official node is [stellar-core](https://github.com/stellar/stellar-core), and for programs [stellar-rpc](https://github.com/stellar/stellar-rpc), which runs a stellar-core inside. They do much more:

| | This node | stellar-core and stellar-rpc |
|---|---|---|
| Votes, relays, sends transactions | No | Yes |
| Serves history | The last 72 ledgers | stellar-rpc: 7 days as it comes, and more if you want |
| State on disk | The bucket files of the network with a small index | The same idea: stellar-core too reads entries straight from its bucket files |
| Database | None | SQL for some data in stellar-core, SQLite in stellar-rpc |
| Answers about the state | In the process that closes the ledgers | stellar-rpc asks its stellar-core |
| Tries a call as part of | The next ledger | The last ledger |
| Setup | One program, a folder and a port | A configuration with a quorum set and archives |
| What to have | 40 GB of disk and 3 GB of memory free, as measured here | [stellar-core](https://developers.stellar.org/docs/validators/admin-guide/prerequisites): 8 CPUs, 16 GB of memory, 100 GB of disk. [stellar-rpc](https://developers.stellar.org/docs/data/apis/rpc/admin-guide/prerequisites) for 7 days: 8 CPUs, 32 GB, 350 GB |
| In use | Since January 2027, by its authors | For years, by the whole network |

The last but one row does not compare like with like: theirs is what Stellar recommends, with room to spare and for more work, and ours is what we saw. We have not run both on the same computer, so we cannot say which one is faster.

What this node adds is a second opinion. It shares no code with stellar-core, for contracts neither, and still has to come to the same hash every five seconds. Where the two differ, one of them has a mistake.

## How it works

The network keeps its state in a list of sorted files, the buckets, and hashes that list into each ledger. The node uses the same files as its storage:

- **A small index for each file** tells where in it an entry may be. Together they take about 75 MB for 97 million entries.
- **Most entries are read from disk when a ledger needs them.** Offers, pools, the code of contracts and settings stay in memory.
- **Before a ledger closes, the node looks up what its transactions name.** If one asks for more on the way, as path payments do, the ledger starts again with that, and looks further ahead.
- **Every 64 ledgers it forgets what it read from disk**, and takes out files that nobody needs any more. Otherwise its memory would grow with every ledger.

In a program of your own, `stellar.node.Node` does all of this. `follow/` is an example.

## How it was checked

- **Each ledger** is compared with the network while the node runs, as said above. In the first hours on mainnet, on 2027-01-01, 1,414 ledgers were closed live and all had the right hash.
- **The answers** were compared with those of a public server, with calls that others had just sent. Where both tried the same call at the same ledger, results, errors, resources and fees were the same, except for [what comes from the next ledger](#ask-it).
- **The whole record** was compared with that of a public server for 68 ledgers of mainnet with 14,746 transactions, 4,104 of them calls, piece by piece. All were the same but for `core_metrics`.
- **Missed ledgers, broken downloads and files with the wrong content** are in the tests of `live/` and `follow/`.

Repeat the second and the third one with a node that runs:

```sh
python3 bench/node/compare.py http://localhost:8000 https://mainnet.sorobanrpc.com

python3 bench/node/records.py http://localhost:8000 https://mainnet.sorobanrpc.com out/records
out/apply-bench records out/records/ours.json out/records/theirs.json
```

On an Apple M5 Pro a ledger of mainnet takes 70 to 250 ms, and is there 1.5 to 3 s after its time, most of which is the vote and the way here. A call was tried in 6 ms at the median. The node takes up to 2.1 GB of memory.

## Limits

- It is not a validator and cannot become one: it does not vote, and nobody can sync from it.
- It trusts a list of usual validators in the code, which gets old.
- A new version of the protocol has to be written here first. Until then the node stops at the ledger that brings it.
- It needs a steady connection. While a large download filled ours, it fell behind by several minutes.
- It has run for hours, not for months, and only on a Mac.
