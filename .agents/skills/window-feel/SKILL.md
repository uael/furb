---
name: window-feel
description: Use before you design, change or judge what the window of furb does when a person points, presses, drags, scrolls, types or waits, such as hover, a menu, a key, a draft, a loader, progress, an error, an animation, flicker or the way back.
---

# The window: how it feels

`window` says how it looks. Here is what it does. The aim is a window where each thing that he sees can be asked, opened or changed at its place, by the way that he tries first.

## Everything on the screen is a thing

Go over the screen word by word. For each noun answer: what does it show when he points at it, what does a press do, what does the second button offer, and what is its key and its command? "Nothing" is an answer for prose alone.

| He sees | He points | He presses |
|---|---|---|
| the model, the effort, who reads him, the folder | what it is and what a press does | the choices open right there, the current one marked. Who chooses there who reads him sees the page of that agent at once. One press more changes it |
| an act of a program | what it gave, or why it failed | its whole output opens in its place |
| a call that asks an agent | who answers, since when | the work of that agent, with the way back |
| a name in code | its name, its type and at most four rows of its value now | its fields open one below the other, each to be opened again. The foot says which line made it |
| a text that was cut | the whole of it | it opens |
| a file, a link, a count such as `+3 −1` | the path, the address | the file, the page, the diff |
| a sign of a state | the word for it, and since when, on the sign alone: the rest of the row tells what a press on it does | what caused it |
| an identifier that opens nothing, such as a commit or the name of a call | what it is | it is copied, and a line says so |
| a part of the context | its tokens and its share | that part of what the agent reads |
| a key in the foot | what it does | the same as the key |

- **Three ways to each act: the pointer, a key, and a command with a name.** Each does the same and shows the others. When one is missing, the act is not done. On one screen an act has one button in sight.
- What looks as if it could be pressed can be pressed, and what cannot looks still. What he can change looks so at rest, by a sign or a word such as `change`. What cannot be pressed yet looks so, and says under the pointer why and what it waits for. A press that does nothing is the worst fault of a window: better no button.
- **One press does one thing**: it opens what its label names, goes to a place or changes a value, and never two of these. What it changes is in sight together with what was pressed. A press that leads somewhere ends with that very thing on the screen, lit once. Only the button that names the end of a question, a request or a thread ends it. A choice that holds already says in one line that nothing changed.
- A change acts on the thing that he chose, at its place, and never leaves the old one beside the new one. From a file, an image or an agent that a session made, one act leads to the lit place in the talk where it was made.
- Where a list lets him act on a row, such as agents, sessions, files or comments, he chooses several by keys or pointer, takes one out, takes all or none, sees the count, and one act goes to all of them.
- An act never stands in one place only because it was easy to put there. He changes the model where the model is written.

## The pointer

- The whole plate or word under the pointer lights in the next frame, and it alone. A hover changes the ink alone: its words take the brightest one of the screen and the ground stays as it was, since a ground that lights says that something is chosen. Nothing moves, nothing gets longer. It is gone as soon as the pointer leaves. To choose a thing changes its ground or its mark alone, and no word of it.
- What a thing is and what a press does stands in the foot while he points at it, so it hides nothing. Of what a kit put there it names the kit. What needs more than a row, such as a value or the whole of a cut text, opens after the pointer rests 350 ms, `REST` in `crates/furb-client/src/window/hand.rs`, beside the row or below it and never on it. A press opens it for good. While he drags, nothing comes.
- A press is a down and an up on one thing. He can leave before the up, and nothing happens. It counts also when the thing was drawn again between the two, and when the pointer slipped by one cell. A press outside of an open dialog, menu or card closes it, and does nothing else.
- A drag selects text, two presses take the word and three the line. While he drags, the wheel or an edge scrolls on and the mark grows. At its end the text is copied, and one quiet line says how many characters that were. Signs, line numbers and bars are not in the copy.
- The second button opens the acts of the thing below it, right at the pointer. The first row names the thing, then comes the usual act, what destroys comes last and in `bad`, and it shows `esc`. While he points at a row that can be renamed or removed, a sign for each stands at its end, in cells kept free.
- The wheel moves what is under the pointer. The two side buttons of a mouse, `alt+left` and `alt+right` go back and forward, also from where a name was made, to the very rows of before. A list that scrolls holds all its entries, and no row stands there to show more of them.
- **What is under the pointer stays there.** Only he moves it. A second press at one place never meets another thing, also while text streams, a list sorts itself or a card ends.

## Keys

| Key | It does, everywhere |
|---|---|
| `↑` `↓` | the next thing. They stop at the ends of a view, and go round in a short list |
| `enter` | the main act of the chosen thing, the same as a press |
| `esc` | closes what he opened last, and only that: the menu, the detail, the view, a list at the side. It never changes the session, which `alt+left` does, and never throws a draft away. Where no step back is left and work runs, the first press says that a second one stops it |
| `tab` | takes what is offered, or goes to the next group |
| `ctrl+c` | empties the input, or closes what is open. With the input empty it refuses the question that has the keys, with no second press. On an empty input it stops nothing without saying so first |
| `ctrl+d` | leaves. When work runs in the last window, he takes first whether it goes on, pauses or ends |
| `pageup` `pagedown` | half a screen |
| a letter | writes. It is an act only in a view where nobody writes |

- A key acts at once and with no animation, since he presses it a hundred times a day.
- What he can do now stands in the foot, and `ctrl+p` finds each command by a few letters of its name. One key loads the window anew with the draft kept, and stands beside that command there.
- In the list of commands each one is a row: its name, its slash form and, at the right, its key. What the lit one does stands once, below the field.
- The help stands in four to six groups by what he wants to do, fits on 40 rows, shows each sign of a state beside its word, and opens the rest by a press.
- No act needs a key with ⌘, since a terminal keeps those for itself.
- A new key: first `git grep -nE 'key\("' -- crates/furb-client/widgets kits` and `grep -nE 'key\("' ../furb-*/window.py` for those that are taken, the second one for the kits that stand beside this repository. Ask the owners of the views and of the kits which one they are about to take: two chose ctrl+n in the same hour. Give it a row in `HELP` of `crates/furb-client/widgets/views.py`. Of a key of a kit the first line of its docstring is all that `/help` tells.

## The input

- **What he wrote is sacred.** It survives a view that opens, a question, a refusal, a new version of the window, a restart and a kill. No key of his draft ever answers something that opened by itself. Each field in which he writes, also one for a name, keeps the keys until he leaves it.
- As he types, the rest of the newest line that begins so stands in `faint`. `→` takes all of it, and the key that jumps a word takes one word. It offers no command that failed and no path that is gone while another earlier line fits. `↑` goes through what he sent, first in this session, then in this project, also in a window with no history of its own. A draft that he left for it comes back.
- `/`, `$` and `@` open a list over the input while he goes on writing. It is filtered by what he types, says what each entry does, marks the current value, and goes on to the values: after `/model ` come the models. Each value says what it gives, and an effort also what it costs in time.
- Each list that opens has both edges of the input, shows 8 rows at most, by `rows_` in `crates/furb-client/widgets/input.py`, scrolls inside and leaves the last rows of the talk in sight. One act sorts it by what its columns show, such as the name, the time or the state. One of five entries or fewer shows no field for a filter until he types. With a session chosen behind `@`, a key opens its work.
- A picture, a file and a long paste become a chip at their place in the text. A picture has a small colored icon and a name with a number and its true kind, such as image-1.png and then image-2.jpg. A press on a chip opens it, and one delete takes it away. A color or a mark in the input begins and ends on the cells of its words, also after an emoji, in a wrapped row and in Python.
- A question stands right above the input, and the input takes its hue while the question has the keys. One choice is lit from the start, a press takes one, a number and `enter` too, and the last is his own words, which he writes in the input. While a draft stands, the question waits and takes no key. With several open it is plain which one he answers.
- A message that waits for the agent is seen at the end of the talk, and he can still change it or take it back.

## A wait

- Each act shows its effect in the next frame, before the session confirms it. What is not confirmed yet has a quiet mark.
- The first frame of a window comes at once, with an input that takes keys. What still loads fills in later and moves nothing.
- Work of more than a second says **what it does now, for what, since when, and how to stop it**. When it waits, it says on whom and who can act. When it takes longer than usual, it names what takes the time: the model, a command, the network, a limit or a busy machine. Four facts in one row:

```
⠹ Waiting for the limit of opus, which resets at 15:20          4m 12s   ■ stop
```

- What only listens, or sleeps until an hour, is drawn as waiting with that hour, and never with a sign of work.
- A long work names its steps as they come, with the ones that are done. A press on its spinner opens them all: done, running and left. Of a program that works longer than 10 seconds the next steps stand in `faint` below the one that runs. He watches it work, and does not count seconds. A result that is ready shows at once, before the others.
- One message gets one answer on the screen. While text streams, the same words never stand twice, and two answers never seem to come side by side.
- What is there stays until the new one is ready. Never an empty frame, never a blink, never a thing that goes and comes back. What must come has its place, its last size and a name that says what it will become, such as image or change, from the first frame. What cannot be drawn in full in time shows first in a plain form there, such as text before its colors.
- A loader that shows for less than 300 ms is a flash: begin it after that time. Two kinds of loader mean two kinds of work, or one is wrong. A loader ends when the work ends, also when he stopped it, and from that very frame on the thing takes a press.
- A state that ends, such as a pause, leaves each place that shows it in one frame, with no key pressed. What he changes, such as the model, changes in one frame too, with all that follows from it.
- What failed or was refused stays at its place with its reason, through time and a restart, until it is settled or he puts it away by its button. A press folds it, or a notice of furb, to one row that keeps its sign, and the next one opens it. When what failed works again, one quiet line says so and what had stopped it. A line that goes by itself is only for what he need not know.
- He can always go on: write, scroll, open and stop, whatever runs. What only tells somebody something holds up no work and never looks as if an answer were awaited.
- A view takes the form that fits its count: a few things stand open, many as a small row each whose press shows the state before and after, and very many come with a search.
- Draw each state before you build: none, one, many, too many, comes, waits, asks, failed, refused, stopped, the link is lost.

## Motion

Motion tells that something works or that something changed for him. A window with no motion looks dead while it works, and one that moves for no reason is noise. So there is one small language, the same in each view:

| It says | It looks like | Its measure |
|---|---|---|
| this works now | one light goes over all words that say so, from the top to the bottom and back: through a word, over the gap, and into the one below at the side where it went out. It has six forms of one family: round, a breath, a glide with a tail, a tide, two that part and meet, a ripple. Its color wanders into the accent and back | 20 columns a second and slow at both ends, so one word alone has a round of 2.4 s. After 7.2 s the next form comes in over 1.2 s, on the same clock, with no pause and no jump |
| this line runs | its number turns into the spinner of its kind, and its ground is lit | one cell, 8 signs a second |
| this began to need you | its ground rises in its hue once and falls back | 1.4 s, once, never again for the same thing |
| this takes time | the seconds count | from the first second on, in a column that does not move |
| he thinks | his last words pass in one row | at most 10 times a second, no row more |
| he dictates | small bars move with the loudness of his voice from the first moment that the bar is held, and lie flat when nothing is heard | no row moves |

- Each word that says what goes on now glows, in each place: `shine(word)`. All of them share the one light, so what works belongs together and one place at a time draws the eye: a light for each word was too much. Where it is not, a word keeps a faint swell. One that comes, goes or scrolls lets no other word flash: judge that by a picture with time to the right and the cells of all words below each other, since single frames show neither the way of the light nor a leap. A spinner stands only where a line of a program or one command runs, in the place of its number or its sign. The window draws both from the clock, thirty and eight times a second, so nothing else runs for them.
- Ease the light in and out. A hard spot that jumps from letter to letter looks cheap.
- Each great moment, a program that begins, a question that comes and work that ends, has one small motion of its own, finished to the last frame.
- Motion changes ink and ground. It never moves a row, never changes a width and never delays a key.
- Text goes up, and only when something comes at the end. While he reads further up, nothing that comes moves his rows: a mark says that there is more below.
- An act keeps the place among the others that it got when it began, also when it runs, ends or asks. Its height on the screen is not fixed, since the page grows upward from its end. What must stand last is a second row that points to it.
- A thing opens downward from the row that he pressed, and that row stays. What is open and long closes from any of its rows, by a sign that stays in sight.
- When no work runs, nothing moves and the window draws nothing. With the setting `motion` off each loader is its first frame, and the words and the seconds say the rest.
- Before you add a motion, answer three questions. What does it tell? How often does he see it: a hundred times a day means none, once an hour means it may be seen. Does the screen still say it when it stands still?

## What follows the hand

The wheel, a fling on a trackpad, a drag, a held arrow or page key, typing, a move through a list and a resize are one kind: the hand goes on while the window answers. Here smooth is the whole design, and the motions above stay away.

- **Each picture of the display shows where the hand is now.** At 120 Hz that is one every 8.3 ms, and the terminal needs a part of it. So the window has 4 ms from the input to its last byte, at the median, and 8 ms at the slowest, in a long session too. The other skills name this bound and repeat no number.
- **No easing, no glide of your own.** The system already slows a fling down. An animation on top comes after the hand and goes on when it stopped.
- **Even steps.** The eye holds on to one line and follows it. It can follow three rows at each picture, and it loses the line when the text goes 3, then 27, then 6. A late frame makes the next step large, so an uneven step is a slow frame that he sees.
- **When the hand stops, the text stops.** Turns that came while a frame was made go into the next one together. None waits in a queue.
- **Whole rows.** A cell cannot show half a row, so evenness is all the smoothness there is. One turn moves as far as the fingers went: a terminal may send one turn for each row of a trackpad and three for each notch of a wheel, so try both by hand.
- **At an end the text stands**, with no bounce and no flash, and the first turn back moves it at once. What is older is asked for before he reaches the top, and it comes in above without moving his row.
- **Only the text moves.** The head, the side, the input and the bar of the scroll keep their places. No row lights up because it passes under a pointer that rests: the light comes when the text rests.
- **Text that streams in below gives way.** It moves no row that he reads, and it costs his scroll no frame.
- **What lies over the text**, such as a selection, a found word, an image or a menu, is drawn in the same frame as the text below it.
- The view of the changes shows its first rows within 100 ms and follows the wheel as the page does, with 10,000 changed lines in 200 files.

**A fast action is judged by its worst frames, never by the mean.** One frame of 50 ms among a hundred good ones is the one that he feels. So play some 100 turns of the wheel at 120 a second, up and down, then a held page key and typing, in a long session and on the largest screen. Take the time at which each frame ends, by its `\x1b[?2026l`, and how far the text went in it. `never-lags.key` in `check/stories.toml` plays a key and the wheel in a session of 4,000 rows:

| What | Good | Why |
|---|---|---|
| from an input to the frame that shows it | 4 ms at the median, 8 ms at the slowest | a later one misses the next picture of the display |
| between two frames that move | 8.3 ms, and none above 16.7 ms | above it a picture is shown twice, and the eye sees a stop |
| rows of one step | the same in 95 of 100 steps, never more than twice the usual | the eye follows a line only when it knows where the next one lands |
| frames that change nothing | none | each one costs a whole step and takes the time of a real one |
| rows written | those of the text, none of the head, the side or the input | what is written again can flicker |

- A display of 60 Hz hides half of this, and a busy machine makes it worse. Say which display and which load, and do the slow case twice before you name a cause.
- A synced frame, mode 2026, shows whole or not at all, so it prevents a torn picture and makes nothing faster.

Good: 120 turns a second give 117 frames a second of 3 rows each, and the last one comes 3 ms after the hand. Bad: the same hand in a long session on a wide screen gives 24 frames a second, with steps of up to 27 rows, and the text still moves 85 ms after it. Both windows look the same in an image.

## The way back

- All views and the ways between them stand on one map: a new view gets its way in, back and forward there before it is drawn.
- Each view that he opens has a way back at the place where he looks, and it takes him where he was: the same row, the same scroll, the same fold.
- What came to its end while he looked elsewhere keeps its mark until he has seen it.
- After an act he stands where the next one is likely: on the next question, on the row that he opened, in the input.
- What destroys, sends or spends says so before, on the button itself, and can be undone or asks once. An act that can hit more than one thing says which, this one, the chosen ones or all, with their count. Before work that costs money he reads its steps, the price of each and a sum that adds up. What only looks changes nothing.
- What can be undone comes back whole and by the same act everywhere: a setting, a message, a change, an agent that was ended.
- What was made once is kept: a second press on a finished act shows its result, and a new try repeats only what failed.
- A session that is opened again shows what he left: the scroll, the folds, the draft. What he closed or threw away stays away.

## One idea more than was asked

Doing what was asked gives a correct window, and never a great one. With each piece of work try one idea of your own for how it answers, moves or connects, small and a little bold. Bring him two or three at once, an image of each, and work on with what he adds. Build it, film it, and keep it only when the window is worse without it. Say in one line what you tried and why it stayed or went, that it is an addition of yours, and how he takes it back. At a rare moment, such as the first screen or the end of long work, one light touch may make him smile. Where he works there is none.

Ideas that stayed before: the call that asks an agent shines while that agent works. The row of an agent lights when he points at the line that waits for it, and the other way round. What was taken from a list keeps its color as a chip in the text. The bar of the input takes the color of what it is for, so he sees where his words go before he sends them.

## Sources
Facts taken in our own words, with no text copied.
- The light over a word has the form of the one in [opencode](https://github.com/anomalyco/opencode), `shimmer-text.tsx`, MIT.
