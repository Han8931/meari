# Meari Manual

The complete guide: every command, key, and config option. For the concept and a
quick start, see the [README](../README.md).

- [Running Meari](#running-meari)
- [Configuration](#configuration)
  - [Vault location](#vault-location)
  - [AI providers](#ai-providers-openai-compatible)
  - [Layouts & pane sizes](#layouts--pane-sizes)
- [The vault TUI (`meari -vault`)](#the-vault-tui-meari--vault)
  - [The notes tree](#the-notes-tree)
  - [Commands & study](#commands--study)
  - [Markdown highlighting](#markdown-highlighting)
- [Courses (`:course` / `:revise`)](#courses-course--revise)
- [The coding tutor (`meari -tutor`)](#the-coding-tutor-meari--tutor)
- [The chat pane (both TUIs)](#the-chat-pane-both-tuis)
- [The editor (center pane)](#the-editor-center-pane)
- [The command line (`:`)](#the-command-line-)
- [The desktop app (`gui/`)](#the-desktop-app-gui)
- [Project layout](#project-layout)
- [Notes & current limits](#notes--current-limits)

## Running Meari

```bash
go build -o meari .
./meari -vault   (or -v)       # the learning vault, in the terminal
./meari                        # coding tutor — guided setup wizard
./meari -tutor   (or -t)       # coding tutor — skip the wizard into the curriculum
./meari -topic "spanish subjunctive"  # coding tutor — jump to a topic
./meari -vim / -default        # force Vim / non-Vim editor keybindings
./meari check                  # diagnose the AI provider connection
```

The two vault front-ends — terminal (`-vault`) and the desktop app (`gui/`) — are driven
by the same core over the same vault directory, so a note created in one shows up in the
other.

In the terminal, notes and courses are two sections of one app: the **NOTES** and
**COURSES** tabs in the top bar. Switch with `Ctrl-T`, a click on a tab, or `:vault` /
`:tutor`. Switching is instant and each section keeps its state — the open note, cursor
and chat on one side, the course position and draft on the other — and a reply or
course build that is still running keeps landing in its own section while you are in
the other.

## Configuration

Meari keeps all its state — `config.toml`, `data/` (progress), `workspace/` (drafts),
`exports/`, and generated courses — in one **global home**, so it behaves the same no
matter which directory you launch it from. The home is resolved in this order:

1. `$MEARI_HOME`, if set (an explicit override; `~/` expands).
2. The current directory, **if** it already holds a `config.toml` or a `vault/` — so
   running from the repo or a portable folder keeps everything local (the historical
   behavior).
3. `$XDG_CONFIG_HOME/meari` (default `~/.config/meari`), created on first run.

The `:config` command opens `<home>/config.toml` in your `$EDITOR` from inside the app,
creating it from a template if it doesn't exist; on save, the layout re-applies live.
`-config <path>` overrides the file location for one run.

### Vault location

By default the vault lives in `./vault` next to meari. Point it anywhere — e.g. an
existing Obsidian vault (notes with hand-written or unparseable frontmatter still
load; the header just stays in the body):

```toml
[vault]
dir = "~/Documents/my-notes"   # "~/" expands; relative paths are rooted at meari
# course_dir = "..."           # where generated courses live; default:
#                              # <app dir>/meari-course — outside your vault
# publish_dir = "..."          # where :publish copies shareable courses; default:
#                              # <app dir>/meari-publish — point it at a git repo
```

### AI providers (OpenAI-compatible)

Every provider is reached through the OpenAI-compatible chat-completions API, so one
code path works for all — only the base URL / model / key differ.

**OpenAI**
```toml
[ai]
provider = "openai"
model = "gpt-4o-mini"
api_key_env = "OPENAI_API_KEY"   # the NAME of the env var holding your key…
# api_key = "sk-..."             # …or paste the key itself (env var wins)
```
```bash
export OPENAI_API_KEY=sk-...     # in the same shell you run meari from
```

**Ollama (local, no key needed)**
```toml
[ai]
provider = "ollama"
model = "llama3.1"
# base_url defaults to http://localhost:11434/v1
```

**Any compatible gateway**
```toml
[ai]
provider = "compatible"
base_url = "https://your-gateway/v1"
model = "your-model"
api_key_env = "YOUR_KEY_ENV"   # optional — no-auth local servers work without a key
# timeout_seconds = 120        # raise for big/slow local models
```

**Diagnose your connection** with `meari check` — it prints the resolved
provider/base URL/model/key status, verifies the model exists upstream, and sends
a real test request:

```
$ meari check
Meari AI connection check
  provider:  ollama
  base url:  http://localhost:11434/v1
  model:     qwen3-coder-next:latest
  api key:   not set (looked in $OPENAI_API_KEY)

✓ provider reachable; model "qwen3-coder-next:latest" is available (7 models total)
✓ chat round-trip OK in 252ms
```

### Layouts & pane sizes

Set `ui.layout` in `config.toml` (or change it live with `:config`):

- **`vertical`** (default) — three side-by-side columns: notes │ editor │ chat.
- **`horizontal`** — notes on the left, with the **content on top and your input on the
  bottom**. Better for reading- and writing-heavy subjects.

Set your **default pane split** with `sidebar_percent` / `chat_percent` under `[ui]`
(percent of the width; the editor takes the rest — e.g. `chat_percent = 45` for a
chat-heavy layout). `:compact` / `:wide` still adjust live from that base, and
`sidebar_folded = true` starts with the left pane folded away (`:fold` toggles it
live, in both TUIs).

Transient command feedback (copy confirmations, resize/fold notices, unknown
commands…) appears briefly in the **bottom status bar**, keeping the chat transcript
for actual conversation. The editor pins the **challenge statement above the code** as
a labeled description block, wrapped to the pane width — so the problem stays readable
however long the chat gets, without polluting your buffer (essay study pins the prompt
as a `>` header the same way).

## The vault TUI (`meari -vault`)

The 3-pane terminal vault: **notes** (left, a file tree mirroring your real folder
structure) │ **editor** (center) │ **chat / study** (right).

### The notes tree

The tree shows your vault as it is on disk, NERDTree/Obsidian-style — directories
first (`▸` folded / `▾` unfolded), files indented beneath them, the open note in bold.
The **vault root** is the bold `vault` row at the top: everything nests under it, and
it's always present — even on a fresh, course-only vault — so there's always somewhere
to create your first note. (The row shows a fixed `vault` label, never your real
directory path, so nothing personal leaks on screen.)

- `j`/`k` move · `Enter` opens a note / folds-unfolds a directory (including the root)
- `r` reloads the tree from disk (pick up files changed by another app, git, or `:publish`)
- `Space` marks files/folders (amber) for a batch operation
- `m` opens the node menu: **(a)dd** — type a path, end with `/` for a folder;
  **(m)ove/rename** — edit the prefilled path; **(d)elete** — the marked rows (or the
  cursor row) after a `y/n` confirm. Deletes clear the editor if the open note went
  with them; renames follow the open note.
- **New notes default to the vault root.** Run `m` → `a` on the **vault root row** (or
  on any root-level note) and the add prompt starts empty, so the note lands at the top
  of your vault instead of inside a subfolder. Selecting a directory first prefills its
  path. (The root itself can't be moved, deleted, or marked — it's the container.)

### Commands & study

- `Ctrl-W` then `h` / `l` move focus · `Ctrl-W` then `z` zoom the focused pane (`:zoom`)
  · `Ctrl-S` save · `Ctrl-C` quit
- `Ctrl-P` — command palette: type to fuzzy-search every command (names, aliases, and
  descriptions); `Enter` runs it, or prefills the `:` line when it needs an argument
- `:help` (or `?` in the notes tree) — the full command and key reference, scrollable
- `:learn <topic>` — generate an AI lesson note (e.g. `:learn the french revolution`)
- `:new <title>` — create a blank note
- `:read` (alias `:preview`) — read the open note typeset: markdown markers hidden,
  headings, lists, callouts and shaded code panels, prose held to a comfortable
  width. `/` search, `v`/`y` select and copy, `gd` follow a `[[link]]`, `{`/`}` jump
  paragraphs; `i` or `Esc` goes back to editing. Course lessons always render this way.
- `:polish` / `:edit <instruction>` — AI-edit the open note. `:polish` does a light
  copy-edit (grammar, clarity, flow; meaning and structure kept); `:edit make this more
  concise` takes any instruction. The proposed rewrite **streams into the chat for you to
  read** — nothing changes yet — then **`:apply`** swaps it into the editor (press `u` to
  undo) or **`:discard`** drops it. Opening another note or going offline cancels a
  pending proposal.
  - **Edit just a selection:** in the editor, select text in Visual mode (`v`/`V`), then
    type `:polish` or `:edit <instruction>` — the command acts on the selection and
    `:apply` rewrites only that span (it's left untouched if the surrounding text changed
    in the meantime). With no selection, the whole note is edited.
- `:ask` / `:discuss [question]` — **talk with the tutor about a selection.** Select text
  in the editor (Visual mode) and type `:ask` to make that excerpt the subject of the
  chat — it stays the topic across follow-up questions until you open another note. Add a
  question (`:ask is this rigorous?`) to send it right away, or omit it to jump to the
  chat and type. (To rewrite the selection instead of discussing it, use `:polish` /
  `:edit` on it.)
- `:capture` / `:capture all` — **keep the Q&A you asked about this lecture.** `:capture`
  saves the last question and the tutor's answer into your own companion note at
  `My Notes/<Lecture Title>.md`; `:capture all` saves the whole conversation. Captures
  append under a `## Notes & Questions` heading (capturing again reuses it, never
  duplicating the heading), and work offline. The **lecture itself is never modified** —
  the companion note `[[wikilinks]]` back to it, so it appears in the lecture's
  `:backlinks` panel and survives a course `:revise`. Over time these notes become your
  own version of the material.
- `:weave [instruction]` — **turn the pile of captured Q&A into real notes.**
  Rewrites the companion note into one coherent document: material grouped under
  descriptive headings by subject, each question's insight folded into the prose where it
  belongs (no trailing list of raw `**Q:**` items), duplicate answers merged. The rewrite
  streams into the chat as a *proposal* — `:apply` writes it, `:discard` drops it, the
  same review flow as `:polish`. You stay on the lecture while reviewing; the proposal
  targets the companion note directly. Add an instruction to steer it
  (`:weave keep it terse`). Needs an AI provider — plain `:capture` works offline.
- `:essay` — study the open note: write an answer in the editor, then `:grade` to check
  it; `:answer` reveals a model answer; `:done` ends the study
- `:backlinks` — toggle the "↩ Linked mentions" panel under the editor, listing the
  notes whose `[[wikilinks]]` point at the open note (Obsidian-style backlinks)
- `:course` / `:revise` / `:publish` — build, refine, or share a course from the
  open note (see [Courses](#courses-course--revise))
- `:export` — write the current chat transcript to `exports/chat-<note>-<time>.md`
  in the app directory (works in the tutor too)
- `:tutor` (or `Ctrl-T`) — switch to the COURSES section; `Ctrl-T` / `:vault` comes back
  to this note exactly as you left it

### Markdown highlighting

The editor highlights `# headings`, ` ```fenced code``` ` (with real Go/Python
highlighting when the fence names the language), `` `inline code` ``, `[[wikilinks]]`,
`> blockquotes` (spanning wrapped lines), `-`/`*`/`+` list markers, and `*italic*` /
`**bold**` / `***both***`. Highlighting is color-only — it never shifts a character —
and is stable while the cursor moves or the view scrolls.

## Courses (`:course` / `:revise`)

A course is a runnable curriculum built **from one of your notes**. In the vault,
open the note and:

- **`:course`** — a short interview opens in the chat pane (difficulty, scope —
  just this note or its linked notes too — and a title; answer any subset or say
  **"defaults"**: incremental ordering, comprehensive coverage of the note). The
  build then streams its progress into the chat. `Esc` cancels the interview.
- **`:course defaults`** — skip the interview entirely (also what offline does).
- **`:revise [feedback]`** — with the course's manifest or any of its lessons open:
  re-critique and rebuild it, optionally steered by free-form feedback
  (`:revise make module 2 harder, add more code exercises`). Revision keeps the
  course's id and folder, so your study progress survives.

**The agentic pipeline** behind both: plan an outline from the note's actual
content → critique it (coverage, grounding, order, granularity) → write lessons for
gaps and author one exercise per topic → **verify**: every code exercise's reference
solution runs against its tests in the real executor, failures are repaired (≤2
rounds) or the topic demotes to an essay — a broken challenge never ships; essay
prompts get one judge round; `[[wikilinks]]` that resolve to nothing are unlinked →
a completeness critic adds whatever the outline missed as an `## Addenda` module.

**On disk**, a course is plain markdown under `meari-course/<Title>/` in the **app
directory** (not your notes vault — set `course_dir` under `[vault]` to move it):
`course.md` is the manifest (`## Module` headings with `- [[topic]]` links you can
reorder or delete by hand); generated lessons live next to it; topics that reuse
your existing notes stay where they are, gaining only a `study:` frontmatter block.
A topic note with no study block defaults to "explain this note" — so a hand-written
manifest over existing notes is already a runnable course. Deleting the course's
folder deletes the course.

**Taking a course** happens in the tutor: `:topic` lists vault courses in the picker
under the built-ins, and `:topic <name>` accepts the id, the title, any unique
substring (`:topic nosql`), with Tab completing the argument. Code topics run the
executor; essay topics are graded as prose; progress and "continue where you left
off" work exactly like the built-in curricula.

Re-running `:course` on the same note with the **same title** rebuilds the course in
place (progress kept); a **different title** creates a separate course alongside it.

**Sharing a course** — with the course's manifest or any of its lessons open,
**`:publish`** copies the course into `meari-publish/<Title>/` in the app directory
(set `publish_dir` under `[vault]` to point somewhere else, e.g. a git repo;
`:publish <dir>` overrides it once). The copy is **self-contained**: linked topic
notes that live elsewhere in your vault are copied in alongside the manifest, so
the folder works without your vault. Your original course stays put — `:publish`
again refreshes the shared copy. To share: `git init`/commit/push the publish
directory. A recipient drops the course folder into their own `meari-course/`
directory (or points `course_dir` at the clone) and studies it with `:topic` in
the tutor, exactly like their own courses.

## The coding tutor (`meari -tutor`)

A bare `meari` launch opens the **launch dashboard** — one full-screen course list
with everything you can do (`↑`/`↓` or `j`/`k` to move, `Enter` to choose,
`g`/`G` jump to top/bottom, `q` to quit):

- **Continue** — your saved session, shown first so `Enter` alone resumes it.
- **Courses** — every meari-course by name (`:course` creations, cloned/shared
  ones, the seeded Go track), each row showing its difficulty and your
  progress. Entering one starts it directly — a course carries its own level,
  so there are no follow-up questions.
- **A topic of my own** — type anything; the AI writes the lesson and challenge.
- **Recent notes** — your three most recently edited notes; choosing one opens it in
  the NOTES section.
- **Open my notes** — jump straight to the NOTES section instead (`Ctrl-T` does the same
  from anywhere).

**The seeded Go track.** On first launch Meari writes its built-in Go course —
pre-authored and fully offline, going deep from imperative basics & the type
system through closures, slices/maps, structs, JSON, interfaces, and pointers —
into the courses directory **as ordinary markdown courses**, the same format
`:course` produces: `meari-course/Go/Beginner/`, `Go/Intermediate/`, and
`Go/Advanced/`. So they're editable, `:revise`-able, and `:publish`-able like
any course you build; delete their folders and they stay gone.

**Difficulty families.** That nested layout works for your own courses too: put
levels of one course side by side (`meari-course/Rust/Beginner/course.md`,
`meari-course/Rust/Advanced/course.md`) and set each manifest's `level:`, shown
on the course's dashboard row. A manifest without an explicit `id:` gets one
from its folder path (`rust-beginner`), so nested levels never collide.

The `-tutor` (`-t`) and `-topic` flags skip the dashboard for returning users.

**Global keys** (any pane):

- `Ctrl-W` then `h` / `l` — move focus left / right, Vim window-style
  (`Tab` / `Shift-Tab` also cycle focus)
- `Ctrl-W` then `z` (or `o`) — zoom: show only the focused pane at full width;
  `Ctrl-W h`/`l` then flips between panes while zoomed, and `Ctrl-W z` (or `:zoom`)
  restores the split. Terminals narrower than 90 columns always show one pane at a
  time this way, with the other panes listed as tabs in the pane header.
- `Ctrl-R` — check / submit the current item
- `Ctrl-N` — advance to the next item on the current topic
- `Ctrl-C` — quit (your work and progress are saved)

In the **left pane**, `j`/`k` move and `Enter` opens an item. In the **chat** pane,
type a question and press `Enter` to ask the tutor.

`Ctrl-P` opens the **command palette** from any pane, and `:help` (or `?` in the
left pane) shows every command and key — both are generated from the same command
table, so they are always complete.

**Global commands** — type `:` in the left pane (or use the editor's `:` line):

- `:topic <subject>` / `:subject <subject>` — switch subject (built-in or vault
  course); no argument opens a picker. Accepts ids, titles, and unique substrings;
  Tab completes the argument. Keeps your current level.
- `:submit` / `:run` — check the current item from any pane (no Ctrl-S needed).
- `:view auto|chat|code` — pick the screen. `auto` (default) follows the topic:
  **essay topics hide the editor** — the lesson, conversation, and your answer all
  live in the chat pane (type the answer in the chat input: `Enter` chats,
  `:submit` grades it); code topics keep the three-pane screen. Config default:
  `ui.view`.
- `:export` — write the chat transcript to `exports/` in the app directory.
- `:vault` (or `Ctrl-T`) — switch to the NOTES section; `Ctrl-T` / `:tutor` from there
  switches back, and your course session is exactly where you left it.
- `:progress` — progress summary (completion bars + activity).
- `:task` — fold the TASK card above the code editor to one line (and back), when a
  long challenge prompt is taking too much room.
- `:clear` — clear the chat transcript. `:clear progress` / `:clear drafts` wipe saved
  history / drafts (each confirms first).

## The chat pane (both TUIs)

- Speaker **badges** (` you ` / ` tutor ` / ` lesson ` on colored backgrounds) make turns
  easy to tell apart; fenced ``` code blocks in tutor/lesson messages are
  **syntax-highlighted** behind a gutter bar.
- Everything wraps to the pane — long words, URLs, and code lines included (code
  hard-wraps under its gutter rather than being cut off). Need more room? `:compact`
  repeatedly grows the chat pane up to ~60% of the width (`:wide` gives it back to the
  editor) — in both TUIs.
- An animated **progress line** ("⠹ tutor thinking…") shows inside the pane while the
  AI works. The input area sits in a **shaded grey field** under a `>` prompt and is
  **three rows tall** so longer questions wrap visibly.
- **`Enter` sends** your message; **`Ctrl-J` (or `Alt-Enter`) inserts a line break** for a
  multi-line question. (Terminals send the same byte for `Enter` and `Ctrl-Enter`, so a
  true Ctrl-Enter binding can't work — `Ctrl-J` is the reliable "newline" key, and on many
  terminals it's exactly what Ctrl-Enter emits anyway.)
- The transcript is **per-topic**: switching topics/notes gives you a clean pane for the
  new one, and returning to a previous topic restores its chat and study history.
- Replies **stream in live**, and every question carries the **current context** — the
  lesson, the challenge, and your in-progress code (or the open note and your essay
  draft) — so answers relate to what's on screen. Long conversations send only the most
  recent turns to the model.
- **↑/↓ recall your previous questions** (when the input is empty), readline-style.
- **Drag to copy:** click and drag across the transcript to select text; **releasing the
  drag copies the selection** to the clipboard automatically (no key needed). `Alt-C` /
  `Option-C` also copies the current selection — but some Linux terminals intercept
  `Alt-<key>`, which is why release-to-copy is the reliable path. (For your terminal's own
  selection instead, hold `Shift` on Linux / `Option` on macOS while dragging to bypass the
  app's mouse capture.)
- **Copy a reply:** with the chat focused, `Option-O` (macOS) / `Alt-O` (Linux) copies the
  tutor's last reply to the clipboard; `:copy code` grabs just its last code block and
  `:copy all` the whole transcript. Copying uses the native clipboard *and* OSC 52, so it
  also works over SSH in supporting terminals. (On macOS, if your terminal sends Option
  as Meta/Esc+, both modes work; `Cmd-O` can't reach a terminal app.)
- **Paste a question:** `Option-V` (macOS) / `Alt-V` (Linux) inserts the system
  clipboard into the chat input; `:paste` does the same and focuses the input
  (`Ctrl-V` while typing, or the terminal's own `Cmd-V` paste, work too).

**Scrolling the chat** (lessons and replies get long):

- **Left click** — focuses the pane under the cursor.
- **Mouse wheel** — scrolls whatever pane is under the cursor, without changing focus
  (like `ranger`/`lf`).
- With the chat focused: `Ctrl-F`/`Ctrl-B` page, `Ctrl-D`/`Ctrl-U` half-page,
  `Shift-↑`/`Shift-↓` by line, plus `PgUp`/`PgDn`. New messages only jump you to the
  bottom when you were already there, so reading back isn't interrupted.

## The editor (center pane)

A modal, Vim-style editor (configurable). Set `editor.keybindings` to `"vim"` or
`"default"` in `config.toml`. The current mode is unmistakable: a **green `NORMAL`** /
**blue `INSERT`** badge in the status line and a steady, color-coded cursor.

**Vim mode — Normal**
- Move: `h j k l` · `w` next word · `b` previous word · `e` end-of-word ·
  `0`/`^` line start · `$` line end · `gg`/`G` top/bottom of file ·
  `{`/`}` (Shift-[ / Shift-]) previous/next paragraph · `Ctrl-E`/`Ctrl-Y` scroll by line
- **Jumplist:** `G`, `{`/`}`, and searches record where you came from — `Ctrl-O` walks
  back, `Ctrl-I` (`Tab`) forward, Vim-style; the view always follows the cursor
- **Counts:** a numeric prefix repeats motions and edits — `3w`, `5x`, `2dd`, `3yy`, `2>>`, `2J`
- **Char find:** `f`/`F` to a character (forward/back), `t`/`T` till before it; `;`/`,` repeat
- **Search:** `/pattern` then Enter; `n`/`N` next/previous match (wraps)
- `J` joins lines · `~` toggles case
- Enter Insert: `i` `a` · `I`/`A` (line start/end) · `o`/`O` (open line below/above,
  **at the current line's indentation**)
- Edit: `x` · `r<char>` · `dd` · `dw` · `D` · `cc`/`cw`/`C` · `<<`/`>>` dedent/indent line
- Register: deletes and `yy` (yank line) fill the unnamed register; `p`/`P` paste
  after/before (falls back to the system clipboard when the register is empty).
  **Yanks (`yy`, visual `y`) also copy to the system clipboard** (native + OSC 52, so
  it works over SSH) — paste them into any other app. Deletes stay register-only.
- **Paste from other apps:** `Alt-V`/`Option-V` inserts the system clipboard at the
  cursor in any mode; the terminal's `Cmd-V` paste lands literally too (it can never
  fire as Vim commands)
- **Undo/redo:** `u` undo · `Ctrl-R` redo (an Insert session is one undo unit; the
  restored change is centered on screen; in the coding TUI, run tests with
  `Ctrl-S`/`:submit` while the editor is focused)
- **Visual mode:** `v` charwise · `V` linewise — motions extend the highlighted
  selection; `d`/`x` delete · `y` yank · `c` change · `<`/`>` indent · `o` swap ends ·
  `Esc` cancels
- `Esc` returns to Normal (and cancels a half-typed operator like `d`)
- **Insert mode:** `Tab` indents (4 spaces); **Enter auto-indents** the new line — one
  level deeper after `{`, `(`, `[` or `:` — and typing `}` on a blank-indented line
  **dedents it electrically**; `o`/`O` follow the same rules

`Ctrl-S` submit / `Ctrl-Q` quit work in any mode.

## The command line (`:`)

- `:submit` — check the current item (same as `Ctrl-R`)
- `:w` — save a draft and keep editing (resume later)
- `:q` — leave the app (`:wq` saves + submits)
- `:config` — open `config.toml` in your `$EDITOR`; on save, the layout re-applies live

The `:` command line (and the editor's `:` / `/` prompts) recall **previous commands
with ↑/↓**, with separate histories for commands and searches — and **Tab-complete
command names** (Shift-Tab cycles backward), showing a Vim-wildmenu-style candidate
list in the status bar: `:co⇥` → `[compact]  config  copy  course`.

> `:w` (save & resume) is intentionally separate from `:submit` (check), so you can stop
> mid-answer and come back to it.

## The desktop app (`gui/`)

```bash
cd gui
wails dev          # live-reloading dev build
wails build        # -> gui/build/bin/Meari.app (macOS) / Meari (Linux)
```

A native window (Wails v2; WebKit) over the same vault and core as the TUI. A 3-pane
layout: **notes** (left, folding tree), a **markdown editor + live preview** (center),
and a **tutor chat** (right). The editor is CodeMirror 6 with **Vim keybindings** —
Normal/Visual/Insert, counts, registers, text objects — and **mouse selection integrates
with Vim** (drag to select into Visual mode, then `y`/`d`/`c`); `:w`/`:wq` save. Toggle
Vim off in the title bar for a plain editor. Runs offline with built-in content; configure
an AI provider for generated lessons and grading. See [`gui/README.md`](../gui/README.md)
for prerequisites and the full dev workflow.

## Project layout

```
main.go                 entry point: load config, construct deps, launch a front-end
internal/
  core/                 headless engine: vault+tutor orchestration both front-ends
                        drive (list/open/save/generate/backlinks/chat/essay)
  vault/                markdown vault: notes + frontmatter + [[wikilinks]] + file ops
  tutor/                OpenAI-compatible client; lesson/challenge/feedback/chat,
                        plus subject-agnostic GenerateNote + GradeEssay, + offline
  tui/                  the 3-pane Bubble Tea program (panes, async cmds, layout)
  config/               TOML config + defaults + flag overrides
  curriculum/           built-in ordered learning paths (modules + topics)
  editor/               embeddable Bubble Tea modal Vim editor + highlighters
  executor/             runs code against tests (timeout-guarded)
  drafts/               save/load/clear in-progress work by id
  progress/             progress.json — attempts + topic status
gui/                    native desktop app (Wails v2 + React); thin bindings over core,
                        CodeMirror + Vim editor — see gui/README.md

planned (see the README roadmap):
  index/                derived SQLite index: search, link graph, SRS, progress
  study/  srs/          study-mode graders (Quiz/Flashcard/Essay/Code) + scheduling
```

## Notes & current limits

- The code-execution path runs Python via `python3` with a timeout. It is **not a
  sandbox** — fine for a single trusted local learner; don't run untrusted code.
- Vim mode is "Vim-*style*" (motions, counts, `d`/`c`/`y` operators, visual mode,
  registers, undo/redo, the jumplist, the command line), not full Vim — no marks,
  macros, or `:s` substitution yet.
- `Ctrl-W` is reserved for pane navigation. In the editor, `Tab` indents in Insert
  mode and walks the jumplist forward in Normal mode.
- `Ctrl-E`/`Ctrl-Y` move the cursor line-by-line (the view scrolls with it at the
  window edges) — the textarea's viewport can't scroll independently of the cursor.
