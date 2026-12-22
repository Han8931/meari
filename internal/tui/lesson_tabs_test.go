package tui

import (
	"math/rand"
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
)

func keyStr(s string) tea.KeyMsg { return tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune(s)} }

func tabIDs(m Model) []string {
	ids := make([]string, len(m.tabs))
	for i, t := range m.tabs {
		ids[i] = t.topicID
	}
	return ids
}

func TestLessonTabsOpenSwitchClose(t *testing.T) {
	m := readyModel(t)
	topics := m.curr.Topics()
	if len(topics) < 3 {
		t.Fatalf("need 3 topics, have %d", len(topics))
	}
	_ = m.startTopicView(topics[0], "lesson")
	if got := tabIDs(m); len(got) != 1 || got[0] != topics[0].ID {
		t.Fatalf("opening a lesson should give one tab, got %v", got)
	}

	m = ex(t, m, "tabnew "+topics[1].Title)
	m = ex(t, m, "tabnew "+topics[2].ID)
	if got := tabIDs(m); len(got) != 3 || m.tabIdx != 2 || m.currentTopicID != topics[2].ID {
		t.Fatalf("after two :tabnew: tabs=%v idx=%d current=%s", got, m.tabIdx, m.currentTopicID)
	}
	if h := m.tabHeader("LESSON", 80, true); !strings.Contains(h, " 3 "+topics[2].Title) || !strings.Contains(h, " 1 ") || lipgloss.Width(h) != 80 {
		t.Fatalf("header should list every tab and fill the row, got %q (width %d)", h, lipgloss.Width(h))
	}
	if !m.showTabStrip() {
		t.Fatal("three tabs should show the strip")
	}

	// Leave a cursor position in tab 3, go round with L / H, and come back.
	m.focus = paneLesson
	m.lesson.setCursor(4, 2)
	wantLine, wantCol := m.lesson.curLine, m.lesson.curCol
	m = step(t, m, keyStr("L")) // wraps to tab 1
	if m.tabIdx != 0 || m.currentTopicID != topics[0].ID {
		t.Fatalf("L from the last tab should wrap to tab 1, idx=%d current=%s", m.tabIdx, m.currentTopicID)
	}
	m = step(t, m, keyStr("H")) // back to tab 3
	if m.tabIdx != 2 || m.currentTopicID != topics[2].ID {
		t.Fatalf("H should go back to tab 3, idx=%d current=%s", m.tabIdx, m.currentTopicID)
	}
	if m.lesson.curLine != wantLine || m.lesson.curCol != wantCol {
		t.Fatalf("cursor not restored: got %d:%d want %d:%d", m.lesson.curLine, m.lesson.curCol, wantLine, wantCol)
	}
	m = step(t, m, keyStr("2"))
	m = step(t, m, keyStr("L")) // 2L: two tabs on, wrapping to tab 2
	if m.tabIdx != 1 {
		t.Fatalf("2L from tab 3 should land on tab 2, idx=%d", m.tabIdx)
	}

	// Opening an already-open lesson switches to its tab, never duplicates.
	m = ex(t, m, "tabnew "+topics[0].Title)
	if len(m.tabs) != 3 || m.tabIdx != 0 {
		t.Fatalf("tabnew of an open lesson should switch to it: tabs=%v idx=%d", tabIDs(m), m.tabIdx)
	}

	// ⌃w q closes the current tab and shows its right neighbour.
	m = step(t, m, tea.KeyMsg{Type: tea.KeyCtrlW})
	m = step(t, m, keyStr("q"))
	if got := tabIDs(m); len(got) != 2 || got[0] != topics[1].ID || m.currentTopicID != topics[1].ID {
		t.Fatalf("⌃w q should close tab 1: tabs=%v current=%s", got, m.currentTopicID)
	}
	m = ex(t, m, "tabclose")
	m = ex(t, m, "tabclose") // the last tab stays
	if len(m.tabs) != 1 || m.currentTopicID != m.tabs[0].topicID {
		t.Fatalf("closing down to one tab: tabs=%v current=%s", tabIDs(m), m.currentTopicID)
	}
	if m.showTabStrip() {
		t.Fatal("one tab should show the plain header")
	}
}

// Picking a lesson the usual way replaces the current tab.
func TestLessonTabsEnterReplacesCurrent(t *testing.T) {
	m := readyModel(t)
	topics := m.curr.Topics()
	_ = m.startTopicView(topics[0], "lesson")
	m = ex(t, m, "tabnew "+topics[1].Title)
	_ = m.startTopicView(topics[2], "lesson") // Enter / link / finder
	if got := tabIDs(m); len(got) != 2 || got[1] != topics[2].ID || m.tabIdx != 1 {
		t.Fatalf("a plain open should replace the current tab, got %v idx=%d", got, m.tabIdx)
	}
	// A quiz row leaves the tabs alone.
	_ = m.startTopicView(topics[0], "quiz")
	if len(m.tabs) != 2 {
		t.Fatalf("a quiz row should not touch the tabs, got %v", tabIDs(m))
	}
}

// Sidebar t opens the highlighted row's lecture in a new tab.
func TestLessonTabsSidebarT(t *testing.T) {
	m := readyModel(t)
	topics := m.curr.Topics()
	_ = m.startTopicView(topics[0], "lesson")
	m.focus = paneSidebar
	for i, it := range m.sidebar.items {
		if !it.header && topicIDFromSidebar(it.id) == topics[1].ID {
			m.sidebar.cursor = i
			break
		}
	}
	m = step(t, m, keyStr("t"))
	if got := tabIDs(m); len(got) != 2 || got[1] != topics[1].ID || m.currentTopicID != topics[1].ID {
		t.Fatalf("sidebar t should open a new tab, got %v current=%s", got, m.currentTopicID)
	}
}

func TestLessonTabsResetOnCourseSwitch(t *testing.T) {
	m := readyModel(t)
	topics := m.curr.Topics()
	_ = m.startTopicView(topics[0], "lesson")
	m = ex(t, m, "tabnew "+topics[1].Title)
	m = ex(t, m, "topic go-intermediate")
	if len(m.tabs) != 1 || m.tabs[0].topicID != m.currentTopicID {
		t.Fatalf("a new course should start with one tab, got %v current=%s", tabIDs(m), m.currentTopicID)
	}
}

func TestTabNewArgs(t *testing.T) {
	m := readyModel(t)
	if _, err := m.findLesson("no such lesson zzz"); err == nil {
		t.Fatal("an unknown lesson should be an error")
	}
	m.cmdLine.SetValue("tabnew ")
	if c := m.exCandidates(); len(c) != len(m.curr.Topics()) || !strings.HasPrefix(c[0], "tabnew ") {
		t.Fatalf("tabnew should complete lesson titles, got %d candidates", len(c))
	}
}

// Random tab operations never leave the tab list inconsistent.
func TestLessonTabsRandomOps(t *testing.T) {
	m := readyModel(t)
	topics := m.curr.Topics()
	_ = m.startTopicView(topics[0], "lesson")
	m.focus = paneLesson
	rng := rand.New(rand.NewSource(fuzzSeed(1)))
	for i := 0; i < 400; i++ {
		tp := topics[rng.Intn(len(topics))]
		switch rng.Intn(8) {
		case 0:
			m = ex(t, m, "tabnew "+tp.ID)
		case 1:
			_ = m.startTopicView(tp, "lesson")
		case 2:
			_ = m.startTopicView(tp, "quiz")
		case 3:
			m = step(t, m, keyStr("L"))
		case 4:
			m = step(t, m, keyStr("H"))
		case 5:
			m = step(t, m, tea.KeyMsg{Type: tea.KeyCtrlW})
			m = step(t, m, keyStr("q"))
		case 6:
			m = ex(t, m, "tabonly")
		case 7:
			m = ex(t, m, "tabprevious")
		}
		m.focus = paneLesson
		if len(m.tabs) == 0 || m.tabIdx < 0 || m.tabIdx >= len(m.tabs) {
			t.Fatalf("op %d: bad tabs %v idx=%d", i, tabIDs(m), m.tabIdx)
		}
		seen := map[string]bool{}
		for _, id := range tabIDs(m) {
			if seen[id] {
				t.Fatalf("op %d: duplicate tab %s in %v", i, id, tabIDs(m))
			}
			seen[id] = true
		}
		if m.currentTopicView == "lesson" && m.tabs[m.tabIdx].topicID != m.currentTopicID {
			t.Fatalf("op %d: current tab %s but lesson %s", i, m.tabs[m.tabIdx].topicID, m.currentTopicID)
		}
		_ = m.View()
	}
}

// A left click on a tab in the lesson header switches to that tab, in both
// the three-pane layout and a narrow one-pane layout.
func TestLessonTabsMouseClick(t *testing.T) {
	for _, width := range []int{120, 70} {
		m := readyModel(t)
		m = step(t, m, tea.WindowSizeMsg{Width: width, Height: 30})
		topics := m.curr.Topics()
		_ = m.startTopicView(topics[0], "lesson")
		m = ex(t, m, "tabnew "+topics[1].Title)
		m = ex(t, m, "tabnew "+topics[2].Title)
		m.focus = paneLesson
		m.layout()

		sl, ok := slotFor(m.slots(), paneLesson)
		if !ok {
			t.Fatalf("width %d: no lesson pane", width)
		}
		prefix, w := m.tabPrefix()
		head, labels := m.tabLayout(prefix, w)
		x := sl.area.x + lipgloss.Width(head) + 1 // inside tab 1
		click := tea.MouseMsg{X: x, Y: sl.area.y, Action: tea.MouseActionPress, Button: tea.MouseButtonLeft}
		m = step(t, m, click)
		if m.tabIdx != 0 || m.currentTopicID != topics[0].ID {
			t.Fatalf("width %d: click on tab 1 gave idx=%d current=%s", width, m.tabIdx, m.currentTopicID)
		}
		// Tab 2 starts right after tab 1's label.
		click.X = sl.area.x + lipgloss.Width(head) + lipgloss.Width(labels[0])
		m = step(t, m, click)
		if m.tabIdx != 1 || m.currentTopicID != topics[1].ID {
			t.Fatalf("width %d: click on tab 2 gave idx=%d", width, m.tabIdx)
		}
		// The label is not a tab: nothing changes.
		click.X = sl.area.x + 1
		m = step(t, m, click)
		if m.tabIdx != 1 {
			t.Fatalf("width %d: click on the label switched tabs to %d", width, m.tabIdx)
		}
		// What tabAt reports matches what tabHeader draws.
		row := m.tabHeader(prefix, w, true)
		if lipgloss.Width(row) != w {
			t.Fatalf("width %d: header is %d cells, want %d", width, lipgloss.Width(row), w)
		}
	}
}
