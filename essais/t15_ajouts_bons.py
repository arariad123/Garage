# Essai 15 : ajouter une fiche sans quitter le bon — boutons « Nouveau fournisseur », « Nouveau client », « Nouveau véhicule »,
#            « Nouveau produit » dans les bons de commande, de réception, de livraison, les devis et les factures.
import sys, json
from outils import *
S = Suite()
base_vide()
def docs(table): return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
ACTIF = "document.activeElement.id||document.activeElement.className"
PAGE_ACTIVE = "document.querySelector('.page.active').id"
BOUTONS = "(page)=>[].map.call(document.querySelectorAll('#page-'+page+' [data-ajout]'),function(b){return [b.textContent.trim(),getComputedStyle(b).display!=='none'];})"
LIGNES_BR = "currentBRLines.map(function(l){return [l.designation,l.produitId||0,l.refFab||'',l.marque||'',l.qte,l.pu];})"
SEMER = """()=>{
  fournisseurs.push({id:nouvelId(),nom:'EURL PIÈCES DU SUD',tel:'',nif:'001630012345678'});
  clients.push({id:nouvelId(),nom:'SARL TRANSPORT DU SUD',tel:''});
  vehicules.push({id:nouvelId(),clientId:clients[0].id,matricule:'00123-116-30',marque:'TOYOTA',modele:'HILUX',annee:'2019',km:0});
  sauvegarder(); }"""
def nombres(page, i, qte, pu):
    """Quantité et prix de la ligne i d'un bon de réception."""
    nb = page.locator('#br-lines-container input[type=number]'); nb.nth(i * 2).fill(str(qte)); nb.nth(i * 2).dispatch_event('change')
    nb = page.locator('#br-lines-container input[type=number]'); nb.nth(i * 2 + 1).fill(str(pu)); nb.nth(i * 2 + 1).dispatch_event('change')
def enregistrer(page, prefixe): page.click('#fiche-%s .fiche-pied .btn-success' % prefixe)
def ouverte(page, prefixe): page.wait_for_selector('#fiche-' + prefixe, state='visible', timeout=5000)

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.js(SEMER); a.repos(300)
    a.aller('donnees'); a.js("showDTab('produits')"); fiche(p, 'prod'); p.fill('#prod-nom', 'huile 5w30 optima c3 ls 5l'); p.select_option('#prod-cat', '4'); p.fill('#prod-ref', 'exol5w30ls5l'); p.fill('#prod-marque', 'exol'); p.select_option('#prod-unite', '2')
    enregistrer(p, 'prod'); a.repos(300)

    print('1. Bon de réception : nouveau fournisseur sans quitter le bon')
    a.aller('br'); a.js("showBRTab('nouveau')"); p.wait_for_timeout(150)
    S.verifie('les boutons « Nouveau fournisseur » et « Nouveau produit » sont dans le bon ; l\'ancienne petite fenêtre de produit n\'existe plus',
              a.js(BOUTONS, 'br') == [['Nouveau fournisseur', True], ['Nouveau produit', True]] and a.js("!document.getElementById('br-modal-produit')&&typeof creerProduitRapide==='undefined'"), str(a.js(BOUTONS, 'br')))
    g = a.js("(function(){var r=function(i){return document.getElementById(i).getBoundingClientRect();},f=r('br-fournisseur-txt'),b=r('br-ref-bc'),n=document.querySelector('#page-br [data-ajout=four]').getBoundingClientRect();return [Math.abs(f.top-b.top)<=1,n.bottom<=f.top+1,n.right<=f.right+1,n.left>=f.left,Math.round(n.height)];})()")
    S.verifie('le bouton est sur la ligne du libellé, au-dessus du champ, sans décaler le champ par rapport à ses voisins', g[:4] == [True, True, True, True], str(g))
    p.fill('#br-notes', 'livraison du matin'); p.fill('#br-ref-bc', 'bc-0007/26')
    txt = p.locator('#br-lines-container input:not([type=number])'); txt.nth(0).fill('joint de culasse'); txt.nth(0).press('Tab'); p.wait_for_timeout(120)
    nombres(p, 0, 3, 4500)
    p.click('#br-fournisseur-txt'); p.keyboard.type('pieces'); p.wait_for_timeout(120); connu = p.inner_text('#ac-br-fournisseur')
    p.fill('#br-fournisseur-txt', ''); p.click('#br-fournisseur-txt'); p.keyboard.type('sarl nouvelle'); p.wait_for_timeout(120)
    S.verifie('un nom connu est proposé même tapé sans accent ; un nom inconnu propose « Créer le fournisseur … »', 'EURL PIÈCES DU SUD' in connu and 'Créer' not in connu
              and p.inner_text('#ac-br-fournisseur').strip() == 'Créer le fournisseur « SARL NOUVELLE »', connu + ' | ' + p.inner_text('#ac-br-fournisseur'))
    p.click('#ac-br-fournisseur .ac-creer'); ouverte(p, 'four')
    S.verifie('la fenêtre « Nouveau fournisseur » s\'ouvre par-dessus le bon, le nom tapé déjà repris, le curseur dans le nom, les coordonnées fiscales à saisir',
              a.js(PAGE_ACTIVE) == 'page-br' and p.inner_text('#fiche-four-titre') == 'Nouveau fournisseur' and p.input_value('#four-nom') == 'SARL NOUVELLE' and a.js(ACTIF) == 'four-nom' and p.is_visible('#four-nif') and p.is_visible('#four-rc'), a.js(ACTIF))
    a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(300)
    S.verifie('Échap sans rien avoir tapé de plus : la fenêtre se ferme sans question, rien n\'est créé, le bon est intact, le curseur revient sur le bouton',
              not p.is_visible('#fiche-four') and not a.dialogues and len(docs('fournisseurs')) == 1 and p.input_value('#br-fournisseur-txt') == 'SARL NOUVELLE' and p.input_value('#br-fournisseur') == ''
              and p.input_value('#br-notes') == 'LIVRAISON DU MATIN' and a.js("document.activeElement.getAttribute('data-champ')") == 'br-fournisseur', str(a.dialogues) + str(a.js(ACTIF)))
    p.click('#page-br [data-ajout="four"]'); ouverte(p, 'four'); nomRepris = p.input_value('#four-nom'); p.fill('#four-tel', '0550 11 22 33')
    a.vider(); a.reponses = [False]; p.click('#fiche-four .fiche-pied .btn-secondary'); p.wait_for_timeout(120); reste = p.is_visible('#fiche-four')
    a.reponses = [True]; p.click('#fiche-four .modal-close'); p.wait_for_timeout(250)
    S.verifie('« Annuler » après une saisie : confirmation demandée ; refusée, la fenêtre reste ; acceptée, elle se ferme et rien n\'est créé', nomRepris == 'SARL NOUVELLE' and reste and [d[0] for d in a.dialogues] == ['confirm', 'confirm']
              and 'FERMER SANS ENREGISTRER' in a.dialogues[0][1] and not p.is_visible('#fiche-four') and len(docs('fournisseurs')) == 1, str(a.dialogues))
    p.click('#page-br [data-ajout="four"]'); ouverte(p, 'four'); p.fill('#four-nom', ''); a.vider(); enregistrer(p, 'four'); p.wait_for_timeout(100)
    S.verifie('sans nom : « NOM REQUIS », la fenêtre reste ouverte', a.dernier() == ['NOM REQUIS.'] and p.is_visible('#fiche-four'), str(a.dernier()))
    p.fill('#four-nom', 'sarl nouvelle'); p.fill('#four-tel', '0550 11 22 33'); p.fill('#four-nif', '002430099887766'); p.fill('#four-rc', '30/00-0999999b24')
    a.vider(); enregistrer(p, 'four'); a.repos(300)
    f = [x for x in docs('fournisseurs') if x['nom'] == 'SARL NOUVELLE']
    S.verifie('enregistré : le fournisseur est dans la base avec ses coordonnées fiscales, et il est choisi dans le bon', len(f) == 1 and f[0]['nif'] == '002430099887766' and f[0]['rc'].upper() == '30/00-0999999B24' and f[0]['tel'] == '0550 11 22 33'
              and not p.is_visible('#fiche-four') and p.input_value('#br-fournisseur-txt') == 'SARL NOUVELLE' and p.input_value('#br-fournisseur') == str(f[0]['id']) and not a.dialogues and a.js(PAGE_ACTIVE) == 'page-br', str(f)[:250] + str(a.dialogues))
    S.verifie('rien n\'est perdu dans le bon : notes, n° de BC, ligne déjà saisie ; la liste des noms ne se rouvre pas', p.input_value('#br-notes') == 'LIVRAISON DU MATIN' and p.input_value('#br-ref-bc') == 'BC-0007/26'
              and a.js(LIGNES_BR) == [['JOINT DE CULASSE', 0, '', '', 3, 4500]] and a.js("!document.getElementById('ac-br-fournisseur').classList.contains('open')"), str(a.js(LIGNES_BR)))
    p.click('#page-br [data-ajout="four"]'); ouverte(p, 'four'); vide = p.input_value('#four-nom'); p.fill('#four-nom', 'eurl pieces du sud')
    a.vider(); a.reponses = [False]; enregistrer(p, 'four'); p.wait_for_timeout(150)
    S.verifie('un fournisseur est déjà choisi : la fenêtre s\'ouvre vide ; un nom déjà pris (même tapé sans accent) demande confirmation, et rien n\'est créé si l\'on refuse',
              vide == '' and len(a.dialogues) == 1 and 'PORTE DÉJÀ CE NOM' in a.dialogues[0][1] and p.is_visible('#fiche-four') and len(docs('fournisseurs')) == 2, vide + str(a.dialogues))
    a.reponses = [True]; p.keyboard.press('Escape'); p.wait_for_timeout(250)

    print('2. Bon de réception : nouveau produit')
    p.click('#br-nouveau-produit'); ouverte(p, 'prod')
    S.verifie('« Nouveau produit » ouvre la fiche produit complète par-dessus le bon', a.js(PAGE_ACTIVE) == 'page-br' and p.inner_text('#fiche-prod-titre') == 'Nouveau produit' and p.input_value('#prod-nom') == '' and a.js(ACTIF) == 'prod-nom'
              and p.input_value('#prod-niv1') == '25' and p.is_visible('#prod-stockmin'), a.js(ACTIF))
    p.fill('#prod-nom', 'plaquette de frein avant hilux'); a.vider(); enregistrer(p, 'prod'); p.wait_for_timeout(100); r1 = a.dernier()
    p.select_option('#prod-cat', '1'); enregistrer(p, 'prod'); p.wait_for_timeout(100); r2 = a.dernier()
    S.verifie('mêmes contrôles que dans Données de base : catégorie puis unité exigées', r1 == ['CATÉGORIE REQUISE.'] and r2 == ['UNITÉ REQUISE.'] and p.is_visible('#fiche-prod'), str(r1) + str(r2))
    p.select_option('#prod-unite', '6'); p.fill('#prod-ref', '04465-0k290'); p.fill('#prod-marque', 'toyota'); p.fill('#prod-niv1', '0'); a.vider(); enregistrer(p, 'prod'); a.repos(300)
    pr = [x for x in docs('produits') if x['nom'] == 'PLAQUETTE DE FREIN AVANT HILUX']
    S.verifie('produit créé (code P00002, niveau 1 à 0 % gardé) et ajouté comme ligne du bon avec sa référence et sa marque ; la ligne déjà saisie reste', len(pr) == 1 and pr[0]['code'] == 'P00002' and pr[0]['niv1'] == 0 and pr[0]['refFab'] == '04465-0K290'
              and a.js(LIGNES_BR) == [['JOINT DE CULASSE', 0, '', '', 3, 4500], ['PLAQUETTE DE FREIN AVANT HILUX', pr[0]['id'], '04465-0K290', 'TOYOTA', 1, 0]] and not a.dialogues and not p.is_visible('#fiche-prod'), str(pr)[:200] + str(a.js(LIGNES_BR)) + str(a.dialogues))
    S.verifie('la ligne porte la catégorie et l\'unité du produit, et le curseur est dans sa quantité', a.js("[currentBRLines[1].categorieId,currentBRLines[1].uniteId,currentBRLines[1].impactStock]") == [1, 6, True]
              and a.js("document.activeElement===document.querySelectorAll('#br-lines-container input[type=number]')[2]"), a.js(ACTIF))
    p.fill('#br-rech-des', 'filtre a huile hilux'); p.fill('#br-rech-ref', '90915-yzzj3'); p.fill('#br-rech-marque', 'toyota'); p.wait_for_timeout(150)
    S.verifie('recherche sans résultat : le bouton « Créer ce produit » apparaît', 'AUCUN RÉSULTAT' in p.inner_text('#br-rech-resultats') and p.is_visible('#br-creer-produit'), p.inner_text('#br-rech-resultats'))
    p.click('#br-creer-produit'); ouverte(p, 'prod'); repris = [p.input_value('#prod-nom'), p.input_value('#prod-ref'), p.input_value('#prod-marque')]
    p.select_option('#prod-cat', '1'); p.select_option('#prod-unite', '1'); a.vider(); enregistrer(p, 'prod'); a.repos(300)
    S.verifie('ce qui était cherché est repris dans la fiche ; le produit créé (P00003) devient une ligne et la recherche est vidée', repris == ['FILTRE A HUILE HILUX', '90915-YZZJ3', 'TOYOTA'] and a.js("produits.map(function(x){return x.code;})") == ['P00001', 'P00002', 'P00003']
              and a.js("currentBRLines.length") == 3 and a.js("[currentBRLines[2].designation,currentBRLines[2].produitId===produits[2].id]") == ['FILTRE A HUILE HILUX', True] and p.input_value('#br-rech-des') == '' and p.inner_text('#br-rech-resultats') == '', str(repris) + str(a.js(LIGNES_BR)))
    p.click('#br-lines-container button[onclick="ouvrirModalProd(0)"]'); ouverte(p, 'prod'); repris = [p.input_value('#prod-nom'), p.input_value('#prod-ref'), p.input_value('#prod-marque')]
    p.fill('#prod-ref', 'jc-2kd'); p.select_option('#prod-cat', '1'); p.select_option('#prod-unite', '1'); a.vider(); enregistrer(p, 'prod'); a.repos(300)
    S.verifie('« CRÉER » d\'une ligne dont le produit n\'existe pas : la fiche reprend la ligne, et le produit créé (P00004) prend place dans cette ligne, qui garde sa quantité et son prix',
              repris == ['JOINT DE CULASSE', '', ''] and a.js("currentBRLines.length") == 3 and a.js("[currentBRLines[0].designation,currentBRLines[0].produitId===produits[3].id,currentBRLines[0].refFab,currentBRLines[0].qte,currentBRLines[0].pu,produits[3].code]") == ['JOINT DE CULASSE', True, 'JC-2KD', 3, 4500, 'P00004']
              and not a.dialogues and 'P00004' in p.inner_text('#br-lines-container'), str(repris) + str(a.js(LIGNES_BR)) + str(a.dialogues))
    a.js("addBRLine()"); txt = p.locator('#br-lines-container input:not([type=number])'); txt.nth(9).fill('huile 5w30 optima'); txt.nth(9).press('Tab'); p.wait_for_timeout(150)
    p.click('#br-lines-container button[onclick="ouvrirModalProd(3)"]'); ouverte(p, 'prod')
    p.fill('#prod-nom', 'huile 5w30 optima c3 ls 5l'); p.fill('#prod-ref', 'exol5w30ls5l'); p.fill('#prod-marque', 'exol'); p.select_option('#prod-cat', '4'); p.select_option('#prod-unite', '2')
    a.vider(); enregistrer(p, 'prod'); a.repos(300)
    S.verifie('un produit qui existe déjà n\'est pas créé une seconde fois : il est repris dans la ligne du bon', len(a.dialogues) == 1 and 'CE PRODUIT EXISTE DÉJÀ : P00001' in a.dialogues[0][1] and 'REPRIS DANS LE BON' in a.dialogues[0][1]
              and not p.is_visible('#fiche-prod') and len(docs('produits')) == 4 and a.js("currentBRLines[3].produitId===produits[0].id&&currentBRLines[3].designation==='HUILE 5W30 OPTIMA C3 LS 5L'"), str(a.dialogues) + str(a.js(LIGNES_BR)))
    for i, (q, pu) in enumerate([(3, 4500), (4, 4800), (10, 1150), (6, 7500)]): nombres(p, i, q, pu)
    a.vider(); p.click('button[onclick="saveBR(\'valide\')"]'); a.repos(400)
    br = docs('bonsReception')
    S.verifie('le bon se valide : fournisseur créé depuis le bon, quatre lignes liées à leurs produits, stock entré', len(br) == 1 and br[0]['fournisseurId'] == f[0]['id'] and br[0]['fournisseurNom'] == 'SARL NOUVELLE' and len(br[0]['lignes']) == 4
              and all(l.get('produitId') for l in br[0]['lignes']) and a.js("produits.map(function(x){return [x.code,x.stock];})") == [['P00001', 6], ['P00002', 4], ['P00003', 10], ['P00004', 3]] and not [d for d in a.dialogues if d[0] == 'confirm'],
              str(br)[:300] + str(a.js("produits.map(function(x){return [x.code,x.stock];})")) + str(a.dialogues))

    print('3. Bon de commande : nouveau fournisseur')
    a.aller('bc'); a.js("showBCTab('nouveau')"); p.wait_for_timeout(150)
    S.verifie('le bouton « Nouveau fournisseur » est dans le bon de commande (avec « Nouvelle catégorie » et « Nouvelle unité » pour ses lignes)', a.js(BOUTONS, 'bc') == [['Nouveau fournisseur', True], ['Nouvelle catégorie', True], ['Nouvelle unité', True]], str(a.js(BOUTONS, 'bc')))
    p.click('#page-bc [data-ajout="four"]'); ouverte(p, 'four'); p.fill('#four-nom', 'sarl pneus du sahara'); enregistrer(p, 'four'); a.repos(250)
    lig = p.locator('#bc-lines tr').nth(0)
    lig.locator('input').nth(0).fill('pneu 205/70 r15'); lig.locator('select').nth(0).select_option('3'); lig.locator('select').nth(1).select_option('1'); lig.locator('input[type=number]').nth(0).fill('4'); lig.locator('input[type=number]').nth(1).fill('14500')
    a.vider(); p.click('button[onclick="saveBC(\'valide\')"]'); a.repos(350)
    bc = docs('bonsCommande'); f2 = [x for x in docs('fournisseurs') if x['nom'] == 'SARL PNEUS DU SAHARA']
    S.verifie('fournisseur créé depuis le bon de commande, choisi, et le bon s\'enregistre avec lui', len(f2) == 1 and len(bc) == 1 and bc[0]['fournisseurId'] == f2[0]['id'] and bc[0]['totalHT'] == 58000, str(bc)[:200] + str(a.dialogues))

    print('4. Bon de livraison : nouveau client, nouveau véhicule')
    a.aller('bl'); a.js("showBLTab('nouveau')"); p.wait_for_timeout(150)
    S.verifie('boutons « Nouveau client » et « Nouveau véhicule » ; l\'ancien bouton « + Véhicule » et sa petite fenêtre n\'existent plus', a.js(BOUTONS, 'bl') == [['Nouveau client', True], ['Nouveau véhicule', True]]
              and a.js("!document.getElementById('modal-veh-bl')&&typeof sauvegarderVehiculeBL==='undefined'&&!document.querySelector('#page-bl button[onclick*=AjoutVehicule]')"), str(a.js(BOUTONS, 'bl')))
    p.fill('#bl-notes', 'vidange complete'); p.click('button[onclick="addBLLineFromStock()"]'); choix(p, 'bls-produit', a.js("produits[2].id")); p.fill('#bls-qte', '2'); p.click('button[onclick="confirmerAjoutBLStock()"]'); p.wait_for_timeout(120)
    a.vider(); p.click('#page-bl [data-ajout="veh"]'); p.wait_for_timeout(150)
    S.verifie('« Nouveau véhicule » avant d\'avoir choisi le client : message, pas de fenêtre, le curseur va au client', a.dernier() == ["CHOISISSEZ D'ABORD LE CLIENT : LE VÉHICULE LUI SERA RATTACHÉ."] and not p.is_visible('#fiche-veh') and a.js(ACTIF) == 'bl-client-txt', str(a.dernier()) + a.js(ACTIF))
    p.click('#page-bl [data-ajout="cli"]'); ouverte(p, 'cli'); p.fill('#cli-nom', 'transport benali'); p.fill('#cli-tel', '0661 00 11 22'); p.fill('#cli-nif', '001230045678901')
    a.vider(); enregistrer(p, 'cli'); a.repos(300)
    cl = [x for x in docs('clients') if x['nom'] == 'TRANSPORT BENALI']
    S.verifie('client créé depuis le bon et choisi ; la liste des véhicules est celle de ce client (encore vide)', len(cl) == 1 and cl[0]['tel'] == '0661 00 11 22' and cl[0]['nif'] == '001230045678901' and p.input_value('#bl-client') == str(cl[0]['id'])
              and p.input_value('#bl-client-txt') == 'TRANSPORT BENALI' and a.js("document.getElementById('bl-vehicule').options.length") == 1 and not a.dialogues and a.js(PAGE_ACTIVE) == 'page-bl', str(cl)[:200] + str(a.dialogues))
    p.click('#page-bl [data-ajout="veh"]'); ouverte(p, 'veh')
    etat = a.js("(function(){var h=document.getElementById('veh-client'),t=document.getElementById('veh-client-txt');return [h.value,t.value,t.disabled&&getComputedStyle(document.querySelector('#fiche-veh .btn-ajout')).display==='none'];})()")
    S.verifie('« Nouveau véhicule » : la fenêtre s\'ouvre avec le client du bon, verrouillé', etat == [str(cl[0]['id']), 'TRANSPORT BENALI', True] and a.js(ACTIF) == 'veh-mat' and p.inner_text('#fiche-veh-titre') == 'Nouveau véhicule', str(etat) + a.js(ACTIF))
    a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    S.verifie('fermée sans rien taper : pas de question (le client repris du bon n\'est pas une saisie), rien n\'est créé', not a.dialogues and not p.is_visible('#fiche-veh') and len(docs('vehicules')) == 1, str(a.dialogues))
    p.click('#page-bl [data-ajout="veh"]'); ouverte(p, 'veh'); p.fill('#veh-mat', '00123-116-30'); p.fill('#veh-marque', 'toyota'); a.vider(); enregistrer(p, 'veh'); p.wait_for_timeout(120)
    S.verifie('un matricule déjà pris : le message dit à quel client il appartient', a.dernier() == ['CE MATRICULE EXISTE DÉJÀ : IL EST AU NOM DU CLIENT « SARL TRANSPORT DU SUD ».'] and p.is_visible('#fiche-veh'), str(a.dernier()))
    p.fill('#veh-mat', '45678-120-30'); p.fill('#veh-modele', 'hilux'); p.fill('#veh-annee', '2021'); p.fill('#veh-km', '84000'); a.vider(); enregistrer(p, 'veh'); a.repos(300)
    ve = [x for x in docs('vehicules') if x['matricule'] == '45678-120-30']
    S.verifie('véhicule créé au nom du client du bon, et choisi dans le bon', len(ve) == 1 and ve[0]['clientId'] == cl[0]['id'] and ve[0]['marque'] == 'TOYOTA' and ve[0]['km'] == 84000 and str(ve[0]['annee']) == '2021'
              and p.input_value('#bl-vehicule') == str(ve[0]['id']) and a.js("document.getElementById('bl-vehicule').options.length") == 2 and not a.dialogues, str(ve)[:200] + str(a.dialogues))
    S.verifie('rien n\'est perdu dans le bon : notes et ligne déjà saisies', p.input_value('#bl-notes') == 'VIDANGE COMPLETE' and a.js("currentBLLines.map(function(l){return [l.designation,l.qte];})") == [['FILTRE A HUILE HILUX', 2]], str(a.js("currentBLLines.map(function(l){return [l.designation,l.qte];})")))
    a.vider(); p.click('button[onclick="saveBL(\'valide\')"]'); a.repos(400)
    bl = docs('bonsLivraison')
    S.verifie('le bon de livraison se valide avec le client et le véhicule créés depuis le bon (stock 10 → 8)', len(bl) == 1 and bl[0]['clientId'] == cl[0]['id'] and bl[0]['vehiculeId'] == ve[0]['id'] and a.js("produits[2].stock") == 8, str(bl)[:250] + str(a.dialogues))
    a.aller('donnees'); a.js("showDTab('vehicules')"); fiche(p, 'veh')
    S.verifie('dans Données de base, la fiche véhicule a de nouveau son client libre et vide, et son bouton « Nouveau client »', a.js("(function(){var h=document.getElementById('veh-client'),t=document.getElementById('veh-client-txt');return [t.disabled,h.value,t.value,t.hasAttribute('data-fige'),getComputedStyle(document.querySelector('#fiche-veh .btn-ajout')).display!=='none'];})()") == [False, '', '', False, True])
    p.keyboard.press('Escape'); p.wait_for_timeout(200)

    print('5. Devis et facture')
    a.aller('devis'); a.js("showDevisTab('nouveau')"); p.wait_for_timeout(150)
    bd = a.js(BOUTONS, 'devis')
    p.click('#dv-client-txt'); p.keyboard.type('garage el amel'); p.wait_for_timeout(120); ligne = p.inner_text('#ac-dv-client').strip(); p.click('#ac-dv-client .ac-creer'); ouverte(p, 'cli')
    repris = p.input_value('#cli-nom'); enregistrer(p, 'cli'); a.repos(250)
    p.click('#page-devis [data-ajout="veh"]'); ouverte(p, 'veh'); p.fill('#veh-mat', '99887-118-30'); p.fill('#veh-marque', 'mitsubishi'); enregistrer(p, 'veh'); a.repos(250)
    a.js("currentDVLines.push({type:'libre',designation:'DIAGNOSTIC',qte:1,pu:1500,remise:0,total:1500});renderDVLines();")
    a.vider(); p.click('button[onclick="saveDV(\'envoye\')"]'); a.repos(350)
    dv = docs('devis'); c2 = [x for x in docs('clients') if x['nom'] == 'GARAGE EL AMEL']; v2 = [x for x in docs('vehicules') if x['matricule'] == '99887-118-30']
    S.verifie('devis : client créé depuis la liste (« Créer le client … »), véhicule créé pour lui, et le devis s\'enregistre avec les deux', bd == [['Nouveau client', True], ['Nouveau véhicule', True]] and ligne == 'Créer le client « GARAGE EL AMEL »'
              and repris == 'GARAGE EL AMEL' and len(c2) == 1 and len(v2) == 1 and v2[0]['clientId'] == c2[0]['id'] and len(dv) == 1 and dv[0]['clientId'] == c2[0]['id'] and dv[0].get('vehiculeId') == v2[0]['id'], str(bd) + ligne + str(dv)[:200] + str(a.dialogues))
    a.aller('factures'); a.js("showFacTab('nouveau')"); p.wait_for_timeout(150)
    bf = a.js(BOUTONS, 'factures'); p.click('#page-factures [data-ajout="cli"]'); ouverte(p, 'cli'); p.fill('#cli-nom', 'client comptoir'); enregistrer(p, 'cli'); a.repos(250)
    c3 = [x for x in docs('clients') if x['nom'] == 'CLIENT COMPTOIR']
    S.verifie('facture : client créé depuis la facture et choisi', bf == [['Nouveau client', True]] and len(c3) == 1 and p.input_value('#fac-client-txt') == 'CLIENT COMPTOIR' and p.input_value('#fac-client') == str(c3[0]['id']) and a.js(PAGE_ACTIVE) == 'page-factures', str(bf))

    print('6. Données de base : les mêmes fenêtres, toujours à leur place')
    a.aller('donnees'); a.js("showDTab('fournisseurs')"); fiche(p, 'four'); p.fill('#four-nom', 'eurl batteries du sud'); enregistrer(p, 'four'); a.repos(250)
    S.verifie('créer un fournisseur dans Données de base fonctionne comme avant et ne touche aucun bon', 'EURL BATTERIES DU SUD' in p.inner_text('#four-list') and not p.is_visible('#fiche-four')
              and a.js("document.getElementById('br-fournisseur').value+document.getElementById('bc-fournisseur').value+document.getElementById('br-fournisseur-txt').value") == '' and a.js("ficheSuite===null"))
    S.verifie('les sept fenêtres sont rattachées à la page entière et toutes fermées', a.js("[].map.call(document.querySelectorAll('.fiche'),function(e){return e.parentNode===document.body;})") == [True] * 7
              and a.js("[].filter.call(document.querySelectorAll('.fiche'),function(e){return getComputedStyle(e).display!=='none';}).length") == 0)
    a.js("editFournisseur(fournisseurs[0].id)"); ouverte(p, 'four'); p.fill('#four-tel', '029 71 00 00'); enregistrer(p, 'four'); a.repos(250)
    S.verifie('modifier une fiche fonctionne comme avant (le téléphone est enregistré)', [x['tel'] for x in docs('fournisseurs') if x['nom'] == 'EURL PIÈCES DU SUD'] == ['029 71 00 00'] and len(docs('fournisseurs')) == 4)

    print('7. Les boutons suivent le rôle (ce que la base refuserait n\'est pas proposé)')
    b = Poste(nav, 'B').ouvrir().connexion('magasin@essai.dz', 'secret2'); pb = b.page; b.repos()
    idB = a.js("utilisateurs.find(function(u){return u.uid==='uidMagasin';}).id")
    def role(r):
        a.aller('parametres'); a.js("showParTab('utilisateurs')"); p.click('button[onclick="editUtilisateur(%d)"]' % idB); p.select_option('#usr-role', r); p.click('button[onclick="saveUtilisateur()"]'); a.repos(500); pb.wait_for_timeout(300)
    role('magasinier')
    b.aller('br'); b.js("showBRTab('nouveau')"); pb.wait_for_timeout(150)
    pb.click('#br-fournisseur-txt'); pb.keyboard.type('nouvelle'); pb.wait_for_timeout(120); vuB = pb.inner_text('#ac-br-fournisseur')
    pb.fill('#br-fournisseur-txt', ''); pb.click('#br-fournisseur-txt'); pb.keyboard.type('inconnu sarl'); pb.wait_for_timeout(120); inconnuB = pb.inner_text('#ac-br-fournisseur').strip(); creerB = pb.locator('#ac-br-fournisseur .ac-creer').count()
    S.verifie('magasinier, bon de réception : « Nouveau produit » oui, « Nouveau fournisseur » non ; il voit le fournisseur créé sur l\'autre poste ; un nom inconnu ne propose pas de création',
              b.js(BOUTONS, 'br') == [['Nouveau fournisseur', False], ['Nouveau produit', True]] and b.js(BOUTONS, 'bc') == [['Nouveau fournisseur', False], ['Nouvelle catégorie', False], ['Nouvelle unité', False]] and 'SARL NOUVELLE' in vuB and inconnuB == 'Aucun résultat' and creerB == 0,
              str(b.js(BOUTONS, 'br')) + str(b.js(BOUTONS, 'bc')) + vuB + ' | ' + inconnuB)
    b.vider(); b.js("nouveauTiersBon('br-fournisseur')"); pb.wait_for_timeout(120)
    S.verifie('même appelée directement, la création d\'un fournisseur lui est refusée par l\'application, sans ouvrir de fenêtre', b.dernier() == ['VOTRE RÔLE NE PERMET PAS DE CRÉER CETTE FICHE.'] and not pb.is_visible('#fiche-four'), str(b.dernier()))
    pb.fill('#br-fournisseur-txt', 'nouvelle'); pb.click('#ac-br-fournisseur .ac-item'); pb.click('#br-nouveau-produit'); ouverte(pb, 'prod')
    pb.fill('#prod-nom', 'batterie 65ah'); pb.select_option('#prod-cat', '1'); pb.select_option('#prod-unite', '1'); b.vider(); enregistrer(pb, 'prod'); b.repos(350); p.wait_for_timeout(300)
    S.verifie('le magasinier crée un produit depuis son bon (P00005) ; l\'autre poste le reçoit aussitôt', b.js("currentBRLines.map(function(l){return [l.designation,!!l.produitId];})") == [['BATTERIE 65AH', True]]
              and [x['code'] for x in docs('produits') if x['nom'] == 'BATTERIE 65AH'] == ['P00005'] and a.js("produits.length") == 5 and not b.dialogues, str(b.js("currentBRLines.map(function(l){return [l.designation,!!l.produitId];})")) + str(b.dialogues))
    role('commercial')
    b.aller('bl'); b.js("showBLTab('nouveau')"); pb.wait_for_timeout(150)
    pb.click('#page-bl [data-ajout="cli"]'); ouverte(pb, 'cli'); pb.fill('#cli-nom', 'client du commercial'); enregistrer(pb, 'cli'); b.repos(300)
    S.verifie('devenu commercial sans recharger : « Nouveau client » et « Nouveau véhicule » dans le bon de livraison et le devis, « Nouveau client » dans la facture ; il crée un client depuis son bon',
              b.js(BOUTONS, 'bl') == [['Nouveau client', True], ['Nouveau véhicule', True]] and b.js(BOUTONS, 'devis') == [['Nouveau client', True], ['Nouveau véhicule', True]] and b.js(BOUTONS, 'factures') == [['Nouveau client', True]]
              and pb.input_value('#bl-client-txt') == 'CLIENT DU COMMERCIAL' and len([x for x in docs('clients') if x['nom'] == 'CLIENT DU COMMERCIAL']) == 1, str(b.js(BOUTONS, 'bl')) + str(b.js(BOUTONS, 'factures')))
    role('caissier')
    b.aller('factures'); b.js("showFacTab('nouveau')"); pb.wait_for_timeout(150); pb.click('#fac-client-txt'); pb.keyboard.type('zzz'); pb.wait_for_timeout(120)
    S.verifie('devenu caissier : la facture ne lui propose plus de créer un client', b.js(BOUTONS, 'factures') == [['Nouveau client', False]] and pb.inner_text('#ac-fac-client').strip() == 'Aucun résultat', str(b.js(BOUTONS, 'factures')) + pb.inner_text('#ac-fac-client'))

    print('8. Sur téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('bl'); t.js("showBLTab('nouveau')"); tp.wait_for_timeout(250)
    g = t.js("(function(){var d=[].map.call(document.querySelectorAll('#page-bl [data-ajout]'),function(b){var r=b.getBoundingClientRect();return r.width>0&&r.left>=0&&r.right<=innerWidth;});return [d,document.documentElement.scrollWidth-innerWidth];})()")
    tp.click('#page-bl [data-ajout="cli"]'); ouverte(tp, 'cli'); tp.wait_for_timeout(150)
    bo = t.js("(function(){var r=document.querySelector('#fiche-cli .modal-box').getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width)===innerWidth,r.bottom<=innerHeight+1];})()")
    tp.fill('#cli-nom', 'client du telephone'); enregistrer(tp, 'cli'); t.repos(300)
    S.verifie('téléphone : les deux boutons tiennent dans l\'écran, la fenêtre s\'ouvre en plein écran par-dessus le bon, le client créé est choisi', g == [[True, True], 0] and bo == [0, 0, True, True]
              and tp.input_value('#bl-client-txt') == 'CLIENT DU TELEPHONE' and not tp.is_visible('#fiche-cli') and t.js("document.documentElement.scrollWidth-innerWidth") <= 1, str(g) + str(bo))
    tp.click('#page-bl [data-ajout="veh"]'); ouverte(tp, 'veh'); tp.fill('#veh-mat', '31313-113-30'); tp.fill('#veh-marque', 'hyundai'); enregistrer(tp, 'veh'); t.repos(300)
    S.verifie('téléphone : le véhicule créé est choisi dans le bon', t.js("(function(){var s=document.getElementById('bl-vehicule');return s.options[s.selectedIndex].text;})()") == '31313-113-30 HYUNDAI' and not t.erreurs, str(t.erreurs[:2]))

    print('9. Mise en page : du grand écran à la petite fenêtre')
    MESURE = """(page)=>{
      var out=[];
      [].forEach.call(document.querySelectorAll('#page-'+page+' .form-group.avec-ajout'),function(g){
        var tete=g.querySelector('.tete-champ'), lab=tete.querySelector('label'), bt=tete.querySelector('.btn-ajout'), champ=g.querySelector('input.ac-input,select');
        var rg=g.getBoundingClientRect(), rb=bt.getBoundingClientRect(), rl=lab.getBoundingClientRect(), rc=champ.getBoundingClientRect();
        var premier=function(x){return x.querySelector('input:not([type=checkbox]):not([type=hidden]),select');};
        var voisins=[].filter.call(g.parentNode.children,function(x){return x!==g&&Math.abs(x.getBoundingClientRect().top-rg.top)<2&&premier(x);});
        out.push(Math.abs(rb.top+rb.height/2-(rl.top+rl.height/2))<=3&&rb.left>=rl.right&&rb.right<=rg.right+0.5&&rb.width>60&&voisins.every(function(x){return Math.abs(premier(x).getBoundingClientRect().top-rc.top)<=1.5;}));
      });
      return [out,document.documentElement.scrollWidth-innerWidth];
    }"""
    OUVRIR = {'bc': "showBCTab('nouveau')", 'br': "showBRTab('nouveau')", 'bl': "showBLTab('nouveau')", 'devis': "showDevisTab('nouveau')", 'factures': "showFacTab('nouveau')"}
    a.js("()=>{var c={id:nouvelId(),nom:'SARL TRANSPORT ET LOGISTIQUE DU GRAND SUD ALGÉRIEN',tel:''};clients.push(c);vehicules.push({id:nouvelId(),clientId:c.id,matricule:'77777-117-30',marque:'MERCEDES-BENZ ACTROS 2545 LS',modele:'',annee:'',km:0});sauvegarder();}"); a.repos(250)
    defauts = []
    for largeur in [1920, 1600, 1366, 1280, 1152, 1024, 910]:
        p.set_viewport_size({'width': largeur, 'height': 800})
        for page, attendu in [('bc', 1), ('br', 1), ('bl', 2), ('devis', 2), ('factures', 1)]:
            a.js("allerPage('%s');%s" % (page, OUVRIR[page])); p.wait_for_timeout(60)
            if page in ('bl', 'devis'):      # un client au nom long et son véhicule : la liste des véhicules ne doit pas élargir le champ
                a.js("(d)=>{var c=clients[clients.length-1];acSetValue(d+'-client',c.id,c.nom);acRappel(d+'-client');var s=document.getElementById(d+'-vehicule');s.selectedIndex=1;}", 'bl' if page == 'bl' else 'dv'); p.wait_for_timeout(40)
            m = a.js(MESURE, page)
            if m[0] != [True] * attendu or m[1] > 0: defauts.append((largeur, page, m))
    p.set_viewport_size({'width': 1366, 'height': 800})
    S.verifie('de 1920 à 910 points de large, dans les cinq écrans : le bouton reste sur la ligne de son libellé, dans son champ ; les champs d\'une même rangée restent alignés ; la page ne dépasse pas', not defauts, str(defauts)[:600])

    for x, nom in ((a, 'patron'), (b, 'B'), (t, 'téléphone')):
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les trois postes', not a.erreurs and not b.erreurs and not t.erreurs)
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
