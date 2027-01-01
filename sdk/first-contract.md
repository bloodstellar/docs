# Your first contract

This page takes a counter from an empty folder to testnet. It takes about ten minutes, most of it waiting for Rust.

## What you need

- [Blood](https://github.com/anomalyco/blood) 0.0.30, on a Mac with Apple silicon or on Linux with x86_64
- `wasm-ld`, from [LLD](https://lld.llvm.org) 23 or newer: `brew install lld`, or `clang-23` and `lld-23` from [apt.llvm.org](https://apt.llvm.org) on Ubuntu, whose own LLVM is too old. Homebrew does not put it on your path, so run `export PATH="$(brew --prefix lld)/bin:$PATH"` too.
- [Rust](https://rustup.rs) and git, to build the official contract host for the tests

## Get the tools

```sh
git clone --branch v0.2.0 https://github.com/bloodstellar/sdk
cd sdk
blood build contract.main -o out/contract
export PATH="$PWD/out:$PATH"
export LIBRARY_PATH=$(sh tools/host.sh)
cd ..
```

The last export tells the linker where the host is. It takes two minutes the first time and is needed for tests only.

## Start a project

```sh
contract new hello
```

This makes a folder `hello` with three files and a `.gitignore`. The name is also that of the package, so it takes small letters, digits and `_`. `package.blood` says what the contract uses and what each part may do:

<!-- project package.blood -->
```blood
Package {
  name: "hello"
  version: "0.1.0"
  toolchain: "0.0.30"
  ffi: Ffi { symbols: ["contract"] }
  deps: [
    Dep {
      name: "stellar.sdk"
      source: .Git { url: "https://github.com/bloodstellar/sdk.git", tag: "v0.2.0", path: "lib" }
      allow_ffi: true
    }
  ]
  test_deps: [
    Dep {
      name: "stellar.testing"
      source: .Git { url: "https://github.com/bloodstellar/sdk.git", tag: "v0.2.0", path: "testing" }
      caps: [.Env, .Fs, .Process]
      allow_ffi: true
    }
  ]
  test_caps: [.Env, .Fs, .Process]
  grants: [
    Grant {
      via: ["stellar.testing", "stellar.build"]
      source: .Git { url: "https://github.com/bloodstellar/sdk.git", path: "build" }
      caps: [.Env, .Fs, .Process]
    }
    Grant {
      via: ["stellar.testing", "stellar.host"]
      source: .Git { url: "https://github.com/bloodstellar/core.git", path: "host" }
      allow_ffi: true
    }
  ]
}
```

`main.blood` is the contract:

<!-- project main.blood -->
```blood
namespace hello

/// Counts how often it was called.
@derive(stellar.sdk.Contract)
pub service Counter {
  /// Adds one, and says how many there are by now.
  fn increment() -> u32

  /// How many there are.
  fn count() -> u32
}

const COUNT: stellar.sdk.Item<u32> = stellar.sdk.Item.instance("COUNT")

pub layer Counter.Live: Counter needs { stellar.sdk.Env, stellar.sdk.Storage } {
  fn increment() -> u32 {
    let count = (COUNT.get() ?? 0) + 1
    COUNT.put(count)
    count
  }

  fn count() -> u32 { COUNT.get() ?? 0 }
}

@export("contract")
@target(os: "wasm")
pub fn contract(op: u32, args: stellar.sdk.Args) -> u64 needs { stellar.sdk.Host } { run(op, args) }

@inline(never)
fn run(op: u32, args: stellar.sdk.Args) -> u64 needs { stellar.sdk.Host } {
  provide { stellar.sdk.OnChain.Live, Counter.Live } { Counter.call(op, args) }
}
```

The service is what others see, and the layer is what it does. The last two functions are the same in every contract, except for the names.

`hello_tests.blood` tries it on a network in memory:

<!-- project hello_tests.blood -->
```blood
namespace hello

test "the counter counts its calls" {
  provide { stellar.testing.Local } {
    let t = stellar.testing.start()?
    t.deploy("counter", "hello", "[]")?
    assert t.call("counter", "count", "[]")? == "0"
    for n in 1..4 { assert t.call("counter", "increment", "[]")? == "$n" }
    assert t.call("counter", "count", "[]")? == "3"
  }
}
```

## Test and build it

In `hello`:

```sh
blood pkg lock
blood test
contract build hello
```

`contract build` writes `out/contracts/hello.wasm`, which has 498 bytes. The linker may warn that it does not find a folder in Blood's cache. That is fine as long as `LIBRARY_PATH` is set.

## Put it on testnet

```sh
export STELLAR_SECRET_KEY=$(contract key)
contract fund
contract deploy out/contracts/hello.wasm
```

`contract key` makes a new key, and `contract fund` asks testnet for lumens for it. They are worth nothing. `deploy` prints the address of the contract, which begins with C:

```sh
contract call C... increment
contract ask C... count
```

`call` makes a transaction, and `ask` only looks what the answer would be.

## Next

- [Writing contracts](writing-contracts.md)
- [Testing](testing.md)
