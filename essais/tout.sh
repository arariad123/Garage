#!/bin/sh
# Lance tous les essais l'un après l'autre et résume.
cd "$(dirname "$0")"
node t0_stock.js | tail -1
node t0_regles.js | tail -1
for t in t1_demarrage t2_scenario t3_deux_postes t4_reglages t5_moteur t6_volume t7_vraie_auth t8_tout_ouvrir t9_apparence_fiscal t10_timbre_pied_excel t11_regles_roles t12_fiches t13_stock_import t14_choix_console t15_ajouts_bons t16_sans_retour_base t17_reglement_fournisseur t18_raccourcis t19_qui_regle t20_feuille_impression t21_arrete_caisse; do
  timeout 280 python3 $t.py > sortie_$t.txt 2>&1; code=$?
  echo "$t : code $code — $(grep -c '^  ok' sortie_$t.txt) ok, $(grep -c 'ÉCHEC' sortie_$t.txt) échec(s) $(grep -m1 'Traceback' sortie_$t.txt)"
  grep 'ÉCHEC' sortie_$t.txt | cut -c1-300
done
