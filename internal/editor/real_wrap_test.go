package editor

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestRealLessonsWrapMap(t *testing.T) {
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
	for _, f := range files {
		b, _ := os.ReadFile(f)
		for _, w := range []int{40, 80, 130} {
			m := New(string(b), true, nil)
			m.SetSize(w, 20)
			_ = m.View()
			checkWrapMap(t, m, func() string { return f })
		}
	}
}
