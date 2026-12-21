// Essai 0 : le calcul du stock et du PMP, seul (sans navigateur).
const fs = require('fs'), path = require('path');
const src = fs.existsSync(path.join(__dirname, '..', 'site', 'index.html')) ? path.join(__dirname, '..', 'site', 'index.html') : path.join(__dirname, '..', 'index.html');
const h = fs.readFileSync(src, 'utf8');
const i = h.indexOf('function recalculerStock(){'); const j = h.indexOf('\nvar MOTEUR=', i);
let produits, bonsReception, bonsLivraison, ajustements;
eval(h.slice(i, j));
let ok = 0, ko = 0;
function verifie(nom, cond, detail) { if (cond) { ok++; console.log('  ok  ', nom); } else { ko++; console.log('  ÉCHEC', nom, '|', detail || ''); } }
const P = id => ({ id, code: 'P' + id, nom: 'PROD ' + id });
const BR = (id, date, lignes, statut = 'valide') => ({ id, numero: 'BR-' + id, date, statut, lignes: lignes.map(([p, q, pu, imp = true]) => ({ produitId: p, qte: q, pu, impactStock: imp })) });
const BL = (id, date, lignes, statut = 'valide') => ({ id, numero: 'BL-' + id, date, statut, lignes: lignes.map(([p, q, pu, imp = true]) => ({ produitId: p, qte: q, pu, puNet: pu, impactStock: imp })) });
function calc(pr, br, bl, aj) { produits = pr; bonsReception = br || []; bonsLivraison = bl || []; ajustements = aj || []; recalculerStock(); return produits; }

let r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]]), BR(11, '2026-01-02', [[1, 10, 200]])]);
verifie('deux entrées : stock 20, PMP 150, dernier prix 200', r[0].stock === 20 && r[0].pmp === 150 && r[0].dernierPA === 200, JSON.stringify(r[0]));
verifie('mouvements numérotés, avec stock et PMP après chacun', r[0].mouvements.map(m => [m.n, m.stockApres, m.pmp]).join('|') === '1,10,100|2,20,150');
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]]), BR(11, '2026-01-02', [[1, 10, 200]], 'annule'), BR(12, '2026-01-03', [[1, 5, 999]], 'brouillon')]);
verifie('BR annulé ou en brouillon : ignoré', r[0].stock === 10 && r[0].pmp === 100);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]])], [BL(20, '2026-01-02', [[1, 4, 500]]), BL(21, '2026-01-03', [[1, 1, 500]], 'regle'), BL(22, '2026-01-04', [[1, 1, 500]], 'facture'), BL(23, '2026-01-05', [[1, 2, 500]], 'annule'), BL(24, '2026-01-05', [[1, 2, 500]], 'brouillon')]);
verifie('BL validé, réglé, facturé : sortent du stock ; annulé et brouillon : non', r[0].stock === 4 && r[0].pmp === 100, r[0].stock);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]]), BR(30, '2026-01-10', [[1, 10, 300]])], [BL(20, '2026-01-05', [[1, 10, 500]])]);
verifie('stock retombé à zéro puis nouvelle entrée : le PMP repart du nouveau prix', r[0].stock === 10 && r[0].pmp === 300);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 2, 100]]), BR(30, '2026-01-10', [[1, 10, 300]])], [BL(20, '2026-01-05', [[1, 5, 500]])]);
verifie('stock négatif (-3) puis entrée de 10 : stock 7, PMP = nouveau prix', r[0].stock === 7 && r[0].pmp === 300 && r[0].mouvements[1].stockApres === -3, JSON.stringify(r[0].mouvements.map(m => m.stockApres)));
r = calc([P(1)], [BR(50, '2026-01-05', [[1, 10, 100]])], [BL(20, '2026-01-05', [[1, 4, 500]])]);
verifie('même jour : l\'entrée passe avant la sortie, même saisie après', r[0].mouvements.map(m => m.type + m.stockApres).join(',') === 'entree10,sortie6');
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]])], [], [{ id: 40, date: '2026-01-02', produitId: 1, ecart: -2, motif: 'CASSE' }, { id: 41, date: '2026-01-03', produitId: 1, ecart: 3, motif: 'INVENTAIRE' }]);
verifie('ajustements d\'inventaire : -2 puis +3, le PMP ne change pas', r[0].stock === 11 && r[0].pmp === 100 && r[0].mouvements[1].type === 'ajustement' && r[0].mouvements[1].qte === -2);
r = calc([P(1), P(2)], [BR(10, '2026-01-01', [[1, 10, 100], [2, 5, 40, false], [99, 5, 40]])]);
verifie('ligne hors stock ou produit inconnu : sans effet', r[0].stock === 10 && r[1].stock === 0 && r[1].mouvements.length === 0);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 0.5, 100]]), BR(11, '2026-01-01', [[1, 0.1, 100]]), BR(12, '2026-01-01', [[1, 0.2, 100]])], [BL(20, '2026-01-02', [[1, 0.3, 1]])]);
verifie('quantités décimales : 0,5 + 0,1 + 0,2 - 0,3 = 0,5 exactement', r[0].stock === 0.5, r[0].stock);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 3, 100]]), BR(11, '2026-01-02', [[1, 3, 200.555]])]);
verifie('PMP arrondi au centime', r[0].pmp === 150.28, r[0].pmp);
r = calc([P(1)], [BR(10, '2026-01-01', [[1, 10, 100]]), BR(11, '2026-01-01', [[1, 10, 100]])]); const s1 = JSON.stringify(r[0].mouvements); recalculerStock();
verifie('recalculer deux fois donne exactement le même résultat', JSON.stringify(produits[0].mouvements) === s1 && produits[0].stock === 20);
console.log('\n' + ok + ' contrôles réussis, ' + ko + ' échecs'); process.exit(ko ? 1 : 0);
