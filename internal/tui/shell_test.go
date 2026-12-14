package tui

import (
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
)

func TestShellGeometryColumnsAndStacks(t *testing.T) {
	cols := []shellColumn{
		{w: 20, panes: []shellPane{{id: paneSidebar, h: 10}}},
		{w: 40, panes: []shellPane{{id: paneChat, h: 4}, {id: paneEditor, h: 5}}},
	}
	slots := shellGeometry(cols)
	sb, _ := slotFor(slots, paneSidebar)
	if sb.body != (rect{paneGutter, 2, 20, 10}) {
		t.Fatalf("sidebar body = %+v", sb.body)
	}
	chat, _ := slotFor(slots, paneChat)
	wantX := 20 + paneGutter + 1 + paneGutter // sidebar column, separator, gutter
	if chat.body.x != wantX || chat.body.y != 2 {
		t.Fatalf("chat body = %+v, want x=%d y=2", chat.body, wantX)
	}
	ed, _ := slotFor(slots, paneEditor)
	if ed.body.y != 2+4+1 { // below the chat body and the editor's own header
		t.Fatalf("stacked editor body y = %d", ed.body.y)
	}
	// The separator column belongs to no pane.
	if _, ok := slotAt(slots, 20+paneGutter, 5); ok {
		t.Fatal("separator cell should not hit a pane")
	}
}

func TestRenderShellPanesExactSize(t *testing.T) {
	cols := []shellColumn{
		{w: 10, panes: []shellPane{{id: paneSidebar, title: "NOTES", h: 3}}},
		{w: 15, panes: []shellPane{{id: paneEditor, title: "a very long title indeed", h: 3}}},
	}
	out := renderShellPanes(cols, map[pane]string{
		paneSidebar: "one\ntwo\nthree\nfour (clipped)",
		paneEditor:  "a line that is far too wide for the pane",
	}, paneEditor, 4)
	lines := strings.Split(out, "\n")
	if len(lines) != 4 {
		t.Fatalf("got %d rows, want 4:\n%s", len(lines), out)
	}
	want := 10 + 15 + 2*paneGutter + 1
	for i, ln := range lines {
		if w := ansiWidth(ln); w != want {
			t.Fatalf("row %d is %d cells, want %d: %q", i, w, want, ln)
		}
	}
	if strings.Contains(out, "clipped") {
		t.Fatal("body taller than the pane should be clipped")
	}
}

func TestFitHintsDropsWholeHints(t *testing.T) {
	h := "a one · b two · c three"
	if got := fitHints(h, 15); got != "a one · b two" {
		t.Fatalf("fitHints = %q", got)
	}
	if got := fitHints(h, 3); got != "" {
		t.Fatalf("nothing fits: got %q", got)
	}
}

func TestVaultZoomShowsOnlyFocusedPane(t *testing.T) {
	m := newTestVaultModel(t) // 100 wide: the normal split
	if m.solo() {
		t.Fatal("100 columns should not be solo")
	}
	m.setFocus(paneEditor)
	tm, _ := m.runEx("zoom")
	m = tm.(VaultModel)
	if !m.zoomed || len(m.slots()) != 1 {
		t.Fatalf("zoom should leave one pane, got %d", len(m.slots()))
	}
	if m.editorW != m.width-paneGutter {
		t.Fatalf("zoomed editor width = %d, want %d", m.editorW, m.width-paneGutter)
	}
	// ⌃w l moves to the chat, which stays zoomed.
	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyCtrlW})
	m = tm.(VaultModel)
	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("l")})
	m = tm.(VaultModel)
	if m.focus != paneChat {
		t.Fatalf("⌃w l should focus the chat, got %v", m.focus)
	}
	if sl := m.slots(); len(sl) != 1 || sl[0].id != paneChat {
		t.Fatalf("zoom should follow focus to the chat, got %+v", sl)
	}
	// ⌃w z restores the split.
	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyCtrlW})
	m = tm.(VaultModel)
	tm, _ = m.Update(tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune("z")})
	m = tm.(VaultModel)
	if m.zoomed || len(m.slots()) < 2 {
		t.Fatalf("⌃w z should unzoom (zoomed=%v panes=%d)", m.zoomed, len(m.slots()))
	}
}

func TestVaultNarrowTerminalIsSolo(t *testing.T) {
	m := newTestVaultModel(t)
	tm, _ := m.Update(tea.WindowSizeMsg{Width: 80, Height: 24})
	m = tm.(VaultModel)
	if !m.solo() || len(m.slots()) != 1 {
		t.Fatalf("80 columns should show one pane, got %d", len(m.slots()))
	}
	view := ansiRE.ReplaceAllString(m.View(), "")
	if !strings.Contains(view, "chat") {
		t.Fatalf("solo header should list the other panes as tabs:\n%s", view)
	}
}

func TestTutorZoomAndClickMapping(t *testing.T) {
	m := readyModel(t)
	m = step(t, m, tea.WindowSizeMsg{Width: 120, Height: 30})
	// A click inside each visible pane body lands on that pane.
	for _, sl := range m.slots() {
		p, ok := m.paneAt(sl.body.x+1, sl.body.y+1)
		if !ok || p != sl.id {
			t.Fatalf("click in %v body hit %v (ok=%v)", sl.id, p, ok)
		}
	}
	m = ex(t, m, "zoom")
	if len(m.slots()) != 1 || m.slots()[0].id != m.focus {
		t.Fatalf("zoom should show only the focused pane %v: %+v", m.focus, m.slots())
	}
}

func ansiWidth(s string) int {
	return len([]rune(ansiRE.ReplaceAllString(s, "")))
}
