# The kit theme: the colors of the window

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a kit adds a theme | A setting named `theme` in its `kit.toml`, a table of colors by their names, and its title is the name of the theme. The window has each setting already, so there is no program, no door and nothing in the core, and it goes away with its kit | 88. A `@draws("theme sunset")` in its `window.py` (60): a program for twelve colors. A table `[themes]` that Rust reads (50): the core would know one kit |
| What a theme that is wrong does | What is no color is named once, and what is right of it stands: `read_colors` and `tells` | 45, and nobody weighed it anew |
| A color that is missing | That of its nearest by use, `LIKE`, else that of furb. `good`, `bad` and `warn` come from furb alone, since they have a meaning | 84. Mixed from the accent (35): a green accent makes a red that nobody knows |
| A color that is hard to read | Drawn in the nearest one that can be read, with a contrast of 4.5: `looks_on` of the core does that for each hue. Nobody is told | 82, with a word under a contrast of 2, and for an ink under 4.5, which is not built now. Named under 3 (40): published themes for light paper would all be told |
| The type of `kits.theme.colors` | text, since a kit can add a name. One that nobody gives is told, and furb's own colors stand | 86. A closed list (0): it refuses the theme of another kit |
| The edge beside his words, `you` | The accent of the theme, so none of furb gives it, and `accent` in `own` colors it too. Who gives `you` has his color | 88. A hue of its own in each theme (55): a second accent that says nothing, since the ground tells his words apart already |
