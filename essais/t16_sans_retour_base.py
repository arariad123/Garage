# Essai 16 : ne plus avoir à retourner dans Données de base.
#   - filtres par fournisseur ou par client : un champ où l'on tape, à la place de la liste déroulante ;
#   - fiche véhicule : le client se choisit en tapant, « Nouveau client » sans fermer la fiche ;
#   - fiche produit : « Nouvelle catégorie », « Nouvelle unité » sans fermer la fiche (aussi depuis un bon de réception) ;
#   - bon de livraison et devis : « Nouveau service ».
import sys, json
from outils import *
S = Suite()
base_vide()
def docs(table): return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
ACTIF = "document.activeElement.id||document.activeElement.className"
ETAT = "[ficheOuverte,ficheDessous?ficheDessous.p:null,ficheSuite?ficheSuite.p:null]"
OUVERTES = "[].filter.call(document.querySelectorAll('.fiche'),function(e){return getComputedStyle(e).display!=='none';}).map(function(e){return e.id;})"
DESSUS = "(id)=>{var b=document.querySelector('#'+id+' .modal-box').getBoundingClientRect(),e=document.elementFromPoint(b.left+b.width/2,b.top+18);return !!e&&document.getElementById(id).contains(e);}"
PASTILLES = "(id)=>[].map.call(document.querySelectorAll('#'+id+' [data-ajout]'),function(b){return [b.textContent.trim(),getComputedStyle(b).display!=='none'];})"
def lignes(x, liste): return x.js("(l)=>[].filter.call(document.querySelectorAll('#'+l+' tr'),function(r){return !r.querySelector('.empty');}).length", liste)
def enregistrer(page, prefixe): page.click('#fiche-%s .fiche-pied .btn-success' % prefixe)
def ouverte(page, prefixe): page.wait_for_selector('#fiche-' + prefixe, state='visible', timeout=5000)
def taper(page, champ, texte):
    page.click('#%s-txt' % champ); page.fill('#%s-txt' % champ, texte); page.wait_for_timeout(130)
def choisir(page, champ, texte):
    taper(page, champ, texte); page.click('#ac-%s .ac-item' % champ); page.wait_for_timeout(130)
SEMER = """()=>{ var dt=today();
  var f1={id:nouvelId(),nom:'EURL PIÈCES DU SUD'}, f2={id:nouvelId(),nom:'SARL AUTO OUARGLA'}; fournisseurs.push(f1,f2);
  var c1={id:nouvelId(),nom:'SARL TRANSPORT DU SUD',tel:'029 71 00 00'}, c2={id:nouvelId(),nom:'ETS BENALI ET FILS',tel:''}; clients.push(c1,c2);
  vehicules.push({id:nouvelId(),clientId:c1.id,matricule:'00123-116-30',marque:'TOYOTA',modele:'HILUX',annee:'2019',km:0});
  vehicules.push({id:nouvelId(),clientId:c2.id,matricule:'00456-118-30',marque:'HYUNDAI',modele:'H100',annee:'2020',km:0});
  [f1,f2,f2].forEach(function(f,i){ bonsCommande.push({id:nouvelId(),numero:'BC-000'+(i+1)+'/26',date:dt,fournisseurId:f.id,fournisseurNom:f.nom,tva:0,avecTva:false,notes:'',lignes:[{designation:'PIÈCE '+i,categorieId:1,refFab:'',uniteId:1,qte:1,pu:1000,total:1000}],totalHT:1000,totalTVA:0,totalTTC:1000,statut:'valide'}); });
  [f1,f1,f2].forEach(function(f,i){ bonsReception.push({id:nouvelId(),numero:'BR-000'+(i+1)+'/26',date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:0,avecTva:false,notes:'',lignes:[{produitId:null,designation:'PIÈCE '+i,refFab:'',marque:'',qte:1,pu:2000,total:2000,impactStock:false}],totalHT:2000,totalTVA:0,totalTTC:2000,statut:'valide',montantPaye:0}); });
  [c1,c2,c2,c2].forEach(function(c,i){ bonsLivraison.push({id:nouvelId(),numero:'BL-000'+(i+1)+'/26',date:dt,clientId:c.id,clientNom:c.nom,vehiculeId:null,tva:0,avecTva:false,notes:'',lignes:[{type:'libre',designation:'TRAVAIL '+i,qte:1,pu:1500,remise:0,total:1500}],totalHT:1500,totalTVA:0,totalTTC:1500,statut:'valide',montantPaye:0}); });
  [c1,c1,c1,c2].forEach(function(c,i){ factures.push({id:nouvelId(),numero:'FAC-000'+(i+1)+'/26',date:dt,clientId:c.id,clientNom:c.nom,lignes:[{designation:'TRAVAIL '+i,qte:1,pu:1500,remise:0,total:1500}],totalHT:1500,totalTVA:0,totalTTC:1500,statut:'emise',montantPaye:0,timbre:0}); });
  sauvegarder(); }"""

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.js(SEMER); a.repos(500)
    c1, c2 = a.js("[clients[0].id,clients[1].id]")

    print('1. Les filtres par fournisseur et par client : on tape le nom')
    S.verifie('les six filtres sont des champs où l\'on tape : plus de liste déroulante', a.js("['bc-filter-fourn','br-filter-fourn','dette-filter-fourn','bl-filter-client','cr-filter-client','veh-filter-cli'].map(function(i){var h=document.getElementById(i),t=document.getElementById(i+'-txt');return h.tagName+' '+h.type+' / '+(t?t.tagName+' '+t.type:'');})") == ['INPUT hidden / INPUT text'] * 6)
    a.aller('bc'); a.js("showBCTab('journal')"); p.wait_for_timeout(200); n0 = lignes(a, 'bc-list')
    p.click('#bc-filter-fourn-txt'); p.wait_for_timeout(130); tous = p.inner_text('#ac-bc-filter-fourn')
    p.keyboard.type('pieces'); p.wait_for_timeout(130); vu = p.inner_text('#ac-bc-filter-fourn').strip(); p.click('#ac-bc-filter-fourn .ac-item'); p.wait_for_timeout(130)
    S.verifie('journal des commandes : en cliquant dans le champ tous les fournisseurs sont proposés ; « pieces » trouve « PIÈCES » ; le choix filtre le journal (3 → 1)', n0 == 3 and 'EURL PIÈCES DU SUD' in tous and 'SARL AUTO OUARGLA' in tous
              and vu == 'EURL PIÈCES DU SUD' and lignes(a, 'bc-list') == 1 and p.input_value('#bc-filter-fourn-txt') == 'EURL PIÈCES DU SUD' and 'EURL PIÈCES DU SUD' in p.inner_text('#bc-list'), '%s | %s | %s | %d' % (n0, tous, vu, lignes(a, 'bc-list')))
    p.fill('#bc-filter-fourn-txt', 'sarl'); p.wait_for_timeout(130); pendant = lignes(a, 'bc-list'); p.click('#bc-filter-search'); p.wait_for_timeout(350)
    S.verifie('retaper un nom retire aussitôt le filtre ; un bout de nom laissé sans rien choisir s\'efface (le champ redit « Tous »)', pendant == 3 and p.input_value('#bc-filter-fourn-txt') == '' and p.input_value('#bc-filter-fourn') == '' and lignes(a, 'bc-list') == 3, '%d %r' % (pendant, p.input_value('#bc-filter-fourn-txt')))
    p.fill('#bc-filter-fourn-txt', 'sarl auto ouargla'); p.click('#bc-filter-search'); p.wait_for_timeout(350); exact = [lignes(a, 'bc-list'), p.input_value('#bc-filter-fourn-txt')]
    p.click('#bc-journal button[onclick="resetBCFilters()"]'); p.wait_for_timeout(130)
    S.verifie('un nom tapé en entier sans cliquer est retenu (3 → 2) ; « Réinitialiser » vide le champ et le filtre', exact == [2, 'SARL AUTO OUARGLA'] and lignes(a, 'bc-list') == 3 and p.input_value('#bc-filter-fourn-txt') == '' and p.input_value('#bc-filter-fourn') == '', str(exact))
    taper(p, 'bc-filter-fourn', 'zzz')
    S.verifie('un filtre ne propose jamais de créer une fiche', p.inner_text('#ac-bc-filter-fourn').strip() == 'Aucun résultat' and p.locator('#ac-bc-filter-fourn .ac-creer').count() == 0, p.inner_text('#ac-bc-filter-fourn'))
    p.fill('#bc-filter-fourn-txt', ''); p.click('#bc-filter-search'); p.wait_for_timeout(250)
    res = {}
    a.aller('br'); a.js("showBRTab('journal');showBRJournalTab('bons')"); p.wait_for_timeout(200); res['réceptions'] = [lignes(a, 'br-list')]; choisir(p, 'br-filter-fourn', 'ouargla'); res['réceptions'].append(lignes(a, 'br-list'))
    p.click('#brj-bons button[onclick="resetBRFilters()"]'); p.wait_for_timeout(130); res['réceptions'].append(lignes(a, 'br-list'))
    a.js("showBRJournalTab('dettes')"); p.wait_for_timeout(200); res['dettes'] = [lignes(a, 'dette-list')]; choisir(p, 'dette-filter-fourn', 'pieces'); res['dettes'].append(lignes(a, 'dette-list'))
    a.aller('bl'); a.js("showBLTab('journal')"); p.wait_for_timeout(200); res['livraisons'] = [lignes(a, 'bl-list')]; choisir(p, 'bl-filter-client', 'transport'); res['livraisons'].append(lignes(a, 'bl-list'))
    p.click('#bl-journal button[onclick="resetBLFilters()"]'); p.wait_for_timeout(130); res['livraisons'].append(lignes(a, 'bl-list'))
    a.aller('factures'); a.js("showFacTab('creances')"); p.wait_for_timeout(200); res['créances'] = [lignes(a, 'cr-list')]; choisir(p, 'cr-filter-client', 'benali'); res['créances'].append(lignes(a, 'cr-list'))
    p.click('#fac-creances button[onclick="resetCRFilters()"]'); p.wait_for_timeout(130); res['créances'].append(lignes(a, 'cr-list'))
    a.aller('donnees'); a.js("showDTab('vehicules')"); p.wait_for_timeout(200); res['véhicules'] = [lignes(a, 'veh-list')]; choisir(p, 'veh-filter-cli', 'benali'); res['véhicules'].append(lignes(a, 'veh-list'))
    p.click('#dsec-vehicules button[onclick="resetVehFilters()"]'); p.wait_for_timeout(130); res['véhicules'].append(lignes(a, 'veh-list'))
    S.verifie('les cinq autres filtres fonctionnent de même : réceptions 3 → 1 → 3, dettes 3 → 2, livraisons 4 → 1 → 4, créances 4 → 1 → 4, véhicules 2 → 1 → 2',
              res == {'réceptions': [3, 1, 3], 'dettes': [3, 2], 'livraisons': [4, 1, 4], 'créances': [4, 1, 4], 'véhicules': [2, 1, 2]} and not a.erreurs, str(res) + str(a.erreurs[:2]))

    print('2. Fiche véhicule : le client se choisit en tapant')
    fiche(p, 'veh'); p.fill('#veh-mat', '11111-111-30'); p.fill('#veh-marque', 'toyota')
    S.verifie('le client de la fiche est un champ où l\'on tape, avec son bouton « Nouveau client »', a.js("document.querySelectorAll('#fiche-veh select').length") == 0 and p.is_visible('#veh-client-txt') and a.js(PASTILLES, 'fiche-veh') == [['Nouveau client', True]], str(a.js(PASTILLES, 'fiche-veh')))
    taper(p, 'veh-client', 'benali')
    g = a.js("(function(){var l=document.getElementById('ac-veh-client').getBoundingClientRect(),f=document.querySelector('#fiche-veh .fiche-pied').getBoundingClientRect(),e=document.elementFromPoint(l.left+20,l.top+12);return [getComputedStyle(document.getElementById('ac-veh-client')).position,l.height>20,document.getElementById('ac-veh-client').contains(e),l.bottom<=f.top||l.top>=f.bottom,l.top>=0&&l.bottom<=innerHeight];})()")
    S.verifie('la liste des noms passe par-dessus la fenêtre sans être coupée, et ne recouvre pas les boutons « Enregistrer / Annuler »', g == ['fixed', True, True, True, True] and p.inner_text('#ac-veh-client').strip() == 'ETS BENALI ET FILS', str(g) + p.inner_text('#ac-veh-client'))
    p.click('#ac-veh-client .ac-item'); enregistrer(p, 'veh'); a.repos(300)
    v1 = [x for x in docs('vehicules') if x['matricule'] == '11111-111-30']
    S.verifie('le véhicule est enregistré au nom du client choisi', len(v1) == 1 and v1[0]['clientId'] == c2 and not p.is_visible('#fiche-veh') and 'ETS BENALI ET FILS' in p.inner_text('#veh-list'), str(v1))
    a.js("editVehicule(%d)" % v1[0]['id']); ouverte(p, 'veh'); affiche = p.input_value('#veh-client-txt'); p.fill('#veh-client-txt', ''); enregistrer(p, 'veh'); a.repos(300)
    S.verifie('en modification le nom du client est affiché ; champ vidé : le véhicule est enregistré sans client', affiche == 'ETS BENALI ET FILS' and [x.get('clientId') for x in docs('vehicules') if x['matricule'] == '11111-111-30'] == [None], affiche)
    fiche(p, 'veh'); p.fill('#veh-mat', '22222-112-30'); p.fill('#veh-marque', 'kia'); p.fill('#veh-client-txt', 'sarl transport du sud'); a.vider(); enregistrer(p, 'veh'); a.repos(300)
    S.verifie('un nom tapé en entier sans cliquer dans la liste, puis « Enregistrer » aussitôt : le client est reconnu', [x.get('clientId') for x in docs('vehicules') if x['matricule'] == '22222-112-30'] == [c1] and not a.dialogues, str(a.dialogues))
    fiche(p, 'veh'); p.fill('#veh-mat', '33333-113-30'); p.fill('#veh-marque', 'renault'); p.fill('#veh-client-txt', 'garage inconnu'); p.wait_for_timeout(130); a.vider(); enregistrer(p, 'veh'); p.wait_for_timeout(400)
    S.verifie('un nom de client inconnu n\'est pas ignoré en silence : message, rien n\'est enregistré, la liste propose de le créer', len(a.dialogues) == 1 and a.dialogues[0][1].startswith('CLIENT INCONNU') and p.is_visible('#fiche-veh')
              and len(docs('vehicules')) == 4 and p.inner_text('#ac-veh-client').strip() == 'Créer le client « GARAGE INCONNU »' and a.js(ACTIF) == 'veh-client-txt', str(a.dialogues) + p.inner_text('#ac-veh-client'))
    p.click('#ac-veh-client .ac-creer'); ouverte(p, 'cli'); p.wait_for_timeout(120)
    S.verifie('« Créer le client … » : la fenêtre du client se pose par-dessus la fiche du véhicule, qui reste ouverte ; le nom est repris', a.js(OUVERTES) == ['fiche-cli', 'fiche-veh'] and a.js(DESSUS, 'fiche-cli') and p.input_value('#cli-nom') == 'GARAGE INCONNU'
              and a.js(ETAT) == ['cli', 'veh', 'cli'] and a.js(ACTIF) == 'cli-nom', str(a.js(OUVERTES)) + str(a.js(ETAT)) + a.js(ACTIF))
    a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    S.verifie('Échap ne ferme que la fenêtre du dessus ; la fiche du véhicule est intacte', a.js(OUVERTES) == ['fiche-veh'] and not a.dialogues and p.input_value('#veh-mat') == '33333-113-30' and p.input_value('#veh-marque') == 'RENAULT' and a.js(ETAT) == ['veh', None, None], str(a.js(OUVERTES)) + str(a.dialogues))
    p.click('#fiche-veh .btn-ajout'); ouverte(p, 'cli'); repris = p.input_value('#cli-nom'); p.fill('#cli-tel', '0555 12 34 56'); enregistrer(p, 'cli'); a.repos(300)
    nc = [x for x in docs('clients') if x['nom'] == 'GARAGE INCONNU']
    S.verifie('par le bouton « Nouveau client » : le client est créé et aussitôt choisi dans la fiche du véhicule, qui garde ce qui était saisi', repris == 'GARAGE INCONNU' and len(nc) == 1 and nc[0]['tel'] == '0555 12 34 56' and a.js(OUVERTES) == ['fiche-veh']
              and p.input_value('#veh-client-txt') == 'GARAGE INCONNU' and p.input_value('#veh-client') == str(nc[0]['id']) and p.input_value('#veh-mat') == '33333-113-30' and a.js(ETAT) == ['veh', None, None], str(nc)[:150] + str(a.js(ETAT)))
    enregistrer(p, 'veh'); a.repos(300)
    S.verifie('le véhicule s\'enregistre au nom du client créé au passage', [x.get('clientId') for x in docs('vehicules') if x['matricule'] == '33333-113-30'] == [nc[0]['id']] and a.js(OUVERTES) == [])

    print('3. Fiche produit : nouvelle catégorie, nouvelle unité sans fermer la fiche')
    a.js("showDTab('produits')"); fiche(p, 'prod'); p.fill('#prod-nom', 'batterie 70ah'); p.fill('#prod-marque', 'varta'); p.fill('#prod-niv1', '30')
    pastilles = a.js(PASTILLES, 'fiche-prod'); p.click('#fiche-prod [data-ajout="cat"]'); ouverte(p, 'cat'); p.wait_for_timeout(120)
    S.verifie('« Nouvelle catégorie » : la petite fenêtre se pose par-dessus la fiche du produit, le curseur dans le nom', pastilles == [['Nouvelle catégorie', True], ['Nouvelle unité', True]] and a.js(OUVERTES) == ['fiche-cat', 'fiche-prod'] and a.js(DESSUS, 'fiche-cat')
              and a.js(ETAT) == ['cat', 'prod', 'cat'] and a.js(ACTIF) == 'cat-nom', str(pastilles) + str(a.js(OUVERTES)) + str(a.js(ETAT)))
    p.fill('#cat-nom', 'consommables'); a.vider(); enregistrer(p, 'cat'); p.wait_for_timeout(120); refus = a.dernier()
    p.fill('#cat-nom', 'batteries'); a.vider(); enregistrer(p, 'cat'); a.repos(300)
    nvcat = [x for x in docs('categories') if x['nom'] == 'BATTERIES']
    S.verifie('une catégorie qui existe déjà est refusée ; la nouvelle est créée et aussitôt choisie dans la fiche du produit, qui garde ce qui était saisi', refus == ['CETTE CATÉGORIE EXISTE DÉJÀ.'] and len(nvcat) == 1 and nvcat[0]['impact'] is True and a.js(OUVERTES) == ['fiche-prod']
              and p.input_value('#prod-cat') == str(nvcat[0]['id']) and [p.input_value('#prod-nom'), p.input_value('#prod-marque'), p.input_value('#prod-niv1')] == ['BATTERIE 70AH', 'VARTA', '30'] and a.js(ETAT) == ['prod', None, None] and not a.dialogues,
              str(refus) + str(nvcat) + str(a.js(ETAT)) + str(a.dialogues))
    p.wait_for_timeout(80); retour = a.js("document.activeElement.getAttribute('data-ajout')")
    p.click('#fiche-prod [data-ajout="uni"]'); ouverte(p, 'uni'); p.fill('#uni-nom', 'carton'); a.vider(); a.reponses = [False]; p.keyboard.press('Escape'); p.wait_for_timeout(150); reste = a.js(OUVERTES)
    a.reponses = [True]; p.keyboard.press('Escape'); p.wait_for_timeout(250)
    S.verifie('le curseur revient sur le bouton ; Échap avec une saisie en cours dans la fenêtre du dessus : confirmation ; refusée elle reste, acceptée elle seule se ferme', retour == 'cat' and reste == ['fiche-uni', 'fiche-prod'] and [d[0] for d in a.dialogues] == ['confirm', 'confirm']
              and a.js(OUVERTES) == ['fiche-prod'] and p.input_value('#prod-nom') == 'BATTERIE 70AH' and len(docs('unites')) == 6, str(retour) + str(reste) + str(a.dialogues))
    p.click('#fiche-prod [data-ajout="uni"]'); ouverte(p, 'uni'); p.fill('#uni-nom', 'carton'); p.fill('#uni-abr', 'ctn'); enregistrer(p, 'uni'); a.repos(300)
    nvuni = [x for x in docs('unites') if x['nom'] == 'CARTON']
    a.vider(); a.reponses = [False]; p.click('#fiche-prod .fiche-pied .btn-secondary'); p.wait_for_timeout(150)
    S.verifie('unité créée et choisie ; « Annuler » sur la fiche du produit demande toujours confirmation (sa saisie n\'a pas été oubliée)', len(nvuni) == 1 and p.input_value('#prod-unite') == str(nvuni[0]['id']) and len(a.dialogues) == 1 and 'FERMER SANS ENREGISTRER' in a.dialogues[0][1] and a.js(OUVERTES) == ['fiche-prod'], str(nvuni) + str(a.dialogues))
    a.vider(); enregistrer(p, 'prod'); a.repos(300)
    pr = [x for x in docs('produits') if x['nom'] == 'BATTERIE 70AH']
    S.verifie('le produit s\'enregistre avec la catégorie et l\'unité créées au passage', len(pr) == 1 and pr[0]['categorieId'] == nvcat[0]['id'] and pr[0]['uniteId'] == nvuni[0]['id'] and pr[0]['niv1'] == 30 and a.js(OUVERTES) == [] and not a.dialogues, str(pr)[:200] + str(a.dialogues))

    print('4. Depuis un bon de réception : le produit, et sa catégorie créée au passage')
    a.aller('br'); a.js("showBRTab('nouveau')"); p.wait_for_timeout(150); p.fill('#br-notes', 'arrivage')
    p.click('#br-nouveau-produit'); ouverte(p, 'prod'); p.fill('#prod-nom', 'liquide lave-glace 5l'); p.click('#fiche-prod [data-ajout="cat"]'); ouverte(p, 'cat'); avant = a.js(ETAT)
    p.fill('#cat-nom', 'liquides'); enregistrer(p, 'cat'); a.repos(300); apres = a.js(ETAT); p.select_option('#prod-unite', '2'); enregistrer(p, 'prod'); a.repos(300)
    S.verifie('trois niveaux : le bon, la fiche produit, la fenêtre de catégorie ; à la fin le produit est une ligne du bon, avec sa nouvelle catégorie', avant == ['cat', 'prod', 'cat'] and apres == ['prod', None, 'prod']
              and a.js("currentBRLines.map(function(l){return [l.designation,!!l.produitId,l.categorieNom,l.uniteAbr];})") == [['LIQUIDE LAVE-GLACE 5L', True, 'LIQUIDES', 'L']] and a.js(OUVERTES) == [] and a.js(ETAT) == [None, None, None]
              and p.input_value('#br-notes') == 'ARRIVAGE', str(avant) + str(apres) + str(a.js("currentBRLines.map(function(l){return [l.designation,!!l.produitId,l.categorieNom,l.uniteAbr];})")))
    p.click('#br-nouveau-produit'); ouverte(p, 'prod'); p.click('#fiche-prod [data-ajout="cat"]'); ouverte(p, 'cat'); a.js("allerPage('stock')"); p.wait_for_timeout(150)
    S.verifie('changer d\'écran avec deux fenêtres ouvertes les ferme toutes les deux', a.js(OUVERTES) == [] and a.js(ETAT) == [None, None, None])

    print('4 bis. Bon de commande : catégorie ou unité manquante pour une ligne')
    a.aller('bc'); a.js("showBCTab('nouveau')"); p.wait_for_timeout(150); choisir(p, 'bc-fournisseur', 'pieces')
    lig = p.locator('#bc-lines tr').nth(0); lig.locator('input').nth(0).fill('pneu hiver 205/55 r16'); lig.locator('input[type=number]').nth(0).fill('4'); lig.locator('input[type=number]').nth(1).fill('16500')
    p.click('#page-bc [data-ajout="cat"]'); ouverte(p, 'cat'); p.fill('#cat-nom', 'pneus hiver'); enregistrer(p, 'cat'); a.repos(300)
    p.click('#page-bc [data-ajout="uni"]'); ouverte(p, 'uni'); p.fill('#uni-nom', 'palette'); p.fill('#uni-abr', 'pal'); enregistrer(p, 'uni'); a.repos(300)
    nc2 = [x for x in docs('categories') if x['nom'] == 'PNEUS HIVER']; nu2 = [x for x in docs('unites') if x['nom'] == 'PALETTE']
    lig = p.locator('#bc-lines tr').nth(0)
    vu = [lig.locator('input').nth(0).input_value(), lig.locator('select').nth(0).input_value(), lig.locator('select').nth(1).input_value(), lig.locator('input[type=number]').nth(0).input_value(), lig.locator('input[type=number]').nth(1).input_value()]
    a.vider(); p.click('button[onclick="saveBC(\'valide\')"]'); a.repos(350)
    bcn = [x for x in docs('bonsCommande') if x['lignes'][0]['designation'].startswith('PNEU HIVER')]
    S.verifie('catégorie et unité créées depuis le bon de commande : elles sont mises sur la ligne en cours, qui garde sa saisie, et le bon s\'enregistre avec elles', len(nc2) == 1 and len(nu2) == 1
              and vu == ['PNEU HIVER 205/55 R16', str(nc2[0]['id']), str(nu2[0]['id']), '4', '16500'] and len(bcn) == 1 and bcn[0]['lignes'][0]['categorieId'] == nc2[0]['id'] and bcn[0]['lignes'][0]['uniteId'] == nu2[0]['id']
              and bcn[0]['lignes'][0]['uniteAbr'].upper() == 'PAL' and bcn[0]['totalHT'] == 66000, str(vu) + str(bcn)[:300] + str(a.dialogues))

    print('5. Bon de livraison et devis : nouveau service')
    a.aller('bl'); a.js("showBLTab('nouveau')"); p.wait_for_timeout(150); a.vider(); p.click('button[onclick="addBLLineFromServices()"]'); p.wait_for_timeout(200)
    S.verifie('aucun service enregistré : la fenêtre s\'ouvre quand même et propose d\'en créer un (plus besoin d\'aller dans Données de base)', not a.dialogues and p.is_visible('#modal-bl-svc') and p.is_visible('#bls-svc-nouveau')
              and p.inner_text('#bls-svc-id-liste').split('\n')[0].strip() == 'AUCUN SERVICE ENREGISTRÉ' and p.inner_text('#bls-svc-id-liste .choix-creer').strip() == 'Créer le service', str(a.dialogues) + p.inner_text('#bls-svc-id-liste'))
    p.keyboard.type('vidange moteur'); p.wait_for_timeout(130); bouton = p.inner_text('#bls-svc-id-liste .choix-creer').strip()
    p.click('#bls-svc-id-liste .choix-creer button'); ouverte(p, 'svc'); p.wait_for_timeout(120)
    S.verifie('« Créer le service « VIDANGE MOTEUR » » : la fiche du service se pose par-dessus la fenêtre de choix, le nom repris', bouton == 'Créer le service « VIDANGE MOTEUR »' and a.js(DESSUS, 'fiche-svc') and p.input_value('#svc-nom') == 'VIDANGE MOTEUR'
              and a.js("!!document.getElementById('modal-bl-svc')") and a.js(ACTIF) == 'svc-nom', bouton + a.js(ACTIF))
    a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(250)
    S.verifie('Échap : la fiche se ferme, la fenêtre de choix est toujours là avec ce qui était tapé', not p.is_visible('#fiche-svc') and p.is_visible('#modal-bl-svc') and p.input_value('#bls-svc-id-txt') == 'VIDANGE MOTEUR' and not a.dialogues and len(docs('services')) == 0)
    p.click('#bls-svc-nouveau'); ouverte(p, 'svc'); repris = p.input_value('#svc-nom'); p.fill('#svc-prix', '2500'); p.fill('#svc-duree', '45'); enregistrer(p, 'svc'); a.repos(300)
    sv = docs('services')
    S.verifie('par le bouton « Nouveau service » : le service est créé, aussitôt choisi dans la fenêtre, son prix rempli, le curseur dans le prix', repris == 'VIDANGE MOTEUR' and len(sv) == 1 and sv[0]['prix'] == 2500 and sv[0]['duree'] == 45 and not p.is_visible('#fiche-svc')
              and p.input_value('#bls-svc-id') == str(sv[0]['id']) and p.input_value('#bls-svc-id-txt') == 'VIDANGE MOTEUR' and p.input_value('#bls-svc-pu') == '2500' and a.js(ACTIF) == 'bls-svc-pu', str(sv) + a.js(ACTIF))
    p.keyboard.press('Enter'); p.wait_for_timeout(150)
    S.verifie('Entrée : la ligne de service est ajoutée au bon', a.js("currentBLLines.map(function(l){return [l.type,l.serviceId,l.designation,l.qte,l.pu];})") == [['service', sv[0]['id'], 'VIDANGE MOTEUR', 1, 2500]] and a.js("!document.getElementById('modal-bl-svc')"))
    p.click('button[onclick="addBLLineFromServices()"]'); p.wait_for_timeout(200); p.keyboard.type('vidange'); p.wait_for_timeout(130); sansCreer = p.locator('#bls-svc-id-liste .choix-creer').count()
    p.click('#bls-svc-nouveau'); ouverte(p, 'svc'); p.fill('#svc-nom', 'vidange moteur'); a.vider(); a.reponses = [False]; enregistrer(p, 'svc'); p.wait_for_timeout(150)
    S.verifie('quand des services correspondent, pas de bouton « Créer » dans la liste (le bouton « Nouveau service » reste) ; un nom déjà pris demande confirmation', sansCreer == 0 and len(a.dialogues) == 1 and 'UN SERVICE PORTE DÉJÀ CE NOM' in a.dialogues[0][1] and len(docs('services')) == 1 and p.is_visible('#fiche-svc'), str(sansCreer) + str(a.dialogues))
    a.reponses = [True]; p.keyboard.press('Escape'); p.wait_for_timeout(250); a.js("document.getElementById('modal-bl-svc').remove()")
    a.aller('devis'); a.js("showDevisTab('nouveau')"); p.wait_for_timeout(150); p.click('button[onclick="addDVLineFromCatalogue()"]'); p.wait_for_timeout(200); p.keyboard.type('parallelisme'); p.wait_for_timeout(130)
    vide = p.inner_text('#cat-item-liste').replace('\n', ' | '); p.click('#cat-item-liste .choix-creer button'); ouverte(p, 'svc'); p.fill('#svc-prix', '1800'); enregistrer(p, 'svc'); a.repos(300)
    s2 = [x for x in docs('services') if x['nom'] == 'PARALLELISME']
    S.verifie('devis : « Créer le service … » depuis le catalogue ; le service est choisi avec son prix', 'RIEN NE CORRESPOND À « PARALLELISME »' in vide and 'Créer le service « PARALLELISME »' in vide and len(s2) == 1
              and p.input_value('#cat-item') == 's_%d' % s2[0]['id'] and p.input_value('#cat-pu') == '1800' and p.is_visible('#cat-svc-nouveau') and a.js(ACTIF) == 'cat-pu', vide + a.js(ACTIF))
    p.keyboard.press('Enter'); p.wait_for_timeout(150)
    S.verifie('Entrée : la ligne est ajoutée au devis', a.js("currentDVLines.map(function(l){return [l.type,l.designation,l.qte,l.pu];})") == [['service', 'PARALLELISME', 1, 1800]])

    print('6. Selon le rôle')
    b = Poste(nav, 'B').ouvrir().connexion('magasin@essai.dz', 'secret2'); pb = b.page; b.repos()
    idB = a.js("utilisateurs.find(function(u){return u.uid==='uidMagasin';}).id")
    def role(r):
        a.aller('parametres'); a.js("showParTab('utilisateurs')"); p.click('button[onclick="editUtilisateur(%d)"]' % idB); p.select_option('#usr-role', r); p.click('button[onclick="saveUtilisateur()"]'); a.repos(500); pb.wait_for_timeout(300)
    role('magasinier')
    b.aller('br'); b.js("showBRTab('nouveau')"); pb.wait_for_timeout(150); pb.click('#br-nouveau-produit'); ouverte(pb, 'prod')
    S.verifie('magasinier : il crée un produit, mais la fiche ne lui propose ni « Nouvelle catégorie » ni « Nouvelle unité » (la base les lui refuserait)', b.js(PASTILLES, 'fiche-prod') == [['Nouvelle catégorie', False], ['Nouvelle unité', False]], str(b.js(PASTILLES, 'fiche-prod')))
    pb.keyboard.press('Escape'); pb.wait_for_timeout(200)
    role('commercial')
    b.aller('bl'); b.js("showBLTab('nouveau')"); pb.wait_for_timeout(150); pb.click('button[onclick="addBLLineFromServices()"]'); pb.wait_for_timeout(200); pb.keyboard.type('zzz'); pb.wait_for_timeout(130)
    S.verifie('commercial : il choisit un service, mais ne peut pas en créer (ni bouton « Nouveau service », ni « Créer … »)', pb.locator('#bls-svc-nouveau').count() == 0 and pb.locator('#bls-svc-id-liste .choix-creer').count() == 0
              and 'AUCUN SERVICE NE CORRESPOND À « ZZZ »' in pb.inner_text('#bls-svc-id-liste'), pb.inner_text('#bls-svc-id-liste'))
    b.js("document.getElementById('modal-bl-svc').remove()"); b.js("showBLTab('journal')"); pb.wait_for_timeout(200); choisir(pb, 'bl-filter-client', 'transport')
    S.verifie('commercial : le filtre par client du journal fonctionne aussi pour lui (4 → 1)', lignes(b, 'bl-list') == 1 and not b.erreurs, str(lignes(b, 'bl-list')) + str(b.erreurs[:2]))

    print('7. Sur téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('bl'); t.js("showBLTab('journal')"); tp.wait_for_timeout(250); choisir(tp, 'bl-filter-client', 'benali')
    S.verifie('téléphone : le filtre par client tient dans l\'écran et filtre (4 → 3)', lignes(t, 'bl-list') == 3 and t.js("document.documentElement.scrollWidth-innerWidth") <= 1
              and t.js("(function(){var r=document.getElementById('bl-filter-client-txt').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth;})()"), str(lignes(t, 'bl-list')))
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('donnees'); t.js("showDTab('produits')"); tp.wait_for_timeout(200); fiche(tp, 'prod'); tp.fill('#prod-nom', 'ampoule h7')
    gp = t.js("[].map.call(document.querySelectorAll('#fiche-prod .btn-ajout'),function(b){var r=b.getBoundingClientRect();return r.width>0&&r.left>=0&&r.right<=innerWidth;})")
    tp.click('#fiche-prod [data-ajout="cat"]'); ouverte(tp, 'cat'); tp.fill('#cat-nom', 'eclairage'); enregistrer(tp, 'cat'); t.repos(300)
    S.verifie('téléphone : les boutons de la fiche produit tiennent dans l\'écran ; la catégorie créée par-dessus est choisie, la fiche garde sa saisie', gp == [True, True] and t.js(OUVERTES) == ['fiche-prod'] and tp.input_value('#prod-nom') == 'AMPOULE H7'
              and t.js("(function(){var s=document.getElementById('prod-cat');return s.options[s.selectedIndex].text;})()").startswith('ECLAIRAGE'), str(gp) + str(t.js(OUVERTES)))
    t.js("fermerFiches()"); t.js("showDTab('vehicules')"); tp.wait_for_timeout(200); fiche(tp, 'veh'); taper(tp, 'veh-client', 'transport')
    gl = t.js("(function(){var l=document.getElementById('ac-veh-client').getBoundingClientRect(),f=document.querySelector('#fiche-veh .fiche-pied').getBoundingClientRect();return [l.height>20,l.left>=0&&l.right<=innerWidth,l.top>=0&&l.bottom<=innerHeight,l.bottom<=f.top||l.top>=f.bottom];})()")
    tp.click('#ac-veh-client .ac-item'); tp.wait_for_timeout(120)
    S.verifie('téléphone : dans la fiche véhicule la liste des clients reste dans l\'écran, sans recouvrir les boutons ; le client se choisit au doigt', gl == [True, True, True, True] and tp.input_value('#veh-client-txt') == 'SARL TRANSPORT DU SUD' and not t.erreurs, str(gl) + str(t.erreurs[:2]))

    for x, nom in ((a, 'patron'), (b, 'B'), (t, 'téléphone')):
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les trois postes', not a.erreurs and not b.erreurs and not t.erreurs)
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
