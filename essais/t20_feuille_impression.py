# Essai 20 : la feuille A4 des documents imprimés (version 2.2).
#  - bon de commande, bon de réception, bon de livraison, devis, facture, avoir : des lignes vides complètent le tableau,
#    les totaux, les signatures puis le pied de page sont en bas de la feuille ;
#  - documents longs : les lignes sont réparties sur plusieurs feuilles, chacune avec l'en-tête du tableau, le pied et son numéro ;
#  - ce que montre la fenêtre est ce qui s'imprime ;
#  - version 2.4 : la partie vide du tableau n'a plus de traits horizontaux (il reste le trait sous la dernière ligne saisie,
#    les colonnes qui descendent jusqu'en bas et le contour du tableau) ;
#  - version 2.5 : bon de livraison, devis, facture — la colonne « Remise » n'est imprimée que si une ligne a une remise.
# Chaque document est imprimé en vrai PDF (Chrome), relu page par page avec pdfplumber.
import sys, json, re, os, tempfile
import pdfplumber
from outils import *
from quadrillage import quadrillage, partie_vide, epaisseurs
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
    traits:(function(){ var t=document.querySelector('table.lignes'), c=t.querySelector('tbody td'), v=t.querySelector('tr.vide td'), k=document.querySelector('.cadre-feuille'), cs=getComputedStyle;
      return [cs(t).borderTopWidth+' '+cs(t).borderTopColor, cs(c).borderLeftWidth+' '+cs(c).borderLeftColor, v?cs(v).borderLeftWidth+' '+cs(v).borderLeftColor+' '+cs(v).borderTopStyle+' '+cs(v).borderBottomStyle:'', k?cs(k).borderTopWidth+' '+cs(k).borderTopColor:'', document.querySelectorAll('.cadre-feuille').length]; })(),
    /* la partie vide de la dernière feuille : hauteur des lignes vides (mm) ; nombre de colonnes du tableau */
    videH:(function(){ var s=0; [].forEach.call(F[F.length-1].querySelectorAll('table.lignes tr.vide'),function(r){ s+=r.getBoundingClientRect().height; }); return mm(s); })(),
    colonnes:document.querySelector('table.lignes thead tr').cells.length,
    /* les titres des colonnes sur chaque feuille ; le texte des cases des lignes saisies de la première feuille */
    titres:F.map(function(f){ return [].map.call(f.querySelectorAll('table.lignes thead th'),function(x){ return x.textContent; }).join(' | '); }),
    cellules:[].map.call(F[0].querySelectorAll('table.lignes tbody tr:not(.vide)'),function(r){ return [].map.call(r.cells,function(c){ return c.textContent.replace(/\u00a0/g,' '); }); }),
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
            u = 25.4 / 72
            cadres = [(round(float(r['x0']) * u, 1), round(float(r['top']) * u, 1), round(float(r['width']) * u, 1), round(float(r['height']) * u, 1)) for r in pg.rects
                      if r.get('stroke') and float(r['width']) * u > 150 and float(r['height']) * u > 200 and tuple(r.get('stroking_color') or ()) == (0.0, 0.0, 0.0)]
            # traits du tableau : rectangles pleins, noirs, de l'épaisseur d'un trait (0,2 à 0,7 mm)
            traits = [min(float(r['width']), float(r['height'])) * u for r in pg.rects if r.get('fill') and tuple(r.get('non_stroking_color') or ()) == (0.0, 0.0, 0.0) and 0.2 <= min(float(r['width']), float(r['height'])) * u <= 0.7]
            pales = [r for r in pg.rects if r.get('fill') and min(float(r['width']), float(r['height'])) * u <= 0.7 and tuple(r.get('non_stroking_color') or ()) not in ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)) and min(r.get('non_stroking_color') or (0,)) > 0.6]
            pages.append({'mots': mots, 'texte': pg.extract_text() or '', 'format': (round(float(pg.width) * 25.4 / 72), round(float(pg.height) * 25.4 / 72)), 'cadres': cadres, 'traits': len(traits), 'epais': len([x for x in traits if x > 0.4]), 'pales': len(pales)})
    return pages
def dans_cadre(pg):
    """Vrai si la page a son cadre (à 8 mm du bord du papier) et si tout ce qui est imprimé est à l'intérieur."""
    if len(pg['cadres']) != 1: return False
    x, y0, l, h = pg['cadres'][0]
    return abs(x - 8.2) <= 0.6 and abs(y0 - 8.2) <= 0.6 and abs(l - 193.5) <= 0.8 and abs(h - 280.5) <= 0.8 and all(x + 1 <= w['x'] and y0 + 1 <= w['haut'] and w['bas'] <= y0 + h - 1 for w in pg['mots'])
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
        etat['quad'] = quadrillage(chemin)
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
        releves[nom] = {'etat': etat, 'sign': s1, 'videH': etat['videH'], 'vides': etat['vides'], 'pied': nis, 'ecran': etat['ecran'], 'total': total, 'merci': y(pg, 'Merci'), 'page': pg, 'traits': etat['traits']}
        S.verifie('%s : une page A4, %d lignes vides sous la ligne saisie, puis dans l\'ordre les totaux, la somme en lettres, les signatures et le pied de page' % (nom, etat['vides']),
                  len(pages) == 1 and pg['format'] == (210, 297) and etat['pages'] == '1' and etat['feuilles'] == 1 and etat['reelles'] == [1] and etat['vides'] >= 5
                  and ligne < total <= lettres < s1 and abs(s1 - s2) < 0.5 and s1 < rc < nis and nis <= 287.2 and dessous <= nis + 0.3, str((etat['vides'], ligne, total, lettres, s1, s2, rc, nis, dessous)))
        q = etat['quad'][0]
        S.verifie('%s : un trait sous la ligne saisie, puis plus aucun trait horizontal dans la partie vide (%s mm) jusqu\'au bas du tableau ; les %d traits de colonnes descendent d\'un seul tenant' % (nom, partie_vide(q), q['colonnes'] + 1),
                  epaisseurs(q) == [2, 2, 1, 2] and abs(partie_vide(q) - etat['videH']) <= 1.0 and partie_vide(q) >= 40 and q['colonnes'] == etat['colonnes'] >= 4 and q['coupures'] == 0, str((q, etat['videH'], etat['colonnes'])))
        S.verifie('%s : le bouton « Imprimer » est dans la barre de la fenêtre, pas sur la feuille ; à l\'impression la barre et l\'ombre disparaissent' % nom,
                  etat['barre'] == 1 and etat['boutons'] == 0 and etat['impression'] == ['none', 'none'] and 'Imprimer' not in pg['texte'] and 'IMPRIMER' not in pg['texte'], str(etat['impression']) + pg['texte'][-80:])
    print('   relevés (mm depuis le haut du papier) :', {k_: {'signatures': r['sign'], 'phrase': r['merci'], 'bas du pied': r['pied'], 'lignes vides': r['vides'], 'traits': r['page']['traits'], 'dont épais': r['page']['epais']} for k_, r in releves.items()})
    signs = [r['sign'] for k_, r in releves.items() if k_ != 'bon de livraison']; pieds = [r['pied'] for r in releves.values()]; bl_ = releves['bon de livraison']
    S.verifie('le pied de page est à la même hauteur sur les six documents, les signatures aussi sur les cinq qui n\'ont pas de phrase de remerciement (à 0,5 mm près) : bas de la feuille', max(signs) - min(signs) <= 0.5 and max(pieds) - min(pieds) <= 0.3 and min(signs) > 232 and min(pieds) > 280, str(signs) + str(pieds))
    S.verifie('bon de livraison : « Merci pour votre visite. » sous les signatures, au-dessus du pied de page ; la phrase n\'est sur aucun autre document', bl_['merci'] is not None and bl_['sign'] + 15 < bl_['merci'] < bl_['pied'] - 14
              and 'Merci pour votre visite.' in bl_['page']['texte'] and [r['merci'] for k_, r in releves.items() if k_ != 'bon de livraison'] == [None] * 5 and 3 <= min(signs) - bl_['sign'] <= 9, str((bl_['sign'], bl_['merci'], bl_['pied'], min(signs))))
    S.verifie('un cadre fait le tour de chaque feuille, à 8 mm du bord du papier, et tout ce qui est imprimé est à l\'intérieur', all(dans_cadre(r['page']) for r in releves.values()), str({k_: r['page']['cadres'] for k_, r in releves.items()}))
    S.verifie('les traits du tableau sont noirs : 1 point pour le quadrillage (colonnes de la partie vide comprises, sans trait en haut ni en bas de leurs cases), 2 points pour le contour du tableau et pour le cadre de la feuille ; plus aucun trait gris clair',
              all(r['traits'] == ['2px rgb(0, 0, 0)', '1px rgb(0, 0, 0)', '1px rgb(0, 0, 0) none none', '2px rgb(0, 0, 0)', 1] for r in releves.values()) and all(r['page']['traits'] >= 40 and r['page']['epais'] >= 4 and r['page']['pales'] == 0 for r in releves.values()),
              str({k_: (r['traits'], r['page']['traits'], r['page']['epais'], r['page']['pales']) for k_, r in releves.items()}))
    S.verifie('les totaux sont dans le dernier tiers de la feuille (au-delà de 190 mm sur 297)', all(r['total'] > 190 for r in releves.values()), str({k: r['total'] for k, r in releves.items()}))
    ec = releves['bon de livraison']['ecran']
    S.verifie('ce que montre la fenêtre est ce qui s\'imprime : signatures et pied à la même hauteur sur l\'écran et sur le papier (à 1 mm près)', abs(ec['sign'] - releves['bon de livraison']['sign']) <= 1.2 and abs(ec['pied'] - releves['bon de livraison']['pied']) <= 1.0, str(ec) + str(releves['bon de livraison']))
    S.verifie('la place laissée sous « Signature » et « Cachet » avant le pied de page : au moins 2 cm', all(r['pied'] - 14 * 4 * 25.4 / 96 - r['sign'] >= 20 for r in releves.values()), str([(r['sign'], r['pied']) for r in releves.values()]))

    print('2. Plus de lignes : le nombre de lignes vides s\'adapte, la feuille reste pleine')
    etat5, pages5 = imprime("voirBL(BL(5,false,true))", 'bl5')
    S.verifie('bon de livraison de 5 lignes avec véhicule et notes : une page, %d lignes vides, signatures à la même hauteur' % etat5['vides'], len(pages5) == 1 and etat5['reelles'] == [5] and 3 <= etat5['vides'] < releves['bon de livraison']['vides']
              and abs(y(pages5[0], 'Signature') - releves['bon de livraison']['sign']) <= 0.5 and 'GARANTIE' in pages5[0]['texte'] and 'HILUX' in pages5[0]['texte'], str(etat5))
    q5 = etat5['quad'][0]
    S.verifie('5 lignes saisies : un trait sous chacune, le dernier sous la cinquième, puis la partie vide (%s mm) sans trait' % partie_vide(q5),
              epaisseurs(q5) == [2, 2, 1, 1, 1, 1, 1, 2] and abs(partie_vide(q5) - etat5['videH']) <= 1.0 and partie_vide(q5) >= 20 and q5['coupures'] == 0, str((q5, etat5['videH'])))
    # la plus grande feuille pleine : on cherche le nombre de lignes au-delà duquel il faut une deuxième feuille
    capacite = None
    for n in range(10, 24):
        etat, pages = imprime("voirBL(BL(%d))" % n, 'bl_cap')
        if len(pages) > 1: capacite = n - 1; etat_plus, pages_plus = etat, pages; break
        etat_max, pages_max = etat, pages
    S.verifie('un bon de livraison tient sur une feuille jusqu\'à %s lignes ; à cette taille il ne reste plus de ligne vide et rien n\'est coupé' % capacite, capacite is not None and capacite >= 13 and etat_max['vides'] == 0 and len(pages_max) == 1
              and articles(pages_max[0]) == list(range(1, capacite + 1)) and etat_max['marges'][0][0] >= 8 and y(pages_max[0], 'Signature') > 235, str(capacite) + str(etat_max))
    qm = etat_max['quad'][0]
    S.verifie('feuille pleine (aucune ligne vide) : un trait sous chaque ligne, le tableau se ferme sous la dernière', epaisseurs(qm) == [2, 2] + [1] * (capacite - 1) + [2] and etat_max['videH'] == 0 and qm['coupures'] == 0, str(qm))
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
    q60 = etat60['quad']; r60 = etat60['reelles']
    S.verifie('sur les trois feuilles : un trait sous chaque ligne saisie ; la partie vide sans trait (%s mm) n\'est que sur la dernière, sous la dernière ligne' % partie_vide(q60[2]),
              [epaisseurs(q) for q in q60] == [[2, 2] + [1] * (r60[0] - 1) + [2], [2, 2] + [1] * (r60[1] - 1) + [2], [2, 2] + [1] * r60[2] + [2]]
              and abs(partie_vide(q60[2]) - etat60['videH']) <= 1.0 and partie_vide(q60[2]) >= 20 and all(q['coupures'] == 0 and q['colonnes'] == etat60['colonnes'] for q in q60), str((q60, r60, etat60['videH'])))
    S.verifie('chacune des trois feuilles a son cadre, et rien n\'en sort', all(dans_cadre(pg) for pg in pages60) and etat60['traits'][4] == 3, str([pg['cadres'] for pg in pages60]))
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
    S.verifie('ouverte depuis un téléphone : même feuille, même nombre de lignes vides (la mise en page ne dépend pas de l\'écran)', et['pages'] == '1' and et['vides'] == releves['bon de livraison']['vides'] and et['largeur'] == 210.0 and et['traits'] == releves['bon de livraison']['traits'] and et['videH'] == releves['bon de livraison']['videH'], str((et['vides'], et['traits'], et['videH'])))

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

    print('6. La phrase en bas des bons de livraison se règle ; l\'en-tête n\'imprime que ce qui est renseigné')
    S.verifie('Paramètres > Entreprise : le champ « Phrase imprimée en bas des bons de livraison » porte la phrase d\'origine', p.input_value('#ent-merciBL') == 'Merci pour votre visite.' and 'Laissez vide pour ne rien imprimer.' in p.inner_text('#par-entreprise'))
    p.fill('#ent-merciBL', 'Merci de votre confiance, et bonne route !'); a.vider(); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    ent = json.loads(base()['logispro']['reglages']['entreprise'])
    etatM, pagesM = imprime("voirBL(bonsLivraison[0].id)", 'bl_phrase'); tm = pagesM[0]['texte']
    S.verifie('phrase changée : elle est enregistrée telle qu\'elle est écrite (pas mise en majuscules) et imprimée à la place de l\'ancienne', ent.get('merciBL') == 'Merci de votre confiance, et bonne route !' and 'Merci de votre confiance, et bonne route !' in tm
              and 'Merci pour votre visite' not in tm and len(pagesM) == 1 and dans_cadre(pagesM[0]), tm[-200:])
    en_tete = tm[:tm.index('CLIENT')]
    S.verifie('en-tête du bon de livraison : raison sociale, adresse et wilaya, téléphone', 'LOGISPRO' in en_tete and 'ZONE INDUSTRIELLE — OUARGLA | Tél : 029 00 00 00' in en_tete, en_tete)
    for c, v in (('merciBL', ''), ('adresse', ''), ('wilaya', ''), ('tel1', '')): p.fill('#ent-' + c, v)
    p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    etatV, pagesV = imprime("voirBL(bonsLivraison[0].id)", 'bl_sans_phrase'); tv = pagesV[0]['texte']; en_tete = tv[:tv.index('CLIENT')]
    fac_v = imprime("voirFAC(factures[0].id)", 'fac_sans_tel')[1][0]['texte']; dv_v = imprime("voirDV(devis[0].id)", 'dv_sans_tel')[1][0]['texte']
    S.verifie('phrase vidée : plus rien sous les signatures, qui reprennent la hauteur des autres documents', 'Merci' not in tv and abs(y(pagesV[0], 'Signature') - min(signs)) <= 0.5 and etatV['vides'] >= etatM['vides'], str((y(pagesV[0], 'Signature'), min(signs))))
    S.verifie('société sans adresse ni téléphone : l\'en-tête ne laisse ni « | » ni « Tél » tout seuls (bon de livraison, facture, devis)', '|' not in en_tete and 'Tél' not in en_tete and 'Tel' not in en_tete and 'LOGISPRO' in en_tete
              and 'Tél' not in fac_v[:fac_v.index('CLIENT')] and 'Tél' not in dv_v[:dv_v.index('CLIENT')], en_tete)
    for c in ('adresse', 'wilaya', 'tel1'): p.fill('#ent-' + c, ENTREPRISE[c])
    p.fill('#ent-merciBL', 'Merci pour votre visite.'); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)

    print('7. La colonne « Remise » : imprimée seulement si une ligne du document a une remise')
    for nom in ('bon de livraison', 'devis', 'facture'):
        e = releves[nom]['etat']; q = e['quad'][0]
        S.verifie('%s sans remise : pas de colonne « Remise » — quatre colonnes : désignation, quantité, prix unitaire, total' % nom,
                  e['titres'] == ['DÉSIGNATION | QTÉ | PU HT | TOTAL HT'] and q['colonnes'] == 4 and 'REMISE' not in releves[nom]['page']['texte']
                  and len(e['cellules']) == 1 and len(e['cellules'][0]) == 4 and not any(x.strip().endswith('%') for x in e['cellules'][0]) and e['cellules'][0][3].startswith('1 500,00'), str((e['titres'], e['cellules'])))
    a.js("""()=>{ var d=today(), c=window.__c;
      function L(){ var l=LIGNES(3); l[1].remise=10; l[1].puNet=1350; l[1].total=1350; return l; }
      window.__blR=BL(3); var b=bonsLivraison[bonsLivraison.length-1]; b.lignes=L(); b.totalHT=4350; b.totalTTC=4350;
      devis.push({id:nouvelId(),numero:'DEV-0002/26',date:d,dateExpiration:d,clientId:c.id,clientNom:c.nom,lignes:L(),totalHT:4350,totalTVA:0,totalTTC:4350,avecTva:false,tva:19,statut:'en_cours',notes:''}); window.__dvR=devis[devis.length-1].id;
      factures.push({id:nouvelId(),numero:'FAC-0002/26',date:d,clientId:c.id,clientNom:c.nom,blsIds:[],tva:19,avecTva:false,avecRG:false,pctRG:0,montantRG:0,notes:'',lignes:L(),totalHT:4350,totalTVA:0,totalTTC:4350,netAPayer:4350,especes:false,timbre:0,statut:'emise',montantPaye:0,paiements:[]}); window.__facR=factures[factures.length-1].id;
      window.__bl60R=BL(60); b=bonsLivraison[bonsLivraison.length-1]; b.lignes[54].remise=5; b.lignes[54].puNet=1425; b.lignes[54].total=1425; b.totalHT-=75; b.totalTTC-=75;
      sauvegarder(); }"""); a.repos(600)
    for nom, appel in (('bon de livraison', "voirBL(window.__blR)"), ('devis', "voirDV(window.__dvR)"), ('facture', "voirFAC(window.__facR)")):
        e, pgs = imprime(appel, 'remise_' + nom.replace(' ', '_')); q = e['quad'][0]
        S.verifie('%s avec 10 %% de remise sur une ligne sur trois : la colonne « Remise » est imprimée — 10%% sur cette ligne, 0%% sur les autres, et le total de la ligne (1 350,00)' % nom,
                  e['titres'] == ['DÉSIGNATION | QTÉ | PU HT | REMISE | TOTAL HT'] and q['colonnes'] == 5 and [c[3] for c in e['cellules']] == ['0%', '10%', '0%'] and e['cellules'][1][4].startswith('1 350,00')
                  and 'REMISE' in pgs[0]['texte'] and len(pgs) == 1 and q['coupures'] == 0 and epaisseurs(q) == [2, 2, 1, 1, 1, 2], str((e['titres'], e['cellules'], q)))
    S.verifie('le devis s\'imprime sous le titre « FACTURE PROFORMA », le mot « devis » n\'est plus sur la feuille, la date de validité est écrite jour/mois/année', 'FACTURE PROFORMA' in releves['devis']['page']['texte'] and 'DEVIS' not in releves['devis']['page']['texte'].upper() and __import__('re').search(r'Valable jusqu.au : \d\d/\d\d/\d{4}', releves['devis']['page']['texte']) is not None, releves['devis']['page']['texte'][:200])
    autres = ('bon de commande', 'bon de réception', 'avoir')
    S.verifie('les documents sans remise gardent leurs colonnes : bon de commande 7, bon de réception 8, avoir 4', [releves[k]['etat']['quad'][0]['colonnes'] for k in autres] == [7, 8, 4]
              and [releves[k]['etat']['colonnes'] for k in autres] == [7, 8, 4] and all('REMISE' not in releves[k]['page']['texte'].upper() for k in autres), str([releves[k]['etat']['titres'] for k in autres]))
    e60r, p60r = imprime("voirBL(window.__bl60R)", 'bl60_remise')
    page55 = [i for i, pg in enumerate(p60r) if 55 in articles(pg)]
    S.verifie('bon de 60 lignes dont une seule a une remise (la 55e, sur la dernière feuille) : la colonne est sur les trois feuilles, « 5% » sur la ligne 55',
              len(p60r) == 3 and e60r['titres'] == ['DÉSIGNATION | QTÉ | PU HT | REMISE | TOTAL HT'] * 3 and [q['colonnes'] for q in e60r['quad']] == [5, 5, 5] and all('REMISE' in pg['texte'] for pg in p60r)
              and page55 == [2] and ['5%' in pg['texte'] for pg in p60r] == [False, False, True] and sum([articles(pg) for pg in p60r], []) == list(range(1, 61)), str((e60r['titres'], page55, e60r['reelles'])))
    S.verifie('la règle : une remise à 0, vide ou absente ne compte pas ; une remise non nulle sur une seule ligne suffit ; la saisie d\'une remise dans le bon l\'enregistre comme un nombre',
              a.js("[avecRemise([{remise:0},{remise:'0'},{remise:''},{}]), avecRemise([]), avecRemise(null), avecRemise([null]), avecRemise([{remise:0},{remise:2.5}]), avecRemise([{remise:'10'}])]") == [False, False, False, False, True, True]
              and a.js("(function(){ var garde=currentBLLines; currentBLLines=[{type:'libre',designation:'X',qte:2,pu:1000,total:2000,remise:0}]; var avant=avecRemise(currentBLLines); updateBLLine(0,'remise','15'); var r=[avant,currentBLLines[0].remise,currentBLLines[0].total,avecRemise(currentBLLines)]; currentBLLines=garde; renderBLLines(); return r; })()") == [False, 15, 1700, True], '')

    print('8. Le contrôle des traits voit bien ce qu\'il doit voir')
    etatT, pagesT = imprime("voirBL(bonsLivraison[0].id)", 'bl_traits_remis', avant="(function(){ var s=document.createElement('style'); s.textContent='table.lignes tr.vide td{border-top-style:solid!important;border-bottom-style:solid!important;}'; document.head.appendChild(s); })()")
    S.verifie('si l\'on remet les traits des lignes vides, le contrôle les compte (%d traits au lieu de 4) : il ne passe pas à côté' % len(etatT['quad'][0]['h']), len(etatT['quad'][0]['h']) == 3 + etatT['vides'] and etatT['vides'] >= 5 and etatT['quad'][0]['coupures'] == 0, str(etatT['quad'][0]))
    etatC, pagesC = imprime("voirBL(bonsLivraison[0].id)", 'bl_colonne_coupee', avant="(function(){ var s=document.createElement('style'); s.textContent='table.lignes tr.vide:nth-last-child(3) td{border-left-style:none!important;border-right-style:none!important;}'; document.head.appendChild(s); })()")
    S.verifie('si l\'on coupe les colonnes dans une ligne vide, le contrôle le voit (%d coupures)' % etatC['quad'][0]['coupures'], etatC['quad'][0]['coupures'] >= 3 and epaisseurs(etatC['quad'][0]) == [2, 2, 1, 2], str(etatC['quad'][0]))

    print('9. Les autres impressions ne changent pas')
    a.ctx.on('page', a._fenetre); a.fenetres.clear()
    a.js("exportPDF('factures')"); p.wait_for_timeout(500)
    S.verifie('l\'export d\'un journal garde sa mise en page (pas de feuille à lignes vides) et son pied de page', len(a.fenetres) == 1 and 'RC N°' in a.fenetres[0] and 'Feuille A4' not in a.fenetres[0], a.fenetres[0][:120] if a.fenetres else '')
    a.ctx.remove_listener('page', a._fenetre)
    with a.ctx.expect_page() as nv: a.js("exportPDF('factures')")
    wj = nv.value; wj.wait_for_timeout(400)
    COULEUR = "(function(){ var c=[].filter.call(document.querySelectorAll('td'),function(x){ return getComputedStyle(x).borderBottomWidth!=='0px'; })[0]; return c?getComputedStyle(c).borderBottomColor:''; })()"
    ecran_j = wj.evaluate(COULEUR); wj.emulate_media(media='print'); papier_j = wj.evaluate(COULEUR); wj.close(); a.ctx.on('page', a._fenetre)
    S.verifie('sur le papier seulement, les traits des tableaux d\'un journal exporté deviennent foncés (à l\'écran ils restent clairs)', papier_j == 'rgb(51, 51, 51)' and ecran_j not in ('', 'rgb(51, 51, 51)', 'rgb(0, 0, 0)'), str((ecran_j, papier_j)))
    S.verifie('aucune erreur de script, ni dans l\'application ni dans les fenêtres d\'impression', not a.erreurs and not tel.erreurs and not erreurs_fenetres, str(a.erreurs[:2]) + str(erreurs_fenetres[:3]))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
