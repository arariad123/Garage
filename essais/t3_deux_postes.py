# Essai 3 : deux postes en même temps (deux navigateurs séparés, la même base).
import sys, json, time
from outils import *
S = Suite()
base_vide()

def remplir_br(x, qte, pu):
    p = x.page
    x.aller('br'); x.js("showBRTab('nouveau')")
    p.fill('#br-fournisseur-txt', 'four'); p.click('#ac-br-fournisseur .ac-item')
    p.fill('#br-rech-des', 'BOUGIE'); p.click('#br-rech-resultats > div')
    n = p.locator('#br-lines-container input[type=number]'); n.nth(0).fill(str(qte)); n.nth(0).dispatch_event('change')
    n = p.locator('#br-lines-container input[type=number]'); n.nth(1).fill(str(pu)); n.nth(1).dispatch_event('change')

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); a.repos()
    b = Poste(nav, 'B').ouvrir().connexion('magasin@essai.dz', 'secret2'); b.repos()
    pa, pb = a.page, b.page

    print('1. Comptes et rôles')
    S.verifie('B arrive en lecture seule', b.js("sessionUser.role") == 'lecture')
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); pa.wait_for_timeout(300)
    S.verifie('A voit les deux comptes', pa.locator('#usr-list tr').count() == 2, pa.inner_text('#usr-list'))
    idB = a.js("utilisateurs.find(u=>u.uid==='uidMagasin').id")
    pa.click('button[onclick="editUtilisateur(%d)"]' % idB); pa.select_option('#usr-role', 'manager'); pa.fill('#usr-nom', 'KARIM MAGASIN'); pa.click('button[onclick="saveUtilisateur()"]'); a.repos(500)
    S.verifie('A passe B en « manager » : le menu de B s\'ouvre sans recharger', b.js("sessionUser.role") == 'manager' and b.js("[].filter.call(document.querySelectorAll('.nav-btn[data-page]'),x=>x.style.display!=='none').length") == 10, str(b.js("[].filter.call(document.querySelectorAll('.nav-btn[data-page]'),x=>x.style.display!=='none').map(x=>x.dataset.page)")))
    S.verifie('le nom de B est à jour en haut de son écran', 'KARIM MAGASIN' in pb.inner_text('#user-info-bar'))

    print('2. Ce que fait un poste arrive sur l\'autre')
    b.aller('donnees'); b.js("showDTab('fournisseurs')")
    a.aller('donnees'); a.js("showDTab('fournisseurs')"); fiche(pa, 'four'); pa.fill('#four-nom', 'FOURNISSEUR NORD'); pa.click('button[onclick="saveFournisseur()"]')
    a.js("showDTab('produits')"); fiche(pa, 'prod'); pa.fill('#prod-nom', 'BOUGIE NGK'); pa.select_option('#prod-cat', '1'); pa.select_option('#prod-unite', '1'); pa.click('button[onclick="saveProduit()"]'); a.repos(600)
    S.verifie('le fournisseur créé par A apparaît dans la liste ouverte chez B', 'FOURNISSEUR NORD' in pb.inner_text('#four-list'), pb.inner_text('#four-list'))
    S.verifie('le produit créé par A existe chez B', b.js("produits.map(p=>p.code+' '+p.nom)") == ['P00001 BOUGIE NGK'])
    b.js("showDTab('clients')"); fiche(pb, 'cli'); pb.fill('#cli-nom', 'CLIENT DE B'); pb.click('button[onclick="saveClient()"]'); b.repos(600)
    S.verifie('le client créé par B existe chez A', a.js("clients.map(c=>c.nom)") == ['CLIENT DE B'])
    # deux modifications en même temps sur deux fiches différentes : aucune n'écrase l'autre
    idFour, idCli = a.js("fournisseurs[0].id"), a.js("clients[0].id")
    a.js("showDTab('fournisseurs')"); a.js("editFournisseur(%d)" % idFour); pa.fill('#four-tel', '0550 00 00 01')
    b.js("showDTab('clients')"); b.js("editClient(%d)" % idCli); pb.fill('#cli-tel', '0660 00 00 02')
    pa.evaluate("setTimeout(saveFournisseur,250)"); pb.evaluate("setTimeout(saveClient,250)"); pa.wait_for_timeout(900); a.repos(); b.repos()
    S.verifie('modifications simultanées sur deux fiches : les deux sont gardées, sur les deux postes',
              a.js("[fournisseurs[0].tel,clients[0].tel]") == ['0550 00 00 01', '0660 00 00 02'] and b.js("[fournisseurs[0].tel,clients[0].tel]") == ['0550 00 00 01', '0660 00 00 02'], str(a.js("[fournisseurs[0].tel,clients[0].tel]")) + str(b.js("[fournisseurs[0].tel,clients[0].tel]")))

    print('3. Deux BR validés au même instant')
    remplir_br(a, 10, 100); remplir_br(b, 5, 130)
    S.verifie('les deux postes proposent le même numéro avant d\'enregistrer', a.js("numBR()") == 'BR-0001/26' and b.js("numBR()") == 'BR-0001/26')
    a.vider(); b.vider()
    # les deux postes enregistrent à la même milliseconde ; chacun note le numéro qu'il affichait à cet instant
    top = a.js("Date.now()") + 700
    for x in (pa, pb): x.evaluate("(top)=>setTimeout(function(){window.__numAvant=numBR();saveBR('valide')},Math.max(0,top-Date.now()))", top)
    pa.wait_for_timeout(1700); a.repos(); b.repos()
    nums = sorted(json.loads(v)['numero'] for v in base()['logispro']['bonsReception'].values())
    S.verifie('deux BR enregistrés, deux numéros différents', nums == ['BR-0001/26', 'BR-0002/26'], str(nums))
    S.verifie('le compteur vaut 2', base()['logispro']['compteurs']['BR']['a2026'] == 2)
    msgs = [m for _, m in a.dialogues + b.dialogues]
    # un poste est prévenu si, et seulement si, son numéro a changé entre le clic et l'enregistrement
    # (si le BR de l'autre poste lui est arrivé juste avant, il affichait déjà le bon numéro : rien à signaler)
    suivi = []
    for x, qte in ((a, 10), (b, 5)):
        final = x.js("(q)=>bonsReception.find(function(r){return r.lignes[0].qte===q;}).numero", qte)
        suivi.append((x.js("window.__numAvant"), final, any('ÉTAIT DÉJÀ PRIS' in m and final in m for _, m in x.dialogues)))
    S.verifie('le poste dont le numéro a changé en est prévenu, et lui seul', all(averti == (avant != final) for avant, final, averti in suivi) and sum('ÉTAIT DÉJÀ PRIS' in m for m in msgs) <= 1, str(suivi) + str(msgs))
    print('     (numéro affiché au clic, numéro obtenu, prévenu) :', suivi)
    S.verifie('les deux postes voient les deux BR', a.js("bonsReception.map(x=>x.numero).sort()") == nums and b.js("bonsReception.map(x=>x.numero).sort()") == nums)
    S.verifie('stock identique sur les deux postes : 15, PMP 110', a.js("[produits[0].stock,produits[0].pmp]") == [15, 110] and b.js("[produits[0].stock,produits[0].pmp]") == [15, 110], str(a.js("[produits[0].stock,produits[0].pmp]")) + str(b.js("[produits[0].stock,produits[0].pmp]")))
    S.verifie('le formulaire suivant propose BR-0003/26 des deux côtés', a.js("numBR()") == 'BR-0003/26' and b.js("numBR()") == 'BR-0003/26')

    print('4. Le journal ouvert chez l\'un suit ce que fait l\'autre')
    a.aller('bl'); a.js("showBLTab('journal')")
    b.aller('bl'); b.js("showBLTab('nouveau')")
    pb.fill('#bl-client-txt', 'client'); pb.click('#ac-bl-client .ac-item'); pb.fill('#bl-ac-input', 'BOUGIE'); pb.click('#bl-ac-list .ac-item')
    n = pb.locator('#bl-lines-container input[type=number]'); n.nth(0).fill('3'); n.nth(0).dispatch_event('change')
    pb.click('button[onclick="saveBL(\'valide\')"]'); b.repos(700)
    S.verifie('le BL de B apparaît dans le journal ouvert chez A', 'BL-0001/26' in pa.inner_text('#bl-list'), pa.inner_text('#bl-list'))
    S.verifie('le stock baisse aussi chez A (15 -> 12)', a.js("produits[0].stock") == 12)
    a.aller('stock'); a.js("showStockTab('journal')")
    S.verifie('journal de stock de A : 2 entrées et 1 sortie', pa.locator('#stk-list tr').count() == 3)
    # A est en train de taper dans un formulaire : son écran ne doit pas être redessiné sous ses doigts
    a.aller('donnees'); a.js("showDTab('clients')"); fiche(pa, 'cli'); pa.fill('#cli-nom', 'EN COURS DE SAISIE'); pa.focus('#cli-nom')
    b.aller('donnees'); b.js("showDTab('clients')"); fiche(pb, 'cli'); pb.fill('#cli-nom', 'AUTRE CLIENT DE B'); pb.click('button[onclick="saveClient()"]'); b.repos(900)
    S.verifie('pendant une saisie chez A, le champ n\'est pas vidé par l\'arrivée d\'une nouveauté', pa.input_value('#cli-nom') == 'EN COURS DE SAISIE' and a.js("clients.length") == 2)
    pa.click('#fiche-cli .fiche-pied .btn-secondary'); pa.wait_for_timeout(100)
    S.verifie('« Annuler » demande confirmation quand une saisie est commencée, puis referme la fenêtre', any('FERMER SANS ENREGISTRER' in m for m in a.dernier()) and not pa.is_visible('#fiche-cli') and pa.input_value('#cli-nom') == '', str(a.dernier()))

    print('5. Suppression et désactivation')
    idc = a.js("clients.find(c=>c.nom==='AUTRE CLIENT DE B').id")
    a.reponses = [True]; a.js("deleteClient(%d)" % idc); a.repos(600)
    S.verifie('fiche supprimée par A : elle disparaît chez B', b.js("clients.map(c=>c.nom)") == ['CLIENT DE B'])
    b.aller('br')
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); pa.click('button[onclick="editUtilisateur(%d)"]' % idB); pa.select_option('#usr-role', 'lecture'); pa.click('button[onclick="saveUtilisateur()"]'); a.repos(600)
    S.verifie('B repasse en lecture seule pendant qu\'il est sur la page BR : il est ramené à l\'accueil', b.js("document.querySelector('.page.active').id") == 'page-dashboard' and pb.is_visible('#page-dashboard'))
    b.vider(); pa.click('button[onclick="toggleUserActif(%d)"]' % idB); pb.wait_for_selector('#login-user', state='visible', timeout=10000)
    S.verifie('compte désactivé par A : B est sorti avec un message', any('DÉSACTIVÉ' in m for _, m in b.dialogues) and pb.is_visible('#login-overlay'), str(b.dialogues))
    b.connexion('magasin@essai.dz', 'secret2', attendre=False); pb.wait_for_timeout(1500)
    S.verifie('un compte désactivé ne peut plus entrer', pb.is_visible('#login-overlay') and 'désactivé' in pb.inner_text('#login-error'), pb.inner_text('#login-error'))
    a.vider(); a.js("toggleUserActif(sessionUser.id)")
    S.verifie('le dernier administrateur ne peut pas se désactiver lui-même', any('AU MOINS UN ADMINISTRATEUR' in m for _, m in a.dialogues) and a.js("sessionUser.actif") is True, str(a.dialogues))

    print('6. Coupure de la connexion')
    contenu = base()
    a.aller('donnees'); a.js("showDTab('clients')")
    http('/__coupe'); pa.wait_for_timeout(1200)
    S.verifie('coupure : l\'indicateur passe à « hors ligne »', 'HORS LIGNE' in pa.inner_text('#etat-ligne'), pa.inner_text('#etat-ligne'))
    fiche(pa, 'cli'); pa.fill('#cli-nom', 'CLIENT PENDANT LA COUPURE'); pa.click('button[onclick="saveClient()"]')     # dans les 4 secondes de grâce
    S.verifie('une modification faite juste à la coupure reste en attente', a.js("MOTEUR.enAttente()") > 0)
    pa.wait_for_timeout(4200)
    S.verifie('après 4 secondes : une fenêtre bloque l\'écran', a.js("getComputedStyle(document.getElementById('voile-hors-ligne')).display") == 'flex')
    http('/__relance', json.dumps(contenu)); pa.wait_for_function("document.getElementById('etat-ligne').textContent.indexOf('EN LIGNE')>-1", timeout=40000); a.repos(600)
    S.verifie('connexion revenue : la fenêtre disparaît', a.js("getComputedStyle(document.getElementById('voile-hors-ligne')).display") == 'none')
    noms = sorted(json.loads(v)['nom'] for v in base()['logispro']['clients'].values())
    S.verifie('la modification en attente est partie toute seule', noms == ['CLIENT DE B', 'CLIENT PENDANT LA COUPURE'], str(noms))
    S.verifie('aucune erreur de script sur A', not a.erreurs, ' / '.join(a.erreurs[:6]))
    S.verifie('aucune erreur de script sur B', not b.erreurs, ' / '.join(b.erreurs[:6]))
    nav.close()
sys.exit(0 if S.bilan() else 1)
