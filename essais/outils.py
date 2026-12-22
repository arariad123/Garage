# Outils communs des essais : navigateur, routes vers les fichiers locaux, dialogues, remise à zéro de la base.
import json, urllib.request, time
from playwright.sync_api import sync_playwright

PAGE = 'http://127.0.0.1:8765/index.html'
CONFIG = "window.CONFIG_GARAGE={apiKey:'essai',authDomain:'essai',databaseURL:'ws://127.0.0.1:5555/?ns=essai',projectId:'essai',appId:'essai'};"

def http(chemin, corps=None):
    req = urllib.request.Request('http://127.0.0.1:8765' + chemin, data=(corps.encode() if corps is not None else None), method='POST' if corps is not None else 'GET')
    return urllib.request.urlopen(req, timeout=20).read().decode()

def base():
    return json.loads(http('/__base'))

def base_vide(contenu=None):
    http('/__coupe'); time.sleep(0.3)
    http('/__relance', json.dumps(contenu or {})); time.sleep(0.5)

class Poste:
    """Un poste = un onglet dans son propre contexte (sa propre session)."""
    def __init__(self, nav, nom='poste', mobile=False):
        self.nom = nom
        self.ctx = nav.new_context(viewport={'width': 400, 'height': 800} if mobile else {'width': 1366, 'height': 800})
        self.page = self.ctx.new_page()
        self.dialogues = []          # (type, message)
        self.reponses = []           # réponses prévues aux prochains confirm/prompt : True/False ou texte
        self.erreurs = []
        p = self.page
        p.route('**/firebasejs/**/firebase-app-compat.js', lambda r: r.fulfill(path='node_modules/firebase/firebase-app-compat.js', content_type='application/javascript'))
        p.route('**/firebasejs/**/firebase-database-compat.js', lambda r: r.fulfill(path='node_modules/firebase/firebase-database-compat.js', content_type='application/javascript'))
        p.route('**/firebasejs/**/firebase-auth-compat.js', lambda r: r.fulfill(path='faux_auth.js', content_type='application/javascript'))
        p.route('**/config.js', lambda r: r.fulfill(body=CONFIG, content_type='application/javascript'))
        p.route('**/cdnjs.cloudflare.com/**', lambda r: r.abort())
        self.fenetres = []           # texte des fenêtres d'impression ouvertes
        self.ctx.on('page', self._fenetre)
        p.on('dialog', self._dialogue)
        p.on('pageerror', lambda e: self.erreurs.append('pageerror: ' + str(e)))
        p.on('console', lambda m: self.erreurs.append('console: ' + m.text) if m.type == 'error' and 'favicon' not in m.text and 'ERR_FAILED' not in m.text and 'WebSocket connection to' not in m.text and 'enregistrement refusé' not in m.text and 'numérotation ' not in m.text else None)

    def _dialogue(self, d):
        self.dialogues.append((d.type, d.message))
        if d.type == 'alert':
            d.accept(); return
        rep = self.reponses.pop(0) if self.reponses else True
        if d.type == 'prompt':
            if rep is False: d.dismiss()
            else: d.accept(rep if isinstance(rep, str) else (d.default_value or ''))
        else:
            d.accept() if rep else d.dismiss()

    def _fenetre(self, w):
        if w is self.page: return
        try:
            w.wait_for_timeout(250); self.fenetres.append(w.inner_text('body')); w.close()
        except Exception as e:
            self.fenetres.append('ERREUR ' + str(e))

    def ouvrir(self):
        self.page.goto(PAGE); return self

    def connexion(self, email, mdp, attendre=True):
        p = self.page
        p.wait_for_selector('#login-user', state='visible', timeout=10000)
        p.fill('#login-user', email); p.fill('#login-pass', mdp); p.click('#login-btn')
        if attendre:
            p.wait_for_selector('#login-overlay', state='hidden', timeout=15000)
        return self

    def aller(self, page_nom):
        self.page.click('.nav-btn[data-page="%s"]' % page_nom); self.page.wait_for_timeout(120)

    def js(self, code, arg=None):
        return self.page.evaluate(code, arg) if arg is not None else self.page.evaluate(code)

    def repos(self, ms=400):
        """Attend que tout soit envoyé en ligne."""
        self.page.wait_for_function('MOTEUR.enAttente()===0', timeout=10000)
        self.page.wait_for_timeout(ms)

    def dernier(self, n=1):
        return [m for _, m in self.dialogues[-n:]]

    def vider(self):
        d = self.dialogues[:]; self.dialogues.clear(); return d

def fiche(page, prefixe):
    """Ouvre la fenêtre de saisie d'une fiche des données de base comme le fait l'utilisateur :
    par le bouton « Nouveau … », sauf si elle est déjà ouverte (modification en cours, saisie refusée…)."""
    if not page.is_visible('#fiche-' + prefixe):
        page.click('#' + prefixe + '-nouveau')
    page.wait_for_selector('#fiche-' + prefixe, state='visible', timeout=5000)

def choix(page, champ, valeur=None, texte=None):
    """Choisit une ligne dans un champ à saisie (celui qui remplace une liste déroulante), comme l'utilisateur :
    on tape un texte si l'on veut, puis on clique la ligne (la première, ou celle dont la valeur est donnée)."""
    if texte is not None: page.fill('#%s-txt' % champ, texte)
    page.click('#%s-liste .choix-item' % champ + ('[data-v="%s"]' % valeur if valeur is not None else '') + ' >> nth=0')

class Suite:
    def __init__(self): self.ok = 0; self.ko = []
    def verifie(self, nom, cond, detail=''):
        if cond: self.ok += 1; print('  ok  ', nom)
        else: self.ko.append(nom); print('  ÉCHEC', nom, '|', detail)
    def bilan(self):
        print('\n%d contrôles réussis, %d échecs' % (self.ok, len(self.ko)))
        for k in self.ko: print('   -', k)
        return not self.ko

def navigateur(pw):
    return pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--no-sandbox'])
