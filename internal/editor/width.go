package editor

import "github.com/mattn/go-runewidth"

// Characters of ambiguous width (—, →, ·, …, ×, é, Greek letters) take one
// cell in terminals by default, and lipgloss, the textarea's wrapping and the
// reader all measure them that way (uniseg). go-runewidth instead counts them
// as two cells whenever the locale is Chinese, Japanese or Korean (e.g.
// LANG=ko_KR.UTF-8), and the textarea's cursor up/down and our cursor columns
// use it. On a Korean system the two measures disagreed on every line holding
// such a character: rows were mapped wrongly, so the wheel left the cursor off
// screen and the next k made the view jump. Measure them as one cell
// everywhere. (Every package that draws text imports this one, and Go runs
// this after go-runewidth's own locale check.)
func init() {
	runewidth.EastAsianWidth = false
	runewidth.DefaultCondition.EastAsianWidth = false
}
