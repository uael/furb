import { expect, test } from "bun:test";
import { PassThrough } from "node:stream";
import { linked, Part } from "../src/skill.ts";

/** A double of the window of a part on two streams: it keeps each verb that the part writes, answers it with done, and
 * pushes frames to the part. */
function window() {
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
      toPart.write(`${JSON.stringify({ id: verb.id, frame: "reply", answer: { answer: "done" } })}\n`);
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
  const hold = { frame: "view.event", viewer: "v1", node: "bar", kind: "hold", value: null };
  double.push(hold);
  for (let tries = 0; !heard.length && tries < 500; tries++) await Bun.sleep(10);
  expect(double.said).toEqual([
    { id: 0, verb: "view.tree", viewer: "v1", slot: { slot: "footer" }, version: 1, tree: bar },
    { id: 1, verb: "view.effect", viewer: "v1", effect: spoken },
  ]);
  expect(heard).toEqual([hold]);
});

test("a window part whose window ends before the mount is closed", async () => {
  const double = window();
  double.toPart.end();
  await expect(Part.attach(double.link)).rejects.toThrow(
    "The window ended before it mounted the view of its part.",
  );
});
