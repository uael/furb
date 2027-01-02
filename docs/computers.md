# Your phone and your other computers

furb can show the sessions of all your computers in one list, and you can open that list on your phone. A laptop can also use the local models of the PC at home, and an agent can build or test over there.

All of this goes through [Tailscale](https://tailscale.com/download), a private network between your own devices. Install it on each of them and sign in with the same account. You don't need SSH.

## On your phone

Type `/fleet` in furb. That turns it on, and the page says if Tailscale still needs something. Then pick "Add a phone". It shows a code, and you point the camera of your phone at it. Your sessions are there in the browser, and you can read along, write to an agent, or answer a question that it asked. With [Dictation](https://github.com/uael/furb-dictation) you can speak there too.

To talk with an agent out loud, with the phone in your pocket, use [Voice](https://github.com/uael/furb-voice).

## On a second computer

Say you sit at your laptop and have a PC at home. Install furb on the PC too and type `/fleet` on both. They find each other, and from then on the sessions of both are in one list.

To start a session on the PC from your laptop, pick the PC next to the folder before you write your first message, or type `/new @PC`, with the name that the PC has in `/fleet`. It can use the Claude or ChatGPT account that you signed in to on the laptop, so you don't have to sign in on the PC. Its requests then go through the laptop, which has to stay on.

You can also stay in a session on the laptop and ask the agent to use the PC, such as `Run the tests on PC`. It sends the files as they are now, with what you haven't committed. If an agent over there changes them, its changes come back as a commit.

A model that runs on the PC in Ollama, LM Studio or llama.cpp is in the laptop's list of models, which `F2` opens, as `PC/qwen3:8b`.

## What is shared

Your settings are the same on all of them, and kits that you made yourself come along with their files. If you change one setting on two computers, the newer change counts.

Accounts, keys, MCP servers, memory and the folders where agents may write stay on each computer. If a setting should differ on one, name it there in `/config` under "Settings for this computer alone".

If your other computers shouldn't use the local models of this one, turn off "Lend local models" in its `/config`. If they shouldn't start sessions on it, turn off "Sessions from your other machines".

## From a shell

If furb is installed on a server you can reach over SSH, put `--at` and the name of the server in front of any command. A computer from `/fleet` works the same way, and without SSH:

```sh
furb --at my-server begin review --in my-project
```

`furb --at NAME update` updates furb over there.

## Windows, after a restart

furb runs in WSL there, and Windows starts WSL only when somebody opens it. To have furb back after every restart, before anyone signs in, type `/fleet` in furb and run this once in PowerShell as administrator:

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

This also keeps WSL running when you close its last window. To undo it, run `Stop-ScheduledTask furb` and then `Unregister-ScheduledTask furb`.
