# Essai 20 : la feuille A4 des documents imprimés (version 2.2).
#  - bon de commande, bon de réception, bon de livraison, devis, facture, avoir : des lignes vides complètent le tableau,
#    les totaux, les signatures puis le pied de page sont en bas de la feuille ;
#  - documents longs : les lignes sont réparties sur plusieurs feuilles, chacune avec l'en-tête du tableau, le pied et son numéro ;
#  - ce que montre la fenêtre est ce qui s'imprime.
# Chaque document est imprimé en vrai PDF (Chrome), relu page par page avec pdfplumber.
import sys, json, re, os, tempfile
import pdfplumber
from outils import *
S = Suite()
base_vide()
DOSSIER = tempfile.mkdtemp(prefix='feuille_')
ENTREPRISE = {'nom': 'LOGISPRO', 'adresse': 'ZONE INDUSTRIELLE', 'wilaya': 'OUARGLA', 'tel1': '029 00 00 00', 'rc': '30/00-0000001B24', 'nif': '002430000000001', 'nis': '002430040000001', 'art': '30040000001', 'rib': 'CPA 004 00123 4000123456 78'}
SEMER = """()=>{ var d=today();
  var f={id:nouvelId(),nom:'EURL PIÈCES DU SUD',tel:'029 71 22 33',adresse:'ZONE D\\'ACTIVITÉ, OUARGLA',nif:'001930012345678',rc:'30/00-0098765B19',nis:'001930010012345',art:'30011234567'}; fournisseurs.push(f);
  var c={id:nouvelId(),nom:'TRANSPORT BENALI',adresse:'CITÉ 400 LOGEMENTS, HASSI MESSAOUD',rc:'30/00-0123456B20',nif:'002030012345611',nis:'002030010054321',art:'30057654321'}; clients.push(c);
  window.__f=f; window.__c=c;
  window.LIGNES=function(n,long){ var l=[]; for(var i=1;i<=n;i++) l.push({produitId:0,designation:(long&&i%3===0?'RÉVISION COMPLÈTE DU CIRCUIT DE FREINAGE AVEC REMPLACEMENT DES PLAQUETTES, DES DISQUES ET PURGE DU LIQUIDE, VÉHICULE UTILITAIRE, ARTICLE '+i:'ARTICLE '+i),refFab:'W712',marque:'MANN',categorieId:1,categorieNom:'Pièces',uniteId:1,uniteAbr:'pce',qte:1,pu:1500,remise:0,total:1500,impactStock:false}); return l; };
  window.BL=function(n,long,plus){ var b={id:nouvelId(),numero:'BL-'+('000'+(bonsLivraison.length+1)).slice(-4)+'/26',date:d,clientId:c.id,clientNom:c.nom,vehiculeId:null,vehiculeInfo:'',tva:19,avecTva:false,notes:'',lignes:LIGNES(n,long),totalHT:1500*n,totalTVA:0,totalTTC:1500*n,statut:'valide',montantPaye:0,paiements:[]};
    if(plus){ b.vehiculeInfo='TOYOTA HILUX — 01234-116-30'; b.notes='GARANTIE 3 MOIS SUR LA MAIN-D\\'ŒUVRE.'; } bonsLivraison.push(b); return b.id; };
  bonsCommande.push({id:nouvelId(),numero:'BC-0001/26',date:d,fournisseurId:f.id,fournisseurNom:f.nom,lignes:LIGNES(1),totalHT:1500,totalTVA:0,totalTTC:1500,avecTva:false,tva:19,statut:'valide',notes:''});
  bonsReception.push({id:nouvelId(),numero:'BR-0001/26',date:d,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'BC-0001/26',tva:19,avecTva:true,notes:'',lignes:LIGNES(1),totalHT:1500,totalTVA:285,totalTTC:1785,statut:'valide',montantPaye:0});
  bonsReception.push({id:nouvelId(),numero:'BR-0002/26',date:d,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:false,notes:'',lignes:LIGNES(95),totalHT:142500,totalTVA:0,totalTTC:142500,statut:'valide',montantPaye:0});
  devis.push({id:nouvelId(),numero:'DEV-0001/26',date:d,dateExpiration:d,clientId:c.id,clientNom:c.nom,lignes:LIGNES(1),totalHT:1500,totalTVA:0,totalTTC:1500,avecTva:false,tva:19,statut:'en_cours',notes:''});
  factures.push({id:nouvelId(),numero:'FAC-0001/26',date:d,clientId:c.id,clientNom:c.nom,blsIds:[],tva:19,avecTva:true,avecRG:false,pctRG:0,montantRG:0,notes:'PAIEMENT À RÉCEPTION.',lignes:LIGNES(1),totalHT:1500,totalTVA:285,totalTTC:1785,netAPayer:1785,especes:true,timbre:18,statut:'emise',montantPaye:0,paiements:[]});
  BL(1);
  avoirs.push({id:nouvelId(),numero:'AV-0001/26',date:d,clientId:c.id,clientNom:c.nom,facOrigineId:0,facOrigineNum:'FAC-0001/26',lignes:[{designation:'ARTICLE 1',qte:-1,pu:1500,total:-1500}],totalHT:-1500,totalTVA:-285,totalTTC:-1785,avecTva:true,tva:19,statut:'valide',motif:'ERREUR'});
  sauvegarder(); }"""
ETAT = """(function(){ var r=document.documentElement, F=[].slice.call(document.querySelectorAll('.feuille'));
  function mm(px){ return Math.round(px/96*25.4*10)/10; }
  return {pages:r.getAttribute('data-pages'), vides:parseInt(r.getAttribute('data-vides')||'-1'), pagine:/\\bpagine\\b/.test(r.className), feuilles:F.length,
    reelles:F.map(function(f){ return f.querySelectorAll('table.lignes tbody tr:not(.vide)').length; }),
    entetes:F.map(function(f){ return f.querySelectorAll('table.lignes thead tr').length; }),
    barre:document.querySelectorAll('.barre-impression button').length, boutons:document.querySelectorAll('.feuille button').length,
    largeur:F.length?mm(F[0].getBoundingClientRect().width):0, hauteur:F.length?mm(F[0].getBoundingClientRect().height):0,
    /* sur chaque feuille : le bas de la dernière ligne et le haut de ce qui vient dessous (totaux, ou pied), en points */
    marges:F.map(function(f){ var t=f.querySelector('table.lignes'), b=f.querySelector('.bas'), p=f.querySelector('.pied-page'), y=t.getBoundingClientRect().bottom;
      return [b?Math.round(b.getBoundingClientRect().top-y):null, p?Math.round(p.getBoundingClientRect().top-(b?b.getBoundingClientRect().bottom:y)):null]; }),
    /* à l'écran, depuis le bord du papier (mm) : haut des signatures et bas du pied de la dernière feuille */
    ecran:(function(){ var f=F[F.length-1], y0=f.getBoundingClientRect().top, s=f.querySelector('.sign'), p=f.querySelector('.pied-page'), t=f.querySelector('.tot');
      var lib=s?s.querySelector('.sb'):null, r=null; if(lib){ r=document.createRange(); r.selectNodeContents(lib); r=r.getBoundingClientRect(); }
      return {tot:t?mm(t.getBoundingClientRect().top-y0):null, sign:r?mm(r.top-y0):null, pied:p?mm(p.getBoundingClientRect().bottom-y0):null}; })() }; })()"""

def lire(chemin):
    """Pages du PDF : mots avec leur hauteur en mm depuis le haut du papier."""
    pages = []
    with pdfplumber.open(chemin) as pdf:
        for pg in pdf.pages:
            k = 297.0 / float(pg.height)
            mots = [{'t': w['text'], 'haut': round(float(w['top']) * k, 1), 'bas': round(float(w['bottom']) * k, 1), 'x': round(float(w['x0']) * 210.0 / float(pg.width), 1)} for w in pg.extract_words()]
            pages.append({'mots': mots, 'texte': pg.extract_text() or '', 'format': (round(float(pg.width) * 25.4 / 72), round(float(pg.height) * 25.4 / 72))})
    return pages
def y(page, debut, bas=False, dernier=True):
    m = [w for w in page['mots'] if w['t'].startswith(debut)]
    if not m: return None
    return (m[-1] if dernier else m[0])['bas' if bas else 'haut']
def articles(page): return [int(x) for x in re.findall(r'ARTICLE (\d+)', page['texte'])]

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.aller('parametres')
    for c, v in ENTREPRISE.items(): p.fill('#ent-' + c, v)
    p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    a.js(SEMER); a.repos(600)
    a.ctx.remove_listener('page', a._fenetre)
    erreurs_fenetres = []
    def imprime(appel, nom, ecran=None, avant=None):
        """Ouvre la fenêtre d'impression, relève son état, l'imprime en PDF comme le fait Chrome (taille et marges de la page)."""
        with a.ctx.expect_page() as nv: a.js(appel)
        w = nv.value
        w.on('pageerror', lambda e: erreurs_fenetres.append(nom + ' : ' + str(e)))
        w.on('console', lambda m: erreurs_fenetres.append(nom + ' : ' + m.text) if m.type == 'error' else None)
        w.wait_for_function("/\\bpagine\\b/.test(document.documentElement.className)", timeout=5000)
        etat = w.evaluate(ETAT); etat['lecture'] = w.inner_text('body')
        if avant: w.evaluate(avant)
        if ecran: w.set_viewport_size({'width': 1000, 'height': 1250}); w.wait_for_timeout(120); w.screenshot(path=ecran)
        chemin = os.path.join(DOSSIER, nom + '.pdf')
        w.pdf(path=chemin, prefer_css_page_size=True)
        w.emulate_media(media='print'); etat['impression'] = w.evaluate("[getComputedStyle(document.querySelector('.barre-impression')).display, getComputedStyle(document.querySelector('.feuille')).boxShadow]")
        w.close()
        return etat, lire(chemin)

    print('1. Une seule ligne saisie : la feuille est remplie, les totaux sont en bas')
    UN = [('bon de commande', "voirBC(bonsCommande[0].id)", 'Total', 'Signature', 'Cachet'), ('bon de réception', "voirBR(bonsReception[0].id)", 'TOTAL', 'Réceptionné', 'Livreur'),
          ('bon de livraison', "voirBL(bonsLivraison[0].id)", 'NET', 'Signature', 'Cachet'), ('devis', "voirDV(devis[0].id)", 'TOTAL', 'Signature', 'Cachet'),
          ('facture', "voirFAC(factures[0].id)", 'NET', 'Signature', 'Cachet'), ('avoir', "voirAvoir(avoirs[0].id)", 'MONTANT', 'Signature', 'Cachet')]
    releves = {}
    for nom, appel, mot_total, sig1, sig2 in UN:
        etat, pages = imprime(appel, nom.replace(' ', '_'))
        pg = pages[0]; ligne = y(pg, 'ARTICLE', bas=True); total = y(pg, mot_total); lettres = y(pg, 'DINARS') if nom != 'avoir' else total; s1 = y(pg, sig1); s2 = y(pg, sig2); rc = y(pg, 'RC', dernier=True); nis = y(pg, 'NIS', bas=True)
        dessous = max(w['bas'] for w in pg['mots'])
        releves[nom] = {'sign': s1, 'vides': etat['vides'], 'pied': nis, 'ecran': etat['ecran'], 'total': total}
        S.verifie('%s : une page A4, %d lignes vides sous la ligne saisie, puis dans l\'ordre les totaux, la somme en lettres, les signatures et le pied de page' % (nom, etat['vides']),
                  len(pages) == 1 and pg['format'] == (210, 297) and etat['pages'] == '1' and etat['feuilles'] == 1 and etat['reelles'] == [1] and etat['vides'] >= 5
                  and ligne < total <= lettres < s1 and abs(s1 - s2) < 0.5 and s1 < rc < nis and nis <= 287.2 and dessous <= nis + 0.3, str((etat['vides'], ligne, total, lettres, s1, s2, rc, nis, dessous)))
        S.verifie('%s : le bouton « Imprimer » est dans la barre de la fenêtre, pas sur la feuille ; à l\'impression la barre et l\'ombre disparaissent' % nom,
                  etat['barre'] == 1 and etat['boutons'] == 0 and etat['impression'] == ['none', 'none'] and 'Imprimer' not in pg['texte'] and 'IMPRIMER' not in pg['texte'], str(etat['impression']) + pg['texte'][-80:])
    signs = [r['sign'] for r in releves.values()]; pieds = [r['pied'] for r in releves.values()]
    S.verifie('sur les six documents, les signatures et le pied de page sont à la même hauteur (à 0,5 mm près) : bas de la feuille', max(signs) - min(signs) <= 0.5 and max(pieds) - min(pieds) <= 0.3 and min(signs) > 235 and min(pieds) > 280, str(signs) + str(pieds))
    S.verifie('les totaux sont dans le dernier tiers de la feuille (au-delà de 198 mm sur 297)', all(r['total'] > 198 for r in releves.values()), str({k: r['total'] for k, r in releves.items()}))
    ec = releves['bon de livraison']['ecran']
    S.verifie('ce que montre la fenêtre est ce qui s\'imprime : signatures et pied à la même hauteur sur l\'écran et sur le papier (à 1 mm près)', abs(ec['sign'] - releves['bon de livraison']['sign']) <= 1.2 and abs(ec['pied'] - releves['bon de livraison']['pied']) <= 1.0, str(ec) + str(releves['bon de livraison']))
    S.verifie('la place laissée sous « Signature » et « Cachet » avant le pied de page : au moins 2 cm', all(r['pied'] - 14 * 4 * 25.4 / 96 - r['sign'] >= 20 for r in releves.values()), str([(r['sign'], r['pied']) for r in releves.values()]))

    print('2. Plus de lignes : le nombre de lignes vides s\'adapte, la feuille reste pleine')
    etat5, pages5 = imprime("voirBL(BL(5,false,true))", 'bl5')
    S.verifie('bon de livraison de 5 lignes avec véhicule et notes : une page, %d lignes vides, signatures à la même hauteur' % etat5['vides'], len(pages5) == 1 and etat5['reelles'] == [5] and 3 <= etat5['vides'] < releves['bon de livraison']['vides']
              and abs(y(pages5[0], 'Signature') - releves['bon de livraison']['sign']) <= 0.5 and 'GARANTIE' in pages5[0]['texte'] and 'HILUX' in pages5[0]['texte'], str(etat5))
    # la plus grande feuille pleine : on cherche le nombre de lignes au-delà duquel il faut une deuxième feuille
    capacite = None
    for n in range(10, 24):
        etat, pages = imprime("voirBL(BL(%d))" % n, 'bl_cap')
        if len(pages) > 1: capacite = n - 1; etat_plus, pages_plus = etat, pages; break
        etat_max, pages_max = etat, pages
    S.verifie('un bon de livraison tient sur une feuille jusqu\'à %s lignes ; à cette taille il ne reste plus de ligne vide et rien n\'est coupé' % capacite, capacite is not None and capacite >= 13 and etat_max['vides'] == 0 and len(pages_max) == 1
              and articles(pages_max[0]) == list(range(1, capacite + 1)) and etat_max['marges'][0][0] >= 8 and y(pages_max[0], 'Signature') > 235, str(capacite) + str(etat_max))
    S.verifie('une ligne de plus : deux feuilles, les deux dernières lignes accompagnent les totaux sur la seconde', len(pages_plus) == 2 and etat_plus['reelles'] == [capacite - 1, 2]
              and articles(pages_plus[0]) == list(range(1, capacite)) and articles(pages_plus[1]) == [capacite, capacite + 1] and y(pages_plus[1], 'NET') > 198 and y(pages_plus[0], 'NET') is None, str(etat_plus))

    print('3. Documents longs : plusieurs feuilles')
    etat60, pages60 = imprime("voirBL(BL(60))", 'bl60', ecran='vue_feuilles_bl60.png')
    num = [(re.search(r'Page (\d+) / (\d+)', pg['texte']) or [None])[0] for pg in pages60]
    S.verifie('bon de livraison de 60 lignes : %d feuilles, les 60 lignes une fois chacune et dans l\'ordre' % len(pages60), len(pages60) == 3 == etat60['feuilles'] and sum([articles(pg) for pg in pages60], []) == list(range(1, 61)) and sum(etat60['reelles']) == 60, str(etat60['reelles']))
    S.verifie('chaque feuille : l\'en-tête du tableau, le pied de page en bas, « Page n / 3 » ; les feuilles 2 et 3 rappellent le numéro du bon', all('DÉSIGNATION' in pg['texte'] and y(pg, 'RC') > 268 and y(pg, 'NIS', bas=True) <= 287.2 for pg in pages60)
              and num == ['Page 1 / 3', 'Page 2 / 3', 'Page 3 / 3'] and etat60['entetes'] == [1, 1, 1] and ['suite' in pg['texte'] for pg in pages60] == [False, True, True] and 'CLIENT' in pages60[0]['texte'] and 'CLIENT' not in pages60[1]['texte'], str(num))
    S.verifie('les totaux et les signatures ne sont que sur la dernière feuille, en bas, sous %d lignes vides' % etat60['vides'], [y(pg, 'NET') is not None for pg in pages60] == [False, False, True] and y(pages60[2], 'NET') > 198
              and abs(y(pages60[2], 'Signature') - releves['bon de livraison']['sign']) <= 0.5 and etat60['vides'] >= 3, str(etat60['vides']))
    S.verifie('sur chaque feuille, la dernière ligne s\'arrête au-dessus du pied de page (rien dessous, rien de coupé)', all(max(w['bas'] for w in pg['mots'] if w['t'] == 'ARTICLE') < y(pg, 'RC') - 3 for pg in pages60)
              and all(m[1] is None or m[1] >= 10 for m in etat60['marges']), str(etat60['marges']))
    etat95, pages95 = imprime("voirBR(bonsReception[1].id)", 'br95')
    S.verifie('bon de réception de 95 lignes : %d feuilles, toutes les lignes, un pied par feuille, totaux en bas de la dernière' % len(pages95), len(pages95) == etat95['feuilles'] >= 4 and sum([articles(pg) for pg in pages95], []) == list(range(1, 96))
              and all(y(pg, 'RC') > 268 for pg in pages95) and y(pages95[-1], 'Réceptionné') > 235 and [('Page %d / %d' % (i + 1, len(pages95))) in pg['texte'] for i, pg in enumerate(pages95)] == [True] * len(pages95), str(etat95['reelles']))
    etatL, pagesL = imprime("voirBL(BL(30,true))", 'bl_long')
    hauteurs = [len([w for w in pg['mots'] if w['t'] == 'FREINAGE']) for pg in pagesL]
    S.verifie('désignations longues, sur plusieurs lignes de texte : aucune ligne du tableau n\'est coupée entre deux feuilles, toutes sont imprimées', sum([articles(pg) for pg in pagesL], []) == sorted(sum([articles(pg) for pg in pagesL], []))
              and sorted(set(sum([articles(pg) for pg in pagesL], []))) == list(range(1, 31)) and sum(hauteurs) == 10 and all(m[1] is None or m[1] >= 10 for m in etatL['marges'])
              and all(max(w['bas'] for w in pg['mots'] if w['t'] in ('ARTICLE', 'UTILITAIRE,')) < y(pg, 'RC') - 3 for pg in pagesL), str(etatL['reelles']) + str(hauteurs))

    ordre = etat60['lecture']
    S.verifie('dans la page, l\'ordre de lecture est celui du papier : lignes, totaux, signatures, pied de page (utile pour copier le texte ou pour un lecteur d\'écran)',
              ordre.index('ARTICLE 60') < ordre.index('NET À PAYER') < ordre.index('Signature client') < ordre.rindex('RC N°') and ordre.index('ARTICLE 1') < ordre.index('RC N°'), ordre[-300:])
    # secours : si la mise en page fixe est retirée (contrôle interne en échec), tout doit quand même s'imprimer, sans rien cacher
    etatS, pagesS = imprime("voirBL(bonsLivraison[bonsLivraison.length-2].id)", 'bl60_secours', avant="document.documentElement.className=document.documentElement.className.replace(' pagine','')")
    S.verifie('mise en page de secours (sans hauteur fixe) : les 60 lignes, les totaux, les signatures et le pied de page sont tous imprimés', sorted(set(sum([articles(pg) for pg in pagesS], []))) == list(range(1, 61))
              and any(y(pg, 'NET') is not None and y(pg, 'Signature') is not None for pg in pagesS) and any(y(pg, 'RC') is not None for pg in pagesS), str([len(articles(pg)) for pg in pagesS]))

    print('4. La feuille à l\'écran')
    S.verifie('la fenêtre montre une feuille A4 (210 × 297 mm) par page, les unes sous les autres', etat60['largeur'] == 210.0 and etat60['hauteur'] == 297.0 and etat60['pagine'], str((etat60['largeur'], etat60['hauteur'])))
    tel = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tel.repos(); tel.ctx.remove_listener('page', tel._fenetre)
    with tel.ctx.expect_page() as nv: tel.js("voirBL(bonsLivraison[0].id)")
    wt = nv.value; wt.wait_for_function("/\\bpagine\\b/.test(document.documentElement.className)", timeout=5000); et = wt.evaluate(ETAT); wt.close()
    S.verifie('ouverte depuis un téléphone : même feuille, même nombre de lignes vides (la mise en page ne dépend pas de l\'écran)', et['pages'] == '1' and et['vides'] == releves['bon de livraison']['vides'] and et['largeur'] == 210.0, str(et['vides']))

    print('5. Société sans numéros fiscaux : pas de pied de page, la feuille reste pleine')
    a.aller('parametres')
    for c in ('rc', 'nif', 'nis', 'art'): p.fill('#ent-' + c, '')
    p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    etat0, pages0 = imprime("voirBL(bonsLivraison[0].id)", 'bl_sans_pied')
    S.verifie('sans pied de page : une page, plus de lignes vides (%d), les signatures descendent vers le bas de la feuille' % etat0['vides'], len(pages0) == 1 and y(pages0[0], 'RC') is None and etat0['vides'] > releves['bon de livraison']['vides']
              and y(pages0[0], 'Signature') > releves['bon de livraison']['sign'] + 10 and max(w['bas'] for w in pages0[0]['mots']) <= 287.2, str((etat0['vides'], y(pages0[0], 'Signature'))))
    a.aller('parametres')
    for c in ('rc', 'nif', 'nis', 'art'): p.fill('#ent-' + c, ENTREPRISE[c])
    p.click('button[onclick="saveEntreprise()"]'); a.repos(500)

    print('6. Les autres impressions ne changent pas')
    a.ctx.on('page', a._fenetre); a.fenetres.clear()
    a.js("exportPDF('factures')"); p.wait_for_timeout(500)
    S.verifie('l\'export d\'un journal garde sa mise en page (pas de feuille à lignes vides) et son pied de page', len(a.fenetres) == 1 and 'RC N°' in a.fenetres[0] and 'Feuille A4' not in a.fenetres[0], a.fenetres[0][:120] if a.fenetres else '')
    S.verifie('aucune erreur de script, ni dans l\'application ni dans les fenêtres d\'impression', not a.erreurs and not tel.erreurs and not erreurs_fenetres, str(a.erreurs[:2]) + str(erreurs_fenetres[:3]))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
