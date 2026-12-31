# Checking the archive

A ledger is tied to its neighbours and to its contents by hashes. `archive/` reads the files of the public history archive and checks them. It unpacks each gzip file itself, checking the CRC and length in the trailer, and then checks four things:

- **The header chain.** A ledger's hash is the SHA-256 of its header, and each header holds the hash of the ledger before it. The check recomputes every hash and follows the links from one file to the next, so the sequence runs unbroken.
- **The transaction sets.** Each header names the hash of its transaction set. The check hashes the stored set the way stellar-core does: a modern (generalized) set as its own bytes, an older one as the previous-ledger hash followed by each transaction.
- **The results.** Each header names the hash of its results, which the check recomputes from the stored result set.
- **The bucket list.** The archive state lists the hashes of the buckets that hold the whole ledger state. The check folds them into one hash the way stellar-core does, the live buckets and, since the protocol added it, the hot-archive buckets, and compares it to what the checkpoint header names. Given a bucket file, it also reads the state entries inside and checks that the file's own bytes hash to the name the archive gives it.

```sh
blood build arc_bench.main -o out/arc-bench --release --opt 2
out/arc-bench check ledger-*.xdr.gz transactions-*.xdr.gz results-*.xdr.gz stellar-history.json
```

That everything matches also means the codec gives back each header, transaction, result and set its exact original bytes. It holds on real files from the first ledger to the latest, on both networks and across protocol eras:

- The genesis checkpoint, ledgers 1 to 63: every header hash and link right, and its one transaction set, results and bucket list all match.
- A recent mainnet checkpoint, ledgers to 66,266,367: 64 headers, 64 transaction sets, 64 results and the bucket list, all right.
- A recent testnet checkpoint: the same, all right.

The files come from `history.stellar.org`. `blood test` checks the small files kept in `archive/testdata`, both eras, and that a single flipped byte in a header is caught.
