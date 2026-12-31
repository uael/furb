#!/bin/sh
# The short address of the installer: it brings that of the last release, whole, and runs it with the same words behind it
set -eu
from=https://github.com/uael/furb/releases/latest/download/install.sh
brought=$(curl -fsSL "$from") && [ -n "$brought" ] || { echo "furb: nothing was installed, since $from did not come. Run the same line again, or see https://www.githubstatus.com" >&2; exit 1; }
exec sh -c "$brought" furb "$@"
