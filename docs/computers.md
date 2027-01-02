# Your phone and your other computers

furb can show the sessions of all your computers in one list, and you can open that list on your phone. A laptop can also use the local models of the PC at home, and an agent can build or test over there.

All of this goes through [Tailscale](https://tailscale.com/download), a private network between your own devices. Install it on each of them and sign in with the same account. You don't need SSH.

## On your phone

Type `/fleet` in furb, turn on "Access from your devices", and pick "Add a phone". It shows a code, and you point the camera of your phone at it. Your sessions are there in the browser, and you can read along, write to an agent, or answer a question that it asked. With [Dictation](https://github.com/uael/furb-dictation) you can speak there too.

To talk with an agent out loud, with the phone in your pocket, use [Voice](https://github.com/uael/furb-voice).

## On a second computer

Install furb there too and run `/fleet` on both. Each finds the other, and from then on the sessions of both are in one list.

To start one over there, pick the machine next to the folder before you write your first message, or type `/new @NAME`. It can use the Claude or ChatGPT account that you signed in to here, so you don't have to sign in over there. The request goes through this machine, which has to stay on.

Agents can use the other machine as well. They send it the files as they are now, and what an agent changes there comes back as a commit.

A model that runs there in Ollama, LM Studio or llama.cpp is in the list of F2, as `NAME/qwen3:8b`, and you can use it in a session here.

## What is shared

Your settings are the same on all of them, and kits that you made yourself come along with their files. If you change one setting on two computers, the newer change counts.

Accounts, keys, memory and the folders where agents may write stay on each computer. If a setting should differ on one, name it there in `/config` under "Settings for this computer alone". "Lend local models" and "Sessions from your other machines" turn off either one.

## From a shell

If furb is installed on a server you can reach over SSH, put `--at` and the name of the server in front of any command:

```sh
furb --at my-server begin review --in my-project
```

`furb --at NAME update` updates furb over there.

## Windows, after a restart

furb runs in WSL there, and Windows starts WSL only when somebody opens it. To have furb back after every restart, before anyone signs in, turn on `/fleet` in furb and run this once in PowerShell as administrator:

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

This also keeps WSL running when you close its last window. `Unregister-ScheduledTask furb` takes it back.
