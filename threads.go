package main

import (
	"os"
	"runtime"
)

// Run Go code on one thread unless GOMAXPROCS says otherwise.
//
// Before each garbage collection Go stops every thread running Go code and
// waits until all of them have stopped. In a virtual machine the host often
// pauses a virtual CPU, and a thread on it can't answer until the host runs it
// again — so the whole app freezes: keys pile up and the screen stops
// redrawing (seen in a VirtualBox Ubuntu guest). With one thread there is
// nothing to wait for. A terminal app gains nothing from more cores; the slow
// work (LLM calls, checks) waits on the network or on child processes, which
// don't need this limit.
func init() {
	if os.Getenv("GOMAXPROCS") == "" {
		runtime.GOMAXPROCS(1)
	}
}
