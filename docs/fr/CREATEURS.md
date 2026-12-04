# Accueil sur un serveur de présence : note pour les créateurs

*29/10/2026. Pour le créateur d'une région qui veut la brancher sur le serveur de présence d'un hôte. Le côté hôte est au manuel § 10.10 et aux procédures § 6, point 7.*

## 1. De quoi il s'agit

Un serveur de présence relaie les positions, le chat et les compteurs de visiteurs d'une région. Un hôte peut accueillir ta page : ta région reste hébergée où tu veux (chez toi, GitHub Pages...), seul le serveur de présence est chez lui. L'hôte décide qui se branche : chaque page déclarée n'a accès qu'à ses propres salons.

## 2. Ce que tu donnes à l'hôte

- **L'origine de ta page** : le début de son adresse, sans chemin, par exemple `https://alice.example` (avec le port s'il n'est pas le port habituel). Si ta page est joignable avec et sans `www`, donne les deux.
- **Un identifiant court**, par exemple `alice` : il devient ton préfixe de salon.
- Une page ouverte depuis le disque, et le viewer, ont l'origine `null` : l'hôte décide de l'accepter ou non.
- **Les adresses de tes flux radio**, si ta région a une radio (clé `radio`) et que tu veux que le titre du morceau s'affiche : l'hôte doit les inscrire dans sa liste `--radios` (une adresse par flux, `https://` comme dans ta zone). Sans cela la radio joue, mais sans titre.

## 3. Ce que l'hôte te donne

- **L'adresse du serveur**, en `wss://` (par exemple `wss://MACHINE.TAILNET.ts.net`). Une page en https ne peut joindre qu'un serveur en `wss://`.
- **Ton préfixe** : tes salons s'appellent `alice.NAME` (la casse du préfixe est ignorée).
- **Tes limites**, s'il en fixe : `maxWalkers` (promeneurs en même temps, tous salons confondus) et `maxRooms` (salons ouverts en même temps). Les limites générales du serveur s'appliquent aussi.

## 4. Régler ta page

Deux façons, au choix :

- à la fabrication : `--presence-url wss://MACHINE.TAILNET.ts.net --room alice.galerie` ;
- ou dans `NOM.config.json` : les clés `presenceUrl` et `room`.

`room` n'est pas facultatif : sans lui, le salon prend le nom de la page, qui ne commence pas par ton préfixe, et le serveur refuse. Recharge ensuite la page.

Facultatif : la clé `title` de `NOM.config.json` (le titre de l'onglet, par exemple `Alice Galerie`) et un fichier texte `NOM.about.fr.txt` (et `NOM.about.en.txt`) à côté de `NOM.config.json` : sa première ligne est le titre, le reste s'affiche à l'entrée dans ta région, et la touche `?` le rouvre. Détail : manuel § 6.10.

## 5. Si la présence est refusée

La page affiche « présence refusée : » suivi de la raison, et ne réessaie pas : recharge-la une fois corrigé. « Copier le diagnostic » (touche I) montre le code 4003.

| Message affiché | Cause | Qui corrige |
|---|---|---|
| cette page n'est pas déclarée sur ce serveur de présence | l'origine de ta page n'est pas dans le fichier de l'hôte (faute de frappe, `www`, port) | l'hôte, ou toi si l'origine donnée était fausse |
| le créateur de cette page est suspendu sur ce serveur de présence | ton accès est suspendu | l'hôte |
| le salon de cette page n'appartient pas à son créateur sur ce serveur | `room` ne commence pas par ton préfixe | toi |
| son créateur a déjà tous les salons permis ouverts | `maxRooms` atteint | toi ou l'hôte |
| salon complet | plus de place pour les promeneurs (`maxWalkers` ou limite du serveur) | personne : attendre |

## 6. Journal des visites

L'hôte peut te donner une clé pour ton salon (`visits-key alice.galerie` dans sa console). Tu ouvres alors l'adresse de ta page suivie de `#visits`, depuis n'importe quel appareil, et tu tapes la clé : visites par jour, durées, export CSV. La même clé sert à la modération, au mode orateur et au DJ de ta région : tapée une fois, ton navigateur la retient pour ce salon. Le journal ne contient jamais d'adresse IP. Détail : manuel § 10.

## 7. Ce que le serveur enregistre

- **Le journal du serveur** (`--log`) : une ligne par évènement, avec le salon, le pseudo et **le texte de chaque message du chat**. L'adresse IP y est masquée par défaut (`--log-ip hash`), en clair avec `--log-ip raw`, absente avec `--log-ip none`. Conservation : `--log-days` (30 jours par défaut, `0` = sans limite).
- **L'historique du chat** (`--history-file`) : pseudo, texte, salon et heure, jamais d'adresse IP. Les 200 derniers messages d'un salon sont rejoués aux nouveaux arrivants (`--history`). Conservation : `--history-days` (30 jours par défaut, `0` = sans limite).
- **Le journal des visites** (`--visits`) : salon, arrivée, durée, temps de promenade, empreinte du navigateur ; jamais d'adresse IP ; le pseudo seulement avec `--visits-names` (promeneurs et visiteurs restés en vue globale ; le pseudo d'un visiteur en vue globale n'est pas réservé). Conservation : `--visits-days` (365 jours par défaut).
- **Les flux radio (`--radios`)** : le serveur ne lit le titre que d'une adresse inscrite dans la liste de l'hôte ; il ne contacte jamais une autre adresse. Pour une adresse listée, il ouvre une connexion vers la radio toutes les 30 secondes (`--radios-every`) tant qu'au moins un visiteur écoute ce flux (case radio cochée, volume supérieur à 0), puis se déconnecte. Il ne note que le titre, pas le visiteur. Détail : manuel § 5.19 et § 10.25.
- **Le registre des pseudos** : chaque navigateur a une clé aléatoire ; le premier qui prend un pseudo le garde, les suivants reçoivent `NAME#CODE`.

Adresses IP, pseudos et messages sont des données personnelles : prévois d'informer tes visiteurs. La règle exacte dépend du pays, à vérifier de ton côté.

**Serveur de démonstration de Klaatou (état au 17/11/2026)** : adresses IP en clair (`--log-ip raw`), journal et historique du chat conservés sans limite de durée (`--log-days 0`, `--history-days 0`), pseudos notés dans le journal des visites (`--visits-names`), liste de radios `--radios` active. Ce choix peut changer : demande à l'hôte.

## 8. Ce que tu ne contrôles pas

- La modération : l'hôte lit le journal et peut éjecter ou bannir un visiteur (`ejecter`, `bannir`). Depuis la 1.13.24, tu peux le faire toi-même depuis la page, avec la clé de ton salon : ouvre-la avec `#mod` à la fin de l'adresse, bouton « Modération » (manuel § 7.68). Ton bannissement ne vaut que pour ton salon.
- La suspension de ton accès, tes limites, la durée de conservation.
- La disponibilité du serveur : s'il s'arrête, ta page cesse ses essais de connexion après quelques tentatives et demande de la recharger (manuel § 7.58).

## 9. Essayé, non essayé

- **Essayé** (29/10/2026) : une page hébergée sur `https://NOMDUSITE.github.io`, son origine déclarée dans le fichier des créateurs du serveur de Klaatou, `wss://` fourni par Tailscale Funnel (procédures § 11) ; un visiteur extérieur s'y est promené.
- **Non essayé** : la page d'un créateur extérieur sur son propre domaine, Windows, Edge.
