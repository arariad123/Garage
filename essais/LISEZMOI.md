# Essais automatiques

Ces essais ouvrent la vraie page dans Chrome, avec la vraie bibliothèque Firebase (10.12.2),
contre une base locale (`firebase-server`). Ils ne touchent jamais la base en ligne.

## Installation (une fois)

    cd essais
    npm install firebase@10.12.2
    mkdir -p srv && cd srv && npm init -y && npm install firebase@7.24.0 firebase-server@1.1.0 && cd ..
    pip install playwright pdfplumber openpyxl     # Chrome attendu dans /usr/bin/google-chrome

## Lancer

    node serveur.js 5555 8765 &    # base locale (5555) et page (8765)
    ./tout.sh                      # tous les essais, un résumé par fichier

| Fichier | Ce qu'il vérifie |
|---|---|
| `t0_stock.js` | calcul du stock et du PMP, seul |
| `t0_regles.js` | les règles de la base (`regles-base.json`) contrôlées directement : lecture, démarrage, utilisateurs, tables par rôle, compteurs ; qui écrit dans la caisse, les bons de réception et de livraison ; le repère de version des règles (lisible avec les règles de la version, refusé avec les anciennes) |
| `t1_demarrage.py` | connexion, premier compte administrateur, données de départ, toutes les pages |
| `t2_scenario.py` | parcours complet : fiches, BR, BL, encaissement, facture, avoir, règlement fournisseur, inventaire, devis, caisse, suppressions |
| `t3_deux_postes.py` | deux postes en même temps : synchronisation, numéros, rôles, coupure de connexion |
| `t4_reglages.py` | entreprise et logo, rôles, permissions (la grille dit qu'elle ne commande que les exports), exercices, sauvegarde, restauration, remise à zéro |
| `t5_moteur.py` | refus du serveur, garde-fous, courses entre postes |
| `t6_volume.py` | 19 000 documents : temps d'ouverture et d'enregistrement |
| `t7_vraie_auth.py` | la vraie bibliothèque de connexion Firebase (serveurs Google simulés), règles `auth != null` |
| `t8_tout_ouvrir.py` | bons de commande, tous les écrans, impressions et exports avec des données |
| `t9_apparence_fiscal.py` | coordonnées fiscales du fournisseur (saisie, recherche, impression), icônes et textes de tous les écrans, largeur des pages sur PC et téléphone, menu selon le rôle, dates, journal de caisse |
| `t10_timbre_pied_excel.py` | droit de timbre (calcul, facture, encaissement selon le mode, rapports), pied de page sur chaque page imprimée, export Excel lu avec `openpyxl` |
| `t11_regles_roles.py` | les règles par rôle avec la vraie bibliothèque de connexion : chaque rôle fait son travail par l'écran (y compris les fiches créées depuis un bon), puis tente ce qui lui est interdit ; depuis la version 2.1 le caissier règle les fournisseurs et encaisse les bons de livraison sans créer de bon, le magasinier ne règle plus ; « Valider et encaisser », « Émettre et encaisser », accès directs selon le rôle, acceptés par les règles |
| `t12_fiches.py` | données de base : la liste d'abord, le bouton « Nouveau … », la fenêtre de saisie (ouverture, annulation, clavier), les sept fiches, deux postes en même temps, petits écrans et téléphone |
| `t13_stock_import.py` | écran Stock : une ligne par produit (quantités, PMP, valeur, prix de vente, états), recherche, filtres, tri, fiche produit avec les tiers, mise à jour entre deux postes, exports, 711 produits, téléphone ; import des services depuis Excel (aperçu, doublons, colonnes prix et durée, fichiers illisibles, deux postes) |
| `t14_choix_console.py` | choisir en tapant, à la place des listes déroulantes : un service (bon de livraison), un élément du catalogue (devis), un produit en stock (bon de livraison), le produit d'un ajustement d'inventaire : filtre, clavier, prix automatique, texte repris de la recherche en cours ; bouton d'accès à la console Firebase dans Paramètres > Utilisateurs |
| `t15_ajouts_bons.py` | ajouter une fiche sans quitter le bon : « Nouveau fournisseur », « Nouveau client », « Nouveau véhicule », « Nouveau produit » dans les bons de commande, de réception, de livraison, les devis et les factures ; fiche choisie dans le bon, rien de perdu, boutons selon le rôle, deux postes, téléphone, mise en page de 1920 à 910 points |
| `t16_sans_retour_base.py` | ne plus retourner dans Données de base : filtres par fournisseur ou par client où l'on tape (six écrans), client de la fiche véhicule, « Nouveau client » depuis la fiche véhicule, « Nouvelle catégorie » et « Nouvelle unité » depuis la fiche produit (aussi depuis un bon de réception), « Nouveau service » dans le bon de livraison et le devis ; rôles, téléphone |
| `t17_reglement_fournisseur.py` | régler un fournisseur par les vrais boutons (Réceptions > Dettes fournisseurs > Régler) : contrôles de la fenêtre, acompte puis solde, sortie de caisse rattachée au bon, journal et solde de la caisse, téléphone ; et aucune rangée d'onglets cachée sur les onze écrans |
| `t18_raccourcis.py` | les raccourcis de la version 2.0 : « Dettes fournisseurs » en onglet de premier niveau, « Régler » dans le Journal BR, fenêtres de règlement ouvertes depuis l'accueil (compte déjà choisi s'il n'y en a qu'un, Entrée, Échap), « Valider et régler », « Valider et encaisser », « Émettre et encaisser », accès directs et tuiles de l'accueil et de la caisse, filtres « Reste à payer » et « Reste à encaisser », durée de vie du filtre d'un raccourci, raccourcis selon le rôle, deux postes, téléphone, boutons des journaux dans leur cadre de 1920 à 1280 points |
| `t19_qui_regle.py` | la version 2.1, avec les vraies règles : tableau « Ce que fait chaque rôle », carte « Règles de la base » (état, « Copier les règles », lien vers la page des règles de la console) ; avec les règles d'avant la 2.1 : avertissement de l'administrateur, message clair pour le caissier, rien d'écrit, le reste continue ; publication des nouvelles règles suivie sans recharger ; le magasinier ne règle plus ; règles sans protection ; téléphone |
| `t20_feuille_impression.py` | la feuille A4 des bons, devis, factures et avoirs, imprimée en vrai PDF et relue page par page : une ligne saisie (lignes vides, puis totaux, signatures et pied de page en bas, à la même hauteur), le cadre autour de chaque feuille et tout l'imprimé à l'intérieur, les traits noirs du tableau, la partie vide du tableau sans traits horizontaux (un trait sous la dernière ligne saisie, les colonnes qui descendent d'un seul tenant jusqu'en bas ; le contrôle est lui-même essayé avec des traits remis et une colonne coupée), la colonne « Remise » imprimée seulement quand une ligne a une remise (bon de livraison, devis, facture ; document de plusieurs feuilles), la phrase en bas des bons de livraison (d'origine, changée, vidée), l'en-tête sans adresse ni téléphone, le nombre de lignes vides qui s'adapte, la plus grande feuille pleine, documents de 60 et 95 lignes sur plusieurs feuilles numérotées, désignations longues, écran identique au papier, téléphone, société sans numéros fiscaux |
| `t21_arrete_caisse.py` | l'arrêté de caisse du jour, avec les vraies règles : qui y a accès, le calcul (ouverture, entrées, sorties, virements, solde attendu), montant compté et écart, comptage par billets et pièces, feuille imprimée relue (partie vide du tableau sans traits horizontaux), rien d'écrit en consultant ni en imprimant, mise à jour entre deux postes sans effacer la saisie, écart enregistré comme opération de caisse (accepté aussi par les règles d'avant la version 2.1), 45 opérations sur plusieurs pages, téléphone |

`quadrillage.py` relit les traits d'un tableau dans un PDF imprimé (essais t20 et t21) : traits horizontaux qui traversent le tableau, colonnes, coupures.

`semis20.py` est le jeu de données des essais t18 et t19 (fournisseurs, clients, bons validés, factures émises).

`postes_regles.py` prépare les postes des essais t11, t19 et t21 : vraie bibliothèque de connexion (serveurs de Google
simulés), vraies règles. `regles-avant-2.1.json` est la copie des règles publiées avant la version 2.1 : elle sert à
essayer le passage des anciennes règles aux nouvelles.

`faux_auth.js` remplace la connexion Firebase dans les essais t1 à t6, t8 à t10, t12 à t18 et t20
(comptes d'essai : `patron@essai.dz`, `magasin@essai.dz`, `caisse@essai.dz`).
