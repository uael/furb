/* The types of the one protocol of the host, made from crates/host/protocol.schema.json by
 * crates/typescript/script/protocol.ts: run bun run protocol after a change of the protocol. */

/**
 * One request of a peer: an id that the reply gives back, and the verb. A verb names an act as
 * `act`, since `id` is the key of the request.
 */
export type Request = {
  id: number;
} & Request1;
export type Request1 =
  | (Hello & {
      verb: "hello";
    })
  | {
      verb: "list";
      config?: string | null;
    }
  | {
      verb: "projects";
      config?: string | null;
    }
  | {
      verb: "files";
      cwd: string;
    }
  | {
      verb: "changes";
      cwd: string;
      path?: string | null;
    }
  | {
      verb: "models";
      cwd?: string | null;
      config?: string | null;
      claude?: string | null;
    }
  | {
      verb: "cards";
    }
  | {
      verb: "history";
      life: string;
    }
  | {
      verb: "skills";
      life: string;
    }
  | {
      verb: "plays";
      life: string;
    }
  | {
      verb: "open";
      life: string;
      cwd?: string | null;
      actor?: string | null;
      roster?: string[] | null;
      skills?: boolean | null;
      config?: string | null;
      claude?: string | null;
      answers?: boolean;
      attach?: number | null;
    }
  | {
      verb: "attach";
      life: string;
      from: number;
    }
  | {
      verb: "detach";
      life: string;
    }
  | {
      verb: "pin";
      life: string;
      holder: string;
    }
  | {
      verb: "unpin";
      life: string;
      holder: string;
    }
  | {
      verb: "end";
      life: string;
      cancel?: boolean;
    }
  | {
      verb: "delete";
      life: string;
    }
  | {
      verb: "presence";
      life: string;
    }
  | {
      verb: "writes";
      life: string;
      draft?: Draft | null;
    }
  | {
      verb: "get";
      life: string;
      act: string;
    }
  | {
      verb: "peek";
      life: string;
      act: string;
    }
  | {
      verb: "ended";
      life: string;
      act: string;
    }
  | {
      verb: "transcript";
      life: string;
      on?: string | null;
      of?: string | null;
    }
  | {
      verb: "turns";
      life: string;
      on?: string | null;
    }
  | {
      verb: "program";
      life: string;
      on?: string | null;
    }
  | {
      verb: "standing";
      life: string;
    }
  | {
      verb: "filled";
      life: string;
      act: string;
    }
  | {
      verb: "cwd";
      life: string;
      on?: string | null;
    }
  | {
      verb: "inspect";
      life: string;
      name: string;
      on?: string | null;
    }
  | {
      verb: "pending";
      life: string;
    }
  | {
      verb: "prompt";
      life: string;
      shape: string;
      message: string;
      to?: string | null;
      on?: string | null;
    }
  | {
      verb: "answer";
      life: string;
      act: string;
      line: string;
    }
  | {
      verb: "pause";
      life: string;
      act: string;
      why?: string | null;
    }
  | {
      verb: "wake";
      life: string;
      act: string;
    }
  | {
      verb: "cancel";
      life: string;
      act: string;
      why?: string | null;
    }
  | {
      verb: "run";
      life: string;
      word: string;
      on?: string | null;
    }
  | {
      verb: "close";
      life: string;
      act: string;
      value: string;
    }
  | {
      verb: "fact";
      life: string;
      kind: string;
      about: string;
      words: string[];
    }
  | {
      verb: "names";
      life: string;
      on?: string | null;
    }
  | {
      verb: "roster";
      life: string;
      roster: string[];
    }
  | {
      verb: "config";
      life: string;
      config: Config;
    }
  | {
      verb: "picture";
      life: string;
      source: string;
    }
  | {
      verb: "image";
      life: string;
      name: string;
      data: string;
    }
  | {
      verb: "sign_in";
      provider?: Login & string;
      cwd?: string | null;
      device?: boolean;
    }
  | {
      verb: "cancel_sign_in";
      provider?: Login & string;
    }
  | {
      verb: "seen";
      life: string;
      about: string;
    }
  | {
      verb: "resolve";
      life: string;
      thread: string;
    }
  | {
      verb: "revert";
      life: string;
      writes: string[];
      on?: string | null;
    }
  | {
      verb: "queue";
      life: string;
      entry: string;
      shape: string;
      message: string;
      on?: string | null;
    }
  | {
      verb: "unqueue";
      life: string;
      entry: string;
    }
  | {
      verb: "queued";
      life: string;
      on?: string | null;
    }
  | {
      verb: "desk";
      life: string;
      notices?: string[];
    }
  | {
      verb: "threads";
      life: string;
      on?: string | null;
      at?: number | null;
      read?: number | null;
    }
  | {
      verb: "rail";
      life: string;
      hidden?: string[];
      at?: number | null;
    }
  | {
      verb: "ladder";
      life: string;
      on?: string | null;
      at?: number | null;
      opened?: string[];
      owed?: string[];
      taken?: string[] | null;
      shown?: Shown | null;
    }
  | {
      verb: "as_of";
      life: string;
      at: number;
    }
  | {
      verb: "thread";
      life: string;
      thread: string;
      before?: number | null;
      limit: number;
      at?: number | null;
    }
  | {
      verb: "moments";
      life: string;
      /**
       * The chain whose acts give the moments, or the thread whose page shows the acts that give
       * them; none gives those of the whole life.
       */
      on?: string | null;
    }
  | {
      verb: "tracks";
      life: string;
    }
  | {
      verb: "answered";
      life: string;
      ask: number;
      turn?: unknown;
      why?: string | null;
      failure?: Failure | null;
    }
  | {
      verb: "wrote";
      life: string;
      ask: number;
      text: string;
      thinking: string;
      bill?: Bill | null;
    }
  | {
      verb: "handover";
      /**
       * The Monty of the new build, as a record names it: each life of a daemon on another one
       * first crosses to it. None from a build that names none.
       */
      monty?: string | null;
    }
  | {
      verb: "view.mount";
      viewer: string;
      life: string;
      slot: Slot;
      skill: string;
    }
  | {
      verb: "view.tree";
      viewer: string;
      slot: Slot;
      version: number;
      tree: Node;
    }
  | {
      verb: "view.event";
      viewer: string;
      node: string;
      kind: Gesture;
      value?: string | null;
    }
  | {
      verb: "view.effect";
      viewer: string;
      effect: Effect;
    }
  | {
      verb: "view.dispose";
      viewer: string;
    }
  | {
      verb: "accounts";
      cwd?: string | null;
      config?: string | null;
    };
/**
 * What a peer is: a window of an operator, the process of a skill, or the daemon of a new build,
 * which asks the handover.
 */
export type Kind = "window" | "skill" | "daemon";
/**
 * What a peer may do: read a life, or read and write it. Write holds each right of read.
 */
export type Role = "read" | "write";
/**
 * What a peer asks of the configs of a life, which the World writes, so no window writes a disk.
 */
export type Config =
  | {
      action: "get";
    }
  | {
      action: "set";
      key: string[];
      value?: unknown;
      layer?: Layer | null;
    };
/**
 * A layer of the configs, from the one that wins least to the one that wins most.
 */
export type Layer = "user" | "project" | "local";
/**
 * A provider whose models need a sign-in that its machine keeps for its user, outside each
 * project. A peer that names none asks codex, as each peer did before `openrouter` came.
 */
export type Login = "codex" | "openrouter";
/**
 * The kind of a failure of a request of a model, which says what the life does of it.
 */
export type Failure =
  | {
      kind: "limit";
      until?: number | null;
    }
  | {
      kind: "transient";
    }
  | {
      kind: "signed_out";
    }
  | {
      kind: "overflow";
    };
/**
 * Where a window shows a view. The dock follows the chain that it names, and the row, the detail
 * and the mark follow the chain of the act that they name. The sidebar, the footer, a screen and
 * an overlay follow the life.
 */
export type Slot =
  | {
      slot: "dock";
      on: string;
    }
  | {
      slot: "sidebar";
    }
  | {
      slot: "row";
      act: string;
    }
  | {
      slot: "detail";
      act: string;
    }
  | {
      slot: "mark";
      act: string;
    }
  | {
      slot: "footer";
    }
  | {
      slot: "screen";
    }
  | {
      slot: "overlay";
    };
/**
 * One node of a view, under an id that an event names.
 */
export type Node = {
  id: string;
} & Node1;
export type Node1 =
  | {
      node: "box";
      axis: Axis;
      gap: number;
      border: boolean;
      children: Node[];
    }
  | {
      node: "text";
      runs: Run[];
    }
  | {
      node: "list";
      items: Node[];
    }
  | {
      node: "table";
      header: string[];
      rows: Node[][];
    }
  | {
      node: "input";
      value: string;
      hint?: string | null;
      /**
       * A node that acts is inert in the window of a peer that only reads: it draws and takes no
       * gesture.
       */
      inert?: boolean;
    }
  | {
      node: "button";
      label: string;
      inert?: boolean;
    }
  | {
      node: "hold";
      label: string;
      inert?: boolean;
    }
  | {
      node: "command";
      name: string;
      says: string;
      inert?: boolean;
    }
  | {
      node: "progress";
      done?: number | null;
    }
  | {
      node: "code";
      text: string;
      language?: string | null;
    }
  | {
      node: "diff";
      text: string;
    }
  | {
      node: "markdown";
      text: string;
    };
/**
 * The way a box lays out its children.
 */
export type Axis = "row" | "column";
/**
 * The tone of a run, which each window gives its own color.
 */
export type Tone = "text" | "muted" | "faint" | "accent" | "success" | "warning" | "danger";
/**
 * What a person does to a node. A [`Shape::Hold`] takes `hold` when he holds the space bar,
 * `release` when he lets it go, and `cancel` when he presses Escape while he holds it.
 */
export type Gesture = "press" | "change" | "submit" | "hold" | "release" | "cancel";
/**
 * What a skill asks of a window.
 */
export type Effect =
  | {
      effect: "open";
      url: string;
    }
  | {
      effect: "draft";
      text: string;
    }
  | {
      effect: "notice";
      text: string;
    }
  | {
      effect: "spoken";
      text: string;
      done: boolean;
    }
  | {
      effect: "level";
      level: number;
    };
/**
 * What the daemon says to a peer.
 */
export type Frame =
  | {
      frame: "reply";
      id: number;
      answer: Answer;
    }
  | {
      frame: "refused";
      id?: number | null;
      error: ProtocolError;
      why: string;
    }
  | {
      frame: "event";
      life: string;
      seq: number;
      event: Event;
    }
  | {
      frame: "presence";
      life: string;
      operators: Present[];
    }
  | {
      frame: "granted";
      role: Role;
    }
  | {
      frame: "cards";
      life: string;
      changed: Card[];
      gone: string[];
    }
  | {
      frame: "indexing";
      life: string;
      done: number;
      of: number;
    }
  | {
      frame: "thread";
      life: string;
      thread: string;
      page: Page;
    }
  | {
      frame: "opening";
      life: string;
      stage: Stage;
      done: number;
      of: number;
    }
  | {
      frame: "stalled";
      life: string;
      acts: Open[];
      notice: string;
    }
  | {
      frame: "sign_in";
      provider?: Login & string;
      state: string;
      url?: string | null;
      code?: string | null;
      message?: string | null;
    }
  | {
      frame: "ask";
      life: string;
      ask: number;
      request: unknown;
    }
  | {
      frame: "unasked";
      life: string;
      ask: number;
    }
  | {
      frame: "served";
      life: string;
      skills: string[];
    }
  | {
      frame: "view.mount";
      viewer: string;
      life: string;
      slot: Slot;
      skill: string;
    }
  | {
      frame: "view.tree";
      viewer: string;
      slot: Slot;
      version: number;
      tree: Node;
    }
  | {
      frame: "view.event";
      viewer: string;
      node: string;
      kind: Gesture;
      value?: string | null;
    }
  | {
      frame: "view.effect";
      viewer: string;
      effect: Effect;
    }
  | {
      frame: "view.dispose";
      viewer: string;
    };
/**
 * What a verb comes to.
 */
export type Answer =
  | {
      answer: "done";
    }
  | {
      answer: "welcome";
      data: {
        protocol: number;
        peer: Peer;
        machine: string;
        build: string;
        /**
         * The size and the time of the last write of the program of the daemon when it started, so a
         * window of the machine knows whether a new build of furb replaced it since. None from a
         * life, and from a daemon that could not read its program.
         */
        program?: string | null;
        capabilities?: string[];
        folders?: Folders | null;
        home?: string | null;
      };
    }
  | {
      answer: "lives";
      data: Listed[];
    }
  | {
      answer: "projects";
      data: Project[];
    }
  | {
      answer: "models";
      data: Model[];
    }
  | {
      answer: "files";
      data: Files;
    }
  | {
      answer: "changes";
      data: Changes;
    }
  | {
      answer: "cards";
      data: Card[];
    }
  | {
      answer: "history";
      data: Sent[];
    }
  | {
      answer: "skills";
      data: Skill[];
    }
  | {
      answer: "act";
      data: string;
    }
  | {
      answer: "value";
      data: unknown;
    }
  | {
      answer: "values";
      data: unknown[];
    }
  | {
      answer: "inspected";
      data: {
        kind: string;
        repr: string;
        value: unknown;
      };
    }
  | {
      answer: "presence";
      data: Present[];
    }
  | {
      answer: "handed";
      data: Handed[];
    }
  | {
      answer: "desk";
      data: Desk;
    }
  | {
      answer: "threads";
      data: Threads;
    }
  | {
      answer: "rail";
      data: ThreadNode[];
    }
  | {
      answer: "ladder";
      data: Rung[];
    }
  | {
      answer: "acts";
      data: Act[];
    }
  | {
      answer: "moments";
      data: number[];
    }
  | {
      answer: "tracks";
      data: ChainTrack[];
    }
  | {
      answer: "page";
      data: Page;
    }
  | {
      answer: "accounts";
      data: Account[];
    };
/**
 * How a file differs from the last commit.
 */
export type Change = ("added" | "modified" | "deleted" | "renamed") | "untracked";
/**
 * How the thread of a card stands. It asks one member by his login, or each operator. A pause
 * names who said it and the act or the chain that it holds, which a wake names. A thread whose
 * model closed its prompt is resolved, and one that a cancel ended is stopped. An open thread
 * waits while a timed wait of it runs with no other work, and rests while nothing of it runs, so
 * only a new fact for it, such as a message, asks its model again.
 */
export type Standing =
  | {
      is: "asks";
      of?: string | null;
    }
  | {
      is: "failed";
    }
  | {
      is: "paused";
      by: string;
      of?: string;
    }
  | {
      is: "thinks";
    }
  | {
      is: "runs";
    }
  | {
      is: "waits";
    }
  | {
      is: "delegates";
    }
  | {
      is: "stopped";
    }
  | {
      is: "rests";
    }
  | {
      is: "resolved";
    };
/**
 * The state of work: it asks the operator, it ended while the operator looked away, it failed, a
 * pause holds it, its model thinks or writes its word, a word or a command of it runs, it waits
 * for a timed wait alone, its word awaits a prompt on another chain, it ended well, a cancel ended
 * it, or it rests. The order is the order of the roll-up. Only a window says unread, since only
 * it knows what its operator saw.
 */
export type State =
  | "asks"
  | "unread"
  | "failed"
  | "paused"
  | "thinks"
  | "runs"
  | "waits"
  | "delegates"
  | "done"
  | "cancelled"
  | "idle";
/**
 * Who made the prompt of a thread: the operator, a rung of a word, or an ear.
 */
export type Origin = "operator" | "rung" | "ear";
/**
 * What a prompt of a chain is that is no conversation, which the feed of its chain draws as what
 * it is and the list of its threads leaves out.
 */
export type Aside =
  | {
      aside: "notice";
    }
  | {
      aside: "rung";
    }
  | {
      aside: "wake";
    }
  | {
      aside: "question";
      from: string;
    }
  | {
      aside: "agent";
    };
/**
 * One line of a ladder, in the order that the window draws it.
 */
export type Rung =
  | {
      type: "step";
      id: string;
      depth: number;
    }
  | {
      type: "ear";
      rungs: string[];
      depth: number;
    }
  | {
      type: "more";
      head: string;
      depth: number;
      count: number;
      of: string;
      key: string;
      heads: string[];
    };
/**
 * Who made an act, as a window names it: the operator, a member who answers as him by his login,
 * a model with its effort when its actor names one, a skill, or the engine itself.
 */
export type Maker =
  | {
      role: "operator";
    }
  | {
      role: "member";
      operator: string;
    }
  | {
      role: "model";
      model: string;
      effort?: string | null;
    }
  | {
      role: "skill";
    }
  | {
      role: "engine";
    };
/**
 * Where an act stands: asked, started by the ear that owns it, or done, with what it came to.
 */
export type Phase =
  | {
      phase: "asked";
    }
  | {
      phase: "started";
    }
  | {
      phase: "done";
      value: unknown;
    };
/**
 * How the word of a rung ran: it runs or waits for its word, it ran, or a fault or a cancel ended
 * it, each with what a person reads.
 */
export type RunState =
  | {
      run: "running";
    }
  | {
      run: "done";
    }
  | {
      run: "failed";
      reason: string;
    }
  | {
      run: "cancelled";
      reason: string;
    };
/**
 * How a line stands: it ran, or will not run; it waits to run, as a line that its model wrote
 * before its word runs, or a line under the line where a running word stands; it runs, with the
 * work that it waits for and the millisecond of the epoch at which the host saw it begin, so a
 * time of a second shows after a whole second; it asks the operator; its model is asked again
 * after a call that failed; it failed, with the reason that a person reads; or a stop ended it, at
 * the millisecond of the epoch at which the host saw the stop, which a host that opened the life
 * after it does not know.
 */
export type Mark =
  | {
      is: "ran";
    }
  | {
      is: "waits";
    }
  | {
      is: "runs";
      work: Work;
      began?: number | null;
    }
  | {
      is: "asks";
    }
  | (Retrying & {
      is: "retries";
    })
  | {
      is: "failed";
      why: string;
    }
  | {
      is: "stopped";
      at?: number | null;
    };
/**
 * What a line that runs waits for: its model that writes it, a command or a wait, or an agent.
 */
export type Work = "writes" | "command" | "agent";
/**
 * What an act that a line made came to: it works, it failed, or it is done with a value, as a
 * literal of python cut to `LITERAL` characters.
 */
export type Made =
  | {
      made: "works";
    }
  | {
      made: "failed";
    }
  | {
      made: "done";
      value: string;
    };
/**
 * What a said is. A question holds the shape that its answer takes, which `choices`, `ticks` and
 * `hint` of the view read, and what answered it once it is closed: it is open until then. A
 * resolve is the close of a message by a person, who it was, which no model answered.
 */
export type Saying =
  | ("answer" | "notice")
  | {
      question: {
        shape: string;
        answered?: Answered | null;
      };
    }
  | {
      resolved: {
        by: Maker;
      };
    };
/**
 * What a question came to: a value, as a person reads it, a refusal with its reason, or its
 * withdrawal, when a cancel ended it before anyone answered, with the reason that the cancel gave.
 */
export type Reply =
  | {
      is: "value";
      text: string;
    }
  | {
      is: "refused";
      text: string;
    }
  | {
      is: "withdrawn";
      text: string | null;
    };
/**
 * Where an anchor stands in its path.
 */
export type Where =
  | {
      kind: "line";
      line: number;
      before: boolean;
      quote: string;
    }
  | {
      kind: "folder";
    };
/**
 * A view that a word draws for the operator: a prompt to him, open, whose message is a tree of
 * elements in a slot of a window, as `{"view": 1, "slot": "footer", "tree": {...}}`, and whose
 * answer is what a person or a model did to one of its nodes, as
 * `{"node": "add", "value": "milk"}`. So the record keeps the view and each gesture, and a
 * replay draws it again.
 */
export type Viewed = {
  prompt: string;
  tree: Node;
} & Viewed1;
export type Viewed1 =
  | {
      slot: "dock";
      on: string;
    }
  | {
      slot: "sidebar";
    }
  | {
      slot: "row";
      act: string;
    }
  | {
      slot: "detail";
      act: string;
    }
  | {
      slot: "mark";
      act: string;
    }
  | {
      slot: "footer";
    }
  | {
      slot: "screen";
    }
  | {
      slot: "overlay";
    };
/**
 * Why the daemon refuses a frame of a peer. It crosses the protocol as data, beside its text.
 */
export type ProtocolError =
  | {
      error: "protocol";
      ours: number;
      theirs: number;
    }
  | {
      error: "first";
    }
  | {
      error: "again";
    }
  | {
      error: "role";
      needs: Role;
      has: Role;
    }
  | {
      error: "unread";
      why: string;
    }
  | {
      error: "large";
      bound: number;
    }
  | {
      error: "refused";
      why: string;
    }
  | {
      error: "stopped";
    }
  | {
      error: "closed";
      life: string;
    }
  | {
      error: "relative";
      life: string;
    }
  | {
      error: "unattached";
      life: string;
    }
  | {
      error: "shown";
      life: string;
    }
  | {
      error: "unpinned";
      life: string;
      holder: string;
    }
  | {
      error: "unasked";
      life: string;
      ask: number;
    }
  | {
      error: "foreign";
      life: string;
      ask: number;
    }
  | {
      error: "answerless";
      life: string;
    }
  | {
      error: "answering";
      life: string;
    }
  | {
      error: "speaker";
      needs: Kind;
      has: Kind;
    }
  | {
      error: "nameless";
    }
  | {
      error: "no_skill";
      life: string;
      skill: string;
    }
  | {
      error: "unmounted";
      viewer: string;
    }
  | {
      error: "mounted";
      viewer: string;
    };
/**
 * What a life tells its clients, in the order of its log.
 */
export type Event =
  | {
      event: "fact";
      data: unknown;
    }
  | {
      event: "act";
      data: Act;
    }
  | {
      event: "text";
      data: {
        rung: string;
        chain: string;
        text: string;
        thinking: string;
      };
    }
  | {
      event: "retried";
      data: {
        rung: string;
        chain: string;
        retry: Retrying;
      };
    }
  | {
      event: "queued";
      data: {
        chain: string;
        waiting: FollowUp[];
      };
    }
  | {
      event: "notice";
      data: string;
    }
  | {
      event: "changed";
      data: string;
    }
  | {
      event: "reborn";
      data: string | null;
    }
  | {
      event: "ended";
      data: string | null;
    };
/**
 * A stage of the open of a life, in the order that an open passes them. An open skips a stage that
 * it has no work for, and a stage never comes again in one open. Each stage counts its work in a
 * unit of its own, and a stage that counts nothing tells 0 of 0.
 */
export type Stage = "recall" | "find" | "cross" | "models" | "read" | "seed" | "boot" | "log";

/**
 * Both ways of the protocol, which its schema holds.
 */
export interface Protocol {
  request: Request;
  frame: Frame;
}
/**
 * The first frame of a peer: the protocol that it speaks, its kind, its name, which is the name
 * of a skill, or for a daemon that asks the handover the record of the life that asked its
 * build, and the role that it asks. The daemon gives the peer the lesser of that role and the
 * role that its transport proved, so a peer asks `read` to be a reader on any transport. With no
 * role, the peer has the role that its transport proved.
 */
export interface Hello {
  protocol: number;
  kind: Kind;
  name?: string | null;
  role?: Role | null;
}
/**
 * Where a person writes a draft: in a thread, or for a new thread when it names none.
 */
export interface Draft {
  on?: string | null;
}
/**
 * How many of the last prompts of a thread, and of the last rungs of each ladder, show.
 */
export interface Shown {
  prompts: number;
  rungs: number;
}
/**
 * What a request of a model read and wrote so far, and who pays it.
 */
export interface Bill {
  /**
   * The usage in the form of the one of a turn: the tokens that the request read, the cache among
   * them, those that it wrote, those read from and written to the cache, and its dollars at list
   * price.
   *
   * @minItems 5
   * @maxItems 5
   */
  usage: [number, number, number, number, number];
  /**
   * The account that serves the request, by its name and never by its token.
   */
  account?: string | null;
  /**
   * Whether a subscription pays the request, so its dollars bill no one.
   */
  subscription?: boolean;
}
/**
 * A run of a text, in a tone.
 */
export interface Run {
  text: string;
  tone?: Tone & string;
}
/**
 * A peer as the daemon knows it after its hello: its operator, the login that its transport
 * proved, its role, its kind, and the name of a skill. No window is named apart from its
 * operator, so two windows of one operator are one operator.
 */
export interface Peer {
  operator: string;
  role: Role;
  kind: Kind;
  name?: string | null;
}
/**
 * The folders of a life that a kit reads: the folder of its project, the config folder of its
 * user, and the folder of its images, which a kit writes an image to as a turn names it.
 */
export interface Folders {
  project: string;
  config: string;
  images?: string | null;
}
/**
 * A record of the machine: the main checkout of the project whose sessions hold it, when the
 * list names one, else the checkout whose `.furb/sessions` holds a record that a life holds,
 * the second of the epoch of the last write of the record, when the disk holds it,
 * whether a life of the daemon holds it now, whether that life lives and does not
 * end, whether a window holds that life, and the name of its session while a life holds it: the
 * one that the operator said last on the root, which wins, else the one that the skill naming
 * gave. An empty name takes the default name again.
 */
export interface Listed {
  life: string;
  project?: string | null;
  used?: number | null;
  held: boolean;
  open: boolean;
  /**
   * Whether a window of any connection holds the life now: a pin holds it with no window.
   */
  watched?: boolean;
  /**
   * The holder of each pin of the life, so a life that only a pin holds stands in the background,
   * and a life with no holder, which ends at its grace, does not.
   */
  pins?: string[];
  name?: string | null;
}
/**
 * A project of the machine: its main checkout, the count of the records of its sessions, the
 * second of the epoch of the last write of one of them, and whether the folder holds instead the
 * sessions that stand in no project, each in a folder of its own that a window names in it.
 */
export interface Project {
  folder: string;
  sessions: number;
  used?: number | null;
  detached?: boolean;
}
/**
 * A model that the catalog of a machine offers: the name that a stand takes, the levels of effort
 * that it takes, the level that a life takes when its actor names none, the tokens of its window,
 * and whether it sees images.
 */
export interface Model {
  name: string;
  efforts: string[];
  effort?: string | null;
  window: number;
  images: boolean;
}
/**
 * The files of a folder: the path of each from the folder, in the order of a walk by name, and
 * whether more files stand there than the daemon gives.
 */
export interface Files {
  paths: string[];
  more: boolean;
}
/**
 * The changes of a checkout of git against its last commit: its branch, none when its head names
 * no branch, each file that differs, and the diff of the file that the peer named, as git writes
 * a unified diff, a file that git does not track yet added whole. With no file named, also the
 * lines that it adds and removes against the base of its branch, and the pull request of its
 * branch, as gh gives it.
 */
export interface Changes {
  branch?: string | null;
  files: Changed[];
  diff?: string | null;
  base?: Lines | null;
  pull?: Pull | null;
}
/**
 * A file of a checkout that differs from the last commit: its path from the top of the checkout,
 * the lines that it adds and removes, and how it differs.
 */
export interface Changed {
  path: string;
  added: number;
  removed: number;
  state: Change;
}
/**
 * The lines that a checkout adds and removes against the point where its branch leaves the
 * default branch of its remote, its tree included.
 */
export interface Lines {
  added: number;
  removed: number;
}
/**
 * The pull request of the branch of a checkout: its number, its title, its address, the lines
 * that it adds and removes, and how many of its checks fail, wait and pass.
 */
export interface Pull {
  number: number;
  title: string;
  url: string;
  added: number;
  removed: number;
  failing: number;
  pending: number;
  passing: number;
}
/**
 * A card of the machine: one thread that an operator started, in the record of its session. It
 * holds the name of the session when it has one, the main checkout of the project whose sessions
 * hold the record, when the list of the machine names one, else the checkout whose
 * `.furb/sessions` holds a record that a life holds, whether a life holds the record now,
 * each operator whose window holds that life, and the second of the epoch since which the thread
 * stands as it does. A record that has no index of its threads yet gives no card until
 * the daemon made its index.
 */
export interface Card {
  life: string;
  session?: string | null;
  project?: string | null;
  /**
   * Why no life of the machine opens the record of the card, whose thread then only reads.
   */
  refused?: string | null;
  held: boolean;
  viewers: string[];
  /**
   * The holder of each pin of the life, as `list` gives it.
   */
  pins: string[];
  since: number;
  prompt: string;
  title: string;
  standing: Standing;
  model?: string | null;
  agents?: number;
  readers?: string[];
  /**
   * Each act that the work of the thread awaits, in the order that its words made them: the acts
   * that each of its words that runs made and that are not done, but a chain.
   */
  awaits?: Awaited[];
}
/**
 * An act that the work of a thread awaits: its name, what it is as a person reads it, and the
 * millisecond of the epoch at which the host saw it begin. A host that opened the life after the
 * act began saw it begin at that open, and a fold of a record with no life knows no time.
 */
export interface Awaited {
  act: string;
  what: string;
  began?: number | null;
}
/**
 * What an operator sent to a life: a message, or a word of Python, with the site that sent it,
 * `operator` or `operator/<login>`.
 */
export interface Sent {
  by: string;
  text: string;
  python?: boolean;
}
/**
 * A skill of a life: its name, and what it is for. A skill that the root of a life was told of,
 * by the last read of `skills://` there, says no more. A skill that the life finds on its root now
 * says too whether it plays in the life now, whether the configs turn it on for the next life,
 * whether it plays by default, the value of its name in `skills` of a config that turns it on,
 * and where it comes from, `furb` for one that furb carries and else its folder. That value is
 * `true` for an official skill that no config gives by a path, the path of its folder for another
 * with code, and null for a skill with no code, which is prose that a chain reads and plays no
 * word. A skill that the configs turn off plays on until its life ends.
 */
export interface Skill {
  name: string;
  description: string;
  plays?: boolean;
  on?: boolean;
  default?: boolean;
  turned_by?: {
    [k: string]: unknown;
  };
  from?: string;
}
/**
 * An operator whose window holds a life now: the operator, the greatest role of his windows,
 * the draft that he writes, when one of his windows writes one, and how many of his windows hold
 * the life, so a window knows whether it is the last view of the life.
 */
export interface Present {
  operator: string;
  role: Role;
  writes?: Draft | null;
  windows?: number;
}
/**
 * A life that a daemon gave at its handover: its record, its folder, and the holder of each pin.
 */
export interface Handed {
  life: string;
  cwd: string;
  pins: string[];
}
/**
 * What waits for the operator in a life: each ask, the oldest first, and how many of them are
 * questions and notices.
 */
export interface Desk {
  asks: Ask[];
  questions: number;
  notices: number;
}
/**
 * A prompt to the operator that waits for him. A question waits for an answer of its shape. A
 * notice is a prompt of None, which the console closed as it took it, and which waits only until
 * the operator dismisses it.
 */
export interface Ask {
  id: string;
  /**
   * The chain that the prompt stands in.
   */
  chain: string;
  /**
   * Who made the prompt: a rung, an ear, or the operator.
   */
  by: string;
  shape: string;
  message: string;
  notice: boolean;
  /**
   * The lines that answer a choice, one for each value that the shape allows.
   */
  choices: string[];
  /**
   * The values of a list of a Literal, which the operator ticks.
   */
  ticks: Tick[];
  /**
   * What the line of the operator is, in words, when its shape is more than text or a choice.
   */
  hint: string;
  began: number;
}
/**
 * A value of a list of a Literal: as the operator reads it, and as the line of the list writes it.
 */
export interface Tick {
  shown: string;
  json: string;
}
/**
 * The threads of one chain as a window draws them: the tree of its threads, its asides, the runs
 * of its notes, what the tree says to the operator, and the state of the chain.
 */
export interface Threads {
  threads: ThreadNode[];
  asides: ChainAside[];
  notes: NoteRun[];
  attention: Attention;
  state: State;
}
/**
 * A thread with the threads that its ladder made, its agents. Its state is its own, or asks while
 * a question waits in an agent under it: a failure or an unread in an agent does not roll up.
 */
export interface ThreadNode {
  thread: ChainThread;
  agents: ThreadNode[];
  state: State;
}
/**
 * One thread of a chain: its prompt, its name, its messages, the prompts to the operator that it
 * made and the questions of them that wait, and its state. A thread is over once its prompt
 * and each of its messages is done, and a message to a thread that is over opens it again until
 * its model closes the message.
 */
export interface ChainThread {
  prompt: string;
  /**
   * The name of the thread: the label of its chain for the first thread that no operator made on
   * a chain under the root, the name of the session for the first thread of the operator on the
   * root, and else the first line of its message that is not empty, with each image that it names
   * as its name after [`PICTURE`].
   */
  title: string;
  messages: string[];
  asked: string[];
  asks: string[];
  state: State;
  over: boolean;
  origin: Origin;
  /**
   * Whether the operator started it, himself or by a word of his own.
   */
  yours: boolean;
}
/**
 * A prompt of a chain that is no thread, with what it is and the prompts on it, in order.
 */
export interface ChainAside {
  prompt: string;
  aside: Aside;
  messages: string[];
}
/**
 * A run of notes: the asides of a chain that are no question and follow one another in its feed
 * with no card of another kind between them, which a window draws as one block. `unread` counts
 * the notes that began or ended after the place up to which the operator read the chain.
 */
export interface NoteRun {
  prompts: string[];
  count: number;
  unread: number;
}
/**
 * What a tree of threads says to the operator, counted by thread.
 */
export interface Attention {
  asks: number;
  failed: number;
  paused: number;
  unread: number;
}
/**
 * One act of a life with its meaning, as it stands after the last fact about it.
 */
export interface Act {
  kind: string;
  id: string;
  by: string;
  /**
   * Who made the act: for a rung that waits for the word of an actor, that actor; for any
   * other act, the role of the act or the person that made it.
   */
  maker?: Maker;
  /**
   * What the act is on: a chain, or the prompt of a thread for a prompt on a thread.
   */
  on: string;
  /**
   * The chain that the act stands in.
   */
  chain: string;
  /**
   * The words of the act after its kind, its name, its maker and what it is on.
   */
  words: unknown[];
  phase: Phase;
  /**
   * Whether the console of the operator took the act: a question to him, or a notice.
   */
  operator: boolean;
  /**
   * The pause that holds the act while it lives.
   */
  pause?: Pause | null;
  /**
   * How the word of a rung ran, for a rung alone.
   */
  run?: RunState | null;
  /**
   * The word of a rung, once its chain took it to run or to refuse.
   */
  word?: string | null;
  /**
   * Whether a reply of a rung runs, while its model writes its word. A rung with no word and no
   * reply that runs waits for its turn.
   */
  asking?: boolean;
  /**
   * The messages of the operator that a chain with a source took from it, in their order: each
   * prompt of the operator that the prefix of the chain carries, with the id it has on the source.
   */
  taken?: string[];
  /**
   * How many facts the life had said when the act was made, which is its place in time.
   */
  began: number;
  /**
   * How many facts the life had said when the act was done.
   */
  ended?: number | null;
  /**
   * What the models cost: the answers that wrote the word of a rung, or each answer on a chain.
   */
  spend?: Spend | null;
  /**
   * Who closed or cancelled the act, as a window names who made an act, once a close or a cancel
   * of it was said.
   */
  closer?: Maker | null;
  /**
   * The state of the act, or of the work of a chain for a chain.
   */
  state: State;
}
/**
 * A pause, as its fact holds it: the act or the chain that it names, which a wake names to end it,
 * who said it, and the cause that it gave.
 */
export interface Pause {
  of?: string;
  by: string;
  why?: unknown;
}
/**
 * What the answers of models cost: their dollars, how many they are, and the actor of the last
 * and what it read.
 */
export interface Spend {
  dollars: number;
  /**
   * The part of the dollars that a subscription paid, so no one bills it.
   */
  unbilled?: number;
  answers: number;
  actor?: string | null;
  /**
   * The account of the last answer, none when that answer named none.
   */
  account?: string | null;
  /**
   * What the last answer that told its usage read.
   */
  read?: Read | null;
}
/**
 * What an answer of a model read: the tokens of its whole prompt, and of them those that it read
 * from the cache and those that it wrote to it.
 */
export interface Read {
  tokens: number;
  cached: number;
  written: number;
}
/**
 * A chain of a life in time: its name, its label, the chain whose word made it, none for the
 * root, the state of its work now, each moment at which an act of it began or ended, and each
 * thread that it holds with the moment that thread began, in order.
 */
export interface ChainTrack {
  chain: string;
  label: string;
  parent?: string | null;
  state: State;
  moments: number[];
  threads: Began[];
}
/**
 * A thread of a chain: its prompt, the moment it began, the chain whose word asked it, none when
 * the operator or the chain itself asked it, the moment its prompt ended, none while it lives,
 * and the first line of its message, so a window draws a prompt between two chains as a link.
 */
export interface Began {
  prompt: string;
  at: number;
  by?: string | null;
  ended?: number | null;
  says?: string;
}
/**
 * Some exchanges of a thread, the oldest first, with how many exchanges stand before them, the
 * agents of the whole thread, in the order the thread made them, the context of its chain, and,
 * for a sub thread, which no list holds, the thread itself as the thread that it is on holds it.
 */
export interface Page {
  exchanges: Exchange[];
  above: number;
  agents: Agent[];
  context?: Context | null;
  sub?: Agent | null;
  /**
   * The folder of the chain of the thread, where its next word runs: the last that a cd of the
   * chain came to, a cd of its setup first.
   */
  folder?: string | null;
  /**
   * The views of the session that stand open, in the order that their words drew them.
   */
  views?: Viewed[];
}
/**
 * One message of a thread with all that answers it: its place in the thread, 0 for the prompt of
 * the thread, the act of the message, the moment that it was said, who said it and its text,
 * whether it is a word of Python that an operator ran on the thread, whose block holds its code
 * and which has no text, whether the message still runs, the block of code that answers it once a
 * model answers, and what the answer says to the operator, in the order it was said but a
 * question that waits for him, which stands last. A message that the operator said on a thread
 * that works is done at once, since its model reads it at its next step, so only one that asks
 * still runs. A message is the prompt of the thread, what an operator said on it, or a word that
 * he ran on it, and what answers it is what came after it and before the next message. A rung
 * that a later message finds at work stands under that message.
 */
export interface Exchange {
  at: number;
  message: string;
  said_at?: number;
  by: Maker;
  text: string;
  python?: boolean;
  runs?: boolean;
  block?: Block | null;
  said: Said[];
}
/**
 * The code of one answer: the model that wrote its last word, each line of its words, whether more
 * comes since the answer works, and the thought of its model.
 */
export interface Block {
  maker: Maker;
  lines: Line[];
  more: boolean;
  thought?: Thought | null;
}
/**
 * One line of a block: its number in the thread, its text, in which each quote stands as the
 * binding that it makes and a string of many lines as one line with its escapes, its mark, what
 * the last command that it awaited wrote, what each act that it made came to but a chain, in
 * the order it made them: one for each pass of a loop, the last of which is the value that it
 * bound, what each write of a file that it made changed, in the same order, the name of each act
 * that the line awaits while it runs: the act that it made last, or each act that its wait names,
 * and the text by which each value that its acts came to names an image, `![name](uri)`, as a
 * read of an image file gives it.
 */
export interface Line {
  number: number;
  text: string;
  mark: Mark;
  output?: Output | null;
  made?: Made[];
  writes?: Written[];
  awaits?: string[];
  pictures?: string[];
}
/**
 * A call of a model that failed for a cause that passes, so its provider asks the model again:
 * the attempt that comes, the most attempts of the call, the seconds that the provider waits
 * before that attempt and the second of the epoch at which it comes, and why the attempt before
 * it failed. What the model wrote before is void.
 */
export interface Retrying {
  attempt: number;
  most: number;
  wait: number;
  at: number;
  why: string;
}
/**
 * What a command that a line awaited wrote, as it writes it and once it ended: its last lines,
 * those of its stdout then those of its stderr, each as a terminal shows it, how many lines came
 * before them, and the seconds that it took once it ended, counted from milliseconds, which a
 * host that opened the life after the command began does not know.
 */
export interface Output {
  tail: string[];
  more: number;
  took?: number | null;
  /**
   * The name of each command whose lines these are, in the order that the line made them, from
   * which a window asks what each wrote whole.
   */
  acts?: string[];
}
/**
 * What a write of a file that a line made changed: the name of its act, the path of the file, the
 * lines that it added and removed against the text of the path that the life knew before it, from
 * a read or a write of the path, and the first `DIFF` lines of their diff, as git writes a unified
 * diff with one line around each change but the header of its first hunk, with the count of the
 * lines past them. A write of a path that the life did not know before counts each of its lines as
 * added, and is not `known`, since the life does not know what stood there.
 */
export interface Written {
  act: string;
  path: string;
  added: number;
  removed: number;
  known: boolean;
  diff: string[];
  more: number;
}
/**
 * What a model thought before it wrote: the millisecond of the epoch at which it began to think,
 * as the host saw it begin, and in how many seconds it thought, which is none while it thinks.
 */
export interface Thought {
  text: string;
  began: number;
  took?: number | null;
}
/**
 * What an answer says to the operator: the value of the close of its message, a notice, a
 * question, or the resolve of its message by a person, with its act, its text and the number of
 * the line of the block that it stands under: the last line of the statement that said it, or of
 * its word when no line of it is known, and 0 before the first line. A question that waits for
 * the operator names no line, since it stands last.
 */
export interface Said {
  act: string;
  kind: Saying;
  text: string;
  under?: number | null;
}
/**
 * What closed a question: who closed it, and what it came to.
 */
export interface Answered {
  by: Maker;
  reply: Reply;
}
/**
 * An agent of a thread: a thread under it, which a word of the thread started on another chain,
 * or a sub thread, a prompt on it whose message carries an anchor. It holds its card, the
 * millisecond of the epoch at which the host saw it begin, the seconds that it took once it
 * ended, counted from milliseconds as the time of a thought, the anchor of a sub thread, and the
 * line of its last word
 * where it stands: the line that runs or asks, else the last one, and the number in the thread
 * of the line of the word that made it, none when no line of a word of the thread made it, and
 * the last line of the thought of its model while it thinks and writes no word yet. A host that
 * opened the life after the agent began saw it begin at that open.
 */
export interface Agent {
  prompt: string;
  title: string;
  standing: Standing;
  model?: string | null;
  agents?: number;
  readers?: string[];
  /**
   * Each act that the work of the thread awaits, in the order that its words made them: the acts
   * that each of its words that runs made and that are not done, but a chain.
   */
  awaits?: Awaited[];
  began?: number | null;
  took?: number | null;
  line?: Line | null;
  at?: number | null;
  thought?: string | null;
  anchor?: Anchor | null;
}
/**
 * A place that a message is about: its path, and where it stands in it.
 */
export interface Anchor {
  path: string;
  at: Where;
}
/**
 * The context of a chain at its last answer: what that answer read, none while no answer read the
 * chain that it stands as now, as after a compaction, the window that the roster of the standing
 * offers the actor of its last answer, none when the roster holds no such actor, and the dollars
 * of each answer on the chain and on each chain that it jumped from, each at the list price of its
 * model, so a compaction keeps what the thread cost, with the part that no one bills, and whether
 * a compaction of the chain runs: a choice of the kit compaction or a jump that is not done.
 */
export interface Context {
  read?: Read | null;
  window?: number | null;
  dollars: number;
  /**
   * The part of the dollars that a subscription paid, so no one bills it.
   */
  unbilled?: number;
  compacting?: boolean;
}
/**
 * An account of the claude command line, as its machine last heard of it: its name, what it used
 * of each window of its plan that has not reset, none while claude told nothing of it, and the
 * second of the epoch until which it serves no turn, since it reached a limit.
 */
export interface Account {
  name: string;
  windows: Used[];
  until?: number | null;
}
/**
 * What an account used of one window of its plan: the name of the window, as `five_hour`, the
 * hundredths used, and the second of the epoch when the window resets.
 */
export interface Used {
  window: string;
  percent: number;
  resets?: number | null;
}
/**
 * One follow-up that waits on a chain: its entry, which the window that queued it chose, the
 * thread that it goes to as a message, none for a new thread of the chain, the shape that its
 * prompt wants, its message, and why its send failed, when it did. A follow-up that failed holds
 * the queue of its chain until the operator takes it out.
 */
export interface FollowUp {
  entry: string;
  chain: string;
  thread?: string | null;
  shape: string;
  message: string;
  failed?: string | null;
}
/**
 * An act that stays open in a life that stalled: its name, its kind, and the chain that it stands
 * in.
 */
export interface Open {
  act: string;
  kind: string;
  chain: string;
}

export type Mount = Omit<Extract<Request1, { verb: "view.mount" }>, "verb">;
export type Tree = Omit<Extract<Request1, { verb: "view.tree" }>, "verb">;
export type ViewEvent = Omit<Extract<Request1, { verb: "view.event" }>, "verb">;
export type ViewEffect = Omit<Extract<Request1, { verb: "view.effect" }>, "verb">;
export type Dispose = Omit<Extract<Request1, { verb: "view.dispose" }>, "verb">;

export const PROTOCOL = 91;
