# Essai 5 : les cas difficiles du moteur (refus du serveur, garde-fous, courses entre postes, volume).
import sys, json, time
from outils import *
S = Suite()
OUVERT = {'rules': {'.read': True, '.write': True}}
def sauf(table): return {'rules': {'.read': True, 'logispro': {'$t': {'.write': "$t != '%s'" % table}}}}
base_vide(); http('/__regles', json.dumps(OUVERT))

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); a.repos()
    pa = a.page
    a.aller('donnees'); a.js("showDTab('fournisseurs')"); fiche(pa, 'four'); pa.fill('#four-nom', 'FOUR A'); pa.click('button[onclick="saveFournisseur()"]')
    a.js("showDTab('produits')"); fiche(pa, 'prod'); pa.fill('#prod-nom', 'AMORTISSEUR'); pa.select_option('#prod-cat', '1'); pa.select_option('#prod-unite', '1'); pa.click('button[onclick="saveProduit()"]'); a.repos(300)

    print('1. Le serveur refuse un enregistrement')
    http('/__regles', json.dumps(sauf('clients')))
    a.js("showDTab('clients')"); fiche(pa, 'cli'); pa.fill('#cli-nom', 'CLIENT REFUSÉ'); a.vider(); pa.click('button[onclick="saveClient()"]'); pa.wait_for_timeout(900)
    S.verifie('refus : l\'utilisateur est prévenu', any('REFUSÉ PAR LE SERVEUR' in m for _, m in a.dialogues), str(a.dialogues))
    S.verifie('refus : la fiche non enregistrée disparaît de l\'écran', a.js("clients.length") == 0 and 'CLIENT REFUSÉ' not in pa.inner_text('#cli-list') and 'clients' not in base()['logispro'], pa.inner_text('#cli-list'))
    S.verifie('refus : plus rien en attente', a.js("MOTEUR.enAttente()") == 0)
    http('/__regles', json.dumps(OUVERT))
    fiche(pa, 'cli'); pa.fill('#cli-nom', 'CLIENT ACCEPTÉ'); pa.click('button[onclick="saveClient()"]'); a.repos(300)
    S.verifie('après le retour des droits, l\'enregistrement repasse', len(base()['logispro'].get('clients', {})) == 1)
    # refus sur une modification : l'ancienne valeur revient
    idc = a.js("clients[0].id"); http('/__regles', json.dumps(sauf('clients')))
    a.js("editClient(%d)" % idc); pa.fill('#cli-tel', '0700 00 00 00'); a.vider(); pa.click('button[onclick="saveClient()"]'); pa.wait_for_timeout(900)
    S.verifie('modification refusée : l\'écran revient à la valeur enregistrée', a.js("clients[0].tel") in ('', None) and json.loads(list(base()['logispro']['clients'].values())[0]).get('tel', '') == '', str(a.js("clients[0]")))
    http('/__regles', json.dumps(OUVERT))

    print('2. Le compteur des numéros est inaccessible')
    http('/__regles', json.dumps(sauf('compteurs')))
    a.aller('br'); a.js("showBRTab('nouveau')"); pa.fill('#br-fournisseur-txt', 'four'); pa.click('#ac-br-fournisseur .ac-item'); pa.fill('#br-rech-des', 'AMORT'); pa.click('#br-rech-resultats > div')
    n = pa.locator('#br-lines-container input[type=number]'); n.nth(0).fill('4'); n.nth(0).dispatch_event('change')
    n = pa.locator('#br-lines-container input[type=number]'); n.nth(1).fill('900'); n.nth(1).dispatch_event('change')
    a.vider(); pa.click('button[onclick="saveBR(\'valide\')"]'); pa.wait_for_timeout(900)
    S.verifie('numéro impossible à prendre : message, document gardé en attente', any('N\'A PAS PU ÊTRE PRIS' in m for _, m in a.dialogues) and a.js("MOTEUR.enAttente()") == 1 and 'bonsReception' not in base()['logispro'], str(a.dialogues))
    S.verifie('l\'indicateur passe à « non enregistré » tant que le document attend', 'NON ENREGISTRÉ' in pa.inner_text('#etat-ligne'), pa.inner_text('#etat-ligne'))
    idbr = a.js("bonsReception[0].id"); a.vider(); a.js("voirBR(%d)" % idbr)
    S.verifie('un document en attente ne s\'imprime pas', any('EN COURS D\'ENREGISTREMENT' in m for _, m in a.dialogues) and not a.fenetres, str(a.dialogues))
    ev = a.js("(function(){var e=new Event('beforeunload',{cancelable:true});window.dispatchEvent(e);return e.defaultPrevented;})()")
    S.verifie('fermer la page pendant l\'attente déclenche l\'avertissement du navigateur', ev is True)
    http('/__regles', json.dumps(OUVERT)); pa.wait_for_timeout(6500); a.repos(300)
    S.verifie('le nouvel essai automatique enregistre le document dès que possible', a.js("MOTEUR.enAttente()") == 0 and [json.loads(v)['numero'] for v in base()['logispro'].get('bonsReception', {}).values()] == ['BR-0001/26'], str(base()['logispro'].get('bonsReception')))
    ev = a.js("(function(){var e=new Event('beforeunload',{cancelable:true});window.dispatchEvent(e);return e.defaultPrevented;})()")
    S.verifie('plus d\'avertissement une fois tout enregistré', ev is False)

    print('3. Garde-fous contre les effacements anormaux')
    a.js("(function(){for(var i=0;i<12;i++)clients.push({id:nouvelId(),nom:'CLIENT '+i,tel:''});sauvegarder();})()"); a.repos(300)
    S.verifie('13 clients en base', len(base()['logispro']['clients']) == 13)
    a.vider(); a.js("clients=[];sauvegarder();"); pa.wait_for_timeout(500)
    S.verifie('une table vidée d\'un coup par erreur n\'est pas effacée en ligne', len(base()['logispro']['clients']) == 13 and a.js("clients.length") == 13 and any('PROTECTION' in m for _, m in a.dialogues), str(a.dialogues))
    a.vider(); a.js("bonsReception=[];sauvegarder();"); pa.wait_for_timeout(500)
    S.verifie('un bon numéroté ne peut pas disparaître', len(base()['logispro']['bonsReception']) == 1 and a.js("bonsReception.length") == 1 and a.js("produits[0].stock") == 4, str(a.dialogues))
    a.reponses = [True]; a.js("deleteClient(clients[12].id)"); a.repos(300)
    S.verifie('une suppression normale passe toujours', len(base()['logispro']['clients']) == 12)

    print('4. Deux postes créent un produit, puis vendent la dernière pièce, au même instant')
    b = Poste(nav, 'B').ouvrir().connexion('magasin@essai.dz', 'secret2'); b.repos(); pb = b.page
    a.js("(function(){var u=utilisateurs.find(x=>x.uid==='uidMagasin');u.role='manager';MOTEUR.ecrireProfil(u);})()"); a.repos(500)
    for x, nom in ((a, 'DISQUE DE FREIN'), (b, 'ROTULE')):
        x.aller('donnees'); x.js("showDTab('produits')"); fiche(x.page, 'prod'); x.page.fill('#prod-nom', nom); x.page.select_option('#prod-cat', '1'); x.page.select_option('#prod-unite', '1')
    a.vider(); b.vider(); pa.evaluate("setTimeout(saveProduit,300)"); pb.evaluate("setTimeout(saveProduit,300)"); pa.wait_for_timeout(1500); a.repos(); b.repos()
    codes = sorted(json.loads(v)['code'] for v in base()['logispro']['produits'].values())
    S.verifie('codes produit tous différents', codes == ['P00001', 'P00002', 'P00003'], str(codes))
    S.verifie('les deux postes ont les mêmes codes', a.js("produits.map(p=>p.code).sort()") == codes and b.js("produits.map(p=>p.code).sort()") == codes)
    def bl(x, qte):
        p = x.page; x.aller('bl'); x.js("showBLTab('nouveau')"); p.fill('#bl-client-txt', 'CLIENT ACCEPTÉ'); p.click('#ac-bl-client .ac-item'); p.fill('#bl-ac-input', 'AMORT'); p.click('#bl-ac-list .ac-item')
        n = p.locator('#bl-lines-container input[type=number]'); n.nth(0).fill(str(qte)); n.nth(0).dispatch_event('change')
    bl(a, 3); bl(b, 3)
    a.vider(); b.vider(); pa.evaluate("setTimeout(function(){saveBL('valide')},300)"); pb.evaluate("setTimeout(function(){saveBL('valide')},300)"); pa.wait_for_timeout(1500); a.repos(); b.repos(500)
    S.verifie('deux ventes simultanées de 3 sur un stock de 4 : le stock dit la vérité (-2) sur les deux postes', a.js("produits.find(p=>p.nom==='AMORTISSEUR').stock") == -2 and b.js("produits.find(p=>p.nom==='AMORTISSEUR').stock") == -2, str(a.js("produits.map(p=>[p.nom,p.stock])")))
    S.verifie('les deux BL ont des numéros différents', sorted(json.loads(v)['numero'] for v in base()['logispro']['bonsLivraison'].values()) == ['BL-0001/26', 'BL-0002/26'])
    a.aller('dashboard'); pa.wait_for_timeout(400)
    S.verifie('le tableau de bord signale la rupture', 'AMORTISSEUR' in pa.inner_text('#dash-alertes-stock'), pa.inner_text('#dash-alertes-stock'))
    S.verifie('aucune erreur de script', not a.erreurs and not b.erreurs, ' / '.join((a.erreurs + b.erreurs)[:6]))
    nav.close()
sys.exit(0 if S.bilan() else 1)
