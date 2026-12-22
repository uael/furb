//! `furb-window`: the window of furb on this terminal, which `furb` with no command starts.

use std::{env, path::PathBuf, process::ExitCode};

use furb_host::protocol::PROTOCOL;
use furb_window::{Error, run};

fn main() -> ExitCode {
  let words: Vec<String> = env::args().skip(1).collect();
  let done = match words.iter().map(String::as_str).collect::<Vec<_>>().as_slice() {
    ["--protocol"] => {
      println!("{PROTOCOL}");
      Ok(())
    }
    ["--version"] => {
      println!("{}", furb_window::version());
      Ok(())
    }
    words => opened(words),
  };
  match done {
    Ok(()) => ExitCode::SUCCESS,
    Err(fault) => {
      eprintln!("furb-window: {fault}");
      ExitCode::FAILURE
    }
  }
}

/// The window on the words that start it. It starts a session only from its input, so it takes no
/// word but the one that makes it only read and the file of a place to open from, which a terminal
/// gives back to the window that it resumes, and ignores none.
fn opened(words: &[&str]) -> Result<(), Error> {
  let (mut reads, mut resume) = (false, None);
  let mut words = words.iter();
  while let Some(&word) = words.next() {
    match word {
      "--read" if !reads => reads = true,
      "--resume" if resume.is_none() => {
        let file = words.next().ok_or_else(|| Error::Word(word.to_owned()))?;
        resume = Some(PathBuf::from(file));
      }
      _ => return Err(Error::Word(word.to_owned())),
    }
  }
  run(reads, resume)
}
