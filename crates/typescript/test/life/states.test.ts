import { expect, test } from "bun:test";
import { busy } from "../../src/life/states.ts";

test("a state that thinks, runs, waits or delegates is busy, and a done one is not", () => {
  expect(["thinks", "runs", "waits", "delegates", "done"].map(busy)).toEqual([true, true, true, true, false]);
});
