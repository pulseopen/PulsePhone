#!/bin/sh
# Picture of both sides of a board. Usage: show.sh <outdir> <module> [width]
O="$1"; W=${3:-1300}; cd "$O"; echo "<body style='margin:0;background:#fff'><img src='$2-top.svg' style='width:${W}px'><img src='$2-bottom.svg' style='width:${W}px'>" > v.html
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless --disable-gpu --user-data-dir="$(cygpath -w "$O/../edge")" --window-size=${4:-1300,1700} --screenshot="$(cygpath -w "$O/$2.png")" "file:///$(cygpath -m "$O/v.html")" 2>/dev/null; sleep 2
