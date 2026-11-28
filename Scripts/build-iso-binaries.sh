#!/bin/bash
# Build the Rust desktop binaries and Python applications staged into the live ISO.
# Fail fast: a bootable ISO must never be published with missing session binaries.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build/iso-stage"
RUST_BIN="$OUT/usr/local/bin"
PY_BIN="$OUT/usr/bin"

rm -rf "$OUT"
mkdir -p "$RUST_BIN" "$PY_BIN"

if ! pkg-config --exists gtk4-layer-shell; then
    echo "==> Building gtk4-layer-shell dependency"
    mkdir -p "$ROOT/build"
    rm -rf "$ROOT/build/gtk4-layer-shell"
    git clone --depth 1 https://github.com/wmww/gtk4-layer-shell.git "$ROOT/build/gtk4-layer-shell"
    meson setup "$ROOT/build/gtk4-layer-shell/build" "$ROOT/build/gtk4-layer-shell" -Dvapi=false
    ninja -C "$ROOT/build/gtk4-layer-shell/build"
    sudo ninja -C "$ROOT/build/gtk4-layer-shell/build" install
    sudo ldconfig
fi

echo "==> Compiling Rust desktop components"
while IFS=: read -r crate bin; do
    [ -n "$crate" ] || continue
    echo "=> $crate ($bin)"
    (cd "$ROOT/$crate" && cargo build --release)
    artifact="$ROOT/$crate/target/release/$bin"
    if [ ! -x "$artifact" ]; then
        echo "ERROR: expected executable missing: $artifact" >&2
        exit 1
    fi
    install -m755 "$artifact" "$RUST_BIN/$bin"
done <<'COMPONENTS'
Desktop:pineapple-shell
Dock:pineapple-dock
Launcher:pineapple-launcher
Launchpad:pineapple-launchpad
Mission:pineapple-mission
Canopy:pineapple-canopy
Gestures:pineapple-gestures
Orchard:pineapple-orchard
COMPONENTS

echo "==> Installing Python applications"
find "$ROOT/Apps" -maxdepth 2 -type f -name '*.py' -exec install -m755 {} "$PY_BIN/" \;
install -m755 "$ROOT/Apps/Wallpaper/pineapple-wallpaper.py" "$PY_BIN/pineapple-wallpaper"
install -m755 "$ROOT/AI/pineapple-ai.py" "$PY_BIN/pineapple-ai"
install -m755 "$ROOT/AI/pineapple_ai.py" "$PY_BIN/pineapple_ai.py"
install -m755 "$ROOT/AI/pineapple-assistant.py" "$PY_BIN/pineapple-assistant"
install -m755 "$ROOT/AI/pineapple-voice.py" "$PY_BIN/pineapple-voice"
install -m755 "$ROOT/AI/voice.py" "$PY_BIN/voice.py"

echo "==> Checking staged required executables"
for bin in pineapple-shell pineapple-dock pineapple-launcher pineapple-launchpad pineapple-mission pineapple-canopy pineapple-gestures pineapple-orchard; do
    test -x "$RUST_BIN/$bin" || { echo "ERROR: missing staged binary $bin" >&2; exit 1; }
done
for bin in pineapple-wallpaper pineapple-ai; do
    test -x "$PY_BIN/$bin" || { echo "ERROR: missing staged app $bin" >&2; exit 1; }
done
test -f "$PY_BIN/pineapple_ai.py" || { echo "ERROR: missing pineapple_ai.py import module" >&2; exit 1; }
test -x "$PY_BIN/pineapple-assistant" || { echo "ERROR: missing Pineapple Assistant GUI" >&2; exit 1; }
test -x "$PY_BIN/pineapple-voice" || { echo "ERROR: missing optional voice CLI" >&2; exit 1; }
test -f "$PY_BIN/voice.py" || { echo "ERROR: missing voice module" >&2; exit 1; }

echo "==> Stage complete: $OUT"
find "$OUT" -type f -printf '%P\n' | sort
