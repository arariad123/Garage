# Essai 18 : les raccourcis de la version 2.0, par les vrais boutons de l'écran.
#  - Réceptions : « Dettes fournisseurs » en onglet de premier niveau, « Régler » dans le Journal BR ;
#  - les fenêtres de règlement : ouvertes depuis l'accueil, compte déjà choisi s'il n'y en a qu'un, Entrée et Échap ;
#  - « Valider et régler », « Valider et encaisser », « Émettre et encaisser » ;
#  - accueil et caisse : accès directs, tuiles cliquables, ce qui reste à encaisser et à payer ;
#  - chaque rôle ne voit que les raccourcis des écrans qu'il a ; téléphone.
import sys, json
from outils import *
from semis20 import SEMER20
S = Suite()
base_vide()
def docs(table): return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
def doc(table, numero): return [x for x in docs(table) if x.get('numero') == numero][0]
def T(page, sel): return page.inner_text(sel).replace('\u00a0', ' ')
def alertes(x): return [m.replace('\u00a0', ' ') for t, m in x.dialogues if t == 'alert']
OU = """()=>{ var p=document.querySelector('.page.active'); function v(id){ var e=document.getElementById(id); return !!e&&e.offsetParent!==null; }
  return [p?p.id.replace('page-',''):''].concat(['bl-nouveau','bl-journal','dv-nouveau','dv-journal','fac-nouveau','fac-journal','fac-creances','br-nouveau','brj-bons','brj-dettes','bc-nouveau','bc-journal','ca-bord','ca-operation','ca-journal','ca-arrete','stk-etat','stk-fiche'].filter(v)); }"""
ACTIONS = "()=>[].map.call(document.querySelectorAll('#dash-raccourcis button'),function(b){return b.textContent.trim();})"
TUILES = "(zone)=>[].map.call(document.querySelectorAll('#'+zone+' button.stat-card'),function(b){return b.getAttribute('data-vers');})"
CACHEES = """()=>{ var out=[];
  [].forEach.call(document.querySelectorAll('.onglets'),function(r){
    var p=r.parentNode, parentVisible=!!p&&(p.offsetWidth>0||p.offsetHeight>0);
    if(!parentVisible) return;
    if(getComputedStyle(r).display==='none'||r.offsetHeight===0){ out.push((p.id||p.className||p.tagName)+' : rangée cachée'); return; }
    [].forEach.call(r.querySelectorAll('.btn'),function(b){ if(getComputedStyle(b).display!=='none'&&(b.offsetWidth===0||b.offsetHeight===0)) out.push((b.id||b.textContent.trim())+' : onglet sans taille'); });
  });
  return out; }"""

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    # un produit suivi en stock (il sera en rupture) et un service, par les fiches
    a.aller('donnees'); a.js("showDTab('produits')"); fiche(p, 'prod'); p.fill('#prod-nom', 'FILTRE À HUILE'); p.fill('#prod-ref', 'W712'); p.select_option('#prod-cat', '1'); p.select_option('#prod-unite', '1'); p.click('button[onclick="saveProduit()"]'); a.repos(200)
    a.js("showDTab('services')"); fiche(p, 'svc'); p.fill('#svc-nom', 'VIDANGE'); p.fill('#svc-prix', '1500'); p.click('button[onclick="saveService()"]'); a.repos(200)
    a.js(SEMER20); a.repos(500)
    ids = a.js("""(function(){ function n(t,x){ return t.filter(function(d){ return d.numero===x; })[0].id; }
      return {br1:n(bonsReception,'BR-0001/26'),br2:n(bonsReception,'BR-0002/26'),br3:n(bonsReception,'BR-0003/26'),br4:n(bonsReception,'BR-0004/26'),
              bl1:n(bonsLivraison,'BL-0001/26'),bl2:n(bonsLivraison,'BL-0002/26'),fac1:n(factures,'FAC-0001/26'),fac2:n(factures,'FAC-0002/26'),fac3:n(factures,'FAC-0003/26'),
              f1:fournisseurs.filter(function(f){return f.nom==='EURL PIÈCES DU SUD';})[0].id,f2:fournisseurs.filter(function(f){return f.nom==='SARL AUTO OUARGLA';})[0].id,
              c1:clients.filter(function(c){return c.nom==='TRANSPORT BENALI';})[0].id,cpt:comptesCaisse[0].id,prod:produits[0].id}; })()""")

    print('1. Réceptions : trois onglets sur une seule rangée')
    a.aller('br'); p.wait_for_timeout(150)
    rang = a.js("[].map.call(document.querySelectorAll('#page-br > .onglets .btn'),function(b){return [b.id,b.textContent.trim(),b.getBoundingClientRect().top];})")
    S.verifie('« Nouveau BR », « Journal BR » et « Dettes fournisseurs » sont trois onglets de la même rangée ; il n\'y a plus de second rang d\'onglets',
              [r[:2] for r in rang] == [['br-tab-nouveau', 'Nouveau BR'], ['br-tab-journal', 'Journal BR'], ['br-tab-dettes', 'Dettes fournisseurs']] and max(r[2] for r in rang) - min(r[2] for r in rang) < 15   # même rangée : le bouton plein « Nouveau BR » est centré, quelques points plus haut que les onglets
              and a.js("document.querySelectorAll('#br-journal .onglets, .onglets.sous, #brj-tab-dettes, #brj-tab-bons').length") == 0, str(rang))
    p.click('#br-tab-dettes'); p.wait_for_timeout(150); o1 = a.js(OU); c1 = a.js("document.getElementById('br-tab-dettes').className")
    p.click('#br-tab-journal'); p.wait_for_timeout(150); o2 = a.js(OU); a.js("showBRJournalTab('dettes')"); p.wait_for_timeout(100); o3 = a.js(OU); a.js("showBRJournalTab('bons')"); o4 = a.js(OU)
    p.click('#br-tab-nouveau'); p.wait_for_timeout(100); o5 = a.js(OU)
    S.verifie('un clic sur « Dettes fournisseurs » montre les dettes ; « Journal BR » montre le journal ; « Nouveau BR » le formulaire', [o1, o2, o3, o4, o5] == [['br', 'brj-dettes'], ['br', 'brj-bons'], ['br', 'brj-dettes'], ['br', 'brj-bons'], ['br', 'br-nouveau']]
              and 'btn-primary' in c1 and p.locator('#dette-list tr').count() == 3, str([o1, o2, o3, o4, o5]))

    print('2. Journal BR : le bouton « Régler »')
    p.click('#br-tab-journal'); p.wait_for_timeout(150)
    boutons = a.js("[].map.call(document.querySelectorAll('#br-list tr'),function(tr){return [tr.cells[0].textContent.trim(),!!tr.querySelector('button[onclick^=\"ouvrirReglement(\"]')];})")
    S.verifie('un bouton « Régler » sur chaque bon validé qui reste à payer, pas sur le brouillon', sorted(boutons) == [['BR-0001/26', True], ['BR-0002/26', True], ['BR-0003/26', True], ['BR-0004/26', False]], str(boutons))
    p.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br3']); p.wait_for_timeout(200)
    S.verifie('« Régler » ouvre la fenêtre du bon ; le seul compte de caisse est déjà choisi ; le curseur est sur le mode de paiement', p.is_visible('#modal-reglement') and 'BR-0003/26 — EURL PIÈCES DU SUD' in T(p, '#reglement-info')
              and p.input_value('#reg-compte') == str(ids['cpt']) and p.input_value('#reg-montant') == '12900.00' and a.js("document.activeElement.id") == 'reg-mode', T(p, '#reglement-info') + ' / ' + p.input_value('#reg-compte'))
    p.select_option('#reg-mode', 'CHEQUE'); p.fill('#reg-ref', 'chq 778'); p.fill('#reg-montant', '5000'); a.vider(); a.reponses = [True]; p.click('button[onclick="enregistrerReglement()"]'); a.repos(400)
    ligne = T(p, '#br-list tr:has-text("BR-0003/26")').replace('\t', ' | ').replace('\n', ' | ')
    S.verifie('acompte de 5 000 depuis le journal : on reste dans le journal, la ligne affiche « RESTE 7 900,00 DA » et garde son bouton', a.js(OU) == ['br', 'brj-bons'] and 'RESTE 7 900,00 DA' in ligne and not p.is_visible('#modal-reglement')
              and p.locator('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br3']).count() == 1 and alertes(a) == ['PAIEMENT ENREGISTRÉ : 5 000,00 DA\nRESTE DÛ : 7 900,00 DA'], ligne + str(a.dialogues))
    p.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br3']); p.wait_for_timeout(200); p.select_option('#reg-mode', 'ESPECES')
    a.vider(); a.reponses = [True]; p.press('#reg-montant', 'Enter'); a.repos(400)
    ligne = T(p, '#br-list tr:has-text("BR-0003/26")').replace('\t', ' | ').replace('\n', ' | '); ops = docs('operationsCaisse')
    S.verifie('solde du bon avec la touche Entrée dans le montant : la ligne affiche « SOLDÉ » et n\'a plus de bouton ; deux sorties de caisse', 'SOLDÉ' in ligne and 'RESTE' not in ligne
              and p.locator('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br3']).count() == 0 and sorted(o['montant'] for o in ops) == [5000, 7900] and all(o['type'] == 'decaissement' and o['docId'] == ids['br3'] for o in ops)
              and doc('bonsReception', 'BR-0003/26')['montantPaye'] == 12900, ligne + str(a.dialogues))

    print('3. Accueil : accès directs')
    a.aller('dashboard'); p.wait_for_timeout(200)
    S.verifie('administrateur : dix accès directs, sur deux rangées', a.js(ACTIONS) == ['Bon de livraison', 'Facture proforma', 'Facture', 'Réception', 'Commande', 'Encaisser une facture', 'Encaisser un BL', 'Régler un fournisseur', 'Opération de caisse', 'Arrêté de caisse']
              and p.locator('#dash-raccourcis .raccourcis-rang').count() == 2, str(a.js(ACTIONS)))
    attendu = {'bl-nouveau': ['bl', 'bl-nouveau'], 'dv-nouveau': ['devis', 'dv-nouveau'], 'fac-nouveau': ['factures', 'fac-nouveau'], 'br-nouveau': ['br', 'br-nouveau'], 'bc-nouveau': ['bc', 'bc-nouveau'],
               'creances': ['factures', 'fac-creances'], 'bl-a-regler': ['bl', 'bl-journal'], 'dettes': ['br', 'brj-dettes'], 'op-nouvelle': ['caisse', 'ca-operation'], 'arrete': ['caisse', 'ca-arrete']}
    vus = {}
    for nom in attendu:
        a.aller('dashboard'); p.wait_for_timeout(80); p.click('#dash-raccourcis button[data-vers="%s"]' % nom); p.wait_for_timeout(150); vus[nom] = a.js(OU)
    S.verifie('chaque accès direct ouvre le bon écran sur le bon onglet', vus == attendu, str({k: v for k, v in vus.items() if v != attendu[k]}))
    a.aller('dashboard'); p.click('#dash-raccourcis button[data-vers="dettes"]'); p.wait_for_timeout(150)
    d1 = [p.input_value('#dette-filter-statut'), p.locator('#dette-list tr').count(), T(p, '#dette-list').count('SOLDÉ') - T(p, '#dette-list').count('NON SOLDÉ')]
    a.aller('dashboard'); p.click('#dash-raccourcis button[data-vers="creances"]'); p.wait_for_timeout(150); d2 = [p.input_value('#cr-filter-statut'), p.locator('#cr-list tr').count()]
    a.aller('dashboard'); p.click('#dash-raccourcis button[data-vers="bl-a-regler"]'); p.wait_for_timeout(150); d3 = [p.input_value('#bl-filter-statut'), p.locator('#bl-list tr').count(), p.locator('#bl-list button[onclick^="ouvrirReglementBL("]').count()]
    S.verifie('« Régler un fournisseur » : seulement les bons qui restent à payer ; « Encaisser une facture » : seulement les factures à encaisser ; « Encaisser un BL » : seulement les BL validés',
              d1 == ['reste', 2, 0] and d2 == ['reste', 2] and d3 == ['valide', 2, 2], str([d1, d2, d3]))
    a.aller('br'); p.click('#br-tab-dettes'); p.wait_for_timeout(120); e1 = [p.input_value('#dette-filter-statut'), p.locator('#dette-list tr').count()]
    a.aller('factures'); p.click('#fac-tab-creances'); p.wait_for_timeout(120); e2 = [p.input_value('#cr-filter-statut'), p.locator('#cr-list tr').count()]
    a.aller('bl'); p.wait_for_timeout(120); e3 = [p.input_value('#bl-filter-statut'), p.locator('#bl-list tr').count()]
    S.verifie('le filtre posé par un accès direct ne dure que cette visite : en revenant par le menu, les listes sont de nouveau complètes', e1 == ['', 3] and e2 == ['', 2] and e3 == ['', 3], str([e1, e2, e3]))

    print('4. Accueil : tuiles et listes')
    a.aller('dashboard'); p.wait_for_timeout(200); kp = T(p, '#dash-kpis')
    S.verifie('les huit tuiles sont des boutons ; elles disent combien de factures et de bons attendent', a.js(TUILES, 'dash-kpis') == ['caisse', 'ca', 'creances', 'dettes', 'ruptures', 'alertes', 'devis-cours', 'fac-emises']
              and '2 factures à encaisser' in kp and '2 bons à régler' in kp and '1 compte' in kp and '120 500,00 DA' in kp and '54 800,00 DA' in kp, kp.replace('\n', ' | '))
    cibles = {'caisse': ['caisse', 'ca-bord'], 'ca': ['rapports'], 'creances': ['factures', 'fac-creances'], 'dettes': ['br', 'brj-dettes'], 'ruptures': ['stock', 'stk-etat'], 'alertes': ['stock', 'stk-etat'],
              'devis-cours': ['devis', 'dv-journal'], 'fac-emises': ['factures', 'fac-journal']}
    vus = {}; filtres = {}
    for nom in cibles:
        a.aller('dashboard'); p.wait_for_timeout(80); p.click('#dash-kpis button[data-vers="%s"]' % nom); p.wait_for_timeout(150); vus[nom] = a.js(OU)
        if nom in ('ruptures', 'alertes'): filtres[nom] = [p.input_value('#etat-etat'), p.locator('#etat-list tr').count() if p.locator('#etat-list').count() else -1]
        if nom == 'devis-cours': filtres[nom] = p.input_value('#dv-filter-statut')
        if nom == 'fac-emises': filtres[nom] = [p.input_value('#fac-filter-statut'), p.locator('#fac-list tr').count()]
    S.verifie('chaque tuile ouvre son écran : caisse, rapports, créances, dettes, stock en rupture, stock sous le minimum, devis envoyés, factures émises', vus == cibles
              and filtres['ruptures'][0] == 'rupture' and filtres['alertes'][0] == 'alerte' and filtres['devis-cours'] == 'envoye' and filtres['fac-emises'] == ['emise', 2], str(vus) + str(filtres))
    a.aller('dashboard'); p.wait_for_timeout(150)
    S.verifie('liste « Dettes fournisseurs » : un bouton « Régler » par bon ; « Dernières factures » : « Encaisser » sur les factures émises seulement ; « Alertes stock » : le produit en rupture mène à sa fiche',
              p.locator('#dash-dettes button[onclick^="ouvrirReglement("]').count() == 2 and a.js("[].map.call(document.querySelectorAll('#dash-factures button'),function(b){return b.getAttribute('onclick');})") == ['ouvrirReglementClient(%d)' % ids['fac2'], 'ouvrirReglementClient(%d)' % ids['fac1']]
              and p.locator('#dash-alertes-stock button.lien-code').count() == 1, T(p, '#dash-factures').replace('\n', ' | '))
    p.click('#dash-dettes button[onclick="ouvrirReglement(%d)"]' % ids['br1']); p.wait_for_timeout(200)
    surAccueil = p.is_visible('#modal-reglement') and a.js(OU) == ['dashboard'] and a.js("document.getElementById('modal-reglement').parentNode===document.body")
    p.select_option('#reg-mode', 'VIREMENT'); p.fill('#reg-montant', '4000'); a.vider(); a.reponses = [True]; p.click('button[onclick="enregistrerReglement()"]'); a.repos(400)
    S.verifie('régler un fournisseur sans quitter l\'accueil : la fenêtre s\'ouvre sur l\'accueil, et après le paiement de 4 000 l\'accueil est à jour (dettes 116 500, bon à 80 000)', surAccueil and a.js(OU) == ['dashboard']
              and '116 500,00 DA' in T(p, '#dash-kpis') and '80 000,00 DA' in T(p, '#dash-dettes') and doc('bonsReception', 'BR-0001/26')['montantPaye'] == 4000, T(p, '#dash-dettes').replace('\n', ' | ') + str(a.dialogues))
    p.click('#dash-factures button[onclick="ouvrirReglementClient(%d)"]' % ids['fac2']); p.wait_for_timeout(200)
    surAccueil = p.is_visible('#modal-reglement-client') and p.input_value('#reg-cli-compte') == str(ids['cpt']) and a.js("document.getElementById('modal-reglement-client').parentNode===document.body")
    p.select_option('#reg-cli-mode', 'VIREMENT'); a.vider(); p.click('button[onclick="enregistrerReglementClient()"]'); a.repos(400)
    S.verifie('encaisser une facture sans quitter l\'accueil : 9 800 par virement, la facture passe à « payée », les créances tombent à 45 000, le bouton disparaît', surAccueil and a.js(OU) == ['dashboard'] and '45 000,00 DA' in T(p, '#dash-kpis')
              and '1 facture à encaisser' in T(p, '#dash-kpis') and doc('factures', 'FAC-0002/26')['statut'] == 'payee' and p.locator('#dash-factures button').count() == 1, T(p, '#dash-kpis').replace('\n', ' | ') + str(a.dialogues))
    p.click('#dash-alertes-stock button.lien-code'); p.wait_for_timeout(200)
    S.verifie('le code du produit en rupture ouvre sa fiche de stock', a.js(OU) == ['stock', 'stk-fiche'] and 'FILTRE À HUILE' in p.input_value('#fiche-prod-select-txt'), str(a.js(OU)))

    print('5. Caisse : ce qui reste à encaisser et à payer')
    a.aller('caisse'); p.wait_for_timeout(200); rc = T(p, '#ca-raccourcis').replace('\n', ' | ')
    S.verifie('trois tuiles sous les comptes : factures à encaisser 45 000 (1 facture), BL à encaisser 25 700 (2 bons validés), fournisseurs à régler 116 500 (2 bons de réception)', a.js(TUILES, 'ca-raccourcis') == ['creances', 'bl-a-regler', 'dettes']
              and 'FACTURES À ENCAISSER | 45 000,00 DA | 1 facture' in rc and 'BL À ENCAISSER | 25 700,00 DA | 2 bons validés' in rc and 'FOURNISSEURS À RÉGLER | 116 500,00 DA | 2 bons de réception' in rc
              and '-7 100,00 DA' in T(p, '#ca-kpis-comptes'), rc + ' // ' + T(p, '#ca-kpis-comptes').replace('\n', ' | '))
    vus = {}
    for nom in ('creances', 'bl-a-regler', 'dettes'):
        a.aller('caisse'); p.wait_for_timeout(80); p.click('#ca-raccourcis button[data-vers="%s"]' % nom); p.wait_for_timeout(150); vus[nom] = a.js(OU) + [p.locator({'creances': '#cr-list tr', 'bl-a-regler': '#bl-list tr', 'dettes': '#dette-list tr'}[nom]).count()]
    S.verifie('chaque tuile de la caisse mène à la liste de ce qui reste à régler', vus == {'creances': ['factures', 'fac-creances', 1], 'bl-a-regler': ['bl', 'bl-journal', 2], 'dettes': ['br', 'brj-dettes', 2]}, str(vus))
    a.aller('caisse'); p.click('#ca-tab-operation'); p.wait_for_timeout(150)
    aide = a.js("[].map.call(document.querySelectorAll('#op-aide [data-raccourci]'),function(b){return [b.textContent.trim(),b.offsetParent!==null];})"); vus = {}; rappel = T(p, '#op-aide') if p.is_visible('#op-aide') else ''
    for nom in ('creances', 'bl-a-regler', 'dettes'):
        a.aller('caisse'); p.click('#ca-tab-operation'); p.wait_for_timeout(80); p.click('#op-aide [data-raccourci="%s"]' % nom); p.wait_for_timeout(150); vus[nom] = a.js(OU)
    S.verifie('« Nouvelle opération » rappelle que le règlement d\'un bon se fait sur le bon, avec les trois accès directs', aide == [['Encaisser une facture', True], ['Encaisser un BL', True], ['Régler un fournisseur', True]]
              and vus == {'creances': ['factures', 'fac-creances'], 'bl-a-regler': ['bl', 'bl-journal'], 'dettes': ['br', 'brj-dettes']} and 'la caisse est alors mise à jour toute seule' in rappel, str(aide) + str(vus) + rappel)

    print('6. Dettes et créances : « Reste à payer », résumé du fournisseur ou du client choisi')
    a.aller('br'); p.click('#br-tab-dettes'); p.wait_for_timeout(150)
    comptes = {}
    for v in ('', 'reste', 'impayee', 'partielle', 'soldee'):
        p.select_option('#dette-filter-statut', v); p.wait_for_timeout(80); comptes[v] = p.locator('#dette-list tr').count()
    p.select_option('#dette-filter-statut', ''); tout = T(p, '#dette-resume').replace('\n', ' | ')
    p.fill('#dette-filter-fourn-txt', 'eurl'); p.click('#ac-dette-filter-fourn .ac-item'); p.wait_for_timeout(150); un = T(p, '#dette-resume').replace('\n', ' | '); lignes_un = p.locator('#dette-list tr').count()
    a.js("raccourci('dettes',%d)" % ids['f2']); p.wait_for_timeout(150); deux = [p.input_value('#dette-filter-fourn-txt'), p.input_value('#dette-filter-statut'), p.locator('#dette-list tr').count(), T(p, '#dette-resume').replace('\n', ' | ')]
    a.js("acSetValue('dette-filter-fourn','','');document.getElementById('dette-filter-statut').value='';renderDettes()")
    S.verifie('dettes : filtres Tous 3, Reste à payer 2, Non soldé 1, Partiel 1, Soldé 1 ; le résumé suit le fournisseur choisi (EURL PIÈCES DU SUD : 96 900 de bons, 16 900 payés, 80 000 de reste)',
              comptes == {'': 3, 'reste': 2, 'impayee': 1, 'partielle': 1, 'soldee': 1} and '133 400,00 DA' in tout and '116 500,00 DA' in tout and lignes_un == 2
              and un == 'TOTAL DETTES | 96 900,00 DA | TOTAL PAYÉ | 16 900,00 DA | RESTE DÛ | 80 000,00 DA' and deux == ['SARL AUTO OUARGLA', 'reste', 1, 'TOTAL DETTES | 36 500,00 DA | TOTAL PAYÉ | 0,00 DA | RESTE DÛ | 36 500,00 DA'], str(comptes) + ' / ' + un + ' / ' + str(deux))
    a.aller('factures'); p.click('#fac-tab-creances'); p.wait_for_timeout(150); comptes = {}
    for v in ('', 'reste', 'soldee'):
        p.select_option('#cr-filter-statut', v); p.wait_for_timeout(80); comptes[v] = p.locator('#cr-list tr').count()
    p.select_option('#cr-filter-statut', ''); p.fill('#cr-filter-client-txt', 'trans'); p.click('#ac-cr-filter-client .ac-item'); p.wait_for_timeout(150); un = T(p, '#cr-resume').replace('\n', ' | ')
    a.js("resetCRFilters()"); p.wait_for_timeout(100); tout = T(p, '#cr-resume').replace('\n', ' | ')
    S.verifie('créances : filtres Tous 2, Reste à encaisser 1, Soldé 1 ; le résumé suit le client choisi (TRANSPORT BENALI : 9 800 facturés, 9 800 encaissés)', comptes == {'': 2, 'reste': 1, 'soldee': 1}
              and un == 'TOTAL CRÉANCES | 9 800,00 DA | TOTAL ENCAISSÉ | 9 800,00 DA | RESTE À ENCAISSER | 0,00 DA' and '54 800,00 DA' in tout and '45 000,00 DA' in tout, str(comptes) + ' / ' + un + ' / ' + tout)
    p.select_option('#cr-filter-statut', 'reste'); p.wait_for_timeout(80); p.click('#cr-list button[onclick="ouvrirReglementClient(%d)"]' % ids['fac1']); p.wait_for_timeout(200)
    p.select_option('#reg-cli-mode', 'CHEQUE'); p.fill('#reg-cli-montant', '15000'); a.vider(); p.click('button[onclick="enregistrerReglementClient()"]'); p.wait_for_timeout(60)
    tout_de_suite = T(p, '#cr-list').replace('\t', ' | ').replace('\n', ' | '); a.repos(300)
    S.verifie('encaissement depuis « Créances clients » : la liste est à jour tout de suite (partiel, 15 000 payés, 30 000 de reste), sans changer d\'onglet', a.js(OU) == ['factures', 'fac-creances'] and 'PARTIEL' in tout_de_suite
              and '15 000,00 DA' in tout_de_suite and '30 000,00 DA' in tout_de_suite, tout_de_suite)
    S.verifie('journal des factures : le bouton d\'encaissement porte son nom', (p.click('#fac-tab-journal') or True) and (p.wait_for_timeout(120) or True)
              and [b.strip() for b in p.locator('#fac-list button[onclick^="ouvrirReglementClient("]').all_inner_texts()] == ['ENCAISSER'], str(p.locator('#fac-list button[onclick^="ouvrirReglementClient("]').all_inner_texts()))

    print('7. « Valider et régler », « Valider et encaisser », « Émettre et encaisser »')
    def remplir_br(qte, pu):
        a.aller('br'); p.click('#br-tab-nouveau'); p.fill('#br-fournisseur-txt', 'eurl'); p.click('#ac-br-fournisseur .ac-item')
        p.fill('#br-rech-des', 'FILTRE'); p.click('#br-rech-resultats > div')
        n = p.locator('#br-lines-container input[type=number]'); n.nth(0).fill(str(qte)); n.nth(0).dispatch_event('change')
        n = p.locator('#br-lines-container input[type=number]'); n.nth(1).fill(str(pu)); n.nth(1).dispatch_event('change')
    a.aller('br'); p.click('#br-tab-nouveau'); a.js('resetBRForm()'); a.vider(); p.click('#br-valider-regler'); p.wait_for_timeout(150)
    S.verifie('réception incomplète : « Valider et régler » dit ce qui manque, rien n\'est enregistré, aucune fenêtre de règlement', alertes(a) == ['SÉLECTIONNEZ UN FOURNISSEUR.'] and not p.is_visible('#modal-reglement')
              and a.js("bonsReception.length") == 4 and a.js("enchaineReglement") is None, str(a.dialogues))
    remplir_br(10, 800); a.vider(); p.click('#br-valider-regler'); a.repos(400)
    info = T(p, '#reglement-info').replace('\n', ' | ')
    S.verifie('« Valider et régler » : le bon BR-0005/26 est validé (stock 10) et sa fenêtre de règlement s\'ouvre aussitôt, sans message intermédiaire', a.dialogues == [] and p.is_visible('#modal-reglement')
              and info.startswith('BR-0005/26 VALIDÉ — STOCK MIS À JOUR. | BR-0005/26 — EURL PIÈCES DU SUD') and 'RESTE : 8 000,00 DA' in info and p.input_value('#reg-montant') == '8000.00'
              and doc('bonsReception', 'BR-0005/26')['statut'] == 'valide' and a.js("produits[0].stock") == 10 and a.js(OU) == ['br', 'brj-bons'], info + str(a.dialogues))
    p.keyboard.press('Escape'); p.wait_for_timeout(150)
    S.verifie('Échap ferme la fenêtre : le bon reste validé, non payé, avec son bouton « Régler » dans le journal', not p.is_visible('#modal-reglement') and doc('bonsReception', 'BR-0005/26').get('montantPaye', 0) == 0
              and p.locator('#br-list tr:has-text("BR-0005/26") button[onclick^="ouvrirReglement("]').count() == 1 and len(docs('operationsCaisse')) == 5, str(len(docs('operationsCaisse'))))
    remplir_br(1, 100); a.vider(); p.click('button[onclick="saveBR(\'valide\')"]'); a.repos(300)
    S.verifie('le bouton « Valider » habituel garde son message et n\'ouvre pas de fenêtre', alertes(a) == ['BR BR-0006/26 VALIDÉ — STOCK MIS À JOUR.\nTOTAL TTC : 100,00 DA'] and not p.is_visible('#modal-reglement'), str(a.dialogues))
    # bon de livraison
    a.aller('bl'); p.click('#bl-tab-nouveau'); p.fill('#bl-client-txt', 'trans'); p.click('#ac-bl-client .ac-item'); p.wait_for_timeout(100)
    p.click('button[onclick="addBLLineFromServices()"]'); p.wait_for_timeout(200); choix(p, 'bls-svc-id'); p.wait_for_timeout(100); p.click('button[onclick="confirmerAjoutBLService()"]'); p.wait_for_timeout(200)
    a.vider(); p.click('#bl-valider-regler'); a.repos(400); info = T(p, '#regl-bl-info').replace('\n', ' | ')
    ouvert = a.dialogues == [] and p.is_visible('#modal-regl-bl') and info.startswith('BL-0004/26 VALIDÉ. | BL-0004/26 — TRANSPORT BENALI') and p.input_value('#regl-bl-compte') == str(ids['cpt']) and p.input_value('#regl-bl-montant') == '1500.00'
    p.select_option('#regl-bl-mode', 'ESPECES'); a.vider(); p.press('#regl-bl-montant', 'Enter'); a.repos(400)
    bl4 = doc('bonsLivraison', 'BL-0004/26'); opbl = [o for o in docs('operationsCaisse') if o.get('docId') == bl4['id']]
    S.verifie('« Valider et encaisser » : le BL-0004/26 est validé, sa fenêtre s\'ouvre, Entrée encaisse 1 500 en espèces ; le bon passe à « réglé », une entrée de caisse « VENTE » est créée', ouvert and bl4['statut'] == 'regle'
              and [(o['type'], o['montant'], o['categorie'], o['libelle']) for o in opbl] == [('encaissement', 1500, 'VENTE', 'RÈGLEMENT BL-0004/26 — TRANSPORT BENALI')] and a.js(OU) == ['bl', 'bl-journal']
              and alertes(a) == ['BL BL-0004/26 SOLDÉ.\nENCAISSÉ : 1 500,00 DA\nRESTE : 0,00 DA'], info + str(a.dialogues))
    # facture
    a.aller('factures'); p.click('#fac-tab-nouveau'); p.wait_for_timeout(120); a.js('resetFACForm()'); p.fill('#fac-client-txt', 'trans'); p.click('#ac-fac-client .ac-item'); p.wait_for_timeout(100)
    # la ligne est tapée comme le fait l'utilisateur : clic, frappe, puis Tab
    p.click('button[onclick="addFACLine()"]'); p.wait_for_timeout(100); p.locator('#fac-lines-container input').nth(0).click(); p.keyboard.type('diagnostic complet')
    p.locator('#fac-lines-container input[type=number]').nth(1).click(); p.keyboard.press('Control+a'); p.keyboard.type('2000'); p.keyboard.press('Tab'); p.wait_for_timeout(150)
    a.vider(); p.click('#fac-valider-regler'); a.repos(400); info = T(p, '#reglement-client-info').replace('\n', ' | ')
    ouvert = a.dialogues == [] and p.is_visible('#modal-reglement-client') and info.startswith('FAC-0004/26 ÉMISE. | FAC-0004/26 — TRANSPORT BENALI') and p.input_value('#reg-cli-montant') == '2000.00'
    timbre = a.js("calcTimbre(2000)"); p.select_option('#reg-cli-mode', 'ESPECES'); p.wait_for_timeout(100); info2 = T(p, '#reglement-client-info').replace('\n', ' | '); propose = p.input_value('#reg-cli-montant')
    a.vider(); p.press('#reg-cli-ref', 'Enter'); a.repos(400); f4 = doc('factures', 'FAC-0004/26'); opf = [o for o in docs('operationsCaisse') if o.get('docId') == f4['id']]
    S.verifie('« Émettre et encaisser » : la facture FAC-0004/26 est émise, sa fenêtre s\'ouvre ; en espèces le droit de timbre s\'ajoute ; Entrée (depuis la référence) encaisse : facture « payée », entrée de caisse « RECOUVREMENT »',
              ouvert and timbre > 0 and 'ÉMISE.' in info2 and 'DROIT DE TIMBRE' in info2 and propose == '%.2f' % (2000 + timbre) and f4['statut'] == 'payee' and f4['timbre'] == timbre
              and [(o['type'], o['montant'], o['categorie']) for o in opf] == [('encaissement', 2000 + timbre, 'RECOUVREMENT')] and a.js(OU) == ['factures', 'fac-journal'], info + ' / ' + info2 + ' / ' + propose + str(a.dialogues))
    a.aller('bl'); p.wait_for_timeout(120); p.click('#bl-list button[onclick="creerFACdepuisBL(%d)"]' % bl4['id']); p.wait_for_timeout(250)
    a.vider(); p.click('#fac-valider-regler'); a.repos(400); f5 = doc('factures', 'FAC-0005/26')
    S.verifie('facture d\'un bon déjà réglé : « Émettre et encaisser » émet la facture, déjà payée par le bon ; il n\'y a rien à encaisser, donc pas de fenêtre, et le message habituel', alertes(a) == ['FACTURE FAC-0005/26 ÉMISE.']
              and not p.is_visible('#modal-reglement-client') and f5['statut'] == 'payee' and f5['montantPaye'] == 1500 and doc('bonsLivraison', 'BL-0004/26')['statut'] == 'facture', str(a.dialogues) + str(f5.get('statut')))

    print('8. Fenêtres de règlement : clavier, deux comptes')
    S.verifie('les trois fenêtres de règlement sont rattachées à la page entière (elles s\'ouvrent depuis n\'importe quel écran)', a.js("['modal-reglement','modal-regl-bl','modal-reglement-client'].map(function(i){var m=document.getElementById(i);return m.parentNode===document.body&&m.className.indexOf('modal-overlay')>=0;})") == [True, True, True])
    a.aller('br'); p.wait_for_timeout(120); avant = len(docs('operationsCaisse'))
    p.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); p.wait_for_timeout(200); p.select_option('#reg-mode', 'ESPECES'); p.focus('#reg-mode'); a.vider(); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    surListe = p.is_visible('#modal-reglement') and a.dialogues == [] and len(docs('operationsCaisse')) == avant
    p.focus('button[onclick="fermerModalReglement()"].btn'); p.keyboard.press('Enter'); p.wait_for_timeout(200)
    S.verifie('Entrée sur la liste « Mode de paiement » n\'enregistre rien (seul le montant ou la référence valident) ; Entrée sur « Annuler » ferme sans payer', surListe and not p.is_visible('#modal-reglement') and len(docs('operationsCaisse')) == avant, str(a.dialogues))
    a.js("comptesCaisse.push({id:nouvelId(),nom:'BANQUE BNA',type:'banque',soldeInit:0});sauvegarder()"); a.repos(300)
    p.click('#br-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); p.wait_for_timeout(200); vide1 = p.input_value('#reg-compte'); p.select_option('#reg-mode', 'CHEQUE'); a.vider(); p.click('button[onclick="enregistrerReglement()"]'); p.wait_for_timeout(120); r1 = alertes(a); p.keyboard.press('Escape')
    a.aller('bl'); p.wait_for_timeout(120); p.click('#bl-list button[onclick="ouvrirReglementBL(%d)"]' % ids['bl2']); p.wait_for_timeout(200); vide2 = p.input_value('#regl-bl-compte'); p.select_option('#regl-bl-mode', 'ESPECES'); a.vider(); p.press('#regl-bl-montant', 'Enter'); p.wait_for_timeout(120); r2 = alertes(a); p.keyboard.press('Escape')
    a.aller('factures'); p.wait_for_timeout(120); p.click('#fac-list button[onclick="ouvrirReglementClient(%d)"]' % ids['fac1']); p.wait_for_timeout(200); vide3 = p.input_value('#reg-cli-compte'); p.select_option('#reg-cli-mode', 'CHEQUE'); a.vider(); p.press('#reg-cli-montant', 'Enter'); p.wait_for_timeout(120); r3 = alertes(a); p.keyboard.press('Escape'); p.wait_for_timeout(100)
    S.verifie('avec deux comptes de caisse, aucun n\'est choisi d\'avance et les trois fenêtres exigent le choix ; rien n\'est enregistré', [vide1, vide2, vide3] == ['', '', ''] and r1 == ['CHOISISSEZ LE COMPTE QUI PAIE.'] and r2 == ['SÉLECTIONNEZ UN COMPTE.'] and r3 == ['SÉLECTIONNEZ UN COMPTE.']
              and len(docs('operationsCaisse')) == avant and not p.is_visible('#modal-reglement-client'), str([vide1, vide2, vide3, r1, r2, r3]))
    S.verifie('la règle de la caisse tient : une opération née d\'un règlement ne se supprime pas depuis le journal de caisse', (a.aller('caisse') or True) and (p.click('#ca-tab-journal') or True) and (p.wait_for_timeout(150) or True) and (a.vider() or True)
              and (a.js("supprimerOp(%d)" % opbl[0]['id']) or True) and alertes(a) == ['CETTE OPÉRATION VIENT D\'UN RÈGLEMENT : ELLE NE PEUT PAS ÊTRE SUPPRIMÉE ICI.'] and len(docs('operationsCaisse')) == avant, str(a.dialogues))

    print('9. Chaque rôle ne voit que les raccourcis des écrans qu\'il a')
    m = Poste(nav, 'magasinier').ouvrir().connexion('magasin@essai.dz', 'secret2'); pm = m.page; m.repos()
    k = Poste(nav, 'caissier').ouvrir().connexion('caisse@essai.dz', 'secret3'); pk = k.page; k.repos()
    S.verifie('compte en lecture seule : aucun accès direct, une seule tuile cliquable (le chiffre d\'affaires, vers les rapports), aucun bouton « Régler » ni « Encaisser »', m.js("sessionUser.role") == 'lecture' and m.js(ACTIONS) == []
              and not pm.is_visible('#dash-raccourcis') and m.js(TUILES, 'dash-kpis') == ['ca'] and pm.locator('#dash-kpis .stat-card').count() == 8 and pm.locator('#dash-dettes button, #dash-factures button, #dash-alertes-stock button').count() == 0, str(m.js(ACTIONS)) + str(m.js(TUILES, 'dash-kpis')))
    a.aller('parametres'); a.js("showParTab('utilisateurs')"); p.wait_for_timeout(200)
    for uid, role in (('uidMagasin', 'magasinier'), ('uidCaisse', 'caissier')):
        idu = a.js("(uid)=>utilisateurs.find(function(u){return u.uid===uid;}).id", uid)
        p.click('button[onclick="editUtilisateur(%d)"]' % idu); p.select_option('#usr-role', role); p.click('button[onclick="saveUtilisateur()"]'); a.repos(300)
    pm.wait_for_timeout(600); pk.wait_for_timeout(300)
    S.verifie('magasinier (dès que son rôle est donné, sans recharger) : Réception, Commande ; tuiles du stock ; il ne règle pas les fournisseurs : aucun « Régler », aucun « Encaisser »', m.js("sessionUser.role") == 'magasinier'
              and m.js(ACTIONS) == ['Réception', 'Commande'] and m.js(TUILES, 'dash-kpis') == ['ruptures', 'alertes'] and pm.locator('#dash-dettes > div').count() >= 2 and pm.locator('#dash-dettes button').count() == 0
              and pm.locator('#dash-factures button').count() == 0 and pm.locator('#dash-alertes-stock button').count() == 0, str(m.js(ACTIONS)) + str(m.js(TUILES, 'dash-kpis')))
    S.verifie('caissier : Facture, Encaisser une facture, Encaisser un BL, Régler un fournisseur, Opération de caisse ; tuiles caisse, créances, dettes, factures émises ; « Régler » dans les dettes et « Encaisser » dans les dernières factures', k.js("sessionUser.role") == 'caissier'
              and k.js(ACTIONS) == ['Facture', 'Encaisser une facture', 'Encaisser un BL', 'Régler un fournisseur', 'Opération de caisse', 'Arrêté de caisse'] and k.js(TUILES, 'dash-kpis') == ['caisse', 'creances', 'dettes', 'fac-emises']
              and pk.locator('#dash-dettes button[onclick^="ouvrirReglement("]').count() >= 2 and pk.locator('#dash-factures button[onclick^="ouvrirReglementClient("]').count() == 1, str(k.js(ACTIONS)) + str(k.js(TUILES, 'dash-kpis')))
    k.aller('caisse'); pk.wait_for_timeout(200); tk = k.js(TUILES, 'ca-raccourcis'); pk.click('#ca-tab-operation'); pk.wait_for_timeout(120)
    aidek = k.js("[].map.call(document.querySelectorAll('#op-aide [data-raccourci]'),function(b){return [b.textContent.trim(),b.offsetParent!==null];})")
    m.vider(); m.js("raccourci('dettes')"); m.js("ouvrirReglement(%d)" % ids['br2']); m.js("ouvrirReglementBL(%d)" % ids['bl2']); m.js("raccourci('bl-nouveau')"); pm.wait_for_timeout(120)
    S.verifie('caissier, dans la caisse : les trois tuiles (factures, BL, fournisseurs) et les trois liens ; magasinier : régler un fournisseur ou encaisser un BL lui est refusé avec un message clair', tk == ['creances', 'bl-a-regler', 'dettes']
              and aidek == [['Encaisser une facture', True], ['Encaisser un BL', True], ['Régler un fournisseur', True]] and m.js(OU) == ['dashboard'] and not pm.is_visible('#modal-reglement') and not pm.is_visible('#modal-regl-bl')
              and alertes(m) == ['VOTRE RÔLE NE DONNE PAS ACCÈS À CET ÉCRAN.', 'VOTRE RÔLE NE PERMET PAS DE RÉGLER UN FOURNISSEUR.', 'VOTRE RÔLE NE PERMET PAS D\'ENCAISSER UN BON DE LIVRAISON.', 'VOTRE RÔLE NE DONNE PAS ACCÈS À CET ÉCRAN.'], str(tk) + str(aidek) + str(m.dialogues))
    m.aller('br'); pm.wait_for_timeout(150); vm = [pm.is_visible('#br-tab-nouveau'), pm.locator('#br-list button[onclick^="ouvrirReglement("]').count(), pm.locator('#br-list button[onclick^="annulerBR("]').count() > 0]
    pm.click('#br-tab-dettes'); pm.wait_for_timeout(120); vm += [pm.locator('#dette-list tr').count() > 0, pm.locator('#dette-list button[onclick^="ouvrirReglement("]').count()]; pm.click('#br-tab-nouveau'); pm.wait_for_timeout(120); vm += [pm.is_visible('#br-valider-regler'), pm.is_visible('button[onclick="saveBR(\'valide\')"]')]
    k.aller('br'); pk.wait_for_timeout(150); vk = [pk.is_visible('#br-tab-nouveau'), pk.is_visible('#br-tab-dettes'), pk.locator('#br-list button[onclick^="ouvrirReglement("]').count() > 0, pk.locator('#br-list button[onclick^="annulerBR("], #br-list button[onclick^="editBR("]').count()]
    k.js("showBRTab('nouveau')"); pk.wait_for_timeout(100); vk += [pk.is_visible('#br-nouveau'), k.js(OU)]; k.aller('bl'); pk.wait_for_timeout(150)
    vk += [pk.is_visible('#bl-tab-nouveau'), pk.locator('#bl-list button[onclick^="ouvrirReglementBL("]').count() > 0, pk.locator('#bl-list button[onclick^="annulerBL("], #bl-list button[onclick^="editBL("]').count(), pk.locator('#bl-list button[onclick^="creerFACdepuisBL("]').count() > 0]
    S.verifie('magasinier dans « Réceptions » : il crée et annule ses bons, voit les dettes, sans aucun « Régler » ni « Valider et régler » ; caissier dans « Réceptions » et « Livraisons » : il règle, encaisse et facture, sans « Nouveau », ni modification, ni annulation',
              vm == [True, 0, True, True, 0, False, True] and vk == [False, True, True, 0, False, ['br', 'brj-bons'], False, True, 0, True], str(vm) + str(vk))
    k.aller('dashboard'); pk.wait_for_timeout(150); pk.click('#dash-factures button[onclick="ouvrirReglementClient(%d)"]' % ids['fac1']); pk.wait_for_timeout(200)
    pk.select_option('#reg-cli-mode', 'ESPECES'); pk.select_option('#reg-cli-compte', str(ids['cpt'])); pk.fill('#reg-cli-montant', '10000'); k.vider(); pk.click('button[onclick="enregistrerReglementClient()"]'); k.repos(400)
    a.aller('br'); p.click('#br-tab-dettes'); p.wait_for_timeout(150); avant_a = T(p, '#dette-list tr:has-text("BR-0002/26")').replace('\t', ' | ')
    pk.click('#dash-raccourcis button[data-vers="dettes"]'); pk.wait_for_timeout(200); pk.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % ids['br2']); pk.wait_for_timeout(200)
    pk.select_option('#reg-mode', 'ESPECES'); pk.select_option('#reg-compte', str(ids['cpt'])); pk.fill('#reg-montant', '6500'); k.vider(); k.reponses = [True]; pk.click('button[onclick="enregistrerReglement()"]'); k.repos(400)
    pk.click('.nav-btn[data-page="dashboard"]'); pk.wait_for_timeout(150); pk.click('#dash-raccourcis button[data-vers="bl-a-regler"]'); pk.wait_for_timeout(200); pk.click('#bl-list button[onclick="ouvrirReglementBL(%d)"]' % ids['bl2']); pk.wait_for_timeout(200)
    pk.select_option('#regl-bl-mode', 'ESPECES'); pk.select_option('#regl-bl-compte', str(ids['cpt'])); k.vider(); pk.press('#regl-bl-montant', 'Enter'); k.repos(400)
    S.verifie('le caissier encaisse 10 000 sur une facture depuis son accueil, règle 6 500 à un fournisseur par « Régler un fournisseur » et encaisse un bon de livraison (7 200) par « Encaisser un BL » : les trois règlements sont enregistrés', doc('factures', 'FAC-0001/26')['montantPaye'] == 25000
              and doc('bonsReception', 'BR-0002/26')['montantPaye'] == 6500 and doc('bonsLivraison', 'BL-0002/26')['statut'] == 'regle' and k.js(OU) == ['bl', 'bl-journal'] and len(docs('operationsCaisse')) == avant + 3, str(k.dialogues))
    p.wait_for_timeout(900); apres_a = T(p, '#dette-list tr:has-text("BR-0002/26")').replace('\t', ' | ')
    S.verifie('pendant ce temps, l\'administrateur regardait « Dettes fournisseurs » : sa liste s\'est mise à jour toute seule (le bon passe de « non soldé » à « partiel »), sans quitter l\'onglet',
              'NON SOLDÉ' in avant_a and 'PARTIEL' in apres_a and '6 500,00 DA' in apres_a and a.js(OU) == ['br', 'brj-dettes'], avant_a + ' → ' + apres_a)

    print('10. Sur téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos(); tp.wait_for_timeout(200)
    geo = t.js("""(function(){ var z=document.getElementById('dash-raccourcis').getBoundingClientRect(), dehors=[];
      [].forEach.call(document.querySelectorAll('#dash-raccourcis button, #dash-kpis .stat-card'),function(b){ var r=b.getBoundingClientRect(); if(r.left<0||r.right>innerWidth+0.5||r.width<40||r.height<30) dehors.push(b.textContent.trim().slice(0,20)); });
      return [document.documentElement.scrollWidth-innerWidth<=1, dehors, document.querySelectorAll('#dash-raccourcis button').length, z.height>0]; })()""")
    tp.click('#dash-kpis button[data-vers="dettes"]'); tp.wait_for_timeout(250); ou = t.js(OU)
    rang = t.js("(function(){var r=document.querySelector('#page-br > .onglets').getBoundingClientRect(),d=[];[].forEach.call(document.querySelectorAll('#page-br > .onglets .btn'),function(b){var x=b.getBoundingClientRect();if(x.left<0||x.right>innerWidth+0.5||x.width<50)d.push(b.id);});return [d,document.documentElement.scrollWidth-innerWidth<=1];})()")
    tp.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % ids['br1']); tp.wait_for_timeout(250)
    bo1 = t.js("(function(){var r=document.querySelector('#modal-reglement .modal-box').getBoundingClientRect(),b=document.querySelector('button[onclick=\"enregistrerReglement()\"]').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5&&r.top>=0&&b.right<=innerWidth&&b.width>80;})()")
    tp.keyboard.press('Escape'); tp.wait_for_timeout(100)
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('factures'); tp.wait_for_timeout(200); tp.click('#fac-list button[onclick="ouvrirReglementClient(%d)"]' % ids['fac1']); tp.wait_for_timeout(250)
    bo2 = t.js("(function(){var r=document.querySelector('#modal-reglement-client .modal-box').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5&&r.top>=0;})()"); tp.keyboard.press('Escape'); tp.wait_for_timeout(100)
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('caisse'); tp.wait_for_timeout(250)
    geoc = t.js("(function(){var d=[];[].forEach.call(document.querySelectorAll('#ca-raccourcis .stat-card'),function(b){var r=b.getBoundingClientRect();if(r.left<0||r.right>innerWidth+0.5||r.width<120)d.push(b.textContent.trim().slice(0,20));});return [d,document.documentElement.scrollWidth-innerWidth<=1,document.querySelectorAll('#ca-raccourcis .stat-card').length];})()")
    tp.click('#ca-tab-operation'); tp.wait_for_timeout(200); geoa = t.js("(function(){var d=[];[].forEach.call(document.querySelectorAll('#op-aide [data-raccourci]'),function(b){var r=b.getBoundingClientRect();if(r.left<0||r.right>innerWidth+0.5)d.push(b.textContent.trim());});return [d,document.documentElement.scrollWidth-innerWidth<=1];})()")
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('bl'); tp.wait_for_timeout(200); tp.click('#bl-tab-nouveau'); tp.wait_for_timeout(200)
    geob = t.js("(function(){var b=document.getElementById('bl-valider-regler').getBoundingClientRect();return b.left>=0&&b.right<=innerWidth+0.5&&b.width>100&&document.documentElement.scrollWidth-innerWidth<=1;})()")
    S.verifie('téléphone : accès directs et tuiles tiennent dans l\'écran, la tuile « Dettes » mène aux dettes, les trois onglets des réceptions sont visibles, les fenêtres de règlement tiennent dans l\'écran, « Valider et encaisser » est atteignable',
              geo == [True, [], 10, True] and ou == ['br', 'brj-dettes'] and rang == [[], True] and bo1 and bo2 and geoc == [[], True, 3] and geoa == [[], True] and geob and t.js(CACHEES) == [], str([geo, ou, rang, bo1, bo2, geoc, geoa, geob]))

    print('11. Rien de cassé')
    vus = {}
    for page in ('dashboard', 'bc', 'br', 'bl', 'devis', 'factures', 'stock', 'caisse', 'rapports', 'donnees', 'parametres'):
        a.aller(page); p.wait_for_timeout(100); c = a.js(CACHEES)
        if c: vus[page] = c
    S.verifie('sur les onze écrans, aucune rangée d\'onglets n\'est cachée', vus == {}, str(vus))
    # aucun bouton d'un journal ne doit sortir du cadre du tableau (il faudrait faire défiler pour l'atteindre)
    DEBORD = """()=>{ var m=0; [].forEach.call(document.querySelectorAll('.page.active .table-wrap'),function(w){ if(w.offsetParent===null) return; var cadre=w.getBoundingClientRect();
      [].forEach.call(w.querySelectorAll('tbody button'),function(b){ var r=b.getBoundingClientRect(); if(r.width) m=Math.max(m,Math.ceil(r.right-cadre.right)); }); }); return m; }"""
    dehors = {}; rangs = {}
    for largeur in (1920, 1600, 1440, 1366, 1280):
        p.set_viewport_size({'width': largeur, 'height': 800})
        for page, onglet in (('bc', ''), ('br', ''), ('br', "showBRTab('dettes')"), ('bl', ''), ('devis', ''), ('factures', ''), ('factures', "showFacTab('creances')")):
            a.aller(page)
            if onglet: a.js(onglet)
            p.wait_for_timeout(100); d = a.js(DEBORD)
            if d > 0: dehors['%d %s %s' % (largeur, page, onglet)] = d
        if largeur >= 1366:
            a.aller('bl'); p.wait_for_timeout(100); rangs[largeur] = a.js("(function(){var g=document.querySelector('#bl-list button[onclick^=\"creerFACdepuisBL(\"]');if(!g)return -1;g=g.parentNode;var hauts={};[].forEach.call(g.children,function(b){hauts[Math.round(b.getBoundingClientRect().top)]=1;});return Object.keys(hauts).length;})()")
    p.set_viewport_size({'width': 1366, 'height': 800})
    S.verifie('de 1920 à 1280 points de large, tous les boutons des journaux restent dans le cadre de leur tableau ; à partir de 1366, ceux d\'un bon de livraison tiennent sur un seul rang', dehors == {} and all(v == 1 for v in rangs.values()) and len(rangs) == 4, str(dehors) + str(rangs))
    # les dates s'écrivent jour/mois/année partout, y compris la validité d'un devis et l'historique des paiements d'un bon
    a.js("""()=>{ var c=clients[0]; devis.push({id:nouvelId(),numero:'DEV-0001/26',date:today(),dateExpiration:'2027-03-15',clientId:c.id,clientNom:c.nom,vehiculeInfo:'',lignes:[{designation:'VIDANGE',qte:1,pu:2000,remise:0,total:2000}],
      totalHT:2000,totalTVA:0,totalTTC:2000,avecTva:false,tva:19,statut:'envoye',notes:''}); sauvegarder(); }"""); a.repos(300)
    a.aller('devis'); p.wait_for_timeout(150); dv = T(p, '#dv-list'); a.vider(); a.js("voirHistoriquePaiements(%d)" % ids['br3']); hist = alertes(a)[0]
    import re
    S.verifie('aucune date écrite année-mois-jour : la validité d\'un devis s\'affiche 15/03/2027, l\'historique des paiements d\'un bon donne ses dates en jour/mois/année', '15/03/2027' in dv and not re.search(r'20\d\d-\d\d-\d\d', dv)
              and not re.search(r'20\d\d-\d\d-\d\d', hist) and len(re.findall(r'\d\d/\d\d/20\d\d — ', hist)) == 2 and 'RESTE DÛ' in hist, dv.replace('\n', ' | ')[:200] + ' // ' + hist.replace('\n', ' | '))
    for x, nom in ((a, 'patron'), (m, 'magasinier'), (k, 'caissier'), (t, 'téléphone')):
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script sur les quatre postes', not a.erreurs and not m.erreurs and not k.erreurs and not t.erreurs)
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
