---
created: '2026-07-21'
id: rust-i-from-into
source: meari-course
study:
  answer: |
    struct Celsius(f64);
    struct Fahrenheit(f64);

    impl From<Celsius> for Fahrenheit {
        fn from(c: Celsius) -> Self {
            Fahrenheit(c.0 * 9.0 / 5.0 + 32.0)
        }
    }
  kind: code
  lang: rust
  prompt: Given `struct Celsius(f64)` and `struct Fahrenheit(f64)`, implement `From<Celsius> for Fahrenheit` using `F = C * 9/5 + 32`. (You then get `.into()` for free.)
  starter: |
    struct Celsius(f64);
    struct Fahrenheit(f64);

    // impl From<Celsius> for Fahrenheit
  tests:
  - assert_eq!(Fahrenheit::from(Celsius(100.0)).0, 212.0);
  - assert_eq!(Fahrenheit::from(Celsius(0.0)).0, 32.0);
  - 'let f: Fahrenheit = Celsius(-40.0).into(); assert_eq!(f.0, -40.0);'
subject: Rust (Intermediate)
title: From & Into
---

Rust has a standard way to say "this type can be built from that one": the
`From` trait. Implement `From`, and you get `Into` for free — two views of the
same conversion.

## Implement `From`, get `Into` free

```rust
struct Celsius(f64);
struct Kelvin(f64);

impl From<Celsius> for Kelvin {
    fn from(c: Celsius) -> Self {
        Kelvin(c.0 + 273.15)
    }
}

let k = Kelvin::from(Celsius(0.0));    // 273.15  — using From
let k: Kelvin = Celsius(0.0).into();   // 273.15  — same thing, using Into
```

You wrote one impl and got two. The second comes from a **blanket
implementation** in the standard library — a single `impl` written over *all*
types at once, rather than for one named type:

```rust
impl<T, U> Into<U> for T
where
    U: From<T>,
{
    fn into(self) -> U {
        U::from(self)
    }
}
```

Read it as a standing offer: "for any `T` and any `U`, if `U` can be built
`From` a `T`, then that `T` can be turned `Into` a `U`" — and the body shows it
is nothing clever, just a call to your `from`. Nothing is derived, no macro
runs, and there is no attribute to add. Your one impl satisfies the `where`
clause, so the offer applies and `.into()` exists.

This also answers a question the pairing invites: **implement `From`, never
`Into`.** Writing the `From` impl gets you both, while writing an `Into` impl
gets you only the one — and leaves the blanket impl unable to fire. The habit
costs nothing and is what every library does.

## The `From` contract

Use `From` only when conversion is:

- **infallible** — *every* value of the source type has a destination. Not
  "almost all"; `from` has no way to report failure, so its only options when it
  meets a bad input are to invent a wrong answer or to panic.
- **lossless, or lossy in a way nobody could be surprised by** — `i32` to `i64`
  keeps the value exactly; `Celsius` to `Fahrenheit` is the same temperature in
  other units. Silently clamping 500 down to 100, or rounding away a fraction
  the caller cared about, fails this test.
- **the obvious conversion** — callers read `.into()` without any type named
  nearby, so there must be only one thing it could sensibly mean.

If validation can fail, use [[rust-i-tryfrom|TryFrom & Fallible Conversion]].
If several equally plausible conversions exist, a named constructor may
communicate intent better.

## Why it matters

`From`/`Into` are everywhere: `String::from("hi")`, `Vec::from(...)`, and the `?`
operator uses `From` to convert error types automatically. After `TryFrom` and
custom errors, the final lesson in this module puts that connection to work.

## Your turn

1. **Classify:** Decide whether integer-to-percentage validation belongs in
   `From` or `TryFrom`.
2. **Expand:** Rewrite an `.into()` conversion as the equivalent `From::from`.
3. **Explain:** State where the `Into` implementation came from, and why
   implementing `Into` directly would have been the worse choice.
4. **Implement:** Convert temperatures with
   `Fahrenheit = Celsius * 9/5 + 32`.
