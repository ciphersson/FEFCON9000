#!/usr/bin/env bash
# FEFCON9000 v0.1.0-alpha - Native Linux Build Script (x86_64)
# Author: Frank Forrester (http://frankforrester.com)
# GitHub: https://github.com/ciphersson | FEF9: https://github.com/ciphersson/FEF9
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

FEF9C="${FEF9C:-fef9c}"
CLANG="${CLANG:-clang}"
OUT_DIR="$ROOT/dist/linux"
mkdir -p "$OUT_DIR"

echo "[1/3] Emitting LLVM 20 IR (x86_64-unknown-linux-gnu)..."
"$FEF9C" emit-ir src/main_linux.fef9 --target=x86_64-unknown-linux-gnu -o "$OUT_DIR/fefcon9000_linux.ll"

echo "[2/3] Compiling optimized AVX2/x86-64-v3 object..."
"$CLANG" -O3 -march=x86-64-v3 -fPIC -ffp-contract=fast -fno-math-errno -Wno-override-module \
    --target=x86_64-unknown-linux-gnu \
    -c "$OUT_DIR/fefcon9000_linux.ll" -o "$OUT_DIR/fefcon9000_linux.o"

echo "[3/3] Linking native Linux ELF binary..."
gcc "$OUT_DIR/fefcon9000_linux.o" -o "$OUT_DIR/fefcon9000-linux" -lpthread -lm -ldl

chmod +x "$OUT_DIR/fefcon9000-linux"
echo "Built: $OUT_DIR/fefcon9000-linux"
"$OUT_DIR/fefcon9000-linux" selftest
