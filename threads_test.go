package main

import (
	"os"
	"runtime"
	"testing"
)

// init in threads.go must leave Go on one thread unless GOMAXPROCS is set.
func TestSingleThreadByDefault(t *testing.T) {
	got := runtime.GOMAXPROCS(0)
	if os.Getenv("GOMAXPROCS") == "" && got != 1 {
		t.Fatalf("GOMAXPROCS = %d, want 1", got)
	}
}
