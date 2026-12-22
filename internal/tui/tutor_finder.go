package tui

// tutor_finder.go is the tutor's lecture finder: a full-screen overlay over the
// running course, in two modes. ",ff" fuzzy-matches lecture titles so the
// learner can jump straight to one; ",fg" matches the lecture text instead and
// lists every line that contains the query, across the whole course. It reuses
// the vault finder's fuzzy scorer (fuzzyScore) and visual shape; selecting a
// lecture records a jump so ⌃o returns.

import (
	"sort"
	"strings"

	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"
)

// finderRowLimit caps both modes' result lists; the overlay shows the first
// dozen and counts the rest.
const finderRowLimit = 40

// topicResult is one row of the lecture finder: the topic to open plus its
// display label and dim right-hand detail — the module / progress when matching
// titles, the matched line ("12: …") when matching contents. occ is which match
// within the lecture a content row is, so opening it lands on that one.
type topicResult struct {
	id    string
	title string
	meta  string
	occ   int
}

// openLessonFinder opens the fuzzy lecture finder (",ff") over the current
// course.
func (m Model) openLessonFinder() (tea.Model, tea.Cmd) { return m.openFinderOverlay(false) }

// openLessonGrep opens the same overlay in content-search mode (",fg").
func (m Model) openLessonGrep() (tea.Model, tea.Cmd) { return m.openFinderOverlay(true) }

// openFinderChord runs the second key of the ",f" chord; any other key drops it.
func (m Model) openFinderChord(key string) (tea.Model, tea.Cmd) {
	switch key {
	case "f":
		return m.openLessonFinder()
	case "g":
		return m.openLessonGrep()
	}
	return m, nil
}

// openFinderOverlay opens the finder in either mode, over an empty query.
func (m Model) openFinderOverlay(grep bool) (tea.Model, tea.Cmd) {
	if !m.curriculum || len(m.topicByID) == 0 {
		if grep {
			m.flash("no lectures to search")
		} else {
			m.flash("no lectures to jump to")
		}
		return m, nil
	}
	m.finderMode = true
	m.finderGrep = grep
	m.finderCursor = 0
	m.finderInput.SetValue("")
	m.finderInput.CursorEnd()
	m.refreshLessonFinder()
	return m, m.finderInput.Focus()
}

// updateLessonFinder drives the finder overlay: type to filter, ↑/↓ to move,
// Enter to jump, Esc to close.
func (m Model) updateLessonFinder(msg tea.KeyMsg) (tea.Model, tea.Cmd) {
	switch msg.Type {
	case tea.KeyCtrlC:
		return m, m.quit()
	case tea.KeyEsc:
		m.finderMode = false
		m.finderInput.Blur()
		return m, nil
	case tea.KeyEnter:
		if len(m.topicResults) == 0 {
			return m, nil
		}
		if m.finderCursor < 0 || m.finderCursor >= len(m.topicResults) {
			m.finderCursor = 0
		}
		row := m.topicResults[m.finderCursor]
		q := strings.TrimSpace(m.finderInput.Value())
		grep := m.finderGrep
		m.finderMode = false
		m.finderInput.Blur()
		t, ok := m.topicByID[row.id]
		if !ok {
			return m, nil
		}
		m.recordLessonJump()
		cmd := m.startTopicView(t, "lesson")
		if grep {
			m.jumpToLessonMatch(q, row.occ)
		}
		return m, cmd
	case tea.KeyUp:
		if m.finderCursor > 0 {
			m.finderCursor--
		}
		return m, nil
	case tea.KeyDown:
		if m.finderCursor < len(m.topicResults)-1 {
			m.finderCursor++
		}
		return m, nil
	}
	var cmd tea.Cmd
	m.finderInput, cmd = m.finderInput.Update(msg)
	m.refreshLessonFinder()
	return m, cmd
}

// jumpToLessonMatch puts the reader on the match a ",fg" row pointed at, in the
// lecture startTopicView has just opened: the split lecture pane when there is
// one, the transcript otherwise (where single-pane lectures are read).
func (m *Model) jumpToLessonMatch(q string, occ int) {
	if q == "" {
		return
	}
	r := &m.lesson
	if !m.lessonSplit() {
		r = &m.chat
	}
	r.searchFromTop(q, occ)
	if r.searchMatchCol >= 0 { // silent when the rendered lecture has no match
		m.flash(r.matchStatus())
	}
}

// refreshLessonFinder recomputes the result list for the current query: ranked
// lectures in title mode (course order when the query is empty), matching lines
// in content mode.
func (m *Model) refreshLessonFinder() {
	q := strings.TrimSpace(m.finderInput.Value())
	if m.finderGrep {
		m.topicResults = m.lessonGrepResults(q)
		if m.finderCursor >= len(m.topicResults) {
			m.finderCursor = clampMin(len(m.topicResults)-1, 0)
		}
		return
	}
	type scored struct {
		result topicResult
		score  int
		order  int
	}
	var rows []scored
	i := 0
	for _, mod := range m.curr.Modules {
		for _, t := range mod.Topics {
			meta := mod.Name
			if st := m.deps.Progress.TopicStatus(t.ID); st == "done" {
				meta = "✓ " + meta
			}
			score := 0
			if q != "" {
				var ok bool
				score, ok = fuzzyScore(q, t.Title+" "+mod.Name)
				if !ok {
					i++
					continue
				}
			}
			rows = append(rows, scored{
				result: topicResult{id: t.ID, title: t.Title, meta: meta},
				score:  score,
				order:  i,
			})
			i++
		}
	}
	sort.SliceStable(rows, func(a, b int) bool {
		if rows[a].score != rows[b].score {
			return rows[a].score > rows[b].score
		}
		return rows[a].order < rows[b].order
	})
	out := make([]topicResult, 0, min(len(rows), finderRowLimit))
	for i := 0; i < len(rows) && i < finderRowLimit; i++ {
		out = append(out, rows[i].result)
	}
	m.topicResults = out
	if m.finderCursor >= len(m.topicResults) {
		m.finderCursor = clampMin(len(m.topicResults)-1, 0)
	}
}

// lessonGrepResults lists every lecture line containing q, in course order, as
// one row each ("Lecture title   12: the line"). It matches the lecture exactly
// as the reader shows it — lessonBlockText, title heading included — so the
// line numbers and the per-lecture match count line up with the jump.
func (m Model) lessonGrepResults(q string) []topicResult {
	q = strings.ToLower(strings.TrimSpace(q))
	if q == "" {
		return nil
	}
	var out []topicResult
	for _, mod := range m.curr.Modules {
		for _, t := range mod.Topics {
			occ := 0 // matches so far in this lecture, as the reader counts them
			for i, line := range strings.Split(lessonBlockText(t), "\n") {
				trimmed := strings.TrimSpace(line)
				n := strings.Count(strings.ToLower(trimmed), q)
				if n == 0 {
					continue
				}
				out = append(out, topicResult{
					id:    t.ID,
					title: t.Title,
					meta:  itoa(i+1) + ": " + trimmed,
					occ:   occ,
				})
				occ += n
				if len(out) >= finderRowLimit {
					return out
				}
			}
		}
	}
	return out
}

// lessonFinderView renders the centered finder overlay.
func (m Model) lessonFinderView() string {
	w := clampRange(m.width-10, 40, 92)
	if m.width < 50 {
		w = clampMin(m.width-4, 24)
	}
	inner := clampMin(w-6, 12)
	maxRows := min(len(m.topicResults), 12)

	title, empty := "Jump to lecture", "no matching lectures"
	hint := ",ff · type to filter · enter jump · esc close"
	if m.finderGrep {
		title, empty = "Search lectures", "type to search every lecture"
		hint = ",fg · type to search contents · enter jump · esc close"
		if strings.TrimSpace(m.finderInput.Value()) != "" {
			empty = "no lecture contains that"
		}
	}

	var b strings.Builder
	b.WriteString(titleBar.Render(" " + title + " "))
	b.WriteString("\n\n")
	b.WriteString(m.finderInput.View())
	b.WriteString("\n\n")
	if len(m.topicResults) == 0 {
		b.WriteString(hintStyle.Render(empty))
	} else {
		for i := 0; i < maxRows; i++ {
			r := m.topicResults[i]
			label := r.title
			if r.meta != "" {
				label += "  " + r.meta
			}
			label = truncate(label, inner-2)
			if i == m.finderCursor {
				b.WriteString(selectedRow.Width(inner).Render("▸ " + label))
			} else {
				b.WriteString("  " + label)
			}
			if i < maxRows-1 {
				b.WriteString("\n")
			}
		}
		if len(m.topicResults) > maxRows {
			b.WriteString("\n" + hintStyle.Render("  +"+itoa(len(m.topicResults)-maxRows)+" more"))
		}
	}
	b.WriteString("\n\n")
	b.WriteString(hintStyle.Render(hint))
	return lipgloss.NewStyle().
		Border(lipgloss.RoundedBorder()).
		BorderForeground(paneTitleFocus.GetBackground()).
		Padding(1, 2).
		Width(w).
		Render(b.String())
}
