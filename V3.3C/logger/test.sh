#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined,address test.c -o "$tmp/test"
"$tmp/test" "$tmp/packets.bin"
python3 -B test.py "$tmp"
