#!/bin/sh
# Installs furb for the person who runs it, brings a newer one, with --remove takes it away again, and with --remove-all his sessions too. release/make.py writes into it which release it is, with the sha256 of each archive.
# Each furb stands whole in a folder of its own and one link names the newest, so what is open keeps its files until it has gone over.
set -eu
FROM='@FROM@' NEW='@NAME@' SUMS='@SUMS@' MARK='# from the installer of furb'; ROWS=$MARK

fail() { printf 'furb: %s\n' "$*" >&2; exit 1; }
sum() { if command -v sha256sum > /dev/null; then sha256sum < "$1"; else shasum -a 256 < "$1"; fi | cut -c 1-64; }

system() {
  on=$(uname -sm)
  [ "$on" != "Darwin x86_64" ] || [ "$(sysctl -n sysctl.proc_translated 2> /dev/null)" != 1 ] || on="Darwin arm64"  # a shell under Rosetta
  case $on in
    "Darwin arm64") target=aarch64-apple-darwin ;;
    "Linux aarch64" | "Linux arm64") target=aarch64-unknown-linux-musl ;;
    "Linux x86_64" | "Linux amd64") target=x86_64-unknown-linux-musl ;;
    MINGW* | MSYS* | CYGWIN*) fail "it runs in WSL, the Linux of Windows, and not in Windows itself. Type  wsl --install  in PowerShell, open the Ubuntu that this brings, and run the same line there" ;;
    *) target=none ;;
  esac
  wanted=$(printf '%s\n' "$SUMS" | sed -n "s/^\([0-9a-f]*\) $target\$/\1/p")
  [ -n "$wanted" ] || fail "this release has no program for this machine, which is $on. It has one for Macs with Apple silicon and for Linux on arm64 and x86_64"
}

# The file in which his shell learns its PATH. A login of bash reads the first of three alone, so a new one would shut out what he has.
shell_file() {
  case ${SHELL:-} in
    */zsh) echo "${ZDOTDIR:-$HOME}/.zshrc" ;;
    */fish) echo "${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/furb.fish" ;;
    */bash)
      [ "$(uname)" = Darwin ] || { echo "$HOME/.bashrc"; return; }
      for one in .bash_profile .bash_login .profile; do [ ! -r "$HOME/$one" ] || { echo "$HOME/$one"; return; }; done
      echo "$HOME/.bash_profile" ;;
    *) echo "$HOME/.profile" ;;
  esac
}

rm() { FURB_ASKED=1 command rm "$@"; }  # what goes here is of furb alone, so no kit lays it into the trash of the person
# Each session but one at rest, with what ends it: a command can run behind a pause or a question too. No quote of a text in JSON stands bare, so that parts them
works() { [ ! -d "${FURB_HOME:-$HOME/.furb/home}/sessions" ] || "$LINK" sessions --json 2> /dev/null | awk -v RS='[{]"id":"' 'NR > 1 && !/"does":"(rests|ended)"/ { match($0, /"name":"([^"\\]|\\.)*"/); print "  " substr($0, RSTART + 8, RLENGTH - 9) ":  furb end " substr($0, 1, 16) }'; }
ours() { grep -qsF com.github.uael.furb "$APP/Contents/Info.plist"; }

# Every file with a row of furb: one of a shell that he used once, and the ssh keys of his guests, which ROWS adds
marked() { grep -lsE "$ROWS" "${ZDOTDIR:-$HOME}/.zshrc" "${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/furb.fish" "$HOME/.bashrc" "$HOME/.bash_profile" "$HOME/.bash_login" "$HOME/.profile" "$HOME/.ssh/authorized_keys" || :; }
forgets() {
  marked | while IFS= read -r file; do
    rest=$(grep -vE "$ROWS" "$file" || :; echo .); rest=${rest%.}
    if [ -z "$rest" ] && { [ "${file##*/}" = furb.fish ] || grep -qF "$MARK, which made this file" "$file"; }; then rm -f "$file"; else printf %s "$rest" > "$file"; fi  # the file can be a link
  done
}

# What this furb has that the one before had not, by the titles of its commits.
news() {
  awk -v old="$1" '
    $1 == old { found = 1; exit }
    { $1 = ""; if ($2 == "fix:") mends++; else if (++many <= 8) lines = lines "\n  -" $0 }
    END {
      if (!found || !many && !mends) exit
      print "New since the one before:" lines
      if (many > 8) print "  and " many - 8 " more"
      if (mends) print "  and " mends " repaired"
    }' "$DATA/$NEW/changes"
}

install() {
  system
  before=$(readlink "$LINK" 2> /dev/null || :)
  case $before in "$DATA"/*) before=${before%/furb} ;; *) [ ! -e "$LINK" ] && [ ! -L "$LINK" ] || fail "$LINK is there already and does not come from here. Move it away, and run the same line again" ;; esac
  # By its commits, since what somebody built here has the number of the release before it
  ! sed 1d "$before/changes" 2> /dev/null | grep -q "^${NEW##*-} " || fail "this release is older than the furb here, ${before##*/}, so nothing changed. To go back, run  curl -fsSL $FROM/install.sh | sh -s -- --remove  and, in a new terminal, the same line again"
  mkdir -p "$DATA" "$BIN"
  new=""  # a power cut can leave each file there and empty, and an empty furb runs without a fault
  if ! "$DATA/$NEW/furb" --version > /dev/null 2>&1 || [ -n "$(find "$DATA/$NEW" -type f -size 0 ! -name NOTICES)" ]; then
    new=$(mktemp -d "$DATA/.new.XXXXXX"); trap 'rm -rf "$new"' EXIT; trap 'exit 1' HUP INT TERM
    echo "furb ${NEW%-*} comes from $FROM"
    curl -fsSL --retry 3 -o "$new/furb.tar.gz" "$FROM/furb-$target.tar.gz" || fail "$FROM/furb-$target.tar.gz did not come, and nothing changed here. Run the same line again"
    [ "$(sum "$new/furb.tar.gz")" = "$wanted" ] || fail "the archive that came is not the one of this release, so it was thrown away and nothing changed here. Run the same line again"
    mkdir "$new/furb"; tar -xzf "$new/furb.tar.gz" -C "$new/furb"
    "$new/furb/furb" --version > /dev/null || fail "the furb of this release does not run on this machine, and nothing changed here"
    sync  # its bytes reach the disk before its name
    rm -rf "${DATA:?}/$NEW"; mv "$new/furb" "$DATA/$NEW"
  fi
  ln -s "$DATA/$NEW/furb" "$LINK.$$"; mv -f "$LINK.$$" "$LINK"  # in one step, so each moment has a furb
  app=""
  if [ -d "$DATA/$NEW/furb.app" ]; then
    if [ "$(sw_vers -productVersion | cut -d. -f1)" -lt 26 ]; then
      ! ours || rm -rf "$APP"  # one of before does not understand this furb
      echo "The app needs macOS 26, so it is not here. In a terminal furb does the same"
    elif [ -e "$APP" ] && ! ours; then echo "$APP is not of furb and stays, so the app is in $DATA/$NEW"
    else  # a copy, since a Mac finds no app behind a link
      mkdir -p "${APP%/*}"; rm -rf "$APP.new"; cp -R "$DATA/$NEW/furb.app" "$APP.new"; rm -rf "$APP"; mv "$APP.new" "$APP"; app=", or open $APP"
    fi
  fi
  if [ -z "$new" ] && [ "$before" = "$DATA/$NEW" ]; then echo "furb ${NEW%-*} stands here already, and it is the one of this release"
  elif [ -n "$before" ]; then
    "$before/furb" restart > /dev/null 2>&1 || "$LINK" restart > /dev/null 2>&1 || :  # what runs goes on in the newer one. For an agent of furb the one that runs alone reaches its daemon
    used=$({ ls -l /proc/[0-9]*/exe || :; /usr/sbin/lsof -c furb -a -d txt -Fn || :; } 2> /dev/null)  # another home's daemon needs them
    for one in "$DATA"/*/; do case "$DATA/$NEW/ $before/ $used" in *"$one"*) ;; *) rm -rf "$one" ;; esac; done  # open windows use $before
    echo "furb ${NEW%-*} is here, and what is open goes on in it"; news "${before##*-}"
  else echo "furb ${NEW%-*} is here, in $DATA"; fi
  case ":$PATH:" in
    *":$BIN:"*)
      other=$(command -v furb || :)
      [ "$other" = "$LINK" ] || echo "Another furb comes first in your PATH: $other. This one is $LINK"
      echo "Next: go to a folder of yours and type  furb$app" ;;
    *)
      file=$(shell_file)
      if ! grep -qsF "$MARK" "$file"; then
        mkdir -p "$(dirname "$file")"; [ -e "$file" ] || MARK="$MARK, which made this file"
        [ -z "$(tail -c 1 "$file" 2> /dev/null)" ] || echo >> "$file"  # its last line can lack an end
        printf '%s  %s\n' 'export PATH="$HOME/.local/bin:$PATH"' "$MARK" >> "$file"  # fish reads it too
        echo "$file puts it into the PATH of each new terminal"
      fi
      echo "Next: open a new terminal, go to a folder of yours and type  furb$app"
      echo "In this terminal its name is  $LINK" ;;
  esac
}

remove() {
  case "$(readlink "$LINK" 2> /dev/null || :)" in "$DATA"/*) ;; *) fail "no furb stands here that this script brought" ;; esac
  works=$(works)
  [ -z "$works" ] || fail "these sessions still work or wait for you, and nothing was taken away. End each, and run the same line again:
$works"
  "$LINK" restart > /dev/null 2>&1 || :  # that ends the daemon, and nothing begins one after it
  rm -f "$LINK"; rm -rf "$DATA" "$HOME/.cache/furb/made"; ! ours || rm -rf "$APP"
  forgets
  echo "furb is gone from here, and your sessions and settings stay in ${FURB_HOME:-$HOME/.furb}. Install it again only in a new terminal"
}

# The number of each process that runs a program in one of these folders, or Python with one of its files
runs() {
  { printf '%s/\n' "$@"; echo; ls -l /proc/[0-9]*/exe || :; /usr/sbin/lsof -c furb -a -d txt -Fn || :; ps -axo pid=,args= || :; } 2> /dev/null | awk '
    !NF { told = 1; next }
    !told { at[$0]; next }
    /^p[0-9]+$/ { id = substr($0, 2) }
    match($0, "/proc/[0-9]+/exe -> ") { id = substr($0, RSTART + 6, RLENGTH - 14) }
    { for (one in at) if (/^ *[0-9]/ ? index($2, one) == 1 || $2 ~ /[Pp]ython/ && index($0, one) : index($0, one)) print /^ *[0-9]/ ? $1 : id }' | sort -u
}

# All of furb and all that he did in it. It takes what its list names, and reads the yes from the terminal, which a command of an agent has not
remove_all() {
  home=${FURB_HOME:-$HOME/.furb/home} app=com.github.uael.furb lib=$HOME/Library ROWS="$MARK|^restrict,command=.* furb:@"
  [ -d "$home/sessions" ] && home=${home%/} || home=$HOME/.furb/home
  within() { real=$1; shift; for got do [ -L "$got" ] || [ ! -d "$got" ] || case $real/ in "$(cd "$got" && pwd -P)"/*) return 0 ;; esac; done; return 1; }
  homes=$({ printf '%s\n' "$home" "$HOME/.furb/home"; ps -axo args= 2> /dev/null | sed -n "s|^$LINK keep \\(.*\\)/sessions/[^/]*/jobs/.*|\\1|p"; } | sort -u)  # and each other one with a command at work
  set -- ; his=; IFS='
'
  for one in "$HOME/.furb" $(printf '%s\n' "$homes" | sed 'p; s|$|/sessions|p; s|/sessions$|/providers|p; s|$|/keys|'); do  # each can be a link, as to a larger disk
    [ ! -L "$one" ] || [ -d "$one" ] || fail "$one leads to $(readlink "$one"), which is not there now, so nothing was deleted. Plug its disk in, or delete that link first"
    real=$(cd "$one" 2> /dev/null && pwd -P) || continue
    [ ! -L "$one" ] || set -- "$@" "$one"
    ! within "$real" "$@" || continue
    case $(cd && pwd -P)/ in "$real"/*) fail "$real holds your home folder, so nothing was deleted. Move what is of furb out of it first" ;; esac
    set -- "$@" "$real"
    [ "$one" = "$HOME/.furb" ] && [ ! -L "$one" ] || his="$his  and so all that stands in $real:$(ls -A "$real" | awk 'NR <= 40 { printf " %s", $0 } END { if (NR > 40) printf " and %d more", NR - 40 }')
"
  done
  unset IFS
  set -- "$@" "$HOME/.furb" "$DATA" "$HOME/.cache/furb" "$HOME"/.cache/furb-* "$lib"/LaunchAgents/furb.*.plist "$lib/Preferences/$app.plist" "$lib/Caches/$app" "$lib/HTTPStorages/$app" "$lib/WebKit/$app" "$lib/Saved Application State/$app.savedState"
  [ ! -d "$lib" ] || set -- "$@" "$lib/Caches/com.apple.python$HOME/.furb" "$lib/Caches/com.apple.python$DATA"  # where the Python of a Mac keeps what it made of our files
  case "$(readlink "$LINK" 2> /dev/null || :)" in "$DATA"/*) set -- "$@" "$LINK" ;; esac
  ! ours || set -- "$@" "$APP"
  for one do
    shift; if [ -e "$one" ] || [ -L "$one" ]; then set -- "$@" "$one"; fi
  done
  [ "$#$(marked)" != 0 ] || fail "nothing of furb is on this machine"
  many() { of=$1; shift; printf '%s\n' "$homes" | while IFS= read -r one; do (cd "$one/$of" 2> /dev/null && find "$(pwd -P)" -mindepth 1 "$@") || :; done | sort -u | wc -l | tr -d ' '; }
  echo "This deletes furb and all that you did in it, and nothing brings it back. Sessions: $(many sessions -maxdepth 1). Kits that you added: $(many kits -maxdepth 1). Sign-ins: $(many providers/keys -type f ! -name '*.lock'). Your settings go too, what runs ends, and these are deleted:"
  [ $# = 0 ] || printf '  %s\n' "$@" | sort -u
  printf %s "$his"
  marked | sed 's/.*/  the row of furb in &/'
  echo "This stays:"
  { printf '%s\n' "$@"; [ $# = 0 ] || find -H "$@" -maxdepth 3 -type l; } 2> /dev/null | sort -u | while IFS= read -r link; do
    [ -L "$link" ] && real=$(cd "$link" 2> /dev/null && pwd -P) || continue
    within "$real" "$@" || echo "  $real, to which $link leads"
  done
  [ -d "${FURB_HOME:-/}/sessions" ] || [ -z "${FURB_HOME:-}" ] || echo "  $FURB_HOME, which FURB_HOME names. No session of furb stands there now: is its disk plugged in?"
  echo "  .furb in a project of yours, which is part of that project"
  # Each of these bears FURB_JOB, and so do Docker and other apps of his that an agent once opened
  echo "  what an agent started and left running, such as a server or an app that it opened, until this machine restarts"
  sed -n -e 's|^ *spare *= *"\([^"][^"]*\)".*|  \1, your folder for backups, with a copy of each session|p' -e 's|.*"~/\(\.claude[^"/][^"]*\)".*|  ~/\1, a sign-in of Claude Code. To delete it:  rm -rf "$HOME/\1"|p' "$home/furb.toml" "$HOME/.furb/home/furb.toml" 2> /dev/null | sort -u
  ! command -v claude > /dev/null || echo "  Claude Code stays signed in, and the next furb uses that. To sign out:  claude auth logout"
  [ ! -e "$HOME/.codex/auth.json" ] || echo "  Codex stays signed in, and the next furb uses that. To sign out:  codex logout"
  { printf 'Type yes to delete all of it: ' > /dev/tty && read -r said < /dev/tty; } 2> /dev/null || fail "only a person at a terminal can say yes to this, so nothing was deleted"
  [ "$said" = yes ] || fail "nothing was deleted"
  printf '%s\n' "$homes" | while IFS= read -r FURB_HOME; do
    [ -d "$FURB_HOME/sessions" ] || continue  # one that is gone would be made anew
    export FURB_HOME; ids=$(works < /dev/null | sed 's/.*:  furb end //')
    [ -z "$ids" ] || "$LINK" end $ids < /dev/null > /dev/null 2>&1 || :
  done
  for how in "" "" TERM TERM KILL KILL; do  # what keeps a command ends it first, or it runs on: also one whose home is gone, or that takes no end
    kept=$(ps -axo pid=,args= 2> /dev/null | sed -n "s|^ *\\([0-9]*\\) $LINK keep .*|\\1|p"); [ -n "$kept" ] || break
    [ -z "$how" ] || ps -axo pid=,ppid= | awk -v kept=" $(echo $kept) " 'index(kept, " " $2 " ") { print $1 }' | while read -r one; do kill -s $how -- "-$one" 2> /dev/null || :; done
    sleep 1
  done
  launchctl bootout "gui/$(id -u)" "$lib"/LaunchAgents/furb.*.plist > /dev/null 2>&1 || :  # else it begins the way in again
  for how in ${1:+TERM TERM KILL}; do  # with no folder to look in every program would be one of furb
    ids=$(runs "$@"); [ -n "$ids" ] || break
    kill -s $how $ids 2> /dev/null || :; sleep 1
  done
  set -- "$@" "$HOME/.cache/furb"  # the daemon that was asked what runs can have made it anew
  [ "$(id -P 2> /dev/null | cut -d : -f 9)" != "$HOME" ] || { defaults delete $app; tccutil reset All $app; } > /dev/null 2>&1 || :  # a Mac takes both by the user and not by HOME
  rm -rf "$@" 2> /dev/null || { sleep 2; chmod -R u+w "$@" 2> /dev/null || :; rm -rf "$@"; } || fail "the rest did not go. Run the same line again"
  forgets
  rmdir "$lib/LaunchAgents" "${APP%/*}" "$BIN" "${DATA%/*}" "$HOME/.local" "$HOME/.cache" 2> /dev/null || :  # those that stand empty now
  echo "furb is gone, with all that stood on that list. Install it again only in a new terminal"
}

main() {
  [ "$(id -u)" != 0 ] || [ -z "${SUDO_USER:-}" ] || fail "run it without sudo: it goes into your own folders and needs no right of root"
  unset FURB_AT  # it speaks of this machine alone
  DATA=${XDG_DATA_HOME:-$HOME/.local/share}/furb BIN=$HOME/.local/bin; LINK=$BIN/furb APP=$HOME/Applications/furb.app
  case "$*" in "") install ;; --remove) remove ;; --remove-all) remove_all ;; *) fail "it takes no word but --remove, which keeps your sessions, and --remove-all" ;; esac
}

main "$@"  # last, so half a script that came does nothing
