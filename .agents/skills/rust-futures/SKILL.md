---
name: rust-futures
description: Use before you write or review Rust that waits, such as an async fn, a select, a timeout, a loop over many pieces of work, a channel or a spawn, and wherever something can be dropped, stopped or late.
---

# Futures of one thread

The daemon is threads and one channel: `serve` in `crates/furb-daemon/src/lib.rs` hears what happened, and `Core` says what to do. A future stands where one thread waits for several things at once, as the supervisor of a command and the thread of a job do, each on a runtime of `compio` of its own. What `Runtime::block_on` takes needs neither `Send` nor `'static`. No crate that brings another runtime comes in.
What this gives: a future borrows what it needs, state needs no `Arc` and no lock, and between two awaits nobody else runs, so a plain `fn` is a transaction.
What it asks: whoever computes for long holds everybody up, and each `await` is a place where the future can end for ever.
So the craft is one sentence: **decide in plain functions, wait in futures, and know at each wait what a drop loses.**

## 1. Take the first form that fits

| The work | Its form | See |
|---|---|---|
| A fixed number of waits for one result | `join!`, `try_join!` or `select_biased!` in one `async fn` | `bounded` in the supervisor |
| A changing number of pieces that each end as a value | Threads of the `Pool` in `crates/furb-daemon/src/pool.rs`, whose ends reach the loop as a `Happened`. Within one thread a pool of one future type, which the loop awaits as `work.next()` | `serve` in `crates/furb-daemon/src/lib.rs`, and the loop below |
| It blocks, or computes for longer than a frame takes | `spawn_blocking`, by value | `Noted` in the supervisor |
| It must outlive the process | No future: a job with a folder | `rust-io` |

A spawned task is no form here. It borrows nothing, nobody hears its end or its panic, and nobody can stop it.

## 2. One loop decides

This was the whole loop of a daemon with one thread, and each loop of futures has this form. In the daemon of now `Core::acts` stands for `due`, `Core::happens` for `came`, `Core::next` for `rest`, and one channel for the pool:

```rust
async fn serve(host: &mut Host, socket: UnixListener, once: bool) -> Result<()> {
  let mut work = Pool::new();
  work.push(run(Job::Accept(Rc::new(socket))));
  let mut gone = pin!(alone(once).fuse());
  loop {
    for job in host.due()? {
      work.push(run(job));
    }
    let came = select_biased! {
      end = gone => return end,
      came = work.next().fuse() => Some(came),
      () = sleep(host.rest()).fuse() => None,
    };
    if let Some(came) = came {
      host.came(came)?;
    }
  }
}
```

- `due` says what must begin and `came` hears what ended. Both are plain functions on `&mut Host`, so each change is whole, and a test calls them in any order with no runtime.
- A piece owns what it needs and ends as a value that brings it back: `Act::Step` takes the Python of a session along, `Happened::Stepped` returns it. The return value is the message, and its type names all that can happen. How far a long one is has no end to come with, so it says that by itself, as `Happened::Opens`. Where nobody may wait at such a channel, read it by `try_iter().last()`, and let the error of `send` end work that nobody wants any more.
- The arms await nothing. A future moves only while its parent polls it: when an arm waits, no piece goes on, and when it waits for one of the pieces, nothing ever goes on again.
- `select_biased!` drops the losers at each turn. So an arm holds what may be dropped (`work.next()` leaves its pieces in the pool), what is made anew on purpose (`host.rest()` computes the time to the next timer), or something pinned outside (`gone`).
- The first ready arm wins, so the stop stands first. A source that is always ready starves the arms below it. When it is a sleep that ran out, it starves the whole runtime: a sleep of zero is ready at its first poll, so the loop never gives Pending. So the time to the next timer counts nothing that this turn may not do. A pool asks its pieces in turn. A long step of an agent has a thread to itself, so nobody waits for one agent.

The same loop as one usually writes it, with a fault in each line:

```rust
loop {
  select_biased! {
    line = read_line(&mut stream).fuse() => {        // the drop of a loser throws away the bytes that it had read
      let got = ask(&machine, line).await;           // each other piece stands still, and so does the stop
      reply(&mut stream, got).await?;                // a client that does not read holds everybody whom this loop serves
    }
    () = sleep(LIMIT).fuse() => return Err(late()),  // begins again at each turn, so a peer that sends one byte now and then never meets it
    () = stop.wait().fuse() => return Ok(()),        // comes last, so a busy client keeps it out
  }
}
```

The repair is always the same: reading, asking and replying become three pieces of the pool that give their stream and buffer back, the state says which one follows, and the limit is pinned outside.
A select also panics once each of its arms has ended, so one arm never ends.

## 3. The awaits are the states

One thing that goes through phases is one `async fn`, not an enum of phases with a `tick`. The phase is the line where it waits, its fields are the locals that live there, and a drop ends all of it.

```rust
// Bad: each reader must know which field holds in which phase, and each turn asks all of them.
struct Ending { phase: Phase, limit: Option<f64>, told_at: Option<f64>, how: Option<How> }

// Good: it runs, then it is told to end, then it is ended. No other order can be written down.
async fn bounded<T>(
  claim: &File, limit: Option<f64>, told: impl Future<Output = io::Result<How>>, wait: impl Future<Output = io::Result<T>>,
) -> io::Result<(How, T)> {
  let (mut wait, mut told) = (pin!(wait.fuse()), pin!(told.fuse()));
  let mut late = pin!(async {
    if let Some(most) = limit { sleep(Duration::from_secs_f64(most.clamp(0.0, 1e9))).await } else { pending().await }
  }.fuse());
  let how = select_biased! {
    got = wait => return Ok((How::Ended, got?)),     // first, so an end that comes with the limit still counts as an end
    () = late => How::Late,
    heard = told => heard?,
  };
  signalled(claim, Signal::TERM)?;
  let ended = timeout(GRACE, wait.as_mut()).await;   // `as_mut`, since `timeout` drops what it takes, and this wait must go on
  signalled(claim, Signal::KILL)?;                   // also when it ended: the group can hold what the leader left behind
  Ok((how, if let Ok(got) = ended { got? } else { wait.await? }))
}
```

- The `bounded` of now takes the limit and the stop as one future, `due`, and signals KILL again up to a bound.
- Take the event as a parameter, `impl Future` as `told` is here, and not the way that it comes. So a test gives `ready(..)`, `pending()` or a future that it wakes by hand.
- Two limits: what must outlive a kill cannot be a local, so its phases are rows or files, and a new process begins at the one that it finds. And a future that holds `&mut` of the state keeps everybody else out until it ends, so it reads by `&`, or takes the part along and gives it back.

## 4. What a drop loses

`select_biased!`, `timeout`, `try_join!` and the end of the owner drop a future at its await. Ask at each one: what was done that nobody hears of now?

| Dropped while it waits | What happens | So |
|---|---|---|
| `work.next()` | Nothing is lost | It may stand in an arm |
| `accept`, `read`, `write` of `compio` | Before anything came, nothing is lost. Once the driver did it and before the next poll, the connection or the bytes go with the future. A test that drops first and sends later passes on faulty code | A piece of its own in the pool, or pinned outside and polled by `&mut` |
| `write_all`, `read_exact`, a reader with a buffer of its own | It loses its place, so what follows on this stream is garbage | The same, or close the stream |
| `spawn_blocking` | Dropped at once it never runs. As soon as a thread has it, it runs on, also when nobody ever polled it, and nobody hears its end | Let it end as a piece of work. At the end of the process it is cut, so what it writes must bear that |
| `sleep` | Its start: it counts from its first poll | Pin a limit outside of the loop |
| `Child::wait` that has begun | It still reaps the child | The child lives on: signal its group |
| `unix::signal` | The signal does again what it does by default, and TERM ends the process | Poll it once before anything else, and keep it until the end |

- A drop can come after the wake and before the next poll. The thing is done then, and the future that knew it is gone. So a value with a duty, as a commit, a lock or an answer that somebody waits for, never lives only in a future that another may drop.
- What was read before a wait can be false after it: another future had its turn. So look it up again by its key, and treat "it is gone" as a case.
- To stop an operation of `compio`, pin it outside and stop polling it. Its `CancelToken` does nothing once the crate is built with optimization, as it is here.
- `Drop` cannot wait. What needs a wait to end well is ended by its owner before, or found and ended by the next process.
- A change of state has no await inside. Do what can fail or wait first, then change all fields in one plain block.
- For each thing that a client asks, decide whether his going ends the work or only the wait. What the log holds goes on, and its answer stands there for whoever comes back. A look for him alone ends, and its late answer finds no client and is passed over.

## 5. Bounds and limits

- Each queue has a bound, and somebody who meets it. A face that does not read is cut off once `UNREAD` bytes wait for it. Nothing is lost by that: the log is its queue, and it comes back after the last row that it has.
- A wait on a process, a peer or the network has a limit, or it is an open call that a person sees by its name and can stop. The error names what it waited for and how long.
- Try again only after a failure that time can heal, and name it: `roomy` waits for `StorageFull` and gives each other error back at once.
- Bound the tries within a span of time, never in a row. Where each new start succeeds before it meets the same fault, a success sets the count to zero, and it starts for ever and says nothing.
- A timer stands still while the machine sleeps. A wait for a stored moment reads the clock again at least each minute. One function of the edge reads it, and all else takes `now` as a value.

## 6. Another thread

- `spawn_blocking` takes what blocks (a disk, a lock, a child) and what computes for long. A commit of one event is small and stays with its step. A write that grows with the state can hold a loop for seconds: it goes over with a clone or with the thing itself.
- A loop that must never wait for a write keeps the one `JoinHandle` that it began: `(&mut one).now_or_never()` tells whether it ended, and until then the loop passes the newer value over. Take the handle out before you ask, since one that gave its value must not be polled again. `Noted` in `crates/furb-machine/src/job/supervisor.rs` does so.
- Move the whole piece of work: the closure owns its input, or an `Arc` of what never changes, and gives a value. No lock is shared with the loop.
- The pool of a runtime has 256 threads. On macOS each `Child::wait` holds one. When all are busy, the next `spawn_blocking` turns the loop itself round until one is free. So bound what can wait there for long.
- `thread::scope` lets a thread borrow, and stops the loop until that thread ends. It is no way out of the move.
- Its panic comes back as an error. A panic in a step of a session is caught, and that session is set aside. One on the loop ends the daemon.

## 7. Size

- A future holds each local that lives across an await, and its caller holds that future. End a large value in a block or a plain `fn` before the wait: `drop(x)` does not make the future smaller once `x` was borrowed, 4,100 bytes against 3 in a trial. A value in the head of a `match` or an `if let` lives through its body too.
- A helper that takes a future by value and pins it holds it a second time, and the clippy lint `large_futures` fires far away, in the caller. Take `Pin<&mut impl Future>`, and let the caller pin.
- A pool that sets the place of an ended piece again, as `rust-memory` shows, takes no new memory for work that comes again and again. It polls each piece at each wake: good for tens, wrong for thousands. `FuturesUnordered` wakes only who is ready and allocates each piece.
- Write `async fn`, in a trait too. Return `impl Future` only where work must happen before the first poll, or where the future must not borrow an argument. A box hides the type and allocates.

## 8. When two futures that both live on must hand something over

First ask whether one loop can own both ends, as above. Then nothing is needed. When it cannot, take the narrowest that fits. Never take those of `std::sync` or of another runtime between two futures. Between two threads `std::sync::mpsc` is the one.

| What passes | Take | Know |
|---|---|---|
| One answer | `oneshot` | The receiver gets `None` when the sender is dropped, so a lost asker is a case and no wait for ever |
| Things in order, from one to one | `spsc` with a bound | A receiver that is dropped leaves what is queued in place until the sender is dropped too. A queued question that holds the `oneshot` of its answer then lets its asker wait for ever |
| News to all | `broadcast` | `try_send` can reach some and not the others, and so can a `send` that is dropped, so a repeat gives doubles. Send what may come twice |
| Only "look again" | `spsc` with a bound of one, where `try_send` on a full one is a success | What there is to see stands with its owner |
| At most so many at once | a permit of `Semaphore` | A dropped permit goes to whoever is polled first, `release_fair` to who waited longest |
| Something that is made once | `OnceCell` | After an error or a drop the next one makes it again, so it never proves "exactly once" |

When none fits, build the missing one on `Semaphore`, which has the waiting solved, or on `WaitList`, which is below all of them, in one module with a test of its drops. `WaitList` asks two things of you: end the borrow of the list before you wait, since a second one panics, and give what you wake a value whose `Drop` wakes the next, since a future can be dropped after the wake and before its poll.
A token that opens cells, as `rust-state` names some, does not help between futures: `poll` gives no place to hand it over, so a future would keep it across its waits and lock everybody else out. Between futures, send. Within one plain function, lend.

## 9. Test it with no runtime

A future is a value: poll it by hand, and drop it where it hurts. This finds what no test of the good case finds:

```rust
/// Lets it wait so many times and drops it there. Gives what it said when it ended before that.
fn dropped_after<F: Future>(waits: usize, work: F) -> Option<F::Output> {
  let (mut work, mut again) = (pin!(work), Context::from_waker(Waker::noop()));
  (0..=waits).find_map(|_| if let Poll::Ready(said) = work.as_mut().poll(&mut again) { Some(said) } else { None })
}

#[test]
fn a_drop_at_any_wait_leaves_the_list_whole() {
  for waits in 0.. {
    let (mut from, mut to) = (vec![1, 2], Vec::new());
    let ended = dropped_after(waits, moved(&mut from, &mut to, async || pending!()));   // `pending!` waits exactly once
    assert_eq!(from.len() + to.len(), 2, "dropped after {waits} waits");
    if ended.is_some() { break }
  }
}
```

- The decisions need no future at all: call what hears and what decides, `happens` and `acts` of `Core`, in each order of the ends, with a double, a late one and a stop between them.
- Beside the drop, play what the other side can do to it: a stop, a step that is undone, a text that is taken back, an end that comes with something unread. Do it once through the real log and the real loop, since a stand-in agrees with whoever wrote it.
- For an event give `ready(..)` or `pending()`, and for a limit none or 0, in place of a sleep. A test that sleeps proves the speed of the machine.
- To hold a disk still, put a fifo with no writer in the place of a file: whoever opens it waits. Open its other end before the test ends.

## Before you call it done

For each `await` of the diff: who polls it, what ends it when its event never comes, what is lost when it is dropped here, and what everybody else can do meanwhile. For each arm of a select: may it be dropped at each turn, and can one above it starve it?
