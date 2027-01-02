# Your phone and your other computers

You've left the laptop, and now the agent has a question. Open the session on your phone and answer it there.

Install [Tailscale](https://tailscale.com/download) on each device and sign in to the same account so they can reach each other over Wi-Fi or mobile data, without SSH or access from outside the account.

## Open your sessions on your phone

Type `/fleet` on the computer running the agent. If access isn't on yet, furb tells you what Tailscale needs. The panel looks like this:

```text
This computer
Access from your devices: on

Your computers
laptop: 2 working, 10 of 14 cores free
PC: asleep
```

Choose `Add a phone` and scan the code with your camera, which opens the sessions in your phone's browser so you can answer without installing an app.

If you want your phone to tell you when an agent has a question, tap 🔔 on that page and allow notifications. On an iPhone, add the page to your home screen first. [Dictation](https://github.com/uael/furb-dictation) saves typing, and [Voice](https://github.com/uael/furb-voice) lets you talk to the agent without taking the phone out of your pocket.

## Use a second computer

Install furb on the PC, then open `/fleet` on both computers. Once they find each other over Tailscale, both panels list the sessions on both machines.

### Run the tests on the PC

Stay in your laptop session and say `Run the tests on PC`, using the name from `/fleet` so furb knows where to send the files. It sends what you have at that moment, including uncommitted changes, before bringing back the test result.

### Start a session on the PC

If the whole job belongs on the PC, pick it next to the folder before your first message or type `/new @PC`. The PC can use your laptop's Claude or ChatGPT account, but sign in with `/login` on the PC instead if you want to close the laptop: otherwise the requests still go through it.

<a id="send-an-agent-to-the-pc"></a>

If you only want to hand off part of the job, stay in your laptop session and ask the agent to delegate it to the PC, which sends the changes back as a commit. The edits you've made in the meantime stay where they are, since the commit isn't merged until the agent on the laptop takes it.

### Use a model on the PC

Press F2 on the laptop. Models running on the PC in Ollama, LM Studio or llama.cpp show up under names like `PC/qwen3:8b`.

### When the PC doesn't answer

Check what `/fleet` says:

| What `/fleet` says | What to do |
|---|---|
| `asleep` | Wake the PC. If this keeps happening after Windows restarts, [start WSL with Windows](#keep-a-windows-pc-reachable). |
| `Fleet is off there. Open furb on it and type /fleet` | On the PC, check that **Access from your devices** is on under **This computer**. |
| `its furb is too old. Type /update there` | If the window won't open, run `furb update` from the PC's shell. |
| `it is awake and does not answer, so a firewall there may hold furb back` | Check that Tailscale is connected on the PC before looking for a firewall rule that blocks furb's traffic. |

## What they share, and what stays

Settings and the kits you've made follow you to your other computers, so if you change the same setting in two places, the later change wins. Accounts, keys, MCP servers, memory and the folders agents can write to stay on each machine.

To keep a setting local, name it under “Settings for this computer alone” in `/config` on that machine. In the same panel, turn off “Lend local models” if your other computers shouldn't use its models, or “Sessions from your other machines” if they shouldn't start sessions there.

## Keep a Windows PC reachable

After a Windows restart, WSL doesn't start until someone opens it, so a PC can be awake but still out of reach. Type `/fleet` in furb on the PC, then run this once in PowerShell as administrator to start WSL with Windows, before anyone signs in:

```powershell
$start = New-ScheduledTaskTrigger -AtStartup
$you = New-ScheduledTaskPrincipal (whoami) -LogonType S4U
$always = New-ScheduledTaskSettingsSet -ExecutionTimeLimit 0 `
  -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$linux = New-ScheduledTaskAction wsl "--exec sleep infinity"
Register-ScheduledTask furb -Trigger $start -Principal $you `
  -Settings $always -Action $linux
Start-ScheduledTask furb
```

Once the task is set up, WSL keeps running even when you close its last window. To undo the setup, run `Stop-ScheduledTask furb` and then `Unregister-ScheduledTask furb`.

## From a shell

Put `--at` and the computer's name before any `furb` command to run it there. Use a name from `/fleet`, or name a server you can reach over SSH that already has furb installed:

```sh
furb --at my-server begin review --in my-project
```

To update furb on the server without opening a session there, run `furb --at my-server update`.
