package tui

import (
	"regexp"
	"strings"

	"github.com/charmbracelet/lipgloss"
	"github.com/charmbracelet/x/ansi"

	"meari/internal/editor"
)

// reader.go renders markdown for READING (the lesson pane, the vault's :read
// mode) rather than editing: markers are consumed instead of colored
// (# headings, **bold**, `code`, [text](url) links), lists get hanging
// indents, quotes become a barred callout, code blocks become a shaded
// panel, and text is held to a comfortable measure — centered when the pane
// is wider than that.
//
// [[wikilinks]] are kept literally (just styled): the reader's gd resolves
// the link under the cursor from the displayed text.

// readMeasure is the widest a line of prose gets: about the 60–80 character
// range typography recommends, plus room for list indents.
const readMeasure = 84

var (
	reBullet   = regexp.MustCompile(`^(\s*)([-*+])\s+(.*)$`)
	reNumbered = regexp.MustCompile(`^(\s*)(\d{1,3})[.)]\s+(.*)$`)
	reHeading  = regexp.MustCompile(`^(#{1,6})\s+(.*?)\s*#*\s*$`)
	reTask     = regexp.MustCompile(`^\[([ xX])\]\s+(.*)$`)
)

// readerLayout returns the text width and left margin for a pane w wide.
func readerLayout(w int) (textW, margin int) {
	if w <= readMeasure+4 {
		return max(10, w-2), 1
	}
	textW = readMeasure
	return textW, (w - textW) / 2
}

// lineKind classifies a rendered document row, so the reader's motions and
// copies can tell prose from code and skip purely decorative rows.
type lineKind uint8

const (
	lkBlank   lineKind = iota // an empty spacer row
	lkText                    // prose, list items, quotes, tables
	lkHeading                 // a heading's text (level on its first row)
	lkDecor                   // ornament only: an h1 underline, a rule, a code panel's label/bottom row
	lkCode                    // a row of code inside a code panel
)

// docLine is the per-row metadata renderDocumentMeta returns alongside the text.
type docLine struct {
	kind  lineKind
	level int // heading level on a heading's FIRST row; 0 everywhere else
}

// renderDocument renders markdown src into styled lines for a pane w cells
// wide. codeLang colors unlabeled fences (the course's language).
func renderDocument(src string, w int, codeLang string) string {
	s, _ := renderDocumentMeta(src, w, codeLang)
	return s
}

// renderDocumentMeta is renderDocument plus one docLine per output row.
func renderDocumentMeta(src string, w int, codeLang string) (string, []docLine) {
	textW, margin := readerLayout(w)
	pad := strings.Repeat(" ", margin)
	var out []string
	var meta []docLine
	push := func(ln string, d docLine) {
		if ln == "" {
			out, meta = append(out, ""), append(meta, docLine{})
			return
		}
		out, meta = append(out, pad+ln), append(meta, d)
	}
	emitKind := func(k lineKind, lines ...string) {
		for _, ln := range lines {
			push(ln, docLine{kind: k})
		}
	}
	emit := func(lines ...string) { emitKind(lkText, lines...) }
	spacer := func() { push("", docLine{}) }
	blank := func() { // at most one blank line between blocks, none at the top
		if len(out) > 0 && out[len(out)-1] != "" {
			spacer()
		}
	}
	emitCode := func(rows []string) { // label row, code rows, bottom padding row
		for i, r := range rows {
			k := lkCode
			if i == 0 || i == len(rows)-1 {
				k = lkDecor
			}
			push(r, docLine{kind: k})
		}
	}
	emitHeading := func(rows []string, level int) {
		for i, r := range rows {
			d := docLine{kind: lkHeading}
			if i == 0 {
				d.level = level
			}
			if level == 1 && i == len(rows)-1 && len(rows) > 1 { // the ━━━ underline
				d = docLine{kind: lkDecor}
			}
			push(r, d)
		}
	}

	lines := strings.Split(strings.ReplaceAll(src, "\r\n", "\n"), "\n")
	var para []string
	flushPara := func() {
		if len(para) == 0 {
			return
		}
		blank()
		emit(wrapStyled(readerInline(strings.Join(para, " ")), textW)...)
		para = nil
	}

	for i := 0; i < len(lines); i++ {
		ln := lines[i]
		t := strings.TrimSpace(ln)

		// Fenced code.
		if marker, info, ok := chatFenceOpen(t); ok {
			flushPara()
			var code []string
			for i++; i < len(lines); i++ {
				if strings.HasPrefix(strings.TrimSpace(lines[i]), marker) {
					break
				}
				code = append(code, lines[i])
			}
			lang := chatFenceLang(info)
			if lang == "" {
				lang = codeLang
			}
			blank()
			emitCode(codePanel(code, lang, textW))
			continue
		}
		if t == "" {
			flushPara()
			continue
		}
		// Headings.
		if m := reHeading.FindStringSubmatch(t); m != nil {
			flushPara()
			level := len(m[1])
			blank()
			if level <= 2 && len(out) > 0 {
				spacer() // extra air above a section
			}
			emitHeading(headingLines(m[2], level, textW), level)
			spacer()
			continue
		}
		// Horizontal rule.
		if isRule(t) {
			flushPara()
			blank()
			emitKind(lkDecor, readRule.Render(strings.Repeat("─", textW)))
			spacer()
			continue
		}
		// Tables.
		if strings.HasPrefix(t, "|") && i+1 < len(lines) && editor.IsTableSeparator(strings.TrimSpace(lines[i+1])) {
			flushPara()
			var rows []string
			for ; i < len(lines) && strings.HasPrefix(strings.TrimSpace(lines[i]), "|"); i++ {
				rows = append(rows, strings.TrimSpace(lines[i]))
			}
			i--
			if rendered, ok := editor.RenderTable(rows, textW); ok {
				blank()
				emit(rendered...)
				continue
			}
			para = append(para, rows...)
			continue
		}
		// Blockquote: consecutive "> " lines become one callout.
		if strings.HasPrefix(t, ">") {
			flushPara()
			var q []string
			for ; i < len(lines) && strings.HasPrefix(strings.TrimSpace(lines[i]), ">"); i++ {
				q = append(q, strings.TrimSpace(strings.TrimPrefix(strings.TrimSpace(lines[i]), ">")))
			}
			i--
			blank()
			emit(quoteLines(q, textW)...)
			continue
		}
		// List items (with their indented continuation lines).
		if m := listMatch(ln); m != nil {
			flushPara()
			if len(out) > 0 && out[len(out)-1] != "" && !isListLine(lines, i-1) {
				spacer()
			}
			body := m.text
			for i+1 < len(lines) {
				next := lines[i+1]
				nt := strings.TrimSpace(next)
				if nt == "" || listMatch(next) != nil || !strings.HasPrefix(next, " ") {
					break
				}
				body += " " + nt
				i++
			}
			emit(listItem(m, body, textW)...)
			continue
		}
		// Indented code (4 spaces) outside a paragraph.
		if strings.HasPrefix(ln, "    ") && len(para) == 0 {
			var code []string
			for ; i < len(lines) && (strings.HasPrefix(lines[i], "    ") || strings.TrimSpace(lines[i]) == ""); i++ {
				code = append(code, strings.TrimPrefix(lines[i], "    "))
			}
			i--
			for len(code) > 0 && strings.TrimSpace(code[len(code)-1]) == "" {
				code = code[:len(code)-1]
			}
			blank()
			emitCode(codePanel(code, codeLang, textW))
			continue
		}
		para = append(para, t)
	}
	flushPara()
	for len(out) > 0 && out[len(out)-1] == "" {
		out, meta = out[:len(out)-1], meta[:len(meta)-1]
	}
	return strings.Join(out, "\n"), meta
}

func isRule(t string) bool {
	if len(t) < 3 {
		return false
	}
	c := t[0]
	if c != '-' && c != '*' && c != '_' {
		return false
	}
	n := 0
	for _, r := range t {
		switch {
		case byte(r) == c:
			n++
		case r == ' ':
		default:
			return false
		}
	}
	return n >= 3
}

type listItemMatch struct {
	indent int    // nesting depth (2 spaces per level)
	marker string // "•" or "3."
	text   string
}

func listMatch(ln string) *listItemMatch {
	if m := reBullet.FindStringSubmatch(ln); m != nil && !isRule(strings.TrimSpace(ln)) {
		return &listItemMatch{indent: len(m[1]) / 2, marker: "•", text: m[3]}
	}
	if m := reNumbered.FindStringSubmatch(ln); m != nil {
		return &listItemMatch{indent: len(m[1]) / 2, marker: m[2] + ".", text: m[3]}
	}
	return nil
}

func isListLine(lines []string, i int) bool {
	if i < 0 || i >= len(lines) {
		return false
	}
	if listMatch(lines[i]) != nil {
		return true
	}
	// A continuation line of the previous item.
	return strings.HasPrefix(lines[i], " ") && strings.TrimSpace(lines[i]) != ""
}

// listItem renders one item with a hanging indent: wrapped lines align
// under the item's text, not under its marker.
func listItem(m *listItemMatch, body string, textW int) []string {
	lead := strings.Repeat("  ", min(m.indent, 4))
	marker := m.marker
	if t := reTask.FindStringSubmatch(body); t != nil { // - [ ] / - [x] task items
		if t[1] == " " {
			marker = "☐"
		} else {
			marker = "☑"
		}
		body = t[2]
	}
	head := lead + marker + " "
	hang := strings.Repeat(" ", lipgloss.Width(head))
	wrapped := wrapStyled(readerInline(body), max(8, textW-lipgloss.Width(head)))
	out := make([]string, len(wrapped))
	for i, ln := range wrapped {
		if i == 0 {
			out[i] = lead + readBullet.Render(marker) + " " + ln
		} else {
			out[i] = hang + ln
		}
	}
	return out
}

func headingLines(text string, level, textW int) []string {
	st := readH3
	switch level {
	case 1:
		st = readH1
	case 2:
		st = readH2
	}
	plain := stripInline(text)
	out := wrapStyled(st.Render(plain), textW)
	if level == 1 {
		out = append(out, readRule.Render(strings.Repeat("━", min(textW, max(3, lipgloss.Width(plain))))))
	}
	return out
}

// quoteLines renders a callout: a colored bar down the left, the quoted
// text wrapped beside it. A leading "Note:"/"Takeaway:" label is bolded.
func quoteLines(q []string, textW int) []string {
	var paras []string
	cur := ""
	for _, l := range q {
		if l == "" {
			if cur != "" {
				paras = append(paras, cur)
				cur = ""
			}
			continue
		}
		if cur != "" {
			cur += " "
		}
		cur += l
	}
	if cur != "" {
		paras = append(paras, cur)
	}
	bar := readQuoteBar.Render("┃") + " "
	var out []string
	for i, p := range paras {
		if i > 0 {
			out = append(out, readQuoteBar.Render("┃"))
		}
		for _, ln := range wrapStyled(readQuoteText.Render(readerInline(p)), max(8, textW-2)) {
			out = append(out, bar+ln)
		}
	}
	return out
}

// codePanel renders code on a shaded panel the full text width, with the
// language as a dim label on the first row. Long lines wrap inside it.
func codePanel(code []string, lang string, textW int) []string {
	hl := lang
	switch hl {
	case "", "plain", "text", "essay", "physics":
		hl = "code"
	}
	src := strings.Join(code, "\n")
	src = strings.ReplaceAll(src, "\t", "    ")
	highlighted := strings.Split(editor.Highlight(hl, src), "\n")
	inner := max(4, textW-2)
	var rows []string
	label := ""
	if lang != "" && lang != "code" {
		label = lang
	}
	rows = append(rows, panelRow(readCodeLabel.Render(label), textW, true))
	for _, h := range highlighted {
		for _, part := range strings.Split(ansi.Hardwrap(h, inner, true), "\n") {
			rows = append(rows, panelRow(" "+part, textW, false))
		}
	}
	rows = append(rows, panelRow("", textW, false))
	return rows
}

// panelRow paints one row of the code panel: the panel background held
// across the highlighter's resets and padded to the full width. A label row
// right-aligns its text.
func panelRow(s string, w int, right bool) string {
	vis := ansi.StringWidth(s)
	if vis > w {
		s = ansi.Truncate(s, w, "")
		vis = w
	}
	padN := w - vis
	if right {
		s = strings.Repeat(" ", max(0, padN-1)) + s + " "
		if padN < 1 {
			s = ansi.Truncate(s, w, "")
		}
		padN = 0
	}
	body := readCodeBGSeq + strings.ReplaceAll(s, "\x1b[0m", "\x1b[0m"+readCodeBGSeq)
	return body + strings.Repeat(" ", padN) + "\x1b[0m"
}

// --- inline ---

// readerInline styles inline markdown, consuming the markers.
func readerInline(s string) string {
	var b strings.Builder
	for i := 0; i < len(s); {
		c := s[i]
		switch {
		case c == '\\' && i+1 < len(s) && isASCIIPunct(s[i+1]): // CommonMark: \$ → $, \* → *, …
			b.WriteByte(s[i+1])
			i += 2
			continue
		case c == '`':
			if j := strings.IndexByte(s[i+1:], '`'); j >= 0 {
				b.WriteString(readCode.Render(s[i+1 : i+1+j]))
				i += j + 2
				continue
			}
		case strings.HasPrefix(s[i:], "[["):
			if j := strings.Index(s[i+2:], "]]"); j >= 0 {
				// [[target|alias]]: the alias carries the link color, the
				// brackets and target recede (they stay on screen for gd).
				inner := s[i+2 : i+2+j]
				if k := strings.IndexByte(inner, '|'); k >= 0 {
					b.WriteString(readRule.Render("[["+inner[:k+1]) + readWikilink.Render(inner[k+1:]) + readRule.Render("]]"))
				} else {
					b.WriteString(readRule.Render("[[") + readWikilink.Render(inner) + readRule.Render("]]"))
				}
				i += j + 4
				continue
			}
		case c == '[':
			if j := strings.Index(s[i:], "]("); j > 0 {
				if k := strings.IndexByte(s[i+j+2:], ')'); k >= 0 {
					b.WriteString(readLink.Render(readerInline(s[i+1 : i+j])))
					i += j + 2 + k + 1
					continue
				}
			}
		case c == '*' || (c == '_' && (i == 0 || !isWordByte(s[i-1]))):
			if span, st, next := emphasis(s, i, c); next > i {
				b.WriteString(st.Render(stripInline(span)))
				i = next
				continue
			}
		}
		b.WriteByte(c)
		i++
	}
	return b.String()
}

// emphasis matches *x*, **x**, ***x*** (or the _ forms) at i, flanking-
// aware so "2 * 3" stays plain. It returns the inner text, its style, and
// the offset after the closer.
func emphasis(s string, i int, d byte) (string, lipgloss.Style, int) {
	n := 0
	for i+n < len(s) && s[i+n] == d && n < 3 {
		n++
	}
	open := i + n
	if open >= len(s) || s[open] == ' ' {
		return "", lipgloss.Style{}, i
	}
	closer := strings.Repeat(string(d), n)
	for j := open + 1; j <= len(s)-n; j++ {
		if s[j:j+n] == closer && s[j-1] != ' ' && (j+n == len(s) || s[j+n] != d) {
			if d == '_' && j+n < len(s) && isWordByte(s[j+n]) {
				continue // snake_case_words are not emphasis
			}
			st := readItalic
			switch n {
			case 2:
				st = readBold
			case 3:
				st = readBoldItalic
			}
			return s[open:j], st, j + n
		}
	}
	return "", lipgloss.Style{}, i
}

// isASCIIPunct reports whether c is ASCII punctuation, the set CommonMark lets
// a backslash escape.
func isASCIIPunct(c byte) bool {
	return c >= '!' && c <= '/' || c >= ':' && c <= '@' || c >= '[' && c <= '`' || c >= '{' && c <= '~'
}

func isWordByte(c byte) bool {
	return c == '_' || c >= '0' && c <= '9' || c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z'
}

// stripInline removes inline markers, for text that gets one style overall
// (headings, emphasis contents).
func stripInline(s string) string {
	return ansi.Strip(readerInline(s))
}

// --- wrapping ---

// wrapStyled word-wraps ANSI-styled text to w cells and closes/reopens the
// active SGR state at each line break, so a styled span that wraps never
// bleeds into the margin or a neighbouring pane.
func wrapStyled(s string, w int) []string {
	lines := strings.Split(ansi.Wrap(s, max(4, w), ""), "\n")
	active := ""
	for i, ln := range lines {
		lines[i] = active + ln
		active = trailingSGR(active, ln)
		if active != "" {
			lines[i] += "\x1b[0m"
		}
	}
	return lines
}

var sgrRe = regexp.MustCompile("\x1b\\[([0-9;]*)m")

// trailingSGR returns the SGR sequences still in effect after ln, given
// those active before it.
func trailingSGR(active, ln string) string {
	for _, m := range sgrRe.FindAllStringSubmatch(ln, -1) {
		if m[1] == "" || m[1] == "0" {
			active = ""
		} else {
			active += m[0]
		}
	}
	return active
}
