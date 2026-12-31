# A network of your own

The program `sandbox` in `sdk` runs a network on this computer, where the official tools look for a local one. It needs no Docker and no database, and is ready at once.

```sh
blood build sandbox.main -o out/sandbox --release
out/sandbox   # stays running, on port 8000
```

In a second terminal, with `stellar-cli`:

```sh
stellar keys generate anna --network local --fund
stellar contract deploy --wasm out/contracts/counter.wasm --source anna --network local
stellar contract invoke --id C... --source anna --network local -- increment
```

A ledger closes every five seconds, and at once for each transaction, so nobody waits for one. What the official node would not let in is refused here too, with the same answer. Whoever wants more time to go by says so, for example to see what happens when nobody pays for a contract any more:

```sh
curl -X POST 'localhost:8000/wait?ledgers=1000000'   # about two months of ledgers
curl -X POST 'localhost:8000/wait?seconds=86400'     # a day on the clock
```

`contract` uses it with `STELLAR_RPC_URL=http://localhost:8000/rpc`, and programs with `@stellar/stellar-sdk` do with `new rpc.Server("http://localhost:8000/rpc", { allowHttp: true })`. `out/sandbox 8000 28` starts with version 28 of the protocol. Any version from 20 on will do, and contracts run in the host that the network had then.

It forgets everything when it ends. [Limits](../limits.md#the-network-on-your-computer) says what it lacks.
