package editor

// Stress tests for "the editor stops scrolling / freezes": random documents
// (exact-width lines, wide Korean/CJK/emoji text, long words, blank runs,
// tables) at random sizes, driven by random keys and wheel events. After every
// event the cursor must be on screen, the view must not be scrolled into the
// blank padding, and each event must be fast. Directed runs check that j/k,
// w/b/e, {/}, arrows and the wheel always reach both ends of the buffer.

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

var fuzzWords = []string{"a", "word", "—", "AD—AS", "→", "α·β", "x≈y…", "½×÷", "café", "longer", "한국어", "문장입니다", "漢字", "🙂", "x=1", "|", "---",
	"https://example.com/a/very/long/path/that/never/breaks", "", "  ", "\t"}

// fuzzDoc builds a random buffer for a textarea with content width cw.
func fuzzDoc(rng *rand.Rand, cw, maxLines int) string {
	n := 1 + rng.Intn(maxLines)
	lines := make([]string, n)
	for i := range lines {
		switch rng.Intn(9) {
		case 0:
			lines[i] = ""
		case 1: // a single word exactly the content width (or a multiple)
			lines[i] = strings.Repeat("x", cw*(1+rng.Intn(2)))
		case 2: // words, then a word ending exactly on the width
			pre := strings.Repeat("ab ", rng.Intn(cw/3+1))
			lines[i] = pre + strings.Repeat("y", max(1, cw-len(pre)%max(1, cw)))
		case 3: // wide runes filling a row (2 cells each)
			lines[i] = strings.Repeat("가", cw/2+rng.Intn(3))
		case 4: // a markdown table row
			lines[i] = "| " + strings.Repeat("cell | ", 1+rng.Intn(cw/7+1))
		case 5: // trailing / leading spaces
			lines[i] = strings.Repeat(" ", rng.Intn(4)) + "text" + strings.Repeat(" ", rng.Intn(cw+2))
		default:
			var b strings.Builder
			for k := rng.Intn(25); k > 0; k-- {
				b.WriteString(fuzzWords[rng.Intn(len(fuzzWords))])
				b.WriteString(" ")
			}
			lines[i] = strings.TrimRight(b.String(), " ")
		}
	}
	return strings.Join(lines, "\n")
}

// contentRows counts the rows the textarea itself draws for the buffer: it
// renders a copy tall enough to show everything, marking the padding rows.
func contentRows(m Model) int {
	m.ta.EndOfBufferCharacter = '¤'
	m.ta.MaxHeight = 0 // no cap, so everything fits
	segs, _ := m.visualLayout()
	m.ta.SetHeight(len(segs) + 3) // a few padding rows mark the end
	m.ta, _ = m.ta.Update(tea.KeyMsg{Type: tea.KeyCtrlHome})
	rows := 0
	for _, r := range strings.Split(stripANSI(m.ta.View()), "\n") {
		if strings.Contains(r, "¤") {
			break
		}
		rows++
	}
	return rows
}

// screenCheck fails when the cursor is off screen or the view sits in padding.
func screenCheck(t *testing.T, m Model, ctx func() string) {
	t.Helper()
	if m.mode == modeCommand {
		return
	}
	segs, cur := m.visualLayout()
	h := m.visualHeight()
	top, ok := m.taYOffset()
	if !ok {
		t.Fatal("taYOffset unreadable")
	}
	if m.mode == modeVisual {
		top = m.visualTop
	}
	if cur < top || cur >= top+h {
		r, c := m.cursorPos()
		li := m.ta.LineInfo()
		t.Logf("cursor (%d,%d) li=%+v mode=%d", r, c, li, m.mode)
		for i := max(0, cur-3); i < min(len(segs), cur+3); i++ {
			t.Logf("seg %d %+v", i, segs[i])
		}
		t.Fatalf("cursor row %d off screen [%d,%d) %s", cur, top, top+h, ctx())
	}
	if maxTop := max(0, len(segs)-h); top > maxTop {
		t.Fatalf("view scrolled into padding: top %d > %d %s", top, maxTop, ctx())
	}
}

var fuzzEdKeys = []string{"j", "k", "h", "l", "w", "b", "e", "W", "B", "E", "0", "$", "^", "G", "gg",
	"{", "}", "ctrl+e", "ctrl+y", "ctrl+d", "ctrl+u", "ctrl+f", "ctrl+b", "down", "up", "left", "right",
	"pgdown", "pgup", "v", "V", "esc", "5j", "3w", "x", "u", "wheeldown", "wheelup", "wheeldown", "wheelup"}

func edMsgs(k string) []tea.Msg {
	switch k {
	case "wheeldown":
		return []tea.Msg{wheelDown()}
	case "wheelup":
		return []tea.Msg{wheelUp()}
	case "esc":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyEsc}}
	case "down":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyDown}}
	case "up":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyUp}}
	case "left":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyLeft}}
	case "right":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyRight}}
	case "pgdown":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyPgDown}}
	case "pgup":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyPgUp}}
	case "ctrl+e":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlE}}
	case "ctrl+y":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlY}}
	case "ctrl+d":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlD}}
	case "ctrl+u":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlU}}
	case "ctrl+f":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlF}}
	case "ctrl+b":
		return []tea.Msg{tea.KeyMsg{Type: tea.KeyCtrlB}}
	}
	var out []tea.Msg
	for _, r := range k {
		out = append(out, key(string(r)))
	}
	return out
}

func newFuzzEditor(rng *rand.Rand, vim bool) (Model, string) {
	w, h := 12+rng.Intn(80), 3+rng.Intn(18)
	probe := New("", vim, nil)
	probe.SetShowLineNumbers(rng.Intn(4) != 0)
	ln := probe.ta.ShowLineNumbers
	probe.SetSize(w, h)
	doc := fuzzDoc(rng, max(1, probe.ta.Width()), 30)
	m := New(doc, vim, nil)
	m.SetShowLineNumbers(ln)
	m.SetSize(w, h)
	_ = m.View()
	return m, fmt.Sprintf("size %dx%d numbers=%v vim=%v doc=%q", w, h, ln, vim, doc)
}

// The editor's wrap map (behind the wheel, mouse clicks and Visual mode) must
// match the rows the textarea draws, or the wheel would aim at the wrong rows.
func TestEditorWrapMapMatchesTextarea(t *testing.T) {
	rng := rand.New(rand.NewSource(fuzzSeed(7)))
	for i := 0; i < 400; i++ {
		m, desc := newFuzzEditor(rng, true)
		segs, _ := m.visualLayout()
		if got := contentRows(m); got != len(segs) {
			t.Fatalf("wrap map has %d rows, textarea draws %d: %s", len(segs), got, desc)
		}
		checkWrapMap(t, m, func() string { return desc })
	}
}

// checkWrapMap fails unless every character sits on the same screen row in
// the editor's wrap map as in the textarea (whose row comes from LineInfo).
func checkWrapMap(t *testing.T, m Model, ctx func() string) {
	t.Helper()
	{
		up := m
		for up.ta.Line() > 0 {
			r, c := up.cursorPos()
			li := up.ta.LineInfo()
			if !up.cursorUp() {
				t.Fatalf("cursorUp stuck at (%d,%d) li=%+v line %q width %d %s", r, c, li,
					strings.Split(up.Value(), "\n")[r], up.ta.Width(), ctx())
			}
		}
	}
	segs, _ := m.visualLayout()
	// Every character sits on the same row in both. The textarea's row of
	// a column comes from its own LineInfo.
	first := map[int]int{} // logical line -> index of its first seg
	for k, sg := range segs {
		if sg.first {
			first[sg.lineIdx] = k
		}
	}
	lines := strings.Split(m.Value(), "\n")
	for li, line := range lines {
		m.place(li, 0)
		for col := 0; col < len([]rune(line)); col++ {
			m.ta.SetCursor(col)
			want := m.ta.LineInfo().RowOffset
			got := -1
			for k := first[li]; k < len(segs) && segs[k].lineIdx == li; k++ {
				if col >= segs[k].start && col < segs[k].end {
					got = k - first[li]
					break
				}
			}
			if got != want {
				var rows []string
				for k := first[li]; k < len(segs) && segs[k].lineIdx == li; k++ {
					rows = append(rows, fmt.Sprintf("[%d,%d)", segs[k].start, segs[k].end))
				}
				var live []int
				for c := 0; c < len([]rune(line)); c++ {
					m.ta.SetCursor(c)
					live = append(live, m.ta.LineInfo().RowOffset)
				}
				t.Fatalf("line %d col %d: wrap map row %d, textarea row %d (all: %v, on line %d); map %v; line %q (content width %d) %s",
					li, col, got, want, live, m.ta.Line(), rows, line, m.ta.Width(), ctx())
			}
		}
	}
}

func TestEditorScrollFuzz(t *testing.T) {
	rng := rand.New(rand.NewSource(fuzzSeed(11)))
	for round := 0; round < 300; round++ {
		vim := round%5 != 0
		m, desc := newFuzzEditor(rng, vim)
		var seq []string
		ctx := func() string { return fmt.Sprintf("after %v, %s", seq, desc) }
		for i := 0; i < 120; i++ {
			k := fuzzEdKeys[rng.Intn(len(fuzzEdKeys))]
			if !vim && len(k) == 1 || !vim && (k == "gg" || k == "5j" || k == "3w") {
				continue // plain editor: letters would type
			}
			seq = append(seq, k)
			start := time.Now()
			wasTop, _ := m.taYOffset()
			m = render(m, edMsgs(k)...)
			if d := time.Since(start); d > 150*time.Millisecond {
				t.Fatalf("slow event (%v) %s", d, ctx())
			}
			screenCheck(t, m, ctx)
			if i%10 == 0 {
				checkWrapMap(t, m, ctx)
			}
			if k == "wheeldown" || k == "wheelup" {
				// No snap-back: a j right after the wheel never moves the view
				// up, and down at most one row (two when it skips the empty
				// row after an exactly-full wrapped line).
				if m.mode == modeVisual || !vim {
					continue
				}
				top, _ := m.taYOffset()
				probe := render(m, key("j"))
				if pt, _ := probe.taYOffset(); pt > top+2 || pt < top {
					t.Fatalf("view snapped from %d to %d on j after the wheel (was %d) %s", top, pt, wasTop, ctx())
				}
			}
		}
	}
}

// Every way of moving reaches both ends of the buffer, at any size.
func TestEditorMotionsReachBothEnds(t *testing.T) {
	rng := rand.New(rand.NewSource(fuzzSeed(3)))
	type run struct{ down, up string }
	runs := []run{{"j", "k"}, {"down", "up"}, {"w", "b"}, {"e", "b"}, {"W", "B"}, {"}", "{"},
		{"ctrl+d", "ctrl+u"}, {"ctrl+f", "ctrl+b"}, {"ctrl+e", "ctrl+y"}, {"wheeldown", "wheelup"}}
	for round := 0; round < 30; round++ {
		m, desc := newFuzzEditor(rng, true)
		last := m.ta.LineCount() - 1
		// e, like Vim's, never stops on a blank line: its end is the last
		// line holding a word.
		lastWord := last
		for lines := strings.Split(m.Value(), "\n"); lastWord > 0 && strings.TrimSpace(lines[lastWord]) == ""; lastWord-- {
		}
		endOf := func(k string) int {
			if k == "e" {
				return lastWord
			}
			return last
		}
		segs, _ := m.visualLayout()
		maxTop := lastTop(segs, m.visualHeight())
		for _, r := range runs {
			mm := m
			for i := 0; i < 3000; i++ {
				mm = render(mm, edMsgs(r.down)...)
				top, _ := mm.taYOffset()
				if r.down == "wheeldown" && top == maxTop || r.down != "wheeldown" && mm.ta.Line() == endOf(r.down) {
					break
				}
			}
			top, _ := mm.taYOffset()
			if r.down == "wheeldown" && top != maxTop {
				t.Fatalf("wheel stuck at top %d of %d: %s", top, maxTop, desc)
			}
			if r.down != "wheeldown" && mm.ta.Line() != endOf(r.down) {
				t.Fatalf("%s stuck at line %d of %d: %s", r.down, mm.ta.Line(), endOf(r.down), desc)
			}
			for i := 0; i < 3000; i++ {
				mm = render(mm, edMsgs(r.up)...)
				top, _ := mm.taYOffset()
				if top == 0 && (mm.ta.Line() == 0 || r.up == "wheelup") {
					break
				}
			}
			top, _ = mm.taYOffset()
			if top != 0 || (r.up != "wheelup" && r.up != "ctrl+y" && mm.ta.Line() != 0) {
				t.Fatalf("%s stuck at line %d top %d: %s", r.up, mm.ta.Line(), top, desc)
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
