package editor

import (
	"math/rand"
	"strings"
	"testing"
)

// A long note: the per-key cost must stay small on slow machines (VMs).
func benchEditor(b *testing.B) Model {
	rng := rand.New(rand.NewSource(1))
	var parts []string
	for i := 0; i < 20; i++ {
		parts = append(parts, fuzzDoc(rng, 70, 30))
	}
	m := New(strings.Join(parts, "\n"), true, nil)
	m.SetSize(90, 40)
	_ = m.View()
	return m
}

func BenchmarkEditorKeyJ(b *testing.B) {
	m := benchEditor(b)
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		if i%400 == 0 {
			m = apply(m, key("g"), key("g"))
		}
		m = apply(m, key("j"))
	}
}

func BenchmarkEditorWheel(b *testing.B) {
	m := benchEditor(b)
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		if i%100 == 0 {
			m = apply(m, key("g"), key("g"))
			_ = m.View()
		}
		m = apply(m, wheelDown())
	}
}

func BenchmarkEditorView(b *testing.B) {
	m := benchEditor(b)
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		_ = m.View()
	}
}
