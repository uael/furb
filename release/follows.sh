#!/bin/sh
# What of release/ready.py comes into a furb by itself, and what stays away and says why. `gh` answers from files here.
#   python3 -B check/door.py sh release/follows.sh runs     what a run at GitHub decides
#   python3 -B check/door.py sh release/follows.sh texts    what comes with no run, and what fails here
set -eu
[ -n "${DOOR:-}" ] || { echo "It installs into \$HOME: run it behind check/door.py" >&2; exit 1; }
root=$(cd "$(dirname "$0")/.." && pwd) at=$HOME/at; tree=$at/tree k=$at/furb-k furb=$HOME/.local/bin/furb
unset FURB_HOME FURB_ROOT; export PATH="$at/bin:$PATH"
his() { cd "$at" && sh -c "$1" 2>&1; }
. "$root/release/shared.sh"
commits() { echo "$2" >> "$1/README.md"; git -C "$1" add -A; git -C "$1" commit -qm "$2"; }
packs() { python3 -B "$tree/release/make.py" join "$at/parts" "$at/run$1" "file://$at/run$1" > /dev/null; git -C "$tree" log -1 --format="%H $1"; }

mkdir -p "$at/bin" "$k" "$HOME/.furb/home/kits"
git config --global user.name a; git config --global user.email a@b.c; git config --global url."$tree".insteadOf https://github.com/uael/furb.git
git clone -q --shared "$root" "$tree"; git -C "$tree" checkout -q -B main; cp "$root"/release/*.* "$tree/release"
sed -i.bak 's/^twice = .*/twice = play.play/; s/OVER\.replace/OVER.split("\\n\\n")[0].replace/' "$tree/release/ready.py"  # one story, once, shows it as well as four
commits "$tree" "What lies open"
parts
printf '%s\n' '#!/bin/sh' "cd $at" 'case "$*" in *status=success*) cat green ;; api*) cat reds 2> /dev/null || : ;; *) cp -R "run$3" tree/target/ready/out ;; esac' > "$at/bin/gh"; chmod +x "$at/bin/gh"
git -C "$k" init -q; echo 'description = "A kit"' > "$k/kit.toml"; echo '"""k: a kit."""' > "$k/agent.py"; : > "$k/check.py"; commits "$k" "A kit"; for kit in k z; do git clone -q "$k" "$HOME/.furb/home/kits/$kit"; done; git clone -q "$k" "$at/furb-own"; git clone -q "$at/furb-own" "$HOME/.furb/home/kits/own"; commits "$HOME/.furb/home/kits/own" "A line of his own"
ready="uv run -q --no-project -p 3.14 --with pyte python -B $tree/release/ready.py"

packs 1 > "$at/green"
wants "sh run1/install.sh; $furb begin one && $furb run one 'kept = 41'; $ready" "Nothing new" "what he has stays while nothing newer is green"

if [ "$1" = runs ]; then
commits "$tree" "A door that opens"; packs 2 > "$at/green"; echo "import os; exit(os.readlink('$furb'))" > "$k/check.py"; commits "$k" "A kit that breaks"
wants "$ready 2>&1 | tee said" "- A door that opens" "a green commit comes, and says what is new"
wants "readlink $furb; $furb run one 'print(kept + 1)'" "$(cut -c 1-9 "$at/green")/furb
42" "it is the furb of that very commit, and his session goes on in it"
wants "cat said; git -C ~/.furb/home/kits/k log -1 --format='here is: %s'" "$(cut -c 1-9 "$at/green")/furb
here is: A kit" "a kit is tried in that furb, and one whose check is red stays as it was"
echo "open('$at/played', 'w')" > "$k/check.py"; commits "$k" "A kit that holds"; commits "$tree" "A door that breaks"; packs 3 > "$at/newest"
wants "$ready" "- A kit that holds" "its next commit that holds comes"
wants "readlink $furb" "$(cut -c 1-9 "$at/green")" "a red commit does not come"
rm "$at/played"; commits "$k" "A page that says more"
wants "$ready; [ -e played ] || echo no check was played" "The kit z is new:
- A page that says more
no check was played" "kits of which the README alone is new come at once"
echo "import shutil; shutil.copy('$at/newest', '$at/green')" > "$k/check.py"; commits "$k" "A kit that plays for long"
wants "$ready" "- A kit that plays for long
A newer furb goes before the other kits" "a furb that turns green meanwhile goes before the next kit"
exit; fi

echo "# A line" >> "$tree/crates/furb-client/widgets/widgets.py"; commits "$tree" "A window with one line more"; git -C "$tree" log -1 --format=%H > "$at/reds"
wants "$ready" "Nothing new" "what the window alone draws stays away once its run is red"
rm "$at/reds"
wants "$ready" "- A window with one line more" "it comes before its run has ended"
wants "readlink $furb; $furb run one 'print(kept + 1)'" "$(git -C "$tree" log -1 --format=%h --abbrev=9)/furb
42" "it stands on the program that he had, and his session goes on in it"
echo "import pathlib, subprocess; at = pathlib.Path('$tree/crates/furb-client/widgets/widgets.py'); at.write_text(at.read_text() + '# Meanwhile' + chr(10)); subprocess.run(['git', '-C', '$tree', 'commit', '-qam', 'A window drawn meanwhile'], check=True)" > "$k/check.py"; commits "$k" "A kit that takes long"
wants "$ready" "- A kit that takes long
A newer furb goes before the other kits" "a change of the window goes before the next kit"
echo "// A line" >> "$tree/crates/furb/src/main.rs"; commits "$tree" "A door that nobody packed"; git -C "$tree" log -1 --format="%H 4" > "$at/green"
wants "$ready" "stays away: cp: " "one with no archive says so"
sed -i.bak 's/^  p = Pickler(.*/  own = {k: v for k, v in own.items() if not isinstance(v, types.FunctionType)}; &/' "$tree/crates/furb-agent/interpreter/crosses.py"; commits "$tree" "A door that forgets"; packs 5 > "$at/green"
wants "$ready" "with each name that his session holds" "one that loses a def of a session stays away, and says so"
rm "$at/green"
wants "$ready; $furb run one 'print(kept + 2)'" "GitHub gives no answer: cat: green: No such file or directory
43" "with no answer from GitHub nothing changes"
