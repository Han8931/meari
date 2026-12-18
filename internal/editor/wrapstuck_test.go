package editor

import (
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
)

// exactWrapDoc holds lines whose soft-wrapped text ends exactly at the content
// width of a w-wide editor — where the textarea adds an empty wrap row and its
// CursorDown gets stuck — between ordinary lines.
func exactWrapDoc(t *testing.T, w int) (string, Model) {
	t.Helper()
	probe := New("", true, nil)
	probe.SetSize(w, 12)
	cw := probe.ta.Width()              // content width
	full := strings.Repeat("x", cw)     // one row, exactly full
	two := strings.Repeat("ab ", cw/3)  // words wrapping onto a second row...
	two = two + strings.Repeat("y", cw) // ...then a full-width word
	lines := []string{"start here"}
	for i := 0; i < 12; i++ {
		lines = append(lines, full, "plain text line", two, "", "more words here")
	}
	lines = append(lines, "END")
	doc := strings.Join(lines, "\n")
	m := New(doc, true, nil)
	m.SetSize(w, 12)
	return doc, m
}

func TestEditorMotionsPassExactWrapRows(t *testing.T) {
	for _, w := range []int{24, 31, 40, 57, 80} {
		doc, m := exactWrapDoc(t, w)
		last := strings.Count(doc, "\n")
		for name, k := range map[string]string{"j": "j", "w": "w", "}": "}", "e": "e"} {
			mm := m
			for i := 0; i < 1500 && mm.ta.Line() < last; i++ {
				mm = apply(mm, key(k))
			}
			if mm.ta.Line() != last {
				t.Errorf("w=%d: %s stuck at line %d of %d", w, name, mm.ta.Line(), last)
			}
		}
		// Arrow-down in Insert mode and in the non-Vim editor too.
		mi := apply(m, key("i"))
		for i := 0; i < 1500 && mi.ta.Line() < last; i++ {
			mi = apply(mi, tea.KeyMsg{Type: tea.KeyDown})
		}
		if mi.ta.Line() != last {
			t.Errorf("w=%d: insert-mode down stuck at line %d of %d", w, mi.ta.Line(), last)
		}
		// G then k back to the top, and gg.
		mu := apply(m, key("G"))
		for i := 0; i < 1500 && mu.ta.Line() > 0; i++ {
			mu = apply(mu, key("k"))
		}
		if mu.ta.Line() != 0 {
			t.Errorf("w=%d: k stuck at line %d", w, mu.ta.Line())
		}
	}
}

func wheelDown() tea.MouseMsg {
	return tea.MouseMsg{Button: tea.MouseButtonWheelDown, Action: tea.MouseActionPress}
}
func wheelUp() tea.MouseMsg {
	return tea.MouseMsg{Button: tea.MouseButtonWheelUp, Action: tea.MouseActionPress}
}

// render applies msgs, rendering after each like the running program does (the
// textarea loads its viewport content only in View).
func render(m Model, msgs ...tea.Msg) Model {
	for _, msg := range msgs {
		m = apply(m, msg)
		_ = m.View()
	}
	return m
}

func TestTextareaYOffsetReadable(t *testing.T) {
	m := New("a\nb", true, nil)
	m.SetSize(40, 10)
	if _, ok := m.taYOffset(); !ok {
		t.Fatal("cannot read the textarea viewport offset — Bubbles changed its fields; update taYOffset")
	}
}

// The wheel scrolls the view (no snap-back), keeps the cursor visible, never
// scrolls into the blank padding past the end, and j after it continues from
// the visible window rather than jumping back.
func TestEditorWheelScrolls(t *testing.T) {
	for _, w := range []int{24, 40, 80} {
		_, m := exactWrapDoc(t, w)
		_ = m.View()
		segs, _ := m.visualLayout()
		h := m.visualHeight()
		maxTop := len(segs) - h
		prev := -1
		for i := 0; i < 200; i++ {
			m = render(m, wheelDown())
			top, _ := m.taYOffset()
			_, cur := m.visualLayout()
			if cur < top || cur >= top+h {
				t.Fatalf("w=%d: cursor row %d off screen [%d,%d)", w, cur, top, top+h)
			}
			if top > maxTop {
				t.Fatalf("w=%d: scrolled into padding: top %d > %d", w, top, maxTop)
			}
			if top < prev {
				t.Fatalf("w=%d: wheel down moved the view up (%d -> %d)", w, prev, top)
			}
			if prev >= 0 && top == prev && top != maxTop {
				t.Fatalf("w=%d: wheel stopped at top %d before the end %d", w, top, maxTop)
			}
			prev = top
		}
		if prev != maxTop {
			t.Fatalf("w=%d: wheel never reached the end: %d vs %d", w, prev, maxTop)
		}
		// A key after scrolling keeps the view where the wheel left it.
		before, _ := m.taYOffset()
		m = render(m, key("k"))
		if after, _ := m.taYOffset(); after < before-1 {
			t.Fatalf("w=%d: k snapped the view back from %d to %d", w, before, after)
		}
		for i := 0; i < 200; i++ {
			m = render(m, wheelUp())
		}
		if top, _ := m.taYOffset(); top != 0 {
			t.Fatalf("w=%d: wheel up stopped at %d", w, top)
		}
	}
}
