import { rm } from "node:fs/promises";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../", import.meta.url));
const release = process.argv.includes("--release");
// napi names a target to cargo for each build, the one of the host when none is asked, and cargo puts what it builds
// for a named target in a folder of that name. So the build names its target once, to napi and to the path below.
const target =
  process.env.CARGO_BUILD_TARGET ??
  Bun.spawnSync(["rustc", "--print", "host-tuple"], { cwd: root }).stdout.toString().trim();
// The command selects the crate of the addon alone, by its manifest: furb-hack holds the union of the features of the
// workspace, so cargo resolves the same features here as over the whole workspace.
const command = [
  process.execPath,
  "x",
  "--no-install",
  "napi",
  "build",
  "--manifest-path",
  "crates/typescript/Cargo.toml",
  "--package-json-path",
  "crates/typescript/package.json",
  "--output-dir",
  "crates/typescript",
  "--target",
  target,
  // The engine is furb.<system>.node, as the package of the engine of each system names it, and index.cjs, which napi
  // writes, loads it from beside itself or from that package.
  "--platform",
  "--js",
  "index.cjs",
  "--dts",
  "index.d.cts",
  // The dev profile optimizes every dependency, the interpreter among them, so a debug build runs a word as fast as a
  // release and builds many times faster: debug unless asked.
  ...(release ? ["--release"] : []),
];
const child = Bun.spawn(command, { cwd: root, stdout: "inherit", stderr: "inherit" });
if (await child.exited) process.exit(1);

await rm(new URL("dist", import.meta.url), { recursive: true, force: true });
const javascript = Bun.spawn(
  [process.execPath, "x", "--no-install", "tsc", "-p", "crates/typescript/tsconfig.json"],
  {
    cwd: root,
    stdout: "inherit",
    stderr: "inherit",
  },
);
if (await javascript.exited) process.exit(1);
