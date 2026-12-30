use crate::files::{Outcome, Places, digest, whole::{Put, Write, there}};
use similar::{Algorithm, DiffTag, capture_diff_slices};
use std::{fs, io::{self, Read as _}, iter, ops::Range, path::Path};

/// A file larger than this enters no agent.
const MOST: u64 = 4 << 20;

fn text(real: &Path) -> Outcome<Option<String>> {
  let size = match there(fs::metadata(real)).map_err(|why| why.to_string())? {
    // A pipe gives its text once and only when somebody writes, so a read of it could wait for ever.
    Some(found) if !found.is_file() => return Err("it is no file with a text, as a pipe or a device is none: take what it gives with bash".to_owned()),
    Some(found) => found.len(),
    None => return Ok(None),
  };
  let mut bytes = Vec::new();
  // It can grow after the look at its size, so the read has a bound of its own.
  if size <= MOST {
    fs::File::open(real).and_then(|file| file.take(MOST + 1).read_to_end(&mut bytes)).map_err(|why| why.to_string())?;
  }
  if size.max(bytes.len() as u64) > MOST {
    return Err(format!("it holds {} bytes, and at most {MOST} enter an agent: take the part that you need with bash", size.max(bytes.len() as u64)));
  }
  String::from_utf8(bytes).map(Some).map_err(|why| format!("it is no text: {why}"))
}

fn of(path: &str) -> impl Fn(String) -> String {
  move |why| format!("{path}: {why}")
}

pub(crate) fn read(places: &Places, path: &str, cwd: &str) -> Outcome<String> {
  let real = places.real(cwd, path);
  if real.is_dir() {
    let mut all = fs::read_dir(&real).and_then(Iterator::collect::<io::Result<Vec<_>>>).map_err(|why| of(path)(why.to_string()))?;
    all.sort_by_cached_key(fs::DirEntry::file_name);
    let names = all.iter().filter_map(|one| Some(one.file_name().into_string().ok()? + if one.path().is_dir() { "/" } else { "" }));
    return Ok(names.collect::<Vec<_>>().join("\n"));
  }
  let text = text(&real).map_err(of(path))?.ok_or_else(|| format!("{path}: no file stands there, in {}", real.parent().map_or_default(|at| places.short(at))))?;
  Ok(plain(text))
}

/// Whether each line ends as Windows writes it. One where only some do is given as it stands.
fn windows(text: &str) -> bool { text.contains('\n') && text.matches('\n').count() == text.matches("\r\n").count() }

pub(crate) fn write(real: &Path, path: &str, before: &str, new: &str, mark: &str, note: &Path) -> Outcome<Option<String>> {
  let io = |why: io::Error| of(path)(why.to_string());
  let text = |at: &Path| text(at).map_err(of(path));
  let changed = |at: &Path| format!("{path} changed while it was written: read it again. {}", lost(at));
  match Write::ended(real, mark, note).map_err(io)? {
    Put::Stands => return Ok(text(real)?.map(plain).filter(|now| now != new)),
    Put::Aside(at) => return Err(changed(&at)),
    Put::Other => {}
  }
  // Something else than furb can write here at any moment too, such as a command.
  for _ in 0..99 {
    let was = text(real)?;
    let windows = was.as_deref().is_some_and(windows);
    let [before, new] = [before, new].map(|text| if windows { text.replace("\r\n", "\n") } else { text.to_owned() });
    // A text whose file is gone makes it anew.
    let both = was.clone().map(plain).map_or_else(|| Ok(new.clone()), |now| merged(&before, &new, &now)).map_err(|lines| {
      if before.is_empty() {
        return format!("{path} stands there already, and this write was made from no text of it, so nothing is written: read it first, then write it again");
      }
      format!("These lines stand there now:\n{lines}\n{path} was changed meanwhile at them, and yours changes them too, so nothing is written: read it again")
    })?;
    if fs::metadata(real).is_ok_and(|found| found.permissions().readonly()) {
      return Err(format!("{path} is read-only: chmod u+w it first, if you may"));
    }
    let lies = if windows { both.replace('\n', "\r\n") } else { both.clone() };
    match Write::new(real, was.map(|was| digest(was.as_bytes())).as_deref(), &digest(lies.as_bytes()), mark, note).put(&lies).map_err(io)? {
      Put::Stands => return Ok((both != new).then_some(both)),
      Put::Aside(at) => return Err(changed(&at)),
      Put::Other => {}
    }
  }
  Err(format!("{path} is written again and again by somebody else, so nothing is written: read it again"))
}

/// One text with both changes of `before`, or the lines of `now` at which they meet, as an agent reads. A line that comes in right beside a
/// changed one meets it, since nobody knows which goes first.
fn merged(before: &str, new: &str, now: &str) -> Result<String, String> {
  if before == now {
    return Ok(new.to_owned());
  }
  let [old, mine, theirs] = [before, new, now].map(|text| text.split_inclusive('\n').collect::<Vec<_>>());
  let mut steps = Vec::new();
  for (to, other) in [(&mine, false), (&theirs, true)] {
    for step in capture_diff_slices(Algorithm::Patience, &old, to) {
      let (tag, goes, comes) = step.as_tag_tuple();
      match tag {
        DiffTag::Equal => {}
        // As many lines as before are changed one by one, so each of them can stand beside one of the other text.
        _ if goes.len() == comes.len() => steps.extend(goes.zip(comes).map(|(n, m)| (n..n + 1, m..m + 1, other))),
        _ => steps.push((goes, comes, other)),
      }
    }
  }
  let lines = |comes: &Range<usize>, other: bool| if other { &theirs } else { &mine }.get(comes.clone()).unwrap_or_default();
  steps.sort_by_key(|(goes, ..)| (goes.start, goes.end));
  steps.dedup_by(|b, a| a.0 == b.0 && lines(&a.1, a.2) == lines(&b.1, b.2));
  let meet = |a: &Range<usize>, b: &Range<usize>| b.start < a.end || b.start == a.end && (a.is_empty() || b.is_empty());
  let mut refused: Vec<_> = steps.iter().zip(steps.iter().skip(1)).filter(|(a, b)| a.2 != b.2 && meet(&a.0, &b.0)).map(|(a, b)| if a.2 { &a.1 } else { &b.1 }).collect();
  refused.dedup();
  if !refused.is_empty() {
    return Err(refused.into_iter().flat_map(|at| iter::once(format!("@{}\n", at.start + 1)).chain(lines(at, true).iter().take(20).map(ToString::to_string))).collect());
  }
  let (mut both, mut at) = (String::new(), 0);
  for (goes, comes, other) in steps {
    both.extend(old.get(at..goes.start).unwrap_or_default().iter().chain(lines(&comes, other)).copied());
    at = goes.end;
  }
  both.extend(old.get(at..).unwrap_or_default().iter().copied());
  Ok(both)
}

fn plain(text: String) -> String { if windows(&text) { text.replace("\r\n", "\n") } else { text } }

fn lost(at: &Path) -> String { format!("A text of someone else lost its place there meanwhile, and stands in {} now", at.display()) }

#[cfg(test)]
#[expect(clippy::unwrap_used, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::{Outcome, Put, Write, digest};
  use std::{env, fs, path::{Path, PathBuf}, process};

  fn note(mark: &str) -> PathBuf {
    let notes = env::temp_dir().join(format!("furb-notes-{}", process::id()));
    fs::create_dir_all(&notes).unwrap();
    notes.join(mark)
  }

  fn write(real: &Path, path: &str, before: &str, new: &str, mark: &str) -> Outcome<Option<String>> { super::write(real, path, before, new, mark, &note(mark)) }

  /// What it notes before the two texts change places.
  fn begun(was: &str, both: &str) -> String { format!("{} {}", digest(was.as_bytes()), digest(both.as_bytes())) }

  #[test]
  fn what_two_write_at_other_lines_holds_and_the_same_lines_are_refused() {
    let own = env::temp_dir().join(format!("furb-both-{}", process::id()));
    fs::create_dir_all(&own).unwrap();
    let (file, left) = (own.join("a.txt"), own.join(".a.txt.kill.new"));
    let is = || fs::read_to_string(&file).unwrap();
    for (theirs, new, why) in [("a\nB\nc\n", "a\nbb\nc\n", "@2\nB\n"), ("a\nc\n", "a\nbb\nc\n", "@2\n"), ("a\nb\nx\nc\n", "a\nb\ny\nc\n", "@3\nx\n")] {
      fs::write(&file, theirs).unwrap();
      assert!(write(&file, "a.txt", "a\nb\nc\n", new, "no").unwrap_err().contains(&format!("now:\n{why}\na.txt was changed")));
      assert_eq!(is(), theirs);
    }
    // A kill before the two texts change places, behind that, once the note says so, and once all is done. Another may have written there
    // since, also at the same line, before this write is heard of again.
    let (was, both, more) = ("a\r\nb\r\nC\r\n", "A\r\nb\r\nC\r\n", "A\r\nb\r\nC\r\nd\r\n");
    for (said, stands, beside, then) in [
      (None, was, None, both), (Some(true), was, Some(both), both), (Some(true), both, Some(was), both), (Some(false), both, Some(was), both), (Some(false), both, None, both),
      (Some(true), more, Some(was), more), (Some(false), more, None, more), (Some(false), "z\r\nb\r\nC\r\n", None, "z\r\nb\r\nC\r\n"),
      // What lay there as they changed places was the text of someone else, so it goes back.
      (Some(true), both, Some(more), more),
    ] {
      drop(fs::remove_file(note("kill")));
      fs::write(&file, stands).unwrap();
      beside.map_or(Ok(()), |text| fs::write(&left, text)).unwrap();
      said.map_or(Ok(()), |begins| fs::write(note("kill"), if begins { begun(was, both) } else { String::new() })).unwrap();
      assert_eq!(write(&file, "a.txt", "a\nb\nc\n", "A\nb\nc\n", "kill").unwrap().unwrap(), then.replace("\r\n", "\n"));
      assert_eq!((is().as_str(), fs::read_dir(&own).unwrap().count()), (then, 1));
    }
    // What came meanwhile is found before the two change places, for which a note would stand.
    fs::write(&file, "z").unwrap();
    assert!(matches!(Write::new(&file, Some(&digest(b"a")), &digest(b"b"), "late", &note("late")).put("b"), Ok(Put::Other)));
    assert!(!note("late").exists());
    // Behind a kill the text of a third writer lies beside, and stays.
    fs::write(&left, "y").unwrap();
    fs::write(note("kill"), begun(was, both)).unwrap();
    assert!(write(&file, "a.txt", "a", "b", "kill").unwrap_err().contains("kill.new"));
    fs::remove_dir_all(own).unwrap();
  }
}
