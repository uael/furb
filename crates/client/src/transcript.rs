//! The transcript of the chain of the open thread as the operator reads it: the system prompt,
//! then each turn that its model reads, each piece with its kind, so a view shows the whole of
//! it or the pieces of one kind alone, as the box of the context counts them.

use std::{collections::BTreeSet, iter};

use furb_wire::protocol::{Answer, Frame, Verb};

use crate::{
  Asked, Client, Key,
  context::{Content, pieces},
  outbox::unread,
};

/// The transcript that the operator reads: its thread, the kind that it shows alone, none for the
/// whole, the pieces of its chain once its machine gave them, or why it gave none, and the pieces
/// that he unfolded.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Transcript {
  pub key: Key,
  pub only: Option<Content>,
  pub pieces: Option<Result<Vec<Piece>, String>>,
  pub unfolded: BTreeSet<usize>,
}

/// A piece of the transcript: whether the model wrote it, its kind and its text.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Piece {
  pub model: bool,
  pub kind: Content,
  pub text: String,
}

impl Client {
  /// The transcript of the chain of the open thread opened, whole or of one kind alone, or closed
  /// when it shows already as it is asked.
  pub fn transcript(&mut self, only: Option<Content>) {
    self.trail.closed = None;
    let Some(key) = self.thread.as_ref().map(|one| one.thread.key.clone()) else { return };
    if self.transcript.as_ref().is_some_and(|one| one.key == key && one.only == only) {
      self.transcript = None;
      return;
    }
    let held = self.transcript.take().filter(|one| one.key == key).and_then(|one| one.pieces);
    let pieces = held.filter(Result::is_ok);
    self.transcript = Some(Transcript { key, only, pieces, unfolded: BTreeSet::new() });
  }

  /// The pieces of the transcript that it shows: each of its kind, or all of them.
  pub fn transcribed(&self) -> Vec<(usize, &Piece)> {
    let Some(transcript) = self.transcript.as_ref() else { return Vec::new() };
    let all = transcript.pieces.iter().flatten().flatten().enumerate();
    all.filter(|(_, one)| transcript.only.is_none_or(|only| one.kind == only)).collect()
  }

  /// The ask of the turns of the chain of the transcript, while it holds none and no open of its
  /// life waits for its answer.
  pub(crate) fn transcript_due(&self) -> Option<(usize, Verb, Asked)> {
    let transcript = self.transcript.as_ref().filter(|one| one.pieces.is_none())?;
    let asked = Asked::Transcript(transcript.key.clone());
    let opens = self.awaits_open(transcript.key.0, &transcript.key.1);
    if opens || self.asked.values().any(|one| *one == asked) {
      return None;
    }
    let (at, life, on) = transcript.key.clone();
    Some((at, Verb::Turns { life, on: Some(on) }, asked))
  }

  /// What a machine gave for the transcript of a thread: the system prompt, then each piece of
  /// its turns, or why it gave none. A machine that went away first leaves the turns to be asked
  /// again once it answers.
  pub fn transcribe(&mut self, key: &Key, heard: Option<Frame>) {
    let system = self.system;
    let Some(transcript) = self.transcript.as_mut().filter(|one| one.key == *key) else { return };
    let turns = match heard {
      Some(Frame::Reply { answer: Answer::Values(turns), .. }) => turns,
      other => {
        transcript.pieces = other.map(|frame| Err(unread(&frame)));
        return;
      }
    };
    let first = Piece { model: false, kind: Content::Engine, text: system.to_owned() };
    let rest = pieces(&turns).into_iter().map(|(_, model, kind, text)| Piece {
      model,
      kind,
      text: text.trim_end().to_owned(),
    });
    transcript.pieces = Some(Ok(iter::once(first).chain(rest).collect()));
  }

  /// The turns of the transcript read again, after their machine gave none.
  pub fn transcribe_again(&mut self) {
    if let Some(transcript) = self.transcript.as_mut() {
      transcript.pieces.take_if(|one| one.is_err());
    }
  }

  /// A piece of the transcript unfolded whole, or folded again.
  pub fn unfold(&mut self, piece: usize) {
    if let Some(transcript) = self.transcript.as_mut()
      && !transcript.unfolded.remove(&piece)
    {
      transcript.unfolded.insert(piece);
    }
  }
}
