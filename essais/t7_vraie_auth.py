# Essai 7 : la vraie bibliothèque de connexion de Firebase (les serveurs de Google sont simulés), avec les règles « auth != null ».
import sys, json, time, base64
from outils import *
S = Suite()
REGLES = {'rules': {'.read': 'auth != null', '.write': 'auth != null'}}
base_vide(); http('/__regles', json.dumps(REGLES))
COMPTES = {'riad@essai.dz': ('uidRiad', 'motdepasse1'), 'karim@essai.dz': ('uidKarim', 'motdepasse2')}
appels = []

def b64(o): return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
def jeton(uid, email):
    t = int(time.time())
    return b64({'alg': 'RS256', 'typ': 'JWT'}) + '.' + b64({'iss': 'https://securetoken.google.com/essai', 'aud': 'essai', 'auth_time': t, 'user_id': uid, 'sub': uid, 'iat': t, 'exp': t + 3600, 'email': email, 'email_verified': False, 'firebase': {'identities': {'email': [email]}, 'sign_in_provider': 'password'}}) + '.signature'

class Reseau:
    coupe = False
def google(route):
    req = route.request; url = req.url
    appels.append(url.split('?')[0].split('/')[-1])
    if Reseau.coupe: return route.abort()
    corps = json.loads(req.post_data or '{}')
    def rep(code, o): route.fulfill(status=code, content_type='application/json', body=json.dumps(o))
    if 'accounts:signInWithPassword' in url:
        c = COMPTES.get(corps.get('email', '').lower())
        if not c or c[1] != corps.get('password'): return rep(400, {'error': {'code': 400, 'message': 'INVALID_LOGIN_CREDENTIALS', 'errors': [{'message': 'INVALID_LOGIN_CREDENTIALS', 'domain': 'global', 'reason': 'invalid'}]}})
        return rep(200, {'kind': 'identitytoolkit#VerifyPasswordResponse', 'localId': c[0], 'email': corps['email'].lower(), 'displayName': '', 'idToken': jeton(c[0], corps['email'].lower()), 'registered': True, 'refreshToken': 'rafraichir-' + c[0], 'expiresIn': '3600'})
    if 'accounts:lookup' in url:
        charge = json.loads(base64.urlsafe_b64decode(corps['idToken'].split('.')[1] + '=='))
        return rep(200, {'kind': 'identitytoolkit#GetAccountInfoResponse', 'users': [{'localId': charge['user_id'], 'email': charge['email'], 'emailVerified': False, 'passwordHash': 'x', 'passwordUpdatedAt': 1, 'providerUserInfo': [{'providerId': 'password', 'federatedId': charge['email'], 'email': charge['email'], 'rawId': charge['email']}], 'validSince': '1', 'lastLoginAt': str(int(time.time() * 1000)), 'createdAt': '1'}]})
    if 'accounts:sendOobCode' in url: return rep(200, {'kind': 'identitytoolkit#GetOobConfirmationCodeResponse', 'email': corps.get('email')})
    if 'securetoken.googleapis.com' in url: return rep(200, {'access_token': jeton('uidRiad', 'riad@essai.dz'), 'expires_in': '3600', 'token_type': 'Bearer', 'refresh_token': 'rafraichir-uidRiad', 'id_token': jeton('uidRiad', 'riad@essai.dz'), 'user_id': 'uidRiad', 'project_id': 'essai'})
    return rep(404, {'error': {'message': 'NON SIMULÉ ' + url}})

def poste(nav, nom):
    x = Poste(nav, nom); p = x.page
    p.unroute('**/firebasejs/**/firebase-auth-compat.js')
    p.route('**/firebasejs/**/firebase-auth-compat.js', lambda r: r.fulfill(path='node_modules/firebase/firebase-auth-compat.js', content_type='application/javascript'))
    x.ctx.route('**/identitytoolkit.googleapis.com/**', google); x.ctx.route('**/securetoken.googleapis.com/**', google)
    x.ctx.route('**/apis.google.com/**', lambda r: r.abort()); x.ctx.route('**/essai.firebaseapp.com/**', lambda r: r.abort())
    return x

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = poste(nav, 'A').ouvrir(); p = a.page
    p.wait_for_selector('#login-user', state='visible', timeout=15000)
    S.verifie('la vraie bibliothèque de connexion démarre : écran de connexion affiché', p.is_visible('#login-btn') and a.js("typeof firebase.auth().signInWithEmailAndPassword") == 'function' and a.js("firebase.SDK_VERSION") == '10.12.2', str(a.erreurs))
    S.verifie('sans connexion, la base refuse toute lecture (règles auth != null)', a.js("new Promise(function(ok){firebase.database().ref('logispro/meta').once('value').then(function(){ok('lu')},function(e){ok(e.code||String(e))})})").upper().find('PERMISSION_DENIED') > -1)
    a.connexion('riad@essai.dz', 'mauvais', attendre=False); p.wait_for_timeout(900)
    S.verifie('mauvais mot de passe : message en français', p.inner_text('#login-error') == 'Adresse ou mot de passe incorrect.', p.inner_text('#login-error'))
    Reseau.coupe = True; a.connexion('riad@essai.dz', 'motdepasse1', attendre=False); p.wait_for_timeout(900); Reseau.coupe = False
    S.verifie('internet coupé pendant la connexion : message clair', p.inner_text('#login-error') == 'Pas de connexion internet.', p.inner_text('#login-error'))
    a.erreurs.clear()          # les deux refus ci-dessus sont voulus (le navigateur les note dans sa console)
    p.fill('#login-user', 'riad@essai.dz'); p.click('text=Mot de passe oublié'); p.wait_for_timeout(700)
    S.verifie('mot de passe oublié : la demande part et le message s\'affiche', 'sendOobCode' in ' '.join(appels) and 'riad@essai.dz' in p.inner_text('#login-etat'), p.inner_text('#login-etat') + str(appels))
    a.connexion('riad@essai.dz', 'motdepasse1'); a.repos(500)
    b = base()['logispro']
    S.verifie('connexion réussie : l\'application s\'ouvre et écrit dans la base protégée', p.is_visible('#page-dashboard') and b['utilisateurs']['uidRiad']['role'] == 'admin' and b['utilisateurs']['uidRiad']['login'] == 'riad@essai.dz' and len(b['categories']) == 6, json.dumps(b.get('utilisateurs')))
    S.verifie('indicateur en ligne', 'EN LIGNE' in p.inner_text('#etat-ligne'))
    a.aller('donnees'); a.js("showDTab('clients')"); fiche(p, 'cli'); p.fill('#cli-nom', 'CLIENT AVEC VRAIE CONNEXION'); p.click('button[onclick="saveClient()"]'); a.repos(300)
    S.verifie('enregistrement accepté avec le jeton de connexion', len(base()['logispro'].get('clients', {})) == 1)
    p.reload(); p.wait_for_selector('#login-overlay', state='hidden', timeout=15000); a.repos(300)
    S.verifie('rechargement de la page : la session est gardée, pas besoin de se reconnecter', a.js("sessionUser.login") == 'riad@essai.dz' and a.js("clients.length") == 1)
    # second compte sur un autre poste
    c = poste(nav, 'C').ouvrir().connexion('karim@essai.dz', 'motdepasse2'); c.repos(400)
    S.verifie('second compte : lecture seule, et il voit les données', c.js("sessionUser.role") == 'lecture' and c.js("clients.length") == 1)
    a.vider(); a.reponses = [True]; p.click('text=Déconnexion'); p.wait_for_selector('#login-user', state='visible', timeout=10000); p.wait_for_timeout(500)
    S.verifie('déconnexion propre : écran de connexion, aucun message d\'erreur', p.is_visible('#login-btn') and all(t != 'alert' for t, _ in a.dialogues) and not a.erreurs, str(a.dialogues) + str(a.erreurs))
    lu = a.js("new Promise(function(ok){firebase.database().ref('logispro/meta').once('value').then(function(s){ok('lu '+JSON.stringify(s.val())+' utilisateur='+JSON.stringify(firebase.auth().currentUser&&firebase.auth().currentUser.email))},function(e){ok(e.code||String(e))})})")
    # (le serveur d'essai garde les droits du dernier écrivain : le refus après déconnexion ne peut pas être vérifié ici, seulement l'absence d'utilisateur)
    S.verifie('après déconnexion, plus aucun utilisateur ni donnée dans la page', 'utilisateur=null' in lu and a.js("clients.length+utilisateurs.length") == 0, lu)
    S.verifie('aucune erreur de script', not a.erreurs and not c.erreurs, ' / '.join((a.erreurs + c.erreurs)[:5]))
    print('   appels simulés vers Google :', sorted(set(appels)))
    nav.close()
http('/__regles', json.dumps({'rules': {'.read': True, '.write': True}}))
sys.exit(0 if S.bilan() else 1)
