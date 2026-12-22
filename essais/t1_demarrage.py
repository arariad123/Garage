# Essai 1 : démarrage, connexion, profil du premier compte, données de départ, toutes les pages et tous les onglets.
import sys, json, time
from outils import *
S = Suite()
base_vide()
with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir()
    p = a.page
    p.wait_for_selector('#login-user', state='visible', timeout=10000)
    S.verifie('la page de connexion est affichée', p.is_visible('#login-overlay'))
    # mauvais mot de passe
    a.connexion('patron@essai.dz', 'faux', attendre=False); p.wait_for_timeout(500)
    S.verifie('mauvais mot de passe : message clair', 'incorrect' in p.inner_text('#login-error'), p.inner_text('#login-error'))
    S.verifie('mauvais mot de passe : on reste dehors', p.is_visible('#login-overlay'))
    a.connexion('patron@essai.dz', 'secret1')
    S.verifie('connexion : le tableau de bord est affiché', p.is_visible('#page-dashboard'))
    a.repos()
    b = base().get('logispro', {})
    prof = (b.get('utilisateurs') or {}).get('uidPatron') or {}
    S.verifie('le premier compte devient administrateur', prof.get('role') == 'admin' and prof.get('actif') is True, json.dumps(prof))
    S.verifie('nom du profil tiré de l\'adresse', prof.get('nom') == 'PATRON', prof.get('nom'))
    S.verifie('données de départ : 6 catégories, 6 unités, 1 caisse', len(b.get('categories', {})) == 6 and len(b.get('unites', {})) == 6 and len(b.get('comptesCaisse', {})) == 1, str({k: len(v) for k, v in b.items() if isinstance(v, dict)}))
    S.verifie('aucun fournisseur de démonstration', 'fournisseurs' not in b)
    S.verifie('la base est marquée initialisée', (b.get('meta') or {}).get('initialise') is True and (b.get('meta') or {}).get('premierAdmin') == 'uidPatron', json.dumps(b.get('meta')))
    S.verifie('réglages enregistrés (entreprise, niveaux, permissions, exercices)', sorted((b.get('reglages') or {}).keys()) == ['entreprise', 'exercices', 'niveaux', 'permissions'], str(sorted((b.get('reglages') or {}).keys())))
    S.verifie('indicateur « en ligne »', 'EN LIGNE' in p.inner_text('#etat-ligne'), p.inner_text('#etat-ligne'))
    S.verifie('nom et rôle affichés en haut', 'PATRON' in p.inner_text('#user-info-bar') and 'Administrateur' in p.inner_text('#user-info-bar'), p.inner_text('#user-info-bar'))
    # toutes les pages et tous les onglets
    onglets = {
        'donnees': ("showDTab", ['categories', 'unites', 'fournisseurs', 'clients', 'produits', 'services', 'vehicules']),
        'bc': ("showBCTab", ['nouveau', 'journal']), 'br': ("showBRTab", ['nouveau', 'journal']),
        'stock': ("showStockTab", ['etat', 'journal', 'fiche']), 'bl': ("showBLTab", ['nouveau', 'journal']),
        'devis': ("showDevisTab", ['nouveau', 'journal']), 'factures': ("showFacTab", ['nouveau', 'journal', 'creances']),
        'caisse': ("showCaisseTab", ['bord', 'operation', 'journal', 'comptes']),
        'rapports': ("showRapTab", ['ca', 'stock', 'treso', 'clients', 'achats']),
        'parametres': ("showParTab", ['entreprise', 'utilisateurs', 'permissions', 'exercices', 'niveaux', 'sauvegarde']),
    }
    n = 0
    for page_nom, (f, tabs) in onglets.items():
        a.aller(page_nom)
        S.verifie('page %s visible' % page_nom, p.is_visible('#page-' + page_nom))
        for t in tabs:
            a.js("([f,t])=>window[f](t)", [f, t]); p.wait_for_timeout(60); n += 1
    a.js("showBRTab('journal');showBRJournalTab('dettes')"); a.js("showFacTab('journal')")
    for f in ['showAvoirsTab', 'renderAvoirs']:
        if a.js("f=>typeof window[f]==='function'", f): a.js("f=>window[f]()", f)
    a.aller('dashboard')
    S.verifie('%d onglets ouverts sans erreur de script' % n, not a.erreurs, ' / '.join(a.erreurs[:5]))
    S.verifie('numéros proposés au format de l\'année', a.js("[numBC(),numBR(),numBL(),numDV(),numFAC(),MOTEUR.apercu('AV'),MOTEUR.apercu('P')]") == ['BC-0001/26', 'BR-0001/26', 'BL-0001/26', 'DEV-0001/26', 'FAC-0001/26', 'AV-0001/26', 'P00001'], str(a.js("[numBC(),numBR(),numBL(),numDV(),numFAC(),MOTEUR.apercu('AV'),MOTEUR.apercu('P')]")))
    p.screenshot(path='vue_accueil.png')
    # rechargement : la session et les données reviennent
    p.reload(); p.wait_for_selector('#login-overlay', state='hidden', timeout=15000)
    S.verifie('après rechargement : toujours connecté, données relues', a.js("categories.length") == 6 and a.js("comptesCaisse.length") == 1 and a.js("sessionUser.role") == 'admin')
    a.repos()
    b2 = base().get('logispro', {})
    S.verifie('rechargement : rien n\'est réécrit ni dupliqué', len(b2.get('categories', {})) == 6 and len(b2.get('utilisateurs', {})) == 1 and json.dumps(b2, sort_keys=True) == json.dumps(b, sort_keys=True))
    # déconnexion
    a.reponses = [True]; p.click('text=Déconnexion'); p.wait_for_selector('#login-user', state='visible', timeout=10000)
    S.verifie('déconnexion : retour à l\'écran de connexion, sans message d\'erreur', p.is_visible('#login-overlay') and not any('COUPÉ' in m for _, m in a.dialogues), str(a.dialogues[-3:]))
    S.verifie('déconnexion : plus aucune donnée en mémoire', a.js("produits.length+clients.length+bonsReception.length") == 0)
    # deuxième compte : lecture seule par défaut
    a.connexion('magasin@essai.dz', 'secret2'); a.repos()
    prof2 = base()['logispro']['utilisateurs'].get('uidMagasin') or {}
    S.verifie('deuxième compte : profil « lecture seule »', prof2.get('role') == 'lecture', json.dumps(prof2))
    visibles = a.js("[].filter.call(document.querySelectorAll('.nav-btn[data-page]'),b=>b.style.display!=='none').map(b=>b.getAttribute('data-page'))")
    S.verifie('lecture seule : seuls l\'accueil et les rapports sont au menu', visibles == ['dashboard', 'rapports'], str(visibles))
    S.verifie('aucune erreur de script pendant tout l\'essai', not a.erreurs, ' / '.join(a.erreurs[:5]))
    nav.close()
sys.exit(0 if S.bilan() else 1)
