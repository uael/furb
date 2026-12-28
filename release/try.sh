#!/bin/sh
# Installs furb as a stranger does, in a home of its own: an older one, this one over it while a session is open, a damaged one, and takes it away again.
#   release/try.sh [DIR]    DIR is one of release/make.py. With none, as in first-minutes.install, it makes one from target/debug/furb.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
at=$(mktemp -d /tmp/fi.XXXXXX 2> /dev/null || mktemp -d "${TMPDIR:?}/fi.XXXXXX"); at=$(cd "${at:?}" && pwd -P)  # one after the other: `cd ""` stays where it is, and the end takes this folder away
his() { env -i HOME="$at/h" PATH=/usr/bin:/bin:/usr/sbin:/sbin SHELL=/bin/sh TERM=dumb LANG=C.UTF-8 sh -c "cd ~/p; $1" 2>&1; }
trap 'his "~/.local/bin/furb restart" > /dev/null || :; rm -rf "$at"' EXIT
. "$root/release/shared.sh"

mkdir -p "$at/h/p"
if [ $# = 0 ]; then
  parts; python3 -B "$root/release/make.py" join "$at/parts" "$at/new" "file://$at/new"
else mkdir "$at/new"; cp "$1"/* "$at/new"; sed "s|^FROM='[^']*'|FROM='file://$at/new'|" "$1/install.sh" > "$at/new/install.sh"; fi
old=$(git -C "$root" log --first-parent --format=%h --abbrev=9 -1 --skip 3)
sed "s/ NEW='[^']*'/ NEW='0.0.1-$old'/" "$at/new/install.sh" > "$at/new/old.sh"
sed -e "s/ NEW='[^']*'/ NEW='9.9.9-bad'/" -e "s/^\(SUMS='\)\{0,1\}[0-9a-f]\{64\} /0000 /" -e "s/SUMS='[0-9a-f]\{64\} /SUMS='0000 /" "$at/new/install.sh" > "$at/new/bad.sh"

wants "sh $at/new/old.sh" "Next: open a new terminal" "one command installs it"
wants ". ~/.profile; furb begin one && furb run one 'kept = 41'; furb run one 'print(kept + 1)'" 42 "a new terminal finds it, and a session of it runs a program"
his 'k=~/.furb/home/kits/subscription; git init -q $k; git -C $k remote add origin https://github.com/uael/furb-subscription; echo "title = \"Claude\"" > $k/kit.toml; : > $k/window.py; printf "[kits.subscription]\non = false\n" >> ~/.furb/home/furb.toml'
wants "cp -R ~/.local/share/furb/0.0.1-$old ~/.local/share/furb/0.0.0-kept; export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb begin k && ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 4)'" 44 "another FURB_HOME runs from an older one"
wants "sh $at/new/install.sh" "New since the one before:" "a newer one says what changed"
wants "ls ~/.furb/home/kits; cat ~/.furb/home/furb.toml" "$(printf 'claude-cli\n[kits.claude-cli]\non = false')" "the kit of Claude has its name of now, with its settings"
wants "export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 5)'; ~/.local/share/furb/0.0.0-kept/furb restart" 45 "the older one stays while something runs from it"
wants "readlink ~/.local/bin/furb; . ~/.profile; furb run one 'print(kept + 2)'" 43 "the session goes on in the newer one with all that it held"
if [ $# = 0 ] || [ $target != aarch64-apple-darwin ] || ! ${APP:-true}; then app="No such file"
elif [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 26 ]; then app="The app needs macOS 26"
else app="it is whole"; fi  # APP=false is a release that brings none
wants "sh $at/new/install.sh; ls ~/Applications && codesign -v --strict ~/Applications/*.app && echo it is whole" "$app" "the app is right"
wants "sh $at/new/install.sh" "stands here already" "the same one again changes nothing"
wants "sh $at/new/bad.sh; . ~/.profile; furb --version" "thrown away and nothing changed" "an archive that is not the one of the release is refused"
wants "sh $at/new/install.sh --remove; ls ~/.local/bin ~/.local/share/furb; cat ~/.profile; ls ~/.furb/home/sessions" "furb is gone" "it goes again"
case $said in *installer*) echo "RED: ~/.profile still names it: $said"; exit 1 ;; esac
[ -n "$(ls "$at/h/.furb/home/sessions")" ] && [ ! -e "$at/h/.local/share/furb" ] && [ ! -e "$at/h/Applications/furb.app" ] && echo "holds: his sessions stay, and nothing else"
