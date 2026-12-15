package vault

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

// List reuses parsed notes, but still sees edits, new files, and deletions, and
// a caller mutating a returned note can't corrupt the cache.
func TestListCache(t *testing.T) {
	dir := t.TempDir()
	v, err := Open(dir)
	if err != nil {
		t.Fatal(err)
	}
	write := func(name, body string, age time.Duration) {
		p := filepath.Join(dir, name)
		if err := os.WriteFile(p, []byte(body), 0o644); err != nil {
			t.Fatal(err)
		}
		old := time.Now().Add(-age)
		_ = os.Chtimes(p, old, old)
	}
	write("a.md", "---\ntags: [x]\n---\n# A\n\nalpha", time.Hour)
	write("b.md", "# B\n\nbeta", time.Hour)

	first, err := v.List()
	if err != nil || len(first) != 2 {
		t.Fatalf("list: %v %d", err, len(first))
	}
	first[0].Tags[0] = "mutated" // must not leak into the cache
	first[0].Body = "mutated"

	again, _ := v.List()
	if again[0].Tags[0] != "x" || again[0].Body == "mutated" {
		t.Fatalf("cache was mutated through a returned note: %+v", again[0])
	}

	// An edit with a new mtime is re-read; a deleted file drops out.
	write("a.md", "# A\n\nalpha edited", time.Minute)
	_ = os.Remove(filepath.Join(dir, "b.md"))
	write("c.md", "# C", time.Hour)
	got, _ := v.List()
	if len(got) != 2 || !strings.HasSuffix(got[0].Body, "alpha edited") || got[1].RelPath != "c.md" {
		t.Fatalf("after edits: %+v", got)
	}

	// A same-size edit with the SAME mtime is still seen while the file is
	// fresh (whole-second mtime file systems).
	write("c.md", "# D", 0)
	got, _ = v.List()
	if got[1].Title != "D" {
		t.Fatalf("fresh same-size edit missed: title %q", got[1].Title)
	}
}
