# Costs

Four examples and `exercise`, a contract that uses all types, with twins in Rust that do the same. Those are built with `soroban-sdk` 30.1.0 and the official optimizer. Prices are those of the public network in version 30.

| Contract | Bytes, Blood | Rust | Lumens to put it on the ledger, Blood | Rust | Instructions of a call, Blood | Rust |
|---|---|---|---|---|---|---|
| counter, `increment` | 498 | 726 | 1.62 | 1.79 | 142,804 | 279,123 |
| token, `transfer` | 6,250 | 7,062 | 8.19 | 9.95 | 1,320,122 | 1,477,780 |
| pool, `swap` | 8,623 | 9,357 | 11.50 | 13.63 | 2,217,097 | 2,350,615 |
| account, `pay` | 5,279 | 6,681 | 5.65 | 6.81 | 2,337,225 | 2,458,993 |
| exercise, `everything` | 13,199 | 16,144 | 16.49 | 22.14 | 689,602 | 747,766 |

- **Putting it on the ledger is where money is saved.** What a call costs is nearly all rent and writing, which is the same in both languages. The difference is less than 0.00001 lumens a call.
- **The gain comes from the last step, not from the language.** The network charges for a file by the memory that it takes there, which depends on the number of instructions, functions and imports more than on bytes. `contract build` rewrites what the compiler has made by these prices. Before that step most of these contracts would cost more than their twins, and after it they cost 10 to 26% less.
- **That step works for other languages too.** `contract shrink FILE SMALLER` saves 0.3 to 8% of that memory for the twins in Rust, which have been through the official optimizer. For 191 contracts of mainnet it is 7% in all, 3% for the one in the middle, and up to 57% for those that nobody had optimized.

To repeat this in `sdk`, with `stellar-cli`:

```sh
for name in counter token pool account exercise tour; do
  out/contract build $name
  (cd bench/contracts && stellar contract build --package $name --out-dir ../../out/rust)
done
blood build bench.sdk.main -o out/bench-sdk
out/bench-sdk out/contracts out/rust
```

These numbers were measured with the official host. The program now runs on `stellar.machine`, which counts the same, on every computer.

## Do both do the same?

For each contract the tests make the same calls to the one in Blood and to the one in Rust, and compare answers, events, errors and what the contracts say about themselves. Then they ask both for whatever comes to mind: random functions with random arguments. The longest run had 3,000 such calls for each contract, and all ended the same. `tour`, the sixth one, is there to try what the others do not: together they use 196 of the 200 functions that the host has for contracts.

## Does smaller code do the same?

As many random calls went to the code before and after the last step. And 119 contracts of mainnet did the same with smaller code: in all 52,687 calls that could be repeated, the results, events and entries were the recorded ones. Another 17 had failed on mainnet for asking for too few resources, which are enough for smaller code.

To repeat the second part, take the code out of a recorded stretch of mainnet, make it smaller, and run the calls again. In `core`, with `contract` from `sdk` on your path:

```sh
python3 bench/calls.py data/calls/66240063 66240063
out/apply-bench codes data/calls/66240063 66240063 out/codes
mkdir -p out/smaller
for file in out/codes/*.wasm; do contract shrink "$file" "out/smaller/$(basename "$file")"; done
out/apply-bench calls data/calls/66240063 66240063 out/smaller
```
