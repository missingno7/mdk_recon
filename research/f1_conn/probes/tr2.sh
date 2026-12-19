#!/bin/bash
# tr2.sh BODYFILE#k NAME : make TU, both traces, summary vs base
cd /d/Prog/mdk_recon
python build/f1_conn/mk.py "$1" build/f1_conn/tu/$2.c >/dev/null
python tools/wcctrace.py build/f1_conn/tu/$2.c check_connect_ --tu src/main/traverse.c --full --scratch build/f1_conn/wt --out build/f1_conn/tr_$2.json > build/f1_conn/tr_$2.txt 2>&1
rm -rf build/f1_conn/ss_$2
python -B research/stackslots/trace.py build/f1_conn/tu/$2.c --as-name main/traverse.c --out build/f1_conn/ss_$2 >/dev/null 2>&1
python build/f1_conn/an.py build/f1_conn/tr_$2.json > build/f1_conn/an_$2.txt
python build/f1_conn/cmp.py $2
