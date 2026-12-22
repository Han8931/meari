package tui

import (
	"fmt"
	"strings"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"

	"meari/internal/curriculum"
)

// Lesson tabs: several course lectures open at once in the lesson pane, so a
// learner can flip between what they studied. A tab is just a topic id plus
// the reader cursor it was left at; opening a tab goes through startTopicView,
// which already restores each lecture's chat, reading position, and draft.
//
//	sidebar t / T          open the highlighted lesson in a new tab
//	:tabnew <lesson>       the same, by title or id (Tab completes)
//	lesson pane H / L      previous / next tab ({count}L moves that many)
//	⌃w q · :tabclose       close the current tab (the last one stays)
//
// Picking a lesson any other way (Enter, a [[link]], the finder, ⌃o) replaces
// the current tab, or switches to the tab that already holds it. Tabs last for
// the session and belong to one course: switching course starts over.

// lessonTab is one open lecture.
type lessonTab struct {
	topicID   string
	line, col int  // reader cursor when the tab was left
	saved     bool // line/col hold a position to restore
}

// tabIndexOf is the tab holding topic id, or -1.
func (m Model) tabIndexOf(id string) int {
	for i, t := range m.tabs {
		if t.topicID == id {
			return i
		}
	}
	return -1
}

// saveTabCursor stores the reader cursor in the current tab, if the lesson
// pane still holds that tab's lecture.
func (m *Model) saveTabCursor() {
	if m.tabIdx < 0 || m.tabIdx >= len(m.tabs) || m.lessonShownID != m.tabs[m.tabIdx].topicID {
		return
	}
	t := &m.tabs[m.tabIdx]
	t.line, t.col, t.saved = m.lesson.curLine, m.lesson.curCol, true
}

// enterLessonTab points the tab list at lecture id as startTopicView opens it:
// an open tab becomes current, else id takes the current tab's place (or a
// new tab after it, when openInNewTab asked). It returns the tab to restore the
// cursor from.
func (m *Model) enterLessonTab(id string) (lessonTab, bool) {
	newTab := m.newTabPending
	m.newTabPending = false
	m.saveTabCursor()
	if j := m.tabIndexOf(id); j >= 0 {
		m.tabIdx = j
		return m.tabs[j], m.tabs[j].saved
	}
	switch {
	case len(m.tabs) == 0:
		m.tabs, m.tabIdx = []lessonTab{{topicID: id}}, 0
	case newTab:
		m.tabIdx++
		m.tabs = append(m.tabs[:m.tabIdx], append([]lessonTab{{topicID: id}}, m.tabs[m.tabIdx:]...)...)
	default:
		m.tabs[m.tabIdx] = lessonTab{topicID: id}
	}
	return lessonTab{}, false
}

// resetTabs forgets every tab (a new course is loading).
func (m *Model) resetTabs() {
	m.tabs, m.tabIdx, m.newTabPending = nil, 0, false
}

// openInNewTab opens t's lecture in a new tab after the current one, or
// switches to its tab if it is already open.
func (m Model) openInNewTab(t curriculum.Topic) (tea.Model, tea.Cmd) {
	if j := m.tabIndexOf(t.ID); j >= 0 {
		cmd := m.startTopicView(t, "lesson")
		m.flash(fmt.Sprintf("already open in tab %d", j+1))
		return m, cmd
	}
	m.newTabPending = true
	m.recordLessonJump()
	cmd := m.startTopicView(t, "lesson")
	m.flash(fmt.Sprintf("tab %d/%d · %s", m.tabIdx+1, len(m.tabs), t.Title))
	return m, cmd
}

// openSelectedInNewTab is sidebar t / T: the highlighted row's lecture in a
// new tab (a quiz row opens its topic's lecture).
func (m Model) openSelectedInNewTab() (tea.Model, tea.Cmd) {
	it, ok := m.sidebar.selected()
	if !ok || !m.curriculum {
		return m, nil
	}
	t, ok := m.topicByID[topicIDFromSidebar(it.id)]
	if !ok {
		return m, nil
	}
	return m.openInNewTab(t)
}

// cmdTabNew is ":tabnew <lesson>".
func (m Model) cmdTabNew(arg string) (tea.Model, tea.Cmd) {
	if !m.curriculum {
		m.flash("open a course first — tabs hold course lessons")
		return m, nil
	}
	arg = strings.TrimSpace(arg)
	if arg == "" {
		m.flash("usage: :tabnew <lesson> (Tab completes the title)")
		return m, nil
	}
	t, err := m.findLesson(arg)
	if err != nil {
		m.flash(err.Error())
		return m, nil
	}
	return m.openInNewTab(t)
}

// findLesson resolves a typed lesson name: an exact title or id first, then
// the one title containing it.
func (m Model) findLesson(name string) (curriculum.Topic, error) {
	if id, ok := resolveTopicLink(name, m.topicByID); ok {
		return m.topicByID[id], nil
	}
	low := strings.ToLower(name)
	var hits []curriculum.Topic
	for _, t := range m.curr.Topics() {
		if strings.Contains(strings.ToLower(t.Title), low) {
			hits = append(hits, t)
		}
	}
	switch len(hits) {
	case 1:
		return hits[0], nil
	case 0:
		return curriculum.Topic{}, fmt.Errorf("no lesson matching %q", name)
	}
	return curriculum.Topic{}, fmt.Errorf("%d lessons match %q — type more of the title (Tab completes)", len(hits), name)
}

// tabArgCandidates completes ":tabnew " against the course's lesson titles.
func (m Model) tabArgCandidates(input string) []string {
	verb, _, ok := strings.Cut(input, " ")
	if !ok || (verb != "tabnew" && verb != "tabe" && verb != "tabedit") || !m.curriculum {
		return nil
	}
	var out []string
	for _, t := range m.curr.Topics() {
		out = append(out, verb+" "+t.Title)
	}
	return out
}

// tabsShowing reports whether tab commands apply right now: a course lecture
// is the open view.
func (m Model) tabsShowing() bool {
	return m.curriculum && m.currentTopicView == "lesson" && len(m.tabs) > 0
}

// switchTab moves n tabs along (negative: left), wrapping like Vim's gt/gT.
func (m Model) switchTab(n int) (tea.Model, tea.Cmd) {
	if !m.tabsShowing() || len(m.tabs) < 2 {
		m.flash("only one tab — t on a lesson in the course tree opens another")
		return m, nil
	}
	i := ((m.tabIdx+n)%len(m.tabs) + len(m.tabs)) % len(m.tabs)
	return m.gotoTab(i)
}

// gotoTab makes tab i current.
func (m Model) gotoTab(i int) (tea.Model, tea.Cmd) {
	t, ok := m.topicByID[m.tabs[i].topicID]
	if !ok {
		m.flash("that lecture is no longer available")
		return m, nil
	}
	m.saveTabCursor()
	m.tabIdx = i // so startTopicView finds the tab already current
	return m, m.startTopicView(t, "lesson")
}

// closeTab is ⌃w q / :tabclose: drop the current tab and show its right
// neighbour (the left one when it was last).
func (m Model) closeTab() (tea.Model, tea.Cmd) {
	if !m.tabsShowing() {
		m.flash("no lesson tab is open here")
		return m, nil
	}
	if len(m.tabs) < 2 {
		m.flash("the last tab stays open")
		return m, nil
	}
	m.tabs = append(m.tabs[:m.tabIdx], m.tabs[m.tabIdx+1:]...)
	i := min(m.tabIdx, len(m.tabs)-1)
	m.tabIdx = i
	t, ok := m.topicByID[m.tabs[i].topicID]
	if !ok {
		return m, nil
	}
	return m, m.startTopicView(t, "lesson") // saves the closed lecture's reading spot
}

// cmdTabOnly is ":tabonly": close every tab but the current one.
func (m Model) cmdTabOnly() (tea.Model, tea.Cmd) {
	if !m.tabsShowing() {
		m.flash("no lesson tab is open here")
		return m, nil
	}
	m.saveTabCursor()
	m.tabs, m.tabIdx = []lessonTab{m.tabs[m.tabIdx]}, 0
	return m, nil
}

// tabLayout fits the tab labels into a w-cell header after prefix: " 1 Title "
// each, every title shortened evenly until they fit. It returns the label cell
// ("  LESSON  ") and the tab labels; tabHeader draws them and tabAt hit-tests
// them, so a click always lands on what is drawn.
func (m Model) tabLayout(prefix string, w int) (string, []string) {
	titles := make([]string, len(m.tabs))
	longest := 0
	for i, t := range m.tabs {
		titles[i] = t.topicID
		if tp, ok := m.topicByID[t.topicID]; ok && tp.Title != "" {
			titles[i] = tp.Title
		}
		longest = max(longest, len([]rune(titles[i])))
	}
	labels := func(maxRunes int) []string {
		out := make([]string, len(titles))
		for i, title := range titles {
			r := []rune(title)
			if len(r) > maxRunes {
				r = append(r[:max(1, maxRunes-1)], '…')
			}
			out[i] = fmt.Sprintf(" %d %s ", i+1, string(r))
		}
		return out
	}
	head := " " + prefix + "  "
	width := func(ls []string) int {
		n := lipgloss.Width(head)
		for _, l := range ls {
			n += lipgloss.Width(l)
		}
		return n
	}
	ls := labels(longest)
	for n := longest - 1; n >= 4 && width(ls) > w; n-- {
		ls = labels(n)
	}
	return head, ls
}

// tabHeader is the lesson pane's header row when more than one tab is open,
// w cells wide: the label (prefix), then every tab. Only the current tab is
// filled with the accent colour; the label turns accent-coloured text when the
// pane has focus, so it never competes with the current tab.
func (m Model) tabHeader(prefix string, w int, focused bool) string {
	head, ls := m.tabLayout(prefix, w)
	idle := sectionTabIdle
	labelSt := idle
	if focused {
		labelSt = idle.Bold(true).Foreground(paneTitleFocus.GetBackground())
	}
	var b strings.Builder
	b.WriteString(labelSt.Render(head))
	for i, l := range ls {
		if i == m.tabIdx {
			b.WriteString(sectionTabActive.Render(l))
		} else {
			b.WriteString(idle.Render(l))
		}
	}
	row := b.String()
	if pad := w - lipgloss.Width(row); pad > 0 {
		row += idle.Render(strings.Repeat(" ", pad))
	}
	return lipgloss.NewStyle().MaxWidth(w).Render(row) // still too wide: clip the tail
}

// tabAt is the tab drawn at cell x of the header (x counted from the header's
// left edge), or -1 for the label or empty space.
func (m Model) tabAt(prefix string, w, x int) int {
	head, ls := m.tabLayout(prefix, w)
	at := lipgloss.Width(head)
	for i, l := range ls {
		lw := lipgloss.Width(l)
		if x >= at && x < at+lw && x < w {
			return i
		}
		at += lw
	}
	return -1
}

// clickTab handles a left click on the lesson header at screen (x, y): a click
// on a tab switches to it. ok is false when the click wasn't on a tab.
func (m Model) clickTab(x, y int) (tea.Model, tea.Cmd, bool) {
	if !m.showTabStrip() || !m.tabsShowing() {
		return m, nil, false
	}
	sl, found := slotFor(m.slots(), paneLesson)
	if !found || y != sl.area.y {
		return m, nil, false
	}
	prefix, w := m.tabPrefix()
	i := m.tabAt(prefix, w, x-sl.area.x)
	if i < 0 {
		return m, nil, false
	}
	m.setFocus(paneLesson)
	if i == m.tabIdx {
		return m, nil, true
	}
	tm, cmd := m.gotoTab(i)
	return tm, cmd, true
}

// tabPrefix is the label in front of the tabs and the header width: the
// pane name, or in a one-pane layout the pane switcher (tree ▌LESSON chat).
func (m Model) tabPrefix() (string, int) {
	if m.solo() {
		ps := m.visiblePanes()
		names := make([]string, len(ps))
		active := 0
		for i, p := range ps {
			names[i] = shortPaneName(p)
			if p == m.focus {
				active = i
			}
		}
		return paneTabs(names, active), m.width
	}
	return "LESSON", m.lessonW + paneGutter
}

// showTabStrip reports whether the lesson header shows the tabs: more than
// one is open and the pane shows the lecture, not its source editor.
func (m Model) showTabStrip() bool { return len(m.tabs) > 1 && !m.lessonEditing }
