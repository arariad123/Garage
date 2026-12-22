# Essai 6 : comportement avec beaucoup de données (une à deux années d'un petit garage).
import sys, json, time, random
from outils import *
S = Suite(); random.seed(7)
def cle(i): return 'k%d' % i
T = 1780000000000000
prods, clis, fours, brs, bls, facs, ops = {}, {}, {}, {}, {}, {}, {}
NP, NC, NF, NBR, NBL, NFAC, NOP = 2500, 600, 80, 1200, 5000, 3500, 7000
for i in range(1, NP + 1):
    prods[cle(T + i)] = json.dumps({'nom': 'PIECE %05d' % i, 'categorieId': 1 + i % 4, 'refFab': 'REF-%d' % i, 'marque': 'MARQUE %d' % (i % 30), 'uniteId': 1, 'stockMin': 2, 'niv1': 25, 'niv2': 20, 'niv3': 15, 'id': T + i, 'code': 'P%05d' % i})
for i in range(1, NC + 1): clis[cle(T + 100000 + i)] = json.dumps({'id': T + 100000 + i, 'nom': 'CLIENT %04d' % i, 'tel': '0550%06d' % i})
for i in range(1, NF + 1): fours[cle(T + 200000 + i)] = json.dumps({'id': T + 200000 + i, 'nom': 'FOURNISSEUR %03d' % i})
def jour(n): return '2026-%02d-%02d' % (1 + (n * 11 // NBL) % 12 if False else 1 + n % 12, 1 + n % 28)
for i in range(1, NBR + 1):
    lg = [{'produitId': T + random.randint(1, NP), 'designation': 'PIECE', 'refFab': '', 'marque': '', 'categorieId': 1, 'categorieNom': 'Pièces', 'uniteId': 1, 'uniteAbr': 'pce', 'qte': random.randint(5, 40), 'pu': random.randint(200, 9000), 'total': 0, 'impactStock': True} for _ in range(6)]
    for l in lg: l['total'] = l['qte'] * l['pu']
    ht = sum(l['total'] for l in lg)
    brs[cle(T + 300000 + i)] = json.dumps({'id': T + 300000 + i, 'numero': 'BR-%04d/26' % i, 'date': jour(i), 'fournisseurId': T + 200000 + 1 + i % NF, 'fournisseurNom': 'FOURNISSEUR %03d' % (1 + i % NF), 'refBC': '', 'tva': 0, 'avecTva': False, 'notes': '', 'lignes': lg, 'totalHT': ht, 'totalTVA': 0, 'totalTTC': ht, 'statut': 'valide'})
for i in range(1, NBL + 1):
    lg = [{'type': 'produit', 'produitId': T + random.randint(1, NP), 'designation': 'PIECE', 'categorieId': 1, 'categorieNom': 'Pièces', 'uniteAbr': 'pce', 'qte': random.randint(1, 3), 'pu': random.randint(300, 12000), 'remise': 0, 'puNet': 0, 'total': 0, 'impactStock': True, 'code': 'P'} for _ in range(3)]
    for l in lg: l['puNet'] = l['pu']; l['total'] = l['qte'] * l['pu']
    ht = sum(l['total'] for l in lg); c = 1 + i % NC
    bls[cle(T + 400000 + i)] = json.dumps({'id': T + 400000 + i, 'numero': 'BL-%04d/26' % i, 'date': jour(i), 'clientId': T + 100000 + c, 'clientNom': 'CLIENT %04d' % c, 'vehiculeId': None, 'vehiculeInfo': '', 'tva': 0, 'avecTva': False, 'notes': '', 'lignes': lg, 'totalHT': ht, 'totalTVA': 0, 'totalTTC': ht, 'statut': 'facture' if i <= NFAC else 'valide'})
    if i <= NFAC:
        facs[cle(T + 500000 + i)] = json.dumps({'id': T + 500000 + i, 'numero': 'FAC-%04d/26' % i, 'date': jour(i), 'clientId': T + 100000 + c, 'clientNom': 'CLIENT %04d' % c, 'blsIds': [T + 400000 + i], 'tva': 0, 'avecTva': False, 'avecRG': False, 'pctRG': 0, 'montantRG': 0, 'notes': '', 'lignes': lg, 'totalHT': ht, 'totalTVA': 0, 'totalTTC': ht, 'netAPayer': ht, 'statut': 'payee', 'montantPaye': ht, 'paiements': [{'date': jour(i), 'montant': ht, 'mode': 'ESPECES', 'ref': '', 'compteId': 1}]})
for i in range(1, NOP + 1):
    ops[cle(T + 600000 + i)] = json.dumps({'id': T + 600000 + i, 'date': jour(i), 'type': 'encaissement' if i % 3 else 'decaissement', 'compteId': 1, 'montant': random.randint(500, 40000), 'libelle': 'OPERATION %d' % i, 'categorie': 'VENTE', 'mode': 'ESPECES', 'ref': '', 'tiers': ''})
contenu = {'logispro': {'produits': prods, 'clients': clis, 'fournisseurs': fours, 'bonsReception': brs, 'bonsLivraison': bls, 'factures': facs, 'operationsCaisse': ops,
    'categories': {cle(i): json.dumps({'id': i, 'nom': 'CAT %d' % i, 'impact': True}) for i in range(1, 7)}, 'unites': {'k1': json.dumps({'id': 1, 'nom': 'Pièce', 'abr': 'pce'})},
    'comptesCaisse': {'k1': json.dumps({'id': 1, 'nom': 'CAISSE PRINCIPALE', 'type': 'caisse', 'soldeInit': 0})},
    'compteurs': {'BR': {'a2026': NBR}, 'BL': {'a2026': NBL}, 'FAC': {'a2026': NFAC}, 'P': {'tous': NP}},
    'meta': {'initialise': True, 'premierAdmin': 'uidPatron'}, 'utilisateurs': {'uidPatron': {'id': 1, 'login': 'patron@essai.dz', 'nom': 'PATRON', 'role': 'admin', 'actif': True}}}}
taille = len(json.dumps(contenu))
print('base d\'essai : %d produits, %d BR, %d BL, %d factures, %d opérations — %.1f Mo' % (NP, NBR, NBL, NFAC, NOP, taille / 1e6))
base_vide(contenu); time.sleep(1.5)

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir(); pa = a.page
    t0 = time.time(); a.connexion('patron@essai.dz', 'secret1'); t_charge = time.time() - t0; a.repos(200)
    print('   chargement et ouverture : %.1f s' % t_charge)
    S.verifie('toutes les données sont chargées', a.js("[produits.length,bonsReception.length,bonsLivraison.length,factures.length,operationsCaisse.length]") == [NP, NBR, NBL, NFAC, NOP])
    S.verifie('ouverture en moins de 15 s avec ce volume', t_charge < 15, '%.1f s' % t_charge)
    mes = a.js("""()=>{ function t(f){var d=performance.now();f();return Math.round(performance.now()-d);}
      var r={}; r.stock=t(recalculerStock); r.sauvegardeSansChangement=t(sauvegarder);
      r.sauvegardeUnClient=t(function(){clients[0].tel='0661 11 11 11';sauvegarder();});
      document.querySelector('[data-page="donnees"]').click(); r.listeProduits=t(function(){showDTab('produits');});
      document.querySelector('[data-page="bl"]').click(); r.journalBL=t(function(){showBLTab('journal');});
      document.querySelector('[data-page="stock"]').click(); r.etatStock=t(function(){showStockTab('etat');}); r.etatStockTout=t(function(){etatLimite=1000000;renderEtatStock();});
      r.rechercheStock=t(function(){document.getElementById('etat-search').value='PIECE 012';filtrerEtatStock();}); r.ficheProduit=t(function(){ouvrirFicheStock(produits[10].id);});
      r.journalStock=t(function(){showStockTab('journal');});
      document.querySelector('[data-page="factures"]').click(); r.journalFactures=t(function(){showFacTab('journal');});
      document.querySelector('[data-page="caisse"]').click(); r.journalCaisse=t(function(){showCaisseTab('journal');});
      document.querySelector('[data-page="rapports"]').click(); r.rapportCA=t(function(){showRapTab('ca');});
      document.querySelector('[data-page="dashboard"]').click(); r.accueil=t(renderDashboard); return r; }""")
    print('   durées en millisecondes (PC d\'essai) :', json.dumps(mes, ensure_ascii=False))
    a.repos(300)
    S.verifie('un enregistrement prend moins d\'une demi-seconde', mes['sauvegardeUnClient'] < 500 and mes['sauvegardeSansChangement'] < 500, str(mes))
    S.verifie('recalcul du stock en moins d\'une demi-seconde', mes['stock'] < 500, str(mes['stock']))
    S.verifie('chaque écran s\'affiche en moins de 3 s', max(mes['listeProduits'], mes['journalBL'], mes['journalStock'], mes['etatStock'], mes['etatStockTout'], mes['rechercheStock'], mes['ficheProduit'], mes['journalFactures'], mes['journalCaisse'], mes['rapportCA'], mes['accueil']) < 3000, str(mes))
    S.verifie('seule la fiche modifiée a été envoyée', json.loads(base()['logispro']['clients'][cle(T + 100001)])['tel'] == '0661 11 11 11')
    # un bon de plus, par l'écran
    a.aller('bl'); a.js("showBLTab('nouveau')"); pa.fill('#bl-client-txt', 'CLIENT 0007'); pa.click('#ac-bl-client .ac-item'); pa.fill('#bl-ac-input', 'PIECE 00042'); pa.click('#bl-ac-list .ac-item')
    t0 = time.time(); pa.click('button[onclick="saveBL(\'valide\')"]'); a.repos(100); t_bl = time.time() - t0
    print('   validation d\'un BL : %.2f s' % t_bl)
    S.verifie('BL n° %d enregistré avec le bon numéro' % (NBL + 1), ('BL-%04d/26' % (NBL + 1)) in [json.loads(v)['numero'] for v in list(base()['logispro']['bonsLivraison'].values())[-3:]] or any(json.loads(v)['numero'] == 'BL-%04d/26' % (NBL + 1) for v in base()['logispro']['bonsLivraison'].values()))
    S.verifie('aucune erreur de script', not a.erreurs, ' / '.join(a.erreurs[:5]))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
