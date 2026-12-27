//! One session with no daemon, no socket and a clock that its caller gives, for a proof that plays a year in minutes. It goes through the same steps.

use crate::{site::{Info, Site}, stand::Stand, work::{Body, Came, On, step}};
use furb_machine::Result;
use furb_protocol::Place;
use serde_json::{Value, json};
use std::path::PathBuf;

/// One session by itself.
pub struct Solo {
  site: Site,
  info: Info,
  stand: Stand,
  body: Option<Body>,
}

impl Solo {
  /// The session with this id in the home of a place. The first event opens its log, or lets it be born.
  pub fn new(place: Place, id: &str, model: &str, folder: PathBuf) -> Result<Self> {
    let info = Info { id: id.to_owned(), name: "main".to_owned(), model: model.to_owned(), folder, ..Info::default() };
    Ok(Self { site: Site::new(place)?, info, stand: Stand::default(), body: None })
  }

  /// Lets it hear one event at a time, and tells the rows that came of it, how it stands and why it could not.
  pub fn hears(&mut self, now: f64, event: Value) -> Value {
    let (body, stepped) = step(On { site: &self.site, info: &self.info, now, again: &|_| {} }, self.body.take(), self.stand.clone(), vec![Came::new(event)]);
    (self.body, self.stand) = (body, stepped.stand);
    json!({"rows": stepped.rows, "stand": self.stand, "why": stepped.halted})
  }
}
