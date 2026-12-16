package tui

import (
	tea "github.com/charmbracelet/bubbletea"
)

// vaultCmds is the vault's command table: dispatch, completion, the ⌃p
// palette, and :help all read it (see commands.go).
var vaultCmds cmdTable[VaultModel]

// vaultExCmds lists every accepted command name, sorted, for Tab completion.
var vaultExCmds []string

func init() {
	type M = VaultModel
	vaultCmds = cmdTable[M]{
		// Notes
		{name: "new", args: "<title>", needArg: true, group: "Notes", desc: "create a blank note",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) {
				if a == "" {
					m.flash("usage: :new <note title>")
					return m, nil
				}
				return m, vSaveOpenCmd(m.svc, a+".md", "# "+a+"\n\n")
			}},
		{name: "learn", aliases: []string{"gen", "lesson"}, args: "<topic>", needArg: true, group: "Notes",
			desc: "have the tutor write a lesson note on a topic",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) {
				if a == "" {
					m.flash("usage: :learn <what you want to learn>")
					return m, nil
				}
				m.pending++
				m.loadKind = "generating lesson"
				m.chat.append(roleSystem, "▶ generating a lesson on "+a+"…")
				return m, vGenCmd(m.svc, a)
			}},
		{name: "read", aliases: []string{"preview"}, group: "Notes", desc: "read the note typeset (i or esc to edit)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdRead() }},
		{name: "write", aliases: []string{"w", "submit"}, group: "Notes", desc: "save the note (grades, while studying)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.submitEditor() }},
		{name: "backlinks", aliases: []string{"links"}, group: "Notes", desc: "show/hide the linked-mentions panel",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.showBacklinks = !m.showBacklinks
				m.layout()
				if !m.showBacklinks {
					m.flash("backlinks panel off")
					return m, nil
				}
				m.flash("backlinks panel on")
				if m.current != "" {
					return m, vBacklinksCmd(m.svc, m.current)
				}
				return m, nil
			}},

		// AI editing
		{name: "polish", args: "[instruction]", group: "AI editing",
			desc: "copy-edit the note or selection, for review",
			run:  func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdPolish(a) }},
		{name: "edit", args: "<instruction>", needArg: true, group: "AI editing",
			desc: "rewrite the note or selection as instructed",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) {
				if a == "" {
					m.flash("usage: :edit <what to change> (e.g. :edit make this more concise)")
					return m, nil
				}
				return m.cmdPolish(a)
			}},
		{name: "apply", group: "AI editing", desc: "accept the proposed edit (u undoes it)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdApplyEdit() }},
		{name: "discard", group: "AI editing", desc: "drop the proposed edit",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdDiscardEdit() }},
		{name: "ask", aliases: []string{"discuss"}, args: "[question]", group: "AI editing",
			desc: "talk with the tutor about the selected passage",
			run:  func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdAsk(a) }},
		{name: "explain", group: "AI editing", desc: "explain the open note",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdExplain() }},

		// Study
		{name: "essay", args: "[prompt]", group: "Study", desc: "answer an essay question on the note",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.startEssay(a) }},
		{name: "grade", group: "Study", desc: "grade your essay answer",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.gradeEssay() }},
		{name: "answer", group: "Study", desc: "see a model answer",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.revealAnswer() }},
		{name: "done", group: "Study", desc: "finish studying, back to the note",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.endEssay() }},
		{name: "capture", args: "[all]", group: "Study", desc: "save the chat Q&A to a companion note",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdCapture(a) }},
		{name: "weave", args: "[instruction]", group: "Study", desc: "reorganize captured notes into prose",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdWeave(a) }},

		// Courses
		{name: "course", args: "[defaults]", group: "Courses", desc: "build a course from the open note",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdCourse(a) }},
		{name: "revise", args: "[feedback]", group: "Courses", desc: "improve the open course, with optional feedback",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdRevise(a) }},
		{name: "publish", args: "[dir]", group: "Courses", desc: "export the open course as a shareable folder",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) { return m.cmdPublish(a) }},
		{name: "tutor", aliases: []string{"code"}, group: "Courses", desc: "switch to COURSES to take a course (⌃t)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.exit = SwitchToTutor
				return m, tea.Quit // the shell loop opens the coding TUI
			}},

		// Chat
		{name: "copy", aliases: []string{"yank"}, args: "[code|all]", group: "Chat",
			desc: "copy meari's last reply, its code, or everything",
			run: func(m M, _ string, f []string) (tea.Model, tea.Cmd) {
				m.flash(copyChat(&m.chat, firstField(f)))
				return m, nil
			}},
		{name: "paste", group: "Chat", desc: "paste the clipboard into the chat input",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(pasteChat(&m.chat))
				return m, m.setFocus(paneChat)
			}},
		{name: "export", group: "Chat", desc: "save the chat transcript to a file",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(exportChat(&m.chat, m.cfg.ExportsDir, m.currentTitle))
				return m, nil
			}},

		// Layout
		{name: "zoom", group: "Layout", desc: "show only the focused pane (⌃w z)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.toggleZoom()
				return m, nil
			}},
		{name: "fold", aliases: []string{"sidebar"}, group: "Layout", desc: "hide/show the notes tree (,n)",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdFold() }},
		{name: "chat", group: "Layout", desc: "hide/show the chat pane",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdChat() }},
		{name: "compact", group: "Layout", desc: "shrink the editor, widen the chat",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdResizeEditor(-editorBiasStep) }},
		{name: "wide", group: "Layout", desc: "widen the editor",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m.cmdResizeEditor(editorBiasStep) }},
		{name: "theme", args: "[name]", group: "Layout", desc: "switch color theme (no name lists them)",
			run: func(m M, a string, _ []string) (tea.Model, tea.Cmd) {
				m.flash(themeCommand(m.cfg.DataDir, a))
				return m, nil
			}},

		// App
		{name: "help", group: "App", desc: "this reference",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				m.help.show(helpText(vaultCmds.entries(), vaultKeySections))
				return m, nil
			}},
		{name: "wq", aliases: []string{"x"}, group: "App", desc: "save and quit",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) {
				if !m.studyMode && m.current != "" {
					_, _ = m.svc.SaveNote(m.current, m.editor.Value())
				}
				return m, tea.Quit
			}},
		{name: "quit", aliases: []string{"q"}, group: "App", desc: "quit",
			run: func(m M, _ string, _ []string) (tea.Model, tea.Cmd) { return m, tea.Quit }},
	}
	vaultExCmds = vaultCmds.names()
}

// vaultKeySections is the key reference appended to the vault's :help.
var vaultKeySections = []helpSection{
	{"Keys", [][2]string{
		{"⌃p", "command palette (search every command)"},
		{"⌃t", "switch to COURSES (or click the tab)"},
		{":", "type a command (Tab completes)"},
		{",ff · ,fg", "find a note · search note contents"},
		{"⌃w h / l", "move focus between panes"},
		{"⌃w z", "zoom the focused pane / restore"},
		{",n", "fold the notes tree"},
		{"⌃s", "save the note"},
		{"v … :ask / :edit", "act on a Visual selection"},
		{"mouse", "click focuses · drag copies · wheel scrolls"},
		{"⌃c", "quit"},
	}},
	{"Reading view (:read)", [][2]string{
		{"h j k l · w b · gg G", "move (counts too: 5j, 3w)"},
		{"click", "put the cursor there"},
		{"H M L · zz zt zb", "top / middle / bottom of screen · scroll cursor there"},
		{"]] [[ · gO", "next / previous heading · outline of headings"},
		{"v · V … y · yy · yip", "copy selection (V: whole lines) · line · paragraph or code block"},
		{"/ · n N", "search (all matches lit), next / previous"},
		{"ga · gc", "ask meari about the paragraph (or selection) · capture it to notes"},
		{"gd", "follow the [[wikilink]] under the cursor"},
		{"i · esc", "back to editing (esc clears a search first)"},
	}},
	{"Notes tree", [][2]string{
		{"j k · enter", "move · open note / fold folder"},
		{"space", "mark for a batch operation"},
		{"m a · m m · m d", "add · move/rename · delete"},
		{"r", "reload from disk"},
		{"?", "this help"},
	}},
}
