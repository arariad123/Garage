# Essai 9 : coordonnées fiscales du fournisseur ; nouvelle apparence (icônes, polices, menu, téléphone) ; dates et montants.
import sys, json
from outils import *
S = Suite()
base_vide()

def docs(b, table):
    return [json.loads(v) for v in (b.get(table) or {}).values()]

# Ce que l'écran ne doit plus contenir : pictogrammes (ils s'affichaient en carrés sous Windows 7) et balises d'icône écrites en clair.
SCRUTE = r"""()=>{
  var picto=/\p{Extended_Pictographic}/u, pb=[];
  function note(ou,txt){ txt=String(txt==null?'':txt); var m=picto.exec(txt); if(m) pb.push('pictogramme dans '+ou+' : « '+txt.slice(Math.max(0,m.index-20),m.index+12)+' »');
    if(txt.indexOf('<i ')>-1||txt.indexOf('class="ic')>-1||txt.indexOf('ic ic-')>-1) pb.push('balise en clair dans '+ou+' : « '+txt.slice(0,70)+' »'); }
  var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null), n;
  while((n=w.nextNode())){ var pa=n.parentNode&&n.parentNode.tagName; if(pa==='SCRIPT'||pa==='STYLE') continue; note('le texte',n.nodeValue); }
  [].forEach.call(document.querySelectorAll('*'),function(e){
    ['title','placeholder','aria-label','alt','data-titre','label'].forEach(function(a){ if(e.hasAttribute(a)) note('l\'attribut '+a,e.getAttribute(a)); });
    if((e.tagName==='INPUT'||e.tagName==='TEXTAREA')&&e.type!=='password'&&e.type!=='file') note('un champ',e.value);
  });
  // chaque icône a bien son dessin
  var sans=[]; [].forEach.call(document.querySelectorAll('i.ic'),function(e){ var cs=getComputedStyle(e), m=cs.webkitMaskImage||cs.maskImage||''; if(m.indexOf('url(')!==0) sans.push(e.className); });
  if(sans.length) pb.push('icône sans dessin : '+sans.slice(0,5).join(', '));
  // un bouton fait d'une icône seule doit dire ce qu'il fait
  var muets=[]; [].forEach.call(document.querySelectorAll('button'),function(b){ if(!b.textContent.trim()&&!b.title&&!b.getAttribute('aria-label')) muets.push(b.getAttribute('onclick')||b.className); });
  if(muets.length) pb.push('bouton sans nom : '+muets.slice(0,5).join(', '));
  return {pb:pb, icones:document.querySelectorAll('i.ic').length, large:document.documentElement.scrollWidth-window.innerWidth};
}"""

ONGLETS = {'dashboard': (None, []), 'donnees': ("showDTab", ['categories', 'unites', 'fournisseurs', 'clients', 'produits', 'services', 'vehicules']), 'bc': ("showBCTab", ['nouveau', 'journal']), 'br': ("showBRTab", ['nouveau', 'journal']),
    'stock': ("showStockTab", ['etat', 'journal', 'fiche']), 'bl': ("showBLTab", ['nouveau', 'journal']), 'devis': ("showDevisTab", ['nouveau', 'journal']), 'factures': ("showFacTab", ['nouveau', 'journal', 'creances', 'avoirs']),
    'caisse': ("showCaisseTab", ['bord', 'operation', 'journal', 'comptes']), 'rapports': ("showRapTab", ['ca', 'stock', 'treso', 'clients', 'achats']), 'parametres': ("showParTab", ['entreprise', 'utilisateurs', 'permissions', 'exercices', 'niveaux', 'sauvegarde'])}

def tour(x):
    """Ouvre chaque écran et chaque onglet ; rend les défauts trouvés, le nombre d'icônes vues et les écrans trop larges."""
    pb, icones, larges, titres = [], 0, [], []
    for pg, (f, tabs) in ONGLETS.items():
        if x.page.is_visible('.btn-menu'):            # téléphone : on passe par le bouton ☰, comme l'utilisateur
            x.page.click('.btn-menu'); x.page.wait_for_timeout(330)
        x.aller(pg)
        b = x.js("(pg)=>{var b=document.querySelector('.nav-btn[data-page=\"'+pg+'\"]');return [document.getElementById('titre-page').textContent,b.getAttribute('data-titre'),document.querySelectorAll('.nav-btn.active').length];}", pg)
        if b[0] != b[1] or b[2] != 1: titres.append('%s : %s' % (pg, b))
        for t in (tabs or [None]):
            if t: x.js("([f,t])=>window[f](t)", [f, t])
            x.page.wait_for_timeout(60)
            r = x.js(SCRUTE)
            pb += ['%s/%s — %s' % (pg, t, d) for d in r['pb']]; icones += r['icones']
            if r['large'] > 1: larges.append('%s/%s dépasse de %d px' % (pg, t, r['large']))
    return pb, icones, larges, titres

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir(); p = a.page

    print('1. Écran de connexion')
    p.wait_for_selector('#login-user', state='visible'); p.wait_for_timeout(500)
    S.verifie('le logo de la société est affiché sur l\'écran de connexion', a.js("(function(){var i=document.querySelector('.login-marque img');return !!i&&i.complete&&i.naturalWidth>100;})()"))
    p.type('#login-user', 'Patron@Essai.DZ')
    S.verifie('l\'adresse e-mail tapée n\'est pas mise en majuscules', p.input_value('#login-user') == 'Patron@Essai.DZ', p.input_value('#login-user'))
    p.fill('#login-user', 'patron@essai.dz'); p.fill('#login-pass', 'mauvais'); p.click('#login-btn'); p.wait_for_timeout(700)
    S.verifie('mauvais mot de passe : message clair, on reste sur la connexion', p.is_visible('#login-overlay') and len(p.inner_text('#login-error').strip()) > 10, p.inner_text('#login-error'))
    r = a.js(SCRUTE)
    S.verifie('écran de connexion : ni pictogramme ni balise en clair', not r['pb'], ' / '.join(r['pb'][:4]))
    a.connexion('patron@essai.dz', 'secret1'); a.repos()
    S.verifie('après connexion : logo dans le menu, titre « Tableau de bord », état EN LIGNE', a.js("(function(){var i=document.querySelector('.navbar .brand img');return [!!i&&i.naturalWidth>100,document.getElementById('titre-page').textContent,document.getElementById('etat-ligne').textContent.trim(),document.getElementById('etat-ligne').className];})()") == [True, 'Tableau de bord', 'EN LIGNE', 'etat etat-ok'],
              str(a.js("[document.getElementById('titre-page').textContent,document.getElementById('etat-ligne').textContent,document.getElementById('etat-ligne').className]")))
    S.verifie('la version affichée est la 2.7', 'Version 2.7' in a.js("document.querySelector('.nav-pied').textContent"), a.js("document.querySelector('.nav-pied').textContent"))
    # version 2.7 : le devis s'appelle « facture proforma » partout
    reste = a.js("(function(){ var c=document.body.cloneNode(true); [].forEach.call(c.querySelectorAll('script,style'),function(x){ x.remove(); }); var r=[]; (c.textContent.match(/.{0,25}devis.{0,25}/gi)||[]).forEach(function(x){ r.push(x); }); [].forEach.call(c.querySelectorAll('*'),function(e){ ['placeholder','title','data-titre','aria-label','value'].forEach(function(k){ var v=e.getAttribute(k); if(v&&/devis/i.test(v)) r.push(k+'='+v); }); }); return r; })()")
    S.verifie('plus aucun « devis » dans les textes de l\'écran (menus, boutons, titres, champs) : le mot est « proforma »', reste == [] and a.js("document.querySelector('.nav-btn[data-page=devis] .nav-txt').textContent") == 'Proforma'
              and a.js("[document.getElementById('dv-tab-nouveau').textContent.trim(), document.getElementById('dv-tab-journal').textContent.trim()]") == ['Nouvelle proforma', 'Journal proforma'], str(reste))
    # version 2.6 : les boutons de création sont de vrais boutons pleins, les autres onglets ne changent pas
    COUL = "(function(){ var r={}; [].forEach.call(document.querySelectorAll('.onglets .btn'),function(b){ var c=getComputedStyle(b); r[b.id||b.textContent.trim()]=c.backgroundColor+' '+c.color+' '+c.borderRadius+' '+Math.round(b.getBoundingClientRect().height); }); return r; })()"
    a.js("showBCTab('journal'); showBRTab('journal'); showBLTab('journal'); showDevisTab('journal'); showFacTab('journal'); showCaisseTab('bord')"); a.repos(200)
    c1 = a.js(COUL); CREER = ['tab-nouveau', 'br-tab-nouveau', 'bl-tab-nouveau', 'dv-tab-nouveau', 'fac-tab-nouveau', 'ca-tab-operation']
    S.verifie('sur une liste, les six boutons de création (BC, BR, BL, devis, facture, opération de caisse) sont pleins : rouges, texte blanc, coins arrondis', all(c1[k].startswith('rgb(205, 32, 38) rgb(255, 255, 255) 8px') for k in CREER), str([c1[k] for k in CREER]))
    S.verifie('les autres onglets restent des onglets, sans fond', all(v.startswith('rgba(0, 0, 0, 0)') for k, v in c1.items() if k not in CREER and k != 'Ajustement inventaire') and len(c1) >= 35, str(len(c1)))
    a.js("showBCTab('nouveau'); showBRTab('nouveau'); showBLTab('nouveau'); showDevisTab('nouveau'); showFacTab('nouveau'); showCaisseTab('operation')"); a.repos(200)
    c2 = a.js(COUL)
    S.verifie('formulaire ouvert : le bouton passe au bleu, toujours plein', all(c2[k].startswith('rgb(38, 54, 127) rgb(255, 255, 255) 8px') for k in CREER), str([c2[k] for k in CREER]))
    S.verifie('dans les bons, « Nouveau fournisseur », « Nouveau client »… ont un fond bleu clair et un bord bleu', a.js("(function(){ var b=document.querySelector('.btn-ajout'), c=getComputedStyle(b); return c.backgroundColor+' '+c.borderTopColor; })()") == 'rgb(232, 235, 247) rgb(59, 79, 184)', '')
    S.verifie('l\'onglet « Avoirs » vide dit comment annuler une facture', 'bouton rouge « AVOIR »' in a.js("document.getElementById('avoir-empty').textContent"), '')
    a.js("showCaisseTab('bord'); showFacTab('journal')")

    print('2. Fournisseur : coordonnées fiscales')
    a.aller('donnees'); a.js("showDTab('fournisseurs')")
    champs = {'nom': 'sarl pièces du sud', 'tel': '029 71 22 33', 'adresse': "zone d'activité, ouargla", 'email': 'Contact@Pieces-Sud.DZ', 'rc': '30/00-0123456 b 19', 'nif': '001930012345678',
              'nis': '001930010012345', 'art': '30010123456', 'lib1': 'rib', 'val1': 'cpa 004 00123 4000123456 78', 'lib2': 'contact', 'val2': 'm. karim'}
    fiche(p, 'four')
    for c, v in champs.items(): p.fill('#four-' + c, v)
    S.verifie('les 4 champs fiscaux et les 2 champs libres sont visibles dans la fiche', all(p.is_visible('#four-' + c) for c in ['rc', 'nif', 'nis', 'art', 'lib1', 'val1', 'lib2', 'val2']))
    S.verifie('saisie mise en majuscules, sauf l\'adresse e-mail', p.input_value('#four-rc') == '30/00-0123456 B 19' and p.input_value('#four-email') == 'Contact@Pieces-Sud.DZ', p.input_value('#four-rc') + ' | ' + p.input_value('#four-email'))
    p.click('button[onclick="saveFournisseur()"]'); a.repos(300)
    attendu = {'nom': 'SARL PIÈCES DU SUD', 'tel': '029 71 22 33', 'adresse': "ZONE D'ACTIVITÉ, OUARGLA", 'email': 'contact@pieces-sud.dz', 'rc': '30/00-0123456 B 19', 'nif': '001930012345678',
               'nis': '001930010012345', 'art': '30010123456', 'lib1': 'RIB', 'val1': 'CPA 004 00123 4000123456 78', 'lib2': 'CONTACT', 'val2': 'M. KARIM'}
    f = docs(base()['logispro'], 'fournisseurs')
    S.verifie('fournisseur enregistré en ligne avec ses 12 champs', len(f) == 1 and {k: f[0].get(k) for k in attendu} == attendu, str(f))
    S.verifie('après enregistrement la fenêtre se referme et la fiche est vidée', not p.is_visible('#fiche-four') and all(p.input_value('#four-' + c) == '' for c in champs) and p.input_value('#four-id') == '')
    ligne = p.inner_text('#four-list')
    S.verifie('la liste montre le RC, le NIF et l\'e-mail en minuscules', '30/00-0123456 B 19' in ligne and '001930012345678' in ligne and 'contact@pieces-sud.dz' in ligne, ligne)
    fiche(p, 'four'); p.fill('#four-nom', 'autre fournisseur'); p.click('button[onclick="saveFournisseur()"]'); a.repos(200)
    S.verifie('un fournisseur sans numéros fiscaux s\'enregistre aussi', a.js("fournisseurs.length") == 2 and a.js("fournisseurs[1].nif") == '')
    res = {}
    for cle, q in [('nif', '0019300123'), ('rc', '0123456 b'), ('nis', '0010012345'), ('ai', '30010123'), ('rien', 'zzz')]:
        p.fill('#four-search', q); p.wait_for_timeout(60); res[cle] = p.inner_text('#four-list')
    S.verifie('recherche par NIF, RC, NIS et AI', all('SARL PIÈCES DU SUD' in res[k] and 'AUTRE FOURNISSEUR' not in res[k] for k in ['nif', 'rc', 'nis', 'ai']), str(res))
    S.verifie('recherche sans résultat : « aucun fournisseur »', 'AUCUN FOURNISSEUR' in res['rien'], res['rien'])
    p.fill('#four-search', ''); p.wait_for_timeout(60)
    idF = a.js("fournisseurs[0].id")
    p.click('button[onclick="editFournisseur(%d)"]' % idF)
    S.verifie('modifier : tous les champs reviennent dans la fiche', {c: p.input_value('#four-' + c) for c in attendu} == attendu, str({c: p.input_value('#four-' + c) for c in attendu}))
    a.vider(); p.fill('#four-nis', '001930010099999'); p.click('button[onclick="saveFournisseur()"]'); a.repos(300)
    f = [d for d in docs(base()['logispro'], 'fournisseurs') if d['id'] == idF]
    S.verifie('modification enregistrée, même fiche, sans fausse alerte sur son propre NIF', len(f) == 1 and f[0]['nis'] == '001930010099999' and f[0]['nif'] == '001930012345678' and a.js("fournisseurs.length") == 2 and not a.dialogues, str(a.dialogues))
    a.vider(); a.reponses = [False]; fiche(p, 'four'); p.fill('#four-nom', 'copie du sud'); p.fill('#four-nif', '0019 3001 2345 678'); p.click('button[onclick="saveFournisseur()"]'); a.repos(200)
    S.verifie('même NIF (écrit avec des espaces) qu\'un autre fournisseur : question posée, refus = rien n\'est créé', a.js("fournisseurs.length") == 2 and any('CE NIF EST DÉJÀ' in m and 'SARL PIÈCES DU SUD' in m for _, m in a.dialogues) and p.input_value('#four-nom') == 'COPIE DU SUD', str(a.dialogues))
    a.vider(); a.reponses = [True]; p.click('button[onclick="saveFournisseur()"]'); a.repos(200)
    S.verifie('même NIF accepté volontairement : le fournisseur est créé', a.js("fournisseurs.length") == 3)
    fiche(p, 'four'); p.fill('#four-nom', 'ets <b>gras</b> & fils'); p.fill('#four-rc', '<img src=x onerror=alert(1)>'); p.click('button[onclick="saveFournisseur()"]'); a.repos(200)
    S.verifie('des signes < > & dans le nom ou le RC s\'affichent tels quels (aucune balise créée)', a.js("document.querySelectorAll('#four-list b, #four-list img').length") == 0 and '<IMG SRC=X ONERROR=ALERT(1)>' in p.inner_text('#four-list'), p.inner_text('#four-list')[-200:])
    b = Poste(nav, 'B').ouvrir().connexion('caisse@essai.dz', 'secret3'); b.repos()
    S.verifie('un second poste reçoit les numéros fiscaux sans recharger', b.js("(function(){var f=fournisseurs.find(function(x){return x.nom==='SARL PIÈCES DU SUD';});return f?[f.rc,f.nif,f.nis,f.art,f.lib1,f.val1]:null;})()") == ['30/00-0123456 B 19', '001930012345678', '001930010099999', '30010123456', 'RIB', 'CPA 004 00123 4000123456 78'])

    print('3. Bons imprimés')
    a.aller('parametres')
    for c, v in {'nom': 'LOGISPRO', 'adresse': 'ZONE INDUSTRIELLE', 'wilaya': 'OUARGLA', 'tel1': '029 00 11 22', 'rc': '30/00-0000001B24', 'nif': '002430000000001', 'nis': '002430040000001', 'art': '30040000001'}.items(): p.fill('#ent-' + c, v)
    a.vider(); p.click('button[onclick="saveEntreprise()"]'); a.repos(500)
    a.aller('bc'); a.js("showBCTab('nouveau')"); p.fill('#bc-fournisseur-txt', 'pièces du sud'); p.click('#ac-bc-fournisseur .ac-item')
    lig = p.locator('#bc-lines tr').nth(0)
    lig.locator('input').nth(0).fill('filtre à huile'); lig.locator('select').nth(0).select_option('1'); lig.locator('select').nth(1).select_option('1')
    lig.locator('input[type=number]').nth(0).fill('4'); lig.locator('input[type=number]').nth(1).fill('650')
    p.click('button[onclick="saveBC(\'valide\')"]'); a.repos(300)
    idbc = a.js("bonsCommande[0].id")
    a.ctx.remove_listener('page', a._fenetre)
    with a.ctx.expect_page() as nv: a.js("voirBC(%d)" % idbc)
    w = nv.value; w.wait_for_timeout(700); bc = w.inner_text('body').replace('\t', ' '); imgs = w.evaluate("[].map.call(document.images,function(i){return [i.complete&&i.naturalWidth>100,i.src.slice(0,22)];})"); w.close()
    a.ctx.on('page', a._fenetre)
    S.verifie('bon de commande imprimé : logo de la société en tête, sans rien télécharger', imgs == [[True, 'data:image/png;base64,']], str(imgs))
    S.verifie('bon de commande imprimé : société en tête, et en pied de page RC, NIF, N° ART, NIS comme sur le papier à en-tête', all(x in bc for x in ['LOGISPRO', 'ZONE INDUSTRIELLE — OUARGLA', 'Tél : 029 00 11 22', 'BON DE COMMANDE', 'BC-0001/26']) and all(x in bc[bc.index('Signature acheteur'):] for x in ['RC N° 30/00-0000001B24', 'NIF : 002430000000001', 'N° ART : 30040000001', 'NIS : 002430040000001']), bc[-500:])
    S.verifie('bon de commande imprimé : fournisseur avec adresse, téléphone, RC, NIF, NIS, AI et ses 2 champs libres', all(x in bc for x in ['SARL PIÈCES DU SUD', "ZONE D'ACTIVITÉ, OUARGLA", 'Tél : 029 71 22 33', 'RC : 30/00-0123456 B 19', 'NIF : 001930012345678', 'NIS : 001930010099999', 'AI : 30010123456', 'RIB : CPA 004 00123 4000123456 78', 'CONTACT : M. KARIM']), bc[:700])
    S.verifie('bon de commande imprimé : date en jour/mois/année, total et montant en lettres', a.js("fmtD(today())") in bc and '2 600,00' in bc.replace('\u00a0', ' ') and 'DEUX MILLE SIX CENTS DINARS' in bc, bc[-400:])
    a.js("showDTab('produits')"); a.aller('donnees'); a.js("showDTab('produits')"); fiche(p, 'prod'); p.fill('#prod-nom', 'FILTRE À HUILE'); p.select_option('#prod-cat', '1'); p.select_option('#prod-unite', '1'); p.click('button[onclick="saveProduit()"]'); a.repos(200)
    a.js("""()=>{ var dt=today(), pr=produits[0];
      function br(f){ bonsReception.push({id:nouvelId(),numero:numBR(),date:dt,fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:true,notes:'',
        lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:1,categorieNom:'Pièces',uniteId:1,uniteAbr:'pce',qte:4,pu:650,total:2600,impactStock:true}],totalHT:2600,totalTVA:494,totalTTC:3094,statut:'valide'}); }
      br(fournisseurs[0]); sauvegarder(); }"""); a.repos(400)
    a.js("""()=>{ var f=fournisseurs[1], pr=produits[0];
      bonsReception.push({id:nouvelId(),numero:numBR(),date:today(),fournisseurId:f.id,fournisseurNom:f.nom,refBC:'',tva:19,avecTva:false,notes:'',
        lignes:[{produitId:pr.id,designation:pr.nom,refFab:'',marque:'',categorieId:1,categorieNom:'Pièces',uniteId:1,uniteAbr:'pce',qte:1,pu:700,total:700,impactStock:true}],totalHT:700,totalTVA:0,totalTTC:700,statut:'valide'}); sauvegarder(); }"""); a.repos(400)
    a.fenetres.clear(); a.js("voirBR(bonsReception.find(function(x){return x.numero==='BR-0001/26';}).id)"); p.wait_for_timeout(700)
    a.fenetres[:] = [x.replace('\t', ' ') for x in a.fenetres]
    S.verifie('bon de réception imprimé : société et coordonnées fiscales du fournisseur', len(a.fenetres) == 1 and all(x in a.fenetres[0] for x in ['LOGISPRO', 'NIF : 002430000000001', 'BON DE RÉCEPTION', 'BR-0001/26', 'SARL PIÈCES DU SUD', 'NIF : 001930012345678', 'AI : 30010123456', 'RIB : CPA 004 00123 4000123456 78']), str(a.fenetres)[:600])
    a.fenetres.clear(); a.js("voirBR(bonsReception.find(function(x){return x.numero==='BR-0002/26';}).id)"); p.wait_for_timeout(700)
    S.verifie('fournisseur sans numéros fiscaux : le bon s\'imprime sans ligne vide ni « RC : » orphelin', len(a.fenetres) == 1 and 'AUTRE FOURNISSEUR' in a.fenetres[0] and a.fenetres[0].count('RC :') == 0 and a.fenetres[0].count('RC N°') == 1 and a.fenetres[0].count('NIF :') == 1, str(a.fenetres)[:500])
    # facture : AI et champs libres du client
    a.aller('donnees'); a.js("showDTab('clients')")
    for c, v in {'nom': 'sarl transport du sud', 'email': 'Compta@Transport.DZ', 'rc': '30/00-0987654 b 15', 'nif': '001530098765432', 'nis': '001530010098765', 'art': '30010987654', 'lib1': 'contact', 'val1': 'mme nadia'}.items(): fiche(p, 'cli'); p.fill('#cli-' + c, v)
    p.click('button[onclick="saveClient()"]'); a.repos(200)
    S.verifie('client : e-mail gardé en minuscules', a.js("clients[0].email") == 'compta@transport.dz' and 'compta@transport.dz' in p.inner_text('#cli-list'), str(a.js("clients[0].email")))
    a.js("""()=>{ var c=clients[0]; factures.push({id:nouvelId(),numero:numFAC(),date:today(),clientId:c.id,clientNom:c.nom,tva:19,avecTva:true,avecRG:false,notes:'',blIds:[],
        lignes:[{designation:'VIDANGE',qte:1,pu:2500,remise:0,total:2500}],totalHT:2500,totalTVA:475,totalTTC:2975,montantPaye:0,paiements:[],statut:'emise'}); sauvegarder(); }"""); a.repos(400)
    a.fenetres.clear(); a.js("voirFAC(factures[0].id)"); p.wait_for_timeout(700)
    fa = a.fenetres[0].replace('\t', ' ') if a.fenetres else ''
    S.verifie('facture imprimée : « AI » et champ libre du client ; numéros de la société en pied de page', all(x in fa for x in ['FAC-0001/26', 'AI: 30010987654', 'CONTACT: MME NADIA', 'NIF: 001530098765432', 'N° ART : 30040000001', 'RC N° 30/00-0000001B24']) and 'ARTICLE' not in fa, fa[:900])

    print('4. Dates et montants')
    S.verifie('fmtD : 2026-12-21 devient 21/12/2026 ; une valeur vide ou autre reste telle quelle', a.js("[fmtD('2026-12-21'),fmtD(''),fmtD(undefined),fmtD('SANS DATE')]") == ['21/12/2026', '', '', 'SANS DATE'])
    S.verifie('fmtN : 1 234 567,50 DA, espaces insécables (le montant ne se coupe pas)', a.js("fmtN(1234567.5)") == '1\u00a0234\u00a0567,50\u00a0DA' and a.js("fmtN(0)") == '0,00\u00a0DA', repr(a.js("fmtN(1234567.5)")))
    a.aller('br'); a.js("showBRTab('journal')"); p.wait_for_timeout(100)
    jj = a.js("fmtD(today())"); iso = a.js("today()")
    S.verifie('journal des BR : date affichée en jour/mois/année, enregistrée en année-mois-jour', jj in p.inner_text('#page-br') and iso not in p.inner_text('#page-br') and all(d['date'] == iso for d in docs(base()['logispro'], 'bonsReception')), p.inner_text('#page-br')[:300])
    a.aller('stock'); a.js("showStockTab('journal')"); p.wait_for_timeout(100)
    S.verifie('journal de stock : date en jour/mois/année', jj in p.inner_text('#stk-list') and iso not in p.inner_text('#stk-list'), p.inner_text('#stk-list')[:200])
    a.fenetres.clear(); a.vider(); a.js("exportPDF('br')"); p.wait_for_timeout(600)
    ex = a.fenetres[0].replace('\u00a0', ' ') if a.fenetres else ''
    S.verifie('export imprimable : dates en jour/mois/année, montants entiers avec « DA »', jj in ex and iso not in ex and '2 600,00 DA' in ex and '700,00 DA' in ex and 'Édité le ' + jj in ex, ex[:500])
    S.verifie('export tableur : dates laissées en année-mois-jour (triables) et aucun reste de mise en forme', a.js("getExportData('br').rows[0][1]") == iso and all('<' not in json.dumps(a.js("m=>getExportData(m)", m), ensure_ascii=False).replace('<IMG SRC=X ONERROR=ALERT(1)>', '').replace('<B>GRAS</B>', '') for m in ['bc', 'br', 'bl', 'devis', 'factures', 'caisse', 'stock']))
    a.aller('parametres'); a.js("showParTab('exercices')"); p.wait_for_timeout(100)
    a.vider(); a.reponses = [True]; p.click('button[onclick="cloturerExerciceCourant()"]'); a.repos(400)
    a.vider(); a.reponses = ['EXERCICE 2027', '30/02/2027', '31/12/2027']; p.click('button[onclick="ouvrirNouvelExercice()"]'); a.repos(200)
    S.verifie('nouvel exercice : le 30 février est refusé', any('DATES INVALIDES' in m for _, m in a.dialogues) and a.js("exercices.length") == 1, str(a.dialogues))
    S.verifie('nouvel exercice : la date est demandée en jour/mois/année', any('JJ/MM/AAAA' in m for _, m in a.dialogues), str(a.dialogues))
    a.vider(); a.reponses = ['EXERCICE 2027', '01/01/2027', '31/12/2027']; p.click('button[onclick="ouvrirNouvelExercice()"]'); a.repos(400)
    S.verifie('nouvel exercice saisi en 01/01/2027 – 31/12/2027 : enregistré en 2027-01-01 – 2027-12-31', a.js("exercices.length") == 2 and a.js("[exercices[1].dateDebut,exercices[1].dateFin,exercices[1].annee]") == ['2027-01-01', '2027-12-31', 2027], str(a.dialogues))
    S.verifie('liste des exercices : dates en jour/mois/année', '01/01/2027' in p.inner_text('#page-parametres') and '31/12/2027' in p.inner_text('#page-parametres'), p.inner_text('#page-parametres')[:300])

    print('5. Tous les écrans : icônes, textes, largeur')
    p.set_viewport_size({'width': 1366, 'height': 800})
    pb, nb, larges, titres = tour(a)
    S.verifie('aucun pictogramme, aucune balise en clair, aucune icône sans dessin, aucun bouton sans nom (%d icônes vues)' % nb, not pb and nb > 150, ' / '.join(pb[:6]))
    S.verifie('le titre en haut suit l\'écran ouvert, un seul bouton de menu actif', not titres, ' / '.join(titres))
    S.verifie('écran de 1366 px : aucune page ne dépasse en largeur', not larges, ' / '.join(larges))
    p.set_viewport_size({'width': 1920, 'height': 1000}); pb2, nb2, larges2, _ = tour(a)
    S.verifie('écran de 1920 px (celui du PC) : mêmes contrôles', not pb2 and not larges2, ' / '.join((pb2 + larges2)[:6]))
    p.set_viewport_size({'width': 1024, 'height': 700}); pb3, nb3, larges3, _ = tour(a)
    S.verifie('petit écran de 1024 px : aucune page ne dépasse en largeur', not larges3, ' / '.join(larges3))
    p.set_viewport_size({'width': 1366, 'height': 800})
    polices = a.js("document.fonts.ready.then(function(){var l=[];document.fonts.forEach(function(f){l.push(f.family.replace(/\"/g,'')+' '+f.weight+' '+f.status);});return l.sort();})")
    S.verifie('les polices de l\'application sont chargées depuis le site, aucune en erreur', sum(1 for x in polices if x.endswith('loaded')) >= 5 and not [x for x in polices if x.endswith('error')] and a.js("getComputedStyle(document.body).fontFamily").startswith('Archivo'), str(polices))
    S.verifie('aucun message de l\'application ne contient de balise ni de pictogramme', not a.js("(l)=>l.filter(function(m){return /<i |class=|\\p{Extended_Pictographic}/u.test(m);})", [m for _, m in a.dialogues]), str(a.dialogues)[:300])
    a.fenetres.clear()
    for fn in ["voirBC(bonsCommande[0].id)", "voirBR(bonsReception[0].id)", "voirFAC(factures[0].id)", "exportPDF('stock')", "exportPDF('factures')", "consulterExercice(1)"]:
        a.js(fn); p.wait_for_timeout(500)
    S.verifie('les 6 impressions ne contiennent ni balise en clair ni pictogramme', len(a.fenetres) == 6 and not a.js("(l)=>l.filter(function(m){return /<i |class=\"|ERREUR|\\p{Extended_Pictographic}/u.test(m);})", a.fenetres), str([x[:80] for x in a.fenetres]))
    S.verifie('aucune erreur de script sur le poste A', not a.erreurs, ' / '.join(a.erreurs[:5]))

    print('5 bis. Tableaux alignés ; journal de caisse')
    COLONNES = r"""()=>{ var pb=[];
      [].forEach.call(document.querySelectorAll('.page.active table'),function(t){
        var th=t.querySelector('thead tr'); if(!th) return;
        var n=[].reduce.call(th.children,function(a,c){return a+(c.colSpan||1);},0);
        [].forEach.call(t.querySelectorAll('tbody tr'),function(tr,i){
          var m=[].reduce.call(tr.children,function(a,c){return a+(c.colSpan||1);},0);
          if(m!==n) pb.push((t.querySelector('tbody').id||th.textContent.trim().slice(0,30))+' : en-tête '+n+' colonnes, ligne '+(i+1)+' : '+m);
        });
      });
      return pb; }"""
    a.js("""()=>{ var c=clients[0], d=today();
      comptesCaisse.push({id:nouvelId(),nom:'BANQUE CPA',type:'banque',soldeInit:0});
      var caisse=comptesCaisse[0].id, banque=comptesCaisse[1].id, n=0;
      function op(o){ operationsCaisse.push(Object.assign({id:nouvelId()+(n++),date:d,categorie:'DIVERS',mode:'ESPÈCES',libelle:'ESSAI '+n,tiers:'',ref:''},o)); }
      op({date:'2026-01-05',compteId:caisse,type:'encaissement',montant:1000.10});
      op({date:'2026-01-05',compteId:caisse,type:'decaissement',montant:300.20});
      op({date:'2026-01-06',compteId:caisse,compteDestId:banque,type:'virement',montant:200});
      op({date:'2026-01-06',compteId:banque,type:'encaissement',montant:50});
      devis.push({id:nouvelId(),numero:numDV(),date:d,dateExpiration:d,clientId:c.id,clientNom:c.nom,lignes:[{designation:'VIDANGE',qte:1,pu:2000,remise:0,total:2000}],totalHT:2000,totalTVA:0,totalTTC:2000,avecTva:false,tva:19,statut:'en_cours',notes:''});
      sauvegarder(); }"""); a.repos(400)
    decal = []
    for pg, (f, tabs) in ONGLETS.items():
        a.aller(pg)
        for tb in (tabs or [None]):
            if tb: a.js("([f,t])=>window[f](t)", [f, tb])
            p.wait_for_timeout(50); decal += ['%s/%s — %s' % (pg, tb, x) for x in a.js(COLONNES)]
    a.js("allerPage('br');showBRTab('journal');showBRJournalTab('dettes')"); p.wait_for_timeout(60); decal += ['br/dettes — ' + x for x in a.js(COLONNES)]
    S.verifie('dans tous les tableaux, chaque ligne a autant de colonnes que son en-tête', not decal, ' / '.join(sorted(set(decal))[:6]))
    def journal():
        return a.js("[].map.call(document.querySelectorAll('#caj-list tr'),function(tr){var c=tr.children;return [c[1].textContent.replace(/\\s+/g,' ').trim()+(c[1].querySelector('.ic-arrow-right')?' (flèche)':''),c[8].textContent.replace(/\\s/g,' ').trim(),c[9].textContent.replace(/\\s/g,' ').trim(),c[10].textContent.replace(/\\s/g,' ').trim()];})")
    a.aller('caisse'); a.js("showCaisseTab('journal')"); p.wait_for_timeout(100)
    S.verifie('journal de caisse : entrée, sortie et solde du compte après chaque opération',
              journal() == [['BANQUE CPA', '50,00 DA', '—', '250,00 DA'], ['CAISSE PRINCIPALE BANQUE CPA (flèche)', '200,00 DA', '—', '200,00 DA'], ['CAISSE PRINCIPALE', '—', '300,20 DA', '699,90 DA'], ['CAISSE PRINCIPALE', '1 000,10 DA', '—', '1 000,10 DA']], str(journal()))
    p.select_option('#caj-compte', str(a.js("comptesCaisse[0].id"))); p.wait_for_timeout(100)
    S.verifie('journal filtré sur la caisse : le virement sortant passe en sortie, solde de la caisse 499,90',
              journal()[0] == ['CAISSE PRINCIPALE BANQUE CPA (flèche)', '—', '200,00 DA', '499,90 DA'] and len(journal()) == 3, str(journal()))
    p.select_option('#caj-compte', str(a.js("comptesCaisse[1].id"))); p.wait_for_timeout(100)
    S.verifie('journal filtré sur la banque : le même virement est une entrée, solde de la banque 200',
              journal() == [['BANQUE CPA', '50,00 DA', '—', '250,00 DA'], ['CAISSE PRINCIPALE BANQUE CPA (flèche)', '200,00 DA', '—', '200,00 DA']], str(journal()))
    S.verifie('le dernier solde du journal est bien le solde du compte', a.js("[getSoldeCompte(comptesCaisse[0].id),getSoldeCompte(comptesCaisse[1].id)].map(arr2)") == [499.9, 250], str(a.js("[getSoldeCompte(comptesCaisse[0].id),getSoldeCompte(comptesCaisse[1].id)]")))
    p.select_option('#caj-compte', ''); a.aller('donnees'); a.js("showDTab('produits')"); p.wait_for_timeout(80)
    S.verifie('liste des produits : une colonne par niveau de prix, les boutons sous « Actions »', a.js("(function(){var tr=document.querySelector('#prod-list tr');return [tr.children.length,tr.children[8].textContent.trim(),tr.lastElementChild.querySelectorAll('button').length];})()") == [12, '25 %', 2], str(a.js("document.querySelector('#prod-list tr').innerText")))
    S.verifie('aucune erreur de script après ces contrôles', not a.erreurs, ' / '.join(a.erreurs[:5]))

    print('6. Menu selon le rôle')
    def menu(x): return x.js("[[].filter.call(document.querySelectorAll('.nav-btn[data-page]'),function(e){return e.style.display!=='none';}).map(function(e){return e.dataset.page;}),[].filter.call(document.querySelectorAll('.nav-bloc'),function(e){return e.style.display!=='none'&&e.querySelector('.nav-groupe');}).map(function(e){return e.querySelector('.nav-groupe').textContent.trim();})]")
    S.verifie('lecture seule : accueil et rapports ; les rubriques vides (Achats, Ventes, Réglages) sont masquées', menu(b) == [['dashboard', 'rapports'], ['Suivi']], str(menu(b)))
    idB = a.js("utilisateurs.find(function(u){return u.uid==='uidCaisse';}).id")
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); p.click('button[onclick="editUtilisateur(%d)"]' % idB); p.select_option('#usr-role', 'magasinier'); p.click('button[onclick="saveUtilisateur()"]'); a.repos(500)
    S.verifie('le poste devient magasinier sans recharger : Achats et Suivi apparaissent, Ventes reste masquée', menu(b) == [['dashboard', 'bc', 'br', 'stock'], ['Achats', 'Suivi']], str(menu(b)))
    pbB = []
    for pg in ['dashboard', 'bc', 'br', 'stock']:
        b.aller(pg); b.page.wait_for_timeout(60); r = b.js(SCRUTE); pbB += r['pb']
    S.verifie('écrans du magasinier : mêmes contrôles, aucune erreur de script', not pbB and not b.erreurs, ' / '.join(pbB[:4] + b.erreurs[:3]))

    print('7. Téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir(); tp = t.page
    tp.wait_for_selector('#login-user', state='visible'); tp.wait_for_timeout(300)
    S.verifie('téléphone, connexion : rien ne dépasse, bouton et champs visibles', t.js("document.documentElement.scrollWidth-window.innerWidth") <= 1 and tp.is_visible('#login-btn') and tp.is_visible('#login-pass'))
    t.connexion('patron@essai.dz', 'secret1'); t.repos(300)
    def menu_x(): return t.js("Math.round(document.querySelector('.navbar').getBoundingClientRect().right)")
    S.verifie('téléphone : le menu est rangé hors de l\'écran, le bouton ☰ est visible', menu_x() <= 0 and tp.is_visible('.btn-menu') and not t.js("document.body.classList.contains('menu-ouvert')"), str(menu_x()))
    S.verifie('téléphone : la barre du haut tient dans l\'écran', t.js("(function(){var b=document.querySelector('.barre');return b.scrollWidth<=b.clientWidth+1&&b.getBoundingClientRect().width<=window.innerWidth;})()"))
    tp.click('.btn-menu'); tp.wait_for_timeout(400)
    S.verifie('téléphone : ☰ ouvre le menu', menu_x() > 200 and t.js("document.body.classList.contains('menu-ouvert')") and tp.is_visible('.nav-btn[data-page="caisse"]'), str(menu_x()))
    S.verifie('téléphone : les lignes du menu sont assez hautes pour le doigt', t.js("Math.min.apply(null,[].map.call(document.querySelectorAll('.nav-btn'),function(e){return e.getBoundingClientRect().height;}))") >= 36, str(t.js("[].map.call(document.querySelectorAll('.nav-btn'),function(e){return e.getBoundingClientRect().height;})")))
    tp.click('.nav-btn[data-page="caisse"]'); tp.wait_for_timeout(400)
    S.verifie('téléphone : choisir une ligne ouvre l\'écran et referme le menu', t.js("[document.getElementById('titre-page').textContent,document.body.classList.contains('menu-ouvert')]") == ['Caisse', False] and menu_x() <= 0 and tp.is_visible('#page-caisse'), str(t.js("[document.getElementById('titre-page').textContent,document.body.classList.contains('menu-ouvert')]")))
    tp.click('.btn-menu'); tp.wait_for_timeout(350); tp.mouse.click(380, 400); tp.wait_for_timeout(350)
    S.verifie('téléphone : toucher à côté du menu le referme', not t.js("document.body.classList.contains('menu-ouvert')") and menu_x() <= 0)
    pbT, nbT, largesT, titresT = tour(t)
    S.verifie('téléphone (400 px) : aucune page ne dépasse en largeur', not largesT, ' / '.join(largesT[:8]))
    S.verifie('téléphone : icônes et textes corrects sur tous les écrans, aucune erreur de script', not pbT and not titresT and not t.erreurs, ' / '.join(pbT[:4] + titresT[:2] + t.erreurs[:3]))
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('donnees'); t.js("showDTab('fournisseurs')"); t.js("editFournisseur(%d)" % idF); tp.wait_for_timeout(150)
    S.verifie('téléphone : la fiche fournisseur montre les champs fiscaux, chacun assez large pour être lu', t.js("Math.min.apply(null,['rc','nif','nis','art','val1','val2'].map(function(c){return document.getElementById('four-'+c).getBoundingClientRect().width;}))") >= 140, str(t.js("['rc','nif','nis','art','lib1','val1','lib2','val2'].map(function(c){return Math.round(document.getElementById('four-'+c).getBoundingClientRect().width);})")))
    tp.screenshot(path='tel_fournisseur.png', full_page=True)
    t.js("allerPage('br');showBRTab('nouveau');addBRLine&&addBRLine()"); tp.wait_for_timeout(200); tp.screenshot(path='tel_br_saisie.png', full_page=True)
    t.js("allerPage('rapports');showRapTab('ca')"); tp.wait_for_timeout(200); tp.screenshot(path='tel_rapports.png', full_page=True)
    t.js("allerPage('stock');showStockTab('journal')"); tp.wait_for_timeout(200); tp.screenshot(path='tel_stock.png', full_page=True)
    nav.close()
sys.exit(0 if S.bilan() else 1)
