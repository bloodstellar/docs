# An RPC server

`rpc` answers questions about ledgers, with the same bytes as the official server, [stellar-rpc](https://github.com/stellar/stellar-rpc) 30.0.1. It needs neither a database nor a Stellar node, and only reads history: it cannot send transactions.

## Start it

```sh
sh bench/fetch.sh data/recent 66240000 256
blood build rpc.main -o out/rpc --release --lto full --opt 3
out/rpc data/recent
```

The whole server is that one file, `out/rpc`. On a Mac with Apple silicon it has 1.1 MB, as `ls -lh out/rpc` shows.

This serves 256 ledgers of 2026-12-28 on port 8000, for programs on the same machine only:

```sh
curl -s localhost:8000 -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"getTransactions","params":{"startLedger":66240000,"pagination":{"limit":2}}}'
```

To serve mainnet live, keep a directory up with Stellar's public archive and serve that one:

```sh
sh rpc/follow.sh data/live   # stays running, and says when the server can start
out/rpc data/live 8001       # in a second terminal
```

A ledger can be asked for 10 to 16 seconds after it closes. A day of ledgers takes about 2 GB, and nothing deletes old ones.

## What it answers

`getHealth`, `getNetwork`, `getLatestLedger`, `getLedgers`, `getTransaction`, `getTransactions` and `getEvents`, with the same bytes as the official server, [stellar-rpc](https://github.com/stellar/stellar-rpc) 30.0.1. Clients for that one work as they are, for example `@stellar/stellar-sdk`:

```js
const server = new rpc.Server("http://localhost:8000", { allowHttp: true });
```

When it starts, it walks through all ledgers once and notes which ledger holds which transactions, contracts and topics. Apart from this small index it only keeps the last eight ledgers that each core used. Everything else is cut out of the ledger files when somebody asks. The official server decodes every ledger and writes it into a SQLite database instead. For the full history, the Stellar Development Foundation is working on a server that [finds transactions by such an index too](https://github.com/stellar/stellar-rpc/blob/v30.0.1/design-docs/gettransaction-full-history-design.md), written in Go.

## How it was checked

- It gives the same bytes as the official server for every page of 256 recent ledgers and of eight older periods, from ledger 2 to 59,000,063, for every transaction by its hash and for thousands of random event searches. All of these ledgers have metadata of version 4, as the archive was written anew. Versions 1 to 3 were made from them with Stellar's Go library, and give the same bytes too.
- 52,634 damaged ledger files never brought the server down. It names the file and goes on with the others.

`python3 bench/rpc/compare.py` repeats the first one. [Benchmarks](benchmarks.md#the-server) says how to build the official server for it.
