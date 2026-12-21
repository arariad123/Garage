# Logis Pro — gestion d'un garage (stock, achats, ventes, caisse)

Site : https://arariad123.github.io/Garage/

Application d'une seule page (`index.html`). Les données sont dans la base Firebase « Logispro »
(Realtime Database, Europe) : tous les postes voient la même chose, en direct.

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
- Les dates s'affichent au format AAAA-MM-JJ.

## Fichiers

- `index.html` : l'application. Le dernier bloc `<script>` est le moteur (base de données,
  numérotation, stock recalculé).
- `config.js` : identifiants publics du projet Firebase (ce n'est pas un mot de passe).
- `essais/` : les essais automatiques (voir `essais/LISEZMOI.md`).
