# Essai 21 : l'arrêté de caisse du jour (version 2.2), avec les vraies règles de la base.
#  - Caisse > Arrêté du jour : solde à l'ouverture, entrées et sorties du jour, solde attendu, montant compté, écart ;
#  - comptage par billets et pièces ; feuille imprimée (vrai PDF relu) ;
#  - rien n'est écrit en consultant ni en imprimant ; l'écart, si on le demande, devient une opération de caisse ;
#  - le caissier fait tout cela sans que les règles de la base changent (essayé aussi avec les règles d'avant la version 2.1).
import sys, json, time, re, os, tempfile
import pdfplumber
from quadrillage import quadrillage, partie_vide, epaisseurs
from postes_regles import *
S = Suite()
base_vide(); poser_regles(REGLES)
DOSSIER = tempfile.mkdtemp(prefix='arrete_')
def n(x): return x.replace('\u00a0', ' ').replace('\u202f', ' ')
def alertes(x): return [n(m) for t, m in x.dialogues if t == 'alert']
def ops(): return docs('operationsCaisse')
RESUME = "()=>[].map.call(document.querySelectorAll('#arr-resume .stat-card'),function(c){ return [c.querySelector('.lbl').textContent.trim(), c.querySelector('.val').textContent.replace(/\\s/g,' ').trim(), c.querySelector('.det')?c.querySelector('.det').textContent.trim():'']; })"
ECART = "()=>{ var z=document.getElementById('arr-ecart'), b=document.getElementById('arr-ecart-btn'); return [z.textContent.replace(/\\s/g,' ').trim(), z.className.replace('arrete-ecart','').trim(), b.offsetParent!==null]; }"
SEMER = """()=>{ var d=today(), h=new Date(Date.now()-86400000), hier=h.getFullYear()+'-'+('0'+(h.getMonth()+1)).slice(-2)+'-'+('0'+h.getDate()).slice(-2), c=comptesCaisse[0];
  c.soldeInit=10000; comptesCaisse.push({id:nouvelId(),nom:'BANQUE CPA',type:'banque',soldeInit:100000}); var b=comptesCaisse[1].id;
  function op(date,type,m,lib,mode,tiers,dest,cpt){ var o={id:nouvelId(),date:date,type:type,compteId:cpt||c.id,montant:m,libelle:lib,categorie:'VENTE',mode:mode||'ESPECES',ref:'',tiers:tiers||''}; if(dest)o.compteDestId=dest; operationsCaisse.push(o); }
  op(hier,'encaissement',30000,'RÈGLEMENT FAC-0001/26 — TRANSPORT BENALI','ESPECES','TRANSPORT BENALI');
  op(hier,'decaissement',4500,'ACHAT FOURNITURES');
  op(hier,'virement',5000,'RETRAIT DE LA BANQUE','ESPECES','',c.id,b);
  op(d,'encaissement',18500,'RÈGLEMENT BL-0003/26 — SARL SAHARA LOGISTIQUE','ESPECES','SARL SAHARA LOGISTIQUE');
  op(d,'encaissement',45000,'RÈGLEMENT FAC-0002/26 — TRANSPORT BENALI','CHEQUE','TRANSPORT BENALI');
  op(d,'decaissement',12900,'RÈGLEMENT BR-0003/26 — EURL PIÈCES DU SUD','ESPECES','EURL PIÈCES DU SUD');
  op(d,'decaissement',1200,'CARBURANT');
  op(d,'virement',20000,'VERSEMENT EN BANQUE','ESPECES','',b);
  op(d,'encaissement',7000,'INTÉRÊTS','VIREMENT','',null,b);
  sauvegarder(); return hier; }"""

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = poste(nav, 'patron', 'patron@essai.dz'); pa = a.page
    k = poste(nav, 'caissier', 'caisse@essai.dz'); pk = k.page; m = poste(nav, 'magasinier', 'magasin@essai.dz'); c = poste(nav, 'commercial', 'vente@essai.dz')
    a.aller('parametres')
    for champ, v in {'nom': 'LOGISPRO', 'adresse': 'ZONE INDUSTRIELLE', 'wilaya': 'OUARGLA', 'rc': '30/00-0000001B24', 'nif': '002430000000001', 'nis': '002430040000001', 'art': '30040000001'}.items(): pa.fill('#ent-' + champ, v)
    pa.click('button[onclick="saveEntreprise()"]'); a.repos(400)
    a.js("showParTab('utilisateurs')")
    for uid, r in [('uidCaisse', 'caissier'), ('uidMagasin', 'magasinier'), ('uidVente', 'commercial')]:
        idu = a.js("(uid)=>utilisateurs.find(function(u){return u.uid===uid;}).id", uid)
        pa.click('button[onclick="editUtilisateur(%d)"]' % idu); pa.select_option('#usr-role', r); pa.click('button[onclick="saveUtilisateur()"]'); a.repos(250)
    hier = a.js(SEMER); a.repos(600); time.sleep(0.6)
    aujourdhui = a.js("today()"); jour = a.js("fmtD(today())"); veille = a.js("(d)=>fmtD(d)", hier)

    print('1. Qui a l\'arrêté de caisse')
    ACTIONS = "()=>[].map.call(document.querySelectorAll('#dash-raccourcis button'),function(b){return b.textContent.trim();})"
    for x in (a, k, m, c): x.aller('dashboard')
    S.verifie('accueil : « Arrêté de caisse » pour l\'administrateur et le caissier, qui tiennent la caisse ; pas pour le magasinier ni le commercial', ['Arrêté de caisse' in x.js(ACTIONS) for x in (a, k, m, c)] == [True, True, False, False]
              and k.js(ACTIONS)[-1] == 'Arrêté de caisse', str(k.js(ACTIONS)))
    pk.click('#dash-raccourcis button[data-vers="arrete"]'); pk.wait_for_timeout(300)
    onglets = k.js("[].map.call(document.querySelectorAll('#page-caisse .onglets .btn'),function(b){return [b.textContent.trim(), /btn-primary/.test(b.className)];})")
    S.verifie('le raccourci ouvre Caisse > « Arrêté du jour », cinquième onglet de la caisse', k.js("document.querySelector('.page.active').id") == 'page-caisse' and pk.is_visible('#ca-arrete') and onglets == [['Tableau de bord', False], ['Nouvelle opération', False], ['Journal', False], ['Arrêté du jour', True], ['Comptes', False]], str(onglets))
    m.vider(); m.js("raccourci('arrete')"); pm = m.page; pm.wait_for_timeout(150)
    S.verifie('le magasinier n\'y a pas accès', alertes(m) == ['VOTRE RÔLE NE DONNE PAS ACCÈS À CET ÉCRAN.'] and m.js("document.querySelector('.page.active').id") != 'page-caisse', str(m.dialogues))

    print('2. Le calcul')
    choix = k.js("[document.getElementById('arr-compte').selectedOptions[0].textContent, document.getElementById('arr-date').value, [].map.call(document.getElementById('arr-compte').options,function(o){return o.textContent;})]")
    S.verifie('par défaut : le compte de type caisse, la date du jour', choix == ['CAISSE PRINCIPALE', aujourdhui, ['CAISSE PRINCIPALE', 'BANQUE CPA']], str(choix))
    r = k.js(RESUME)
    S.verifie('solde à l\'ouverture 40 500 (solde initial 10 000 + la veille : 30 000 − 4 500 + 5 000 retirés de la banque), entrées 63 500, sorties 34 100 (dont 20 000 versés en banque), solde attendu 69 900',
              r == [["SOLDE À L'OUVERTURE", '40 500,00 DA', 'Avant le ' + jour], ['ENTRÉES DU JOUR', '63 500,00 DA', '2 opérations'], ['SORTIES DU JOUR', '34 100,00 DA', '3 opérations'], ['SOLDE ATTENDU', '69 900,00 DA', 'Au soir du ' + jour]], str(r))
    S.verifie('le solde attendu du jour est le solde du compte affiché partout ailleurs', k.js("getSoldeCompte(comptesCaisse[0].id)") == 69900 and k.js("calculArrete(comptesCaisse[0].id,today()).attendu") == 69900)
    lignes = [n(x) for x in pk.locator('#arr-ops tr').all_inner_texts()]; modes = [n(x) for x in pk.locator('#arr-modes .badge').all_inner_texts()]
    S.verifie('les cinq opérations du jour sur ce compte, dans l\'ordre de saisie ; le virement dit où il va ; le résumé par mode de paiement', len(lignes) == 5 and 'BL-0003/26' in lignes[0] and '18 500,00 DA' in lignes[0] and 'Chèque' in lignes[1] and 'CARBURANT' in lignes[3]
              and 'VERSEMENT EN BANQUE (vers BANQUE CPA)' in lignes[4] and '20 000,00 DA' in lignes[4] and 'INTÉRÊTS' not in ' '.join(lignes)
              and modes == ['Espèces : + 18 500,00 DA / − 14 100,00 DA', 'Chèque : + 45 000,00 DA', 'Virement : − 20 000,00 DA'], str(lignes) + str(modes))
    pk.fill('#arr-date', hier); pk.dispatch_event('#arr-date', 'change'); pk.wait_for_timeout(150); rh = k.js(RESUME)
    S.verifie('arrêté de la veille : ouverture 10 000, entrées 35 000 (dont 5 000 reçus de la banque), sorties 4 500, attendu 40 500 — les opérations d\'aujourd\'hui n\'y entrent pas', [x[1] for x in rh] == ['10 000,00 DA', '35 000,00 DA', '4 500,00 DA', '40 500,00 DA']
              and rh[0][2] == 'Avant le ' + veille and 'RETRAIT DE LA BANQUE (reçu de BANQUE CPA)' in n(pk.inner_text('#arr-ops')), str(rh))
    pk.select_option('#arr-compte', label='BANQUE CPA'); pk.fill('#arr-date', aujourdhui); pk.dispatch_event('#arr-date', 'change'); pk.wait_for_timeout(150); rb = k.js(RESUME)
    S.verifie('autre compte (banque) : ouverture 95 000, entrées 27 000 (versement + intérêts), aucune sortie, attendu 122 000', [x[1] for x in rb] == ['95 000,00 DA', '27 000,00 DA', '0,00 DA', '122 000,00 DA'] and rb[2][2] == 'Aucune sortie'
              and 'VERSEMENT EN BANQUE (reçu de CAISSE PRINCIPALE)' in n(pk.inner_text('#arr-ops')) and k.js("getSoldeCompte(comptesCaisse[1].id)") == 122000, str(rb))
    pk.select_option('#arr-compte', label='CAISSE PRINCIPALE'); pk.wait_for_timeout(150)

    print('3. Montant compté et écart')
    e0 = k.js(ECART)
    pk.fill('#arr-compte-saisi', '69900'); e1 = k.js(ECART); pk.fill('#arr-compte-saisi', '69400'); e2 = k.js(ECART); pk.fill('#arr-compte-saisi', '70150.5'); e3 = k.js(ECART); pk.fill('#arr-compte-saisi', ''); e4 = k.js(ECART)
    S.verifie('sans montant : une invitation à le saisir ; montant égal : « AUCUN ÉCART » en vert ; 500 de moins : « MANQUE » en rouge ; 250,50 de plus : « EXCÉDENT » ; le bouton d\'enregistrement n\'apparaît que s\'il y a un écart',
              [e0, e1, e2, e3, e4] == [["Saisissez le montant compté pour voir l'écart.", '', False], ['AUCUN ÉCART', 'ok', False], ['MANQUE : 500,00 DA', 'manque', True], ['EXCÉDENT : 250,50 DA', 'excedent', True], ["Saisissez le montant compté pour voir l'écart.", '', False]], str([e0, e1, e2, e3, e4]))
    pk.click('#arr-billetage-btn'); pk.wait_for_timeout(120)
    coupures = [n(x) for x in pk.locator('#arr-billets-corps tr td:first-child').all_inner_texts()]
    for i, nb in ((0, 25), (1, 12), (2, 9), (3, 4), (5, 7), (9, 3)): pk.fill('#arr-billets-corps input[data-coupure="%d"]' % i, str(nb))
    pk.fill('#arr-autres', '1885'); pk.wait_for_timeout(120)
    vu = [pk.input_value('#arr-compte-saisi'), n(pk.inner_text('#arr-billets-total')), n(pk.inner_text('#arr-coupure-0')), n(pk.inner_text('#arr-coupure-9')), n(pk.inner_text('#arr-coupure-4')), n(pk.inner_text('#arr-autres-montant'))]
    S.verifie('compter par billets et pièces : dix coupures (billets de 2 000 à 200, pièces de 200 à 5) et une ligne « autres valeurs » ; 25 × 2 000 + 12 × 1 000 + 9 × 500 + 4 × 200 + 7 × 100 + 3 × 5 + 1 885 = 69 900, reporté dans le montant compté',
              coupures == ['Billet de 2 000 DA', 'Billet de 1 000 DA', 'Billet de 500 DA', 'Billet de 200 DA', 'Pièce de 200 DA', 'Pièce de 100 DA', 'Pièce de 50 DA', 'Pièce de 20 DA', 'Pièce de 10 DA', 'Pièce de 5 DA']
              and vu == ['69900', '69 900,00 DA', '50 000,00 DA', '15,00 DA', '—', '1 885,00 DA'] and k.js(ECART) == ['AUCUN ÉCART', 'ok', False], str(coupures) + str(vu))
    pk.fill('#arr-billets-corps input[data-coupure="2"]', '8'); pk.wait_for_timeout(100)
    S.verifie('un billet de 500 en moins dans le comptage : le montant compté suit (69 400), l\'écart aussi', pk.input_value('#arr-compte-saisi') == '69400' and k.js(ECART) == ['MANQUE : 500,00 DA', 'manque', True])

    print('4. Rien n\'est écrit en consultant ; la vue suit les autres postes sans effacer la saisie')
    avant = json.dumps(base(), sort_keys=True)
    pk.click('#ca-tab-journal'); pk.click('#ca-tab-arrete'); pk.wait_for_timeout(200)
    S.verifie('changer d\'onglet et revenir : le compte, la date, le comptage et le montant compté sont restés ; rien n\'a été écrit dans la base', pk.input_value('#arr-compte-saisi') == '69400' and pk.input_value('#arr-billets-corps input[data-coupure="0"]') == '25'
              and json.dumps(base(), sort_keys=True) == avant and pas_de_refus(k))
    pk.click('#arr-resume'); a.aller('caisse'); pa.click('#ca-tab-operation'); pa.select_option('#op-type', 'encaissement'); pa.fill('#op-montant', '2600'); pa.select_option('#op-compte', index=1); pa.fill('#op-libelle', 'VENTE COMPTOIR')
    a.vider(); pa.click('button[onclick="saveOperation()"]'); a.repos(300); pk.wait_for_timeout(900)
    r2 = k.js(RESUME)
    S.verifie('l\'administrateur enregistre une entrée de 2 600 : chez le caissier, l\'arrêté se met à jour tout seul (attendu 72 500), le comptage saisi est toujours là et l\'écart est recalculé (manque 3 100)',
              [x[1] for x in r2] == ['40 500,00 DA', '66 100,00 DA', '34 100,00 DA', '72 500,00 DA'] and r2[1][2] == '3 opérations' and pk.input_value('#arr-compte-saisi') == '69400' and k.js(ECART) == ['MANQUE : 3 100,00 DA', 'manque', True], str(r2) + str(k.js(ECART)))

    print('5. La feuille imprimée')
    k.ctx.remove_listener('page', k._fenetre)
    def imprime(nom):
        with k.ctx.expect_page() as nv: pk.click('#arr-imprimer')
        w = nv.value; w.wait_for_function("/\\bpagine\\b/.test(document.documentElement.className)", timeout=5000)
        etat = w.evaluate("[document.documentElement.getAttribute('data-pages'), parseInt(document.documentElement.getAttribute('data-vides')), document.title, document.querySelectorAll('table.lignes tbody tr:not(.vide)').length]")
        chemin = os.path.join(DOSSIER, nom + '.pdf'); w.pdf(path=chemin, prefer_css_page_size=True); w.close()
        with pdfplumber.open(chemin) as pdf:
            pages = [{'texte': n(pg.extract_text() or ''), 'mots': [(x['text'], round(float(x['top']) * 297.0 / float(pg.height), 1)) for x in pg.extract_words()]} for pg in pdf.pages]
        return etat, pages
    def y(pg, mot): return ([h for t, h in pg['mots'] if t.startswith(mot)] or [None])[-1]
    avant = json.dumps(base(), sort_keys=True)
    etat, pages = imprime('arrete'); t = pages[0]['texte']
    S.verifie('une page A4 : compte, journée, auteur et heure d\'impression, les six opérations puis des lignes vides', len(pages) == 1 and etat[0] == '1' and etat[1] >= 3 and etat[3] == 6 and etat[2] == 'Arrêté de caisse du ' + jour
              and 'ARRÊTÉ DE CAISSE' in t and 'Compte : CAISSE PRINCIPALE' in t and 'Journée du : ' + jour in t and 'Établi par : CAISSE' in t and re.search(r'Imprimé le : ' + re.escape(jour) + r' à \d\d h \d\d', t) is not None and 'VENTE COMPTOIR' in t, str(etat) + t[:300])
    q = quadrillage(os.path.join(DOSSIER, 'arrete.pdf'))[0]
    S.verifie('le tableau des opérations : un trait sous chacune des six lignes, puis la partie vide (%s mm) sans trait horizontal ; les colonnes descendent jusqu\'au bas du tableau' % partie_vide(q),
              epaisseurs(q) == [2, 2, 1, 1, 1, 1, 1, 1, 2] and partie_vide(q) >= 15 and q['colonnes'] == 5 and q['coupures'] == 0, str(q))
    S.verifie('le récapitulatif : ouverture 40 500, entrées (3) 66 100, sorties (3) 34 100, solde attendu 72 500, compté 69 400, « MANQUE : 3 100,00 DA », et le détail du comptage',
              all(x in re.sub(r'\s+', ' ', t) for x in ["Solde à l'ouverture 40 500,00 DA", 'Entrées du jour (3) + 66 100,00 DA', 'Sorties du jour (3) − 34 100,00 DA', 'SOLDE ATTENDU 72 500,00 DA', 'Montant compté 69 400,00 DA', 'Écart MANQUE : 3 100,00 DA',
                                   'Détail du comptage : 25 × 2 000 DA ; 12 × 1 000 DA ; 8 × 500 DA ; 4 × 200 DA ; 7 × 100 DA (pièces) ; 3 × 5 DA (pièces) ; autres valeurs 1 885,00 DA.']), t[-700:])
    S.verifie('en bas de la feuille, dans l\'ordre : le récapitulatif, les signatures « Le caissier » et « Le responsable », le pied de page', y(pages[0], 'SOLDE') > 190 and y(pages[0], 'SOLDE') < y(pages[0], 'Écart') < y(pages[0], 'caissier') < y(pages[0], 'RC')
              and y(pages[0], 'caissier') > 235 and abs(y(pages[0], 'caissier') - y(pages[0], 'responsable')) < 0.5 and y(pages[0], 'NIS') < 287.2, str([y(pages[0], x) for x in ('SOLDE', 'Écart', 'caissier', 'RC', 'NIS')]))
    S.verifie('imprimer n\'écrit rien dans la base', json.dumps(base(), sort_keys=True) == avant)
    pk.fill('#arr-compte-saisi', ''); pk.wait_for_timeout(80); etat, pages = imprime('arrete_vierge'); t = pages[0]['texte']
    S.verifie('sans montant compté : la feuille laisse « Montant compté » et « Écart » à remplir à la main, sans détail de comptage', 'SOLDE ATTENDU 72 500,00 DA' in t and re.search(r'Montant compté\s*\n?\s*Écart', t) is not None and 'MANQUE' not in t and 'Détail du comptage' not in t, t[-420:])
    k.ctx.on('page', k._fenetre)

    print('6. Enregistrer l\'écart')
    pk.fill('#arr-compte-saisi', '72000'); pk.wait_for_timeout(80); nb = len(ops())
    k.vider(); k.reponses = [False]; pk.click('#arr-ecart-btn'); k.repos(300)
    question = [n(x) for t_, x in k.dialogues if t_ == 'confirm']
    S.verifie('la question dit le montant, le compte, la date et ce qui va se passer ; « Annuler » n\'enregistre rien', len(question) == 1 and 'ENREGISTRER UN MANQUE DE 500,00 DA SUR « CAISSE PRINCIPALE », À LA DATE DU ' + jour in question[0]
              and 'UNE OPÉRATION « ÉCART DE CAISSE » SERA AJOUTÉE AU JOURNAL (SORTIE). LE SOLDE ATTENDU DEVIENDRA 72 000,00 DA.' in question[0] and len(ops()) == nb, str(question))
    k.vider(); k.reponses = [True]; pk.click('#arr-ecart-btn'); k.repos(400)
    nouvelle = [o for o in ops() if o.get('categorie') == 'ÉCART DE CAISSE']
    S.verifie('le caissier confirme : une sortie « ÉCART DE CAISSE — ARRÊTÉ DU … » de 500 est enregistrée, les règles de la base l\'acceptent', len(ops()) == nb + 1 and len(nouvelle) == 1 and nouvelle[0]['type'] == 'decaissement' and nouvelle[0]['montant'] == 500
              and nouvelle[0]['date'] == aujourdhui and nouvelle[0]['libelle'] == 'ÉCART DE CAISSE — ARRÊTÉ DU ' + jour and nouvelle[0]['mode'] == 'ESPECES' and not nouvelle[0].get('auto')
              and alertes(k) == ['ÉCART ENREGISTRÉ DANS LE JOURNAL DE CAISSE.'] and pas_de_refus(k), str(nouvelle) + str(k.dialogues))
    r3 = k.js(RESUME)
    S.verifie('le solde attendu rejoint le montant compté (72 000) : « AUCUN ÉCART », le bouton disparaît ; le solde du compte est 72 000 sur tous les postes', r3[3][1] == '72 000,00 DA' and r3[2][1] == '34 600,00 DA' and k.js(ECART) == ['AUCUN ÉCART', 'ok', False]
              and k.js("getSoldeCompte(comptesCaisse[0].id)") == 72000 and (pa.wait_for_timeout(600) or True) and a.js("getSoldeCompte(comptesCaisse[0].id)") == 72000, str(r3))
    pk.fill('#arr-compte-saisi', '72300.25'); pk.wait_for_timeout(80); k.vider(); k.reponses = [True]; pk.click('#arr-ecart-btn'); k.repos(400)
    ecarts = [o for o in ops() if o.get('categorie') == 'ÉCART DE CAISSE']
    S.verifie('un excédent de 300,25 s\'enregistre en entrée', len(ecarts) == 2 and sorted((o['type'], o['montant']) for o in ecarts) == [('decaissement', 500), ('encaissement', 300.25)] and k.js(ECART) == ['AUCUN ÉCART', 'ok', False]
              and 'UN EXCÉDENT DE 300,25 DA' in n(k.dialogues[0][1]) and '(ENTRÉE)' in k.dialogues[0][1], str(ecarts))
    pk.click('#ca-tab-journal'); pk.wait_for_timeout(200); jl = n(pk.inner_text('#caj-list'))
    S.verifie('le journal de caisse montre les deux écarts, avec leur catégorie « ÉCART DE CAISSE »', jl.count('ÉCART DE CAISSE — ARRÊTÉ DU ' + jour) == 2 and jl.count('ÉCART DE CAISSE') == 4, jl[:300])
    ide = [o for o in ecarts if o['type'] == 'encaissement'][0]['id']
    k.vider(); k.reponses = [True]; pk.click('#caj-list button[onclick="supprimerOp(%d)"]' % ide); k.repos(400)
    S.verifie('un écart saisi par erreur se supprime depuis le journal, comme une opération saisie à la main', len([o for o in ops() if o.get('categorie') == 'ÉCART DE CAISSE']) == 1 and k.js("getSoldeCompte(comptesCaisse[0].id)") == 72000 and pas_de_refus(k), str(k.dialogues))

    print('7. Avec les règles d\'avant la version 2.1 : l\'arrêté marche aussi (il n\'en demande pas de nouvelles)')
    poser_regles(ANCIENNES)
    pk.click('#ca-tab-arrete'); pk.wait_for_timeout(200); pk.fill('#arr-compte-saisi', '71900'); pk.wait_for_timeout(80); k.vider(); k.reponses = [True]; pk.click('#arr-ecart-btn'); k.repos(400)
    S.verifie('le caissier enregistre un manque de 100 : accepté par les anciennes règles', k.js("getSoldeCompte(comptesCaisse[0].id)") == 71900 and len([o for o in ops() if o.get('categorie') == 'ÉCART DE CAISSE']) == 2 and pas_de_refus(k), str(k.dialogues))
    poser_regles(REGLES)

    print('8. Journée chargée, téléphone')
    a.js("""()=>{ var c=comptesCaisse[0].id; for(var i=1;i<=45;i++) operationsCaisse.push({id:nouvelId(),date:'2026-11-30',type:i%4?'encaissement':'decaissement',compteId:c,montant:100*i,libelle:'OPÉRATION '+i,categorie:'VENTE',mode:'ESPECES',ref:'',tiers:''}); sauvegarder(); }"""); a.repos(700); pk.wait_for_timeout(700)
    pk.fill('#arr-date', '2026-11-30'); pk.dispatch_event('#arr-date', 'change'); pk.wait_for_timeout(200)
    k.ctx.remove_listener('page', k._fenetre); etat, pages = imprime('arrete_long'); k.ctx.on('page', k._fenetre)
    numeros = sum([[int(x) for x in re.findall(r'OPÉRATION (\d+)', pg['texte'])] for pg in pages], [])
    S.verifie('45 opérations le même jour : la feuille passe sur %d pages numérotées, toutes les opérations y sont, le récapitulatif et les signatures sont en bas de la dernière' % len(pages), len(pages) >= 2 and etat[0] == str(len(pages)) and numeros == list(range(1, 46))
              and all(('Page %d / %d' % (i + 1, len(pages))) in pg['texte'] for i, pg in enumerate(pages)) and 'SOLDE ATTENDU' in pages[-1]['texte'] and 'SOLDE ATTENDU' not in pages[0]['texte'] and y(pages[-1], 'caissier') > 235
              and 'Arrêté de caisse du 30/11/2026 — suite' in pages[1]['texte'], str(etat) + str(numeros[:5]))
    S.verifie('changer de date a remis le comptage à zéro (il ne vaut que pour le jour compté)', pk.input_value('#arr-compte-saisi') == '' and pk.input_value('#arr-billets-corps input[data-coupure="0"]') == '' and n(pk.inner_text('#arr-billets-total')) == '—')
    pk.set_viewport_size({'width': 400, 'height': 800}); pk.wait_for_timeout(300)
    large = k.js("()=>[document.documentElement.scrollWidth<=window.innerWidth+1].concat(['arr-resume','arr-compte-saisi','arr-ecart','arr-imprimer','arr-billets'].map(function(id){ var r=document.getElementById(id).getBoundingClientRect(); return r.width>0&&r.left>=0&&r.right<=window.innerWidth+1; }))")
    S.verifie('sur téléphone (400 points) : les tuiles, le montant compté, l\'écart, le tableau des billets et le bouton d\'impression tiennent dans l\'écran', large == [True] * 6, str(large))

    print('9. Rien de cassé')
    for nom, x in (('patron', a), ('caissier', k), ('magasinier', m), ('commercial', c)):
        x.erreurs[:] = [e for e in x.erreurs if 'enregistrement ignoré' not in e and 'enregistrement illisible' not in e]
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les quatre postes', not any(x.erreurs for x in (a, k, m, c)))
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
