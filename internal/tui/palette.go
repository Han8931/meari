package tui

import (
	"sort"
	"strings"

	"github.com/charmbracelet/bubbles/textinput"
	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
)

// paletteItem is one command as the palette and help screen show it.
type paletteItem struct {
	name, args, group, desc string
	aliases                 []string // matched by the palette filter, never shown
	needArg                 bool
}

func (it paletteItem) usage() string {
	if it.args == "" {
		return ":" + it.name
	}
	return ":" + it.name + " " + it.args
}

// paletteAction is what the host model should do after a palette keystroke.
type paletteAction int

const (
	paletteNone  paletteAction = iota
	paletteClose               // esc: just close
	paletteRun                 // enter on a command that runs bare
	paletteFill                // enter on a command that needs arguments: prefill the ":" line
)

// paletteModel is the ⌃p command palette: a fuzzy filter over the screen's
// command table, with each command's description beside it.
type paletteModel struct {
	open    bool
	input   textinput.Model
	items   []paletteItem
	results []paletteItem
	cursor  int
}

func newPalette() paletteModel {
	ti := textinput.New()
	ti.Prompt = "› "
	ti.Placeholder = "type a command…"
	ti.CharLimit = 80
	return paletteModel{input: ti}
}

// show opens the palette over items, empty query, cursor on the first row.
func (p *paletteModel) show(items []paletteItem) tea.Cmd {
	p.open = true
	p.items = items
	p.input.SetValue("")
	p.filter()
	return p.input.Focus()
}

func (p *paletteModel) hide() {
	p.open = false
	p.input.Blur()
}

// filter re-ranks the items against the query: fuzzy on the name and its
// aliases first, then a plain substring match on the description, so "copy"
// finds :copy, "sidebar" finds :fold, and "zoom" finds it by description too.
func (p *paletteModel) filter() {
	q := strings.ToLower(strings.TrimSpace(p.input.Value()))
	p.cursor = 0
	if q == "" {
		p.results = append(p.results[:0], p.items...)
		return
	}
	type scored struct {
		it    paletteItem
		score int
	}
	var hits []scored
	for _, it := range p.items {
		best, ok := fuzzyScore(q, it.name)
		for _, a := range it.aliases {
			if s, aok := fuzzyScore(q, a); aok && (!ok || s > best) {
				best, ok = s, true
			}
		}
		switch {
		case ok:
			hits = append(hits, scored{it, best + 1000})
		case strings.Contains(strings.ToLower(it.desc), q):
			hits = append(hits, scored{it, 0})
		}
	}
	sort.SliceStable(hits, func(i, j int) bool { return hits[i].score > hits[j].score })
	p.results = p.results[:0]
	for _, h := range hits {
		p.results = append(p.results, h.it)
	}
}

// update handles one key while the palette is open.
func (p *paletteModel) update(msg tea.KeyMsg) (paletteAction, paletteItem, tea.Cmd) {
	switch msg.String() {
	case "esc", "ctrl+p", "ctrl+c":
		p.hide()
		return paletteClose, paletteItem{}, nil
	case "enter":
		if len(p.results) == 0 {
			return paletteNone, paletteItem{}, nil
		}
		it := p.results[p.cursor]
		p.hide()
		if it.needArg {
			return paletteFill, it, nil
		}
		return paletteRun, it, nil
	case "up", "ctrl+k", "shift+tab":
		if p.cursor > 0 {
			p.cursor--
		}
		return paletteNone, paletteItem{}, nil
	case "down", "ctrl+j", "tab", "ctrl+n":
		if p.cursor < len(p.results)-1 {
			p.cursor++
		}
		return paletteNone, paletteItem{}, nil
	}
	var cmd tea.Cmd
	p.input, cmd = p.input.Update(msg)
	p.filter()
	return paletteNone, paletteItem{}, cmd
}

// view renders the palette card for a screen of the given size.
func (p paletteModel) view(width, height int) string {
	w := clampRange(width-10, 40, 90)
	inner := w - 6
	rows := clampRange(height-12, 4, 14)

	var b strings.Builder
	b.WriteString(titleBar.Render(" Commands "))
	b.WriteString("\n\n" + p.input.View() + "\n\n")
	if len(p.results) == 0 {
		b.WriteString(hintStyle.Render("no matching command"))
	}
	// Keep the cursor in a window of `rows` results.
	lo := 0
	if p.cursor >= rows {
		lo = p.cursor - rows + 1
	}
	hi := min(len(p.results), lo+rows)
	nameW := min(24, inner/2)
	for i := lo; i < hi; i++ {
		it := p.results[i]
		label := padRight(truncate(it.usage(), nameW-1), nameW)
		desc := truncate(it.desc, max(1, inner-nameW-2))
		if i == p.cursor {
			b.WriteString(selectedRow.Width(inner).Render("▸ " + label + desc))
		} else {
			b.WriteString("  " + label + hintStyle.Render(desc))
		}
		if i < hi-1 {
			b.WriteString("\n")
		}
	}
	if more := len(p.results) - hi; more > 0 {
		b.WriteString("\n" + hintStyle.Render("  +"+itoa(more)+" more"))
	}
	b.WriteString("\n\n" + hintStyle.Render("↑↓ choose · enter run · esc close"))
	return lipgloss.NewStyle().
		Border(lipgloss.RoundedBorder()).
		BorderForeground(paneTitleFocus.GetBackground()).
		Padding(1, 2).
		Width(w).
		Render(b.String())
}

// helpModel is the scrollable :help reference: generated from the command
// table plus a screen's key sections, so it is always complete.
type helpModel struct {
	open   bool
	lines  []string
	offset int
}

func (h *helpModel) show(text string) {
	h.open = true
	h.lines = strings.Split(text, "\n")
	h.offset = 0
}

// update scrolls with j/k, ⌃d/⌃u, g/G and closes on esc/q/?.
func (h *helpModel) update(msg tea.KeyMsg, height int) {
	page := max(1, helpRows(height)-1)
	maxOff := max(0, len(h.lines)-helpRows(height))
	switch msg.String() {
	case "esc", "q", "?", "ctrl+c":
		h.open = false
	case "j", "down":
		h.offset++
	case "k", "up":
		h.offset--
	case "ctrl+d", "ctrl+f", "pgdown", " ":
		h.offset += page
	case "ctrl+u", "ctrl+b", "pgup":
		h.offset -= page
	case "g", "home":
		h.offset = 0
	case "G", "end":
		h.offset = maxOff
	}
	h.offset = clampRange(h.offset, 0, maxOff)
}

// wheel scrolls the help with the mouse wheel, three rows a notch.
func (h *helpModel) wheel(msg tea.MouseMsg, height int) {
	k := ""
	switch msg.Button {
	case tea.MouseButtonWheelDown:
		k = "j"
	case tea.MouseButtonWheelUp:
		k = "k"
	default:
		return
	}
	for i := 0; i < 3; i++ {
		h.update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune(k)}, height)
	}
}

func helpRows(height int) int { return max(3, height-8) }

func (h helpModel) view(width, height int) string {
	rows := helpRows(height)
	end := min(len(h.lines), h.offset+rows)
	body := strings.Join(h.lines[h.offset:end], "\n")
	hint := "j/k scroll · ⌃d/⌃u page · esc close"
	if len(h.lines) > rows {
		hint = itoa(h.offset+1) + "–" + itoa(end) + " of " + itoa(len(h.lines)) + " · " + hint
	}
	w := clampRange(width-6, 40, 100)
	return lipgloss.NewStyle().
		Border(lipgloss.RoundedBorder()).
		BorderForeground(paneTitleFocus.GetBackground()).
		Padding(0, 2).
		Width(w).
		Render(titleBar.Render(" Help ") + "  " + hintStyle.Render("⌃p searches these commands") +
			"\n\n" + body + "\n\n" + hintStyle.Render(hint))
}
