# Writing contracts

The code on this page is from the [examples](https://github.com/bloodstellar/sdk/tree/v0.3.0/examples). Names from the library are written in full, as everywhere in Blood: `stellar.sdk.Address`.

## What others see, and what it does

A `service` with `@derive(stellar.sdk.Contract)` is what a contract offers. Its comments and types end up in the file, where tools and other contracts find them. A `layer` is what it does. A function called `constructor` runs once, when the contract is made.

What the layer `needs` is what it can do:

| Service | For |
|---|---|
| `stellar.sdk.Env` | Values that live in the host, such as lists, texts and large numbers |
| `stellar.sdk.Storage` | Keeping things |
| `stellar.sdk.Ledger` | The number and the time of the ledger, and the contract's own address |
| `stellar.sdk.Auth` | Asking whether someone agrees |
| `stellar.sdk.Events` | Telling the world |
| `stellar.sdk.Calls` | Calling other contracts |
| `stellar.sdk.Crypto` | Hashes and signatures |
| `stellar.sdk.Deploy` | Making contracts, and changing the code of this one |
| `stellar.sdk.Random` | Chance, which those who make ledgers can foresee |

`stellar.sdk.OnChain` stands for all of them. The compiler refuses a contract that does more than it says.

## Keeping things

An `Item` is one value, and a `Table` has one for each key:

<!-- sdk/examples/token/main.blood -->
```blood
const MINTER: stellar.sdk.Item<stellar.sdk.Address> = stellar.sdk.Item.instance("Minter")
const ABOUT: stellar.sdk.Item<About> = stellar.sdk.Item.instance("About")
const BALANCES: stellar.sdk.Table<stellar.sdk.Address, stellar.sdk.I128> = stellar.sdk.Table.persistent("Balance")
const ALLOWANCES: stellar.sdk.Table<(stellar.sdk.Address, stellar.sdk.Address), Allowance> = stellar.sdk.Table.temporary("Allowance")
```

- `instance` keeps it with the contract itself. It is read with every call, so it suits what is small and always needed.
- `persistent` gives it an entry of its own. When nobody pays for it any more it is archived, and can be restored.
- `temporary` is cheaper, and gone for good at the end of its life.

Entries live for a number of ledgers. The token gives everyone who gets or spends coins another month:

<!-- sdk/examples/token/main.blood -->
```blood
fn set(who: stellar.sdk.Address, amount: stellar.sdk.I128) needs { stellar.sdk.Env, stellar.sdk.Storage } {
  BALANCES.put(who, amount)
  BALANCES.extend(who, 29 * DAY, 30 * DAY)
}
```

## Asking for permission

`require_auth` stops the call unless that address has agreed to it, with exactly these arguments:

<!-- sdk/examples/token/main.blood -->
```blood
  fn burn(from: stellar.sdk.Address, amount: stellar.sdk.I128) fails { Error } {
    stay_alive()
    from.require_auth()
    take(from, amount)?
    Burn { from, amount }.publish()
  }
```

## Telling the world

A struct becomes an event. What is marked as a topic can be searched for:

<!-- sdk/examples/token/main.blood -->
```blood
@derive(stellar.sdk.Event, Copy)
pub struct Transfer {
  @stellar.sdk.Event(topic: true) pub from: stellar.sdk.Address
  @stellar.sdk.Event(topic: true) pub to: stellar.sdk.Address
  /// The number of the one behind the address, if it stands for many.
  pub to_muxed_id: Option<u64>
  pub amount: stellar.sdk.I128
}
```

`Transfer { .. }.publish()` sends it.

## Refusing

The errors of a contract are an enum, and `fail` ends the call with one of them. All that the call has changed is undone:

<!-- sdk/examples/token/main.blood -->
```blood
/// Why the token refuses something.
@derive(stellar.sdk.Failure, Copy)
pub enum Error {
  /// An amount below zero.
  Negative
  /// More than there is.
  NotEnough
  /// More than was allowed.
  NotAllowed
  /// An end that has passed already.
  TooLate
}
```

<!-- sdk/examples/token/main.blood -->
```blood
fn not_negative(amount: stellar.sdk.I128) fails { Error } { if amount.is_negative() { fail .Negative } }
```

## Types of your own

`@derive(stellar.sdk.Value)` lets a struct or an enum be an argument, an answer, or something to keep:

<!-- sdk/examples/token/main.blood -->
```blood
/// What the token is called and how its amounts are written.
@derive(stellar.sdk.Value, Copy)
struct About { decimals: u32, name: stellar.sdk.String, symbol: stellar.sdk.String }
```

## Calling others

`contract show C...` writes what any contract on the network offers as a service in Blood. With that in a file, `provide { Other.At(address) } { Other.act(..) }` calls it. `Other.try_act(address, ..)` goes on when the other one fails.

## An account that decides itself

A contract with a function `check_auth` can be an account. The network asks it whenever something wants its permission. [examples/account](https://github.com/bloodstellar/sdk/tree/v0.3.0/examples/account) belongs to several people, and enough of them have to sign.

## Good to know

- What a contract logs is written into its file, where the official SDK leaves logs out of finished ones. Take them out before the last build.
- A function cannot be called `try_x` if there is an `x` next to it.
