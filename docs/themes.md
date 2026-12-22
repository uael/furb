# Themes

A theme gives the window its colors. The window carries one, `furb`, and each other one is a file of TOML, whose name
is that of the file with no `.toml`. The window finds the themes in three places, and a later one wins for a name:

1. The folder of each kit that a config turns on by its folder or its source, where the field `themes` of its
   [`furb.toml`](skills.md#write-your-own) names it.
2. `themes` of the config directory of the user, `~/.config/furb/themes` by default.
3. `.furb/themes` of the project, which git keeps.

The key `theme` of [the configs](config.md) picks one. `/config` in the window lists it, and Enter takes the next theme
of the machine. The pick goes to the config of the user unless the change names another layer. The window takes a pick
at once, and each edit of the file of the theme in use within a second. When that file is no theme, the window says why
in its foot and keeps its colors.

```toml
[vars]
night = "#191724"
iris = "#c4a7e7"

[colors]
base = "night"
text = "#e0def4"
accent = "iris"
added = 80

[syntax]
keyword = "iris"
```

A color is a hex text, as `"#c4a7e7"` or `"#c7e"`, an index from 0 to 255 of the colors of the terminal, or the name of
a variable of `vars`, which can name another one. A theme gives the colors that it changes. A name that the window does
not know is refused, so a typo does not pass.

## The colors

| Name | What takes it | When the theme does not give it |
| --- | --- | --- |
| `base` | The ground of the window | The ground of the terminal |
| `panel` | The ground of the list of cards | `base` |
| `raised` | The input, a message of the operator, a block of code | `base`, 7% toward white |
| `lifted` | The selected card, a button | `base`, 13% toward white |
| `border` | A line between two parts | `base`, 26% toward white |
| `text` | Titles, code and the messages of the operator | `#e4e4e4` |
| `prose` | The body of an answer | `text`, or `#c8c8c8` when the theme gives no `text` |
| `hover` | A text under the pointer, and the light over the word of work | White |
| `muted` | A hint, a thought, the second line of a card | `#949494` |
| `accent` | Work that runs, a link, a mention | `#fab283` |
| `attention` | What waits for the operator | `#7699fe` |
| `danger` | A failure, and a line that a change removes | `#ef6c6c` |
| `added` | A line that a change adds | `#56b6c2` |
| `live` | The mark of a session that runs | `text` |
| `added_ground`, `removed_ground` | The ground of such a line | `base`, 18% toward `added` or `danger` |
| `veil` | The veil over the window under a list | `base`, 63% opaque |
| `hues` | The bars of the threads, an array of three | `#a383e2`, `#e889a8`, `#d6b860` |
| `projects` | The badges of the projects, an array of three | `#a9c4d9`, `#7f9dd0`, `#c08a6e` |

On a light `base`, each step toward white goes toward black, so a light theme gives its `base` and each color of a text.
Each text reads on `base`, `raised` and `lifted`: a contrast of 4.5 to 1 on each of them keeps it easy to read.

`syntax` gives the colors of code by the name of a capture of a grammar: `comment`, `keyword`, `function`,
`constructor`, `type`, `string`, `number`, `constant`, `escape`, and `embedded`, the code between the braces of an
f-string, which takes `text` by default.

## Share a theme

A kit that gives themes alone is a folder of two files:

```text
dusk/
  furb.toml          the manifest
  themes/dusk.toml   the theme
```

```toml
name = "dusk"
description = "A dark theme of violets."
themes = "themes"
```

`furb install git:github.com/example/dusk` fetches it from its repository and turns it on, and `/config` then offers its
theme.
