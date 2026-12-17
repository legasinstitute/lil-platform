---
id: m1-a-place-for-everything
lang: fr
title: "Une place pour chaque chose"
minutes: 150
outcomes:
  - "Expliquer fichiers, dossiers et chemins d'accès."
  - "Nommer les fichiers selon une règle claire et triable."
  - "Créer, déplacer, renommer et supprimer des fichiers sans risque."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: pending, date: pending}
---


## Ticket

**De :** Mariama Kamara
**Objet :** Le désordre du dossier Téléchargements

L'ordinateur de l'accueil contient 214 fichiers dans Téléchargements : factures, photos de bons de livraison, trois copies de la même grille tarifaire et un fichier nommé « final FINAL (2).docx ». Personne ne trouve rien. Merci de trier ce dossier cette semaine et de proposer une règle de nommage que tout le bureau pourra suivre.

## Concept

Un **fichier** est un travail enregistré : une lettre, une photo, un tableur. Un **dossier** contient des fichiers et d'autres dossiers, comme un tiroir contient des enveloppes.

Chaque fichier a une adresse appelée **chemin d'accès**. Il liste les dossiers à ouvrir pour l'atteindre, du haut vers le bas :

- Windows : `C:\Users\aminata\Documents\KFL\Invoices\2027-01-14_invoice_sierra-cement.pdf`
- Ubuntu : `/home/aminata/Documents/KFL/Invoices/2027-01-14_invoice_sierra-cement.pdf`

Windows sépare les dossiers par `\`, Linux et le web par `/`.

Les lettres après le dernier point forment l'**extension**. Elle indique quel programme ouvre le fichier : `.pdf` un document à lire, `.docx` un document Word, `.xlsx` un tableur, `.jpg` une photo, `.zip` un paquet compressé. Windows masque les extensions par défaut ; affichez-les (voir le Lab), car les attaquants déguisent des programmes en documents, par exemple `facture.pdf.exe`.

**Une règle de nommage** permet aux fichiers de se trier tout seuls. La règle de KFL, utilisée dans tous les cours LIL :

`AAAA-MM-JJ_quoi_qui.ext`, par exemple `2027-01-14_invoice_sierra-cement.pdf`.

- La date d'abord, au format année-mois-jour, pour un tri chronologique automatique.
- Des mots en minuscules reliés par des traits d'union, les parties séparées par des tirets bas.
- Pas d'espaces ni de ces caractères : `\ / : * ? " < > |`. Windows en refuse certains et ils cassent les liens et les scripts.
- Pas de « final », « nouveau » ou « (2) ». Pour les versions, utilisez `v1`, `v2`.

**Supprimer n'est pas effacer.** Les fichiers supprimés vont dans la **Corbeille** jusqu'à ce qu'elle soit vidée. Cela vous protège des erreurs, mais cela signifie aussi que des fichiers confidentiels « supprimés » restent lisibles par l'utilisateur suivant.

**Visuel :** l'« Arborescence » interactive montre le même dossier sous forme d'arbre et de chemin ; cliquez sur un dossier et son chemin se construit étape par étape.

## Démonstration

Mariama trie dix fichiers sous Windows 11 :

1. **Windows + E** ouvre l'Explorateur de fichiers. Dans **Affichage > Afficher**, elle coche **Extensions de noms de fichiers**.
2. Dans `Documents`, elle appuie sur **Ctrl + Maj + N** pour créer un dossier, le nomme `KFL`, puis y crée `Invoices`, `Delivery-notes` et `Price-lists`.
3. Elle sélectionne un fichier et appuie sur **F2** pour le renommer : `scan0042.pdf` devient `2027-01-09_delivery-note_kissy-depot.pdf`.
4. Elle le fait glisser dans `Delivery-notes`. Pour déplacer d'un lecteur à un autre, elle utilise **Ctrl + X** puis **Ctrl + V**, afin de déplacer et non copier.
5. Deux grilles tarifaires identiques : elle garde la plus récente, supprime l'autre, puis vérifie la Corbeille avant de la vider.

Sous Ubuntu, les mêmes étapes fonctionnent dans **Fichiers** : **Maj + Ctrl + N** pour un nouveau dossier, **F2** pour renommer, **Ctrl + H** pour afficher les fichiers cachés.

## Lab

Votre Lab Kit a placé un dossier `LIL/W02/Downloads-mess` dans vos Documents, avec 30 fichiers copiés de l'ordinateur de l'accueil de KFL (tous inventés).

1. Affichez les extensions (Windows : **Affichage > Afficher > Extensions de noms de fichiers** ; Fichiers d'Ubuntu les affiche déjà).
2. Créez `Documents/LIL/W02/KFL` avec les dossiers `Invoices`, `Delivery-notes`, `Price-lists`, `Photos` et `To-check`.
3. Renommez chaque fichier selon la règle `AAAA-MM-JJ_quoi_qui.ext`. La date figure dans le nom ou le contenu ; si vous n'en trouvez pas, placez le fichier dans `To-check`.
4. Rangez chaque fichier dans le bon dossier. Supprimez uniquement les doublons exacts.
5. Un fichier a une double extension. Ne l'ouvrez pas. Placez-le dans `To-check` et notez son nom.
6. Rédigez la règle de nommage du bureau en 6 lignes maximum et enregistrez-la sous `2027-01-14_naming-rule_kfl.txt` (avec la date du jour) dans le dossier `KFL`.
7. Lancez `lil-check w02-m1`.

## Votre variante

Fatmata, à la comptabilité, nomme ses fichiers ainsi : `Jan invoice Sierra Cement FINAL.pdf`. Réécrivez ces trois noms selon la règle : `Jan invoice Sierra Cement FINAL.pdf` (daté du 31 janvier 2027), `photo of truck 4.JPG` (12 février 2027), `prices new new.xlsx` (1er mars 2027).

## Vérification

Répondez aux questions de la vérification de cette Mission.

## En entreprise

Dans la plupart des entreprises, les lecteurs partagés ont déjà une arborescence et une règle de nommage écrites par l'informatique ou le service des archives. Trouvez-les dès le premier jour et suivez-les ; créer votre propre système à côté du leur, c'est ainsi qu'un lecteur partagé devient inutilisable. N'ouvrez jamais un fichier à double extension : signalez-le.
