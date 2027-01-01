# How furb looks

The brand comes first, and its colors stand in `brand.json` beside this page. The website, the window, the README, a chart, a film and a post follow it, and none of them lends it a color. Who makes a new piece reads this page first.

## The form

**The page is the run.** One real request opens it, drawn from edge to edge of the screen: the width is the time that it took, a blue block is a stretch in which the model wrote, and the line between two blocks is what ran without it. A second has the same width in each run further down, so a short run ends early and leaves its room to the request.

- A run has a zero, its last second and the name of its model. A block says what was written in it, and one too narrow for words stays plain.
- The claim stands above the run and what came of it right below, on the same scale. Nothing has a frame around it: parts are told apart by space and by their form, and no two parts that show different things share one.
- **What one types stands on a plate**, a grey ground with a blue Copy at its right. A program or an output stands on the bare ground, between two thin lines where it can be copied.
- A request is a heading that begins with "You ask:".
- Corners are square, lines are 1 px, and nothing has a shadow or a gradient. Only the window has round corners, of 10 px, since it is a picture of a thing.
- The night is one band over the whole page, for the one part in which somebody plays.

In the window a letter of the terminal is the measure, the message stands on a grey ground with a blue edge, and what furb writes on the bare one.
## The logo

`docs/mark.svg` for light, `docs/mark-dark.svg` for dark: a ring with a λ whose arms run into it, all of one thickness.

- It stands in one ink. Only the large one of the window has two, with the λ in blue and a light that goes through its dots.
- It is never tilted, filled, cut or drawn without its ring. 16 px is its smallest size. A quarter of its width around it stays empty.
- The name is `furb`, in small letters also at the start of a sentence, bold and right of the mark. It is a coding agent.

## The colors

Blue is furb at work: the seconds in which its model writes, its bar in a chart, the λ of the logo. It is also what one can press, and in the window the edge of the person's words. It never means that something passed, is new or is good, and it fills no large ground but the blocks of a run.

| Word | Means | Dark | Light |
|---|---|---|---|
| `paper` | the ground, in the window that of the terminal | `#101010` | `#f8f8f8` |
| `ink` | headings and what counts | `#eef3f6` | `#0d1f2c` |
| `accent` | the model at work, and what one can press | `#8ec5e6` | `#1c5d86` |
| `good` | passed, added | `#93d8a8` | `#12663f` |
| `bad` | failed, taken away | `#ff9f8e` | `#a62c20` |
| `warn` | waits for the person | `#f3c57c` | `#845200` |
| `dim`, `faint` | beside the point, and hardly needed | `#9a9d9f`, `#747678` | `#576068`, `#798085` |

Code has four more, `keyword`, `string`, `number` and `call`, and they stand in code alone. Passed and failed have a sign or a word too, since a color alone says nothing to who cannot see it.

`inks()` of `crates/furb-client/widgets/widgets.py` holds the values of `brand.json`, and a law is red when the two differ. The window mixes the rest from them for the ground of each terminal, so that all can be read there, and `docs/site/colors.py` runs that code as the site is built. So change a color in both, in one commit.

A color that changes goes into the recorded windows, the moving logo and `share.png` too, or the page shows two makers.

## The letters

IBM Plex Sans for all that is said, headings and labels too, and JetBrains Mono for commands, programs and what they wrote. So a letter of the terminal always means that it stood in one. In the window all letters are those of the terminal.

On a wide page the claim has 63 px, a request or a heading 42, the result of the first run 38, a smaller heading 25, a text 18 or 19, a note 15 and a program 14 or 15. On a phone they are 34, 29, 30, 21, 17 to 19, 15 and 13. Headings have the weight 600 and stand closer than the font sets them. Nothing stands in capitals or italics.
## A picture of the window

- It is drawn from the cells of a real session, in the first theme and dark on each page. It is never painted by hand, and no color of it is changed to fit a page.
- It has no bar of a system around it. Its program stands beside it, and the button that plays it right below.
- What is a recording says so below it, in one place.
- The words of a run stay as they were written. What is left out shows as three dots, or stands behind a button that says how much it is.
## A chart

- It begins at zero, and furb is blue and all others are grey.
- Its numbers stand in columns at the right, with one head above all of them. What failed is an outline in `bad`, so that blue stays the strongest mark.
- Beside it stand how many runs it comes from and where furb loses.

## Three that were wrong

- A website whose own color was mint, beside a window in violet. Each was fine alone, and together they came from two makers. Mint also meant "passed", so half of the page looked as if a test had passed.
- A strip of 50 small bars as the first picture. It was exact, and nobody could say what it showed. A result comes first as the thing that a person has afterwards, and its measure below it.
- A page in the letters of the terminal, with a violet edge at each request and a frame around each example. It was tidy, and it looked made by a machine, since each of its parts had the same form and could have stood on the page of any tool. The run from edge to edge can stand on no other.
