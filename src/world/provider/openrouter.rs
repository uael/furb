//! The key of `OpenRouter` that a sign-in in the browser of this machine gives, by the PKCE flow of
//! `OpenRouter`. The key never expires, so the sign-in keeps it as it came and refreshes nothing.

use std::{net::TcpListener, path::Path, time::Duration};

use base64::{Engine as _, engine::general_purpose::URL_SAFE_NO_PAD};
use rig_core::http_client::ReqwestClient;
use serde::{Deserialize, Serialize};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::env;

use super::login::{AuthError, random, read, save};

/// The provider of the catalog whose key this sign-in gives.
pub(super) const NAME: &str = "openrouter";
/// The variable of the environment where furb and a kit read the key of `OpenRouter`, as the
/// catalog names it.
pub(super) const VARIABLE: &str = "OPENROUTER_API_KEY";
const SITE: &str = "https://openrouter.ai";
/// The address of a host that stands in for `OpenRouter`, as a test serves: its page of the sign-in
/// at `/auth` and its exchange at `/api/v1/auth/keys`.
const STAND_IN: &str = "FURB_OPENROUTER_URL";
const FILE: &str = "openrouter.json";

/// The key that the sign-in keeps, in the file of the provider in the folder of the sign-ins.
#[derive(Deserialize, Serialize)]
struct Held {
  key: String,
}

/// What the browser of a sign-in calls back, and what the exchange of its code needs: the port that
/// waits, the path that the page of `OpenRouter` names, since it sends no state, and the verifier.
pub(super) struct Pending {
  pub listener: TcpListener,
  pub path: String,
  pub verifier: String,
}

/// The key that the folder of the sign-ins holds, if any.
pub(super) fn held(folder: &Path) -> Option<String> {
  read::<Held>(&folder.join(FILE)).map(|one| one.key).filter(|key| !key.is_empty())
}

/// The page of a new sign-in, with the port that waits for its callback: a free port of this
/// machine, on a path that no stray request can guess.
pub(super) fn authorize() -> Result<(String, Pending), AuthError> {
  let listener = TcpListener::bind(("127.0.0.1", 0)).map_err(AuthError::PortBusy)?;
  listener.set_nonblocking(true)?;
  let port = listener.local_addr()?.port();
  let verifier = random()?;
  let path = format!("/oauth/callback/{}", random()?);
  let challenge = URL_SAFE_NO_PAD.encode(Sha256::digest(verifier.as_bytes()));
  let mut url = url::Url::parse(&format!("{}/auth", site()))?;
  url.query_pairs_mut().extend_pairs([
    ("callback_url", format!("http://127.0.0.1:{port}{path}").as_str()),
    ("code_challenge", &challenge),
    ("code_challenge_method", "S256"),
  ]);
  Ok((url.to_string(), Pending { listener, path, verifier }))
}

/// The key that `OpenRouter` gives for the code of a sign-in, kept in the folder of the sign-ins.
pub(super) async fn exchanged(folder: &Path, code: &str, verifier: &str) -> Result<(), AuthError> {
  let body = json!({ "code": code, "code_verifier": verifier, "code_challenge_method": "S256" });
  let response = ReqwestClient::new()
    .post(format!("{}/api/v1/auth/keys", site()))
    .timeout(Duration::from_secs(30))
    .header("content-type", "application/json")
    .body(body.to_string())
    .send()
    .await?;
  if !response.status().is_success() {
    return Err(AuthError::KeyRefused { status: response.status().as_u16() });
  }
  let given: Held =
    serde_json::from_slice(&response.bytes().await?).map_err(AuthError::InvalidKey)?;
  if given.key.is_empty() {
    return Err(AuthError::NoKey);
  }
  save(&folder.join(FILE), &given)
}

/// `OpenRouter`, or the host that stands in for it.
fn site() -> String {
  env::var(STAND_IN).unwrap_or_else(|_| SITE.to_owned())
}
