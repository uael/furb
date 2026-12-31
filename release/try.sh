#!/bin/sh
# Installs furb as a stranger does, in a home of its own.
#   release/try.sh [DIR]    DIR is one of release/make.py, else it makes one from target/debug/furb.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
at=$(mktemp -d /tmp/fi.XXXXXX 2> /dev/null || mktemp -d "${TMPDIR:?}/fi.XXXXXX"); at=$(cd "${at:?}" && pwd -P)  # one after the other: `cd ""` stays where it is, and the end takes this folder away
his() { env -i HOME="$at/h" PATH=/usr/bin:/bin:/usr/sbin:/sbin SHELL=/bin/sh TERM=dumb LANG=C.UTF-8 sh -c "cd ~/p; $1" 2>&1; }
trap 'his "~/.local/bin/furb restart" > /dev/null || :; rm -rf "$at"' EXIT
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
wants "sh $at/new/bad.sh; . ~/.profile; furb --version" "thrown away and nothing changed" "an archive that is not the one of the release is refused"
wants ". ~/.profile; furb begin 'a {b}' && furb run 'a {b}' 'bash(\"sleep 99\"); await bash(\"sleep 1\")'; sh $at/new/install.sh --remove 2>&1 | sed -n 's/^  a {b}:  //p' | sh && PATH=$at/kit:\$PATH sh $at/new/install.sh --remove && ! grep installer ~/.profile && echo it is clean" "it is clean" "it stays while a session has a command at work, goes by what it says then, and ~/.profile names it no more"
[ -n "$(ls "$at/h/.furb/home/sessions")" ] && [ ! -e "$at/h/.local/share/furb" ] && [ ! -e "$at/h/Applications/furb.app" ] && echo "holds: his sessions stay, and nothing else"
