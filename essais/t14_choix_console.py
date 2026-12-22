# Essai 14 : choisir un service ou un élément du catalogue en tapant (à la place de la liste déroulante) ;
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
  var f=fournisseurs[0], pr=produits[0];
  bonsReception.push({id:nouvelId(),numero:'BR-0001/26',date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',
    lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:1,categorieNom:'',uniteId:1,uniteAbr:'pce',qte:10,pu:1000,total:10000,impactStock:true}],totalHT:10000,totalTVA:0,totalTTC:10000,statut:'valide'});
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
    nav.close()
sys.exit(0 if S.bilan() else 1)
