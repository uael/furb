//! The theme of the window: the colors of its tokens and of its code, as a file of TOML gives them.
//!
//! The configs pick a theme by its name, under the key `theme`, among the files that
//! [`furb::skill::themes`] finds. The file gives each color by the name of its token under
//! `colors`, and by the name of a capture of a grammar under `syntax`: a hex text, an index of the
//! 256 colors of a terminal, or the name of a variable of `vars`, which can name another one. A
//! color that it does not give follows from those that it gives, as [`Tokens::themed`] says.

use std::{collections::BTreeMap, fs, io, path::Path};

use furb::{
  skill::{self, Places},
  value,
  world::config::{self, KEY_THEME, Layers, THEME},
};
use opentui::style::Color;
use serde::Deserialize;
use serde_json::Value as Json;
use toml::{Table, Value, de};

use crate::tokens::{SYNTAX, Tokens};

/// Why the theme that the configs pick is not in use.
#[derive(Debug, thiserror::Error)]
pub(crate) enum Error {
  #[error(transparent)]
  Configs(#[from] config::Error),
  #[error("{0}")]
  Themes(value::Fault),
  #[error("No theme {0} is on this machine: /config lists each one that is.")]
  Missing(String),
  #[error("Could not read the theme {name}: {source}")]
  Read { name: String, source: io::Error },
  #[error("Theme {name}: {source}")]
  Invalid { name: String, source: Fault },
}

/// What the text of a theme says that a theme does not take.
#[derive(Debug, PartialEq, Eq, thiserror::Error)]
pub enum Fault {
  #[error("{0}")]
  Form(String),
  #[error("`vars` is a table of colors, each by its name")]
  Vars,
  #[error("`vars` holds no {0}")]
  Variable(String),
  #[error("the variable {0} names itself")]
  Circle(String),
  #[error("{0} is no color: write #rgb, #rrggbb, or an index from 0 to 255")]
  Color(String),
  #[error("`syntax` takes no {0}, but {names}", names = SYNTAX.map(|(name, _)| name).join(", "))]
  Syntax(String),
}

/// The colors that a theme gives, once each variable took its value.
#[derive(Debug, Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub(crate) struct Palette {
  pub(crate) colors: Given,
  pub(crate) syntax: BTreeMap<String, Paint>,
}

/// The color of each field of [`Tokens`] that a theme gives.
#[derive(Debug, Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub(crate) struct Given {
  pub(crate) base: Option<Paint>,
  pub(crate) panel: Option<Paint>,
  pub(crate) raised: Option<Paint>,
  pub(crate) lifted: Option<Paint>,
  pub(crate) border: Option<Paint>,
  pub(crate) text: Option<Paint>,
  pub(crate) prose: Option<Paint>,
  pub(crate) hover: Option<Paint>,
  pub(crate) muted: Option<Paint>,
  pub(crate) accent: Option<Paint>,
  pub(crate) attention: Option<Paint>,
  pub(crate) danger: Option<Paint>,
  pub(crate) added: Option<Paint>,
  pub(crate) live: Option<Paint>,
  pub(crate) added_ground: Option<Paint>,
  pub(crate) removed_ground: Option<Paint>,
  pub(crate) veil: Option<Paint>,
  pub(crate) hues: Option<[Paint; 3]>,
  pub(crate) projects: Option<[Paint; 3]>,
}

/// A color as a theme writes it.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(try_from = "Written")]
pub(crate) struct Paint(pub(crate) Color);

#[derive(Deserialize)]
#[serde(untagged, expecting = "a color is a text or a number")]
enum Written {
  Index(i64),
  Hex(String),
}

impl TryFrom<Written> for Paint {
  type Error = Fault;

  fn try_from(written: Written) -> Result<Self, Fault> {
    let (color, said) = match written {
      Written::Index(at) => (u8::try_from(at).ok().map(Color::indexed), at.to_string()),
      Written::Hex(text) => (Color::parse(&text), text),
    };
    color.map(Self).ok_or(Fault::Color(said))
  }
}

/// The tokens of the theme that the configs of a project pick, on the background of a terminal.
pub(crate) fn chosen(
  places: &Places,
  project: &Path,
  terminal: Option<Color>,
) -> Result<Tokens, Error> {
  let mut values = Layers::new(project, Some(places.config.clone())).values()?;
  let name = match values.remove(KEY_THEME) {
    Some(Json::String(name)) => name,
    Some(other) => other.to_string(),
    None => THEME.to_owned(),
  };
  if name == THEME {
    return Ok(Tokens::on(terminal));
  }
  let mut themes = skill::themes(places, project).map_err(Error::Themes)?;
  let Some(path) = themes.remove(&name) else { return Err(Error::Missing(name)) };
  let text = match fs::read_to_string(&path) {
    Ok(text) => text,
    Err(source) => return Err(Error::Read { name, source }),
  };
  read(&text, terminal).map_err(|source| Error::Invalid { name, source })
}

/// The tokens that the text of a theme gives, on the background of a terminal.
pub fn read(text: &str, terminal: Option<Color>) -> Result<Tokens, Fault> {
  parsed(text).map(|palette| Tokens::themed(terminal, &palette))
}

/// The colors that the text of a theme gives.
fn parsed(text: &str) -> Result<Palette, Fault> {
  let mut theme: Table = toml::from_str(text).map_err(|no| {
    let before = no.span().and_then(|span| text.get(..span.start)).unwrap_or_default();
    Fault::Form(format!("line {}: {}", before.matches('\n').count() + 1, no.message()))
  })?;
  let vars = match theme.remove("vars") {
    Some(Value::Table(vars)) => vars,
    Some(_) => return Err(Fault::Vars),
    None => Table::new(),
  };
  for (_, part) in &mut theme {
    resolve(part, &vars)?;
  }
  let palette: Palette = Value::Table(theme)
    .try_into()
    .map_err(|no: de::Error| Fault::Form(no.to_string().trim().replace('\n', " ")))?;
  let known = |name: &&String| !SYNTAX.iter().any(|(one, _)| one == name);
  match palette.syntax.keys().find(known) {
    Some(name) => Err(Fault::Syntax(name.clone())),
    None => Ok(palette),
  }
}

/// Each name of a variable in a value of a theme takes the color that the variable stands for.
fn resolve(value: &mut Value, vars: &Table) -> Result<(), Fault> {
  match value {
    Value::Table(within) => within.iter_mut().try_for_each(|(_, one)| resolve(one, vars)),
    Value::Array(within) => within.iter_mut().try_for_each(|one| resolve(one, vars)),
    Value::String(name) if !name.starts_with('#') => {
      *value = variable(name, vars)?;
      Ok(())
    }
    _ => Ok(()),
  }
}

/// The color that a variable stands for, past each variable that it names.
fn variable(name: &str, vars: &Table) -> Result<Value, Fault> {
  let mut at = name;
  // A chain that names more variables than the theme holds names one of them twice.
  for _ in 0..=vars.len() {
    match vars.get(at) {
      Some(Value::String(next)) if !next.starts_with('#') => at = next,
      Some(color) => return Ok(color.clone()),
      None => return Err(Fault::Variable(at.to_owned())),
    }
  }
  Err(Fault::Circle(name.to_owned()))
}
