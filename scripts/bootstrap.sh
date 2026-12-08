#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"
git submodule sync --recursive
git submodule update --init --recursive
test -f "$ROOT/sources/rustudio-upstream/Cargo.toml"
test -f "$ROOT/sources/android-fork/Cargo.toml"
printf '%s\n' "RuiOS source checkouts are ready."
