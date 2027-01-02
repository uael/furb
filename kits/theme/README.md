# Theme

Changes the colors of the window. Choose a theme with /theme, or make one of your own.

<img src="window.webp" width="760" alt="The list of themes that /theme opens. The window has the colors of the selected one.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

## Choose one

Type `/theme`. The whole window takes on the colors of the selected theme, so you see it on your own work.

| Key in the list | What it does |
| --- | --- |
| `↑` `↓` | tries the next theme |
| `enter` | keeps it, in every window |
| `esc` | goes back to the one you had |

Each theme has a dark and a light version and follows your terminal. `two-hues` doesn't rely on telling red from green.

## Make your own

Write it into `~/.furb/home/furb.toml`, or ask your agent to. `own` changes single colors in whatever theme is on, and `themes` adds whole ones to the list:

```toml
[kits.theme]
own = { accent = "#ff8800" }
themes = { dawn = { accent = "#11aa88/#007755", link = "#66aaff/#0055cc" } }
```

A value is `"#dark/#light"`, or one color for both. What you leave out is filled in, and a color that would be hard to read is shifted until it isn't.

A kit can bring a theme too: a setting named `theme` of the type `table` in its `kit.toml`. Its `title` is the name in the list, its `default` holds the colors.

## Limits

- It's for furb in a terminal. Everywhere else, furb uses the colors of your system.
