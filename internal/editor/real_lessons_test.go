package editor

// Real-content check: every course lesson under meari-course/ (when present)
// in the Vim editor at several sizes: go to the end in various ways, then hold
// k — every press keeps the cursor on screen and moves it, up to line 0.

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestRealLessonsEditorHoldK(t *testing.T) {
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
	sizes := [][2]int{{40, 10}, {80, 24}, {130, 50}}
	downs := []string{"G", "$G", "wheeldown"}
	for fi, f := range files {
		b, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		for si, sz := range sizes {
			for _, down := range []string{downs[(fi+si)%len(downs)]} {
				m := New(string(b), true, nil)
				m.SetLanguage("markdown")
				m.SetSize(sz[0], sz[1])
				_ = m.View()
				ctx := func() string { return f + " " + down + " size " + itoa(sz[0]) + "x" + itoa(sz[1]) }
				if down == "wheeldown" {
					segs, _ := m.visualLayout()
					for i := 0; i < len(segs)/3+2; i++ {
						m = render(m, wheelDown())
					}
				} else {
					m = render(m, edMsgs(down)...)
				}
				screenCheck(t, m, ctx)
				for i := 0; i < 20000 && m.ta.Line() > 0; i++ {
					r, c := m.cursorPos()
					m = render(m, key("k"))
					screenCheck(t, m, ctx)
					if r2, c2 := m.cursorPos(); r2 == r && c2 == c {
						t.Fatalf("k did nothing at (%d,%d) %q: %s", r, c, strings.Split(m.Value(), "\n")[r], ctx())
					}
				}
				if m.ta.Line() != 0 {
					t.Fatalf("k never reached the top: %s", ctx())
				}
			}
		}
	}
}

func itoa(n int) string { return strings.TrimSpace(strings.Repeat(" ", 0) + fmtInt(n)) }

func fmtInt(n int) string {
	if n == 0 {
		return "0"
	}
	s := ""
	for ; n > 0; n /= 10 {
		s = string(rune('0'+n%10)) + s
	}
	return s
}
