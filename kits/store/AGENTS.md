# The kit store: kits from elsewhere

It comes with furb, since what installs the kits of others cannot itself be one to install (85).

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| A kit of a stranger | `/install owner/repo` clones its repository into `$FURB_HOME/store`, and after his yes moves it to `$FURB_HOME/kits` and turns it on for him | 90. A copy of the folder (55): nobody can say which commit runs, or what you changed in it. A registry (30): one more service, for what git does |
| Its version | The commit of the clone runs until `/upgrade`, which asks first: a person reads the commits, what the kit does now that it did not, and 60 lines of the difference. `news` names the commit that he read, and `take NAME COMMIT` takes no other | 92. Told once it runs (40): what he would refuse has run. The newest at each start (15): code that nobody asked for runs with your rights |
| Your change in a clone | `/upgrade` puts it on top of what is new, by a merge, and what was not committed becomes the commit `What was changed here` first. Where both changed the same lines no file moves, and the refusal names them. `/uninstall` keeps the clone in `$FURB_HOME/store` | 92. Leave the clone alone (50): who changes one word gets no newer kit again. Rebase his commits (60): one that he pushed gets another name |
| When `/install` and `/upgrade` answer | Once the setting is written, which is not the better way | 92 for once each agent of the session tried the text: it runs, or the answer says why not and the text before it runs on. That is not built again. Once the setting is written (35): the kit runs up to two seconds later, `/hail` typed in between was no command, and a kit that cannot run was told as running |
| An upgrade that a kill cuts | His change is a commit before the merge begins, so none of it is lost | 80 for a `MERGE_AUTOSTASH` of git, and the next one says how it comes back. Put it back at once (62): he may have written there since |
| How others find a kit | The topic `furb-kit` at GitHub, read by `look.py` for `/store`. A repository in which no `kit.toml` stands is left out: eight of a furb of before bear the topic and run nowhere here | 88. A list in a repository of ours (60): somebody has to take in each kit |
| How an agent learns of what it lacks | The one line that it reads of this kit names a search of the web and a real browser, and `install()` the two kits | 88: of the first questions on the web, haiku offered the kit in 2 of 2, and with the older words in 0 of 2. The kit web in `kits/` (55): each start reads more |
| What is read of a kit that nobody installed | `HEAD/kit.toml` of each in the list, and the three files of its code once he opens its row, from `raw.githubusercontent.com`: they count against no limit of the API, which allows 60 an hour | 90 for `WEB/OWNER/REPO/archive/HEAD.tar.gz`, in memory: one request gives the files and the commit. The API for the commit and each file (50): twenty looks end the hour |
| The name of a kit that comes with furb | The installed one takes its place. `/install` does not say so | 82. Refuse it (50): a stranger could then not replace what is built in |
| Whether such a kit is worth less than one that comes with furb | No: each kit outside of furb stands in a repository `furb-NAME` of its own, and `check/wall.py NAME` plays all its checks there. `PYTHONPATH=check` before the `check.py` of a stranger plays his | 90 |
| What a kit leaves that is taken away | Nothing: `uninstall` puts each setting of it back to its default while its folder still stands | 85. Its lines stay in `furb.toml` for the next time (30): furb names each line of a kit that is gone as a fault, in red, in each session |
| Trust | A person is asked before each kit comes, with what its code names. The number that GitHub gave to a repository and to its owner stands in the clone as `furb.owner`, and an upgrade stops when the name leads to another one | 80 for his yes to the first kit of somebody alone. Ask at each kit (45): a question that comes each time is answered unread |
| How a kit of a person gets to others | `/publish NAME`: `goes NAME` changes nothing, and says what would go out and what the kit lacks. After his yes `goes NAME TREE` takes that alone, as one commit on top of what stands in his repository, with the topic. What it refuses his agent mends with him | 88. The steps told to an agent (45): the look at what goes out is then as good as that agent |
| What must not go out | `goes` refuses a key, a private path, his names, an address or a host of his, a link and a file that is no text, each with its line. A line that holds `furb: public` goes through, and images are named for him to look at. The agent reads for what has no form, as the name of a customer | 82. The same list beside a yes (65): he who reads forty lines for the first time presses yes |

## What an agent makes for its session

No verb is here for it: an agent writes a kit into `$FURB_HOME/kits/NAME` as any file, and an open session takes it with each change. For one session alone it runs `load(NAME, code)`, and `load(NAME)` ends that. These are the reasons of `make_kit`, for who builds it again.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| The same for others | `make_kit("tools", [land])` writes a kit into `.furb/kits/tools` of the folder of this session, where furb looks first, off by default and turned on by the settings of this session alone. So it has all that a kit has | 90. In `.furb/kits` of the project (40): two sessions there wrote over the kit of each other. Defs in a store of the session (55): a second mechanism beside kits, and none for the window |
| What a shared def is | One text, which each agent runs in a module of its own. A new text reaches each of them | 92. One object (0): each agent is a sandbox of its own |
| One that proved itself | The same call with `place="project"` or `"mine"`, the words of `/config`, moves the folder out of the session, with no code given again, and its setting with it. So one text runs, and never two | 90. A copy (45): the one of the session is found first and hides the other. A verb of its own (50): one more text in each start |
| A kit of that name that stands there | Nothing changes, and the refusal names its folder: from there on its files are changed as any file | 90. Write over it (15): it is the work of somebody else, perhaps in no commit |
| When others get it | New code first runs in this session, and one that cannot run stays there with its reason. Going to the project or to the person it also needs an `about` that names no agent, and a docstring for each command | 90. Told after the move (30): all who work there had a kit that does not run |
| Where he finds what was made here | At the top of `/kits`, with what each kit changes, read from its code. enter turns one on or off, and its page keeps or alters it | 88. A list of its own, `/made` (55): a second list of the same things. In the settings among all other kits (45): nobody knows which one was a try |

## The list `/store`

- furb takes a folder below `kits/` for a kit as soon as its `kit.toml` stands there. So a kit comes there whole by one rename, and who writes one there lays `kit.toml` last.
- A look has 10 s, and on a full machine each `git` takes one of them: 30 kits had no end. So `here_()` keeps what git said in `.git/furb.json` of each clone until something there changes or ten minutes are over (90, against 30 for an answer of its own in each window), ends after 5 s with `late` at what is open, and `/kits` counts the clones with no git.
- Between the end of `/install` and the next look the list still shows what GitHub said of the kit.
- A question to a person has no keys while a page stands over it: an act that asks closes the page first, as `gives()` does.
- What `/install` answers holds all that its program said: a `show` on that call puts the line of the shell with its private path before a person.
- A play that opens the list gives `store.py` a stand-in by `FURB_GITHUB_API` and `FURB_GITHUB_RAW`: else it asks the real GitHub, and what somebody published there changes the rows. `check.py github FOLDER` is that stand-in, and lays a `python3` that sets both beside FOLDER. The story `makes-it-his.store` begins with it, and is also the way to see the list by hand.
