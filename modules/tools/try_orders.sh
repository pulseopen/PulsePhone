#!/bin/sh
# Routes a board with many different net orders at once and lists the results. Usage: try_orders.sh <outdir> <module> <first> <last>
P="/c/Program Files/KiCad/10.0/bin/python.exe"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; T="$(cd "$(dirname "$0")" && pwd)"; O="$(cygpath -m "$1")"
one() { d="$O/try-$1-$2"; mkdir -p "$d"; LAYOUT_SEED=$2 LAYOUT_OUT="$d" timeout 170 "$P" "$T/layout_$1.py" > "$d/log" 2>&1
  "$K" pcb drc --severity-error --units mm -o "$d/drc" "$d/$1.kicad_pcb" > "$d/n" 2>&1; echo "$2 $(grep -oE '[0-9]+ (violations|unconnected)' "$d/n" | tr '\n' ' ') $(grep -E 'routed|not fin|no path' "$d/log")"; }
i=$3; while [ $i -le $4 ]; do one "$2" $i & i=$((i+1)); done; wait
