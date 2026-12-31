# Reading ledgers

There are two ways to read a ledger. `stellar.xdr` decodes it into values, which is comfortable. `stellar.ledger` walks over the bytes and stops only where something interesting is, which is more than five times as fast.

Try it with 256 ledgers of mainnet, which are 32 MB:

```sh
sh bench/fetch.sh data/recent 66240000 256
blood build bench.main -o out/bench-blood --release --lto full --opt 3
out/bench-blood rows data/recent/66240000.xdr.zst
```

This prints a line for each contract call: ledger, close time, transaction, fee, contract, function and arguments, the last as XDR in base64.

## Is an index still needed?

Time to search every ledger of a period for calls, without any index, once its files are in memory:

| Period | One core | All 15 cores |
|---|---|---|
| 1 hour, 720 ledgers | 0.2 s | 0.02 s |
| 1 day, 17,280 ledgers | 5 s | 0.5 s |
| 1 week, 120,960 ledgers | 37 s | 3.2 s |

The last hours need no index. The whole history does, but only a small one. A table of all calls grows by about 100 MB a day after compression, a list of the ledgers in which each contract was called by about 0.1 MB. With that list a search opens only the ledgers it needs, for about 0.3 ms each. Fetching one from the public archive took 0.3 s over a home connection, so the network sets the pace and not the decoder.

These times are from the computer described in [benchmarks](benchmarks.md).

## How it was checked

- 323 mainnet ledgers, from ledger 2 to 66,240,255: encoding gives back the same bytes, and Blood, Rust and the official crate find the same calls.
- 18,450 damaged ledgers: Blood and Rust accept the same ones and refuse the others for the same reasons. The official crate agrees on all but 23. In those a flag is neither 0 nor 1, which RFC 4506 forbids and the crate reads as false.

The commands `verify FILE...` and `damage COUNT FILE...` of both programs in `bench/` repeat this.
