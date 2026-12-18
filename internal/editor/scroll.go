package editor

// scroll.go works around Bubbles textarea behaviours that made the editor
// look frozen ("stops scrolling"):
//
//  1. CursorDown can't leave a soft-wrapped line whose wrapped text ends
//     exactly at the content width. The textarea then adds an empty row after
//     it, and CursorDown keeps landing back on the row the cursor is on. So j
//     stalled there, and moveTo (w/b/e, {/}, search, clicks) spun its
//     100000-step guard loop: a visible freeze on a slow machine.
//  2. With a sticky column wider than a row of 2-cell characters (Korean,
//     CJK) — e.g. after $ — CursorUp runs back onto the row it started from
//     (k stuck) and CursorDown overshoots a row.
//  3. The mouse wheel scrolled the textarea's private viewport, then its
//     Update immediately ran repositionView, which snapped the view back to the
//     cursor. It could also scroll into the blank padding rows that View()
//     adds after the buffer.
//  4. The textarea scrolls only to reveal the cursor, and only inside Update:
//     a direct cursor move, or an edit that grows or shrinks the buffer, could
//     leave the cursor off screen or the view past the end.
//
// cursorDown/cursorUp (and taKey for keys) fix (1) and (2); place moves by
// whole lines, which neither affects. Wheel scrolling (3) is done by moving
// the cursor: the view is pushed by first putting the cursor on the far edge of
// the new window, and the cursor then settles inside it, using the editor's own
// wrap map (visualLayout), which mirrors the textarea's rows. Update ends every
// key with follow/reposition and fitView for (4).
//
// The stress tests in scroll_fuzz_test.go check all of this on random
// documents, sizes and key/wheel sequences.

import (
	"reflect"
	"strings"

	tea "github.com/charmbracelet/bubbletea"
)

// wheelLines is how many rows one wheel notch scrolls.
const wheelLines = 3

// visualRow identifies the screen row the cursor is on: the logical line and
// which of its soft-wrapped rows.
func (m Model) visualRow() (line, rowOffset int) {
	return m.ta.Line(), m.ta.LineInfo().RowOffset
}

// cursorDown moves the cursor down one screen row, working around the
// textarea's CursorDown (see fixDown). It reports whether the cursor moved.
func (m *Model) cursorDown() bool {
	line, off := m.visualRow()
	m.ta.CursorDown()
	return m.fixDown(line, off)
}

// cursorUp moves the cursor up one screen row, working around the textarea's
// CursorUp (see fixUp). It reports whether the cursor moved.
func (m *Model) cursorUp() bool {
	line, off := m.visualRow()
	m.ta.CursorUp()
	return m.fixUp(line, off)
}

// fixDown corrects a textarea move down from screen row (line, off):
//   - Stuck in place: the row before the empty row that follows a line wrapped
//     exactly at the width, or a wide-character row the sticky column overshoots.
//     Step to the next real row (the next line, past an empty wrap row).
//   - Two rows down: a sticky column wider than a row of wide characters runs
//     onto the following row. Step back to the end of the row in between.
//
// It reports whether the cursor ended on a lower row.
func (m *Model) fixDown(line, off int) bool {
	l, o := m.visualRow()
	switch {
	case l == line && o == off:
		li := m.ta.LineInfo()
		if o+1 < li.Height {
			col := li.StartColumn + li.ColumnOffset
			next := li.StartColumn + li.Width // the next row's first column
			m.ta.SetCursor(next)
			// A real row starts on a character of the line; the empty wrap
			// row starts at the line's end (the textarea pads it with a
			// space, so its width alone doesn't tell).
			if nl, no := m.visualRow(); nl == line && no == off+1 && next < m.lineLen(line) {
				return true
			}
			m.ta.SetCursor(col)
		}
		if line >= m.ta.LineCount()-1 {
			return false // last row of the buffer
		}
		// From the line's end LineInfo reports its last row, so CursorDown
		// moves on to the next line.
		m.ta.CursorEnd()
		m.ta.CursorDown()
		return m.ta.Line() > line
	case l == line && o > off+1:
		m.ta.SetCursor(m.ta.LineInfo().StartColumn - 1)
	}
	return true
}

// lineLen is the length in runes of logical line i.
func (m Model) lineLen(i int) int {
	lines := strings.Split(m.ta.Value(), "\n")
	if i < 0 || i >= len(lines) {
		return 0
	}
	return len([]rune(lines[i]))
}

// fixUp corrects a textarea move up from screen row (line, off): a sticky
// column wider than the row above (wide characters) runs back onto the row it
// started from, so the cursor never leaves. Step to the end of the row above.
// It reports whether the cursor ended on a higher row.
func (m *Model) fixUp(line, off int) bool {
	l, o := m.visualRow()
	if l != line || o != off {
		return true
	}
	if off == 0 {
		return false // first row of the buffer
	}
	m.ta.SetCursor(m.ta.LineInfo().StartColumn - 1)
	l, o = m.visualRow()
	return l != line || o != off
}

// follow makes the textarea scroll its viewport so the cursor is visible. The
// textarea does this only inside Update, so a no-op message is sent.
func (m *Model) follow() {
	m.ta, _ = m.ta.Update(repositionMsg{})
	m.noteFollowed()
}

// noteFollowed records where the cursor was when the textarea last scrolled
// to it (every textarea Update does), so followIfMoved can skip the work.
func (m *Model) noteFollowed() {
	r, c := m.cursorPos()
	m.followedAt = [2]int{r, c}
}

// followIfMoved is follow, skipped when the textarea already scrolled to the
// cursor where it now is: each follow re-wraps the whole buffer.
func (m *Model) followIfMoved() {
	if r, c := m.cursorPos(); m.followedAt != [2]int{r, c} {
		m.follow()
	}
}

// reposition is follow for the end of a key: the textarea's viewport learns
// the buffer's length only when drawn, so it is drawn first; otherwise, after
// an edit grows the buffer (undo, paste), the scroll stops at the old length
// and leaves the cursor below the window. Drawing costs a full render, so
// this runs once per key, not on every cursor move.
func (m *Model) reposition() {
	_ = m.ta.View()
	m.follow()
}

// taYOffset reads the textarea's viewport offset (its first visible row). The
// textarea doesn't expose it, so it's read with reflection; ok is false if a
// Bubbles upgrade renames the field (TestTextareaYOffsetReadable catches that).
func (m Model) taYOffset() (int, bool) {
	v := reflect.ValueOf(m.ta).FieldByName("viewport")
	if !v.IsValid() || v.Kind() != reflect.Pointer || v.IsNil() {
		return 0, false
	}
	y := v.Elem().FieldByName("YOffset")
	if !y.IsValid() || !y.CanInt() {
		return 0, false
	}
	return int(y.Int()), true
}

// wheel scrolls the view n rows (negative = up) and keeps the cursor on the
// same screen row when it can, otherwise on the nearest visible row. Nothing
// moves past the last line of the buffer.
func (m *Model) wheel(n int) {
	if n == 0 || m.mode == modeCommand {
		return
	}
	segs, cur := m.visualLayout()
	if len(segs) == 0 {
		return
	}
	h := m.visualHeight()
	top, ok := m.taYOffset()
	if !ok {
		m.syncVisualTop()
		top = m.visualTop
	}
	maxTop := lastTop(segs, h)
	top = clampInt(top, 0, max(maxTop, top))
	newTop := clampInt(top+n, 0, maxTop)
	if n > 0 && newTop < top {
		return // already showing the final empty row: nothing further down
	}
	// The view is pushed by putting the cursor on the window's edge row, but
	// the cursor can't rest on the empty row after a line wrapped exactly at
	// the width. Such rows never touch, so one row further (or, at the end
	// of the buffer, one row less) always has a usable edge.
	edge := func(t int) int {
		if t > top {
			return min(t+h-1, len(segs)-1)
		}
		return t
	}
	for k := 0; k < 2 && newTop != top && isWrapPad(segs[edge(newTop)]); k++ {
		switch {
		case newTop > top && newTop < maxTop:
			newTop++
		case newTop < top && newTop > 0:
			newTop--
		case newTop > top:
			newTop--
		default:
			newTop++
		}
	}
	if newTop == top {
		return
	}
	_, col := m.cursorPos()
	cell := col - segs[cur].start // column within the screen row
	bot := min(newTop+h-1, len(segs)-1)
	target := clampInt(cur, newTop, bot)
	// The empty row after a line that wraps exactly at the width holds no
	// character for the cursor; take the neighbouring row inside the window.
	for step := 1; isWrapPad(segs[target]); {
		if target+step < newTop || target+step > bot {
			step = -step
		}
		target += step
		if target < newTop || target > bot {
			target = clampInt(cur, newTop, bot)
			break
		}
	}

	// Push the textarea's viewport: with the cursor on the new window's far
	// edge, its minimal scroll lands exactly on newTop.
	m.placeSeg(segs, edge(newTop), 0)
	m.follow()
	// The target is inside the window just scrolled to: no further scroll.
	m.placeSeg(segs, target, cell)
	m.noteFollowed()
	if m.mode == modeVisual {
		m.visualTop = newTop
		m.scrollVisual()
	}
}

// lastTop is the furthest the wheel scrolls: the last row at the bottom of
// the window, not counting a final empty wrap row, which holds nothing.
func lastTop(segs []vseg, h int) int {
	rows := len(segs)
	if rows > 1 && isWrapPad(segs[rows-1]) {
		rows--
	}
	return max(0, rows-h)
}

// isWrapPad reports whether s is the empty row the textarea adds after a
// line whose wrapped text ends exactly at the content width.
func isWrapPad(s vseg) bool { return !s.first && s.start == s.end }

// placeSeg puts the cursor on screen row i of segs, cell columns in (kept on
// that row: a non-final row's end is the next row's start), without scrolling.
func (m *Model) placeSeg(segs []vseg, i, cell int) {
	s := segs[i]
	end := s.end
	if i+1 < len(segs) && segs[i+1].lineIdx == s.lineIdx && end > s.start {
		end--
	}
	m.place(s.lineIdx, clampInt(s.start+cell, s.start, end))
	if m.vim && m.mode == modeNormal {
		m.clampCharwise()
	}
}

// wheelMsg handles a mouse event; it reports whether it was a wheel scroll.
func (m *Model) wheelMsg(msg tea.MouseMsg) bool {
	if !tea.MouseEvent(msg).IsWheel() {
		return false
	}
	switch msg.Button {
	case tea.MouseButtonWheelDown:
		m.wheel(wheelLines)
	case tea.MouseButtonWheelUp:
		m.wheel(-wheelLines)
	}
	return true
}

func clampInt(v, lo, hi int) int {
	if v < lo {
		return lo
	}
	if v > hi {
		return hi
	}
	return v
}

// taKey forwards a key to the textarea, then corrects an up/down move the
// textarea got wrong (see fixDown, fixUp).
func (m *Model) taKey(msg tea.KeyMsg) tea.Cmd {
	k := msg.String()
	down := msg.Type == tea.KeyDown || k == "ctrl+n"
	up := msg.Type == tea.KeyUp || k == "ctrl+p"
	line, off := m.visualRow()
	var cmd tea.Cmd
	m.ta, cmd = m.ta.Update(msg)
	if down || up {
		before := m.ta.LineInfo().StartColumn + m.ta.LineInfo().ColumnOffset
		l := m.ta.Line()
		if down {
			m.fixDown(line, off)
		} else {
			m.fixUp(line, off)
		}
		if l != m.ta.Line() || before != m.ta.LineInfo().StartColumn+m.ta.LineInfo().ColumnOffset {
			m.follow()
			return cmd
		}
	}
	m.noteFollowed()
	return cmd
}

// page is ⌃D/⌃U (half a page) and ⌃F/⌃B, PgDn/PgUp (a page), Vim-style: the
// view and the cursor move together; once the view can't scroll further the
// cursor carries on, so repeating always reaches the first or last line.
func (m *Model) page(n int) {
	before, _ := m.taYOffset()
	m.wheel(n)
	after, _ := m.taYOffset()
	// Only finish what the view couldn't do; when it scrolled a row further
	// (past an empty wrap row), never move back against the key's direction.
	rest := n - (after - before)
	for ; n > 0 && rest > 0 && m.cursorDown(); rest-- {
	}
	for ; n < 0 && rest < 0 && m.cursorUp(); rest++ {
	}
	if m.vim && m.mode == modeNormal {
		m.clampCharwise()
	}
	m.follow()
	if m.mode == modeVisual {
		m.scrollVisual()
	}
}

// pageKey runs a paging key; it reports whether key was one.
func (m *Model) pageKey(key string) bool {
	h := max(1, m.visualHeight())
	switch key {
	case "ctrl+d":
		m.page(max(1, h/2))
	case "ctrl+u":
		m.page(-max(1, h/2))
	case "ctrl+f", "pgdown":
		m.page(max(1, h-2))
	case "ctrl+b", "pgup":
		m.page(-max(1, h-2))
	default:
		return false
	}
	return true
}

// fitView pulls the view back when it shows blank rows past the end of the
// buffer, e.g. after deleting lines near the end: the textarea only ever
// scrolls to reveal the cursor, never to fill the window. Putting the cursor
// on the last top row the window may have scrolls it up; the cursor then
// returns to where it was, which is still inside the window.
func (m *Model) fitView() {
	top, ok := m.taYOffset()
	if !ok || top == 0 || m.mode == modeCommand {
		return
	}
	segs, _ := m.visualLayout()
	maxTop := max(0, len(segs)-m.visualHeight())
	if top <= maxTop {
		return
	}
	row, col := m.cursorPos()
	m.placeSeg(segs, maxTop, 0)
	m.follow()
	m.place(row, col) // still inside the window: no further scroll
	m.noteFollowed()
}
