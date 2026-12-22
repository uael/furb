//! The secrets of the configs of a life, which the World masks in each fact and each verb that an
//! ear says, before the life holds it, so no record, transcript or replay of a life holds a key.

use std::{
  borrow::Cow,
  path::Path,
  sync::{Arc, PoisonError, RwLock},
  task::{Context, Poll},
};

use serde_json::{Value, value::RawValue};

use crate::{
  Fault,
  ear::{Call, Ear, Heard, Spoken, Step},
  engine::Life,
  fact::Fact,
  value::{Object, masked},
};

/// Each secret of the configs of a life, with the mark that stands for it, the longest first, which
/// each ear of the life shares, and which the provider reads again each time that it reads the
/// configs again.
#[derive(Clone)]
pub(crate) struct Secrets(Arc<RwLock<List>>);

/// Pairs of a secret and its mark.
type List = Arc<[(String, String)]>;

impl Secrets {
  /// The secrets that the configs of a life in a directory give, as the catalog finds them.
  pub(crate) fn of(directory: &Path, config: Option<&Path>) -> Self {
    Self(Arc::new(RwLock::new(found(directory, config))))
  }

  /// The secrets read again, as the provider reads the configs again on a change, so a key that the
  /// change adds is masked from then on.
  pub(crate) fn renew(&self, directory: &Path, config: Option<&Path>) {
    let fresh = found(directory, config);
    *self.0.write().unwrap_or_else(PoisonError::into_inner) = fresh;
  }

  fn now(&self) -> List {
    Arc::clone(&self.0.read().unwrap_or_else(PoisonError::into_inner))
  }
}

fn found(directory: &Path, config: Option<&Path>) -> List {
  super::provider::catalog::secrets(directory, config).into()
}

/// The ear `ear`, which says each fact and each verb with each secret in the place of its mark.
pub(crate) fn masking(ear: Box<dyn Ear>, secrets: &Secrets) -> Box<dyn Ear> {
  Box::new(Masked { ear, secrets: secrets.clone() })
}

/// An ear that masks what the ear that it wraps says, and does all else as that ear does.
struct Masked {
  ear: Box<dyn Ear>,
  secrets: Secrets,
}

impl Masked {
  fn object(&self, one: Object) -> Object {
    let secrets = self.secrets.now();
    if secrets.is_empty() {
      return one;
    }
    let made = match masked(&one, &secrets) {
      Cow::Owned(made) => Some(made),
      Cow::Borrowed(_) => None,
    };
    made.unwrap_or(one)
  }

  fn fact(&self, fact: Fact) -> Fact {
    let secrets = self.secrets.now();
    if secrets.is_empty() {
      return fact;
    }
    let made = match masked(fact.object(), &secrets) {
      Cow::Owned(made) => Some(made),
      Cow::Borrowed(_) => None,
    };
    // A mask changes only texts, so the kind and the subject of the fact stay texts and it stays a
    // fact.
    made.and_then(Fact::owned).unwrap_or(fact)
  }

  fn call(&self, call: Call) -> Call {
    let Call { verb, args, kwargs } = call;
    let args = args.into_iter().map(|one| self.object(one)).collect();
    let kwargs = kwargs.into_iter().map(|(key, one)| (key, self.object(one))).collect();
    Call { verb, args, kwargs }
  }

  fn fault(&self, fault: Fault) -> Fault {
    let made = Fault::of(self.object(fault.object()).as_ref());
    made.unwrap_or(fault)
  }

  fn step(&self, step: Step) -> Step {
    match step {
      Step::Say(fact) => Step::Say(self.fact(fact)),
      Step::Call(call) => Step::Call(self.call(call)),
      Step::Raised(fault) => Step::Raised(self.fault(fault)),
      other => other,
    }
  }
}

impl Ear for Masked {
  fn globals(&self) -> bool {
    self.ear.globals()
  }

  fn resume(&mut self, heard: Heard, cx: &mut Context<'_>) -> Step {
    let step = self.ear.resume(heard, cx);
    self.step(step)
  }

  fn poll(&mut self, cx: &mut Context<'_>) -> Poll<Spoken> {
    self.ear.poll(cx).map(|spoken| match spoken {
      Spoken::Saying(fact) => Spoken::Saying(self.fact(fact)),
      Spoken::Verb(call) => Spoken::Verb(self.call(call)),
    })
  }

  fn answered(&mut self, got: Result<Object, Fault>) {
    self.ear.answered(got);
  }

  fn lent(&mut self, heard: Heard, cx: &mut Context<'_>, life: Life) -> (Step, Life) {
    let (step, life) = self.ear.lent(heard, cx, life);
    (self.step(step), life)
  }

  fn ran(&mut self) -> Result<(), Fault> {
    self.ear.ran()
  }

  fn unkept(&self) -> usize {
    self.ear.unkept()
  }

  fn records(&self) -> bool {
    self.ear.records()
  }

  fn restart(&mut self) -> bool {
    self.ear.restart()
  }

  /// The image of the ear, which the life writes beside its record, with each secret of its texts
  /// in the place of its mark: a key is plain text in JSON, as a mark is.
  fn image(&self) -> Option<Box<RawValue>> {
    let image = self.ear.image()?;
    let secrets = self.secrets.now();
    if !secrets.iter().any(|(one, _)| image.get().contains(one.as_str())) {
      return Some(image);
    }
    let text = secrets
      .iter()
      .fold(image.get().to_owned(), |text, (one, mark)| text.replace(one.as_str(), mark));
    RawValue::from_string(text).ok()
  }

  fn imaged(&mut self, part: Value) {
    self.ear.imaged(part);
  }
}
