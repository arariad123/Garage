# Logis Pro — gestion d'un garage (stock, achats, ventes, caisse)

Site : https://arariad123.github.io/Garage/

Application d'une seule page (`index.html`). Les données sont dans la base Firebase « Logispro »
(Realtime Database, Europe) : tous les postes voient la même chose, en direct.

Version en ligne : **1.1 du 21/12/2026** (elle est écrite en bas du menu et sous l'écran de connexion).

## Se connecter

- On entre avec une adresse e-mail et un mot de passe.
- Un compte se crée dans la console Firebase : *Authentication > Utilisateurs > Ajouter un utilisateur*.
  L'inscription libre est fermée : personne ne peut se créer un compte tout seul.
- Le **premier** compte qui se connecte devient **administrateur**. Les suivants arrivent en
  **lecture seule** ; l'administrateur leur donne un rôle dans *Paramètres > Utilisateurs*.
- Rôles : administrateur, manager, caissier, magasinier, commercial, lecture seule.
  Un rôle ouvre ou ferme des pages du menu. Un compte se désactive dans la même page.
- Mot de passe oublié : bouton sur l'écran de connexion (Firebase envoie un e-mail).

## Ce qu'il faut savoir

- **Internet est obligatoire.** Si la connexion tombe, une fenêtre bloque l'écran au bout de
  4 secondes et disparaît toute seule au retour. Ce qui était saisi reste à l'écran.
- **Numéros** : `BC-0001/26`, `BR-…`, `BL-…`, `DEV-…`, `FAC-…`, `AV-…`, un compteur par type et par
  année (l'année de la date du document), commun à tous les postes. Codes produit `P00001`.
  Si deux postes enregistrent au même instant, le second reçoit le numéro suivant et en est averti.
- **Stock** : il n'est pas saisi, il est **recalculé** à partir des BR validés (entrées), des BL
  validés, réglés ou facturés (sorties) et des ajustements d'inventaire. Annuler un BR ou un BL
  corrige donc le stock tout seul. PMP = prix moyen pondéré, recalculé à chaque entrée.
  À date égale, les entrées passent avant les sorties.
- **Le stock sort par les BL.** Une facture saisie sans BL ne touche pas au stock.
- Un stock peut devenir négatif (livraison avant la saisie de la réception) : l'application
  prévient avant de valider et le signale sur l'accueil.
- Un document numéroté ne se supprime pas : il s'annule (BR, BL) ou se corrige par un avoir (facture).
- Une fiche utilisée (produit, client, fournisseur, catégorie, unité, compte) ne se supprime pas.

## Fournisseurs et clients

- Une fiche fournisseur porte ses **coordonnées fiscales** : RC, NIF, NIS, AI (article d'imposition),
  et **deux champs libres** dont on choisit le nom (par exemple `RIB`, `CONTACT`).
  Elles s'impriment sur le bon de commande et le bon de réception, sous le nom du fournisseur.
  La recherche des fournisseurs porte aussi sur le NIF, le RC, le NIS et l'AI.
  Si un NIF est déjà celui d'un autre fournisseur, l'application le signale avant d'enregistrer.
- Une fiche client a les mêmes numéros (plus un RIB) et ses deux champs libres ; le RC, le NIF,
  le NIS, l'AI et les champs libres s'impriment sur la facture.
- Les numéros de la société (RC, NIF, NIS, AI, RIB) se saisissent dans *Paramètres > Entreprise* :
  ils s'impriment en tête des bons de commande, des bons de réception et des factures.
  Ils ne sont pas écrits dans ce dépôt, qui est public.

## Apparence

- Couleurs tirées du logo : bleu `#26367F`, rouge `#CD2026`. Menu à gauche, titre de l'écran en haut.
- Sur téléphone, le menu s'ouvre avec le bouton ☰ en haut à gauche.
- Les icônes sont dessinées dans la page (jeu Lucide, licence ISC) : elles s'affichent de la même
  façon sur tous les postes, y compris Windows 7. La police est Archivo (licence SIL OFL),
  fournie dans `lib/polices/` ; si elle ne se charge pas, la police du poste prend le relais.
- Le logo en tête des documents imprimés est intégré à `index.html`. Pour en mettre un autre :
  *Paramètres > Entreprise > Logo de l'entreprise*.
- Les dates s'affichent en jour/mois/année (`21/12/2026`). Elles restent enregistrées, et exportées
  vers le tableur, sous la forme `2026-12-21`, qui se trie correctement.

## Sauvegarde

*Paramètres > Sauvegarde* (administrateur) :

- **Télécharger la sauvegarde** : un fichier `logispro_sauvegarde_AAAA-MM-JJ.json`. À faire régulièrement.
- **Restaurer** : remplace tout ce qui est en ligne par le contenu du fichier (mot à taper : `REMPLACER`).
- **Tout effacer** : vide documents, stock, caisse, produits, clients, fournisseurs et numéros ;
  garde les comptes et les informations de l'entreprise (mot à taper : `EFFACER`).
  Utile pour repartir de zéro après les essais.

## Base de données

Tout est sous `logispro/` :

| Chemin | Contenu |
|---|---|
| `logispro/<table>/k<id>` | une fiche ou un document, en texte JSON (produits, clients, fournisseurs, bonsCommande, bonsReception, bonsLivraison, devis, factures, avoirs, operationsCaisse, comptesCaisse, categories, unites, services, vehicules, ajustements) |
| `logispro/compteurs/<TYPE>/a<année>` | dernier numéro donné |
| `logispro/reglages/…` | entreprise (avec le logo), niveaux de prix, permissions, exercices |
| `logispro/utilisateurs/<uid>` | nom, rôle, actif |
| `logispro/meta` | base initialisée, premier administrateur |

Règles en place : lecture et écriture réservées aux comptes connectés (`auth != null`).
Les rôles sont appliqués par l'application, pas encore par les règles de la base.

Si plus aucun administrateur ne peut entrer : dans la console Firebase, *Realtime Database*,
mettre `logispro/utilisateurs/<uid>/role` à `admin`.

## Limites connues

- Les permissions fines (grille *Paramètres > Permissions*) ne sont appliquées qu'aux exports ;
  le reste suit le rôle.
- Le droit de timbre n'est pas encore calculé sur les factures.
- Un brouillon prend son numéro dès sa création.
- Toutes les données sont chargées à l'ouverture. Essayé avec 19 000 documents sans gêne ;
  au-delà de quelques années d'activité, il faudra archiver les exercices clos.
- Les documents s'impriment depuis une fenêtre du navigateur (bouton *Imprimer*) ; il n'y a pas
  encore de modèle de papier à en-tête réglable.

## Fichiers

- `index.html` : l'application. Le dernier bloc `<script>` est le moteur (base de données,
  numérotation, stock recalculé).
- `config.js` : identifiants publics du projet Firebase (ce n'est pas un mot de passe).
- `lib/` : le logo du menu et de l'écran de connexion (`logo-blanc.png`), les polices
  (`polices/`), et les licences des composants libres (`LICENCES.txt`, `polices/OFL.txt`).
- `essais/` : les essais automatiques (voir `essais/LISEZMOI.md`).
