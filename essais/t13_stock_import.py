# Essai 13 : écran Stock (une ligne par produit, détail dans la fiche) et import des services depuis un fichier Excel.
import sys, json, datetime, os
from outils import *
import openpyxl
S = Suite()
base_vide()

def docs(table):
    return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
def nb(txt):
    """« 1 437,50 » -> 1437.5 ; « — » -> None"""
    t = txt.replace('\u00a0', '').replace('\u202f', '').replace(' ', '').replace('DA', '').replace(',', '.').strip()
    try: return float(t)
    except ValueError: return None
def tableur(nom, lignes, feuille='Feuil1'):
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = feuille
    for l in lignes: ws.append(l)
    wb.save(nom); return nom

# désignation, référence, marque, catégorie, prix d'achat, quantité reçue, quantité livrée, stock minimum
PRODUITS = [('FILTRE A HUILE HILUX', '90915-YZZJ3CP', 'TOYOTA', 1, 1150, 12, 3, 2), ('HUILE 5W30 OPTIMA C3 LS 5L', 'EXOL5W30LS5L', 'EXOL', 4, 7500, 6, 2, 2), ('BATTERIE 12V 65AH', '65AHMATADOR', 'MATADOR', 1, 10400, 10, 0, 2),
            ('LAMPE H4 12V', '1987302803', 'BOSCH', 1, 450, 10, 10, 12), ('LIQUIDE DE REFROIDISSEMENT -5° 5L', '1699032380', 'EUROREPAR', 4, 690.2, 90, 38, 2), ('PLAQUETTE DE FREIN AV L200', '044605A284', 'MITSUBISHI', 1, 2500, 3, 3, 2),
            ('KIT CHAINE DE DISTRIBUTION 1.5 DCI', 'CT1035K2', 'CONTINENTAL', 1, 12400, 2, 0, 2), ('COURROIE ALTERNATEUR HIACE D4D', '90916-02524', 'toyota', 1, 3000, 0, 0, 2), ('HUILE DE FREIN DOT4 500ML', 'LOXERDOT-4', 'LOXER', 4, 490, 72, 0, 2),
            ('PNEU 205/55 R16', '', '', 3, 0, 0, 0, 2), ('CRIC HYDRAULIQUE 3T', '', '', 5, 0, 0, 0, 2)]
SEMER = """(L)=>{ var dt=today();
  fournisseurs.push({id:nouvelId(),nom:'EURL PIÈCES DU SUD',tel:''}); clients.push({id:nouvelId(),nom:'SARL TRANSPORT DU SUD',tel:''}); clients.push({id:nouvelId(),nom:'VENTE AU COMPTOIR',tel:''});
  L.forEach(function(x,i){ produits.push({id:nouvelId(),code:'P'+String(i+1).padStart(5,'0'),nom:x[0],refFab:x[1],marque:x[2],categorieId:x[3],uniteId:1,stockMin:x[7],niv1:25,niv2:20,niv3:15}); });
  var f=fournisseurs[0], lig=[]; produits.forEach(function(pr,i){ var x=L[i]; if(x[5]>0) lig.push({produitId:pr.id,designation:pr.nom,refFab:pr.refFab,marque:pr.marque,categorieId:pr.categorieId,categorieNom:'',uniteId:1,uniteAbr:'pce',qte:x[5],pu:x[4],total:x[5]*x[4],impactStock:true}); });
  bonsReception.push({id:nouvelId(),numero:'BR-0001/26',date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',lignes:lig,totalHT:1,totalTVA:0,totalTTC:1,statut:'valide'});
  var c=clients[0], lg=[]; produits.forEach(function(pr,i){ var x=L[i]; if(x[6]>0) lg.push({produitId:pr.id,designation:pr.nom,qte:x[6],pu:Math.round(x[4]*1.25),puNet:Math.round(x[4]*1.25),remise:0,total:1,impactStock:true}); });
  bonsLivraison.push({id:nouvelId(),numero:'BL-0001/26',date:dt,clientId:c.id,clientNom:c.nom,lignes:lg,totalHT:1,totalTVA:0,totalTTC:1,statut:'valide',montantPaye:0});
  bonsLivraison.push({id:nouvelId(),numero:'BL-0002/26',date:dt,clientId:clients[1].id,clientNom:clients[1].nom,lignes:[{produitId:produits[5].id,designation:produits[5].nom,qte:1,pu:3200,puNet:3200,remise:0,total:3200,impactStock:true}],totalHT:1,totalTVA:0,totalTTC:1,statut:'valide',montantPaye:0});
  ajustements.push({id:nouvelId(),date:dt,produitId:produits[4].id,ecart:-2,reel:50,stockAvant:52,motif:'CASSE / PERTE',par:'PATRON'});
  sauvegarder(); }"""
# ce que l'écran doit montrer, calculé ici à part : stock = reçu - livré (+ ajustement), valeur = stock x prix d'achat
ATTENDU = {'P%05d' % (i + 1): x[5] - x[6] for i, x in enumerate(PRODUITS)}
ATTENDU['P00005'] -= 2; ATTENDU['P00006'] -= 1
VALEUR = sum(ATTENDU['P%05d' % (i + 1)] * x[4] for i, x in enumerate(PRODUITS) if x[3] != 5)
LIGNES = """()=>[].map.call(document.querySelectorAll('#etat-list tr'),function(tr){var c=tr.children;if(c.length<10)return null;var hors=c.length===11,d=hors?-2:0;
  return {etat:c[0].firstChild.className.replace('pastille pastille-',''),code:c[1].textContent.trim(),ref:c[2].textContent.trim(),nom:c[3].firstChild.textContent.trim(),
          qte:hors?'HORS':c[4].textContent.trim(),pmp:hors?'':c[5].textContent.trim(),valeur:hors?'':c[6].textContent.trim(),n1:c[7+d].textContent.trim(),n2:c[8+d].textContent.trim(),n3:c[9+d].textContent.trim(),
          cat:c[10+d].textContent.trim(),marque:c[11+d].textContent.trim()};}).filter(Boolean)"""
TUILES = "[].map.call(document.querySelectorAll('#etat-resume > div'),function(d){return d.children[1].textContent.trim();})"

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.js(SEMER, [list(x) for x in PRODUITS]); a.repos(500)

    print('1. État du stock : une ligne par produit')
    a.aller('stock'); p.wait_for_timeout(200)
    S.verifie('le menu Stock ouvre « État du stock » ; onglets État du stock, Fiche produit, Mouvements', p.is_visible('#stk-etat') and not p.is_visible('#stk-journal') and not p.is_visible('#stk-fiche')
              and a.js("[].map.call(document.querySelectorAll('#page-stock .onglets .btn'),function(b){return b.textContent.trim();})") == ['État du stock', 'Fiche produit', 'Mouvements', 'Ajustement inventaire']
              and 'btn-primary' in p.get_attribute('#stk-tab-etat', 'class'), str(a.js("[].map.call(document.querySelectorAll('#page-stock .onglets .btn'),function(b){return b.textContent.trim();})")))
    L = a.js(LIGNES); par = {l['code']: l for l in L}
    S.verifie('une ligne par produit (11), dans l\'ordre alphabétique des désignations', len(L) == 11 and [l['nom'] for l in L] == sorted(x[0] for x in PRODUITS), str([l['nom'] for l in L]))
    S.verifie('en-têtes : code, référence, désignation, quantité, PMP, valeur, 3 prix de vente, catégorie, marque', a.js("[].map.call(document.querySelectorAll('#etat-tete th'),function(t){return t.innerText.replace(/\\s+/g,' ').trim().toUpperCase();})")
              == ['ÉTAT', 'CODE', 'RÉF. FAB.', 'DÉSIGNATION', 'QTÉ', 'PMP', 'VALEUR', 'PRIX NIVEAU 1', 'PRIX NIVEAU 2', 'PRIX NIVEAU 3', 'CATÉGORIE', 'MARQUE', 'FICHE'],
              str(a.js("[].map.call(document.querySelectorAll('#etat-tete th'),function(t){return t.innerText.replace(/\\s+/g,' ').trim().toUpperCase();})")))
    qtes = {c: nb(l['qte'].replace('pce', '')) for c, l in par.items() if l['qte'] != 'HORS'}
    S.verifie('quantité de chaque produit = reçu − livré ± ajustement', qtes == {c: float(v) for c, v in ATTENDU.items() if c != 'P00011'}, str(qtes))
    S.verifie('PMP, valeur et prix de vente (PMP + 25 %, 20 %, 15 %) d\'un produit', [nb(par['P00001'][k]) for k in ('pmp', 'valeur', 'n1', 'n2', 'n3')] == [1150, 10350, 1437.5, 1380, 1322.5]
              and [nb(par['P00005'][k]) for k in ('pmp', 'valeur', 'n1')] == [690.2, 34510, 862.75], str(par['P00001']) + str(par['P00005']))
    S.verifie('référence, catégorie et marque sur la ligne', [par['P00001'][k] for k in ('ref', 'cat', 'marque')] == ['90915-YZZJ3CP', 'Pièces de rechange', 'TOYOTA'] and par['P00010']['ref'] == '—', str(par['P00001']))
    S.verifie('états : en stock, sous le minimum, rupture, négatif, hors stock', [par[c]['etat'] for c in ('P00001', 'P00007', 'P00004', 'P00006', 'P00011')] == ['stock', 'alerte', 'rupture', 'negatif', 'hors']
              and par['P00011']['qte'] == 'HORS' and par['P00004']['valeur'] == '—' and nb(par['P00004']['pmp']) == 450, str({c: par[c]['etat'] for c in par}))
    t = a.js(TUILES)
    S.verifie('résumé : 11 produits, valeur du stock au PMP, 4 ruptures, 1 sous le minimum', t[0] == '11' and nb(t[1]) == VALEUR == 236440 and t[2:] == ['4', '1'], str(t) + ' ' + str(VALEUR))
    S.verifie('la valeur affichée est celle du rapport de stock', nb(t[1]) == a.js("produits.reduce(function(s,p){return s+(p.stock||0)*(p.pmp||0);},0)"))

    print('2. Recherche, filtres, tri')
    def cherche(txt):
        p.fill('#etat-search', txt); p.wait_for_timeout(330); return [l['code'] for l in a.js(LIGNES)]
    r = {'mots': cherche('huile 5l'), 'ordre': cherche('5l huile'), 'code': cherche('0005'), 'ref': cherche('ct1035'), 'marque': cherche('toyota'), 'rien': cherche('zzz')}
    S.verifie('recherche : plusieurs mots dans n\'importe quel ordre, morceau de code, référence, marque', r == {'mots': ['P00002'], 'ordre': ['P00002'], 'code': ['P00005'], 'ref': ['P00007'], 'marque': ['P00008', 'P00001'], 'rien': []}, str(r))
    S.verifie('recherche sans résultat : message clair', 'AUCUN PRODUIT NE CORRESPOND' in p.inner_text('#etat-list'))
    cherche('huile'); t = a.js(TUILES)
    S.verifie('le résumé suit la recherche (3 affichés sur 11, valeur des 3)', t[0].replace('\n', ' ') == '3 sur 11' and nb(t[1]) == 10350 + 30000 + 35280, str(t))
    cherche('')
    S.verifie('filtre Marque : une seule entrée par marque (majuscules et minuscules confondues)', a.js("[].map.call(document.getElementById('etat-marque').options,function(o){return o.value;})") == ['', 'BOSCH', 'CONTINENTAL', 'EUROREPAR', 'EXOL', 'LOXER', 'MATADOR', 'MITSUBISHI', 'TOYOTA'],
              str(a.js("[].map.call(document.getElementById('etat-marque').options,function(o){return o.value;})")))
    f = {}
    p.select_option('#etat-marque', 'TOYOTA'); f['marque'] = sorted(l['code'] for l in a.js(LIGNES)); p.select_option('#etat-marque', '')
    p.select_option('#etat-cat', '4'); f['cat'] = sorted(l['code'] for l in a.js(LIGNES)); p.select_option('#etat-cat', '')
    for e in ['stock', 'alerte', 'rupture', 'negatif', 'hors']:
        p.select_option('#etat-etat', e); f[e] = sorted(l['code'] for l in a.js(LIGNES))
    p.select_option('#etat-etat', '')
    S.verifie('filtres Marque, Catégorie, État', f == {'marque': ['P00001', 'P00008'], 'cat': ['P00002', 'P00005', 'P00009'], 'stock': ['P00001', 'P00002', 'P00003', 'P00005', 'P00007', 'P00009'], 'alerte': ['P00007'],
              'rupture': ['P00004', 'P00006', 'P00008', 'P00010'], 'negatif': ['P00006'], 'hors': ['P00011']}, str(f))
    p.click('#etat-tete button[onclick="trierEtatStock(\'qte\')"]'); c1 = [l['code'] for l in a.js(LIGNES)]; s1 = p.get_attribute('#etat-tete th[aria-sort]', 'aria-sort')
    p.click('#etat-tete button[onclick="trierEtatStock(\'qte\')"]'); c2 = [l['code'] for l in a.js(LIGNES)]; s2 = p.get_attribute('#etat-tete th[aria-sort]', 'aria-sort')
    S.verifie('tri par quantité : un clic du plus petit au plus grand, un second clic l\'inverse, flèche sur la colonne', c1[0] == 'P00006' and c1[-1] == 'P00009' and c2[0] == 'P00009' and c2[-1] == 'P00006' and [s1, s2] == ['ascending', 'descending']
              and a.js("document.querySelectorAll('#etat-tete .fleche.bas').length") == 1, str(c1) + str(c2))
    p.click('#etat-tete button[onclick="trierEtatStock(\'valeur\')"]'); p.click('#etat-tete button[onclick="trierEtatStock(\'valeur\')"]'); c3 = [l['code'] for l in a.js(LIGNES)]
    p.click('#etat-tete button[onclick="trierEtatStock(\'ref\')"]'); c4 = [l['ref'] for l in a.js(LIGNES)]
    S.verifie('tri par valeur (le plus gros d\'abord) ; tri par référence : les produits sans référence à la fin', c3[:3] == ['P00003', 'P00009', 'P00005'] and c4[-2:] == ['—', '—'] and c4[0] == '044605A284', str(c3) + str(c4))
    p.fill('#etat-search', 'huile'); p.select_option('#etat-etat', 'stock'); p.wait_for_timeout(300); p.click('#stk-etat .filters .btn'); p.wait_for_timeout(100)
    S.verifie('« Réinitialiser » : filtres vidés, ordre alphabétique, toutes les lignes', [l['nom'] for l in a.js(LIGNES)] == sorted(x[0] for x in PRODUITS) and p.input_value('#etat-search') == '' and p.input_value('#etat-etat') == '')

    print('3. Le détail à la demande : fiche produit')
    p.click('#etat-list button.lien-code:has-text("P00005")'); p.wait_for_timeout(200)
    fi = p.inner_text('#fiche-produit-content').replace('\u00a0', ' ')
    S.verifie('un clic sur le code ouvre la fiche du produit à l\'écran', p.is_visible('#stk-fiche') and not p.is_visible('#stk-etat') and 'btn-primary' in p.get_attribute('#stk-tab-fiche', 'class') and ' '.join(p.inner_text('.titre-fiche').split()) == 'P00005 LIQUIDE DE REFROIDISSEMENT -5° 5L'
              and p.input_value('#fiche-prod-select-txt') == 'P00005 — LIQUIDE DE REFROIDISSEMENT -5° 5L', p.inner_text('.titre-fiche'))
    S.verifie('fiche : stock, PMP, valeur, prix de vente des 3 niveaux', all(x in fi for x in ['50 pce', '690,20 DA', '34 510,00 DA', 'PRIX NIVEAU 1 : 862,75 DA (PMP + 25 %)', 'PRIX NIVEAU 2 : 828,24 DA', 'PRIX NIVEAU 3 : 793,73 DA']), fi[:600])
    mv = a.js("[].map.call(document.querySelectorAll('#fiche-produit-content tbody tr'),function(tr){return [].map.call(tr.children,function(c){return c.textContent.trim();});})")
    S.verifie('fiche : les 3 mouvements avec le document, le tiers (fournisseur, client) ou le motif, la quantité et le stock après',
              len(mv) == 3 and sorted((m[2], m[3], m[4], m[7]) for m in mv) == sorted([('BR-0001/26', 'EURL PIÈCES DU SUD', '+90', '90'), ('BL-0001/26', 'SARL TRANSPORT DU SUD', '-38', '52'), ('INV-' + datetime.date.today().isoformat(), 'CASSE / PERTE', '-2', '50')]), str(mv))
    a.fenetres.clear(); p.click('.barre-fiche button:has-text("Imprimer la fiche")'); p.wait_for_timeout(700)
    S.verifie('« Imprimer la fiche » ouvre la fiche complète imprimable', len(a.fenetres) == 1 and 'LIQUIDE DE REFROIDISSEMENT' in a.fenetres[0] and 'BR-0001/26' in a.fenetres[0] and 'HISTORIQUE CLIENTS' in a.fenetres[0], str(a.fenetres)[:200])
    p.click('.barre-fiche button:has-text("Retour à la liste")'); p.wait_for_timeout(150)
    S.verifie('« Retour à la liste » revient à l\'état du stock', p.is_visible('#stk-etat') and not p.is_visible('#stk-fiche') and len(a.js(LIGNES)) == 11)
    p.dblclick('#etat-list tr:has-text("P00009") td.col-nom'); p.wait_for_timeout(200)
    S.verifie('un double clic sur une ligne ouvre aussi la fiche', p.is_visible('#stk-fiche') and 'HUILE DE FREIN DOT4 500ML' in p.inner_text('.titre-fiche'))
    a.js("showStockTab('etat')")
    p.click('#etat-list tr:has-text("P00011") button.btn-info'); p.wait_for_timeout(150)
    S.verifie('le bouton « Fiche » ouvre la fiche ; un produit sans mouvement le dit', 'CRIC HYDRAULIQUE 3T' in p.inner_text('.titre-fiche') and 'AUCUN MOUVEMENT' in p.inner_text('#fiche-produit-content'))
    p.click('#stk-tab-journal'); p.wait_for_timeout(150)
    S.verifie('onglet « Mouvements » : l\'ancien journal, une ligne par mouvement (8 entrées, 6 sorties, 1 ajustement)', p.is_visible('#stk-journal') and p.locator('#stk-list tr').count() == 15)
    p.click('#stk-list tr:has-text("INV-") button'); p.wait_for_timeout(150)
    S.verifie('dans « Mouvements », le bouton Fiche ouvre la fiche à l\'écran', p.is_visible('#stk-fiche') and 'LIQUIDE DE REFROIDISSEMENT' in p.inner_text('.titre-fiche') and not a.fenetres[1:])

    print('4. Mise à jour sans recharger')
    b = Poste(nav, 'B').ouvrir().connexion('patron@essai.dz', 'secret1'); pb = b.page; b.repos()
    a.js("showStockTab('etat')"); p.fill('#etat-search', 'huile'); p.wait_for_timeout(300); p.focus('#etat-search')
    b.js("""()=>{ var pr=produits.find(function(x){return x.code==='P00002';}), f=fournisseurs[0];
      bonsReception.push({id:nouvelId(),numero:'BR-0002/26',date:today(),fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',
        lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:4,categorieNom:'',uniteId:1,uniteAbr:'pce',qte:6,pu:8100,total:48600,impactStock:true}],totalHT:48600,totalTVA:0,totalTTC:48600,statut:'valide'}); sauvegarder(); }"""); b.repos(900)
    p.wait_for_timeout(600); l2 = {l['code']: l for l in a.js(LIGNES)}
    # à date égale les entrées passent avant les sorties : PMP = (6 x 7 500 + 6 x 8 100) / 12 = 7 800
    S.verifie('un bon de réception validé sur un autre poste met la ligne à jour (quantité 10, PMP 7 800) sans toucher à la recherche en cours',
              nb(l2['P00002']['qte'].replace('pce', '')) == 10 and nb(l2['P00002']['pmp']) == 7800 and nb(l2['P00002']['valeur']) == 78000 and p.input_value('#etat-search') == 'HUILE' and len(l2) == 3, str(l2.get('P00002')))
    p.fill('#etat-search', ''); p.wait_for_timeout(300)
    p.click('button[onclick="ouvrirInventaire()"]'); p.select_option('#inv-produit', str(a.js("produits.find(function(x){return x.code==='P00008';}).id"))); p.fill('#inv-stock-reel', '4'); p.select_option('#inv-motif', 'INVENTAIRE PHYSIQUE')
    a.vider(); a.reponses = [True]; p.click('button[onclick="confirmerAjustement()"]'); a.repos(700)
    l3 = {l['code']: l for l in a.js(LIGNES)}
    S.verifie('un ajustement d\'inventaire met la liste à jour tout seul (4 en stock, plus en rupture)', nb(l3['P00008']['qte'].replace('pce', '')) == 4 and l3['P00008']['etat'] == 'stock' and a.js(TUILES)[2] == '3', str(l3['P00008']))

    print('5. Exports')
    def classeur(module):
        with p.expect_download() as dl: a.js("(m)=>exportExcel(m)", module)
        chemin = 'tel_export_%s.xlsx' % module; dl.value.save_as(chemin)
        return dl.value.suggested_filename, openpyxl.load_workbook(chemin)
    nom, wb = classeur('etatstock'); ws = wb.active; ent = [c.value for c in ws[1]]; lg = {r[0].value: r for r in ws.iter_rows(min_row=2)}
    S.verifie('export Excel de l\'état du stock : nom du fichier, en-têtes, une ligne par produit', nom.startswith('ÉTAT_DU_STOCK_') and nom.endswith('.xlsx') and ws.max_row == 12
              and ent == ['Code', 'Réf. fab.', 'Désignation', 'Catégorie', 'Marque', 'Unité', 'Quantité', 'Stock min', 'PMP', 'Valeur', 'Prix NIVEAU 1', 'Prix NIVEAU 2', 'Prix NIVEAU 3'], nom + str(ent))
    r1 = lg['P00001']
    S.verifie('export : quantité en nombre simple, PMP, valeur et prix en nombres à 2 décimales', [r1[6].value, r1[8].value, r1[9].value, r1[10].value] == [9, 1150, 10350, 1437.5] and r1[6].number_format == 'General'
              and all(r1[i].number_format == '#,##0.00' for i in (8, 9, 10, 11, 12)) and lg['P00011'][6].value in ('', None), str([(c.value, c.number_format) for c in r1]))
    p.select_option('#etat-cat', '4'); _, wb2 = classeur('etatstock'); p.select_option('#etat-cat', '')
    S.verifie('export avec un filtre : seulement les lignes affichées', sorted(r[0].value for r in wb2.active.iter_rows(min_row=2)) == ['P00002', 'P00005', 'P00009'])
    a.fenetres.clear(); a.js("exportPDF('etatstock')"); p.wait_for_timeout(700)
    S.verifie('export PDF de l\'état du stock : titre, lignes, valeur totale en bas', len(a.fenetres) == 1 and 'ÉTAT DU STOCK' in a.fenetres[0] and 'FILTRE A HUILE HILUX' in a.fenetres[0] and 'Valeur du stock au PMP' in a.fenetres[0], str(a.fenetres)[:200])
    _, wb3 = classeur('stock'); e3 = [c.value for c in wb3.active[1]]
    S.verifie('l\'export des mouvements existe toujours (onglet Mouvements)', wb3.active.title == 'MOUVEMENTS DE STOCK' and e3[:3] == ['Date', 'Type', 'N° Document'] and wb3.active.max_row == 18, wb3.active.title + str(e3))

    print('6. Services : import depuis un fichier Excel')
    a.aller('donnees'); a.js("showDTab('services')"); p.wait_for_timeout(100)
    S.verifie('bouton « Importer Excel » à côté de « Nouveau service »', p.is_visible('#svc-importer') and p.inner_text('#svc-importer').strip() == 'Importer Excel' and p.is_visible('#svc-nouveau'))
    f1 = tableur('tel_import_1.xlsx', [['Désignation'], ['vidange  avec changement de filtre '], ['Parallélisme véhicule léger'], [None], ['VIDANGE AVEC CHANGEMENT DE FILTRE'], ['Équilibrage de roue 15\'\' à 19\'\''], ['   '], ['Diagnostic auto'], ['diagnostic AUTO'], [12]])
    def importer(fichier):
        p.set_input_files('#svc-fichier', fichier); p.wait_for_selector('#fenetre-import', state='visible', timeout=8000); p.wait_for_timeout(120)
        return [int(x) for x in a.js("[].map.call(document.querySelectorAll('.import-bilan b'),function(b){return b.textContent;})")]
    bilan = importer(f1); src = p.inner_text('.import-source'); apercu = a.js("[].map.call(document.querySelectorAll('#import-liste div'),function(d){return d.lastChild.textContent;})")
    S.verifie('aperçu avant ajout : 7 désignations lues, 5 à ajouter, 2 en double ; fichier, feuille et colonne rappelés', bilan == [7, 5, 2, 0] and 'tel_import_1.xlsx' in src and 'Feuil1' in src and 'Désignation' in src, str(bilan) + src)
    S.verifie('aperçu : désignations en majuscules, espaces en trop retirés, lignes vides ignorées', apercu == ['VIDANGE AVEC CHANGEMENT DE FILTRE', 'PARALLÉLISME VÉHICULE LÉGER', "ÉQUILIBRAGE DE ROUE 15'' À 19''", 'DIAGNOSTIC AUTO', '12'], str(apercu))
    S.verifie('rien n\'est encore ajouté tant qu\'on n\'a pas confirmé', a.js("services.length") == 0 and p.inner_text('#import-ok') == 'Ajouter les 5 services')
    p.keyboard.press('Escape'); p.wait_for_timeout(100)
    S.verifie('Échap ferme l\'aperçu sans rien ajouter', a.js("!document.getElementById('fenetre-import')&&services.length===0"))
    importer(f1); p.click('#import-non'); p.wait_for_timeout(100)
    S.verifie('« Annuler » aussi', a.js("!document.getElementById('fenetre-import')&&services.length===0") and len(docs('services')) == 0)
    importer(f1)
    a.js("""()=>{ window.__envois=[]; var P=Object.getPrototypeOf(firebase.database().ref()); var o=P.update; P.update=function(v){ try{ window.__envois.push(Object.keys(v||{}).filter(function(k){return k.indexOf('services/')>-1;}).length); }catch(e){} return o.apply(this,arguments); }; }""")
    a.vider(); p.dblclick('#import-ok'); a.repos(500)
    sv = sorted(docs('services'), key=lambda d: d['nom'])
    S.verifie('confirmer (même en double clic) : les 5 services sont en ligne, une seule fois, message de confirmation', len(sv) == 5 and a.dernier() == ['5 SERVICES AJOUTÉS.'] and [d['nom'] for d in sv] == sorted(apercu)
              and all(d['prix'] == 0 and d['duree'] == 0 and d['desc'] == '' for d in sv), str(sv)[:300] + str(a.dernier()))
    S.verifie('les 5 services partent en un seul envoi (tout ou rien)', a.js("window.__envois") == [5], str(a.js("window.__envois")))
    lst = a.js("[].map.call(document.querySelectorAll('#svc-list tr'),function(tr){return [tr.children[0].textContent,tr.children[1].textContent];})")
    S.verifie('liste des services : ordre alphabétique, durée non renseignée affichée « — »', [x[0] for x in lst] == ['12', 'DIAGNOSTIC AUTO', "ÉQUILIBRAGE DE ROUE 15'' À 19''", 'PARALLÉLISME VÉHICULE LÉGER', 'VIDANGE AVEC CHANGEMENT DE FILTRE'] and all(x[1] == '—' for x in lst), str(lst))
    bilan = importer(f1)
    S.verifie('réimporter le même fichier : rien à ajouter, 5 déjà dans le logiciel, seul « Fermer » est proposé', bilan == [7, 0, 2, 5] and a.js("!document.getElementById('import-ok')") and p.inner_text('#import-non') == 'Fermer' and 'RIEN À AJOUTER' in p.inner_text('#fenetre-import'), str(bilan))
    p.click('#import-non')
    f2 = tableur('tel_import_2.xlsx', [['LISTE DES PRESTATIONS 2027', None, None, None], ['Prestation', 'Prix HT', 'Durée (min)', 'Description'], ['Lavage intérieur extérieur', 1500, 45, 'véhicule léger'], ['Polissage des phares', '2 500,50', '30', None],
                                      ['Diagnostic auto', 3000, 20, 'déjà là'], ['Graissage', None, None, None]], feuille='Tarifs')
    bilan = importer(f2); src = p.inner_text('.import-source'); a.vider(); p.click('#import-ok'); a.repos(400)
    sv = {d['nom']: d for d in docs('services')}
    S.verifie('fichier avec titre, puis en-têtes Prestation / Prix / Durée / Description : prix, durée et description repris ; le service déjà présent n\'est pas modifié',
              bilan == [4, 3, 0, 1] and 'Tarifs' in src and 'Prestation' in src and a.dernier() == ['3 SERVICES AJOUTÉS.'] and len(sv) == 8
              and [sv['LAVAGE INTÉRIEUR EXTÉRIEUR'][k] for k in ('prix', 'duree', 'desc')] == [1500, 45, 'VÉHICULE LÉGER'] and [sv['POLISSAGE DES PHARES'][k] for k in ('prix', 'duree')] == [2500.5, 30]
              and [sv['GRAISSAGE'][k] for k in ('prix', 'duree', 'desc')] == [0, 0, ''] and sv['DIAGNOSTIC AUTO']['prix'] == 0, str(bilan) + str(sv)[:400])
    f3 = tableur('tel_import_3.xlsx', [['SERVICE GENIREC'], ['Soudure échappement'], ['Services tôlerie']])
    bilan = importer(f3); src = p.inner_text('.import-source'); a.vider(); p.click('#import-ok'); a.repos(400)
    S.verifie('fichier sans ligne de titre : la première ligne est bien une désignation, pas un titre', bilan == [3, 3, 0, 0] and 'colonne « A »' in src and all(x in [d['nom'] for d in docs('services')] for x in ['SERVICE GENIREC', 'SOUDURE ÉCHAPPEMENT', 'SERVICES TÔLERIE']), str(bilan) + src)
    open('tel_import_4.xlsx', 'wb').write(bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]) + os.urandom(600))
    open('tel_import_5.xls', 'wb').write(b'ancien format')
    a.vider(); p.set_input_files('#svc-fichier', 'tel_import_4.xlsx'); p.wait_for_timeout(500); d4 = a.vider()
    p.set_input_files('#svc-fichier', 'tel_import_5.xls'); p.wait_for_timeout(300); d5 = a.vider()
    S.verifie('fichier illisible ou ancien format .xls : message clair, rien n\'est ajouté, pas de fenêtre', any('PAS UN CLASSEUR EXCEL LISIBLE' in m for _, m in d4) and any("CE FORMAT N'EST PAS LU" in m for _, m in d5)
              and a.js("!document.getElementById('fenetre-import')") and len(docs('services')) == 11, str(d4) + str(d5))
    a.erreurs[:] = [e for e in a.erreurs if 'lecture du fichier' not in e]
    # deux postes : un service de l'aperçu est ajouté ailleurs avant la confirmation
    f6 = tableur('tel_import_6.xlsx', [['Désignation'], ['Contrôle climatiseur'], ['Rabotage culasse']])
    importer(f6)
    b.aller('donnees'); b.js("showDTab('services')"); fiche(pb, 'svc'); pb.fill('#svc-nom', 'contrôle climatiseur'); pb.fill('#svc-prix', '900'); pb.click('button[onclick="saveService()"]'); b.repos(900)
    a.vider(); p.click('#import-ok'); a.repos(500)
    sv = [d for d in docs('services') if d['nom'] == 'CONTRÔLE CLIMATISEUR']
    S.verifie('un service de l\'aperçu créé entre-temps sur un autre poste n\'est pas ajouté une seconde fois', len(sv) == 1 and sv[0]['prix'] == 900 and a.dernier() == ['1 SERVICE AJOUTÉ.'] and len(docs('services')) == 13, str(a.dernier()) + str(len(docs('services'))))
    a.aller('bl'); a.js("showBLTab('nouveau')"); a.js("addBLLineFromServices()"); p.wait_for_timeout(100)
    opts = a.js("[].map.call(document.querySelectorAll('#bls-svc-id-liste .choix-item'),function(o){return o.querySelector('.choix-texte').textContent+(o.querySelector('.choix-note')?' ('+o.querySelector('.choix-note').textContent+')':'');})")
    S.verifie('fenêtre « Choisir un service » du BL : les 13 services, dans l\'ordre alphabétique', [o.split(' (')[0] for o in opts] == ['12', 'CONTRÔLE CLIMATISEUR', 'DIAGNOSTIC AUTO', "ÉQUILIBRAGE DE ROUE 15'' À 19''", 'GRAISSAGE', 'LAVAGE INTÉRIEUR EXTÉRIEUR',
              'PARALLÉLISME VÉHICULE LÉGER', 'POLISSAGE DES PHARES', 'RABOTAGE CULASSE', 'SERVICE GENIREC', 'SERVICES TÔLERIE', 'SOUDURE ÉCHAPPEMENT', 'VIDANGE AVEC CHANGEMENT DE FILTRE'] and any(o.startswith('LAVAGE INTÉRIEUR EXTÉRIEUR (45 min') for o in opts), str(opts))
    a.js("document.getElementById('modal-bl-svc').remove()")
    S.verifie('aucune erreur de script', not a.erreurs and not b.erreurs, str(a.erreurs[:3] + b.erreurs[:3]))

    print('7. Beaucoup de produits, téléphone')
    a.js("""()=>{ for(var i=0;i<700;i++) produits.push({id:nouvelId(),code:'P'+String(100+i).padStart(5,'0'),nom:'PIECE VOLUME '+String(i).padStart(4,'0'),refFab:'REF-'+i,marque:'MARQUE '+(i%9),categorieId:1+(i%4),uniteId:1,stockMin:2,niv1:25,niv2:20,niv3:15}); sauvegarder(); }"""); a.repos(900)
    a.aller('stock'); p.wait_for_timeout(300)
    n0 = p.locator('#etat-list tr').count(); suite = p.inner_text('#etat-suite').replace('\n', ' ')
    p.click('#etat-suite button:has-text("Afficher 300 de plus")'); n1 = p.locator('#etat-list tr').count()
    p.click('#etat-suite button:has-text("Tout afficher")'); n2 = p.locator('#etat-list tr').count(); vis = p.is_visible('#etat-suite')
    S.verifie('711 produits : 300 lignes affichées d\'abord, puis 300 de plus, puis tout ; le résumé compte toujours tous les produits', [n0, n1, n2] == [300, 600, 711] and '300 lignes affichées sur 711' in suite and not vis and a.js(TUILES)[0] == '711', str([n0, n1, n2]) + suite)
    p.fill('#etat-search', 'volume ref-650'); p.wait_for_timeout(350)
    S.verifie('la recherche porte sur tous les produits, pas seulement sur les lignes affichées', [l['nom'] for l in a.js(LIGNES)] == ['PIECE VOLUME 0650'], str([l['nom'] for l in a.js(LIGNES)]))
    p.fill('#etat-search', ''); p.wait_for_timeout(300)
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('stock'); tp.wait_for_timeout(300)
    g = t.js("""(function(){var w=document.querySelector('#stk-etat .table-wrap').getBoundingClientRect(), q=document.querySelectorAll('#etat-tete th')[4].getBoundingClientRect(), r=document.querySelector('#etat-tete th.col-ref');
      return {page:document.documentElement.scrollWidth-innerWidth, qte:q.right<=w.right+0.5, ref:getComputedStyle(r).display, sous:getComputedStyle(document.querySelector('#etat-list .sous')).display, texte:document.querySelector('#etat-list .sous').textContent.trim()};})()""")
    S.verifie('téléphone : la page ne dépasse pas ; code, désignation et quantité visibles sans faire défiler ; référence et marque sous la désignation', g['page'] <= 1 and g['qte'] and g['ref'] == 'none' and g['sous'] == 'block' and len(g['texte']) > 3, str(g))
    tp.click('#etat-list tr:nth-child(2) .lien-code'); tp.wait_for_timeout(250)
    S.verifie('téléphone : la fiche s\'ouvre, sans dépasser en largeur', tp.is_visible('#stk-fiche') and tp.is_visible('.titre-fiche') and t.js("document.documentElement.scrollWidth-innerWidth") <= 1 and not t.erreurs, str(t.erreurs[:2]))
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('donnees'); t.js("showDTab('services')"); tp.set_input_files('#svc-fichier', 'tel_import_6.xlsx'); tp.wait_for_selector('#fenetre-import', state='visible', timeout=8000); tp.wait_for_timeout(150)
    S.verifie('téléphone : la fenêtre d\'import tient dans l\'écran', t.js("(function(){var b=document.querySelector('#fenetre-import .modal-box').getBoundingClientRect();return b.left>=-0.5&&b.right<=innerWidth+0.5&&b.bottom<=innerHeight+0.5&&document.documentElement.scrollWidth-innerWidth<=1;})()"))
    nav.close()
sys.exit(0 if S.bilan() else 1)
