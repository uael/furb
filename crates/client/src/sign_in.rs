//! The sign-in of a provider whose models need an account of the user of a machine, which the
//! operator asks from the models: Codex, with the account of his `ChatGPT` plan and no key, or
//! `OpenRouter`, whose page gives a key. It belongs to the user of a machine, so it needs no
//! session. The machine runs it and tells each change of its state; once it connects, each project
//! of the machine offers the models of that provider.

use furb_wire::protocol::{Answer, Frame, Login, Verb};

use crate::{Asked, Client};

/// A sign-in while it runs: its provider, its machine, whether the operator signs in from a device
/// with a code, whether the client asked it, whether the operator canceled it and the client asked
/// the cancel, the state that the machine told last, the address of its page in the browser while
/// it waits for him, and the code that he enters there.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct SignIn {
  pub provider: Login,
  pub at: usize,
  pub device: bool,
  pub asked: bool,
  pub canceled: Option<bool>,
  pub state: Option<String>,
  pub url: Option<String>,
  pub code: Option<String>,
}

impl Client {
  /// A sign-in of a provider on the machine of the target of the input, unless one runs: in the
  /// browser of this computer, or for Codex from any device with a code. The page of a sign-in in
  /// the browser calls back the machine that runs it, so on another machine he signs in to Codex
  /// with a code, and `OpenRouter`, which gives no code, signs in on this computer alone.
  pub fn sign_in(&mut self, provider: Login, device: bool) {
    let at = self.target().machine();
    let device = provider == Login::Codex && (device || at != 0);
    self.signing.get_or_insert(SignIn { provider, at, device, ..SignIn::default() });
  }

  /// The sign-in that runs canceled: the machine refuses the sign-in, and turns nothing on.
  pub fn cancel_sign_in(&mut self) {
    if let Some(signing) = self.signing.as_mut().filter(|one| one.asked) {
      signing.canceled.get_or_insert(false);
    }
  }

  /// The sign-in, which the machine answers once it ends, or its cancel.
  pub(crate) fn sign_in_due(&mut self) -> Option<(usize, Verb, Asked)> {
    let signing = self.signing.as_mut()?;
    let (at, provider) = (signing.at, signing.provider);
    if !signing.asked {
      signing.asked = true;
      let cwd = (at == 0).then(|| self.folder.clone());
      return Some((at, Verb::SignIn { provider, cwd, device: signing.device }, Asked::SignIn));
    }
    if signing.canceled == Some(false) {
      signing.canceled = Some(true);
      return Some((at, Verb::CancelSignIn { provider }, Asked::Control));
    }
    None
  }

  /// A state that a machine told of the sign-in that runs there, with the address of its page
  /// and the code to enter there while it waits: the address of a sign-in in the browser when it
  /// is new, which the client opens once. The page of a code opens where he chooses.
  pub fn told_sign_in(
    &mut self,
    at: usize,
    state: String,
    (url, code): (Option<String>, Option<String>),
  ) -> Option<String> {
    let signing = self.signing.as_mut().filter(|one| one.at == at)?;
    let new = url.clone().filter(|one| !signing.device && signing.url.as_ref() != Some(one));
    (signing.state, signing.url, signing.code) = (Some(state), url, code);
    new
  }

  /// What the machine answered to the sign-in: it connected, with the models that it offers now,
  /// those of the provider among them, or the client says why the provider did not connect.
  pub fn signed_in(&mut self, heard: Option<Frame>) {
    let Some(signing) = self.signing.take() else { return };
    let name = provider_named(provider_of(signing.provider));
    self.notice = Some(match heard {
      Some(Frame::Reply { answer, .. }) => {
        self.signed |= signing.at == 0;
        if let (Some(told), Answer::Models(models)) = (self.machines.get_mut(signing.at), answer) {
          told.models = Some(models);
        }
        format!("{name} is connected: its models are in the list.")
      }
      // The machine pushes the state of the sign-in apart from its answer, so the refusal can
      // come before the state that says the cancel.
      Some(Frame::Refused { .. }) if signing.canceled.is_some() => {
        format!("The sign-in of {name} stopped. Nothing changed.")
      }
      Some(Frame::Refused { why, .. }) => format!("{name} did not connect: {why}"),
      _ => format!("{name} did not connect: its machine went away."),
    });
  }
}

/// Each provider whose models a sign-in serves, in the order that the window offers them.
pub const LOGINS: [Login; 2] = [Login::Codex, Login::OpenRouter];

/// The provider of the catalog whose models a sign-in serves.
pub fn provider_of(login: Login) -> &'static str {
  match login {
    Login::Codex => "codex",
    Login::OpenRouter => "openrouter",
  }
}

/// The name of a provider of the catalog as the operator reads it.
pub fn provider_named(provider: &str) -> &'static str {
  match provider {
    "claude-cli" => "Claude",
    "codex" => "Codex",
    "openrouter" => "OpenRouter",
    "anthropic" => "Anthropic",
    "openai" => "OpenAI",
    "local" => "Local",
    _ => "Other",
  }
}
