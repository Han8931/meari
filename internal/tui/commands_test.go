package tui

import (
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
)

// Every name (canonical or alias) must belong to exactly one command, and
// every advertised command must say what it does — the palette and :help are
// generated from these fields.
func TestCommandTablesAreConsistent(t *testing.T) {
	check := func(screen string, names []string, entries []paletteItem) {
		seen := map[string]bool{}
		for _, n := range names {
			if seen[n] {
				t.Errorf("%s: command name %q is registered twice", screen, n)
			}
			seen[n] = true
		}
		for _, e := range entries {
			if e.desc == "" || e.group == "" {
				t.Errorf("%s: :%s needs a description and a group", screen, e.name)
			}
		}
	}
	check("tutor", tutorCmds.names(), tutorCmds.entries())
	check("vault", vaultCmds.names(), vaultCmds.entries())
}

func TestPaletteRunsAndFillsCommands(t *testing.T) {
	m := newTestVaultModel(t)
	press := func(k tea.KeyMsg) {
		tm, _ := m.Update(k)
		m = tm.(VaultModel)
	}
	typeText := func(s string) {
		for _, r := range s {
			press(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune{r}})
		}
	}

	press(tea.KeyMsg{Type: tea.KeyCtrlP})
	if !m.palette.open {
		t.Fatal("⌃p should open the palette")
	}
	if !strings.Contains(ansiRE.ReplaceAllString(m.View(), ""), "Commands") {
		t.Fatal("the palette should render over the screen")
	}
	typeText("zoom")
	if len(m.palette.results) == 0 || m.palette.results[0].name != "zoom" {
		t.Fatalf("\"zoom\" should rank :zoom first, got %+v", m.palette.results)
	}
	press(tea.KeyMsg{Type: tea.KeyEnter})
	if m.palette.open || !m.zoomed {
		t.Fatalf("enter should run :zoom (open=%v zoomed=%v)", m.palette.open, m.zoomed)
	}

	// An alias finds its command.
	press(tea.KeyMsg{Type: tea.KeyCtrlP})
	typeText("sidebar")
	if len(m.palette.results) == 0 || m.palette.results[0].name != "fold" {
		t.Fatalf("alias \"sidebar\" should find :fold, got %+v", m.palette.results)
	}
	press(tea.KeyMsg{Type: tea.KeyEsc})
	if m.palette.open {
		t.Fatal("esc should close the palette")
	}

	// A command that needs an argument prefills the command line instead.
	press(tea.KeyMsg{Type: tea.KeyCtrlP})
	typeText("learn")
	press(tea.KeyMsg{Type: tea.KeyEnter})
	if !m.cmdMode || m.cmdLine.Value() != "learn " {
		t.Fatalf("enter on :learn should prefill the command line, got mode=%v %q", m.cmdMode, m.cmdLine.Value())
	}
}

func TestHelpIsGeneratedFromTheTable(t *testing.T) {
	m := newTestVaultModel(t)
	tm, _ := m.runEx("help")
	m = tm.(VaultModel)
	text := strings.Join(m.help.lines, "\n")
	for _, e := range vaultCmds.entries() {
		if !strings.Contains(text, e.usage()) {
			t.Errorf("help is missing %s", e.usage())
		}
	}
	// Scrolling never leaves the content.
	for i := 0; i < 500; i++ {
		m.help.update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("j")}, m.height)
	}
	if m.help.offset > len(m.help.lines) {
		t.Fatalf("help scrolled past its end: offset %d of %d", m.help.offset, len(m.help.lines))
	}
	m.help.update(tea.KeyMsg{Type: tea.KeyEsc}, m.height)
	if m.help.open {
		t.Fatal("esc should close help")
	}
}
