/**
 * furb from TypeScript: open a session, say, ask for a typed value, read what comes, stop.
 *
 * Copy this file beside yours. It needs the program furb, and Node 22.18, Bun or Deno, which run it as it stands.
 *
 *   import { Session } from "./furb.ts";
 *   const slow = await (await Session.of()).ask<string[]>("Which tests take over a second?", "list[str]");
 */
import { spawn } from "node:child_process";
import { randomUUID } from "node:crypto";
import { once } from "node:events";
import { realpathSync } from "node:fs";
import { createInterface } from "node:readline";
import process from "node:process";

/** One thing that happened: `did` says what it is. Pass over one that you do not know. */
export type Row = { row: number; at: number; cause: number; did: string; [more: string]: any };
export type Stands = { id: string; name: string; folder: string; does: string; last: number; [more: string]: any };
type Line = { key: string; do: string; [more: string]: unknown };

/** Why furb did not do it, with what the program of a run() had `printed` before. */
export class Fault extends Error { printed = ""; }

const FURB = process.env.FURB ?? "furb";
const line = (what: string, session = "", key = "", more = {}): Line => ({ key: key || randomUUID(), in: session, by: process.env.FURB_SESSION ?? "", do: what, ...more });

/** Says a line to furb and hears all that comes. When furb begins anew meanwhile, the line is said again, and by its key it counts once. */
async function* hears(line: Line): AsyncGenerator<[string, any]> {
  while (true) {
    const furb = spawn(FURB, ["link"], { stdio: ["pipe", "pipe", "inherit"] });
    await once(furb, "spawn"); // it raises when there is no furb
    const ended = once(furb, "exit");
    furb.stdin.on("error", () => {}).write(JSON.stringify(line) + "\n");
    try {
      for await (const text of createInterface({ input: furb.stdout })) {
        const [[kind, what]] = Object.entries<any>(JSON.parse(text));
        if (["kept", "given", "refused"].includes(kind) && what.key !== line.key) continue;
        if (kind === "refused") throw Object.assign(new Fault(what.why), { printed: what.printed ?? "" });
        yield [kind, what];
      }
      const [code] = await ended;
      if (code) throw new Error("furb link ended, and said why on stderr");
    } finally {
      furb.kill();
    }
  }
}

async function told(wanted: string, line: Line): Promise<any> {
  for await (const [kind, what] of hears(line)) if (kind === wanted) return what.value;
}

/** Each open session of this machine, or of the project of a folder. */
export function sessions(folder?: string): Promise<Stands[]> {
  return told("given", line("sessions", "", "", folder ? { folder: realpathSync(folder) } : {}));
}

export class Session {
  readonly id: string;

  /** The one with this id or name, from any folder. */
  constructor(id: string) {
    this.id = id;
  }

  /** The last one of a folder, which a person can have open there too. With none there it begins. */
  static async of(folder = "."): Promise<Session> {
    const here = realpathSync(folder);
    const [last] = (await sessions(here)).filter((one) => one.folder === here).sort((a, b) => b.last - a.last);
    return last ? new Session(last.id) : Session.begin(here);
  }

  /** One more in a folder, beside those that are there. */
  static async begin(folder = ".", name = "", model = ""): Promise<Session> {
    return new Session((await told("given", line("begin", "", "", { folder: realpathSync(folder), name, model }))).id);
  }

  /** The answer, as a value of a type in the words of Python. It can take minutes. With a key it is asked once: the same key gives the same answer again. */
  ask<T = string>(text: string, type = "str", key = ""): Promise<T> {
    return told("given", line("ask", this.id, key, { text, type }));
  }

  /** Tell it something and go on. */
  say(text: string, key = ""): Promise<void> {
    return told("kept", line("say", this.id, key, { text }));
  }

  /** Run a program in it with no model between, for what that printed. */
  run(code: string, key = ""): Promise<string> {
    return told("given", line("run", this.id, key, { code }));
  }

  /** Stop all that goes on there. What was done stays. */
  async stop(): Promise<void> {
    await this.run("stop()");
  }

  /** Each row from this call on, behind the `last` ones before it. */
  async watch(last = 0): Promise<AsyncGenerator<Row>> {
    const open = line("open", this.id, "", { most: last });
    const rows = (async function* () {
      for await (const [kind, what] of hears(open)) {
        if (kind === "kept" && !("after" in open)) {
          open.after = null;
          yield what; // for watch() itself
        }
        for (const row of kind === "rows" ? what.rows : []) {
          open.after = row.row;
          yield row;
        }
      }
    })();
    await rows.next(); // from here on nothing is missed, so what you say next is heard here
    return rows;
  }
}
