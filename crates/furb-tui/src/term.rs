//! term: the terminal of the person. It is raw while the window is open and as it was afterwards, and its bytes become keys with names.
use furb_client::{Fault, List, Result, face::{Act, BOLD, CARET, CLUSTERS, Cell, DIMMED, Face, GAP, HANDED, ITALIC, Input, OPEN, Page, REVERSE, Room, SECRET, SPACE, STRIKE, Style, UNDER, put}, text};
use furb_machine::now;
use furb_protocol::Place;
use crate::back::Back;
use bumpalo::Bump;
use rustix::{event::{PollFd, PollFlags, Timespec, poll}, io::{self as calls, Errno}, termios::{self, InputModes, LocalModes, OptionalActions, OutputModes, Termios}};
use signal_hook::{consts::{SIGHUP, SIGINT, SIGTERM, SIGWINCH}, iterator::{backend::SignalDelivery, exfiltrator::SignalOnly}, low_level::raise};
use std::{collections::BTreeSet, env, ffi::OsStr, fmt::{self, Display, Write as _}, io::{self, IsTerminal as _, Stdin, Stdout, Write as _}, iter::repeat_n, mem, os::{fd::{AsFd as _, BorrowedFd}, unix::net::UnixStream}, process::Command};

/// Takes the second screen of the terminal, with nothing on it.
const SCREEN: &str = "\x1b[?1049h\x1b[2J";
/// Paste as one text, the mouse with each of its moves, the focus, wide signs as one, the size as it changes, keys with
/// their names and with their release, then its own name and its kind, and whether it can move a part of the page and reports by OSC 7501 what a program waits for.
const ENTER: &str = "\x1b[?2004h\x1b[?1000h\x1b[?1002h\x1b[?1003h\x1b[?1006h\x1b[?1004h\x1b[?2027h\x1b[?2048h\x1b[?2031h\x1b[>3u\x1b[>q\x1b[>c\x1b[?69$p\x1b]7501;?\x1b\\";
const LEAVE: &str = "\x1b]2;\x07\x1b]22;\x1b\\\x1b]7501;state=clear\x1b\\\x1b[<u\x1b[?2031l\x1b[?2048l\x1b[?2027l\x1b[?1004l\x1b[?1006l\x1b[?1003l\x1b[?1002l\x1b[?1000l\x1b[?2004l\x1b[0m\x1b[?25h\x1b[?1049l";
/// Asks whether it took that release, and for the color of its paper.
const ASKS: &str = "\x1b[?u\x1b]11;?\x1b\\";
/// How each terminal names itself that draws an image in the place of the signs that stand for it. Another one that knows images shows these signs.
const DRAWS: [&str; 3] = ["kitty(", "ghostty ", "rex "];
/// Each mark that shows, with what a terminal calls it.
const CODES: [(u16, u8); 6] = [(BOLD, 1), (DIMMED, 2), (ITALIC, 3), (UNDER, 4), (STRIKE, 9), (REVERSE, 7)];
/// Opens a file in his own editor. Its name stands in words of a shell, since people set it with options, as `code --wait`. An interrupt is for the editor alone.
const EDITS: &str = r#"trap : INT; eval "${VISUAL:-${EDITOR:-vi}} \"\$1\"""#;
/// Runs another program of his. When it fails, what it said stays until he read it.
const RUNS: &str = r#"trap : INT; "$@" || { printf '\n%s ended with %s. Press enter to go back to furb ' "$1" $?; read -r _; }"#;
/// The second column of a wide sign.
const HALF: u32 = 0;
/// What a terminal puts where a part of its page went away.
const BLANK: Cell = Cell { glyph: SPACE, style: Style { ink: 0, paper: 0, marks: 0 }, on: 0, wide: 1 };
/// The bytes of an image that one sequence may hold.
const PART: usize = 4096;
const PASTE: &[u8] = b"\x1b[200~";
const PASTE_ENDS: &[u8] = b"\x1b[201~";
/// The keys by the last byte of their sequence, and those of `~` and `u` by the number before it too.
const KEYS: [(u8, u32, &str); 44] = [
  (b'A', 0, "up"), (b'B', 0, "down"), (b'C', 0, "right"), (b'D', 0, "left"), (b'F', 0, "end"), (b'H', 0, "home"), (b'M', 0, "enter"),
  (b'P', 0, "f1"), (b'Q', 0, "f2"), (b'R', 0, "f3"), (b'S', 0, "f4"), (b'Z', 0, "shift+tab"),
  (b'~', 1, "home"), (b'~', 7, "home"), (b'~', 3, "delete"), (b'~', 4, "end"), (b'~', 8, "end"), (b'~', 5, "pageup"), (b'~', 6, "pagedown"),
  (b'~', 11, "f1"), (b'~', 12, "f2"), (b'~', 13, "f3"), (b'~', 14, "f4"), (b'~', 15, "f5"), (b'~', 17, "f6"), (b'~', 18, "f7"),
  (b'~', 19, "f8"), (b'~', 20, "f9"), (b'~', 21, "f10"), (b'~', 23, "f11"), (b'~', 24, "f12"),
  (b'u', 9, "tab"), (b'u', 13, "enter"), (b'u', 27, "esc"), (b'u', 127, "backspace"), (b'u', 57417, "left"), (b'u', 57418, "right"),
  (b'u', 57419, "up"), (b'u', 57420, "down"), (b'u', 57421, "pageup"), (b'u', 57422, "pagedown"), (b'u', 57423, "home"), (b'u', 57424, "end"), (b'u', 57426, "delete"),
];

pub(crate) struct Term {
  stdin: Stdin,
  stdout: Stdout,
  /// The signals that end a window, and the one of another size.
  signals: SignalDelivery<UnixStream, SignalOnly>,
  /// How it stood before, or how the window finds it that takes this terminal in a moment: with its page, and with the keys that nobody read.
  was: Termios,
  rest: Rest,
  /// Whether it tells the person itself what a program waits for, by OSC 7501.
  reports: bool,
  /// Each image that it was given, by its number, when it draws them.
  images: Option<BTreeSet<usize>>,
  shown: Shown,
  /// The words that stay in the terminal behind the window.
  leaves: String,
  /// How this window comes back, where the terminal can open it again.
  back: Option<Back>,
  /// Whether a signal ended it or its terminal is gone, and not the person: then it does come back.
  cut: bool,
}

/// What stands on the terminal, and the bytes that bring it from there to the next page. It keeps its memory from one page to the next.
#[derive(Default)]
pub(crate) struct Shown {
  /// One for each column of each row, now and for the next page, of which `line` is one row.
  cells: Vec<Cell>,
  new: Vec<Cell>,
  line: Vec<Cell>,
  /// With 0 each cell is written anew.
  wide: usize,
  /// Whether this terminal can move a part of its page, between margins at each side.
  rolls: bool,
  /// Whether it knows 256 colors and no more.
  few: bool,
  pub(crate) out: String,
}

/// The bytes that are no whole input yet.
#[derive(Default)]
struct Rest {
  bytes: Vec<u8>,
  /// When the first of them came, or the last one of a paste.
  since: f64,
}

fn input<'a>(what: &'static str, text: &'a str) -> Input<'a> {
  Input { what, text, at: (0, 0) }
}

/// Set how a terminal stands between two windows, or as each shell has it. All else stays as it was before the first one.
fn hands(modes: &mut Termios, over: bool) {
  modes.output_modes.set(OutputModes::OPOST, !over);
  modes.input_modes.set(InputModes::ICRNL, !over);
  modes.local_modes.set(LocalModes::ICANON | LocalModes::ECHO | LocalModes::ISIG | LocalModes::IEXTEN, !over);
}

/// Give back a terminal that a window left for the next one, before anything else speaks in it. Any other stays as it is.
pub(crate) fn gives_back() {
  let (stdin, mut out) = (io::stdin(), io::stderr());
  if out.is_terminal() && let Ok(mut modes) = termios::tcgetattr(&stdin) && !modes.output_modes.contains(OutputModes::OPOST) {
    hands(&mut modes, false);
    drop(out.write_all(LEAVE.as_bytes()));
    let _back = termios::tcsetattr(&stdin, OptionalActions::Now, &modes);
  }
}

/// A text with nothing in it that a terminal obeys.
fn plain(text: &str) -> impl Display {
  fmt::from_fn(move |to| text.chars().filter(|sign| !sign.is_control()).try_for_each(|sign| to.write_char(sign)))
}

/// The number that comes nearest among 256 colors, a cube with six steps on each side and 24 greys: by its parts, and by how far these lie apart, or a warm white is olive.
fn nearest([red, green, blue]: [i32; 3]) -> i32 {
  let far = |at: &i32| {
    let got = if *at < 216 { [at / 36, at / 6 % 6, at % 6].map(|step| step * 40 + step.signum() * 55) } else { [at * 10 - 2152; 3] };
    let [red, green, blue] = [got[0] - red, got[1] - green, got[2] - blue];
    [red, green, blue, red - green, green - blue].map(|part| part * part).iter().sum::<i32>()
  };
  16 + (0..240).min_by_key(far).unwrap_or(0)
}

/// Write how a cell looks, from how the one before it does.
fn codes(style: Style, pen: Option<Style>, few: bool, to: &mut String) {
  // Where the ink alone is another one, as under a light, the rest stands already.
  let ink = style.ink != 0 && pen.is_some_and(|pen| Style { ink: style.ink, ..pen } == style);
  to.push_str(if ink { "\x1b[" } else { "\x1b[0" });
  for (_, code) in CODES.iter().filter(|(bit, _)| !ink && style.marks & bit != 0) {
    let _all = write!(to, ";{code}");
  }
  for (color, code) in [(style.ink, 38), (style.paper, 48)].into_iter().filter(|(color, code)| *color != 0 && *color != OPEN && !(ink && *code == 48)) {
    let [_, red, green, blue] = color.to_be_bytes();
    let start = if ink { "" } else { ";" };
    let _all = if few { write!(to, "{start}{code};5;{}", nearest([red, green, blue].map(i32::from))) } else { write!(to, "{start}{code};2;{red};{green};{blue}") };
  }
  to.push('m');
}

impl Shown {
  /// What changes the page that stands to this one, or nothing.
  pub(crate) fn changes(&mut self, page: &Page<'_>) {
    self.new.clear();
    for y in 0..page.high {
      page.line(y, &mut self.line);
      for cell in &self.line {
        let (first, rest) = if cell.glyph == GAP { (Cell { glyph: SPACE, wide: 1, ..*cell }, SPACE) } else { (*cell, HALF) };
        self.new.push(first);
        self.new.extend(repeat_n(Cell { glyph: rest, ..first }, usize::from(cell.wide).saturating_sub(1)));
      }
    }
    if (self.wide, self.cells.len()) != (page.wide, self.new.len()) {
      self.cells.clear();
    }
    let (to, wide) = (&mut self.out, page.wide.max(1));
    to.clear();
    to.push_str("\x1b[?2026h\x1b[?25l");
    let (start, mut pen, mut next) = (to.len(), None, usize::MAX);
    // macOS gives a terminal 1 KB at a time. A turn of the wheel that wrote all rows anew was 11 KB, and waited 12 times for a core on a busy machine.
    let (rows, across, by) = &page.rolls;
    let rolls = self.rolls && !self.cells.is_empty() && (1..rows.len()).contains(&by.unsigned_abs());
    if rolls {
      let _all = write!(to, "\x1b[0m\x1b[?69h\x1b[{};{}r\x1b[1;{across}s\x1b[{}{}\x1b[?69l\x1b[r", rows.start + 1, rows.end, by.unsigned_abs(), if *by < 0 { 'S' } else { 'T' });
    }
    let stood = |at: usize| match (at / wide, at % wide) {
      (y, x) if rolls && x < *across && rows.contains(&y) => y.checked_add_signed(-by).filter(|y| rows.contains(y)).map_or(Some(&BLANK), |y| self.cells.get(y * wide + x)),
      _ => self.cells.get(at),
    };
    for (at, cell) in self.new.iter().enumerate().filter(|(_, cell)| cell.glyph != HALF) {
      if stood(at).is_some_and(|was| was.glyph == cell.glyph && was.style == cell.style) {
        continue;
      }
      if next != at || at % wide == 0 {
        let _all = write!(to, "\x1b[{};{}H", at / wide + 1, at % wide + 1);
      }
      if pen != Some(cell.style) {
        codes(cell.style, pen, self.few, to);
        pen = Some(cell.style);
      }
      // Terminals differ on how far a sign of several characters goes, and a short one leaves its second cell as it was.
      to.push_str(if cell.glyph >= CLUSTERS && cell.wide > 1 { "\x1b[2X" } else { "" });
      next = if cell.glyph >= CLUSTERS { usize::MAX } else { at + usize::from(cell.wide) };
      put(page.signs, to, cell.glyph);
    }
    if to.len() == start {
      return to.clear();
    }
    self.wide = page.wide;
    mem::swap(&mut self.cells, &mut self.new);
    to.push_str("\x1b[0m");
    // It is a mark of its cell, so a caret that moves changes two cells.
    if let Some(at) = self.cells.iter().position(|cell| cell.style.marks & CARET != 0) {
      let _all = write!(to, "\x1b[{};{}H\x1b[?25h", at / wide + 1, at % wide + 1);
    }
    to.push_str("\x1b[?2026l");
  }
}

impl Term {
  pub(crate) fn enter(place: &Place) -> Result<Self> {
    let stdin = io::stdin();
    let (hears, tells) = UnixStream::pair().map_err(Fault::at("the signals"))?;
    let signals = SignalDelivery::with_pipe(hears, tells, SignalOnly, [SIGHUP, SIGINT, SIGTERM, SIGWINCH]).map_err(Fault::at("the signals"))?;
    if !stdin.is_terminal() || !io::stdout().is_terminal() {
      return Err(Fault("the window needs a terminal. In a script, use: furb ask <text>".to_owned()));
    }
    let mut was = termios::tcgetattr(&stdin).map_err(Fault::at("the terminal"))?;
    // Only a window leaves a terminal so: one that was killed, or the one whose place this one takes. That page stays on the screen.
    let held = !was.output_modes.contains(OutputModes::OPOST);
    if held {
      hands(&mut was, false);
    }
    let mut raw = was.clone();
    raw.make_raw();
    let mut term = Self { stdin, stdout: io::stdout(), signals, was, rest: Rest::default(), reports: false, images: None, shown: Shown::default(), leaves: String::new(), back: Back::found(place), cut: false };
    termios::tcsetattr(&term.stdin, OptionalActions::Now, &raw).map_err(Fault::at("the terminal"))?;
    // What he typed before counts too. Until now the terminal made another sign of each enter.
    let (mut typed, waits) = ([0; 1 << 10], PollFd::new(&term.stdin, PollFlags::IN));
    if !held && poll(&mut [waits], Some(&Timespec::default())).is_ok_and(|many| many > 0) && let Ok(size) = calls::read(&term.stdin, &mut typed) {
      term.rest.bytes.extend(typed.iter().take(size).map(|byte| if *byte == b'\n' { b'\r' } else { *byte }));
    }
    if !held || env::var_os(HANDED).is_none() {
      term.write(SCREEN)?;
    }
    term.write(ENTER)?;
    Ok(term)
  }

  /// Give the terminal a PNG in base64, which it draws over so many columns and rows where the signs with this number stand. With no bytes it lets go of it.
  fn image(&mut self, [number, wide, high]: [usize; 3], bytes: &str) -> Result<()> {
    let Some(images) = &mut self.images else { return Ok(()) };
    images.insert(number);
    self.write(&format!("\x1b_Ga=d,d=I,i={number},q=2\x1b\\"))?;
    if bytes.is_empty() || !bytes.bytes().all(|byte| byte.is_ascii_alphanumeric() || b"+/=".contains(&byte)) {
      return Ok(());
    }
    let (mut rest, mut head) = (bytes, format!("a=T,U=1,f=100,i={number},c={wide},r={high},q=2,"));
    while !rest.is_empty() {
      let (part, more) = rest.split_at(rest.len().min(PART));
      self.write(&format!("\x1b_G{head}m={};{part}\x1b\\", u8::from(!more.is_empty())))?;
      rest = more;
      head.clear();
    }
    Ok(())
  }

  /// Gives the terminal to another program, and takes it back once that ended.
  fn lends(&mut self, program: &str, words: &[&OsStr]) -> Result<()> {
    let set = |modes: &Termios| termios::tcsetattr(&self.stdin, OptionalActions::Flush, modes).map_err(Fault::at("the terminal"));
    let raw = termios::tcgetattr(&self.stdin).map_err(Fault::at("the terminal"))?;
    self.write(LEAVE)?;
    set(&self.was)?;
    let done = Command::new("/bin/sh").args(["-c", program, "furb"]).args(words).env_remove(SECRET).status();
    // An interrupt was for that program, and all else is for this one. They are taken first: one that is raised while they are read comes again without end.
    let mut others: Vec<_> = self.signals.pending().collect();
    others.retain(|signal| *signal != SIGINT);
    for signal in others {
      raise(signal).map_err(Fault::at("the signals"))?;
    }
    set(&raw)?;
    self.write(SCREEN)?;
    self.write(ENTER)?;
    self.write(&self.back.as_ref().map_or_default(Back::tells))?;
    self.shown.wide = 0;
    match done {
      Ok(end) if end.success() => Ok(()),
      Ok(end) => Err(Fault(format!("your editor ended with {end}"))),
      Err(why) => Err(Fault::at("/bin/sh")(why)),
    }
  }

  fn write(&self, text: &str) -> Result<()> {
    let mut out = self.stdout.lock();
    out.write_all(text.as_bytes()).and_then(|()| out.flush()).map_err(Fault::at("the terminal"))
  }
}

impl Face for Term {
  fn room(&self) -> Room {
    let size = termios::tcgetwinsize(&self.stdin).ok().filter(|size| size.ws_col > 0);
    let (wide, high) = size.map_or((80, 24), |size| (usize::from(size.ws_col), usize::from(size.ws_row)));
    let part = |pixels: u16, cells: u16, usual| pixels.checked_div(cells).filter(|part| *part > 0).unwrap_or(usual);
    let cell = size.filter(|_| self.images.is_some()).map(|size| (part(size.ws_xpixel, size.ws_col, 8), part(size.ws_ypixel, size.ws_row, 16)));
    Room { wide, high, cell }
  }

  fn shows(&mut self, page: &Page<'_>) -> Result<()> {
    self.shown.changes(page);
    self.write(&self.shown.out)
  }

  /// A signal ends the window by itself, as a person closes it, so the terminal is as before and his draft is kept.
  fn waits(&self) -> [BorrowedFd<'_>; 2] {
    [self.stdin.as_fd(), self.signals.get_read().as_fd()]
  }

  fn due(&self) -> Option<f64> {
    self.rest.due()
  }

  fn read<'a>(&mut self, came: bool, arena: &'a Bump) -> Option<List<'a, Input<'a>>> {
    let mut sized = false;
    for signal in self.signals.pending() {
      if signal != SIGWINCH {
        self.cut = true;
        return None;
      }
      sized = true;
    }
    let mut bytes = [0; 1 << 14];
    let size = match came.then(|| calls::read(&self.stdin, &mut bytes)) {
      Some(Ok(size)) if size > 0 => size,
      None | Some(Err(Errno::INTR | Errno::AGAIN)) => 0,
      Some(_) => { self.cut = true; return None }
    };
    let mut got = self.rest.read(bytes.get(..size).unwrap_or_default(), now(), arena);
    self.images = self.images.take().or_else(|| got.iter().any(|input| input.what == "draws").then(BTreeSet::new));
    self.reports |= got.iter().any(|input| input.what == "reports");
    self.shown.rolls |= got.iter().any(|input| input.what == "rolls");
    if let Some(few) = got.iter().find(|input| input.what == "few") {
      (self.shown.few, self.shown.wide) = (true, 0);
      drop(self.write(few.text));
    }
    got.retain(|input| !matches!(input.what, "reports" | "rolls"));
    got.extend(sized.then(|| input("resized", "")));
    Some(got)
  }

  fn does(&mut self, act: Act) -> Result<()> {
    match act {
      Act::Asks => self.write(ASKS),
      Act::Waits(said) => {
        let Room { wide, high, .. } = self.room();
        self.shown = Shown::default();
        let rows = said.lines().enumerate().map(|(at, row)| format!("\x1b[{};{}H{row}", (high / 2 + at).max(1), (wide.saturating_sub(row.len()) / 2).max(1))).collect::<Vec<_>>().concat();
        self.write(&format!("\x1b[?2026h\x1b[?25l\x1b[0;2m\x1b[2J{rows}\x1b[0m\x1b[?2026l"))
      }
      Act::Copy(said) => self.write(&format!("\x1b]52;c;{}\x07", plain(&said))),
      Act::Title(said) => self.write(&format!("\x1b]2;{}\x07", plain(&said))),
      Act::Opens(session) => { let said = self.back.as_mut().map_or_default(|back| back.opens(session)); self.write(&said) }
      // A terminal that reports has his question by the status of the window already. The second bell reaches him where the terminal knows no notice.
      Act::Notify(said) => if self.reports { Ok(()) } else { self.write(&format!("\x1b]9;{}\x07\x07", plain(&said))) },
      Act::Status(state, said) => self.write(&format!("\x1b]7501;app=furb:state={}{}:msg={}\x07", plain(&state), if state == "blocked" { ":kind=question" } else { "" }, plain(&said))),
      Act::Leaves(said) => { self.leaves = said.chars().filter(|sign| *sign == '\n' || !sign.is_control()).collect(); Ok(()) }
      Act::Pointer(shape) => self.write(&format!("\x1b]22;{shape}\x1b\\")),
      Act::Image { number, wide, high, bytes, .. } => self.image([number, wide, high], &bytes),
      // The last frame stays on the screen until the first one of the next window, and what he types meanwhile stays too.
      Act::Over => { hands(&mut self.was, true); Ok(()) }
      Act::Parts(_) => Ok(()),
      Act::Edit(path) => self.lends(EDITS, &[path.as_os_str()]),
      Act::Becomes(words) => self.lends(RUNS, &words.iter().map(OsStr::new).collect::<Vec<_>>()),
    }
  }
}

impl Rest {
  /// When nobody waits any longer for the end of these bytes. An answer of the terminal comes in one piece, and a paste over a slow link does not.
  fn due(&self) -> Option<f64> {
    let most = match *self.bytes {
      [] => return None,
      [0x1b] => 0.03,
      _ if self.bytes.starts_with(PASTE) => 30.0,
      _ => 1.0,
    };
    Some(self.since + most)
  }

  /// Each input that is whole with these bytes behind the others. Of those whose end is overdue a lone escape is the key, a paste is what came of
  /// it, since each of its lines would else press enter, and of all else the first byte goes.
  fn read<'a>(&mut self, new: &[u8], now: f64, arena: &'a Bump) -> List<'a, Input<'a>> {
    let late = self.due().is_some_and(|due| due <= now);
    if late && *self.bytes == [0x1b] {
      self.bytes.clear();
      // A window that drew meanwhile reads the next key late, and no hand meant alt with it.
      let mut got = self.read(new, now, arena);
      got.insert(0, input("key", "esc"));
      return got;
    }
    let (mut got, had, paste, late) = (List::new_in(arena), self.bytes.len(), self.bytes.starts_with(PASTE), late && new.is_empty());
    if new.is_empty() && !late {
      return got;
    }
    self.bytes.extend_from_slice(if late && paste { PASTE_ENDS } else { new });
    if had == 0 || paste {
      self.since = now;
    }
    if paste && !self.bytes.get(had.saturating_sub(PASTE_ENDS.len())..).unwrap_or_default().windows(PASTE_ENDS.len()).any(|part| part == PASTE_ENDS) {
      return got;
    }
    let all = &*arena.alloc_slice_copy(&self.bytes);
    let mut rest = all;
    while let Some((input, size)) = next(rest, arena).or_else(|| (late && rest.len() == all.len()).then(|| (Input::default(), 1))) {
      rest = rest.get(size..).unwrap_or_default();
      // Of many moves that come at once only the last one counts.
      if matches!(input.what, "move" | "drag") && got.last().is_some_and(|before: &Input| before.what == input.what) {
        got.pop();
      }
      if !input.what.is_empty() {
        got.push(input);
      }
    }
    if rest.len() < all.len() {
      self.since = now;
    }
    self.bytes.drain(..all.len() - rest.len());
    got
  }
}

impl Drop for Term {
  fn drop(&mut self) {
    // A terminal that is gone needs none of it.
    for number in self.images.take().into_iter().flatten() {
      drop(self.write(&format!("\x1b_Ga=d,d=I,i={number},q=2\x1b\\")));
    }
    let over = !self.was.output_modes.contains(OutputModes::OPOST);
    if !over && !self.cut && let Some(back) = &self.back {
      drop(self.write(&back.ends()));
    }
    // The next window counts the way in which it hears keys from one again.
    drop(self.write(if over { "\x1b[<u" } else { LEAVE }));
    let _back = termios::tcsetattr(&self.stdin, if over { OptionalActions::Now } else { OptionalActions::Flush }, &self.was);
    if !over && !self.leaves.is_empty() {
      drop(self.write(&format!("What you wrote here could not be kept:\n\n{}\n\n", self.leaves)));
    }
  }
}

/// The first input of these bytes with its size, or nothing while it is not whole.
fn next<'a>(bytes: &'a [u8], arena: &'a Bump) -> Option<(Input<'a>, usize)> {
  let (first, rest) = bytes.split_first()?;
  match first {
    0x1b => match rest.first()? {
      b'[' => sequence(bytes, arena),
      b'O' => rest.get(1).map(|end| (key((*end, 0), u32::from(*end == b'M'), false, arena), 3)), // Konsole says shift+enter so
      b']' | b'P' | b'_' => told(bytes, arena),
      0x1b => Some((input("key", "esc"), 1)),
      _ => {
        let (found, size) = next(rest, arena)?;
        Some(match found.what {
          "type" => {
            let sign = found.text.chars().next()?;
            (input("key", if sign == ' ' { "alt+space" } else { text!(arena, "alt+{sign}") }), 1 + sign.len_utf8())
          }
          "key" => (input("key", text!(arena, "alt+{}", found.text)), size + 1),
          _ => (found, size + 1),
        })
      }
    },
    0x00..0x20 | 0x7f => {
      let name = named((b'u', u32::from(*first))).unwrap_or_else(|| match first {
        0 => "ctrl+space",
        0x1c.. => text!(arena, "ctrl+{}", char::from(first + 0x40)),
        _ => text!(arena, "ctrl+{}", char::from(first + 0x60)),
      });
      Some((input("key", name), 1))
    }
    _ => {
      let whole = bytes.split(|byte| *byte < 0x20 || *byte == 0x7f).next()?;
      match str::from_utf8(whole) {
        Ok(text) => Some((input("type", text), whole.len())),
        Err(why) if why.valid_up_to() > 0 => Some((input("type", str::from_utf8(whole.get(..why.valid_up_to())?).ok()?), why.valid_up_to())),
        Err(why) => why.error_len().map(|size| (Input::default(), size)),
      }
    }
  }
}

fn named((last, code): (u8, u32)) -> Option<&'static str> {
  KEYS.iter().find(|(end, number, _)| *end == last && (*number == code || *number == 0)).map(|(.., name)| *name)
}

/// A key by the end of its sequence and the number in it, with what is held beside it as bits. One that writes a sign gives that sign.
fn key(which: (u8, u32), held: u32, up: bool, arena: &Bump) -> Input<'_> {
  let what = if up { "release" } else { "key" };
  // Some terminals give the signs of a number pad numbers of their own.
  let code = "0123456789./*-+\r=,".chars().zip(57399..).find(|(_, code)| *code == which.1).map_or(which.1, |(sign, _)| sign.into());
  let name = match (named((which.0, code)), char::from_u32(code)) {
    (Some(name), _) => name,
    (None, Some(sign)) if which.0 == b'u' && !('\u{e000}'..='\u{f8ff}').contains(&sign) => {
      let name = match sign {
        ' ' if up || held > 1 => "space",
        _ if held == 1 => text!(arena, "{}", sign.to_uppercase()),
        _ => text!(arena, "{sign}"),
      };
      if held < 2 {
        return input(if up { what } else { "type" }, name);
      }
      name
    }
    _ => return Input::default(),
  };
  let [ctrl, alt, command, shift] = [(4, "ctrl+"), (2, "alt+"), (8, "super+"), (1, "shift+")].map(|(bit, word)| if held & bit == 0 { "" } else { word });
  input(what, if held == 0 { name } else { text!(arena, "{ctrl}{alt}{command}{shift}{name}") })
}

/// A sequence that starts with `ESC [`.
fn sequence<'a>(bytes: &'a [u8], arena: &'a Bump) -> Option<(Input<'a>, usize)> {
  let body = bytes.get(2..)?;
  let end = body.iter().position(|byte| (0x40..=0x7e).contains(byte))?;
  let (words, last, size) = (str::from_utf8(body.get(..end)?).unwrap_or_default(), *body.get(end)?, end + 3);
  if let Some(mouse) = words.strip_prefix('<') {
    return Some((moused(mouse, last), size));
  }
  let mut numbers = words.split(';').map(|word| word.split(':').next().and_then(|word| word.parse::<u32>().ok()).unwrap_or(0));
  // The terminal counts one more than the bits. Caps lock and num lock are held beside each key and change no name.
  let (one, held) = (numbers.next().unwrap_or(0), numbers.next().unwrap_or(0).saturating_sub(1) & 0b1111);
  let found = match (last, one) {
    (b'~', 200) => {
      let text = bytes.get(size..)?;
      let end = text.windows(PASTE_ENDS.len()).position(|part| part == PASTE_ENDS)?;
      let text = arena.alloc_str(&String::from_utf8_lossy(text.get(..end)?));
      return Some((input("paste", text), size + end + PASTE_ENDS.len()));
    }
    (b'I', _) => input("focused", "yes"),
    (b'O', _) => input("focused", ""),
    (b'n', _) if words.starts_with("?997") => input("turned", ""),
    (b't', 48) => input("resized", ""),
    // The second bit of what it took is the release of a key.
    (b'u', _) if let Some(took) = words.strip_prefix('?') => input(if took.parse::<u32>().is_ok_and(|took| took & 2 != 0) { "releases" } else { "" }, ""),
    (b'y', _) if matches!(words, "?69;1$" | "?69;2$") => input("rolls", ""),
    // While screen hears a mouse it holds each esc back until the next key.
    (b'c', _) if words.starts_with(">83;") => input("few", "\x1b[?1000l"),
    // The Terminal of macOS before 26.
    (b'c', _) if words.starts_with(">1;95;") && env::var_os("COLORTERM").is_none() => input("few", ""),
    _ if words.starts_with('?') => Input::default(),
    which => key(which, held, words.split(';').nth(1).is_some_and(|word| word.ends_with(":3")), arena),
  };
  Some((found, size))
}

fn moused(words: &str, last: u8) -> Input<'static> {
  let mut numbers = words.split(';').map(|word| word.parse::<usize>().unwrap_or(0));
  let (what, x, y) = (numbers.next().unwrap_or(0), numbers.next().unwrap_or(1), numbers.next().unwrap_or(1));
  let what = match what & !0b1_1100 {
    64 => "wheelup",
    65 => "wheeldown",
    0 if last == b'm' => "up",
    0 => "down",
    2 if last == b'M' => "menu",
    32 => "drag",
    35 => "move",
    // The two buttons at the side of a mouse are keys, since the place of the pointer means nothing to them.
    128 if last == b'M' => return input("key", "back"),
    129 if last == b'M' => return input("key", "forward"),
    _ => "",
  };
  Input { what, text: "", at: (x.saturating_sub(1), y.saturating_sub(1)) }
}

/// What the terminal answers of itself, up to its end mark. Of use are the color of the paper, that it knows the status of a program, and its
/// name, which says whether it draws images.
fn told<'a>(bytes: &'a [u8], arena: &'a Bump) -> Option<(Input<'a>, usize)> {
  let bell = bytes.iter().position(|byte| *byte == 7).map(|at| (at, at + 1));
  let mark = bytes.windows(2).skip(1).position(|two| two == b"\x1b\\").map(|at| (at + 1, at + 3));
  let (end, size) = [bell, mark].into_iter().flatten().min()?;
  let said = str::from_utf8(bytes.get(..end)?).unwrap_or_default();
  let color = said.strip_prefix("\x1b]11;rgb:");
  let color = color.map(|color| text!(arena, "#{}", fmt::from_fn(|to| color.split('/').filter_map(|part| part.get(..2)).try_for_each(|part| to.write_str(part)))));
  Some((match said.strip_prefix("\x1bP>|") {
    _ if said.starts_with("\x1b]7501;?") => input("reports", ""),
    Some(name) if DRAWS.iter().any(|one| name.to_ascii_lowercase().starts_with(one)) => input("draws", ""),
    _ => color.filter(|color| color.len() == 7).map_or_default(|color| input("paper", color)),
  }, size))
}

#[cfg(test)]
#[expect(clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::*;
  use furb_client::face::{Row, Signs};

  /// What a terminal gets for each of these pages of one row, one after the other. Each part of a page is a text with its style.
  fn written(pages: &[&[(&str, Style)]]) -> Vec<String> {
    let (mut screen, signs) = (Shown::default(), Signs::new());
    pages.iter().map(|parts| {
      let cells: Vec<Cell> = parts.iter().flat_map(|(text, style)| text.chars().map(|sign| Cell { glyph: sign.into(), style: *style, on: 0, wide: 1 })).collect();
      let (wide, rows) = (cells.len(), [Row { x: 0, y: 0, from: 0, to: cells.len() }]);
      screen.changes(&Page { cells: &cells, rows: &rows, wide, high: 1, rolls: (0..0, 0, 0), signs: &signs });
      screen.out.clone()
    }).collect()
  }

  /// A ground that is left `OPEN` was painted black.
  #[test]
  fn a_page_writes_only_what_changed_and_the_ink_alone_where_no_more_did() {
    let ink = |ink: u32| Style { ink: 0x0100_0000 | ink, paper: 0x0120_2020, marks: BOLD };
    let open = Style { paper: OPEN, ..Style::default() };
    let said = written(&[&[("one two", open)], &[("one six", open)], &[("one six", open)], &[("one ", open), ("s", ink(1)), ("i", ink(2)), ("x", ink(3))]]);
    assert_eq!(said[1..], [
      "\x1b[?2026h\x1b[?25l\x1b[1;5H\x1b[0msix\x1b[0m\x1b[?2026l", "",
      "\x1b[?2026h\x1b[?25l\x1b[1;5H\x1b[0;1;38;2;0;0;1;48;2;32;32;32ms\x1b[38;2;0;0;2mi\x1b[38;2;0;0;3mx\x1b[0m\x1b[?2026l",
    ]);
  }

  #[test]
  fn a_page_that_rolled_writes_its_new_rows_alone() {
    let (mut screen, signs) = (Shown { rolls: true, ..Shown::default() }, Signs::new());
    let mut said = |text: &str, by| {
      let cells: Vec<Cell> = text.chars().map(|sign| Cell { glyph: sign.into(), ..BLANK }).collect();
      let rows = [0, 1, 2, 3].map(|y| Row { x: 0, y, from: y * 2, to: y * 2 + 2 });
      screen.changes(&Page { cells: &cells, rows: &rows, wide: 2, high: 4, rolls: (0..3, 1, by), signs: &signs });
      screen.out.clone()
    };
    said("a1b2c3d4", 0);
    let ends = "\x1b[0m\x1b[?2026l";
    assert_eq!(said("b1c2e3d4", -1), format!("\x1b[?2026h\x1b[?25l\x1b[0m\x1b[?69h\x1b[1;3r\x1b[1;1s\x1b[1S\x1b[?69l\x1b[r\x1b[3;1H\x1b[0me{ends}"));
    assert_eq!(said(" 1b2c3d4", 1), format!("\x1b[?2026h\x1b[?25l\x1b[0m\x1b[?69h\x1b[1;3r\x1b[1;1s\x1b[1T\x1b[?69l\x1b[r{ends}"), "a row with nothing on it stands so already");
  }

  /// The Terminal of macOS 15 took each number of a color with 24 bits for a look of its own: each plate was blue.
  #[test]
  fn an_old_terminal_gets_the_nearest_of_its_colors() {
    assert_eq!([[26; 3], [255; 3], [255, 85, 0], [84, 61, 44], [233, 204, 187]].map(nearest), [234, 231, 202, 237, 223]);
  }

  /// A terminal that gives an umbrella with its sign for a picture one cell kept a letter of the page before in the other one.
  #[test]
  fn both_cells_of_a_joined_sign_are_free_before_it_is_drawn() {
    let (umbrella, mut screen) = ("\u{2602}\u{fe0f}", Shown::default());
    let signs = Signs::from_iter([umbrella.into()]);
    let mut step = |cells: &[Cell]| {
      screen.changes(&Page { cells, rows: &[Row { x: 0, y: 0, from: 0, to: cells.len() }], wide: 2, high: 1, rolls: (0..0, 0, 0), signs: &signs });
      screen.out.clone()
    };
    let cell = |glyph, wide| Cell { glyph, style: Style::default(), on: 0, wide };
    step(&[cell('a'.into(), 1), cell('b'.into(), 1)]);
    assert!(step(&[cell(CLUSTERS, 2)]).contains(&format!("\x1b[2X{umbrella}")));
  }

  fn all(mut bytes: &'static [u8]) -> (Vec<Input<'static>>, usize) {
    let (mut got, arena) = (Vec::new(), Box::leak(Box::new(Bump::new())));
    while let Some((input, size)) = next(bytes, arena) {
      got.push(input);
      bytes = &bytes[size..];
    }
    (got, bytes.len())
  }

  #[test]
  fn each_key_has_its_name_and_a_half_one_waits() {
    let bytes = "hé\r\x1b[13;2u\x1bOM\x1b[1;3D\x1bb\x03\x1b[99;5u\x1b[Z\x7f\x1bOP\x1b[3~\x1b[27u\x1b[57414u\x1b[57404u\x1b[57410u\x1b[1;".as_bytes();
    let names = ["enter", "shift+enter", "shift+enter", "alt+left", "alt+b", "ctrl+c", "ctrl+c", "shift+tab", "backspace", "f1", "delete", "esc", "enter"];
    let want: Vec<Input> = [input("type", "hé")].into_iter().chain(names.map(|name| input("key", name))).chain(["5", "/"].map(|sign| input("type", sign))).collect();
    assert_eq!(all(bytes), (want, 4));
  }

  /// Alt with ] on a terminal that sends an escape for it, or a byte that is no UTF-8 before enter, left the keyboard dead until the window was killed.
  #[test]
  fn what_never_gets_its_end_holds_no_key_for_long() {
    let (arena, mut rest) = (Bump::new(), Rest::default());
    let mut at = |now: f64, bytes: &[u8]| rest.read(bytes, now, &arena).into_iter().map(|one| (one.what, one.text)).collect::<Vec<_>>();
    assert_eq!((at(1.0, b"\x1b"), at(1.01, b""), at(1.02, b"[A")), (vec![], vec![], vec![("key", "up")]), "something else woke the window in the middle of a key");
    assert_eq!((at(2.0, b"\x1b"), at(2.1, b"")), (vec![], vec![("key", "esc")]));
    assert_eq!((at(2.5, b"\x1b"), at(2.7, b"h")), (vec![], vec![("key", "esc"), ("type", "h")]));
    assert_eq!((at(3.0, b"\x1b]"), at(3.9, b"hello\r"), at(4.1, b"")), (vec![], vec![], vec![("type", "]hello"), ("key", "enter")]));
    assert_eq!((at(5.0, b"\xc3\r"), at(6.1, b"")), (vec![], vec![("key", "enter")]));
    assert_eq!((at(7.0, b"\x1b[200~one\r\x1b[A\x03"), at(30.0, b"two\x1b[20"), at(40.0, b"")), (vec![], vec![], vec![]));
    assert_eq!(at(41.0, b"1~x"), [("paste", "one\r\x1b[A\x03two"), ("type", "x")]);
    assert_eq!((at(50.0, b"\x1b[200~one\rtwo"), at(80.5, b""), at(81.0, b"x")), (vec![], vec![("paste", "one\rtwo")], vec![("type", "x")]));
  }

  #[test]
  fn a_key_that_goes_up_is_no_second_press() {
    let up = |name| input("release", name);
    let bytes = b"\x1b[32;1:3u\x1b[97;1:3u\x1b[97;65:3u\x1b[99;5:3u\x1b[1;1:3D\x1b[3;1:3~\x1b[1;1:2D\x1b[32;1:2u\x1b[32;1u\x1b[57441;2:3u";
    let want = [up("space"), up("a"), up("a"), up("ctrl+c"), up("left"), up("delete"), input("key", "left"), input("type", " "), input("type", " "), Input::default()];
    assert_eq!(all(bytes), (want.into(), 0));
  }

  #[test]
  fn the_mouse_and_what_the_terminal_says_are_read() {
    let got = all(b"\x1b[<64;3;4M\x1b[<0;1;2M\x1b]11;rgb:1e1e/2020/ffff\x1b\\\x1b]7501;?:states=idle,blocked\x07\x1bP>|kitty(0.41.1)\x1b\\\x1bP>|WezTerm 2024\x1b\\");
    assert_eq!(got.0, [Input { what: "wheelup", text: "", at: (2, 3) }, Input { what: "down", text: "", at: (0, 1) }, input("paper", "#1e20ff"), input("reports", ""), input("draws", ""), input("", "")]);
    assert_eq!(all(b"\x1b[?3u\x1b[?1u\x1b[?0u"), (vec![input("releases", ""), input("", ""), input("", "")], 0));
    assert_eq!(all(b"\x1b[>83;40900;0c\x1b[>1;10;0c").0, [input("few", "\x1b[?1000l"), input("", "")]);
  }
}
