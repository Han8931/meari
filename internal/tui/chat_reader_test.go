package tui

import (
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"

	"meari/internal/curriculum"
)

func rkey(s string) tea.KeyMsg { return tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune(s)} }

// A charwise Visual selection driven by the keyboard yanks the covered text,
// reusing the mouse drag-select machinery.
func TestReaderVisualYank(t *testing.T) {
	var copied string
	prev := copyToClipboard
	copyToClipboard = func(s string) error { copied = s; return nil }
	t.Cleanup(func() { copyToClipboard = prev })

	c := newLessonPane()
	c.focused = true
	c.setSize(40, 8)
	c.setLesson("alpha beta gamma")
	// The document view has no badge: line 0 is the body, after the margin.
	c.curLine, c.curCol = 0, strings.Index(c.lineText(0), "alpha")

	c, _ = c.Update(rkey("v"))
	if !c.docVisual {
		t.Fatal("v should enter document Visual mode")
	}
	// Extend across "alpha" (4 more cells) and yank.
	for i := 0; i < 4; i++ {
		c, _ = c.Update(rkey("l"))
	}
	c, _ = c.Update(rkey("y"))
	if c.docVisual {
		t.Fatal("y should leave Visual mode")
	}
	if copied != "alpha" {
		t.Fatalf("yanked %q, want %q", copied, "alpha")
	}
}

// gd under a [[wikilink]] reports its target (alias stripped); off a link it
// reports nothing.
func TestWikilinkAtCursor(t *testing.T) {
	c := newLessonPane()
	c.setSize(60, 8)
	c.setLesson("see [[Ownership & Moves|ownership]] for more")
	body := 0 // the document view starts with the body

	// Locate the "[[" so we can land the cursor inside the link.
	line := c.lineText(body)
	open := strings.Index(line, "[[")
	if open < 0 {
		t.Fatalf("no wikilink rendered in %q", line)
	}
	c.curLine, c.curCol = body, open+3 // inside the target text

	got, ok := c.wikilinkAtCursor()
	if !ok || got != "Ownership & Moves" {
		t.Fatalf("wikilinkAtCursor = %q ok=%v, want %q", got, ok, "Ownership & Moves")
	}

	// Off the link (on the "s" of "see") there is nothing to follow.
	c.curCol = strings.Index(line, "see")
	if _, ok := c.wikilinkAtCursor(); ok {
		t.Fatal("cursor off a link should report no target")
	}
}

// "/" search moves the cursor to the next match and n / N cycle matches.
func TestReaderSearch(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(40, 6)
	c.setLesson("banana\n\napple\n\napricot\n\ncherry") // one paragraph each

	if !c.search("ap", true) {
		t.Fatal("search should find the first 'ap'")
	}
	firstLine := c.curLine
	if got := c.lineText(c.curLine); !strings.HasPrefix(strings.TrimSpace(got), "apple") {
		t.Fatalf("first match landed on %q", got)
	}
	// n advances to the next match ("apricot" line).
	if !c.search("", true) {
		t.Fatal("n should find the next 'ap'")
	}
	if c.curLine <= firstLine {
		t.Fatalf("n should move forward past line %d, got %d", firstLine, c.curLine)
	}
	// N goes back to the first match.
	if !c.search("", false) {
		t.Fatal("N should find the previous match")
	}
	if c.curLine != firstLine {
		t.Fatalf("N should return to line %d, got %d", firstLine, c.curLine)
	}
}

// recordLessonJump keeps an undo-stack of visited lectures: it appends, dedupes
// consecutive positions, and never records while the jumplist is driving.
func TestRecordLessonJump(t *testing.T) {
	var m Model
	m.currentTopicID, m.lesson.curLine = "a", 5
	m.recordLessonJump()
	m.currentTopicID, m.lesson.curLine = "b", 10
	m.recordLessonJump()
	if len(m.lessonJumps) != 2 || m.lessonJumpIdx != 2 {
		t.Fatalf("after two jumps: len=%d idx=%d", len(m.lessonJumps), m.lessonJumpIdx)
	}
	if m.lessonJumps[0] != (lessonJump{"a", 5, 0}) {
		t.Fatalf("first entry = %+v", m.lessonJumps[0])
	}
	// A consecutive duplicate position doesn't grow the list.
	m.recordLessonJump()
	if len(m.lessonJumps) != 2 {
		t.Fatalf("consecutive dup should not grow, len=%d", len(m.lessonJumps))
	}
	// No recording while navigating the jumplist itself.
	m.inLessonJump = true
	m.currentTopicID, m.lesson.curLine = "c", 1
	m.recordLessonJump()
	if len(m.lessonJumps) != 2 {
		t.Fatalf("should not record during a jump, len=%d", len(m.lessonJumps))
	}
}

// The fuzzy finder lists the course lectures and Enter jumps to one, recording
// a jumplist entry so ⌃o can return.
func TestLessonFinderJump(t *testing.T) {
	m := readyModel(t)
	tm, _ := m.openLessonFinder()
	m = tm.(Model)
	if !m.finderMode {
		t.Fatal("openLessonFinder should open the overlay")
	}
	if len(m.topicResults) == 0 {
		t.Fatal("finder should list the course lectures")
	}
	target := m.topicResults[0].id
	tm, _ = m.updateLessonFinder(tea.KeyMsg{Type: tea.KeyEnter})
	m = tm.(Model)
	if m.finderMode {
		t.Fatal("Enter should close the finder")
	}
	if m.currentTopicID != target {
		t.Fatalf("finder jump opened %q, want %q", m.currentTopicID, target)
	}
	if len(m.lessonJumps) == 0 {
		t.Fatal("a finder jump should record a jumplist entry")
	}
}

// Editing is offered only for file-backed lectures; the vault-course lecture is
// editable, and clearing its path falls back to a read-only notice.
func TestEnterLessonEdit(t *testing.T) {
	m := readyModel(t)
	id := m.currentTopicID
	if m.topicPathByID[id] == "" {
		t.Skip("current lecture is not file-backed in this environment")
	}
	tm, _ := m.enterLessonEdit("i")
	m = tm.(Model)
	if !m.lessonEditing {
		t.Fatal("i should enter edit mode on a file-backed lecture")
	}
	if m.lessonEditor.Value() != m.topicByID[id].Lesson {
		t.Fatal("the editor should load the lecture source verbatim")
	}
	tm, _ = m.exitLessonEdit()
	m = tm.(Model)
	if m.lessonEditing {
		t.Fatal("exitLessonEdit should return to the reader")
	}

	// a / o / O also enter edit mode on a file-backed lecture.
	for _, k := range []string{"a", "o", "O"} {
		tm, _ = m.enterLessonEdit(k)
		m = tm.(Model)
		if !m.lessonEditing {
			t.Fatalf("%q should enter edit mode", k)
		}
		tm, _ = m.exitLessonEdit()
		m = tm.(Model)
	}

	// With no source path, edit mode is refused.
	m.topicPathByID = map[string]string{}
	tm, _ = m.enterLessonEdit("i")
	m = tm.(Model)
	if m.lessonEditing {
		t.Fatal("a non-file-backed lecture must not enter edit mode")
	}
}

// A numeric prefix repeats reader motions (3j, 5l).
func TestReaderCounts(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(40, 10)
	c.setLesson("- l0\n- l1\n- l2\n- l3\n- l4\n- l5") // one list item per line
	c.curLine, c.curCol = 0, 0
	c, _ = c.Update(rkey("3"))
	c, _ = c.Update(rkey("j"))
	if c.curLine != 3 {
		t.Fatalf("3j should move down 3 lines, curLine=%d", c.curLine)
	}
	// 0 extends a count but is line-start on its own.
	c, _ = c.Update(rkey("2"))
	c, _ = c.Update(rkey("k"))
	if c.curLine != 1 {
		t.Fatalf("2k from line 3 should land on line 1, curLine=%d", c.curLine)
	}
}

// f/F/t/T move within the line; ; repeats.
func TestReaderCharFind(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(60, 6)
	c.setLesson("alpha.beta.gamma")
	body := 0                                     // the document view starts with the body
	x := strings.Index(c.lineText(body), "alpha") // after the reading margin
	c.curLine, c.curCol = body, x

	c, _ = c.Update(rkey("f"))
	c, _ = c.Update(rkey("."))
	if c.curCol != x+5 { // first '.' after "alpha"
		t.Fatalf("f. should land on the first dot (col %d), got %d", x+5, c.curCol)
	}
	c, _ = c.Update(rkey(";")) // repeat: next '.'
	if c.curCol != x+10 {
		t.Fatalf("; should advance to the next dot (col %d), got %d", x+10, c.curCol)
	}
	c, _ = c.Update(rkey("F")) // backward
	c, _ = c.Update(rkey("."))
	if c.curCol != x+5 {
		t.Fatalf("F. should go back to col %d, got %d", x+5, c.curCol)
	}
}

// ⌃e / ⌃y scroll the lecture reader a line at a time.
func TestReaderCtrlEY(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(40, 5)
	c.setLesson(strings.Repeat("line of text\n", 40))

	c, _ = c.Update(tea.KeyMsg{Type: tea.KeyCtrlE})
	if c.vp.YOffset != 1 {
		t.Fatalf("⌃e should scroll down one line, YOffset=%d", c.vp.YOffset)
	}
	c, _ = c.Update(tea.KeyMsg{Type: tea.KeyCtrlE})
	c, _ = c.Update(tea.KeyMsg{Type: tea.KeyCtrlY})
	if c.vp.YOffset != 1 {
		t.Fatalf("⌃y should scroll back up to 1, YOffset=%d", c.vp.YOffset)
	}
}

func TestResolveTopicLink(t *testing.T) {
	topics := map[string]curriculum.Topic{
		"py-b-vars": {ID: "py-b-vars", Title: "Variables & Types"},
		"py-b-loop": {ID: "py-b-loop", Title: "Loops"},
	}
	if id, ok := resolveTopicLink("variables & types", topics); !ok || id != "py-b-vars" {
		t.Fatalf("title match = %q ok=%v", id, ok)
	}
	if id, ok := resolveTopicLink("py-b-loop", topics); !ok || id != "py-b-loop" {
		t.Fatalf("id match = %q ok=%v", id, ok)
	}
	if _, ok := resolveTopicLink("nonexistent", topics); ok {
		t.Fatal("unknown target should not resolve")
	}
	if _, ok := resolveTopicLink("  ", topics); ok {
		t.Fatal("blank target should not resolve")
	}
}

// { and } move the CURSOR to the blank line between paragraphs, like Vim, and
// scroll only when the cursor would leave the view — never pinning it to the
// top edge.
func TestReaderParagraphMotionMovesCursor(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(40, 8)
	c.setLesson("one\n\ntwo\n\nthree\n\nfour\n\nfive\n\nsix\n\nseven")
	blank := func(i int) bool { return strings.TrimSpace(c.lineText(i)) == "" }

	c, _ = c.Update(rkey("}"))
	if c.curLine == 0 || !blank(c.curLine) {
		t.Fatalf("} should land on the first blank line, got line %d %q", c.curLine, c.lineText(c.curLine))
	}
	if c.vp.YOffset != 0 {
		t.Fatalf("a visible target must not scroll the view (offset %d)", c.vp.YOffset)
	}
	first := c.curLine

	c, _ = c.Update(rkey("}"))
	if c.curLine <= first || !blank(c.curLine) {
		t.Fatalf("second } should reach the next gap, got %d", c.curLine)
	}

	// Far down: the view follows, but the cursor stays inside it (not pinned to row 0).
	c, _ = c.Update(rkey("9"))
	c, _ = c.Update(rkey("}"))
	if c.curLine != len(c.contentLines)-1 {
		t.Fatalf("9} past the end should stop on the last line, got %d of %d", c.curLine, len(c.contentLines))
	}
	if c.curLine < c.vp.YOffset || c.curLine >= c.vp.YOffset+c.vp.Height {
		t.Fatalf("cursor %d must stay visible in view [%d,%d)", c.curLine, c.vp.YOffset, c.vp.YOffset+c.vp.Height)
	}

	c, _ = c.Update(rkey("{"))
	if !blank(c.curLine) || c.curLine >= len(c.contentLines)-1 {
		t.Fatalf("{ should go back to the previous gap, got %d", c.curLine)
	}
	if c.curLine == c.vp.YOffset && c.vp.YOffset > 0 {
		t.Fatal("{ to a visible line must not scroll it to the top edge")
	}
}

// V selects whole rows (without the centering margin), extends linewise in
// either direction, and v / V switch between charwise and linewise.
func TestReaderVisualLine(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(120, 30) // wide: the document is centered with a margin
	c.setLesson("First line of text.\n\nSecond paragraph here.\n\nThird one.")
	readerKeys(&c, "j", "j", "l", "l", "V")
	if !c.docVisual || !c.docVisualLine {
		t.Fatal("V should start linewise Visual")
	}
	text, _ := c.selectionText()
	if text != "Second paragraph here." {
		t.Fatalf("V on one line selected %q", text)
	}
	readerKeys(&c, "j", "j")
	text, _ = c.selectionText()
	if text != "Second paragraph here.\n\nThird one." {
		t.Fatalf("V down selected %q", text)
	}
	readerKeys(&c, "k", "k", "k", "k")
	text, _ = c.selectionText()
	if text != "First line of text.\n\nSecond paragraph here." {
		t.Fatalf("V up selected %q", text)
	}
	readerKeys(&c, "j", "j", "v") // back to charwise from the anchor cell
	if !c.docVisual || c.docVisualLine {
		t.Fatal("v in V should switch to charwise")
	}
	if text, _ = c.selectionText(); text != "c" {
		t.Fatalf("charwise selection = %q, want the anchor char", text)
	}
	readerKeys(&c, "V", "V")
	if c.docVisual || c.sel.active {
		t.Fatal("V in V should end Visual")
	}
	readerKeys(&c, "V", "j", "y")
	if c.docVisual || !strings.Contains(c.readerNotice, "copied") {
		t.Fatalf("y should copy and end Visual, notice %q", c.readerNotice)
	}
}

// V copies keep the text's own indentation (only the centering margin and a
// code panel's inner pad are dropped) and leave out the panel's ornament rows.
func TestReaderVisualLineCopyKeepsIndentSkipsPanel(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(120, 40)
	c.setLesson("Intro.\n\n```go\nfunc f() {\n    return\n}\n```\n\nAfter.")
	readerKeys(&c, "V", "G")
	text, _ := c.selectionText()
	want := "Intro.\n\nfunc f() {\n    return\n}\n\nAfter."
	if text != want {
		t.Fatalf("V over a code block copied %q, want %q", text, want)
	}
	// Linewise inside the code block keeps the nested indentation too.
	c.setLesson("```\nif x:\n    y()\n```")
	readerKeys(&c, "j", "V")
	if text, _ = c.selectionText(); text != "    y()" {
		t.Fatalf("V on an indented code row copied %q", text)
	}
}

// w / b / e pass over blank spacer rows instead of stopping on them.
func TestReaderWordMotionsSkipBlankRows(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(120, 30)
	c.setLesson("one two\n\nthree\n\n\nfour")
	readerKeys(&c, "w", "w")
	if got := string(c.curRunes()[c.curCol:]); got != "three" {
		t.Fatalf("w w landed on %q (line %d), want the next word", got, c.curLine)
	}
	readerKeys(&c, "w")
	if got := string(c.curRunes()[c.curCol:]); got != "four" {
		t.Fatalf("w landed on %q (line %d), want \"four\"", got, c.curLine)
	}
	readerKeys(&c, "b")
	if got := string(c.curRunes()[c.curCol:]); got != "three" {
		t.Fatalf("b landed on %q (line %d), want \"three\"", got, c.curLine)
	}
	readerKeys(&c, "b")
	if got := string(c.curRunes()[c.curCol:]); got != "two" {
		t.Fatalf("b landed on %q (line %d), want \"two\"", got, c.curLine)
	}
}
