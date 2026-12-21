# Essai 10 : droit de timbre des factures payées en espèces ; pied de page des impressions ; export Excel (vraie bibliothèque).
import sys, json, datetime
from outils import *
S = Suite()
base_vide()

def docs(b, table):
    return [json.loads(v) for v in (b.get(table) or {}).values()]
def n(texte): return texte.replace('\u00a0', ' ').replace('\u202f', ' ').strip()

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); a.repos(); p = a.page

    print('1. Calcul du timbre (barème du code du timbre, art. 100)')
    cas = [(0, 0), (300, 0), (300.01, 5), (450, 5), (1000, 10), (5355, 54), (30000, 300), (30000.01, 451.5), (50000, 750), (100000, 1500), (100000.01, 2002), (169575, 3392), (-50, 0)]
    obtenu = a.js("(l)=>l.map(function(m){return calcTimbre(m);})", [c[0] for c in cas])
    S.verifie('13 montants : rien jusqu\'à 300 DA, 1 / 1,5 / 2 DA par tranche de 100 DA commencée, minimum 5 DA', obtenu == [c[1] for c in cas], str(list(zip([c[0] for c in cas], obtenu))))
    S.verifie('50 000 DA donne 750 DA et 100 000 DA donne 1 500 DA (exemples publiés)', a.js("[calcTimbre(50000),calcTimbre(100000)]") == [750, 1500])

    print('2. Sans numéros fiscaux de la société : pas de pied de page')
    a.js("""()=>{ clients.push({id:nouvelId(),nom:'SARL TRANSPORT DU SUD',adresse:'HASSI MESSAOUD',nif:'001530098765432'}); clients.push({id:nouvelId(),nom:'ETS BENALI'}); sauvegarder(); }"""); a.repos(300)
    def facture(ht, tva=True, especes=False, rg=None, statut='emise', client='transport'):
        a.aller('factures'); a.js("showFacTab('nouveau')"); p.fill('#fac-client-txt', client); p.click('#ac-fac-client .ac-item')
        a.js("(ht)=>{currentFACLines=[{designation:'VIDANGE ET CONTRÔLE',qte:1,pu:ht,remise:0,total:ht}];renderFACLines();}", ht)
        if tva: p.check('#fac-tva-check')
        if rg is not None: p.check('#fac-rg-check'); p.fill('#fac-rg-pct', str(rg)); p.dispatch_event('#fac-rg-pct', 'input')
        if especes: p.check('#fac-esp-check')
        vu = [p.is_visible('#fac-timbre-row'), n(p.inner_text('#fac-total-timbre')), n(p.inner_text('#fac-total-ttc')), p.inner_text('#fac-lettres')]
        a.vider(); p.click('button[onclick="saveFAC(\'%s\')"]' % statut); a.repos(300)
        return vu
    def fac(num): return a.js("(n)=>factures.find(function(f){return f.numero===n;})", num)
    facture(4500)
    a.fenetres.clear(); a.js("voirFAC(factures[0].id)"); p.wait_for_timeout(600)
    S.verifie('facture sans timbre ni numéros de société : ni ligne de timbre ni pied de page', len(a.fenetres) == 1 and 'TIMBRE' not in a.fenetres[0] and 'RC N°' not in a.fenetres[0] and 'NET À PAYER : 5 355,00 DA' in n(a.fenetres[0]), a.fenetres[0][-300:] if a.fenetres else '')
    a.aller('parametres')
    for c, v in {'nom': 'LOGISPRO', 'adresse': 'ZONE INDUSTRIELLE', 'wilaya': 'OUARGLA', 'rc': '30/00-0000001B24', 'nif': '002430000000001', 'nis': '002430040000001', 'art': '30040000001', 'rib': 'CPA 004 00123 4000123456 78'}.items(): p.fill('#ent-' + c, v)
    S.verifie('Paramètres > Entreprise : le barème du timbre est affiché avec ses valeurs d\'origine', [p.input_value('#ent-timbre' + k) for k in ['Actif', 'Seuil', 'T1', 'J1', 'T2', 'J2', 'T3', 'Min']] == ['oui', '300', '1', '30000', '1.5', '100000', '2', '5'], str([p.input_value('#ent-timbre' + k) for k in ['Actif', 'Seuil', 'T1', 'J1', 'T2', 'J2', 'T3', 'Min']]))
    a.vider(); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    ent = json.loads(base()['logispro']['reglages']['entreprise'])
    S.verifie('le barème est enregistré avec les informations de l\'entreprise', [ent.get('timbre' + k) for k in ['Actif', 'Seuil', 'T1', 'J1', 'T2', 'J2', 'T3', 'Min']] == ['oui', 300, 1, 30000, 1.5, 100000, 2, 5], str({k: v for k, v in ent.items() if k.startswith('timbre')}))

    print('3. Facture avec la case « paiement en espèces »')
    vu = facture(4500, especes=True)
    S.verifie('saisie : la ligne « droit de timbre » apparaît, le net à payer et le montant en lettres le comprennent', vu == [True, '54,00 DA', '5 409,00 DA', 'CINQ MILLE QUATRE CENT NEUF DINARS ALGÉRIENS'], str(vu))
    f2 = fac('FAC-0002/26')
    S.verifie('facture enregistrée : TTC inchangé (5 355), timbre 54, espèces = oui', [f2['totalTTC'], f2['timbre'], f2['especes'], f2['statut']] == [5355, 54, True, 'emise'] and [d for d in docs(base()['logispro'], 'factures') if d['numero'] == 'FAC-0002/26'][0]['timbre'] == 54, str(f2))
    a.js("showFacTab('journal')"); p.wait_for_timeout(100)
    ligne = n(p.locator('#fac-list tr', has_text='FAC-0002/26').inner_text())
    S.verifie('journal : total TTC, mention du timbre, reste = TTC + timbre', '5 355,00 DA' in ligne and '+ TIMBRE 54,00 DA' in ligne and '5 409,00 DA' in ligne, ligne)
    a.fenetres.clear(); a.js("voirFAC(factures.find(function(f){return f.numero==='FAC-0002/26';}).id)"); p.wait_for_timeout(600)
    imp = n(a.fenetres[0].replace('\t', ' ')) if a.fenetres else ''
    S.verifie('facture imprimée : total TTC, droit de timbre, net à payer, montant en lettres', all(x in imp for x in ['TOTAL TTC : 5 355,00 DA', 'DROIT DE TIMBRE (PAIEMENT EN ESPÈCES) : 54,00 DA', 'NET À PAYER : 5 409,00 DA', 'CINQ MILLE QUATRE CENT NEUF DINARS']), imp[-700:])
    S.verifie('facture imprimée : RIB en haut, et en pied de page RC N°, NIF, N° ART, NIS', 'RIB : CPA 004 00123 4000123456 78' in imp and all(x in imp[imp.index('Cachet et signature'):] for x in ['RC N° 30/00-0000001B24', 'NIF : 002430000000001', 'N° ART : 30040000001', 'NIS : 002430040000001']), imp[-400:])

    print('4. Encaissement : le timbre suit le mode de paiement')
    def ouvrir(num):
        a.aller('factures'); a.js("showFacTab('journal')"); a.js("(n)=>ouvrirReglementClient(factures.find(function(f){return f.numero===n;}).id)", num); p.wait_for_timeout(150)
    def etat(): return [n(p.inner_text('#reglement-client-info')).replace('\n', ' | '), p.input_value('#reg-cli-montant')]
    def payer(mode, montant=None):
        p.select_option('#reg-cli-mode', mode); p.wait_for_timeout(60)
        if montant is not None: p.fill('#reg-cli-montant', str(montant))
        p.select_option('#reg-cli-compte', index=1); a.vider(); p.click('button[onclick="enregistrerReglementClient()"]'); a.repos(300)
    # a) facture prévue en espèces, payée en espèces
    ouvrir('FAC-0002/26'); e0 = etat()
    S.verifie('fenêtre d\'encaissement : total et reste avec le timbre, montant proposé 5 409', 'TOTAL: 5 409,00 DA' in e0[0] and 'RESTE: 5 409,00 DA' in e0[0] and e0[1] == '5409.00', str(e0))
    payer('ESPECES')
    f2 = fac('FAC-0002/26'); ops = docs(base()['logispro'], 'operationsCaisse')
    S.verifie('payée en espèces : facture soldée, 5 409 DA entrés en caisse', [f2['statut'], f2['montantPaye'], f2['timbre']] == ['payee', 5409, 54] and [o['montant'] for o in ops] == [5409] and any('DONT DROIT DE TIMBRE : 54,00' in n(m) for _, m in a.dialogues), str(f2['statut']) + str(a.dialogues))
    # b) facture sans timbre prévu, payée en espèces : le timbre s'ajoute
    ouvrir('FAC-0001/26'); e1 = etat(); p.select_option('#reg-cli-mode', 'ESPECES'); p.wait_for_timeout(60); e2 = etat(); p.select_option('#reg-cli-mode', 'CHEQUE'); p.wait_for_timeout(60); e3 = etat()
    S.verifie('sans timbre prévu : 5 355 ; on choisit ESPÈCES : le timbre s\'ajoute (5 409) ; on choisit CHÈQUE : il disparaît (5 355)',
              e1[1] == '5355.00' and 'TIMBRE' not in e1[0] and e2[1] == '5409.00' and 'DONT DROIT DE TIMBRE (PAIEMENT EN ESPÈCES) : 54,00 DA' in e2[0] and e3[1] == '5355.00' and 'TIMBRE' not in e3[0], str([e1, e2, e3]))
    payer('ESPECES')
    f1 = fac('FAC-0001/26')
    S.verifie('enregistré en espèces : la facture reçoit son timbre et se solde à 5 409', [f1['statut'], f1['montantPaye'], f1['timbre'], f1['especes']] == ['payee', 5409, 54, True], str(f1))
    # c) facture prévue en espèces mais payée par virement : pas de timbre
    facture(10000, tva=False, especes=True)
    f3 = fac('FAC-0003/26'); ouvrir('FAC-0003/26'); e4 = etat(); p.select_option('#reg-cli-mode', 'VIREMENT'); p.wait_for_timeout(60); e5 = etat()
    S.verifie('timbre prévu (100) puis virement choisi : le timbre est retiré, 10 000 à encaisser', f3['timbre'] == 100 and e4[1] == '10100.00' and e5[1] == '10000.00' and 'EST RETIRÉ' in e5[0], str([f3['timbre'], e4, e5]))
    payer('VIREMENT')
    f3 = fac('FAC-0003/26')
    S.verifie('payée par virement : soldée à 10 000, timbre 0, espèces = non', [f3['statut'], f3['montantPaye'], f3['timbre'], f3['especes']] == ['payee', 10000, 0, False], str(f3))
    # d) paiement en deux fois : le timbre se décide au premier encaissement
    facture(10000, tva=False)
    ouvrir('FAC-0004/26'); payer('ESPECES', 4000)
    f4 = fac('FAC-0004/26')
    S.verifie('acompte de 4 000 en espèces : timbre 100 fixé, reste 6 100, facture toujours ouverte', [f4['statut'], f4['montantPaye'], f4['timbre']] == ['emise', 4000, 100] and any('RESTE: 6 100,00' in n(m) for _, m in a.dialogues), str(a.dialogues))
    ouvrir('FAC-0004/26'); p.select_option('#reg-cli-mode', 'CHEQUE'); p.wait_for_timeout(60); e6 = etat()
    S.verifie('solde par chèque : le timbre déjà fixé ne bouge plus (reste 6 100)', e6[1] == '6100.00' and 'RESTE: 6 100,00 DA' in e6[0], str(e6))
    p.fill('#reg-cli-montant', '9999'); p.select_option('#reg-cli-compte', index=1); a.vider(); p.click('button[onclick="enregistrerReglementClient()"]')
    S.verifie('un montant supérieur au reste est refusé', any('SUPÉRIEUR AU RESTE (6 100,00' in n(m) for _, m in a.dialogues) and fac('FAC-0004/26')['montantPaye'] == 4000, str(a.dialogues))
    p.fill('#reg-cli-montant', '500'); p.select_option('#reg-cli-mode', 'TRAITE'); p.wait_for_timeout(60)
    S.verifie('un montant tapé à la main n\'est pas remplacé quand on change de mode', p.input_value('#reg-cli-montant') == '500')
    p.fill('#reg-cli-montant', '6100'); payer('CHEQUE')
    S.verifie('soldée : 4 000 + 6 100 = 10 100', [fac('FAC-0004/26')['statut'], fac('FAC-0004/26')['montantPaye']] == ['payee', 10100])
    # e) retenue de garantie : le timbre se calcule sur ce qui est réglé
    vu = facture(100000, tva=True, especes=True, rg=5)
    f5 = fac('FAC-0005/26')
    S.verifie('avec retenue de garantie 5 % : timbre calculé sur TTC − retenue (114 000 → 2 280)', [f5['totalTTC'], f5['montantRG'], f5['timbre']] == [119000, 5000, 2280] and vu[1] == '2 280,00 DA' and vu[2] == '116 280,00 DA', str([f5['totalTTC'], f5['montantRG'], f5['timbre'], vu]))
    # f) brouillon
    facture(2000, tva=False, especes=True, statut='brouillon')
    idb = a.js("factures.find(function(f){return f.statut==='brouillon';}).id")
    a.js("showFacTab('journal')"); a.js("editFAC(%d)" % idb); p.wait_for_timeout(100)
    S.verifie('modifier un brouillon : la case « espèces » revient cochée, le timbre est recalculé', p.is_checked('#fac-esp-check') and n(p.inner_text('#fac-total-timbre')) == '20,00 DA' and n(p.inner_text('#fac-total-ttc')) == '2 020,00 DA', n(p.inner_text('#fac-total-ttc')))
    a.js("resetFACForm()")
    S.verifie('formulaire vidé : la case est décochée et la ligne de timbre masquée', not p.is_checked('#fac-esp-check') and not p.is_visible('#fac-timbre-row'))

    print('5. Créances, accueil, rapports, export')
    a.js("showFacTab('creances')"); p.wait_for_timeout(100)
    cr = n(p.inner_text('#cr-list'))
    S.verifie('créances : la facture avec retenue et timbre montre 121 280 dus (119 000 + 2 280)', '121 280,00 DA' in cr and 'DONT TIMBRE 2 280,00 DA' in cr, cr[:300])
    a.aller('dashboard'); p.wait_for_timeout(300)
    S.verifie('accueil : les créances clients comprennent le timbre (121 280)', '121 280,00 DA' in n(p.inner_text('#dash-kpis')), n(p.inner_text('#dash-kpis'))[:300])
    a.aller('rapports'); a.js("showRapTab('ca')"); p.wait_for_timeout(150)
    rap = n(p.inner_text('#rap-ca-content'))
    S.verifie('rapport du chiffre d\'affaires : colonne « Timbre » (54 + 54 + 0 + 100 + 2 280 = 2 488) et reste à encaisser 121 280', 'TIMBRE' in rap.upper() and '2 488,00 DA' in rap and '121 280,00 DA' in rap, rap[:500])
    ex = a.js("getExportData('factures')")
    l5 = [r for r in ex['rows'] if r[0] == 'FAC-0005/26'][0]
    S.verifie('export des factures : colonnes Total TTC, RG, Timbre, Net à payer, Payé, Reste', ex['headers'] == ['N° Facture', 'Date', 'Client', 'Total HT', 'TVA', 'Total TTC', 'RG', 'Timbre', 'Net à payer', 'Payé', 'Reste', 'Statut'] and l5[3:11] == [100000, 19000, 119000, 5000, 2280, 116280, 0, 121280], str(l5))
    # avoir sur une facture payée en espèces : le client est remboursé de ce qu'il a payé, timbre compris
    a.aller('factures'); a.js("showFacTab('journal')"); a.vider(); a.reponses = [True, True]
    a.js("creerAvoir(factures.find(function(f){return f.numero==='FAC-0002/26';}).id)"); a.repos(400)
    remb = [o for o in docs(base()['logispro'], 'operationsCaisse') if o['type'] == 'decaissement']
    S.verifie('avoir sur une facture payée en espèces : remboursement de 5 409 (timbre compris)', len(remb) == 1 and remb[0]['montant'] == 5409 and fac('FAC-0002/26')['statut'] == 'annulee', str(remb) + str(a.dialogues)[:200])

    print('6. Barème réglable')
    a.aller('parametres'); p.fill('#ent-timbreT1', '2'); a.vider(); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    b = Poste(nav, 'B').ouvrir().connexion('caisse@essai.dz', 'secret3'); b.repos()
    S.verifie('tarif 1 porté à 2 DA : 1 000 DA donnent 20 DA, sur ce poste et sur un autre', a.js("calcTimbre(1000)") == 20 and b.js("calcTimbre(1000)") == 20)
    S.verifie('les factures déjà émises gardent leur timbre', fac('FAC-0005/26')['timbre'] == 2280 and fac('FAC-0001/26')['timbre'] == 54)
    p.select_option('#ent-timbreActif', 'non'); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    vu = facture(4500, especes=True)
    S.verifie('calcul désactivé : case cochée mais timbre à 0', a.js("calcTimbre(50000)") == 0 and vu[1] == '0,00 DA' and vu[2] == '5 355,00 DA' and fac('FAC-0007/26')['timbre'] == 0, str(vu))
    a.aller('parametres'); p.select_option('#ent-timbreActif', 'oui'); p.fill('#ent-timbreT1', '1'); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    S.verifie('barème d\'origine remis', a.js("[calcTimbre(1000),calcTimbre(50000)]") == [10, 750])
    S.verifie('le poste B, qui n\'a rien fait, n\'a déclenché aucune erreur', not b.erreurs, ' / '.join(b.erreurs[:3]))

    print('7. Pied de page : les dix impressions, et chaque page d\'un long document')
    a.js("""()=>{ var f={id:nouvelId(),nom:'PIÈCES AUTO SUD',tel:'029 71 22 33',adresse:'OUARGLA',nif:'001930012345678'}; fournisseurs.push(f);
      var pr={id:nouvelId(),code:'P00001',nom:'FILTRE À HUILE',categorieId:1,uniteId:1,stockMin:2,niv1:25,niv2:20,niv3:15}; produits.push(pr); var c=clients[0], d=today(), L=[];
      for(var i=1;i<=95;i++) L.push({produitId:0,designation:'PIÈCE DE RECHANGE N° '+i,refFab:'REF-'+i,marque:'BOSCH',categorieId:1,categorieNom:'Pièces',uniteId:1,uniteAbr:'pce',qte:2,pu:1000+i,total:2*(1000+i),impactStock:false});
      bonsCommande.push({id:nouvelId(),numero:numBC(),date:d,fournisseurId:f.id,fournisseurNom:f.nom,lignes:[{designation:'FILTRE',categorieNom:'Pièces',refFab:'',uniteAbr:'pce',qte:1,pu:650,total:650}],totalHT:650,totalTVA:0,totalTTC:650,avecTva:false,tva:19,statut:'valide',notes:''});
      bonsReception.push({id:nouvelId(),numero:numBR(),date:d,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',lignes:L,totalHT:199120,totalTVA:37832.8,totalTTC:236952.8,statut:'valide'});
      bonsReception.push({id:nouvelId(),numero:numBR(),date:d,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:false,notes:'',lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:1,categorieNom:'Pièces',uniteId:1,uniteAbr:'pce',qte:5,pu:650,total:3250,impactStock:true}],totalHT:3250,totalTVA:0,totalTTC:3250,statut:'valide'});
      bonsLivraison.push({id:nouvelId(),numero:numBL(),date:d,clientId:c.id,clientNom:c.nom,lignes:[{produitId:pr.id,designation:pr.nom,qte:1,pu:900,remise:0,total:900,type:'produit'}],totalHT:900,totalTVA:0,totalTTC:900,avecTva:false,tva:19,statut:'valide',notes:'',montantPaye:0,paiements:[]});
      devis.push({id:nouvelId(),numero:numDV(),date:d,dateExpiration:d,clientId:c.id,clientNom:c.nom,lignes:[{designation:'VIDANGE',qte:1,pu:2000,remise:0,total:2000}],totalHT:2000,totalTVA:0,totalTTC:2000,avecTva:false,tva:19,statut:'en_cours',notes:''});
      sauvegarder(); }"""); a.repos(600)
    a.fenetres.clear()
    appels = ["voirBC(bonsCommande[0].id)", "voirBR(bonsReception[1].id)", "voirBL(bonsLivraison[0].id)", "voirDV(devis[0].id)", "voirFAC(factures[0].id)", "voirAvoir(avoirs[0].id)", "exportPDF('factures')", "consulterExercice(1)"]
    for fn in appels: a.js(fn); p.wait_for_timeout(450)
    a.aller('stock'); a.js("showStockTab('fiche')")
    for fn in ["voirFicheProduitComplet", "voirFicheProduitBL"]:
        try: a.js("(fn)=>window[fn](produits[0].id)", fn); p.wait_for_timeout(450)
        except Exception as e: a.fenetres.append('ERREUR ' + fn + ' ' + str(e)[:100])
    sans = [i for i, x in enumerate(a.fenetres) if not all(y in x.replace('\t', ' ') for y in ['RC N° 30/00-0000001B24', 'NIF : 002430000000001', 'N° ART : 30040000001', 'NIS : 002430040000001'])]
    S.verifie('les %d impressions (bons, devis, facture, avoir, export, exercice, fiches produit) portent le pied de page' % len(a.fenetres), len(a.fenetres) == 10 and not sans and not any('ERREUR' in x for x in a.fenetres), 'sans pied : %s | %s' % (sans, [x[:60] for x in a.fenetres if 'ERREUR' in x]))
    import pdfplumber
    a.ctx.remove_listener('page', a._fenetre)
    with a.ctx.expect_page() as nv: a.js("voirBR(bonsReception[0].id)")
    w = nv.value; w.wait_for_timeout(500); w.pdf(path='tel_pied_br.pdf', format='A4', print_background=True); w.close()
    a.ctx.on('page', a._fenetre)
    pages = []
    with pdfplumber.open('tel_pied_br.pdf') as pdf:
        for pg in pdf.pages:
            mots = pg.extract_words()
            pied = [m for m in mots if m['text'] in ('RC', 'NIF', 'NIS', 'ART') and m['top'] > pg.height * 0.8]
            y = min([m['top'] for m in pied] or [0])
            intrus = [m['text'] for m in mots if m['top'] >= y - 1 and ('PIÈCE' in m['text'] or 'BOSCH' in m['text'] or 'REF-' in m['text'] or 'DA' == m['text'])]
            pages.append((len(pied) == 4, round(pg.height - y), intrus[:3]))
    S.verifie('bon de 95 lignes imprimé sur %d pages : le pied est en bas de chaque page et rien ne passe dessous' % len(pages), len(pages) >= 4 and all(ok and not intrus for ok, _, intrus in pages), str(pages))

    print('8. Export Excel avec la vraie bibliothèque')
    p.wait_for_function("typeof XLSX!=='undefined'", timeout=10000)
    S.verifie('la bibliothèque d\'export est chargée depuis le site lui-même', a.js("[].some.call(document.scripts,function(s){return /(^|\\/)lib\\/xlsx\\.mini\\.min\\.js$/.test(s.getAttribute('src')||'');})") and not a.js("[].some.call(document.scripts,function(s){return /cdnjs|cloudflare/.test(s.src||'');})"))
    import openpyxl
    def classeur(module):
        with p.expect_download() as dl: a.js("(m)=>exportExcel(m)", module)
        chemin = 'tel_export_%s.xlsx' % module; dl.value.save_as(chemin)
        return dl.value.suggested_filename, openpyxl.load_workbook(chemin)
    nom, wb = classeur('factures'); ws = wb.active
    ent = [c.value for c in ws[1]]; lig = {r[0].value: r for r in ws.iter_rows(min_row=2)}
    r5 = lig['FAC-0005/26']
    S.verifie('fichier .xlsx : nom, en-têtes, une ligne par facture', nom.startswith('FACTURES_') and nom.endswith('.xlsx') and ent[:3] == ['N° Facture', 'Date', 'Client'] and ws.max_row == a.js("factures.length") + 1, nom + ' ' + str(ent))
    S.verifie('la date est une vraie date Excel (celle d\'aujourd\'hui), affichée jj/mm/aaaa', isinstance(r5[1].value, datetime.datetime) and r5[1].value.date() == datetime.date.today() and r5[1].number_format.lower() == 'dd/mm/yyyy', '%r %r' % (r5[1].value, r5[1].number_format))
    S.verifie('les montants sont des nombres à 2 décimales (119 000, timbre 2 280, reste 121 280)', [r5[5].value, r5[7].value, r5[10].value] == [119000, 2280, 121280] and r5[5].number_format == '#,##0.00' and isinstance(r5[5].value, (int, float)), str([c.value for c in r5]))
    S.verifie('le client et le statut restent du texte ; colonnes élargies ; filtre sur la première ligne', isinstance(r5[2].value, str) and r5[11].value == 'emise' and ws.column_dimensions['C'].width >= 15 and ws.auto_filter.ref == ws.dimensions, '%r %r %r' % (ws.column_dimensions['C'].width, ws.auto_filter.ref, ws.dimensions))
    autres = {}
    for m in ['bc', 'br', 'bl', 'devis', 'caisse', 'stock']:
        _, w2 = classeur(m); s2 = w2.active; col = [c.value for c in s2[1]].index('Date')
        autres[m] = all(isinstance(r[col].value, datetime.datetime) for r in s2.iter_rows(min_row=2)) and s2.max_row > 1
    S.verifie('BC, BR, BL, devis, caisse, stock : toutes les dates exportées sont de vraies dates', all(autres.values()), str(autres))
    _, w3 = classeur('stock'); s3 = w3.active; e3 = [c.value for c in s3[1]]
    S.verifie('journal de stock : la quantité reste un nombre simple, sans format monétaire', isinstance(s3.cell(2, e3.index('Qté') + 1).value, (int, float)) and s3.cell(2, e3.index('Qté') + 1).number_format == 'General', '%r' % s3.cell(2, e3.index('Qté') + 1).number_format)
    # secours CSV si la bibliothèque n'a pas pu se charger
    a.js("window.__XLSX=window.XLSX;window.XLSX=undefined")
    with p.expect_download() as dl: a.js("exportExcel('factures')")
    dl.value.save_as('tel_export.csv'); brut = open('tel_export.csv', 'rb').read(); csv = brut.decode('utf-8-sig')
    a.js("window.XLSX=window.__XLSX")
    l5 = [l for l in csv.split('\r\n') if l.startswith('FAC-0005/26')][0].split(';')
    S.verifie('sans la bibliothèque : fichier CSV lisible par Excel en français (point-virgule, virgule décimale, date jj/mm/aaaa, accents)', dl.value.suggested_filename.endswith('.csv') and brut[:3] == b'\xef\xbb\xbf' and csv.split('\r\n')[0].startswith('N° Facture;Date;Client;') and l5[1] == datetime.date.today().strftime('%d/%m/%Y') and l5[5] == '119000' and l5[7] == '2280', str(l5))
    S.verifie('aucune erreur de script', not a.erreurs, ' / '.join(a.erreurs[:5]))
    nav.close()
sys.exit(0 if S.bilan() else 1)
