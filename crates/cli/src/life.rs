//! One life of the engine, as the operator holds it: the World of this machine it stands on, the
//! record it keeps, and what the operator hears of it.

use std::{
  future::{Future, poll_fn},
  path::PathBuf,
  pin::Pin,
  task::Poll,
};

use furb::{
  Act, Engine, Fault, Object,
  engine::OPERATOR,
  fact, image,
  life::{Opening, Progress},
  skill::{self, Skill},
  value::items,
  verbs,
  wire::outward,
  world::{self, Catalog},
};

use crate::{console, error::CliError};

/// A prompt of the operator on the root, as a command says it: the shape that it wants, its
/// message and its actor.
pub(crate) struct Asked<'a> {
  pub(crate) shape: &'a str,
  pub(crate) message: &'a str,
  pub(crate) to: &'a str,
}

/// One life, as the operator holds it: its engine, its root, the record that it keeps, when it
/// keeps one, and what the operator hears of its root.
pub(crate) struct Life {
  pub(crate) engine: Engine,
  pub(crate) root: String,
  record: Option<PathBuf>,
}

impl Life {
  /// A life for one command of the operator, on the console of the terminal, which comes
  /// before the ears of the crate. Each ear is heard under the name every host hears it by,
  /// so the record of one opens in another.
  ///
  /// The journal says the whole record again before boot returns, so the life stands whole on its
  /// record here, and a life whose record drifted is refused, since it would keep nothing more.
  ///
  /// A life that keeps its record and opened on the texts of another build moves to this build
  /// before any word runs, as each host moves it: [`Engine::crossing`], the end of the life, then
  /// [`furb::checkpoint::Crossing::crossed`] under the same lease, and the open again by its
  /// record, which boots on the carry of the crossing. A crossing that this build refuses leaves
  /// the life on the texts of its record, and the operator is told why.
  pub(crate) async fn lived(opening: Opening) -> Result<Self, CliError> {
    let opening = Opening { entries: Some(false), ..opening };
    let record = opening.record.as_ref().filter(|_| opening.keeps()).map(PathBuf::from);
    let lease = record.as_deref().map(world::Lease::of).transpose()?;
    let again = opening.clone();
    let ears = || [("console", console::terminal())];
    let (mut engine, _) =
      opening.open(ears(), Progress::default(), &mut |_| true, lease.clone()).await?;
    let told =
      |no: Fault| eprintln!("furb: the life goes on with the engine of its record, since {no}");
    let engine = match (record.is_some() && engine.crosses()).then(|| engine.crossing()) {
      Some(Ok(carry)) => {
        drop(engine);
        if let Err(no) = carry.crossed(&again, lease.clone()).await {
          told(no);
        }
        again.open(ears(), Progress::default(), &mut |_| true, lease).await?.0
      }
      Some(Err(no)) => {
        told(no);
        engine
      }
      None => engine,
    };
    let root = engine.root().to_owned();
    Ok(Self { engine, root, record })
  }

  /// The end of a command on a life that keeps its record: the life writes its image beside the
  /// record, so the next command opens from it. A life that writes none loses nothing, since the
  /// next command then opens by the record, so the operator is told and the command goes on.
  pub(crate) fn ended(&mut self) {
    if let Some(record) = &self.record
      && let Err(no) = image::keep(&mut self.engine, record, &())
    {
      eprintln!("furb: {no}");
    }
  }

  /// The skills that the life runs, in the order it enabled them.
  pub(crate) fn skills(&mut self) -> Result<Vec<Skill>, CliError> {
    let root =
      self.engine.transcript(verbs::Transcript { on: Some(self.root.clone()), of: None, at: None });
    Ok(skill::enabled(&root?))
  }

  /// The name of the prompt the record already holds for this message: of the operator, on the
  /// root, of this shape and to this actor; and nothing when it holds none.
  ///
  /// The engine matches nothing the operator says again, so a life stood up on its own record would
  /// open a second prompt beside the one that record stands on, and ask a model for what it was
  /// answered once.
  pub(crate) fn again(&mut self, asked: &Asked<'_>) -> Result<Option<String>, CliError> {
    let wanted = [OPERATOR, self.root.as_str(), asked.shape, asked.message, asked.to];
    let prompts =
      verbs::Transcript { on: Some(self.root.clone()), of: Some("prompt".to_owned()), at: None };
    Ok(self.engine.transcript(prompts)?.iter().find_map(|a| {
      let words =
        items(a.object().as_ref())?.map(|one| one.as_str()).collect::<Option<Vec<_>>>()?;
      (words.len() == 7 && words.get(2..) == Some(&wanted[..])).then(|| a.about().to_owned())
    }))
  }

  /// Whether a pause stands over an act of the operator on the root, or over the root, as the
  /// engine reads it.
  pub(crate) fn paused(&mut self, id: &str) -> Result<bool, CliError> {
    paused(&mut self.engine, id)
  }

  /// What an act of the operator on the root came to, awaited until it is done, as the operator
  /// waits on its own loop; or why it never will be: a pause over the act or over the root, which
  /// no one wakes while one command runs, or work that an earlier life left and that the act awaits
  /// alone, which no wake runs while one command runs.
  pub(crate) async fn settled(&mut self, id: &str) -> Result<Object, CliError> {
    let Self { engine, root, .. } = self;
    poll_fn(|cx| {
      if let Poll::Ready(got) = Pin::new(&mut Act::<Object>::of(engine, id)).poll(cx) {
        return Poll::Ready(got.map_err(CliError::from));
      }
      match paused(engine, id) {
        Ok(false) => Poll::Pending,
        Ok(true) => Poll::Ready(
          refused(engine, root)
            .and_then(|refused| Err(CliError::Paused { id: id.to_owned(), refused })),
        ),
        Err(no) => Poll::Ready(Err(no)),
      }
    })
    .await
  }
}

/// Whether the engine reads a pause over an act.
fn paused(engine: &mut Engine, id: &str) -> Result<bool, CliError> {
  let paused = engine.verb("paused", &[Object::string(id)], vec![])?;
  Ok(outward(paused.as_ref()) == serde_json::Value::Bool(true))
}

/// Why a reply of the root was refused last, which says why the World paused a chain.
fn refused(engine: &mut Engine, root: &str) -> Result<Option<String>, CliError> {
  let done = verbs::Transcript { on: Some(root.to_owned()), of: Some("done".to_owned()), at: None };
  let facts = engine.transcript(done)?;
  let mut why = facts.iter().rev().filter(|a| fact::named(a.about(), "reply"));
  Ok(
    why
      .find_map(|a| a.word(0).and_then(Fault::of))
      .map(|no| no.message())
      .filter(|why| !why.is_empty()),
  )
}

/// The shape of a prompt of the operator that names none: a str, so the model works until it closes
/// the prompt with its report.
pub(crate) const SHAPE: &str = "str";

/// An actor as the roster names it, and its model.
pub(crate) struct Actor {
  /// The actor, as provider:model/effort.
  pub(crate) name: String,
  /// The model of the actor, as provider:model, when the catalog knows one by its name.
  pub(crate) model: Option<String>,
}

/// An actor as the roster names it, and its model: the model the catalog finds by the name, with
/// the effort moved to the nearest one that model takes; or the name as it is, and no model, when
/// the catalog knows no model by it, the operator among them.
pub(crate) async fn actor(to: &str) -> Actor {
  match Catalog::loaded(None).await.rostered(Some(&[]), Some(to)).await {
    Ok((models, actor)) => Actor {
      name: actor.unwrap_or_else(|| to.to_owned()),
      model: models.first().map(|one| one.name().to_owned()),
    },
    // A name that the catalog does not know is no error here: it names an actor of no model.
    Err(_) => Actor { name: to.to_owned(), model: None },
  }
}
