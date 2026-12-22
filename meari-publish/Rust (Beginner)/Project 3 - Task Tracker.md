---
created: "2026-12-23"
id: rust-b-project-tracker
source: meari-course
study:
  answer: |
    mod tracker {
        pub trait Describe {
            fn label(&self) -> String;
            fn priority(&self) -> u32;

            fn describe(&self) -> String {
                format!("{} (p{})", self.label(), self.priority())
            }
        }

        #[derive(Debug, Clone, PartialEq)]
        pub struct Task {
            pub title: String,
            pub urgency: u32,
        }

        #[derive(Debug, Clone, PartialEq)]
        pub struct Note {
            pub body: String,
        }

        impl Task {
            pub fn new(title: &str, urgency: u32) -> Self {
                Task { title: title.to_string(), urgency }
            }
        }

        impl Note {
            pub fn new(body: &str) -> Self {
                Note { body: body.to_string() }
            }
        }

        impl Describe for Task {
            fn label(&self) -> String {
                self.title.to_uppercase()
            }
            fn priority(&self) -> u32 {
                self.urgency
            }
        }

        impl Describe for Note {
            fn label(&self) -> String {
                self.body.clone()
            }
            fn priority(&self) -> u32 {
                0
            }
            fn describe(&self) -> String {
                format!("note: {}", self.body)
            }
        }

        pub fn summaries<T: Describe>(items: &[T]) -> Vec<String> {
            items.iter().map(|item| item.describe()).collect()
        }

        pub fn total_priority<T: Describe>(items: &[T]) -> u32 {
            items.iter().map(|item| item.priority()).sum()
        }

        pub fn labels_above<T: Describe>(items: &[T], min: u32) -> Vec<String> {
            items
                .iter()
                .filter(|item| item.priority() >= min)
                .map(|item| item.label())
                .collect()
        }

        pub fn count_matching<T, F>(items: &[T], keep: F) -> usize
        where
            F: Fn(&T) -> bool,
        {
            items.iter().filter(|item| keep(item)).count()
        }
    }

    use tracker::{count_matching, labels_above, summaries, total_priority, Describe, Note, Task};
  kind: code
  lang: rust
  prompt: 'Inside a module named tracker, define a public trait Describe with required methods label(&self) -> String and priority(&self) -> u32, plus a default describe(&self) -> String formatted as "LABEL (pN)". Implement it for struct Task (title, urgency) whose label is the uppercased title, and struct Note (body) whose priority is 0 and which overrides describe to return "note: BODY". Both need a new(&str, ..) constructor. Then add four generic functions over T: Describe — summaries, total_priority, labels_above(items, min) — and count_matching(items, keep) taking a closure bound by Fn(&T) -> bool. Re-export the names with use so the tests can call them unqualified.'
  hint: |
    The default method: a trait method is "required" when it has no body and "default" when it has one. So `describe` is written once, in the trait, in terms of the other two. `Task` then says nothing about it; `Note` disagrees and writes its own, which is overriding.

    Visibility: expect to need `pub` in more places than feels reasonable, and let the compiler drive — it reports one closed door at a time. Two spots catch people: a struct being public says nothing about its *fields*, and the tests call the functions by bare name, which means something has to bring those names out of the module and into scope. Trait methods are the one place you need no marker; work out why from the trait's own visibility.

    The three generic functions are one iterator chain each, and you have met every adapter already: one transforms every item, one adds numbers up, and one drops items before transforming the rest. Let the return type tell you which consumer ends the chain.

    count_matching: count the type parameters it needs — the element type is only half of it, because every closure has its own anonymous type too. If the body then fights you over references, remember what `filter` hands its predicate and count the `&` carefully.
  starter: |
    mod tracker {
        pub trait Describe {
            // required: label, priority
            // default: describe
        }

        pub struct Task {
            pub title: String,
            pub urgency: u32,
        }

        pub struct Note {
            pub body: String,
        }

        // impl Task::new, Note::new
        // impl Describe for Task, Describe for Note

        // summaries, total_priority, labels_above, count_matching
    }

    // bring the names into scope for the tests
  tests:
    - assert_eq!(Task::new("ship it", 3).describe(), "SHIP IT (p3)");
    - 'assert_eq!(Note::new("remember").describe(), "note: remember");'
    - assert_eq!(Task::new("x", 2).label(), "X"); assert_eq!(Note::new("y").priority(), 0);
    - let tasks = vec![Task::new("a", 1), Task::new("b", 4)]; assert_eq!(summaries(&tasks), vec!["A (p1)", "B (p4)"]);
    - 'let notes = vec![Note::new("n1"), Note::new("n2")]; assert_eq!(summaries(&notes), vec!["note: n1", "note: n2"]);'
    - let tasks = vec![Task::new("a", 1), Task::new("b", 4)]; assert_eq!(total_priority(&tasks), 5);
    - 'let empty: Vec<Task> = vec![]; assert_eq!(total_priority(&empty), 0); assert!(summaries(&empty).is_empty());'
    - let tasks = vec![Task::new("a", 1), Task::new("b", 4), Task::new("c", 9)]; assert_eq!(labels_above(&tasks, 4), vec!["B", "C"]);
    - let tasks = vec![Task::new("a", 1), Task::new("b", 4)]; assert_eq!(count_matching(&tasks, |t| t.urgency > 2), 1);
    - let tasks = vec![Task::new("a", 1), Task::new("b", 4)]; let cutoff = 0; assert_eq!(count_matching(&tasks, |t| t.urgency > cutoff), 2); assert_eq!(tasks.len(), 2);
subject: Rust (Beginner)
title: 'Project 3: Task Tracker'
---

The first two projects wrote code for *specific* types. This one writes code
that does not know what type it is working on and still compiles to something
fast and fully checked. That is the payoff of the last stretch of the course:
one `summaries` function serves `Task`, `Note`, and any type anyone adds later.

Build a tiny tracker where different kinds of entry share one trait, organized
inside a module.

## What this project reviews

| Lesson | Where it shows up here |
| ------ | ---------------------- |
| [[rust-b-traits|Traits]] | `Describe`, with required methods and one default |
| [[rust-b-generics|Generics]] | `summaries<T: Describe>` and friends |
| [[rust-b-iterators|Closures & Iterators]] | `map`/`filter`/`sum`/`collect`, and a closure parameter |
| [[rust-b-modules|Modules & Cargo Dependencies]] | `mod tracker`, `pub`, and a `use` to shorten paths |
| [[rust-b-structs|Structs & Methods]] | `Task` and `Note` with constructors |
| [[rust-b-derive|Common Derivable Traits]] | `Debug` and `PartialEq` so tests can compare |
| [[rust-b-string|String vs &str]] | `&str` arguments, owned `String` labels |

## The shape to build

```rust
mod tracker {
    pub trait Describe {
        fn label(&self) -> String;       // required
        fn priority(&self) -> u32;       // required
        fn describe(&self) -> String;    // default: "LABEL (pN)"
    }

    pub struct Task { pub title: String, pub urgency: u32 }
    pub struct Note { pub body: String }

    pub fn summaries<T: Describe>(items: &[T]) -> Vec<String>;
    pub fn total_priority<T: Describe>(items: &[T]) -> u32;
    pub fn labels_above<T: Describe>(items: &[T], min: u32) -> Vec<String>;
    pub fn count_matching<T, F>(items: &[T], keep: F) -> usize where F: Fn(&T) -> bool;
}
```

`Task`'s label is its title uppercased, so `Task::new("ship it", 3).describe()`
is `SHIP IT (p3)`. `Note` has no priority at all — it reports `0` — and replaces
`describe` entirely with `note: remember`.

## The four places this gets interesting

**A default method is a real method.** `describe` has a body in the trait, so
`Task` inherits it for free and `Note` overrides it. This is how a trait keeps
its required surface small: demand `label` and `priority`, then build
conveniences on top. Every implementor gets the convenience; any implementor may
disagree with it.

**`pub` is needed more often than you expect.** A module hides everything by
default, and the compiler will walk you through it one item at a time. The trait
needs `pub`, the structs need `pub`, *their fields* need `pub` if anything
outside touches them, and each `new` needs `pub`. Trait methods are the
exception — they take the trait's visibility, which is why `fn label` inside
`pub trait Describe` needs no marker.

**One function, many types.** `summaries(&tasks)` and `summaries(&notes)` call
the same source code, and the compiler generates a specialized copy for each —
the monomorphization from the generics lesson. The bound `T: Describe` is what
makes the body legal: without it the compiler has no reason to believe a `T` has
a `describe` method at all.

**Taking a closure as a parameter.** `count_matching` is generic over two
things: the element type and the *closure's own type*, because every closure has
its own anonymous type. `F: Fn(&T) -> bool` says "something callable with a
reference, returning a bool". This is also where closures earn their keep —
`|t| t.urgency > cutoff` captures `cutoff` from the surrounding scope, which a
plain function pointer could not do.

## Check yourself

1. Why does `Note` need to define `priority` even though it always returns `0`?
2. What happens if you delete `: Describe` from `summaries<T>`? Read the error
   and name the exact line that stops compiling.
3. `summaries` takes `&[T]` and returns `Vec<String>`. Whose data is the
   `Vec` made of, and does the caller still own its items afterwards?
4. Which single keyword, removed, would break the most test lines?

## Going further

- Add `Reminder` as a third type implementing `Describe`. How many existing
  functions need to change? (This is the question the whole design exists to
  answer.)
- Sort labels by priority with `sort_by_key`, and notice where you need `Ord`.
- Move `tracker` into its own `src/tracker.rs` and replace the inline `mod
  tracker { ... }` with `mod tracker;`.
- Mixing `Task` and `Note` in a single `Vec` is *not* possible with the generic
  version here, because one `Vec` holds one type. That restriction is exactly
  what trait objects lift — see the intermediate course's
  **Trait Objects & Dynamic Dispatch**.

> **Takeaway:** a trait names a capability, a generic bound demands it, and a
> module decides who can see any of it. Together they let you add new types to a
> program without editing the code that consumes them — the end of the beginner
> path and the beginning of designing Rust rather than just writing it.
