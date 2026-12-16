package tui

import (
	"fmt"
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
)

func plainDoc(src string, w int) []string {
	return strings.Split(ansiRE.ReplaceAllString(renderDocument(src, w, ""), ""), "\n")
}

// Markers are consumed in the reading view, and prose wraps within the
// pane with a margin.
func TestRenderDocumentConsumesMarkers(t *testing.T) {
	got := strings.Join(plainDoc("# Title\n\nSome **bold** and `code` and [a link](http://x).\n\n- one\n- two\n\n> Note: quoted", 60), "\n")
	for _, bad := range []string{"#", "**", "`", "](", "- one", "> Note"} {
		if strings.Contains(got, bad) {
			t.Errorf("marker %q left in reading view:\n%s", bad, got)
		}
	}
	for _, want := range []string{"Title", "bold", "code", "a link", "• one", "┃ Note: quoted"} {
		if !strings.Contains(got, want) {
			t.Errorf("missing %q in:\n%s", want, got)
		}
	}
}

// Wide panes hold prose to the reading measure, centered.
func TestRenderDocumentMeasure(t *testing.T) {
	long := strings.Repeat("word ", 60)
	for _, ln := range plainDoc(long, 160) {
		if w := len(strings.TrimRight(ln, " ")); w > (160-readMeasure)/2+readMeasure {
			t.Fatalf("line exceeds the measure (%d): %q", w, ln)
		}
		if ln != "" && !strings.HasPrefix(ln, strings.Repeat(" ", (160-readMeasure)/2)) {
			t.Fatalf("line not centered: %q", ln)
		}
	}
}

// Code renders as a full-width shaded panel: every row is padded to the
// same width, and wrapped lines stay inside it.
func TestRenderDocumentCodePanel(t *testing.T) {
	lines := plainDoc("```go\nfunc main() {}\n```", 40)
	if len(lines) < 3 {
		t.Fatalf("expected a label, a code row and a bottom pad, got %q", lines)
	}
	for _, ln := range lines {
		if len(ln) != len(lines[0]) {
			t.Fatalf("panel rows differ in width: %q", lines)
		}
	}
	if !strings.Contains(lines[0], "go") || !strings.Contains(lines[1], "func main()") {
		t.Fatalf("label/code misplaced: %q", lines)
	}
}

// Underscores inside identifiers are not emphasis.
func TestReaderInlineSnakeCase(t *testing.T) {
	if got := ansiRE.ReplaceAllString(readerInline("call my_var_name now"), ""); got != "call my_var_name now" {
		t.Fatalf("snake_case mangled: %q", got)
	}
}

// :read swaps the editor for the typeset view; i returns to editing, and
// an edit made meanwhile shows up when reading again.
func TestVaultReadMode(t *testing.T) {
	m := newTestVaultModel(t)
	if _, err := m.svc.SaveNote("n.md", "# Note\n\nSome **bold** text.\n"); err != nil {
		t.Fatal(err)
	}
	tm, _ := m.Update(vOpenCmd(m.svc, "n.md")())
	m = tm.(VaultModel)

	tm, _ = m.runEx("read")
	m = tm.(VaultModel)
	if !m.reading || m.focus != paneEditor {
		t.Fatalf("reading=%v focus=%v", m.reading, m.focus)
	}
	view := ansiRE.ReplaceAllString(m.View(), "")
	if !strings.Contains(view, "Some bold text.") || strings.Contains(view, "**bold**") {
		t.Fatalf("reading view not typeset:\n%s", view)
	}
	if !strings.Contains(view, "READING") {
		t.Fatal("pane title should say READING")
	}

	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("i")})
	m = tm.(VaultModel)
	if m.reading {
		t.Fatal("i should return to editing")
	}
	m.editor.SetValue("# Note\n\nChanged.\n")
	tm, _ = m.runEx("read")
	m = tm.(VaultModel)
	if view := ansiRE.ReplaceAllString(m.View(), ""); !strings.Contains(view, "Changed.") {
		t.Fatalf("reading view is stale:\n%s", view)
	}
}

// Backslash escapes cover all ASCII punctuation (CommonMark), so lessons that
// write \$100 show "$100", not a stray backslash.
func TestReaderInlineEscapes(t *testing.T) {
	for in, want := range map[string]string{
		`costs \$100 million`: "costs $100 million",
		`a \* b \_ c \~ d`:    "a * b _ c ~ d",
		`path C:\Users`:       `path C:\Users`, // a backslash before a letter stays
	} {
		if got := ansiRE.ReplaceAllString(readerInline(in), ""); got != want {
			t.Errorf("readerInline(%q) = %q, want %q", in, got, want)
		}
	}
}

// In a wide pane the document is centered behind a blank margin; the reader
// cursor must start on the text, and 0 / blank lines must not drop it into
// the margin.
func TestReaderCursorStaysOutOfMargin(t *testing.T) {
	c := newChat()
	c.noInput = true
	c.focused = true
	c.setSize(140, 30)
	c.setLesson("# Title\n\nSome prose here.\n\n```go\nfunc x() {}\n```\n")
	_, margin := readerLayout(140)
	if margin < 2 {
		t.Fatalf("test needs a wide margin, got %d", margin)
	}
	if _, cell := c.cursorCell(); cell != margin {
		t.Fatalf("initial cursor cell = %d, want the text's left edge %d", cell, margin)
	}
	c.readerKey(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("$")})
	c.readerKey(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("0")})
	if _, cell := c.cursorCell(); cell != margin {
		t.Fatalf("after 0 cursor cell = %d, want %d", cell, margin)
	}
	c.readerKey(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("j")}) // over the underline, onto the blank line
	if c.lineText(c.curLine) != "" {
		t.Fatalf("expected a blank line at %d", c.curLine)
	}
	if _, cell := c.cursorCell(); cell != margin {
		t.Fatalf("blank-line cursor cell = %d, want %d", cell, margin)
	}
	// $ on a code-panel row stops at the last character, not the panel fill.
	for c.curLine < len(c.contentLines) && !strings.Contains(c.lineText(c.curLine), "func x()") {
		c.readerKey(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("j")})
	}
	c.readerKey(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("$")})
	if r := c.curRunes()[c.curCol]; r != '}' {
		t.Fatalf("$ on code row landed on %q, want '}'", r)
	}
}

// Wheel-scrolling the :read view carries the cursor along, so the next j keeps
// going down instead of yanking the view back to the old cursor line.
func TestVaultReaderWheelCarriesCursor(t *testing.T) {
	m := newTestVaultModel(t)
	var b strings.Builder
	b.WriteString("# Long\n\n")
	for i := 0; i < 120; i++ {
		fmt.Fprintf(&b, "Paragraph %d of the note.\n\n", i)
	}
	if _, err := m.svc.SaveNote("long.md", b.String()); err != nil {
		t.Fatal(err)
	}
	tm, _ := m.Update(vOpenCmd(m.svc, "long.md")())
	m = tm.(VaultModel)
	tm, _ = m.runEx("read")
	m = tm.(VaultModel)

	sl, ok := slotFor(m.slots(), paneEditor)
	if !ok {
		t.Fatal("no editor pane")
	}
	x, y := sl.area.x+sl.area.w/2, sl.area.y+sl.area.h/2
	for i := 0; i < 10; i++ {
		tm, _ = m.Update(tea.MouseMsg{X: x, Y: y, Button: tea.MouseButtonWheelDown, Action: tea.MouseActionPress})
		m = tm.(VaultModel)
	}
	top := m.reader.vp.YOffset
	if top == 0 {
		t.Fatal("wheel did not scroll")
	}
	if c := m.reader.curLine; c < top || c >= top+m.reader.vp.Height {
		t.Fatalf("cursor line %d left behind the view [%d,%d)", c, top, top+m.reader.vp.Height)
	}
	if m.reader.isDecor(m.reader.curLine) {
		t.Fatal("cursor parked on an ornament row")
	}
	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("j")})
	m = tm.(VaultModel)
	if m.reader.vp.YOffset < top {
		t.Fatalf("j snapped the view back: offset %d → %d", top, m.reader.vp.YOffset)
	}
}
