# The program `contract`

It makes the file of a contract, puts it on a network and calls it. [Your first contract](first-contract.md) says how to build it.

| Command | What it does |
|---|---|
| `contract new NAME` | Starts a project in the folder `NAME`, with a contract that counts and a test for it |
| `contract build PACKAGE [FILE]` | Makes the file of a contract, by default `out/contracts/PACKAGE.wasm`. Each `--note NAME=TEXT` puts a note in it that everyone can read. |
| `contract sizes PACKAGE` | Shows which functions take the most room in it |
| `contract shrink FILE SMALLER` | Writes a contract in any language with less code |
| `contract show FILE\|ADDRESS` | Writes what a contract offers, in Blood |
| `contract key` | Prints a new secret key |
| `contract fund` | Asks a test network for an account with lumens |
| `contract deploy FILE [ARGUMENTS]` | Makes a contract on the network, and prints its address |
| `contract deploy ASSET` | Makes the contract of an asset, if nobody has yet |
| `contract asset ASSET` | Prints the address of the contract of an asset |
| `contract ask ADDRESS FUNCTION [ARGUMENTS]` | Prints what a call would give back, without doing it |
| `contract call ADDRESS FUNCTION [ARGUMENTS]` | Calls a contract, and prints what it gives back |

`ARGUMENTS` is JSON: a list, or an object with the names of the parameters. `ASSET` is a code and its issuer, such as `USDC:G...`, or `native` for lumens.

```sh
contract deploy out/contracts/token.wasm '["G...", 7, "A small coin", "COIN"]'
contract call C... mint '{"to": "G...", "amount": 1000}'
contract ask C... balance '["G..."]'
```

## Settings

| Variable | Meaning |
|---|---|
| `STELLAR_SECRET_KEY` | The secret key of the account that signs and pays, for `fund`, `deploy` and `call` |
| `STELLAR_RPC_URL` | The server to ask, by default one for testnet |
| `STELLAR_MOST_FEE` | The most lumens that a transaction may cost: by default 5, and 200 to put a file on the ledger |

Keep the key of an account that holds real money out of this program. It has not been audited, and neither has the TLS that it uses.
