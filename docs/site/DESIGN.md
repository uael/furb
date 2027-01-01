# How furb looks

The brand comes first, drawn from what the best products of the day do. The website, the window, the README, a chart, a film and a post follow it, and none of them lends it a color or a form of its own. Who makes a new piece reads this page first. Its colors stand in `brand.json` beside it, and nowhere else.

## The idea

**Light falls where furb works without the model.** A wall stands in blue shade, and warm sun lies on it exactly over the seconds in which no model was asked. It shows what sets furb apart, so it is no decoration: a light that means nothing is left out.

- By day the wall is blue and the sun warm. By night it is the same wall in moonlight.
- The light has one soft edge of 5 px, leans by 1.5 degrees and lies on the grain of the wall. It is never a box, a glow or a gradient behind words.
- It stands once on a page, in its first part. All below stands on plain paper.

## The form

**The page is the run.** One real request opens it, drawn from edge to edge of the screen: the width is the time that it took, a dark block is a stretch in which the model wrote, and the thin line goes through all of it.

- A run has a zero, its last second and the name of its model. A block says what was written in it, and one too narrow for words stays plain.
- What came of the run stands right above it, and what each step did right below, on the same scale. Parts are told apart by space and by their form, and no two parts that show different things share one.
- **What one types stands on a plate** with a Copy at its right. A program or an output stands on the bare ground, between two thin lines where it can be copied, and on a plate of its own where the edge of the light would cross it.
- A request is a heading that begins with "You ask:".
- Lines are 1 px, blocks are square, and nothing has a shadow. Plates and windows have round corners of 10 to 12 px.

## The logo

`docs/mark.svg` for light, `docs/mark-dark.svg` for dark: a ring with a λ whose arms run into it, all of one thickness.

- It stands in one ink. Only the large one of the window has two, with the λ in sky blue and a light that goes through its dots.
- It is never tilted, filled, cut or drawn without its ring. 16 px is its smallest size. A quarter of its width around it stays empty.
- The name is `furb`, in small letters also at the start of a sentence, bold and right of the mark. It is a coding agent.

## The colors

Three carry it: the ink of a deep blue night, the blue of the shade and the warm white of the sun. Blue is also what one can press. Green and red mean passed and failed alone.

| Word | Means | Dark | Light |
|---|---|---|---|
| `paper` | the ground | `#0f1b27` | `#faf9f6` |
| `ink` | headings, what counts, and the model at work | `#eef3f6` | `#0d1f2c` |
| `accent` | what one can press, and the edge of the person's words | `#8ec5e6` | `#1c5d86` |
| `good` | passed, added | `#93d8a8` | `#12663f` |
| `bad` | failed, taken away | `#ff9f8e` | `#a62c20` |
| `warn` | waits for the person | `#f3c57c` | `#845200` |
| `dim`, `faint` | beside the point, and hardly needed | `#99a1a7`, `#737c84` | `#586167`, `#7a8084` |
| `shade` | the wall | `#132a38` | `#8db4ca` |
| `sun` | time without the model | `#455966` | `#fbead2` |

Code has four more, `keyword`, `string`, `number` and `call`, and they stand in code alone. Passed and failed have a sign or a word too, since a color alone says nothing to who cannot see it. Words on the wall have inks of their own, under `wall`, so that each has a contrast of 4.5 on shade and on sun.

`colors.py` puts them into the page as the site is built, and a color that `brand.json` lacks ends the build. The window holds the same in `inks()` of `crates/furb-client/widgets/widgets.py`, and a law is red when the two differ. So change a color there, and nowhere else.

## The letters

IBM Plex Sans for all that is said, headings and labels too, and JetBrains Mono for commands, programs and what they wrote. So a letter of the terminal always means that it stood in one. In the window all letters are those of the terminal.

On a wide page the claim has 63 px, the seconds in the light 53, a heading or a request further down 42, the result of the run 27, a smaller heading 25, a text 18 or 19, a note 16 and a program 15. On a phone they are 34, 25, 29, 27, 21, 17 to 19, 15 and 13. The claim has the weight 500, since its size is enough, and a heading 600. Both stand closer than the font sets them. Nothing stands in capitals or italics.

## A picture of the window

- It is drawn from the cells of a real session, in the first theme and dark on each page. It is never painted by hand. When the brand gets other colors, `recolor.json` of its maker turns each recorded one into what the same code draws with the new ones.
- It has no bar of a system around it. Its program stands beside it, and the button that plays it right below.
- What is a recording says so below it, in one place.
- When the first example or the first words of the site change, `docs/site/share.png` is made anew in the same commit. The card of GitHub is a second picture, which the person alone can upload (Settings, Social preview).
- The words of a run stay as they were written. What is left out shows as three dots, or stands behind a button that says how much it is.

## A chart

- It begins at zero. furb is in ink and all others are grey.
- Its numbers stand in columns at the right, with one head above all of them. What failed is hatched, so that it is told apart without a color.
- Beside it stand how many runs it comes from and where furb loses.

## Four that were wrong

- A website whose own color was mint, beside a window in violet. Each was fine alone, and together they came from two makers. Mint also meant "passed", so half of the page looked as if a test had passed.
- A strip of 50 small bars as the first picture. It was exact, and nobody could say what it showed. A result comes first as the thing that a person has afterwards, and its measure below it.
- A page in the letters of the terminal, with a violet edge at each request and a frame around each example. It was tidy, and it looked made by a machine, since each of its parts had the same form and could have stood on the page of any tool.
- A brand taken from the window. A terminal can show few colors and one letter, so all that followed it was as poor.
