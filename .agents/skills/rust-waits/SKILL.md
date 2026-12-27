---
name: rust-waits
description: Use before you write or review Rust that waits, such as a thread, a channel, a timeout, a loop that hears several things or a wait for a process, and wherever something can be stopped, late or forgotten.
---

# Threads that wait, and one loop that decides

A thread waits, a channel brings its end, and one loop hears it: `serve` in `crates/furb-daemon/src/lib.rs` hears what happened, and `Core` says what to do. The supervisor of a command has the same form with two threads. No async runtime comes in: one did this with 56 more crates, and each command cost the same. The only `async fn` are those that `wasmtime` asks for in `crates/furb-agent/src`. `ready` in `sandbox.rs` polls them, and they wait for nothing.

So the craft is one sentence: **decide in plain functions, wait on a thread that does nothing else, and know for each wait what ends it when its event never comes.**

## 1. Take the first form that fits

| The work | Its form | See |
|---|---|---|
| One wait, and nothing else to do until its end | A call with a limit, on the thread that you have | `furb_machine::takes` |
| One wait, with a limit or a look at something else meanwhile | A thread that waits and says its end into a channel, and `recv_timeout` until the next look | `ends` and `due` in the supervisor, `watch` in `crates/furb-daemon/src/jobs.rs` |
| Many pieces that each end as a value | A thread for each that waits for long, and a `Pool` for what computes or reads. Their ends reach the loop as a `Happened` | `Shell` in `crates/furb-daemon/src/lib.rs` |
| A slow write of which only the newest value counts | One `JoinHandle` that is kept: until `is_finished` the loop passes the newer value over | `Noted` in the supervisor |
| A loop that also waits for keys or a link | `poll`, and a thread wakes it by one byte into a `UnixStream::pair` | `crates/furb-client/src/window/link.rs` |
| It must outlive the process | A job with a folder | `rust-io` |

## 2. One loop decides

This is the loop of the daemon, with what is not of this subject left out:

```rust
loop {
  for act in core.acts() { shell.does(act); }                       // each goes to a thread, so none of them waits here
  let wait = core.next(now()).map_or(LOOKS, |at| (at - now()).clamp(0.0, LOOKS));
  let happened = match hears.recv_timeout(Duration::from_secs_f64(wait)) {
    Ok(happened) => happened,
    Err(RecvTimeoutError::Timeout) => Happened::Tick,
    Err(RecvTimeoutError::Disconnected) => return Ok(()),
  };
  core.happens(happened, now());
}
```

- `acts` says what must begin, and `happens` hears what ended. Both are plain functions on `&mut Core`, so each change is whole, and a test calls them in any order with no thread.
- A piece owns what it needs and ends as a value that brings it back: `Act::Step` takes the Python of a session along, and `Happened::Stepped` returns it. The type of the message names all that can happen.
- The time to the next timer counts nothing that this turn may not do. Else it is zero at each turn, and the loop never rests.
- All sources go into one channel, as cases of one enum. Nobody can wait for two channels at once, and their messages have no order between them. Where there are two all the same, what the other one needs is sent first, and the loop empties that channel first, as `joins` before `Happened::Joined`.

The same loop as one usually writes it, with a fault in each line:

```rust
loop {
  match hears.recv_timeout(LIMIT) {              // begins again at each word, so a peer that says one now and then never meets it
    Ok(Comes::Line(line)) => {
      let got = ask(&machine, &line);            // everybody stands still, and the stop waits in the channel
      out.write_all(&got)?;                      // a client that does not read holds everybody whom this loop serves
    }
    Ok(Comes::Stop) => return Ok(()),            // comes in its turn, behind all that was said before it
    Err(_) => return Err(late()),                // a thread that fell is told as one that is late
  }
}
```

The repair is always the same. Asking and writing go to threads that say their end. The limit is a moment, worked out once. A fallen thread is a case of its own.

## 3. One wait with a limit

```rust
fn ends<T: Send + 'static>(wait: impl FnOnce() -> T + Send + 'static) -> Receiver<T> {
  let (says, hears) = mpsc::channel();
  thread::spawn(move || drop(says.send(wait())));
  hears
}

fn bounded<T>(until: Instant, leader: Option<Leader>, over: &Receiver<io::Result<T>>) -> io::Result<(How, Option<T>)> {
  match over.recv_timeout(until.saturating_duration_since(Instant::now())) {
    Ok(end) => return Ok((How::Ended, Some(end?))),      // also when the limit is over: what lies in the channel comes first
    Err(RecvTimeoutError::Timeout) => {}
    Err(RecvTimeoutError::Disconnected) => return Err(io::Error::other("the wait for its end broke")),
  }
  signalled(leader, Signal::TERM)?;
  let end = over.recv_timeout(GRACE).ok();               // the same wait goes on: a limit that ran out lost nothing
  signalled(leader, Signal::KILL)?;                      // also when it ended: the group can hold what the leader left behind
  Ok((How::Late, end.transpose()?))
}

let (how, end) = bounded(until, leader, &ends(move || child.wait()))?;
```

- It runs, then it is told to end, then it is ended. The phase is the line where it stands, and its fields are the locals there: no enum of phases, and no field that says which one holds. Only what must outlive a kill is a row or a file.
- Take the event as a parameter, as `over` is here, and not the way that it comes. So a test sends it by hand.
- Give the only `Sender` away. While who hears keeps a clone, a thread that fell looks like one that is late.

## 4. What a stop leaves undone

Ask it at each wait: what goes on, and who hears of it?

| What happens | What goes on | So |
|---|---|---|
| A limit runs out | The work. Its end still comes into the channel | Hear it again, or say who does |
| The `Receiver` is dropped | The work. Its `send` fails, and the value ends there | One that says something again and again ends at the first error of `send`. A value with a duty, as a commit or an answer that somebody waits for, never lives in a message alone |
| Somebody wants it to end | All of it: nobody can stop a thread | End what it waits for: shut the link down on both sides, signal the group, close the other end of the pipe |
| What it waits for never answers, as a disk that is gone | The thread, with all that it owns | It holds no lock and no place in a `Pool`: `there` in `crates/furb-daemon/src/lib.rs` gives it a thread of its own |
| It panics | Nothing, and only its channel tells. A thread that does one piece after the other is gone for all that follow | `catch_unwind` around each piece on which others wait, and an end that says so |
| The process ends | Nothing. Each thread is cut where it stands | The table of kills in `rust-io` |

- What was read before a wait can be false after it. So look it up again by its key, and treat "it is gone" as a case.
- A change of state waits for nothing. Do what can fail first, then change all fields in one plain block.
- For each thing that a client asks, decide whether his going ends the work or only the wait. What the log holds goes on, and its answer stands there for whoever comes back. A look for him alone finds no client and is passed over.

## 5. Bounds and limits

- An `mpsc::channel` has no bound, so count what waits in it, and name who meets the bound. For a face that does not read it stands in `crates/furb-machine/AGENTS.md`. `sync_channel` has one, and holds whoever sends.
- A wait on a process, a peer or the network has a limit, or it is an open call that a person sees by its name and can stop. The error names what it waited for and how long.
- One handle twice in one `poll`: macOS tells of it at its last place alone, so who looks at the first one waits for ever and turns without rest. Give each place a handle of its own.
- Try again only after a failure that time can heal, and name it: `roomy` waits for `StorageFull` and gives each other error back at once.
- Bound the tries within a span of time, never in a row. Where each new start succeeds before it meets the same fault, a success sets the count to zero, and it starts for ever and says nothing.
- A timer stands still while the machine sleeps. A wait for a stored moment reads the clock again at least each minute. One function of the edge reads it, and all else takes `now` as a value.
- `thread::spawn` panics when the machine gives no thread, and `thread::Builder` gives an error. So take `Builder` for what begins once for each session, face or call: one that finds no thread then fails alone.

## 6. What two threads share

Channels, and an `Arc` of what never changes. A lock guards one plain block with no wait in it. `thread::scope` lets threads borrow, and holds its caller until each of them ends: good for work side by side, and no way to give a limit.

| What passes | Take | Know |
|---|---|---|
| One answer | A channel for this question alone, whose `Sender` goes along with it | When it is lost the asker gets `Disconnected`, and never waits for ever |
| News to all | A `Sender` for each | One that is gone fails alone |
| Only "look again" | `sync_channel(1)` with `try_send`, where a full one is a success | What there is to see stands with its owner |
| At most so many at once | A `Pool` of so many threads | What never ends keeps its place |
| Something that is made once | `OnceLock` | An error in it stays too |

## 7. Test it with no clock

- The decisions need no thread: call `happens` and `acts` of `Core` in each order of the ends, with a double, a late one and a stop between them.
- Hold a piece by a channel and let it go by hand, as the test of `Pool` does. A limit is then none, zero or some seconds, and never the thing that is measured: a test that sleeps proves the speed of the machine.
- Play what the other side can do meanwhile: a stop, a step that is undone, a text that is taken back, an end that comes with something unread. Do it once through the real log and the real loop, since a stand-in agrees with whoever wrote it.
- To hold a disk still, put a fifo with no writer in the place of a file: whoever opens it waits. Open its other end before the test ends.

## Before you call it done

For each thread of the diff: who hears its end, what ends it when its event never comes, what it holds until then, and what everybody else can do meanwhile. For each `recv`: what does it do when the limit runs out, and what when the other side fell?
