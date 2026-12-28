#!/bin/sh
# Installs furb for the person who runs it, brings a newer one, and with --remove takes it away again. release/make.py writes into it which release it is, with the sha256 of each archive.
# Each furb stands whole in a folder of its own and one link names the newest, so what is open keeps its files until it has gone over.
set -eu
FROM='@FROM@' NEW='@NAME@' SUMS='@SUMS@' MARK='# from the installer of furb'

fail() { printf 'furb: %s\n' "$*" >&2; exit 1; }
sum() { if command -v sha256sum > /dev/null; then sha256sum < "$1"; else shasum -a 256 < "$1"; fi | cut -c 1-64; }

system() {
  on=$(uname -sm)
  [ "$on" != "Darwin x86_64" ] || [ "$(sysctl -n sysctl.proc_translated 2> /dev/null)" != 1 ] || on="Darwin arm64"  # a shell that runs translated on Apple silicon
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

ours() { grep -qsF com.github.uael.furb "$APP/Contents/Info.plist"; }

# What this furb has that the one before had not, by the titles of its commits.
news() {
  awk -v old="$1" '
    $1 == old { found = 1; exit }
    { $1 = ""; if ($2 == "fix:") mends++; else if (++many <= 8) line[many] = $0 }
    END {
      if (!found || !many && !mends) exit
      print "New since the one before:"
      for (n = 1; n <= many && n <= 8; n++) print "  -" line[n]
      if (many > 8) print "  and " many - 8 " more"
      if (mends) print "  and " mends " repaired"
    }' "$DATA/$NEW/changes"
}

install() {
  system
  before=$(readlink "$LINK" 2> /dev/null || :)
  case $before in "$DATA"/*) before=${before%/furb} ;; *) [ ! -e "$LINK" ] && [ ! -L "$LINK" ] || fail "$LINK is there already and does not come from here. Move it away, and run the same line again" ;; esac
  mkdir -p "$DATA" "$BIN"
  if [ ! -d "$DATA/$NEW" ]; then
    new=$(mktemp -d "$DATA/.new.XXXXXX"); trap 'rm -rf "$new"' EXIT; trap 'exit 1' HUP INT TERM
    echo "furb ${NEW%-*} comes from $FROM"
    curl -fsSL --retry 3 -o "$new/furb.tar.gz" "$FROM/furb-$target.tar.gz" || fail "$FROM/furb-$target.tar.gz did not come, and nothing changed here. Run the same line again"
    [ "$(sum "$new/furb.tar.gz")" = "$wanted" ] || fail "the archive that came is not the one of this release, so it was thrown away and nothing changed here. Run the same line again"
    mkdir "$new/furb"; tar -xzf "$new/furb.tar.gz" -C "$new/furb"
    "$new/furb/furb" --version > /dev/null || fail "the furb of this release does not run on this machine, and nothing changed here"
    mv "$new/furb" "$DATA/$NEW"
  fi
  ln -s "$DATA/$NEW/furb" "$BIN/.furb.$$"; mv -f "$BIN/.furb.$$" "$LINK"  # in one step, so each moment has a furb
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
  if [ "$before" = "$DATA/$NEW" ]; then echo "furb ${NEW%-*} stands here already, and it is the one of this release"
  elif [ -n "$before" ]; then
    kits=${FURB_HOME:-$HOME/.furb/home}/kits  # the kit that asks Claude had another name up to 0.5.0
    if grep -qs uael/furb-subscription "$kits/subscription/.git/config" && [ ! -e "$kits/claude-cli" ]; then
      mv "$kits/subscription" "$kits/claude-cli"; git -C "$kits/claude-cli" remote set-url origin https://github.com/uael/furb-claude-cli || :
      for file in "$kits/../furb.toml" "$kits"/../projects/*/furb.toml; do
        ! grep -qs 'kits\.subscription' "$file" || { rest=$(sed 's/^\( *\[*kits\.\)subscription\([].]\)/\1claude-cli\2/' "$file"); printf '%s\n' "$rest" > "$file"; }  # into the file that stands, which can be a link
      done
    fi
    "$LINK" restart > /dev/null 2>&1 || :  # what runs goes on in the newer one
    used=$({ ls -l /proc/[0-9]*/exe || :; /usr/sbin/lsof -c furb -a -d txt -Fn || :; } 2> /dev/null)  # a daemon of another FURB_HOME begins no reply without its files
    for one in "$DATA"/*/; do case "$DATA/$NEW/ $before/ $used" in *"$one"*) ;; *) rm -rf "$one" ;; esac; done  # that of a moment ago stays for what is open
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
        mkdir -p "$(dirname "$file")"
        case $file in *.fish) line='fish_add_path "$HOME/.local/bin"' ;; *) line='export PATH="$HOME/.local/bin:$PATH"' ;; esac
        [ -z "$(tail -c 1 "$file" 2> /dev/null)" ] || echo >> "$file"  # its last line can lack an end
        printf '%s  %s\n' "$line" "$MARK" >> "$file"
        echo "$file puts it into the PATH of each new terminal"
      fi
      echo "Next: open a new terminal, go to a folder of yours and type  furb$app"
      echo "In this terminal its name is  $LINK" ;;
  esac
}

remove() {
  case "$(readlink "$LINK" 2> /dev/null || :)" in "$DATA"/*) ;; *) fail "no furb stands here that this script brought" ;; esac
  works=$("$LINK" sessions 2> /dev/null | awk '$2 == "works" { print "  " $1 }')
  [ -z "$works" ] || fail "these sessions still work, and nothing was taken away. End each one by  furb end NAME  and run the same line again:
$works"
  "$LINK" restart > /dev/null 2>&1 || :  # that ends the daemon, and nothing begins one after it
  rm -f "$LINK"; rm -rf "$DATA" "$HOME/.cache/furb/made"; ! ours || rm -rf "$APP"
  file=$(shell_file)
  if grep -qsF "$MARK" "$file"; then rest=$(grep -vF "$MARK" "$file" || :); printf '%s\n' "$rest" > "$file"; fi  # into the file that stands, which can be a link
  echo "furb is gone from this machine. Your sessions and settings stay in ${FURB_HOME:-$HOME/.furb}"
}

main() {
  [ "$(id -u)" != 0 ] || [ -z "${SUDO_USER:-}" ] || fail "run it without sudo: it goes into your own folders and needs no right of root"
  DATA=${XDG_DATA_HOME:-$HOME/.local/share}/furb BIN=$HOME/.local/bin; LINK=$BIN/furb APP=$HOME/Applications/furb.app
  case "$*" in "") install ;; --remove) remove ;; *) fail "it takes no word but --remove" ;; esac
}

main "$@"  # last, so half a script that came does nothing
