#!/usr/bin/env bash
# IEC 60870-5-104 against another implementation : lib60870 (MZ Automation),
# through the Python module c104 ; written independently of this package.
#
# Usage : ./tests/interop.sh [amc-binary]       (Linux, macOS)
# Env   : PY, a Python with c104 (default python3).
#
# Checks :
#   1. the package's client against a c104 station : STARTDT, general
#      interrogation, float / scaled / single point / time-tagged values,
#      a spontaneous change, commands confirmed, a command refused
#   2. c104's client against the package's simulator : STARTDT, its
#      interrogation (and clock sync), the CP56 time tag, a setpoint
#      confirmed and held by the simulator, a command refused

set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AMC="${1:-$(command -v amc)}"
PY="${PY:-python3}"
if ! "$PY" -c "import c104" 2>/dev/null; then echo "SKIP : $PY has no c104 (lib60870)"; exit 0; fi

DEV_TAG="v0.0.0-dev"; DEV_REV="localdev"
DEV_DIR="$HOME/.amalgame/packages/github.com/amalgame-lang/amalgame-iec104/${DEV_TAG}_${DEV_REV}"
rm -rf "$DEV_DIR" /tmp/amc-pkg-Iec104*
mkdir -p "$DEV_DIR"
cp "$ROOT/facade.am" "$ROOT/amalgame.toml" "$DEV_DIR/"
cp -r "$ROOT/runtime" "$DEV_DIR/runtime"
WORK="$(mktemp -d)"
trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$WORK" "$DEV_DIR"' EXIT
cd "$WORK"
printf '\n[dependencies.iec104]\ngit = "github.com/amalgame-lang/amalgame-iec104"\ntag = "%s"\n' "$DEV_TAG" > amalgame.toml
printf '\n[[package]]\nname = "iec104"\ngit  = "github.com/amalgame-lang/amalgame-iec104"\ntag  = "%s"\nrev  = "%s"\n' "$DEV_TAG" "$DEV_REV" > amalgame.lock
cp "$ROOT/tests/interop/i4_tool.am" .
if ! "$AMC" build i4_tool.am -o i4_tool > build.log 2>&1; then grep -iE "error|undefined" build.log | head; echo "FAIL build"; exit 1; fi

PASS=0; FAIL=0
count() { PASS=$((PASS + $(grep -c '^\[PASS\]' "$1"))); FAIL=$((FAIL + $(grep -c '^\[FAIL\]' "$1"))); grep -E '^\[(PASS|FAIL)\]' "$1" | sed 's/^/  /'; }
PORT=12411

echo "── the package's client, c104 (lib60870)'s server"
"$PY" "$ROOT/tests/interop/peer.py" server $PORT > peer.log 2>&1 & P=$!
for i in $(seq 50); do grep -q ready peer.log && break; sleep 0.1; done
timeout 60 ./i4_tool client $PORT > out.log 2>&1
kill $P 2>/dev/null; wait $P 2>/dev/null
count out.log

echo "── c104 (lib60870)'s client, the package's simulator"
PORT=12413
./i4_tool server $PORT > out.log 2>&1 & T=$!
for i in $(seq 50); do grep -q ready out.log && break; sleep 0.1; done
timeout 60 "$PY" "$ROOT/tests/interop/peer.py" client $PORT > peer.log 2>&1
wait $T
count peer.log
count out.log
grep -E "Traceback|Error" peer.log | head -5

echo ""
echo "PASS: $PASS | FAIL: $FAIL"
[ $FAIL -eq 0 ] && [ $PASS -gt 0 ]
