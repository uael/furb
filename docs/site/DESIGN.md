# How furb looks

The window of furb is where its look comes from. The website, the README, a chart, a film and a post follow it, never the other way round. Who makes a new piece reads this page first.

## The form

A letter of the terminal is the measure. All stands on its columns: 104 on a wide page, 72 on a tablet, 44 on a phone, as `--cols` in `docs/site/page.css`.

- **What one types stands on a plate**: a grey ground with a violet edge of 2 px at its left. In the window it is the message, on the site the request and each command.
- **What furb writes stands on the bare ground**, and its code on a quieter grey with no edge.
- Corners are square, lines are 1 px, and nothing has a shadow or a gradient. A picture of somebody else keeps a corner of 3 px, so that it reads as a picture.

## The logo

`docs/mark.svg` for light, `docs/mark-dark.svg` for dark: a ring with a λ whose arms run into it, all of one thickness.

- It stands in one ink. Only the large one of the window has two, with the λ in violet and a light that goes through its dots.
- It is never tilted, filled, cut or drawn without its ring. 16 px is its smallest size. A quarter of its width around it stays empty.
- The name is `furb`, in small letters also at the start of a sentence, bold and right of the mark. It is a coding agent.

## The colors

Violet marks what the person does: it is the edge of his words, what he can press and where he stands in a list. It is also furb itself, as the λ of the logo and as the bar of furb in a chart. It never means that something passed, is new or is good, and it fills no large ground.

| Word | Means | Dark | Light |
|---|---|---|---|
| `paper` | the ground, in the window that of the terminal | `#101010` | `#f8f8f8` |
| `ink` | headings and what counts | `#e8e8f4` | `#1c1a2c` |
| `accent` | what the person does | `#a78bfa` | `#6d3fdc` |
| `good` | passed, added | `#6fd0bd` | `#096e61` |
| `bad` | failed, taken away | `#f47c95` | `#be1c4b` |
| `warn` | waits for the person | `#eab968` | `#885600` |
| `dim`, `faint` | beside the point, and hardly needed | `#96969d`, `#717177` | `#5f5e68`, `#7f7e85` |

Code has four more, `keyword`, `string`, `number` and `call`, and they stand in code alone. Passed and failed have a sign or a word too, since a color alone says nothing to who cannot see it.

The values stand in `inks()` of `crates/furb-client/widgets/widgets.py` alone. The window mixes the rest from them for the ground of each terminal, so that all can be read there. `docs/site/colors.py` runs that code as the site is built, and a color that the window does not have ends the build. So change a color there, and nowhere else.

## The letters

JetBrains Mono, regular and bold, for the logo, headings, names, numbers, labels and all that somebody types or furb wrote. On the site a sentence stands in IBM Plex Sans, and a piece of code within it in JetBrains Mono at 90% of its size. In the window the letters are those of the terminal.

On the first screen a text has 18 px, below it and on the other pages 19 to 20. A note has 17 px and a program 14. Headings are bold and have 40, 36, 30 or 24 px, a little closer than the font sets them. Nothing stands in capitals or italics.

## A picture of the window

- It is drawn from the cells of a real session, in the first theme, dark and light. It is never painted by hand, and no color of it is changed to fit a page.
- It stands in a line of 1 px, with no bar of a system around it.
- In an example the request caps the frame. The result stands at the left and its program at the right, and the few lines of which the text speaks stand on `panel`.
- The words of a run stay as they were written. What is left out shows as three dots.

## A chart

- It begins at zero, and furb is violet and all others are grey.
- Its numbers stand in columns at the right, with one head above all of them. What failed is an outline in `bad`, so that violet stays the strongest mark.
- Beside it stand how many runs it comes from and where furb loses.

## Two that were wrong

- A website whose own color was mint, beside a window in violet. Each was fine alone, and together they came from two makers. Mint also meant "passed", so half of the page looked as if a test had passed.
- A strip of 50 small bars as the first picture. It was exact, and nobody could say what it showed. A result comes first as the thing that a person has afterwards, and its measure below it.
