---
created: "2026-12-23"
id: rust-b-project-inventory
source: meari-course
study:
  answer: |
    #[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
    enum Category {
        Tool,
        Food,
        Toy,
    }

    #[derive(Debug, Clone, PartialEq)]
    struct Item {
        name: String,
        category: Category,
        quantity: u32,
    }

    #[derive(Debug, PartialEq)]
    enum ParseError {
        WrongFieldCount,
        UnknownCategory(String),
        BadQuantity(String),
    }

    impl Item {
        fn new(name: &str, category: Category, quantity: u32) -> Self {
            Item { name: name.to_string(), category, quantity }
        }

        fn in_stock(&self) -> bool {
            self.quantity > 0
        }
    }

    fn parse_category(text: &str) -> Result<Category, ParseError> {
        match text {
            "tool" => Ok(Category::Tool),
            "food" => Ok(Category::Food),
            "toy" => Ok(Category::Toy),
            other => Err(ParseError::UnknownCategory(other.to_string())),
        }
    }

    fn parse_item(line: &str) -> Result<Item, ParseError> {
        let fields: Vec<&str> = line.split(',').map(|f| f.trim()).collect();
        if fields.len() != 3 {
            return Err(ParseError::WrongFieldCount);
        }
        let category = parse_category(fields[1])?;
        let quantity = fields[2]
            .parse::<u32>()
            .map_err(|_| ParseError::BadQuantity(fields[2].to_string()))?;
        Ok(Item::new(fields[0], category, quantity))
    }

    fn parse_all(lines: &[&str]) -> Result<Vec<Item>, ParseError> {
        let mut items = Vec::new();
        for line in lines {
            items.push(parse_item(line)?);
        }
        Ok(items)
    }

    struct Inventory {
        items: Vec<Item>,
    }

    impl Inventory {
        fn new() -> Self {
            Inventory { items: Vec::new() }
        }

        fn add(&mut self, item: Item) {
            self.items.push(item);
        }

        fn find(&self, name: &str) -> Option<&Item> {
            self.items.iter().find(|item| item.name == name)
        }

        fn totals_by_category(&self) -> HashMap<Category, u32> {
            let mut totals = HashMap::new();
            for item in &self.items {
                *totals.entry(item.category).or_insert(0) += item.quantity;
            }
            totals
        }
    }
  kind: code
  lang: rust
  prompt: 'Model a small inventory. Define enum Category (Tool, Food, Toy), struct Item (name, category, quantity), and enum ParseError (WrongFieldCount, UnknownCategory(String), BadQuantity(String)). Give Item an associated new(name: &str, category: Category, quantity: u32) and a method in_stock(&self). Write parse_item to turn "hammer, tool, 3" into an Item (trimming whitespace), and parse_all to convert a slice of lines using the ? operator. Then build struct Inventory with new, add, find returning Option<&Item>, and totals_by_category returning a HashMap of quantity summed per category. Derive whatever the tests need.'
  hint: |
    Deriving: do not guess — read the errors backwards to the requirement. Ask what `assert_eq!` needs in order to compare two values, and separately what it needs in order to print them when the comparison fails. Then ask what a `HashMap` demands of anything used as a key; that is the type with the longest derive list. One of your types holds a `String`, which settles whether it can be `Copy`.

    parse_item: three steps in order — split on the comma, deal with the spaces, and check how many fields you actually got *before* you index any of them. Returning early on the wrong count keeps the rest of the function straight-line.

    Converting a foreign error: parsing an integer fails with the standard library's error type, not yours, so `?` alone cannot bridge it. There is a `Result` method that rewrites the error side and leaves the success side untouched; apply it, and then `?` works. The error-propagation lesson names it.

    find: look hard at the return type. There is an iterator method that searches by predicate and whose return type already matches it exactly — no `match` or manual loop required.

    totals_by_category: this is the word-counting pattern from the collections lesson, with each item's quantity added instead of 1. The part worth re-reading there is what that pattern hands back to you — it is a reference, not a number, which decides how you write the addition.
  starter: |
    // Define Category, Item, and ParseError here.
    // Remember that one of them becomes a HashMap key.

    struct Item {
        name: String,
        category: Category,
        quantity: u32,
    }

    fn parse_item(line: &str) -> Result<Item, ParseError> {
        Err(ParseError::WrongFieldCount)
    }

    fn parse_all(lines: &[&str]) -> Result<Vec<Item>, ParseError> {
        Ok(Vec::new())
    }

    struct Inventory {
        items: Vec<Item>,
    }

    impl Inventory {
        fn new() -> Self {
            Inventory { items: Vec::new() }
        }

        // add, find, totals_by_category
    }
  tests:
    - assert_eq!(parse_item("hammer, tool, 3"), Ok(Item::new("hammer", Category::Tool, 3)));
    - assert_eq!(parse_item("hammer,tool"), Err(ParseError::WrongFieldCount));
    - assert_eq!(parse_item("ball,sport,2"), Err(ParseError::UnknownCategory("sport".to_string())));
    - assert_eq!(parse_item("ball,toy,many"), Err(ParseError::BadQuantity("many".to_string())));
    - assert_eq!(parse_all(&["hammer,tool,3", "apple,food,0"]).map(|v| v.len()), Ok(2));
    - assert_eq!(parse_all(&["hammer,tool,3", "bad"]), Err(ParseError::WrongFieldCount));
    - assert!(Item::new("a", Category::Toy, 1).in_stock()); assert!(!Item::new("a", Category::Toy, 0).in_stock());
    - let mut inv = Inventory::new(); inv.add(Item::new("hammer", Category::Tool, 3)); assert_eq!(inv.find("hammer").map(|i| i.quantity), Some(3));
    - let inv = Inventory::new(); assert_eq!(inv.find("nothing"), None);
    - let mut inv = Inventory::new(); inv.add(Item::new("hammer", Category::Tool, 3)); inv.add(Item::new("saw", Category::Tool, 2)); inv.add(Item::new("apple", Category::Food, 7)); let t = inv.totals_by_category(); assert_eq!(t[&Category::Tool], 5); assert_eq!(t[&Category::Food], 7); assert_eq!(t.get(&Category::Toy), None);
subject: Rust (Beginner)
title: 'Project 2: Inventory Tracker'
---

[[rust-b-project-scores|Project 1]] worked with loose numbers. Real programs
give their data a shape first, and then most of the work becomes obvious. This
project is about that shaping: you will design three types before writing a
single algorithm, and discover that the algorithms get shorter as a result.

Build an inventory that reads lines like `hammer, tool, 3`, rejects malformed
input with a useful error, and answers questions about what is in stock.

## What this project reviews

| Lesson | Where it shows up here |
| ------ | ---------------------- |
| [[rust-b-structs|Structs & Methods]] | `Item` and `Inventory`, with `new` and `&self`/`&mut self` methods |
| [[rust-b-enums|Enums & Pattern Matching]] | `Category` and `ParseError`; `match` in `parse_category` |
| [[rust-b-option-result|Option & Result]] | `find` returns `Option<&Item>`, parsing returns `Result` |
| [[rust-b-question|Error Propagation & Panics]] | `?` in `parse_item` and `parse_all`, plus `map_err` |
| [[rust-b-collections|Vec & HashMap]] | `Vec<Item>` storage, `entry().or_insert()` totals |
| [[rust-b-derive|Common Derivable Traits]] | deciding which derives each type actually needs |
| [[rust-b-string|String vs &str]] | `&str` input parsed into owned `String` fields |

## The shape to build

```rust
enum Category { Tool, Food, Toy }

struct Item { name: String, category: Category, quantity: u32 }

enum ParseError {
    WrongFieldCount,
    UnknownCategory(String),
    BadQuantity(String),
}

impl Item {
    fn new(name: &str, category: Category, quantity: u32) -> Self;
    fn in_stock(&self) -> bool;
}

fn parse_item(line: &str) -> Result<Item, ParseError>;
fn parse_all(lines: &[&str]) -> Result<Vec<Item>, ParseError>;

struct Inventory { items: Vec<Item> }

impl Inventory {
    fn new() -> Self;
    fn add(&mut self, item: Item);
    fn find(&self, name: &str) -> Option<&Item>;
    fn totals_by_category(&self) -> HashMap<Category, u32>;
}
```

Input fields may carry spaces — `hammer, tool, 3` and `hammer,tool,3` must parse
identically.

## The four places this gets interesting

**Which derives does each type need, and why?** This is the real exercise, and
guessing is slower than reasoning. Work backwards from how each type is used:

| Need | Forces |
| ---- | ------ |
| `assert_eq!` compares it | `PartialEq` |
| `assert_eq!` prints it on failure | `Debug` |
| it is a `HashMap` key | `Eq` *and* `Hash` |
| you want to use it after passing it along | `Copy` or `Clone` |

`Category` ends up with the longest list because it is a map key. `Item` holds a
`String`, which is not `Copy`, so `Item` cannot be `Copy` no matter what you
write.

**Three different failures, three different variants.** It is tempting to make
every error a `String`. Resist: `UnknownCategory("sport")` lets a caller `match`
on exactly what went wrong and even recover, while `"bad category: sport"`
forces it to parse English. That is the whole reason `ParseError` is an enum.

**Converting someone else's error.** `fields[2].parse::<u32>()` does not fail
with *your* error type — it fails with `ParseIntError`. `?` cannot bridge that
gap on its own here, so `map_err` renames the failure first:

```rust
let quantity = fields[2]
    .parse::<u32>()
    .map_err(|_| ParseError::BadQuantity(fields[2].to_string()))?;
```

Read it as: try to parse; if it fails, relabel the failure as mine; then `?`
propagates it. (The intermediate course replaces `map_err` here with a `From`
impl so that plain `?` does the conversion.)

**Borrowing out of a collection.** `find` returns `Option<&Item>`, not
`Option<Item>`. Returning the owned `Item` would mean removing it from the
inventory or cloning it; returning a reference lends the caller a look at the
item that stays where it is. This is [[rust-b-borrowing|borrowing]] doing its
job inside a data structure.

## Check yourself

1. Why can `Category` be `Copy` while `Item` cannot?
2. `parse_all` stops at the first bad line. Where exactly, and what happens to
   the items it already parsed?
3. What breaks if you remove `Hash` from `Category`? Predict the error before
   trying it.
4. Why does `find` take `&self` but `add` take `&mut self`?

## Going further

- Make `parse_all` collect *every* error instead of stopping at the first, by
  returning `Result<Vec<Item>, Vec<ParseError>>`.
- Add `remove(&mut self, name: &str) -> Option<Item>` and notice that this one
  really does hand back an owned value.
- Add `low_stock(&self, threshold: u32) -> Vec<&Item>` and see how much shorter
  it gets after the next project's iterator practice.

> **Takeaway:** design the types first. An enum with meaningful variants, a
> struct with the right fields, and a `Result` that names its failures turn most
> of the remaining code into short, obvious functions.
