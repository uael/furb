//! The records that the window tells a terminal, against the native code of OpenTUI that takes or
//! rejects each one.

#![cfg(test)]

use furb_client::{Light, Report};
use furb_window::{clear, program};
use opentui::native::{
  Context, ContextOptions, Control, Pump, Remote, Session, SessionOptions, TerminalOptions,
};

fn report(id: &str, light: Option<Light>) -> Report {
  let (title, message) =
    if light.is_some() { ("where does the time go", "Asks you") } else { ("", "") };
  Report { id: id.to_owned(), light, title: title.to_owned(), message: message.to_owned() }
}

/// Runs the session until it has nothing to do, and drops what it wrote.
fn quiet(session: &Session) {
  let mut now = 0;
  for _ in 0..4096 {
    match session.pump(now, 1).expect("the session pumps") {
      Pump::Idle | Pump::Closed => return,
      Pump::Again => {}
      Pump::WaitUntil(deadline) => now = deadline,
      Pump::OutputPending => {
        let mut bytes = [0; 64];
        if let Some(ticket) = session.read_output(&mut bytes).expect("the output reads") {
          session.complete_output(ticket, true).expect("the output completes");
        }
      }
    }
  }
  panic!("the session never rests")
}

#[test]
fn each_record_that_the_window_tells_is_one_that_the_terminal_takes() {
  let context = Context::new(ContextOptions { object_capacity: 1, render_cells_max: 4096 })
    .expect("the context opens");
  let session = Session::new(&context, SessionOptions::default()).expect("the session opens");
  session
    .attach_renderer(8, 2, Remote::Remote, &[("TERM", "xterm-kitty")])
    .expect("the renderer attaches");
  session.setup_terminal(TerminalOptions::default()).expect("the terminal sets up");
  quiet(&session);
  let lights =
    [Light::Idle, Light::Working, Light::Done, Light::Paused, Light::Failed, Light::Asks];
  let reports: Vec<Report> = [("", None), ("", Some(Light::Idle)), ("1a2b3c4d.prompt1", None)]
    .into_iter()
    .chain(lights.map(|light| ("1a2b3c4d.prompt1", Some(light))))
    .map(|(id, light)| report(id, light))
    .collect();
  for one in &reports {
    let sent = session.control(Control::ProgramStatus(program(one)));
    assert!(sent.is_ok(), "{one:?} is rejected: {sent:?}");
    quiet(&session);
  }
  let sent = session.control(Control::ProgramStatus(clear()));
  assert!(sent.is_ok(), "the clear of the window is rejected: {sent:?}");
}
