# usage: run.sh board   copper at 1 oz and 60 C: 0.565 mOhm per square
P="/c/Program Files/KiCad/10.0/bin/python.exe";B=$1;R=0.000565
go(){ "$P" dc/ras.py $B "$2" $3 dc/$1.bin "$4" "$5" 2>&1 | grep -E "WARN|rror"; ./dc/dc.exe dc/$1.bin $R > dc/$1.txt 2>&1; }
A3=$(seq -s, -f "A3.%g" 71 2 89)
go BAT BAT_POS .1 BT1.1 "1.59:U4.10,U4.11;1.31:U1.10,U1.11;1.79:L2.1" &
go V38 +3.7VBAT .1 U4.4,U4.5 "1.05:$A3" &
go V5 +5V .1 U3.5,U3.7 "0.4:J4.23,J4.31,J4.32;0.5:J5.2;0.2:F3.1;0.1:J3.13" &
go V33 +3.3V .1 U1.4,U1.5 "2.0:J9.2,J9.4,J9.72,J9.74" &
go NEG BAT_NEG .1 BT1.2 "4.7:Q1.4,Q1.7" &
go VBUS VBUS .1 J1.A4,J1.B4,J1.A9,J1.B9 "1.0:U5.4" &
PG() { for q in $2; do echo -n "$1.$q,"; done | sed 's/,$//'; }
A3G=$(PG A3 "9 10 15 21 24 27 33 34 39 44 45 51 57 63 68 74"); J9G=$(PG J9 "1 7 18 33 39 45 51 57 63 69 75")
go GND GND .15 Q2.4,Q2.7 "1.05:$A3G;0.54:U4.15,U4.2;2.0:$J9G;0.31:U1.15,U1.2;0.89:U3.2,U3.3;0.4:$(PG J4 '4 8 12 16 20 25');0.5:$(PG J5 '4 5 6 7 10 12')" &
go QD "Net-(Q1-D-Pad1)" .1 Q1.1,Q1.2,Q1.5,Q1.6 "4.7:Q2.1,Q2.2,Q2.5,Q2.6" &
wait
for k in BAT V38 V5 V33 NEG QD GND VBUS; do echo "== $k"; cat dc/$k.txt; done
