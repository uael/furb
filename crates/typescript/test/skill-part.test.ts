import { expect, test } from "bun:test";
import { PassThrough } from "node:stream";
import { linked, Part } from "../src/skill.ts";

/** A double of the window of a part on two streams: it keeps each verb that the part writes, answers it with the answer
 * that `answers` gives its verb, else done, and pushes frames to the part. */
function window(answers: Record<string, object> = {}) {
  const said: Record<string, unknown>[] = [];
  const toPart = new PassThrough();
  const fromPart = new PassThrough();
  let rest = "";
  fromPart.on("data", (chunk) => {
    rest += String(chunk);
    const lines = rest.split("\n");
    rest = lines.pop() ?? "";
    for (const line of lines.filter(Boolean)) {
      const verb = JSON.parse(line) as Record<string, unknown>;
      said.push(verb);
      const answer = answers[String(verb.verb)] ?? { answer: "done" };
      toPart.write(`${JSON.stringify({ id: verb.id, frame: "reply", answer })}\n`);
    }
  });
  const push = (frame: object) => toPart.write(`${JSON.stringify(frame)}\n`);
  return { said, push, toPart, link: linked(toPart, fromPart) };
}

test("a window part serves the view that its window mounts and hears each gesture", async () => {
  const double = window();
  double.push({ frame: "view.mount", viewer: "v1", life: "", slot: { slot: "footer" }, skill: "k" });
  const part = await Part.attach(double.link);
  const heard: unknown[] = [];
  part.heard((event) => heard.push(event));
  const bar = { id: "bar", node: "hold", label: "Dictate", inert: false } as const;
  const spoken = { effect: "spoken", text: "open the", done: false } as const;
  await part.draw(bar);
  await part.effect(spoken);
  await part.draw(bar, { slot: "overlay" });
  const hold = { frame: "view.event", viewer: "v1", node: "bar", kind: "hold", value: null };
  double.push(hold);
  for (let tries = 0; !heard.length && tries < 500; tries++) await Bun.sleep(10);
  expect(double.said).toEqual([
    { id: 0, verb: "view.tree", viewer: "v1", slot: { slot: "footer" }, version: 1, tree: bar },
    { id: 1, verb: "view.effect", viewer: "v1", effect: spoken },
    { id: 2, verb: "view.tree", viewer: "v1", slot: { slot: "overlay" }, version: 2, tree: bar },
  ]);
  expect(heard).toEqual([hold]);
});

test("a window part reads the keys of its kit and the turns of the open thread from its window", async () => {
  const settings = [
    { key: ["k", "final"], value: "mai", skill: "k" },
    { key: ["other", "final"], value: "x", skill: "other" },
  ];
  const turns: [string, string, unknown, unknown][] = [["user", "keep my list", null, null]];
  const double = window({
    config: { answer: "values", data: settings },
    turns: { answer: "values", data: turns },
  });
  double.push({ frame: "view.mount", viewer: "v1", life: "", slot: { slot: "footer" }, skill: "k" });
  const part = await Part.attach(double.link);
  expect(await part.settings()).toEqual({ final: "mai" });
  expect(await part.turns()).toEqual(turns);
  expect(double.said).toEqual([
    { id: 0, verb: "config", life: "", config: { action: "get" } },
    { id: 1, verb: "turns", life: "" },
  ]);
});

test("a window part whose window ends before the mount is closed", async () => {
  const double = window();
  double.toPart.end();
  await expect(Part.attach(double.link)).rejects.toThrow(
    "The window ended before it mounted the view of its part.",
  );
});
