package tui

// Stress tests for "the reader stops scrolling / snaps back": random notes
// (tables, code and box diagrams, Korean, headings, quotes, rules, long
// words) at random sizes, driven by random keys, wheel events and resizes.
// After every event the cursor must be on screen and on a real line, the view
// inside the document, and the event fast; a key right after the wheel must
// never pull the view back. Directed runs check that every way of moving
// reaches both ends of the document.

import (
	"fmt"
	"math/rand"
	"os"
	"strconv"
	"strings"
	"testing"
	"time"

	tea "github.com/charmbracelet/bubbletea"
)

var readerBlocks = []string{
	"Plain prose that wraps across several rows when the pane is narrow enough to force it.",
	"한국어 문장이 길게 이어지면서 줄바꿈이 여러 번 일어나는 단락입니다. 漢字도 섞여 있습니다.",
	"# Heading one",
	"## Heading two with a [[Wiki link]]",
	"| a | b | c |\n|---|---|---|\n| 1 | 2 | 3 |\n| 한국어 | long cell text | x |",
	"```\n+--------+     +-------+\n| client | --> | server|\n+--------+     +-------+\n```",
	"```text\n┌────┐\n│ hi │\n└────┘\n```",
	"```go\nfunc f() {\n\treturn\n}\n```",
	"> a quoted line\n> and another",
	"- item one\n- item two\n  - nested",
	"---",
	"https://example.com/a/very/long/path/that/never/breaks/anywhere/at/all",
	"Aggregate demand slopes down — prices → output; α·β ≈ γ… and ½×÷ café, again — and again → done.",
	"x",
	"",
}

func readerFuzzDoc(rng *rand.Rand) string {
	var parts []string
	for n := 1 + rng.Intn(25); n > 0; n-- {
		parts = append(parts, readerBlocks[rng.Intn(len(readerBlocks))])
	}
	return strings.Join(parts, "\n\n")
}

func wheelMsg(down bool) tea.MouseMsg {
	b := tea.MouseButtonWheelUp
	if down {
		b = tea.MouseButtonWheelDown
	}
	return tea.MouseMsg{Button: b, Action: tea.MouseActionPress}
}

func readerMaxTop(c chatModel) int { return max(0, len(c.contentLines)-c.vp.Height) }

// readerCheck fails when the cursor is off screen or on an ornament, or the
// view is outside the document.
func readerCheck(t *testing.T, c chatModel, ctx func() string) {
	t.Helper()
	if c.outlineOpen || len(c.contentLines) == 0 {
		return
	}
	top, h := c.vp.YOffset, c.vp.Height
	if c.curLine < top || c.curLine >= top+max(1, h) {
		t.Fatalf("cursor line %d off screen [%d,%d) %s", c.curLine, top, top+h, ctx())
	}
	if top > readerMaxTop(c) || top < 0 {
		t.Fatalf("view top %d outside [0,%d] %s", top, readerMaxTop(c), ctx())
	}
	if c.isDecor(c.curLine) {
		allDecor := true
		for i := range c.contentLines {
			allDecor = allDecor && c.isDecor(i)
		}
		if !allDecor {
			t.Fatalf("cursor parked on ornament line %d %q %s", c.curLine, c.lineText(c.curLine), ctx())
		}
	}
}

var readerFuzzKeys = []string{"j", "k", "h", "l", "w", "b", "e", "W", "B", "0", "$", "^", "G", "gg",
	"{", "}", "H", "M", "L", "zz", "zt", "zb", "]]", "[[", "5j", "3w", "ctrl+e", "ctrl+y", "ctrl+d",
	"ctrl+u", "ctrl+f", "ctrl+b", "pgdown", "pgup", "up", "down", "v", "V", "esc", "/a", "enter", "n",
	"wheeldown", "wheelup", "wheeldown", "wheelup", "wheeldown", "resize"}

func readerSend(c chatModel, k string, rng *rand.Rand) chatModel {
	switch k {
	case "wheeldown", "wheelup":
		c, _ = c.Update(wheelMsg(k == "wheeldown"))
		return c
	case "resize":
		c.setSize(8+rng.Intn(110), 2+rng.Intn(40))
		return c
	}
	if strings.HasPrefix(k, "ctrl+") || k == "esc" || k == "enter" || k == "up" || k == "down" ||
		k == "pgdown" || k == "pgup" {
		c, _ = c.Update(fuzzMsg(k))
		return c
	}
	for _, r := range k {
		c, _ = c.Update(fuzzMsg(string(r)))
	}
	return c
}

func newFuzzReader(rng *rand.Rand) (chatModel, string) {
	doc := readerFuzzDoc(rng)
	w, h := 8+rng.Intn(110), 2+rng.Intn(40)
	c := newLessonPane()
	c.focused = true
	c.setSize(w, h)
	c.setLesson(doc)
	return c, fmt.Sprintf("size %dx%d doc=%q", w, h, doc)
}

func TestReaderScrollFuzz(t *testing.T) {
	copyToClipboard = func(string) error { return nil }
	rng := rand.New(rand.NewSource(fuzzSeed(21)))
	for round := 0; round < 400; round++ {
		c, desc := newFuzzReader(rng)
		var seq []string
		ctx := func() string { return fmt.Sprintf("after %v, %s", seq, desc) }
		for i := 0; i < 150; i++ {
			k := readerFuzzKeys[rng.Intn(len(readerFuzzKeys))]
			seq = append(seq, k)
			start := time.Now()
			c = readerSend(c, k, rng)
			_ = c.view()
			if d := time.Since(start); d > 100*time.Millisecond {
				t.Fatalf("slow event (%v) %s", d, ctx())
			}
			readerCheck(t, c, ctx)
			if (k == "wheeldown" || k == "wheelup") && !c.outlineOpen {
				// No snap-back: j never pulls the view up, k never down.
				top := c.vp.YOffset
				if j, _ := c.Update(fuzzMsg("j")); j.vp.YOffset < top {
					t.Fatalf("j after the wheel moved the view up %d -> %d %s", top, j.vp.YOffset, ctx())
				}
				if k2, _ := c.Update(fuzzMsg("k")); k2.vp.YOffset > top {
					t.Fatalf("k after the wheel moved the view down %d -> %d %s", top, k2.vp.YOffset, ctx())
				}
			}
		}
	}
}

// Every way of moving reaches both ends of the document, at any size.
func TestReaderMotionsReachBothEnds(t *testing.T) {
	rng := rand.New(rand.NewSource(fuzzSeed(5)))
	type run struct{ down, up string }
	runs := []run{{"j", "k"}, {"down", "up"}, {"w", "b"}, {"e", "b"}, {"}", "{"}, {"ctrl+d", "ctrl+u"},
		{"ctrl+f", "ctrl+b"}, {"pgdown", "pgup"}, {"ctrl+e", "ctrl+y"}, {"wheeldown", "wheelup"}, {"G", "gg"}}
	for round := 0; round < 150; round++ {
		c, desc := newFuzzReader(rng)
		n := len(c.contentLines)
		if n == 0 {
			continue
		}
		// The last and first lines a cursor can stand on (ornaments excluded).
		last, first := n-1, 0
		for last > 0 && c.isDecor(last) {
			last--
		}
		for first < n-1 && c.isDecor(first) {
			first++
		}
		lastWord, firstWord := last, first
		for lastWord > 0 && len(c.readerWords(lastWord)) == 0 {
			lastWord--
		}
		for firstWord < n-1 && len(c.readerWords(firstWord)) == 0 {
			firstWord++
		}
		hasWords := false
		for i := 0; i < n && !hasWords; i++ {
			hasWords = len(c.readerWords(i)) > 0
		}
		for _, r := range runs {
			if !hasWords && (r.down == "w" || r.down == "e") {
				continue // nothing for w/b/e to land on
			}
			cc := c
			endDown, endUp := last, first
			if r.down == "w" || r.down == "e" {
				endDown, endUp = lastWord, firstWord
			}
			for i := 0; i < 3000; i++ {
				cc = readerSend(cc, r.down, rng)
				readerCheck(t, cc, func() string { return r.down + " " + desc })
				if cc.curLine == endDown && (cc.vp.YOffset == readerMaxTop(cc) || cc.vp.YOffset == endDown) {
					break
				}
			}
			// The view reaches the end, except that w/e keep the cursor (on
			// the last word) on screen when more wordless rows follow it than
			// the pane holds.
			wantTop := readerMaxTop(cc)
			if r.down == "w" || r.down == "e" {
				wantTop = min(wantTop, endDown)
			}
			if cc.vp.YOffset != wantTop {
				t.Fatalf("%s stopped scrolling at top %d of %d: %s", r.down, cc.vp.YOffset, wantTop, desc)
			}
			if r.down != "wheeldown" && r.down != "ctrl+e" && cc.curLine != endDown {
				t.Fatalf("%s stuck at line %d of %d: %s", r.down, cc.curLine, endDown, desc)
			}
			for i := 0; i < 3000; i++ {
				cc = readerSend(cc, r.up, rng)
				readerCheck(t, cc, func() string { return r.up + " " + desc })
				if cc.vp.YOffset <= max(0, endUp-cc.vp.Height+1) && (cc.curLine == endUp || r.up == "wheelup" || r.up == "ctrl+y") && (cc.vp.YOffset == 0 || r.up == "b") {
					break
				}
			}
			wantUp := 0
			if r.up == "b" {
				wantUp = max(0, endUp-cc.vp.Height+1)
			}
			if cc.vp.YOffset != wantUp || (r.up != "wheelup" && r.up != "ctrl+y" && cc.curLine != endUp) {
				t.Fatalf("%s stuck at line %d (want %d) top %d: %s", r.up, cc.curLine, endUp, cc.vp.YOffset, desc)
			}
		}
	}
}

// fuzzSeed is def unless MEARI_FUZZ_SEED is set, so a long soak can try many
// seeds: for s in $(seq 100); do MEARI_FUZZ_SEED=$s go test ./internal/...; done
func fuzzSeed(def int64) int64 {
	if v, err := strconv.ParseInt(os.Getenv("MEARI_FUZZ_SEED"), 10, 64); err == nil {
		return def*1000003 + v
	}
	return def
}
