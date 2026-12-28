#!/bin/sh
# Runs KiCad's electrical check and exports parts lists, netlists and PDFs into $1
K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
for m in ir_mod audio display_adapter; do
  "$K" sch erc --severity-all --exit-code-violations -o "$1/$m.rpt" modules/$m/$m.kicad_sch | head -1
  "$K" sch export netlist -o "$1/$m.net" modules/$m/$m.kicad_sch >/dev/null
  "$K" sch export pdf -o modules/$m/$m.pdf modules/$m/$m.kicad_sch >/dev/null
  "$K" sch export bom --fields 'Reference,QUANTITY,Value,MPN,Footprint,Voltage,Power' --labels 'Ref,Qty,Value,Part number,Footprint,Rating,Power' --group-by 'Value,Footprint' --exclude-dnp -o modules/$m/$m-parts.csv modules/$m/$m.kicad_sch >/dev/null
done
