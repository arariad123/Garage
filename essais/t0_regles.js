// Essai 0 bis : les règles de la base (regles-base.json) contrôlées directement, cas par cas, sans navigateur.
const fs = require('fs'), path = require('path');
const targaryen = require('./srv/node_modules/targaryen');
const chemin = [path.join(__dirname, '..', 'site', 'regles-base.json'), path.join(__dirname, '..', 'regles-base.json')].find(c => fs.existsSync(c));
const regles = JSON.parse(fs.readFileSync(chemin, 'utf8'));
const fiche = (id, role, actif) => ({ id, login: role + '@essai.dz', nom: role.toUpperCase(), role, actif });
const depart = { logispro: {
  utilisateurs: { A: fiche(1, 'admin', true), G: fiche(2, 'manager', true), K: fiche(3, 'caissier', true), M: fiche(4, 'magasinier', true), C: fiche(5, 'commercial', true), L: fiche(6, 'lecture', true), X: fiche(7, 'manager', false), AX: fiche(8, 'admin', false) },
  meta: { premierAdmin: 'A', initialise: true }, compteurs: { BR: { a2026: 3 } },
  factures: { k1: '{"id":1}' }, bonsReception: { k1: '{"id":1}' }, bonsLivraison: { k1: '{"id":1}' }, operationsCaisse: { k9: '{"id":9}' }, ajustements: { k4: '{"id":4}' }, produits: { k2: '{"id":2}' },
  reglages: { entreprise: '{}' } } };
const db = targaryen.database(regles, depart, Date.now());
const vide = targaryen.database(regles, {}, Date.now());
// pour le repère de version : les règles d'avant la version 2.1, et des règles ouvertes (sans protection par rôle)
const anciennes = targaryen.database(JSON.parse(fs.readFileSync(path.join(__dirname, 'regles-avant-2.1.json'), 'utf8')), depart, Date.now());
const ouvertes = targaryen.database({ rules: { '.read': 'auth != null', '.write': 'auth != null' } }, depart, Date.now());
const lit = (qui, ch, base = db) => base.as(qui ? { uid: qui } : null).read(ch).allowed;
const ecrit = (qui, ch, v, base = db) => base.as(qui ? { uid: qui } : null).write(ch, v).allowed;
const nouveau = { id: 9, login: 'n@essai.dz', nom: 'N', role: 'lecture', actif: true };
const essais = [
  // lecture
  ['sans connexion : aucune lecture', !lit(null, '/logispro/produits') && !lit(null, '/logispro/meta') && !lit(null, '/logispro/utilisateurs/A') && !lit(null, '/')],
  ['sans connexion : aucune écriture', !ecrit(null, '/logispro/produits/k5', '{}') && !ecrit(null, '/logispro/utilisateurs/Z', nouveau) && !ecrit(null, '/logispro/meta/premierAdmin', 'Z')],
  ['compte actif : lit tout « logispro »', ['A', 'G', 'K', 'M', 'C', 'L'].every(q => lit(q, '/logispro') && lit(q, '/logispro/factures') && lit(q, '/logispro/utilisateurs'))],
  ['compte sans fiche (première connexion) : lit, pour pouvoir démarrer', lit('N', '/logispro') && lit('N', '/logispro/utilisateurs')],
  ['compte désactivé : ne lit plus rien, sauf sa propre fiche', !lit('X', '/logispro') && !lit('X', '/logispro/produits') && !lit('X', '/logispro/utilisateurs') && lit('X', '/logispro/utilisateurs/X') && !lit('X', '/logispro/utilisateurs/A')],
  ['rien ne se lit ni ne s\'écrit hors de « logispro », même pour l\'administrateur', !lit('A', '/autre') && !ecrit('A', '/autre/x', 1) && !lit('A', '/')],
  ['repère de version des règles : tout compte connecté le lit (v21), personne n\'y écrit, rien d\'autre ne se lit à côté', ['A', 'G', 'K', 'M', 'C', 'L', 'N'].every(q => lit(q, '/logisproRegles/v21')) && !lit(null, '/logisproRegles/v21')
     && ['A', 'K'].every(q => !ecrit(q, '/logisproRegles/v21', 1) && !lit(q, '/logisproRegles') && !lit(q, '/logisproRegles/ferme') && !lit(q, '/logisproRegles/v20'))],
  ['… avec les règles d\'avant la version 2.1, ce repère est refusé (même à l\'administrateur) : l\'application sait qu\'elles sont anciennes', ['A', 'K', 'M'].every(q => !lit(q, '/logisproRegles/v21', anciennes))
     && ecrit('M', '/logispro/operationsCaisse/k60', '{"id":60}', anciennes) && !ecrit('K', '/logispro/bonsReception/k1', '{"id":1,"montantPaye":500}', anciennes)],
  ['… avec des règles ouvertes, le repère et le chemin voisin se lisent tous les deux : l\'application sait qu\'il n\'y a pas de protection', ['A', 'K'].every(q => lit(q, '/logisproRegles/v21', ouvertes) && lit(q, '/logisproRegles/ferme', ouvertes))],
  // démarrage
  ['base vide : le premier compte se déclare administrateur', ecrit('N', '/logispro/meta/premierAdmin', 'N', vide)],
  ['base vide : il ne peut pas déclarer quelqu\'un d\'autre', !ecrit('N', '/logispro/meta/premierAdmin', 'Z', vide)],
  ['une fois posé, « premierAdmin » ne se réécrit plus (sauf par l\'administrateur)', !ecrit('N', '/logispro/meta/premierAdmin', 'N') && !ecrit('G', '/logispro/meta/premierAdmin', 'G') && ecrit('A', '/logispro/meta/premierAdmin', 'A')],
  ['dès qu\'un utilisateur existe, personne ne peut plus se déclarer premier administrateur', !ecrit('N', '/logispro/meta/premierAdmin', 'N', targaryen.database(regles, { logispro: { utilisateurs: { A: fiche(1, 'admin', true) } } }, Date.now()))],
  ['le premier administrateur crée sa fiche « admin »', ecrit('N', '/logispro/utilisateurs/N', Object.assign({}, nouveau, { role: 'admin' }), targaryen.database(regles, { logispro: { meta: { premierAdmin: 'N' } } }, Date.now()))],
  ['un compte nouveau crée sa fiche en lecture seule', ecrit('N', '/logispro/utilisateurs/N', nouveau)],
  ['… mais pas avec un autre rôle', ['admin', 'manager', 'caissier', 'magasinier', 'commercial'].every(r => !ecrit('N', '/logispro/utilisateurs/N', Object.assign({}, nouveau, { role: r })))],
  ['… ni désactivée, ni incomplète, ni celle d\'un autre', !ecrit('N', '/logispro/utilisateurs/N', Object.assign({}, nouveau, { actif: false })) && !ecrit('N', '/logispro/utilisateurs/N', { role: 'lecture', actif: true }) && !ecrit('N', '/logispro/utilisateurs/Z', nouveau)],
  // utilisateurs et réglages
  ['personne ne change son propre rôle ni ne se réactive', ['G', 'K', 'M', 'C', 'L', 'X'].every(q => !ecrit(q, '/logispro/utilisateurs/' + q + '/role', 'admin') && !ecrit(q, '/logispro/utilisateurs/' + q + '/actif', true) && !ecrit(q, '/logispro/utilisateurs/' + q, fiche(1, 'admin', true)))],
  ['personne d\'autre que l\'administrateur ne touche aux fiches des autres', ['G', 'K', 'M', 'C', 'L'].every(q => !ecrit(q, '/logispro/utilisateurs/A/actif', false) && !ecrit(q, '/logispro/utilisateurs/L', null))],
  ['l\'administrateur change un rôle, désactive, supprime une fiche', ecrit('A', '/logispro/utilisateurs/M/role', 'manager') && ecrit('A', '/logispro/utilisateurs/M/actif', false) && ecrit('A', '/logispro/utilisateurs/L', null)],
  ['un rôle inconnu est refusé, même à l\'administrateur', !ecrit('A', '/logispro/utilisateurs/M/role', 'chef') && !ecrit('A', '/logispro/utilisateurs/M/actif', 'oui')],
  ['un administrateur désactivé n\'a plus aucun droit', !ecrit('AX', '/logispro/reglages/entreprise', '{}') && !ecrit('AX', '/logispro/utilisateurs/AX/actif', true) && !lit('AX', '/logispro/produits')],
  ['réglages : l\'administrateur seulement', ecrit('A', '/logispro/reglages/entreprise', '{"nom":"X"}') && ['G', 'K', 'M', 'C', 'L'].every(q => !ecrit(q, '/logispro/reglages/entreprise', '{}') && !ecrit(q, '/logispro/reglages/permissions', '{}') && !ecrit(q, '/logispro/meta/initialise', null))],
  ['sauvegarde, restauration, remise à zéro : l\'administrateur écrit des tables entières', ecrit('A', '/logispro/factures', null) && ecrit('A', '/logispro/factures', { k1: '{"id":1}', k2: '{"id":2}' }) && ecrit('A', '/logispro/compteurs', { BR: { a2026: 9 } }) && ecrit('A', '/logispro/compteurs', null)],
  ['… et personne d\'autre', ['G', 'K', 'M', 'C', 'L'].every(q => !ecrit(q, '/logispro/factures', null) && !ecrit(q, '/logispro/compteurs', null) && !ecrit(q, '/logispro', null))],
  // tables, rôle par rôle
  ['gérant : toutes les tables', ['categories', 'unites', 'services', 'fournisseurs', 'clients', 'vehicules', 'produits', 'comptesCaisse', 'bonsCommande', 'bonsReception', 'bonsLivraison', 'devis', 'factures', 'avoirs', 'ajustements', 'operationsCaisse'].every(t => ecrit('G', '/logispro/' + t + '/k50', '{"id":50}'))],
  ['magasinier : commandes, réceptions, produits, inventaire ; rien d\'autre, et plus la caisse (il ne règle plus les fournisseurs)', ['bonsCommande', 'bonsReception', 'produits', 'ajustements'].every(t => ecrit('M', '/logispro/' + t + '/k50', '{"id":50}')) && ['categories', 'unites', 'services', 'fournisseurs', 'clients', 'vehicules', 'comptesCaisse', 'bonsLivraison', 'devis', 'factures', 'avoirs', 'operationsCaisse'].every(t => !ecrit('M', '/logispro/' + t + '/k50', '{"id":50}'))],
  ['commercial : clients, véhicules, devis, livraisons, factures, avoirs ; rien d\'autre', ['clients', 'vehicules', 'devis', 'bonsLivraison', 'factures', 'avoirs', 'operationsCaisse'].every(t => ecrit('C', '/logispro/' + t + '/k50', '{"id":50}')) && ['categories', 'unites', 'services', 'fournisseurs', 'produits', 'comptesCaisse', 'bonsCommande', 'bonsReception', 'ajustements'].every(t => !ecrit('C', '/logispro/' + t + '/k50', '{"id":50}'))],
  ['caissier : factures, avoirs, caisse et comptes ; il ne crée ni bon de réception ni bon de livraison ; rien d\'autre', ['factures', 'avoirs', 'operationsCaisse', 'comptesCaisse'].every(t => ecrit('K', '/logispro/' + t + '/k50', '{"id":50}')) && ['categories', 'unites', 'services', 'fournisseurs', 'clients', 'vehicules', 'produits', 'bonsCommande', 'bonsReception', 'bonsLivraison', 'devis', 'ajustements'].every(t => !ecrit('K', '/logispro/' + t + '/k50', '{"id":50}'))],
  ['caissier : il inscrit un règlement sur un bon de réception ou de livraison qui existe (il le modifie), sans pouvoir le supprimer', ecrit('K', '/logispro/bonsReception/k1', '{"id":1,"montantPaye":500}') && ecrit('K', '/logispro/bonsLivraison/k1', '{"id":1,"statut":"regle"}') && !ecrit('K', '/logispro/bonsReception/k1', null) && !ecrit('K', '/logispro/bonsLivraison/k1', null) && !ecrit('K', '/logispro/bonsCommande/k1', '{"id":1}')],
  ['le commercial et le magasinier ne touchent pas au bon de l\'autre', !ecrit('C', '/logispro/bonsReception/k1', '{"id":1,"montantPaye":500}') && !ecrit('M', '/logispro/bonsLivraison/k1', '{"id":1,"statut":"regle"}') && ecrit('C', '/logispro/bonsLivraison/k1', '{"id":1,"statut":"regle"}')],
  ['lecture seule et compte désactivé : aucune table', ['categories', 'produits', 'clients', 'bonsReception', 'bonsLivraison', 'factures', 'operationsCaisse', 'ajustements'].every(t => !ecrit('L', '/logispro/' + t + '/k50', '{"id":50}') && !ecrit('X', '/logispro/' + t + '/k50', '{"id":50}'))],
  ['un document numéroté ne se supprime pas (sauf par l\'administrateur)', ['G', 'M'].every(q => !ecrit(q, '/logispro/bonsReception/k1', null)) && ['G', 'C', 'K'].every(q => !ecrit(q, '/logispro/factures/k1', null)) && ecrit('A', '/logispro/factures/k1', null)],
  ['… mais il se modifie (annulation, règlement)', ecrit('M', '/logispro/bonsReception/k1', '{"id":1,"statut":"annule"}') && ecrit('K', '/logispro/factures/k1', '{"id":1,"statut":"payee"}')],
  ['une fiche simple se supprime par qui peut l\'écrire', ecrit('G', '/logispro/produits/k2', null) && ecrit('M', '/logispro/produits/k2', null) && !ecrit('C', '/logispro/produits/k2', null)],
  ['caisse : le commercial ajoute une opération (il encaisse ses bons et ses factures), sans modifier ni supprimer les existantes', ecrit('C', '/logispro/operationsCaisse/k60', '{"id":60}') && !ecrit('C', '/logispro/operationsCaisse/k9', '{"id":9,"montant":1}') && !ecrit('C', '/logispro/operationsCaisse/k9', null)],
  ['caisse : le magasinier n\'y écrit rien', !ecrit('M', '/logispro/operationsCaisse/k60', '{"id":60}') && !ecrit('M', '/logispro/operationsCaisse/k9', '{"id":9,"montant":1}') && !ecrit('M', '/logispro/operationsCaisse/k9', null)],
  ['caisse : le caissier et le gérant modifient et suppriment', ['K', 'G'].every(q => ecrit(q, '/logispro/operationsCaisse/k9', null) && ecrit(q, '/logispro/operationsCaisse/k9', '{"id":9,"montant":2}'))],
  ['inventaire : un ajustement s\'ajoute, il ne se modifie ni ne se supprime', ecrit('M', '/logispro/ajustements/k70', '{"id":70}') && !ecrit('M', '/logispro/ajustements/k4', '{"id":4,"x":1}') && !ecrit('G', '/logispro/ajustements/k4', null)],
  ['un document doit être un texte', !ecrit('G', '/logispro/produits/k50', 123) && !ecrit('G', '/logispro/produits/k50', { id: 50 }) && !ecrit('G', '/logispro/produits/k50', true) && !ecrit('A', '/logispro/produits/k50', 123)],
  // compteurs
  ['compteur : un numéro de plus à la fois', ecrit('M', '/logispro/compteurs/BR/a2026', 4) && !ecrit('M', '/logispro/compteurs/BR/a2026', 5) && !ecrit('M', '/logispro/compteurs/BR/a2026', 3) && !ecrit('M', '/logispro/compteurs/BR/a2026', 2) && !ecrit('M', '/logispro/compteurs/BR/a2026', null)],
  ['compteur d\'une nouvelle année : il part de 1', ecrit('M', '/logispro/compteurs/BR/a2027', 1) && !ecrit('M', '/logispro/compteurs/BR/a2027', 2) && !ecrit('M', '/logispro/compteurs/BR/a2027', 0)],
  ['chaque rôle ne prend de numéro que pour ses documents', ecrit('M', '/logispro/compteurs/BC/a2026', 1) && ecrit('M', '/logispro/compteurs/P/tous', 1) && !ecrit('M', '/logispro/compteurs/FAC/a2026', 1) && !ecrit('M', '/logispro/compteurs/BL/a2026', 1) &&
     ecrit('C', '/logispro/compteurs/BL/a2026', 1) && ecrit('C', '/logispro/compteurs/DEV/a2026', 1) && ecrit('C', '/logispro/compteurs/FAC/a2026', 1) && ecrit('C', '/logispro/compteurs/AV/a2026', 1) && !ecrit('C', '/logispro/compteurs/BR/a2026', 4) && !ecrit('C', '/logispro/compteurs/P/tous', 1) &&
     ecrit('K', '/logispro/compteurs/FAC/a2026', 1) && ecrit('K', '/logispro/compteurs/AV/a2026', 1) && !ecrit('K', '/logispro/compteurs/BL/a2026', 1) && !ecrit('K', '/logispro/compteurs/BR/a2026', 4) && !ecrit('L', '/logispro/compteurs/FAC/a2026', 1)],
  ['un compteur inconnu ou un compteur qui n\'est pas un nombre est refusé', !ecrit('G', '/logispro/compteurs/XYZ/a2026', 1) && !ecrit('G', '/logispro/compteurs/BR/a2026', 'quatre') && !ecrit('A', '/logispro/compteurs/BR/a2026', 'quatre')],
];
let ko = 0;
essais.forEach(([nom, ok]) => { if (ok) console.log('  ok   ' + nom); else { ko++; console.log('  ÉCHEC ' + nom); } });
console.log('\n' + (essais.length - ko) + ' contrôles réussis, ' + ko + ' échecs');
process.exit(ko ? 1 : 0);
