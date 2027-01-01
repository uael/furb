#!/bin/sh
# Installs furb as a stranger does, in a home of its own.
#   release/try.sh [DIR]    DIR is one of release/make.py, else it makes one from target/debug/furb.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
at=$(mktemp -d /tmp/fi.XXXXXX 2> /dev/null || mktemp -d "${TMPDIR:?}/fi.XXXXXX"); at=$(cd "${at:?}" && pwd -P)  # one after the other: `cd ""` stays where it is, and the end takes this folder away
his() { env -i HOME="$at/h" PATH=/usr/bin:/bin:/usr/sbin:/sbin SHELL=/bin/sh TERM=dumb LANG=C.UTF-8 sh -c "cd ~/p; $1" 2>&1; }
trap 'his "~/.local/bin/furb restart" > /dev/null || :; FURB_ASKED=1 rm -rf "$at"' EXIT
. "$root/release/shared.sh"

mkdir -p "$at/h/p" "$at/kit"; printf '#!/bin/sh\n: ${FURB_ASKED:?into the trash}; exec /bin/rm "$@"' > "$at/kit/rm"; chmod +x "$at/kit/rm"
if [ $# = 0 ]; then
  parts; python3 -B "$root/release/make.py" join "$at/parts" "$at/new" "file://$at/new"
else mkdir "$at/new"; cp "$1"/* "$at/new"; sed "s|^FROM='[^']*'|FROM='file://$at/new'|" "$1/install.sh" > "$at/new/install.sh"; fi
old=$(git -C "$root" log --first-parent --format=%h --abbrev=9 -1 --skip 3)
sed "s/ NEW='[^']*'/ NEW='0.0.1-$old'/" "$at/new/install.sh" > "$at/new/old.sh"
sed -e "s/ NEW='[^']*'/ NEW='9.9.9-bad'/" -e "s/[0-9a-f]\{64\}/0000/" "$at/new/install.sh" > "$at/new/bad.sh"

wants "sh $at/new/old.sh" "Next: open a new terminal" "one command installs it"
wants ". ~/.profile; furb begin one && furb run one 'kept = 41'; furb run one 'print((await bash(\"command -v rm\")).split(), kept + 1)'" "daemon/bin/rm'] 42" "a new terminal finds it, and a session of it runs a program"
walled="letters: b"; ! /usr/bin/sandbox-exec -p "(version 1)(allow default)" /usr/bin/true 2> /dev/null || walled="not permitted"  # none stands on Linux or in another one
wants ". ~/.profile; mkdir ~/letters; furb begin two; furb run two 'await call(\"furb\", {\"do\": \"set\", \"name\": \"outside\", \"value\": [], \"place\": \"person\"}); own = program.set(\"\"); a = bash(\"echo a > ~/letters/b\", ok=None); program.reset(own); print(await a)'; furb end two; echo letters: \$(ls ~/letters)" "$walled" "a command of an agent changes nothing outside of its project where a wall stands"
wants "cp -R ~/.local/share/furb/0.0.1-$old ~/.local/share/furb/0.0.0-kept; export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb begin k && ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 4)'" 44 "another FURB_HOME runs from an older one"
wants "PATH=$at/kit:\$PATH sh $at/new/install.sh" "New since the one before:" "a newer one says what changed, also past the rm of a guard"
wants "export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 5)'; ~/.local/share/furb/0.0.0-kept/furb restart" 45 "the older one stays while something runs from it"
wants "readlink ~/.local/bin/furb; . ~/.profile; furb run one 'print(kept + 2)'" 43 "the session goes on in the newer one with all that it held"
if [ $# = 0 ] || [ $target != aarch64-apple-darwin ] || ! ${APP:-true}; then app="No such file"
elif [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 26 ]; then app="The app needs macOS 26"
else app="it is whole"; fi  # APP=false is a release that brings none
wants "sh $at/new/install.sh; ls ~/Applications && codesign -v --strict ~/Applications/*.app && echo it is whole" "$app" "the app is right"
wants "sh $at/new/old.sh; sh $at/new/install.sh" "stands here already" "an older one changes nothing, nor does the same one again"
printf '#!/bin/sh\ncd ~/.local/share/furb; [ -s .new.*/furb/furb ] && [ ! -s "$(readlink ~/.local/bin/furb)" ] && : > ~/laid' > "$at/kit/sync"; chmod +x "$at/kit/sync"  # then new files, since Linux lets nobody write into a program that still ends
wants ". ~/.profile; furb restart; find ~/.local/share/furb -type f -exec install -m 755 /dev/null {} \;; PATH=$at/kit:\$PATH sh $at/new/install.sh; rm ~/laid && furb run one 'print(kept + 3)'" 44 "a power cut leaves no empty furb behind a name, and the same line mends one"
wants "sh $at/new/bad.sh; . ~/.profile; furb --version" "thrown away and nothing changed" "an archive that is not the one of the release is refused"
wants ". ~/.profile; furb begin 'a {b}' && furb run 'a {b}' 'bash(\"sleep 99\"); await bash(\"sleep 1\")'; sh $at/new/install.sh --remove 2>&1 | sed -n 's/^  a {b}:  //p' | sh && PATH=$at/kit:\$PATH sh $at/new/install.sh --remove && ! grep installer ~/.profile && echo it is clean" "it is clean" "it stays while a session has a command at work, goes by what it says then, and ~/.profile names it no more"
[ -n "$(ls "$at/h/.furb/home/sessions")" ] && [ ! -e "$at/h/.local/share/furb" ] && [ ! -e "$at/h/Applications/furb.app" ] && echo "holds: his sessions stay, and nothing else"

# Now all of it, as somebody who had more than one home, shell and guest, with a window open and a command at work
printf '%s\n' '#!/usr/bin/env python3
import os, pty, sys
if sys.argv[1] == "-": os.setsid(); os.execvp(sys.argv[2], sys.argv[2:])
child, fd = pty.fork()
if not child: os.execvp(sys.argv[2], sys.argv[2:])
said = seen = b" "
while said:
  try: said = os.read(fd, 9999)
  except OSError: break  # so ends a terminal on Linux
  os.write(1, said); seen = (seen + said)[-20:]
  if seen.endswith(b"all of it: "): os.write(fd, sys.argv[1].encode() + b"\n")
sys.exit(os.waitpid(child, 0)[1] >> 8)' > "$at/kit/types"; chmod +x "$at/kit/types"
all() { echo "$at/kit/types $1 sh -c 'cat $at/new/install.sh | FURB_HOME=${2:-~/k} sh -s -- --remove-all'"; }  # `-` is an agent, with no terminal
wants "rm -rf letters ../letters; echo 'alias a=b' > ~/.zshrc; for one in sh zsh; do SHELL=/bin/\$one sh $at/new/install.sh; done; mkdir -p ~/.ssh ~/.cache/furb-voice ~/Library/LaunchAgents ~/.furb/home/kits/a ~/.furb/home/providers/keys; printf 'ssh-ed25519 mine\nrestrict,command=\"furb link\" ssh-ed25519 his furb:@ada\n' > ~/.ssh/authorized_keys; echo '<plist/>' > ~/Library/LaunchAgents/furb.a.plist; echo key | tee ~/.furb/home/providers/keys/a.key > ~/.furb/home/providers/keys/a.lock; echo '# folder = \"~/.claude-two\"' >> ~/.furb/home/furb.toml; mv ~/k ~/large; ln -s large ~/k
  . ~/.profile; furb begin works && furb run works 'bash(\"exec sleep 4179\")' && { $at/kit/types '' sh -c 'stty cols 90 rows 30; exec furb works' < /dev/null > $at/seen 2>&1 & } && until grep -q works $at/seen; do sleep 0.2; done; pgrep -f 'sleep 417[9]' > /dev/null && echo all of it runs" "all of it runs" "a second first start, with all that a person adds to it"
wants "$(all -)" "only a person at a terminal can say yes to this, so nothing was deleted" "a command of an agent has no terminal for the yes"
wants "mkdir ~/sessions; $(all yes '~/'); rmdir ~/sessions" "$at/h holds your home folder, so nothing was deleted" "a home of furb that is his own folder is refused"
wants "mkdir -p ~/work/sessions; echo mine > ~/work/letter; $(all no '~/work'); rm -r ~/work" "and so all that stands in $at/h/work: letter sessions" "it names all that stands in a folder that he chose"
wants "$(all no); ls ~/.furb/home/providers/keys" "a.key" "any other word than yes deletes nothing"
wants "$(all yes) > $at/said; echo \"rows that say it: \$(grep -cE 'Sessions: [2-9].* Sign-ins: 1[.]|rm -rf .*/[.]claude-two' $at/said)\"; cat $at/said" "rows that say it: 2" "it says what goes, of each home, and names what stays"
left="find ~ -type f -o -type l | grep -vE '/com.apple.python/.*[.]framework/|/[.]motd_shown' | sort; cat ~/.zshrc ~/.ssh/authorized_keys; ls -A ~ | grep -vE 'Library|[.]motd_shown'; pgrep -lf 'sleep 417[9]|$at/h/[.]' || echo nothing runs"
stood="$at/h/.ssh/authorized_keys
$at/h/.zshrc
alias a=b
ssh-ed25519 mine
.ssh
.zshrc
p
nothing runs"
sleep 1; wants "$left" "$stood" "nothing of furb is left, and what was there before stays"
wants "sh $at/new/install.sh; $(all yes); echo 'export A # from the installer of furb' >> ~/.zshrc; $(all yes); $left" "$stood" "so it is where furb never ran, and where one row is all that was left"
