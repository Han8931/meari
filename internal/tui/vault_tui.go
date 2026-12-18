package tui

// vault_tui.go is the terminal front-end for the general learning vault. Like the
// desktop app, it is a thin presentation layer over core.Service: a three-pane
// program (notes | editor | chat/study) where all real work — listing notes,
// opening/saving them, generating a lesson, grading an essay, chatting — is done
// by core and this model only renders the result. It reuses the existing
// sidebar/chat/editor components and styles from this package.

import (
	"context"
	"fmt"
	"os"
	"path"
	"path/filepath"
	"sort"
	"strings"
	"time"

	"github.com/charmbracelet/bubbles/spinner"
	"github.com/charmbracelet/bubbles/textinput"
	tea "github.com/charmbracelet/bubbletea"
	"github.com/charmbracelet/lipgloss"

	"meari/internal/config"
	"meari/internal/core"
	"meari/internal/editor"
	"meari/internal/tutor"
)

// VaultModel is the root model for `meari notes` — the vault terminal UI.
type VaultModel struct {
	svc *core.Service

	width, height int
	focus         pane
	exit          SwitchTarget // set by :tutor so RunVault can report a mode switch

	sidebar sidebarModel
	editor  editor.Model
	chat    chatModel

	notes []core.NoteMeta

	// The sidebar's file tree: the vault's real on-disk structure. expanded
	// tracks which directories are unfolded; marked holds the space-bar
	// selection the NERDTree-style batch operations act on.
	tree     []core.TreeEntry
	expanded map[string]bool
	marked   map[string]bool

	// NERDTree-style node-operation state. pendingNode is set after "m" in the
	// sidebar (the next key picks add/move/delete). promptMode tells the
	// status-row input what it is collecting: an ex-command (""), a new node
	// path ("add"), or a rename target ("move", with promptOld the original).
	// confirmDel holds delete targets awaiting a y/n keystroke.
	pendingNode bool
	promptMode  string
	promptOld   string
	confirmDel  []string

	current      string // path of the open note ("" = none)
	currentTitle string
	curPath      *string          // shared with the editor save closure
	chatHist     []tutor.ChatTurn // tutor conversation history

	// Per-note chat contexts: each note keeps its own transcript and tutor
	// conversation, restored when the learner reopens it.
	chatByNote map[string][]chatBlock
	histByNote map[string][]tutor.ChatTurn

	// Streaming chat reply state: one reply at a time.
	streaming      bool
	streamStopping bool
	streamCancel   context.CancelFunc
	streamCh       chan streamChunkMsg

	// :course state. courseIntake routes chat input through the requirements
	// interview (its own conversation in courseHist, seeded from courseSeed);
	// courseCh streams generation progress lines while a course is built.
	courseIntake bool
	courseSeed   string
	courseHist   []tutor.ChatTurn
	courseCh     chan tea.Msg

	// Essay study state. While studying, the editor holds the learner's answer
	// (not the note), and autosave to the note is suspended.
	studyMode   bool
	studyPrompt string

	// AI note-polish state. :polish/:edit stream a proposed rewrite into the
	// chat (polishing == true for that stream); the result is held in
	// pendingEdit until :apply writes it back to the note (or :discard drops
	// it). pendingEditPath records which note the proposal is for, so :apply
	// is a no-op if the learner switched notes meanwhile. When the edit was
	// scoped to a Visual selection, pendingSel holds that span so :apply
	// replaces just it (verifying the span is unchanged); nil = whole note.
	polishing       bool
	pendingEdit     string
	pendingEditPath string
	// pendingDetached marks a proposal that targets pendingEditPath DIRECTLY
	// rather than the open editor (:weave rewrites the companion note
	// while the learner stays on the lecture). :apply writes it with SaveNote.
	pendingDetached bool
	pendingSel      *editor.Selection

	// cmdSel carries the selection from a ":"-in-Visual command into runEx for
	// the duration of one dispatch; nil outside that window.
	cmdSel *editor.Selection
	// readerSel is the :read view's Visual selection, captured when ":" opens
	// the command line from it, so the command acts on it (see readerCmdSel).
	readerSel string

	// focusExcerpt is a selected passage the learner is discussing with the
	// tutor (:ask): while set, chatContext grounds replies on it. It persists
	// across follow-up questions and clears when another note is opened.
	focusExcerpt string

	// Backlinks ("notes that link here") for the open note, shown as a footer
	// under the editor (Obsidian-style). showBacklinks toggles the panel.
	backlinks     []core.NoteMeta
	showBacklinks bool

	// global ex-command line (":" from the notes pane)
	cmdMode bool
	cmdLine textinput.Model
	cmdHist editor.CmdHistory
	cmdComp editor.CmdCompleter // Tab completion over vaultExCmds

	// Fuzzy finder modal. finderMode is "file" for ,ff and "grep" for ,fg.
	finderMode    string
	finderInput   textinput.Model
	finderCursor  int
	finderResults []finderResult

	// Vim-style chords mirroring the coding TUI: pendingWindow is set after
	// Ctrl-W (the next h/j/k/l picks a pane by direction); pendingLeader is set
	// after "," in the editor's Normal mode (",n" folds the sidebar, ",ff"/",fg"
	// open the fuzzy finder).
	pendingWindow bool
	pendingLeader bool
	pendingFind   bool

	// zoomed shows only the focused pane at full width (⌃w z / :zoom). Below
	// narrowWidth the shell behaves as if zoomed regardless.
	zoomed bool

	// palette is the ⌃p command palette; help the scrollable :help screen.
	palette paletteModel
	help    helpModel

	// inApp is set when the screen runs inside App (top-bar section tabs).
	inApp bool

	// reading shows the open note typeset (reader.go) instead of the raw
	// editor (:read; i or esc returns to editing). readerSrc/readerPath are
	// what the reader last rendered, so Update re-renders only on change.
	reading    bool
	reader     chatModel
	readerSrc  string
	readerPath string
	dragReader bool

	// Chat drag-selection state: a left press on the chat anchors a selection;
	// motion with the button held sweeps it out (Alt-C copies).
	dragChat bool
	// dragEditor mirrors dragChat for the editor pane, so a drag over an open
	// note sweeps out (and on release copies) its text.
	dragEditor bool

	// editorBias shifts the editor/chat split (":wide" grows the editor,
	// ":compact" grows the chat), sharing the classic TUI's step/clamp.
	editorBias int

	// sidebarCollapsed hides the notes pane (":fold"); starts from config.
	sidebarCollapsed bool
	// chatCollapsed hides the chat pane (":chat"), giving the editor its width.
	chatCollapsed bool

	// cfg supplies the configured pane ratios and editor keybindings.
	cfg config.Config

	pending  int
	loadKind string
	spin     spinner.Model
	spinning bool // a spinner tick chain is running (only while pending > 0)
	err      error

	// notice is transient command feedback shown in the status bar.
	notice   string
	noticeAt time.Time

	sidebarW, editorW, chatW, contentH int
}

type finderResult struct {
	path    string
	title   string
	context string
}

func newVaultModel(svc *core.Service, cfg config.Config) VaultModel {
	vim := cfg.VimEditor()
	curPath := new(string)
	m := VaultModel{
		svc:              svc,
		cfg:              cfg,
		curPath:          curPath,
		showBacklinks:    true,
		sidebarCollapsed: cfg.UI.SidebarFolded,
		sidebar:          newSidebar(),
		chat:             newChat(),
		chatByNote:       nil, // filled from the chat store below
		histByNote:       nil,
		expanded:         map[string]bool{vaultRootID: true}, // vault root starts open
		marked:           map[string]bool{},
		spin:             spinner.New(spinner.WithSpinner(spinner.Dot)),
	}
	// Per-note chat transcripts survive restarts (data/chats.json).
	m.chatByNote, m.histByNote = loadChats(cfg.DataDir)
	// The editor's save closure persists the open note — but never while the
	// learner is writing an essay answer (curPath is blanked during study).
	save := func(code string) error {
		if *curPath == "" {
			return nil
		}
		_, err := svc.SaveNote(*curPath, code)
		return err
	}
	m.editor = editor.New("", vim, save).WithGlobalCmds(vaultExCmds)
	m.editor.SetLanguage("markdown")
	m.editor.SetShowLineNumbers(cfg.LineNumbers())

	cl := textinput.New()
	cl.Prompt = ":"
	m.cmdLine = cl

	fi := textinput.New()
	fi.Prompt = "› "
	m.finderInput = fi
	m.palette = newPalette()
	m.reader = newLessonPane()

	if m.sidebarCollapsed {
		m.focus = paneEditor
	} else {
		m.focus = paneSidebar
		m.sidebar.focused = true
	}
	return m
}

func (m VaultModel) Init() tea.Cmd {
	return vListCmd(m.svc) // the spinner starts on demand (see Update)
}

// Update runs one message through the vault, then keeps the :read view in
// step with the note buffer (an applied edit, a reopened note, an undo).
func (m VaultModel) Update(msg tea.Msg) (tea.Model, tea.Cmd) {
	tm, cmd := m.update(msg)
	vm, ok := tm.(VaultModel)
	if !ok {
		return tm, cmd
	}
	if vm.reading {
		if vm.current == "" || vm.studyMode {
			vm.reading = false
			vm.layout()
		} else if src := vm.editor.Value(); src != vm.readerSrc || vm.current != vm.readerPath {
			vm.refreshReader(vm.current == vm.readerPath)
		}
	}
	return vm, startSpinner(&vm.spinning, vm.pending, vm.spin, cmd)
}

func (m VaultModel) update(msg tea.Msg) (tea.Model, tea.Cmd) {
	switch msg := msg.(type) {
	case tea.WindowSizeMsg:
		m.width, m.height = msg.Width, msg.Height
		m.layout()
		return m, nil

	case spinner.TickMsg:
		var cmd tea.Cmd
		m.spin, cmd = m.spin.Update(msg)
		// Mirror in-flight work as an animated progress line inside the chat pane.
		if m.pending > 0 {
			m.chat.setBusy(m.loadKind)
			m.chat.tickBusy()
		} else {
			m.chat.setBusy("")
			m.spinning = false // idle: let the tick chain end
			return m, nil
		}
		return m, cmd

	case vNotesMsg:
		m.notes = msg.notes
		m.tree = msg.tree
		m.rebuildSidebar()
		return m, nil

	case vOpenedMsg:
		m.studyMode = false
		if msg.note.Path != m.pendingEditPath && !m.pendingDetached {
			m.pendingEdit, m.pendingSel = "", nil // a proposal doesn't carry to a different note
		}
		if msg.note.Path != m.current {
			m.focusExcerpt = "" // a new note ends the discussion of the old one's excerpt
		}
		m.switchNoteChat(msg.note)
		m.current = msg.note.Path
		m.currentTitle = msg.note.Title
		*m.curPath = msg.note.Path
		m.editor.SetValue(msg.note.Body)
		m.backlinks = nil         // drop the previous note's backlinks until the fetch returns
		m.expandTo(msg.note.Path) // unfold to a note opened indirectly (:learn, :new)
		m.rebuildSidebar()
		return m, tea.Batch(m.setFocus(paneEditor), vBacklinksCmd(m.svc, m.current))

	case vDeletedMsg:
		for _, p := range msg.paths {
			delete(m.expanded, p)
			// If the open note went with it, clear the editor: keeping a buffer
			// that autosaves would resurrect the file.
			if m.current == p || strings.HasPrefix(m.current, p+"/") {
				m.current, m.currentTitle = "", ""
				*m.curPath = ""
				m.editor.SetValue("")
				m.backlinks = nil
			}
		}
		if len(msg.paths) == 1 {
			m.flash("deleted " + msg.paths[0])
		} else {
			m.flash("deleted " + itoa(len(msg.paths)) + " items")
		}
		return m, vListCmd(m.svc)

	case vRenamedMsg:
		// Carry fold state and the open note across the move.
		if m.expanded[msg.oldPath] {
			delete(m.expanded, msg.oldPath)
			m.expanded[msg.newPath] = true
		}
		switch {
		case m.current == msg.oldPath:
			m.current = msg.newPath
			*m.curPath = m.current
		case strings.HasPrefix(m.current, msg.oldPath+"/"):
			m.current = msg.newPath + strings.TrimPrefix(m.current, msg.oldPath)
			*m.curPath = m.current
		}
		m.expandTo(msg.newPath)
		m.flash("moved to " + msg.newPath)
		return m, vListCmd(m.svc)

	case vMkdirMsg:
		m.expanded[msg.path] = true // show the new directory unfolded
		m.expandTo(msg.path)
		m.flash("created " + msg.path + "/")
		return m, vListCmd(m.svc)

	case vBacklinksMsg:
		if msg.path == m.current {
			m.backlinks = msg.links
			m.layout() // the footer height may have changed
		}
		return m, nil

	case vGeneratedMsg:
		m.pending--
		m.chat.append(roleLesson, "Created note: "+msg.meta.Title)
		return m, tea.Batch(vListCmd(m.svc), vOpenCmd(m.svc, msg.meta.Path))

	case vSavedMsg:
		// Refresh the list in case the title/subject changed; keep editing.
		return m, vListCmd(m.svc)

	case vPublishedMsg:
		m.pending--
		m.chat.append(roleOK, "✓ published "+itoa(msg.res.Notes)+" notes to "+msg.res.Dir+
			"\n\nShare it with git: commit that folder and push. Recipients drop it into "+
			"their "+core.CourseDir+"/ directory (or point [vault] course_dir at the clone) to study it.")
		m.flash("course published: " + msg.res.Dir)
		return m, nil

	case streamChunkMsg:
		return m.handleStreamChunk(msg)

	case vCourseProgressMsg:
		m.chat.append(roleSystem, "· "+msg.line)
		return m, listenCourse(m.courseCh)

	case vCourseDoneMsg:
		m.pending--
		m.courseCh = nil
		if msg.err != nil {
			m.chat.append(roleSystem, "⚠ course build failed: "+msg.err.Error())
			return m, nil
		}
		m.chat.append(roleOK, "✓ course ready: "+msg.meta.Title+
			"\n\nReview it in "+msg.meta.Path+" — then :tutor and :topic "+msg.meta.ID+" to study.")
		m.flash("course created: " + msg.meta.ID)
		// Refresh the tree and open the manifest for review.
		return m, tea.Batch(vListCmd(m.svc), vOpenCmd(m.svc, msg.meta.Path))

	case vEssayMsg:
		m.pending--
		pct := int(msg.res.Score*100 + 0.5)
		role := roleOK
		if msg.res.Score < 0.6 {
			role = roleFail
		}
		m.chat.append(role, "Score: "+itoa(pct)+"%")
		m.chat.append(roleTutor, msg.res.Feedback)
		// Join the conversation so follow-up questions can refer to the feedback.
		m.chatHist = append(m.chatHist, tutor.ChatTurn{Role: "assistant",
			Content: "Essay feedback (score " + itoa(pct) + "%): " + msg.res.Feedback})
		return m, nil

	case vAnswerMsg:
		m.pending--
		m.chat.append(roleLesson, "Model answer\n\n"+msg.text)
		m.chatHist = append(m.chatHist, tutor.ChatTurn{Role: "assistant", Content: "Model answer:\n" + msg.text})
		return m, nil

	case vErrMsg:
		m.pending--
		m.err = msg.err
		m.chat.append(roleSystem, "⚠ "+msg.kind+" failed: "+msg.err.Error())
		return m, nil

	case editor.DoneMsg:
		switch msg.Action {
		case editor.ActionSubmit:
			return m.submitEditor()
		case editor.ActionQuit:
			return m, tea.Quit
		}
		return m, nil

	case editor.RunCommandMsg:
		// A command launched with ":" from the editor's Visual mode carries the
		// selected span; stash it so :polish/:edit can scope to it, then clear.
		m.cmdSel = msg.Sel
		tm, cmd := m.runEx(msg.Raw)
		mm := tm.(VaultModel)
		mm.cmdSel = nil
		return mm, cmd

	case tea.KeyMsg:
		return m.handleKey(msg)

	case tea.MouseMsg:
		return m.handleMouse(msg)
	}
	return m.forwardToFocus(msg)
}

func (m VaultModel) handleKey(msg tea.KeyMsg) (tea.Model, tea.Cmd) {
	if m.help.open {
		m.help.update(msg, m.height)
		return m, nil
	}
	if m.palette.open {
		act, it, cmd := m.palette.update(msg)
		switch act {
		case paletteRun:
			return m.runEx(it.name)
		case paletteFill:
			return m.openCmdLineWith(it.name + " ")
		}
		return m, cmd
	}
	if msg.Type == tea.KeyEsc && m.streaming {
		return m.stopStream()
	}
	if m.finderMode != "" {
		return m.updateFinder(msg)
	}
	if m.cmdMode {
		return m.updateCmdLine(msg)
	}

	// Ctrl-W starts a window command; the next key chooses a pane by direction
	// (Vim window-style), mirroring the coding TUI.
	if m.pendingWindow {
		m.pendingWindow = false
		switch msg.String() {
		case "h", "left", "k", "up", "shift+tab":
			return m, m.focusDir(-1)
		case "l", "right", "j", "down", "tab", "ctrl+w":
			return m, m.focusDir(1)
		case "z", "o":
			m.toggleZoom()
			return m, nil
		}
		return m, nil // unknown window command: ignore, like Vim
	}

	switch msg.String() {
	case "ctrl+c":
		return m, tea.Quit
	case "ctrl+p":
		return m, m.palette.show(vaultCmds.entries())
	case "ctrl+w":
		// Focus moves via the Vim window chord (Ctrl-W then h/l); bare Tab is left
		// for the panes (e.g. indenting in the editor).
		m.pendingWindow = true
		return m, nil
	}

	// A leader chord lives for exactly one keystroke: clear it here so a stray
	// "," can never carry across a focus change or non-editor key.
	findLeader := m.pendingFind
	m.pendingFind = false
	leader := m.pendingLeader
	m.pendingLeader = false

	// The ",f?" finder chord completes from ANY pane — the finder must be
	// reachable on a fresh vault, where focus starts on the sidebar with no
	// note open.
	if findLeader {
		switch msg.String() {
		case "f":
			return m.openFinder("file")
		case "g":
			return m.openFinder("grep")
		}
		return m, nil
	}

	switch m.focus {
	case paneSidebar:
		// The leader chords work from the sidebar too: ",ff"/",fg" open the
		// finder, ",n" folds the pane — same keys as the editor's Normal mode.
		if leader {
			switch msg.String() {
			case "n":
				return m.cmdFold()
			case "f":
				m.pendingFind = true
			}
			return m, nil
		}
		// A pending delete confirmation eats the next key: y deletes, anything
		// else cancels.
		if len(m.confirmDel) > 0 {
			targets := m.confirmDel
			m.confirmDel = nil
			if msg.String() == "y" {
				m.marked = map[string]bool{}
				m.rebuildSidebar()
				return m, vDeleteCmd(m.svc, targets)
			}
			m.flash("delete cancelled")
			return m, nil
		}
		// The "m" node menu: the next key picks the operation.
		if m.pendingNode {
			m.pendingNode = false
			it, ok := m.sidebar.selected()
			if !ok {
				return m, nil
			}
			switch msg.String() {
			case "a":
				return m.openNodePrompt("add", it)
			case "m":
				if it.root {
					m.flash("the vault root can't be moved")
					return m, nil
				}
				return m.openNodePrompt("move", it)
			case "d":
				if it.root {
					m.flash("the vault root can't be deleted")
					return m, nil
				}
				return m.confirmDelete(it)
			}
			return m, nil
		}
		switch msg.String() {
		case ":":
			return m.openCmdLineWith("")
		case "?":
			m.help.show(helpText(vaultCmds.entries(), vaultKeySections))
			return m, nil
		case "r":
			// Reload the tree from disk (NERDTree-style refresh), for files
			// changed by another app, git, or :publish.
			m.flash("tree refreshed")
			return m, vListCmd(m.svc)
		case " ":
			// Space-mark the row (NERDTree-style multi-select), then step down
			// so a run of files can be marked in one sweep. The vault root is
			// never markable — just step past it.
			if it, ok := m.sidebar.selected(); ok {
				if !it.root {
					if m.marked[it.id] {
						delete(m.marked, it.id)
					} else {
						m.marked[it.id] = true
					}
					m.rebuildSidebar()
				}
				m.sidebar.move(1)
			}
			return m, nil
		case "m":
			if _, ok := m.sidebar.selected(); ok {
				m.pendingNode = true
			}
			return m, nil
		case ",":
			m.pendingLeader = true
			return m, nil
		}
		var enter bool
		m.sidebar, enter = m.sidebar.Update(msg)
		if enter {
			return m.activateSidebarSelection()
		}
		return m, nil
	case paneEditor:
		if m.reading {
			return m.updateReader(msg, leader)
		}
		// Leader chord ",n" folds the sidebar — but only in Vim Normal mode, so
		// it never disturbs typing or a pending multi-key Vim command.
		if leader {
			switch msg.String() {
			case "n":
				return m.cmdFold()
			case "f":
				m.pendingFind = true
				return m, nil
			}
			// Not the fold chord: replay the swallowed "," (its Normal-mode
			// repeat-find), then deliver the key that followed it.
			comma := tea.KeyMsg{Type: tea.KeyRunes, Runes: []rune{','}}
			tm, _ := m.editor.Update(comma)
			m.editor = tm.(editor.Model)
			tm, cmd := m.editor.Update(msg)
			m.editor = tm.(editor.Model)
			return m, cmd
		}
		if msg.String() == "," && m.editor.NormalMode() {
			m.pendingLeader = true
			return m, nil
		}
		// ":" from the editor's Normal mode opens the global command line in the
		// status row — not the editor's own in-pane ":" line. (Visual mode keeps
		// forwarding to the editor so a ":"-launched command captures the
		// selection.)
		if msg.String() == ":" && m.editor.NormalMode() {
			m.cmdMode = true
			m.cmdLine.SetValue("")
			m.cmdHist.Open()
			return m, m.cmdLine.Focus()
		}
		tm, cmd := m.editor.Update(msg)
		m.editor = tm.(editor.Model)
		return m, cmd
	case paneChat:
		// Esc abandons a running course intake (the interview, not a build).
		if msg.Type == tea.KeyEsc && m.courseIntake && !m.streaming {
			m.courseIntake = false
			m.courseHist = nil
			m.chat.append(roleSystem, "— course intake canceled —")
			return m, nil
		}
		switch msg.String() {
		// Copy the tutor's last reply: Alt+O (Linux) / Option+O (macOS, which
		// arrives as "ø"/"Ø" unless the terminal sends Option as Meta).
		case "alt+o", "ø", "Ø":
			m.flash(copyChat(&m.chat, ""))
			return m, nil
		// Copy the mouse drag-selection: Alt+C / Option+C (macOS sends "ç").
		case "alt+c", "ç", "Ç":
			m.flash(copySelection(&m.chat))
			return m, nil
		// Paste the system clipboard into the chat input: Alt+V / Option+V
		// (macOS sends "√" for Option+V). Cmd+V also works — the terminal
		// delivers it as a bracketed paste straight into the input.
		case "alt+v", "√":
			m.flash(pasteChat(&m.chat))
			return m, nil
		}
		// The leader chords work from the chat's Vim Normal mode too (never
		// from Insert, where "," must type a comma).
		if leader {
			switch msg.String() {
			case "n":
				return m.cmdFold()
			case "f":
				m.pendingFind = true
			}
			return m, nil
		}
		if m.chat.inNormal() && msg.String() == "," {
			m.pendingLeader = true
			return m, nil
		}
		// The input's Vim Normal mode (Esc): ":" opens the command line right
		// from the chat; Enter doesn't send while in it.
		if m.chat.inNormal() && msg.String() == ":" {
			m.cmdMode = true
			m.cmdLine.SetValue("")
			m.cmdHist.Open()
			return m, m.cmdLine.Focus()
		}
		// Alt+Enter is a newline request (handled in chat.go), NOT a submit —
		// the modifier is what distinguishes it from a plain Enter.
		if msg.Type == tea.KeyEnter && !msg.Alt && !m.chat.inNormal() {
			return m.submitChat()
		}
		var cmd tea.Cmd
		m.chat, cmd = m.chat.Update(msg)
		return m, cmd
	}
	return m, nil
}

// focusDir moves focus left (d<0) or right (d>0) between panes, clamped to the
// visible panes — a folded sidebar isn't a target. Mirrors the coding TUI.
func (m *VaultModel) focusDir(d int) tea.Cmd {
	ps := m.visiblePanes()
	i := 0
	for j, p := range ps {
		if p == m.focus {
			i = j
			break
		}
	}
	i = clampRange(i+d, 0, len(ps)-1)
	return m.setFocus(ps[i])
}

// handleMouse routes wheel events to the pane under the cursor (scrolling never
// steals focus) and focuses the pane under the cursor on a left click.
// activateSidebarSelection opens the currently-selected tree row: a note opens
// in the editor, a directory folds/unfolds. It is the shared action behind both
// Enter and a left click on the tree.
func (m VaultModel) activateSidebarSelection() (tea.Model, tea.Cmd) {
	it, ok := m.sidebar.selected()
	if !ok {
		return m, nil
	}
	if it.dir { // fold/unfold a directory
		if m.expanded[it.id] {
			delete(m.expanded, it.id)
		} else {
			m.expanded[it.id] = true
		}
		m.rebuildSidebar()
		return m, nil
	}
	return m, vOpenCmd(m.svc, it.id)
}

func (m VaultModel) handleMouse(msg tea.MouseMsg) (tea.Model, tea.Cmd) {
	if m.help.open {
		m.help.wheel(msg, m.height) // scroll the help, not the panes behind it
		return m, nil
	}
	if m.cmdMode {
		return m, nil
	}
	p, ok := m.paneAt(msg.X, msg.Y)
	if !ok {
		return m, nil
	}

	if tea.MouseEvent(msg).IsWheel() {
		switch p {
		case paneChat:
			var cmd tea.Cmd
			m.chat, cmd = m.chat.Update(msg)
			return m, cmd
		case paneSidebar:
			switch msg.Button {
			case tea.MouseButtonWheelDown:
				m.sidebar.move(1)
			case tea.MouseButtonWheelUp:
				m.sidebar.move(-1)
			}
		case paneEditor:
			if m.reading {
				var cmd tea.Cmd
				m.reader, cmd = m.reader.Update(msg)
				return m, cmd
			}
			tm, cmd := m.editor.Update(msg)
			m.editor = tm.(editor.Model)
			return m, cmd
		}
		return m, nil
	}

	// Left click: focus the pane under the cursor; on the chat it also anchors
	// a text SELECTION, so dragging sweeps out transcript text. RELEASING the
	// drag copies the selection automatically (Alt-C also copies, but many
	// Linux terminals eat Alt-<key> as a menu mnemonic, so release-to-copy is
	// the reliable path). Scrolling stays on the wheel and Ctrl-F/B; the
	// terminal's native bypass still works too — Option+drag on macOS,
	// Shift+drag on Linux skip mouse reporting entirely.
	switch msg.Action {
	case tea.MouseActionPress:
		if msg.Button == tea.MouseButtonLeft {
			if p == paneSidebar && !m.sidebarCollapsed {
				// Click a tree row to select and open it — a note opens in the
				// editor, a directory folds/unfolds, mirroring Enter. A click on
				// the pane header just focuses.
				m.chat.clearSelect()
				m.setFocus(paneSidebar)
				if sl, ok := slotFor(m.slots(), paneSidebar); ok && sl.body.contains(msg.X, msg.Y) &&
					m.sidebar.clickRow(msg.Y-sl.body.y) {
					return m.activateSidebarSelection()
				}
				return m, nil
			}
			m.chat.clearSelect()
			m.reader.clearSelect()
			m.dragChat, m.dragEditor, m.dragReader = false, false, false
			switch p {
			case paneChat:
				m.dragChat = true
				lx, ly := m.chatLocal(msg.X, msg.Y)
				m.chat.startSelect(lx, ly)
			case paneEditor:
				if m.reading {
					m.dragReader = true
					lx, ly := m.readerLocal(msg.X, msg.Y)
					m.reader.startSelect(lx, ly)
					if !m.reader.outlineOpen {
						m.reader.placeCursorAt(lx, ly) // a click puts the reader cursor there
					}
					break
				}
				lx, ly := m.editorLocal(msg.X, msg.Y)
				m.dragEditor = m.editor.MouseSelectStart(lx, ly)
			}
			return m, m.setFocus(p)
		}
	case tea.MouseActionMotion:
		if msg.Button == tea.MouseButtonLeft {
			if m.dragChat {
				lx, ly := m.chatLocal(msg.X, msg.Y)
				m.chat.dragSelect(lx, ly)
				return m, nil
			}
			if m.dragReader {
				lx, ly := m.readerLocal(msg.X, msg.Y)
				m.reader.dragSelect(lx, ly)
				return m, nil
			}
			if m.dragEditor {
				lx, ly := m.editorLocal(msg.X, msg.Y)
				m.editor.MouseSelectTo(lx, ly)
				return m, nil
			}
		}
	case tea.MouseActionRelease:
		if m.dragChat && m.chat.sel.active { // a real drag, not a bare click
			m.flash(copySelection(&m.chat))
		}
		if m.dragEditor {
			if text := m.editor.MouseSelectEnd(); text != "" {
				m.flash(fmt.Sprintf("✓ copied selection (%d chars)", len([]rune(text))))
			}
		}
		if m.dragReader && m.reader.sel.active {
			m.flash(copySelection(&m.reader))
		}
		m.dragChat, m.dragEditor, m.dragReader = false, false, false
	}
	return m, nil
}

// chatLocal converts a terminal cell to chat-viewport-local coordinates.
func (m VaultModel) chatLocal(x, y int) (int, int) {
	sl, _ := slotFor(m.slots(), paneChat)
	return x - sl.body.x, y - sl.body.y
}

// editorLocal converts a terminal cell to editor-textarea-local coordinates:
// past the pane's own pinned lines (the essay prompt) that sit above the
// textarea. The line-number gutter is subtracted later, by the editor itself.
func (m VaultModel) editorLocal(x, y int) (int, int) {
	sl, _ := slotFor(m.slots(), paneEditor)
	return x - sl.body.x, y - (sl.body.y + len(m.essayHeaderLines(m.editorW)))
}

// readerLocal converts a terminal cell to :read-view-local coordinates.
func (m VaultModel) readerLocal(x, y int) (int, int) {
	sl, _ := slotFor(m.slots(), paneEditor)
	return x - sl.body.x, y - sl.body.y
}

// paneAt maps a terminal cell to the pane drawn there (header or body).
func (m VaultModel) paneAt(x, y int) (pane, bool) {
	sl, ok := slotAt(m.slots(), x, y)
	return sl.id, ok
}

// solo reports whether the shell shows a single pane: zoomed, or the
// terminal is below the narrow breakpoint.
func (m VaultModel) solo() bool { return m.zoomed || m.width < narrowWidth }

// toggleZoom flips the focused pane between zoomed and the normal split.
func (m *VaultModel) toggleZoom() {
	m.zoomed = !m.zoomed
	m.layout()
	if m.zoomed {
		m.flash("zoomed · ⌃w z to restore")
	}
}

// visiblePanes lists the panes the normal split shows, left to right.
func (m VaultModel) visiblePanes() []pane {
	ps := make([]pane, 0, 3)
	if !m.sidebarCollapsed {
		ps = append(ps, paneSidebar)
	}
	ps = append(ps, paneEditor)
	if !m.chatCollapsed {
		ps = append(ps, paneChat)
	}
	return ps
}

func (m VaultModel) paneWidth(p pane) int {
	switch p {
	case paneSidebar:
		return m.sidebarW
	case paneChat:
		return m.chatW
	}
	return m.editorW
}

func (m VaultModel) paneTitle(p pane) string {
	switch p {
	case paneSidebar:
		return "FILES"
	case paneChat:
		if m.streaming {
			return "CHAT · replying…"
		}
		return "CHAT"
	}
	switch {
	case m.studyMode:
		return "ESSAY · " + m.currentTitle
	case m.reading:
		return "READING · " + m.currentTitle
	case m.current != "":
		return m.currentTitle
	}
	return "EDITOR"
}

// shellCols describes the visible panes for rendering and hit-testing.
func (m VaultModel) shellCols() []shellColumn {
	if m.solo() {
		ps := m.visiblePanes()
		names := make([]string, len(ps))
		active := 0
		for i, p := range ps {
			names[i] = shortPaneName(p)
			if p == m.focus {
				active = i
			}
		}
		title := soloTitle(names, active, m.paneTitle(m.focus))
		return []shellColumn{{w: m.width - paneGutter, panes: []shellPane{{id: m.focus, title: title, h: m.contentH}}}}
	}
	var cols []shellColumn
	for _, p := range m.visiblePanes() {
		cols = append(cols, shellColumn{w: m.paneWidth(p), panes: []shellPane{{id: p, title: m.paneTitle(p), h: m.contentH}}})
	}
	return cols
}

func (m VaultModel) slots() []shellSlot { return shellGeometry(m.shellCols()) }

// shortPaneName is a pane's tab label in the solo header.
func shortPaneName(p pane) string {
	switch p {
	case paneSidebar:
		return "TREE"
	case paneChat:
		return "CHAT"
	case paneLesson:
		return "LESSON"
	}
	return "EDIT"
}

func (m VaultModel) updateCmdLine(msg tea.KeyMsg) (tea.Model, tea.Cmd) {
	if msg.Type != tea.KeyTab && msg.Type != tea.KeyShiftTab {
		m.cmdComp.Reset() // any other key ends the completion cycle
	}
	switch msg.Type {
	case tea.KeyTab, tea.KeyShiftTab:
		if m.promptMode != "" {
			return m, nil // path prompts have no command completion
		}
		dir := 1
		if msg.Type == tea.KeyShiftTab {
			dir = -1
		}
		cands := vaultExCmds
		if c := themeArgCandidates(m.cmdLine.Value()); c != nil {
			cands = c
		}
		if s, ok := m.cmdComp.Next(m.cmdLine.Value(), cands, dir); ok {
			m.cmdLine.SetValue(s)
			m.cmdLine.CursorEnd()
		}
		return m, nil
	case tea.KeyUp:
		if m.promptMode != "" {
			return m, nil // ex-command history stays out of path prompts
		}
		if s, ok := m.cmdHist.Prev(m.cmdLine.Value()); ok {
			m.cmdLine.SetValue(s)
			m.cmdLine.CursorEnd()
		}
		return m, nil
	case tea.KeyDown:
		if m.promptMode != "" {
			return m, nil
		}
		if s, ok := m.cmdHist.Next(); ok {
			m.cmdLine.SetValue(s)
			m.cmdLine.CursorEnd()
		}
		return m, nil
	case tea.KeyCtrlC:
		return m, tea.Quit
	case tea.KeyEnter:
		raw := strings.TrimSpace(m.cmdLine.Value())
		mode, old := m.promptMode, m.promptOld
		readerSel := m.readerSel
		m.readerSel = ""
		m.closeCmdLine()
		if mode == "search" { // "/" over the reading view
			if raw != "" {
				if m.reader.search(raw, true) {
					m.flash(m.reader.matchStatus())
				} else {
					m.flash("no match for \"" + raw + "\"")
				}
			}
			return m, nil
		}
		if mode != "" {
			return m.runNodePrompt(mode, old, raw)
		}
		if raw == "" {
			return m, nil
		}
		m.cmdHist.Record(raw)
		if sel := readerSel; sel != "" {
			// ":" from a Visual selection in the :read view: the command acts
			// on it, as on an editor Visual selection.
			m.reader.docVisual, m.reader.docVisualLine = false, false
			m.reader.clearSelect()
			m.cmdSel = &editor.Selection{Text: sel, Start: readerSelStart, Cut: readerSelStart}
			tm, cmd := m.runEx(raw)
			mm := tm.(VaultModel)
			mm.cmdSel = nil
			return mm, cmd
		}
		return m.runEx(raw)
	case tea.KeyEsc:
		m.readerSel = ""
		m.closeCmdLine()
		return m, nil
	}
	var cmd tea.Cmd
	m.cmdLine, cmd = m.cmdLine.Update(msg)
	return m, cmd
}

// readerSelStart marks a cmdSel taken from the :read view: rendered text with
// no offsets in the note's source.
const readerSelStart = -1

// closeCmdLine shuts the status-row input and restores it to ex-command mode.
func (m *VaultModel) closeCmdLine() {
	m.cmdMode = false
	m.cmdLine.Blur()
	m.cmdLine.Prompt = ":"
	m.promptMode = ""
	m.promptOld = ""
}

func (m VaultModel) openFinder(mode string) (tea.Model, tea.Cmd) {
	m.finderMode = mode
	m.finderCursor = 0
	m.finderInput.SetValue("")
	m.finderInput.CursorEnd()
	m.finderInput.Focus()
	m.refreshFinderResults()
	return m, nil
}

func (m VaultModel) updateFinder(msg tea.KeyMsg) (tea.Model, tea.Cmd) {
	switch msg.Type {
	case tea.KeyEsc:
		m.finderMode = ""
		m.finderInput.Blur()
		return m, nil
	case tea.KeyEnter:
		if len(m.finderResults) == 0 {
			return m, nil
		}
		if m.finderCursor < 0 || m.finderCursor >= len(m.finderResults) {
			m.finderCursor = 0
		}
		p := m.finderResults[m.finderCursor].path
		m.finderMode = ""
		m.finderInput.Blur()
		m.expandTo(p)
		return m, vOpenCmd(m.svc, p)
	case tea.KeyUp:
		if m.finderCursor > 0 {
			m.finderCursor--
		}
		return m, nil
	case tea.KeyDown:
		if m.finderCursor < len(m.finderResults)-1 {
			m.finderCursor++
		}
		return m, nil
	}
	var cmd tea.Cmd
	m.finderInput, cmd = m.finderInput.Update(msg)
	m.refreshFinderResults()
	if m.finderCursor >= len(m.finderResults) {
		m.finderCursor = clampMin(len(m.finderResults)-1, 0)
	}
	return m, cmd
}

func (m *VaultModel) refreshFinderResults() {
	q := strings.TrimSpace(m.finderInput.Value())
	switch m.finderMode {
	case "file":
		m.finderResults = m.findFileResults(q)
	case "grep":
		m.finderResults = m.findGrepResults(q)
	default:
		m.finderResults = nil
	}
	if m.finderCursor >= len(m.finderResults) {
		m.finderCursor = clampMin(len(m.finderResults)-1, 0)
	}
}

func (m VaultModel) findFileResults(q string) []finderResult {
	type scored struct {
		result finderResult
		score  int
	}
	rows := make([]scored, 0, len(m.notes))
	for _, n := range m.notes {
		title := n.Title
		if title == "" {
			title = strings.TrimSuffix(path.Base(n.Path), path.Ext(n.Path))
		}
		score := 0
		if q != "" {
			var ok bool
			score, ok = fuzzyScore(q, title+" "+n.Path)
			if !ok {
				continue
			}
		}
		rows = append(rows, scored{
			result: finderResult{path: n.Path, title: title, context: n.Path},
			score:  score,
		})
	}
	sort.SliceStable(rows, func(i, j int) bool {
		if rows[i].score != rows[j].score {
			return rows[i].score > rows[j].score
		}
		return strings.ToLower(rows[i].result.path) < strings.ToLower(rows[j].result.path)
	})
	out := make([]finderResult, 0, min(len(rows), 40))
	for i := 0; i < len(rows) && i < 40; i++ {
		out = append(out, rows[i].result)
	}
	return out
}

func (m VaultModel) findGrepResults(q string) []finderResult {
	q = strings.ToLower(strings.TrimSpace(q))
	if q == "" {
		return nil
	}
	var out []finderResult
	for _, meta := range m.notes {
		n, err := m.svc.OpenNote(meta.Path)
		if err != nil {
			continue
		}
		title := n.Title
		if title == "" {
			title = meta.Title
		}
		if title == "" {
			title = strings.TrimSuffix(path.Base(meta.Path), path.Ext(meta.Path))
		}
		for i, line := range strings.Split(n.Body, "\n") {
			trimmed := strings.TrimSpace(line)
			if trimmed == "" || !strings.Contains(strings.ToLower(trimmed), q) {
				continue
			}
			out = append(out, finderResult{
				path:    meta.Path,
				title:   title,
				context: itoa(i+1) + ": " + trimmed,
			})
			if len(out) >= 40 {
				return out
			}
		}
	}
	return out
}

func fuzzyScore(query, candidate string) (int, bool) {
	q := []rune(strings.ToLower(query))
	c := []rune(strings.ToLower(candidate))
	if len(q) == 0 {
		return 0, true
	}
	qi := 0
	score := 0
	streak := 0
	for i, r := range c {
		if qi >= len(q) {
			break
		}
		if r != q[qi] {
			streak = 0
			continue
		}
		score += 10 + streak*4
		if i == 0 || c[i-1] == '/' || c[i-1] == '-' || c[i-1] == '_' || c[i-1] == ' ' {
			score += 6
		}
		streak++
		qi++
	}
	if qi != len(q) {
		return 0, false
	}
	return score - len(c)/8, true
}

// openNodePrompt opens the status-row input for a node operation: "add"
// collects a path for a new note/folder under the cursor's directory; "move"
// collects the destination for a rename, prefilled with the current path.
func (m VaultModel) openNodePrompt(mode string, it sidebarItem) (tea.Model, tea.Cmd) {
	m.promptMode = mode
	m.cmdMode = true
	switch mode {
	case "add":
		base := it.id
		if !it.dir {
			base = path.Dir(it.id)
			if base == "." {
				base = ""
			}
		}
		if base != "" {
			base += "/"
		}
		m.cmdLine.Prompt = "add (end with / for a folder): "
		m.cmdLine.SetValue(base)
	case "move":
		m.promptOld = it.id
		m.cmdLine.Prompt = "move to: "
		m.cmdLine.SetValue(it.id)
	}
	m.cmdLine.CursorEnd()
	return m, m.cmdLine.Focus()
}

// runNodePrompt executes a completed node prompt: "add" creates a folder
// (trailing "/") or a markdown note (opened right away); "move" renames.
func (m VaultModel) runNodePrompt(mode, old, raw string) (tea.Model, tea.Cmd) {
	if raw == "" {
		return m, nil
	}
	switch mode {
	case "add":
		if strings.HasSuffix(raw, "/") {
			return m, vMkdirCmd(m.svc, strings.TrimSuffix(raw, "/"))
		}
		if !strings.HasSuffix(strings.ToLower(raw), ".md") {
			raw += ".md"
		}
		m.expandTo(raw)
		return m, vSaveOpenCmd(m.svc, raw, "")
	case "move":
		if raw == old {
			return m, nil
		}
		return m, vRenameCmd(m.svc, old, raw)
	}
	return m, nil
}

// confirmDelete arms the y/n confirmation for the space-marked rows, or for
// the cursor row when nothing is marked. The question renders in the status
// bar until the next key answers it.
func (m VaultModel) confirmDelete(it sidebarItem) (tea.Model, tea.Cmd) {
	targets := make([]string, 0, len(m.marked))
	for p := range m.marked {
		targets = append(targets, p)
	}
	sort.Strings(targets)
	if len(targets) == 0 {
		targets = []string{it.id}
	}
	m.confirmDel = targets
	return m, nil
}

// openCmdLineWith opens the ":" prompt prefilled with text (the palette uses
// it for commands that need arguments).
func (m VaultModel) openCmdLineWith(text string) (tea.Model, tea.Cmd) {
	m.readerSel = "" // set again by the :read view's ":" when a selection is on
	m.cmdMode = true
	m.promptMode = ""
	m.cmdLine.SetValue(text)
	m.cmdLine.CursorEnd()
	m.cmdHist.Open()
	return m, m.cmdLine.Focus()
}

// runEx dispatches a vault ex-command (without the leading colon) through the
// command table (commands_vault.go).
func (m VaultModel) runEx(raw string) (tea.Model, tea.Cmd) {
	if tm, cmd, ok := vaultCmds.dispatch(m, raw); ok {
		if tm == nil {
			return m, nil
		}
		return tm, cmd
	}
	m.flash("unknown command: :" + raw + "  (⌃p lists every command)")
	return m, nil
}

// cmdFold toggles the notes pane. Folding the focused pane moves focus to the
// editor so keys never vanish into a hidden pane.
func (m VaultModel) cmdFold() (tea.Model, tea.Cmd) {
	m.sidebarCollapsed = !m.sidebarCollapsed
	var cmd tea.Cmd
	if !m.sidebarCollapsed {
		// Unfolding is normally followed by tree navigation, so make the newly
		// visible pane ready for j/k immediately.
		cmd = m.setFocus(paneSidebar)
	} else if m.focus == paneSidebar {
		cmd = m.setFocus(paneEditor)
	}
	m.layout()
	if m.sidebarCollapsed {
		m.flash("Notes pane folded — :fold to bring it back")
	}
	return m, cmd
}

// cmdChat toggles the chat pane; the editor takes the freed width. Hiding the
// focused chat moves focus to the editor so keys never vanish into a hidden
// pane; anything that focuses the chat later (":paste", ":ask", a click on
// it) unfolds it again via setFocus.
func (m VaultModel) cmdChat() (tea.Model, tea.Cmd) {
	m.chatCollapsed = !m.chatCollapsed
	var cmd tea.Cmd
	if m.chatCollapsed && m.focus == paneChat {
		cmd = m.setFocus(paneEditor)
	}
	m.layout()
	if m.chatCollapsed {
		m.flash("Chat pane hidden — :chat to bring it back")
	}
	return m, cmd
}

// cmdResizeEditor nudges the editor/chat split by delta percentage points
// (":compact" grows the chat, ":wide" grows the editor), clamps, and re-flows.
func (m VaultModel) cmdResizeEditor(delta int) (tea.Model, tea.Cmd) {
	prev := m.editorBias
	m.editorBias = clampRange(m.editorBias+delta, -editorBiasMax, editorBiasMax)
	if m.editorBias == prev {
		edge := "widest"
		if delta < 0 {
			edge = "narrowest"
		}
		m.flash("Editor already at its " + edge + " — chat can't go further")
		return m, nil
	}
	m.layout()
	switch {
	case m.editorBias < 0:
		m.flash("Editor narrowed — more room for chat (:wide to grow it back)")
	case m.editorBias > 0:
		m.flash("Editor widened (:compact to give chat more room)")
	default:
		m.flash("Editor/chat split reset to default")
	}
	return m, nil
}

// submitEditor handles Ctrl-S / :submit: in study mode it grades the answer,
// otherwise it saves the open note.
func (m VaultModel) submitEditor() (tea.Model, tea.Cmd) {
	if m.studyMode {
		return m.gradeEssay()
	}
	if m.current == "" {
		return m, nil
	}
	return m, vSaveCmd(m.svc, m.current, m.editor.Value())
}

// startEssay begins an essay study on the current note. The editor is cleared to
// hold the learner's answer; autosave to the note is suspended.
func (m VaultModel) startEssay(prompt string) (tea.Model, tea.Cmd) {
	if m.current == "" {
		m.flash("open a note first, then :essay to study it")
		return m, nil
	}
	// Persist any edits to the note before repurposing the editor.
	_, _ = m.svc.SaveNote(m.current, m.editor.Value())
	if prompt == "" {
		prompt = "Explain " + m.currentTitle + " in your own words."
	}
	m.studyMode = true
	m.studyPrompt = prompt
	*m.curPath = "" // suspend note autosave while answering
	m.editor.SetValue("")
	m.layout() // the pinned prompt header's height depends on the prompt
	m.chat.append(roleSystem, "— essay study started — write your answer under the prompt in the editor, then :grade (or Ctrl-S); :answer reveals a model answer —")
	return m, m.setFocus(paneEditor)
}

func (m VaultModel) gradeEssay() (tea.Model, tea.Cmd) {
	if !m.studyMode {
		m.flash("not studying — :essay to start")
		return m, nil
	}
	answer := strings.TrimSpace(m.editor.Value())
	if answer == "" {
		m.flash("write an answer first")
		return m, nil
	}
	m.pending++
	m.loadKind = "grading"
	return m, vEssayCmd(m.svc, m.studyPrompt, answer)
}

// revealAnswer shows a model answer for the current essay prompt (the learner
// explicitly asked, so revealing is fine — unlike grading feedback).
func (m VaultModel) revealAnswer() (tea.Model, tea.Cmd) {
	if !m.studyMode {
		m.flash("not studying — :essay to start, then :answer to see a model answer")
		return m, nil
	}
	m.pending++
	m.loadKind = "writing model answer"
	return m, vAnswerCmd(m.svc, m.studyPrompt)
}

func (m VaultModel) endEssay() (tea.Model, tea.Cmd) {
	if !m.studyMode {
		return m, nil
	}
	m.studyMode = false
	m.chat.append(roleSystem, "— essay study ended —")
	if m.current != "" {
		return m, vOpenCmd(m.svc, m.current)
	}
	return m, nil
}

// flash shows transient feedback in the status bar for a few seconds.
func (m *VaultModel) flash(s string) {
	if s == "" {
		return
	}
	m.notice = s
	m.noticeAt = time.Now()
}

// switchNoteChat swaps the chat pane to the opened note's own transcript and
// tutor conversation, saving the outgoing note's first. Reopening a note brings
// its past study activity back; a first visit starts a clean pane with a header.
func (m *VaultModel) switchNoteChat(n core.Note) {
	if n.Path == m.current {
		return
	}
	if m.current != "" {
		m.chatByNote[m.current] = m.chat.snapshot()
		m.histByNote[m.current] = m.chatHist
	}
	_ = saveChats(m.cfg.DataDir, m.chatByNote, m.histByNote) // best-effort checkpoint
	saved, visited := m.chatByNote[n.Path]
	m.chat.restore(saved)
	m.chatHist = m.histByNote[n.Path]
	if !visited {
		m.chat.append(roleSystem, "— "+n.Title+" —")
	}
}

// chatContext describes what the learner is looking at — the open note (and,
// during essay study, the prompt plus their draft answer) — so chat replies
// stay grounded in the current material.
func (m VaultModel) chatContext() string {
	var b strings.Builder
	// Lead with the focused excerpt (the subject of a :ask/:discuss thread) so
	// it ALWAYS survives context clamping — the note body that follows may be
	// trimmed, but the excerpt the learner is asking about must not be.
	if m.focusExcerpt != "" {
		b.WriteString("The learner has SELECTED this excerpt and wants the whole conversation " +
			"focused on it. Keep grounding every reply in it:\n```\n" + m.focusExcerpt + "\n```\n\n")
	}
	if m.current == "" {
		return strings.TrimSpace(b.String())
	}
	b.WriteString("Current note — " + m.currentTitle + "\n")
	if m.studyMode {
		b.WriteString("\nEssay prompt: " + m.studyPrompt + "\n")
		b.WriteString("Learner's draft answer:\n" + m.editor.Value() + "\n")
		if n, err := m.svc.OpenNote(m.current); err == nil {
			b.WriteString("\nNote content:\n" + n.Body)
		}
	} else {
		b.WriteString("\nNote content (as in the learner's editor):\n" + m.editor.Value())
	}
	return strings.TrimSpace(b.String())
}

// submitChat sends the chat input to the tutor, streaming the reply into the
// transcript. Normally it is grounded in the open note / study state; during
// a :course intake it continues the requirements interview instead.
func (m VaultModel) submitChat() (tea.Model, tea.Cmd) {
	if m.streaming {
		m.flash("meari is still replying — one question at a time")
		return m, nil
	}
	text, ok := m.chat.submit()
	if !ok {
		return m, nil
	}
	m.chat.append(roleUser, text)
	if m.courseIntake {
		m.courseHist = append(m.courseHist, tutor.ChatTurn{Role: "user", Content: text})
	} else {
		m.chatHist = append(m.chatHist, tutor.ChatTurn{Role: "user", Content: text})
	}
	return m.streamReply()
}

// cmdAsk routes a selected passage into the chat to discuss it with the tutor.
// From the editor's Visual mode, ":ask" (or ":discuss") grounds the
// conversation on the selection — it stays the topic across follow-ups until
// another note is opened. With a trailing question (":ask why is this vague?")
// the question is sent right away; without one, focus moves to the chat input
// so the learner can type. Polishing it instead is just :polish/:edit on the
// same selection.
func (m VaultModel) cmdAsk(question string) (tea.Model, tea.Cmd) {
	if m.streaming {
		m.flash("meari is still replying — try again in a moment")
		return m, nil
	}
	question = strings.TrimSpace(question)
	if m.cmdSel != nil && strings.TrimSpace(m.cmdSel.Text) != "" {
		m.focusExcerpt = m.cmdSel.Text
		preview := firstLine(m.focusExcerpt)
		if len(preview) > 50 {
			preview = preview[:50] + "…"
		}
		m.chat.append(roleSystem, "— discussing this excerpt: \""+preview+"\" — ask away (it stays the topic until you open another note) —")
	} else if question == "" && m.focusExcerpt == "" {
		m.flash("select text in the editor first, or :ask <your question>")
		return m, nil
	}
	if question == "" {
		return m, m.setFocus(paneChat) // let the learner type their question
	}
	m.chat.append(roleUser, question)
	m.chatHist = append(m.chatHist, tutor.ChatTurn{Role: "user", Content: question})
	tm, cmd := m.streamReply()
	mm := tm.(VaultModel)
	return mm, tea.Batch(mm.setFocus(paneChat), cmd)
}

// cmdCapture saves the tutor Q&A about this lecture into the learner's own
// companion note ("My Notes/<Lecture Title>.md"). ":capture" takes the last
// question and answer; ":capture all" takes the whole conversation. The lecture
// itself is never modified — the companion note [[wikilink]]s back to it, so it
// shows up in the lecture's backlinks panel and survives :revise.
func (m VaultModel) cmdCapture(args string) (tea.Model, tea.Cmd) {
	if m.current == "" {
		m.flash("open a lecture first — :capture saves its Q&A to your notes")
		return m, nil
	}
	arg := strings.ToLower(strings.TrimSpace(args))
	if arg != "" && arg != "all" {
		m.flash("usage: :capture (last Q&A) · :capture all — to reorganize them, :weave")
		return m, nil
	}

	var exs []qaExchange
	if arg == "all" {
		exs = allExchanges(m.chatHist)
	} else if ex, ok := lastExchange(m.chatHist); ok {
		exs = []qaExchange{ex}
	}
	if len(exs) == 0 {
		m.flash("nothing to capture yet — ask meari a question first")
		return m, nil
	}

	title := m.currentTitle
	if strings.TrimSpace(title) == "" {
		title = m.current
	}
	path := companionPath(title)

	// Start from the existing companion note, or a fresh one linking back to
	// the lecture. A missing note is not an error: this is its first capture.
	body := newCompanionBody(title)
	if n, err := m.svc.OpenNote(path); err == nil {
		body = n.Body
	}
	body = appendCapture(body, formatExchanges(exs))

	if _, err := m.svc.SaveNote(path, body); err != nil {
		m.flash("could not save notes: " + err.Error())
		return m, nil
	}
	// Keep the editor in sync when the companion note is the one on screen.
	if path == m.current {
		m.editor.SetValue(body)
	}

	what := "last Q&A"
	if arg == "all" {
		what = itoa(len(exs)) + " exchanges"
	}
	m.chat.append(roleSystem, "✓ captured the "+what+" to "+path)
	m.flash("✓ captured to " + path)
	return m, vListCmd(m.svc) // refresh the tree so a first capture shows up
}

// cmdWeave rewrites the companion note for this lecture — a chronological pile
// of captured Q&A — into organized study notes. The result streams into the
// chat as a PROPOSAL: :apply writes it, :discard drops it, reusing the same
// review flow as :polish.
func (m VaultModel) cmdWeave(instruction string) (tea.Model, tea.Cmd) {
	instruction = strings.TrimSpace(instruction)
	switch {
	case m.svc.Offline():
		m.flash("weaving needs an AI provider — :capture still works offline")
		return m, nil
	case m.studyMode:
		m.flash("not while studying — :done first, then :weave")
		return m, nil
	case m.streaming || m.courseCh != nil:
		m.flash("busy — try :weave again in a moment")
		return m, nil
	case m.pendingEdit != "":
		m.flash("you already have a proposed edit — :apply or :discard it first")
		return m, nil
	}

	// Weave the companion note for the open lecture — or the open note itself
	// when the learner is already looking at their capture note.
	title := m.currentTitle
	if strings.TrimSpace(title) == "" {
		title = m.current
	}
	path := companionPath(title)
	if strings.HasPrefix(m.current, companionDir+"/") {
		path = m.current
	}
	n, err := m.svc.OpenNote(path)
	if err != nil {
		m.flash("no captured notes yet — :capture something first")
		return m, nil
	}
	if strings.TrimSpace(n.Body) == "" {
		m.flash("your notes for this lecture are empty — :capture something first")
		return m, nil
	}

	m.pending++
	m.loadKind = "weaving notes"
	m.streaming = true
	m.streamStopping = false
	m.polishing = true // the stream's result becomes pendingEdit
	m.pendingEditPath = path
	m.pendingSel = nil
	m.pendingDetached = true // applies to `path`, not the open editor

	m.chat.append(roleSystem, "▶ weaving "+path+" into organized notes — :apply to use it · :discard to drop it")
	m.chat.beginStream()

	svc, body, instr := m.svc, n.Body, instruction
	ctx, cancel := context.WithCancel(context.Background())
	m.streamCancel = cancel
	ch, cmd := startChatStream(ctx, func(ctx context.Context, onDelta func(string)) (string, error) {
		return svc.WeaveNotes(ctx, body, instr, onDelta)
	})
	m.streamCh = ch
	// Deliberately NOT opening the companion note: switching notes would swap
	// the chat transcript and wipe this stream mid-flight. The learner reviews
	// the proposal right where they were studying.
	return m, tea.Batch(cmd, m.setFocus(paneChat))
}

// explainPrompt is the canned question :explain sends about the selection.
const explainPrompt = "Explain the selected text in simple words, as if to someone new to the " +
	"subject. Keep it short, avoid jargon, and give one concrete example if it helps."

// cmdExplain asks the tutor for a plain-words explanation of the selected
// text: the editor's Visual selection (":explain" typed from Visual mode) or,
// failing that, the transcript's mouse-drag selection.
func (m VaultModel) cmdExplain() (tea.Model, tea.Cmd) {
	sel := ""
	if m.cmdSel != nil {
		sel = strings.TrimSpace(m.cmdSel.Text)
	}
	if sel == "" {
		if t, ok := m.chat.selectionText(); ok {
			sel = strings.TrimSpace(t)
		}
	}
	if sel == "" {
		m.flash("select text first — Visual in the editor, or drag over the chat, then :explain")
		return m, nil
	}
	m.cmdSel = &editor.Selection{Text: sel} // cmdAsk pins it as the excerpt
	return m.cmdAsk(explainPrompt)
}

// groundHistory returns a copy of the chat history with a :ask/:discuss
// excerpt pinned to the LATEST user turn. The selection rides in the system
// context too, but small models drift away from far-off system text after a
// few turns; keeping it adjacent to the current question is what holds the
// discussion on the selected passage. The input slice and m.chatHist are left
// unchanged (the transcript stays clean).
func groundHistory(hist []tutor.ChatTurn, excerpt string) []tutor.ChatTurn {
	out := append([]tutor.ChatTurn(nil), hist...)
	if excerpt == "" || len(out) == 0 || out[len(out)-1].Role != "user" {
		return out
	}
	out[len(out)-1].Content = "About the excerpt I selected:\n```\n" +
		excerpt + "\n```\n\n" + out[len(out)-1].Content
	return out
}

// streamReply starts streaming one tutor reply over the active conversation:
// the requirements interview during a :course intake (its own system prompt,
// via CourseIntakeStream), the note-grounded tutor chat otherwise.
func (m VaultModel) streamReply() (tea.Model, tea.Cmd) {
	m.pending++
	m.loadKind = "meari thinking"
	m.streaming = true
	m.streamStopping = false
	m.chat.beginStream()

	svc := m.svc
	var ch chan streamChunkMsg
	var cmd tea.Cmd
	ctx, cancel := context.WithCancel(context.Background())
	m.streamCancel = cancel
	if m.courseIntake {
		seed := m.courseSeed
		hist := append([]tutor.ChatTurn(nil), m.courseHist...) // copy: the goroutine outlives this Update
		ch, cmd = startChatStream(ctx, func(ctx context.Context, onDelta func(string)) (string, error) {
			return svc.CourseIntakeStream(ctx, seed, hist, onDelta)
		})
	} else {
		ctxText := m.chatContext()
		hist := groundHistory(m.chatHist, m.focusExcerpt)
		ch, cmd = startChatStream(ctx, func(ctx context.Context, onDelta func(string)) (string, error) {
			return svc.ChatStream(ctx, ctxText, hist, onDelta)
		})
	}
	m.streamCh = ch
	return m, cmd
}

func (m VaultModel) stopStream() (tea.Model, tea.Cmd) {
	if !m.streaming {
		return m, nil
	}
	if m.streamCancel != nil {
		m.streamCancel()
	}
	m.streamStopping = true
	m.loadKind = "stopping tutor"
	m.chat.append(roleSystem, "— stopping tutor reply —")
	return m, nil
}

// handleStreamChunk advances a streaming tutor reply. The end of an intake
// reply is checked for the course_request JSON that starts the build.
func (m VaultModel) handleStreamChunk(msg streamChunkMsg) (tea.Model, tea.Cmd) {
	if m.streamStopping {
		if msg.done || msg.err != nil {
			m.pending--
			m.streaming = false
			m.streamStopping = false
			m.polishing = false
			m.streamCancel = nil
			m.chat.append(roleSystem, "— tutor reply stopped —")
			return m, nil
		}
		return m, listenStream(m.streamCh)
	}
	if msg.err != nil {
		m.pending--
		m.streaming = false
		m.polishing = false
		m.streamCancel = nil
		m.chat.failStream("⚠ chat failed: " + msg.err.Error())
		return m, nil
	}
	if msg.done {
		m.pending--
		m.streaming = false
		m.streamCancel = nil
		if m.polishing {
			m.polishing = false
			m.pendingEdit = msg.full
			target := "the note"
			if m.pendingDetached {
				target = m.pendingEditPath
			}
			m.chat.append(roleSystem, "— proposal ready · :apply to write "+target+" · :discard to drop —")
			m.flash("proposal ready — :apply or :discard")
			return m, nil
		}
		if m.courseIntake {
			m.courseHist = append(m.courseHist, tutor.ChatTurn{Role: "assistant", Content: msg.full})
			if req, ok := core.ParseCourseRequest(msg.full); ok {
				m.courseIntake = false
				req.NotePath = m.courseSeed
				return m.startCourseGen(req)
			}
			return m, nil
		}
		m.chatHist = append(m.chatHist, tutor.ChatTurn{Role: "assistant", Content: msg.full})
		return m, nil
	}
	m.chat.appendStream(msg.delta)
	return m, listenStream(m.streamCh)
}

// --- :course — intake interview + agentic build ---

// cmdCourse starts building a course from the open note: ":course" opens the
// requirements interview in the chat pane; ":course defaults" (or running
// offline) skips straight to the defaults — incremental, comprehensive, with
// the linked notes included.
func (m VaultModel) cmdCourse(args string) (tea.Model, tea.Cmd) {
	if m.current == "" {
		m.flash("open a note first — :course builds a course from it")
		return m, nil
	}
	if m.courseCh != nil {
		m.flash("a course is already being built")
		return m, nil
	}
	if m.streaming {
		m.flash("meari is still replying — try :course again in a moment")
		return m, nil
	}
	m.courseSeed = m.current
	if strings.EqualFold(strings.TrimSpace(args), "defaults") || m.svc.Offline() {
		if m.svc.Offline() {
			m.chat.append(roleSystem, "— offline: building the course with defaults —")
		}
		return m.startCourseGen(core.CourseRequest{NotePath: m.courseSeed, IncludeLinked: true})
	}

	m.courseIntake = true
	m.courseHist = []tutor.ChatTurn{{Role: "user", Content: "I want to build a course from this note."}}
	m.chat.append(roleSystem, "— course intake: answer in the chat, say \"defaults\" to skip, esc to cancel —")
	tm, cmd := m.streamReply()
	mm := tm.(VaultModel)
	return mm, tea.Batch(mm.setFocus(paneChat), cmd)
}

// startCourseGen launches the agentic pipeline, pumping its progress lines
// into the chat pane.
func (m VaultModel) startCourseGen(req core.CourseRequest) (tea.Model, tea.Cmd) {
	m.pending++
	m.loadKind = "building course"
	m.chat.append(roleSystem, "▶ building the course…")
	ch := make(chan tea.Msg, 16)
	m.courseCh = ch
	svc := m.svc
	go func() {
		meta, err := svc.GenerateCourse(context.Background(), req, func(line string) {
			ch <- vCourseProgressMsg{line: line}
		})
		ch <- vCourseDoneMsg{meta: meta, err: err}
	}()
	return m, listenCourse(ch)
}

// cmdRevise improves an existing course: ":revise" with a course note open
// (its manifest or any lesson inside meari-course/<X>/), optionally followed
// by free-form feedback, e.g. ":revise make module 2 harder, add more code".
func (m VaultModel) cmdRevise(feedback string) (tea.Model, tea.Cmd) {
	if m.courseCh != nil {
		m.flash("a course is already being built")
		return m, nil
	}
	key, ok := courseKeyOf(m.current)
	if !ok {
		m.flash("open a course first (its course.md, or any of its lessons) — then :revise")
		return m, nil
	}
	m.pending++
	m.loadKind = "revising course"
	m.chat.append(roleSystem, "▶ revising the course…")
	ch := make(chan tea.Msg, 16)
	m.courseCh = ch
	svc := m.svc
	go func() {
		meta, err := svc.ReviseCourse(context.Background(), key, strings.TrimSpace(feedback),
			func(line string) { ch <- vCourseProgressMsg{line: line} })
		ch <- vCourseDoneMsg{meta: meta, err: err}
	}()
	return m, listenCourse(ch)
}

// cmdPublish copies the open course — its manifest plus every linked topic
// note — into the publish directory as a self-contained folder, meant to be
// shared through a git repository. ":publish <dir>" overrides the configured
// destination. The original course stays put; publishing again refreshes the
// shared copy.
func (m VaultModel) cmdPublish(args string) (tea.Model, tea.Cmd) {
	key, ok := courseKeyOf(m.current)
	if !ok {
		m.flash("open a course first (its course.md, or any of its lessons) — then :publish")
		return m, nil
	}
	dest := strings.TrimSpace(args)
	if dest == "" {
		dest = m.cfg.PublishDir
	} else if strings.HasPrefix(dest, "~/") {
		if home, err := os.UserHomeDir(); err == nil {
			dest = filepath.Join(home, dest[2:])
		}
	}
	m.pending++
	m.loadKind = "publishing course"
	return m, vPublishCmd(m.svc, key, dest)
}

// --- :polish / :edit — AI note editing ---

// cmdPolish streams an AI rewrite of the open note into the chat for review.
// instruction is free-form (":edit make this concise") or empty (":polish",
// which uses core.DefaultPolishInstruction). The result waits in pendingEdit
// until :apply writes it back, so nothing is changed until the learner agrees.
func (m VaultModel) cmdPolish(instruction string) (tea.Model, tea.Cmd) {
	switch {
	case m.cmdSel != nil && m.cmdSel.Start == readerSelStart:
		// A :read selection is rendered text with no place in the markdown
		// source, so it can't be replaced in place; don't silently fall back
		// to rewriting the whole note either.
		m.flash("the reading view can't edit a passage — i back to the editor, select it with v, then :polish / :edit")
		return m, nil
	case m.current == "":
		m.flash("open a note first — :polish edits the open note")
		return m, nil
	case m.studyMode:
		m.flash("not while studying — :done first, then :polish")
		return m, nil
	case m.svc.Offline():
		m.flash("polishing needs an AI provider — set one up, then :polish")
		return m, nil
	case m.streaming || m.courseCh != nil:
		m.flash("busy — try :polish again in a moment")
		return m, nil
	case m.pendingEdit != "":
		m.flash("you already have a proposed edit — :apply or :discard it first")
		return m, nil
	}
	m.pending++
	m.loadKind = "polishing"
	m.streaming = true
	m.streamStopping = false
	m.polishing = true
	m.pendingEditPath = m.current

	// Scope to the Visual selection when the command came from one; otherwise
	// the whole note.
	body := m.editor.Value()
	target := "note"
	m.pendingSel = nil
	if m.cmdSel != nil && strings.TrimSpace(m.cmdSel.Text) != "" {
		body = m.cmdSel.Text
		sel := *m.cmdSel
		m.pendingSel = &sel
		target = "selection"
	}
	verb := "polishing"
	if strings.TrimSpace(instruction) != "" {
		verb = "editing"
	}
	m.chat.append(roleSystem, "▶ "+verb+" the "+target+" — :apply to use the result · :discard to drop it")
	m.chat.beginStream()

	svc, instr := m.svc, instruction
	ctx, cancel := context.WithCancel(context.Background())
	m.streamCancel = cancel
	ch, cmd := startChatStream(ctx, func(ctx context.Context, onDelta func(string)) (string, error) {
		return svc.PolishNote(ctx, body, instr, onDelta)
	})
	m.streamCh = ch
	return m, tea.Batch(m.setFocus(paneChat), cmd)
}

// cmdApplyEdit writes the pending AI rewrite back into the editor as one
// undoable change (u reverts it) and saves the note.
func (m VaultModel) cmdApplyEdit() (tea.Model, tea.Cmd) {
	if m.pendingEdit == "" {
		m.flash("nothing to apply — :polish or :edit first")
		return m, nil
	}
	if m.pendingDetached {
		path, body := m.pendingEditPath, m.pendingEdit
		m.pendingEdit, m.pendingSel, m.pendingDetached = "", nil, false
		if _, err := m.svc.SaveNote(path, body); err != nil {
			m.flash("could not save " + path + ": " + err.Error())
			return m, nil
		}
		if path == m.current { // keep the editor in sync if it happens to be open
			m.editor.SetValue(body)
		}
		m.chat.append(roleSystem, "— woven notes written to "+path+" —")
		m.flash("notes updated — " + path)
		return m, vListCmd(m.svc)
	}
	if m.current != m.pendingEditPath {
		m.pendingEdit, m.pendingSel = "", nil
		m.flash("the proposed edit was for another note — discarded")
		return m, nil
	}
	if m.pendingSel != nil {
		// Selection edit: replace just that span, and only if it's unchanged.
		if !m.editor.ReplaceRange(m.pendingSel.Start, m.pendingSel.Cut, m.pendingEdit, m.pendingSel.Text) {
			m.pendingEdit, m.pendingSel = "", nil
			m.flash("the note changed under the selection — edit discarded")
			return m, nil
		}
	} else {
		m.editor.ReplaceAll(m.pendingEdit)
	}
	body := m.editor.Value()
	m.pendingEdit, m.pendingSel, m.pendingDetached = "", nil, false
	m.chat.append(roleSystem, "— edit applied · press u in the editor to undo —")
	m.flash("note updated — u to undo")
	return m, tea.Batch(m.setFocus(paneEditor), vSaveCmd(m.svc, m.current, body))
}

// cmdDiscardEdit drops a pending AI rewrite without touching the note.
func (m VaultModel) cmdDiscardEdit() (tea.Model, tea.Cmd) {
	if m.pendingEdit == "" {
		m.flash("no proposed edit to discard")
		return m, nil
	}
	m.pendingEdit, m.pendingSel, m.pendingDetached = "", nil, false
	m.chat.append(roleSystem, "— proposed edit discarded —")
	m.flash("edit discarded")
	return m, nil
}

// courseKeyOf maps a note path inside meari-course/<X>/ to that course's
// manifest path.
func courseKeyOf(notePath string) (string, bool) {
	parts := strings.Split(notePath, "/")
	if len(parts) < 3 || parts[0] != core.CourseDir {
		return "", false
	}
	return parts[0] + "/" + parts[1] + "/course.md", true
}

func listenCourse(ch chan tea.Msg) tea.Cmd {
	return func() tea.Msg { return <-ch }
}

func (m VaultModel) forwardToFocus(msg tea.Msg) (tea.Model, tea.Cmd) {
	if m.cmdMode {
		var cmd tea.Cmd
		m.cmdLine, cmd = m.cmdLine.Update(msg)
		return m, cmd
	}
	switch m.focus {
	case paneEditor:
		tm, cmd := m.editor.Update(msg)
		m.editor = tm.(editor.Model)
		return m, cmd
	case paneChat:
		var cmd tea.Cmd
		m.chat, cmd = m.chat.Update(msg)
		return m, cmd
	}
	return m, nil
}

func (m *VaultModel) setFocus(p pane) tea.Cmd {
	// Focusing the hidden chat (":paste", ":ask", a tutor reply…) unfolds it —
	// keys must never land in a pane that isn't on screen.
	if p == paneChat && m.chatCollapsed {
		m.chatCollapsed = false
		m.layout()
	}
	m.editor.Blur()
	m.chat.blur()
	m.reader.blur()
	m.sidebar.focused = false
	prev := m.focus
	m.focus = p
	if m.solo() && prev != p {
		m.layout() // the shown pane follows focus
	}
	switch p {
	case paneEditor:
		if m.reading {
			return m.reader.focus()
		}
		return m.editor.Focus()
	case paneChat:
		return m.chat.focus()
	case paneSidebar:
		m.sidebar.focused = true
	}
	return nil
}

// rebuildSidebar groups notes by subject into selectable rows (id = note path).
func (m *VaultModel) rebuildSidebar() {
	// Group entries under their parent directory, then walk the tree depth-
	// first from the root, emitting only rows whose ancestors are expanded.
	// Directories sort before files at each level, NERDTree/Obsidian-style.
	children := map[string][]core.TreeEntry{}
	for _, e := range m.tree {
		parent := path.Dir(e.Path)
		if parent == "." {
			parent = ""
		}
		children[parent] = append(children[parent], e)
	}
	for _, ents := range children {
		sort.SliceStable(ents, func(i, j int) bool {
			if ents[i].Dir != ents[j].Dir {
				return ents[i].Dir
			}
			return strings.ToLower(ents[i].Name) < strings.ToLower(ents[j].Name)
		})
	}

	var items []sidebarItem
	var walk func(dir string, depth int)
	walk = func(dir string, depth int) {
		for _, e := range children[dir] {
			items = append(items, sidebarItem{
				id:       e.Path,
				title:    e.Name,
				depth:    depth,
				dir:      e.Dir,
				expanded: m.expanded[e.Path],
				marked:   m.marked[e.Path],
				active:   !e.Dir && e.Path == m.current,
			})
			if e.Dir && m.expanded[e.Path] {
				walk(e.Path, depth+1)
			}
		}
	}
	// The vault root is always shown first (NERDTree-style): a directory you
	// can add notes into — the default home for new notes — but never move,
	// delete, or mark. Its real entries nest one level under it. Fold state
	// lives under the "" key in m.expanded (seeded open in newVaultModel).
	rootOpen := m.expanded[vaultRootID]
	items = append(items, sidebarItem{
		id:       vaultRootID,
		title:    vaultRootLabel,
		dir:      true,
		root:     true,
		expanded: rootOpen,
	})
	if rootOpen {
		walk("", 1)
	}
	m.sidebar.setItems(items)
}

// vaultRootID is the synthetic sidebar id (and m.expanded key) of the vault-
// root row. The empty path is the vault root and can never name a real entry.
const vaultRootID = ""

// vaultRootLabel is the display name of the vault-root sidebar row. It is a
// fixed generic label on purpose — NOT the configured directory's base name —
// so the learner's real (possibly personal) vault path never shows on screen.
const vaultRootLabel = "vault"

// expandTo unfolds every ancestor directory of relPath so its row is visible
// after the next sidebar rebuild.
func (m *VaultModel) expandTo(relPath string) {
	for d := path.Dir(relPath); d != "." && d != "/" && d != ""; d = path.Dir(d) {
		m.expanded[d] = true
	}
}

// --- layout & view ---

func (m *VaultModel) layout() {
	if m.width <= 0 || m.height <= 0 {
		return
	}
	m.cmdLine.Width = m.width - 4
	// Top bar + status line, then one header row per pane.
	m.contentH = max(1, m.height-shellChromeRows-1)
	n := len(m.visiblePanes())
	contentW := max(3, m.width-separatorCells(n)-n*paneGutter)
	// The configured split is the base; :compact / :wide shift it live.
	chatPct := clampRange(m.cfg.ChatPct(32)-m.editorBias, 15, 75)
	m.sidebarW = 0
	if !m.sidebarCollapsed {
		m.sidebarW = clampRange(contentW*m.cfg.SidebarPct(22)/100, 12, 40)
	}
	m.chatW = 0
	if !m.chatCollapsed {
		m.chatW = clampMin(contentW*chatPct/100, 16)
	}
	m.editorW = clampMin(contentW-m.sidebarW-m.chatW, 10)
	if m.solo() { // the shown pane takes the whole row
		full := m.width - paneGutter
		switch m.focus {
		case paneSidebar:
			m.sidebarW = full
		case paneChat:
			m.chatW = full
		default:
			m.editorW = full
		}
	}

	m.sidebar.setSize(m.sidebarW, m.contentH)
	m.finderInput.Width = max(20, m.width-18)
	reserved := len(m.essayHeaderLines(m.editorW)) + len(m.backlinkFooterLines(m.editorW))
	m.editor.SetSize(m.editorW, max(1, m.contentH-reserved))
	if m.reading {
		m.reader.setSize(m.editorW, max(1, m.contentH-len(m.backlinkFooterLines(m.editorW))))
	}
	if !m.chatCollapsed {
		m.chat.setSize(m.chatW, m.contentH)
	}
}

func (m VaultModel) View() string {
	if m.width == 0 {
		return "starting…"
	}
	if m.width < 60 || m.height < 16 {
		return "Terminal too small — please enlarge to at least 60×16."
	}
	if m.finderMode != "" {
		return lipgloss.Place(m.width, m.height, lipgloss.Center, lipgloss.Center, m.finderView())
	}
	if m.help.open {
		return lipgloss.Place(m.width, m.height, lipgloss.Center, lipgloss.Center, m.help.view(m.width, m.height))
	}
	if m.palette.open {
		return lipgloss.Place(m.width, m.height, lipgloss.Center, lipgloss.Center, m.palette.view(m.width, m.height))
	}
	cols := m.shellCols()
	bodies := map[pane]string{}
	for _, c := range cols {
		for _, p := range c.panes {
			switch p.id {
			case paneSidebar:
				bodies[p.id] = m.sidebarBody()
			case paneEditor:
				bodies[p.id] = m.editorPaneView(c.w)
			case paneChat:
				bodies[p.id] = m.chat.view()
			}
		}
	}
	frame := lipgloss.JoinVertical(lipgloss.Left,
		m.titleView(),
		renderShellPanes(cols, bodies, m.focus, m.contentH+1),
		m.statusView())
	return lipgloss.NewStyle().MaxWidth(m.width).MaxHeight(m.height).Render(frame)
}

// sidebarBody is the tree, or a pointer to what to do when the vault is empty.
func (m VaultModel) sidebarBody() string {
	if len(m.sidebar.items) == 0 {
		return hintStyle.Render("Empty vault.\n\n:new <title>\n:learn <topic>")
	}
	return m.sidebar.view()
}

// essayHeaderLines wraps the active essay prompt to the pane width as pinned
// "> " lines shown above the answer buffer.
func (m VaultModel) essayHeaderLines(w int) []string {
	if !m.studyMode || strings.TrimSpace(m.studyPrompt) == "" {
		return nil
	}
	return taskCard("ESSAY", ":grade · :answer · :done", m.studyPrompt, w, false, maxPromptHeaderLines)
}

func (m VaultModel) editorPaneView(w int) string {
	if m.current == "" && !m.studyMode && m.editor.Value() == "" {
		return emptyNoteView()
	}
	if m.reading {
		return strings.Join(append([]string{m.reader.view()}, m.backlinkFooterLines(w)...), "\n")
	}
	lines := m.essayHeaderLines(w)
	lines = append(lines, m.editor.View())
	lines = append(lines, m.backlinkFooterLines(w)...)
	return strings.Join(lines, "\n")
}

// emptyNoteView fills the editor slot when no note is open with the ways to
// get one, instead of a blank buffer.
func emptyNoteView() string {
	rows := []string{
		"",
		"  No note open",
		"",
		"  ,ff        find a note",
		"  ,fg        search note contents",
		"  :new       start a new note",
		"  :learn X   have the tutor write a lesson on X",
	}
	return hintStyle.Render(strings.Join(rows, "\n"))
}

func (m VaultModel) finderView() string {
	title := "Find files"
	hint := ",ff · type to filter · enter open · esc close"
	empty := "no notes"
	if m.finderMode == "grep" {
		title = "Find contents"
		hint = ",fg · type to search contents · enter open · esc close"
		empty = "type to search note contents"
	}

	w := clampRange(m.width-10, 40, 92)
	if m.width < 50 {
		w = clampMin(m.width-4, 24)
	}
	inner := clampMin(w-6, 12)
	maxRows := min(len(m.finderResults), 12)

	var b strings.Builder
	b.WriteString(titleBar.Render(" " + title + " "))
	b.WriteString("\n\n")
	b.WriteString(m.finderInput.View())
	b.WriteString("\n\n")
	if len(m.finderResults) == 0 {
		b.WriteString(hintStyle.Render(empty))
	} else {
		for i := 0; i < maxRows; i++ {
			r := m.finderResults[i]
			label := r.title
			if r.context != "" {
				label += "  " + r.context
			}
			label = truncate(label, inner-2)
			if i == m.finderCursor {
				b.WriteString(selectedRow.Width(inner).Render("▸ " + label))
			} else {
				b.WriteString("  " + label)
			}
			if i < maxRows-1 {
				b.WriteString("\n")
			}
		}
		if len(m.finderResults) > maxRows {
			b.WriteString("\n" + hintStyle.Render("  +"+itoa(len(m.finderResults)-maxRows)+" more"))
		}
	}
	b.WriteString("\n\n")
	b.WriteString(hintStyle.Render(hint))
	return lipgloss.NewStyle().
		Border(lipgloss.RoundedBorder()).
		BorderForeground(paneTitleFocus.GetBackground()).
		Padding(1, 2).
		Width(w).
		Render(b.String())
}

// backlinkFooterLines renders the "↩ Linked mentions" panel under the editor for
// the open note (Obsidian-style). Empty in study mode, when toggled off via
// :backlinks, or when nothing links here.
func (m VaultModel) backlinkFooterLines(w int) []string {
	if m.studyMode || !m.showBacklinks || len(m.backlinks) == 0 {
		return nil
	}
	avail := max(8, w-2)
	lines := []string{backlinkHeaderStyle.Render(truncate("↩ Linked mentions ("+itoa(len(m.backlinks))+")", avail))}
	const maxShown = 5
	for i, n := range m.backlinks {
		if i >= maxShown {
			lines = append(lines, hintStyle.Render(truncate("  … +"+itoa(len(m.backlinks)-maxShown)+" more", avail)))
			break
		}
		title := n.Title
		if title == "" {
			title = n.Path
		}
		lines = append(lines, truncate("  • "+title, avail))
	}
	return lines
}

func (m VaultModel) titleView() string {
	crumb := "vault"
	if m.current != "" {
		crumb += " › " + strings.ReplaceAll(strings.TrimSuffix(m.current, ".md"), "/", " › ")
	}
	tabs := ""
	if m.inApp {
		tabs = renderSectionTabs(SwitchToVault)
	}
	return topBar(m.width, tabs, crumb, aiBadge(m.svc.Offline(), m.cfg.AI.Model))
}

func (m VaultModel) statusView() string {
	if m.cmdMode {
		line := m.cmdLine.View()
		if h := m.cmdComp.Hint(); h != "" {
			line += "   " + hintStyle.Render(h)
		}
		// MaxWidth keeps a long wildmenu to the single status row.
		return statusBar.Width(m.width).MaxWidth(m.width).Render(line)
	}
	// Node-operation states render persistently (a flash would fade mid-decision).
	if len(m.confirmDel) > 0 {
		what := m.confirmDel[0]
		if len(m.confirmDel) > 1 {
			what = itoa(len(m.confirmDel)) + " items"
		}
		line := errStyle.Render("delete "+what+"?") + " " + hintStyle.Render("y confirm · any other key cancels")
		return statusBar.Width(m.width).MaxWidth(m.width).Render(line)
	}
	if m.pendingNode {
		line := noticeStyle.Render("node:") + " " + hintStyle.Render("(a)dd · (m)ove/rename · (d)elete · any other key cancels")
		return statusBar.Width(m.width).Render(line)
	}
	left := ""
	if m.pending > 0 {
		left = m.spin.View() + " " + m.loadKind
	} else if m.err != nil {
		left = errStyle.Render("error: " + m.err.Error())
	}
	if m.notice != "" && time.Since(m.noticeAt) < noticeTTL {
		left = strings.TrimSpace(left + "  " + noticeStyle.Render(m.notice))
	}
	hints := "⌃p commands · ,ff find · :learn <topic> · ⌃w h/l pane · ⌃w z zoom"
	switch {
	case m.pendingLeader || m.pendingFind:
		hints = leaderHints
	case m.pendingEdit != "":
		hints = noticeStyle.Render("proposed edit") + " · :apply use it · :discard drop it"
	case m.pendingWindow:
		hints = "h/l pane · z zoom · esc cancel"
	case m.studyMode:
		hints = ":grade check answer · :answer model answer · :done finish"
	case m.focus == paneEditor && m.reading && m.reader.outlineOpen:
		hints = "j/k move · enter jump · esc close"
	case m.focus == paneEditor && m.reading:
		hints = "i edit · / search · gO outline · ga ask · gc capture · gd link · yy/yip copy"
		if p := m.reader.progressLabel(); p != "" {
			hints = p + "  ·  " + hints
		}
	case m.focus == paneSidebar:
		hints = "enter open · space mark · m add/move/delete · r refresh · ? help"
	case m.focus == paneEditor:
		hints = ",ff find · :polish AI edit · v + :ask discuss · ⌃s save · ⌃w z zoom"
	case m.focus == paneChat:
		hints = "enter send · drag to copy · ⌥o copy reply · ⌃f/⌃b scroll"
	}
	pill := strings.ToUpper(m.focusName())
	if m.pendingWindow {
		pill = "⌃W"
	}
	return statusLine(m.width, pill, left, hints)
}

func (m VaultModel) focusName() string {
	switch m.focus {
	case paneSidebar:
		return "notes"
	case paneEditor:
		if m.studyMode {
			return "answer"
		}
		if m.reading {
			return "reading"
		}
		return "editor"
	case paneChat:
		return "chat"
	}
	return ""
}

// vChatTurn builds a one-element tutor history slice (test/readability helper).
func vChatTurn(role, content string) []tutor.ChatTurn {
	return []tutor.ChatTurn{{Role: role, Content: content}}
}

// itoa is a tiny non-negative int formatter (avoids pulling strconv in here).
func itoa(n int) string {
	if n == 0 {
		return "0"
	}
	neg := n < 0
	if neg {
		n = -n
	}
	var buf [12]byte
	i := len(buf)
	for n > 0 {
		i--
		buf[i] = byte('0' + n%10)
		n /= 10
	}
	if neg {
		i--
		buf[i] = '-'
	}
	return string(buf[i:])
}

// --- async commands & messages ---

type (
	vNotesMsg struct {
		notes []core.NoteMeta
		tree  []core.TreeEntry
	}
	vOpenedMsg    struct{ note core.Note }
	vBacklinksMsg struct {
		path  string
		links []core.NoteMeta
	}
	vDeletedMsg   struct{ paths []string }
	vRenamedMsg   struct{ oldPath, newPath string }
	vMkdirMsg     struct{ path string }
	vGeneratedMsg struct{ meta core.NoteMeta }

	// :course build progress (one line per pipeline step) and completion.
	vCourseProgressMsg struct{ line string }
	vCourseDoneMsg     struct {
		meta core.CourseMeta
		err  error
	}
	vSavedMsg     struct{ meta core.NoteMeta }
	vPublishedMsg struct{ res core.PublishResult }
	vEssayMsg     struct{ res core.EssayResult }
	vAnswerMsg    struct{ text string }
	vErrMsg       struct {
		kind string
		err  error
	}
)

func vListCmd(svc *core.Service) tea.Cmd {
	return func() tea.Msg {
		notes, err := svc.ListNotes()
		if err != nil {
			return vErrMsg{kind: "list", err: err}
		}
		tree, err := svc.Tree()
		if err != nil {
			return vErrMsg{kind: "list", err: err}
		}
		return vNotesMsg{notes: notes, tree: tree}
	}
}

// vDeleteCmd removes the given notes/directories (a space-marked batch or the
// cursor row).
func vDeleteCmd(svc *core.Service, paths []string) tea.Cmd {
	return func() tea.Msg {
		for _, p := range paths {
			if err := svc.Delete(p); err != nil {
				return vErrMsg{kind: "delete", err: err}
			}
		}
		return vDeletedMsg{paths: paths}
	}
}

func vRenameCmd(svc *core.Service, oldPath, newPath string) tea.Cmd {
	return func() tea.Msg {
		if err := svc.Rename(oldPath, newPath); err != nil {
			return vErrMsg{kind: "move", err: err}
		}
		return vRenamedMsg{oldPath: oldPath, newPath: newPath}
	}
}

func vMkdirCmd(svc *core.Service, path string) tea.Cmd {
	return func() tea.Msg {
		if err := svc.MakeDir(path); err != nil {
			return vErrMsg{kind: "mkdir", err: err}
		}
		return vMkdirMsg{path: path}
	}
}

func vOpenCmd(svc *core.Service, path string) tea.Cmd {
	return func() tea.Msg {
		n, err := svc.OpenNote(path)
		if err != nil {
			return vErrMsg{kind: "open", err: err}
		}
		return vOpenedMsg{note: n}
	}
}

// vBacklinksCmd fetches the notes that link to path. Backlinks are advisory, so
// an error just yields an empty panel rather than a visible failure.
func vBacklinksCmd(svc *core.Service, path string) tea.Cmd {
	return func() tea.Msg {
		links, err := svc.Backlinks(path)
		if err != nil {
			return vBacklinksMsg{path: path, links: nil}
		}
		return vBacklinksMsg{path: path, links: links}
	}
}

func vGenCmd(svc *core.Service, request string) tea.Cmd {
	return func() tea.Msg {
		meta, err := svc.GenerateLesson(context.Background(), request)
		if err != nil {
			return vErrMsg{kind: "generate", err: err}
		}
		return vGeneratedMsg{meta: meta}
	}
}

func vSaveCmd(svc *core.Service, path, body string) tea.Cmd {
	return func() tea.Msg {
		meta, err := svc.SaveNote(path, body)
		if err != nil {
			return vErrMsg{kind: "save", err: err}
		}
		return vSavedMsg{meta: meta}
	}
}

// vPublishCmd copies the course into dest as a shareable, self-contained folder.
func vPublishCmd(svc *core.Service, key, dest string) tea.Cmd {
	return func() tea.Msg {
		res, err := svc.PublishCourse(key, dest)
		if err != nil {
			return vErrMsg{kind: "publish", err: err}
		}
		return vPublishedMsg{res: res}
	}
}

// vSaveOpenCmd saves a new note then opens it.
func vSaveOpenCmd(svc *core.Service, path, body string) tea.Cmd {
	return func() tea.Msg {
		if _, err := svc.SaveNote(path, body); err != nil {
			return vErrMsg{kind: "save", err: err}
		}
		n, err := svc.OpenNote(path)
		if err != nil {
			return vErrMsg{kind: "open", err: err}
		}
		return vOpenedMsg{note: n}
	}
}

func vEssayCmd(svc *core.Service, prompt, answer string) tea.Cmd {
	return func() tea.Msg {
		res, err := svc.GradeEssay(context.Background(), prompt, answer)
		if err != nil {
			return vErrMsg{kind: "grade", err: err}
		}
		return vEssayMsg{res: res}
	}
}

func vAnswerCmd(svc *core.Service, prompt string) tea.Cmd {
	return func() tea.Msg {
		text, err := svc.ModelAnswer(context.Background(), prompt)
		if err != nil {
			return vErrMsg{kind: "answer", err: err}
		}
		return vAnswerMsg{text: text}
	}
}

// --- :read — the note typeset for reading ---

// refreshReader renders the open note into the reading view. keepPos holds
// the reader's scroll and cursor (same note, new text); otherwise it opens
// at the top.
func (m *VaultModel) refreshReader(keepPos bool) {
	src := m.editor.Value()
	doc := src
	if !strings.HasPrefix(strings.TrimSpace(src), "#") && m.currentTitle != "" {
		doc = "# " + m.currentTitle + "\n\n" + src
	}
	if keepPos {
		m.reader.setDocument(doc)
	} else {
		m.reader.setLesson(doc)
	}
	m.readerSrc, m.readerPath = src, m.current
}

// cmdRead toggles between editing the note and reading it typeset.
func (m VaultModel) cmdRead() (tea.Model, tea.Cmd) {
	switch {
	case m.reading:
		return m.leaveReading()
	case m.current == "":
		m.flash("open a note first — :read shows it typeset")
		return m, nil
	case m.studyMode:
		m.flash("not while studying — :done first")
		return m, nil
	}
	m.reading = true
	m.layout()
	m.refreshReader(false)
	m.flash("reading · i or esc to edit")
	return m, m.setFocus(paneEditor)
}

func (m VaultModel) leaveReading() (tea.Model, tea.Cmd) {
	m.reading = false
	m.layout()
	return m, m.setFocus(paneEditor)
}

// updateReader routes a key in reading mode: the reader's own Vim-style
// motions, search, selection and gd, plus i/esc back to the editor and the
// global ":" / leader chords.
func (m VaultModel) updateReader(msg tea.KeyMsg, leader bool) (tea.Model, tea.Cmd) {
	if leader {
		switch msg.String() {
		case "n":
			return m.cmdFold()
		case "f":
			m.pendingFind = true
		}
		return m, nil
	}
	if m.reader.outlineOpen || m.reader.readerPending() {
		// The outline, or the second key of ga / gO / yip / zt …, is the reader's.
		return m.routeReaderKey(msg)
	}
	switch msg.String() {
	case ":":
		tm, cmd := m.openCmdLineWith("")
		mm := tm.(VaultModel)
		if mm.reader.docVisual {
			if t, ok := mm.reader.selectionText(); ok {
				mm.readerSel = t
			}
		}
		return mm, cmd
	case "/":
		m.cmdMode = true
		m.promptMode = "search"
		m.cmdLine.Prompt = "/"
		m.cmdLine.SetValue("")
		return m, m.cmdLine.Focus()
	case ",":
		m.pendingLeader = true
		return m, nil
	case "i", "a", "e":
		return m.leaveReading()
	case "esc":
		// Esc peels one layer at a time: a selection, then search highlights,
		// then back to the editor.
		if !m.reader.docVisual && !m.reader.sel.active && !m.reader.hlSearch {
			return m.leaveReading()
		}
	}
	return m.routeReaderKey(msg)
}

// routeReaderKey hands a key to the reader and acts on what it raised: a
// notice to flash, a [[wikilink]] to follow (gd), or a passage request (ga/gc).
func (m VaultModel) routeReaderKey(msg tea.KeyMsg) (tea.Model, tea.Cmd) {
	var cmd tea.Cmd
	m.reader, cmd = m.reader.Update(msg)
	if n := m.reader.readerNotice; n != "" {
		m.reader.readerNotice = ""
		m.flash(n)
	}
	if t := m.reader.followTarget; t != "" {
		m.reader.followTarget = ""
		path, ok := m.svc.ResolveLink(t)
		if !ok {
			m.flash("no note named \"" + t + "\"")
			return m, cmd
		}
		m.flash("→ " + t)
		return m, tea.Batch(cmd, vOpenCmd(m.svc, path))
	}
	if r := m.reader.request; r.kind != "" {
		m.reader.request = readerRequest{}
		switch r.kind {
		case "ask": // ga: discuss this passage with the tutor
			m.cmdSel = &editor.Selection{Text: r.text}
			tm, cmd2 := m.cmdAsk("")
			return tm, tea.Batch(cmd, cmd2)
		case "capture": // gc: keep it in the companion note
			return m.capturePassage(r.text, r.code)
		}
	}
	return m, cmd
}

// capturePassage (gc in the reader) appends a passage of the open note to its
// companion note in "My Notes/", alongside captured Q&A.
func (m VaultModel) capturePassage(text string, code bool) (tea.Model, tea.Cmd) {
	title := m.currentTitle
	if strings.TrimSpace(title) == "" {
		title = m.current
	}
	if strings.TrimSpace(title) == "" {
		m.flash("open a note first")
		return m, nil
	}
	path, body, err := saveCapture(m.svc, title, formatPassage(text, code))
	if err != nil {
		m.flash("could not save notes: " + err.Error())
		return m, nil
	}
	if path == m.current { // capturing from the companion note itself
		m.editor.SetValue(body)
	}
	m.flash("✓ captured passage to " + path)
	return m, vListCmd(m.svc)
}
