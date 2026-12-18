package tui

import (
	"strings"
	"testing"
	"unicode"
)

const drawingDoc = "# Title\n\nSome prose here.\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n> quoted line\n\n```\n+------+\n| box  |\n+------+\nx = 1\n```\n\n```text\n┌────┐\n│ hi │\n└────┘\n```\n\nEnd.\n"

// w/b/e skip table borders, quote bars and diagram edges: every stop is on
// a word that has a letter or digit, and w reaches the end then b the start.
func TestReaderWordsSkipDrawing(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(60, 12)
	c.setLesson(drawingDoc)
	hasAlnum := func() bool {
		r := []rune(c.lineText(c.curLine))
		for i := c.curCol; i < len(r) && !isSpaceRune(r[i]); i++ {
			if unicode.IsLetter(r[i]) || unicode.IsDigit(r[i]) {
				return true
			}
		}
		return false
	}
	var got []string
	for i := 0; i < 40; i++ {
		c, _ = c.Update(fuzzMsg("w"))
		if !hasAlnum() && strings.TrimSpace(c.lineText(c.curLine)) != "End." {
			t.Fatalf("w stopped on drawing: line %d %q col %d", c.curLine, c.lineText(c.curLine), c.curCol)
		}
		got = append(got, strings.Fields(string([]rune(c.lineText(c.curLine))[c.curCol:]))[0])
	}
	if strings.TrimSpace(c.lineText(c.curLine)) != "End." {
		t.Fatalf("w never reached the end: %v", got)
	}
	want := "Some prose here. a b 1 2 quoted line box x 1 hi End."
	if s := strings.Join(got[:14], " "); s != want {
		t.Fatalf("w stops:\n got %s\nwant %s", s, want)
	}
	for i := 0; i < 40; i++ {
		c, _ = c.Update(fuzzMsg("b"))
		if !hasAlnum() {
			t.Fatalf("b stopped on drawing: line %d %q col %d", c.curLine, c.lineText(c.curLine), c.curCol)
		}
	}
	if c.curLine != 0 {
		t.Fatalf("b never reached the top: line %d", c.curLine)
	}
}
