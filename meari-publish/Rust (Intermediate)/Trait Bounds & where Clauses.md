---
created: '2026-07-21'
id: rust-i-bounds
source: meari-course
study:
  answer: |
    fn largest<T>(items: &[T]) -> Option<T>
    where
        T: PartialOrd + Copy,
    {
        let mut iter = items.iter();
        let mut max = *iter.next()?;
        for &x in iter {
            if x > max {
                max = x;
            }
        }
        Some(max)
    }
  kind: code
  lang: rust
  prompt: 'Write `largest<T>(items: &[T]) -> Option<T>` that returns the maximum element, or `None` for an empty slice. Put its `PartialOrd + Copy` bounds in a `where` clause.'
  starter: |
    fn largest<T>(items: &[T]) -> Option<T>
    where
        T: PartialOrd + Copy,
    {
        None
    }
  tests:
  - assert_eq!(largest(&[3, 7, 2, 9, 4]), Some(9));
  - assert_eq!(largest(&['a', 'z', 'm']), Some('z'));
  - assert_eq!(largest::<i32>(&[]), None);
subject: Rust (Intermediate)
title: Trait Bounds & where Clauses
---

A trait bound restricts a generic to types that implement a trait, so inside the
function you may use that trait's abilities. You met the short form in
[[rust-b-generics|Generics]]; here we combine several bounds and meet the
`where` clause that keeps them readable.

## Combining bounds with `+`

Require more than one trait by joining them with `+`:

```rust
fn later<T: PartialOrd + std::fmt::Debug>(a: &T, b: &T) {
    if a > b {
        println!("{a:?} comes later");
    }
}
```

Common building blocks: `PartialOrd` for `<`/`>`, `Copy` when a value may be
copied out through a reference, `Clone` for `.clone()`, and `Debug` for `{:?}`.

The `Copy` one is worth spelling out, because it is the bound the exercise needs
and the reason is easy to miss. `items: &[T]` is borrowed, so `*iter.next()?`
tries to take a `T` *out* of data you do not own. For most types that would be a
move, and moving out of a borrow is exactly what [[rust-b-ownership|Ownership &
Moves]] forbids. `T: Copy` is what makes it legal: there is nothing to move,
because reading the value duplicates it and leaves the original in place. The
`*` does not promise that by itself — the bound does.

## The `where` clause

When bounds pile up, move them below the signature with `where` — same meaning,
easier to read:

```rust
fn describe_pair<T, U>(left: &T, right: &U) -> String
where
    T: std::fmt::Debug,
    U: std::fmt::Display,
{
    format!("{left:?}: {right}")
}
```

Readability is the everyday reason, but `where` is not only sugar: it can state
bounds the inline form has nowhere to put. An inline bound attaches to a
parameter you declared, so it can only ever constrain `T` itself. A `where`
clause takes a whole *type* on its left, which may be one you built out of `T`:

```rust
fn show_all<T>(items: &[T]) -> String
where
    Vec<T>: std::fmt::Debug,     // a bound on Vec<T>, not on T
    T: Clone,
{
    format!("{:?}", items.to_vec())
}
```

There is nowhere to write `Vec<T>: Debug` inside the `<...>`. When you meet a
bound that will not fit inline, that is the signal to reach for `where` rather
than to restructure the function.

## Why bounds are required

Without a bound, the compiler knows nothing about `T`, so it won't let you
compare or copy it. The bound is your promise — and the reason the body type-
checks for *every* `T` a caller might pick.

Read a bounded function from two perspectives:

```
implementation receives: every operation promised by the bounds
caller must provide:      one concrete type implementing every bound
```

The compiler checks the generic body **once**, against the bounds alone — not
once per caller. So an operation your body performs has to be justified by a
bound even if every caller you happen to have would support it. This is the
opposite of C++ templates, where the body is only checked once a concrete type
is substituted and errors surface at instantiation; in Rust a generic function
that compiles cannot fail to compile later because of who called it.

## Optional: the sharp edge in `PartialOrd`

`PartialOrd` is *partial* for a reason: it allows pairs of values that simply do
not compare. Floating-point `NaN` is the one you will actually hit — every
comparison against it is false, including `NaN > x`, `NaN < x`, and `NaN == NaN`.

That is not a trivia point, because it makes `largest` depend on *position*:

```rust
largest(&[1.0, f64::NAN, 3.0]);   // Some(3.0)
largest(&[3.0, f64::NAN, 1.0]);   // Some(3.0)
largest(&[f64::NAN, 1.0, 3.0]);   // Some(NaN)
```

The third case is the surprise. `max` starts as `NaN`, every later `x > max`
compares against `NaN` and is false, so nothing ever replaces it. A `NaN` in
front poisons the scan; a `NaN` in the middle is skipped over harmlessly.

Nothing here is a bug in the exercise — it is what `PartialOrd` promises, no
more. When your algorithm needs every pair to be comparable, require `Ord`
instead, which the floating-point types deliberately do not implement.

## Your turn

1. **Read aloud:** Explain what the implementation receives and caller promises
   in `T: PartialOrd + Copy`.
2. **Repair:** Remove each bound in turn and connect the compiler error to the
   operation that needed it.
3. **Rewrite:** Express one short inline bound as an equivalent `where` clause.
4. **Implement:** Write `largest`, returning `None` for an empty slice, with both
   requirements in its `where` clause.
