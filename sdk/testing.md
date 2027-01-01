# Testing

`stellar.testing` gives a test a network in memory, where people and contracts have names. The contracts run in [`stellar.machine`](../core/machine.md), which has the rules and prices of the network, so what happens in a test happens there too.

<!-- sdk/examples/token/token_tests.blood -->
```blood
test "coins go from hand to hand" {
  provide { stellar.testing.Local } {
    let t = coin()?
    assert t.events == [r#""@coin" ["mint","@anna"] "1000""#]
    let _ = t.call("coin", "transfer", r#"["@anna", "@ben", 300]"#)?
    assert t.events == [r#""@coin" ["transfer","@anna","@ben"] {"amount":"300"}"#]
    assert t.call("coin", "balance", r#"["@anna"]"#)? == r#""700""#
    assert t.call("coin", "balance", r#"["@ben"]"#)? == r#""300""#
    assert t.refusal("coin", "transfer", r#"["@anna", "@ben", 701]"#)? == "Error.NotEnough"
    assert t.refusal("coin", "transfer", r#"["@anna", "@ben", -1]"#)? == "Error.Negative"
  }
}
```

Here `coin` makes the network and the token:

<!-- sdk/examples/token/token_tests.blood -->
```blood
fn coin() -> stellar.testing.Stage needs { stellar.testing.Ground } fails { stellar.testing.Problem } {
  let t = stellar.testing.start()?
  t.deploy("coin", "token", r#"["@minter", 7, "A small coin", "COIN"]"#)?
  let _ = t.call("coin", "mint", r#"["@anna", 1000]"#)?
  t
}
```

- Arguments and answers are JSON. `"@anna"` stands for the address of whoever is called `anna`, and `"@anna.key"` for their public key.
- Someone who is named for the first time gets an account with lumens.
- Every call has a ledger of its own.

## What a test can do

| | |
|---|---|
| `start()`, `start_with(28)` | A new network, with the newest version of the protocol or another one from 20 on |
| `deploy(name, package, args)` | Builds a package and makes a contract of it |
| `deploy_file(name, wasm, args)` | Makes a contract of a file, whatever language it was written in |
| `deploy_asset`, `deploy_lumens` | Puts an asset or lumens there |
| `call`, `refusal`, `attempt` | Calls a function that should work, one that should refuse, or either |
| `signers` | Who agrees when a contract asks: everyone, unless there is a list |
| `events`, `logs`, `cost` | What the last call said, logged and took |
| `wait(ledgers)`, `sequence()`, `time()` | Lets time go by, and tells it |
| `kept`, `life`, `life_of` | What a contract keeps, and for how many more ledgers |

`blood map 'stellar.testing.*' --docs` lists all of it.

## Who may do what

With `signers` a test plays someone who takes what is not theirs:

<!-- sdk/examples/token/token_tests.blood -->
```blood
    t.signers = .Some(["ben"])
    for (owner, function, args) in [
      ("anna", "transfer", r#"["@anna", "@ben", 1]"#), ("anna", "burn", r#"["@anna", 1]"#),
      ("minter", "mint", r#"["@ben", 1]"#), ("minter", "set_minter", r#"["@ben"]"#),
    ] {
      assert t.refusal("coin", function, args)? == "@$owner has to agree to this call, and does not sign it"
    }
```

## When a year goes by

<!-- sdk/examples/token/token_tests.blood -->
```blood
test "coins that nobody touches for a year are still there" {
  provide { stellar.testing.Local } {
    let t = coin()?
    t.wait(365 * DAY)?
```
