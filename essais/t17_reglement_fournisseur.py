# Essai 17 : régler un fournisseur, par les vrais boutons de l'écran — Réceptions > Dettes fournisseurs > Régler —
#            et le retrouver dans la Caisse. Contrôle aussi qu'aucune rangée d'onglets n'est cachée par la feuille de style
#            (la rangée « Journal BR / Dettes fournisseurs » l'a été de la version 1.4 à la version 1.8 ;
#            depuis la version 2.0, « Dettes fournisseurs » est un onglet de premier niveau des réceptions).
import sys, json
from outils import *
S = Suite()
base_vide()
def docs(table): return [json.loads(v) for v in ((base().get('logispro') or {}).get(table) or {}).values()]
# une rangée d'onglets dont le contenant est affiché mais qui, elle, ne l'est pas ; ou un onglet sans taille
CACHEES = """()=>{ var out=[];
  [].forEach.call(document.querySelectorAll('.onglets'),function(r){
    var p=r.parentNode, parentVisible=!!p&&(p.offsetWidth>0||p.offsetHeight>0);
    if(!parentVisible) return;
    if(getComputedStyle(r).display==='none'||r.offsetHeight===0){ out.push((p.id||p.className||p.tagName)+' : rangée cachée'); return; }
    [].forEach.call(r.querySelectorAll('.btn'),function(b){ if(getComputedStyle(b).display!=='none'&&(b.offsetWidth===0||b.offsetHeight===0)) out.push((b.id||b.textContent.trim())+' : onglet sans taille'); });
  });
  return out; }"""
SEMER = """()=>{ var dt=today();
  var f1={id:nouvelId(),nom:'EURL PIÈCES DU SUD'}, f2={id:nouvelId(),nom:'SARL AUTO OUARGLA'}; fournisseurs.push(f1,f2);
  [[f1,84000],[f2,36500],[f1,12900]].forEach(function(x,i){ bonsReception.push({id:nouvelId(),numero:'BR-000'+(i+1)+'/26',date:dt,fournisseurId:x[0].id,fournisseurNom:x[0].nom,refBC:'',tva:0,avecTva:false,notes:'',
    lignes:[{produitId:null,designation:'PIÈCES DIVERSES',refFab:'',marque:'',qte:1,pu:x[1],total:x[1],impactStock:false}],totalHT:x[1],totalTVA:0,totalTTC:x[1],statut:'valide',montantPaye:0}); });
  sauvegarder(); }"""
def texte(page, sel): return page.inner_text(sel).replace('\u00a0', ' ')

with sync_playwright() as pw:
    nav = navigateur(pw)
    a = Poste(nav, 'patron').ouvrir().connexion('patron@essai.dz', 'secret1'); p = a.page; a.repos()
    a.js(SEMER); a.repos(400)

    print('1. Aucune rangée d\'onglets n\'est cachée')
    vus = {}
    for page, ouvrir in [('dashboard', ''), ('bc', "showBCTab('journal')"), ('br', "showBRTab('journal')"), ('bl', "showBLTab('journal')"), ('devis', "showDevisTab('journal')"), ('factures', "showFacTab('journal')"),
                         ('stock', ''), ('caisse', ''), ('rapports', ''), ('donnees', ''), ('parametres', '')]:
        a.aller(page); p.wait_for_timeout(120)
        if ouvrir: a.js(ouvrir); p.wait_for_timeout(120)
        c = a.js(CACHEES)
        if c: vus[page] = c
    S.verifie('sur les onze écrans, toutes les rangées d\'onglets affichables sont affichées, et chaque onglet a une taille', vus == {}, str(vus))

    print('2. Réceptions > Dettes fournisseurs, par les boutons')
    a.aller('br'); p.wait_for_timeout(200)
    g = a.js("(function(){var r=document.querySelector('#page-br > .onglets'),b=document.getElementById('br-tab-dettes').getBoundingClientRect();return [getComputedStyle(r).display,b.width>60,b.height>20,b.top>=0&&b.bottom<=innerHeight];})()")
    S.verifie('dans les réceptions, l\'onglet « Dettes fournisseurs » est visible à côté de « Nouveau BR » et « Journal BR »', g == ['flex', True, True, True] and p.is_visible('#br-tab-dettes') and p.is_visible('#br-tab-journal') and p.is_visible('#br-tab-nouveau'), str(g))
    p.click('#br-tab-dettes'); p.wait_for_timeout(200)
    S.verifie('« Dettes fournisseurs » : les trois bons validés, leur reste dû, et un bouton « Régler » par bon', p.is_visible('#brj-dettes') and p.locator('#dette-list tr').count() == 3 and p.locator('#dette-list button[onclick^="ouvrirReglement("]').count() == 3
              and 'RESTE DÛ' in texte(p, '#dette-resume') and '133 400,00 DA' in texte(p, '#dette-resume') and texte(p, '#dette-list').count('NON SOLDÉ') == 3, texte(p, '#dette-resume').replace('\n', ' | '))

    print('3. Régler un fournisseur')
    br3 = a.js("bonsReception.find(function(x){return x.numero==='BR-0003/26';}).id")
    p.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % br3); p.wait_for_timeout(200)
    S.verifie('« Régler » ouvre la fenêtre de règlement : bon, total, payé, reste, montant proposé = le reste, compte de caisse avec son solde, déjà choisi puisqu\'il n\'y en a qu\'un', p.is_visible('#modal-reglement') and 'BR-0003/26 — EURL PIÈCES DU SUD' in texte(p, '#reglement-info')
              and 'RESTE : 12 900,00 DA' in texte(p, '#reglement-info') and p.input_value('#reg-montant') == '12900.00' and a.js("[].map.call(document.getElementById('reg-compte').options,function(o){return o.text.replace(/\\u00a0/g,' ');})") == ['-- CHOISIR --', 'CAISSE PRINCIPALE (0,00 DA)'] and p.input_value('#reg-compte') == str(a.js('comptesCaisse[0].id')),
              texte(p, '#reglement-info').replace('\n', ' | '))
    a.vider(); p.click('button[onclick="enregistrerReglement()"]'); p.wait_for_timeout(100); r1 = a.dernier()
    p.select_option('#reg-mode', 'CHEQUE'); p.select_option('#reg-compte', ''); p.click('button[onclick="enregistrerReglement()"]'); p.wait_for_timeout(100); r2 = a.dernier()
    p.select_option('#reg-compte', index=1); p.fill('#reg-montant', '20000'); a.vider(); a.reponses = [True]; p.click('button[onclick="enregistrerReglement()"]'); p.wait_for_timeout(100); r3 = [d[1].replace('\u00a0', ' ') for d in a.dialogues if d[0] == 'alert']
    S.verifie('contrôles : mode de paiement exigé, compte exigé, montant supérieur au reste refusé ; rien n\'est enregistré', r1 == ['SÉLECTIONNEZ UN MODE DE PAIEMENT.'] and r2 == ['CHOISISSEZ LE COMPTE QUI PAIE.'] and r3 == ['MONTANT SUPÉRIEUR AU RESTE DÛ (12 900,00 DA).']
              and len(docs('operationsCaisse')) == 0 and p.is_visible('#modal-reglement'), str(r1) + str(r2) + str(r3))
    p.fill('#reg-montant', '5000'); p.fill('#reg-ref', 'chq 0012345'); a.vider(); a.reponses = [True]; p.click('button[onclick="enregistrerReglement()"]'); a.repos(400)
    ops = docs('operationsCaisse'); br = [x for x in docs('bonsReception') if x['numero'] == 'BR-0003/26'][0]
    S.verifie('acompte de 5 000 par chèque : le solde insuffisant est signalé puis accepté, le paiement est enregistré sur le bon', [d[0] for d in a.dialogues] == ['confirm', 'alert'] and 'EST INFÉRIEUR AU MONTANT' in a.dialogues[0][1]
              and a.dialogues[1][1].replace('\u00a0', ' ') == 'PAIEMENT ENREGISTRÉ : 5 000,00 DA\nRESTE DÛ : 7 900,00 DA' and br['montantPaye'] == 5000 and [(x['montant'], x['mode'], x['ref']) for x in br['paiements']] == [(5000, 'CHEQUE', 'CHQ 0012345')]
              and not p.is_visible('#modal-reglement'), str(a.dialogues) + str(br.get('paiements')))
    S.verifie('la liaison avec la caisse : une sortie de 5 000, catégorie ACHATS, au nom du fournisseur, rattachée au bon et au compte choisi', len(ops) == 1 and ops[0]['type'] == 'decaissement' and ops[0]['montant'] == 5000 and ops[0]['categorie'] == 'ACHATS'
              and ops[0]['libelle'] == 'RÈGLEMENT BR-0003/26 — EURL PIÈCES DU SUD' and ops[0]['tiers'] == 'EURL PIÈCES DU SUD' and ops[0]['docId'] == br3 and ops[0]['mode'] == 'CHEQUE' and ops[0]['compteId'] == a.js("comptesCaisse[0].id"), str(ops)[:400])
    ligne = texte(p, '#dette-list tr:has-text("BR-0003/26")').replace('\t', ' | ')
    S.verifie('dans les dettes : le bon passe à « PARTIEL », payé 5 000, reste 7 900 ; le reste dû global baisse à 128 400', 'PARTIEL' in ligne and '5 000,00 DA' in ligne and '7 900,00 DA' in ligne and '128 400,00 DA' in texte(p, '#dette-resume'), ligne)
    p.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % br3); p.wait_for_timeout(200); hist = texte(p, '#reglement-historique'); propose = p.input_value('#reg-montant')
    p.select_option('#reg-mode', 'ESPECES'); p.select_option('#reg-compte', index=1); a.vider(); a.reponses = [True]; p.click('button[onclick="enregistrerReglement()"]'); a.repos(400)
    ligne = texte(p, '#dette-list tr:has-text("BR-0003/26")').replace('\t', ' | ')
    S.verifie('solde du bon : la fenêtre rappelle le paiement précédent et propose le reste (7 900) ; le bon passe à « SOLDÉ » et n\'a plus de bouton « Régler »', 'PAIEMENTS PRÉCÉDENTS' in hist and '5 000,00 DA' in hist and propose == '7900.00'
              and 'SOLDÉ' in ligne and 'NON SOLDÉ' not in ligne and p.locator('#dette-list button[onclick="ouvrirReglement(%d)"]' % br3).count() == 0 and p.locator('#dette-list button[onclick^="ouvrirReglement("]').count() == 2, hist.replace('\n', ' | ') + ' // ' + ligne)
    a.vider(); p.click('#dette-list button[onclick="voirHistoriquePaiements(%d)"]' % br3); p.wait_for_timeout(100)
    S.verifie('le bouton d\'historique liste les deux paiements du bon', len(a.dialogues) == 1 and 'CHEQUE' in a.dialogues[0][1] and 'ESPECES' in a.dialogues[0][1] and 'TOTAL PAYÉ : 12 900,00 DA' in a.dialogues[0][1].replace('\u00a0', ' '), str(a.dialogues))
    p.select_option('#dette-filter-statut', 'soldee'); p.wait_for_timeout(120); soldes = p.locator('#dette-list tr').count(); p.select_option('#dette-filter-statut', 'impayee'); p.wait_for_timeout(120); impayes = p.locator('#dette-list tr').count()
    p.select_option('#dette-filter-statut', '')
    S.verifie('filtre par statut : 1 bon soldé, 2 non soldés', [soldes, impayes] == [1, 2], str([soldes, impayes]))

    print('4. Dans la Caisse')
    a.aller('caisse'); p.wait_for_timeout(200); bord = texte(p, '#ca-bord'); p.click('#ca-tab-journal'); p.wait_for_timeout(200); journal = texte(p, '#page-caisse')
    S.verifie('le tableau de bord de la caisse montre le compte à −12 900 ; le journal liste les deux sorties « RÈGLEMENT BR-0003/26 — EURL PIÈCES DU SUD »', '-12 900,00 DA' in bord and journal.count('RÈGLEMENT BR-0003/26 — EURL PIÈCES DU SUD') == 2
              and 'ACHATS' in journal and '5 000,00 DA' in journal and '7 900,00 DA' in journal and a.js("getSoldeCompte(comptesCaisse[0].id)") == -12900, bord[:200].replace('\n', ' | '))

    print('5. Sur téléphone')
    t = Poste(nav, 'tel', mobile=True).ouvrir().connexion('patron@essai.dz', 'secret1'); tp = t.page; t.repos()
    tp.click('.btn-menu'); tp.wait_for_timeout(330); t.aller('br'); tp.wait_for_timeout(200)
    gt = t.js("(function(){var r=document.querySelector('#page-br > .onglets'),b=document.getElementById('br-tab-dettes').getBoundingClientRect();return [getComputedStyle(r).display,b.width>60&&b.height>20,b.left>=0&&b.right<=innerWidth];})()")
    tp.click('#br-tab-dettes'); tp.wait_for_timeout(200); br1 = t.js("bonsReception.find(function(x){return x.numero==='BR-0001/26';}).id")
    tp.click('#dette-list button[onclick="ouvrirReglement(%d)"]' % br1); tp.wait_for_timeout(250)
    bo = t.js("(function(){var r=document.querySelector('#modal-reglement > div').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+0.5&&r.top>=0;})()")
    tp.select_option('#reg-mode', 'VIREMENT'); tp.select_option('#reg-compte', index=1); tp.fill('#reg-montant', '84000'); t.vider(); t.reponses = [True]; tp.click('button[onclick="enregistrerReglement()"]'); t.repos(400)
    S.verifie('téléphone : l\'onglet « Dettes fournisseurs » est visible, la fenêtre de règlement tient dans l\'écran, le règlement s\'enregistre', gt == ['flex', True, True] and bo and len(docs('operationsCaisse')) == 3
              and [x['montantPaye'] for x in docs('bonsReception') if x['numero'] == 'BR-0001/26'] == [84000] and t.js(CACHEES) == [] and t.js("document.documentElement.scrollWidth-innerWidth") <= 1, str(gt) + str(bo) + str(t.dialogues[-2:]))

    for x, nom in ((a, 'patron'), (t, 'téléphone')):
        if x.erreurs: print('   erreurs de script chez', nom, ':', x.erreurs[:3])
    S.verifie('aucune erreur de script', not a.erreurs and not t.erreurs)
    nav.close()
base_vide()
sys.exit(0 if S.bilan() else 1)
