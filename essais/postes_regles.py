# Postes d'essai avec la vraie bibliothèque de connexion de Firebase (les serveurs de Google sont simulés) et les vraies
# règles de la base : commun aux essais t11 (rôles) et t19 (qui règle quoi, état des règles en ligne).
import sys, json, time, base64, os, urllib.parse
from outils import *
ICI = os.path.dirname(os.path.abspath(__file__))
CHEMIN = [c for c in (os.path.join(ICI, '..', 'site', 'regles-base.json'), os.path.join(ICI, '..', 'regles-base.json')) if os.path.exists(c)][0]
REGLES = json.load(open(CHEMIN, encoding='utf-8'))
ANCIENNES = json.load(open(os.path.join(ICI, 'regles-avant-2.1.json'), encoding='utf-8'))      # règles publiées avant la version 2.1
OUVERTES = {'rules': {'.read': 'auth != null', '.write': 'auth != null'}}                          # règles sans protection par rôle
SANS_REGLES = {'rules': {'.read': True, '.write': True}}                                           # état du serveur d'essai pour les autres essais
def poser_regles(regles): http('/__regles', json.dumps(regles))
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

