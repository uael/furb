# Drive furb from a script, from CI or from another agent

Everything that the window does goes through a session, and a shell reaches it too.

## From a shell

```sh
furb begin review                                          # a session of this folder with that name, and no window
git diff | furb ask review "Reply with only the worst problem." -
furb ask review "Which test is the slowest?" --type "list[str]"
furb say review "Look at the failing build when you are done"
furb run review "stop()"                                   # a program in it with no model between: this one stops all that goes on there
furb end review
```

`furb ask` waits for the answer and prints it alone, `furb say` returns once the session has the words, and `-` stands for stdin. The exit code is 0 when it was done. Otherwise stderr says why. A person who opens that session in the window sees each word.

`furb sessions --json` lists the sessions of this machine, and `furb log review --json` the last 200 rows of one, each in a line, or more by `--last 5000`. `furb --help` has the rest.

## From Python, TypeScript or Rust

Copy one file beside yours: [furb.py](../clients/furb.py), [furb.ts](../clients/furb.ts) or [furb.rs](../clients/furb.rs). It runs the `furb` of your `PATH`, and it needs nothing else, but for `serde` and `serde_json` in Rust. Your program keeps its own license.

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)

news = session.watch()  # all that happens from here on
session.say("Make the first one faster, and say when it is done")
for row in news:
    if row.get("kind") == "say":
        print(row["words"][2])
        break
session.stop()
```

```ts
import { Session } from "./furb.ts";

const session = await Session.of(); // the last one of this folder, or a new one
for (const test of await session.ask<string[]>("Which tests take over a second?", "list[str]")) console.log(test);

const news = await session.watch(); // all that happens from here on
await session.say("Make the first one faster, and say when it is done");
for await (const row of news) {
  if (row.kind === "say") {
    console.log(row.words[2]);
    break;
  }
}
await session.stop();
```

```rust
mod furb;
use furb::Session;

fn main() -> std::io::Result<()> {
  let session = Session::of(".")?; // the last one of this folder, or a new one
  for test in session.ask::<Vec<String>>("Which tests take over a second?", "list[str]", None)? {
    println!("{test}");
  }
  let news = session.watch(0)?; // all that happens from here on
  session.say("Make the first one faster, and say when it is done", None)?;
  for row in news {
    let row = row?;
    if row["kind"] == "say" {
      println!("{}", row["words"][2].as_str().unwrap_or_default());
      break;
    }
  }
  session.stop()
}
```

- A type is named in the words of Python, such as `bool`, `list[str]` or `{"ok": bool, "why": str}`.
- Give an ask or a say a key when your program can be cut and run again: the same key counts once and gives the same answer.
- `Session("red door")` is one by its name or id, `Session.begin()` one more in a folder, `run()` a program in it with no model between, and `sessions()` lists all.
- What furb refuses is an error with its reason, and its `printed` holds what the program of a `run()` wrote before it failed. When furb begins anew meanwhile, as after an update, the call goes on by itself.

A row says in `did` what it is: `said` with `who` and `text`, `call` with `name`, `kind` and `words`, `wrote` a part of a program, `told` what the agent reads of it, and `ended` with the `value` of a call, and with `error` for why it gave none. `fails` says whether its program hears a failure, `code` is that of a command, and `stopped` names who stopped it. `words` of a `say` are for whom it is, what it is about, and the text. Kits bring kinds of their own.

In another language, start `furb link`: it takes one line of JSON for each thing that you want and prints one for each thing that comes. [The protocol](../crates/furb-protocol/src/lib.rs) says each of them, and the client in Python is the shortest example.

## If you are an agent

- You need no other tool than your shell. Give `furb ask` the whole task, with the paths, what counts as done, and the form of the answer.
- furb runs commands without asking. What you hand on runs with the rights of the user, so hand on nothing that you may not do yourself.
- The session knows what was said before, and so does the person who opens it.
- An answer can take minutes. Give the call a long limit, or use `furb say` and look later by `furb log`.
