---
name: benchmark
description: Use when you compare furb with another runtime, client or kit, run a benchmark, measure a cost, or test recovery, replay and images.
---

# Benchmarks, comparisons and recovery tests

`testing` says which checks prove a change, and that a real model runs only when the owner asks. This skill holds how to
measure furb and compare it with others.

## Comparisons

Compare the capabilities of the framework with Pi Durable, in Rust, Python and TypeScript.

A benchmark is fair only when the word of furb is efficient in tokens, since the goal of furb is Python that a chain
uses again. Measure that Python on a first task and on repeated tasks that share functions and context. A fresh prompt
of the engine for each item measures isolation.

Match models and tasks. Report success, time and the usage that the provider really billed together, with the cost of
each attempt and the total spend for each success, failed attempts included. Report a run with no success. Keep reads
and writes of the cache apart. Name provider data that is missing, and never count it as zero. Vary the order of runs,
and repeat across workloads before you generalize.

Measure the time to a feature from the request to its proof on the path that the request names. Report the deliveries
for each hour apart.

When threads share a chain, give each reply the work of the code that it ran, not of the prompt that it answered.

When you measure a compaction, keep the capture and the choice apart from the first request on the new chain, and count
that request in the total use of the cache. Look for cold requests after a restart of the host too.

Compare the counts of output in the record with the real words and the logs of the provider. When they disagree, report
the gap, and keep the usage of the record apart from the bill.

Use the budget of a benchmark that the owner gave to test each guess. Watch each response as it comes, and stop a run
with bad results at once. Fix each defect with positive doctrine, never by a longer doctrine. Run again only on a build
that holds the fixes, with the doctrine that the owner validated.

For DeepSWE, keep failures of the environment apart from failures of the model, and run again the tasks that they hit.
Group failures and friction by cause in one report. Put no procedure of a benchmark in the general doctrine: the
guidance of a task stands in the first message. Compaction, a close on a level of confidence with a loop when it is too
low, and primitives such as `tdd` or `converge(oracle)` stand in the rig.

Compare raw inputs and prepared tools across strengths of models: a gain in one setting proves no general advantage.
Check which public verbs the model really chooses: an alternative that works can still invite the wrong call.

For a change of allocations, measure the elapsed time and the memory as well as the counts. Reject complexity that gives
no meaningful gain.

## Recovery tests

- Compare the load of a snapshot with a full replay of the same record, also after an upgrade of the interpreter. Prefer
  one mechanism of snapshots, unless durability, complexity and measured speed justify more.
- Prove the path of a restore by the number of turns that it replays. Make a missing, stale or damaged image again with
  no network, and compare the state that it gives with the original, and its bytes when the format is deterministic.
- Make the destination of the image read-only after a commit of the record: the committed turn must still succeed, and
  resume exactly once with no image.
- Test several legal turns whose work together passes the budget of one turn, and apart one reply, one result and one
  error that is too large. Restart after the reply is saved but before it applies, and check the next turn from the
  image and from a full replay.
- When live values share large data, measure the peak memory and the growth of the log and of the image apart, then open
  the values again: sharing in memory does not mean sharing on disk.
- Test the images of the daemon and of the command line with their own hosts: an image of the command line holds no
  state of a daemon to version (`crates/cli/src/life.rs`). On macOS, let the isolated daemon use its Unix socket and
  loopback, and deny outbound connections.
- Test an upgrade with the old log, the old image and the tail of the record together, go on with the work, open again
  from the new image, and compare with a cold replay.
- Test a crossing that fails on a fresh copy, then open again on the build before: even an open that fails can add a
  crossing.
- Test a restart during a wait and one between calls of the model apart. Vary the order of completion, and check the
  result that wins a race, not only the set of replies.
- Restart with one question of the operator answered and another still open after its word ended: check which one can
  still be answered, and which prompt receives the answer.
- Compare a run with no interruption with a restart, with fixed replies of the model and of the services. Check pending
  work, the state of the program, files and external effects apart.
- Interrupt before dispatch, after the external effect but before its receipt, and after the record of the result. A
  timeout does not say whether a write committed: read the contract of the service for deduplication before you try
  again.
- When you cancel one call of a provider, check that its work stops before its own deadline and that independent calls
  finish.
- Check that changed arguments at the same place of a call cannot use an old result again. Include identical requests
  that the code makes more than once on purpose. After an upgrade that changes the order of dispatch, match each result
  to its request by content and provenance, not only by the id of the last call.

## Clients and kits

- Check which side hosts the agent. Zed hosts external agents of the Agent Client Protocol (ACP), T3 Code can start a
  local ACP command, and the `acp` of OpenCode gives OpenCode as the agent.
- Test the same runtime in a terminal client and in a graphical client: history, concurrent threads, steering, sessions
  with no project and the controls of kits, which a client with no change can ignore. Check whether rewind restores the
  live state or starts a new conversation with old messages.
- Compare the built-in kits of a project with an external kit that uses only public APIs. Check the order of acts and
  their synchronization before you use interception for permissions.
- Unload a live kit while another kit depends on its service. Check that the removal undoes each registration, and that
  a reload never makes one twice.

## Sources

- Clients and the roles of the protocol: [ACP session setup](https://agentclientprotocol.com/protocol/session-setup),
  [extensions](https://agentclientprotocol.com/protocol/extensibility), [Zed](https://zed.dev/docs/ai/external-agents),
  [T3 Code](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-acp.md),
  [Toad](https://github.com/batrachianai/toad), [OpenCode](https://opencode.ai/docs/acp/).
- Dependencies of services and their disposal: [Cordis](https://arxiv.org/abs/2608.25512), [DeepSeek
  Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cordis-primer.md).
- The effects of the workflow, the model and the task apart: [Freehand](https://arxiv.org/abs/2612.02442), [code versus
  analytical tools](https://arxiv.org/abs/2612.24182), [execute_code ablation](https://arxiv.org/abs/2607.10569).
- Code as the action: [programmatic tool calling](https://arxiv.org/abs/2608.06370), [Recursive Language
  Models](https://arxiv.org/abs/2512.24601), [CodeAct](https://arxiv.org/abs/2402.01030).
- Replay and persistent state: [revision contracts](https://arxiv.org/abs/2611.06967),
  [djs](https://github.com/earendil-works/djs), [Perdura](https://arxiv.org/abs/2612.05288), [Pi
  Durable](https://docs.earendil.com/pi/latest/durable) with its [code
  mode](https://github.com/earendil-works/pi/blob/main/packages/durable/docs/spec.md#76-code-mode) and its
  [implementation](https://github.com/earendil-works/pi/blob/main/packages/durable/src/codemode/codemode.ts).
- [Pydantic AI Code Mode](https://pydantic.dev/docs/ai/harness/code-mode/) and [step
  persistence](https://pydantic.dev/docs/ai/harness/step-persistence/): step persistence alone resumes from history, and
  Temporal can replay snippets of Monty with recorded results of tools.
- The accounting of providers: [Six Pitfalls](https://arxiv.org/abs/2612.15434).
- Uncertain effects and the state of the disk: [session recovery](https://arxiv.org/abs/2612.00477), [Safe
  Continuation](https://arxiv.org/abs/2612.02524), [Promptly Crashed](https://arxiv.org/abs/2612.18011), [Testing Agent
  Updates](https://arxiv.org/abs/2612.25364).
