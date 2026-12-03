# Modèle de menace de Web_3d

Ce document dit **ce que Web_3d protège, de quoi, et ce qu'il accepte de ne pas protéger**. Il est écrit pour le créateur d'une région et pour qui modifie le code. Ce n'est pas un guide d'audit : il décrit les garde-fous en place et les règles à ne pas casser, pas la manière de les contourner.

## 1. Ce que le projet est, et n'est pas

Une région publiée est un **site statique** (`index.html`, un `.glb`, `lib\`) ; un **serveur de présence** facultatif (`presence_server.py`) relaie positions, chat, voix et pseudos. Il n'y a **ni compte, ni mot de passe, ni base de données de personnes**. Un visiteur n'est pas authentifié : un pseudo est une étiquette, pas une preuve d'identité.

## 2. Ce qu'on protège

| Quoi | Pourquoi |
| --- | --- |
| Le navigateur du visiteur | une page ou un cadre tiers ne doit pas pouvoir agir à la place de la page web_3d |
| La vie privée du visiteur | pseudo, position, chat et voix ne vont qu'au serveur de présence choisi par le créateur |
| Les clés du créateur | clé du salon, clé des pseudos de la carte (`--map-names-key`), clés des visites et de la modération |
| Le serveur de présence | ne pas être saturé ni détourné par des clients |

## 3. Qui est de confiance

- **De confiance** : le créateur de la page, ses fichiers de zones et de réglages (`.zones.json`, `.config.json`), le serveur qu'il fait tourner.
- **Pas de confiance** : tout client connecté au serveur de présence, tout texte saisi par un visiteur (chat, pseudo), tout site ouvert dans un cadre ou un lien d'une zone.

## 4. Garde-fous en place

- **Cadres de contenu tiers** : une zone `frame` n'ouvre que des adresses `https:` (ou `http:` si la page elle-même n'est pas en `https:`), **jamais la même origine que la page** (`src/template.html`, `frameSrc`, lignes 522 à 526) ; l'`iframe` porte un attribut `sandbox` (ligne 543).
- **Texte venu d'autrui** : posé par nœuds de texte, jamais par `innerHTML` (chat, `src/template.html` autour de la ligne 2695) ; quand un `innerHTML` est utilisé avec des données, elles passent par `esc()` (ligne 699).
- **Serveur de présence** : taille d'un message limitée à 4096 octets (`max_size`, `src/presence_server.py:2081`) ; limites par salon, par adresse IP et au total (`--max-per-room`, `--max-per-ip`, `--max-total`) ; débit du chat borné (`--chat-gap`, `--chat-burst`) ; origines acceptées restreignables (`--origins`, `--creators`).
- **Clés** : comparées sans fuite de temps (`hmac.compare_digest`) ; les essais de clé refusés sont limités à 5 par minute et par adresse IP (clés de visites et de carte) ; une clé donnée par le fragment `#key=` de l'adresse est retirée de l'adresse après lecture.
- **Journaux** : les adresses IP y sont masquées par défaut (`--log-ip hash`) ; durée de conservation réglable (`--log-days`).
- **Relais** : derrière un relais (`--proxy-header`), seule la dernière adresse de l'en-tête, celle écrite par le relais de confiance, est retenue.

## 5. Risques acceptés (décisions prises, pas oublis)

- **Pas de politique CSP** et pas d'attribut `integrity=` sur les scripts : la page est un fichier autonome avec des scripts en ligne ; une CSP stricte coûterait plus qu'elle ne protège ici. Les scripts de `lib\` sont par défaut servis par la même origine que la page (`--lib-url` permet une autre adresse).
- **Identité déclarative** : l'identifiant d'un navigateur est gardé dans `localStorage` (`glb2html_uid`) ; il sert à réserver un pseudo, pas à prouver qui est quelqu'un.
- **Clé du salon mémorisée dans le navigateur** du visiteur (bouton « Oublier la clé » dans la fenêtre Visites) : un ordinateur partagé est à la charge de son utilisateur.
- **Sans `wss://`**, positions et chat circulent en clair : c'est au créateur de publier le serveur derrière du TLS (`--cert` / `--key`, ou un relais).
- **Journaux** : chat et pseudos y figurent : le créateur informe ses visiteurs et limite la conservation (données personnelles).
- **Contenu des zones** : les liens, images, flux et modèles d'une zone sont ceux que le créateur y met ; le projet ne vérifie pas leur contenu.
- **Contenu affiché, copiable par nature** : tout ce que la page montre (modèle, textures, sons, images) est livré au navigateur du visiteur, donc téléchargeable ; aucune astuce technique ne l'empêche. Le projet ne propose que des **freins** : des textures réduites (`--tex-size`, `--tex-quality`) ; le mode tuiles (un fichier par morceau de région, mais l'index `X.tiles.json` les liste tous : frein léger, pas une protection) ; et la décision du créateur de ne publier que ce qu'il a le droit de publier, avec une licence visible sur la page.

## 6. Règles à ne pas casser (pour qui modifie le code)

1. **Jamais d'`iframe` créé sans passer par `frameSrc`** : l'`iframe` a `allow-scripts allow-same-origin`, ce qui n'est sûr que parce que `frameSrc` refuse la même origine.
2. **Jamais de texte d'autrui dans `innerHTML`** sans `esc()` ; préférer `textContent` ou des nœuds.
3. **Toute donnée reçue d'un client** du serveur de présence est bornée (taille, type, débit) avant d'être relayée.
4. **Jamais de clé écrite dans un journal**, ni dans une adresse que le visiteur pourrait partager.
5. Un nouveau champ de zone qui ouvre une adresse (lien, cadre, image, flux) passe par les mêmes contrôles que les autres.

## 7. Signaler un problème

Pour un problème de sécurité, écrire au mainteneur par message privé plutôt que dans un ticket public, sans joindre de détail exploitable tant qu'un correctif n'est pas publié.
