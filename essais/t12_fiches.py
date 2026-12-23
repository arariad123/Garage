# Essai 12 : données de base — la liste d'abord, la saisie dans une fenêtre ouverte par le bouton « Nouveau … ».
import sys, json
from outils import *
S = Suite()
base_vide()

def docs(table):
    return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]

FICHES = [('cat', 'categories', 'Nouvelle catégorie', 'Modifier la catégorie'), ('uni', 'unites', 'Nouvelle unité', "Modifier l'unité"),
          ('four', 'fournisseurs', 'Nouveau fournisseur', 'Modifier le fournisseur'), ('cli', 'clients', 'Nouveau client', 'Modifier le client'),
          ('prod', 'produits', 'Nouveau produit', 'Modifier le produit'), ('svc', 'services', 'Nouveau service', 'Modifier le service'),
          ('veh', 'vehicules', 'Nouveau véhicule', 'Modifier le véhicule')]
BOITE = """(p)=>{var b=document.querySelector('#fiche-'+p+' .modal-box').getBoundingClientRect(), pied=document.querySelector('#fiche-'+p+' .fiche-pied').getBoundingClientRect(),
  tete=document.querySelector('#fiche-'+p+' .modal-header').getBoundingClientRect(), bt=[].map.call(document.querySelectorAll('#fiche-'+p+' .fiche-pied .btn'),function(x){return x.getBoundingClientRect().height;});
  return {dedans:b.left>=-0.5&&b.right<=innerWidth+0.5&&b.top>=-0.5&&b.bottom<=innerHeight+0.5, pied:pied.bottom<=innerHeight+0.5&&pied.height>30, tete:tete.top>=-0.5,
          large:document.documentElement.scrollWidth-innerWidth, boutons:Math.min.apply(null,bt), l:Math.round(b.width), h:Math.round(b.height)};}"""
ACTIF = "(function(){var a=document.activeElement;return a?(a.id||a.getAttribute('onclick')||a.className||a.tagName):'';})()"

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'A').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()

    print('1. La liste d\'abord')
    a.aller('donnees')
    etat = {}
    for pref, onglet, nouveau, modif in FICHES:
        a.js("showDTab('%s')" % onglet); p.wait_for_timeout(60)
        etat[pref] = [p.is_visible('#%s-list' % pref), p.is_visible('#%s-nouveau' % pref), p.inner_text('#%s-nouveau' % pref).strip(), p.is_visible('#fiche-%s' % pref),
                      a.js("(p)=>[].filter.call(document.querySelectorAll('#dsec-'+p+' input:not([type=hidden]), #dsec-'+p+' select'),function(e){return e.offsetParent!==null;}).map(function(e){return e.id;})", onglet)]
    S.verifie('les 7 écrans montrent la liste et le bouton « Nouveau … », la fiche est fermée', all(v[0] and v[1] and not v[3] for v in etat.values()), str(etat))
    S.verifie('libellé du bouton sur chaque écran', [etat[f[0]][2] for f in FICHES] == [f[2] for f in FICHES], str([etat[f[0]][2] for f in FICHES]))
    S.verifie('à l\'écran il ne reste que les champs de recherche et de filtre', {k: v[4] for k, v in etat.items()} == {'cat': ['cat-search'], 'uni': ['uni-search'], 'four': ['four-search'], 'cli': ['cli-search'],
              'prod': ['prod-search', 'prod-filter-cat'], 'svc': ['svc-search'], 'veh': ['veh-search', 'veh-filter-cli-txt']}, str({k: v[4] for k, v in etat.items()}))

    print('2. Nouveau fournisseur : ouverture, annulation, contrôles')
    a.js("showDTab('fournisseurs')"); avant = json.dumps(base(), sort_keys=True)
    p.click('#four-nouveau'); p.wait_for_timeout(120)
    S.verifie('le bouton ouvre la fenêtre « Nouveau fournisseur », curseur dans le nom, champs vides', p.is_visible('#fiche-four') and p.inner_text('#fiche-four-titre') == 'Nouveau fournisseur' and a.js(ACTIF) == 'four-nom'
              and all(p.input_value('#four-' + c) == '' for c in ['nom', 'tel', 'adresse', 'email', 'rc', 'nif', 'nis', 'art', 'lib1', 'val1', 'lib2', 'val2', 'id']), a.js(ACTIF))
    r = a.js(BOITE, 'four')
    S.verifie('PC (1366 px) : la fenêtre tient dans l\'écran, les boutons sont visibles, la page ne dépasse pas', r['dedans'] and r['pied'] and r['large'] <= 1, str(r))
    S.verifie('boutons dans l\'ordre « Enregistrer » puis « Annuler »', a.js("[].map.call(document.querySelectorAll('#fiche-four .fiche-pied .btn'),function(b){return b.textContent.trim();})") == ['Enregistrer', 'Annuler'])
    a.vider(); p.click('#fiche-four .fiche-pied .btn-secondary'); p.wait_for_timeout(120)
    S.verifie('« Annuler » sans rien avoir saisi : la fenêtre se ferme sans question, le curseur revient sur le bouton', not p.is_visible('#fiche-four') and not a.dialogues and a.js(ACTIF) == 'four-nouveau', str(a.dialogues) + a.js(ACTIF))
    p.click('#four-nouveau'); p.fill('#four-nom', 'essai abandonné'); p.fill('#four-nif', '001930000000001')
    a.vider(); a.reponses = [False]; p.keyboard.press('Escape'); p.wait_for_timeout(120)
    S.verifie('Échap après une saisie : question posée ; refus = la fenêtre reste, la saisie aussi', p.is_visible('#fiche-four') and p.input_value('#four-nom') == 'ESSAI ABANDONNÉ' and p.input_value('#four-nif') == '001930000000001'
              and len(a.dialogues) == 1 and a.dialogues[0][0] == 'confirm' and 'FERMER SANS ENREGISTRER' in a.dialogues[0][1], str(a.dialogues))
    a.vider(); a.reponses = [False]; p.click('#fiche-four .modal-close'); p.wait_for_timeout(120)
    S.verifie('la croix pose la même question', p.is_visible('#fiche-four') and len(a.dialogues) == 1 and 'FERMER SANS ENREGISTRER' in a.dialogues[0][1], str(a.dialogues))
    a.vider(); a.reponses = [True]; p.click('#fiche-four .fiche-pied .btn-secondary'); p.wait_for_timeout(120)
    S.verifie('« Annuler » accepté : fenêtre fermée, fiche vidée, rien n\'est créé', not p.is_visible('#fiche-four') and p.input_value('#four-nom') == '' and p.input_value('#four-nif') == '' and a.js("fournisseurs.length") == 0)
    p.click('#four-nouveau'); a.vider(); p.click('button[onclick="saveFournisseur()"]'); p.wait_for_timeout(120)
    S.verifie('enregistrer sans nom : « NOM REQUIS », la fenêtre reste ouverte', a.dernier() == ['NOM REQUIS.'] and p.is_visible('#fiche-four') and a.js("fournisseurs.length") == 0, str(a.dernier()))
    p.keyboard.press('Escape'); p.wait_for_timeout(120)
    a.repos(200)
    S.verifie('ouvrir, saisir puis abandonner n\'envoie rien en ligne', json.dumps(base(), sort_keys=True) == avant and a.js("MOTEUR.enAttente()") == 0)
    p.click('#four-nouveau'); p.click('#fiche-four label[for="four-tel"]')
    S.verifie('un clic sur un libellé place le curseur dans son champ', a.js(ACTIF) == 'four-tel', a.js(ACTIF))
    # la touche Tab ne sort pas de la fenêtre
    dehors = []
    for i in range(22):
        p.keyboard.press('Tab')
        if not a.js("document.querySelector('#fiche-four .modal-box').contains(document.activeElement)"): dehors.append(i)
    p.focus('#fiche-four .modal-close'); p.keyboard.press('Shift+Tab'); arr = a.js(ACTIF)
    S.verifie('clavier : Tab fait le tour de la fenêtre sans en sortir, Maj+Tab depuis le début va au dernier bouton', not dehors and arr == "fermerFiche('four')" and a.js("document.activeElement.textContent.trim()") == 'Annuler', str(dehors) + ' ' + arr)
    p.keyboard.press('Escape'); p.wait_for_timeout(100)

    print('3. Créer, modifier')
    p.click('#four-nouveau'); p.fill('#four-nom', 'sarl larchi'); p.fill('#four-tel', '05 50 55 55 55'); p.fill('#four-adresse', 'hmd'); p.fill('#four-rc', '30/00-0123456 b 19'); p.fill('#four-nif', '001930012345678')
    a.vider(); p.dblclick('button[onclick="saveFournisseur()"]'); a.repos(300)
    f = docs('fournisseurs')
    S.verifie('enregistrer (même en double clic) : une seule fiche créée en ligne, sans message', len(f) == 1 and f[0]['nom'] == 'SARL LARCHI' and f[0]['nif'] == '001930012345678' and not a.dialogues, str(f) + str(a.dialogues))
    S.verifie('la fenêtre se referme, la ligne est dans la liste, le curseur revient sur « Nouveau fournisseur »', not p.is_visible('#fiche-four') and 'SARL LARCHI' in p.inner_text('#four-list') and a.js(ACTIF) == 'four-nouveau', a.js(ACTIF))
    S.verifie('liste : le téléphone, le RC et le NIF restent sur une ligne', a.js("[].filter.call(document.querySelectorAll('#four-list td'),function(t){return getComputedStyle(t).whiteSpace==='nowrap';}).map(function(t){return t.textContent;})")[:3] == ['05 50 55 55 55', '30/00-0123456 B 19', '001930012345678'],
              str(a.js("[].map.call(document.querySelectorAll('#four-list td'),function(t){return getComputedStyle(t).whiteSpace+':'+t.textContent;})")))
    idF = f[0]['id']
    p.click('button[onclick="editFournisseur(%d)"]' % idF); p.wait_for_timeout(120)
    S.verifie('le crayon ouvre « Modifier le fournisseur » avec les valeurs de la fiche', p.is_visible('#fiche-four') and p.inner_text('#fiche-four-titre') == 'Modifier le fournisseur' and p.input_value('#four-nom') == 'SARL LARCHI'
              and p.input_value('#four-tel') == '05 50 55 55 55' and p.input_value('#four-rc') == '30/00-0123456 B 19' and p.input_value('#four-id') == str(idF))
    a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(120)
    S.verifie('fermer une modification sans rien changer : pas de question, le curseur revient sur le crayon de la ligne', not p.is_visible('#fiche-four') and not a.dialogues and a.js(ACTIF) == 'editFournisseur(%d)' % idF, str(a.dialogues) + a.js(ACTIF))
    p.click('button[onclick="editFournisseur(%d)"]' % idF); p.fill('#four-tel', '029 00 00 00')
    a.vider(); a.reponses = [True]; p.click('#fiche-four .modal-close'); a.repos(200)
    S.verifie('modification abandonnée : la fiche en ligne n\'a pas changé', docs('fournisseurs')[0]['tel'] == '05 50 55 55 55' and len(a.dialogues) == 1)
    p.click('button[onclick="editFournisseur(%d)"]' % idF); p.fill('#four-tel', '029 71 22 33'); p.fill('#four-email', 'Contact@Larchi.DZ')
    a.vider(); p.click('button[onclick="saveFournisseur()"]'); a.repos(300)
    f = docs('fournisseurs')
    S.verifie('modification enregistrée : même fiche, nouvelles valeurs, fenêtre refermée', len(f) == 1 and f[0]['id'] == idF and f[0]['tel'] == '029 71 22 33' and f[0]['email'] == 'contact@larchi.dz' and f[0]['nif'] == '001930012345678'
              and not p.is_visible('#fiche-four') and '029 71 22 33' in p.inner_text('#four-list') and not a.dialogues, str(f))
    p.click('#four-nouveau'); p.wait_for_timeout(100)
    S.verifie('après une modification, « Nouveau fournisseur » ouvre une fiche vide (rien ne reste de la précédente)', p.inner_text('#fiche-four-titre') == 'Nouveau fournisseur' and all(p.input_value('#four-' + c) == '' for c in ['nom', 'tel', 'email', 'rc', 'nif', 'id']))
    p.keyboard.press('Escape')
    p.fill('#four-search', 'larchi'); p.wait_for_timeout(60); t1 = p.inner_text('#four-list'); p.fill('#four-search', 'zzz'); p.wait_for_timeout(60); t2 = p.inner_text('#four-list')
    p.click('#dsec-fournisseurs .filters .btn'); p.wait_for_timeout(60)
    S.verifie('la recherche et « Réinitialiser » fonctionnent toujours', 'SARL LARCHI' in t1 and 'AUCUN FOURNISSEUR' in t2 and 'SARL LARCHI' in p.inner_text('#four-list') and p.input_value('#four-search') == '')

    print('4. Les sept fiches')
    res = {}
    def creer(pref, onglet, remplir, enreg):
        a.js("showDTab('%s')" % onglet); p.click('#%s-nouveau' % pref); p.wait_for_timeout(80)
        titre = p.inner_text('#fiche-%s-titre' % pref); remplir(); a.vider(); p.click('#fiche-%s button[onclick="%s()"]' % (pref, enreg)); a.repos(200)
        res[pref] = [titre, p.is_visible('#fiche-%s' % pref), a.dialogues[:]]
    creer('cat', 'categories', lambda: (p.fill('#cat-nom', 'accessoires'), p.select_option('#cat-impact', '1')), 'saveCategorie')
    creer('uni', 'unites', lambda: (p.fill('#uni-nom', 'carton'), p.fill('#uni-abr', 'ctn')), 'saveUnite')
    creer('cli', 'clients', lambda: (p.fill('#cli-nom', 'sarl transport du sud'), p.fill('#cli-tel', '0661 00 11 22'), p.fill('#cli-rib', 'cpa 004 00123 4000123456 78'), p.fill('#cli-nif', '001530098765432')), 'saveClient')
    creer('prod', 'produits', lambda: (p.fill('#prod-nom', 'filtre à huile'), p.select_option('#prod-cat', '1'), p.fill('#prod-ref', 'w712/75'), p.fill('#prod-marque', 'mann'), p.select_option('#prod-unite', '1'),
                                       p.fill('#prod-stockmin', '4'), p.fill('#prod-niv1', '0'), p.fill('#prod-niv2', '12.5'), p.fill('#prod-niv3', '10')), 'saveProduit')
    creer('svc', 'services', lambda: (p.fill('#svc-nom', 'vidange'), p.fill('#svc-duree', '45'), p.fill('#svc-prix', '2500'), p.fill('#svc-desc', 'huile et filtre')), 'saveService')
    creer('veh', 'vehicules', lambda: (p.fill('#veh-mat', '12345-116-16'), p.fill('#veh-marque', 'toyota'), p.fill('#veh-modele', 'hilux'), p.fill('#veh-annee', '2019'), p.fill('#veh-km', '85000'), p.click('#veh-client-txt'), p.click('#ac-veh-client .ac-item')), 'saveVehicule')
    creer('veh', 'vehicules', lambda: (p.fill('#veh-mat', '54321-120-30'), p.fill('#veh-marque', 'renault')), 'saveVehicule'); res['veh2'] = res['veh']
    S.verifie('chaque fenêtre porte son titre « Nouveau … / Nouvelle … » et se referme après l\'enregistrement, sans message',
              [res[f[0]][0] for f in FICHES if f[0] != 'four'] == [f[2] for f in FICHES if f[0] != 'four'] and all(not v[1] and not v[2] for v in res.values()), str(res))
    c, u, cl, pr, sv, ve = docs('categories'), docs('unites'), docs('clients'), docs('produits'), docs('services'), sorted(docs('vehicules'), key=lambda d: d['matricule'])
    S.verifie('catégorie, unité, client, produit, service et véhicules enregistrés en ligne avec leurs champs',
              any(x['nom'] == 'ACCESSOIRES' and x['impact'] is True for x in c) and any(x['nom'] == 'CARTON' and x['abr'] == 'CTN' for x in u)
              and len(cl) == 1 and cl[0]['nom'] == 'SARL TRANSPORT DU SUD' and cl[0]['rib'] == 'CPA 004 00123 4000123456 78' and cl[0]['nif'] == '001530098765432'
              and len(pr) == 1 and pr[0]['nom'] == 'FILTRE À HUILE' and pr[0]['code'] == 'P00001' and pr[0]['categorieId'] == 1 and pr[0]['uniteId'] == 1 and pr[0]['refFab'] == 'W712/75' and pr[0]['stockMin'] == 4
              and [pr[0]['niv1'], pr[0]['niv2'], pr[0]['niv3']] == [0, 12.5, 10]
              and len(sv) == 1 and sv[0]['nom'] == 'VIDANGE' and sv[0]['duree'] == 45 and sv[0]['prix'] == 2500 and sv[0]['desc'] == 'HUILE ET FILTRE'
              and len(ve) == 2 and ve[0]['matricule'] == '12345-116-16' and ve[0]['marque'] == 'TOYOTA' and ve[0]['km'] == 85000 and ve[0]['clientId'] == cl[0]['id'] and ve[1]['clientId'] is None,
              str([c[-1:], u[-1:], cl, pr, sv, ve])[:900])
    titres = {}
    for pref, onglet, nouveau, modif in FICHES:
        a.js("showDTab('%s')" % onglet)
        p.click('#%s-list tr:last-child button[onclick^="edit"]' % pref); p.wait_for_timeout(80)
        titres[pref] = [p.inner_text('#fiche-%s-titre' % pref), p.is_visible('#fiche-%s' % pref), p.input_value('#%s-id' % pref) != '']
        a.vider(); p.keyboard.press('Escape'); p.wait_for_timeout(80); titres[pref] += [p.is_visible('#fiche-%s' % pref), a.dialogues[:]]
    S.verifie('le crayon de chaque liste ouvre la fenêtre « Modifier … » ; Échap la referme sans question', all(titres[f[0]] == [f[3], True, True, False, []] for f in FICHES), str(titres))

    print('5. Corrections relevées pendant le contrôle')
    idP = pr[0]['id']
    a.js("showDTab('produits')"); p.click('button[onclick="editProduit(%d)"]' % idP); p.wait_for_timeout(80)
    S.verifie('produit : un niveau de prix à 0 % revient à 0 dans la fiche (il revenait à 25)', [p.input_value('#prod-niv1'), p.input_value('#prod-niv2'), p.input_value('#prod-niv3')] == ['0', '12.5', '10'],
              str([p.input_value('#prod-niv1'), p.input_value('#prod-niv2'), p.input_value('#prod-niv3')]))
    S.verifie('produit : la fiche en modification rappelle le stock actuel', 'STOCK ACTUEL : 0' in p.inner_text('#prod-stock-info'), p.inner_text('#prod-stock-info'))
    p.fill('#prod-marque', 'mann filter'); a.vider(); p.click('button[onclick="saveProduit()"]'); a.repos(200)
    pr = docs('produits')
    S.verifie('produit modifié : le niveau 0 % est gardé, le code ne change pas', len(pr) == 1 and pr[0]['niv1'] == 0 and pr[0]['marque'] == 'MANN FILTER' and pr[0]['code'] == 'P00001' and not a.dialogues, str(pr))
    p.click('#prod-nouveau'); p.wait_for_timeout(80)
    S.verifie('nouveau produit : valeurs de départ (stock min 2, niveaux 25 / 20 / 15), listes à jour', [p.input_value('#prod-stockmin'), p.input_value('#prod-niv1'), p.input_value('#prod-niv2'), p.input_value('#prod-niv3')] == ['2', '25', '20', '15']
              and p.inner_text('#prod-stock-info') == '' and 'ACCESSOIRES' in p.inner_text('#prod-cat') and 'CARTON' in p.inner_text('#prod-unite'), p.inner_text('#prod-cat'))
    p.keyboard.press('Escape')
    a.js("showDTab('vehicules')")
    p.click('button[onclick="editVehicule(%d)"]' % ve[1]['id']); p.fill('#veh-mat', '12345-116-16'); a.vider(); p.click('button[onclick="saveVehicule()"]'); p.wait_for_timeout(150)
    S.verifie('véhicule : en modification, prendre le matricule d\'un autre véhicule est refusé', len(a.dernier()) == 1 and a.dernier()[0].startswith('CE MATRICULE EXISTE DÉJÀ') and p.is_visible('#fiche-veh') and sorted(x['matricule'] for x in docs('vehicules')) == ['12345-116-16', '54321-120-30'], str(a.dernier()))
    p.fill('#veh-mat', '54321-120-30'); p.fill('#veh-km', '12000'); a.vider(); p.click('button[onclick="saveVehicule()"]'); a.repos(200)
    S.verifie('véhicule : modifier une fiche en gardant son matricule fonctionne', not a.dialogues and not p.is_visible('#fiche-veh') and [x['km'] for x in docs('vehicules') if x['matricule'] == '54321-120-30'] == [12000], str(a.dialogues))

    print('6. Changement d\'écran, second poste')
    a.js("showDTab('clients')"); p.click('#cli-nouveau'); p.fill('#cli-nom', 'saisie en cours')
    a.vider(); a.js("showDTab('produits')"); p.wait_for_timeout(80)
    S.verifie('changer d\'onglet referme la fenêtre et vide la fiche', not p.is_visible('#fiche-cli') and p.input_value('#cli-nom') == '' and a.js("ficheOuverte") is None and p.is_visible('#prod-list'))
    p.click('#prod-nouveau'); p.fill('#prod-nom', 'saisie en cours'); a.js("allerPage('stock')"); p.wait_for_timeout(80)
    S.verifie('quitter « Données de base » referme la fenêtre', a.js("ficheOuverte") is None and p.input_value('#prod-nom') == '' and p.is_visible('#page-stock'))
    a.aller('donnees'); a.js("showDTab('produits')")
    S.verifie('au retour, la liste est affichée et la fenêtre est fermée', p.is_visible('#prod-list') and not p.is_visible('#fiche-prod'))
    b = Poste(nav, 'B').ouvrir().connexion('patron@essai.dz', 'secret1'); pb = b.page; b.repos()
    a.js("showDTab('fournisseurs')"); p.click('#four-nouveau'); p.fill('#four-nom', 'saisie de a'); p.fill('#four-nif', '001930000000009')
    b.aller('donnees'); b.js("showDTab('fournisseurs')"); pb.click('#four-nouveau'); pb.fill('#four-nom', 'fournisseur de b'); pb.click('button[onclick="saveFournisseur()"]'); b.repos(900)
    S.verifie('pendant une saisie chez A, l\'arrivée d\'une fiche d\'un autre poste ne touche pas à sa fenêtre', p.is_visible('#fiche-four') and p.input_value('#four-nom') == 'SAISIE DE A' and p.input_value('#four-nif') == '001930000000009' and a.js("fournisseurs.length") == 2)
    a.vider(); p.click('button[onclick="saveFournisseur()"]'); a.repos(600)
    S.verifie('A enregistre : sa liste montre les trois fournisseurs, B la reçoit aussi', all(x in p.inner_text('#four-list') for x in ['SARL LARCHI', 'FOURNISSEUR DE B', 'SAISIE DE A']) and b.js("fournisseurs.length") == 3 and len(docs('fournisseurs')) == 3)
    idB = b.js("fournisseurs.find(function(x){return x.nom==='FOURNISSEUR DE B';}).id")
    p.click('button[onclick="editFournisseur(%d)"]' % idB); p.fill('#four-tel', '0770 11 22 33')
    b.vider(); pb.click('button[onclick="deleteFournisseur(%d)"]' % idB); b.repos(900)
    a.vider(); p.click('button[onclick="saveFournisseur()"]'); a.repos(600)
    S.verifie('fiche supprimée sur un autre poste pendant sa modification : A est prévenu, rien n\'est recréé, la liste est à jour',
              any('SUPPRIMÉE SUR UN AUTRE POSTE' in m for m in a.dernier()) and not p.is_visible('#fiche-four') and len(docs('fournisseurs')) == 2 and 'FOURNISSEUR DE B' not in p.inner_text('#four-list') and a.js("fournisseurs.length") == 2, str(a.dernier()))
    S.verifie('aucune erreur de script sur les deux postes', not a.erreurs and not b.erreurs, str(a.erreurs[:3] + b.erreurs[:3]))

    print('7. Petits écrans')
    p.set_viewport_size({'width': 1024, 'height': 430}); a.js("showDTab('clients')"); p.click('#cli-nouveau'); p.wait_for_timeout(120)
    r = a.js(BOITE, 'cli'); defile = a.js("(function(){var c=document.querySelector('#fiche-cli .fiche-corps');return c.scrollHeight>c.clientHeight+2;})()")
    S.verifie('écran bas (430 px) : la fiche client défile à l\'intérieur, le titre et les boutons restent visibles', r['dedans'] and r['pied'] and r['tete'] and defile and r['large'] <= 1, str(r) + str(defile))
    p.keyboard.press('Escape'); p.set_viewport_size({'width': 1366, 'height': 800})
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('donnees')
    tel = {}
    for pref, onglet, nouveau, modif in FICHES:
        t.js("showDTab('%s')" % onglet); tp.wait_for_timeout(60); avant_l = t.js("document.documentElement.scrollWidth-innerWidth")
        tp.click('#%s-nouveau' % pref); tp.wait_for_timeout(120); tel[pref] = t.js(BOITE, pref); tel[pref]['liste'] = avant_l
        tp.keyboard.press('Escape'); tp.wait_for_timeout(60)
    S.verifie('téléphone (400 px) : sur les 7 écrans la liste ne dépasse pas, la fenêtre tient dans l\'écran sur toute la largeur, titre et boutons visibles',
              all(v['dedans'] and v['pied'] and v['tete'] and v['large'] <= 1 and v['liste'] <= 1 and v['l'] == 400 for v in tel.values()), str(tel))
    S.verifie('téléphone : boutons « Enregistrer » et « Annuler » assez hauts pour le doigt', all(v['boutons'] >= 40 for v in tel.values()), str({k: v['boutons'] for k, v in tel.items()}))
    t.js("showDTab('clients')"); tp.click('#cli-nouveau'); tp.fill('#cli-nom', 'client du téléphone'); tp.fill('#cli-val2', 'dernier champ')
    S.verifie('téléphone : le dernier champ de la fiche client s\'atteint en faisant défiler la fenêtre', t.js("(function(){var c=document.querySelector('#fiche-cli .fiche-corps');c.scrollTop=c.scrollHeight;var e=document.getElementById('cli-val2').getBoundingClientRect(),p=document.querySelector('#fiche-cli .fiche-pied').getBoundingClientRect(),h=document.querySelector('#fiche-cli .modal-header').getBoundingClientRect();return e.top>=h.bottom&&e.bottom<=p.top&&document.getElementById('cli-val2').value==='DERNIER CHAMP';})()"))
    t.vider(); tp.click('#fiche-cli button[onclick="saveClient()"]'); t.repos(400)
    S.verifie('téléphone : le client est enregistré, la fenêtre se referme, la liste le montre', len(docs('clients')) == 2 and not tp.is_visible('#fiche-cli') and 'CLIENT DU TÉLÉPHONE' in tp.inner_text('#cli-list') and not t.dialogues and not t.erreurs, str(t.dialogues) + str(t.erreurs[:2]))
    tp.screenshot(path='tel_fiche_liste.png')
    nav.close()
sys.exit(0 if S.bilan() else 1)
