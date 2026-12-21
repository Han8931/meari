package editor

import (
	"testing"

	"github.com/mattn/go-runewidth"
	"github.com/rivo/uniseg"
)

// Whatever the locale, ambiguous-width characters measure one cell in both
// width libraries, as terminals draw them (see width.go).
func TestAmbiguousWidthIsOneCell(t *testing.T) {
	for _, r := range "—→↑↓·…×éαβΣ≈≥½²" {
		if w, u := runewidth.RuneWidth(r), uniseg.StringWidth(string(r)); w != 1 || u != 1 {
			t.Errorf("%q: runewidth %d, uniseg %d; want 1", r, w, u)
		}
	}
	for _, r := range "가한漢" { // genuinely wide characters stay two cells
		if w := runewidth.RuneWidth(r); w != 2 {
			t.Errorf("%q: runewidth %d, want 2", r, w)
		}
	}
}
