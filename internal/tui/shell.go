package tui

import (
	"strings"

	"github.com/charmbracelet/lipgloss"
	"github.com/charmbracelet/x/ansi"
)

// The shell is the chrome shared by the coding TUI and the vault: a one-row
// top bar, borderless panes separated by a single dim "│" column, a one-row
// header above each pane (accent-filled when focused), and a one-row status
// line. Both models describe their visible panes as shellColumns; the same
// description drives rendering AND mouse hit-testing, so the two can never
// disagree about where a pane is.
//
// Screen rows: 0 is the top bar, 1..height-2 the pane area, height-1 the
// status line. Inside the pane area each pane spends its first row on its
// header; its content starts one row below.

// shellChromeRows is the rows the shell itself takes from the terminal height
// (top bar + status line); each pane additionally spends one row on its header.
const shellChromeRows = 2

// paneGutter is the blank cell column on the left of every pane body, so text
// never butts against the separator. Column widths include it; the models'
// per-pane width fields (and component sizes) exclude it.
const paneGutter = 1

// narrowWidth is the breakpoint below which the shell shows one pane at a
// time (the focused one) with the others reachable as header tabs.
const narrowWidth = 90

// shellPane is one pane slot: its id, the header label, and its content size
// (excluding the header row).
type shellPane struct {
	id    pane
	title string
	h     int
	// header, when set, is the pane's whole header row already rendered (the
	// lesson tab strip); title is then only the plain-text label.
	header string
}

// shellColumn is a vertical strip of panes sharing one width (w is the
// pane's inner width; the column is w+paneGutter cells wide). Most columns
// hold a single pane; the coding TUI's horizontal layout stacks chat over
// editor in one column.
type shellColumn struct {
	w     int
	panes []shellPane
}

// rect is a screen rectangle in terminal cells.
type rect struct{ x, y, w, h int }

func (r rect) contains(x, y int) bool {
	return x >= r.x && x < r.x+r.w && y >= r.y && y < r.y+r.h
}

// shellSlot is a pane's resolved position: area is everything the pane owns
// (header, gutter, body) for hit-testing; body is where its content starts.
type shellSlot struct {
	id         pane
	area, body rect
}

// shellGeometry resolves columns into screen positions. Columns are laid left
// to right with a one-cell separator between neighbours; panes within a
// column stack top to bottom, each a header row then its content.
func shellGeometry(cols []shellColumn) []shellSlot {
	var out []shellSlot
	x := 0
	for i, c := range cols {
		if i > 0 {
			x++ // separator
		}
		y := 1 // below the top bar
		for _, p := range c.panes {
			out = append(out, shellSlot{
				id:   p.id,
				area: rect{x, y, c.w + paneGutter, 1 + p.h},
				body: rect{x + paneGutter, y + 1, c.w, p.h},
			})
			y += 1 + p.h
		}
		x += c.w + paneGutter
	}
	return out
}

// slotAt returns the pane whose area covers (x, y).
func slotAt(slots []shellSlot, x, y int) (shellSlot, bool) {
	for _, s := range slots {
		if s.area.contains(x, y) {
			return s, true
		}
	}
	return shellSlot{}, false
}

// slotFor returns the slot of pane p, if it is on screen.
func slotFor(slots []shellSlot, p pane) (shellSlot, bool) {
	for _, s := range slots {
		if s.id == p {
			return s, true
		}
	}
	return shellSlot{}, false
}

// renderShellPanes draws the pane area: every column's panes (header + body,
// each body clipped/padded to its exact size) joined by separator columns of
// height h.
func renderShellPanes(cols []shellColumn, bodies map[pane]string, focus pane, h int) string {
	parts := make([]string, 0, 2*len(cols))
	for i, c := range cols {
		if i > 0 {
			parts = append(parts, shellSeparator(h))
		}
		var rows []string
		for _, p := range c.panes {
			if p.header != "" {
				rows = append(rows, p.header)
			} else {
				rows = append(rows, paneHeader(p.title, c.w+paneGutter, p.id == focus))
			}
			if b := fitBlock(bodies[p.id], c.w, p.h); b != "" {
				pad := strings.Repeat(" ", paneGutter)
				rows = append(rows, pad+strings.ReplaceAll(b, "\n", "\n"+pad))
			}
		}
		parts = append(parts, strings.Join(rows, "\n"))
	}
	return lipgloss.JoinHorizontal(lipgloss.Top, parts...)
}

// shellSeparator is the dim one-column divider between panes.
func shellSeparator(h int) string {
	if h < 1 {
		h = 1
	}
	return paneSeparator.Render(strings.TrimSuffix(strings.Repeat("│\n", h), "\n"))
}

// paneHeader renders a pane's one-row header: accent-filled when the pane has
// focus, a quiet strip otherwise.
func paneHeader(title string, w int, focused bool) string {
	st := paneTitleBlur
	if focused {
		st = paneTitleFocus
	}
	// Padding(0,1) inside the style eats two cells.
	return st.Width(w).MaxWidth(w).Render(fitWidth(title, max(1, w-2)))
}

// fitBlock clips or pads s to exactly w×h cells so a pane never spills into
// its neighbour or shortens the row.
func fitBlock(s string, w, h int) string {
	if h <= 0 {
		return ""
	}
	lines := strings.Split(s, "\n")
	if len(lines) > h {
		lines = lines[:h]
	}
	for i, ln := range lines {
		lines[i] = fitLine(ln, w)
	}
	for len(lines) < h {
		lines = append(lines, strings.Repeat(" ", w))
	}
	return strings.Join(lines, "\n")
}

// fitLine truncates (ANSI-aware) or right-pads one line to w cells.
func fitLine(ln string, w int) string {
	cur := ansi.StringWidth(ln)
	if cur > w {
		return ansi.Truncate(ln, w, "")
	}
	if cur < w {
		return ln + strings.Repeat(" ", w-cur)
	}
	return ln
}

// soloTitle is the header of a pane shown alone: the layout's panes as tabs,
// plus the shown pane's own detail (e.g. the open note) when it has one.
func soloTitle(names []string, active int, detail string) string {
	if len(names) <= 1 {
		return detail
	}
	t := paneTabs(names, active)
	if strings.Contains(detail, "·") || !strings.EqualFold(detail, names[active]) && !isPaneKind(detail) {
		t += "   " + detail
	}
	return t
}

// isPaneKind reports whether a pane title is just its generic kind name.
func isPaneKind(s string) bool {
	switch s {
	case "FILES", "CHAT", "EDITOR", "COURSE", "CHALLENGES":
		return true
	}
	return false
}

// paneTabs renders the header label for a pane shown alone (narrow terminal
// or zoom): every pane of the layout as a tab, the shown one emphasised, so
// what ⌃w h/l will reach is always visible.
func paneTabs(names []string, active int) string {
	var b strings.Builder
	for i, n := range names {
		if i > 0 {
			b.WriteString("  ")
		}
		if i == active {
			b.WriteString("▌" + n)
		} else {
			b.WriteString(" " + strings.ToLower(n))
		}
	}
	return b.String()
}

// topBar renders the shell's first row: the app name, the section tabs (when
// running inside App; see sectionTabsX for their fixed position), a
// breadcrumb, and a right-aligned status cluster (AI state, mode…). tabs and
// right may be "".
func topBar(width int, tabs, crumb, right string) string {
	left := topBarBrand.Render("meari")
	if tabs != "" {
		left += topBarCrumb.Render("  ") + tabs
	}
	if crumb != "" {
		left += topBarCrumb.Render("  " + crumb)
	}
	inner := width - 2 // topBarStyle pads one cell each side
	rw := lipgloss.Width(right)
	lw := inner - rw
	if right != "" {
		lw-- // one cell gap before the right cluster
	}
	line := fitLine(ansi.Truncate(left, max(1, lw), "…"), max(1, lw))
	if right != "" {
		line += " " + right
	}
	return topBarStyle.Width(width).MaxWidth(width).Render(line)
}

// aiBadge summarises the AI connection for the top bar.
func aiBadge(offline bool, model string) string {
	if offline {
		return hintStyle.Render("○ offline")
	}
	if model == "" {
		model = "ai"
	}
	return aiOnStyle.Render("●") + " " + topBarCrumb.Render(model)
}

// statusLine renders the bottom row: a mode pill, then left text, then
// right-aligned key hints that are shortened — never cut mid-word — when the
// row is too narrow.
func statusLine(width int, pill, left, hints string) string {
	inner := width - 2
	head := statusPill.Render(" " + pill + " ")
	if left != "" {
		head += " " + left
	}
	room := inner - lipgloss.Width(head) - 2
	hints = fitHints(hints, room)
	line := head
	if hints != "" {
		gap := inner - lipgloss.Width(head) - lipgloss.Width(hints)
		line += strings.Repeat(" ", max(2, gap)) + hintStyle.Render(hints)
	}
	return statusBar.Width(width).MaxWidth(width).Render(line)
}

// fitHints drops trailing " · "-separated hints until the rest fits in w
// cells, so the status line never shows half a key binding.
func fitHints(h string, w int) string {
	if w <= 0 {
		return ""
	}
	parts := strings.Split(h, " · ")
	for len(parts) > 0 {
		s := strings.Join(parts, " · ")
		if lipgloss.Width(s) <= w {
			return s
		}
		parts = parts[:len(parts)-1]
	}
	return ""
}

// separatorCells is how many columns the separators between n side-by-side
// panes take.
func separatorCells(n int) int {
	if n <= 1 {
		return 0
	}
	return n - 1
}

// taskCard renders a pinned prompt (a coding challenge, an essay question)
// as a card above the editor: an accent bar, a label with its key hints, the
// wrapped text, and a closing rule. Collapsed, it is a single line showing
// the start of the text. The card never exceeds maxLines rows.
func taskCard(label, hints, text string, w int, collapsed bool, maxLines int) []string {
	text = strings.Join(strings.Fields(text), " ")
	if text == "" || w < 12 {
		return nil
	}
	bar := taskBarStyle.Render("▌") + " "
	inner := w - 2
	head := taskLabelStyle.Render(label)
	if collapsed {
		rest := inner - lipgloss.Width(label) - 2
		line := bar + head + "  " + hintStyle.Render(truncate(text, max(4, rest)))
		return []string{line}
	}
	if hints != "" {
		if room := inner - lipgloss.Width(label) - 2; lipgloss.Width(hints) <= room {
			head += "  " + hintStyle.Render(hints)
		}
	}
	out := []string{bar + head}
	body := wrapWords(text, max(8, inner))
	if limit := maxLines - 2; len(body) > limit {
		body = body[:max(1, limit)]
		body[len(body)-1] = truncate(body[len(body)-1], max(4, inner-2)) + " …"
	}
	for _, ln := range body {
		out = append(out, bar+taskTextStyle.Render(ln))
	}
	return append(out, paneSeparator.Render(strings.Repeat("─", w)))
}
