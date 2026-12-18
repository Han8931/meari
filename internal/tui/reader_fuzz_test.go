package tui

import (
	"math/rand"
	"runtime/debug"
	"strings"
	"testing"
	"time"

	tea "github.com/charmbracelet/bubbletea"
)

var fuzzDocs = []string{
	"",
	"\n\n\n",
	"x",
	"# Title\n\nSome text with [[Link|alias]] here.\n\n```go\nfunc f() {\n\treturn\n}\n```\n\n---\n\n- a\n  - b\n\n> quote\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n한국어 문장과 漢字 wide 글자.\n\n## Two\n\nend",
	"```\n```",
	"```\n\n\n```",
	"# Only heading",
	"---",
	"[[",
	"[[a]][[b]]",
	"   \n   \n",
	// Lines that wrap exactly at the pane width (an empty wrap row follows),
	// rows of 2-cell characters, and words wider than the pane.
	strings.Repeat(strings.Repeat("x", 40)+"\n", 3) + strings.Repeat("가", 60) + "\n" + strings.Repeat("ab ", 30) + strings.Repeat("y", 50) + "\n\nend",
	strings.Repeat("한국어 문장입니다 漢字 "+strings.Repeat("z", 90)+"\n", 8),
}

var fuzzKeys = []string{"h", "j", "k", "l", "w", "b", "e", "W", "B", "E", "0", "^", "$", "g", "G", "{", "}",
	"H", "M", "L", "z", "t", ".", "-", "]", "[", "f", "F", "t", "T", ";", ",", "v", "V", "y", "i", "p",
	"n", "N", "d", "O", "a", "c", "1", "5", "9", "0", "x", " ", "한", "|", "esc", "enter",
	"ctrl+e", "ctrl+y", "ctrl+d", "ctrl+u", "ctrl+f", "ctrl+b", "pgdown", "pgup", "home", "end", "up", "down", "left", "right"}

func fuzzMsg(k string) tea.KeyMsg {
	switch k {
	case "esc":
		return tea.KeyMsg{Type: tea.KeyEsc}
	case "enter":
		return tea.KeyMsg{Type: tea.KeyEnter}
	case "ctrl+e":
		return tea.KeyMsg{Type: tea.KeyCtrlE}
	case "ctrl+y":
		return tea.KeyMsg{Type: tea.KeyCtrlY}
	case "ctrl+d":
		return tea.KeyMsg{Type: tea.KeyCtrlD}
	case "ctrl+u":
		return tea.KeyMsg{Type: tea.KeyCtrlU}
	case "ctrl+f":
		return tea.KeyMsg{Type: tea.KeyCtrlF}
	case "ctrl+b":
		return tea.KeyMsg{Type: tea.KeyCtrlB}
	case "pgdown":
		return tea.KeyMsg{Type: tea.KeyPgDown}
	case "pgup":
		return tea.KeyMsg{Type: tea.KeyPgUp}
	case "home":
		return tea.KeyMsg{Type: tea.KeyHome}
	case "end":
		return tea.KeyMsg{Type: tea.KeyEnd}
	case "up":
		return tea.KeyMsg{Type: tea.KeyUp}
	case "down":
		return tea.KeyMsg{Type: tea.KeyDown}
	case "left":
		return tea.KeyMsg{Type: tea.KeyLeft}
	case "right":
		return tea.KeyMsg{Type: tea.KeyRight}
	}
	return tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune(k)}
}

// Random key storms over odd documents and pane sizes must never panic or hang.
func TestReaderKeyFuzz(t *testing.T) {
	copyToClipboard = func(string) error { return nil }
	rng := rand.New(rand.NewSource(1))
	sizes := [][2]int{{1, 1}, {3, 2}, {12, 4}, {40, 10}, {120, 30}}
	for di, doc := range fuzzDocs {
		for _, sz := range sizes {
			for round := 0; round < 8; round++ {
				c := newLessonPane()
				c.focused = true
				c.setSize(sz[0], sz[1])
				c.setLesson(doc)
				var seq []string
				func() {
					defer func() {
						if r := recover(); r != nil {
							t.Fatalf("panic doc#%d size %v after %q: %v\n%s", di, sz, seq, r, debug.Stack())
						}
					}()
					for i := 0; i < 200; i++ {
						k := fuzzKeys[rng.Intn(len(fuzzKeys))]
						seq = append(seq, k)
						start := time.Now()
						c, _ = c.Update(fuzzMsg(k))
						_ = c.view()
						if d := time.Since(start); d > 200*time.Millisecond {
							t.Fatalf("slow key doc#%d size %v after %q: %v", di, sz, seq, d)
						}
						if i%50 == 0 && rng.Intn(2) == 0 {
							c.setSize(sz[0]+rng.Intn(20), sz[1]+rng.Intn(5))
						}
					}
				}()
			}
		}
	}
}

// A huge count must not freeze the app.
func TestReaderHugeCount(t *testing.T) {
	c := newLessonPane()
	c.focused = true
	c.setSize(80, 20)
	c.setLesson(fuzzDocs[3])
	for _, k := range []string{"w", "b", "e", "j", "k", "h", "l", "}", "{", ";", "]", "f"} {
		start := time.Now()
		readerKeys(&c, "9", "9", "9", "9", "9", "9", "9", "9", "9", k)
		if k == "f" || k == "]" {
			readerKeys(&c, k)
		}
		if d := time.Since(start); d > 300*time.Millisecond {
			t.Errorf("999999999%s took %v", k, d)
		}
	}
}

// The same storm through the whole vault app — reading view, editor (Vim
// motions, Visual modes), sidebar — must never panic or hang.
func TestVaultKeyFuzz(t *testing.T) {
	copyToClipboard = func(string) error { return nil }
	keys := append([]string{"tab", "x", "D", "o", "u", "p", "P", "%", "*", "#", "~", "J", "r", "Y", "ctrl+v", "ctrl+r", "ctrl+o", "ctrl+i",
		"wheel", "wheel", "wheel", "wheel", "?"}, fuzzKeys...)
	rng := rand.New(rand.NewSource(7))
	for di, doc := range fuzzDocs {
		for round := 0; round < 6; round++ {
			m := newTestVaultModel(t)
			if _, err := m.svc.SaveNote("N.md", doc); err != nil {
				t.Fatal(err)
			}
			tm, _ := m.Update(vOpenCmd(m.svc, "N.md")())
			m = tm.(VaultModel)
			if round%2 == 0 {
				tm, _ = m.runEx("read")
				m = tm.(VaultModel)
			}
			var seq []string
			func() {
				defer func() {
					if r := recover(); r != nil {
						t.Fatalf("panic doc#%d round %d after %q: %v\n%s", di, round, seq, r, debug.Stack())
					}
				}()
				for i := 0; i < 300; i++ {
					k := keys[rng.Intn(len(keys))]
					seq = append(seq, k)
					if k == "wheel" { // a wheel notch anywhere on screen
						start := time.Now()
						tm, _ = m.Update(wheelMsgAt(rng.Intn(2) == 0, rng.Intn(max(1, m.width)), rng.Intn(max(1, m.height))))
						m = tm.(VaultModel)
						_ = m.View()
						if d := time.Since(start); d > 300*time.Millisecond {
							t.Fatalf("slow wheel doc#%d after %q: %v", di, seq, d)
						}
						continue
					}
					var msg tea.KeyMsg
					switch k {
					case "tab":
						msg = tea.KeyMsg{Type: tea.KeyTab}
					case "ctrl+v":
						msg = tea.KeyMsg{Type: tea.KeyCtrlV}
					case "ctrl+r":
						msg = tea.KeyMsg{Type: tea.KeyCtrlR}
					case "ctrl+o":
						msg = tea.KeyMsg{Type: tea.KeyCtrlO}
					case "ctrl+i":
						msg = tea.KeyMsg{Type: tea.KeyTab}
					default:
						msg = fuzzMsg(k)
					}
					start := time.Now()
					tm, _ = m.Update(msg)
					m = tm.(VaultModel)
					_ = m.View()
					if d := time.Since(start); d > 300*time.Millisecond {
						t.Fatalf("slow key doc#%d after %q: %v", di, seq, d)
					}
				}
			}()
		}
	}
}

// ]] [[ { } v V — with counts, from both ends, and with y — on every odd
// document and pane size: no panic, the cursor stays on a real line, and a
// copy never carries the centering margin or panel ornaments.
func TestReaderBracketBraceVisualEdges(t *testing.T) {
	copyToClipboard = func(string) error { return nil }
	seqs := [][]string{
		{"]", "]"}, {"[", "["}, {"9", "]", "]"}, {"9", "[", "["}, {"G", "]", "]"}, {"G", "[", "["},
		{"}"}, {"{"}, {"9", "}"}, {"9", "{"}, {"G", "}"}, {"G", "{"}, {"9", "9", "9", "9", "}"},
		{"v", "y"}, {"V", "y"}, {"V", "G", "y"}, {"G", "V", "g", "g", "y"}, {"v", "}", "}", "y"},
		{"V", "9", "{", "y"}, {"V", "]", "]", "y"}, {"v", "V", "v", "esc"}, {"V", "v", "V"},
		{"G", "v", "9", "h", "y"}, {"V", "j", "j", "g", "a"}, {"v", "$", "g", "c"},
	}
	for di, doc := range fuzzDocs {
		for _, w := range []int{1, 12, 120} {
			for _, seq := range seqs {
				c := newLessonPane()
				c.focused = true
				c.setSize(w, 10)
				c.setLesson(doc)
				func() {
					defer func() {
						if r := recover(); r != nil {
							t.Fatalf("panic doc#%d w=%d %q: %v\n%s", di, w, seq, r, debug.Stack())
						}
					}()
					readerKeys(&c, seq...)
					_ = c.view()
				}()
				if n := len(c.contentLines); n > 0 && (c.curLine < 0 || c.curLine >= n) {
					t.Errorf("doc#%d w=%d %q: cursor line %d of %d", di, w, seq, c.curLine, n)
				}
				if c.docVisual {
					if text, ok := c.selectionText(); ok {
						if strings.Contains(text, "─") || strings.Contains(text, "━") {
							t.Errorf("doc#%d w=%d %q: selection kept ornaments: %q", di, w, seq, text)
						}
					}
				}
			}
		}
	}
}

func wheelMsgAt(down bool, x, y int) tea.MouseMsg {
	msg := wheelMsg(down)
	msg.X, msg.Y = x, y
	return msg
}
