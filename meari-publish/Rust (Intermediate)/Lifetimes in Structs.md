---
created: '2026-07-21'
id: rust-i-lifetime-structs
source: meari-course
study:
  answer: |
    struct Parser<'a> {
        input: &'a str,
    }

    impl<'a> Parser<'a> {
        fn new(input: &'a str) -> Self {
            Parser { input }
        }

        fn first_word(&self) -> &'a str {
            self.input.split_whitespace().next().unwrap_or("")
        }
    }
  kind: code
  lang: rust
  prompt: 'Define `struct Parser<''a>` holding `input: &''a str`. Give it `Parser::new(input: &''a str) -> Self` and `first_word(&self) -> &''a str` returning the first whitespace-separated word (or `""` if there is none).'
  starter: |
    struct Parser<'a> {
        input: &'a str,
    }

    impl<'a> Parser<'a> {
        fn new(input: &'a str) -> Self {
            Parser { input }
        }

        fn first_word(&self) -> &'a str {
            ""
        }
    }
  tests:
  - assert_eq!(Parser::new("hello world").first_word(), "hello");
  - assert_eq!(Parser::new("  spaced  out").first_word(), "spaced");
  - assert_eq!(Parser::new("").first_word(), "");
  - 'let owned = String::from("borrowed input"); let parser = Parser::new(&owned); assert_eq!(parser.first_word(), "borrowed"); assert_eq!(owned.len(), 14);'
subject: Rust (Intermediate)
title: Lifetimes in Structs
---

A struct can hold a reference instead of owning its data — useful when you want a
lightweight view over something that lives elsewhere. But a struct holding a
reference must promise not to outlive what it points to, and you state that
promise with a lifetime, just like on a function.

## Declaring the lifetime

Put `<'a>` after the struct name and tag the borrowed field with it:

```rust
struct Excerpt<'a> {
    text: &'a str,          // this struct may not outlive `text`
}
```

Now `Excerpt` is only valid for as long as the string it borrows. The compiler
enforces that for you — a dangling `Excerpt` simply won't compile.

The lifetime parameter is part of the struct's type, but it stores no timestamp
or counter at runtime. It is compile-time evidence connecting the view to its
source. Because `Excerpt` borrows, constructing one does not move or copy the
underlying string data.

Trace construction as two values with different jobs:

```
String `source` owns UTF-8 bytes
        ▲
        │ borrowed as &'a str
Excerpt<'a> stores the reference, not the bytes
```

Dropping the `Excerpt` never drops the source text. Dropping the source while
the `Excerpt` might still be used is rejected.

## Methods on a borrowing struct

The `impl` block repeats the lifetime, and methods can hand back references that
share it:

```rust
impl<'a> Excerpt<'a>     // declare 'a, then write the type being implemented
//  ^^^^         ^^^^
//  declares     uses it
```

Those two `<'a>` are the same pair of jobs as the two `<T>` in `impl<T> Point<T>`
from [[rust-b-generics|Generics]]. The first **declares** the label — "this block
is written for some lifetime, and I am calling it `'a`" — and the second **uses**
it to name which type the block is about: `Excerpt<'a>`, for every choice of
`'a`. A lifetime is a generic parameter like any other; it just happens to be
spelled with a tick.

```rust
impl<'a> Excerpt<'a> {
    fn new(text: &'a str) -> Self {
        Excerpt { text }
    }

    fn shout(&self) -> &'a str {
        self.text            // returns a reference living as long as the original
    }
}
```

There are two lifetimes involved in `shout`: the usually short borrow of
`&self`, and `'a`, the lifetime of the text stored inside the struct. Writing
`-> &'a str` says the returned slice comes from that stored text, not from the
temporary borrow of the `Excerpt` handle.

This can let a returned reference remain usable after the struct value itself
is dropped, provided the original text is still alive:

```rust
let text = String::from("an important sentence");
let first;
{
    let excerpt = Excerpt { text: &text };
    first = excerpt.shout();
}
println!("{first}");             // valid: `text` is still alive
```

## Borrowing struct or owning struct?

A borrowing struct avoids allocation and is ideal for a temporary view, parser,
or index into caller-owned data. The tradeoff is that the caller must keep the
source alive:

| Shape | Field | Benefit | Cost |
| ----- | ----- | ------- | ---- |
| borrowing | `text: &'a str` | no copy; can return slices | struct is tied to source lifetime |
| owning | `text: String` | self-contained; easier to store or return | allocation or ownership transfer |

Do not add a lifetime because it looks more advanced. If the value should keep
the text independently, own a `String`. Use a lifetime when “this is a view into
someone else's data” is genuinely part of the type's meaning.

## Why `-> &'a str` is not optional here

In `fn first_word(&self) -> &'a str`, the `'a` is doing real work, and the third
elision rule from [[rust-i-lifetimes|Lifetime Annotations]] is the reason. Leave
the label off and that rule hands the output `&self`'s lifetime instead of `'a`,
which quietly ties the returned word to the *parser* rather than to the text:

```rust
fn first_word(&self) -> &str {        // elided: output borrows from &self
    self.input.split_whitespace().next().unwrap_or("")
}
```

```rust
let text = String::from("hello world");
let word;
{
    let parser = Parser::new(&text);
    word = parser.first_word();
}                                     // parser dropped here
println!("{word}");                   // error[E0597]: `parser` does not live long enough
```

The error names `parser`, even though the text it points into is perfectly
alive. Writing `-> &'a str` says what is actually true — the slice comes from
the stored input, not from the handle — and the snippet compiles. This is the
one place where elision's convenient default is the wrong answer, so a borrowing
struct's accessors usually spell `'a` out.

## Your turn

1. **Classify:** Decide whether a long-lived user profile and a temporary parser
   should own or borrow their text.
2. **Trace:** Identify the short `&self` borrow and stored `'a` relationship in
   `first_word`, then predict what breaks if you let elision choose instead.
3. **Diagnose:** Try moving a `Parser` outside the scope of its owned input.
4. **Implement:** Build `Parser<'a>` and return its first word as a slice into
   the original text, with no copying.
