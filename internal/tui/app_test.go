package tui

import (
	"strings"
	"testing"
	"time"

	tea "github.com/charmbracelet/bubbletea"
)

type pingMsg struct{}

func TestRouteTagsMessagesForTheirScreen(t *testing.T) {
	msg := route(SwitchToVault, func() tea.Msg { return pingMsg{} })()
	r, ok := msg.(routed)
	if !ok || r.to != SwitchToVault {
		t.Fatalf("a screen's message should come back tagged, got %#v", msg)
	}
	// Batches are re-wrapped element-wise.
	b := route(SwitchToTutor, tea.Batch(func() tea.Msg { return pingMsg{} }, func() tea.Msg { return pingMsg{} }))()
	batch, ok := b.(tea.BatchMsg)
	if !ok || len(batch) != 2 {
		t.Fatalf("batch should stay a batch, got %#v", b)
	}
	if r := batch[0]().(routed); r.to != SwitchToTutor {
		t.Fatalf("batched cmd lost its screen: %#v", r)
	}
	// Quit is tagged so App can tell a switch from a real quit.
	if _, ok := route(SwitchToVault, tea.Quit)().(routed); !ok {
		t.Fatal("tea.Quit should be routed through App")
	}
	// Bubble Tea's own control messages pass through untouched.
	if _, ok := route(SwitchToVault, tea.EnterAltScreen)().(routed); ok {
		t.Fatal("tea control messages must reach the Program unwrapped")
	}
	if route(SwitchToVault, nil) != nil {
		t.Fatal("nil cmd should stay nil")
	}
}

func newTestApp(t *testing.T, start SwitchTarget) App {
	t.Helper()
	d := testDepsSeeded(t)
	a := NewApp(start, d, d.Svc, d.Cfg)
	tm, _ := a.Update(tea.WindowSizeMsg{Width: 120, Height: 30})
	return tm.(App)
}

func appStep(t *testing.T, a App, msg tea.Msg) App {
	t.Helper()
	tm, _ := a.Update(msg)
	return tm.(App)
}

func TestAppSwitchKeepsEachScreensState(t *testing.T) {
	a := newTestApp(t, SwitchToVault)
	if a.active != SwitchToVault || a.hasTutor {
		t.Fatal("app should start on notes, building the tutor lazily")
	}
	// Open a note in the vault.
	opened := vSaveOpenCmd(a.vault.svc, "math/Limits.md", "# Limits\n\nbody\n")().(vOpenedMsg)
	a = appStep(t, a, routed{SwitchToVault, opened})
	if a.vault.current != "math/Limits.md" {
		t.Fatalf("note should be open, got %q", a.vault.current)
	}
	view := ansiRE.ReplaceAllString(a.View(), "")
	if !strings.Contains(view, "NOTES") || !strings.Contains(view, "COURSES") {
		t.Fatalf("top bar should show the section tabs:\n%s", view)
	}

	// ⌃t to courses: the tutor is built and sized.
	a = appStep(t, a, tea.KeyMsg{Type: tea.KeyCtrlT})
	if a.active != SwitchToTutor || !a.hasTutor || a.tutor.width != 120 {
		t.Fatalf("⌃t should show a sized tutor (active=%v has=%v w=%d)", a.active, a.hasTutor, a.tutor.width)
	}

	// A late reply for the vault lands in the vault, not the visible tutor.
	a = appStep(t, a, routed{SwitchToVault, vBacklinksMsg{path: "math/Limits.md"}})

	// Back to notes: same note, still open.
	a = appStep(t, a, tea.KeyMsg{Type: tea.KeyCtrlT})
	if a.active != SwitchToVault || a.vault.current != "math/Limits.md" {
		t.Fatalf("switching back should keep the open note, got %q (active=%v)", a.vault.current, a.active)
	}
}

func TestAppTutorCommandSwitchesInsteadOfQuitting(t *testing.T) {
	a := newTestApp(t, SwitchToVault)
	tm, cmd := a.vault.runEx("tutor")
	a.vault = tm.(VaultModel)
	if cmd == nil {
		t.Fatal(":tutor should return a command")
	}
	tm2, after := a.Update(route(SwitchToVault, cmd)())
	a = tm2.(App)
	if a.active != SwitchToTutor {
		t.Fatalf(":tutor should switch screens, active=%v", a.active)
	}
	if after != nil {
		if _, quit := after().(tea.QuitMsg); quit {
			t.Fatal(":tutor must not quit the program")
		}
	}
	if a.vault.exit != StayQuit {
		t.Fatal("the switch request should be consumed")
	}
}

func TestAppQuitEndsTheProgram(t *testing.T) {
	a := newTestApp(t, SwitchToVault)
	_, cmd := a.Update(routed{SwitchToVault, tea.QuitMsg{}})
	if cmd == nil {
		t.Fatal("a plain quit should end the program")
	}
	if _, ok := cmd().(tea.QuitMsg); !ok {
		t.Fatal("expected tea.Quit")
	}
}

func TestAppSectionTabClick(t *testing.T) {
	a := newTestApp(t, SwitchToVault)
	a = appStep(t, a, tea.KeyMsg{Type: tea.KeyCtrlT}) // build the tutor
	a = appStep(t, a, tea.KeyMsg{Type: tea.KeyCtrlT})
	// Find the COURSES tab's column in the rendered top bar.
	top := ansiRE.ReplaceAllString(strings.Split(a.View(), "\n")[0], "")
	x := strings.Index(top, "COURSES")
	if x < 0 {
		t.Fatalf("no COURSES tab in %q", top)
	}
	x = len([]rune(top[:x])) // byte offset -> cell column (ASCII prefix)
	a = appStep(t, a, tea.MouseMsg{X: x, Y: 0, Action: tea.MouseActionPress, Button: tea.MouseButtonLeft})
	if a.active != SwitchToTutor {
		t.Fatalf("clicking COURSES should switch, active=%v", a.active)
	}
}

func TestAppSwitchesFromTheDashboard(t *testing.T) {
	a := newTestApp(t, SwitchToTutor)
	if a.tutor.phase != phaseSetup || a.tutor.setupStep != stepDashboard {
		t.Skip("tutor did not start on the dashboard")
	}
	if !strings.Contains(ansiRE.ReplaceAllString(a.View(), ""), "NOTES") {
		t.Fatal("the dashboard should show the section tabs")
	}
	a = appStep(t, a, tea.KeyMsg{Type: tea.KeyCtrlT})
	if a.active != SwitchToVault {
		t.Fatal("⌃t should switch from the dashboard to notes")
	}
}

// collect runs cmd (expanding batches) and returns the messages produced,
// skipping any command that doesn't return promptly (timers, blinks).
func collect(cmd tea.Cmd) []tea.Msg {
	if cmd == nil {
		return nil
	}
	ch := make(chan tea.Msg, 1)
	go func() { ch <- cmd() }()
	var msg tea.Msg
	select {
	case msg = <-ch:
	case <-time.After(300 * time.Millisecond):
		return nil
	}
	if b, ok := msg.(tea.BatchMsg); ok {
		var out []tea.Msg
		for _, c := range b {
			out = append(out, collect(c)...)
		}
		return out
	}
	return []tea.Msg{msg}
}

func TestDashboardRecentNoteOpensInNotes(t *testing.T) {
	d := testDepsSeeded(t)
	if _, err := d.Svc.SaveNote("math/Limits.md", "# Limits\n\nbody\n"); err != nil {
		t.Fatal(err)
	}
	a := NewApp(SwitchToTutor, d, d.Svc, d.Cfg)
	a = appStep(t, a, tea.WindowSizeMsg{Width: 120, Height: 30})
	idx := -1
	for i, e := range a.tutor.dash {
		if e.kind == dashNote && e.id == "math/Limits.md" {
			idx = i
		}
	}
	if idx < 0 {
		t.Fatalf("dashboard should list the recent note, got %+v", a.tutor.dash)
	}
	if !strings.Contains(ansiRE.ReplaceAllString(a.View(), ""), "Recent notes") {
		t.Fatal("the dashboard should show a Recent notes section")
	}
	a.tutor.setupCursor = idx
	tm, cmd := a.tutor.setupSelect()
	a.tutor = tm.(Model)
	tm2, cmd2 := a.Update(route(SwitchToTutor, cmd)())
	a = tm2.(App)
	if a.active != SwitchToVault {
		t.Fatalf("picking a note should switch to notes, active=%v", a.active)
	}
	for _, m := range collect(cmd2) {
		if r, ok := m.(routed); ok {
			if _, isOpen := r.msg.(vOpenedMsg); isOpen {
				a = appStep(t, a, r)
			}
		}
	}
	if a.vault.current != "math/Limits.md" || a.vault.focus != paneEditor {
		t.Fatalf("the note should be open and focused, got %q focus=%v", a.vault.current, a.vault.focus)
	}
}
