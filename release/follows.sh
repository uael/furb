#!/bin/sh
# What of release/ready.py comes into a furb by itself, and what stays away and says why. `gh` answers from files here.
#   python3 -B check/door.py sh release/follows.sh
set -eu
[ -n "${DOOR:-}" ] || { echo "It installs into \$HOME: run it behind check/door.py" >&2; exit 1; }
root=$(cd "$(dirname "$0")/.." && pwd) at=$HOME/at; tree=$at/tree k=$at/furb-k furb=$HOME/.local/bin/furb
unset FURB_HOME FURB_ROOT; export PATH="$at/bin:$PATH"
wants() { said=$(cd "$at" && sh -c "$1" 2>&1 || :); case $said in *"$2"*) echo "holds: $3" ;; *) echo "RED: $3. Wanted '$2' and got: $said"; exit 1 ;; esac; }
commits() { echo "$2" >> "$1/README.md"; git -C "$1" add -A; git -C "$1" commit -qm "$2"; }
packs() { python3 -B "$tree/release/make.py" join "$at/parts" "$at/run$1" "file://$at/run$1" > /dev/null; git -C "$tree" log -1 --format="%H $1"; }

mkdir -p "$at/bin" "$k" "$HOME/.furb/home/kits"
git config --global user.name a; git config --global user.email a@b.c; git config --global url."$tree".insteadOf https://github.com/uael/furb2.git
git clone -q --shared "$root" "$tree"; cp "$root"/release/*.* "$tree/release"; commits "$tree" "What lies open"
case $(uname -sm) in "Darwin arm64") target=aarch64-apple-darwin ;; *) target=$(uname -m | sed 's/arm64/aarch64/')-unknown-linux-musl ;; esac
mkdir -p "$at/parts/$target/interpreter"; cp "${FURB_PLAYED:-$root/target/debug/furb}" "$at/parts/$target/furb"
cp "$root/interpreter/interpreter.wasm" "$root/interpreter/library.json" "$at/parts/$target/interpreter"
printf '%s\n' '#!/bin/sh' "cd $at" 'case "$*" in *status=success*) cat green ;; api*) cat newest 2> /dev/null || cat green ;; *) cp -R "run$3" tree/target/ready/out ;; esac' > "$at/bin/gh"; chmod +x "$at/bin/gh"
git -C "$k" init -q; echo 'description = "A kit"' > "$k/kit.toml"; echo '"""k: a kit."""' > "$k/agent.py"; : > "$k/check.py"; commits "$k" "A kit"; git clone -q "$k" "$HOME/.furb/home/kits/k"
ready="uv run -q --no-project -p 3.14 --with pyte python -B $tree/release/ready.py"

packs 1 > "$at/green"
wants "sh run1/install.sh; $furb begin one && $furb run one 'kept = 41'; $ready" "Nothing new" "what he has stays while nothing newer is green"
commits "$tree" "A door that opens"; packs 2 > "$at/green"; echo "import os; exit(os.readlink('$furb'))" > "$k/check.py"; commits "$k" "A kit that breaks"
wants "$ready 2>&1 | tee said" "- A door that opens" "a green commit comes, and says what is new"
wants "readlink $furb; $furb run one 'print(kept + 1)'" "$(cut -c 1-9 "$at/green")/furb
42" "it is the furb of that very commit, and his session goes on in it"
wants "cat said; git -C ~/.furb/home/kits/k log -1 --format='here is: %s'" "$(cut -c 1-9 "$at/green")/furb
here is: A kit" "a kit is tried in that furb, and one whose check is red stays as it was"
: > "$k/check.py"; commits "$k" "A kit that holds"; commits "$tree" "A door that breaks"; packs 3 > "$at/newest"
wants "$ready" "- A kit that holds" "its next commit that holds comes"
wants "readlink $furb" "$(cut -c 1-9 "$at/green")" "a red commit does not come"
commits "$tree" "A door that nobody packed"; git -C "$tree" log -1 --format="%H 4" > "$at/green"
wants "$ready" "stays away: cp: " "one with no archive says so"
sed -i.bak 's/^const VERSION: i64 = .*/const VERSION: i64 = 9999;/' "$tree/crates/furb-log/src/lib.rs"; commits "$tree" "A log of another form"; packs 5 > "$at/green"
wants "$ready" "opens in no other furb" "one whose log has another form waits for his word"
rm "$at/green"
wants "$ready; $furb run one 'print(kept + 2)'" "GitHub gives no answer: cat: green: No such file or directory
43" "with no answer from GitHub nothing changes"
