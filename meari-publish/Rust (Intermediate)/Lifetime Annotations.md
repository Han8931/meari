---
created: '2026-07-21'
id: rust-i-lifetimes
source: meari-course
study:
  answer: |
    fn before_comma<'a>(text: &'a str, fallback: &'a str) -> &'a str {
        match text.split_once(',') {
            Some((before, _)) => before,
            None => fallback,
        }
    }
  kind: code
  lang: rust
  prompt: 'Write `before_comma<''a>(text: &''a str, fallback: &''a str) -> &''a str`. Return the part of `text` before its first comma, or `fallback` when there is no comma.'
  starter: |
    fn before_comma<'a>(text: &'a str, fallback: &'a str) -> &'a str {
        fallback
    }
  tests:
  - assert_eq!(before_comma("red,green", "none"), "red");
  - assert_eq!(before_comma("red", "none"), "none");
  - assert_eq!(before_comma(",green", "none"), "");
subject: Rust (Intermediate)
title: Lifetime Annotations
---

In the beginner course, [[rust-b-borrowing|References & Borrowing]] let you look
at data without owning it. Most of the time the compiler tracks how long each
reference stays valid on its own. A **lifetime annotation** is how you help it
when a function's output borrows from its input and Rust can't tell which one.

A lifetime is *not* a duration you compute. It is a relationship, written with a
label such as `'a` ("tick a"), that tells the compiler which input references an
output may borrow from. It changes nothing at runtime.

Using the same label does **not** say the inputs live equally long. At each call,
Rust picks an `'a` that fits inside the region where every reference marked `'a`
is still valid. With two inputs, that is the stretch where both are alive — the
shorter one's scope. The diagram below makes this concrete.

## Why a function sometimes needs one

This function returns one of its two arguments:

```rust
fn longest(a: &str, b: &str) -> &str {   // error: which input does the output borrow?
    if a.len() >= b.len() { a } else { b }
}
```

Rust rejects it. The returned `&str` borrows from `a` *or* `b`, and the compiler
must know the result can't outlive whichever one it came from. You spell that
out by giving both inputs and the output the **same** lifetime `'a`:

```rust
fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}
```

Read it as: "for some lifetime `'a`, both inputs live at least `'a`, and the
result lives no longer than that." The result is valid only while *both* inputs
are — exactly the guarantee that makes returning either one safe.

More precisely, the signature describes the **overlap** the call can safely use:

```
`a` input:    ├──────────────────────────┤
`b` input:             ├────────────┤
safe `'a`:             ├────────────┤
returned ref:          ├───────┤       must stay inside the overlap
```

The annotation does not force either input to be dropped sooner. It limits how
long the returned reference may be used because the function body is allowed to
return either input.

```rust
let outer = String::from("a long string");
let chosen;
{
    let inner = String::from("short");
    chosen = longest(&outer, &inner);
    println!("{chosen}");             // valid: both strings are alive here
}
// println!("{chosen}");             // error: it might refer to `inner`
```

## An annotation connects references; it does not extend them

Lifetime syntax cannot make data live longer:

```rust
fn bad<'a>() -> &'a str {
    let local = String::from("temporary");
    &local
} // error: local is dropped here
```

Notice who is in charge here. `<'a>` is a parameter, exactly like the `<T>` in
[[rust-b-generics|Generics]]: the **caller** picks it, and the body has to hold
up its end for *every* choice the caller could make. `bad` promises to return a
reference valid for whatever `'a` the caller asked for, then tries to pay with a
string that dies at the closing brace. No label can settle that debt, because
the label never created the data — it only described it.

The usual fixes change ownership — return `String` — or borrow from an input
whose lifetime the signature can connect to the output.

When reading a signature, ask two questions:

1. Which inputs can the result point into?
2. What scope is common to all references carrying the same label?

Do not begin by asking “how many seconds is `'a`?” A lifetime is a compile-time
relationship between usable regions, not a runtime duration.

## Elision: the three rules

Most borrowing functions carry no labels at all, because Rust fills them in
under **lifetime elision**. This is not guesswork, and it is worth knowing the
rules exactly — they are the difference between "the compiler randomly demands
annotations" and "I can see from the signature whether it will."

The compiler tries three rules in order:

1. Every elided lifetime in an **input** position gets its own fresh label. So
   `fn f(a: &str, b: &str)` is really `fn f<'a, 'b>(a: &'a str, b: &'b str)`.
2. If there is exactly **one** input lifetime, it is given to every elided
   **output** lifetime.
3. If one of the inputs is `&self` or `&mut self`, then `self`'s lifetime is
   given to every elided output lifetime — whatever else is in the parameter
   list.

If the output still has no label after all three, Rust stops and asks you.

Run the rules on the two functions in this lesson:

```rust
fn first(s: &str) -> &str                  // rule 1 labels `s`; rule 2 gives
                                           // that label to the output. Done.

fn longest(a: &str, b: &str) -> &str       // rule 1 labels both; rule 2 needs
                                           // exactly one input, so it declines;
                                           // rule 3 needs `self`, which is
                                           // absent. Nothing labels the output.
```

That is precisely what the compiler says about the second one:

```
error[E0106]: missing lifetime specifier
  = help: this function's return type contains a borrowed value, but the
          signature does not say whether it is borrowed from `a` or `b`
```

Rule 3 is why methods so rarely need labels: `fn shout(&self) -> &str` takes
its output lifetime from `&self` without you writing anything.

## `'static`

The special lifetime `'static` marks a reference that stays valid for the rest
of the program. String literals have it because they are baked into the compiled
binary, so there is no point at which they could be freed:

```rust
let name: &'static str = "Rust";
```

Beginners often try `'static` as a cure for a lifetime error, and it is worth
seeing why that backfires. In a signature, `'static` is not a grant of long
life — it is a **demand on the caller**. Writing

```rust
fn needs_static(s: &'static str) -> usize { s.len() }
```

does not make the argument live longer; it refuses every argument that does not
already live forever. A literal passes, an ordinary `String` does not:

```rust
let owned = String::from("not static");
needs_static(&owned);        // error[E0597]: `owned` does not live long enough
                             // argument requires that `owned` is borrowed for `'static`
```

So `'static` narrows who may call you. Reach for it when the data genuinely is
program-long — not to quiet a borrow checker complaint, which it will usually
just relocate to the call site.

## Your turn

1. **Trace:** In the nested-scope `longest` example, draw the usable region of
   `outer`, `inner`, and `chosen`.
2. **Apply the rules:** Name which of the three elision rules fires for
   `fn first(s: &str) -> &str`, and which one `longest` falls off the end of.
3. **Diagnose:** Try returning a reference to a local `String`, then explain why
   adding `'a` cannot repair ownership. Then try "fixing" it with `'static` and
   say where the error moves to.
4. **Implement:** Write `before_comma`. Its answer can borrow from either input,
   so its signature must connect both inputs to the returned reference.
