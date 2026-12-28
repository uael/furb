---
name: window-judge
description: Use before you begin a change of the window of furb, and before you say that one looks, moves or works right, for screenshots, films, hover, flicker, flows, an attempt to break it, a comparison with another program, or a verdict on an image.
---

# The window: how you work and how you judge

`window` and `window-feel` say what is right. Here is how you get there, and how you know. Only an image tells how it looks.

## The loop

One maker holds the whole screen, with one goal: each screen makes sense at first sight, and each detail is finished. Several makers, or a list of features as the goal, made it worse. Others bring him only faults that can be seen, and the owner of what lies below the window answers all else.

- **Search outside first**: published skills of designers and testers, as at skills.sh, the code of other programs, and papers. Take facts and never a text, and write under Sources what you took, or that nothing helped.
- **Work in the window that was committed last.** What you meet there yourself comes first in your next change. With nothing asked, look at the living session at full size, repair what is worst, commit it within minutes and begin again.
- **What was made without these skills is judged anew as a whole**, and drawn from nothing when it is not ready. So is a part that comes back from an older window, without what only that window needed. What people use stays, unless a person wished the change or a run showed the fault. Write down first what they like in it: none of that goes without the word of who likes it, and the commit names what went and why.
- **The way from a save to a verdict is part of the work.** `check/look.py` says the milliseconds of each step: an image takes 5 seconds at most and a film 10, and a slower round is repaired before the next change.

1. **Say the goal in one sentence**, from the side of who looks: "He waits, and wants to know which command holds him up." Then his stories: as a person I can ..., and I see ... . Take each verb of the thing: open, change, stop, go back, and each state. Write what must be true of it, each as a yes or no, and give its judge that list. When a person proposes a look, weigh it against your own best one, and say in three sentences what it gains, what it costs and which you take.
2. **Look at what stands there**, first at 150x60, a wide terminal, then at 70x55 and 70x28, a phone without and with its keyboard. Take a session as people have one: long, with several agents, failures, questions, programs of 30 lines and several folders of sessions. A tidy demo hides what is wrong. One call of `check/look.py`, with a `png` behind each state, draws each named screen and state, the empty, loading and failed ones too, or those that a change touched, in under 20 seconds, and two runs give equal images. An image that he gave of what he wants lies beside each capture until every difference is meant. A new power goes first into a row, a menu or a view that he knows. A demo meets the same bar as the window.
3. **Draw the whole screen by hand** as rows of text, at 140 and at 60 columns, in each state, before any code. Take two or three designs that differ in kind, weigh them, and build one. A color, a product or a sign that he names is a direction, so draw one other way to the same wish too. What has no source in furb leaves the drawing. An agent that did not draw it says first whether it is correct, complete and consistent, and whether a simpler way gives the same. When a new look can go more than one good way, he chooses first: two to four real screens side by side at full size, each with a letter, one recommended. No switch between variants stays in the code.
4. **Build it whole and rough**, then see it within seconds, and let who asked open it within an hour. Finish one act with each state, press, key, hover and motion of it before you begin the next one.
5. **Look, write, repair.** Open the image. Write down each fault before you repair the first, repair all in one go, and look again, with the image of before beside it where a part changed. First what the whole says, then the parts, then the cells. Go on while a round still finds a fault. Lay the view beside its drawing, and repair each difference or write it down as a decision. On the whole screen each row that changed belongs to the wish, or is a fault. Turn a word of taste, such as heavy, into things to count, and count them on ours, opencode and Crush. At each look ask whether a designer of the best graphical programs would sign this screen: after a no, weigh another way before you polish a part.
6. **Then move**: play the flow and leave the path. Take one film of many acts in a row, since a fault often stands between two acts.
7. **Then one idea more**, as `window-feel` asks.
8. **Let another judge it**: a session that did not build it gets the images, the films, these skills and the words of who asked, as they were said, and not your opinion. It answers first whether each of those words can be seen in the images, then names as a strict professional each place that looks like a draft, a technical dump or what a model draws by default. Refuse with its reason a finding that is false or adds more than a person would miss. After a repair it plays each fault again on the build that you name: gone, still there, not seen. Then a fresh one on the strongest model looks at the whole, with real images of the best others beside it, until one names no fault. On the running window he answers met, not met or not seen, with the place, for each story of `client` in `check/stories.toml` and each rule of these skills. The owner first reads what is not met. What a kit draws passes `client`, who owns the look, before its owner calls it done.

**A round on the look waits for no check and no build of the repository.**
**Tell a poor execution from a wrong idea**: did the person refuse what it is, or how it does it, such as slow, badly spaced or hidden at first? The second gets one short round of polish that measures and repairs each fault that was named, and no new design. After the first, or when he refuses the whole window a second time, begin from the empty screen with each named screen, one set of colors and your way of work: a list of small repairs answers nothing.
**A question about a thing that is there says that it did not work for him.** Do first what he did, in the very window in which he saw it, before any edit, and again after each repair. Say whether the window drew wrongly what is right below it or showed rightly what is wrong there, with the row or the widget that proves it. An explanation on the screen is the last way.

First make it right to use, smooth, beautiful and simple. What guards it against rare harm comes after that, and never in its place.
A fault that somebody tells you is one example of its kind. Look for the others yourself: the list is your work and never his.

## Commands

`check/look.py` is the one door. It opens the real window on the real furb in a home of its own, with no model, says how long each step took, and prints the screen at each `look` and at the end.

```
look="uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py"
$look 'model say("It is done")' 'open 120x40' 'send Go' 'see It is done' look 'png /tmp/now.png'
```

`model` gives the program that answers in place of a model, one for each reply, and with none left it says `heard: ` and the words. All steps stand at the head of `check/play.py`.

A window of now on a program of before lies: what a widget and the Rust below it changed together looks broken there. So build first, or name in `FURB_PLAYED` the program that was built from these widgets, and in `STILL` a folder with its texts.

A second window on a session that goes on now shows a change as he will see it: look there before you say that it is right, since a session of a play has no work behind it. All windows of one person share the draft and the view of a session, and the draft is his: what you type stands in his own input. So open a view by its press, send nothing, and put all views away before your first step and after your last one.

| What you doubt | The steps |
|---|---|
| all screens at once, the loading, empty and failed ones too | one call with a `png` behind each state, and `size 74x40` between two of them |
| light paper, a terminal that draws images | `open 120x40 light`, `open 120x40 kitty(0.41.1)` |
| what moves | `film /tmp/f.png` in front of the steps: it names each row that jumps, each cell that flashes and each answer that is late, and draws the frames that tell it. `moves/3 TEXT`, `calm/3 TEXT` and `still/3 TEXT` for one text |
| what a step changed | `diff /tmp/d.png` behind it: the rows as text, and that part alone before and after |
| whether each letter can be read | `reads TEXT` |
| what breaks beside a goal | `walk 150 7`, `kill daemon`, `kill window`, `kill link` |

A step that is red is a fault. That none is says nothing about beauty: for that open an image.

## What you look at

One image of full quality shows more than several poor ones.

At full size, a cell of 9 by 18 pixels or more, a judge sees nearly every fault: `png` draws one of 15 by 33. At half he misses short bars and seams.

- **Full size is the default.** Each image that a verdict rests on has it.
- **A detail gets a crop at double size**: a bar, a seam, a sign, a hue, the end of a row.
- **A smaller image only finds where to look**, such as an overview of many states. It never ends in "good": what matters there is seen again at full size, and so is each fault that it suggests.
- **An image that is too wide loses detail without a word.** One with a side of more than 1,568 pixels is made smaller before a model sees it, which is a screen of 104 columns by `png`. `diff` and `film` cut to the part that changed, and a film of whole screens is an overview.

An image costs its width times its height in pixels, divided by 784, in tokens: 1,900 for 74x40 by `png`, 2,300 for 120x40, 300 to 600 for a crop. It is drawn in JetBrains Mono, and a sign that this font lacks comes from another font of the machine, so its form there is no fault of the window. One that no font has is an empty box.

**Think before you capture.** Write the doubts, in a line each:
1. What can be wrong in what I changed? What else is drawn by the same part, and could be worse now?
2. Which of these does a number or a text settle, better than an eye? `look` tells the words, each with its row and its column, so edges and gaps too, `reads` a contrast that is too weak, `point` and `press` what a press says and does, `still`, `moves` and `calm` what moved, and the milliseconds behind each step how late it came. Read these first.
3. Which one rich scene shows most of the rest together, in place of four poor ones? A long name, an open question, a command that runs and a thing under the pointer fit in one frame. The images of a round come from ways of use that differ in kind, and together show 95 of 100 moments that he meets. A new look is judged on one build and a real session: first screen, several agents at work, long answer with code and a change, question, motion. Ask of it: if this fault were there, would I see it here, at this size?
4. Which detail needs its own crop? Each bar, sign, edge and hue that the change touches.
5. What must stand alone? The balance of the whole, the first and the empty screen, and a motion: a crowded scene hides them.
Name the flows that the open changes can alter, and play and film these alone, one for several changes.

**When to look.**
- With the kit `images` on, `await view_image(path)` puts an image before you, and `crop="800x600+0+200"` a part of it. `read()` gives none.
- After a repair look at the part again, at full size, and at the whole once more at the end.
- A detail that somebody shows on a picture of his own: crop his picture there first and name what stands at each point, from left to right, then the same place on yours. A cause taken from the source and a proof by a search in it closed a dark gap twice while it still stood on his screen.
- Before you say "ready", you saw the whole view and each detail that the change touched, at full size or more. Stop when no doubt on quality is left, or when only a person can settle it.


## Judge an image

Do this in this order and write each answer down, since an answer with no place in the image is an opinion.

**First where the eye goes.** Name the three things that pull most, by size, contrast and hue: the largest bright area, the loudest color, the boldest text. Then write what he must know at this moment. A thing that pulls and does not matter now is a fault, and so is one that matters and does not pull.

**Then measure.** For each plate, box and block write its left and its right column and its first and last row. For each hue write all that it says. For each fact write where else it stands.

**Then answer.** Each answer is yes or no with the place and what should stand there. It is no when any part of the question is no, and also when the image shows the thing and leaves you in doubt. `not seen` is only for what no still image of this screen can show, and names what would. A question about a part that this screen does not have, as the input in a view without one, is yes. A fault counts once, at the first question that it breaks, and the later ones are answered without it. Judge what stands there and do not excuse it by a cause that you guess.

| | Question | Weight |
|---|---|---|
| S1 | Does each of the three things that pull most matter at this moment? | A |
| S2 | Do all plates and lit rows of the page share both edges, his message and the input too? Does a side begin and end with what stands beside it, and is each bar as high as its plate? | A |
| S3 | Does he see with no scroll what runs, what it waits for and since when, and whether he must act? Does what works look alive at the first look, by a spinner and a lit row or a light on its word, and what rests look at rest? | A |
| S4 | Is each word one that he would say, and true at this moment, also in the foot? Is there no name, error, path or id from the inside? | A |
| S5 | Has he here all that he needs to choose or to act: nothing of it cut, covered or left out, and the thing that `enter` takes lit? For an agent that is not on the page, one row in `warn` that leads to its question is enough | A |
| S6 | Can he see and change where he types who reads him, the model, the effort and the mode? | B |
| S7 | Has each hue outside of code one meaning? Is there no green, one accent, and prose without colored words all over? | B |
| S8 | Does each fact and each state stand once, with its one sign, but for the names that `window` lets repeat? | B |
| S9 | Is the air equal: above and below, left and right, the same gap for the same relation? | B |
| S10 | Do signs, text and numbers each stand in one column all the way down? | B |
| S11 | Is what supports quieter than his words and the answer, also in grey, and still readable? Tips, times, results, and programs that ended support. The contrast is 3 to 1 at least for a time, a hint, a thought and a word that only goes with another, and 4.5 to 1 for all else, such as a folder, a limit or a state | B |
| S12 | From 110 columns on, does the width show the context as a share with its bar, and the list of the sessions, also with one? Is the page neither tight nor loose, as in `density.png` of the skill `window`? | B |
| S13 | A view, a list, a dialog: is it the same product as the main page, with its edges, top, foot, words and way back? | B |
| S14 | With the same moment of another program beside it, both as a real terminal showed them and with no name on them: does this one win, and by which detail? Judge use, the steps to the goal, feel, taste, coherence, ease and beauty, each by itself. A tie is a no. With no such image: `not seen` | A |
| S15 | Is it beautiful: would he show this very screen to a friend with nothing explained, and does a fresh agent that never saw it say from the image alone what each thing is, why it stands there and what he can do there? One that it names wrong or passes over is a no | A |
| S16 | While several requests go on, does he see at one look which program and which answer belong to which message, what is done and what is open? | A |

**The verdict follows from the answers**, so two judges reach the same one:
- a "no" with weight A: **not ready**;
- three or more "no" with weight B: **not ready**;
- one or two "no" with weight B: **nearly**, with the list;
- none: **show it to the owner**, once what is `not seen` was seen too.

Give a judge, unnamed, a window that was refused among the images, and take no verdict of one who lets it pass.

Say the verdict first. Then the faults, the heaviest first, one for each cause, each with its place, what stands there, what should stand there, and the smallest change that gives it. Then what is good and must stay. Then what nobody looked at. Never soften it.

## Judge a film

Two good images hide what happened between them. Film from before the input until all rests, and look at the frames that differ, with their times. A judge sees no film: give him what `film` says and its image, and claim nothing of a frame that is not in it. Film one minute with no key and no pointer too: the seconds go on, and a pause, a lost link or a silent provider shows and leaves within a second. Film the same scroll, menu and streamed answer in opencode and furb in one real terminal: where furb answers later or moves less evenly, it is not ready.

| | Question | Weight |
|---|---|---|
| F1 | Does something answer in the frame after the input, within the bound of `window-feel`? | A |
| F2 | Does each row stay, but the ones that he moved and the text that comes at the end? | A |
| F3 | Is no frame empty, half drawn or neither the state before nor the one after? | A |
| F4 | Does the thing under the pointer stay, light up as a whole, and go dark when he leaves? | A |
| F5 | Does what works show it all the time, and stand still when it ends? | A |
| F6 | Is each motion in the table of `window-feel`, with its measure, soft at both ends? | B |
| F7 | Does a loader show only for work that takes longer than 300 ms, and name the work? | B |
| F8 | Does what follows the hand hold the numbers of `window-feel`? | A |

## Judge a flow

1. Write what a person wants to get done, in his words. Play it from the first screen to the end, on the real program, at the pace of a person too: press a thing as its loader goes, and see that the press counts. Read the steps and their times first, and look at the steps where he may hesitate.
2. Before each step write what he expects to happen. What surprised you is a fault, also when it worked.
3. Count the steps and the seconds in which nothing changed on the screen. Take one step out.
4. Give it to an agent that has never seen the window, with the goal alone. Where it stops to think, the window did not say enough. After each round one with a high effort walks several talks on a scripted model, until it names no fault of look or motion.

## Leave the path

People follow no flow. Draw the states as a graph: at each state, all that he can press, type and turn. Keep for each view one list of its acts and states, each with the run and the build that showed it: a change opens again those that it can reach, and an act with no run is named. Walk the edges, the odd ones first, with no wait between two acts, on five fresh starts:

- an act in the middle of another: change the model while it answers, stop while a list is open, scroll while text comes, answer a question while another opens;
- the same press twice, a press beside it, a press on what just moved, a press and then a drag away;
- `esc` at each depth, back and forward, a view opened from a view;
- do, undo and redo, and a choice of one, several, one again, none and all: only the chosen changes, and one undo brings all back;
- two hundred calls, agents or files at once: they fill in in the order in which they began, and no key waits longer;
- a resize, a narrow window, a light paper, a wheel over each part;
- a draft in the input through all of it;
- an answer that is longer than the screen, at its end: a short one leaves room, and hides what lies over its last rows;
- a link that is lost, a session that ends, a window that is closed and opened again;
- worst real data: a name of 80 letters, a path of 200, one item, a thousand, a sign of two columns, a command that writes 10 MB, an empty answer.

Keep each walk that broke as a scenario, so that nobody walks it by hand again.

## Beside others

Put the same moment of another program beside yours: the first screen, a long answer, six commands at once, a question, a failure, a change, the list of commands, a picker, the settings, an image that he pastes, one that an agent shows, the input, a view of a kit, the history, a completion, a session elsewhere. Of a fixed set of 30 such moments ours wins each aspect against the best image of any other program, and one that is lost or equal stays open work. For each name the program that solves it best, and what furb does beyond it.

- **Who is in it.** The best apps of this month, sought anew before each round and never from memory. For the terminal, the desktop and the phone take the installs of 30 days at formulae.brew.sh, the stars at GitHub and the ratings of the App Store, then what people wrote who used several. A name enters by such a count or voice, with its source, and stands for what it is praised for. In December 2026: OpenCode for its calm and its finish, Crush for its look, Claude Code for how it shows work, Pi for how little it shows, Herdr for who waits, Orca and Conductor for a review, T3 Code for one talk on each device. Take the finish of their details, and never a layout or a number of views. One list names each motion, gesture and detail of the most finished one, and each act of its program block: here as good or better, or a fault, or gone for a reason. The ten felt each hour come first. Two older windows of furb are in it too, whose images the private notes of the folder of the widgets name.
- **The input** has rounds of its own, at rest, with a long draft, with chips, with a list open and in Python, until it wins.
- **Before you draw a view**, go through the acts of the best graphical program for it, and say for each whether the window has it and answers as well. A limit of the terminal, the sandbox or the session is moved first, and excuses a poorer one only after a try that failed.
- **Compare what a terminal showed and never a drawing.** Show each program at work in a real terminal, with an image or a film of the same steps. What our own code draws from cells, as `png` does, only says where to look.
- No test or capture brings a window to the front or takes the keyboard or pointer of the person at that machine. Open such a window behind all others, and leave it open for the next run. Keep the moment of each step beside the frames of a film, and count from there how late an answer came.

Open each pair at full size. For each say who wins, by which detail, and what you do about it.
Then let ten readers of several makers choose, each by one pair of the same session with every name covered, ours first for every second one: which would you work in all day, why, what does the other do better, and what is the worst fault of each, with its place and its size? What three of them name is the next change, and one that names what the image does not show counts for nothing. Ask two at a time, since `start_agent` refuses more, and one that answered still counts for a moment.

## Before you say that it is right

- Each state, paper and width that you name was looked at, by an eye or by the number that settles it. Say which. Each row of the table of places in `window` that the change touches was held against the image.
- Each message in which the person spoke of this part was read again, and each demand has the run that shows it, or is open.
- A verdict on the look rests on the living session, at its end and at three places of its past, and never on a scene that its maker wrote.
- The window is finished only when each named screen, opened one by one at full size, is clear and polished: one no holds all back.
- The verdict "right" rests on images of a real terminal. Those that `png` draws from cells serve the loop.
- Who asked for the change gets one pair for each change, before and after, cut to the part that changed, and a film where something moves. The whole screen comes only when the part alone does not show it.
- You saw the fault once with the same steps before the repair. A window that froze before a person is kept open, and a `sample` of it is read before anybody ends it. Else the steps may never have reached it.
- What a script cannot show, such as the feel of a real mouse and the font of a real terminal, you tried once in one, or you say that nobody did.
- `check/stories.toml` holds what a rule can hold, by steps such as `reads`, `still` and `calm`. A new rule that a program can count goes there and not into a text.
- Only the owner accepts how it looks, on images of a real session. While he is away the change can be committed, with its pair of images and the way back on the list that he reads first. Show him what passed, whole and in few images. It comes into his furb once its commit is green at GitHub: look at that very window then, on his own session, before you call him.
