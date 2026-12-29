#!/bin/sh
# build.sh OUT: the whole website into OUT, as the push puts it online
set -e
here=$(cd "$(dirname "$0")" && pwd) docs=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$1"
cp "$here"/*.html "$here"/*.css "$here"/*.js "$here"/*.webp "$here"/*.png "$here"/*.svg "$here"/*.woff2 "$docs/mark.svg" "$docs/window.webp" "$1"
if command -v uv > /dev/null; then uv run -q --no-project --with markdown==3.9 python "$here/pages.py" "$docs" "$1"
else python3 -m venv "$1.venv" && "$1.venv/bin/pip" install -q markdown==3.9 && "$1.venv/bin/python" "$here/pages.py" "$docs" "$1"; fi
