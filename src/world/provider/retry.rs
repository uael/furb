//! The failures of a call of a model that pass, and when the provider calls the model again.

use std::time::{Duration, SystemTime, UNIX_EPOCH};

use furb_wire::protocol::Failure;
use jiff::{ZonedDateTime, civil, fmt::strtime, tz::TimeZone};
use rig_core::{completion::CompletionError, http_client};

/// Why a call of a model failed, in the words of who answers for the model, and the kind of the
/// failure when it knows it. The provider decides on the kind alone, and reads the words of a
/// failure of no kind.
#[derive(Clone, Debug, PartialEq, Eq, thiserror::Error)]
#[error("{why}")]
pub struct Failed {
  pub why: String,
  pub failure: Option<Failure>,
}

impl<T: Into<String>> From<T> for Failed {
  fn from(why: T) -> Self {
    Self { why: why.into(), failure: None }
  }
}

/// A failure of a kind crosses rig boxed in a `CompletionError::RequestError`, the one variant of
/// rig that holds a source, and [`failed`] takes it back. One of no kind is a provider error, whose
/// words are read.
impl From<Failed> for CompletionError {
  fn from(no: Failed) -> Self {
    match no.failure {
      Some(_) => Self::RequestError(Box::new(no)),
      None => Self::ProviderError(no.why),
    }
  }
}

/// The failure of a kind that a failed call holds, if it holds one.
pub(super) fn failed(no: &CompletionError) -> Option<&Failed> {
  let CompletionError::RequestError(source) = no else { return None };
  source.downcast_ref()
}

/// A retry of a call of a model: the attempt that comes next, the most attempts of the call, the
/// time the provider waits before that attempt, and why the attempt before it failed, in a few
/// words.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Retry {
  pub attempt: u32,
  pub most: u32,
  pub wait: Duration,
  pub why: String,
}

/// How the provider asks a model again after a failure that passes: the most attempts of one call,
/// and the wait before the second attempt, which doubles before each later attempt, to a minute at
/// most.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Backoff {
  pub most: u32,
  pub first: Duration,
}

/// The backoff of a provider that is given none: ten attempts, and four seconds before the second.
pub const BACKOFF: Backoff = Backoff { most: 10, first: Duration::from_secs(4) };

impl Backoff {
  /// The wait before an attempt, from the second on.
  pub(super) fn wait(self, attempt: u32) -> Duration {
    let doubled = self.first.saturating_mul(1 << attempt.saturating_sub(2).min(16));
    doubled.min(Duration::from_secs(60))
  }
}

/// A cause of a failed call that passes, so the provider asks the model again. Its text is the why
/// of the retry.
#[derive(Debug, Clone, PartialEq, Eq, thiserror::Error)]
pub(super) enum Transient {
  /// A cause that who answers for the model says passes, in its own words.
  #[error("{0}")]
  Said(String),
  #[error("connection reset")]
  Reset,
  #[error("timed out")]
  TimedOut,
  #[error("the provider is overloaded")]
  Overloaded,
  #[error("rate limited")]
  RateLimited,
  #[error("connection lost")]
  Lost,
  /// A status of the side of the provider: 500, 502, 503 or 504.
  #[error("server error {0}")]
  Server(u16),
  #[error("network error")]
  Network,
}

/// The HTTP status that a failure carries: the status of an HTTP error of rig, or the status that
/// heads the text of a provider, as `503 Service Unavailable`, or that follows `status code`, as
/// rig words it. A number elsewhere in the text is no status.
pub(super) fn status(no: &CompletionError) -> Option<u16> {
  let said = match no {
    CompletionError::HttpError(
      http_client::Error::InvalidStatusCode(code)
      | http_client::Error::InvalidStatusCodeWithMessage(code, _)
      | http_client::Error::InvalidStatusCodeWithDetails { status: code, .. },
    ) => return Some(code.as_u16()),
    CompletionError::HttpError(no) => no.to_string(),
    CompletionError::ProviderError(why) => why.clone(),
    _ => return None,
  };
  let lower = said.to_lowercase();
  let after = lower.split_once("status code").map_or(lower.as_str(), |(_, rest)| rest.trim_start());
  let head: String = after.chars().take_while(char::is_ascii_digit).collect();
  let ends = after
    .get(head.len()..)
    .and_then(|rest| rest.chars().next())
    .is_none_or(|one| !one.is_ascii_alphanumeric());
  if head.len() == 3 && ends { head.parse().ok() } else { None }
}

/// Why a call of a model failed, when the cause passes: who answers for the model says so, the
/// connection was lost or timed out, or the provider is overloaded, limits the rate, or failed on
/// its side. A failure of the request, of the turn, or of a model that the provider cannot make
/// does not pass, and the model is not asked again.
pub(super) fn passing(no: &CompletionError) -> Option<Transient> {
  if let Some(Failed { why, failure }) = failed(no) {
    return matches!(failure, Some(Failure::Transient)).then(|| Transient::Said(why.clone()));
  }
  let said = match no {
    CompletionError::HttpError(no) => no.to_string(),
    CompletionError::ProviderError(why) => why.clone(),
    _ => return None,
  }
  .to_lowercase();
  let has = |words: &[&str]| words.iter().any(|one| said.contains(one));
  let status = status(no);
  let why = if has(&["connection reset", "reset by peer"]) {
    Transient::Reset
  } else if has(&["timed out", "timeout"]) || status == Some(408) {
    Transient::TimedOut
  } else if has(&["overloaded"]) || status == Some(529) {
    Transient::Overloaded
  } else if has(&["rate limit", "too many requests"]) || status == Some(429) {
    Transient::RateLimited
  } else if has(&["connection closed", "connection error", "broken pipe", "error sending request"])
  {
    Transient::Lost
  } else if let Some(code @ (500 | 502 | 503 | 504)) = status {
    Transient::Server(code)
  } else if has(&[
    "connection refused",
    "could not resolve",
    "dns error",
    "tls handshake",
    "network is unreachable",
    "can't reach the api server",
    "enotfound",
    "eai_again",
  ]) {
    Transient::Network
  } else {
    return None;
  };
  Some(why)
}

/// A failed call in words: a failure of a kind reads as a provider error, as one of no kind does.
pub(super) fn failure(no: &CompletionError) -> String {
  failed(no).map_or_else(|| no.to_string(), |why| format!("ProviderError: {why}"))
}

/// Whether a failed call can be corrected by another turn of the model: a transient provider fault,
/// or a cut turn. A request that does not fit the context of the model is not: the next turn holds
/// the same turns and more, so it fails the same way, and a chain that asks again at once loops.
pub(super) fn recoverable(no: &CompletionError) -> bool {
  if passing(no).is_some() {
    return true;
  }
  let text = match no {
    CompletionError::ResponseError(text) | CompletionError::ProviderError(text) => {
      text.to_lowercase()
    }
    CompletionError::HttpError(error) => error.to_string().to_lowercase(),
    _ => return false,
  };
  ["reached the most it writes before its end", "stopped before its end"]
    .iter()
    .any(|phrase| text.contains(phrase))
}

/// Whether a failed call refused a prompt that passes the context of the model, or the bytes that
/// one request to it may hold.
pub(super) fn overflows(no: &CompletionError) -> bool {
  if let Some(Failed { failure, .. }) = failed(no) {
    return matches!(failure, Some(Failure::Overflow));
  }
  let text = failure(no).to_lowercase().replace('_', " ");
  [
    "prompt is too long",
    "context window",
    "context length",
    "maximum context",
    "too many tokens",
    "too many total text bytes",
    "request too large",
  ]
  .iter()
  .any(|phrase| text.contains(phrase))
}

/// A usage limit, and the moment it ends when that stands.
#[derive(Debug, PartialEq, Eq)]
pub(super) struct Limit {
  pub(super) until: Option<SystemTime>,
}

/// The body of a 429 of a provider that limits the usage of a subscription, as codex words it.
#[derive(serde::Deserialize)]
struct Refusal {
  error: Usage,
}

#[derive(serde::Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
enum Usage {
  UsageLimitReached {
    resets_at: Option<u64>,
    resets_in_seconds: Option<u64>,
  },
  #[serde(other)]
  Other,
}

/// The usage limit that a failure says, if it is one: a failure of that kind, or the 429 of a usage
/// limit, whose end is `resets_at` (seconds since the epoch), else
/// `resets_in_seconds`, else the `retry-after` header. A 429 of another kind is a rate limit, which
/// `passing` caps.
pub(super) fn limited(no: &CompletionError, now: SystemTime) -> Option<Limit> {
  if let Some(Failed { failure: Some(Failure::Limit { until }), .. }) = failed(no) {
    let end = |second| UNIX_EPOCH.checked_add(Duration::from_secs(second));
    return Some(Limit { until: until.and_then(end) });
  }
  if no.provider_response_status()?.as_u16() != 429 {
    return None;
  }
  let Refusal { error: Usage::UsageLimitReached { resets_at, resets_in_seconds } } =
    serde_json::from_str(no.provider_response_body()?).ok()?
  else {
    return None;
  };
  let header = no
    .provider_response_headers()
    .and_then(|one| one.get("retry-after"))
    .and_then(|one| one.to_str().ok())
    .and_then(|one| one.parse::<u64>().ok());
  let until =
    resets_at.and_then(|second| UNIX_EPOCH.checked_add(Duration::from_secs(second))).or_else(
      || resets_in_seconds.or(header).and_then(|span| now.checked_add(Duration::from_secs(span))),
    );
  Some(Limit { until })
}

/// The wait before a model is asked again when nothing gives the moment at which its usage limit
/// ends.
pub(super) const LIMIT_POLL: Duration = Duration::from_secs(300);

/// The wait before a model is asked again after a failed sign in, which a sign in outside furb
/// ends.
pub(super) const SIGN_POLL: Duration = Duration::from_secs(60);

/// The time after the end of a limit that the provider waits, so the call is not made before the
/// limit lifts.
pub(super) const LIMIT_SLACK: Duration = Duration::from_secs(1);

/// The moment a usage limit ends, from the message of the claude command line: `resets 5:10pm
/// (Europe/Paris)`, with a day before the time, as `resets Oct 28, 3pm`, when it ends in a later
/// day, a time with no zone being in the zone of the machine. A time with no day is the next one
/// after now.
pub(super) fn resets(said: &str, now: &ZonedDateTime) -> Option<ZonedDateTime> {
  let rest = said.split_once("resets")?.1.trim();
  let (head, zone) = match rest.split_once('(') {
    Some((head, zone)) => (head, TimeZone::get(zone.split_once(')')?.0.trim()).ok()?),
    None => (rest, now.time_zone().clone()),
  };
  let now = now.with_time_zone(zone.clone());
  let words: Vec<_> =
    head.split([' ', ',']).filter(|one| !one.is_empty() && *one != "at").collect();
  let (time, day) = words.split_last()?;
  // The clock as jiff reads it, `5:10pm` or `3pm`, whose hour is of 1 to 12.
  let time = ["%I:%M%p", "%I%p"]
    .iter()
    .find_map(|format| strtime::parse(format, time).ok())?
    .to_time()
    .ok()?;
  let at = |date: civil::Date| date.to_datetime(time).to_zoned_datetime(zone.clone()).ok();
  match day {
    [] => {
      let today = at(now.date())?;
      if today > now { Some(today) } else { at(now.date().tomorrow().ok()?) }
    }
    [month, day] => {
      // The month, whole or short, and the day, as jiff reads them.
      let date = format!("{month} {day}");
      let named =
        ["%B %d", "%b %d"].iter().find_map(|format| strtime::parse(format, &date).ok())?;
      let (month, day) = (named.month()?, named.day()?);
      let this = at(civil::Date::new(now.year(), month, day).ok()?)?;
      if this > now { Some(this) } else { at(civil::Date::new(now.year() + 1, month, day).ok()?) }
    }
    _ => None,
  }
}
