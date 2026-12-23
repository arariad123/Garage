# Essai 11 : les règles de la base par rôle (regles-base.json), avec la vraie bibliothèque de connexion de Firebase
# (les serveurs de Google sont simulés). Chaque rôle fait son travail par l'écran, puis tente ce qui lui est interdit.
import sys, json, time, base64, os, urllib.parse
from outils import *
S = Suite()
ICI = os.path.dirname(os.path.abspath(__file__))
CHEMIN = [c for c in (os.path.join(ICI, '..', 'site', 'regles-base.json'), os.path.join(ICI, '..', 'regles-base.json')) if os.path.exists(c)][0]
REGLES = json.load(open(CHEMIN, encoding='utf-8'))
base_vide(); http('/__regles', json.dumps(REGLES))
COMPTES = {'patron@essai.dz': ('uidPatron', 'mdp-patron'), 'gerant@essai.dz': ('uidGerant', 'mdp-gerant'), 'caisse@essai.dz': ('uidCaisse', 'mdp-caisse'), 'magasin@essai.dz': ('uidMagasin', 'mdp-magasin'),
           'vente@essai.dz': ('uidVente', 'mdp-vente'), 'visite@essai.dz': ('uidVisite', 'mdp-visite'), 'ancien@essai.dz': ('uidAncien', 'mdp-ancien')}
EMAILS = {v[0]: k for k, v in COMPTES.items()}

def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
def jeton(uid):
    t = int(time.time()); email = EMAILS[uid]
    return b64({'alg': 'RS256', 'typ': 'JWT'}) + '.' + b64({'iss': 'https://securetoken.google.com/essai', 'aud': 'essai', 'auth_time': t, 'user_id': uid, 'sub': uid, 'iat': t, 'exp': t + 3600, 'email': email, 'email_verified': False, 'firebase': {'identities': {'email': [email]}, 'sign_in_provider': 'password'}}) + '.signature'
def google(route):
    req = route.request; url = req.url
    def rep(code, o): route.fulfill(status=code, content_type='application/json', body=json.dumps(o))
    if 'securetoken.googleapis.com' in url:
        uid = urllib.parse.parse_qs(req.post_data or '').get('refresh_token', ['rafraichir-uidPatron'])[0].replace('rafraichir-', '')
        return rep(200, {'access_token': jeton(uid), 'expires_in': '3600', 'token_type': 'Bearer', 'refresh_token': 'rafraichir-' + uid, 'id_token': jeton(uid), 'user_id': uid, 'project_id': 'essai'})
    corps = json.loads(req.post_data or '{}')
    if 'accounts:signInWithPassword' in url:
        c = COMPTES.get(corps.get('email', '').lower())
        if not c or c[1] != corps.get('password'): return rep(400, {'error': {'code': 400, 'message': 'INVALID_LOGIN_CREDENTIALS', 'errors': [{'message': 'INVALID_LOGIN_CREDENTIALS', 'domain': 'global', 'reason': 'invalid'}]}})
        return rep(200, {'kind': 'identitytoolkit#VerifyPasswordResponse', 'localId': c[0], 'email': corps['email'].lower(), 'displayName': '', 'idToken': jeton(c[0]), 'registered': True, 'refreshToken': 'rafraichir-' + c[0], 'expiresIn': '3600'})
    if 'accounts:lookup' in url:
        ch = json.loads(base64.urlsafe_b64decode(corps['idToken'].split('.')[1] + '=='))
        return rep(200, {'kind': 'identitytoolkit#GetAccountInfoResponse', 'users': [{'localId': ch['user_id'], 'email': ch['email'], 'emailVerified': False, 'passwordHash': 'x', 'passwordUpdatedAt': 1, 'providerUserInfo': [{'providerId': 'password', 'federatedId': ch['email'], 'email': ch['email'], 'rawId': ch['email']}], 'validSince': '1', 'lastLoginAt': '1', 'createdAt': '1'}]})
    return rep(404, {'error': {'message': 'NON SIMULÉ ' + url}})

def poste(nav, nom, email, attendre=True):
    x = Poste(nav, nom); p = x.page
    p.unroute('**/firebasejs/**/firebase-auth-compat.js')
    p.route('**/firebasejs/**/firebase-auth-compat.js', lambda r: r.fulfill(path='node_modules/firebase/firebase-auth-compat.js', content_type='application/javascript'))
    x.ctx.route('**/identitytoolkit.googleapis.com/**', google); x.ctx.route('**/securetoken.googleapis.com/**', google)
    x.ctx.route('**/apis.google.com/**', lambda r: r.abort()); x.ctx.route('**/essai.firebaseapp.com/**', lambda r: r.abort())
    x.ouvrir().connexion(email, COMPTES[email][1], attendre=attendre)
    if attendre: x.repos()
    return x

ECRIRE = "([ch,v])=>firebase.database().ref(ch).set(v).then(function(){return 'ACCEPTÉ';},function(e){return String(e.code||e.message).toUpperCase();})"
LIRE = "(ch)=>firebase.database().ref(ch).once('value').then(function(){return 'LU';},function(e){return String(e.code||e.message).toUpperCase();})"
def refuse(x, essais):
    """Tente des écritures directes ; rend celles qui ont été acceptées à tort."""
    return [ch for ch, v in essais if 'PERMISSION' not in x.js(ECRIRE, [ch, v])]
def menu(x): return x.js("[].filter.call(document.querySelectorAll('.nav-btn[data-page]'),function(e){return e.style.display!=='none';}).map(function(e){return e.dataset.page;})")
def pas_de_refus(x): return not [m for _, m in x.dialogues if 'REFUS' in m or 'PAS PU' in m or 'PERMISSION' in m.upper()] and x.js("MOTEUR.enAttente()") == 0
def docs(table): return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
BOUTONS = "(page)=>[].map.call(document.querySelectorAll('#page-'+page+' [data-ajout]'),function(b){return [b.textContent.trim(),getComputedStyle(b).display!=='none'];})"

with sync_playwright() as pw:
    nav = navigateur(pw)

    print('1. Base vide + règles : le premier compte devient administrateur')
    a = poste(nav, 'patron', 'patron@essai.dz'); pa = a.page
    b = base()['logispro']
    S.verifie('premier compte : administrateur, fiche créée, données de départ et réglages posés malgré les règles', b['meta'] == {'premierAdmin': 'uidPatron', 'initialise': True} and b['utilisateurs']['uidPatron']['role'] == 'admin' and len(b['categories']) == 6 and len(b['comptesCaisse']) == 1 and set(b['reglages']) == {'entreprise', 'niveaux', 'permissions', 'exercices'} and pas_de_refus(a), str(b.get('meta')) + str(a.dialogues))
    # (Le cas « sans connexion » est contrôlé dans t0_regles.js : le serveur d'essai prête à un visiteur sans jeton
    #  l'identité du dernier poste qui a écrit, ce que la vraie base ne fait pas.)

    print('2. Les autres comptes arrivent en lecture seule ; l\'administrateur donne les rôles')
    g = poste(nav, 'gérant', 'gerant@essai.dz'); k = poste(nav, 'caissier', 'caisse@essai.dz'); m = poste(nav, 'magasinier', 'magasin@essai.dz')
    c = poste(nav, 'commercial', 'vente@essai.dz'); v = poste(nav, 'visiteur', 'visite@essai.dz'); d = poste(nav, 'ancien', 'ancien@essai.dz')
    u = base()['logispro']['utilisateurs']
    S.verifie('six nouveaux comptes : fiche créée par chacun, en lecture seule', sorted(x['role'] for x in u.values()) == ['admin'] + ['lecture'] * 6 and all(menu(x) == ['dashboard', 'rapports'] for x in (g, k, m, c, v, d)) and all(pas_de_refus(x) for x in (g, k, m, c, v, d)), str({kk: vv['role'] for kk, vv in u.items()}))
    S.verifie('un compte en lecture ne peut pas se donner un rôle, ni changer la fiche d\'un autre', not refuse(v, [('logispro/utilisateurs/uidVisite/role', 'admin'), ('logispro/utilisateurs/uidVisite', {'id': 1, 'login': 'x', 'nom': 'X', 'role': 'manager', 'actif': True}), ('logispro/utilisateurs/uidPatron/actif', False), ('logispro/meta/premierAdmin', 'uidVisite')]))
    a.aller('parametres'); a.js("showParTab('utilisateurs')")
    for uid, r in [('uidGerant', 'manager'), ('uidCaisse', 'caissier'), ('uidMagasin', 'magasinier'), ('uidVente', 'commercial')]:
        idu = a.js("(uid)=>utilisateurs.find(function(u){return u.uid===uid;}).id", uid)
        pa.click('button[onclick="editUtilisateur(%d)"]' % idu); pa.select_option('#usr-role', r); pa.click('button[onclick="saveUtilisateur()"]'); a.repos(250)
    time.sleep(0.5)
    S.verifie('rôles donnés par l\'administrateur : chaque poste voit son menu changer sans recharger', [menu(x) for x in (g, k, m, c)] == [['dashboard', 'bc', 'br', 'devis', 'bl', 'factures', 'stock', 'caisse', 'rapports', 'donnees'], ['dashboard', 'factures', 'caisse'], ['dashboard', 'bc', 'br', 'stock'], ['dashboard', 'devis', 'bl', 'factures']] and pas_de_refus(a), str([menu(x) for x in (g, k, m, c)]))
    idAncien = a.js("utilisateurs.find(function(u){return u.uid==='uidAncien';}).id")
    d.vider(); pa.click('button[onclick="toggleUserActif(%d)"]' % idAncien); a.repos(300); d.page.wait_for_timeout(900)
    S.verifie('compte désactivé par l\'administrateur : son poste est prévenu et renvoyé à la connexion', any('DÉSACTIVÉ' in x for _, x in d.dialogues) and d.page.is_visible('#login-overlay'), str(d.dialogues))
    d.connexion('ancien@essai.dz', 'mdp-ancien', attendre=False); d.page.wait_for_timeout(1500)
    S.verifie('le compte désactivé ne peut plus entrer : message clair', d.page.is_visible('#login-overlay') and 'désactivé' in d.page.inner_text('#login-error'), d.page.inner_text('#login-error'))

    print('3. Le gérant (manager) : toutes les fiches, pas les réglages')
    pg = g.page; g.aller('donnees')
    g.js("showDTab('categories')"); fiche(pg, 'cat'); pg.fill('#cat-nom', 'ACCESSOIRES'); pg.click('button[onclick="saveCategorie()"]'); g.repos(150)
    g.js("showDTab('fournisseurs')"); fiche(pg, 'four'); pg.fill('#four-nom', 'FOUR A'); pg.fill('#four-nif', '001930012345678'); pg.click('button[onclick="saveFournisseur()"]'); g.repos(150)
    g.js("showDTab('clients')"); fiche(pg, 'cli'); pg.fill('#cli-nom', 'CLIENT A'); pg.click('button[onclick="saveClient()"]'); fiche(pg, 'cli'); pg.fill('#cli-nom', 'CLIENT À SUPPRIMER'); pg.click('button[onclick="saveClient()"]'); g.repos(150)
    g.js("showDTab('produits')"); fiche(pg, 'prod'); pg.fill('#prod-nom', 'FILTRE À HUILE'); pg.select_option('#prod-cat', '1'); pg.select_option('#prod-unite', '1'); pg.click('button[onclick="saveProduit()"]'); g.repos(250)
    g.js("showDTab('services')"); fiche(pg, 'svc'); pg.fill('#svc-nom', 'VIDANGE'); pg.fill('#svc-prix', '2000'); pg.click('button[onclick="saveService()"]'); g.repos(150)
    g.vider(); g.reponses = [True]; g.js("deleteClient(clients.find(function(x){return x.nom==='CLIENT À SUPPRIMER';}).id)"); g.repos(250)
    S.verifie('gérant : catégorie, fournisseur, clients, produit (code P00001), service créés ; un client supprimé', [len(docs('categories')), len(docs('fournisseurs')), [x['nom'] for x in docs('clients')], [x['code'] for x in docs('produits')], len(docs('services'))] == [7, 1, ['CLIENT A'], ['P00001'], 1] and pas_de_refus(g), str(g.dialogues))
    g.vider(); g.js("saveEntreprise()"); g.js("saveNiveaux()")
    S.verifie('gérant : l\'application lui refuse les réglages, et la base aussi (réglages, utilisateurs, remise à zéro)', sum('ADMINISTRATEUR' in x for _, x in g.dialogues) == 2 and not refuse(g, [('logispro/reglages/entreprise', '{"nom":"PIRATE"}'), ('logispro/utilisateurs/uidGerant/role', 'admin'), ('logispro/utilisateurs/uidVisite/role', 'manager'), ('logispro/factures', None), ('logispro/meta/initialise', None), ('logispro/compteurs/BR/a2026', 50)]), str(g.dialogues))

    print('4. Le magasinier : commandes, réceptions, règlement fournisseur, inventaire')
    pm = m.page; m.aller('bc'); m.js("showBCTab('nouveau')"); pm.fill('#bc-fournisseur-txt', 'four'); pm.click('#ac-bc-fournisseur .ac-item')
    lig = pm.locator('#bc-lines tr').nth(0)
    lig.locator('input').nth(0).fill('filtre à huile'); lig.locator('select').nth(0).select_option('1'); lig.locator('select').nth(1).select_option('1'); lig.locator('input[type=number]').nth(0).fill('10'); lig.locator('input[type=number]').nth(1).fill('650')
    m.vider(); pm.click('button[onclick="saveBC(\'valide\')"]'); m.repos(300)
    m.aller('br'); m.js("showBRTab('nouveau')"); pm.fill('#br-fournisseur-txt', 'four'); pm.click('#ac-br-fournisseur .ac-item'); pm.fill('#br-rech-des', 'FILTRE'); pm.click('#br-rech-resultats > div')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(0).fill('10'); nb.nth(0).dispatch_event('change')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(1).fill('650'); nb.nth(1).dispatch_event('change')
    pm.click('button[onclick="saveBR(\'valide\')"]'); m.repos(300)
    # un produit créé à la volée depuis une ligne de réception
    m.js("showBRTab('nouveau')"); pm.fill('#br-fournisseur-txt', 'four'); pm.click('#ac-br-fournisseur .ac-item'); m.js("addBRLine()")
    m.js("updateBRLineText(0,0,'COURROIE');renderBRLines()"); pm.click('#br-lines-container button[onclick="ouvrirModalProd(0)"]'); pm.wait_for_selector('#fiche-prod', state='visible')
    repris = pm.input_value('#prod-nom'); pm.select_option('#prod-cat', '1'); pm.select_option('#prod-unite', '1'); pm.click('#fiche-prod .fiche-pied .btn-success'); m.repos(300)
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(0).fill('4'); nb.nth(0).dispatch_event('change')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(1).fill('1200'); nb.nth(1).dispatch_event('change')
    pm.click('button[onclick="saveBR(\'valide\')"]'); m.repos(300)
    S.verifie('magasinier : BC-0001/26, BR-0001/26 et BR-0002/26 validés, produit P00002 créé depuis la réception, stock 10 et 4', [[x['numero'] for x in docs('bonsCommande')], sorted(x['numero'] for x in docs('bonsReception')), sorted(x['code'] for x in docs('produits'))] == [['BC-0001/26'], ['BR-0001/26', 'BR-0002/26'], ['P00001', 'P00002']] and m.js("produits.map(function(x){return x.stock;})") == [10, 4] and pas_de_refus(m), str(m.dialogues))
    m.js("showBRTab('nouveau')"); pm.wait_for_timeout(120); pm.click('#br-fournisseur-txt'); pm.keyboard.type('zzz'); pm.wait_for_timeout(120)
    S.verifie('magasinier : la fiche produit ouverte depuis la ligne reprend sa désignation ; « Nouveau produit » lui est proposé, « Nouveau fournisseur » non (la base le lui refuserait)',
              repris == 'COURROIE' and m.js(BOUTONS, 'br') == [['Nouveau fournisseur', False], ['Nouveau produit', True]] and m.js(BOUTONS, 'bc') == [['Nouveau fournisseur', False], ['Nouvelle catégorie', False], ['Nouvelle unité', False]] and pm.inner_text('#ac-br-fournisseur').strip() == 'Aucun résultat',
              repris + str(m.js(BOUTONS, 'br')) + pm.inner_text('#ac-br-fournisseur'))
    pm.fill('#br-fournisseur-txt', ''); m.js("resetBRForm()")
    br1 = m.js("bonsReception.find(function(x){return x.numero==='BR-0001/26';}).id")
    m.js("showBRTab('journal');showBRJournalTab('dettes')"); m.js("ouvrirReglement(%d)" % br1); pm.fill('#reg-montant', '2000'); pm.select_option('#reg-mode', index=1); pm.select_option('#reg-compte', index=1)
    m.vider(); m.reponses = [True]; pm.click('button[onclick="enregistrerReglement()"]'); m.repos(300)
    m.aller('stock'); pm.click('button[onclick="ouvrirInventaire()"]'); choix(pm, 'inv-produit', m.js("produits[0].id")); pm.fill('#inv-stock-reel', '9'); pm.select_option('#inv-motif', 'CASSE / PERTE')
    m.reponses = [True]; pm.click('button[onclick="confirmerAjustement()"]'); m.repos(300)
    ops = docs('operationsCaisse')
    S.verifie('magasinier : règlement fournisseur de 2 000 (sortie de caisse) et ajustement d\'inventaire (stock 9) enregistrés', [o['montant'] for o in ops] == [2000] and len(docs('ajustements')) == 1 and m.js("produits[0].stock") == 9 and [x.get('montantPaye') for x in docs('bonsReception') if x['numero'] == 'BR-0001/26'] == [2000] and pas_de_refus(m), str(m.dialogues))
    cle_op = 'k%d' % ops[0]['id']; cle_br = 'k%d' % br1
    mal = refuse(m, [('logispro/factures/k1', '{"id":1}'), ('logispro/bonsLivraison/k1', '{"id":1}'), ('logispro/clients/k1', '{"id":1}'), ('logispro/comptesCaisse/k1', '{"id":1,"soldeInit":999999}'), ('logispro/reglages/entreprise', '{}'),
                     ('logispro/utilisateurs/uidMagasin/role', 'admin'), ('logispro/bonsReception/' + cle_br, None), ('logispro/operationsCaisse/' + cle_op, None), ('logispro/operationsCaisse/' + cle_op, '{"id":%d,"montant":1}' % ops[0]['id']),
                     ('logispro/ajustements/k%d' % docs('ajustements')[0]['id'], None), ('logispro/compteurs/FAC/a2026', 1), ('logispro/compteurs/BR/a2026', 40), ('logispro/compteurs/BR/a2026', 1), ('logispro/bonsReception/k77', 12345)])
    S.verifie('magasinier : 14 écritures interdites toutes refusées par la base (factures, BL, clients, comptes, réglages, rôle, suppressions, compteurs…)', not mal, 'acceptées à tort : ' + str(mal))

    print('5. Le commercial : devis, livraisons, encaissement, facture avec timbre, avoir')
    pc = c.page; idP = c.js("produits[0].id")
    c.aller('devis'); c.js("showDevisTab('nouveau')"); pc.fill('#dv-client-txt', 'client'); pc.click('#ac-dv-client .ac-item')
    pc.click('button[onclick="addDVLineFromCatalogue()"]'); choix(pc, 'cat-item', 'p_%d' % idP); pc.fill('#cat-qte', '2'); pc.fill('#cat-pu', '900'); pc.click('button[onclick="confirmerAjoutDVCatalogue()"]')
    c.vider(); pc.click('button[onclick="saveDV(\'envoye\')"]'); c.repos(300)
    dv1 = c.js("devis[0].id"); c.reponses = [True]; c.js("accepterDV(%d)" % dv1); c.reponses = [True]; c.js("convertirDVenBL(%d)" % dv1); pc.wait_for_timeout(150)
    pc.click('button[onclick="saveBL(\'valide\')"]'); c.repos(350)
    def bl(qte, pu):
        c.aller('bl'); c.js("showBLTab('nouveau')"); pc.fill('#bl-client-txt', 'client'); pc.click('#ac-bl-client .ac-item'); pc.fill('#bl-ac-input', 'P00001'); pc.click('#bl-ac-list .ac-item')
        q = pc.locator('#bl-lines-container input[type=number]'); q.nth(0).fill(str(qte)); q.nth(0).dispatch_event('change')
        q = pc.locator('#bl-lines-container input[type=number]'); q.nth(1).fill(str(pu)); q.nth(1).dispatch_event('change')
    bl(1, 1000)
    pc.click('#page-bl [data-ajout="veh"]'); pc.wait_for_selector('#fiche-veh', state='visible'); pc.fill('#veh-mat', '12345-116-30'); pc.fill('#veh-marque', 'TOYOTA'); pc.click('#fiche-veh .fiche-pied .btn-success'); c.repos(250)
    vehBL = c.js("(function(){var s=document.getElementById('bl-vehicule');return s.options[s.selectedIndex].text;})()")
    pc.click('button[onclick="saveBL(\'valide\')"]'); c.repos(350)
    bl(1, 1100); pc.click('button[onclick="saveBL(\'valide\')"]'); c.repos(350)
    S.verifie('commercial : devis accepté et transformé en BL, deux autres BL, un véhicule ajouté depuis le BL, stock 9 − 4 = 5', vehBL == '12345-116-30 TOYOTA' and [[x['numero'] for x in docs('devis')], sorted(x['numero'] for x in docs('bonsLivraison')), [x['matricule'] for x in docs('vehicules')]] == [['DEV-0001/26'], ['BL-0001/26', 'BL-0002/26', 'BL-0003/26'], ['12345-116-30']] and c.js("produits[0].stock") == 5 and pas_de_refus(c), str(c.dialogues))
    bl2 = c.js("bonsLivraison.find(function(x){return x.numero==='BL-0002/26';}).id")
    c.js("showBLTab('journal')"); pc.click('button[onclick="ouvrirReglementBL(%d)"]' % bl2); pc.fill('#regl-bl-montant', '400'); pc.select_option('#regl-bl-mode', index=1); pc.select_option('#regl-bl-compte', index=1)
    c.vider(); pc.click('button[onclick="enregistrerReglementBL()"]'); c.repos(300)
    bl1 = c.js("bonsLivraison.find(function(x){return x.numero==='BL-0001/26';}).id")
    c.js("showBLTab('journal')"); pc.click('button[onclick="creerFACdepuisBL(%d)"]' % bl1); pc.wait_for_timeout(150); pc.click('button[onclick="saveFAC(\'emise\')"]'); c.repos(350)
    fac1 = c.js("factures[0].id")
    c.js("showFacTab('journal')"); pc.click('button[onclick="ouvrirReglementClient(%d)"]' % fac1); pc.select_option('#reg-cli-mode', 'ESPECES'); pc.select_option('#reg-cli-compte', index=1); pc.click('button[onclick="enregistrerReglementClient()"]'); c.repos(350)
    f = docs('factures')[0]
    S.verifie('commercial : acompte sur BL, facture FAC-0001/26 depuis le BL, encaissée en espèces avec son timbre (1 800 + 18)', [f['numero'], f['statut'], f['totalTTC'], f['timbre'], f['montantPaye']] == ['FAC-0001/26', 'payee', 1800, 18, 1818] and sorted(o['montant'] for o in docs('operationsCaisse')) == [400, 1818, 2000] and [x['statut'] for x in docs('bonsLivraison') if x['numero'] == 'BL-0001/26'] == ['facture'] and pas_de_refus(c), str(f) + str(c.dialogues))
    c.vider(); c.reponses = [True, True, True]; c.js("creerAvoir(%d)" % fac1); c.repos(400)
    S.verifie('commercial : avoir AV-0001/26, facture annulée, client remboursé de 1 818, pièces revenues en stock', [x['numero'] for x in docs('avoirs')] == ['AV-0001/26'] and docs('factures')[0]['statut'] == 'annulee' and sorted(o['montant'] for o in docs('operationsCaisse') if o['type'] == 'decaissement') == [1818, 2000] and c.js("produits[0].stock") == 7 and pas_de_refus(c), str(c.dialogues))
    c.aller('devis'); c.js("showDevisTab('nouveau')"); pc.wait_for_timeout(120); pc.click('#dv-client-txt'); pc.keyboard.type('client de passage'); pc.wait_for_timeout(120)
    pc.click('#ac-dv-client .ac-creer'); pc.wait_for_selector('#fiche-cli', state='visible'); pc.fill('#cli-tel', '0770 00 11 22'); c.vider(); pc.click('#fiche-cli .fiche-pied .btn-success'); c.repos(300)
    S.verifie('commercial : il crée un client depuis un devis (la base l\'accepte), le client est choisi ; ses boutons : client et véhicule dans le BL et le devis, client dans la facture',
              sorted(x['nom'] for x in docs('clients')) == ['CLIENT A', 'CLIENT DE PASSAGE'] and pc.input_value('#dv-client-txt') == 'CLIENT DE PASSAGE' and pas_de_refus(c)
              and c.js(BOUTONS, 'bl') == [['Nouveau client', True], ['Nouveau véhicule', True]] and c.js(BOUTONS, 'devis') == [['Nouveau client', True], ['Nouveau véhicule', True]] and c.js(BOUTONS, 'factures') == [['Nouveau client', True]],
              str([x['nom'] for x in docs('clients')]) + str(c.dialogues) + str(c.js(BOUTONS, 'bl')))
    c.js("resetDVForm()")
    mal = refuse(c, [('logispro/produits/k1', '{"id":1}'), ('logispro/bonsReception/k1', '{"id":1}'), ('logispro/bonsCommande/k1', '{"id":1}'), ('logispro/fournisseurs/k1', '{"id":1}'), ('logispro/comptesCaisse/k1', '{"id":1}'), ('logispro/ajustements/k1', '{"id":1}'),
                     ('logispro/factures/k%d' % fac1, None), ('logispro/avoirs/k%d' % docs('avoirs')[0]['id'], None), ('logispro/operationsCaisse/' + cle_op, None), ('logispro/reglages/permissions', '{}'), ('logispro/utilisateurs/uidVente/role', 'manager'), ('logispro/compteurs/BR/a2026', 3), ('logispro/compteurs/FAC/a2026', 9)])
    S.verifie('commercial : 13 écritures interdites toutes refusées (produits, réceptions, commandes, fournisseurs, comptes, suppressions, compteurs…)', not mal, 'acceptées à tort : ' + str(mal))

    print('6. Le caissier : facture depuis un BL, encaissement, caisse')
    pk = k.page; bl3 = k.js("bonsLivraison.find(function(x){return x.numero==='BL-0003/26';}).id")
    k.aller('factures'); k.js("creerFACdepuisBL(%d)" % bl3); pk.wait_for_timeout(150); k.vider(); pk.click('button[onclick="saveFAC(\'emise\')"]'); k.repos(350)
    fac2 = k.js("factures.find(function(x){return x.numero==='FAC-0002/26';}).id")
    k.js("showFacTab('journal')"); pk.click('button[onclick="ouvrirReglementClient(%d)"]' % fac2); pk.select_option('#reg-cli-mode', 'CHEQUE'); pk.fill('#reg-cli-ref', 'CHQ 778'); pk.select_option('#reg-cli-compte', index=1); pk.click('button[onclick="enregistrerReglementClient()"]'); k.repos(350)
    k.aller('caisse'); k.js("showCaisseTab('comptes')"); pk.fill('#cpt-nom', 'BANQUE BNA'); pk.select_option('#cpt-type', 'banque'); pk.fill('#cpt-solde-init', '50000'); pk.click('button[onclick="saveCompte()"]'); k.repos(250)
    k.js("showCaisseTab('operation')"); pk.select_option('#op-type', 'decaissement'); pk.dispatch_event('#op-type', 'change'); pk.fill('#op-montant', '350'); pk.select_option('#op-compte', '1'); pk.fill('#op-libelle', 'CARBURANT')
    pk.click('button[onclick="saveOperation()"]'); k.repos(300)
    manuelle = [o for o in docs('operationsCaisse') if o.get('libelle') == 'CARBURANT']
    k.vider(); k.reponses = [True]; k.js("supprimerOp(%d)" % manuelle[0]['id']) if manuelle else None; k.repos(300)
    f2 = [x for x in docs('factures') if x['numero'] == 'FAC-0002/26'][0]
    S.verifie('caissier : facture FAC-0002/26 depuis le BL-0003/26 (qui passe à « facturé »), encaissée par chèque sans timbre', [f2['statut'], f2['timbre'], f2['montantPaye']] == ['payee', 0, 1100] and [x['statut'] for x in docs('bonsLivraison') if x['numero'] == 'BL-0003/26'] == ['facture'], str(f2) + str(k.dialogues))
    S.verifie('caissier : compte bancaire créé, opération manuelle saisie puis supprimée', sorted(x['nom'] for x in docs('comptesCaisse')) == ['BANQUE BNA', 'CAISSE PRINCIPALE'] and len(manuelle) == 1 and not [o for o in docs('operationsCaisse') if o.get('libelle') == 'CARBURANT'] and pas_de_refus(k), str(k.dialogues))
    mal = refuse(k, [('logispro/produits/k1', '{"id":1}'), ('logispro/bonsReception/k1', '{"id":1}'), ('logispro/devis/k1', '{"id":1}'), ('logispro/clients/k1', '{"id":1}'), ('logispro/ajustements/k1', '{"id":1}'), ('logispro/factures/k%d' % fac2, None),
                     ('logispro/reglages/exercices', '{}'), ('logispro/utilisateurs/uidCaisse/role', 'admin'), ('logispro/utilisateurs/uidCaisse/actif', True), ('logispro/compteurs/BL/a2026', 4), ('logispro/compteurs/P/tous', 3)])
    S.verifie('caissier : 11 écritures interdites toutes refusées (produits, réceptions, devis, clients, inventaire, suppression de facture, rôle…)', not mal, 'acceptées à tort : ' + str(mal))
    k.aller('factures'); k.js("showFacTab('nouveau')"); pk.wait_for_timeout(120)
    S.verifie('caissier : la facture ne lui propose pas de créer un client (la base le lui refuserait) ; le gérant, lui, a tous les boutons', k.js(BOUTONS, 'factures') == [['Nouveau client', False]]
              and [g.js(BOUTONS, x) for x in ('bc', 'br', 'bl', 'devis', 'factures')] == [[['Nouveau fournisseur', True], ['Nouvelle catégorie', True], ['Nouvelle unité', True]], [['Nouveau fournisseur', True], ['Nouveau produit', True]], [['Nouveau client', True], ['Nouveau véhicule', True]], [['Nouveau client', True], ['Nouveau véhicule', True]], [['Nouveau client', True]]],
              str(k.js(BOUTONS, 'factures')) + str([g.js(BOUTONS, x) for x in ('bc', 'br')]))

    print('7. Le visiteur (lecture seule)')
    v.aller('rapports'); v.page.wait_for_timeout(200)
    avant = json.dumps(base(), sort_keys=True)
    mal = refuse(v, [('logispro/' + t + '/k1', '{"id":1}') for t in ['categories', 'unites', 'services', 'fournisseurs', 'clients', 'vehicules', 'produits', 'comptesCaisse', 'bonsCommande', 'bonsReception', 'bonsLivraison', 'devis', 'factures', 'avoirs', 'ajustements', 'operationsCaisse']] +
                 [('logispro/compteurs/' + t + '/a2026', 1) for t in ['BC', 'BR', 'BL', 'DEV', 'FAC', 'AV']] + [('logispro/reglages/entreprise', '{}'), ('logispro/utilisateurs/uidPatron', None), ('autre/chose', 1)])
    S.verifie('lecture seule : il lit (rapports, stock reçu) mais 25 écritures sont toutes refusées, et la base n\'a pas changé', not mal and v.js("[produits.length,factures.length,bonsReception.length]") == [2, 2, 2] and v.js(LIRE, 'logispro/factures') == 'LU' and json.dumps(base(), sort_keys=True) == avant and pas_de_refus(v), 'acceptées à tort : ' + str(mal))
    S.verifie('personne ne lit ni n\'écrit en dehors de « logispro »', 'PERMISSION' in v.js(LIRE, 'autre') and 'PERMISSION' in a.js(LIRE, 'autre') and 'PERMISSION' in a.js(ECRIRE, ['autre/x', 1]))

    print('8. Un réglage manquant ne bloque pas les autres rôles ; l\'administrateur garde tous ses pouvoirs')
    S.verifie('administrateur : il peut effacer un réglage', a.js(ECRIRE, ['logispro/reglages/exercices', None]) == 'ACCEPTÉ')
    time.sleep(0.4)
    m.aller('br'); m.js("showBRTab('nouveau')"); pm.fill('#br-fournisseur-txt', 'four'); pm.click('#ac-br-fournisseur .ac-item'); pm.fill('#br-rech-des', 'FILTRE'); pm.click('#br-rech-resultats > div')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(0).fill('2'); nb.nth(0).dispatch_event('change')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(1).fill('700'); nb.nth(1).dispatch_event('change')
    m.vider(); pm.click('button[onclick="saveBR(\'valide\')"]'); m.repos(350)
    S.verifie('le magasinier enregistre un BR alors qu\'un réglage manque : accepté, et il n\'a pas tenté de réécrire le réglage', sorted(x['numero'] for x in docs('bonsReception')) == ['BR-0001/26', 'BR-0002/26', 'BR-0003/26'] and 'exercices' not in base()['logispro']['reglages'] and pas_de_refus(m), str(m.dialogues))
    a.aller('parametres'); a.js("showParTab('entreprise')"); pa.fill('#ent-nom', 'LOGISPRO'); a.vider(); pa.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    S.verifie('l\'administrateur enregistre l\'entreprise : le réglage manquant est remis au passage', json.loads(base()['logispro']['reglages']['entreprise'])['nom'] == 'LOGISPRO' and 'exercices' in base()['logispro']['reglages'] and pas_de_refus(a), str(a.dialogues))
    photo = a.js("JSON.stringify(MOTEUR.instantane())"); avant = {t: len(docs(t)) for t in ['produits', 'bonsReception', 'bonsLivraison', 'factures', 'avoirs', 'operationsCaisse']}
    r = a.js("(js)=>new Promise(function(ok){MOTEUR.restaurer(JSON.parse(js),function(e){ok(e?String(e.code||e.message):'fait');});})", photo); time.sleep(0.6)
    S.verifie('l\'administrateur restaure une sauvegarde complète malgré les règles : rien de perdu', r == 'fait' and {t: len(docs(t)) for t in avant} == avant and base()['logispro']['compteurs']['BR']['a2026'] == 3, str(r) + str({t: len(docs(t)) for t in avant}))
    print('9. Les raccourcis de la version 2.0, avec les vraies règles de la base')
    ACTIONS = "()=>[].map.call(document.querySelectorAll('#dash-raccourcis button'),function(b){return b.textContent.trim();})"
    TUILES = "()=>[].map.call(document.querySelectorAll('#dash-kpis button.stat-card'),function(b){return b.getAttribute('data-vers');})"
    vus = {}
    for x, nom in ((g, 'gérant'), (k, 'caissier'), (m, 'magasinier'), (c, 'commercial'), (v, 'visiteur')):
        x.aller('dashboard'); x.page.wait_for_timeout(150); vus[nom] = [x.js(ACTIONS), x.js(TUILES)]
    S.verifie('accès directs et tuiles de l\'accueil selon le rôle : le gérant a tout, le visiteur seulement le chiffre d\'affaires', vus == {
        'gérant': [['Bon de livraison', 'Devis', 'Facture', 'Réception', 'Commande', 'Encaisser une facture', 'Encaisser un BL', 'Régler un fournisseur', 'Opération de caisse'], ['caisse', 'ca', 'creances', 'dettes', 'ruptures', 'alertes', 'devis-cours', 'fac-emises']],
        'caissier': [['Facture', 'Encaisser une facture', 'Opération de caisse'], ['caisse', 'creances', 'fac-emises']],
        'magasinier': [['Réception', 'Commande', 'Régler un fournisseur'], ['dettes', 'ruptures', 'alertes']],
        'commercial': [['Bon de livraison', 'Devis', 'Facture', 'Encaisser une facture', 'Encaisser un BL'], ['creances', 'devis-cours', 'fac-emises']],
        'visiteur': [[], ['ca']]}, str(vus))
    cpt = m.js("comptesCaisse[0].id"); avant = len(docs('operationsCaisse'))
    # magasinier : « Valider et régler » (le bon et sa sortie de caisse partent dans le même envoi)
    pm.click('#dash-raccourcis button[data-vers="br-nouveau"]'); pm.wait_for_timeout(150); pm.fill('#br-fournisseur-txt', 'four'); pm.click('#ac-br-fournisseur .ac-item'); pm.fill('#br-rech-des', 'FILTRE'); pm.click('#br-rech-resultats > div')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(0).fill('3'); nb.nth(0).dispatch_event('change')
    nb = pm.locator('#br-lines-container input[type=number]'); nb.nth(1).fill('600'); nb.nth(1).dispatch_event('change')
    m.vider(); pm.click('#br-valider-regler'); pm.wait_for_timeout(300); ouvert = pm.is_visible('#modal-reglement') and pm.input_value('#reg-compte') == ''
    pm.select_option('#reg-mode', 'ESPECES'); pm.select_option('#reg-compte', str(cpt)); pm.fill('#reg-montant', '500'); m.reponses = [True]; pm.press('#reg-montant', 'Enter'); m.repos(400)
    br4 = [x for x in docs('bonsReception') if x['numero'] == 'BR-0004/26']
    S.verifie('magasinier : « Valider et régler » — le BR-0004/26 validé et son acompte de 500 sont acceptés par la base (deux comptes : il a dû choisir le compte)', ouvert and len(br4) == 1 and br4[0]['statut'] == 'valide' and br4[0].get('montantPaye') == 500
              and [o['montant'] for o in docs('operationsCaisse') if o.get('docId') == br4[0]['id']] == [500] and pas_de_refus(m), str(m.dialogues))
    # commercial : « Valider et encaisser »
    bl(1, 1200); c.vider(); pc.click('#bl-valider-regler'); pc.wait_for_timeout(300); ouvert = pc.is_visible('#modal-regl-bl')
    pc.select_option('#regl-bl-mode', 'ESPECES'); pc.select_option('#regl-bl-compte', str(cpt)); pc.press('#regl-bl-montant', 'Enter'); c.repos(400)
    bl4 = [x for x in docs('bonsLivraison') if x['numero'] == 'BL-0004/26']
    S.verifie('commercial : « Valider et encaisser » — le BL-0004/26 validé et réglé (1 200) est accepté par la base', ouvert and len(bl4) == 1 and bl4[0]['statut'] == 'regle' and [o['montant'] for o in docs('operationsCaisse') if o.get('docId') == bl4[0]['id']] == [1200] and pas_de_refus(c), str(c.dialogues))
    # caissier : « Émettre et encaisser »
    pk.click('#dash-raccourcis button[data-vers="fac-nouveau"]'); pk.wait_for_timeout(200); k.js('resetFACForm()'); pk.fill('#fac-client-txt', 'client a'); pk.click('#ac-fac-client .ac-item'); pk.wait_for_timeout(100)
    pk.click('button[onclick="addFACLine()"]'); pk.wait_for_timeout(100); pk.locator('#fac-lines-container input').nth(0).click(); pk.keyboard.type('diagnostic')
    pk.locator('#fac-lines-container input[type=number]').nth(1).click(); pk.keyboard.press('Control+a'); pk.keyboard.type('3000'); pk.keyboard.press('Tab'); pk.wait_for_timeout(150)
    k.vider(); pk.click('#fac-valider-regler'); pk.wait_for_timeout(300); ouvert = pk.is_visible('#modal-reglement-client')
    pk.select_option('#reg-cli-mode', 'CHEQUE'); pk.select_option('#reg-cli-compte', str(cpt)); pk.press('#reg-cli-montant', 'Enter'); k.repos(400)
    f3 = [x for x in docs('factures') if x['numero'] == 'FAC-0003/26']
    S.verifie('caissier : « Émettre et encaisser » — la facture FAC-0003/26 émise et payée par chèque (3 000, sans timbre) est acceptée par la base', ouvert and len(f3) == 1 and f3[0]['statut'] == 'payee' and f3[0]['montantPaye'] == 3000 and f3[0]['timbre'] == 0
              and len(docs('operationsCaisse')) == avant + 3 and pas_de_refus(k), str(k.dialogues))
    # le caissier ne règle pas un fournisseur : ni l'application ni la base ne le laissent faire
    k.vider(); k.js("ouvrirReglement(%d)" % br4[0]['id']); pk.wait_for_timeout(120)
    S.verifie('caissier : régler un fournisseur lui est refusé par l\'application, et la base refuse aussi qu\'il écrive un bon de réception', not pk.is_visible('#modal-reglement') and any('RÉGLER UN FOURNISSEUR' in x for _, x in k.dialogues)
              and not refuse(k, [('logispro/bonsReception/k%d' % br4[0]['id'], json.dumps(dict(br4[0], montantPaye=1800)))]), str(k.dialogues))
    for x, nom in ((a, 'patron'), (g, 'gérant'), (k, 'caissier'), (m, 'magasinier'), (c, 'commercial'), (v, 'visiteur')):
        # une écriture interdite tentée à la main apparaît un instant sur le poste avant d'être refusée : le moteur l'ignore et le note
        x.erreurs[:] = [e for e in x.erreurs if 'enregistrement ignoré' not in e and 'enregistrement illisible' not in e]
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les six postes', not any(x.erreurs for x in (a, g, k, m, c, v)))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
