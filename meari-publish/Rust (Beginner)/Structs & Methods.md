---
created: "2026-07-08"
id: rust-b-structs
source: meari-course
study:
  answer: |
    struct Rectangle {
        width: u32,
        height: u32,
    }

    impl Rectangle {
        fn area(&self) -> u32 {
            self.width * self.height
        }
    }
  kind: code
  lang: rust
  prompt: Define a `Rectangle` struct with `width` and `height` (both `u32`) and an `area(&self) -> u32` method.
  hint: |
    Declare the two fields in the struct, then write `area` inside an `impl Rectangle` block. It borrows the value with `&self` and multiplies `self.width` by `self.height`.
  starter: |
    struct Rectangle {
        width: u32,
        height: u32,
    }

    impl Rectangle {
        fn area(&self) -> u32 {
            0
        }
    }
  tests:
    - 'assert_eq!(Rectangle { width: 3, height: 4 }.area(), 12);'
    - 'assert_eq!(Rectangle { width: 5, height: 5 }.area(), 25);'
    - 'assert_eq!(Rectangle { width: 0, height: 9 }.area(), 0);'
subject: Rust (Beginner)
title: Structs & Methods
---

A **struct** lets you name a bundle of related data as a single custom type —
the equivalent of a class's fields, minus the inheritance. Combined with `impl`
blocks for behavior, structs are how you model the "nouns" of your program.

## Defining and creating a struct

```rust
struct User {
    name: String,
    age: u32,
    active: bool,
}

let u = User {
    name: String::from("Ana"),
    age: 30,
    active: true,
};

println!("{} is {}", u.name, u.age);   // dot access
```

```
   User {
     name:   "Ana"     ← fields, each with its own type
     age:    30
     active: true
   }
```

To mutate a field, the whole binding must be `mut`. Rust has no per-field
mutability — `mut` describes the binding, so marking it makes every field
changeable:

```rust
let mut u = User {
    name: String::from("Ana"),
    age: 30,
    active: true,
};

u.age += 1;             // allowed: the binding is `mut`
```

If you already have a plain `let u`, you can hand its value to a new mutable
binding with `let mut u = u;`. That is not a no-op: the value moves out of the
old binding into the new one, which happens to carry the same name.

A struct owns its owned fields. Field access therefore follows the same move
rules as any other value:

```rust
let name = u.name;        // moves the String out of u
let age = u.age;          // copies the u32
```

After the first line, `u.name` is gone and `u` is **partially moved**, although
unmoved fields such as `u.age` may still be used. Borrow with `let name =
&u.name` when you only need to read the string and want to keep the whole struct
usable.

### Later: two ergonomic shortcuts

**Field init shorthand** — when a variable has the same name as the field:

```rust
fn make_user(name: String, age: u32) -> User {
    User { name, age, active: true }   // name:name, age:age implied
}
```

**Struct update syntax** — build one struct from another, changing only some
fields:

```rust
let u2 = User { age: 31, ..u };        // take the rest of the fields from `u`
```

Because `User` owns a `String`, `..u` **moves** those non-`Copy` fields out of
`u` — so after this line `u` can no longer be used as a whole value (its `name`
was moved into `u2`). This is the same move rule from [[Ownership & Moves]]
showing up in struct syntax.

## Later: other struct shapes

| Kind         | Definition              | Use for                                   |
| ------------ | ----------------------- | ----------------------------------------- |
| Named-field  | `struct P { x: i32 }`   | the usual case — self-documenting fields  |
| Tuple struct | `struct Point(i32,i32)` | lightweight wrapper, fields by position   |
| Unit struct  | `struct Marker;`        | a type with no data (markers, traits)     |

```rust
struct Point(i32, i32);       // tuple struct
let p = Point(3, 4);
println!("{}", p.0);          // access by position → 3

struct AlwaysEqual;           // unit struct — carries no data
```

## Methods with `impl`

Behavior lives in an `impl` block. The first parameter, `self`, is the instance
the method is called on — and *how* you take `self` matters a lot:

```rust
struct Rectangle { width: u32, height: u32 }

impl Rectangle {
    // associated function (no self) — the idiomatic constructor
    fn new(width: u32, height: u32) -> Rectangle {
        Rectangle { width, height }
    }

    fn area(&self) -> u32 {          // &self: read-only borrow
        self.width * self.height
    }

    fn scale(&mut self, factor: u32) { // &mut self: mutable borrow
        self.width *= factor;
        self.height *= factor;
    }

    fn consume(self) -> u32 {        // self: takes ownership, ends the instance
        self.width + self.height
    }
}

let mut r = Rectangle::new(3, 4);    // :: calls an associated function
println!("{}", r.area());            // 12  — . calls a method
r.scale(2);                          // r is now 6×8
```

The three receiver forms, and when to reach for each:

| Receiver    | Meaning                        | Reach for it when…                     |
| ----------- | ------------------------------ | -------------------------------------- |
| `&self`     | borrow immutably               | you only need to read (most methods)   |
| `&mut self` | borrow mutably                 | you modify the instance in place       |
| `self`      | take ownership (consumes it)   | you transform/finalize and it's done   |

“Consumes” means the method receives the actual value rather than a reference.
After `let total = r.consume();`, the caller cannot use `r` again. By contrast,
`r.area()` only borrows `r`, and that temporary borrow ends after the call.

Calling an `&mut self` method requires a mutable binding such as `let mut r`,
and for the duration of that call `r` is exclusively borrowed: the one-mutable-
borrow rule from [[References & Borrowing]] means nothing else may hold a
reference to `r` while the call runs. In straight-line code like `r.scale(2);`
you never notice, because the borrow begins and ends on that line. You notice
when a reference into `r` is still alive across the call:

```rust
let w = &r.width;   // shared borrow of r starts here
r.scale(2);         // error: cannot borrow `r` as mutable — it is also
println!("{w}");    // borrowed as immutable, and `w` is still used here
```

Drop the `println!`, and the shared borrow ends before `scale` is called, so the
same code compiles.

Note the two call syntaxes: `Rectangle::new(..)` uses `::` because `new` is an
**associated function** (no `self`, like a static/class method). `r.area()` uses
`.` because `area` is a **method** on an instance. `new` is just a convention —
Rust has no built-in constructors.

Those `&self` / `&mut self` distinctions *are* the borrowing rules from
[[References & Borrowing]] applied to methods. Next, we model choices between
alternatives with [[Enums & Pattern Matching]].

## The same in Python

A Rust struct plus its `impl` block is a Python **class**: fields become
instance attributes, methods stay methods, and the `new` associated function
becomes `__init__`:

```python
class Rectangle:
    def __init__(self, width, height):   # ~ Rectangle::new
        self.width = width
        self.height = height

    def area(self):                       # ~ fn area(&self)
        return self.width * self.height

    def scale(self, factor):              # ~ fn scale(&mut self, ...)
        self.width *= factor
        self.height *= factor

r = Rectangle(3, 4)
print(r.area())                           # 12
```

The distinction Rust adds is on `self`: `&self` / `&mut self` / `self` declare
whether a method *reads*, *mutates*, or *consumes* the instance. Python's `self`
makes no such promise — any method can mutate the object.

## Trace construction field by field

```rust
struct Book {
    title: String,
    pages: u32,
}

let title = String::from("Rust Notes");
let book = Book { title, pages: 120 };
```

The `title` shorthand means `title: title`. Because `String` is not `Copy`, its
ownership moves into `book.title`; the old local `title` cannot be used. The
number `120` is copied into `pages`. The struct now owns all its fields and drops
them when the struct itself goes out of scope.

## What the dot does

Give `Book` a method, and the dot call has an exact long form:

```rust
impl Book {
    fn is_long(&self) -> bool {
        self.pages > 300
    }
}

let book = Book { title: String::from("Rust Notes"), pages: 120 };

book.is_long();           // what you write
Book::is_long(&book);     // what it means — the same call
```

Rust creates the `&book` borrow the `&self` receiver needs; you never write
`(&book).is_long()` yourself. That is why a method declared with `&self` does
not take ownership even though the call reads as `book.`. The borrow is created
for you, but it is an ordinary borrow and obeys every rule above.

## Syntax checkpoint

Separate the type, the value, and its behavior:

```rust
struct Rectangle { width: u32, height: u32 }    // define the shape

impl Rectangle {                                // where its behavior lives
    fn area(&self) -> u32 {
        self.width * self.height
    }
}

let r = Rectangle { width: 3, height: 4 };      // create one value
println!("{}", r.area());                       // 12 — call behavior on it
```

A struct definition lists `field: Type`; a struct value lists `field: value`.
An `impl Rectangle` block is simply where methods for `Rectangle` are defined.
For a first method, use `&self`: it means the method borrows the value named on
the left of the dot.

You are ready to continue when you can construct a struct and write one `&self`
method that reads a field. The next lesson changes the model from “all these
fields together” to “exactly one of these alternatives.”

## Try it

1. **Trace:** For `Book { title, pages: 120 }`, identify which field moves and
   which copies.
2. **Build:** Define `Book` with `title: String` and `pages: u32`.
3. **Fill:** Add `is_short(&self) -> bool` returning whether `pages < 100`, the
   same shape as the `is_long` method above.
4. **Compare receivers:** Explain what would change if the method took
   `&mut self` or `self`.
5. **Create:** Construct a `Book`, call the method, and print the result.

> **Takeaway:** structs name your data; `impl` blocks attach behavior. Default to
> `&self`, upgrade to `&mut self` when you mutate, and reserve `self` for methods
> that consume the value.
