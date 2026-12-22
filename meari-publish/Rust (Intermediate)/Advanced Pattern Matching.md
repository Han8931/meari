---
created: '2026-07-21'
id: rust-i-match-advanced
source: meari-course
study:
  answer: |
    fn parse_port(text: &str) -> Option<u16> {
        let Ok(port) = text.parse::<u16>() else {
            return None;
        };
        Some(port)
    }

    fn classify_status(code: u16) -> String {
        match code {
            n @ 200..=299 => format!("success:{n}"),
            n if n >= 500 => format!("server-error:{n}"),
            n => format!("other:{n}"),
        }
    }
  kind: code
  lang: rust
  prompt: 'Write `parse_port(text: &str) -> Option<u16>` using `let Ok(port) = ... else { return None; }`. Then write `classify_status(code: u16) -> String` using `n @ 200..=299` for `"success:{n}"`, a guard `n if n >= 500` for `"server-error:{n}"`, and a final binding for `"other:{n}"`.'
  starter: |
    fn parse_port(text: &str) -> Option<u16> {
        None
    }

    fn classify_status(code: u16) -> String {
        String::new()
    }
  tests:
  - assert_eq!(parse_port("8080"), Some(8080));
  - assert_eq!(parse_port("eight"), None);
  - assert_eq!(parse_port("70000"), None);
  - assert_eq!(classify_status(204), "success:204");
  - assert_eq!(classify_status(500), "server-error:500");
  - assert_eq!(classify_status(503), "server-error:503");
  - assert_eq!(classify_status(404), "other:404");
subject: Rust (Intermediate)
title: Advanced Pattern Matching
---

[[rust-b-enums|Enums & Pattern Matching]] covered the basics of `match`. Rust's
patterns go further: ranges, guards, and bindings let one `match` express rules
that would otherwise need a tangle of `if`s.

## Ranges and guards

A pattern can be a **range**, and a `match` arm can carry a **guard** — an extra
`if` that must also hold:

```rust
match n {
    0 => "zero",
    x if x < 0 => "negative",     // guard: runs only when x < 0
    1..=9 => "small",             // inclusive range 1 through 9
    _ => "big",
}
```

A guard is evaluated only after its pattern matches: first the shape has to fit,
then the `if` has to hold. If the guard fails, the arm is declined and matching
continues with the next one.

### Order matters, and guards hide the evidence

Arms are tried top to bottom, so a broad arm placed early swallows everything
after it. Usually the compiler protects you:

```rust
match n {
    _ => "catch-all",
    5 => "five",        // warning: unreachable pattern — no value can reach this
}
```

Add a guard, though, and that protection disappears:

```rust
fn ordering(n: i32) -> &'static str {
    match n {
        x if x < 10 => "small",
        5 => "exactly five",     // never runs — and NO warning
        _ => "big",
    }
}

ordering(5)     // "small"
```

A guard is an arbitrary expression, so the compiler will not try to prove what
it does or does not cover. It cannot tell that `x < 10` already claims `5`, so
it says nothing, and the dead arm looks perfectly healthy. Swapping the two
lines gives `"exactly five"`.

The habit that avoids this: **specific arms before general ones**, guarded arms
included. When an arm you expected to fire never does, suspect a guard above it
before you suspect the pattern itself.

For the same reason, guards never make a non-exhaustive `match` exhaustive. The
compiler will not accept `x if x >= 0` and `x if x < 0` as covering every
integer, so keep an unguarded fallback whenever other values are possible.

## Binding with `@`

`name @ pattern` matches the pattern *and* captures the value in `name`:

```rust
match code {
    n @ 200..=299 => println!("success ({n})"),
    n => println!("other ({n})"),
}
```

The reason `@` exists is that those two jobs are normally split between
different kinds of pattern, and some patterns only do the testing half. A bare
`n` binds but tests nothing. A range like `200..=299` tests but binds nothing —
so inside that arm you would have no name for the matched value, even though you
just proved something about it. `@` is the glue:

```rust
n @ 200..=299
^   ^^^^^^^^^
|   the test
the binding
```

Without it you end up re-fetching the value you already had, which is why the
alternative spelling is clumsier and easy to get wrong:

```rust
code if (200..=299).contains(&code) => println!("success ({code})"),
```

`@` is most useful exactly where a pattern is doing real testing work: ranges
like this one, and nested patterns such as `Message::Move { x: x @ 0..=10, .. }`
where you want both the check and the inner value.

## Or-patterns with `|`

One arm can accept several alternatives, which keeps related cases on one line
rather than duplicating a body:

```rust
fn is_vowel(c: char) -> bool {
    matches!(c, 'a' | 'e' | 'i' | 'o' | 'u')
}

match code {
    400 | 401 | 403 | 404 => "client error",
    _ => "other",
}
```

The alternatives may be mixed with ranges (`0 | 2..=9`). The one rule: every
alternative must bind exactly the same names, since the arm's body has to work
whichever one matched.

## `let ... else`

When you only care about the success case, `let else` binds it or bails out in
the failing case — no nesting:

```rust
let Ok(port) = "8080".parse::<u16>() else {
    return;                       // not a number: give up here
};
// `port` is in scope from here on
```

[[rust-b-enums|Enums & Pattern Matching]] introduced the form; the rule worth
adding here is **why the `else` block must diverge**. Look at what the statement
promises: after it, `port` exists. The compiler enforces that promise literally.
If the pattern did not match there is no value to call `port`, so the only way
the `else` block can be acceptable is by never reaching the following line —
`return`, `break`, `continue`, or a panic.

So this is rejected, and the error names exactly that requirement:

```rust
let Ok(port) = text.parse::<u16>() else {
    0        // error: `else` clause of `let...else` does not diverge
};
```

Falling out of the block with a value is not an option, because `let else` has
no mechanism to use it — unlike `unwrap_or(0)`, which is the right tool when a
default is what you actually want. Use `let else` for "bind it or leave", and
`unwrap_or`/`unwrap_or_else` for "bind it or substitute".

## Your turn

1. **Order arms:** Predict what `ordering(5)` returns, then say why the compiler
   warns about an unreachable arm in the unguarded version but stays silent in
   the guarded one.
2. **Separate jobs:** In `n @ 200..=299`, identify the test and the new binding,
   and say which half a bare `200..=299` would be missing.
3. **Explain divergence:** State why the `else` block of `let ... else` must
   leave the surrounding flow with `return`, `break`, `continue`, or panic.
4. **Implement:** Parse a port with `let ... else`, then classify status codes
   with a range binding, guard, and fallback.
