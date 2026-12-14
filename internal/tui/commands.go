package tui

import (
	"sort"
	"strings"

	tea "github.com/charmbracelet/bubbletea"
)

// exCmd is one ":" command: its names, how it's described to the learner,
// and what it does. A single table per screen drives dispatch (runEx), Tab
// completion, the ⌃p command palette, and the :help screen, so a command can
// never exist in one of those and be missing from another.
type exCmd[M any] struct {
	name    string   // canonical name, shown everywhere
	aliases []string // also accepted (and completed), never listed
	args    string   // usage, e.g. "<topic>" or "[all]"; "" for none
	needArg bool     // the palette must ask for args instead of running bare
	group   string   // help/palette section
	desc    string   // one line
	hidden  bool     // accepted but not advertised (redirects, legacy names)
	run     func(m M, args string, fields []string) (tea.Model, tea.Cmd)
}

type cmdTable[M any] []exCmd[M]

// lookup finds the command a typed name refers to (canonical or alias).
func (t cmdTable[M]) lookup(name string) (exCmd[M], bool) {
	for _, c := range t {
		if c.name == name {
			return c, true
		}
		for _, a := range c.aliases {
			if a == name {
				return c, true
			}
		}
	}
	return exCmd[M]{}, false
}

// dispatch runs raw (a command line without the colon). ok is false when the
// command is unknown, so the caller can report it on its own model.
func (t cmdTable[M]) dispatch(m M, raw string) (tea.Model, tea.Cmd, bool) {
	fields := strings.Fields(raw)
	if len(fields) == 0 {
		return nil, nil, true
	}
	c, ok := t.lookup(fields[0])
	if !ok {
		return nil, nil, false
	}
	args := strings.TrimSpace(strings.TrimPrefix(strings.TrimSpace(raw), fields[0]))
	tm, cmd := c.run(m, args, fields[1:])
	return tm, cmd, true
}

// names lists every accepted name (aliases included), sorted, for Tab
// completion.
func (t cmdTable[M]) names() []string {
	var out []string
	for _, c := range t {
		out = append(out, c.name)
		out = append(out, c.aliases...)
	}
	sort.Strings(out)
	return out
}

// entries is the advertised commands as palette/help rows, in table order.
func (t cmdTable[M]) entries() []paletteItem {
	var out []paletteItem
	for _, c := range t {
		if c.hidden {
			continue
		}
		out = append(out, paletteItem{name: c.name, args: c.args, aliases: c.aliases, needArg: c.needArg, group: c.group, desc: c.desc})
	}
	return out
}

// helpText renders the command table grouped by section (groups in first-
// appearance order), followed by extra key-reference sections.
func helpText(items []paletteItem, keys []helpSection) string {
	var groups []string
	byGroup := map[string][]paletteItem{}
	for _, it := range items {
		if _, seen := byGroup[it.group]; !seen {
			groups = append(groups, it.group)
		}
		byGroup[it.group] = append(byGroup[it.group], it)
	}
	var b strings.Builder
	write := func(title string, rows [][2]string) {
		if b.Len() > 0 {
			b.WriteString("\n")
		}
		b.WriteString(bold(title) + "\n")
		for _, r := range rows {
			b.WriteString("  " + padRight(r[0], 24) + hintStyle.Render(r[1]) + "\n")
		}
	}
	for _, g := range groups {
		var rows [][2]string
		for _, it := range byGroup[g] {
			rows = append(rows, [2]string{it.usage(), it.desc})
		}
		write(g, rows)
	}
	for _, k := range keys {
		write(k.title, k.rows)
	}
	return strings.TrimRight(b.String(), "\n")
}

// helpSection is a titled list of key → description rows for the help screen.
type helpSection struct {
	title string
	rows  [][2]string
}

func padRight(s string, w int) string {
	if n := len([]rune(s)); n < w {
		return s + strings.Repeat(" ", w-n)
	}
	return s + " "
}

// leaderHints is the status-line hint while a "," leader chord is pending.
const leaderHints = "ff find note · fg search contents · n fold sidebar"
