//! What the window tells a terminal that shows the state of programs. Native code rejects a record
//! that the protocol refuses, and a rejected record ends the loop of the window, so each record
//! here stands as the protocol takes it.

use furb_client::{APP, Light, Report};
use opentui::native::{ProgramKind, ProgramState, ProgramStatus};

/// The record of a report. A removal is a clear, which names its id and nothing else.
pub fn program(report: &Report) -> ProgramStatus<'_> {
  let state = match report.light {
    None => {
      return ProgramStatus { state: ProgramState::Clear, id: &report.id, ..Default::default() };
    }
    Some(Light::Idle) => ProgramState::Idle,
    Some(Light::Working) => ProgramState::Working,
    Some(Light::Done) => ProgramState::Done,
    Some(Light::Paused) => ProgramState::Blocked(None),
    Some(Light::Failed) => ProgramState::Error,
    Some(Light::Asks) => ProgramState::Blocked(Some(ProgramKind::Question)),
  };
  ProgramStatus {
    state,
    id: &report.id,
    app: APP,
    title: &report.title,
    message: &report.message,
    progress: None,
  }
}

/// The clear of each record of the window.
pub fn clear() -> ProgramStatus<'static> {
  ProgramStatus { state: ProgramState::Clear, ..Default::default() }
}
