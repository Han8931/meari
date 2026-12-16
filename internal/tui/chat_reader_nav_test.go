package tui

import (
	"strconv"
	"strings"
	"testing"

	"github.com/charmbracelet/bubbles/spinner"
	tea "github.com/charmbracelet/bubbletea"

	"meari/internal/tutor"
)

func readerKeys(c *chatModel, keys ...string) {
	for _, k := range keys {
		var msg tea.KeyMsg
		switch k {
		case "enter":
			msg = tea.KeyMsg{Type: tea.KeyEnter}
		case "esc":
			msg = tea.KeyMsg{Type: tea.KeyEsc}
		default:
			msg = tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune(k)}
		}
		c.readerKey(msg)
	}
}

const navDoc = `# Guide

Intro paragraph that is long enough to say something useful here.

## First section

Short.

Another paragraph that is fairly long again so the column can come back.

` + "```go\nfunc a() {\n\treturn\n}\n```" + `

## Second section

Closing words.`

func navPane(w, h int) chatModel {
	c := newLessonPane()
	c.focused = true
	c.setSize(w, h)
	c.setLesson(navDoc)
	return c
}

func lineWith(t *testing.T, c chatModel, s string) int {
	t.Helper()
	for i := range c.contentLines {
		if strings.Contains(c.lineText(i), s) {
			return i
		}
	}
	t.Fatalf("no line containing %q", s)
	return -1
}

// j/k return to the column they started from after crossing short and blank lines.
func TestReaderStickyColumn(t *testing.T) {
	c := navPane(80, 40)
	c.setCursor(lineWith(t, c, "Intro"), 0)
	readerKeys(&c, "2", "0", "l")
	_, want := c.cursorCell()
	// Down over blank lines, a heading, and "Short." (column clamped there) …
	for i := 0; i < 10 && !strings.Contains(c.lineText(c.curLine), "Another"); i++ {
		readerKeys(&c, "j")
	}
	// … to the next long line, where the remembered column comes back.
	if !strings.Contains(c.lineText(c.curLine), "Another") {
		t.Fatalf("expected the long paragraph, on %q", c.lineText(c.curLine))
	}
	if _, got := c.cursorCell(); got != want {
		t.Fatalf("sticky column lost: cell %d, want %d", got, want)
	}
	readerKeys(&c, "$", "k", "k")
	if c.curCol != len([]rune(strings.TrimRight(c.lineText(c.curLine), " ")))-1 {
		t.Fatalf("after $ then k the cursor should stay at line end, col %d on %q", c.curCol, c.lineText(c.curLine))
	}
}

// ]] / [[ step between headings; gO lists them and Enter jumps.
func TestReaderHeadingsAndOutline(t *testing.T) {
	c := navPane(80, 40)
	readerKeys(&c, "]", "]")
	if got := strings.TrimSpace(c.lineText(c.curLine)); got != "First section" {
		t.Fatalf("]] landed on %q", got)
	}
	readerKeys(&c, "2", "]", "]") // a count past the end stops on the last heading
	if got := strings.TrimSpace(c.lineText(c.curLine)); got != "Second section" {
		t.Fatalf("2]] landed on %q", got)
	}
	readerKeys(&c, "[", "[")
	if got := strings.TrimSpace(c.lineText(c.curLine)); got != "First section" {
		t.Fatalf("[[ landed on %q", got)
	}

	readerKeys(&c, "g", "O")
	if !c.outlineOpen || c.outlineSel != 1 {
		t.Fatalf("gO should open on the current section (open=%v sel=%d)", c.outlineOpen, c.outlineSel)
	}
	if v := c.view(); !strings.Contains(v, "Outline") || !strings.Contains(v, "Second section") {
		t.Fatalf("outline view missing headings:\n%s", v)
	}
	readerKeys(&c, "j", "enter")
	if c.outlineOpen || strings.TrimSpace(c.lineText(c.curLine)) != "Second section" {
		t.Fatalf("enter should jump to the heading and close (open=%v line=%q)", c.outlineOpen, c.lineText(c.curLine))
	}
}

// H/M/L land on screen lines; zt/zb/zz scroll without moving the cursor.
func TestReaderScreenMotions(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(80, 10)
	var b strings.Builder
	for i := 0; i < 60; i++ {
		b.WriteString("line " + itoa(i) + "\n\n")
	}
	c.setLesson(b.String())
	c.vp.SetYOffset(20)
	readerKeys(&c, "H")
	if c.curLine != 20 {
		t.Fatalf("H: line %d, want 20", c.curLine)
	}
	readerKeys(&c, "L")
	if c.curLine != 29 {
		t.Fatalf("L: line %d, want 29", c.curLine)
	}
	readerKeys(&c, "z", "t")
	if c.vp.YOffset != 29 || c.curLine != 29 {
		t.Fatalf("zt: offset %d line %d", c.vp.YOffset, c.curLine)
	}
	readerKeys(&c, "z", "b")
	if c.vp.YOffset != 20 {
		t.Fatalf("zb: offset %d, want 20", c.vp.YOffset)
	}
	readerKeys(&c, "z", "z")
	if c.vp.YOffset != 24 {
		t.Fatalf("zz: offset %d, want 24", c.vp.YOffset)
	}
	readerKeys(&c, "M")
	if c.curLine != 28 {
		t.Fatalf("M: line %d, want 28", c.curLine)
	}
}

// Paragraph and line copies strip the margin and panel padding; prose
// re-joins, code keeps its lines.
func TestReaderPassageText(t *testing.T) {
	c := navPane(140, 40) // wide: a real centering margin
	got, ok := c.paragraphText(lineWith(t, c, "Intro"))
	if !ok || got != "Intro paragraph that is long enough to say something useful here." {
		t.Fatalf("prose paragraph = %q", got)
	}
	code, ok := c.paragraphText(lineWith(t, c, "func a()"))
	if !ok || code != "func a() {\n    return\n}" {
		t.Fatalf("code block = %q", code)
	}
	if got := c.lineCopyText(lineWith(t, c, "Short.")); got != "Short." {
		t.Fatalf("line copy = %q", got)
	}
	if _, ok := c.paragraphText(lineWith(t, c, "Short.") - 1); ok {
		t.Fatal("a blank line has no paragraph")
	}

	c.setCursor(lineWith(t, c, "Closing"), 0)
	readerKeys(&c, "g", "a")
	if c.request.kind != "ask" || c.request.text != "Closing words." || c.request.code {
		t.Fatalf("ga request = %+v", c.request)
	}
	c.request = readerRequest{}
	c.setCursor(lineWith(t, c, "return"), 0)
	readerKeys(&c, "g", "c")
	if c.request.kind != "capture" || !c.request.code {
		t.Fatalf("gc on code = %+v", c.request)
	}
}

// Search lights every match and reports which one the cursor is on.
func TestReaderSearchCountAndHighlight(t *testing.T) {
	c := navPane(80, 40)
	if !c.search("section", true) {
		t.Fatal("search failed")
	}
	if got := c.matchStatus(); got != "/section  1/2" {
		t.Fatalf("status = %q", got)
	}
	readerKeys(&c, "n")
	if c.readerNotice != "/section  2/2" {
		t.Fatalf("n notice = %q", c.readerNotice)
	}
	if !c.hlSearch {
		t.Fatal("matches should stay highlighted")
	}
	readerKeys(&c, "esc")
	if c.hlSearch {
		t.Fatal("esc should clear the highlight")
	}
	readerKeys(&c, "N")
	if !c.hlSearch || c.readerNotice != "/section  1/2" {
		t.Fatalf("N after esc should search again (hl=%v notice=%q)", c.hlSearch, c.readerNotice)
	}
}

// Progress, the saved position round-trip, and click-to-place.
func TestReaderProgressPositionAndClick(t *testing.T) {
	c := navPane(80, 8)
	if p := c.progressLabel(); !strings.Contains(p, "§1/3") {
		t.Fatalf("progress = %q", p)
	}
	c.setCursor(lineWith(t, c, "Closing"), 0)
	pos := c.readPosition()
	c.setLesson(navDoc)
	c.restoreReadPosition(pos)
	if !strings.Contains(c.lineText(c.curLine), "Closing") {
		t.Fatalf("restore landed on %q", c.lineText(c.curLine))
	}
	if !strings.HasPrefix(c.progressLabel(), "100%") {
		t.Fatalf("at the end progress = %q", c.progressLabel())
	}

	c.vp.SetYOffset(0)
	c.placeCursorAt(5, 3) // rows: Guide, ━━━ underline, blank, Intro…
	if c.curLine != 3 || c.curCol != 5 {
		t.Fatalf("click placed cursor at %d:%d", c.curLine, c.curCol)
	}
}

func TestFormatPassage(t *testing.T) {
	if got := formatPassage("one\n\ntwo", false); got != "> one\n>\n> two" {
		t.Fatalf("prose = %q", got)
	}
	if got := formatPassage("x := 1", true); got != "```\nx := 1\n```" {
		t.Fatalf("code = %q", got)
	}
}

// In the course TUI, ga hands the paragraph to the chat as the discussion
// topic, and the a of ga is not taken as "edit the lecture".
func TestCourseLessonAskAboutParagraph(t *testing.T) {
	m := readyModel(t)
	m.lesson.setLesson(navDoc)
	m.setFocus(paneLesson)
	m.lesson.setCursor(lineWith(t, m.lesson, "Closing"), 0)
	m = step(t, m, tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("g")})
	m = step(t, m, tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("a")})
	if m.lessonEditing {
		t.Fatal("ga must not open the lecture editor")
	}
	if m.focus != paneChat || m.focusExcerpt != "Closing words." {
		t.Fatalf("ga should focus the chat with the excerpt (focus=%v excerpt=%q)", m.focus, m.focusExcerpt)
	}
	hist := groundHistory(append(m.chatHist, tutor.ChatTurn{Role: "user", Content: "why?"}), m.focusExcerpt)
	if !strings.Contains(hist[len(hist)-1].Content, "Closing words.") {
		t.Fatal("the excerpt should ride along with the next question")
	}
}

// The busy spinner ticks only while work is pending; an idle app stays quiet
// instead of re-rendering ten times a second.
func TestSpinnerOnlyWhileBusy(t *testing.T) {
	m := readyModel(t)
	if m.spinning {
		t.Fatal("an idle app must not run the spinner")
	}
	m.pending = 1
	tm, cmd := m.Update(tea.WindowSizeMsg{Width: 120, Height: 40})
	m = tm.(Model)
	if !m.spinning || cmd == nil {
		t.Fatal("pending work should start the spinner")
	}
	m.pending = 0
	tm, cmd = m.Update(m.spin.Tick())
	m = tm.(Model)
	if m.spinning || cmd != nil {
		t.Fatal("an idle tick should end the chain")
	}
}

// execSkipTicks runs cmd and returns its message, unpacking a tea.Batch and skipping
// the busy spinner's ticks, which Update batches alongside real work.
func execSkipTicks(cmd tea.Cmd) tea.Msg {
	if cmd == nil {
		return nil
	}
	msg := cmd()
	batch, ok := msg.(tea.BatchMsg)
	if !ok {
		return msg
	}
	for _, c := range batch {
		if c == nil {
			continue
		}
		m := execSkipTicks(c)
		if _, tick := m.(spinner.TickMsg); tick || m == nil {
			continue
		}
		return m
	}
	return nil
}

// longDoc is a document much taller than any test pane, with headings, code
// panels and wrapped paragraphs.
func longDoc() string {
	var b strings.Builder
	b.WriteString("# Long\n\n")
	for s := 0; s < 8; s++ {
		b.WriteString("## Section " + strconv.Itoa(s) + "\n\n")
		for p := 0; p < 4; p++ {
			b.WriteString("Paragraph " + strconv.Itoa(s*10+p) + " has quite a few words in it so that it wraps over more than one line at narrow widths.\n\n")
		}
		b.WriteString("```go\nfunc f" + strconv.Itoa(s) + "() {\n\treturn\n}\n```\n\n")
	}
	return b.String()
}

func cursorVisible(t *testing.T, c chatModel, step string) {
	t.Helper()
	top := c.vp.YOffset
	if c.curLine < top || c.curLine >= top+c.vp.Height {
		t.Fatalf("%s: cursor line %d outside view [%d,%d)", step, c.curLine, top, top+c.vp.Height)
	}
	if c.isDecor(c.curLine) {
		t.Fatalf("%s: cursor on an ornament row %d", step, c.curLine)
	}
}

// Every way of scrolling the view without a cursor motion keeps the cursor on
// screen, so a following motion continues from there instead of snapping back.
func TestReaderScrollsCarryCursor(t *testing.T) {
	wheel := func(c *chatModel, b tea.MouseButton) {
		*c, _ = c.Update(tea.MouseMsg{Button: b, Action: tea.MouseActionPress})
	}
	ctrl := func(c *chatModel, k tea.KeyType) { c.readerKey(tea.KeyMsg{Type: k}) }
	scrolls := []struct {
		name string
		down func(*chatModel)
		up   func(*chatModel)
	}{
		{"wheel", func(c *chatModel) { wheel(c, tea.MouseButtonWheelDown) }, func(c *chatModel) { wheel(c, tea.MouseButtonWheelUp) }},
		{"ctrl+e/y", func(c *chatModel) { ctrl(c, tea.KeyCtrlE) }, func(c *chatModel) { ctrl(c, tea.KeyCtrlY) }},
		{"ctrl+d/u", func(c *chatModel) { ctrl(c, tea.KeyCtrlD) }, func(c *chatModel) { ctrl(c, tea.KeyCtrlU) }},
		{"ctrl+f/b", func(c *chatModel) { ctrl(c, tea.KeyCtrlF) }, func(c *chatModel) { ctrl(c, tea.KeyCtrlB) }},
		{"pgdn/pgup", func(c *chatModel) { ctrl(c, tea.KeyPgDown) }, func(c *chatModel) { ctrl(c, tea.KeyPgUp) }},
		{"drag", func(c *chatModel) { c.startSelect(5, 0); c.dragSelect(5, c.vp.Height+2) },
			func(c *chatModel) { c.startSelect(5, c.vp.Height-1); c.dragSelect(5, -2) }},
	}
	for _, sc := range scrolls {
		c := newLessonPane()
		c.focused = true
		c.setSize(70, 12)
		c.setLesson(longDoc())
		for i := 0; i < 12; i++ {
			sc.down(&c)
			cursorVisible(t, c, sc.name+" down")
		}
		top := c.vp.YOffset
		if top == 0 {
			t.Fatalf("%s: never scrolled", sc.name)
		}
		readerKeys(&c, "j")
		if c.vp.YOffset < top {
			t.Fatalf("%s: j snapped the view back %d → %d", sc.name, top, c.vp.YOffset)
		}
		for i := 0; i < 4; i++ {
			sc.up(&c)
			cursorVisible(t, c, sc.name+" up")
		}
		top = c.vp.YOffset
		readerKeys(&c, "k")
		if c.vp.YOffset > top {
			t.Fatalf("%s: k snapped the view forward %d → %d", sc.name, top, c.vp.YOffset)
		}
	}
}

// Every cursor motion leaves the cursor visible.
func TestReaderMotionsKeepCursorVisible(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(70, 12)
	c.setLesson(longDoc())
	seq := []string{"G", "g", "g", "}", "}", "}", "{", "]", "]", "]", "]", "[", "[",
		"L", "H", "M", "w", "w", "e", "b", "$", "0", "5", "j", "3", "k", "z", "t", "z", "b", "z", "z",
		"G", "k", "n", "n", "N", "esc", "g", "g"}
	c.search("Paragraph 31", true)
	cursorVisible(t, c, "search")
	for i, k := range seq {
		readerKeys(&c, k)
		if c.readerPending() {
			continue
		}
		cursorVisible(t, c, "after key "+strconv.Itoa(i)+" "+k)
	}
	c.openOutline()
	readerKeys(&c, "G", "enter")
	cursorVisible(t, c, "outline jump")
}

// A resize re-wraps the text; the cursor stays on the same word and on screen.
func TestReaderResizeKeepsPlace(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(120, 14)
	c.setLesson(longDoc())
	c.setCursor(lineWith(t, c, "Paragraph 42"), 0)
	c.firstNonBlank()
	readerKeys(&c, "w") // onto "42"
	want := string(c.curRunes()[c.curCol:])[:2]
	for _, size := range [][2]int{{40, 14}, {60, 9}, {120, 20}, {30, 6}} {
		c.setSize(size[0], size[1])
		cursorVisible(t, c, "resize "+strconv.Itoa(size[0]))
		if got := string(c.curRunes()[c.curCol:]); !strings.HasPrefix(got, want) {
			t.Fatalf("resize to %v: cursor on %q, want %q", size, got, want)
		}
	}
}
