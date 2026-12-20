# Garage

Logiciel de gestion d'un garage (mécanique et lavage) : articles et stock, bons de réception, puis bons de livraison, factures et caisse.

## Fichiers

- `index.html` : toute l'application.
- `config.js` : indique quelle base Firebase utiliser. Ce ne sont pas des mots de passe.

## Fonctionnement

- On entre avec un compte (adresse e-mail et mot de passe). Les comptes se créent dans la console Firebase, rubrique Authentication ; l'inscription libre est fermée.
- Les données sont dans la Realtime Database du projet Firebase, sous `garage/`. Les règles de la base réservent la lecture et l'écriture aux personnes connectées.
- Le stock et le prix moyen pondéré (PMP) ne sont pas enregistrés : ils sont recalculés à partir des bons. Modifier ou supprimer un bon corrige donc le stock et le PMP.
- PMP après une entrée = (stock × PMP + quantité reçue × prix d'achat) / (stock + quantité reçue).
- Les bons de réception sont numérotés `R0001/26` (numéro, puis année). Un numéro n'est jamais réutilisé.

## Étapes

1. Connexion, articles et stock, fournisseurs, bons de réception, en-tête du garage — fait.
2. Clients et bons de livraison.
3. Factures.
4. Caisse.
