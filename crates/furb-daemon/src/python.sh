set -eu
# The python3 of macOS is but a question to install one, and a look at it puts that question on the screen.
works() {
  [ "$1" != /usr/bin/python3 ] || [ "$(uname)" != Darwin ] || xcode-select -p > /dev/null 2>&1 || return 1
  [ "$("$1" -c 'import sys; print(sys.version_info >= (3, 9))' 2> /dev/null)" = True ]  # a word of it, since an empty file, as a power cut leaves one, ends well too
}
at=$2/3.14.11
[ "$1" = fetch ] || { works "$(command -v python3)" || { works "$at/python/bin/python3" && echo "$at/python/bin"; }; exit; }
if ! works "$at/python/bin/python3"; then
  libc=gnu; for one in /lib/ld-musl-*; do [ ! -e "$one" ] || libc=musl; done
  case "$(uname -s) $(uname -m) $libc" in
    "Darwin arm64 gnu") for=aarch64-apple-darwin sum=31560ea435133f1f81691492e56a84471e618ce242a835eb87e24c79c57c993c ;;
    "Linux aarch64 gnu") for=aarch64-unknown-linux-gnu sum=0d5e1d3b73331d78d11d2d8653f20fb6efb1ac2fac62845cd7fdd87dc2da2758 ;;
    "Linux aarch64 musl") for=aarch64-unknown-linux-musl sum=a9c3edce9dbf8ebebabec2f3c4cae02953f2f4d85bb6d9ae1962bf614720a56e ;;
    "Linux x86_64 gnu") for=x86_64-unknown-linux-gnu sum=af8720bd1e0d71d84f3da6cbf0d8ac93fc1bc381e868f173c880a3f134bd0b19 ;;
    "Linux x86_64 musl") for=x86_64-unknown-linux-musl sum=9e78ba6b59e5d13fc9055d96908a6c15611e414d89ef9513debc6e5e7159f8f4 ;;
    *) echo "none is made for $(uname -sm)" >&2; exit 1 ;;
  esac
  mkdir -p "$2"; new=$(mktemp -d "$2/.new.XXXXXX"); trap 'rm -rf "$new"' EXIT
  curl -fsSL --retry 3 -o "$new/all" "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.14.11+20261215-$for-install_only_stripped.tar.gz"
  case "$(shasum -a 256 "$new/all" 2> /dev/null || sha256sum "$new/all")" in "$sum "*) ;; *) echo "what came is another file than the one that furb knows" >&2; exit 1 ;; esac
  mkdir "$new/it"; tar -xzf "$new/all" -C "$new/it"; sync; rm -rf "$at"; mv "$new/it" "$at"
  works "$at/python/bin/python3" || { echo "the one that came does not run here" >&2; exit 1; }
fi
echo "$at/python/bin"
