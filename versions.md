# Versions

Three things change here: our own code, the language, and the network. Each has a number of its own.

| Release | Blood | Stellar protocol | Compared with |
|---|---|---|---|
| core 0.5.0 | 0.0.30 | 0 to 30 | stellar-core 30.0.0, stellar-rpc 30.0.1, the contract hosts of protocol 20 to 30 |
| core 0.4.0 | 0.0.30 | 0 to 30 | stellar-core 30.0.0, stellar-rpc 30.0.1, the contract hosts of protocol 20 to 30 |
| core 0.3.0 | 0.0.30 | 0 to 30 | stellar-core 30.0.0, stellar-rpc 30.0.1, the contract hosts of protocol 20 to 30 |
| sdk 0.3.0 | 0.0.30 | 20 to 30, with core 0.3.0 | soroban-sdk 30.1.0, stellar-cli 30.1.0 |
| core 0.2.0 | 0.0.30 | 0 to 30 | stellar-core 30.0.0, stellar-rpc 30.0.1, the contract hosts of protocol 20 to 29 |
| sdk 0.2.0 | 0.0.30 | 20 to 30, with core 0.2.0 | soroban-sdk 30.1.0, stellar-cli 30.1.0 |
| core 0.1.0 | 0.0.28 | 0 to 30 | stellar-core 30.0.0, stellar-rpc 30.0.1 |
| sdk 0.1.0 | 0.0.28 | 20 to 30, with core 0.1.0 | soroban-sdk 30.1.0, stellar-cli 30.1.0 |

## Our numbers

`core` and `sdk` have their own releases, `vX.Y.Z`, with rules from [Semantic Versioning](https://semver.org). Before 1.0:

- **The last number** goes up for fixes. You can always take it.
- **The middle number** goes up when your code may have to change: we changed something, moved to another version of Blood, or added a version of the protocol. The changelog says what to do.

After 1.0 the first number will be the newest protocol version that a release knows, as it is with Stellar's own programs. We will only call something 1.0 when Blood is stable and others have reviewed the code.

A release never changes a contract that is on a network already. Its code stays as it is until its owner upgrades it.

## Blood

Blood is pre-alpha, and any new version may stop compiling this code. So each release names one exact version of it, in `toolchain` in `workspace.blood`, and `package.lock` fixes the content of every package. With both, a release builds the same in a year.

When there is a new Blood, a branch moves to it and has to pass the same checks as before. Then it becomes the next middle number. A weekly check already tries the newest Blood on `main`, to show early what will break.

Your own project should name the same version as the release that it uses.

## The protocol

A new protocol version comes to testnet first. Support for it is a new middle number, and only after our ledgers are the same as those of the stellar-core release that brings it. Older protocol versions stay, since old ledgers need them.

## core and sdk

`sdk` names an exact release of `core`, never a branch. A new `core` reaches `sdk` with a release of its own.

## Moving to a new release

1. Read the changelog.
2. Change the tag in your `package.blood`, and `toolchain` if the table above says so.
3. Run `blood pkg update` and your tests.
