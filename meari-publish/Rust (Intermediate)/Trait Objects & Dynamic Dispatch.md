---
created: '2026-07-21'
id: rust-i-trait-objects
source: meari-course
study:
  answer: |
    trait Animal {
        fn legs(&self) -> u32;
    }

    struct Dog;
    struct Spider;
    struct Snake;

    impl Animal for Dog {
        fn legs(&self) -> u32 {
            4
        }
    }

    impl Animal for Spider {
        fn legs(&self) -> u32 {
            8
        }
    }

    impl Animal for Snake {
        fn legs(&self) -> u32 {
            0
        }
    }

    fn total_legs(animals: &[&dyn Animal]) -> u32 {
        animals.iter().map(|a| a.legs()).sum()
    }
  kind: code
  lang: rust
  prompt: 'Define a trait `Animal` with `fn legs(&self) -> u32`. Implement it for `Dog` (4), `Spider` (8), and `Snake` (0). Then write `total_legs(animals: &[&dyn Animal]) -> u32`, using borrowed trait objects rather than taking ownership.'
  starter: |
    trait Animal {
        fn legs(&self) -> u32;
    }

    struct Dog;
    struct Spider;
    struct Snake;

    // impl Animal for Dog, Spider, Snake

    fn total_legs(animals: &[&dyn Animal]) -> u32 {
        0
    }
  tests:
  - 'let dog = Dog; let spider = Spider; let snake = Snake; let zoo: Vec<&dyn Animal> = vec![&dog, &spider, &snake]; assert_eq!(total_legs(&zoo), 12);'
  - 'let a = Dog; let b = Dog; let pack: Vec<&dyn Animal> = vec![&a, &b]; assert_eq!(total_legs(&pack), 8);'
  - 'let empty: Vec<&dyn Animal> = vec![]; assert_eq!(total_legs(&empty), 0);'
subject: Rust (Intermediate)
title: Trait Objects & Dynamic Dispatch
---

[[rust-b-traits|Traits]] gave you shared behavior, and trait *bounds* (`fn f<T:
Trait>`) let one function work over many types. That's **static dispatch**: the
compiler stamps out a specialized copy per type, and the exact method is known
at compile time.

Sometimes you want the opposite — a single collection holding *different* types
that share a trait. For that you use a **trait object**: `dyn Trait`, usually
behind a pointer like `Box<dyn Trait>`.

## The problem trait objects solve

A `Vec<T>` holds one type. But "a list of shapes" or "a list of animals" mixes
types that only share a trait. `Box<dyn Animal>` says "some value on the heap
that implements `Animal`; I don't care which concrete type":

```rust
trait Animal {
    fn legs(&self) -> u32;
}

struct Dog;
struct Bird;
impl Animal for Dog  { fn legs(&self) -> u32 { 4 } }
impl Animal for Bird { fn legs(&self) -> u32 { 2 } }

let zoo: Vec<Box<dyn Animal>> = vec![Box::new(Dog), Box::new(Bird)];
```

## Dynamic dispatch

Calling `a.legs()` on a `Box<dyn Animal>` looks up the right method *at runtime*
through a small table of function pointers (a "vtable"). That's **dynamic
dispatch**, and it is what lets one loop walk a mixed collection:

```rust
let total: u32 = zoo.iter().map(|a| a.legs()).sum();
```

The cost is usually described as "slower", which is vague enough to be useless.
Concretely, two things happen. The call goes through a pointer the compiler
cannot resolve, which is a cheap extra indirection; and because the target is
unknown at compile time, the method **cannot be inlined**, which blocks the
optimizations that inlining would have unlocked around it. The second effect is
the one that matters, and it matters most for tiny methods in hot loops —
`legs()` returning a constant is the worst case, a method that parses a file is
the best. Static dispatch pays the opposite price: a separate compiled copy per
type, so more code and a bigger binary.

Rule of thumb: reach for `dyn` when you truly need to mix types in one place;
prefer plain trait bounds otherwise.

The representation is usefully pictured as two pieces:

```
&dyn Animal
├── data pointer  ──► one concrete Dog or Bird value
└── vtable pointer ─► Animal methods for that concrete type
```

This is a mental model, not a layout guarantee to depend on in application
code. The important result is that the concrete type is erased from the
variable's static type while calls still reach its implementation.

## Why `dyn Trait` needs a pointer

Different implementors have different sizes, so a bare `dyn Animal` has no size
known at compile time. Put it behind a pointer whose size is known:

- `&dyn Animal` temporarily borrows an existing value.
- `Box<dyn Animal>` owns the value and is useful in an owning collection.
- `Arc<dyn Animal>` adds shared ownership when the trait's thread-safety bounds
  allow it. [[rust-i-arc-mutex|Shared State with Arc & Mutex]] introduces `Arc`
  later.

The pointer carries both a pointer to the value and the information needed to
find its trait methods.

## Not every trait is dyn-compatible

A trait used as `dyn Trait` must let Rust build one usable method table. Work
from that requirement and the two common restrictions explain themselves — a
vtable is a fixed, finite array of function pointers, built once per implementing
type:

```rust
trait Factory {
    fn make<T>(&self) -> T;       // generic method
    fn duplicate(&self) -> Self;  // returns bare Self
}
```

- `make<T>` would need **one vtable entry per `T` anyone ever calls it with**.
  Those instantiations are created by callers all over the program, so the table
  could never be finished. There is no finite array to build.
- `duplicate` returns `Self` *by value*. Through `dyn Factory` the concrete type
  has been erased, so the caller cannot know how large the returned value is or
  how much stack to reserve for it.

The compiler says exactly this:

```
error[E0038]: the trait `Factory` is not dyn compatible
  |     fn make<T>(&self) -> T;
  |        ^^^^ ...because method `make` has generic type parameters
  |     fn duplicate(&self) -> Self;
  |                            ^^^^ ...because method `duplicate` references
  |                                 the `Self` type in its return type
```

Here is the part worth noticing: that trait **definition compiles perfectly
well**. The error appears only where someone writes `dyn Factory`. Dyn
compatibility is a property of *using* a trait as an object, not of declaring
it, which is why these two questions must be kept apart:

1. **Does a concrete type implement the trait?**
2. **Can the trait be used behind `dyn`?**

A trait can be entirely useful as a generic bound while failing the second test.
And when only a method or two is the problem, `where Self: Sized` excuses them
from the vtable and leaves the rest of the trait object-usable:

```rust
trait Factory {
    fn label(&self) -> String;                            // in the vtable
    fn make<T: Default>(&self) -> T where Self: Sized;    // excused
    fn duplicate(&self) -> Self where Self: Sized;        // excused
}

fn describe(f: &dyn Factory) -> String { f.label() }      // compiles
```

The cost is that the excused methods are callable only on a concrete type, never
through `dyn Factory`.

## Your turn

1. **Choose dispatch:** Decide whether a homogeneous generic algorithm and a
   mixed animal collection need static or dynamic dispatch.
2. **Trace:** For `&dyn Animal`, identify the data pointer, method table, owner,
   and borrower.
3. **Diagnose:** Explain why a method returning bare `Self` is not callable
   through a value whose concrete size is erased.
4. **Implement:** Give `Dog`, `Spider`, and `Snake` leg counts, then total
   borrowed `&dyn Animal` values without allocating or taking ownership.
