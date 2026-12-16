package tui

// chat_reader_nav.go extends the document reader (chat_reader.go) with the
// navigation and reading aids layered on the rendered line metadata (docMeta):
// a sticky column for j/k, screen-relative jumps (H/M/L, zz/zt/zb), heading
// jumps and an outline (]] / [[ / gO), reading progress, line and paragraph
// yanks (yy / yip), and passage requests for the parent (ga / gc).

import (
	"strconv"
	"strings"
	"unicode"

	"github.com/charmbracelet/lipgloss"
	"github.com/charmbracelet/x/ansi"
	runewidth "github.com/mattn/go-runewidth"
)

// wantEOL is the wantCell value "$" leaves behind: j/k then stick to line ends.
const wantEOL = 1 << 30

// readerPending reports whether the reader is waiting for the second key of
// a two-key command (gg/gd/gO/ga/gc, zz, yy/yip, ]]/[[, f/t targets), which
// parents must deliver to the reader rather than treat as their own shortcut.
func (c chatModel) readerPending() bool {
	return c.pendingReaderG || c.pendingReaderZ || c.pendingReaderY || c.pendingReaderYI ||
		c.pendingReaderBracket != 0 || c.readerFindPending != 0
}

// --- line shape ---

// textSpan returns the rune indices of the first and last non-space characters
// of line i; ok is false for an empty or all-padding line.
func (c chatModel) textSpan(i int) (first, last int, ok bool) {
	first, last = -1, -1
	for j, r := range []rune(c.lineText(i)) {
		if !isSpaceRune(r) {
			if first < 0 {
				first = j
			}
			last = j
		}
	}
	return first, last, first >= 0
}

// kindOf is the docMeta kind of line i. Without metadata (a plain transcript)
// a line is blank when it holds only whitespace, prose otherwise.
func (c chatModel) kindOf(i int) lineKind {
	if i >= 0 && i < len(c.docMeta) {
		return c.docMeta[i].kind
	}
	if _, _, ok := c.textSpan(i); ok {
		return lkText
	}
	return lkBlank
}

// isDecor reports whether line i is ornament only (an h1 underline, a rule, a
// code panel's label or bottom row) — rows j/k and word motions pass over.
func (c chatModel) isDecor(i int) bool { return c.kindOf(i) == lkDecor }

// colAtCell maps a display cell on line i back to a rune column (the rune
// covering that cell, or the line length when the cell is past the end).
func (c chatModel) colAtCell(i, cell int) int {
	runes := []rune(c.lineText(i))
	w := 0
	for j, r := range runes {
		rw := runewidth.RuneWidth(r)
		if w+rw > cell {
			return j
		}
		w += rw
	}
	return len(runes)
}

// setCursor places the cursor (clamped onto text), forgets the sticky column,
// and scrolls it into view — for jumps that come from outside the key handler.
func (c *chatModel) setCursor(line, col int) {
	c.curLine, c.curCol = line, col
	c.wantCell = -1
	c.afterMotion()
}

// placeCursorAt moves the cursor to a pane-local cell, e.g. a mouse click.
func (c *chatModel) placeCursorAt(x, y int) {
	if len(c.contentLines) == 0 {
		return
	}
	line, cell := c.selPoint(x, y)
	c.setCursor(line, c.colAtCell(line, cell))
}

// --- vertical motion with a sticky column ---

// moveVert is j/k: step d lines (negative = up), skipping decoration rows, and
// land on the remembered display column rather than the current one.
func (c *chatModel) moveVert(d int) {
	if c.wantCell < 0 {
		_, c.wantCell = c.cursorCell()
	}
	step := 1
	if d < 0 {
		step, d = -1, -d
	}
	line := c.curLine
	for k := 0; k < d; k++ {
		next := line + step
		for next >= 0 && next < len(c.contentLines) && c.isDecor(next) {
			next += step
		}
		if next < 0 || next >= len(c.contentLines) {
			break
		}
		line = next
	}
	c.curLine = line
	if c.wantCell == wantEOL {
		c.curCol = len(c.curRunes())
		return
	}
	c.curCol = c.colAtCell(line, c.wantCell)
}

// --- screen-relative motions ---

// screenLine is H / M / L: the top, middle, or bottom visible line (a count
// offsets H down and L up), on its first character.
func (c *chatModel) screenLine(which byte, n int) {
	top := c.vp.YOffset
	bot := min(top+max(1, c.vp.Height)-1, len(c.contentLines)-1)
	var line int
	switch which {
	case 'H':
		line = min(top+n-1, bot)
	case 'L':
		line = max(bot-(n-1), top)
	default:
		line = (top + bot) / 2
	}
	// Don't park on an ornament: nudge toward the middle of the screen.
	step := 1
	if which == 'L' {
		step = -1
	}
	for line >= top && line <= bot && c.isDecor(line) {
		line += step
	}
	c.curLine = clampInt(line, top, bot)
	c.firstNonBlank()
}

// scrollCursorTo is zz / zt / zb: scroll so the cursor line sits at the
// middle, top, or bottom of the pane. The cursor itself doesn't move.
func (c *chatModel) scrollCursorTo(where byte) {
	h := max(1, c.vp.Height)
	switch where {
	case 't':
		c.vp.SetYOffset(c.curLine)
	case 'b':
		c.vp.SetYOffset(max(0, c.curLine-h+1))
	default:
		c.vp.SetYOffset(max(0, c.curLine-h/2))
	}
}

// --- headings, outline, progress ---

// docHeading is one heading in the rendered document.
type docHeading struct {
	line, level int
	title       string
}

// headings lists the document's headings in order (wrapped headings joined).
func (c chatModel) headings() []docHeading {
	var hs []docHeading
	for i, d := range c.docMeta {
		if d.kind != lkHeading {
			continue
		}
		t := strings.TrimSpace(c.lineText(i))
		if d.level > 0 || len(hs) == 0 {
			hs = append(hs, docHeading{line: i, level: max(1, d.level), title: t})
		} else { // a wrapped heading's continuation row
			hs[len(hs)-1].title += " " + t
		}
	}
	return hs
}

// sectionAt returns the index into hs of the heading whose section holds line
// (the last heading at or above it), or -1 before the first heading.
func sectionAt(hs []docHeading, line int) int {
	idx := -1
	for i, h := range hs {
		if h.line > line {
			break
		}
		idx = i
	}
	return idx
}

// jumpHeading is ]] / [[: move to the next / previous heading, n times.
func (c *chatModel) jumpHeading(dir, n int) {
	hs := c.headings()
	if len(hs) == 0 {
		c.readerNotice = "no headings in this document"
		return
	}
	line := c.curLine
	for k := 0; k < n; k++ {
		found := false
		if dir > 0 {
			for _, h := range hs {
				if h.line > line {
					line, found = h.line, true
					break
				}
			}
		} else {
			for i := len(hs) - 1; i >= 0; i-- {
				if hs[i].line < line {
					line, found = hs[i].line, true
					break
				}
			}
		}
		if !found {
			break
		}
	}
	c.curLine = line
	c.firstNonBlank()
}

// openOutline shows the heading list (gO), preselecting the current section.
func (c *chatModel) openOutline() {
	hs := c.headings()
	if len(hs) == 0 {
		c.readerNotice = "no headings in this document"
		return
	}
	c.outlineOpen = true
	c.outlineSel = max(0, sectionAt(hs, c.curLine))
}

// outlineKey drives the open outline: j/k move, Enter jumps (heading to the
// top of the pane), Esc / q / gO close.
func (c *chatModel) outlineKey(key string) {
	hs := c.headings()
	if len(hs) == 0 {
		c.outlineOpen = false
		return
	}
	switch key {
	case "j", "down", "ctrl+n":
		c.outlineSel = min(c.outlineSel+1, len(hs)-1)
	case "k", "up", "ctrl+p":
		c.outlineSel = max(c.outlineSel-1, 0)
	case "g", "home":
		c.outlineSel = 0
	case "G", "end":
		c.outlineSel = len(hs) - 1
	case "enter", "l":
		h := hs[clampInt(c.outlineSel, 0, len(hs)-1)]
		c.outlineOpen = false
		c.setCursor(h.line, 0)
		c.firstNonBlank()
		c.vp.SetYOffset(h.line)
	case "esc", "q", "O", "h":
		c.outlineOpen = false
	}
}

// outlineView renders the heading list in place of the document, sized to
// the pane and scrolled to keep the selection visible.
func (c chatModel) outlineView() string {
	hs := c.headings()
	h := max(1, c.vp.Height)
	w := max(10, c.w)
	rows := []string{readerOutlineTitle.Render(" Outline"), ""} // the keys are in the status bar
	cur := sectionAt(hs, c.curLine)
	body := h - len(rows)
	start := 0
	if c.outlineSel >= body {
		start = c.outlineSel - body + 1
	}
	for i := start; i < len(hs) && len(rows) < h; i++ {
		hd := hs[i]
		mark := "  "
		if i == cur {
			mark = "• " // where the cursor is now
		}
		text := " " + mark + strings.Repeat("  ", min(hd.level-1, 4)) + hd.title
		text = ansi.Truncate(text, w-1, "…")
		if i == c.outlineSel {
			rows = append(rows, readerOutlineSel.Width(w).Render(text))
		} else {
			rows = append(rows, text)
		}
	}
	for len(rows) < h {
		rows = append(rows, "")
	}
	return strings.Join(rows, "\n")
}

var (
	readerOutlineTitle = lipgloss.NewStyle().Bold(true)
	readerOutlineSel   = lipgloss.NewStyle().Reverse(true)
)

// progressLabel summarizes where the reader is: how far down the document the
// bottom of the view has reached, and the current section ("63% · §2/5").
// Empty when there is nothing loaded.
func (c chatModel) progressLabel() string {
	n := len(c.contentLines)
	if n <= 1 && strings.TrimSpace(c.lineText(0)) == "" {
		return ""
	}
	pct := 100
	if n > c.vp.Height {
		pct = min(100, (c.vp.YOffset+c.vp.Height)*100/n)
	}
	label := strconv.Itoa(pct) + "%"
	if hs := c.headings(); len(hs) > 1 {
		label += " · §" + strconv.Itoa(max(1, sectionAt(hs, c.curLine)+1)) + "/" + strconv.Itoa(len(hs))
	}
	return label
}

// readPosition is the cursor's place in the document as a fraction (0-1000),
// which survives a re-wrap at another pane width, unlike a line number.
func (c chatModel) readPosition() int {
	n := len(c.contentLines)
	if n <= 1 {
		return 0
	}
	return c.curLine * 1000 / (n - 1)
}

// restoreReadPosition moves the cursor to a readPosition, scrolled to the top
// third of the pane so a little context stays visible above it.
func (c *chatModel) restoreReadPosition(pos int) {
	n := len(c.contentLines)
	if n <= 1 || pos <= 0 {
		return
	}
	line := clampInt(pos*(n-1)/1000, 0, n-1)
	for line < n-1 && (c.kindOf(line) == lkBlank || c.isDecor(line)) {
		line++
	}
	c.setCursor(line, 0)
	c.firstNonBlank()
	c.vp.SetYOffset(max(0, line-c.vp.Height/3))
}

// --- passages: lines and paragraphs as plain text ---

// lineCopyText is line i as the reader would copy it: the centering margin and
// any panel padding stripped (code keeps its own indentation).
func (c chatModel) lineCopyText(i int) string {
	runes := []rune(c.lineText(i))
	lead := c.textMargin()
	if c.kindOf(i) == lkCode {
		lead++ // the code panel's inner left pad
	}
	lead = min(lead, len(runes))
	for j := 0; j < lead; j++ { // never cut real text
		if !isSpaceRune(runes[j]) {
			lead = j
			break
		}
	}
	return strings.TrimRight(string(runes[lead:]), " ")
}

// paragraphBounds returns the first and last line of the block around line i:
// the whole code panel for code, else the run of prose/heading rows between
// blank (or decoration) lines. ok is false on a blank or decoration row.
func (c chatModel) paragraphBounds(i int) (lo, hi int, ok bool) {
	k := c.kindOf(i)
	if k == lkBlank || k == lkDecor {
		return 0, 0, false
	}
	same := func(j int) bool {
		if j < 0 || j >= len(c.contentLines) {
			return false
		}
		return c.kindOf(j) == k // prose with prose, a heading's rows, a code panel's rows
	}
	lo, hi = i, i
	for same(lo - 1) {
		lo--
	}
	for same(hi + 1) {
		hi++
	}
	return lo, hi, true
}

// paragraphText is the block around line i as plain text: code rows joined
// line by line, wrapped prose re-joined into one line.
func (c chatModel) paragraphText(i int) (string, bool) {
	lo, hi, ok := c.paragraphBounds(i)
	if !ok {
		return "", false
	}
	var parts []string
	for j := lo; j <= hi; j++ {
		parts = append(parts, c.lineCopyText(j))
	}
	if c.kindOf(i) == lkCode {
		return strings.Join(parts, "\n"), true
	}
	for j := range parts {
		parts[j] = strings.TrimSpace(parts[j])
	}
	return strings.Join(parts, " "), true
}

// passage is the text a ga / gc acts on: the Visual selection when one is
// active, else the paragraph under the cursor.
func (c chatModel) passage() (string, bool) {
	if c.docVisual {
		if t, ok := c.selectionText(); ok && strings.TrimSpace(t) != "" {
			return strings.TrimSpace(t), true
		}
	}
	return c.paragraphText(c.curLine)
}

// copyText puts s on the clipboard and reports it as a reader notice.
func (c *chatModel) copyText(s, what string) {
	if strings.TrimSpace(s) == "" {
		c.readerNotice = "nothing to copy here"
		return
	}
	if err := copyToClipboard(s); err != nil {
		c.readerNotice = "✓ sent " + what + " to the terminal clipboard (OSC 52) — native clipboard unavailable: " + err.Error()
		return
	}
	c.readerNotice = "✓ copied " + what + " (" + itoa(len([]rune(s))) + " chars)"
}

// --- search: every match, and which one we're on ---

// matchCols returns the rune columns of every case-insensitive occurrence of
// the current search pattern on line i.
func (c chatModel) matchCols(i int) []int {
	if c.searchQuery == "" {
		return nil
	}
	line := strings.ToLower(c.lineText(i))
	needle := strings.ToLower(c.searchQuery)
	var cols []int
	for from := 0; from <= len(line); {
		rel := strings.Index(line[from:], needle)
		if rel < 0 {
			break
		}
		at := from + rel
		cols = append(cols, len([]rune(line[:at])))
		from = at + max(1, len(needle))
	}
	return cols
}

// matchStatus is "/query  3/11" for the match under the cursor.
func (c chatModel) matchStatus() string {
	total, idx := 0, 0
	for i := range c.contentLines {
		for _, col := range c.matchCols(i) {
			total++
			if i < c.curLine || i == c.curLine && col <= c.curCol {
				idx = total
			}
		}
	}
	return "/" + c.searchQuery + "  " + itoa(max(1, idx)) + "/" + itoa(total)
}

// --- keeping the place across a re-wrap ---

// anchorRune reports whether r counts toward a textAnchor: letters and digits
// only, so margins, wrap points, bullets and code-panel borders (which all
// shift with the width) don't.
func anchorRune(r rune) bool { return unicode.IsLetter(r) || unicode.IsDigit(r) }

// textAnchor is the cursor's position as the number of anchor runes before it
// in the document, ignoring ornament rows. It survives a re-wrap.
func (c chatModel) textAnchor() int {
	n := 0
	for i := 0; i < c.curLine && i < len(c.contentLines); i++ {
		if c.isDecor(i) {
			continue
		}
		for _, r := range c.lineText(i) {
			if anchorRune(r) {
				n++
			}
		}
	}
	runes := c.curRunes()
	for j := 0; j < c.curCol && j < len(runes); j++ {
		if anchorRune(runes[j]) {
			n++
		}
	}
	return n
}

// seekAnchor puts the cursor on the rune a textAnchor counted to.
func (c *chatModel) seekAnchor(n int) {
	last := 0
	for i := range c.contentLines {
		if c.isDecor(i) {
			continue
		}
		for j, r := range []rune(c.lineText(i)) {
			if !anchorRune(r) {
				continue
			}
			if n == 0 {
				c.curLine, c.curCol = i, j
				c.clampCursor()
				return
			}
			n--
			last = i
		}
	}
	c.curLine, c.curCol = last, 0 // past the end: the last text line
	c.firstNonBlank()
	c.clampCursor()
}
