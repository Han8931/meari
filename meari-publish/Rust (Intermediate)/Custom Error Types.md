---
created: '2026-07-21'
id: rust-i-custom-errors
source: meari-course
study:
  answer: |
    use std::error::Error;

    #[derive(Debug, PartialEq)]
    enum ParseError {
        Empty,
        NotANumber(String),
    }

    impl std::fmt::Display for ParseError {
        fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
            match self {
                ParseError::Empty => write!(f, "input was empty"),
                ParseError::NotANumber(s) => write!(f, "'{s}' is not a number"),
            }
        }
    }

    impl Error for ParseError {}

    fn parse_u32(s: &str) -> Result<u32, ParseError> {
        let s = s.trim();
        if s.is_empty() {
            return Err(ParseError::Empty);
        }
        s.parse::<u32>().map_err(|_| ParseError::NotANumber(s.to_string()))
    }
  kind: code
  lang: rust
  prompt: 'Define `enum ParseError { Empty, NotANumber(String) }` (derive `Debug, PartialEq`), implement `std::fmt::Display` and `std::error::Error` for it, and write `parse_u32(s: &str) -> Result<u32, ParseError>` that trims `s`, errors `Empty` on blank input, and `NotANumber` when it isn''t a `u32`.'
  starter: |
    use std::error::Error;

    #[derive(Debug, PartialEq)]
    enum ParseError {
        Empty,
        NotANumber(String),
    }

    // impl std::fmt::Display and Error for ParseError, then parse_u32

    fn parse_u32(s: &str) -> Result<u32, ParseError> {
        Ok(0)
    }
  tests:
  - assert_eq!(parse_u32("42"), Ok(42));
  - assert_eq!(parse_u32("  7 "), Ok(7));
  - assert_eq!(parse_u32(""), Err(ParseError::Empty));
  - assert_eq!(parse_u32("abc"), Err(ParseError::NotANumber("abc".to_string())));
  - 'assert_eq!(format!("{}", ParseError::Empty), "input was empty");'
  - 'fn assert_error<E: std::error::Error>() {} assert_error::<ParseError>();'
subject: Rust (Intermediate)
title: Custom Error Types
---

[[rust-b-question|Error Propagation & Panics]] used `Result` with ready-made
error types. Real programs define their *own* error type — usually an `enum` of
everything that can go wrong — so callers can tell the cases apart.

## An error enum

```rust
#[derive(Debug, PartialEq)]
enum ParseError {
    Empty,
    NotANumber(String),
}
```

## Make it a proper error

Two traits turn an enum into a first-class error. `Display` gives a human
message. `std::error::Error` is the shared vocabulary that the rest of Rust uses
to mean "this is an error" — and `Error` requires `Display` + `Debug`, which is
why we add both:

```rust
impl std::fmt::Display for ParseError {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        match self {
            ParseError::Empty => write!(f, "input was empty"),
            ParseError::NotANumber(s) => write!(f, "'{s}' is not a number"),
        }
    }
}

impl std::error::Error for ParseError {}     // default methods are enough
```

### What the empty `impl` buys you

That `impl` block has no body, which makes it look like a formality. It is not —
it is the thing that lets your type stand in for *any* error. The payoff is
`Box<dyn Error>`, the trait object from
[[rust-i-trait-objects|Trait Objects & Dynamic Dispatch]], used here as a return
type meaning "some error; the caller will decide how much it cares":

```rust
fn run() -> Result<u32, Box<dyn Error>> {
    let a = parse_u32("10")?;       // fails with ParseError
    let b: u32 = "32".parse()?;     // fails with ParseIntError — a different type
    Ok(a + b)
}
```

Two unrelated error types flow out of one function through one return type, and
`?` accepts both. Without `impl Error for ParseError`, the first `?` would not
compile. You also inherit `source()`, which returns `Option<&dyn Error>` and
defaults to `None` — that is what "default methods are enough" means. A variant
that wrapped an underlying error would override `source` to return it, letting a
caller walk the chain of causes down to the root.

`Display` and `Debug` stay distinct throughout:

```rust
let e = parse_u32("abc").unwrap_err();
println!("{e}");      // 'abc' is not a number   — for a person
println!("{e:?}");    // NotANumber("abc")       — for you, in a log or a test
```

Keep the roles separate:

| Piece | Audience | Purpose |
| ----- | -------- | ------- |
| enum variants | program | structured cases callers can match |
| `Debug` | developers | diagnostic representation |
| `Display` | people | readable message |
| `Error` | generic error-handling code | common error contract and optional source chain |

Returning only strings throws away the structured distinction between empty and
invalid input. An enum preserves it while still providing a message.

## Your turn

1. **Classify:** Identify the structured case and human message for each variant.
2. **Fill:** Implement `Display`, then verify `{}` and `{:?}` serve different
   purposes.
3. **Satisfy the contract:** Implement `Error` and explain why `Debug` and
   `Display` are required first.
4. **Implement:** Write `parse_u32`, preserving empty and non-numeric failures as
   different variants.
