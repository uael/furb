---
name: window
description: Use before you design, change or judge how the window of furb looks, such as a view, a card, a list, the input, the side, a color, the space, a sign or a word on the screen.
---

# The window: how it looks

People judge furb by its window and by nothing else, so a part that only works is half done. The bar is a screen that a person who knows the best programs of this kind wants to show to a friend.

`window-feel` says what a press, a key, a wait and a motion do. `window-judge` says how the work goes and how you see and judge it: load it with either. `window-widget` says how the code is written, and `design-window` what was decided.

**The look and the feel of a view change only by his words.** People use this window all day, so each row, word, sign, indent, color and key of a view stays until somebody wished it otherwise or saw a fault in it. A tidier code, a new engine under it or your own taste is no reason. A view that is written anew has the same rows in the same order as the one before, and answers, opens, closes and keeps its place as that one did. So hold it beside that one in images, in dark and in light, narrow and wide, and in the frames of `check/motion.py`, since no image shows a motion, before anybody else sees it. What seems poor for a reason to you, weigh and ask: a part that went without a word was missed at first sight. Before you take one away by a wish, find what it was there for, and give that another place.

This page says how it has to be. What of it holds stands in `check/stories.toml`, and what lacks is open work.

## What good is

1. **Simple to look at, deep to use.** All power is there, one step away: under the pointer, behind a press, in a list that a sign opens. At rest the screen holds what he needs now. Take a part away until the next one would be missed. Before one goes, find why it was put there, and give that reason another place.
2. **One whole.** Begin with the whole screen, and judge the whole after each detail. A detail that is fine alone and unlike its neighbours is a fault. What is true at one place is true at each: the same edge, gap, sign, word and gesture for the same thing. A thing offers the same acts in each view that shows it, so no view is only a list to look at.
3. **Each detail is meant.** For each cell you can say why it has this place, this ink and this width. "It came out so" is a fault. Nothing looks generated: no small label above content that speaks for itself, no card around each thing, no ornament that says nothing.
4. **It lives.** What runs shows that it runs, where it runs. A program is the heart of furb: what it calls, waits for and gets can be followed, opened and asked.
5. **It is furb.** It is a graphical program drawn in a terminal: what a hand can do in a good desktop program it can do here, unless no terminal can draw it. A phone draws the same views, so no control exists that only a terminal can show. Learn from others how finished a thing can be, and copy no screen. The living program is what no other has, so boldness goes there and all around it is calm.

## The whole screen

Set these before any part, at 150 columns first, then at 70 and at 200. Most terminals are wide, so the wide one decides, and at 60 it is enough that nothing breaks. A phone has 70 columns by 55 rows, and by 28 with its keyboard open: a question has to show each of its answers there.

- **One frame.** The page has one left and one right edge, and every plate of the talk ends on both: his message, a program, a question, the input. Each row in a plate begins at the edge of its text and has its ground up to both edges, also in an error of several lines, with tabs or signs of a terminal. A plate inside prose, such as a block of code, stands two columns in on both sides. Such a block and a program that ran have one ground, the same inks and their numbers in the same column: only what came of a call and the lit line tell them apart. What an act wrote stays inside its plate, however long its lines are. The one side is a column at the right from the top to the foot, with a scroll of its own and no line or handle before it, and nothing stands at the left of the page. It takes its width from all of the page, never from the input alone. What stands beside the input begins and ends on its rows. The gaps above the context, above the input and below the input are equally high.
- **His message and the input are one thing**: the same width, bar, air and ink. Python that he ran himself stands on the same plate too, its result below, with no words such as `you ran` over it.
- **One left edge for text.** In each plate the words begin two columns after its edge, and the bar stands on the edge: its cell is the edge of the plate. Where rows have a sign, the sign takes that place and all words of the plate begin two columns on, also in the rows with none. The title of a list or a dialog, its filter and its headings begin in the column of the signs, also on two plates, and only the words of its rows stand two columns on.
- **What supports goes to the edges.** The top says where he is, the side who works and what fills the context, the foot what he can do now.
- **What is new and what waits stands last**, just above the input. He never scrolls to see what happens now. The last row stands whole and clear of the input at each height from 12 rows on, and one empty row parts the top from the text that scrolls.
- **Nothing covers another thing**, at any size, but a menu, a tip or a list that he opened. A question or a list that belongs to no row is one sheet: it grows up from the input, where he types, over the width of the page, has its way out in its corner and cuts no word of the side. Behind it the page stays in its place, half as bright. On 140 by 42 each view fits whole, but for a talk, a long list and a long text.
- **The width works.** Words, code, tables and diffs all use the width of the page, 160 columns at most. The side has 34 columns, 40 from 140 on and 48 from 180 on. At each width no price, count, time or name in it is cut. From 110 columns on the context is always in sight, and the list of the sessions too. Below that the limits of the accounts show too: whole accounts are left out, and the fullest one stays.
- **Where letters are for words, as in the app for the Mac**, the page is 96 columns wide and stands in the middle, since the eye loses its place in longer lines. A plate has round corners and no bar. Its half row of air is all that stands under a message and over the foot, and the words in the input stand right over its buttons, so that more of an answer fits. A table has a ground on its head and on each second row, and no rule.
- **Air says what belongs together.** None stands between the acts of one turn. Programs with no words of the agent between them stand as one block on one ground. A plate has half a row inside at its top and its foot, in one ground, so two plates with no empty row between them show one row of paper, and that is their gap. Between a plate and prose stands one empty row, above and below alike. The air above a thing equals the air below it, and the left equals the right.

Open `density.png` in the folder of this skill before your first design: one session drawn too loose, too tight, and as it was taken. It measures frame, air and weights, not today's colors or words.

## Color

When nothing moves, color is the face of furb. Shades of grey carry the screen, and one warm orange is its accent. Other hues are rare and quiet.

| Name in `theme()` | It says | Where |
|---|---|---|
| none, `bold` | what he reads | one bold thing in a row at most |
| `dim` | what goes with it | an agent, a count, a tip |
| `faint` | what he may miss | a time, a hint, a line number. Never the only place of what he must know |
| `accent`, `live` | here and now | what works and its ground, the chosen row, the bar of the input, which turns `warn` while a question has the keys. The name furb has it too, and nothing else |
| `you` | he himself | the bar and the name of his messages |
| `warn` | it waits for him | an open question, a limit |
| `bad` | it failed and needs him | `✗`, a refusal |
| `fill`, `quiet` | a plate of a person, a plate of work | a message, a program |
| `mark`, `pick`, `float` | the row of the keys, the row that enter takes, what stands over the rest | a view, a list, a menu |
| `plus`, `minus` | a line that came or went | a diff |

- **One hue, one meaning, on the whole screen.** Two meanings are a fault, and so is one state in two hues.
- **No green.** What is done asks for nothing, so it is a `dim` sign. An added line is a cool blue green beside the red of a removed one. Names of files and code in prose are told by their ground or a soft ink, never by a loud hue.
- **No bright white for a page of text.** Body text is one step softer than what is chosen or under the pointer.
- Code has inks of its own inside its block, for words, calls, texts and numbers: clear and never washed out, and none louder than the accent. They count as one group, and none is green. Each language has them, and the opened output of a command keeps the parts that its program colored, in these inks. The bar of the context has one too, each kind quieter than the accent.
- Red is for what failed and needs him. A command that ended with 1 while the work goes on says so in `dim`, and no sign of success stands over it.
- A sign or a word says each state too. Look at the screen in grey: when you cannot tell what matters, its weights are wrong, and no color repairs that.
- Write a name of `theme()` and no color of your own, so that a person can change all of them, on dark and on light paper. The paper is that of his terminal: outside of its plates the page paints no ground, so a translucent one shows through. Two grounds that touch differ by one step at most. One look, judged on dark paper first. A list of themes is for the kit `theme` alone. Text has a contrast of 4.5 to 1, `faint` of 3, which `seen_on` in `crates/furb-client/widgets/widgets.py` sees to.

## Signs and plates

- One sign for one state everywhere, one cell and one space: a spinner for a line of a program or a command that runs, a light over the word for all else that works, `?` in `warn` for what needs him, `‖` for paused, with who did it, why and until when, `✗` in `bad` for failed, `■` in `bad` for an agent or a session that cannot go on, `●` in the ink of text for what ended for him and is not seen yet, `◆` in the same ink for an agent that said something to him that he has not read. Both go once he saw it, and what one agent did for another bears neither. What rests has none, and what went well none or a `dim` one. At work the one in view has a sign that turns, and each other one a `·`. The spinner and that light keep a contrast of 3 to 1 in each frame, on both papers. A sign is one that JetBrains Mono, Menlo and the font of Ghostty draw in one cell.
- A whole is done only when no part of it runs, failed, waits or needs him and its last answer stands on the screen. Else its row says how many parts are left.
- A list of several kinds, as files, folders, agents and persons, gives each kind an ink for the whole name beside its sign, and signs whose outlines differ: a folder has `◧`.
- What ended well is quiet. A stop that he asked for is no failure: a small quiet word at the right end of his message says it for good, with no row of its own. A failure that a later try repaired is one grey row with the word `retried`, or `went on` when another command took its place, and a press leads there. One after which the agent only spoke stays red and open, with its cause: a person has to act.
- What an agent did between two messages to a person is one row, what a kit asked it, messages with others and compactions too, and a press shows each step. Until the next message each stretch up to a compaction is a row of its own.
- A plate parts better than a frame, and nothing parts better than one empty row. A plate inside a plate parts nothing. Dialogs, menus and lists have no frame, and one empty row stands between a filter and the nearest entry. The buttons of a card stand inside its plate, never on a row below it. The bar of a plate is a thin line that touches the plate and is as high as it: `▕` at the right edge of the cell before it, on the paper of the page. No sign is such a line half a row high, so a plate with a bar has whole rows of air, and one without has half rows.
- A switch or a chip has two columns of its own ground on each side of its word, and what he presses is three columns wide at least. One function draws each switch: its parts touch, the ground of the chosen one fills it to its edges, and the same press and key change it everywhere.
- Numbers stand at the right in a column of one width. Times are `9s`, `1m 05s`, `2h 10m`, and under a second there is no time at all. Counts have commas from 1,000 on. A number that an event changed stands as both, `209k to 61k tokens`, or with the word for its moment, `209k tokens before`. A cost has two decimals.
- When something was stands as short as is clear: the hour today, the weekday for six days, then day and month, with the year when it is another one. The whole date comes under the pointer.
- Space, a column and ink part the facts of a row, never a middle dot, a bar or another sign. In a list the short words, such as kind and state, stand before the long text, which takes all the width that is left.
- On the screen keys are drawn as his system writes them, such as `⌃P` on a Mac, but `enter` and `shift+enter` as words, since few fonts draw their signs well: the key in ink, its word in `dim`. The foot and a tip name only a key that this very terminal sends.

## Words

- Use the words that he would say, and the fewest: one that can go goes. He himself is `you`, never user or his login. A name of a function, a type, a file or an id of furb is none. An error is told as what happened, whose fault it is (the program of the agent, furb, a kit, or something outside such as the provider), what is kept and what he can do. It names the act that it came from, so that two are told apart.
- No row, tip, warning or message tells him what he sees himself, what everybody knows, what was found out about him or what need not be asked. A warning leaves him something to do.
- An act tells by its form whether it goes on: `Running 2 commands`, `Thinking`, `Compacting the context`, then `Ran 2 commands`, `Compacted the context`, also side by side in one row, with the accent on what runs. No verb in the third person stands with nobody before it, such as `runs` or `takes it`. Behind the name of an agent it begins small: `ann  running 2 commands`.
- A row begins with what it is about and is a sentence that a person would say. One cut until it is odd, such as `Asked itself`, is a fault.
- A fact stands once on the screen: a row says a state by its sign or by its word, never by both. What steers may repeat a name: the agent stands at the top, in the side and at the input, since a press does another thing at each. Of the agent on the page the side says its name, its sign and its time, and the page says the rest.
- One word for one act, from its button to its notice, and what comes is what this word names. A title has one or two words that are right for one item as for many. It begins with a capital letter, as each entry of a menu does. A copy with no name of its own is called by its source and a number, as `main2`, a hint is the key and the bare verb, as `enter select   esc close`, and nothing ends in "!".
- Take the word that people know from the other programs of this kind, and one of our own only for what no other has. A word that people here use themselves wins over each of these:

| What | Word | Not |
|---|---|---|
| an agent with all of its past, which he opens by its name | session | chat, room, conversation |
| who works in it, and who came by an invitation | agent, guest | instance, visitor |
| what a model reads, and to make it shorter | context, compact | past, memory, forget, shrink |
| how much a model thinks | effort | how much it thinks |
| what an account allows in a time, and its new begin | limit, resets | full until, is whole again |
| what a person allows himself to spend | budget | ceiling, bound |
| to hold an agent, and to let it go on | pause, resume | hold, wake |
| to end what runs | stop | halt, end, cancel |
| an agent with nothing to do, or that needs somebody | idle, waiting for ann, waiting for you | rests, its turn |
| a message that no agent has read yet | queued | waits |
| what he wrote and did not send | draft | what is put by |
| to go back in time | rewind | take back, step back |
| what changed in files | changes, diff | what came and went |
| what is said at a line | comment, and together a thread | note, word |
| to use the pointer | click | press |
| to connect an account | sign in | log in |
| a part that adds power | kit | plugin, extension |
| the column at the right | sidebar | side, panel |
- An empty view says what comes there and what brings it. A view with nothing to say is not drawn.
- A view longer than one screen stands in groups with short titles, in the same order at each opening, and typing narrows it. It opens with what belongs to this session or project, and one row says what it leaves out. A list by which he leaves this session begins with who waits for him. An entry of the past shows its first words, its time and a small picture if any.

## What he expects at each place

| Place | What stands there |
|---|---|
| The top | the session and its folder. Where no side stands also how many other sessions ask him, work and wait. Each is a thing to press. Tokens and prices stand with the context. Without room the folder goes first, and the session last |
| His message | his words on a plate with his bar, the time at the right, and a mark that tells three states apart: sent, received by the session, read by the agent. One that is not read yet says what the agent waits for. What one agent tells another bears the same marks. Pasted images and files stand in the text as small colored chips |
| A program | one living block. While it works: its own lines with their numbers, the running one lit with its spinner in the place of the number, what came of a call at the end of its line in words that mean something alone, and below it the last rows that it writes. Code is laid out as a formatter does it, at 100 columns at most, so a long call is read whole. A long text in it is a string from its first sign on: closed one row with its first words and how much more there is, opened as the words of the talk. The row of what runs says in plain words what it does and for what, also one that comes again and again, and never code that is cut after some signs. What waits or runs is in sight with no scroll. A longer program is a window of seven rows that rolls: first line 1 or a sign that more stands above, the running line last but one, and last a sign that more follows. A press on a sign opens the rest. At rest: one row in the plain words of its agent, or else what it did, with how it ended and how long it took. One that failed for good stays open with its whole reason. A press brings each act, with a few words of its agent on what it is for, and its code with each output: what the program printed and what a call gave have each a sign and a word of their own. No row moves when the code that is written becomes the program. Opened it says which model wrote it, with how much thought. What furb does for itself does not show |
| Thought | one muted row below the block that shows the last words while it thinks, and opens on a press as Markdown, each part on a line of its own, the same for each maker of a model. It says how many tokens the thought has by now, and `Thinking` alone while nothing else is known |
| Prose | All of the Markdown that GitHub draws: tables, lists and lists inside of lists, boxes of tasks, struck text, footnotes, quotes, the five kinds of notes and warnings, code, links. Headings are bold, and three levels are told apart in grey too. Links are a soft blue, code in a sentence stands on a grey ground, quotes are `dim` beside a bar. An answer always stands open and whole. A row that shows a part of a text shows no signs of Markdown |
| A question | what is asked in one bold line, then what is known, with all that he needs to decide and no block above six rows, the choices as rows with what each one does, and last his own words. It stands once: while it is open, its program has one quiet row that says that it waits. A change of a text stands as a diff, with no prose that tells it again. Several pictures all show, sharp, and a press shows one as large as the window |
| The input | five rows at rest: half a row of air, his words, an empty row, the row of its buttons, half a row of air. That row begins with a switch that shows both words, Prompt and Python, with its key and the chosen one lit, then the model with its effort, which stands before all else that is there, and before his first word the folder and the kits. Each opens its choices there. Each session has a draft of its own |
| The foot | at its left what the agent of the page does now or for whom it waits, with how long that very step has run, as in the list, and after its end `Done 8s`, however far he scrolled and whatever is open. Then what the keys do at this moment, as buttons: at rest three at most, and in a view all of them, on a second row when one is too short. At its right, in `faint`, one number that he may want, such as his open wishes, and a limit only from 80 % on. Between the talk and the input stands nothing but a question. With a list open it says how to choose, take and close |
| The side | its titles in `bold`. The sessions of this project, each below the one that began it, those that he pinned first, then the newest: no row moves as it works, waits, asks or rests. Then those of his other projects that ask or work, and those that are paused there as one row, `19 paused`, which opens the list, since he goes between all his sessions from here. With many, one row counts all that neither work nor need him. Those that he began himself look different from those that an agent began, with no pointer on them. Then the accounts of each maker whose kit is on, each with its bar and its reset: the one that answers now first, then in the order in which they step in. Accounts that nobody asked yet are one row. Then the context. |
| The context | its share, in `warn` from 70 % and in `bad` from 90 %, and a colored bar, and the price. It never leaves its place: what is not known yet it says in words. A mark `╋` on it shows where the agent compacts by itself. A press opens it: the exact name of the model, the tokens used, as `264.6k of 500k`, then a row for each kind and what is free. Each has a hue told apart at first sight, its tokens and its share. A press on a part shows it |
| A list or a panel over the page | its name alone in the head, and a number only once he typed, as `9 found`. A group counts behind its own title. Each thing is one row, the lit one too: a clearly lighter ground, and all its words in the bright ink. What explains it stands once, below the field, always as high, with no half sentence, and under the last row `↓ 147 more`. An id and the output of a check stand behind a press |
| A second view | the same page, with other content: the same edges, top, side, foot, keys and way back |

No timeline, no row of tabs and no switch between fixed views stands on the page: a view opens from the thing that it is about. Where he began anew or a context was compacted, a quiet line across the page with its hour parts what was before. The list of the sessions stands with one session too, since it leads to those of his other projects.

## Bad beside good

One thing is strong, and nothing says the same twice. Bad, then good:

```
Commands (3 total)                                          Status: 1 running
[1] [BASH] main | python3 -m unittest -v test_calc | FAILED (exit code: 1) | 6.0s
[2] [BASH] main | sleep 30; wc -l *.csv            | RUNNING               | 30s
```
```
Commands  3  1 running                                                 3 of 3
  python3 -m unittest -v test_calc                         2 tests fail    6s
⠹ sleep 30; wc -l *.csv                                                   30s
```

A fault told from the inside, then to a person:

```
● foot of limits failed: AttributeError: 'types.SimpleNamespace' object has no attribute 'offset' at line 13
```
```
✗ The limits of the accounts do not show: their kit has a fault.     what happened   turn it off
```

What is cut is what he can guess: a path at its front and between two folders, since its end names the file, a command at its end. A path below his home begins with `~` everywhere, and a file of an agent bears its true path. No row, head or program shows a temporary folder: what is in it is named by what it is. Only the prose of an agent stays as it was written. The answers of a question, a price, the reason of a failure, the state of the work, a label, a title and the name of an agent are never cut, from 60 to 200 columns. Names in one list differ in the part that shows, and a list wraps or cuts its rows the same way at each width. What is cut shows whole under the pointer. How much is hidden stands at the end of the same row, as `…+12`, and never on a row of its own. A cut falls between two words where one ends near, each cut row ends at the edge of the others with its count reckoned in, and its mark has a line below it, so it looks like a thing to press.

