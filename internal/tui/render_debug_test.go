package tui

import (
	"fmt"
	"regexp"
	"testing"

	tea "github.com/charmbracelet/bubbletea"

	"meari/internal/curriculum"
	"meari/internal/tutor"
)

var ansiRE = regexp.MustCompile("\x1b\\[[0-9;]*[A-Za-z]")

func TestRenderFrameInspection(t *testing.T) {
	m := newModel(testDeps(t))
	m = step(t, m, tea.WindowSizeMsg{Width: 100, Height: 26})
	m.phase = phaseReady
	_ = m.loadChallenge(tutor.Challenge{
		ID:   "x",
		Lang: "go",
		Prompt: "Write SumTo(n int) int returning 1 + 2 + ... + n computed with a for " +
			"loop (return 0 when n < 1). This is a deliberately long prompt to force wrapping.",
		StarterCode: "func SumTo(n int) int {\n\treturn 0\n}\n",
	})
	view := ansiRE.ReplaceAllString(m.View(), "")
	fmt.Println("=== FRAME 100x26 ===")
	fmt.Println(view)
	fmt.Println("=== line count:", len(splitLines(view)), "===")
}

func splitLines(s string) []string {
	var out []string
	cur := ""
	for _, r := range s {
		if r == '\n' {
			out = append(out, cur)
			cur = ""
		} else {
			cur += string(r)
		}
	}
	return append(out, cur)
}

func TestRenderCurriculumAndHorizontal(t *testing.T) {
	// Curriculum topic at a narrow 80x24.
	m := newModel(testDeps(t))
	m = step(t, m, tea.WindowSizeMsg{Width: 80, Height: 24})
	m.phase = phaseReady
	_ = m.loadCurriculum("go", "beginner", "")
	view := ansiRE.ReplaceAllString(m.View(), "")
	fmt.Println("=== CURRICULUM 80x24 ===")
	fmt.Println(view)
	fmt.Println("=== line count:", len(splitLines(view)), "===")

	// Horizontal layout.
	m2 := newModel(testDeps(t))
	m2.horizontal = true
	m2 = step(t, m2, tea.WindowSizeMsg{Width: 80, Height: 24})
	m2.phase = phaseReady
	_ = m2.loadCurriculum("go", "beginner", "")
	view2 := ansiRE.ReplaceAllString(m2.View(), "")
	fmt.Println("=== HORIZONTAL 80x24 ===")
	fmt.Println(view2)
	fmt.Println("=== line count:", len(splitLines(view2)), "===")
}

func TestRenderWithoutLineNumbers(t *testing.T) {
	d := testDeps(t)
	off := false
	d.Cfg.Editor.LineNumbers = &off
	m := newModel(d)
	m = step(t, m, tea.WindowSizeMsg{Width: 80, Height: 18})
	m.phase = phaseReady
	_ = m.loadCurriculum("go", "beginner", "")
	view := ansiRE.ReplaceAllString(m.View(), "")
	fmt.Println("=== NO LINE NUMBERS 80x18 ===")
	fmt.Println(view)
}

// TestRenderVaultFrames prints the vault shell at the three layout widths
// (run with -v to eyeball the chrome; it asserts only the frame size).
func TestRenderVaultFrames(t *testing.T) {
	for _, sz := range [][2]int{{80, 20}, {110, 20}, {150, 20}} {
		m := newTestVaultModel(t)
		if m.sidebarCollapsed {
			tm, _ := m.runEx("fold")
			m = tm.(VaultModel)
		}
		opened := vSaveOpenCmd(m.svc, "math/Derivatives.md",
			"# Derivatives\n\nA derivative measures how a function changes.\n\nSee [[Limits]] first.\n")().(vOpenedMsg)
		tm, _ := m.Update(opened)
		m = tm.(VaultModel)
		tm, _ = m.Update(tea.WindowSizeMsg{Width: sz[0], Height: sz[1]})
		m = tm.(VaultModel)
		view := ansiRE.ReplaceAllString(m.View(), "")
		fmt.Printf("=== VAULT %dx%d ===\n%s\n", sz[0], sz[1], view)
		if n := len(splitLines(view)); n != sz[1] {
			t.Fatalf("%dx%d frame has %d lines", sz[0], sz[1], n)
		}
	}
}

// TestRenderCourseFrames prints a lesson row and a quiz row of the built-in
// Go course at a normal and a wide terminal (run with -v to eyeball them).
func TestRenderCourseFrames(t *testing.T) {
	for _, w := range []int{120, 160} {
		m := readyModel(t)
		m = step(t, m, tea.WindowSizeMsg{Width: w, Height: 22})
		lesson := "# Variables\n\nGo declares variables with `var` or the short form `:=`.\n\n```go\nx := 42\n```\n"
		topic := curriculum.Topic{ID: "synthetic", Title: "Variables", Lesson: lesson}
		m.topicByID[topic.ID] = topic
		_ = m.startTopic(topic)
		view := ansiRE.ReplaceAllString(m.View(), "")
		fmt.Printf("=== LESSON %dx22 ===\n%s\n", w, view)
		if n := len(splitLines(view)); n != 22 {
			t.Fatalf("%d-wide lesson frame has %d lines", w, n)
		}
	}
}
