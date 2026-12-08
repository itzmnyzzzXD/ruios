#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
UPSTREAM="$ROOT/sources/rustudio-upstream"

if [ ! -f "$UPSTREAM/Cargo.toml" ] || [ ! -f "$UPSTREAM/tools/ios/bundle.sh" ]; then
    "$ROOT/scripts/bootstrap.sh"
fi

if ! command -v rsvg-convert >/dev/null 2>&1; then
    echo "Missing rsvg-convert. Install it with: brew install librsvg" >&2
    exit 1
fi
if ! command -v xcodegen >/dev/null 2>&1; then
    echo "Missing XcodeGen. Install it with: brew install xcodegen" >&2
    exit 1
fi

mkdir -p "$ROOT/build"
rsvg-convert --width 1024 --height 1024 \
    --output "$ROOT/build/RuiOS-AppIcon.png" \
    "$ROOT/branding/RuiOS-AppIcon.svg"

python3 "$ROOT/scripts/prepare-ruios.py" \
    --upstream "$UPSTREAM" \
    --icon "$ROOT/build/RuiOS-AppIcon.png"

(
    cd "$UPSTREAM"
    IOS_BUNDLE_ID="${IOS_BUNDLE_ID:-com.itzmnyzzz.ruios}" \
    IOS_BUILD_NUMBER="${IOS_BUILD_NUMBER:-1}" \
    ./tools/ios/bundle.sh "$@"
)
