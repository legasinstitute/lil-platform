---
id: m3-never-lose-it
lang: fr
title: "Ne jamais perdre : sauvegarde et partage"
minutes: 150
outcomes:
  - "Appliquer la règle de sauvegarde 3-2-1."
  - "Sauvegarder un dossier sur un support externe et y restaurer un fichier."
  - "Partager un fichier dans le cloud avec la bonne personne et le bon droit."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: pending, date: pending}
---


## Ticket

**De :** Mariama Kamara
**Objet :** L'ordinateur volé dans le bus

L'ordinateur de Mohamed a été volé hier dans le bus pour Bo. Quatre mois de bons de livraison n'existaient que sur cet ordinateur. Je ne veux plus jamais revivre cela. Merci de mettre en place une routine de sauvegarde pour l'ordinateur de l'accueil, de prouver que vous savez restaurer, et de me montrer comment partager les bons de livraison avec le dépôt de Bo sans leur donner tout le lecteur.

## Concept

Une **sauvegarde** est une deuxième copie conservée ailleurs. Un fichier qui n'existe qu'à un seul endroit, vous ne le possédez pas vraiment.

**La règle 3-2-1 :**

- **3** copies des fichiers importants : l'original et deux sauvegardes ;
- sur **2** types de supports différents, par exemple l'ordinateur et une clé USB ;
- **1** copie dans un autre lieu, par exemple le cloud ou un autre bureau.

Une sauvegarde jamais restaurée est un espoir, pas une sauvegarde. **Testez une restauration** chaque mois.

**Synchroniser n'est pas sauvegarder.** Un dossier synchronisé copie chaque changement, y compris les suppressions et les fichiers chiffrés par un rançongiciel. Utilisez des services avec **historique des versions**, qui permet de revenir à une version antérieure, et gardez quand même une copie non synchronisée.

**Partager dans le cloud** donne accès sans envoyer de copies. Choisissez deux choses à chaque fois :

- **Qui :** des personnes précises (le mieux), toute l'organisation, ou toute personne disposant du lien (seulement pour du contenu public).
- **Quels droits :** **lecteur** (lire), **commentateur** ou **éditeur** (modifier et supprimer). Donnez le minimum nécessaire.

**Visuel :** le « Tableau 3-2-1 » interactif permet de placer des copies sur l'ordinateur, une clé USB et le cloud, puis leur fait subir des événements (vol, incendie, rançongiciel, fichier supprimé) et montre quelles copies survivent.

## Démonstration

Mariama sauvegarde l'ordinateur de l'accueil sous Windows 11 :

1. Elle branche la clé USB du bureau et ouvre l'Explorateur.
2. Elle copie `Documents\KFL` sur la clé dans un dossier nommé `backup_2027-01-22`.
3. Pour tester la restauration, elle supprime une facture d'une copie sur son bureau, la recopie depuis la clé et l'ouvre. Cela fonctionne.
4. Elle note la date dans le journal de sauvegarde collé dans l'armoire.

Puis elle partage le dossier des bons de livraison dans le lecteur cloud de KFL : **Partager**, saisit l'adresse du responsable du dépôt de Bo, choisit **Lecteur** et clique sur **Envoyer**. Elle ne choisit jamais « toute personne disposant du lien » pour des documents d'entreprise.

Sous Ubuntu, elle peut utiliser **Sauvegardes** (Déjà Dup), qui fonctionne selon un calendrier et restaure des fichiers individuels.

## Lab

1. Dessinez (sur papier ou dans un fichier texte) un plan 3-2-1 pour l'ordinateur de l'accueil de KFL : où vit chaque copie et à quelle fréquence elle est faite.
2. Sauvegardez `Documents/LIL/W02/KFL` sur une clé USB ou un second disque dans `backup_AAAA-MM-JJ`. Sans clé USB, utilisez le dossier `LIL/W02/pretend-usb` créé par votre Lab Kit, et indiquez-le dans votre journal.
3. Supprimez un fichier de `KFL`, restaurez-le depuis la sauvegarde et ouvrez-le.
4. Commencez un journal de sauvegarde : date, ce qui a été sauvegardé, où, restauration testée oui ou non.
5. Dans un lecteur cloud que vous utilisez déjà (ou le lecteur d'entraînement LIL décrit dans votre Lab Kit), partagez un fichier de test avec un camarade ou votre seconde adresse e-mail en **lecteur**. Passez-le en **éditeur**, puis de nouveau en **lecteur**. Faites une capture des paramètres de partage.
6. Lancez `lil-check w02-m3`.

## Votre variante

Le responsable du dépôt de Bo demande « un accès en modification à tout le lecteur KFL, c'est plus simple ». Écrivez une réponse de trois ou quatre phrases qui lui donne ce dont il a besoin, et rien de plus.

## Vérification

Répondez aux questions de la vérification de cette Mission.

## En entreprise

Les entreprises sauvegardent généralement les serveurs et lecteurs cloud de façon centralisée, mais pas les fichiers enregistrés seulement sur le bureau d'un ordinateur. Enregistrez votre travail là où l'entreprise le sauvegarde. Les lois sur la protection des données, dont le RGPD en Europe, exigent que les données personnelles ne soient partagées qu'avec ceux qui en ont besoin ; « toute personne disposant du lien » sur un fichier contenant des noms de clients peut constituer une violation à déclarer.
