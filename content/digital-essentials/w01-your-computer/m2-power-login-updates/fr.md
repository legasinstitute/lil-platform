---
id: m2-power-login-updates
lang: fr
title: "Allumer, se connecter, rester à jour"
minutes: 150
outcomes:
  - "Choisir à bon escient entre veille, redémarrage et arrêt."
  - "Se connecter, verrouiller l'écran et se déconnecter en toute sécurité."
  - "Rechercher et installer les mises à jour du système."
kit: "lil-workstation-essentials@0.1.0"
signoff: {expert: pending, date: pending}
---

## Ticket

**De :** Mariama Kamara
**Objet :** Ordinateurs laissés ouverts à midi

Hier, deux ordinateurs sont restés déverrouillés sur les bureaux pendant la pause, et l'un n'a pas été mis à jour depuis l'an dernier. Dès aujourd'hui, chaque ordinateur doit être verrouillé quand son utilisateur s'éloigne, et les mises à jour doivent être installées chaque semaine. Merci d'apprendre la routine, puis de m'écrire une courte note « alimentation et mises à jour » que je remettrai à chaque nouvel arrivant.

## Concept

**Veille, redémarrage et arrêt** ont chacun leur rôle.

- **La veille** met tout en pause et consomme un peu de batterie. Rouvrez l'écran : votre travail est toujours là. Pour les courtes pauses.
- **Le redémarrage** ferme tout et repart à neuf. Il termine l'installation des mises à jour et règle beaucoup de petits problèmes, comme un programme figé ou un Wi-Fi qui ne se connecte plus.
- **L'arrêt** éteint complètement. En fin de journée, avant un voyage ou avant d'ouvrir l'appareil.

**Votre compte** est votre identité sur l'ordinateur. Il sépare vos fichiers, paramètres et mots de passe de ceux des autres. Ne le partagez jamais et n'utilisez jamais celui de quelqu'un d'autre.

**Verrouiller** cache votre écran derrière votre mot de passe tout en gardant tout ouvert. Verrouillez chaque fois que vous vous éloignez, même une minute : sous Windows, **Windows + L** ; sous Ubuntu, **Super + L** (la touche Super est la touche Windows).

**Se déconnecter** ferme vos programmes et laisse l'ordinateur prêt pour une autre personne. À utiliser sur les ordinateurs partagés.

**Les mises à jour** réparent des failles de sécurité que les attaquants connaissent déjà. Un ordinateur non mis à jour, c'est une porte à la serrure cassée que tout le monde connaît. La plupart des attaques contre les bureaux réussissent grâce à un logiciel jamais mis à jour : mettre à jour est l'une des habitudes de sécurité les plus efficaces.

**Visuel :** l'animation pas à pas « Ce qui se passe quand on appuie sur le bouton d'alimentation » montre l'ordinateur qui vérifie ses composants, charge le système depuis le stockage vers la mémoire, puis vous demande qui vous êtes.

## Démonstration

Mariama suit sa routine hebdomadaire sous Windows 11 :

1. **Paramètres > Windows Update > Rechercher des mises à jour.** Elle installe tout ce qui est proposé, puis choisit **Redémarrer maintenant** avant midi pour ne pas gêner le travail.
2. Après le redémarrage, elle se reconnecte et rouvre **Windows Update** : il indique **Vous êtes à jour**.
3. Elle se lève pour partir et appuie sur **Windows + L**. L'écran de verrouillage s'affiche.

Sous Ubuntu, elle ouvre **Gestionnaire de mises à jour**, installe les mises à jour listées et redémarre si on le lui demande. Dans un terminal, c'est `sudo apt update` puis `sudo apt upgrade`.

## Lab

1. Recherchez les mises à jour sur votre ordinateur et installez-les. Si un redémarrage est nécessaire, redémarrez.
2. Notez la date et ce qui a été installé. Sous Windows, voir **Historique des mises à jour** ; sous Ubuntu, le Gestionnaire de mises à jour affiche les noms avant l'installation.
3. Entraînez-vous à verrouiller : verrouillez avec le raccourci clavier et déverrouillez avec votre mot de passe cinq fois, jusqu'à le faire sans réfléchir.
4. Réglez l'écran pour qu'il se verrouille automatiquement après 5 minutes d'inactivité. Sous Windows, ouvrez **Paramètres > Comptes > Options de connexion** et indiquez quand Windows doit redemander la connexion ; vérifiez aussi la mise en veille de l'écran dans **Paramètres > Système > Alimentation**. Sous Ubuntu, utilisez **Paramètres > Confidentialité > Verrouillage de l'écran** (dans certaines versions, **Paramètres > Confidentialité et sécurité > Verrouillage de l'écran**).
5. Rédigez la note pour Mariama : 8 lignes courtes au maximum, sur le verrouillage, la veille, le redémarrage, l'arrêt et les mises à jour hebdomadaires. Enregistrez-la dans `Documents/LIL`.

## Votre variante

Ibrahim, chauffeur, affirme que son ordinateur « n'a jamais eu besoin de mises à jour en deux ans et marche très bien ». Écrivez-lui une réponse de trois ou quatre phrases qui explique, sans mots techniques, pourquoi il doit faire les mises à jour maintenant.

## Vérification

Répondez aux questions de vérification de cette mission.

## En entreprise

Beaucoup d'entreprises imposent les mises à jour et le verrouillage automatique par des réglages centralisés, que le personnel ne peut pas désactiver. Erreur fréquente : cliquer « Me le rappeler plus tard » pendant des semaines. Plus on attend, plus la mise à jour est lourde et lente, et plus la porte reste ouverte longtemps.
