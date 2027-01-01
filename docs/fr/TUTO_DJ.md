# Tutoriel du DJ

*Écrit le 08/12/2026 pour la version 1.15.47, complété le 09/12/2026 (1.15.73 : démarrage rapide, groupes de projecteurs, scènes) et le 01/01/2027 (1.17.22 : projecteurs, balayages et scènes réglés dans la page ; 1.17.23 : projecteurs réglés en direct ; 1.17.26 : couleur, force et balayage dans les scènes et la régie). Version anglaise : `../en/DJ_TUTORIAL.md`.*

Ce document sert à deux personnes (la section « Ce que permet le mode DJ » ci-dessous est pour tous) :

- **le DJ** : celui qui anime une région en direct (musique, vidéos, lumières, radios, micros). Il n'a besoin que des parties 1 à 3 ;
- **le créateur** : le seul qui modifie les fichiers JSON de la région, fabrique les listes de lecture avec les scripts et met le contenu en ligne. Les parties 4 à 7 sont son **aide-mémoire**. Elles ne servent au DJ que s'il est aussi le créateur.

Une « playlist » n'est pas un type de zone : c'est une **zone musique** (ou un **écran vidéo**) dont la liste de lecture est commune à tous les visiteurs.

---

## Démarrage rapide : un premier spectacle en 10 minutes

Un petit spectacle prêt à copier : une **musique**, **trois projecteurs** et **trois boutons** (Intro, Spectacle, Fin) qui font les enchaînements à ta place. Tu copies, tu changes quelques mots, tu cliques.

**Avant de commencer** : ta région est en ligne avec sa coquille commune (`index.html?region=NOM`), et le serveur de présence tourne en **version 1.15.70 ou plus** (un serveur plus ancien ignore les groupes de projecteurs sans rien dire).

**1. Les sons.** Mets deux ou trois mp3 dans un dossier `audio`, à côté du `.glb`. Puis une seule commande, qui écrit la liste que la page lira (`CHEMIN\NOM` est le dossier de ta région) :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --audio-list "CHEMIN\NOM\audio"
```

**2. La musique et les lumières.** Ouvre `NOM.zones.json` (à côté du `.glb`) et ajoute ces quatre zones dans la liste, séparées par des virgules. Si le fichier n'existe pas encore, copie le bloc tel quel :

```json
[
 { "id": "scene", "label": "Scène", "x": 0, "y": 15, "z": 0, "radius": 20,
   "music": "audio", "sync": "dj" },
 { "id": "projo-g", "label": "Projecteur gauche", "x": -4, "y": 14, "z": -8, "light": true,
   "intensity": 3, "aim": [-4, 9, -11], "group": "plateau" },
 { "id": "projo-d", "label": "Projecteur droit", "x": 4, "y": 14, "z": -8, "light": true,
   "intensity": 3, "aim": [4, 9, -11], "group": "plateau" },
 { "id": "projo-face", "label": "Projecteur de face", "x": 0, "y": 14, "z": 8, "light": true,
   "intensity": 3, "aim": [0, 9, -8] }
]
```

- `scene` est la musique : elle ne démarre que quand **tu** le décides (`"sync": "dj"`), et s'entend dans les 20 m autour de ce point.
- `projo-g` et `projo-d` forment **un groupe** (`"group": "plateau"`) : un seul ordre les allume ou les éteint ensemble. `projo-face` est seul.
- Change `x`, `y`, `z` pour que la scène soit chez toi : dans le viewer, clique à l'endroit voulu (les coordonnées du point touché s'affichent) ; pour un projecteur, ajoute 4 à `y`.
- **Plus simple, une fois la page en ligne** : déplace les zones et règle les projecteurs dans la page, avec des flèches (5.5).

**3. Les boutons.** Crée, à côté de `NOM.zones.json`, un fichier `NOM.scenes.json` :

```json
[
 { "name": "1 Intro",
   "do": ["light @plateau off", "light projo-face off"] },
 { "name": "2 Spectacle",
   "do": ["light projo-face on", "wait 2", "light @plateau on", "perm scene start"] },
 { "name": "3 Fin",
   "do": ["perm scene stop", "light @plateau off", "wait 3", "light projo-face off"] }
]
```

Chaque scène est un bouton ; ses lignes `do` sont jouées l'une après l'autre. `light @plateau off` éteint le groupe `plateau`, `perm scene start` lance la musique, `wait 2` attend 2 secondes. Les noms `projo-face` et `scene` sont les `id` des zones : écris-les exactement pareil.

Une scène qui ne fait qu'allumer et éteindre des projecteurs se fabrique aussi dans la page, sans rien écrire (5.6). La musique et les attentes, comme ici, s'écrivent à la main.

**4. Mets en ligne.** Copie sur ton site, au même endroit que le `.glb` : le dossier `audio`, `NOM.zones.json` et `NOM.scenes.json`. Recharge la page (F5).

**5. Deviens DJ.**

1. Dans la console du serveur de présence, tape `visits-key SALON` (`SALON` est le `room` de ta page) et copie la clé affichée.
2. Dans la page, ouvre la fenêtre **Voix** et colle la clé dans son champ : le bouton **DJ** apparaît dans la barre.
3. Ouvre **DJ**, puis clique **Moi DJ**.

**6. Joue.** Dans la fenêtre DJ, section **Scènes**, clique **▶ Jouer** :

1. sur « 1 Intro » : les projecteurs s'éteignent, la salle est dans le noir ;
2. sur « 2 Spectacle » : le projecteur de face s'allume, deux secondes plus tard les deux autres, et la musique démarre ;
3. sur « 3 Fin » : la musique s'arrête, les lumières s'éteignent.

Ouvre la page dans un second onglet : tu vois ce que voient les visiteurs, au même moment. Pendant une scène, son bouton devient **■ Arrêter**.

**Ça ne marche pas ?**

- Pas de bouton **DJ** : la clé n'est pas saisie (étape 5).
- Pas de section **Scènes** : `NOM.scenes.json` n'est pas en ligne, ou la page est une page autonome (les scènes demandent la coquille commune).
- Une scène marquée « (erreur) » : passe la souris sur son bouton, la bulle donne la ligne en cause (le plus souvent un `id` mal écrit).
- Les projecteurs du groupe ne réagissent pas : le serveur est trop ancien, remets en service le `presence_server.py` de `dist\`.
- La musique ne démarre pas : la liste `audio/playlist.json` n'a pas de durées, refais l'étape 1.

**Pour aller plus loin** : un écran vidéo (5.4), une radio (5.3), un live (5.2), ou les mêmes commandes tapées dans une console (partie 7).

---

## Ce que permet le mode DJ

Le mode DJ pilote, **pour tous les visiteurs en même temps**, le son, l'image et la lumière d'une région. Tout passe par le serveur de présence, qui donne à chacun la même horloge : deux visiteurs qui arrivent à des moments différents entendent et voient la même chose au même endroit (à 1,2 s près, la page se recale chaque seconde).

### Le son

| Possibilité | Ce que ça donne | Le DJ |
| --- | --- | --- |
| **Musique de zone** | une liste de fichiers son jouée en boucle à portée d'une zone ; chaque visiteur la joue de son côté | rien à piloter |
| **Attente commune** | la même liste, mais **jouée au même endroit pour tous** ; elle démarre au premier visiteur, ou seulement quand le DJ la lance | lance / arrête |
| **Live du DJ** | un morceau ou une liste (un dossier, ou **un fichier distant à adresse fixe** que le créateur remplace) qui **passe devant** l'attente, la radio, les écrans vidéo et les autres musiques de sa zone ; une seule fois, puis l'attente reprend là où l'horloge la met | lance, pause, reprend, arrête |
| **Enchaînement automatique** | la régie joue à la suite, sans clic, les fichiers d'un dossier du PC du créateur, comme un live | lance depuis la console |
| **Radios** | les flux des zones radio | **coupe / remet** la radio pour tous |
| **Voix** | le DJ coupe les micros du public ; quand il parle en mode orateur, la musique descend à 30 % | coupe / rend les micros |

### L'image

| Possibilité | Ce que ça donne | Le DJ |
| --- | --- | --- |
| **Écran vidéo** | un fichier vidéo ou une liste (dossier), joué sur un écran de la région, avec ou sans son ; chaque visiteur le voit de son côté | rien à piloter |
| **Écran commun** | la même liste, **même image au même endroit pour tous**, qui enchaîne ses vidéos toute seule ; elle démarre au premier visiteur, ou seulement quand le DJ la lance | lance / arrête |

### La lumière

| Possibilité | Ce que ça donne | Le DJ |
| --- | --- | --- |
| **Projecteurs** | fixes ou balayants (le balayage suit l'horloge commune : tous les visiteurs voient le même mouvement) | éteint / allume, change la couleur, la force et le mouvement, seul ou par groupe |

### La danse

| Possibilité | Ce que ça donne | Le DJ |
| --- | --- | --- |
| **Orbe de danse** | une orbe posée dans la région ; un clic dessus fait danser le visiteur, et tous ses danseurs font le même mouvement | pose, déplace, retire, choisit la danse |

### Les commandes : trois façons de les donner

- **La fenêtre DJ de la page** (parties 2 et 3), à la souris, en direct.
- **Les scènes** (3.7) : un bouton de la fenêtre DJ qui joue seul une suite de commandes, écrite à l'avance dans un fichier.
- **La régie** (partie 7) : les mêmes ordres tapés dans une console ou lus dans un **scénario** (une suite de commandes avec des temps d'attente), pour préparer un spectacle à l'avance.

### Ce qu'il ne fait pas

- **Pas de choix de piste** dans une liste commune : elle suit l'horloge, il n'y a ni piste suivante ni retour (les boutons ⏮ ⏭ sont cachés, et un clic sur un écran commun ne le met pas en pause).
- **Pas de live vidéo** : un écran commun se lance et s'arrête, il ne reçoit pas de fichier au vol (le live à adresse fixe ne concerne que le son).
- **Pas de réglage de volume par le DJ** : le volume est celui de chaque visiteur (réglages de la page), avec le son plus faible quand on s'éloigne.
- **Radio, musique et vidéo ne parlent jamais ensemble** chez un visiteur : la source la plus proche en mètres parle (`MANUEL.md` § 5.22). Seul le live passe devant les autres dans sa zone. Un visiteur qui a décoché « Musique des zones » n'entend pas le live.
- **Il faut le serveur de présence** : sans lui, une attente ou un écran « commun » `"first"` joue comme une zone ordinaire, et une attente ou un écran `"dj"` reste silencieux.
- Rien n'est mémorisé après un redémarrage du serveur (lumières, radios et listes reviennent à leur état de départ).

La voix du DJ elle-même (le micro) se fait à part, dans la fenêtre **Voix** (mode orateur).

---

## 1. Ce qu'il faut savoir avant de commencer (DJ)

- **La clé du salon est l'affaire du créateur, pas du DJ.** C'est le créateur qui la saisit (une fois, dans la fenêtre **Voix**) et qui **nomme** le DJ. Un DJ nommé commande tout **sans clé** : ne la lui donne pas, il n'en a pas besoin.
- **Il faut le serveur de présence** : les ordres du DJ passent par lui. Sans connexion, les boutons répondent « Pas de connexion au serveur de présence ».
- **Tout ce que tu fais est vu par tous les visiteurs du salon** : une lumière éteinte l'est pour tout le monde, une vidéo lancée démarre au même endroit chez tous.
- Les réglages restent **en mémoire du serveur** tant qu'il tourne : si le serveur redémarre, les projecteurs se rallument avec les réglages du créateur, les radios reviennent, les listes s'arrêtent.

## 2. Ouvrir la fenêtre DJ

Dans la barre de la page, le bouton **DJ** ouvre la **fenêtre DJ**. Il n'apparaît que pour le créateur (clé mémorisée) et pour le DJ nommé. Les mêmes commandes sont aussi dans la fenêtre **Voix**, section « DJ » (repliable).

En haut :

| Ce que tu vois | Pour qui | Ce que ça fait |
| --- | --- | --- |
| « Pas de DJ », « DJ : NOM » ou « DJ : moi » | tous | qui est DJ en ce moment |
| **Moi DJ** | créateur seulement | tu deviens DJ toi-même |
| **Désigner DJ** (à côté d'un visiteur) | créateur seulement | tu nommes ce visiteur DJ |
| **Fin DJ** | créateur, et le DJ nommé pour lui-même | plus de DJ |
| champ de la clé du salon | créateur seulement | à renseigner une fois |

Le DJ nommé ne voit donc ni le champ de clé, ni « Moi DJ », ni « Désigner DJ » : seulement « Fin DJ » et les commandes ci-dessous. La fenêtre prend la hauteur de son contenu.

**Rien à commander dans la région ?** (1.17.25) En bas de la fenêtre, le créateur a **Ajouter pour le DJ** : **+ Projecteur**, **+ Musique**, **+ Radio**, **+ Écran vidéo**.

1. Place-toi devant l'endroit, puis clique. La zone arrive devant toi et sa fiche s'ouvre : nom, couleur, dossier des sons, adresse du flux…
2. Ajuste sa place avec les flèches.
3. **Enregistrer**, puis choisis le dossier de la région. **Fermer** ramène à la fenêtre DJ.
4. Les visiteurs voient la zone en rechargeant la page (F5).

La musique et l'écran sont posés pour attendre le DJ (`"sync": "dj"`). Il leur faut un `playlist.json` avec les durées (6).

## 3. Les commandes du DJ

Chaque commande se trouve **sur la ligne de la zone qu'elle commande**, bouton en fin de ligne. Une section (projecteurs, radios, attentes et lives, écrans vidéo) n'apparaît que si la région contient au moins une zone de ce genre ; sans zone musique en live ou en attente du DJ, la partie Playlists se réduit à un message.

### 3.1 Projecteurs

Une ligne par projecteur : « NOM : projecteur allumé » avec **⏻ Éteindre** / **💡 Allumer**. Le bouton bascule. Un projecteur qui balaie (voir 5.5) garde son balayage sur l'horloge commune : éteint puis rallumé, il rejoint le mouvement des autres sans repartir du début.

**Groupes** : des projecteurs qui ont la même clé `group` (5.5) sont réunis sur **une ligne** : « Groupe plateau : 2 / 2 allumés », avec **⏻ Tout éteindre** (tant qu'un projecteur du groupe est allumé) ou **💡 Tout allumer**, et un triangle ▸ qui déplie les projecteurs du groupe un par un. Les projecteurs sans groupe gardent leur ligne.

**Couleur, force et mouvement** (1.17.23) : le bouton **Régler**, sur la ligne d'un projecteur ou d'un groupe, ouvre une petite fenêtre. Tout le monde voit le résultat aussitôt.

- **Couleur** : un clic sur une teinte (rouge, bleu, violet…), ou sur la **palette** (1.17.26) : la teinte de gauche à droite, claire en haut, sombre en bas. Le nom de la couleur et son code sont écrits dessous.
- **Force** : le curseur ; 100 % est la force normale.
- **Balayage** : **▶ Lancer le balayage** met la lumière en mouvement, **■ Arrêter le balayage** la laisse où elle est, le curseur règle la vitesse. Sans trajet préparé par le créateur (5.5), elle tourne autour du point visé.
- **Réglages du créateur** : tout revient comme avant.

Un point (**Régler ●**) signale un projecteur changé. Rien n'est gardé : quand la région se vide, les lumières reprennent les réglages du créateur. Il faut un serveur de présence en 1.17.23 ou plus.

### 3.2 Radios

Une ligne par zone radio : « NOM : radio joue » avec **⏹ Couper la radio** / **▶ Remettre la radio**. Le bouton bascule. Il coupe la radio **pour tous les visiteurs**, sans toucher au flux lui-même.

### 3.3 Playlists : l'attente et le live

Deux sortes de lignes, selon la zone musique :

**L'attente** (zone avec `"sync": "dj"`) : sous le nom de la zone, une ligne « Attente : en cours / arrêtée » avec un seul bouton, **▶ Lancer l'attente** ou **⏹ Arrêter l'attente** selon l'état (1.17.35). L'attente est la liste de fond : elle tourne en boucle, au même endroit pour tous. Avant ton « Lancer », la zone est silencieuse (« en attente du DJ »).

**Le live** (zone avec une clé `live`) : sous le nom de la zone, une ligne « Live : arrêté / en cours / en pause » avec :

- **▶ Lancer** : démarre le live pour tous les visiteurs de la zone. Il **passe devant** l'attente, la radio, les écrans vidéo et les autres musiques **de sa zone** ; même chez qui écoutait la radio (1.17.36) ; hors de la zone, rien ne change ;
- **⏸ Pause** / **⏵ Reprendre** : gèle la position pour tous (tu peux parler) puis repart là où elle s'était arrêtée ;
- **⏹ Arrêter** : le live s'éteint, l'attente reprend **là où l'horloge la met**, comme si rien ne l'avait interrompue ;
- un champ **Fichier distant** (si la zone le permet) : l'adresse `https://…` d'un fichier son ; il remplace le dossier du live. Voir 5.2 pour le fonctionnement « à adresse fixe ».

Le live se joue **une seule fois**, puis s'éteint seul à la fin de sa liste. Si les durées manquent dans `playlist.json`, un message te prévient : le live ne sera pas joué chez les visiteurs (une liste sans durées ne peut pas être commune).

### 3.4 Écrans vidéo

Pour un écran vidéo `"sync": "dj"` : sous le nom de la zone, une ligne « Vidéo : en cours / arrêtée » avec un seul bouton, **▶ Lancer la vidéo** ou **⏹ Arrêter la vidéo**. Tous les visiteurs voient la même image au même endroit de la liste, et la liste enchaîne ses vidéos toute seule. Un écran commun n'a ni pause ni piste suivante au clic : c'est le DJ qui décide.

### 3.5 Micros du public

**Couper les micros du public** : une case de la fenêtre DJ, visible seulement pour le DJ nommé. Le créateur la trouve aussi, en bouton **Couper les micros du public** / **Remettre les micros du public**, dans la fenêtre **Voix**, section « DJ ». Il faut un orateur ou un DJ dans le salon : sinon le muet ne tiendrait pas, et le message le dit. Quand tu parles en mode orateur, la musique descend à 30 %.

### 3.6 Quand ça ne marche pas

| Message | Cause |
| --- | --- |
| « Pas de connexion au serveur de présence » | la page n'est pas (ou plus) connectée au serveur |
| « Clé du salon refusée » (créateur) | mauvaise clé ; la clé est celle du journal des visites du salon |
| « Trop d'essais de clé : attends une minute » | trop de clés fausses de suite |
| « Aucun live en cours pour cette zone » | Pause / Reprendre / Arrêter sans live |

### 3.7 Scènes : un bouton, plusieurs commandes

Si la région a un fichier `NOM.scenes.json` (5.6), la fenêtre DJ montre une section **Scènes** : un bouton **▶ Jouer** par scène. La scène envoie ses commandes l'une après l'autre, comme si tu cliquais toi-même. Pendant qu'elle joue, sa ligne dit « 2 Spectacle : ligne 3 / 4 », son bouton devient **■ Arrêter** (la suite n'est pas jouée) et les autres boutons sont désactivés. **Fermer la page arrête la scène.** Une commande qui ne peut pas partir (plus de connexion, par exemple) arrête la scène et le dit.

**Laisser les visiteurs essayer** (1.17.35) : `"djDemo": true` dans `NOM.config.json`, et `--dj-demo SALON` au lancement de `presence_server.py`. Un visiteur à la fois prend la fenêtre DJ, et tous voient ses effets. C'est le réglage de la salle de concert (`salle-concert.zip` et la démo). Sans serveur de présence, chacun essaie pour lui seul. Une scène qui coupe la radio (`radio ZONE off`) doit être suivie, à la fin du spectacle, d'une scène qui la remet (`radio ZONE on`).

Une scène mal écrite est marquée « (erreur) » et désactivée ; la bulle de son bouton donne la ligne en cause. Le fichier est relu à chaque ouverture de la fenêtre DJ (pas pendant une scène) : pour corriger une scène, recopie le fichier en ligne, puis ferme et rouvre la fenêtre.

### 3.8 Orbe de danse

1. En promenade, à l'endroit voulu, clique **Orbe de danse** dans la fenêtre DJ. L'orbe arrive devant toi.
2. Place-la avec les flèches, puis **U** pour la poser.
3. **Choisir la danse** : clic long sur l'orbe. Il y a dix danses ; en changer change celle de tous les danseurs.
4. Les visiteurs cliquent sur l'orbe pour danser ; un pas, ou un autre clic, les arrête.
5. **Retirer l'orbe de danse**, au même endroit de la fenêtre, l'efface pour tous.

Le DJ nommé peut la poser même si les objets de la région ne sont pas modifiables. L'orbe disparaît quand la région se vide, sauf si le créateur coche **Garder** dans **Modifiés**. Il faut un serveur de présence 1.16.79 ou plus récent, et le dossier `avatars` à côté de la page.

---

## 4. Aide-mémoire du créateur : la clé, les rôles, le serveur

- **La clé du salon** s'obtient **une seule fois** dans la console du serveur : `visits-key SALON` (SALON est la valeur `room` de la configuration de la page). À garder pour toi.
- Tu la saisis dans la fenêtre **Voix** (le navigateur la retient). Elle n'est jamais écrite dans le journal du serveur.
- **Nommer un DJ** : fenêtre DJ, **Désigner DJ** à côté du visiteur. Pour reprendre la main : **Fin DJ**.
- **Trop de clés fausses** bloque l'adresse une minute.
- La page, les zones et le serveur de présence doivent parler du **même salon** (`room`).
- Les réglages du DJ (lumières éteintes, radios coupées, listes lancées) sont **par salon** et **en mémoire** : 64 au plus pour les projecteurs éteints, 64 pour les radios coupées, 64 pour les listes (attentes, lives et écrans vidéo communs ensemble).

## 5. Aide-mémoire du créateur : les syntaxes de zones

Les zones d'une région sont dans `NOM.zones.json`, une liste `[ ... ]` ; chaque zone s'écrit entre accolades. On les pose et on les exporte avec le viewer (`glb-viewer.html`) ; ce qui suit sert à les lire ou à les écrire à la main. Les clés absentes prennent leur valeur par défaut. Plus de détails : `REFERENCE_JSON.md`.

### 5.1 Musique : un dossier, chacun de son côté

```json
{
 "id": "ambiance",
 "label": "Musique d'ambiance",
 "x": 50, "y": 22, "z": -45,
 "radius": 20,
 "music": "audio"
}
```

`music` est le **nom du sous-dossier** (à côté du `.glb`) qui contient les sons **et** `playlist.json` (voir 6). Sans `sync`, chaque visiteur joue la liste **de son côté**.

### 5.2 Musique commune : attente et live

L'attente démarre au **premier visiteur** (`"sync": true` ou `"first"`), puis tourne en boucle même sans visiteur :

```json
{ "id": "scene", "label": "Scène", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": true }
```

L'attente ne démarre qu'à la **demande du DJ** (`"sync": "dj"`) :

```json
{ "id": "scene", "label": "Scène", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": "dj" }
```

**Live** : la clé `live` a trois formes. Elle rend la zone commune (`sync` vaut alors `true` s'il manque).

| Forme | Ce que ça veut dire |
| --- | --- |
| `"live": "dj"` | un second **dossier** (`dj`) avec ses sons et son `playlist.json` |
| `"live": "https://MON-SITE/live/dj.mp3"` | **un fichier à adresse fixe** : pour changer de morceau, tu le **remplaces sous le même nom**, puis le DJ clique **Lancer** |
| `"live": true` | ni dossier ni adresse : le DJ tape l'adresse du fichier à chaque lancement |

Exemple complet : attente à la demande du DJ, et live en dossier :

```json
{ "id": "scene", "label": "Scène", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": "dj", "live": "dj" }
```

Obligations : un **serveur de présence** joignable, et **des durées** dans chaque `playlist.json` (sinon la zone joue comme avant, chacun de son côté, avec un message dans la ligne « Musique »). Pour un live par fichier distant, le fichier doit être servi en `https` si la page l'est.

Liste écrite directement dans la zone (sans `playlist.json`) :

```json
{ "id": "cafe", "label": "Café", "x": 52, "y": 22, "z": -45, "radius": 15,
  "music": "", "tracks": ["01-intro.mp3", "https://ADRESSE/son.mp3"] }
```

Les noms sont relatifs à la région, ou des adresses `http(s)://` (500 au plus). Une liste écrite ainsi n'a pas de durées : elle ne peut pas être commune.

Pochette et lien facultatifs : `"poster": "audio/cover.jpg"`, `"posterLink": "https://ADRESSE/album"`.

### 5.3 Radio : des flux

```json
{ "id": "console", "label": "Console DJ", "x": 0, "y": 15, "z": 8, "radius": 25,
  "radio": [
    ["Jazz", "https://ADRESSE/jazz"],
    ["Rock", "https://ADRESSE/rock", {"gain": 0.6}]
  ] }
```

Le nom d'abord, l'adresse du flux ensuite ; un troisième élément facultatif donne `poster`, `link`, `frame`, `gain` (volume du flux) et `desc`. Le DJ peut **couper / remettre** cette radio pour tous (3.2). Le « DJ en direct » branché sur un flux d'un serveur de diffusion relève du serveur (option `--live`, `MANUEL.md` § 10.29) : ce n'est pas ce tutoriel.

### 5.4 Écrans vidéo

Un fichier, avec du son :

```json
{ "id": "ecran-clip", "label": "Bienvenue", "x": 20, "y": 24, "z": -40, "yaw": 3.14,
  "video": "clip.mp4", "sound": true, "w": 4 }
```

Une liste (dossier avec `playlist.json`) :

```json
{ "id": "ecran-liste", "label": "Vidéos de la région", "x": 25, "y": 24, "z": -40, "yaw": 3.14,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 3.2 }
```

**Écran commun** (1.15.44) : on ajoute `sync`, comme pour une musique.

| Valeur | Effet |
| --- | --- |
| absent | chaque visiteur voit sa propre lecture |
| `true` ou `"first"` | la liste démarre au premier visiteur à portée, tourne en boucle, même position pour tous |
| `"dj"` | rien ne joue avant le **Lancer la vidéo** du DJ ; **Arrêter la vidéo** l'arrête chez tous |

```json
{ "id": "ecran-dj", "label": "Écran de la scène", "x": 0, "y": 18, "z": -12, "yaw": 0,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 6, "sync": "dj" }
```

Obligations : serveur de présence, et **durées** connues. Pour une liste de plusieurs vidéos, elles viennent de `playlist.json` (fabriqué avec `--video-list`, voir 6) ; pour **une seule** vidéo (`"video": "clip.mp4"`), la page prend la durée du fichier. Sans horloge (hors ligne), un écran `"first"` joue comme un écran ordinaire, un écran `"dj"` reste arrêté.

### 5.5 Projecteurs

**Dans la page** (1.17.11 à 1.17.19), sans toucher au fichier. Il faut être le créateur, sur un ordinateur, en promenade :

1. **Menu**, **Zones**. Dans la liste **Ajouter une zone…**, choisis le projecteur ; ou clique sur l'étiquette d'un projecteur qui existe.
2. Les flèches le déplacent. **Déplacer le point visé** : elles déplacent alors l'endroit éclairé.
3. **Réglages** : couleur, intensité, portée, angle, groupe.
4. **Pour qu'il balaie** : regarde le sol ou un mur (une croix marque le centre de l'écran), puis **Ajouter un point au balayage**. Regarde ailleurs, recommence. Un clic sur le numéro d'un point le choisit, pour le déplacer ou le supprimer. Vitesse, aller-retour ou boucle : dans **Réglages**.
5. **Enregistrer**, puis choisis le dossier de la région. Avec Edge ou Chrome, `NOM.zones.json` y est écrit et l'ancien gardé ; ailleurs, le fichier est téléchargé. Copie-le ensuite sur ton site, s'il est chez un hébergeur.

**Huit projecteurs éclairent à la fois** chez chaque visiteur (1.17.27 ; quatre avant) : les plus proches de lui. Le nombre se change dans **Réglages**, **Projecteurs ensemble** (16 au plus), et pour toute la région avec la clé `maxSpots` de `NOM.config.json`. En rendu léger : quatre, et seulement si le visiteur recoche **Lumières**. La fenêtre DJ prévient quand plus de projecteurs sont allumés que votre page n'en montre.

**Les faisceaux se voient dans l'air** (1.17.30), surtout la nuit : impose la nuit (3.1) ou ouvre la région de nuit. Plus le projecteur est fort et son angle étroit (8 à 12 degrés), plus le faisceau est net. Chaque visiteur peut doser l'effet : **Réglages**, **Faisceaux des projecteurs**.

Créateur : tout se règle dans **Menu**, **Objets**, **Zones** (1.17.31). Sans zone choisie, **Lumières…** : nuit, éclairage de base, faisceaux, nombre de projecteurs. Un projecteur choisi, **Réglages** : **Faisceau visible**. Un mur arrête la lumière et le faisceau : un projecteur se pose devant le mur ou sous le plafond, pas dedans.

**Dans le fichier.** Fixe, pointé sur un point :

```json
{ "id": "projo1", "label": "Projecteur de la scène",
  "x": 1.8, "y": 14, "z": -8, "light": true,
  "color": "#ffd9a0", "intensity": 3, "range": 25, "angle": 30,
  "aim": [1.8, 9, -11.65] }
```

Qui balaie entre deux points (la source ne bouge pas) :

```json
{ "id": "projo2", "x": 1.8, "y": 14, "z": -8, "light": true, "intensity": 3,
  "sweep": [[-5, 9, -11], [8, 9, -11]], "speed": 1.5, "loop": "pingpong" }
```

Les projecteurs sont allumés par défaut. Le DJ les éteint et les rallume (3.1).

**Groupe** : la clé `group` (minuscules, chiffres, `-` et `_`, 40 caractères au plus) réunit des projecteurs : le DJ les allume ou les éteint d'un clic (3.1), et la régie et les scènes les nomment `@GROUPE` (7.2). Dans la page : **Réglages** du projecteur ; dans le viewer : champ « Groupe » de sa fiche.

```json
{ "id": "projo3", "x": 5, "y": 14, "z": -8, "light": true, "group": "plateau" }
```

Un ordre de groupe vise 64 projecteurs au plus. Il faut un serveur de présence en 1.15.70 ou plus : un serveur plus ancien ignore l'ordre sans rien dire.

### 5.6 Scènes du DJ (`NOM.scenes.json`)

**Dans la page** (1.17.19), pour les scènes de lumières. Il faut être le créateur, en promenade :

1. **Menu**, **Zones**, puis **Scènes du DJ…** (aucune zone ne doit être choisie).
2. Coche les projecteurs à allumer, décoche les autres. **Toi seul vois le changement** : tu peux préparer une scène pendant que des visiteurs sont là.
3. Donne un nom, **Enregistrer comme scène**. Recommence pour chaque ambiance.
   **Avec couleur, force et balayage** (1.17.26) : case cochée, la scène garde aussi les réglages faits avec **Régler** (3.1). Elle est cochée d'elle-même s'il y en a en cours. Règle d'abord tes lumières dans la fenêtre DJ, puis ouvre **Scènes du DJ…**.
4. La liste permet de revoir une scène (**Voir**), de la renommer, de la monter ou de la supprimer. L'ordre de la liste est celui des boutons du DJ.
5. **Enregistrer**, dans le pavé : `NOM.scenes.json` est écrit dans le dossier de la région, l'ancien est gardé en `NOM.scenes.bak.json`.

- Un projecteur réglé par une scène le reste après elle : la scène suivante doit dire ce qu'elle veut, ou rendre les réglages du créateur (`reset`, ci-dessous). Avec la case cochée, c'est fait pour chaque projecteur allumé.
- Huit projecteurs éclairent à la fois (5.5) : une scène qui en allume douze n'en montre que huit.
- Une scène qui contient aussi de la musique ou des attentes, écrites à la main, n'est jamais modifiée par ce bouton.
- « Le dossier n'a pas les mêmes scènes que cette page » : le fichier de ton PC et celui du site sont différents. Mets le même des deux côtés, puis recharge la page.

**Dans le fichier**, pour la musique et les attentes. Fichier facultatif, **à côté de `NOM.zones.json`**, pour la page avec coquille commune. C'est une liste de scènes : un `name` (40 caractères au plus) et `do`, la liste de ses commandes, une par ligne de texte.

```json
[
 { "name": "1 Intro", "do": ["light @plateau off", "light projo-face off"] }
]
```

- Les commandes sont celles de la régie (7.2) : `light ZONE`, `light Z1,Z2` ou `light @GROUPE` avec `on` / `off`, `radio ZONE on|off`, `perm ZONE start|stop` (aussi `attente`, `video`, `lancer`, `arreter`), `live ZONE pause|resume|stop`, `mute on|off` et `wait SECONDES` (de 0 à 86 400). Un `#` commence un commentaire.
- **Couleur, force, balayage** (1.17.26) : `light @plateau color red strength 200 sweep on speed 3`, avec un seul réglage ou plusieurs ; `light @plateau reset` rend ceux du créateur. Les mots sont au 7.2.
- 32 scènes au plus, 200 commandes par scène.
- Les zones sont vérifiées contre celles de la page : `light` vise un projecteur, `radio` une radio, `perm` une musique ou un écran vidéo en `"sync": "dj"`, `live` une musique qui a un live. Sinon la scène est marquée « (erreur) ».
- Le fichier n'est lu que quand le DJ ouvre sa fenêtre : un visiteur ne le demande jamais. Un fichier absent ou illisible donne simplement « aucune scène ».

## 6. Aide-mémoire du créateur : fabriquer les listes avec les scripts

La page ne peut pas lister un dossier hébergé : elle lit un fichier **`playlist.json`** posé dans le dossier. Les scripts l'écrivent à ta place. On les lance depuis le dossier `dist` des outils :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --audio-list "CHEMIN\NOM\audio"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --video-list "CHEMIN\NOM\videos"
```

(`CHEMIN\NOM` est le dossier de la région.)

| Option | Effet |
| --- | --- |
| `--audio-list DOSSIER` | liste les **sons** du dossier (pas des sous-dossiers) : mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm |
| `--video-list DOSSIER` | liste les **vidéos** : mp4, webm, m4v, ogv |
| `--image-list DOSSIER` | liste les images d'un diaporama (`diaporama.json`) |
| `--dry-run` | montre la liste sans rien écrire |
| `--no-durations` | n'écrit pas les durées |

Ce qui est écrit :

```json
{
  "tracks": ["1-attente.mp3", "2-suite.mp3", "10-fin.mp3"],
  "durations": [182.4, 240.0, 95.7]
}
```

- **Ordre** : alphabétique sans tenir compte des majuscules, **nombres comparés comme des nombres** (`2-b` avant `10-c`). Pour imposer un ordre, numérote les fichiers (`01-…`, `02-…`).
- **Durées** (secondes, même ordre) lues dans les fichiers sans outil externe : wav, flac, ogg / oga / opus, mp3, m4a, mp4 / m4v, webm. `null` pour un fichier illisible (aac brut, weba, ogv) ; si aucun n'est lisible, la clé manque. Un message liste les fichiers sans durée.
- **Sans durées, une liste ne peut pas être commune** (attente, live, écran vidéo à plusieurs vidéos) : il faut qu'elles soient toutes connues.
- **À refaire à chaque changement** : ajouter, retirer ou renommer un fichier, puis recopier le dossier en ligne. La page relit la liste à chaque entrée dans la zone.
- **Il faut une liste par dossier** : `audio` (l'attente) **et** `dj` (le live) sont deux dossiers, donc deux commandes.
- **Variante sans ligne de commande** : dans le viewer, le bouton « Mettre à jour la liste (playlist.json) » de la fiche de la zone (musique et vidéo) écrit la liste, garde les durées déjà écrites pour les fichiers qui restent et mesure celles des fichiers nouveaux avec le navigateur (1.15.48). Si le navigateur ne sait pas lire un fichier, il reste sans durée : relance alors la commande.

## 7. Aide-mémoire du créateur : la régie (`tools/regie.py`)

La régie est un petit programme qui parle au serveur de présence **à la place de la page**, avec la clé du salon. Prérequis : `pip install websockets`, et `glb2html.py` à côté (ou dans `../dist`) pour lire les durées. La clé est demandée sans s'afficher (ou variable `WEB3D_KEY`) ; elle n'est jamais écrite.

### 7.1 Enchaîner les morceaux d'un dossier de ton PC (live)

Pour un live fait de plusieurs fichiers : la zone est en `"live": true`.

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zone scene --dir "C:\Musique\live" --publish "C:\Sites\region\live" --url-base https://MON-SITE/region/live
```

Elle copie chaque morceau dans le dossier du site (sous un nom qui alterne `dj-a` / `dj-b`), lance le live, attend la fin (moins `--overlap` secondes, 1 par défaut) et passe au suivant. Options : `--loop` (recommence), `--from N` (commence au morceau N), `--remplacer` (remplace le live du DJ au lieu de le mettre de côté), `--dry-run` (montre sans copier ni se connecter). **Ctrl+C** arrête. Si le DJ avait lancé sa liste, elle revient **en pause** à la fin : il clique **Reprendre**.

### 7.2 Les commandes de la fenêtre DJ (1.15.45)

Les mêmes ordres que la fenêtre DJ, sans dossier de morceaux ni `--zone` (la zone est dans chaque commande). Une commande par ligne :

| Commande | Effet |
| --- | --- |
| `light ZONE on` / `off` | projecteur allumé / éteint (aussi `allumer`, `eteindre`) ; `ZONE` peut être une liste `Z1,Z2` ou un groupe `@GROUPE` (voir plus bas) |
| `light ZONE color red` … | règle un projecteur : couleur, force, balayage, vitesse (1.17.26, voir plus bas) |
| `light ZONE reset` | rend les réglages du créateur |
| `radio ZONE on` / `off` | radio remise / coupée (aussi `remettre`, `couper`) |
| `perm ZONE start` / `stop` | attente d'une zone musique ou **écran vidéo commun** (aussi `attente`, `video`, `lancer`, `arreter`) |
| `live ZONE pause` / `resume` / `stop` | live en cours (aussi `reprendre`, `arreter`) |
| `mute on` / `off` | micros du public coupés / rendus (il faut un orateur ou un DJ dans le salon) |
| `night on` / `off`, `day on` / `off` | nuit ou jour pour tous / choix rendu à chacun (`day` : 1.17.34) |
| `wait SECONDES` | attend |

Trois façons de les envoyer :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --cmd "light projo1 off" --cmd "perm ecran-dj start"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --scenario spectacle.txt
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --interactif
```

Un **scénario** est un fichier texte, une commande par ligne, `#` pour un commentaire :

```text
# ouverture : lumières éteintes, vidéo de la scène
light projo1 off
light projo2 off
perm ecran-dj start
wait 30
# la musique d'attente prend le relais
perm scene start
light projo1 on
light projo2 on
```

- Tout est **vérifié avant la première commande** : une ligne fausse donne le code 2 et son numéro, rien n'est envoyé. `--dry-run` fait cette vérification seule.
- Un scénario **s'arrête à la première erreur** (code 1, ligne indiquée). En `--interactif`, l'erreur s'affiche et on continue ; `help` rappelle les commandes, `quit` sort.
- Les commandes et l'enchaînement de morceaux sont **deux modes séparés** : on ne mélange pas `--cmd` avec `--dir`.
- La régie se connecte comme **spectateur** (pas d'avatar dans le salon). Pour `mute`, le serveur de présence doit être en 1.15.45 ou plus.

**Plusieurs projecteurs d'un coup** (1.15.71) : `light @plateau off` (le groupe `plateau`) ou `light projo1,projo2 off` (une liste, sans espace, 64 projecteurs au plus). Pour un groupe, la régie lit les zones du site : ajoute `--zones` avec le fichier `NOM.zones.json` (ou son adresse `https://…`).

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zones "CHEMIN\NOM.zones.json" --cmd "light @plateau off"
```

Un groupe inconnu est refusé avant toute connexion ; `--dry-run` montre les projecteurs de chaque groupe. Il faut un serveur de présence en 1.15.70 ou plus. Les mêmes commandes servent aux scènes du DJ (5.6).

**Couleur, force et balayage** (1.17.26) : après `light` et la cible (zone, liste ou groupe), un ou plusieurs réglages à la suite. Ce qui n'est pas dit ne change pas.

| Réglage | Valeur |
|---|---|
| `color` | `white`, `warm` (blanc chaud), `orange`, `red`, `green`, `blue`, `purple`, `pink`, ou un code comme `ff8800` ; aussi en français : `blanc`, `chaud`, `rouge`, `vert`, `bleu`, `violet`, `rose` |
| `strength` | la force en %, de 5 à 2000 ; 100 est la force normale |
| `sweep` | `on` lance le balayage, `off` l'arrête sur place, `reset` rend le mouvement du créateur sans toucher à la couleur |
| `speed` | la vitesse du balayage, de 0.05 à 50 m/s (avec un point) |

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zones "CHEMIN\NOM.zones.json" --cmd "light @plateau color red strength 200 sweep on speed 3"
```

`sweep` et `speed` demandent `--zones` : la régie y lit le trajet, pour que la lumière ne saute pas. Il faut un serveur de présence en 1.17.23 ou plus ; 1.17.26 pour `sweep reset`.

### 7.3 La régie dans une fenêtre (1.17.10)

Les mêmes ordres, avec des boutons :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie_gui.py
```

1. **Choisir le dossier de la région** (celui où est `NOM.config.json`) : le serveur, le salon et les zones sont lus dans ses fichiers.
2. **Saisir la clé du salon**, puis **Se connecter**. La clé n'est jamais enregistrée ; elle est à saisir à chaque fois.
3. **Lumières et sons** : une ligne par zone, avec son état. Ce que fait le DJ dans la page s'y voit aussi. **Régler…** (1.17.26), sur un projecteur ou un groupe : couleur, force, balayage, comme dans la page.
4. **Morceaux** : choisir la zone musique (clé `live`), le dossier des morceaux et l'adresse web de la région, puis **Lancer**. Un double-clic passe à un morceau de la liste ; **Pause**, **Suivant**, **Arrêter**, **En boucle**. Les morceaux sont copiés dans le sous-dossier `regie` de la région : ce dossier doit être celui que le site montre, pas une copie de travail.
5. **Scénario** : une scène de `NOM.scenes.json`, un fichier de commandes (7.2), ou des lignes tapées dans la fenêtre. **Vérifier** le contrôle sans rien envoyer.

- Fermer la fenêtre arrête les morceaux ; le live du DJ mis de côté revient en pause.
- **Couper** les micros demande un orateur ou un DJ dans le salon.
- Pas de jingles ni de micro dans cette fenêtre : la voix du DJ se fait dans la page.

## 8. Liste de contrôle avant un spectacle (créateur)

1. Le serveur de présence tourne ; la page s'y connecte (la fenêtre Voix ou l'état de la page le montre).
2. Les zones sont dans `NOM.zones.json` **en ligne** et la page les relit (F5 ou Ctrl+F5).
3. Chaque dossier de sons et de vidéos est en ligne **avec son `playlist.json` à jour** (listes refaites après le dernier changement, durées présentes).
4. Un fichier distant de live est servi en `https` si la page l'est, et son nom est celui de la zone.
5. Le DJ est nommé (fenêtre DJ, **Désigner DJ**), et la clé du salon **n'a pas été donnée** au DJ.
6. Essai à deux navigateurs : un lancer / arrêter de chaque zone, et un projecteur éteint puis rallumé, vus des deux côtés.
7. Rien ne joue ? La ligne « Musique » du bloc État (touche I) dit pourquoi : liste introuvable, durées manquantes, premier clic nécessaire. Voir `MANUEL.md` § 5.20, « Ça ne joue pas ? ».

---

*Références : `MANUEL.md` § 5.20 (musique, playlist commune, live, régie), § 5.21 (écrans vidéo), § 7.67 (voix, orateur), § 10.28 (serveur de présence) ; `REFERENCE_JSON.md` (toutes les clés de zone) ; `PROCEDURES_SIMPLES.md` § 15 (faire un live en trois étapes).*
