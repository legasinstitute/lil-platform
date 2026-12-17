---
id: m2-find-anything
lang: fr
title: "Tout retrouver en quelques secondes"
minutes: 120
outcomes:
  - "Rechercher des fichiers par nom, type et date."
  - "Reconnaître les types de fichiers courants et les programmes qui les ouvrent."
  - "Compresser et extraire des fichiers ZIP."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: pending, date: pending}
---


## Ticket

**De :** Mariama Kamara
**Objet :** La douane veut trois documents dans 20 minutes

L'agent des douanes au port a besoin de la facture Sierra Cement de la semaine dernière, de la photo de la palette endommagée et de tous les bons de livraison du dépôt de Kissy, en une seule pièce jointe. Merci de les retrouver et de m'envoyer un fichier ZIP.

## Concept

**Rechercher plutôt que faire défiler.** Windows et Ubuntu indexent vos fichiers pour que la recherche soit rapide. Vous pouvez chercher :

- **une partie du nom** : `sierra` trouve tous les fichiers contenant « sierra » ;
- **le type** : sous Windows, tapez `*.pdf` ou `kind:picture` ; dans Fichiers d'Ubuntu, utilisez le filtre de type de la recherche ;
- **la date** : sous Windows, `datemodified:last week` ; dans Fichiers d'Ubuntu, le filtre de date de modification.

De bons noms (Mission 1) rendent la recherche efficace : `kissy` trouve tous les fichiers du dépôt de Kissy parce que le nom le dit.

**Types de fichiers courants**

| Extension | Ce que c'est | S'ouvre avec |
|---|---|---|
| `.pdf` | Document à lire et imprimer | Tout navigateur, un lecteur PDF |
| `.docx` / `.odt` | Document texte modifiable | Word, LibreOffice Writer |
| `.xlsx` / `.ods` | Tableur | Excel, LibreOffice Calc |
| `.jpg` / `.png` | Photo / image | Photos, tout navigateur |
| `.txt` / `.csv` | Texte brut / tableau en texte | Tout éditeur de texte |
| `.zip` | Plusieurs fichiers réunis en un | Intégré à Windows et Ubuntu |
| `.exe` / `.msi` | Programme Windows | Exécute du code : sources de confiance uniquement |

Un **fichier ZIP** réunit plusieurs fichiers en un seul, plus petit, plus facile à joindre et à envoyer. **Extrayez** avant de modifier le contenu ; modifier à l'intérieur d'un ZIP fait souvent perdre les changements.

**Visuel :** le pas-à-pas « Ce que fait un ZIP » montre trois fichiers réunis, compressés, envoyés en un seul, puis extraits à l'arrivée.

## Démonstration

Sous Windows 11, Mariama ouvre l'Explorateur, clique sur **Documents** et tape dans la zone de recherche en haut à droite :

1. `sierra-cement datemodified:last week` trouve la facture.
2. `kissy delivery-note` trouve quatre bons de livraison.
3. `pallet` trouve la photo.

Elle sélectionne les six fichiers (en maintenant **Ctrl** et en cliquant sur chacun), fait un clic droit et choisit **Compresser dans un fichier ZIP** (sur les versions récentes de Windows 11 : **Compresser vers > Fichier ZIP**). Elle le nomme `2027-01-22_customs-pack_kfl.zip`.

Sous Ubuntu, elle utilise **Ctrl + F** dans Fichiers, sélectionne les fichiers, fait un clic droit et choisit **Compresser**.

## Lab

Utilisez le dossier KFL trié à la Mission 1.

1. Trouvez, uniquement par la recherche, toutes les factures de Sierra Cement. Notez leur nombre.
2. Trouvez toutes les photos prises en janvier 2027.
3. Trouvez la grille tarifaire la plus récente.
4. Réunissez les factures Sierra Cement et la grille la plus récente dans un ZIP nommé selon la règle.
5. Extrayez le ZIP dans un nouveau dossier `W02/zip-test` et vérifiez que chaque fichier s'ouvre.
6. Lancez `lil-check w02-m2`.

## Votre variante

Un collègue vous envoie `report.zip`. Il contient `report.docm` et un message disant « activez les macros pour afficher ». Écrivez deux phrases : ce que vous faites et pourquoi.

## Vérification

Répondez aux questions de la vérification de cette Mission.

## En entreprise

Les messageries et outils de sécurité bloquent souvent les ZIP qui contiennent des programmes ou sont protégés par mot de passe, car les attaquants s'en servent pour cacher des logiciels malveillants. Si un ZIP attendu est bloqué, demandez à l'expéditeur de partager les fichiers autrement ; ne demandez pas à l'informatique de désactiver le filtre.
