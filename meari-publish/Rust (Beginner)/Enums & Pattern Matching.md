---
created: "2026-07-08"
id: rust-b-enums
source: meari-course
study:
  answer: |
    enum Coin {
        Penny,
        Nickel,
        Dime,
        Quarter,
    }

    fn value_in_cents(coin: &Coin) -> u32 {
        match coin {
            Coin::Penny => 1,
            Coin::Nickel => 5,
            Coin::Dime => 10,
            Coin::Quarter => 25,
        }
    }
  kind: code
  lang: rust
  prompt: 'The `Coin` enum is already provided. Complete only `value_in_cents` by matching each variant to its value: `Penny` = 1, `Nickel` = 5, `Dime` = 10, and `Quarter` = 25.'
  hint: |
    `match` the coin and give one arm per variant (`Coin::Penny => 1`, and so on). Because every variant is listed, you won't need a `_` wildcard arm.
  starter: |
    enum Coin {
        Penny,
        Nickel,
        Dime,
        Quarter,
    }

    fn value_in_cents(coin: &Coin) -> u32 {
        0
    }
  tests:
    - assert_eq!(value_in_cents(&Coin::Penny), 1);
    - assert_eq!(value_in_cents(&Coin::Nickel), 5);
    - assert_eq!(value_in_cents(&Coin::Dime), 10);
    - assert_eq!(value_in_cents(&Coin::Quarter), 25);
subject: Rust (Beginner)
title: Enums & Pattern Matching
---

If a struct is "**A and** B **and** C" (all fields at once), an **enum** is
"**A or** B **or** C" (exactly one variant at a time). Enums plus `match` are one
of Rust's most powerful and distinctive features — they replace null checks,
type-code fields, and much of what class hierarchies do elsewhere.

## An enum is a set of variants

```rust
enum Direction {
    North,
    South,
    East,
    West,
}

let heading = Direction::North;
```

The real power appears when variants **carry data** — and each variant can carry
a *different shape* of data. A variant is not a separate type: every value below
still has the single type `Message`. The variant records which shape is present
right now.

```rust
enum Message {
    Quit,                        // no data
    Move { x: i32, y: i32 },     // named fields, like a struct
    Write(String),               // a single value
    ChangeColor(u8, u8, u8),     // a tuple of values
}
```

```
   Message
   ├── Quit                      (nothing)
   ├── Move { x, y }             (struct-like)
   ├── Write(String)             (one payload)
   └── ChangeColor(u8, u8, u8)   (tuple payload)
        exactly ONE of these at a time
```

## `match`: exhaustive pattern matching

`match` compares a value against patterns and runs the first arm that fits. Its
superpower is **exhaustiveness** — the compiler forces you to handle *every*
variant, so you can't forget a case:

```rust
fn describe(msg: Message) -> String {
    match msg {
        Message::Quit => "quitting".to_string(),
        Message::Move { x, y } => format!("moving to ({x}, {y})"),
        Message::Write(text) => format!("writing: {text}"),
        Message::ChangeColor(r, g, b) => format!("color #{r:02x}{g:02x}{b:02x}"),
    }
}
```

### Where do `x`, `y`, and `text` come from?

Nothing declares them, and that is worth pausing on. Everything to the left of
`=>` is a **pattern**, not an expression: `Message::Write(text)` does not call
anything and does not compare `text` against a variable that already exists.
A pattern asks a question and gives an instruction in one breath: *is this value
the `Write` variant? If so, take what is inside it and call that `text`.*

So the arm **creates** `text`. Three things follow from that:

- The names are yours to choose. `Message::Write(body)` is the same pattern with
  a different name for the same payload.
- Each name exists only inside its own arm, between the `=>` and the comma. `x`
  and `y` do not exist in the `Write` arm, and none of them exist after the
  `match` ends.
- The shape of the pattern matches the shape of the variant. `Move { x, y }`
  uses braces because that variant has named fields; `ChangeColor(r, g, b)` uses
  parentheses and three names because that variant holds three values; `Quit`
  takes neither, because it holds nothing to name.

When you do not want a payload, say so explicitly: `_` ignores one value and
`..` ignores the rest, as the `kind` function below does.

If you forget a variant, the program won't compile — add a new `Message` variant
later and the compiler points you at every `match` that needs updating.

Here `describe` receives `Message` by value, so matching consumes the message.
The `text` binding moves the inner `String` into that arm. Match a reference
when the caller should retain ownership:

```rust
fn kind(msg: &Message) -> &str {
    match msg {
        Message::Quit => "quit",
        Message::Move { .. } => "move",       // .. ignores these fields
        Message::Write(_) => "write",         // _ ignores one payload
        Message::ChangeColor(_, _, _) => "color",
    }
}
```

Although `msg` has type `&Message`, the patterns are still written
`Message::Quit`, not `&Message::Quit`. When you match on a reference, Rust looks
through it for you and matches the value on the other side — a convenience
called **match ergonomics**. One consequence is worth holding on to: everything
a pattern binds is then a reference too. Had the third arm been written
`Message::Write(text) => text`, that `text` would be a `&String`, not a
`String`: readable, but not movable out of a message the function only borrowed.
Because the match only borrows, the original message stays usable after
`kind(&message)`.

### The `_` catch-all

When you don't want to spell out every case, `_` matches "anything else":

```rust
let n = 3;
match n {
    1 => println!("one"),
    2 => println!("two"),
    _ => println!("something else"),   // required to be exhaustive
}
```

For numbers, a catch-all is often necessary because there are too many values
to list. For a small enum, spelling out every variant is usually better: a `_`
arm also accepts variants added in the future, so the compiler can no longer
point out that your logic may need updating.

## The same in Python

Modern Python (3.10+) has structural pattern matching that reads much like
`match`:

```python
match msg:
    case Quit():           print("quitting")
    case Move(x, y):       print(f"moving to ({x}, {y})")
    case Write(text):      print(f"writing: {text}")
    case _:                print("something else")
```

The decisive difference is **exhaustiveness**. Rust checks at compile time that
every variant is handled — forget one and the program won't build. Python's
`match` has no such check, so a missing case simply falls through at runtime.

## Later: `if let` and `let else` for one case

When you care about a *single* pattern, a full `match` is noisy. `if let` is the
concise form. Read `if let PATTERN = value` as one unit: it is not an assignment
inside a condition, it is "try this pattern against that value; if it fits, bind
its names and run the block." The pattern is on the left of the `=` and the
value on the right, the same order as the arms above.

```rust
let message = Message::Write(String::from("hello"));

// verbose
match message {
    Message::Write(text) => println!("got {text}"),
    _ => {}
}

// concise — same thing
let message = Message::Write(String::from("hello"));
if let Message::Write(text) = message {
    println!("got {text}");
}
```

`let else` handles the "bind it or bail out" pattern cleanly. It reads like an
ordinary `let` with an escape hatch bolted on: if the pattern fits, the names it
creates stay available for the *rest of the function*; if it does not fit, the
`else` block runs and must leave — by returning, breaking, or panicking — so
that afterwards those names are guaranteed to exist.

```rust
fn written_text(message: Message) -> String {
    let Message::Write(text) = message else {
        return String::from("not a written message");
    };

    text // available because the pattern matched
}
```

## Why this matters

Enums-plus-match are how Rust encodes "this value is one of a fixed set of
shapes" *in the type system*. Two of the most important types in the whole
language — `Option` and `Result` — are just enums, which is exactly why a later
lesson, [[Option & Result]], builds directly on everything here.

## A pattern both tests and unpacks

In `Message::Move { x, y } => ...`, the left side does two jobs: it checks that
the value is the `Move` variant and binds its fields to new local variables `x`
and `y`. Those names exist only in that match arm. The arrow `=>` separates the
pattern from the expression to run.

A `match` is itself an expression, so it can produce a value:

```rust
enum Light { Red, Yellow, Green }

let light = Light::Yellow;

let instruction = match light {
    Light::Red => "stop",
    Light::Yellow => "slow down",
    Light::Green => "go",
};                              // instruction == "slow down"
```

All arms must return compatible types because the whole `match` has one type.
For example, one arm cannot produce `"stop"` while another produces `42`. This
is the same rule you learned for an `if` expression, now applied to more than
two possible shapes.

## Syntax checkpoint

Begin with variants that carry no data:

```rust
enum Light { Red, Green }       // two variants, no data

let light = Light::Red;         // one value, one variant

let instruction = match light { // one arm per variant
    Light::Red => "stop",
    Light::Green => "go",
};
```

`Light::Red` means “the `Red` variant belonging to `Light`.” In each match arm,
`=>` separates a pattern from the value to produce, and the comma ends the arm.
Because `match` is an expression, its result can go on the right side of `=`.

You are ready to continue when you can write one arm per variant and explain
why omitting one is an error. The next lesson introduces two standard enums;
their unfamiliar angle brackets do not change how matching works.

## Try it

1. **Classify:** Explain why a traffic light is “red or yellow or green,” not a
   struct containing all three states.
2. **Build:** Define `Light` with `Red`, `Yellow`, and `Green`.
3. **Exhaust:** Use `match` to produce an instruction for every variant, then
   add a fourth variant and read the compiler error.
4. **Unpack:** Match a data-carrying variant and name the local variable created
   by its pattern.
5. **Shorten:** Rewrite one single-case `match` as `if let`.

> **Takeaway:** model mutually exclusive alternatives as enum variants (which can
> carry data), then handle them with `match`. Exhaustiveness turns "I forgot a
> case" from a runtime bug into a compile error.
