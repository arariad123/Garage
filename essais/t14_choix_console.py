# Essai 14 : choisir en tapant, à la place des listes déroulantes : un service (bon de livraison), un élément du catalogue (devis),
#            un produit en stock (bon de livraison), le produit d'un ajustement d'inventaire ;
#            bouton d'accès à la console Firebase dans Paramètres > Utilisateurs.
import sys, json
from outils import *
S = Suite()
base_vide()

def docs(table):
    return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]

SERVICES = [('LAVAGE', 800, 30), ('LAVAGE + LAVAGE MOTEUR', 1500, 0), ('LAVAGE EXTERIEURE', 0, 0), ('LAVAGE INTERIEURE EXTERIEUR', 0, 45), ('VIDANGE AVEC CHANGEMENT DE FILTRE VEHICULE LEGER', 2500, 0),
            ('VIDANGE SANS CHANGEMENT DE FILTRE VEHICULE LEGER', 0, 0), ('VIDANGE AVEC CHANGEMENT DE FILTRE VEHICULE LOURD', 0, 0), ('PARALLELISME VEHICULE LEGER', 0, 0), ('DIAGNOSTIC AUTO', 0, 0),
            ("MAIN D'OEUVRE", 0, 0), ("ÉQUILIBRAGE DE ROUE 15'' À 19''", 1200, 0), ('RÉPARATION SYSTÈME CLIMATISEUR', 0, 0)]
NOMS = ['DIAGNOSTIC AUTO', "ÉQUILIBRAGE DE ROUE 15'' À 19''", 'LAVAGE', 'LAVAGE + LAVAGE MOTEUR', 'LAVAGE EXTERIEURE', 'LAVAGE INTERIEURE EXTERIEUR', "MAIN D'OEUVRE", 'PARALLELISME VEHICULE LEGER',
        'RÉPARATION SYSTÈME CLIMATISEUR', 'VIDANGE AVEC CHANGEMENT DE FILTRE VEHICULE LEGER', 'VIDANGE AVEC CHANGEMENT DE FILTRE VEHICULE LOURD', 'VIDANGE SANS CHANGEMENT DE FILTRE VEHICULE LEGER']
SEMER = """(L)=>{ var dt=today();
  L.forEach(function(x){ services.push({id:nouvelId(),nom:x[0],prix:x[1],duree:x[2],desc:''}); });
  clients.push({id:nouvelId(),nom:'SARL TRANSPORT DU SUD',tel:''}); fournisseurs.push({id:nouvelId(),nom:'EURL PIÈCES DU SUD',tel:''});
  [['FILTRE A HUILE HILUX','90915-YZZJ3CP','TOYOTA'],['HUILE 5W30 OPTIMA C3 LS 5L','EXOL5W30LS5L','EXOL'],['PLAQUETTE DE FREIN ARRIÈRE L200','044605A284','MITSUBISHI']].forEach(function(x,i){
    produits.push({id:nouvelId(),code:'P0000'+(i+1),nom:x[0],refFab:x[1],marque:x[2],categorieId:1,uniteId:1,stockMin:2,niv1:25,niv2:20,niv3:15}); });
  var f=fournisseurs[0], pr=produits[0], pr2=produits[1];
  bonsReception.push({id:nouvelId(),numero:'BR-0001/26',date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',
    lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:1,categorieNom:'',uniteId:1,uniteAbr:'pce',qte:10,pu:1000,total:10000,impactStock:true},
            {produitId:pr2.id,designation:pr2.nom,refFab:'',marque:'',categorieId:1,categorieNom:'',uniteId:1,uniteAbr:'pce',qte:6,pu:7500,total:45000,impactStock:true}],totalHT:55000,totalTVA:0,totalTTC:55000,statut:'valide'});
  sauvegarder(); }"""
LISTE = "(id)=>[].map.call(document.querySelectorAll('#'+id+'-liste .choix-item'),function(e){return e.querySelector('.choix-texte').textContent;})"
NOTES = "(id)=>[].map.call(document.querySelectorAll('#'+id+'-liste .choix-item'),function(e){var n=e.querySelector('.choix-note');return n?n.textContent.replace(/\\u00a0/g,' '):'';})"
ACTIF = "(function(){var a=document.activeElement;return a?(a.id||a.tagName):'';})()"

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.js(SEMER, [list(x) for x in SERVICES]); a.repos(500)
    ids = {s['nom']: s['id'] for s in a.js("services")}

    print('1. Bon de livraison : choisir un service en tapant')
    a.aller('bl'); a.js("showBLTab('nouveau')"); p.fill('#bl-client-txt', 'sarl'); p.click('#ac-bl-client .ac-item')
    p.click('button[onclick="addBLLineFromServices()"] >> nth=0'); p.wait_for_timeout(150)
    S.verifie('la fenêtre « Choisir un service » n\'a plus de liste déroulante : un champ où l\'on tape, le curseur dedans', p.is_visible('#modal-bl-svc') and a.js("document.querySelectorAll('#modal-bl-svc select').length") == 0
              and p.is_visible('#bls-svc-id-txt') and a.js(ACTIF) == 'bls-svc-id-txt' and p.get_attribute('#bls-svc-id-txt', 'placeholder') == 'TAPEZ POUR CHERCHER UN SERVICE...', a.js(ACTIF))
    S.verifie('sans rien taper : tous les services, dans l\'ordre alphabétique, et leur nombre', a.js(LISTE, 'bls-svc-id') == NOMS and p.inner_text('#bls-svc-id-compte') == '12 services', str(a.js(LISTE, 'bls-svc-id')))
    p.keyboard.type('lava'); p.wait_for_timeout(80)
    S.verifie('taper « lava » : il ne reste que les 4 lavages, « 4 services sur 12 »', a.js(LISTE, 'bls-svc-id') == NOMS[2:6] and p.inner_text('#bls-svc-id-compte') == '4 services sur 12' and p.input_value('#bls-svc-id-txt') == 'LAVA', str(a.js(LISTE, 'bls-svc-id')))
    S.verifie('la durée et le prix connus sont rappelés sur la ligne', a.js(NOTES, 'bls-svc-id') == ['30 min — 800,00 DA', '1 500,00 DA', '', '45 min'], str(a.js(NOTES, 'bls-svc-id')))
    r = {}
    for cle, txt in [('mots', 'leger vidange'), ('accent', 'reparation systeme'), ('apostrophe', "main d'o"), ('rien', 'zzz')]:
        p.fill('#bls-svc-id-txt', txt); p.wait_for_timeout(60); r[cle] = a.js(LISTE, 'bls-svc-id')
    S.verifie('plusieurs mots dans n\'importe quel ordre ; sans les accents ; avec une apostrophe', r['mots'] == [NOMS[9], NOMS[11]] and r['accent'] == ['RÉPARATION SYSTÈME CLIMATISEUR'] and r['apostrophe'] == ["MAIN D'OEUVRE"] and r['rien'] == [], str(r))
    S.verifie('rien ne correspond : message clair', 'AUCUN SERVICE NE CORRESPOND À « ZZZ »' in p.inner_text('#bls-svc-id-liste'), p.inner_text('#bls-svc-id-liste'))
    a.vider(); p.click('button[onclick="confirmerAjoutBLService()"]'); p.wait_for_timeout(100)
    S.verifie('« Ajouter » sans avoir choisi : message, rien n\'est ajouté, la fenêtre reste', a.dernier() == ['CHOISISSEZ UN SERVICE DANS LA LISTE.'] and a.js("currentBLLines.length") == 0 and p.is_visible('#modal-bl-svc'), str(a.dernier()))
    p.fill('#bls-svc-id-txt', 'lava'); p.wait_for_timeout(60); p.click('#bls-svc-id-liste .choix-item >> nth=0'); p.wait_for_timeout(100)
    S.verifie('un clic sur une ligne la choisit : le nom dans le champ, la ligne cochée seule dans la liste', p.input_value('#bls-svc-id-txt') == 'LAVAGE' and p.input_value('#bls-svc-id') == str(ids['LAVAGE']) and a.js(LISTE, 'bls-svc-id') == ['LAVAGE']
              and a.js("document.querySelectorAll('#bls-svc-id-liste .choix-item.choisi .ic-check').length") == 1, p.input_value('#bls-svc-id-txt'))
    S.verifie('le prix du service se remplit tout seul et le curseur passe au prix', p.input_value('#bls-svc-pu') == '800' and a.js(ACTIF) == 'bls-svc-pu' and '800,00' in p.inner_text('#bls-svc-net').replace('\u00a0', ' '), p.input_value('#bls-svc-pu') + a.js(ACTIF))
    S.verifie('quantité, prix et remise tiennent sur une seule rangée', len(set(a.js("['bls-svc-qte','bls-svc-pu','bls-svc-rem'].map(function(i){return Math.round(document.getElementById(i).getBoundingClientRect().top);})"))) == 1)
    p.fill('#bls-svc-id-txt', 'vidange'); p.wait_for_timeout(60)
    S.verifie('retaper un texte abandonne le choix précédent et rouvre la liste', p.input_value('#bls-svc-id') == '' and len(a.js(LISTE, 'bls-svc-id')) == 3)
    p.fill('#bls-svc-id-txt', 'lava'); p.focus('#bls-svc-id-txt'); p.keyboard.press('ArrowDown'); p.wait_for_timeout(40)
    actif = a.js("document.querySelector('#bls-svc-id-liste .choix-item.actif .choix-texte').textContent")
    p.keyboard.press('Enter'); p.wait_for_timeout(80)
    S.verifie('au clavier : flèche bas puis Entrée choisit la deuxième ligne', actif == 'LAVAGE + LAVAGE MOTEUR' and p.input_value('#bls-svc-id') == str(ids['LAVAGE + LAVAGE MOTEUR']) and p.input_value('#bls-svc-pu') == '1500' and a.js(ACTIF) == 'bls-svc-pu', actif)
    p.keyboard.press('Enter'); p.wait_for_timeout(120)
    S.verifie('Entrée dans le prix ajoute la ligne et referme la fenêtre', a.js("currentBLLines.map(function(l){return [l.type,l.designation,l.qte,l.pu,l.impactStock];})") == [['service', 'LAVAGE + LAVAGE MOTEUR', 1, 1500, False]]
              and a.js("!document.getElementById('modal-bl-svc')"), str(a.js("currentBLLines")))

    print('2. Ce qui est tapé dans la recherche du bon sert de premier filtre')
    p.click('#bl-ac-input'); p.keyboard.type('lava'); p.wait_for_timeout(120)
    p.click('#bl-lines-container button[onclick="addBLLineFromServices()"]'); p.wait_for_timeout(150)
    sel = a.js("(function(){var t=document.getElementById('bls-svc-id-txt');return [t.value,t.selectionStart,t.selectionEnd];})()")
    S.verifie('« lava » tapé dans la recherche puis bouton SERVICE : la fenêtre s\'ouvre déjà filtrée sur LAVA', sel == ['LAVA', 0, 4] and a.js(LISTE, 'bls-svc-id') == NOMS[2:6] and a.js(ACTIF) == 'bls-svc-id-txt', str(sel))
    p.keyboard.type('diag'); p.wait_for_timeout(60)
    S.verifie('le texte repris est sélectionné : taper autre chose le remplace', p.input_value('#bls-svc-id-txt') == 'DIAG' and a.js(LISTE, 'bls-svc-id') == ['DIAGNOSTIC AUTO'])
    p.keyboard.press('Escape'); p.wait_for_timeout(80)
    S.verifie('Échap referme la fenêtre sans rien ajouter', a.js("!document.getElementById('modal-bl-svc')") and a.js("currentBLLines.length") == 1)
    p.fill('#bl-ac-input', 'p0000'); p.wait_for_timeout(120); p.click('#bl-lines-container button[onclick="addBLLineFromServices()"]'); p.wait_for_timeout(150)
    S.verifie('si le texte tapé ne correspond à aucun service (un code de produit), la fenêtre montre tous les services', p.input_value('#bls-svc-id-txt') == '' and len(a.js(LISTE, 'bls-svc-id')) == 12)
    p.fill('#bls-svc-id-txt', "equilibrage 15"); p.wait_for_timeout(60); p.click('#bls-svc-id-liste .choix-item'); p.fill('#bls-svc-qte', '4'); a.vider(); p.dblclick('button[onclick="confirmerAjoutBLService()"]'); p.wait_for_timeout(150)
    S.verifie('un nom avec accents et apostrophes se choisit ; un double clic sur « Ajouter » n\'ajoute qu\'une ligne', a.js("currentBLLines.map(function(l){return [l.designation,l.qte,l.pu];})") == [['LAVAGE + LAVAGE MOTEUR', 1, 1500], ["ÉQUILIBRAGE DE ROUE 15'' À 19''", 4, 1200]]
              and not a.dialogues and p.input_value('#bl-ac-input') == '', str(a.js("currentBLLines.map(function(l){return [l.designation,l.qte,l.pu];})")) + str(a.dialogues))
    a.vider(); p.click('button[onclick="saveBL(\'valide\')"]'); a.repos(400)
    bl = docs('bonsLivraison')
    S.verifie('le bon de livraison s\'enregistre avec ses deux lignes de service (1 500 + 4 × 1 200 = 6 300)', len(bl) == 1 and bl[0]['numero'] == 'BL-0001/26' and bl[0]['totalHT'] == 6300 and [l['type'] for l in bl[0]['lignes']] == ['service', 'service']
              and bl[0]['lignes'][1]['serviceId'] == ids["ÉQUILIBRAGE DE ROUE 15'' À 19''"], str(bl)[:300] + str(a.dialogues))

    print('3. Devis : choisir dans le catalogue en tapant')
    a.aller('devis'); a.js("showDevisTab('nouveau')"); p.fill('#dv-client-txt', 'sarl'); p.click('#ac-dv-client .ac-item')
    p.click('button[onclick="addDVLineFromCatalogue()"]'); p.wait_for_timeout(150)
    groupes = a.js("[].map.call(document.querySelectorAll('#cat-item-liste > div'),function(e){return e.className.indexOf('choix-groupe')>-1?'#'+e.textContent:e.querySelector('.choix-texte').textContent;})")
    S.verifie('catalogue du devis : plus de liste déroulante ; les services puis les produits, 15 éléments', a.js("document.querySelectorAll('#modal-dv-cat select').length") == 0 and groupes == ['#SERVICES'] + NOMS + ['#PRODUITS', 'FILTRE A HUILE HILUX', 'HUILE 5W30 OPTIMA C3 LS 5L', 'PLAQUETTE DE FREIN ARRIÈRE L200']
              and p.inner_text('#cat-item-compte') == '15 éléments' and a.js(ACTIF) == 'cat-item-txt', str(groupes))
    r = {}
    for cle, txt in [('code', 'p00002'), ('ref', '044605'), ('marque', 'toyota'), ('accent', 'frein arriere'), ('service', 'lavage moteur'), ('deux', 'filtre')]:
        p.fill('#cat-item-txt', txt); p.wait_for_timeout(60); r[cle] = a.js(LISTE, 'cat-item')
    S.verifie('un produit se trouve par son code, sa référence, sa marque ou son nom sans accent ; un service par son nom', r['code'] == ['HUILE 5W30 OPTIMA C3 LS 5L'] and r['ref'] == ['PLAQUETTE DE FREIN ARRIÈRE L200'] and r['marque'] == ['FILTRE A HUILE HILUX']
              and r['accent'] == ['PLAQUETTE DE FREIN ARRIÈRE L200'] and r['service'] == ['LAVAGE + LAVAGE MOTEUR'] and r['deux'] == [NOMS[9], NOMS[10], NOMS[11], 'FILTRE A HUILE HILUX'], str(r))
    idP = a.js("produits[0].id")
    p.fill('#cat-item-txt', 'hilux'); p.wait_for_timeout(60); p.keyboard.press('Enter'); p.wait_for_timeout(100)
    S.verifie('choisir un produit : son prix de vente (PMP 1 000 + 25 %) se remplit, le curseur passe à la quantité', p.input_value('#cat-item') == 'p_%d' % idP and p.input_value('#cat-pu') == '1250' and a.js(ACTIF) == 'cat-qte', p.input_value('#cat-pu') + a.js(ACTIF))
    p.keyboard.type('3'); p.keyboard.press('Enter'); p.wait_for_timeout(120)
    p.click('button[onclick="addDVLineFromCatalogue()"]'); p.wait_for_timeout(120); p.keyboard.type('diag'); p.keyboard.press('Enter'); p.wait_for_timeout(80)
    f2 = a.js(ACTIF); p.keyboard.type('3000'); p.keyboard.press('Enter'); p.wait_for_timeout(120)
    S.verifie('choisir un service : le curseur passe au prix ; Entrée ajoute la ligne', f2 == 'cat-pu' and a.js("currentDVLines.map(function(l){return [l.type,l.designation,l.qte,l.pu,l.produitId||0];})") == [['produit', 'FILTRE A HUILE HILUX', 3, 1250, idP], ['service', 'DIAGNOSTIC AUTO', 1, 3000, 0]]
              and a.js("!document.getElementById('modal-dv-cat')"), f2 + str(a.js("currentDVLines.map(function(l){return [l.type,l.designation,l.qte,l.pu];})")))
    a.vider(); p.click('button[onclick="saveDV(\'envoye\')"]'); a.repos(300)
    dv = docs('devis')
    S.verifie('le devis s\'enregistre (3 × 1 250 + 3 000 = 6 750)', len(dv) == 1 and dv[0]['numero'] == 'DEV-0001/26' and dv[0]['totalHT'] == 6750, str(dv)[:200] + str(a.dialogues))

    print('4. Paramètres > Utilisateurs : accès direct à la console Firebase')
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); p.wait_for_timeout(120)
    l = a.js("(function(){var l=document.getElementById('lien-comptes-firebase');return {vu:l.offsetParent!==null,href:l.href,cible:l.target,rel:l.rel,texte:l.textContent.replace(/\\s+/g,' ').trim(),balise:l.tagName};})()")
    S.verifie('bouton « Ajouter un compte (console Firebase) » dans la gestion des utilisateurs', l['vu'] and l['texte'] == 'Ajouter un compte (console Firebase)' and l['balise'] == 'A' and p.is_visible('#usr-list'), str(l))
    S.verifie('il ouvre, dans un nouvel onglet, la page des comptes du projet Firebase de config.js', l['href'] == 'https://console.firebase.google.com/project/essai/authentication/users' and l['cible'] == '_blank' and 'noopener' in l['rel'], str(l))
    S.verifie('le texte d\'aide renvoie au bouton', 'le bouton ci-dessus ouvre la page Authentication > Utilisateurs' in p.inner_text('#par-utilisateurs').replace('\u00a0', ' '), p.inner_text('#par-utilisateurs')[:300])
    a.js("window.__proj=window.CONFIG_GARAGE.projectId;window.CONFIG_GARAGE.projectId='';renderUtilisateurs()")
    cache = not p.is_visible('#lien-comptes-firebase'); a.js("window.CONFIG_GARAGE.projectId=window.__proj;document.getElementById('lien-comptes-firebase').style.display='';renderUtilisateurs()")
    S.verifie('sans projet Firebase connu, le bouton ne s\'affiche pas', cache and p.is_visible('#lien-comptes-firebase'))
    b = Poste(nav, 'B').ouvrir().connexion('magasin@essai.dz', 'secret2'); pb = b.page; b.repos()
    S.verifie('un compte qui n\'est pas administrateur n\'a pas la page Paramètres (donc pas ce bouton)', b.js("sessionUser.role") == 'lecture' and not pb.is_visible('.nav-btn[data-page="parametres"]') and not pb.is_visible('#lien-comptes-firebase'), b.js("sessionUser.role"))
    S.verifie('aucune erreur de script', not a.erreurs and not b.erreurs, str(a.erreurs[:3] + b.erreurs[:3]))

    print('5. Téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('bl'); t.js("showBLTab('nouveau')"); tp.click('button[onclick="addBLLineFromServices()"] >> nth=0'); tp.wait_for_timeout(200)
    tp.fill('#bls-svc-id-txt', 'lavage'); tp.wait_for_timeout(100)
    g = t.js("(function(){var b=document.querySelector('#modal-bl-svc .modal-box').getBoundingClientRect(),l=document.getElementById('bls-svc-id-liste').getBoundingClientRect();return {dedans:b.left>=-0.5&&b.right<=innerWidth+0.5&&b.top>=-0.5&&b.bottom<=innerHeight+0.5,page:document.documentElement.scrollWidth-innerWidth,liste:Math.round(l.height),ligne:Math.round(document.querySelector('#bls-svc-id-liste .choix-item').getBoundingClientRect().height)};})()")
    S.verifie('téléphone : la fenêtre tient dans l\'écran, les lignes sont assez hautes pour le doigt', g['dedans'] and g['page'] <= 1 and g['ligne'] >= 34 and g['liste'] > 100, str(g))
    tp.click('#bls-svc-id-liste .choix-item >> nth=1'); tp.wait_for_timeout(100); tp.fill('#bls-svc-pu', '1800'); tp.click('button[onclick="confirmerAjoutBLService()"]'); tp.wait_for_timeout(150)
    S.verifie('téléphone : toucher une ligne la choisit, « Ajouter » ajoute le service', t.js("currentBLLines.map(function(l){return [l.designation,l.pu];})") == [['LAVAGE + LAVAGE MOTEUR', 1800]] and not t.erreurs, str(t.js("currentBLLines")) + str(t.erreurs[:2]))
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('parametres'); t.js("showParTab('utilisateurs')"); tp.wait_for_timeout(150)
    S.verifie('téléphone : le bouton de la console est visible et la page ne dépasse pas', tp.is_visible('#lien-comptes-firebase') and t.js("document.documentElement.scrollWidth-innerWidth") <= 1)

    print('6. Bon de livraison : choisir un produit en stock en tapant')
    idP1, idP2, idP3 = a.js("produits.map(function(x){return x.id;})")
    a.aller('bl'); a.js("showBLTab('nouveau')"); p.fill('#bl-client-txt', 'sarl'); p.click('#ac-bl-client .ac-item')
    p.click('button[onclick="addBLLineFromStock()"]'); p.wait_for_timeout(150)
    S.verifie('« Depuis stock » : plus de liste déroulante, un champ où l\'on tape, le curseur dedans', a.js("document.querySelectorAll('#modal-bl-stock select').length") == 0 and a.js(ACTIF) == 'bls-produit-txt'
              and p.get_attribute('#bls-produit-txt', 'placeholder') == 'TAPEZ LE NOM, LE CODE OU LA RÉFÉRENCE...', a.js(ACTIF))
    S.verifie('seulement les produits en stock, par ordre alphabétique, avec leur code et leur stock', a.js(LISTE, 'bls-produit') == ['FILTRE A HUILE HILUX', 'HUILE 5W30 OPTIMA C3 LS 5L'] and a.js(NOTES, 'bls-produit') == ['P00001 — stock : 10', 'P00002 — stock : 6']
              and p.inner_text('#bls-produit-compte') == '2 produits en stock', str(a.js(NOTES, 'bls-produit')) + p.inner_text('#bls-produit-compte'))
    S.verifie('tant que rien n\'est choisi, le bouton de la fiche produit est inactif', p.is_disabled('#bls-btn-fiche'))
    r = {}
    for cle, txt in [('code', 'p00002'), ('ref', 'exol5w'), ('marque', 'toyota'), ('mots', 'hilux filtre'), ('horsStock', 'plaquette')]:
        p.fill('#bls-produit-txt', txt); p.wait_for_timeout(60); r[cle] = a.js(LISTE, 'bls-produit')
    S.verifie('un produit se trouve par son code, sa référence, sa marque ou des mots de son nom ; un produit sans stock n\'est pas proposé', r == {'code': ['HUILE 5W30 OPTIMA C3 LS 5L'], 'ref': ['HUILE 5W30 OPTIMA C3 LS 5L'],
              'marque': ['FILTRE A HUILE HILUX'], 'mots': ['FILTRE A HUILE HILUX'], 'horsStock': []} and 'AUCUN PRODUIT EN STOCK NE CORRESPOND À « PLAQUETTE »' in p.inner_text('#bls-produit-liste'), str(r))
    a.vider(); p.click('button[onclick="confirmerAjoutBLStock()"]'); p.wait_for_timeout(80)
    S.verifie('« Ajouter » sans avoir choisi : message, rien n\'est ajouté', a.dernier() == ['CHOISISSEZ UN PRODUIT DANS LA LISTE.'] and a.js("currentBLLines.length") == 0 and p.is_visible('#modal-bl-stock'), str(a.dernier()))
    p.fill('#bls-produit-txt', 'hilux'); p.wait_for_timeout(60); p.focus('#bls-produit-txt'); p.keyboard.press('Enter'); p.wait_for_timeout(100)
    info = p.inner_text('#bls-prix-info').replace('\u00a0', ' ')
    S.verifie('Entrée choisit le produit : prix de vente rempli (PMP 1 000 + 25 %), rappel du PMP et des 3 niveaux, curseur dans la quantité', p.input_value('#bls-produit') == str(idP1) and p.input_value('#bls-pu') == '1250' and a.js(ACTIF) == 'bls-qte'
              and 'PRIX ACHAT (PMP): 1 000,00 DA' in info and 'NIVEAU 2: 1 200,00 DA' in info and not p.is_disabled('#bls-btn-fiche') and '1 250,00' in p.inner_text('#bls-net').replace('\u00a0', ' '), info + a.js(ACTIF))
    a.fenetres.clear(); p.click('#bls-btn-fiche'); p.wait_for_timeout(600)
    S.verifie('le bouton « Fiche produit & historique » ouvre la fiche du produit choisi', len(a.fenetres) == 1 and 'FILTRE A HUILE HILUX' in a.fenetres[0] and 'BR-0001/26' in a.fenetres[0], str(a.fenetres)[:150])
    p.fill('#bls-produit-txt', 'huile 5w'); p.wait_for_timeout(60)
    S.verifie('retaper un texte abandonne le choix : plus de prix ni de fiche de l\'ancien produit à l\'écran', p.input_value('#bls-produit') == '' and p.inner_text('#bls-prix-info') == '' and p.inner_text('#bls-net') == '' and p.is_disabled('#bls-btn-fiche'))
    p.click('#bls-produit-liste .choix-item'); p.wait_for_timeout(80); p.keyboard.type('2'); p.keyboard.press('Enter'); p.wait_for_timeout(120)
    S.verifie('clic sur la ligne, quantité 2, Entrée : la ligne de produit est ajoutée (prix 7 500 + 25 % = 9 375) et la fenêtre se referme',
              a.js("currentBLLines.map(function(l){return [l.type,l.produitId,l.designation,l.qte,l.pu,l.impactStock,l.code];})") == [['produit', idP2, 'HUILE 5W30 OPTIMA C3 LS 5L', 2, 9375, True, 'P00002']] and a.js("!document.getElementById('modal-bl-stock')"),
              str(a.js("currentBLLines.map(function(l){return [l.type,l.designation,l.qte,l.pu];})")))
    p.click('#bl-ac-input'); p.keyboard.type('hilu'); p.wait_for_timeout(120); p.click('button[onclick="addBLLineFromStock()"]'); p.wait_for_timeout(150)
    S.verifie('« hilu » tapé dans la recherche du bon puis « Depuis stock » : la fenêtre s\'ouvre déjà filtrée', p.input_value('#bls-produit-txt') == 'HILU' and a.js(LISTE, 'bls-produit') == ['FILTRE A HUILE HILUX'])
    p.keyboard.press('Escape'); p.wait_for_timeout(80)
    S.verifie('Échap referme la fenêtre sans rien ajouter', a.js("!document.getElementById('modal-bl-stock')") and a.js("currentBLLines.length") == 1)
    a.vider(); p.click('button[onclick="saveBL(\'valide\')"]'); a.repos(400)
    bl = [d for d in docs('bonsLivraison') if d['numero'] == 'BL-0002/26']
    S.verifie('le bon de livraison s\'enregistre et sort 2 du stock (6 → 4)', len(bl) == 1 and bl[0]['totalHT'] == 18750 and a.js("produits[1].stock") == 4, str(bl)[:200] + str(a.dialogues))

    print('7. Stock : choisir le produit d\'un ajustement d\'inventaire en tapant')
    a.aller('stock'); p.wait_for_timeout(200); p.click('button[onclick="ouvrirInventaire()"]'); p.wait_for_timeout(150)
    S.verifie('« Ajustement inventaire » : le produit se choisit en tapant (il ne reste que la liste des motifs), curseur dans le champ', a.js("[].map.call(document.querySelectorAll('#modal-inventaire select'),function(x){return x.id;})") == ['inv-motif']
              and a.js(ACTIF) == 'inv-produit-txt' and not p.is_visible('#inv-stock-info'), str(a.js("[].map.call(document.querySelectorAll('#modal-inventaire select'),function(x){return x.id;})")))
    S.verifie('tous les produits, par ordre alphabétique, avec leur code et leur stock', a.js(LISTE, 'inv-produit') == ['FILTRE A HUILE HILUX', 'HUILE 5W30 OPTIMA C3 LS 5L', 'PLAQUETTE DE FREIN ARRIÈRE L200']
              and a.js(NOTES, 'inv-produit') == ['P00001 — stock : 10', 'P00002 — stock : 4', 'P00003 — stock : 0'] and p.inner_text('#inv-produit-compte') == '3 produits', str(a.js(NOTES, 'inv-produit')))
    p.keyboard.type('arriere'); p.wait_for_timeout(60); l1 = a.js(LISTE, 'inv-produit'); p.fill('#inv-produit-txt', '90915'); p.wait_for_timeout(60); l2 = a.js(LISTE, 'inv-produit')
    S.verifie('recherche sans accent, par référence', l1 == ['PLAQUETTE DE FREIN ARRIÈRE L200'] and l2 == ['FILTRE A HUILE HILUX'], str(l1) + str(l2))
    p.focus('#inv-produit-txt'); p.keyboard.press('Enter'); p.wait_for_timeout(100)
    S.verifie('le produit choisi : son stock système s\'affiche (10), le curseur passe au stock réel constaté', p.input_value('#inv-produit') == str(idP1) and p.is_visible('#inv-stock-info') and p.inner_text('#inv-stock-sys') == '10' and a.js(ACTIF) == 'inv-stock-reel', a.js(ACTIF))
    p.keyboard.type('8'); p.wait_for_timeout(60); ecart = p.inner_text('#inv-ecart')
    p.fill('#inv-produit-txt', 'huile 5w'); p.wait_for_timeout(60)
    S.verifie('l\'écart se calcule (−2) ; retaper un texte abandonne le choix et cache le stock de l\'ancien produit', ecart == '-2' and p.input_value('#inv-produit') == '' and not p.is_visible('#inv-stock-info'), ecart)
    a.vider(); p.select_option('#inv-motif', 'INVENTAIRE PHYSIQUE'); p.click('button[onclick="confirmerAjustement()"]'); p.wait_for_timeout(80)
    S.verifie('valider sans produit choisi : message, rien n\'est enregistré', a.dernier() == ['CHOISISSEZ UN PRODUIT DANS LA LISTE.'] and len(docs('ajustements')) == 0, str(a.dernier()))
    p.fill('#inv-produit-txt', 'hilux'); p.wait_for_timeout(60); p.click('#inv-produit-liste .choix-item'); p.keyboard.type('8'); a.vider(); a.reponses = [True]; p.click('button[onclick="confirmerAjustement()"]'); a.repos(600)
    aj = docs('ajustements')
    S.verifie('l\'ajustement s\'enregistre (10 → 8) et l\'état du stock se met à jour', len(aj) == 1 and aj[0]['produitId'] == idP1 and aj[0]['ecart'] == -2 and aj[0]['reel'] == 8 and aj[0]['motif'] == 'INVENTAIRE PHYSIQUE'
              and any('AJUSTEMENT EFFECTUÉ' in m for m in a.dernier()) and a.js("!document.getElementById('modal-inventaire')") and '8' in p.inner_text('#etat-list tr:has-text("P00001") td:nth-child(5)'), str(aj) + str(a.dernier()))
    p.click('#etat-list button.lien-code:has-text("P00002")'); p.wait_for_timeout(200); p.click('button[onclick="ouvrirInventaire()"]'); p.wait_for_timeout(150)
    S.verifie('ouvert depuis la fiche d\'un produit : ce produit est déjà choisi, son stock affiché, le curseur dans le stock réel', p.input_value('#inv-produit-txt') == 'HUILE 5W30 OPTIMA C3 LS 5L' and p.input_value('#inv-produit') == str(idP2)
              and p.inner_text('#inv-stock-sys') == '4' and a.js(ACTIF) == 'inv-stock-reel', p.input_value('#inv-produit-txt') + a.js(ACTIF))
    p.click('#modal-inventaire .btn-group .btn-secondary'); a.js("showStockTab('etat')"); p.fill('#etat-search', 'huile'); p.wait_for_timeout(300); p.click('button[onclick="ouvrirInventaire()"]'); p.wait_for_timeout(150)
    S.verifie('ouvert depuis l\'état du stock avec une recherche en cours : la fenêtre reprend ce filtre', p.input_value('#inv-produit-txt') == 'HUILE' and a.js(LISTE, 'inv-produit') == ['FILTRE A HUILE HILUX', 'HUILE 5W30 OPTIMA C3 LS 5L'] and p.input_value('#inv-produit') == '')
    p.keyboard.press('Escape'); p.wait_for_timeout(80); p.fill('#etat-search', ''); p.wait_for_timeout(250)
    S.verifie('Échap referme la fenêtre ; aucune erreur de script', a.js("!document.getElementById('modal-inventaire')") and not a.erreurs, str(a.erreurs[:3]))
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('stock'); tp.wait_for_timeout(250); tp.click('button[onclick="ouvrirInventaire()"]'); tp.wait_for_timeout(200); tp.fill('#inv-produit-txt', 'huile'); tp.wait_for_timeout(80); tp.click('#inv-produit-liste .choix-item >> nth=1'); tp.wait_for_timeout(120)
    g = t.js("(function(){var b=document.querySelector('#modal-inventaire .modal-box').getBoundingClientRect();return {dedans:b.left>=-0.5&&b.right<=innerWidth+0.5&&b.top>=-0.5&&b.bottom<=innerHeight+0.5,page:document.documentElement.scrollWidth-innerWidth,sys:document.getElementById('inv-stock-sys').textContent};})()")
    S.verifie('téléphone : la fenêtre d\'ajustement tient dans l\'écran et le choix au doigt fonctionne', g['dedans'] and g['page'] <= 1 and g['sys'] == '4' and not t.erreurs, str(g) + str(t.erreurs[:2]))
    nav.close()
sys.exit(0 if S.bilan() else 1)
