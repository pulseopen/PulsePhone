#!/bin/sh
# Rule check of the module boards, including a comparison with their schematics. Usage: check_board.sh <outdir> <module>...
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; O="$(cygpath -m "$1")"; shift; cd "$(dirname "$0")/.."
for m in "$@"; do
  "$K" pcb drc --schematic-parity --severity-all --units mm -o "$O/$m-drc.rpt" "$m/$m.kicad_pcb" | grep -i found
  for s in top:F.Cu,F.Mask,F.SilkS,Edge.Cuts bottom:B.Cu,B.Mask,B.SilkS,Edge.Cuts; do
    "$K" pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet -l "${s#*:}" -o "$O/$m-${s%%:*}.svg" "$m/$m.kicad_pcb" >/dev/null
  done
  "$K" pcb render --side top -w 1400 --height 1000 -o "$O/$m-3dtop.png" "$m/$m.kicad_pcb" >/dev/null 2>&1
  "$K" pcb render --side bottom -w 1400 --height 1000 -o "$O/$m-3dbot.png" "$m/$m.kicad_pcb" >/dev/null 2>&1
done
