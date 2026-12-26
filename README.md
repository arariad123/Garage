# Logis Pro — gestion d'un garage (stock, achats, ventes, caisse)

Site : https://arariad123.github.io/Garage/

Application d'une seule page (`index.html`). Les données sont dans la base Firebase « Logispro »
(Realtime Database, Europe) : tous les postes voient la même chose, en direct.

Version en ligne : **2.7 du 26/12/2026**

Depuis la version 2.7, le devis s'appelle **facture proforma** partout à l'écran (menu « Proforma ») et sur le papier. Dans la base rien ne change : la collection reste `devis` et les numéros gardent le préfixe `DEV-`. Quand ce document parle de « devis », il s'agit de la facture proforma. (elle est écrite en bas du menu et sous l'écran de connexion).

## Se connecter

- On entre avec une adresse e-mail et un mot de passe.
- Un compte se crée dans la console Firebase : *Authentication > Utilisateurs > Ajouter un utilisateur*.
  L'inscription libre est fermée : personne ne peut se créer un compte tout seul.
  L'administrateur ouvre cette page directement avec le bouton *Ajouter un compte (console Firebase)* de
  *Paramètres > Utilisateurs* (il faut être connecté à Google avec le compte propriétaire du projet).
- Le **premier** compte qui se connecte devient **administrateur**. Les suivants arrivent en
  **lecture seule** ; l'administrateur leur donne un rôle dans *Paramètres > Utilisateurs*.
- Rôles : administrateur, manager (le gérant), caissier, magasinier, commercial, lecture seule.
  Un rôle ouvre ou ferme des pages du menu. Un compte se désactive dans la même page.
  *Paramètres > Utilisateurs* affiche **ce que fait chaque rôle** : ses écrans, s'il règle les fournisseurs,
  s'il encaisse les bons de livraison et les factures.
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

## Données de base : la liste d'abord

Catégories, unités, fournisseurs, clients, produits, services et véhicules se présentent de la même façon.

- L'écran montre la **liste** et la recherche. Le bouton **Nouveau …** (en haut à droite de la liste) ouvre la fiche
  dans une fenêtre ; le crayon d'une ligne ouvre la même fenêtre pour modifier.
- **Enregistrer** referme la fenêtre et la ligne apparaît dans la liste. **Annuler**, la croix et la touche Échap
  referment sans enregistrer ; si quelque chose a été saisi, l'application demande d'abord confirmation.
- Sur téléphone, la fenêtre prend toute la largeur ; une fiche longue défile et les boutons restent en bas.
- Tant qu'une fenêtre est ouverte, la liste derrière n'est pas redessinée : ce que font les autres postes apparaît
  à la fermeture. Si la fiche en cours de modification a été supprimée sur un autre poste, l'application le dit
  au lieu d'enregistrer.

### Importer des services depuis Excel

*Données de base > Services > Importer Excel* : choisir un classeur `.xlsx`. Le logiciel lit la première feuille non vide
et cherche la colonne intitulée `Désignation` (ou `Service`, `Prestation`, `Libellé`, `Nom`) ; sans ligne de titres, il prend
la première colonne de texte. Des colonnes `Prix`, `Durée` et `Description` sont reprises si elles existent.

- Un **aperçu** montre ce qui sera ajouté avant toute écriture : désignations lues, à ajouter, en double dans le fichier,
  déjà dans le logiciel. Rien n'est enregistré tant qu'on n'a pas cliqué sur *Ajouter*.
- Les désignations sont mises en majuscules, les espaces en trop retirés, les lignes vides ignorées.
- Un service qui existe déjà (même désignation) n'est ni doublé ni modifié.
- L'ancien format `.xls` et les fichiers `.csv` ne sont pas lus : les enregistrer en `.xlsx` depuis Excel.

### Choisir un service ou un produit en tapant

Il n'y a plus de liste déroulante pour choisir un service ou un produit. Dans un bon de livraison (*Depuis stock* et
*Depuis services*), dans un devis (*Depuis catalogue*) et dans *Stock > Ajustement inventaire*, on tape quelques lettres
et la liste se réduit (plusieurs mots dans n'importe quel ordre, avec ou sans accents ; un produit se trouve aussi par son
code, sa référence ou sa marque). Chaque ligne de produit rappelle son code et son stock. Un clic ou la touche Entrée
choisit la ligne, le prix se remplit, et Entrée dans la quantité ou le prix ajoute la ligne.

- *Depuis stock* ne propose que les produits qui ont du stock.
- Dans le bon de livraison, ce qui vient d'être tapé dans la recherche du bon sert de premier filtre à l'ouverture de la fenêtre.
- *Ajustement inventaire* ouvert depuis la fiche d'un produit : ce produit est déjà choisi. Ouvert depuis l'état du stock
  avec une recherche en cours : la fenêtre reprend cette recherche.

Les clients et les fournisseurs se choisissent de la même façon partout, en tapant quelques lettres du nom :
dans les bons, dans la fiche véhicule (son client), et dans les filtres **Fournisseur** et **Client** des journaux
(commandes, réceptions, dettes fournisseurs, livraisons, créances clients, véhicules). Dans un filtre, cliquer dans
le champ montre les premiers noms ; un nom choisi filtre la liste ; vider le champ ou *Réinitialiser* remet « Tous ».

### Ajouter une fiche sans retourner dans Données de base

Quand ce qu'il faut choisir n'existe pas encore, on le crée sur place :

| Écran | Boutons |
|---|---|
| Bon de commande | **Nouveau fournisseur** ; pour ses lignes : **Nouvelle catégorie**, **Nouvelle unité** |
| Bon de réception | **Nouveau fournisseur**, **Nouveau produit** |
| Bon de livraison, devis | **Nouveau client**, **Nouveau véhicule** |
| Bon de livraison (*Depuis services*), devis (*Depuis catalogue*) | **Nouveau service** |
| Facture | **Nouveau client** |
| Fiche produit | **Nouvelle catégorie**, **Nouvelle unité** |
| Fiche véhicule | **Nouveau client** |

- Le bouton ouvre la même fenêtre que *Données de base*, par-dessus le bon, avec les mêmes contrôles. À l'enregistrement,
  la fiche est choisie dans le bon ; ce qui y était déjà saisi (date, notes, lignes) ne bouge pas.
- Un nom tapé qui ne correspond à aucune fiche : la liste propose **Créer le fournisseur « … »** (ou le client), et le nom
  est repris dans la fenêtre. Les noms se comparent sans tenir compte des accents (`PIECES` trouve `PIÈCES`), pour ne pas
  créer deux fois la même fiche.
- **Nouveau véhicule** demande d'abord le client du bon : le véhicule lui est rattaché. Si le matricule existe déjà,
  le message dit à quel client il appartient.
- **Nouveau produit** (bon de réception) ajoute le produit créé comme ligne du bon. Après une recherche sans résultat,
  **Créer ce produit** reprend ce qui était cherché ; le bouton **CRÉER** d'une ligne dont le produit n'existe pas reprend
  la ligne. Un produit qui existe déjà n'est pas créé une seconde fois : il est repris dans le bon.
- **Nouveau service** : dans la fenêtre de choix, quand rien ne correspond, **Créer le service « … »** reprend ce qui
  est tapé ; le service créé est aussitôt choisi, avec son prix. La fenêtre s'ouvre même s'il n'y a encore aucun service.
- Depuis une fiche (**Nouvelle catégorie**, **Nouvelle unité**, **Nouveau client**), la petite fenêtre se pose
  par-dessus la fiche, qui reste ouverte avec ce qui y était saisi ; ce qui est créé y est aussitôt choisi.
  Cela marche aussi quand la fiche produit vient elle-même d'un bon de réception.
- Dans le bon de commande, la catégorie ou l'unité créée est mise sur la dernière ligne qui n'en a pas encore.
- Une catégorie ou une unité qui existe déjà est refusée ; un service du même nom demande confirmation.
- Chaque rôle ne voit que les boutons que la base lui accepte (tableau des règles plus bas) : le magasinier crée un
  produit, mais pas un fournisseur, une catégorie ou une unité ; le commercial crée un client et un véhicule, mais
  pas un service ; le caissier ne crée pas de client.

## Stock

- **État du stock** (premier écran) : une ligne par produit, avec la quantité, le PMP, la valeur (quantité × PMP) et les
  trois prix de vente (PMP + le pourcentage du niveau). En haut : nombre de produits, valeur du stock au PMP, ruptures,
  produits sous le minimum.
  - Recherche sur le code, la désignation, la référence et la marque (plusieurs mots, dans n'importe quel ordre, avec ou sans accents) ;
    filtres par catégorie, marque et état ; tri en cliquant sur un titre de colonne.
  - Pastille de la ligne : verte en stock, orange sous le minimum, rouge en rupture ou en négatif, grise pour un produit
    d'une catégorie sans suivi de stock.
  - 300 lignes sont affichées d'abord ; la recherche et les totaux portent toujours sur tous les produits.
  - Les exports Excel et PDF donnent ce qui est affiché, filtres compris.
- **Fiche produit** : le détail à la demande, en cliquant sur le code d'une ligne (ou double clic, ou bouton *Fiche*).
  Stock, PMP, dernier prix d'achat, prix de vente, puis tous les mouvements : date, document, tiers (fournisseur du bon de
  réception, client du bon de livraison, motif d'un ajustement), quantité, prix, stock après. Bouton *Imprimer la fiche*.
- **Mouvements** : l'ancien journal des entrées et sorties, tous produits confondus, avec son export.
- **Ajustement inventaire** (bouton en haut à droite) : on choisit le produit en tapant, on saisit le stock réel constaté
  et un motif ; l'écart devient un mouvement de régularisation, visible dans la fiche du produit.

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

## Régler un fournisseur, encaisser un client : les raccourcis

Un règlement se fait **sur le bon ou sur la facture**, jamais par une opération saisie à la main dans la caisse :
il est alors enregistré sur le document **et** dans la caisse, en une seule fois.

| Ce que l'on règle | Où se trouve le bouton | Ce que la caisse reçoit |
|---|---|---|
| un bon de réception validé (fournisseur) | *Réceptions > Dettes fournisseurs* et *Réceptions > Journal BR* : **Régler** | une sortie « RÈGLEMENT BR-… — fournisseur », catégorie *Achats* |
| un bon de livraison validé (client) | *Livraisons > Journal BL* : **Régler** | une entrée « RÈGLEMENT BL-… — client », catégorie *Vente* |
| une facture émise (client) | *Factures > Journal factures* et *Factures > Créances clients* : **Encaisser** | une entrée « RÈGLEMENT FAC-… — client », catégorie *Recouvrement* |

La fenêtre de règlement demande le mode de paiement, la référence de la pièce, le compte (ceux de *Caisse > Comptes*,
avec leur solde) et le montant. Le montant proposé est le reste dû ; on peut payer en plusieurs fois (« Partiel » puis
« Soldé »). S'il n'y a qu'un compte de caisse, il est déjà choisi. **Entrée**, depuis le montant ou la référence,
enregistre ; **Échap** ferme sans rien enregistrer. Une opération née d'un règlement ne se supprime pas depuis le
journal de caisse.

Pour aller plus vite :

- **Valider et régler** (réception), **Valider et encaisser** (livraison), **Émettre et encaisser** (facture) :
  le document est enregistré, puis sa fenêtre de règlement s'ouvre aussitôt. Si l'on ferme la fenêtre, le document
  reste validé et non payé. Si la saisie est incomplète, rien n'est enregistré et le message habituel le dit.
- **Accueil** : deux rangées d'accès directs (créer un bon de livraison, un devis, une facture, une réception, une
  commande ; encaisser une facture, encaisser un BL, régler un fournisseur, saisir une opération de caisse).
  Les huit tuiles sont cliquables (caisse, rapports, créances, dettes, stock en rupture, stock sous le minimum,
  devis envoyés, factures émises). « Régler » dans la liste des dettes et « Encaisser » dans les dernières factures
  ouvrent la fenêtre de règlement sans quitter l'accueil. Le code d'un produit en alerte ouvre sa fiche de stock.
- **Caisse** : sous les comptes, trois tuiles — *Factures à encaisser*, *BL à encaisser*, *Fournisseurs à régler* —
  avec le montant, le nombre de documents et l'accès à leur liste. *Nouvelle opération* rappelle la règle ci-dessus
  et offre les mêmes accès.
- **Dettes fournisseurs** et **Créances clients** : le filtre *Reste à payer* / *Reste à encaisser* ne garde que ce
  qui attend ; le résumé (total, payé, reste) est celui du fournisseur ou du client choisi dans le filtre.
- Un accès direct pose le filtre utile (par exemple *Reste à payer*). Ce filtre ne vaut que pour cette visite :
  en revenant sur l'écran par le menu, la liste est de nouveau complète.

### Arrêté de caisse du jour (depuis la version 2.2)

*Caisse > Arrêté du jour* (et **Arrêté de caisse** sur l'accueil), pour l'administrateur, le manager et le caissier :

- On choisit le **compte** (la caisse, par défaut) et la **date** (aujourd'hui, par défaut).
- L'écran donne le **solde à l'ouverture** (tout ce qui précède ce jour), les **entrées** et les **sorties** du jour
  (virements entre comptes compris), le **solde attendu** le soir, le détail par mode de paiement et la liste des
  opérations du jour.
- On saisit le **montant compté**, directement ou par *Compter par billets et pièces* (billets de 2 000, 1 000, 500
  et 200 DA, pièces de 200 à 5 DA, et une ligne pour les chèques et le reste). L'**écart** s'affiche : *Aucun écart*,
  *Manque* ou *Excédent*.
- **Imprimer l'arrêté** : une feuille A4 avec les opérations, le récapitulatif, le détail du comptage et les signatures
  du caissier et du responsable. Sans montant compté, les deux lignes restent à remplir à la main.
- L'arrêté **n'écrit rien** dans la base : ni le montant compté ni l'arrêté lui-même ne sont gardés (la feuille signée
  fait foi). Les règles de la base ne changent donc pas.
- **Enregistrer l'écart dans la caisse** (proposé seulement s'il y a un écart, après confirmation) ajoute une opération
  « ÉCART DE CAISSE » : sortie pour un manque, entrée pour un excédent. Le solde du compte rejoint alors ce qui a été
  compté. Cette opération se voit au journal et se supprime comme une opération saisie à la main.
- Changer de compte ou de date remet le comptage à zéro.

### Qui règle, qui encaisse (depuis la version 2.1)

| Rôle | Règle les fournisseurs | Encaisse les bons de livraison | Encaisse les factures |
|---|---|---|---|
| Administrateur, manager | oui | oui | oui |
| Caissier | oui | oui | oui |
| Commercial | non | oui | oui |
| Magasinier | non | non | non |
| Lecture seule | non | non | non |

- **Le caissier tient la caisse** : il encaisse les bons de livraison et les factures et règle les fournisseurs.
  Pour cela il voit *Réceptions* (Journal BR, Dettes fournisseurs) et *Livraisons* (Journal BL) ; il n'y crée, n'y
  modifie et n'y annule aucun bon. Il facture un bon de livraison comme avant.
- **Le commercial** encaisse les bons de livraison et les factures (y compris par *Valider et encaisser* et
  *Émettre et encaisser*) ; il ne voit pas l'écran *Caisse*.
- **Le magasinier** crée et valide les bons de réception et voit les dettes, mais ne règle pas : il n'a ni
  bouton *Régler* ni *Valider et régler*. (Jusqu'à la version 2.0, c'était l'inverse : le magasinier réglait les
  fournisseurs et le caissier non.)
- Chaque rôle ne voit que les boutons et les raccourcis de ce qu'il peut faire ; la base refuse de son côté ce
  que le rôle n'a pas le droit d'écrire (règles plus bas).
- Cette répartition demande les règles de la base de la version 2.1 : voir *Mettre les règles en place*.

*Dettes fournisseurs* est un onglet de premier niveau des réceptions depuis la version 2.0. De la version 1.4 à la
version 1.8, il était dans une seconde rangée d'onglets que la feuille de style cachait sur ordinateur (corrigé en 1.9).

## Imprimer un bon ou une facture : la feuille A4 (depuis la version 2.2)

Bon de commande, bon de réception, bon de livraison, devis, facture, avoir (bouton *Voir et imprimer*, l'œil, dans le journal) :

- La fenêtre montre la **feuille A4 telle qu'elle sortira de l'imprimante**. Le bouton **Imprimer** est dans la barre
  en haut de la fenêtre.
- Le tableau est **complété par des lignes vides** : les totaux, la somme en lettres, les notes, les signatures puis
  le pied de page sont **en bas de la feuille**, toujours au même endroit, quel que soit le nombre de lignes saisies.
- Cette partie vide n'a **pas de traits horizontaux** (version 2.4) : il reste le trait sous la dernière ligne saisie,
  les traits des colonnes qui descendent jusqu'au bas du tableau, et le contour. Il en va de même sur la feuille de
  l'arrêté de caisse.
- **Colonne « Remise »** (version 2.5) : sur le bon de livraison, le devis et la facture, elle n'est imprimée que si au
  moins une ligne du document a une remise. Sans remise, le tableau a quatre colonnes (désignation, quantité, prix
  unitaire, total) et la désignation a plus de place. Dès qu'une ligne a une remise, la colonne revient sur toutes les
  feuilles du document, avec « 0% » sur les lignes sans remise. Rien ne change à la saisie.
- **Un cadre** fait le tour de chaque feuille, à 8 mm du bord du papier (version 2.3). Les traits du tableau sont
  **noirs** : 1 point pour le quadrillage, 2 points pour le contour. Les traits gris clair d'avant sortaient à peine
  d'une imprimante laser.
- **Bon de livraison** : une phrase est imprimée sous les signatures, « Merci pour votre visite. » à l'origine. Elle se
  change dans *Paramètres > Entreprise > Phrase imprimée en bas des bons de livraison* ; vide, rien n'est imprimé.
- L'en-tête n'imprime que ce qui est renseigné dans *Paramètres > Entreprise* : sans adresse ni téléphone, il ne reste
  que le logo et la raison sociale.
- Sous « Signature » et « Cachet », environ 2 cm sont laissés libres avant le pied de page.
- Le bon de réception a maintenant ses signatures : *Réceptionné par* et *Livreur / fournisseur*.
- **Document long** : les lignes se répartissent sur plusieurs feuilles. Chaque feuille reprend l'en-tête du tableau et
  le pied de page ; elles sont numérotées (*Page 2 / 3*) et rappellent le numéro du document. Les totaux et les
  signatures sont en bas de la dernière. Si les totaux ne tiennent pas sous les dernières lignes, les deux dernières
  lignes les accompagnent sur une nouvelle feuille.
- Sur une feuille : environ 15 lignes pour un bon de livraison, 8 pour une facture complète (TVA, timbre, RIB,
  coordonnées fiscales du client). Une désignation longue prend la place de deux lignes.
- Dans la fenêtre d'impression du navigateur : papier **A4**, marges **Par défaut**, échelle **100 %**. Avec d'autres
  réglages, la feuille peut être réduite ou coupée.
- La feuille occupe toute la page ; ses marges sont dans la feuille elle-même. Le navigateur n'a donc plus la place
  d'ajouter en haut et en bas le titre, l'adresse du site, la date et « 1 sur 1 » (Chrome, Edge, Firefox). S'ils
  sortent encore, décocher une fois *Imprimer les en-têtes et pieds de page* (Firefox : *Plus de paramètres*)
  ou *En-têtes et pieds de page* (Chrome : *Plus de paramètres*) dans la fenêtre d'impression.
- La mise en page est essayée avec Chrome (vrais PDF relus). Elle n'a pas pu l'être avec Firefox.
- Les autres impressions (journaux, fiche produit, exercice) gardent leur mise en page ; sur le papier, leurs traits
  gris clair sortent en foncé (version 2.3).

## Droit de timbre (facture payée en espèces)

- Le timbre se calcule tout seul quand une facture est réglée **en espèces** :
  - à la saisie, en cochant *Paiement en espèces — Ajouter le droit de timbre* ;
  - ou à l'encaissement, en choisissant le mode *Espèces* : la fenêtre montre le timbre et le montant à encaisser.
    Avec chèque, virement ou traite, il n'y a pas de timbre (s'il était prévu, il est retiré).
- Le timbre se décide au **premier** encaissement de la facture ; ensuite il ne change plus.
- Il se calcule sur ce que le client règle (TTC, moins la retenue de garantie s'il y en a une) et s'ajoute au net à payer.
  Il n'entre pas dans le chiffre d'affaires. Le rapport *Chiffre d'affaires* donne le timbre perçu par mois.
- Barème d'origine (code du timbre, article 100, loi de finances 2025) : rien jusqu'à 300 DA ; puis, par tranche de
  100 DA commencée, 1 DA jusqu'à 30 000 DA, 1,5 DA jusqu'à 100 000 DA, 2 DA au-delà ; minimum 5 DA.
  Le tarif de la tranche atteinte s'applique à tout le montant (50 000 DA → 750 DA ; 100 000 DA → 1 500 DA).
- Le barème se règle dans *Paramètres > Entreprise* : à revoir à chaque loi de finances, avec le comptable.
- Un BL encaissé sans facture ne porte pas de timbre.

## Apparence

- Couleurs tirées du logo : bleu `#26367F`, rouge `#CD2026`. Menu à gauche, titre de l'écran en haut.
- Sur téléphone, le menu s'ouvre avec le bouton ☰ en haut à gauche.
- Les icônes sont dessinées dans la page (jeu Lucide, licence ISC) : elles s'affichent de la même
  façon sur tous les postes, y compris Windows 7. La police est Archivo (licence SIL OFL),
  fournie dans `lib/polices/` ; si elle ne se charge pas, la police du poste prend le relais.
- Le logo en tête des documents imprimés est intégré à `index.html`. Pour en mettre un autre :
  *Paramètres > Entreprise > Logo de l'entreprise*.
- Dans les journaux, les boutons d'une ligne (Régler, Facturer, Encaisser, Avoir) restent dans le cadre du tableau
  à partir de 1280 points de large : le nom du client passe à la ligne, puis les boutons se mettent sur deux rangs.
  En dessous (tablette, téléphone), le tableau défile dans son cadre.
- Les dates s'affichent en jour/mois/année (`21/12/2026`). Elles restent enregistrées sous la forme `2026-12-21`.
- **Documents imprimés** : en bas de chaque page, comme sur le papier à en-tête, le RC, le NIF, le N° ART et le NIS
  de la société (ceux de *Paramètres > Entreprise* ; sans eux, pas de pied de page). Pour les bons et les factures,
  voir *Imprimer un bon ou une facture*.
- **Export Excel** : un vrai fichier `.xlsx` où les dates sont de vraies dates et les montants des nombres ;
  la bibliothèque d'export est fournie dans `lib/`. Si elle ne se charge pas, l'export sort en `.csv`
  (point-virgule, virgule décimale), qu'Excel en français ouvre directement.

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

## Règles de la base : les rôles protégés par Firebase

Le fichier `regles-base.json` contient les règles à mettre dans la console Firebase. Avec elles, ce n'est plus
seulement le menu de l'application qui limite un rôle : c'est la base elle-même qui refuse.

- **Lire** : un compte connecté et actif lit tout. Un compte désactivé ne lit plus rien. Sans connexion : rien.
- **Écrire** : l'administrateur partout (réglages, utilisateurs, sauvegarde, restauration, remise à zéro).
  Les autres rôles, seulement dans les tables de leur travail :

| Table | Créer, modifier, supprimer | Créer et modifier | Créer seulement | Modifier seulement |
|---|---|---|---|---|
| `categories` | manager | — | — | — |
| `unites` | manager | — | — | — |
| `services` | manager | — | — | — |
| `fournisseurs` | manager | — | — | — |
| `clients` | manager, commercial | — | — | — |
| `vehicules` | manager, commercial | — | — | — |
| `produits` | manager, magasinier | — | — | — |
| `comptesCaisse` | manager, caissier | — | — | — |
| `bonsCommande` | — | manager, magasinier | — | — |
| `bonsReception` | — | manager, magasinier | — | caissier |
| `bonsLivraison` | — | manager, commercial | — | caissier |
| `devis` | — | manager, commercial | — | — |
| `factures` | — | manager, commercial, caissier | — | — |
| `avoirs` | — | manager, commercial, caissier | — | — |
| `ajustements` | — | — | manager, magasinier | — |
| `operationsCaisse` | manager, caissier | — | commercial | — |

  (La lecture seule n'écrit nulle part. « Créer et modifier » : un document numéroté ne s'efface pas, il s'annule.
  « Modifier seulement » : le caissier ne crée pas de bon, mais régler un bon de réception, encaisser ou facturer
  un bon de livraison change le bon. Le magasinier n'écrit plus dans la caisse depuis la version 2.1.)
- **Numéros** : un compteur n'avance que d'un numéro à la fois, et seulement pour qui peut créer ce document.
- **Utilisateurs** : un compte crée sa propre fiche à sa première connexion, en lecture seule, et ne peut plus
  la changer ; seul l'administrateur donne un rôle, désactive ou supprime une fiche.

### Mettre les règles en place

L'application sait si les règles en ligne sont celles de sa version. *Paramètres > Utilisateurs*, carte
**Règles de la base** :

| État affiché | Ce que cela veut dire |
|---|---|
| À JOUR | les règles en ligne sont celles de cette version |
| À METTRE À JOUR | les règles en ligne sont plus anciennes : il faut les publier une fois |
| SANS PROTECTION | les règles en ligne laissent tout compte connecté écrire partout (seuls les menus limitent les rôles) |
| NON VÉRIFIÉ | l'état n'a pas pu être lu (connexion coupée) : bouton *Vérifier* |

Pour publier (l'administrateur, connecté à Google avec le compte propriétaire du projet) :

1. **Copier les règles** : le contenu de `regles-base.json` est mis dans le presse-papiers.
2. **Ouvrir la page des règles** : la page *Realtime Database > Règles* du projet s'ouvre dans un nouvel onglet.
3. Dans la console : cliquer dans le texte des règles, Ctrl + A, Ctrl + V, puis *Publier*.
4. Revenir dans Logis Pro : l'état passe à « À JOUR » (sinon, bouton *Vérifier* ; la console peut mettre un moment).

Aucun mot de passe n'est demandé par Logis Pro pour cela : la console Firebase utilise la session Google du navigateur.

Tant que les règles de la version 2.1 ne sont pas publiées : l'accueil de l'administrateur l'affiche, et le caissier
qui veut régler un fournisseur reçoit un message clair au lieu d'un refus du serveur. Tout le reste fonctionne.
Dès qu'elles sont publiées, le caissier règle sans recharger sa page.

Comment l'application le sait : les règles de chaque version autorisent la lecture d'un repère vide
(`logisproRegles/v21`). S'il est lisible, les règles sont à jour ; si la lecture est refusée, elles sont plus anciennes.

À la main, sans l'application : ouvrir `regles-base.json` sur GitHub, copier tout son contenu (*Copy raw file*) et le
coller dans la même page de la console. Les règles d'avant la version 2.1 restent dans
`essais/regles-avant-2.1.json`, pour revenir en arrière. Et pour revenir à des règles sans protection par rôle :

    { "rules": { ".read": "auth != null", ".write": "auth != null" } }

Ces règles sont essayées avec un moteur de règles local (voir `essais/`), rôle par rôle, y compris le passage des
anciennes règles aux nouvelles. Les règles de la version 1.2 sont en place sur la base en ligne depuis le 22/12/2026
(vérifié avec le compte administrateur). Celles de la version 2.1 sont à publier par l'administrateur ; elles n'ont
pas été essayées sur la base en ligne elle-même.

Si plus aucun administrateur ne peut entrer : dans la console Firebase, *Realtime Database*,
mettre `logispro/utilisateurs/<uid>/role` à `admin`.

## Limites connues

- Les permissions fines (grille *Paramètres > Permissions*) ne sont appliquées qu'aux exports ;
  le reste suit le rôle (boutons de l'application et règles de la base). La grille le dit elle-même.
- On ne peut pas encore choisir, compte par compte, qui règle ou qui encaisse : cela suit le rôle.
- « SANS PROTECTION » n'est détecté que dans *Paramètres > Utilisateurs* (à l'ouverture de l'onglet et par
  *Vérifier*), pas à la connexion.
- Avec les règles par rôle, tout compte actif peut encore **lire** toutes les données.
- Le timbre ne se partage pas entre un acompte en espèces et un solde par chèque : il est calculé une fois,
  sur le montant entier, au premier encaissement.
- Un brouillon prend son numéro dès sa création.
- Un règlement porte sur **un** bon ou **une** facture, à la date du jour : il n'y a pas encore de règlement global
  d'un fournisseur ou d'un client réparti sur plusieurs documents, ni de règlement antidaté.
- Un bon de commande ne se transforme pas encore en bon de réception (la réception se saisit à part).
- Toutes les données sont chargées à l'ouverture. Essayé avec 19 000 documents sans gêne ;
  au-delà de quelques années d'activité, il faudra archiver les exercices clos.
- Les documents s'impriment depuis une fenêtre du navigateur (bouton *Imprimer*) ; il n'y a pas
  encore de modèle de papier à en-tête réglable. La feuille est prévue pour du papier A4.
- Les arrêtés de caisse ne sont pas archivés : pour garder dans l'application le montant compté et l'écart de
  chaque jour, il faudrait une table de plus, donc une nouvelle publication des règles.

## Fichiers

- `index.html` : l'application. Le dernier bloc `<script>` est le moteur (base de données,
  numérotation, stock recalculé).
- `config.js` : identifiants publics du projet Firebase (ce n'est pas un mot de passe).
- `regles-base.json` : les règles de la base par rôle, à publier dans la console Firebase
  (*Paramètres > Utilisateurs > Règles de la base* les copie et ouvre la bonne page).
- `lib/` : le logo du menu et de l'écran de connexion (`logo-blanc.png`), les polices (`polices/`),
  la bibliothèque d'export Excel (`xlsx.mini.min.js`), et les licences des composants libres
  (`LICENCES.txt`, `LICENCE-xlsx.txt`, `polices/OFL.txt`).
- `essais/` : les essais automatiques (voir `essais/LISEZMOI.md`).
