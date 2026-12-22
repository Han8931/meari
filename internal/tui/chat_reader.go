package tui

// chat_reader.go gives the read-only lecture pane (a chatModel with noInput) a
// Vim-style keyboard cursor: Normal-mode motions, a Visual selection that reuses
// the mouse drag-select machinery (chatSelection / copySelection), an incremental
// "/" search with n/N, and gd to follow a [[wikilink]] under the cursor. The
// cursor lives in content coordinates — curLine indexes contentLines (the
// rendered transcript) and curCol is a rune index into the ANSI-stripped display
// line — so it survives scrolling exactly like the drag selection does.

import (
	"regexp"
	"strings"
	"unicode"
	"unicode/utf8"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
	"github.com/charmbracelet/x/ansi"
	runewidth "github.com/mattn/go-runewidth"
)

var wikilinkRe = regexp.MustCompile(`\[\[[^\]\n]+\]\]`)

func isSpaceRune(r rune) bool { return unicode.IsSpace(r) }

// lineText is the plain (ANSI-stripped) text of a content line, or "" if out of
// range — the surface all cursor math runs over.
func (c chatModel) lineText(i int) string {
	if i < 0 || i >= len(c.contentLines) {
		return ""
	}
	return ansi.Strip(c.contentLines[i])
}

func (c chatModel) curRunes() []rune { return []rune(c.lineText(c.curLine)) }

// cursorCell maps the cursor's (line, rune-col) to (line, display-cell col), the
// coordinate space chatSelection / overlaySelection speak.
func (c chatModel) cursorCell() (line, cell int) {
	runes := c.curRunes()
	if c.noInput && strings.TrimSpace(string(runes)) == "" {
		// A blank line has no text to sit on: park the cursor at the text
		// column's left edge, not out in the centering margin.
		return c.curLine, c.textMargin()
	}
	col := clampInt(c.curCol, 0, len(runes)) // may be raw mid-motion (9h, a re-wrap)
	return c.curLine, runewidth.StringWidth(string(runes[:col]))
}

// textMargin is the document pane's left margin in cells — the blank gutter
// renderDocument puts before every line to center the text column.
func (c chatModel) textMargin() int {
	if !c.noInput || c.w <= 0 {
		return 0
	}
	_, margin := readerLayout(c.w)
	return margin
}

// clampCursor keeps the cursor on a real cell: a valid line, and a column within
// the line (on the last character, Vim-style; column 0 on an empty line).
func (c *chatModel) clampCursor() {
	if len(c.contentLines) == 0 {
		c.curLine, c.curCol = 0, 0
		return
	}
	c.curLine = clampInt(c.curLine, 0, len(c.contentLines)-1)
	if c.noInput && c.isDecor(c.curLine) {
		c.offOrnament()
	}
	runes := c.curRunes()
	n := len(runes)
	if n == 0 {
		c.curCol = 0
		return
	}
	lo, hi := 0, n-1
	if c.noInput {
		// The document pane pads lines with a centering margin on the left and
		// (code panels) fill on the right; keep the cursor on the text itself.
		first, last, ok := c.textSpan(c.curLine)
		if !ok { // all padding: drawn at the margin by cursorCell
			c.curCol = 0
			return
		}
		lo, hi = min(c.textMargin(), first), last
	}
	c.curCol = clampInt(c.curCol, lo, hi)
}

// offOrnament moves the cursor from an ornament row (h1 underline, rule,
// code-panel border) to the nearest real line, keeping its display column.
func (c *chatModel) offOrnament() {
	_, cell := c.cursorCell()
	n := len(c.contentLines)
	first := 1 // look toward the middle of the view first, so an edge row stays on screen
	if c.curLine > c.vp.YOffset+c.vp.Height/2 {
		first = -1
	}
	for d := 1; d < n; d++ {
		for _, l := range []int{c.curLine + first*d, c.curLine - first*d} {
			if l >= 0 && l < n && !c.isDecor(l) {
				c.curLine = l
				c.curCol = c.colAtCell(l, cell)
				return
			}
		}
	}
}

// maxReaderCount caps a typed count prefix; no document needs more.
const maxReaderCount = 9999

func clampInt(v, lo, hi int) int {
	if v < lo {
		return lo
	}
	if v > hi {
		return hi
	}
	return v
}

// --- key dispatch ---

// readerKey handles one keystroke of the lecture pane's reader. Motions move the
// cursor; v toggles a Visual selection; y copies it; gd follows a wikilink; n/N
// repeat the last search. Anything unrecognized falls through to page scrolling.
func (c *chatModel) readerKey(msg tea.KeyMsg) {
	c.readerNotice = ""
	c.revealFrom, c.revealKey = c.curLine+1, msg.String() // see scrollToCursor
	defer func() { c.revealFrom, c.revealKey = 0, "" }()
	key := msg.String()
	if c.outlineOpen {
		c.outlineKey(key)
		return
	}
	if c.readerPrefixKey(key) {
		return
	}
	// A pending f/F/t/T consumes the next key as its target character.
	if c.readerFindPending != 0 {
		op := c.readerFindPending
		c.readerFindPending = 0
		if len(msg.Runes) == 1 {
			c.readerFind(op, msg.Runes[0], max(1, c.readerCount))
			c.readerLastFindOp, c.readerLastFindCh = op, msg.Runes[0]
		}
		c.readerCount = 0
		c.afterMotion()
		return
	}
	if c.pendingReaderG {
		c.pendingReaderG = false
		c.readerCount = 0
		switch key {
		case "g": // gg
			c.gotoDocTop()
			c.afterMotion()
		case "d": // gd: follow the [[wikilink]] under the cursor
			if t, ok := c.wikilinkAtCursor(); ok {
				c.followTarget = t
			} else {
				c.readerNotice = "no [[link]] under the cursor"
			}
		case "O": // gO: the heading outline
			c.openOutline()
		case "a", "c": // ga: ask the tutor about it · gc: capture it to notes
			text, ok := c.passage()
			if !ok {
				c.readerNotice = "put the cursor on a paragraph (or select text with v) first"
				break
			}
			c.request = readerRequest{
				kind: map[string]string{"a": "ask", "c": "capture"}[key],
				text: text,
				code: !c.docVisual && c.kindOf(c.curLine) == lkCode,
			}
			if c.docVisual {
				c.docVisual, c.docVisualLine = false, false
				c.clearSelect()
			}
		}
		return
	}
	// Numeric prefix: 1-9 always, 0 only to extend an in-progress count (else 0
	// is the line-start motion).
	if len(key) == 1 && key[0] >= '1' && key[0] <= '9' || (key == "0" && c.readerCount > 0) {
		// Capped: a typo like 99999999w must not spin for seconds (or overflow).
		c.readerCount = min(c.readerCount*10+int(key[0]-'0'), maxReaderCount)
		return
	}
	n := max(1, c.readerCount)
	c.readerCount = 0
	switch key {
	case "h", "left":
		c.curCol -= n
	case "l", "right":
		c.curCol += n
	case "j", "down":
		c.moveVert(n)
		c.afterVertical()
		return
	case "k", "up":
		c.moveVert(-n)
		c.afterVertical()
		return
	case "H", "M", "L":
		c.screenLine(key[0], n)
	case "z":
		c.pendingReaderZ = true
		return
	case "]", "[":
		c.pendingReaderBracket = []rune(key)[0]
		c.readerCount = n // carry the count to the second key
		return
	case "w":
		c.repeatMotion(n, c.wordForward)
	case "e":
		c.repeatMotion(n, c.wordEnd)
	case "b":
		c.repeatMotion(n, c.wordBack)
	case "f", "F", "t", "T":
		c.readerFindPending = []rune(key)[0]
		c.readerCount = n // preserve the count for the target key
		return
	case ";":
		c.repeatReaderFind(false, n)
	case ",":
		c.repeatReaderFind(true, n)
	case "0":
		c.curCol = 0
	case "^":
		c.firstNonBlank()
	case "$":
		c.curCol = len(c.curRunes()) // clamped to last char in afterMotion
		c.afterMotion()
		c.wantCell = wantEOL // j/k keep sticking to line ends
		return
	case "g":
		c.pendingReaderG = true
		return
	case "G", "end":
		c.gotoDocBottom()
	case "home":
		c.gotoDocTop()
	case "{":
		c.repeatMotion(n, func() { c.cursorParagraph(-1) })
	case "}":
		c.repeatMotion(n, func() { c.cursorParagraph(1) })
	case "v", "V": // v charwise, V linewise; the other key switches modes, the same one ends it
		line := key == "V"
		switch {
		case !c.docVisual:
			c.startDocVisual()
			c.docVisualLine = line
			c.updateDocSelectionHead()
		case c.docVisualLine == line:
			c.docVisual, c.docVisualLine = false, false
			c.clearSelect()
		default:
			c.docVisualLine = line
			c.updateDocSelectionHead()
		}
	case "esc":
		if c.docVisual {
			c.docVisual, c.docVisualLine = false, false
			c.clearSelect()
		} else {
			c.hlSearch = false // like :noh — n / N still remember the pattern
			c.searchMatchCol, c.searchMatchLen = -1, 0
		}
		return
	case "y":
		if c.docVisual {
			c.readerNotice = copySelection(c)
			c.docVisual, c.docVisualLine = false, false
			c.clearSelect()
			return
		}
		c.pendingReaderY = true // yy / yip
		return
	case "n":
		c.searchAndReport(true)
		return
	case "N":
		c.searchAndReport(false)
		return
	case "ctrl+e": // scroll the view down a line, cursor following (Vim ⌃e)
		for i := 0; i < n; i++ {
			c.vp.ScrollDown(1)
		}
		c.clampCursorToView()
		return
	case "ctrl+y": // scroll up a line (Vim ⌃y)
		for i := 0; i < n; i++ {
			c.vp.ScrollUp(1)
		}
		c.clampCursorToView()
		return
	default:
		top := c.vp.YOffset
		if c.scrollKey(msg) { // ⌃d/⌃u/⌃f/⌃b, PgUp/PgDn, Shift-arrows
			c.clampCursorToView()
			c.pageRest(key, c.vp.YOffset-top)
		}
		return
	}
	c.afterMotion()
	c.wantCell = -1 // a sideways move sets a new column for j/k to keep
}

// pageRest finishes a ⌃d/⌃u/⌃f/⌃b, PgDn/PgUp the view could only partly
// scroll (moved rows), at either end of the document or when it all fits:
// the cursor moves the rest of the way, as in Vim, so paging always reaches
// the first and last lines instead of doing nothing.
func (c *chatModel) pageRest(key string, moved int) {
	h := max(1, c.vp.Height)
	want := 0
	switch key {
	case "ctrl+d":
		want = max(1, h/2)
	case "ctrl+u":
		want = -max(1, h/2)
	case "ctrl+f", "pgdown":
		want = h
	case "ctrl+b", "pgup":
		want = -h
	}
	rest := want - moved
	if want == 0 || rest == 0 || (rest > 0) != (want > 0) {
		return
	}
	c.moveVert(rest)
	c.afterVertical()
}

// repeatMotion runs a counted motion n times, stopping early once the cursor
// no longer moves (at the end of the document).
func (c *chatModel) repeatMotion(n int, step func()) {
	for i := 0; i < n; i++ {
		line, col := c.curLine, c.curCol
		step()
		if c.curLine == line && c.curCol == col {
			return
		}
	}
}

// afterVertical finishes a j/k move: like afterMotion, but the sticky column
// survives so the next j/k returns to it.
func (c *chatModel) afterVertical() {
	want := c.wantCell
	c.afterMotion()
	c.wantCell = want
}

// readerPrefixKey completes a two-key command whose first key armed a pending
// flag: zz/zt/zb, yy/yip, and ]]/[[. Reports whether it consumed the key.
func (c *chatModel) readerPrefixKey(key string) bool {
	switch {
	case c.pendingReaderZ:
		c.pendingReaderZ = false
		c.readerCount = 0
		switch key {
		case "z", ".":
			c.scrollCursorTo('z')
		case "t", "enter":
			c.scrollCursorTo('t')
		case "b", "-":
			c.scrollCursorTo('b')
		}
		return true
	case c.pendingReaderYI:
		c.pendingReaderY, c.pendingReaderYI = false, false
		c.readerCount = 0
		if key == "p" {
			if text, ok := c.paragraphText(c.curLine); ok {
				what := "paragraph"
				if c.kindOf(c.curLine) == lkCode {
					what = "code block"
				}
				c.copyText(text, what)
			} else {
				c.readerNotice = "no paragraph under the cursor"
			}
		}
		return true
	case c.pendingReaderY:
		switch key {
		case "y":
			c.pendingReaderY = false
			n := max(1, c.readerCount)
			c.readerCount = 0
			var lines []string
			for i := c.curLine; i < min(c.curLine+n, len(c.contentLines)); i++ {
				lines = append(lines, c.lineCopyText(i))
			}
			what := "line"
			if len(lines) > 1 {
				what = itoa(len(lines)) + " lines"
			}
			c.copyText(strings.Join(lines, "\n"), what)
		case "i":
			c.pendingReaderYI = true
		default:
			c.pendingReaderY = false
			c.readerCount = 0
		}
		return true
	case c.pendingReaderBracket != 0:
		first := c.pendingReaderBracket
		c.pendingReaderBracket = 0
		n := max(1, c.readerCount)
		c.readerCount = 0
		if len(key) == 1 && rune(key[0]) == first {
			dir := 1
			if first == '[' {
				dir = -1
			}
			c.jumpHeading(dir, n)
			c.afterMotion()
			c.wantCell = -1
		}
		return true
	}
	return false
}

// searchAndReport runs n / N and reports the match position ("/q  3/11").
func (c *chatModel) searchAndReport(forward bool) {
	if c.search("", forward) {
		c.readerNotice = c.matchStatus()
	} else if c.searchQuery != "" {
		c.readerNotice = "no match for \"" + c.searchQuery + "\""
	}
}

// afterMotion normalizes state after a cursor move: clamp, drop any stale search
// highlight, extend the Visual selection, and scroll to keep the cursor visible.
func (c *chatModel) afterMotion() {
	c.clampCursor()
	c.searchMatchCol, c.searchMatchLen = -1, 0
	if c.docVisual {
		c.updateDocSelectionHead()
	}
	c.scrollToCursor()
}

// cursorParagraph is Vim's { and }: the CURSOR moves to the previous/next
// blank line between paragraphs (or the first/last line), and the view
// scrolls only as far as needed to keep it visible (afterMotion) — the
// cursor stays where your eyes are instead of being pinned to the top edge.
func (c *chatModel) cursorParagraph(dir int) {
	n := len(c.contentLines)
	if n == 0 {
		return
	}
	blank := func(i int) bool { return strings.TrimSpace(ansi.Strip(c.contentLines[i])) == "" }
	i := c.curLine
	if dir > 0 {
		for i++; i < n && blank(i); i++ { // leave the gap we're in
		}
		for ; i < n && !blank(i); i++ { // cross the paragraph
		}
		i = min(i, n-1)
	} else {
		for i--; i >= 0 && blank(i); i-- {
		}
		for ; i >= 0 && !blank(i); i-- {
		}
		i = max(i, 0)
	}
	c.curLine = i
	c.firstNonBlank()
}

// readerFind moves the cursor to the n-th f/F/t/T target on the current line;
// on a miss the cursor stays put, as in Vim.
func (c *chatModel) readerFind(op, ch rune, n int) {
	runes := c.curRunes()
	col := c.curCol
	for k := 0; k < n; k++ {
		next := findCharInLine(runes, col, op, ch)
		if next < 0 {
			return
		}
		col = next
	}
	c.curCol = col
}

// findCharInLine returns the column an f/F/t/T motion lands on from col, or -1
// when the character isn't found on this line.
func findCharInLine(runes []rune, col int, op, ch rune) int {
	switch op {
	case 'f':
		for i := col + 1; i < len(runes); i++ {
			if runes[i] == ch {
				return i
			}
		}
	case 't':
		for i := col + 1; i < len(runes); i++ {
			if runes[i] == ch {
				return i - 1
			}
		}
	case 'F':
		for i := col - 1; i >= 0; i-- {
			if runes[i] == ch {
				return i
			}
		}
	case 'T':
		for i := col - 1; i >= 0; i-- {
			if runes[i] == ch {
				return i + 1
			}
		}
	}
	return -1
}

// repeatReaderFind repeats the last f/F/t/T (; keeps direction, , reverses it).
func (c *chatModel) repeatReaderFind(reverse bool, n int) {
	if c.readerLastFindOp == 0 {
		return
	}
	op := c.readerLastFindOp
	if reverse {
		op = flipFind(op)
	}
	c.readerFind(op, c.readerLastFindCh, n)
}

func flipFind(op rune) rune {
	switch op {
	case 'f':
		return 'F'
	case 'F':
		return 'f'
	case 't':
		return 'T'
	case 'T':
		return 't'
	}
	return op
}

func (c *chatModel) firstNonBlank() {
	if first, _, ok := c.textSpan(c.curLine); ok {
		c.curCol = first
		return
	}
	c.curCol = 0
}

func (c *chatModel) gotoDocTop() {
	c.curLine = 0
	c.firstNonBlank()
}

func (c *chatModel) gotoDocBottom() {
	c.curLine = len(c.contentLines) - 1
	for c.curLine > 0 && c.isDecor(c.curLine) { // the last row of a closing code panel
		c.curLine--
	}
	c.firstNonBlank()
}

// --- word motions (whitespace-delimited, spanning line breaks; unlike Vim,
// w/b/e never stop on a blank row — in a reader those are only spacing — nor
// on drawing: table borders, quote bars, box and ASCII diagram edges) ---

// isDrawingRune reports whether r only draws lines or boxes: the box-drawing
// and block-element ranges, and the ASCII used for tables and ASCII diagrams.
func isDrawingRune(r rune) bool {
	if r >= 0x2500 && r <= 0x259F {
		return true
	}
	switch r {
	case '|', '+', '-', '=', ':', '~', '_':
		return true
	}
	return false
}

// readerWords returns the [start, end) rune ranges of line i's words: runs of
// non-space runes, leaving out runs made only of drawing characters.
func (c chatModel) readerWords(i int) [][2]int {
	if c.isDecor(i) { // underlines, rules, code panel edges aren't words
		return nil
	}
	runes := []rune(c.lineText(i))
	var words [][2]int
	for j := 0; j < len(runes); {
		if isSpaceRune(runes[j]) {
			j++
			continue
		}
		start, drawing := j, true
		for ; j < len(runes) && !isSpaceRune(runes[j]); j++ {
			drawing = drawing && isDrawingRune(runes[j])
		}
		if !drawing {
			words = append(words, [2]int{start, j})
		}
	}
	return words
}

func (c *chatModel) wordForward() {
	for _, w := range c.readerWords(c.curLine) {
		if w[0] > c.curCol {
			c.curCol = w[0]
			return
		}
	}
	for li := c.curLine + 1; li < len(c.contentLines); li++ {
		if ws := c.readerWords(li); len(ws) > 0 {
			c.curLine, c.curCol = li, ws[0][0]
			return
		}
	}
	c.curCol = len(c.curRunes())
}

func (c *chatModel) wordBack() {
	ws := c.readerWords(c.curLine)
	for k := len(ws) - 1; k >= 0; k-- {
		if ws[k][0] < c.curCol {
			c.curCol = ws[k][0]
			return
		}
	}
	for li := c.curLine - 1; li >= 0; li-- {
		if ws := c.readerWords(li); len(ws) > 0 {
			c.curLine, c.curCol = li, ws[len(ws)-1][0]
			return
		}
	}
	c.curCol = 0
}

func (c *chatModel) wordEnd() {
	for _, w := range c.readerWords(c.curLine) {
		if w[1]-1 > c.curCol {
			c.curCol = w[1] - 1
			return
		}
	}
	for li := c.curLine + 1; li < len(c.contentLines); li++ {
		if ws := c.readerWords(li); len(ws) > 0 {
			c.curLine, c.curCol = li, ws[0][1]-1
			return
		}
	}
	c.curCol = len(c.curRunes())
}

// --- scrolling to follow the cursor ---

func (c *chatModel) scrollToCursor() {
	h := c.vp.Height
	if h <= 0 {
		return
	}
	top := c.vp.YOffset
	if c.curLine < top {
		c.vp.SetYOffset(c.curLine)
	} else if c.curLine > top+h-1 {
		c.vp.SetYOffset(c.curLine - h + 1)
	}
	// Nothing left to read (ornaments such as a code panel's border, a
	// table's bottom edge, blank rows) between the cursor and an end of the
	// document: a key that moved toward that end shows it too. The cursor
	// can't stand on an ornament and w/b/e skip wordless rows, so without
	// this the last rows could never be scrolled into view.
	if c.revealFrom == 0 || !c.noInput {
		return
	}
	from := c.revealFrom - 1
	n := len(c.contentLines)
	wordless := func(i int) bool { return len(c.readerWords(i)) == 0 }
	// Which way the key went: by the cursor, or, when it couldn't move (it is
	// already at the first or last word), by the key itself.
	down, up := c.curLine > from, c.curLine < from
	if c.curLine == from {
		switch c.revealKey {
		case "j", "down", "w", "W", "e", "E", "}", "G", "end", "ctrl+d", "ctrl+f", "pgdown", "L":
			down = true
		case "k", "up", "b", "B", "{", "g", "home", "ctrl+u", "ctrl+b", "pgup", "H":
			up = true
		}
	}
	if end := c.curLine; down {
		for end+1 < n && wordless(end+1) {
			end++
		}
		if end == n-1 && end > c.vp.YOffset+h-1 {
			c.vp.SetYOffset(min(end-h+1, c.curLine)) // as much as fits with the cursor
		}
	}
	if start := c.curLine; up {
		for start > 0 && wordless(start-1) {
			start--
		}
		if start == 0 && c.vp.YOffset > 0 {
			c.vp.SetYOffset(max(0, c.curLine-h+1)) // as much as fits with the cursor
		}
	}
}

// clampCursorToView pulls the cursor back onto the visible page after a scroll
// (wheel, ⌃e/⌃y, ⌃d/⌃u…) moved the viewport out from under it. The cursor keeps
// its display column (the sticky one, if a j/k run set it) and never parks on
// an ornament row such as an h1 underline or a code-panel border.
func (c *chatModel) clampCursorToView() {
	if len(c.contentLines) == 0 {
		return
	}
	top := c.vp.YOffset
	bot := min(top+max(1, c.vp.Height)-1, len(c.contentLines)-1)
	line := clampInt(c.curLine, top, bot)
	if line == c.curLine {
		return // still on screen: leave it alone
	}
	want := c.wantCell
	if want < 0 {
		_, want = c.cursorCell()
	}
	step := 1 // entered from above: search downward for a non-ornament row
	if line == bot && c.curLine > bot {
		step = -1
	}
	for l := line; l >= top && l <= bot; l += step {
		if !c.isDecor(l) {
			line = l
			break
		}
	}
	c.curLine = line
	if want == wantEOL {
		c.curCol = len(c.curRunes())
	} else {
		c.curCol = c.colAtCell(line, want)
	}
	c.wantCell = want
	c.clampCursor()
	if c.docVisual {
		c.updateDocSelectionHead()
	}
}

// --- Visual selection (reuses the mouse chatSelection) ---

func (c *chatModel) startDocVisual() {
	c.docVisual = true
	line, cell := c.cursorCell()
	c.sel = chatSelection{anchorLine: line, anchorCol: cell, headLine: line, headCol: cell, active: true}
	c.visAnchorCol = cell
}

// updateDocSelectionHead moves the selection's head to the cursor. Linewise
// (V) selections cover whole rows: from the text margin of the top row to the
// end of the bottom one, whichever way the cursor went.
func (c *chatModel) updateDocSelectionHead() {
	line, cell := c.cursorCell()
	c.sel.headLine, c.sel.headCol = line, cell
	c.sel.anchorCol = c.visAnchorCol
	c.sel.active = true
	if !c.docVisualLine {
		return
	}
	start, end := c.textMargin(), 1<<20
	if c.sel.headLine < c.sel.anchorLine {
		c.sel.anchorCol, c.sel.headCol = end, start
	} else {
		c.sel.anchorCol, c.sel.headCol = start, end
	}
}

// --- "/" search over the rendered lines ---

// search moves the cursor to the next (or previous) case-insensitive match of q,
// wrapping around the document. An empty q reuses the last pattern (n / N).
// Reports whether a match was found.
func (c *chatModel) search(q string, forward bool) bool {
	if strings.TrimSpace(q) != "" {
		c.searchQuery = q
	}
	c.searchMatchCol, c.searchMatchLen = -1, 0
	if c.searchQuery == "" || len(c.contentLines) == 0 {
		return false
	}
	needle := strings.ToLower(c.searchQuery)
	n := len(c.contentLines)
	if forward {
		for step := 0; step <= n; step++ {
			li := (c.curLine + step) % n
			line := strings.ToLower(c.lineText(li))
			from := 0
			if step == 0 {
				from = byteOfRune(c.lineText(li), c.curCol+1)
			}
			if from <= len(line) {
				if rel := strings.Index(line[from:], needle); rel >= 0 {
					c.setMatch(li, from+rel)
					return true
				}
			}
		}
	} else {
		for step := 0; step <= n; step++ {
			li := ((c.curLine-step)%n + n) % n
			line := strings.ToLower(c.lineText(li))
			limit := len(line)
			if step == 0 {
				limit = byteOfRune(c.lineText(li), c.curCol)
			}
			if limit >= 0 && limit <= len(line) {
				if idx := strings.LastIndex(line[:limit], needle); idx >= 0 {
					c.setMatch(li, idx)
					return true
				}
			}
		}
	}
	return false
}

// searchFromTop puts the cursor on the nth (0-based) match of q counting from
// the top of the document, for a jump that knows which match it wants (",fg").
// Reports whether that many matches were there: nth is counted in the lecture
// source, and rendering can drop or fold text, so when the document holds fewer
// the cursor stays on the first match rather than wrapping past it.
func (c *chatModel) searchFromTop(q string, nth int) bool {
	c.curLine, c.curCol = 0, -1 // -1 so a match in column 0 of line 0 counts
	if !c.search(q, true) {
		c.curCol = 0 // nothing matched: leave a real cursor behind, not the -1
		return false
	}
	first := [2]int{c.curLine, c.curCol}
	for i := 0; i < nth; i++ {
		if !c.search(q, true) {
			return false
		}
		if ([2]int{c.curLine, c.curCol}) == first {
			return false // wrapped: fewer matches rendered than in the source
		}
	}
	return true
}

// setMatch places the cursor on a match found at byte offset byteIdx of line li
// and records its span for highlighting.
func (c *chatModel) setMatch(li, byteIdx int) {
	line := c.lineText(li)
	c.curLine = li
	c.curCol = utf8.RuneCountInString(line[:byteIdx])
	c.searchMatchCol = c.curCol
	c.searchMatchLen = utf8.RuneCountInString(c.searchQuery)
	c.hlSearch = true
	c.wantCell = -1
	c.clampCursor()
	if c.docVisual {
		c.updateDocSelectionHead()
	}
	c.scrollToCursor()
}

// byteOfRune returns the byte offset of the runeCol-th rune of s (clamped to the
// string bounds).
func byteOfRune(s string, runeCol int) int {
	if runeCol <= 0 {
		return 0
	}
	i, seen := 0, 0
	for i < len(s) {
		if seen == runeCol {
			return i
		}
		_, sz := utf8.DecodeRuneInString(s[i:])
		i += sz
		seen++
	}
	return len(s)
}

// --- gd: wikilink under the cursor ---

// wikilinkAtCursor returns the target of the [[wikilink]] the cursor sits inside
// (alias after "|" stripped), if any. Same-line only: a link soft-wrapped across
// two rendered rows won't resolve.
func (c chatModel) wikilinkAtCursor() (string, bool) {
	line := c.lineText(c.curLine)
	for _, m := range wikilinkRe.FindAllStringIndex(line, -1) {
		loRune := utf8.RuneCountInString(line[:m[0]])
		hiRune := utf8.RuneCountInString(line[:m[1]])
		if c.curCol >= loRune && c.curCol < hiRune {
			inner := strings.TrimSpace(line[m[0]+2 : m[1]-2])
			if i := strings.IndexByte(inner, '|'); i >= 0 {
				inner = strings.TrimSpace(inner[:i])
			}
			if inner != "" {
				return inner, true
			}
		}
	}
	return "", false
}

// --- rendering the cursor and current search match ---

// overlayCursor paints the reader cursor cell (and the current "/" match) over
// the rendered viewport rows, mirroring overlaySelection's ANSI-aware cutting.
// Only drawn when the pane is focused.
func (c chatModel) overlayCursor(view string) string {
	if !c.focused || len(c.contentLines) == 0 {
		return view
	}
	rows := strings.Split(view, "\n")
	paint := func(absLine, cellLo, cellHi int, st lipgloss.Style) {
		r := absLine - c.vp.YOffset
		if r < 0 || r >= len(rows) {
			return
		}
		row := rows[r]
		w := ansi.StringWidth(row)
		if cellLo >= w { // cursor past the rendered text: show it as a trailing block
			rows[r] = row + strings.Repeat(" ", cellLo-w) + st.Render(" ")
			return
		}
		if cellHi > w {
			cellHi = w
		}
		if cellLo >= cellHi {
			return
		}
		rows[r] = ansi.Cut(row, 0, cellLo) +
			st.Render(ansi.Strip(ansi.Cut(row, cellLo, cellHi))) +
			ansi.Cut(row, cellHi, w)
	}
	if c.hlSearch && c.searchQuery != "" { // every match on screen, dimmer than the current one
		qn := utf8.RuneCountInString(c.searchQuery)
		for r := range rows {
			abs := c.vp.YOffset + r
			if abs >= len(c.contentLines) {
				break
			}
			runes := []rune(c.lineText(abs))
			for _, col := range c.matchCols(abs) {
				lo := runewidth.StringWidth(string(runes[:min(col, len(runes))]))
				hi := runewidth.StringWidth(string(runes[:min(col+qn, len(runes))]))
				paint(abs, lo, hi, chatSearchAllStyle)
			}
		}
	}
	if c.searchMatchCol >= 0 && c.searchMatchLen > 0 {
		runes := c.curRunes()
		lo := runewidth.StringWidth(string(runes[:min(c.searchMatchCol, len(runes))]))
		hi := runewidth.StringWidth(string(runes[:min(c.searchMatchCol+c.searchMatchLen, len(runes))]))
		paint(c.curLine, lo, hi, chatSearchStyle)
	}
	if !c.docVisual {
		_, cell := c.cursorCell()
		runes := c.curRunes()
		wcell := 1
		if c.curCol < len(runes) {
			wcell = max(1, runewidth.RuneWidth(runes[c.curCol]))
		}
		paint(c.curLine, cell, cell+wcell, chatCursorStyle)
	}
	return strings.Join(rows, "\n")
}
