# Essai 19 : la version 2.1 — qui règle quoi, et l'état des règles de la base.
#  - Paramètres > Utilisateurs : le tableau « Ce que fait chaque rôle », la carte « Règles de la base » (état, copie, lien) ;
#  - avec les règles d'avant la version 2.1 en ligne : l'administrateur est prévenu, le caissier a un message clair au lieu
#    d'un refus du serveur, rien n'est écrit, le reste de son travail continue ;
#  - l'administrateur publie les nouvelles règles : tout suit sans recharger la page ;
#  - règles sans protection par rôle : l'application le dit ; téléphone.
# Vraie bibliothèque de connexion de Firebase (serveurs de Google simulés), vraies règles (regles-base.json).
import sys, json, time, re, os
from postes_regles import *
from semis20 import SEMER20
S = Suite()
base_vide(); poser_regles(REGLES)
TEXTE = open(CHEMIN, encoding='utf-8').read()
CONFIG_REELLE = open([c for c in (os.path.join(ICI, '..', 'site', 'config.js'), os.path.join(ICI, '..', 'config.js')) if os.path.exists(c)][0], encoding='utf-8').read()
def doc(table, numero): return [x for x in docs(table) if x.get('numero') == numero][0]
def alertes(x): return [m.replace('\u00a0', ' ') for t, m in x.dialogues if t == 'alert']
def etat(x): return x.js("MOTEUR.etatRegles()")
CARTE = """()=>{ function v(id){ var e=document.getElementById(id); return !!e&&e.offsetParent!==null; }
  var b=document.getElementById('regles-etat');
  return [b.textContent, b.className, v('regles-etapes'), document.getElementById('regles-texte').textContent]; }"""
ROLES_VUS = "()=>[].map.call(document.querySelectorAll('#roles-list tr'),function(r){return [].map.call(r.cells,function(c){ var s=c.querySelector('.sr'); return s?s.textContent+(c.querySelector('.ic')?' (coche)':' (tiret)'):c.textContent.trim(); });})"
BANDEAU = "()=>{ var e=document.getElementById('dash-regles'); return !!e&&e.offsetParent!==null; }"
LIEN = """(c)=>{ var garde=window.CONFIG_GARAGE; window.CONFIG_GARAGE=c; var l=document.getElementById('lien-regles-firebase'); l.style.display=''; majCarteRegles();
  var r=[l.getAttribute('href'), l.style.display!=='none']; window.CONFIG_GARAGE=garde; l.style.display=''; majCarteRegles(); return r; }"""
REVENIR = "()=>{ document.dispatchEvent(new Event('visibilitychange')); }"      # comme au retour sur l'onglet du navigateur
OUI, NON = 'Oui (coche)', 'Non (tiret)'          # ce que dit chaque case : le mot (pour un lecteur d'écran) et le dessin
REFUS_ANCIEN = 'LES RÈGLES DE LA BASE NE SONT PAS ENCORE À JOUR : ELLES REFUSERAIENT CE RÈGLEMENT.\nL\'ADMINISTRATEUR DOIT LES PUBLIER UNE FOIS (PARAMÈTRES > UTILISATEURS, « RÈGLES DE LA BASE »).'

with sync_playwright() as pw:
    nav = navigateur(pw)

    print('1. Les règles de la version 2.1 sont en ligne : l\'application le sait et le dit')
    a = poste(nav, 'patron', 'patron@essai.dz'); pa = a.page
    g = poste(nav, 'gérant', 'gerant@essai.dz'); k = poste(nav, 'caissier', 'caisse@essai.dz'); m = poste(nav, 'magasinier', 'magasin@essai.dz'); c = poste(nav, 'commercial', 'vente@essai.dz')
    pk = k.page; pm = m.page; pc = c.page
    a.aller('parametres'); a.js("showParTab('utilisateurs')")
    for uid, r in [('uidGerant', 'manager'), ('uidCaisse', 'caissier'), ('uidMagasin', 'magasinier'), ('uidVente', 'commercial')]:
        idu = a.js("(uid)=>utilisateurs.find(function(u){return u.uid===uid;}).id", uid)
        pa.click('button[onclick="editUtilisateur(%d)"]' % idu); pa.select_option('#usr-role', r); pa.click('button[onclick="saveUtilisateur()"]'); a.repos(250)
    a.js(SEMER20); a.repos(500); time.sleep(0.5)
    ids = a.js("""(function(){ function n(t,x){ return t.filter(function(d){ return d.numero===x; })[0].id; }
      return {br1:n(bonsReception,'BR-0001/26'),br2:n(bonsReception,'BR-0002/26'),br3:n(bonsReception,'BR-0003/26'),bl1:n(bonsLivraison,'BL-0001/26'),bl2:n(bonsLivraison,'BL-0002/26'),
              fac1:n(factures,'FAC-0001/26'),fac2:n(factures,'FAC-0002/26'),cpt:comptesCaisse[0].id}; })()""")
    S.verifie('à la connexion, chaque poste sait que les règles en ligne sont celles de la version', [etat(x) for x in (a, g, k, m, c)] == ['ajour'] * 5 and a.js("MOTEUR.repereRegles") == 'v21' and all(pas_de_refus(x) for x in (a, g, k, m, c)), str([etat(x) for x in (a, g, k, m, c)]))
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); pa.wait_for_timeout(400)
    vus = a.js(ROLES_VUS)
    S.verifie('Paramètres > Utilisateurs, « Ce que fait chaque rôle » : le caissier règle les fournisseurs et encaisse, le commercial encaisse, le magasinier ne règle pas', vus == [
        ['Administrateur', 'Tous, avec les paramètres', OUI, OUI, OUI],
        ['Manager', 'Accueil, Commandes, Réceptions, Proforma, Livraisons, Factures, Stock, Caisse, Rapports, Données de base', OUI, OUI, OUI],
        ['Caissier', 'Accueil, Réceptions (pour régler, sans créer de bon), Livraisons (pour régler, sans créer de bon), Factures, Caisse', OUI, OUI, OUI],
        ['Magasinier', 'Accueil, Commandes, Réceptions, Stock', NON, NON, NON],
        ['Commercial', 'Accueil, Proforma, Livraisons, Factures', NON, OUI, OUI],
        ['Lecture seule', 'Accueil, Rapports', NON, NON, NON]], str(vus))
    carte = a.js(CARTE)
    S.verifie('carte « Règles de la base » : « À JOUR » en vert, les étapes de publication ne sont pas affichées', carte[:3] == ['À JOUR', 'badge badge-green', False] and 'celles de cette version' in carte[3], str(carte))
    a.aller('dashboard'); pa.wait_for_timeout(150)
    S.verifie('accueil : aucun avertissement sur les règles, pour personne', [x.js(BANDEAU) for x in (a, g, k, m, c)] == [False] * 5)
    S.verifie('le tableau des rôles dit ce que fait l\'application : mêmes réponses que les boutons (régler un fournisseur, encaisser un BL, encaisser une facture)',
              [[x.js("peutRegler('br')"), x.js("peutRegler('bl')"), x.js("peutRegler('fac')")] for x in (a, g, k, m, c)] == [[True] * 3, [True] * 3, [True] * 3, [False] * 3, [False, True, True]])

    print('2. « Copier les règles » et le lien vers la console Firebase')
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); pa.wait_for_timeout(200)
    a.ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8765')
    a.vider(); pa.click('#regles-copier'); pa.wait_for_timeout(300)
    copie = a.js("navigator.clipboard.readText()")
    S.verifie('« Copier les règles » : le presse-papiers contient exactement le fichier regles-base.json, un message dit quoi faire ensuite', copie == TEXTE and json.loads(copie) == REGLES
              and alertes(a) == ['RÈGLES COPIÉES.\nDANS LA CONSOLE FIREBASE : CLIQUEZ DANS LE TEXTE DES RÈGLES, CTRL + A, CTRL + V, PUIS « PUBLIER ».'] and not pa.is_visible('#regles-zone'), str(alertes(a)) + ' ' + str(len(copie)) + '/' + str(len(TEXTE)))
    # navigateur qui refuse la copie automatique : le texte est montré, déjà sélectionné
    a.js("()=>{ window.__ecrire=navigator.clipboard.writeText; navigator.clipboard.writeText=function(){ return Promise.reject(new Error('refusé')); }; window.__exec=document.execCommand; document.execCommand=function(){ return false; }; }")
    a.vider(); pa.click('#regles-copier'); pa.wait_for_timeout(300)
    zone = a.js("()=>{ var z=document.getElementById('regles-zone'); return [z.offsetParent!==null, z.value, z.selectionStart, z.selectionEnd, document.activeElement===z, z.readOnly]; }")
    S.verifie('copie automatique refusée par le navigateur : le texte des règles est affiché en entier, sélectionné, avec le message « faites Ctrl + C »', zone[0] and zone[1] == TEXTE and zone[2:] == [0, len(TEXTE), True, True]
              and alertes(a) == ['LA COPIE AUTOMATIQUE A ÉCHOUÉ : LE TEXTE DES RÈGLES EST AFFICHÉ ET SÉLECTIONNÉ, FAITES CTRL + C.'], str(zone[0]) + str(zone[2:]) + str(alertes(a)))
    a.js("()=>{ navigator.clipboard.writeText=window.__ecrire; document.execCommand=window.__exec; }"); a.vider(); pa.click('#regles-copier'); pa.wait_for_timeout(300)
    S.verifie('la copie réussit ensuite : le texte affiché se referme', not pa.is_visible('#regles-zone') and alertes(a)[0].startswith('RÈGLES COPIÉES.'), str(alertes(a)))
    projet = re.search(r'projectId:\s*"([^"]+)"', CONFIG_REELLE).group(1); adresse = re.search(r'databaseURL:\s*"([^"]+)"', CONFIG_REELLE).group(1)
    liens = [a.js(LIEN, x) for x in ({'projectId': projet, 'databaseURL': adresse}, {'projectId': 'garage-x', 'databaseURL': 'https://garage-x-default-rtdb.firebaseio.com'},
                                     {'projectId': 'garage-x', 'databaseURL': 'https://exemple.com/garage-x'}, {'databaseURL': adresse})]
    attributs = a.js("()=>{ var l=document.getElementById('lien-regles-firebase'); return [l.target, l.rel, l.getAttribute('href'), l.offsetParent!==null]; }")
    S.verifie('« Ouvrir la page des règles » : avec le config.js du dépôt, l\'adresse est celle de la page des règles de la base du garage ; nouvel onglet', liens[0] == ['https://console.firebase.google.com/project/logispro-6857e/database/logispro-6857e-default-rtdb/rules', True]
              and attributs[:2] == ['_blank', 'noopener noreferrer'] and attributs[3], str(liens[0]) + str(attributs))
    S.verifie('autres configurations : base aux États-Unis (firebaseio.com), adresse inconnue (page de la base du projet), projet absent (lien caché)', liens[1:3] == [['https://console.firebase.google.com/project/garage-x/database/garage-x-default-rtdb/rules', True],
              ['https://console.firebase.google.com/project/garage-x/database', True]] and liens[3][1] is False and attributs[2] == 'https://console.firebase.google.com/project/essai/database', str(liens[1:]) + str(attributs))

    print('3. Les règles en ligne sont celles d\'avant la version 2.1 (elles n\'ont pas encore été publiées)')
    poser_regles(ANCIENNES)
    a2 = poste(nav, 'patron (nouvelle visite)', 'patron@essai.dz'); pa2 = a2.page
    k2 = poste(nav, 'caissier (nouvelle visite)', 'caisse@essai.dz'); pk2 = k2.page
    g2 = poste(nav, 'gérant (nouvelle visite)', 'gerant@essai.dz')
    pa2.wait_for_timeout(300)
    S.verifie('à la connexion, l\'application voit que les règles en ligne sont plus anciennes', [etat(x) for x in (a2, k2, g2)] == ['anciennes'] * 3, str([etat(x) for x in (a2, k2, g2)]))
    texte_bandeau = pa2.inner_text('#dash-regles').replace('\u00a0', ' ') if a2.js(BANDEAU) else ''
    S.verifie('accueil de l\'administrateur : un avertissement explique quoi faire ; le caissier et le gérant ne le voient pas (ils n\'y peuvent rien)', a2.js(BANDEAU) and 'RÈGLES DE LA BASE' in texte_bandeau.upper() and 'caissier' in texte_bandeau
              and not k2.js(BANDEAU) and not g2.js(BANDEAU), texte_bandeau)
    pa2.click('#dash-regles button'); pa2.wait_for_timeout(500)
    carte = a2.js(CARTE)
    S.verifie('« Voir comment faire » ouvre Paramètres > Utilisateurs : « À METTRE À JOUR » en rouge, les quatre étapes affichées', a2.js("document.querySelector('.page.active').id") == 'page-parametres' and carte[:3] == ['À METTRE À JOUR', 'badge badge-red', True]
              and 'refuse au caissier le règlement d\'un fournisseur' in carte[3] and pa2.locator('#regles-etapes li').count() == 4 and a2.js("(function(){ var r=document.getElementById('carte-regles').getBoundingClientRect(); return r.top>=0&&r.top<innerHeight; })()"), str(carte))
    avant = len(docs('operationsCaisse')); k2.vider()
    k2.js("(id)=>{ var b=document.querySelector('#dash-dettes button[onclick=\"ouvrirReglement('+id+')\"]'); b.click(); b.click(); }", ids['br2']); pk2.wait_for_timeout(700)
    S.verifie('le caissier fait un double clic sur « Régler » : un seul message clair, la fenêtre ne s\'ouvre pas, rien n\'est écrit', alertes(k2) == [REFUS_ANCIEN] and not pk2.is_visible('#modal-reglement')
              and len(docs('operationsCaisse')) == avant and doc('bonsReception', 'BR-0002/26')['montantPaye'] == 0 and k2.js("MOTEUR.enAttente()") == 0, str(k2.dialogues))
    k2.vider(); pk2.click('#dash-raccourcis button[data-vers="dettes"]'); pk2.wait_for_timeout(200); pk2.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); pk2.wait_for_timeout(700)
    S.verifie('même réponse depuis « Régler un fournisseur » puis la liste des dettes, et depuis le Journal BR', alertes(k2) == [REFUS_ANCIEN] and not pk2.is_visible('#modal-reglement') and (k2.vider() or True)
              and (pk2.click('#br-tab-journal') or True) and (pk2.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']) or True) and (pk2.wait_for_timeout(700) or True) and alertes(k2) == [REFUS_ANCIEN] and not pk2.is_visible('#modal-reglement'), str(k2.dialogues))
    # connexion coupée au moment du clic : la relecture des règles ne répond pas
    k2.js("()=>{ window.__sonde=MOTEUR.sonderRegles; MOTEUR.sonderRegles=function(suite){ window.__tard=suite; }; }")
    k2.vider(); pk2.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); pk2.wait_for_timeout(1500); tot = alertes(k2)[:]
    pk2.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); pk2.wait_for_timeout(3200); apres = alertes(k2)[:]
    k2.js("()=>{ window.__tard('ajour'); }"); pk2.wait_for_timeout(300)
    S.verifie('si la relecture des règles ne répond pas (connexion coupée) : rien pendant l\'attente, puis au bout de 4 secondes le même message, une seule fois ; une réponse arrivée après coup n\'ouvre rien', tot == [] and apres == [REFUS_ANCIEN]
              and alertes(k2) == [REFUS_ANCIEN] and not pk2.is_visible('#modal-reglement'), str(tot) + str(k2.dialogues))
    k2.js("()=>{ MOTEUR.sonderRegles=window.__sonde; }")
    k2.vider(); k2.js("raccourci('bl-a-regler')"); pk2.wait_for_timeout(200); pk2.click('#bl-list button[onclick="ouvrirReglementBL(%d)"]' % ids['bl2']); pk2.wait_for_timeout(200)
    pk2.select_option('#regl-bl-mode', 'ESPECES'); pk2.select_option('#regl-bl-compte', str(ids['cpt'])); pk2.press('#regl-bl-montant', 'Enter'); k2.repos(400)
    k2.aller('dashboard'); pk2.wait_for_timeout(150); pk2.click('#dash-factures button[onclick="ouvrirReglementClient(%d)"]' % ids['fac1']); pk2.wait_for_timeout(200)
    pk2.select_option('#reg-cli-mode', 'ESPECES'); pk2.select_option('#reg-cli-compte', str(ids['cpt'])); pk2.fill('#reg-cli-montant', '10000'); pk2.click('button[onclick="enregistrerReglementClient()"]'); k2.repos(400)
    S.verifie('le reste de son travail continue avec les anciennes règles : il encaisse un bon de livraison (7 200) et une facture (10 000)', doc('bonsLivraison', 'BL-0002/26')['statut'] == 'regle' and doc('factures', 'FAC-0001/26')['montantPaye'] == 10000
              and len(docs('operationsCaisse')) == avant + 2 and pas_de_refus(k2), str(k2.dialogues))
    # si une écriture part quand même (page restée ouverte, autre poste…), le refus du serveur dit pourquoi
    k2.vider(); k2.js("(id)=>{ bonsReception.filter(function(b){return b.id===id;})[0].montantPaye=123; sauvegarder(); }", ids['br3']); pk2.wait_for_timeout(900)
    refus = alertes(k2)
    S.verifie('une écriture refusée par le serveur : le message dit que les règles de la base ne sont pas à jour, la modification est annulée à l\'écran', len(refus) == 1 and 'REFUSÉ PAR LE SERVEUR' in refus[0]
              and 'LES RÈGLES DE LA BASE NE SONT PAS À JOUR POUR CETTE VERSION : L\'ADMINISTRATEUR DOIT LES PUBLIER (PARAMÈTRES > UTILISATEURS).' in refus[0]
              and k2.js("(id)=>bonsReception.filter(function(b){return b.id===id;})[0].montantPaye", ids['br3']) == 0 and doc('bonsReception', 'BR-0003/26')['montantPaye'] == 0, str(refus))
    g2.aller('br'); g2.page.click('#br-tab-dettes'); g2.page.wait_for_timeout(150); g2.vider(); g2.page.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % ids['br1']); g2.page.wait_for_timeout(200)
    g2.page.select_option('#reg-mode', 'ESPECES'); g2.page.select_option('#reg-compte', str(ids['cpt'])); g2.page.fill('#reg-montant', '4000'); g2.reponses = [True]; g2.page.click('button[onclick="enregistrerReglement()"]'); g2.repos(400)
    S.verifie('le gérant, lui, règle un fournisseur comme avant (4 000) : les anciennes règles le lui permettaient déjà', doc('bonsReception', 'BR-0001/26')['montantPaye'] == 4000 and pas_de_refus(g2), str(g2.dialogues))

    print('4. L\'administrateur publie les nouvelles règles : tout suit, sans recharger la page')
    poser_regles(REGLES)
    a2.js(REVENIR); pa2.wait_for_timeout(500)
    carte = a2.js(CARTE)
    S.verifie('de retour sur l\'onglet de Logis Pro après la console : la carte passe toute seule à « À JOUR », les étapes disparaissent', carte[:3] == ['À JOUR', 'badge badge-green', False] and etat(a2) == 'ajour', str(carte))
    a2.aller('dashboard'); pa2.wait_for_timeout(150)
    S.verifie('l\'avertissement de l\'accueil a disparu', not a2.js(BANDEAU))
    k2.vider(); pk2.click('#dash-dettes button[onclick="ouvrirReglement(%d)"]' % ids['br2']); pk2.wait_for_selector('#modal-reglement', state='visible', timeout=5000)
    S.verifie('le caissier, sans avoir rechargé sa page : dès son premier clic sur « Régler », la fenêtre s\'ouvre (l\'application a relu l\'état des règles)', alertes(k2) == [] and etat(k2) == 'ajour', str(k2.dialogues))
    avant = len(docs('operationsCaisse'))
    pk2.select_option('#reg-mode', 'ESPECES'); pk2.select_option('#reg-compte', str(ids['cpt'])); pk2.fill('#reg-montant', '6500'); k2.reponses = [True]; pk2.click('button[onclick="enregistrerReglement()"]'); k2.repos(400)
    op = [o for o in docs('operationsCaisse') if o.get('docId') == ids['br2']]
    S.verifie('il règle 6 500 au fournisseur : le bon et la dépense de caisse sont enregistrés', doc('bonsReception', 'BR-0002/26')['montantPaye'] == 6500 and len(docs('operationsCaisse')) == avant + 1 and len(op) == 1 and op[0]['type'] == 'decaissement' and op[0]['montant'] == 6500
              and pas_de_refus(k2), str(k2.dialogues) + str(op))
    poser_regles(ANCIENNES); a2.aller('parametres'); a2.js("showParTab('utilisateurs')"); pa2.wait_for_timeout(500); c1 = a2.js(CARTE)[0]
    poser_regles(REGLES); pa2.click('#regles-verifier'); pa2.wait_for_timeout(500); c2 = a2.js(CARTE)[0]
    S.verifie('la carte relit l\'état en ligne à chaque ouverture de l\'onglet « Utilisateurs » et au bouton « Vérifier »', [c1, c2] == ['À METTRE À JOUR', 'À JOUR'], str([c1, c2]))

    print('5. Le magasinier ne règle plus, quelles que soient les règles en ligne')
    for nom, regles in (('nouvelles', REGLES), ('anciennes', ANCIENNES)):
        poser_regles(regles); m.vider(); avant = len(docs('operationsCaisse'))
        m.aller('br'); pm.click('#br-tab-dettes'); pm.wait_for_timeout(150); boutons = pm.locator('#page-br button[onclick^="ouvrirReglement("]').count()
        m.js("ouvrirReglement(%d)" % ids['br3']); pm.wait_for_timeout(200)
        S.verifie('règles %s : aucun bouton « Régler », l\'appel direct est refusé par l\'application, rien n\'est écrit' % nom, boutons == 0 and alertes(m) == ['VOTRE RÔLE NE PERMET PAS DE RÉGLER UN FOURNISSEUR.']
                  and not pm.is_visible('#modal-reglement') and len(docs('operationsCaisse')) == avant, str(boutons) + str(m.dialogues))
    poser_regles(REGLES)
    S.verifie('avec les nouvelles règles, la base refuse au magasinier toute écriture de caisse, même hors de l\'application', not refuse(m, [('logispro/operationsCaisse/k999001', json.dumps({'id': 999001, 'type': 'decaissement', 'montant': 1})),
              ('logispro/operationsCaisse/k%d' % op[0]['id'], json.dumps(dict(op[0], montant=1)))]))

    print('6. Règles sans protection par rôle')
    poser_regles(OUVERTES); pa2.click('#regles-verifier'); pa2.wait_for_timeout(500)
    carte = a2.js(CARTE)
    S.verifie('« Vérifier » le dit : « SANS PROTECTION » en orange, les étapes de publication reviennent', carte[:3] == ['SANS PROTECTION', 'badge badge-orange', True] and 'seuls les menus limitent les rôles' in carte[3] and etat(a2) == 'ouvertes', str(carte))
    poser_regles(REGLES); pa2.click('#regles-verifier'); pa2.wait_for_timeout(500)
    S.verifie('règles publiées : retour à « À JOUR »', a2.js(CARTE)[:3] == ['À JOUR', 'badge badge-green', False])

    print('7. Sur téléphone')
    pa2.set_viewport_size({'width': 400, 'height': 800}); pa2.wait_for_timeout(300)
    LARGEUR = "()=>[document.documentElement.scrollWidth<=window.innerWidth+1].concat(['carte-roles','carte-regles'].map(function(id){ var r=document.getElementById(id).getBoundingClientRect(); return r.left>=0&&r.right<=window.innerWidth+1; }))"
    BOUTONS_VUS = "()=>[].map.call(document.querySelectorAll('#carte-regles .btn'),function(b){ var r=b.getBoundingClientRect(); return r.width>0&&r.left>=0&&r.right<=window.innerWidth+1; })"
    poser_regles(ANCIENNES); pa2.click('#regles-verifier'); pa2.wait_for_timeout(500)
    S.verifie('Paramètres > Utilisateurs à 400 points : les deux cartes tiennent dans l\'écran, les trois boutons sont entiers, les étapes sont lisibles', a2.js(LARGEUR) == [True, True, True] and a2.js(BOUTONS_VUS) == [True, True, True]
              and pa2.locator('#regles-etapes li').count() == 4, str(a2.js(LARGEUR)) + str(a2.js(BOUTONS_VUS)))
    a2.js("document.querySelector('.nav-btn[data-page=\"dashboard\"]').click()"); pa2.wait_for_timeout(300)
    S.verifie('accueil à 400 points : l\'avertissement tient dans l\'écran, son bouton aussi', a2.js(BANDEAU) and a2.js("(function(){ var r=document.getElementById('dash-regles').getBoundingClientRect(), b=document.querySelector('#dash-regles button').getBoundingClientRect(); return r.left>=0&&r.right<=innerWidth+1&&b.left>=0&&b.right<=innerWidth+1&&document.documentElement.scrollWidth<=innerWidth+1; })()"))
    poser_regles(REGLES)

    print('8. Rien de cassé')
    for nom, x in (('patron', a), ('gérant', g), ('caissier', k), ('magasinier', m), ('commercial', c), ('patron 2', a2), ('caissier 2', k2), ('gérant 2', g2)):
        x.erreurs[:] = [e for e in x.erreurs if 'enregistrement ignoré' not in e and 'enregistrement illisible' not in e]
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les huit postes', not any(x.erreurs for x in (a, g, k, m, c, a2, k2, g2)))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
