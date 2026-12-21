package tui

// Real-content check: every course lesson under meari-course/ (when present)
// in the lesson reader, at several pane sizes: scroll down in various ways,
// then hold k — every press keeps the cursor on screen, and k reaches the top.

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestRealLessonsHoldK(t *testing.T) {
	if os.Getenv("MEARI_REAL_LESSONS") == "" {
		t.Skip("set MEARI_REAL_LESSONS=1 to run every course lesson (slow)")
	}
	var files []string
	_ = filepath.Walk("../../meari-course", func(p string, info os.FileInfo, err error) error {
		if err == nil && strings.HasSuffix(p, ".md") {
			files = append(files, p)
		}
		return nil
	})
	if len(files) == 0 {
		t.Skip("no meari-course/ here")
	}
	sizes := [][2]int{{40, 10}, {60, 20}, {80, 24}, {100, 35}, {130, 50}}
	downs := [][]string{{"G"}, {"ctrl+f"}, {"wheeldown"}, {"}"}, {"j"}, {"w"}}
	for _, f := range files {
		b, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		for _, sz := range sizes {
			for _, d := range downs {
				c := newLessonPane()
				c.focused = true
				c.setSize(sz[0], sz[1])
				c.setLesson(string(b))
				ctx := func() string { return f + " " + strings.Join(d, ",") + " size " + itoa(sz[0]) + "x" + itoa(sz[1]) }
				for i := 0; i < 3000 && c.vp.YOffset < readerMaxTop(c); i++ {
					c = readerSend(c, d[0], nil)
				}
				// Some down-moves (wheel) leave the cursor mid-screen; then hold k.
				prevLine, prevTop := c.curLine, c.vp.YOffset
				first := 0
				for first < len(c.contentLines)-1 && c.isDecor(first) {
					first++
				}
				for i := 0; i < 5000 && (c.curLine > first || c.vp.YOffset > 0); i++ {
					c, _ = c.Update(fuzzMsg("k"))
					readerCheck(t, c, ctx)
					if c.curLine == prevLine && c.vp.YOffset == prevTop {
						t.Fatalf("k did nothing at line %d %q (top %d): %s", c.curLine, c.lineText(c.curLine), c.vp.YOffset, ctx())
					}
					if c.vp.YOffset > prevTop {
						t.Fatalf("k scrolled the view down %d -> %d: %s", prevTop, c.vp.YOffset, ctx())
					}
					prevLine, prevTop = c.curLine, c.vp.YOffset
				}
			}
		}
	}
}
