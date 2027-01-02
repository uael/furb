# Your phone and your other computers

An agent works on your laptop, you've left the house, and now it has a question. You can answer it from your phone. You can also start work on the PC at home while you sit at the laptop, have your tests run over there, or use the local models on it.

All of this goes through [Tailscale](https://tailscale.com/download), which connects your own devices with each other wherever they are, so your phone also reaches them over mobile data. Install it on each device and sign in to the same account. You don't need SSH, and no device outside of that account gets in.

## Open your sessions on your phone

On your computer, type `/fleet` in furb. This lets your other devices reach the sessions on it, and if Tailscale still needs something for that, furb tells you what. Then pick `Add a phone` and point the camera of your phone at the code on the screen.

Your sessions open in the browser of the phone, so there's no app to install. You can read what an agent is doing, write to it, and answer its questions. Press the 🔔 on that page once and allow notifications, and the phone tells you when an agent has a question, even while it's locked. On an iPhone that only works after you've added the page to your home screen. If you don't like typing on a phone, [Dictation](https://github.com/uael/furb-dictation) writes down what you say, and with [Voice](https://github.com/uael/furb-voice) you can talk with an agent while the phone is in your pocket.

## Use a second computer

To add a PC at home, install furb on it, type `/fleet` there, and do the same on your laptop if you haven't yet. The two find each other over Tailscale, and from then on each of them shows the sessions of both.

Most of the time you'll only want to borrow the PC for something heavy. So stay in your session on the laptop and write `Run the tests on PC`, with the name that the PC has in `/fleet`. furb sends your files over as they are at that moment, including what you haven't committed, and tells you what came out.

If a whole session should run over there, pick the PC next to the folder before you write your first message, or type `/new @PC`. You don't have to sign in on the PC for that, because the session can use the Claude or ChatGPT account of your laptop. Its requests then go through the laptop, though, which therefore has to stay on. If you want to close the laptop, sign in on the PC with `/login` and use that account.

An agent on your laptop can also have another agent work on the PC. What that one changes comes back to your repository as a commit, and nothing is merged until the agent on your laptop takes it over, so it can't overwrite what you've edited in the meantime.

And when a model runs on the PC in Ollama, LM Studio or llama.cpp, you can use it from the laptop. Press F2, and it's in the list under a name like `PC/qwen3:8b`.

## What they share, and what stays

You only have to set furb up once, because your settings and the kits that you made are the same on all your computers. If you change the same setting on two of them, the later change counts. Accounts and keys aren't copied, though, and neither are MCP servers, the memory, and the folders where agents may write, since those belong to one machine.

If one computer needs a setting of its own, open `/config` on it and name that setting under "Settings for this computer alone". There you can also decide what your other computers may do with this one. Turn off "Lend local models" if they shouldn't use its models, and "Sessions from your other machines" if they shouldn't start work on it.

## Keep a Windows PC reachable

On Windows furb runs in WSL, and Windows doesn't start WSL until somebody opens it. So when the PC restarts at night to install its updates, you can't reach it in the morning. To change that, type `/fleet` in furb on the PC, and then run this once in PowerShell as administrator. It starts WSL together with Windows, before anyone signs in:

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

WSL then also keeps running when you close its last window. To take it back, run `Stop-ScheduledTask furb` and then `Unregister-ScheduledTask furb`.

## From a shell

You can send any `furb` command to another computer by putting `--at` and the name of that computer in front. That works with the names in `/fleet`. It also works with a server that isn't in there, as long as you reach it over SSH and furb is installed on it:

```sh
furb --at my-server begin review --in my-project
```

To update furb over there, run `furb --at my-server update`.
