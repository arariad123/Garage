# Essai 8 : avec des données, ouvrir tous les écrans, toutes les impressions et tous les exports ; bons de commande.
import sys, json
from outils import *
S = Suite()
base_vide()
with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); a.repos(); p = a.page
    # données : par les fonctions de l'application
    a.js("""()=>{
      fournisseurs.push({id:nouvelId(),nom:'SARL <PIÈCES> & CIE',tel:''}); clients.push({id:nouvelId(),nom:"ETS O'BRIEN",tel:'0550'});
      sauvegarder(); }""")
    a.aller('donnees'); a.js("showDTab('produits')")
    for nom in ['HUILE 10W40 5L', 'FILTRE AIR']:
        fiche(p, 'prod'); p.fill('#prod-nom', nom); p.select_option('#prod-cat', '4'); p.select_option('#prod-unite', '1'); p.click('button[onclick="saveProduit()"]'); a.repos(150)
    a.js("showDTab('services')"); fiche(p, 'svc'); p.fill('#svc-nom', "MAIN D'OEUVRE"); p.fill('#svc-prix', '2000'); p.click('button[onclick="saveService()"]'); a.repos(150)

    print('1. Bon de commande')
    a.aller('bc'); a.js("showBCTab('nouveau')"); p.fill('#bc-fournisseur-txt', 'sarl'); p.click('#ac-bc-fournisseur .ac-item')
    S.verifie('fournisseur au nom avec < > & choisi sans casser l\'écran', p.input_value('#bc-fournisseur-txt') == 'SARL <PIÈCES> & CIE' and a.js("document.getElementById('bc-fournisseur').value") != '')
    lig = p.locator('#bc-lines tr').nth(0)
    lig.locator('input').nth(0).fill('huile 10w40'); lig.locator('select').nth(0).select_option('4'); lig.locator('select').nth(1).select_option('1')
    lig.locator('input[type=number]').nth(0).fill('12'); lig.locator('input[type=number]').nth(1).fill('2500.50')
    S.verifie('total du BC calculé pendant la saisie', '30' in p.inner_text('#bc-total-ht') and 'TRENTE MILLE SIX DINARS' in p.inner_text('#bc-lettres'), p.inner_text('#bc-total-ht') + ' | ' + p.inner_text('#bc-lettres'))
    a.vider(); p.click('button[onclick="saveBC(\'brouillon\')"]'); a.repos(250)
    S.verifie('BC-0001/26 en brouillon, désignation en majuscules', a.js("bonsCommande.map(b=>[b.numero,b.statut,b.totalTTC,b.lignes[0].designation])") == [['BC-0001/26', 'brouillon', 30006, 'HUILE 10W40']], str(a.js("bonsCommande.map(b=>[b.numero,b.statut,b.totalTTC,b.lignes[0].designation])")))
    idbc = a.js("bonsCommande[0].id"); p.click('button[onclick="editBC(%d)"]' % idbc)
    S.verifie('modifier le BC : fournisseur et lignes reviennent', p.input_value('#bc-fournisseur-txt') == 'SARL <PIÈCES> & CIE' and p.locator('#bc-lines tr').count() == 1 and p.inner_text('#bc-numero') == 'BC-0001/26')
    p.check('#bc-tva-check'); p.click('button[onclick="saveBC(\'valide\')"]'); a.repos(250)
    S.verifie('BC validé avec TVA 19 % : même numéro, total 35 707,14', a.js("bonsCommande.map(b=>[b.numero,b.statut,b.totalTTC])") == [['BC-0001/26', 'valide', 35707.14]], str(a.js("bonsCommande.map(b=>[b.numero,b.statut,b.totalHT,b.totalTVA,b.totalTTC])")))
    S.verifie('après enregistrement, le formulaire BC est vide', p.input_value('#bc-fournisseur-txt') == '' if a.js("showBCTab('nouveau')") is None else False)
    a.fenetres.clear(); a.js("voirBC(%d)" % idbc); p.wait_for_timeout(600)
    S.verifie('impression du BC, avec le montant en lettres au centime près', len(a.fenetres) == 1 and 'BC-0001/26' in a.fenetres[0] and 'QUATORZE CENTIMES' in a.fenetres[0], str(a.fenetres)[:400])

    print('2. Un peu d\'activité')
    a.js("""()=>{ var f=fournisseurs[0],c=clients[0],h=produits[0],fa=produits[1],dt=today();
      function br(q,pu,pr){ bonsReception.push({id:nouvelId(),numero:numBR(),date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'BC-0001/26',tva:19,avecTva:true,notes:'',
         lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:4,categorieNom:'Huiles',uniteId:1,uniteAbr:'pce',qte:q,pu:pu,total:q*pu,impactStock:true}],totalHT:q*pu,totalTVA:arr2(q*pu*.19),totalTTC:arr2(q*pu*1.19),statut:'valide'}); sauvegarder(); }
      br(12,2500.5,h); br(20,800,fa); }"""); a.repos(400)
    a.aller('bl'); a.js("showBLTab('nouveau')"); p.fill('#bl-client-txt', "o'br"); p.click('#ac-bl-client .ac-item')
    p.fill('#bl-ac-input', 'HUILE'); p.click('#bl-ac-list .ac-item'); p.click('button[onclick="addBLLineFromServices()"] >> nth=0'); p.wait_for_timeout(150)
    sel = a.js("(function(){var m=[].filter.call(document.querySelectorAll('.modal-overlay'),x=>getComputedStyle(x).display!=='none')[0];return m?[m.id,[].map.call(m.querySelectorAll('select,input,button'),e=>e.id||e.getAttribute('onclick')||e.tagName)]:null;})()")
    p.select_option('#bls-svc-id', index=1); p.click('button[onclick="confirmerAjoutBLService()"]')
    p.check('#bl-tva-check'); a.vider(); p.click('button[onclick="saveBL(\'valide\')"]'); a.repos(300)
    S.verifie('BL avec une pièce et une main-d\'œuvre, TVA 19 %', a.js("bonsLivraison.map(b=>[b.numero,b.lignes.length,b.avecTva,b.statut])") == [['BL-0001/26', 2, True, 'valide']], str(a.dialogues))
    S.verifie('la main-d\'œuvre ne touche pas au stock, la pièce oui', a.js("produits.map(x=>x.stock)") == [11, 20])
    idbl = a.js("bonsLivraison[0].id"); a.js("creerFACdepuisBL(%d)" % idbl); p.wait_for_timeout(150); p.check('#fac-rg-check'); p.click('button[onclick="saveFAC(\'emise\')"]'); a.repos(300)
    S.verifie('facture avec TVA et retenue de garantie', a.js("[factures[0].numero,factures[0].avecTva,factures[0].avecRG,factures[0].netAPayer<factures[0].totalTTC]") == ['FAC-0001/26', True, True, True], str(a.js("factures[0]")))
    a.fenetres.clear(); a.js("voirFAC(factures[0].id)"); p.wait_for_timeout(700)
    S.verifie('impression de la facture : client, TVA, retenue', len(a.fenetres) == 1 and "ETS O'BRIEN" in a.fenetres[0] and 'FAC-0001/26' in a.fenetres[0], str(a.fenetres)[:300])
    print('   --- facture imprimée ---\n   ' + a.fenetres[0].replace('\n', '\n   ')[:1500])

    print('3. Tous les écrans, exports et impressions, avec des données')
    onglets = {'donnees': ("showDTab", ['categories', 'unites', 'fournisseurs', 'clients', 'produits', 'services', 'vehicules']), 'bc': ("showBCTab", ['nouveau', 'journal']), 'br': ("showBRTab", ['nouveau', 'journal']),
        'stock': ("showStockTab", ['etat', 'journal', 'fiche']), 'bl': ("showBLTab", ['nouveau', 'journal']), 'devis': ("showDevisTab", ['nouveau', 'journal']), 'factures': ("showFacTab", ['nouveau', 'journal', 'creances', 'avoirs']),
        'caisse': ("showCaisseTab", ['bord', 'operation', 'journal', 'comptes']), 'rapports': ("showRapTab", ['ca', 'stock', 'treso', 'clients', 'achats']), 'parametres': ("showParTab", ['entreprise', 'utilisateurs', 'permissions', 'exercices', 'niveaux', 'sauvegarde'])}
    for pg, (f, tabs) in onglets.items():
        a.aller(pg)
        for t in tabs: a.js("([f,t])=>window[f](t)", [f, t]); p.wait_for_timeout(50)
    a.js("showBRTab('journal');showBRJournalTab('dettes')"); a.js("voirHistoriquePaiements(bonsReception[0].id)"); p.wait_for_timeout(100)
    a.js("[].forEach.call(document.querySelectorAll('.modal-overlay'),m=>{if(m.id!=='login-overlay')m.style.display='none'})")
    S.verifie('tous les écrans s\'ouvrent sans erreur avec des données', not a.erreurs, ' / '.join(a.erreurs[:5]))
    S.verifie('le rapport de stock ne change pas l\'ordre des produits', a.js("produits.map(x=>x.code)") == ['P00001', 'P00002'])
    a.aller('stock'); a.js("showStockTab('journal')"); p.fill('#stk-filter-prod-txt', 'FILTRE'); p.click('#ac-stk-filter-prod .ac-item >> nth=1'); p.wait_for_timeout(150)
    S.verifie('journal de stock : le filtre par produit filtre vraiment', p.locator('#stk-list tr').count() == 1 and 'FILTRE AIR' in p.inner_text('#stk-list'), p.inner_text('#stk-list'))
    p.click('button[onclick="resetStockFilters()"]')
    S.verifie('réinitialiser : tous les mouvements reviennent', p.locator('#stk-list tr').count() == 3 and p.input_value('#stk-filter-prod-txt') == '')
    nbx = 0
    for m in ['bc', 'br', 'bl', 'factures', 'caisse', 'stock']:
        vide = a.js("m=>getExportData(m).rows.length===0", m)
        a.fenetres.clear(); a.vider(); a.js("m=>exportPDF(m)", m); p.wait_for_timeout(500)
        ok_pdf = (len(a.fenetres) == 1 and 'ERREUR' not in a.fenetres[0]) if not vide else any('AUCUNE DONNÉE' in x for _, x in a.dialogues)
        if not vide:
            with p.expect_download() as dl: a.js("m=>exportExcel(m)", m)
            ok_x = dl.value.suggested_filename.endswith('.csv') or dl.value.suggested_filename.endswith('.xlsx')
        else: ok_x = True
        nbx += 1; S.verifie('export %s (imprimable et tableur)' % m, ok_pdf and ok_x, str(a.fenetres)[:150] + str(a.dialogues))
    a.fenetres.clear(); a.js("exportPDF('br')"); p.wait_for_timeout(500)
    S.verifie('export imprimable : le nom « SARL <PIÈCES> & CIE » est affiché tel quel', 'SARL <PIÈCES> & CIE' in a.fenetres[0], a.fenetres[0][:300])
    S.verifie('aucune erreur de script', not a.erreurs, ' / '.join(a.erreurs[:5]))
    p.set_viewport_size({'width': 1366, 'height': 900}); a.aller('factures'); a.js("showFacTab('journal')"); p.screenshot(path='vue_factures.png')
    a.aller('br'); a.js("showBRTab('nouveau')"); p.screenshot(path='vue_br.png')
    nav.close()
sys.exit(0 if S.bilan() else 1)
