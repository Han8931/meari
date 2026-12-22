---
created: "2026-12-23"
id: rust-b-project-scores
source: meari-course
study:
  answer: |
    fn total(scores: &[u32]) -> u32 {
        let mut sum = 0;
        for score in scores {
            sum += score;
        }
        sum
    }

    fn average(scores: &[u32]) -> f64 {
        if scores.is_empty() {
            return 0.0;
        }
        total(scores) as f64 / scores.len() as f64
    }

    fn highest(scores: &[u32]) -> u32 {
        let mut best = 0;
        for &score in scores {
            if score > best {
                best = score;
            }
        }
        best
    }

    fn letter_grade(score: u32) -> char {
        if score >= 90 {
            'A'
        } else if score >= 80 {
            'B'
        } else if score >= 70 {
            'C'
        } else {
            'F'
        }
    }

    fn bump_all(scores: &mut Vec<u32>, by: u32) {
        for score in scores.iter_mut() {
            *score += by;
        }
    }

    fn summary_line(name: &str, scores: &[u32]) -> String {
        format!(
            "{name}: {} scores, avg {:.1}, best {} ({})",
            scores.len(),
            average(scores),
            highest(scores),
            letter_grade(highest(scores))
        )
    }
  kind: code
  lang: rust
  prompt: 'Build the six functions of a score report: total, average, highest, letter_grade, bump_all, and summary_line. Signatures are in the starter. average must return 0.0 for an empty slice and cast before dividing; bump_all must add to the caller''s vector in place through a mutable borrow; summary_line must return an owned String shaped like "Ada: 3 scores, avg 80.0, best 90 (A)" with the average to one decimal place.'
  hint: |
    average: two things go wrong if you divide first and think later. Integer division discards the fraction before you ever see it, so work out *where* the cast has to go — and note that `len()` hands you a `usize`, which is a third type again. Then ask what an average of nothing should be, and handle that before the division.

    highest: the same empty-input question, with a different sensible answer. Decide what you are comparing against on the first iteration.

    bump_all: the signature has already made the decisions for you — it borrows mutably and returns nothing, so the work happens in place. The only question left is how to reach the number *through* a reference while looping; the borrowing lesson's section on mutable references has the operator.

    summary_line: the output is one `format!` call. Check the formatting lesson for the specifier that fixes a float to one decimal place. Then confirm you never moved either input — the caller must still own them afterwards.
  starter: |
    fn total(scores: &[u32]) -> u32 {
        0
    }

    fn average(scores: &[u32]) -> f64 {
        0.0
    }

    fn highest(scores: &[u32]) -> u32 {
        0
    }

    fn letter_grade(score: u32) -> char {
        'F'
    }

    fn bump_all(scores: &mut Vec<u32>, by: u32) {
        // add `by` to every score, in place
    }

    fn summary_line(name: &str, scores: &[u32]) -> String {
        String::new()
    }
  tests:
    - assert_eq!(total(&[90, 80, 70]), 240);
    - assert_eq!(total(&[]), 0);
    - assert_eq!(average(&[90, 80, 70]), 80.0);
    - assert_eq!(average(&[]), 0.0);
    - assert_eq!(highest(&[70, 95, 82]), 95);
    - assert_eq!(highest(&[]), 0);
    - assert_eq!(letter_grade(90), 'A'); assert_eq!(letter_grade(89), 'B'); assert_eq!(letter_grade(70), 'C'); assert_eq!(letter_grade(69), 'F');
    - let mut s = vec![70, 80]; bump_all(&mut s, 5); assert_eq!(s, vec![75, 85]);
    - 'assert_eq!(summary_line("Ada", &[90, 80, 70]), "Ada: 3 scores, avg 80.0, best 90 (A)");'
    - 'let scores = vec![88, 92]; let line = summary_line("Bo", &scores); assert_eq!(scores.len(), 2); assert!(line.starts_with("Bo: 2 scores"));'
subject: Rust (Beginner)
title: 'Project 1: Score Report'
---

The lessons so far each practiced one idea in isolation. A project is where they
have to work together, and where you find out which ones you actually know. This
first project stays inside the language's foundations: no structs, no enums, no
traits — just values, functions, control flow, and the borrow rules.

Build a small score report: given a student's name and their scores, produce one
readable summary line.

## What this project reviews

| Lesson | Where it shows up here |
| ------ | ---------------------- |
| [[rust-b-variables|Variables & Mutability]] | the `mut` accumulators in `total` and `highest` |
| [[rust-b-types|Data Types & Type Casting]] | `as f64` before dividing in `average` |
| [[rust-b-functions|Functions & Expressions]] | every function ends in an expression, no `return` needed |
| [[rust-b-control|Control Flow]] | the `for` loops, and `letter_grade` as an `if` chain |
| [[rust-b-compound|Arrays, Tuples & Slices]] | every function takes `&[u32]`, so arrays and `Vec`s both work |
| [[rust-b-borrowing|References & Borrowing]] | `&[u32]` to read, `&mut Vec<u32>` to modify in place |
| [[rust-b-string|String vs &str]] | `name: &str` in, owned `String` out |
| [[rust-b-ownership|Ownership & Moves]] | the caller keeps its `Vec` throughout |

## The shape to build

```rust
fn total(scores: &[u32]) -> u32;
fn average(scores: &[u32]) -> f64;
fn highest(scores: &[u32]) -> u32;
fn letter_grade(score: u32) -> char;
fn bump_all(scores: &mut Vec<u32>, by: u32);
fn summary_line(name: &str, scores: &[u32]) -> String;
```

`summary_line("Ada", &[90, 80, 70])` must produce exactly:

```
Ada: 3 scores, avg 80.0, best 90 (A)
```

Grade boundaries are 90 for `A`, 80 for `B`, 70 for `C`, and `F` below that.

## The three places this gets interesting

**Dividing integers.** `total(scores) / scores.len()` is a trap: both sides are
integers, so Rust does integer division and `240 / 3` is fine but `241 / 3` is
`80`, not `80.33`. Cast *before* dividing, not after. And `scores.len()` is a
`usize`, which is why it needs a cast of its own.

**The empty slice.** `average(&[])` would divide by zero. Decide what an empty
report means and handle it on the first line — the tests expect `0.0`. Notice
that `highest(&[])` has the same question and a different answer.

**Reading versus changing.** Five of these functions only read, so they take
`&[u32]`. `bump_all` changes the caller's data, so it takes `&mut Vec<u32>` and
writes through the reference with `*score += by`. The caller never loses
ownership of anything, which is the point — after `bump_all(&mut s, 5)`, `s` is
still `s`, just larger.

## Check yourself

Before running the tests, answer these without compiling:

1. Why does `average` need two casts rather than one?
2. What would `summary_line` have to change if `name` were `String` instead of
   `&str`, and what would the caller lose?
3. `bump_all` takes `&mut Vec<u32>` rather than `&mut [u32]`. Which one would
   you need if you also wanted to push a new score, and which is the smaller
   promise to ask of a caller?

## Going further

Once the tests pass, try these — they have no tests, so you are on your own:

- Return `Option<u32>` from `highest` so an empty slice says `None` rather than
  guessing `0`. Which callers now have to change?
- Add `median(scores: &[u32]) -> f64`. You will need a sorted copy, which means
  deciding whether to clone or to take the data by value.
- Make `summary_line` take a slice of names and scores and return one
  `String` per student.

> **Takeaway:** a function's parameter types are a contract about ownership
> before they are anything else. `&[T]` says "lend me this to read", `&mut T`
> says "lend me this to change", and a returned `String` says "this one is
> yours now."
