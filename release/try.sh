#!/bin/sh
# Installs furb as a stranger does, in a home of its own: an older one, this one over it while a session is open, a damaged one, and takes it away again.
#   release/try.sh [DIR]    DIR is a release of release/make.py. With none it makes one from target/debug/furb
set -eu
root=$(cd "$(dirname "$0")/.." && pwd); 
at=$(mktemp -d /tmp/fi.XXXXXX 2> /dev/null || mktemp -d "${TMPDIR:?}/fi.XXXXXX"); at=$(cd "${at:?}" && pwd -P)  # one after the other: `cd ""` stays where it is, and the end takes this folder away
his() { env -i HOME="$at/h" PATH=/usr/bin:/bin:/usr/sbin:/sbin SHELL=/bin/sh TERM=dumb LANG=C.UTF-8 sh -c "cd ~/p; $1" 2>&1; }
trap 'his "~/.local/bin/furb restart" > /dev/null || :; rm -rf "$at"' EXIT
wants() { said=$(his "$1" || :); case $said in *"$2"*) echo "holds: $3" ;; *) echo "RED: $3. Wanted '$2' and got: $said"; exit 1 ;; esac; }

mkdir -p "$at/h/p"
case $(uname -sm) in "Darwin arm64") target=aarch64-apple-darwin ;; *) target=$(uname -m | sed 's/arm64/aarch64/')-unknown-linux-musl ;; esac
if [ $# = 0 ]; then
  mkdir -p "$at/parts/$target/interpreter"; cp "${FURB_PLAYED:-$root/target/debug/furb}" "$at/parts/$target/furb"
  brings=${FURB_INTERPRETER:-$HOME/.cache/furb/interpreter}; cp "$brings/interpreter.wasm" "$brings/library.json" "$at/parts/$target/interpreter"
  python3 -B "$root/release/make.py" join "$at/parts" "$at/new" "file://$at/new"
else mkdir "$at/new"; cp "$1"/* "$at/new"; sed "s|^FROM='[^']*'|FROM='file://$at/new'|" "$1/install.sh" > "$at/new/install.sh"; fi
old=$(git -C "$root" log --first-parent --format=%h --abbrev=9 -1 --skip 3)
sed "s/ NEW='[^']*'/ NEW='0.0.1-$old'/" "$at/new/install.sh" > "$at/new/old.sh"
sed -e "s/ NEW='[^']*'/ NEW='9.9.9-bad'/" -e "s/^\(SUMS='\)\{0,1\}[0-9a-f]\{64\} /0000 /" -e "s/SUMS='[0-9a-f]\{64\} /SUMS='0000 /" "$at/new/install.sh" > "$at/new/bad.sh"

wants "sh $at/new/old.sh" "Next: open a new terminal" "one command installs it"
wants ". ~/.profile; furb begin one && furb run one 'kept = 41'; furb run one 'print(kept + 1)'" 42 "a new terminal finds it, and a session of it runs a program"
wants "cp -R ~/.local/share/furb/0.0.1-$old ~/.local/share/furb/0.0.0-kept; export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb begin k && ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 4)'" 44 "another FURB_HOME runs from an older one"
wants "sh $at/new/install.sh" "New since the one before:" "a newer one says what changed"
wants "export FURB_HOME=~/k; ~/.local/share/furb/0.0.0-kept/furb run k 'print(40 + 5)'; ~/.local/share/furb/0.0.0-kept/furb restart" 45 "the older one stays while something runs from it"
wants "readlink ~/.local/bin/furb; . ~/.profile; furb run one 'print(kept + 2)'" 43 "the session goes on in the newer one with all that it held"
[ $# = 0 ] || [ $target != aarch64-apple-darwin ] || wants "codesign --verify --strict ~/Applications/furb.app && echo it is whole" "it is whole" "the app stands among his apps"
wants "sh $at/new/install.sh" "stands here already" "the same one again changes nothing"
wants "sh $at/new/bad.sh; . ~/.profile; furb --version" "thrown away and nothing changed" "an archive that is not the one of the release is refused"
wants "sh $at/new/install.sh --remove; ls ~/.local/bin ~/.local/share/furb; cat ~/.profile; ls ~/.furb/home/sessions" "furb is gone" "it goes again"
case $said in *installer*) echo "RED: ~/.profile still names it: $said"; exit 1 ;; esac
[ -n "$(ls "$at/h/.furb/home/sessions")" ] && [ ! -e "$at/h/.local/share/furb" ] && [ ! -e "$at/h/Applications/furb.app" ] && echo "holds: his sessions stay, and nothing else"
