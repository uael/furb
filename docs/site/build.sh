#!/bin/sh
# build.sh OUT: the whole website into OUT, as the push puts it online
set -e
here=$(cd "$(dirname "$0")" && pwd) docs=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$1"
cp -R "$here"/*.html "$here"/*.css "$here"/*.js "$here"/*.png "$here"/*.svg "$here/install.sh" "$here/setup.md" "$here/fonts" "$here/play" "$1"
if command -v uv > /dev/null; then uv run -q --no-project -p 3.14 --with markdown==3.9 python -B "$here/pages.py" "$docs" "$1"
else python3 -m venv "$1.venv" && "$1.venv/bin/pip" install -q markdown==3.9 && "$1.venv/bin/python" -B "$here/pages.py" "$docs" "$1"; fi
