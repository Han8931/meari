package tui

import (
	"strings"
	"testing"

	tea "github.com/charmbracelet/bubbletea"
)

// grepQuery picks a word the running course's lectures really contain — in at
// least want of them — so the content-search tests don't hang on one wording.
func grepQuery(t *testing.T, m Model, want int) string {
	t.Helper()
	for _, q := range []string{"function", "type", "value", "Go"} {
		hits := 0
		for _, tp := range m.curr.Topics() {
			if strings.Contains(strings.ToLower(lessonBlockText(tp)), strings.ToLower(q)) {
				hits++
			}
		}
		if hits >= want {
			return q
		}
	}
	t.Skipf("no common word in %d of this course's lectures", want)
	return ""
}

// ",fg" searches every lecture in the course, one row per matching line, and
// each row names the line it matched.
func TestLessonGrepSearchesEveryLecture(t *testing.T) {
	m := readyModel(t)
	q := grepQuery(t, m, 2)

	tm, _ := m.openLessonGrep()
	m = tm.(Model)
	if !m.finderMode || !m.finderGrep {
		t.Fatalf("openLessonGrep should open the overlay in content mode (mode=%v grep=%v)", m.finderMode, m.finderGrep)
	}
	if len(m.topicResults) != 0 {
		t.Fatal("an empty query should list nothing — the overlay asks for one")
	}

	tm, _ = m.updateLessonFinder(keyStr(q))
	m = tm.(Model)
	if len(m.topicResults) == 0 {
		t.Fatalf("no lecture line matched %q", q)
	}
	ids := map[string]bool{}
	for _, r := range m.topicResults {
		ids[r.id] = true
		if !strings.Contains(strings.ToLower(r.meta), strings.ToLower(q)) {
			t.Fatalf("row detail should be the matched line, got %q", r.meta)
		}
		if _, rest, ok := strings.Cut(r.meta, ": "); !ok || rest == "" {
			t.Fatalf("row detail should read \"<line>: text\", got %q", r.meta)
		}
	}
	if len(ids) < 2 {
		t.Fatalf("the search should span lectures, hit %d", len(ids))
	}
	if len(m.topicResults) > finderRowLimit {
		t.Fatalf("results should be capped at %d, got %d", finderRowLimit, len(m.topicResults))
	}

	// The title finder is unaffected: it still matches titles, not contents.
	tm, _ = m.openLessonFinder()
	m = tm.(Model)
	if m.finderGrep {
		t.Fatal(",ff should reopen the overlay in title mode")
	}
}

// Enter on a content row opens that lecture with the reader on the matched
// line, and a second row for the same lecture lands on the second match.
func TestLessonGrepJumpsToTheMatch(t *testing.T) {
	m := readyModel(t)
	q := grepQuery(t, m, 1)

	tm, _ := m.openLessonGrep()
	m = tm.(Model)
	tm, _ = m.updateLessonFinder(keyStr(q))
	m = tm.(Model)

	// Two rows from one lecture: its first and second matching lines.
	first, second := -1, -1
	for i, r := range m.topicResults {
		if i > 0 && r.id == m.topicResults[i-1].id {
			first, second = i-1, i
			break
		}
	}
	if second < 0 {
		t.Skipf("no lecture has two lines containing %q", q)
	}

	open := func(row int) Model {
		mm := m
		mm.finderCursor = row
		tm, _ := mm.updateLessonFinder(tea.KeyMsg{Type: tea.KeyEnter})
		return tm.(Model)
	}

	a := open(first)
	if a.finderMode {
		t.Fatal("Enter should close the finder")
	}
	if a.currentTopicID != m.topicResults[first].id {
		t.Fatalf("jumped to %q, want %q", a.currentTopicID, m.topicResults[first].id)
	}
	if !a.lessonSplit() {
		t.Skip("lecture is not in the split pane in this layout")
	}
	if a.lesson.searchQuery != q {
		t.Fatalf("the jump should arm n / N with the query, got %q", a.lesson.searchQuery)
	}
	if line := strings.ToLower(a.lesson.lineText(a.lesson.curLine)); !strings.Contains(line, strings.ToLower(q)) {
		t.Fatalf("cursor should sit on a matching line, got %q", line)
	}
	if len(a.lessonJumps) == 0 {
		t.Fatal("a content jump should record a jumplist entry so ⌃o returns")
	}

	b := open(second)
	if line := strings.ToLower(b.lesson.lineText(b.lesson.curLine)); !strings.Contains(line, strings.ToLower(q)) {
		t.Fatalf("cursor should sit on a matching line, got %q", line)
	}
	if b.lesson.curLine < a.lesson.curLine ||
		b.lesson.curLine == a.lesson.curLine && b.lesson.curCol <= a.lesson.curCol {
		t.Fatalf("the second row should land past the first: (%d,%d) then (%d,%d)",
			a.lesson.curLine, a.lesson.curCol, b.lesson.curLine, b.lesson.curCol)
	}
}

// ",ff" and ",fg" both open from the course tree and from the lecture pane.
func TestFinderChordsFromBothPanes(t *testing.T) {
	m := readyModel(t)
	_ = m.startTopicView(m.curr.Topics()[0], "lesson")

	for _, pane := range []pane{paneSidebar, paneLesson} {
		for _, tc := range []struct {
			key  string
			grep bool
		}{{"f", false}, {"g", true}} {
			mm := m
			mm.focus = pane
			mm = step(t, mm, keyStr(","))
			mm = step(t, mm, keyStr("f"))
			if !mm.pendingFind {
				t.Fatalf("pane %v: \",f\" should arm the finder chord", pane)
			}
			mm = step(t, mm, keyStr(tc.key))
			if !mm.finderMode || mm.finderGrep != tc.grep {
				t.Fatalf("pane %v: \",f%s\" gave mode=%v grep=%v", pane, tc.key, mm.finderMode, mm.finderGrep)
			}
		}

		// An unknown third key drops the chord without opening anything.
		mm := m
		mm.focus = pane
		mm = step(t, mm, keyStr(","))
		mm = step(t, mm, keyStr("f"))
		mm = step(t, mm, keyStr("x"))
		if mm.finderMode || mm.pendingFind {
			t.Fatalf("pane %v: \",fx\" should drop the chord", pane)
		}
	}

	// An armed chord never survives a focus change: the key that follows it
	// belongs to the pane the learner moved to.
	mm := m
	mm.focus = paneLesson
	mm = step(t, mm, keyStr(","))
	mm = step(t, mm, keyStr("f"))
	mm.focus = paneChat
	mm = step(t, mm, keyStr("g"))
	if mm.finderMode || mm.pendingFind {
		t.Fatal("the \",f\" chord should not carry across a focus change")
	}
}
