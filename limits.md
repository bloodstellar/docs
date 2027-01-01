# Limits

Blood is pre-alpha, and nobody has audited this code. It is for learning, for test networks and for reading ledgers, not for keeping money safe.

## Closing ledgers

- On the public networks, no ledgers of the versions 10 to 23 and 26 to 29 have been closed whole, down to the hash of the header. In these versions that was only done with [made-up networks](core/verification.md#by-stellar-core-itself).
- The ledger that took mainnet to version 24 has not been closed itself. The engine makes the repair that belongs to it as stellar-core does, but that was shown in made-up networks.
- `apply-bench` holds the whole state in memory, and entries that are gone keep their place in it. That is enough for futurenet and for the early ledgers of testnet and mainnet. Only [the node](core/node.md) keeps the state on disk, as today's mainnet needs it.

## Contracts

- A contract writes what it logs into its file, where the official SDK leaves logs out of finished ones. Take them out before the last build.
- A function of a contract cannot be called `try_x` if there is an `x` next to it.
- Programs reach a network through Blood's own TLS, which calls itself unaudited.
- Tests and the network on your computer run contracts in `stellar.machine`, not in the official host. The two were the same in everything that was [compared](core/machine.md#what-was-compared), but try a contract on testnet before you rely on it.
- It was made on a Mac with Apple silicon. On Linux only the automatic checks run, on x86_64, and nobody has tried Windows.
- Contracts and their tests need the version of Blood that the release names. `blood` finds it by itself if it is installed or may be downloaded.

## Contracts without the official host

- It does calls of protocol 20 and later, the first version with contracts. A new version of the protocol has to be written here first, while the official host comes with it.
- A call that is only tried can go on here where the official host gives up. That one also counts work that nobody pays for, such as its reports, and stops at a limit for it. In a ledger this makes no difference.
- Little of protocol 20 and 21 is left on mainnet: 17 and 45 calls could be compared. The rest of the evidence for these two is made up.
- The network's build of version 25 was not looked at: if it stops at sums in Poseidon that overflow, the machine would differ there.
- `stellar.curves` and `stellar.lattice` are for public data only. How long they take depends on the numbers.

## The node

[Its page](core/node.md#limits) has them: it is not a validator, cannot send transactions, and keeps only the newest state and the last 72 ledgers.

## The live view

- It hears what one node passes on, and may miss transactions and ledgers.
- It checks the signatures of a ledger against a list of usual validators in the code, and not against quorum sets from the network. The list gets old.

## The network on your computer

- It forgets everything when it ends, and transactions once there are 10,000 newer ones.
- It has no `getLedgers`.
- Calls in the versions 20 to 22 are tried by the rules of the newest version, so they may ask for more than they need.
- A program that sets time limits by its own clock is too late after `wait?seconds=N`.

## The RPC server

- It only reads history. [The node](core/node.md) answers `getLedgerEntries` and `simulateTransaction`. `sendTransaction`, `getFeeStats`, `getVersionInfo` and answers with `xdrFormat: "json"` are missing.
- It serves mainnet only, and from one unbroken run of ledgers: if some are missing, it starts after the last gap.
- A search for events that has opened 1,000 ledgers ends its page there, with a cursor to go on.
- Refusals have the official codes, but not always the official words.

## Reading, consensus and the archive

- Walking checks lengths and unions, but not the enums, flags and padding inside what it passes over. Use it on ledgers from a source you trust.
- Of the calls in a transaction, `ledger/` finds the first one only, and only in ledgers that were written with diagnostic events.
- A value that holds more than 500 levels of its own kind is refused.
- The watcher listens but does little with what it hears yet: it checks each vote's signature, but does not fetch quorum sets to confirm a quorum, apply a decided ledger, or sign as a validator. The handshake uses a throwaway key and resolves one address; it does not keep a peer list or reconnect.
- The archive check hashes the files against the headers and, for a bucket file given to it, re-hashes it and reads its entries. It does not fetch the files; give it ones already downloaded.
