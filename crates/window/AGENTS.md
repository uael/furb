# The window

The design rules of the window, `crates/window`. The skill furb-develop says how to build, reload, check and render it,
and the skill expert names the design skills.

## Design

- The window is the shop window of furb: people use what stands behind it only through it, so it must be perfect.
- It is a Rust TUI on the Rust package of OpenTUI. Keep what the old TypeScript window did well, not its structure or
  its defects, such as its file picker, Ctrl+C, Ctrl+D, Ctrl+S and its prompt bar with the Python switch and the model
  buttons. The old window stays in the history of git and on the branch `w/old-tui`: compare the new window with the
  captures of `docs/screenshots` there.
- Treat the window as a graphical client: bring into it the quality, the features and the UX of clients such as Qoder,
  T3 Code, Codex, Conductor and Claude Code, and map what they do first. The shared Rust core holds the logic of the
  views, so another client only maps it.
- The window is a bold rethink that takes automation into account, not a copy of a legacy harness. A person who uses an
  agent debugs what it does: code, a debugger and graphs show the direction.
- Build it around threads first, with many machines over Tailscale, and many projects, sessions and chains.
- Design for wide terminals first. Keep Context fixed to the right of the prompt, with the same gap above it and the
  same color as the gap above the prompt. Put the help of the commands below Context. Keep the padding below the prompt
  box coherent with the gaps around it.
- Start each design from the stories of each actor: as a human, a model or an actor that only reads, I can or cannot do
  this. Add visual stories, such as "I queue a message and see it join the queue", and a charter.
- Research the UX of each subject deeply, from how furb works and how the other clients work. For each place, give the
  client that it resembles, its color and why, and what a hover and a click do. GitHub is a model of researched UX.
- Design and test from real lives and real captures. Keep the demo as large as a real life: many chains, threads,
  projects and sessions, and long rungs with control flow. Compare the motion across the frames of each interaction, not
  only a reported fault.
- Aim for apparent simplicity: much complexity behind an instinctive surface with no clutter, where each motion and each
  color has a meaning.
- Polish each detail to the level of OpenCode v2: rendering, color, decoration, alignment, spacing, margin, padding,
  interaction and animation. Keep spacing, alignment, sizes and colors symmetric and consistent across the screen, and
  the interactions consistent.
- Judge each screen honestly as a designer, with the design skills that the skill expert names, and search skills.sh for
  more.
- Try ideas of interaction and motion past the request, also bold ones: a small try that fails costs little. Keep what
  works and drop the rest.
- Converge on real captures through the fastest loop: change, judge your own captures and do it again. You and a judge,
  such as an image model, list the defects. A reported defect is an example, never the whole list.
- No pull request goes against a design that the owner approved in an issue. Issues 557 and 559, and the pull requests
  that built them, hold the rulings of the sidebar.
- Compare real captures, choose one design and polish it. Add no switch between variants at run time.
- A pull request that changes a screen shows one capture before and one after: of the feed, or of the changed screen
  when the feed does not show it.
- A test window never takes the keyboard or the mouse focus.
- Prefer greys with few accents, such as a warm orange as the strongest tone: colors carry the identity when nothing
  moves. Avoid green and bright white body text. The palette of OpenCode v2 is a suggestion, not a fixed palette. Let
  the operator change the color theme.
- Give visual feedback at once for each interaction, such as typing, completion, the selector of commands, scrolling and
  answering. Test long input and the scroll through large blocks of code as the session grows. Show progress during long
  reasoning.
- Keep the window fast on a large life: open a new life at once, draw as soon as possible, load other lives lazily,
  never flicker and hold little memory. It never slows as a session grows. Measure what a debug build costs.
- A session of furb that changes furb runs on through each rebuild. The window reloads by itself, by a standard key or
  at the request of an agent, as the skill furb-develop says.

## Sessions

- A graphical client supports live prompts, answers, pause, cancel and rewind. Document and test how to start it.
- To start a session with the first message of the operator is the main task of the window: it works in real use, fast,
  and a test holds it. An error message stays long enough to read.
- The operator chooses the host, the project, the model and the effort before the first message. A session can have no
  project: furb then makes its working folder under its XDG folder. To open a project never resumes an old session.
- The operator makes and opens a project from the sidebar, and archives and opens chains again. The active session
  stands out, and no question or activity elsewhere gets lost.
- A configured model names each session from its first message. A name that the operator gave stays across upgrades.
- When the host disconnects, the window tries to recover the session at startup. A stale connection never leaves the
  operator unable to act. A daemon that refuses the window, such as after a build that changed the protocol, never
  leaves it on "away": prevent the state, or recover from it with no action of the operator.
- No session runs that the operator did not start. Show what runs apart from what is selected. When the last view
  closes, or when the operator quits with a session open, ask whether to keep it working, pause it or stop it. The
  operator finds, attaches again, pauses, resumes and stops background sessions by keyboard or mouse.
- The operator ends a stuck life from the window, and resumes from another window a life whose host was killed.

## Timeline

- The window shows no timeline until the owner approves its design, which starts from the request of the owner.

## Context and changes

- Keep the design of Context, and color its bar by default, also when Context is collapsed.
- Show the limits of each account of a provider, as the footer of Pi does, in the style of the window, preferably in a
  panel like Context above it in the sidebar.
- Show the whole transcript as Python and comments by default. A click on a category of Context filters the transcript
  to it. System prompt shows the engine.
- Keep the sidebar and each navigation control, back and forward too, in the views of the transcript and of a diff.
- Context shows Kinds by default, with an explicit switch to the use of the cache. Keep its counts current after a
  compaction: until the new chain answers, show its size from its turns as an estimate marked `≈`.
- Keep the cost cumulative across compactions. Count each answer at the list price of its model, and mark the cost
  "subscription" when no one bills it.
- When the operator changes the model or the provider of a chain, Context takes the tokenizer and the window of the new
  one.
- Show successive compactions as one chain with a history that expands. Put each summary between the segments of the
  feed that it joins. The list of compactions expands in its place, and is pretty and interactive.
- Open a diff from the counts of changes, also with no pull request. For a pull request, show its status, its failed
  checks and its links.
- Build anchored threads as sub threads on `prompt`, anchored to a line, a region, a file, a folder or an image, and out
  of the list of threads by default. Each writer explicitly opens, replies to and resolves them, as in a review on
  GitHub. Ordinary navigation never starts a comment. The feed shows the same thread.
- Prefer a native code browser with LSP and libraries that exist, never a terminal view, so that threads can anchor in
  it. furb keeps no editor code: reuse crates. Browsing needs no editing.

## Threads

- The feed holds threads only, drawn as Python. An event, a wake, a rung of the operator and a question from another
  chain are no thread.
- Use one scrolling list of thread cards with the logos of projects. Group worktrees with their projects. Give chains
  labels and a picker of their own.
- The arrow of the input lists the threads of the list, under the same parts, and a choice there opens the thread as a
  click on its card does. It is a second entry, not the only one: the list shows activity and questions with no action.
- Give each thread and each project its own color.
- The list puts first what needs the operator, then each project with its threads, one line each. It says nothing twice.
- The feed reads as one line in time: what runs now shows with no scroll up, and pending work always stands last. What
  a word says stands under the statement that said it, the code after it goes on under that, and a question that waits
  stands under all of it.
- Group the feed by thread from the first frame, also after a switch of branch or a fork. Put closed threads above open
  ones. A selected thread moves to its end. Put the answer after the code that made it. Draw a notification as a notice,
  not a question.
- Use one box per thread, questions and notifications too. Keep the colored left edge for the messages of the operator.
  Align the border and the text with the prompt box. Use equal padding on each side and no nested boxes. Nothing grey
  stands left of the colored line.
- Keep the selection of the feed and of the sidebar in sync: a thread selected in any session opens in the feed. Show
  where activity or a question happens in another session. Distinguish the threads of the operator, the work of agents
  and the unread questions.
- Reply in the selected thread by default, also after it closed by itself, so fewer threads stay active. A new thread is
  an explicit action. Show the target with the color of its thread. Keep the collapse in reach while scrolling, and
  unread activity visible when collapsed.
- Distinguish reasoning, an awaited command, a question, unread activity and acknowledged messages. Animate progress
  consistently.
- Show one rolling block of seven lines, with continuous numbers across rungs, and the running line second to last.
  Expand omitted lines in place, with scrolling inside the block. Keep the gutter inside the block, near the left edge.
  Number Markdown code too. Mark the first line `1`, or `...` once the block rolled, and end with `...` while more lines
  follow: a click on it expands them, up to a limit. Show no internal number of a rung in the header, at most the model
  and the effort, such as `opus/high`.
- Highlight complete statements before the display shortens them. Highlight running lines. For progress alone, draw only
  the gutter again. Draw the code of the operator as Python too. Markdown and live code blocks match.
- The code in the feed is living Python: a timer after one second, a red cross on a failed line with its error on hover,
  the link from an await to what it awaits, and the result of a read or a tell on hover.
- Render GitHub Markdown, with clickable links, lists, quotes, tasks, footnotes and alerts, at least as well as Pi does.
  Collapse a multiline string to one escaped line. Shorten a long string inline with a `…` that expands, and keep the
  count of omitted characters on the same line.
- Draw a streaming `<s:name>` as a binding of a string in the feed, and as text in the transcript.
- Stream thought as Markdown on one muted line below the code block, with no mark of a comment and no icon. A click
  expands it. Keep successive headings distinct across providers.
- Only the selected thread takes answers. Mark questions elsewhere without interrupting the typing. The operator never
  answers the wrong question.
- A model resolves a thread when it closes its prompt. The operator resolves the selected thread by command, by key and
  by a Resolve button with a mark of resolution. Hide a resolved thread by default, and keep it selectable. A reply
  opens it again. A fold only hides content. An ordinary click never resolves a thread.
- Keep each answer attached to its question as the feed grows. After an answer that is not valid, the operator corrects
  it with no change of input mode.
- A question of literals offers a last choice that the operator can edit, the only entry where typing goes. Ctrl+C
  clears the text first, then refuses an empty answer with no confirmation. The operator expands an answer in the feed.
- A click on an awaited prompt opens its chain as a feed where the operator can act, with a way back.

## Input

- Support the mouse fully. Highlight each interactive element on hover, its text bright white. Show only the controls
  that work. Each element does what it shows on a click. A click on the effort beside the model opens a picker. On
  macOS, use the key symbols of the system.
- Ctrl+S puts the draft aside or brings it back. Copy a selected text at once with a short notice. Support the back and
  forward buttons of the mouse.
- Dictation is a kit. It matches or improves on `pi-live-dictation`, with the same speech models and the same connection
  to OpenRouter. Hold Space to dictate: animate the recording, show a live draft and refine the text on release.
  Write the draft and the final text in the target language of the config, English by default, or as spoken.
- Each wait shows what it waits on, and each failure says at once what the operator can do: a row that stands still and
  says nothing is a defect. While he holds the bar with no draft, the row of the record says that no text came yet and
  what it waits for. After the release it says that the text comes, and a lost text says how to have it again.
- Shift+Enter adds a new line. Up recalls history with no cancel. After an explicit cancel, an edit and a send replace
  the cancelled message in the feed. Typing in the prompt goes on while `/` or `@` suggests completions.
- `:` opens the emoji picker. Highlight file references and pasted images inline as small colored interactive marks.
  Name images `image-X.<ext>`.
- Match the behavior and the speed of the earlier Rust file picker. Include dotfiles and paths outside the working
  folder. A search never blocks typing. Put numbered image markers at the caret and keep the order of a mixed paste.
- Switch between the feed and an interactive transcript of each chain. The operator runs highlighted Python there and
  sees its errors under the same rules as the model.
- Ctrl+D and a slash command leave the window. Short model names, such as `/model opus`, work when they are not
  ambiguous. Ctrl+R searches the history of input, so the reload takes another key, as the skill furb-develop says.
- Keep the Python switch. The first letter of any prompt never triggers a shortcut.
- Provide `/clear` and `/cancel`. Compare the commands of Codex, OpenCode and Claude Code, and add what is missing or
  give it to a kit. Mark skills apart in the slash completions. Support the reload of skills and MCP.
- The operator changes the context window of Codex in the window. Keep the default of OpenAI for each model unless the
  operator overrides it.
- The model picker shows each provider once, and a pick takes effect. A control such as a menu of three dots shows only
  when it does something.

## Gallery

- The animation of the README shows why furb differs with a real scenario, made again until each part is polished. Use a
  transparent surround, and prefer the quality of the image to the size of the file. Make it again when something visual
  changes.

## The host and its clients

Local and remote operators share one life, its journal, its World and one protocol, to read or to write, and a window
writes by default. No window disrupts, ends or takes over the session of another window or terminal, across all builds.
The host lists each member that it lets in, and a model hears a change of the members, not a connection. A host runs
sessions, and a client shows them with no runtime of its own; a phone never hosts. The logic of the application is
shared async Rust, so each view, in a terminal, on a desktop, on the web or in the cloud, stays thin.

A session changes its model with `stand()`, never by opening it again. No operator stays in a session that a host
disposed of. `furb host upgrade` never waits minutes with nothing to do, and the window repairs a fault when it starts.
