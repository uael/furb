# kits/providers: the one program that asks every maker

What holds for each provider of models stands in the skill `design-providers`, with its weights, and the contract in `kits/PROVIDER.md`. `ask.py` holds accounts, limits, waits, cuts and the cache, `common.py` what the makers share, and `chatgpt.py`, `openai.py`, `anthropic.py` and what another kit brings only translate.

- `python3 -B kits/providers/check.py` plays what makers do wrong, with a stand-in for each, and each planted fault, in two minutes: do that once before you commit. `check.py keeps` plays what begins so, with `--plant` its faults too. Only a line `RED` counts, and a fault is seen by a `holds()` alone: one that makes the play raise reads `nobody saw it`. Each play leaves its server in the process, so who plays them again and again takes a new process for each round, or all cores are gone. It moves no clock, so after a change of a time in `ask.py` play the stories with a step `passes` too, as worth-it.long-reply.
- A new case waits for a file or a line that shows the step. A try that hangs before its first line takes the next line of its script when it is asked again, so one ask plays both. What keeps the past of the ask before warm asks on beside it, so a play that counts requests begins with a `world` of its own. Play it in a copy where the maker and its stand-in begin 0 to 4 s late: that showed in a minute what GitHub broke by chance.
- These programs run on the `python3` of macOS, 3.9, with nothing installed, so they use no `match`.
- Each furb of a person shares the files below `$FURB_HOME/providers`, that of a newer build too. So a new form gets a file of a new name.
- A file that several asks share can be gone between two looks, since `sweep` removes each old one: look by `touched`, or by `os.fstat` of the open file.
- **A wait gives the reason alone** (90), as `waits` in `kits/PROVIDER.md` says. A promise inside of the reason (0) was cut where it stood last, and stood there still once it went on.

## Accounts and the cache

- **A subscription of Claude is no part of this kit**: nobody said that the terms of Anthropic allow it, so https://github.com/uael/furb-claude-cli brings its maker by the door of `kits/PROVIDER.md` (85, against a program of its own, 40). `check/maker` is the smallest such kit, and each play of an account, a limit or a sign-in goes through it, so the door is played whenever something is.
- **Claude by a key of Anthropic goes by Messages, in `anthropic.py`** (88): in the form of OpenAI [Anthropic keeps nothing in its cache](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk). Accounts, list and sign-in are those of `openai.py`. Claude at OpenRouter stays at Chat Completions (75, against Messages there too, 70), since that serves and no free ask proves the other. It thinks as `adaptive` where an effort is chosen, which Claude 5 does by itself, and who refuses that or the effort is asked once without it. The key goes as `Authorization: Bearer`, as [its docs](https://platform.claude.com/docs/en/api/overview) want, and a false one is refused there as a key. No true key was tried.
- **A kit whose maker bears the name of a service here takes its place, and only that one** (88): `codex.py`, `chatgpt.py` or `openai.py`. What all share, as accounts, limits and the cache, stays in `ask.py`, and once that kit is off the maker of here is back. Each is loaded by its path, since Python can have a module of that name already. A kit for each maker of furb (60) gives a person three to turn on before the first word.
- **When requests write their past again**, `python3 -B check/tokens.py <folder of a session>` says for each reply how much, after which silence, by which account and why.
- To play a refused ask of a real session again, build its past from the log: each row of the kind `reply` holds `["reply", model, same, rows]`, and from the first one on `past = past[:same] + rows`. Print counts alone: the words are of a person.
- **A mark for the cache stands where agents that begin alike part** (`marks`, 90): before the last turn of a fork, and in a start behind what the whole machine has alike, which the row `# This folder` ends, and behind the last row `first` in front. Only the rows in front count, since one further behind moved the mark into the past of the agent alone. At a start both have one, later one of them, since Claude takes four marks.
- **Of agents that begin alike at once with nothing in the cache, one asks, and the others once its first words came** (`waits`, 90, against each at once, 40). With a past of 20,000 tokens two of four real forks had written it all, and now one does: the others began 3 s later. A lock alone (20) helps none, since the cache then has no mark where they part. Nobody waits longer than `quiet`, or while the service gives no answer.
- A maker says as `KEEPS` how long its cache lives from the start of a request. So `keeps` reads the past again 50 s before that while a reply is written (92). By the agent (60) it would come too late, since that hears of a reply only at its end. An agent at rest has its last ask asked once more, twice at most (`keep`, 84): with 5 minutes some 13 of silence. After that a past written anew is no fault, whatever account answers.
- **Say which limit stopped an account, and why one is taken again** (90): `at its limit` beside a week that is half used reads as wrong.
- In the file of an account `full` says when its limit ends, and `tried` when it was asked last: one at its limit is asked each half hour all the same.
- A limit is told by the words of a maker (`CLASSES`, 90), or by an end that comes with 429: a busy host and an account with no money left have that same status.
- **What a full disk does not take stays in the process** (`changes`, 90), and a reply that came is told as done before anything that may fail.
- **`/logout NAME` goes by the door of `/login`, as `ask.py login SERVICE -NAME`** (84): only a face may use it, and the daemon that wrote a key takes its file away. `look.py` (0) answers a guest too, and a `bash()` of the session (60) can run on another machine. What another program keeps stays. Its row stays with `off = true`, so the sign-in of this machine does not answer in its place.
- What one process says of a login stops no other: one that found nobody signed in had stopped each session of a machine. Each ask finds out for itself (`Account.out`), and for half an hour the other accounts come first (`lacks`).

| Question | Taken | Weight, and the strongest other |
|---|---|---|
| When an open conversation leaves the account that has it in its cache | With `list` as soon as one before it is free. With `reset` never while the cache lasts, since a move writes the past anew | 86. Once, when the list changed (72): one that never rests leaves the first account unused |
| Which account a new conversation takes | With `reset` one that has a limit of hours, then the one whose week ends first | 85. The week that ends first alone (50) stood still for 4.6 of 42 hours where this never did, on half the replies of three real days, since a limit of five hours held one hour of work. An exception for a week that would end unused (70) saved no hour |
| An account that its maker shut | All leave it alone for a day, and a sign-in by `/login` tries it at once | 88. As full (30) it was asked again and again |

## ChatGPT

- This server refuses a mark for the cache, `prompt_cache_breakpoint`, so a fork may write its beginning again there: nobody measured it.
- The source of truth for each address, header and field is the program codex, which is open: https://github.com/openai/codex, `codex-rs/backend-client` for limits and resets and `codex-rs/protocol/src/models.rs` for the parts of a message.
- `/backend-api/wham/rate-limit-reset-credits` gives each free reset with `status` and `expires_at`, and `available` is the status of one that he can still use. Only the count stands in `/wham/usage`. `tends` in `chatgpt.py` asks it once an hour, after a reply said `done`. `.../consume` uses one up: furb never asks that, since the person presses each reset himself.
- To ask the real server something, import `chatgpt.py` in a script and take `held = credential(Account("codex", {"name": "x", "login": {"file": FILE}}))` and `heads(held)`. Print the keys of an answer with each id and mail left out.
- How a reply is asked, by gpt-6-luna at medium effort on 23 December 2026, 16 tries for each number:

| Option | Weight | Why |
|---|---|---|
| **As the call of one custom tool, with the past as calls and their outputs** | 92 | 1 of 16 first turns had no program that parses, 36 tokens out. It costs 114 tokens more in each ask, and one write of the past of an agent that began before. |
| As text | 0 | 7 of 16 first turns had none, 409 tokens out, and after an empty reply 15 of 16 stayed empty. A past of good programs teaches it: 0 of 16 were empty in a second and in a tenth turn. |

- **What a person says after a program is a message of the user, and never a part of the output of the call** (95). The skill says why. The same holds for a question of another agent. All else stays in the output, since the server lets go of what the model thought before each message. `parted` in `common.py` holds that for each service with calls.
- **`tool_choice` is `auto`** (84) and not `required` (70), since a call that must come takes thought away: in the middle of a task gpt-6.2-sol at medium effort thought in 30 of 48 replies with `auto` and in 17 with `required`, gpt-6-luna in 11 and 5 of 36. In 154 replies with `auto` each was a call. Words alone `hear` takes as the program.
- **All agents with the same instructions share one `session-id` and one `prompt_cache_key`** (90), since the server looks for its cache by both: a fresh agent then read 13,056 of the 13,523 tokens that it shared with one before it, and 0 with a key or a session of its own, 3 times of 3. One that went over to its own after the first ask (0) read nothing of its own past.
- **The system text goes as the first message, of the role `developer`** (95), as the program codex sends it. In the field `instructions` (0) gpt-6.3-astra kept it out of its cache: 7,530 of 10,637 tokens were new at each ask, and as a message 53 of 11,213. So look at the reads of each new model at its second ask: what a sister of it keeps says nothing.
- **What a reply would cost comes from models.dev**, once a day (`looks`), by the list of OpenAI (86), since the server names no price and `usage` says 0 for `cache_write_tokens`, so what is new has the price of input. With none (20) the sum of all costs left out 1,126 replies of a day, some $165. A model that the list lacks has no price, and is never told as free.
- **What it thinks** comes as short titles, all at once when a thought ends, whatever `summary` says. They go out as `thinks`, for a person alone.
- **ChatGPT answers by two ways side by side** (85): `/login codex` by the sign-in of the program codex, and `/login chatgpt` by [the one for open tools](https://developers.openai.com/siwc/token-sharing-open-source), where furb bears its own name. In place of the first (40) it takes away what a person has: it tells no share, no end of a limit and no free reset. Others met there a cache that often misses and a renewal that is refused after some hours of rest. No person went through either page yet (27 December 2026).
- **What [its terms](https://openai.com/policies/sign-in-with-chatgpt-terms) want is held by code**: his yes before work without him, one account, and no answer to another person. That ends as `refused` (90) and not as `person` (0), which holds the account in every session.
- **One registration serves each sign-in there** (86), in `host.json`, since the limit that he gives furb at ChatGPT hangs on it. It is dropped before a sign-in and kept once that ended well: when its page alone refuses it, furb hears no word. A new one each time (55) leaves a row in his settings for each.
- That server finds its cache by the header `session_id`: `prompt_cache_key` alone changed nothing for others.
- **A sign-in lets each agent go on that could not without it, in each session** (88): `login` writes `signed` into the file of the account, and `ready` compares it with the moment of the fault. The time decides and not the login (30), since one that OpenAI took back looks like one that serves.
- **A sign-in has its room on the disk before OpenAI is asked** (90): what renews one serves once, so a new one that could not be kept signed the person out for good. `trades` writes the blanks first, and puts the sign-in over them.
- **The `auth.json` of the program codex stays as it is** (88): `/login codex` writes a file of its own below `$FURB_HOME/providers/keys`, since a key of the API and more of his stand there, and that program alone renews what it wrote.
- While ChatGPT is at its limit an answer to any other ask ends the wait of all (`answers`), and else one ask of all that wait tries it (`takes`).

## Each service that speaks the form of OpenAI

One maker serves each service that speaks the form of OpenAI, OpenRouter too (85): a service is a line of `SERVICES` in `openai.py` or an account with its `url`, and no new program.

- **A model of OpenAI by a key is asked by Responses** (88), by the code of ChatGPT: Chat Completions [takes no tool](https://developers.openai.com/api/docs/guides/reasoning) of GPT-6 Astra and later, and gives no thought back. What Responses refuses is asked once more without it, and at last by Chat Completions, so a model of before GPT-5 and a proxy serve as they did (`refuses`). By a key the cache takes marks, and what it writes costs 1.25 times the input: the system text and both borders of a start have one each. No real key was tried.

### Services that a key is enough for

- Of the 43 services of the furb before 35 refused a false key by `/login NAME` or at their first reply, on 27 December 2026. Azure and the gateway of Cloudflare stand at a name of his own, and NVIDIA and Vertex say nothing before a true model. No true key was tried. The page where a person makes his key, the third field, comes from the docs of the service.
- A key in a variable goes to the address of its own service alone: a service of the person with the same name and another address does not get it.
- He pays only for a model that somebody names. `looks` asks such a service for its list, which is free, at most once a day.
- **A provider that furb does not know comes by `/login NAME`** (90): its address and variable are taken once from https://models.dev/api.json, stand in his `furb.toml` where he sees them, and never change by themselves. That each variable of that list serves by itself (0) would send a key to whatever address somebody else's list names today.
- **Where that list has no address, or one that holds a name of his own, as the account at Cloudflare, the resource at Azure or the region at Amazon Bedrock, `/login` asks him for the whole of it and shows its pattern** (84, against a question for each such name, 75, which is twice the code). Bedrock is asked at `bedrock-mantle`, since `bedrock-runtime` lists no models, and a key is tried by that list. No true key of either was tried.
- **A key can be a command that prints it, `{ run = ".." }`, and `/login` takes it behind `$`** (88): each ask runs it anew, so a cloud, whose token ends after an hour, answers by the sign-in that he has there, and 1Password keeps what he will write in no file. The sign-in of each cloud in our code (20) is a library for each, and a token that he renews by hand (0) stops the work of a night. For Bedrock `uv run -q --no-project --with aws-bedrock-token-generator python -c "from aws_bedrock_token_generator import provide_token; print(provide_token())"` with `AWS_REGION`: its server read the token of a false login as one of AWS. For Google Vertex `gcloud auth print-access-token`, at `https://aiplatform.googleapis.com/v1/projects/PROJECT/locations/global/endpoints/openapi`, with models as `google-vertex/google/NAME`. For GitHub Copilot `gh auth token`: its server read a false one as a token of GitHub.
- **A list of models proves a key only where it is refused without one** (85). Vertex and Cloudflare have none, Hugging Face and NVIDIA give it to anybody: there `/login` says that only a reply tells, and how to name a model.
- The steps to a key are the lines `open` and `asks` of `ask.py login`, which any provider can write (88 for steps that the window draws). A form of its own for a key (55) needs a door for each provider.
- A name that furb serves takes the address here (88), since that list calls some by other names, as `google` for `gemini`, and names for MiniMax the form Messages, where Chat Completions answers 404.
- xAI and Gemini answer a wrong key with 400 and not 401, so its words are read.

### The sign-in of OpenRouter

OpenRouter signs a person in by [PKCE](https://openrouter.ai/docs/guides/overview/auth/oauth). A `callback_url` on `http://localhost:<any port>` works, and without one the page shows a code to copy.

- Its page comes back to a port of the machine of furb. From a browser elsewhere, as on a phone, he pastes the address of the page that found nobody, which holds the code too (88).
- **The code for furb is a UUID**: any other form is refused with 400. Six digits are what OpenRouter mails to log a person in, so what holds no code is told to him at once, with what is wanted (`by_page`), and the page stays open (90).
- One sign-in runs at a time (90): each new page ends the one before, so the window leaves that one.

### The models of the machine

- No `/v1/models` says how much a model reads now. Ollama says it as `context_length` in `/api/ps`, for a loaded model alone, LM Studio in `loaded_instances` of `/api/v1/models`, and llama.cpp as `n_ctx` in `/props`. `n_ctx_train`, `max_context_length` and `/api/show` name what it could read at most, which is no promise.
- Ollama cuts what is longer in silence, 4,096 tokens by default on a small machine, and no field of a request changes that: its person sets `OLLAMA_CONTEXT_LENGTH`. An agent needs 16,384, so less is refused with what to change. A `/api/generate` with the name of a model alone loads it, so `/api/ps` tells its number before the first ask.
- Ollama hears no `tool_choice`: a model may answer in text, call with other arguments, or think and say nothing, as 8 of 32 replies of qwen3.5:9b did. What stands there then raises, and shows nothing of what came, since a model repeats it. With no model its `/v1/models` gives `"data": null`.
- `servers()` looks at the ports of `kits.providers.ports` when furb asks which models there are, and at each ask of one of them.
- A server that says too late how much its models read is there. One with no such model is a wait for him that names those that there are. One that is off is a host that gives no reply (92): furb asks it again within a minute and he by `/ask_again`. As a missing sign-in (0) it showed him `/login local`, and was looked for again after ten minutes.
- All of them are `local/<model>`, whatever server has them (86, against a name for each server, 60). A name that two have goes to the first port of the setting, and a service that a person named `local` himself wins.
- What is on this machine is asked with no proxy (`opened`): with one in the environment Python sends even a request to 127.0.0.1 there.
- `at_once` bounds the requests at a server for all sessions. With 0, as it stands, the server decides (82, against 1 for all, 55: it slows a server that has four places). The row is a file for each place that who asks holds by a lock (`seat`), so a kill leaves it (88).
