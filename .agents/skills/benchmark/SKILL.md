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

Match models and tasks. Report success, time and the usage that the provider really billed together. Report the cost of
each attempt and the total spend for each success, failed attempts included. Report a run with no success explicitly.
Check the breakpoints of the cache, and keep reads and writes of the cache apart. Name provider data that is missing,
and never count it as zero. Vary the order of runs, and repeat across workloads before you generalize.

Measure the time to a feature from the request to its proof on the path that the request names. Report the deliveries
for each hour apart.

When threads share a chain, give each reply the work of the code that it ran, not of the prompt that it answered, and
keep mixed work apart.

When you measure a compaction, keep the capture and the choice apart from the first request on the new chain, and count
that request in the total use of the cache. Look for cold requests after a restart of the host too.

Compare the counts of output in the record with the real words and the logs of the provider. When they disagree, report
the gap, and keep the usage of the record apart from the bill.

Use the budget of a benchmark that the owner gave to test each guess. Watch each response as it comes, and stop a run
with bad results at once. Fix each defect with positive doctrine, never by a longer doctrine. Run again only on a build
that holds the fixes, with the doctrine that the owner validated.

For DeepSWE, keep failures of the environment apart from failures of the model. Repair and run again the tasks that they
hit. Group failures and friction by cause in one report. Keep the guidance of a task in the first message, and
compaction with the primitives of the kit compaction in the rig. A close on a level of confidence, with a loop when it
is too low, also belongs in the rig, which can give the main chain primitives such as `tdd` or `converge(oracle)`. Put
no procedure of a benchmark in the general doctrine.

Keep the execution of code, the persistent state and the instructions of a workflow apart. Compare raw inputs and
prepared tools across strengths of models: a gain in one setting proves no general advantage.

Check which public verbs the model really chooses: an alternative that works can still invite the wrong call.

For a change of allocations, measure the elapsed time and the memory as well as the counts. Reject complexity that gives
no meaningful gain.

## Recovery tests

Compare the load of a snapshot with a full replay of the same record, also after an upgrade of the interpreter. Prefer
one mechanism of snapshots, unless durability, complexity and measured speed justify more.

Prove the path of a restore by the number of turns that it replays. Make a missing, stale or damaged image again with no
network, and compare the state that it gives with the original. For an image format that is deterministic, compare the
bytes too.

Make the destination of the image read-only after a commit of the record. The committed turn must still succeed, and
resume exactly once with no image.

Exercise the limits of a turn with several legal turns whose work together passes the budget of one turn. Test one
reply, one result and one error that is too large apart. Restart after the reply is saved but before it applies, and
check the next turn from the image and from a full replay.

When live values share large data, vary the number of references. Measure the peak memory and the growth of the log and
of the image apart. Open the values again and use them: sharing in memory does not mean sharing on disk.

Test the images of the daemon and of the command line with their own hosts. An image of the command line holds no state
of a daemon to version (`crates/cli/src/life.rs`).

On macOS, let the isolated daemon use its Unix socket and listen on loopback for the local door, and deny outbound
connections.

Test an upgrade with the old log, the old image and the tail of the record together. Go on with the work, open again
from the new image, and compare with a cold replay.

Test a crossing that fails on a fresh copy. Compare the last fact made and the image before and after the failure, then
open again on the build before: even an open that fails can add a crossing.

Test a restart during a wait and a restart between calls of the model apart. Vary the order of completion, and check the
result that wins a race, not only the set of replies.

Restart with one question of the operator answered and another still open after its word ended. Check which question can
still be answered, and which prompt receives the answer.

Compare a run with no interruption with a restart, with fixed replies of the model and of the services. Check pending
work, the state of the program, files and external effects apart: a restored conversation alone proves none of them.

Interrupt before dispatch, after the external effect but before its receipt, and after the record of the result. A
timeout does not say whether a write committed: read the contract of the service for deduplication or reconciliation
before you try again.

When you cancel one call of a provider, check that its work stops before its own deadline and that independent calls
finish. To ignore a late result can give the right answer while the caller still waits.

Check that changed arguments at the same place of a call cannot use an old result again. Include identical requests that
the code makes more than once on purpose.

Resume parallel work that is partly done after an upgrade that changes the order of dispatch. Match each result to its
original request by content and provenance, not only by the id of the last call.

## Clients and kits

Check which side hosts the agent. Zed hosts external agents of the Agent Client Protocol (ACP). T3 Code can start a
local ACP command. The `acp` of OpenCode gives OpenCode as the agent.

Test the same runtime in a terminal client and in a graphical client. Check history, concurrent threads, steering,
rewind and the controls of kits. Agree on custom controls explicitly: a client with no change can ignore them. Test
sessions with no project, and check whether rewind restores the live state or starts a new conversation with old
messages.

Compare the built-in kits of a project with an external kit that uses only public APIs. Check the order of acts and
their synchronization before you use interception for permissions.

For live kits, unload one while another kit depends on its service. Check that the removal undoes each registration, and
that a reload never makes one twice.

## Sources

- [ACP session setup](https://agentclientprotocol.com/protocol/session-setup),
  [extensions](https://agentclientprotocol.com/protocol/extensibility), [Zed](https://zed.dev/docs/ai/external-agents),
  [T3 Code](https://github.com/pingdotgg/t3code/blob/main/docs/user/providers-acp.md),
  [Toad](https://github.com/batrachianai/toad) and [OpenCode](https://opencode.ai/docs/acp/): clients to use again, and
  the roles of the protocol.
- [Cordis](https://arxiv.org/abs/2608.25512) and [DeepSeek
  Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cordis-primer.md): dependencies of services
  and their disposal.
- [Freehand](https://arxiv.org/abs/2612.02442), [code versus analytical tools](https://arxiv.org/abs/2612.24182) and
  [execute_code ablation](https://arxiv.org/abs/2607.10569): keep the effects of the workflow, the model and the task
  apart.
- [Programmatic tool calling](https://arxiv.org/abs/2608.06370): test parallel calls apart from sequential dependencies.
- [Recursive Language Models](https://arxiv.org/abs/2512.24601) and [CodeAct](https://arxiv.org/abs/2402.01030):
  recursive access to context is not code as the action.
- [Revision contracts](https://arxiv.org/abs/2611.06967): changed payloads and moved calls during replay.
- [djs](https://github.com/earendil-works/djs): compare a suspended VM saved as named records with a replay of the
  program.
- [Pi Durable](https://docs.earendil.com/pi/latest/durable), its [code
  mode](https://github.com/earendil-works/pi/blob/main/packages/durable/docs/spec.md#76-code-mode) and its
  [implementation](https://github.com/earendil-works/pi/blob/main/packages/durable/src/codemode/codemode.ts): on a
  replay of JavaScript, compare the order in which results come, the identity of nested calls, deadlines and the refusal
  on a changed VM.
- [Pydantic AI Code Mode](https://pydantic.dev/docs/ai/harness/code-mode/) and [step
  persistence](https://pydantic.dev/docs/ai/harness/step-persistence/): step persistence alone resumes from history, and
  Temporal can replay snippets of Monty with recorded results of tools. Check which I/O runs again.
- [Perdura](https://arxiv.org/abs/2612.05288): persistent state of a program and recovery after the loss of its process.
- [Six Pitfalls](https://arxiv.org/abs/2612.15434): the accounting of providers and the effect of the workload.
- [Session recovery](https://arxiv.org/abs/2612.00477), [Safe Continuation](https://arxiv.org/abs/2612.02524) and
  [Promptly Crashed](https://arxiv.org/abs/2612.18011): boundaries of the model, uncertain effects and the state of the
  disk.
- [Testing Agent Updates](https://arxiv.org/abs/2612.25364): valid ids on results given to the wrong call.
