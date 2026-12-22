import { createHash } from "node:crypto";
import { tmpdir } from "node:os";
import { join } from "node:path";

/**
 * The environment of the tests, which the runner and the preload of `bun test` both give. The tests find no claude
 * command line, as on a machine that has none, so a life of a test asks no claude of the machine which models it has.
 * A FURB_CLAUDE_BIN that is set and empty hides it, and the PATH stays whole, since a folder with claude may
 * hold node too. The paths are absolute, so that a run from any folder writes the configs under the .furb of the root,
 * which git ignores, and the cache in /tmp, as the last lines say. It holds no variable of git: a commit through the
 * hook of a worktree hands GIT_DIR and GIT_INDEX_FILE to each process that it starts, and a git init of a test under
 * them set core.bare = true in the config of the clone, which each worktree shares. The cache stands in /tmp, under a
 * short name that holds a hash of the root, which keeps two worktrees apart and the cache of the user as it was. It
 * holds no variable by which bun knows that an agent runs it: `bun test` then leaves out the line of each test that
 * passes, and the runner counts those lines. The home is a folder that nothing fills, since the kit memory reads
 * `~/.agents` of the user, whose text differs on each machine.
 */
export function environment(
  base: Record<string, string | undefined> = process.env,
  root = join(import.meta.dir, "../../.."),
): Record<string, string | undefined> {
  const tests = join(root, ".furb/tests");
  const cache = join(
    process.platform === "win32" ? base.FURB_MACHINE_TMPDIR || tmpdir() : "/tmp",
    `furb-cache-${createHash("sha256").update(root).digest("hex").slice(0, 8)}`,
  );
  const kept = Object.fromEntries(
    Object.entries(base).filter(([name]) => !/^(GIT_.*|AGENT|CLAUDECODE|REPL_ID)$/.test(name.toUpperCase())),
  );
  return {
    ...kept,
    FURB_CONFIG_DIR: tests,
    XDG_CACHE_HOME: cache,
    HOME: join(cache, "home"),
    USERPROFILE: join(cache, "home"),
    FURB_CLAUDE_BIN: "",
    FURB_LOCAL_URL: "",
    MAX_THINKING_TOKENS: "",
    FURB_TESTS: "1",
  };
}
