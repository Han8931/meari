package tui

import (
	"reflect"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"

	"meari/internal/config"
	"meari/internal/core"
)

// App is the single Bubble Tea program behind `meari`: it owns both screens —
// the notes vault (VaultModel) and the courses tutor (Model) — and shows one
// at a time. Switching (⌃t, a click on the top-bar tabs, :vault / :tutor) is
// instant and keeps each screen's state: the open note, cursor, chat, and the
// course position all survive a round trip.
//
// Each screen runs as if it were its own program. Every command a screen
// returns is wrapped (route) so the message it eventually produces is tagged
// with that screen and delivered back to it even if the learner has switched
// away meanwhile — a streaming reply or a course build keeps landing in the
// right place. A screen's tea.Quit is intercepted the same way: a switch
// request (its exit field) flips screens, anything else ends the program.
type App struct {
	deps Deps
	svc  *core.Service
	cfg  config.Config

	active   SwitchTarget // SwitchToVault or SwitchToTutor
	tutor    Model
	vault    VaultModel
	hasTutor bool // screens are built on first use
	hasVault bool

	width, height int
}

// routed carries a message produced by one screen's command back to that
// screen.
type routed struct {
	to  SwitchTarget
	msg tea.Msg
}

// teaPkg is Bubble Tea's import path: its own control messages (exec,
// sequence, window title…) must reach the Program untouched.
var teaPkg = reflect.TypeOf(tea.QuitMsg{}).PkgPath()

// route wraps cmd so its result is delivered to screen `to`. Batches are
// re-wrapped element-wise; Bubble Tea's internal control messages pass
// through (their follow-up messages then go to the active screen), except
// QuitMsg, which App must see to tell quitting from switching.
func route(to SwitchTarget, cmd tea.Cmd) tea.Cmd {
	if cmd == nil {
		return nil
	}
	return func() tea.Msg {
		msg := cmd()
		switch m := msg.(type) {
		case nil:
			return nil
		case tea.BatchMsg:
			out := make(tea.BatchMsg, 0, len(m))
			for _, c := range m {
				out = append(out, route(to, c))
			}
			return out
		case tea.QuitMsg:
			return routed{to, msg}
		}
		if t := reflect.TypeOf(msg); t != nil && t.PkgPath() == teaPkg {
			return msg
		}
		return routed{to, msg}
	}
}

// NewApp builds the app showing `start` first (SwitchToTutor for the course
// dashboard, SwitchToVault for notes).
func NewApp(start SwitchTarget, d Deps, svc *core.Service, cfg config.Config) App {
	a := App{deps: d, svc: svc, cfg: cfg, active: start}
	if start != SwitchToVault {
		a.active = SwitchToTutor
	}
	a.ensure(a.active)
	return a
}

// RunApp runs the app until the learner quits, then saves both screens' state.
func RunApp(start SwitchTarget, d Deps, svc *core.Service, cfg config.Config) error {
	enableTUIColor()
	loadTheme(cfg.DataDir)
	p := tea.NewProgram(NewApp(start, d, svc, cfg), tea.WithAltScreen(), tea.WithMouseCellMotion())
	final, err := p.Run()
	if a, ok := final.(App); ok {
		a.persist()
	}
	return err
}

// persist saves whatever the screens hold: the tutor's draft and progress,
// the vault's per-note chats. Safe to call more than once.
func (a App) persist() {
	if a.hasTutor {
		a.tutor.saveState()
	}
	if a.hasVault {
		a.vault.persistChats()
	}
}

// ensure builds a screen the first time it is shown. It returns the screen's
// Init command (routed) plus a size message, so it lays out at once.
func (a *App) ensure(s SwitchTarget) tea.Cmd {
	switch s {
	case SwitchToVault:
		if a.hasVault {
			return nil
		}
		a.vault = newVaultModel(a.svc, a.cfg)
		a.vault.inApp = true
		a.hasVault = true
		cmd := route(SwitchToVault, a.vault.Init())
		if a.width > 0 {
			tm, c := a.vault.Update(tea.WindowSizeMsg{Width: a.width, Height: a.height})
			a.vault = tm.(VaultModel)
			cmd = tea.Batch(cmd, route(SwitchToVault, c))
		}
		return cmd
	default:
		if a.hasTutor {
			return nil
		}
		a.tutor = newModel(a.deps)
		a.tutor.inApp = true
		if a.tutor.phase == phaseSetup {
			a.tutor.dash = a.tutor.dashboardEntries() // now with the in-app rows
		}
		a.hasTutor = true
		cmd := route(SwitchToTutor, a.tutor.Init())
		if a.width > 0 {
			tm, c := a.tutor.Update(tea.WindowSizeMsg{Width: a.width, Height: a.height})
			a.tutor = tm.(Model)
			cmd = tea.Batch(cmd, route(SwitchToTutor, c))
		}
		return cmd
	}
}

func (a App) Init() tea.Cmd {
	if a.active == SwitchToVault {
		return route(SwitchToVault, a.vault.Init())
	}
	return route(SwitchToTutor, a.tutor.Init())
}

// switchTo makes s the visible screen.
func (a App) switchTo(s SwitchTarget) (tea.Model, tea.Cmd) {
	if s == a.active {
		return a, nil
	}
	cmd := a.ensure(s)
	a.active = s
	return a, cmd
}

func (a App) other() SwitchTarget {
	if a.active == SwitchToVault {
		return SwitchToTutor
	}
	return SwitchToVault
}

func (a App) Update(msg tea.Msg) (tea.Model, tea.Cmd) {
	switch msg := msg.(type) {
	case routed:
		return a.deliver(msg.to, msg.msg)
	case tea.WindowSizeMsg:
		a.width, a.height = msg.Width, msg.Height
		var cmds []tea.Cmd
		for _, s := range []SwitchTarget{SwitchToTutor, SwitchToVault} {
			if a.started(s) {
				var c tea.Cmd
				a, c = a.deliverTo(s, msg)
				cmds = append(cmds, c)
			}
		}
		return a, tea.Batch(cmds...)
	case tea.KeyMsg:
		if msg.String() == "ctrl+t" && a.canSwitch() {
			return a.switchTo(a.other())
		}
	case tea.MouseMsg:
		if msg.Y == 0 && msg.Action == tea.MouseActionPress && msg.Button == tea.MouseButtonLeft && a.canSwitch() {
			if s, ok := sectionTabAt(msg.X); ok {
				return a.switchTo(s)
			}
		}
	}
	return a.deliver(a.active, msg)
}

// canSwitch is false while a screen is collecting text in a modal input (the
// tutor's custom-topic step), where ⌃t must not yank the learner away.
func (a App) canSwitch() bool {
	return !(a.active == SwitchToTutor && a.tutor.phase == phaseSetup && a.tutor.setupStep != stepDashboard)
}

func (a App) started(s SwitchTarget) bool {
	if s == SwitchToVault {
		return a.hasVault
	}
	return a.hasTutor
}

// deliver hands msg to screen s, turning its quit into a switch when the
// screen asked for one.
func (a App) deliver(s SwitchTarget, msg tea.Msg) (tea.Model, tea.Cmd) {
	if !a.started(s) {
		return a, nil
	}
	if _, ok := msg.(tea.QuitMsg); ok {
		target := a.exitOf(s)
		a.clearExit(s)
		if target == SwitchToVault || target == SwitchToTutor {
			note := ""
			if s == SwitchToTutor {
				note, a.tutor.openNote = a.tutor.openNote, ""
			}
			tm, cmd := a.switchTo(target)
			if note != "" { // the dashboard picked a recent note
				na := tm.(App)
				na.vault.setFocus(paneEditor)
				return na, tea.Batch(cmd, route(SwitchToVault, vOpenCmd(na.svc, note)))
			}
			return tm, cmd
		}
		a.persist()
		return a, tea.Quit
	}
	return a.deliverTo(s, msg)
}

func (a App) deliverTo(s SwitchTarget, msg tea.Msg) (App, tea.Cmd) {
	if s == SwitchToVault {
		tm, cmd := a.vault.Update(msg)
		a.vault = tm.(VaultModel)
		return a, route(SwitchToVault, cmd)
	}
	tm, cmd := a.tutor.Update(msg)
	a.tutor = tm.(Model)
	return a, route(SwitchToTutor, cmd)
}

func (a App) exitOf(s SwitchTarget) SwitchTarget {
	if s == SwitchToVault {
		return a.vault.exit
	}
	return a.tutor.exit
}

func (a *App) clearExit(s SwitchTarget) {
	if s == SwitchToVault {
		a.vault.exit = StayQuit
	} else {
		a.tutor.exit = StayQuit
	}
}

func (a App) View() string {
	if a.active == SwitchToVault {
		return a.vault.View()
	}
	return a.tutor.View()
}

// --- top-bar section tabs ---

// The section tabs follow the "meari" brand in the top bar: one padding
// cell, the 5-cell brand, two spaces, then each tab as " LABEL " with one
// space between.
var sectionTabs = []struct {
	label string
	to    SwitchTarget
}{{"NOTES", SwitchToVault}, {"COURSES", SwitchToTutor}}

const sectionTabsX = 1 + 5 + 2

// renderSectionTabs draws the tabs with `active` highlighted.
func renderSectionTabs(active SwitchTarget) string {
	out := ""
	for i, t := range sectionTabs {
		if i > 0 {
			out += topBarCrumb.Render(" ")
		}
		st := sectionTabIdle
		if t.to == active {
			st = sectionTabActive
		}
		out += st.Render(" " + t.label + " ")
	}
	return out
}

// sectionTabAt maps a top-bar column to the tab drawn there.
func sectionTabAt(x int) (SwitchTarget, bool) {
	pos := sectionTabsX
	for _, t := range sectionTabs {
		w := lipgloss.Width(" " + t.label + " ")
		if x >= pos && x < pos+w {
			return t.to, true
		}
		pos += w + 1
	}
	return 0, false
}
