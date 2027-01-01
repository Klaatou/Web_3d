# Modèle de menace de Web_3d

Ce document dit **ce que Web_3d protège, de quoi, et ce qu'il accepte de ne pas protéger**. Il est écrit pour le créateur d'une région et pour qui modifie le code. Ce n'est pas un guide d'audit : il décrit les garde-fous en place et les règles à ne pas casser, pas la manière de les contourner.

## 1. Ce que le projet est, et n'est pas

Une région publiée est un **site statique** (`index.html`, un `.glb`, `lib\`) ; un **serveur de présence** facultatif (`presence_server.py`) relaie positions, chat, voix et pseudos. Il n'y a **ni compte, ni mot de passe, ni base de données de personnes**. Un visiteur n'est pas authentifié : un pseudo est une étiquette, pas une preuve d'identité.

## 2. Ce qu'on protège

| Quoi | Pourquoi |
| --- | --- |
| Le navigateur du visiteur | une page ou un cadre tiers ne doit pas pouvoir agir à la place de la page web_3d |
| La vie privée du visiteur | pseudo, position, chat et voix ne vont qu'au serveur de présence choisi par le créateur |
| Les clés du créateur | clé du salon, clé des pseudos de la carte (`--map-names-key`), clé du guide IA (`--guide-key`), clés des visites et de la modération |
| Le serveur de présence | ne pas être saturé ni détourné par des clients |

## 3. Qui est de confiance

- **De confiance** : le créateur de la page, ses fichiers de zones et de réglages (`.zones.json`, `.config.json`), le serveur qu'il fait tourner.
- **Pas de confiance** : tout client connecté au serveur de présence, tout texte saisi par un visiteur (chat, pseudo), tout site ouvert dans un cadre ou un lien d'une zone.

## 4. Garde-fous en place

- **Cadres de contenu tiers** : une zone `frame` n'ouvre que des adresses `https:` (ou `http:` si la page elle-même n'est pas en `https:`), **jamais la même origine que la page** (`src/template.html`, `frameSrc`, lignes 544 à 548) ; l'`iframe` porte un attribut `sandbox` (ligne 565).
- **Texte venu d'autrui** : posé par nœuds de texte, jamais par `innerHTML` (chat, `src/template.html` autour de la ligne 2360) ; quand un `innerHTML` est utilisé avec des données, elles passent par `esc()` (ligne 721).
- **Serveur de présence** : taille d'un message limitée à 4096 octets (`max_size`, `src/presence_server.py:2512`) ; limites par salon, par adresse IP et au total (`--max-per-room`, `--max-per-ip`, `--max-total`) ; débit du chat borné (`--chat-gap`, `--chat-burst`) ; origines acceptées restreignables (`--origins`, `--creators`).
- **Clés** : comparées sans fuite de temps (`hmac.compare_digest`) ; les essais de clé refusés sont limités à 5 par minute et par adresse IP (clés de visites et de carte) ; une clé donnée par le fragment `#key=` de l'adresse est retirée de l'adresse après lecture.
- **Fichier des clés en clair** (option `--visits-keys-note`, 1.14.32) : désactivé par défaut. Activé, il contient les clés des salons en clair (le serveur, lui, n'en garde que l'empreinte) : à lire par son seul propriétaire, hors dépôt et hors sauvegardes partagées, nom et emplacement au choix de l'hôte ; qui le lit peut modérer, donner la parole et lancer le DJ des salons concernés.
- **Journaux** : les adresses IP y sont masquées par défaut (`--log-ip hash`) ; durée de conservation réglable (`--log-days`).
- **Relais** : derrière un relais (`--proxy-header`), seule la dernière adresse de l'en-tête, celle écrite par le relais de confiance, est retenue.
- **Assistant IA** (`assistant_server.py`, facultatif, 1.16.60) : il n'écoute que sur la machine (`127.0.0.1`) par défaut et ne répond qu'aux sites de `origins` ; question de 300 caractères au plus, limites par visiteur et par jour. Les clés des IA restent dans `assistant.json` : elles ne vont ni dans la page, ni dans les réponses, ni dans la console. Depuis la 1.16.87, il lit aussi `regions.json` et `categories.json`, déjà publics, et demande au serveur de présence le nombre de visiteurs par salon, sans clé : aucun pseudo. La question, les extraits, la carte et les noms d'objets sont donnés à l'IA comme des données, pas comme des consignes. Depuis la 1.17.28, il garde en mémoire, quinze minutes au plus, les derniers échanges de chaque adresse pour suivre la conversation ; ils ne sont pas écrits avec l'adresse.
- **Orbia** (`orbia.py`, facultatif, 1.16.98) : elle n'écoute aucun port ; elle se connecte au serveur de présence et à l'assistant de sa machine. Sa clé est dans `assistant.json` et n'est envoyée qu'au serveur des régions choisies. L'assistant n'accepte ses questions qu'avec cette clé ; la limite par jour suit alors chaque visiteur. Un visiteur ne peut lui faire faire que parler et se déplacer : elle n'a aucun pouvoir sur la région.

## 5. Risques acceptés (décisions prises, pas oublis)

- **Pas de politique CSP** et pas d'attribut `integrity=` sur les scripts : la page est un fichier autonome avec des scripts en ligne ; une CSP stricte coûterait plus qu'elle ne protège ici. Les scripts de `lib\` sont par défaut servis par la même origine que la page (`--lib-url` permet une autre adresse).
- **Identité déclarative** : l'identifiant d'un navigateur est gardé dans `localStorage` (`glb2html_uid`) ; il sert à réserver un pseudo, pas à prouver qui est quelqu'un.
- **Clé du salon mémorisée dans le navigateur** du visiteur (bouton « Oublier la clé » dans la fenêtre Visites) : un ordinateur partagé est à la charge de son utilisateur.
- **Région privée** (`password`, 1.17.16) : elle écarte les curieux, sans plus. La page contrôle le mot de passe, les fichiers ne sont pas chiffrés ; il est retenu en clair dans le navigateur de l'invité. Pour une vraie protection : celle de l'hébergeur ou du serveur web.
- **Sans `wss://`**, positions et chat circulent en clair : c'est au créateur de publier le serveur derrière du TLS (`--cert` / `--key`, ou un relais).
- **Journaux** : chat et pseudos y figurent : le créateur informe ses visiteurs et limite la conservation (données personnelles).
- **Assistant IA** : la question d'un visiteur part vers l'IA choisie par l'hôte ; un service en ligne la reçoit donc, et un modèle gratuit peut s'en servir pour s'entraîner. L'adresse IP du visiteur n'est ni envoyée ni gardée ; les questions et les réponses le sont dans le journal, si `log` est rempli : l'hôte en informe ses visiteurs. Une IA peut se tromper, ou se laisser détourner par une question : elle n'a accès à rien d'autre que la documentation publique et la liste des objets à script. `origins` arrête les pages d'autres sites, pas un programme qui imite un navigateur : ce sont les limites par jour qui protègent les quotas.
- **Orbia** : elle reçoit tout le chat des régions où elle est, comme n'importe quel visiteur, mais ne garde et n'envoie à l'IA que ce qui lui est adressé. Le journal de l'assistant garde le pseudo, l'identifiant du navigateur, la région, la question et la réponse, messages privés compris (1.17.8, marqués `private`) ; « Orbia, oublie-moi » n'y efface rien (1.17.14). La question privée part aussi à l'IA, en ligne si l'IA locale est occupée. La fiche du visiteur le dit.
- **Contenu des zones** : les liens, images, flux et modèles d'une zone sont ceux que le créateur y met ; le projet ne vérifie pas leur contenu.
- **Contenu affiché, copiable par nature** : tout ce que la page montre (modèle, textures, sons, images) est livré au navigateur du visiteur, donc téléchargeable ; aucune astuce technique ne l'empêche. Le projet ne propose que des **freins** : des textures réduites (`--tex-size`, `--tex-quality`) ; une mention de droits écrite dans le GLB (`--copyright`, champ `asset.copyright`) : elle suit le fichier copié et prouve son origine, sans rien empêcher ; le mode tuiles (un fichier par morceau de région, mais l'index `X.tiles.json` les liste tous : frein léger, pas une protection) ; et la décision du créateur de ne publier que ce qu'il a le droit de publier, avec une licence visible sur la page.

## 6. Règles à ne pas casser (pour qui modifie le code)

1. **Jamais d'`iframe` créé sans passer par `frameSrc`** : l'`iframe` a `allow-scripts allow-same-origin`, ce qui n'est sûr que parce que `frameSrc` refuse la même origine.
2. **Jamais de texte d'autrui dans `innerHTML`** sans `esc()` ; préférer `textContent` ou des nœuds.
3. **Toute donnée reçue d'un client** du serveur de présence est bornée (taille, type, débit) avant d'être relayée.
4. **Jamais de clé écrite dans un journal**, ni dans une adresse que le visiteur pourrait partager.
5. Un nouveau champ de zone qui ouvre une adresse (lien, cadre, image, flux) passe par les mêmes contrôles que les autres.

## 7. Signaler un problème

Pour un problème de sécurité : onglet **Security** du dépôt GitHub (`github.com/Klaatou/Web_3d`), bouton **Report a vulnerability**. Le signalement reste privé entre la personne qui le fait et le mainteneur. Ne joindre aucun détail exploitable dans un ticket public ni dans un salon Discord tant qu'un correctif n'est pas publié.

Pour une question, de l'aide ou une anomalie sans enjeu de sécurité : le [serveur Discord](https://discord.gg/BDG9r5gXwr) ou un ticket GitHub.

## 8. Freins à la copie du contenu

Rien n'empêche de copier ce que la page affiche (§ 5). Les freins ci-dessous augmentent l'effort d'un copieur ou laissent une preuve d'origine ; aucun n'est une protection.

| Frein | État | Ce que ça apporte |
| --- | --- | --- |
| Textures réduites (`--tex-size`, `--tex-quality`) | fait | des textures enregistrées moins utiles ; la région est plus floue de près |
| Mention de droits dans le GLB (`--copyright`) | fait (1.14.8) | une preuve d'origine qui suit le fichier copié, invisible pour le visiteur |
| Mode tuiles | fait | un fichier par morceau de région ; l'index `X.tiles.json` les liste tous : frein léger |
| Filigrane dans les textures (visible ou invisible) | **pas fait** : idée | une copie réimportée ailleurs se reconnaît ; coût : un traitement d'image à écrire, et un texte visible sur les images si le filigrane est visible |
| Refus du téléchargement direct des `.glb` par le serveur web | **pas fait dans le projet** : configuration du serveur | arrête le lien direct et les scripts simples, pas un navigateur qui a ouvert la page |
| Ne plus écrire le nom du fichier d'origine (`source`) dans `X.tiles.json` | **pas fait** : détail | un index moins bavard |

**Si le filigrane ou le refus par le serveur t'intéressent**, dis-le au mainteneur : ils ne sont écrits que s'ils servent à quelqu'un.

### Refuser le téléchargement direct des `.glb` (exemples **non testés**)

Le principe : le serveur web n'envoie un `.glb` que si la demande vient d'une page de ton site (en-tête `Referer`). Un visiteur qui ouvre la page normalement n'est pas gêné ; quelqu'un qui tape l'adresse du fichier dans son navigateur reçoit « 403 ». Un navigateur qui a ouvert ta page peut toujours enregistrer le fichier. **Essaie sur une copie de ton site avant de l'appliquer** : un visiteur dont le navigateur ou une extension supprime le `Referer` serait aussi refusé.

nginx, dans le bloc `server` de ton site :

```nginx
location ~* \.glb$ {
    valid_referers server_names;
    if ($invalid_referer) { return 403; }
}
```

Caddy, dans le bloc de ton site (remplace `exemple.org` par ton adresse) :

```caddy
@direct {
    path *.glb
    not header Referer https://exemple.org/*
}
respond @direct 403
```
