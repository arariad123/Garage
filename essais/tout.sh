#!/bin/sh
# Lance tous les essais l'un après l'autre et résume.
cd "$(dirname "$0")"
node t0_stock.js | tail -1
for t in t1_demarrage t2_scenario t3_deux_postes t4_reglages t5_moteur t6_volume t7_vraie_auth t8_tout_ouvrir t9_apparence_fiscal; do
  timeout 280 python3 $t.py > sortie_$t.txt 2>&1; code=$?
  echo "$t : code $code — $(grep -c '^  ok' sortie_$t.txt) ok, $(grep -c 'ÉCHEC' sortie_$t.txt) échec(s) $(grep -m1 'Traceback' sortie_$t.txt)"
  grep 'ÉCHEC' sortie_$t.txt | cut -c1-300
done
