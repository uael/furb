---
name: rust-waits
description: Use before you write or review Rust that waits, such as a thread, a channel, a timeout, a loop that hears several things or a wait for a process, and wherever something can be stopped, late or forgotten.
---

# Threads that wait, and one loop that decides

**Decide in plain functions, wait on a thread that does nothing else, and know for each wait what ends it when its event never comes.**

No async runtime comes in. The only `async fn` are those that `wasmtime` asks for in `crates/furb-agent/src`. `ready` in `sandbox.rs` polls them, and they wait for nothing.

## 1. Take the first form that fits

- One wait, with a limit or a look at something else meanwhile: a thread says its end into a channel, and `recv_timeout` until the next look. See `due` in `supervisor.rs`, and `watch` in `jobs.rs`.
- Many pieces that each end as a value: a thread for each that waits for long, and a `Pool` for what computes or reads, as `Shell` in `crates/furb-daemon/src/lib.rs`.
- A slow write of which only the newest value counts: keep its `JoinHandle`, and until `is_finished` pass the newer value over, as `writes` in `due`.
- A loop that also waits for keys or a link: `poll`, which a thread wakes by one byte into a `UnixStream::pair`, as in `link.rs` of the window.

## 2. One loop decides

`serve` in `crates/furb-daemon/src/lib.rs` is that loop: `Core::acts` says what must begin, each act goes to a thread, and `Core::happens` hears what ended.

- Asking and writing go to threads that say their end. In the loop they hold everybody, and the stop waits in the channel behind them.
- All sources go into one channel, as cases of one enum. Where there are two all the same, send first what the other one needs, and let the loop empty that channel first, as `joins` before `Happened::Joined`.
- A limit is a moment, worked out once. `recv_timeout(LIMIT)` begins again at each word, so a peer that says one now and then never meets it.
- A thread that fell is `Disconnected`, a case of its own, and never told as one that is late.
- The time to the next timer counts nothing that this turn may not do. Else it is zero at each turn, and the loop never rests.

## 3. One wait with a limit

`bounded` in `supervisor.rs` shows it: a command runs, then it is told to end, then it is ended, and one receiver `over` hears its end through all three.

- Take the event as a parameter, as `over` is here. So a test sends it by hand.
- Give the only `Sender` away. While who hears keeps a clone, a thread that fell looks like one that is late.

## 4. What a stop leaves undone

Ask it at each wait: what goes on, and who hears of it?

- **A limit runs out**: the work goes on, and its end still comes into the channel. Hear it again, or say who does.
- **The `Receiver` is dropped**: the work goes on, and its value ends there. A thread that says something again and again ends at the first error of `send`. A value with a duty, as a commit or an answer that somebody waits for, never lives in a message alone.
- **Somebody wants it to end**: nobody can stop a thread. End what it waits for: shut the link down on both sides, signal the group, close the other end of the pipe.
- **What it waits for never answers**, as a disk that is gone: such a thread holds no lock and no place in a `Pool`. `there` of `Shell` gives it one of its own.
- **It panics**: a thread that does one piece after the other is gone for all that follow. So put `catch_unwind` around each piece on which others wait, and an end that says so, as `Pool` and `Job` do.
- What was read before a wait can be false after it, and what a thread told too. Look it up again by its key, and treat "it is gone" as a case. Who waits for a change looks again itself, as `asks`.
- For each thing that a client asks, decide whether his going ends the work or only the wait. What the log holds goes on, and its answer stands there for whoever comes back.

## 5. Bounds and limits

- An `mpsc::channel` has no bound. Count what waits in it, and name who meets the bound, as `UNREAD` in `crates/furb-daemon/src/faces.rs`.
- A wait on a process, a peer or the network has a limit, or it is an open call that a person sees by its name and can stop. The error names what it waited for and how long.
- One handle twice in one `poll`: macOS tells of it at its last place alone, so who looks at the first one waits for ever. Give each place a handle of its own.
- Try again only after a failure that time can heal, and name it: `roomy` waits for `StorageFull` and gives each other error back at once.
- Bound the tries within a span of time, never in a row: a success between two faults sets such a count to zero, and it starts for ever.
- A timer stands still while the machine sleeps. A wait for a stored moment reads the clock again at least each minute. `furb_machine::now` reads it, and all else takes `now` as a value.
- `thread::spawn` panics when the machine gives no thread. Take `aside` of `furb-machine`, which waits for one and keeps the work. That wait would hold the loop, so there `starts` of `Shell` calls it.

## 6. What two threads share

- Channels, and an `Arc` of what never changes. A lock guards one plain block with no wait and no look at a path.
- "Look again" is a `sync_channel(1)` with `try_send`, where a full one is a success. What there is to see stands with its owner.

## 7. Test it with no clock

- Hold a piece by a channel and let it go by hand, as the test of `Pool` does.
- To hold a disk still, put a fifo with no writer in the place of a file: whoever opens it waits. Open its other end before the test ends.

## Before you call it done

For each thread of the diff: who hears its end, what ends it when its event never comes, what it holds until then, and what everybody else can do meanwhile?
