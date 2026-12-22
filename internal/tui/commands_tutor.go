package tui

import (
	tea "github.com/charmbracelet/bubbletea"
)

// tutorCmds is the coding TUI's command table: dispatch, completion, the ⌃p
// palette, and :help all read it (see commands.go).
var tutorCmds cmdTable[Model]

// tutorExCmds lists every accepted command name, sorted, for Tab completion.
var tutorExCmds []string

func init() {
	tutorCmds = cmdTable[Model]{
		// Course
		{name: "topic", aliases: []string{"subject", "course"}, args: "[course]", group: "Course",
			desc: "switch course (no name opens the picker)",
			run:  func(m Model, _ string, f []string) (tea.Model, tea.Cmd) { return m.cmdTopic(f) }},
		{name: "progress", group: "Course", desc: "progress summary",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.overlay = overlayProgress
				return m, nil
			}},
		{name: "vault", aliases: []string{"notes"}, group: "Course", desc: "switch to NOTES (⌃t)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.exit = SwitchToVault
				return m, m.quit() // saves the draft, then the shell loop opens the vault
			}},
		{name: "clear", args: "[progress|drafts]", group: "Course",
			desc: "clear the chat, or erase saved progress/drafts (asks first)",
			run:  func(m Model, _ string, f []string) (tea.Model, tea.Cmd) { return m.cmdClear(f) }},

		// Tabs (lesson_tabs.go)
		{name: "tabnew", aliases: []string{"tabe", "tabedit"}, args: "<lesson>", group: "Tabs",
			desc: "open a lesson in a new tab (t on a course-tree row)",
			run:  func(m Model, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdTabNew(a) }},
		{name: "tabclose", aliases: []string{"tabc"}, group: "Tabs", desc: "close the current lesson tab (⌃w q)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.closeTab() }},
		{name: "tabnext", aliases: []string{"tabn"}, group: "Tabs", desc: "next lesson tab (L in the lesson)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.switchTab(1) }},
		{name: "tabprevious", aliases: []string{"tabp", "tabprev", "tabN"}, group: "Tabs",
			desc: "previous lesson tab (H in the lesson)",
			run:  func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.switchTab(-1) }},
		{name: "tabonly", aliases: []string{"tabo"}, group: "Tabs", desc: "close every other lesson tab",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdTabOnly() }},

		// Study
		{name: "submit", aliases: []string{"run"}, group: "Study", desc: "check your answer (run the tests)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m, m.startRun() }},
		{name: "hint", group: "Study", desc: "a nudge for the open challenge, no answer",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdHint() }},
		{name: "answer", group: "Study", desc: "reveal a model solution",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdAnswer() }},
		{name: "task", group: "Study", desc: "fold/unfold the task card above the editor",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.taskCollapsed = !m.taskCollapsed
				m.layout()
				return m, nil
			}},
		{name: "capture", args: "[all]", group: "Study",
			desc: "save the lesson Q&A to your own note (My Notes/<Lesson>.md)",
			run:  func(m Model, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdCapture(a) }},

		// Chat
		{name: "copy", aliases: []string{"yank"}, args: "[code|all]", group: "Chat",
			desc: "copy meari's last reply, its code, or everything",
			run: func(m Model, _ string, f []string) (tea.Model, tea.Cmd) {
				m.flash(copyChat(&m.chat, firstField(f)))
				return m, nil
			}},
		{name: "paste", group: "Chat", desc: "paste the clipboard into the chat input",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(pasteChat(&m.chat))
				return m, m.setFocus(paneChat) // land where the pasted text is
			}},
		{name: "export", group: "Chat", desc: "save the chat transcript to a file",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(exportChat(&m.chat, m.deps.Cfg.ExportsDir, m.topic))
				return m, nil
			}},

		// Layout
		{name: "zoom", group: "Layout", desc: "show only the focused pane (⌃w z)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.toggleZoom()
				return m, nil
			}},
		{name: "fold", aliases: []string{"sidebar"}, group: "Layout", desc: "hide/show the course tree (,n)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdFold() }},
		{name: "chat", group: "Layout", desc: "hide/show the chat pane",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdChat() }},
		{name: "view", args: "auto|chat|code", group: "Layout",
			desc: "lesson+chat split · full-width chat · editor",
			run:  func(m Model, _ string, f []string) (tea.Model, tea.Cmd) { return m.cmdView(f) }},
		{name: "compact", group: "Layout", desc: "shrink the editor, widen the chat",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdResizeEditor(-editorBiasStep) }},
		{name: "wide", group: "Layout", desc: "widen the editor",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdResizeEditor(editorBiasStep) }},
		{name: "theme", args: "[name]", group: "Layout", desc: "switch color theme (no name lists them)",
			run: func(m Model, a string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(themeCommand(m.deps.Cfg.DataDir, a))
				return m, nil
			}},

		// App
		{name: "help", group: "App", desc: "this reference",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.help.show(helpText(tutorCmds.entries(), tutorKeySections))
				return m, nil
			}},
		{name: "config", group: "App", desc: "edit config.toml",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m, m.openConfig() }},
		{name: "quit", aliases: []string{"q"}, group: "App", desc: "quit (drafts and progress are saved)",
			run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) { return m, m.quit() }},

		// Vault-only commands typed here: point the learner at the vault.
		{name: "weave", hidden: true, run: func(m Model, _ string, _ []string) (tea.Model, tea.Cmd) {
			m.flash(":weave reorganizes your captured notes — type :vault, open the note, then :weave")
			return m, nil
		}},
		{name: "learn", aliases: []string{"essay", "grade"}, hidden: true,
			run: func(m Model, _ string, f []string) (tea.Model, tea.Cmd) {
				m.flash("that command lives in the vault — type :vault to switch to it")
				return m, nil
			}},
	}
	tutorExCmds = tutorCmds.names()
}

// tutorKeySections is the key reference appended to the tutor's :help.
var tutorKeySections = []helpSection{
	{"Keys", [][2]string{
		{"⌃p", "command palette (search every command)"},
		{"⌃t", "switch to NOTES (or click the tab)"},
		{":", "type a command (Tab completes)"},
		{"⌃w h / l", "move focus between panes"},
		{"⌃w z", "zoom the focused pane / restore"},
		{"⌃s · ⌃r", "check your answer (⌃r is Vim redo in the editor)"},
		{"⌃n", "next challenge"},
		{",n", "fold the course tree"},
		{"t / T", "course tree: open the lesson in a new tab"},
		{"H / L", "lesson: previous / next tab"},
		{"⌃w q", "close the lesson tab"},
		{"click ▸ Check answer", "run the tests (top bar)"},
		{"mouse", "click focuses · drag copies · wheel scrolls"},
		{"chat ⌃f ⌃b ⌃d ⌃u", "page / half-page scroll"},
		{"⌃c", "quit"},
	}},
	{"Lecture pane (Vim reader)", [][2]string{
		{"h j k l · w b · gg G", "move (counts too: 5j, 3w)"},
		{"click", "put the cursor there"},
		{"M · zz zt zb", "middle of screen · scroll cursor to center / top / bottom"},
		{"]] [[ · gO", "next / previous heading · outline of headings"},
		{"f F t T · ;", "jump to a character, repeat"},
		{"v · V … y · yy · yip", "copy selection (V: whole lines) · line · paragraph or code block"},
		{"/ · n N · esc", "search (all matches lit), next / previous, clear"},
		{"ga · gc", "ask meari about the paragraph (or selection) · capture it to notes"},
		{"gd", "follow the [[wikilink]] under the cursor"},
		{"⌃o / ⌃i", "jump back / forward across lectures"},
		{",ff", "fuzzy-jump to any lecture"},
		{",fg", "search every lecture's text, jump to the line"},
		{"i a o O · :edit", "edit the lecture source (⌃s / :w saves)"},
	}},
}

// firstField is f[0], or "" when f is empty.
func firstField(f []string) string {
	if len(f) == 0 {
		return ""
	}
	return f[0]
}
