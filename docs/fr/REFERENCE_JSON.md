# Référence des fichiers JSON (v43)

Ce document décrit **chaque fichier JSON du projet, champ par champ**, comme le font `opensim.sample.ini` et `robust.sample.ini` pour OpenSim. Il était le chapitre 11 du manuel (`MANUEL.md`) ; **la numérotation 11.1 à 11.12 est conservée**, pour que les renvois « § 11.x » écrits ailleurs restent valables. Les renvois « § N » dont N n'est pas 11 visent `MANUEL.md`.

Un fichier JSON n'accepte pas de commentaires. Les explications sont donc ici, et les exemples sont à part, dans le dossier `docs/samples/` : ce sont de **vrais fichiers, complets et valides**. Pour s'en servir, on copie l'exemple, on le renomme et on change les valeurs. Le test `tests/samples.py` vérifie que chaque exemple est accepté par le vrai code qui lit ce fichier : la page, le viewer, les outils et le serveur de présence. Les exemples restent donc justes quand le code change.

## 11.1 Les fichiers et leurs exemples

| Fichier réel                                           | Exemple dans `docs/samples/`       | Écrit par                                    | Lu par                                               |
| ------------------------------------------------------ | ---------------------------------- | -------------------------------------------- | ---------------------------------------------------- |
| `NOM.config.json`                                      | `region.config.sample.json`        | `glb2html.py`                                | la page                                              |
| `NOM.zones.json`                                       | `region.zones.sample.json`         | le viewer, `glb2html.py --zones`, à la main  | la page, le viewer, `glb2html.py --zones`            |
| `default.json`                                         | `default.sample.json`              | `glb2html.py --default`                      | la coquille                                          |
| `regions.json`                                         | `regions.sample.json`              | `glb2html.py --register`, le viewer          | la page (`mapUrl`), la coquille, `glb2html.py --map` |
| `NOM.tiles.json`                                       | `region.tiles.sample.json`         | `glb2tiles.py`                               | la page, le viewer, `glb2html.py --tiles`            |
| `NOM.reglages.json`                                    | `region.reglages.sample.json`      | le viewer (« Enregistrer dans un fichier »)  | le viewer, `glb2html.py --settings`                  |
| `disposition.json`                                     | `disposition.sample.json`          | la page (Réglages, « Enregistrer »)          | la page (Réglages, « Charger »)                      |
| `presence_identities.json`                             | `presence_identities.sample.json`  | `presence_server.py`                         | `presence_server.py`                                 |
| `presence_bans.json`                                   | `presence_bans.sample.json`        | `presence_server.py` (commande `bannir`)     | `presence_server.py`                                 |
| fichier de `--history-file` (par exemple `chat.jsonl`) | `chat_history.sample.jsonl`        | `presence_server.py`                         | `presence_server.py`                                 |
| fichier de `--visits` (par exemple `visits.jsonl`)     | `visits.sample.jsonl`              | `presence_server.py`                         | `presence_server.py`                                 |
| `presence_visits_keys.json`                            | `presence_visits_keys.sample.json` | `presence_server.py` (commande `visits-key`) | `presence_server.py`                                 |
| `presence_creators.json`                               | `presence_creators.sample.json`    | à la main (§ 10.10)                             | `presence_server.py` (`--creators`)                  |
| `presence_radios.json`                                 | `presence_radios.sample.json`      | à la main (§ 10.25)                             | `presence_server.py` (`--radios`)                    |
| `NOM.scenes.json`                                      | `region.scenes.sample.json`        | la page (mode « Zones »), à la main (§ 11.12.5) | la page (fenêtre DJ)                                 |
| `NOM.lights.json`                                      | pas d'exemple                      | `oar2glb.py`, copié par `oars2site.py` (§ 11.13) | la page avec coquille commune (1.15.85)              |
| `NOM.particles.json`                                   | pas d'exemple                      | `oar2glb.py`, copié par `oars2site.py` (§ 11.14) | la page (1.15.243)                                   |
| `NOM.doors.json` | pas d'exemple | `oar2glb.py`, copié par `oars2site.py` (§ 11.15) | la page (1.15.272) |
| `NOM.teleports.json` | pas d'exemple | `oar2glb.py`, copié par `oars2site.py` (§ 11.18) | la page (1.16.25) |
| `NOM.vehicles.json` | pas d'exemple | `oar2glb.py`, copié par `oars2site.py` (§ 11.19) | la page (1.16.30) |
| `NOM.slides.json` | pas d'exemple | `oar2glb.py`, copié par `oars2site.py` (§ 11.20) | la page (1.16.36) |
| `NOM.effects.json` | pas d'exemple | `oar2glb.py`, copié par `oars2site.py` (§ 11.21) | la page (1.16.41) |
| `assistant.json` | `assistant.sample.json` | à la main (§ 11.23) | `assistant_server.py` (1.16.60) |
| `categories.json` | pas d'exemple | `categories_carte.py` (§ 11.17) | `carte.html` (1.15.276) |

Deux autres fichiers ont **exactement le format** de `NOM.zones.json` :

- `zones.json`, les zones communes aux régions d'un dossier, lu quand une région n'a pas son propre `NOM.zones.json` (§ 11.12) ;
- `NOM.zones.bak.json`, la copie de sécurité que le viewer laisse quand il enregistre les zones dans le dossier de la région.

Dans les exemples, la région s'appelle `Region`. Pour une région « Atoll », on renomme `region.config.sample.json` en `Atoll.config.json` et on remplace `Region` par `Atoll` dans les valeurs qui le contiennent (`room`, `tiles`, les adresses). Les adresses des exemples sont écrites `ADRESSE` : il faut y mettre la sienne.

## 11.2 Comment lire les tableaux

- **Texte** : une valeur entre guillemets, par exemple `"door, porte"`.
- **Nombre** : sans guillemets, avec un point pour les décimales, par exemple `18.5`.
- **Oui / non** : `true` (oui) ou `false` (non), sans guillemets.
- **Liste** : des valeurs entre crochets, par exemple `[392, 68, -373]` pour une position x, y, z.
- **Objet** : des champs entre accolades, comme une fiche dans la fiche.
- **Couleur** : un nombre entier, qui est le code couleur habituel écrit en base 10. Le bleu de la mer `#3A9AD9` s'écrit `3840729`. Pour convertir dans PowerShell, taper `0x3A9AD9` donne `3840729`, et `'{0:X6}' -f 3840729` redonne `3A9AD9`. Les options `--sea-color` et `--sky-color` acceptent directement le code `3a9ad9`.
- **Option** : l'option de `glb2html.py` qui écrit ce champ. Un tiret « — » veut dire qu'aucune option ne le règle.

Les positions sont en mètres, dans le repère de la page : x vers l'est, y vers le haut, z vers le sud (le nord est la direction -z). Les angles (`yaw`) sont en radians : 1.57 fait un quart de tour, 3.14 un demi-tour.

## 11.3 `NOM.config.json` : les réglages de la page

`glb2html.py` l'écrit ; la page le relit à chaque ouverture, donc **F5 suffit** après une modification. On le change de préférence avec `glb2html.py --update -o NOM.html --shared-shell` suivi des options voulues : seuls les champs des options données changent, le reste est gardé, y compris un champ ajouté à la main. On peut aussi le modifier à la main ; une erreur de syntaxe (virgule oubliée, guillemet manquant) empêche alors la page de s'ouvrir.

**Mer et ciel**

| Champ            | Type          | Défaut    | Ce qu'il fait                                                                                | Option                 |
| ---------------- | ------------- | --------- | -------------------------------------------------------------------------------------------- | ---------------------- |
| `sea`            | oui / non     | `true`    | affiche la mer                                                                               | `--sea`, `--no-sea`    |
| `seaY`           | nombre        | `-50`     | hauteur de la mer en mètres (de -150 à 60)                                                   | `--sea-y`              |
| `seaM`           | nombre        | (absent)  | hauteur de la mer en mètres du repère de la région, comme le curseur de Réglages (de -50 à 250) ; écrite par `glb2html.py` d'après le niveau d'eau du GLB ou de l'OAR (1.10.26) ; l'emporte sur `seaY` | `--sea-m`, `--water-from` |
| `seaColor`       | couleur       | `3840729` | couleur de la mer (`#3A9AD9`)                                                                | `--sea-color`          |
| `skyColor`       | couleur       | `8900331` | couleur du ciel et du brouillard (`#87CEEB`)                                                 | `--sky-color`          |
| `anim`           | oui / non     | `false`   | vagues animées ; sinon la mer est fixe                                                       | `--anim`, `--no-anim`  |
| `wave`           | nombre        | `0.5`     | hauteur des vagues (de 0 à 10)                                                               | `--wave`               |
| `seaSegments`    | nombre entier | `400`     | finesse de la surface de la mer (de 8 à 1000) ; ne compte qu'avec les vagues animées         | `--sea-segments`       |
| `seaSize`        | nombre        | `4000`    | largeur de la mer en mètres                                                                  | —                      |
| `hole`           | nombre        | `180`     | rayon en mètres de la **zone calme** autour de l'île, où les vagues s'effacent (de 30 à 600) | `--hole`               |
| `holeFade`       | nombre        | `60`      | moitié de la largeur du fondu : eau plate jusqu'à `hole` - `holeFade`, vagues entières après `hole` + `holeFade`                                   | `--hole-fade`          |
| `holeX`, `holeZ` | nombre        | `0`       | centre de la zone calme                                                                      | `--hole-x`, `--hole-z` |
| `seaHole`        | liste         | (absent)  | trous dans l'eau (1.17.20 ; plusieurs : 1.17.21), 16 au plus : `x`, `z` (repère des zones) et `radius` (de 0,5 à 600 m) ; l'eau n'y est pas dessinée et rien n'y flotte ; un seul objet est aussi lu | `--sea-hole` |
| `calmZones`      | liste         | (absent)  | 1.17.21 : zones calmes en plus de la première, 8 au plus : `x`, `z`, `radius`, et `fade` (de 0 à 200 m, 10 par défaut) | `--calm-zone` |

**Région et caméra de départ**

| Champ            | Type               | Défaut         | Ce qu'il fait                                                                                           | Option                      |
| ---------------- | ------------------ | -------------- | ------------------------------------------------------------------------------------------------------- | --------------------------- |
| `rotate`         | nombre entier      | `0`            | rotation de la région : 0, 90, 180 ou 270 degrés                                                        | `--rotate`                  |
| `target`         | liste de 3 nombres | `[0, 15, 0]`   | point regardé par la caméra à l'ouverture                                                               | `--target`                  |
| `targetExplicit` | oui / non          | `false`        | `true` quand `--target` a été donné : la page garde ce cadrage au lieu de partir de l'arrivée `default` | `--target`                  |
| `camDir`         | liste de 3 nombres | `[0, 0.25, 1]` | direction d'où regarde la caméra                                                                        | `--cam-dir`                 |
| `zoom`           | nombre             | `1`            | recul de la caméra (1 = cadrage automatique, 2 = deux fois plus loin)                                   | `--zoom`                    |
| `compass`        | oui / non          | `true`         | boussole en haut de la page                                                                             | `--compass`, `--no-compass` |
| `pulse`          | oui / non          | `true`         | parenthèses qui palpitent (avatar qui parle, zone entendue)                                             | `--pulse`, `--no-pulse` |
| `northDeg`       | nombre             | `0`            | décalage en degrés de la boussole, pour un modèle qui ne vient pas d'OpenSim                            | `--north`                   |

**Affichage**

| Champ           | Type      | Défaut             | Ce qu'il fait                                                                                                                                      | Option                    |
| --------------- | --------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------- |
| `retina`        | oui / non | `false`            | haute résolution (plus net, au moins quatre fois plus lourd)                                                                                        | `--retina`, `--no-retina` |
| `light`         | oui / non | `false`            | la page s'ouvre en rendu léger tant que le visiteur n'a rien choisi (§ 7.45)                                                                         | `--light`, `--no-light`   |
| `mergeStatic`   | oui / non | `false`            | la page fusionne au chargement les éléments opaques qui partagent une matière (moins d'appels de dessin, rendu identique ; le visiteur peut le basculer dans le cartouche « Qualité ») | `--merge-static`, `--no-merge-static` |
| `credit` | oui / non | (absente : oui) | `false` retire l'icône « Réalisé avec Web_3d » (§ 7.62) ; la clé n'est écrite que dans ce cas | `--credit`, `--no-credit` |
| `foliageCutout` | nombre    | `0.12`             | seuil de transparence des feuillages (de 0 à 0.5) : plus haut, les bords des feuilles sont plus découpés                                           | `--foliage-cutout`        |
| `solidMaterials` | texte     | `""`               | matériaux rendus pleins (§ 6.13) : noms ou morceaux de noms séparés par des virgules, `=nom` pour un nom exact ; vide = rien ne change             | `--solid-materials`       |
| `names`         | oui / non | `false`            | affiche le nom du bâtiment (objet racine) et de l'élément visé (§ 7.61)                                                                                                                 | `--names`, `--no-names`   |
| `panel`         | oui / non | `true`             | bouton Réglages pour les visiteurs                                                                                                                 | `--panel`, `--no-panel`   |
| `libUrl`        | texte     | `""`               | dossier ou adresse de `lib` (three.js) quand il n'est pas à côté de la page ; `--update` l'aligne sur la ligne `const LIB` de la coquille (§ 6.4) | `--lib-url`               |
| `version`       | texte     | version de l'outil | version de `glb2html.py` qui a écrit le fichier ; `--update` la remplace ; `fabriquer_paquets.py` y écrit la version de la release dans les paquets                    | —                         |

**Promenade**

| Champ        | Type      | Défaut          | Ce qu'il fait                                                                                                                              | Option                |
| ------------ | --------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------ | --------------------- |
| `walk`       | oui / non | `true`          | mode promenade (touche F)                                                                                                                  | `--walk`, `--no-walk` |
| `fly`        | oui / non | `true`          | vol en promenade                                                                                                                           | `--fly`, `--no-fly`   |
| `eyeHeight`  | nombre    | `1.7`           | hauteur des yeux en mètres                                                                                                                 | `--eye-height`        |
| `walkSpeed`  | nombre    | `3.5`           | vitesse de marche en mètres par seconde (en courant : 2,2 fois plus)                                                                       | `--walk-speed`        |
| `walkIgnore` | texte     | `"door, porte"` | objets que l'on traverse, séparés par des virgules : `door` = tout nom qui commence par ce mot, `=mesh_346_5` = ce nom exact, `""` = aucun | `--walk-ignore`       |

**Visiteurs et chat**

| Champ         | Type      | Défaut                             | Ce qu'il fait                                                                                  | Option                        |
| ------------- | --------- | ---------------------------------- | ---------------------------------------------------------------------------------------------- | ----------------------------- |
| `presenceUrl` | texte     | `""`                               | adresse du serveur de présence (`ws://...` ou `wss://...`) ; vide = seul, sans avatars ni chat | `--presence-url`              |
| `room`        | texte     | nom de la page                     | salon de présence : les visiteurs d'un même salon se voient                                    | `--room`                      |
| `title`       | texte     | absent (le titre est le salon)     | titre de l'onglet du navigateur (60 caractères au plus), facultatif, coquille seulement         | `--title`                     |
| `spectate`    | oui / non | `true` si `presenceUrl` est rempli | voir les promeneurs depuis la vue globale                                                      | `--spectate`, `--no-spectate` |
| `chat`        | oui / non | `true`                             | chat entre visiteurs (il faut un serveur de présence)                                          | `--chat`, `--no-chat`         |
| `chatFade`    | nombre    | `0`                                | secondes avant que les messages et bulles disparaissent ; 0 = ils restent                      | `--chat-fade`                 |

**Zones**

| Champ          | Type      | Défaut     | Ce qu'il fait                                                                                                        | Option                              |
| -------------- | --------- | ---------- | -------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| `profile`      | texte     | `"public"` | `"public"` : les zones privées ne sont pas affichées ; `"private"` : toutes les zones le sont                        | `--profile`                         |
| `zones`        | liste     | `[]`       | toujours vide dans ce fichier : les zones sont dans `NOM.zones.json`                                                 | —                                   |
| `zonesLive`    | texte     | `""`       | toujours vide dans ce fichier (sert aux pages autonomes, `--zones-live`)                                             | `--zones-live`                      |
| `imageExts`    | texte     | `"jpg,jpeg,png,webp,gif,avif"` | extensions essayées, dans l'ordre, pour un nom d'image sans extension (§ 5.11) ; clé facultative, absente du fichier écrit par le générateur | —                                   |
| `mediaDir`     | texte     | `"medias"` | sous-dossier des images et des fichiers texte des zones `image` (§ 5.11) ; `""` = aucun ; clé facultative, absente du fichier écrit par le générateur | —                                   |
| `zoneMarker`   | texte     | `"dot"`    | repère des portails et zones libres : `"dot"` petit disque, `"range"` anneau au rayon réel de la zone, `"none"` rien | `--zone-marker`                     |
| `zoneCone`     | oui / non | `true`     | les cônes (repères au-dessus des zones qui en demandent un par la clé `cone`) sont montrés au départ ; la touche T les masque ou les montre                                                              | `--zone-cone`, `--no-zone-cone`     |
| `showSpawns`   | oui / non | `false`    | dessine aussi les arrivées                                                                                           | `--show-spawns`, `--no-show-spawns` |
| `zoneInfoDist` | nombre    | `150`      | distance en mètres (de 5 à 500) jusqu'où les zones répondent au survol et au clic en promenade                       | `--zone-info-dist`                  |
| `modelLazy`    | nombre    | `150`      | distance en mètres (de 0 à 500) à laquelle le fichier `.glb` d'une zone `model` se charge ; `0` : tous chargés au départ, sans plafond ; réglé aussi par le curseur du viewer, section Promenade (§ 5.23) | `--model-lazy`                      |
| `ambient`      | nombre    | `1`        | niveau de l'éclairage de base de la région, de 0 à 1 : `1` = comme avant ; moins, la région est plus sombre et les projecteurs (zones `light`) ressortent (§ 5.25) | `--ambient`                         |
| `oarMaxLights` | entier    | `10`       | 1.15.245 : nombre de lumières de l'OAR allumées en même temps (1 au moins ; maximum selon la carte graphique, de 20 à 200, depuis la 1.15.294 ; avant la 1.15.268 : de 1 à 8, défaut 4), clé à écrire à la main (`MANUEL.md` § 5.26) | (aucune) |
| `maxSpots` | entier | `8` | 1.17.27 : nombre de projecteurs (zones `light`) allumés en même temps, de 1 à 16 (4 avant) ; mode « Zones », **Lumières…** (`MANUEL.md` § 5.25, § 7.77) | (aucune) |
| `beams` | nombre | `1` | 1.17.30 : faisceaux visibles des projecteurs, de 0 (aucun) à 2 ; mode « Zones », **Lumières…** (`MANUEL.md` § 5.25, § 7.77) | (aucune) |
| `djDemo` | oui / non | `false` | 1.17.35 : mode démonstration : un visiteur à la fois est le DJ, tous voient ses effets (option `--dj-demo` du serveur de présence) ; sans elle, chacun pour lui seul ; clé à écrire à la main (`MANUEL.md` § 5.20) | (aucune) |
| `oarRange`     | nombre    | `1`        | 1.15.294 : portée des lumières de l'OAR multipliée (de 1 à 5), clé à écrire à la main (`MANUEL.md` § 5.26) | (aucune) |
| `oarLight`     | nombre    | `0.2`      | 1.16.42 : 0.2 par défaut, et un `1` écrit par une version plus ancienne vaut 0.2 ; 1.15.104 : force de départ des lumières de l'OAR (`NOM.lights.json`, § 11.13), de 0 à 3 : `1` = l'intensité de l'OAR ; le curseur « Lumières OpenSim » de Réglages part de cette valeur × 100 % ; le choix du visiteur reste prioritaire (`MANUEL.md` § 5.26) | `--oar-light`                       |
| `night`        | oui / non | `false`    | 1.15.87 : la région s'ouvre de nuit (éclairage de base à 15 %, ciel bleu nuit) ; le visiteur peut décocher la case Nuit de Réglages (`MANUEL.md` § 5.27) | `--night`, `--no-night`             |
| `Creator`      | oui / non | `false`    | 1.15.131 : `true` débloque les outils du créateur (Exporter tuile, Exporter région) sans clé du salon retenue ; un point rouge clignote en haut à gauche : **à retirer en production** (`MANUEL.md` § 7.72) | à la main                           |
| `noExport`     | oui / non | `false`    | 1.15.119 : `true` retire le bouton **Exporter** (objet seul) de la bulle du clic pour les visiteurs ; le créateur le garde (`MANUEL.md` § 7.73) ; écrit par `--no-export` de `glb2html.py` (1.15.200 ; `--allow-export` retire la clé) et par défaut par `oars2site.py` pour une région neuve | `--no-export`, à la main, `tools/config_regions.py` |
| `noEdit`       | oui / non | `false`    | 1.15.246 : `true` interdit aux visiteurs de prendre, déplacer, effacer, restaurer et importer des objets ; le créateur garde tout, le serveur de présence refuse aussi ces messages (`MANUEL.md` § 7.74) ; écrit par `--no-edit-objects` | `--no-edit-objects` / `--allow-edit-objects` |
| `noImport`     | oui / non | `false`    | 1.15.280 : `true` réserve **Importer GLB** au créateur ; sans cette clé, tout visiteur en promenade peut importer un GLB (`noEdit` l'interdit aussi) ; le serveur de présence refuse aussi | à la main, `tools/config_regions.py` |
| `noGuide`      | oui / non | `false`    | 1.16.98 : `true` : Orbia, le guide IA, ne vient pas dans cette région (`MANUEL.md` § 10.33) ; lu par `orbia.py`, sans effet sur la page | à la main, `tools/config_regions.py` |
| `noDrive`      | oui / non | `false`    | 1.15.247 : `true` interdit aux visiteurs de **conduire** un objet (indépendant de `noEdit`) ; le créateur garde tout, le serveur de présence refuse aussi (`MANUEL.md` § 7.74) ; écrit par `--no-drive-objects` | `--no-drive-objects` / `--allow-drive-objects` |
| `password`     | texte     | absent     | 1.17.16 : région privée : mot de passe demandé à l'entrée, en clair ou brouillé (`sha256:...`, écrit par la page) ; vide ou absent : région ouverte (`MANUEL.md` § 7.78) | fenêtre **Région privée** de la page, à la main |

**Carte des mondes**

| Champ    | Type  | Défaut | Ce qu'il fait                                                                     | Option                |
| -------- | ----- | ------ | --------------------------------------------------------------------------------- | --------------------- |
| `map`    | liste | `[]`   | carte intégrée à la page : mêmes fiches que `regions.json` (§ 11.6)               | `--map`, `--register` |
| `mapUrl` | texte | `""`   | adresse(s) de `regions.json` relues à chaque ouverture, séparées par des virgules ; vide : la page prend le `regions.json` placé à côté de la coquille, s'il existe (1.17.24) | `--map-url`           |

**Région en tuiles** : ces six champs n'existent que pour une région découpée par `glb2tiles.py`. Pour une région faite d'un seul fichier `.glb`, il faut les **retirer** de l'exemple, sinon la page cherche des tuiles.

| Champ              | Type          | Défaut    | Ce qu'il fait                                                           | Option                 |
| ------------------ | ------------- | --------- | ----------------------------------------------------------------------- | ---------------------- |
| `tiles`            | texte         | —         | nom de l'index des tuiles, par exemple `"Region.tiles.json"`            | `--tiles`              |
| `tileRadius`       | nombre        | `150`     | rayon en mètres autour de l'avatar dans lequel les tuiles sont chargées | `--tile-radius`        |
| `tileMargin`       | nombre        | `60`      | marge en mètres au-delà de ce rayon avant qu'une tuile soit retirée     | `--tile-margin`        |
| `tileMaxMB`        | nombre        | `200`     | mégaoctets de tuiles chargées en même temps, au plus                    | `--tile-max-mb`        |
| `tileMaxTriangles` | nombre entier | `8000000` | triangles de tuiles chargées en même temps, au plus                     | `--tile-max-triangles` |
| `tileConcurrency`  | nombre entier | `4`       | téléchargements de tuiles en même temps                                 | `--tile-concurrency`   |

Les réglages du rendu léger choisis par un visiteur (résolution, images par seconde, vue d'ensemble seule, anticrénelage) sont gardés **par son navigateur**, pas dans ce fichier : la page ignore `pixelScale`, `fpsMax`, `ovOnly` ou `antialias` écrits ici.

## 11.4 `NOM.zones.json` : les zones

Une **liste** de zones, relue à chaque ouverture de la page. Depuis la **1.12.35**, une zone se décrit en trois parties : **où elle est**, **ce qu'on voit**, **ce qui se passe**. Chaque clé a un seul sens, quelle que soit la zone. Un champ absent prend sa valeur par défaut ; une valeur hors des limites est ramenée dans les limites.

Une clé inconnue, ou qui ne sert pas à cette zone, est ignorée et signalée :

- par `glb2html.py`, à la fabrication de la page ;
- par le viewer, à l'import des zones ;
- dans la console du navigateur, pour la page.

**Où elle est** (toutes les zones)

| Champ         | Type      | Défaut        | Ce qu'il fait                                                                                                                                 |
| ------------- | --------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`          | texte     | `z1`, `z2`... | nom court et unique : lettres minuscules, chiffres, `-` et `_`, 40 caractères au plus. L'arrivée `default` est le point d'entrée de la région |
| `label`       | texte     | `""`          | nom affiché (infobulle, panneau), 60 caractères au plus                                                                                       |
| `labels`      | objet     | (absente)     | nom affiché **par langue** : `{"fr": "Vidéo YouTube", "en": "YouTube video"}` (60 caractères au plus chacun, autres langues ignorées) ; la page prend le nom de sa langue, sinon `label`, sinon l'`id` (1.13.5) ; écrire cet objet dans `label` est aussi lu ; l'éditeur du viewer a un champ par langue (1.13.11) |
| `x`, `y`, `z` | nombre    | `0`           | position en mètres ; pour un tableau ou un écran, le centre de l'image ; pour un modèle, l'origine du fichier `.glb`                         |
| `oar`         | liste     | (absente)     | position `[x, y, z]` dans le repère du GLB brut (celui de `NOM.lights.json`), écrite par la conversion d'un OAR (zones de son, 1.15.231) : la page place la zone sur l'objet d'origine, quels que soient le recentrage et la rotation de la région, et recalcule `x`, `y`, `z` ; une zone déplacée dans le viewer perd `oar` et garde sa nouvelle place |
| `pos`         | liste     | (absente)     | autre écriture de `x`, `y`, `z` : `[120, 25.5, -80]`, comme `target` de `config.json` ; se colle depuis « Copier ma position » (format `[x, y, z]`, fenêtre H). Avec `x`, `y`, `z` en plus, `pos` gagne et un message le dit ; une liste qui n'a pas trois nombres est ignorée et signalée |
| `yaw`         | nombre    | `0`           | orientation en radians : sens du regard à l'arrivée, ou face du panneau, du tableau, de l'écran ou du modèle                                 |
| `private`     | oui / non | `false`       | zone privée : absente des pages publiques (profil `public`)                                                                                   |

**Ce qu'on voit** : une seule de ces clés. Aucune : un anneau au sol (ou un panneau avec `shape`).

| Champ   | Type  | Ce qu'il fait                                                                                                                                        |
| ------- | ----- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `image` | texte | **tableau** sur un mur : nom du fichier ou adresse de l'image, ou `""` avec `imageFolder` ou `tracks` pour un **diaporama** (§ 5.11, § 5.24)                                                                                |
| `video` | texte | **écran vidéo** sur un mur : nom du fichier ou adresse de la vidéo, ou `""` avec `videoFolder` ou `tracks` (§ 5.21)                                 |
| `mesh`  | texte | zone **liée à un objet** du modèle : son nom, ou `nom#numéro` quand plusieurs objets portent ce nom ; l'objet devient cliquable (§ 5.9)               |
| `model` | texte | **modèle 3D** posé à part : nom d'un fichier `.glb` (relatif au dossier de la région) ou adresse complète ; seul, c'est un décor ; avec une action, il la porte (§ 5.23) |
| `light` | oui / non | **projecteur** : `true` ; une lumière dirigée vers un point, sans action (§ 5.25) |
| `shape` | texte | sans les cinq clés ci-dessus : `"ring"` (anneau au sol, par défaut) ou `"board"` (panneau sur un poteau)                                         |

**Ce qui se passe** : une seule de ces clés.

| Champ     | Type      | Ce qu'il fait                                                                                                                                     |
| --------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `link`    | texte     | **lien** : page ouverte au clic ou à E (adresse `http(s)` ou `hop://`, ou chemin relatif à la page ouverte, par exemple `galerie.html`) (§ 5.7.1) |
| `portal`  | texte     | **portail** : adresse de la région d'arrivée, ou `""` pour un point de la même région (§ 5.5, § 5.6)                                             |
| `ha`      | texte     | **commande** : adresse appelée, par exemple un webhook Home Assistant (§ 5.7.2)                                                                   |
| `radio`   | liste     | **radio** : les flux, une paire `["label", "url"]` par flux, le nom d'abord (`""` sans nom), plus un 3e élément facultatif `{ "poster", "link", "frame", "desc" }` : pochette, lien et description propres au flux ; une adresse seule est aussi acceptée (§ 5.19) |
| `music`   | texte     | **musique** : sous-dossier des fichiers son, relatif au dossier de la région (par exemple `"audio"`), ou `""` avec `tracks` (§ 5.20)              |
| `arrival` | oui / non | **point d'arrivée** (`true`) : rien à voir ni à faire, seuls `id`, `label`, `labels`, `x`, `y`, `z`, `yaw` et `private` servent (§ 5.4)                    |

**Réglages** : chacun ne sert qu'avec certaines zones.

| Champ         | Type      | Défaut                    | Sert avec                    | Ce qu'il fait                                                                                                                                                  |
| ------------- | --------- | ------------------------- | ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `radius`      | nombre    | `2` (son, vidéo : `20`)   | toutes sauf `arrival`, `model` seul et `light` | rayon de la zone en mètres (0,5 à 50) ; radio, musique et écran vidéo : portée d'écoute ou de lecture (jusqu'à 200 ; hors de portée, un écran vidéo vu montre sa première image et se lance par un clic, sans son, 1.13.7) ; l'action d'un écran vidéo a son propre rayon, `actionRadius` |
| `trigger`     | texte     | `"click"`                 | `link`, `portal`             | `"click"` (clic ou E), `"enter"` (en marchant dedans, ou devant le tableau) ou `"both"` (les deux) ; sans effet sur un écran vidéo (voir `actionRadius`) |
| `showName`    | oui / non | `false`                   | toutes sauf `arrival`, `model` seul et `light` | écrit le `label` au-dessus de la zone en promenade                                                                                                             |
| `cone`        | oui / non | `false`                   | sans `image`, `video`, `model` seul ni `light` | repère (cône) au-dessus de la zone : `true` l'allume ; absente ou `false` : pas de cône (depuis la 1.12.41 ; l'ancien format garde son comportement, voir plus bas). La touche T les masque |
| `w`, `h`      | nombre    | voir le texte             | `image`, `video`, panneau    | largeur et hauteur en mètres (voir sous le tableau)                                                                                                            |
| `frame`       | oui / non | `false`                   | `link`                       | `true` : la page s'ouvre dans une fenêtre flottante de la page au lieu d'un nouvel onglet ; YouTube y devient un lecteur (§ 5.7.1)                             |
| `linkTitle`   | texte     | (absente)                 | `link`                       | titre de la page du lien (par exemple d'une vidéo YouTube), montré dans la bulle à la place de l'adresse (1.13.5) ; rempli par `glb2html.py --link-titles` ou saisi dans l'éditeur du viewer (1.13.11) ; 120 caractères au plus |
| `spawn`       | texte     | `""`                      | `portal`                     | `id` de l'arrivée visée (vide = `default`)                                                                                                                     |
| `confirm`     | oui / non | `false`                   | `ha`                         | demande une confirmation avant d'appeler l'adresse                                                                                                             |
| `imageFolder` | texte     | `""`                      | `image` (diaporama)          | sous-dossier des images, lu dans `diaporama.json` ou dans `tracks` ; fait défiler ses images sur le tableau, avec `"image": ""` (§ 5.24, 1.13.42) |
| `every`       | nombre    | `8`                       | `image` (diaporama)          | durée d'une image en secondes (1 à 3600) (§ 5.24)                                                                                                              |
| `fade`        | nombre    | `1`                       | `image` (diaporama)          | durée du fondu en fin d'image en secondes (0 à 30, au plus `every`) (§ 5.24)                                                                                   |
| `shuffle`     | oui / non | `false`                   | `image` (diaporama), `music` | `true` : ordre mélangé ; diaporama : le même pour tous les visiteurs (§ 5.24) ; musique (1.15.229) : une piste tirée au sort à chaque fois, jamais deux fois de suite la même, sans effet sur une liste commune (§ 5.20) |
| `ambient`     | oui / non | `false`                   | `music`                      | `true` : son d'ambiance (1.15.234) : se mélange aux autres sons au lieu de les couper ; les 3 zones d'ambiance les plus proches à portée jouent ensemble, sous la radio, la musique et la vidéo, avec leur volume propre (case « Sons d'ambiance » et volume de Réglages) ; mis par la conversion des OAR sur les sons qu'elle crée (§ 5.20) |
| `gap`         | nombre    | `0`                       | `music`                      | silence entre deux pistes : de 0 à `gap` secondes, tiré au hasard (0 à 3600 ; 0 = aucun) ; sans effet sur une liste commune (§ 5.20, 1.15.229) |
| `when`        | texte     | (absente)                 | `music`                      | `"day"` : joue seulement de jour, `"night"` : seulement de nuit (case Nuit du visiteur ou nuit imposée) ; absente : toujours ; deux zones au même endroit, une de jour et une de nuit, se relaient (§ 5.20, 1.15.229) |
| `videoFolder` | texte     | `""`                      | `video`                      | sous-dossier des vidéos, lu dans `playlist.json` (§ 5.21)                                                                                                      |
| `tracks`      | liste     | (absente)                 | `music`, `video`, `image`           | noms de fichiers (relatifs à la région) ou adresses `http(s)://`, 500 au plus, joués dans l'ordre écrit à la place de `playlist.json` (§ 5.20)               |
| `sync`        | oui / non ou texte | (absente)       | `music`, `video`             | **liste commune** : `true` ou `"first"` : la liste démarre au premier visiteur et tourne en boucle pour tous ; `"dj"` : elle démarre quand le DJ la lance ; demande un serveur de présence et des `durations` dans `playlist.json` (§ 5.20). Sur un écran `video` (1.15.44) : **écran commun**, même vidéo au même endroit pour tous, mêmes valeurs ; une vidéo seule n'a pas besoin de `playlist.json` (la page lit sa durée) (§ 5.21) |
| `live`        | texte ou `true` | (absente)           | `music`                      | **liste live du DJ** : nom du dossier de la liste du DJ (avec son `playlist.json`), ou l'adresse `http(s)://` d'un fichier distant (600 caractères au plus), ou `true` pour une adresse donnée au lancement ; rend la zone commune (`sync` vaut `true` s'il manque) ; lancée avec la clé du salon, elle coupe les autres sources de sa zone (§ 5.20) |
| `sound`       | oui / non | `false`                   | `video`                      | `true` donne du son à l'écran (seul l'écran à son le plus proche parle) (§ 5.21)                                                                               |
| `poster`      | texte     | (absente)                 | `radio`, `music`             | image montrée en pochette (96 px au plus) dans la fenêtre Son tant que la zone parle ; fichier relatif à la région ou adresse `http(s)://`, avec son extension |
| `posterLink`  | texte     | (absente)                 | `radio`, `music`             | page ouverte par un clic sur la pochette                                                                                                                       |
| `posterFrame` | oui / non | `false`                   | `radio`, `music`             | `true` : la page de `posterLink` s'ouvre dans une fenêtre flottante de la page au lieu d'un nouvel onglet (comme `frame` d'un lien ; sans `posterLink`, ignoré) (§ 5.19) |
| `removed` | oui / non | `false` | `radio`, `music` | `true` : son effacé par le créateur dans la page (1.16.47) ; la zone reste dans le fichier, mais la page l'ignore et une nouvelle conversion ne la remet pas ; enlever la clé remet le son (`MANUEL.md` § 7.73) |
| `actionRadius` | nombre   | `2`                       | `video` avec `portal` ou `ha` | distance de déclenchement de l'action, en mètres (0,5 à 50) ; `radius` reste la portée de lecture (§ 5.21) |
| `scale`       | nombre    | `1`                       | `model`                      | taille du modèle (0,01 à 100) (§ 5.23)                                                                                                                         |
| `pitch`, `roll` | nombre  | `0`                       | `model`                      | inclinaison avant / arrière et sur le côté, en radians comme `yaw` (de -7 à 7) (§ 5.23)                                                                        |
| `solid`       | oui / non | `false`                   | `model`                      | `true` : on ne traverse pas le modèle en promenade (§ 5.23)                                                                                                    |
| `color`       | texte     | `"#ffffff"`               | `light`                      | couleur de la lumière, `#rrggbb` ; toute autre forme est ignorée (§ 5.25)                                     |
| `intensity`   | nombre    | `1`                       | `light`                      | intensité de la lumière, de 0,05 à 20 : 1 est faible, 3 est net (§ 5.25)                                      |
| `range`       | nombre    | `20`                      | `light`                      | portée en mètres **depuis le projecteur**, de 1 à 200 : au-delà, plus rien n'est éclairé, même si le point visé est plus loin (§ 5.25) |
| `angle`       | nombre    | `35`                      | `light`                      | demi-angle du faisceau en degrés, de 5 à 89 (§ 5.25)                                                          |
| `aim`         | liste     | 1 m sous la source        | `light`                      | point visé fixe `[x, y, z]` ; sans effet quand `sweep` est écrit (§ 5.25)                                     |
| `sweep`       | liste de listes | (absente)           | `light`                      | balayage : 2 à 64 points `[x, y, z]` que le point visé parcourt, la source restant fixe ; remplace `aim` (§ 5.25) |
| `speed`       | nombre    | `2`                       | `light` avec `sweep`         | vitesse du point visé en mètres par seconde, de 0,05 à 50 (§ 5.25)                                            |
| `loop`        | texte     | `"pingpong"`              | `light` avec `sweep`         | fin du trajet : `"pingpong"` (aller-retour) ou `"cycle"` (du dernier point on revient au premier) (§ 5.25)    |
| `group`       | texte     | (absente)                 | `light`                      | groupe de projecteurs : minuscules, chiffres, `-` et `_`, 40 caractères ; le DJ allume ou éteint le groupe d'un clic ; la régie et les scènes le nomment `@GROUPE` (§ 5.25) |
| `beam`        | nombre    | `1`                       | `light`                      | 1.17.31 : faisceau visible de ce projecteur, de 0 (aucun) à 2 ; multiplié par la clé `beams` de la région (§ 5.25) |

Largeur et hauteur (`w`, `h`) :

- tableau : 1,2 m de large par défaut ; hauteur `0` (par défaut) = d'après l'image ;
- écran vidéo : 2,4 m de large par défaut ; hauteur `0` (par défaut) = d'après la vidéo ;
- panneau (`shape: "board"`) : 2,4 m sur 1,2 m par défaut.

Bornes : tableau, écran vidéo et tableau d'une zone portail : largeur de 0,1 à 100 m, hauteur de 0 à 100 m ; panneau et autres zones : largeur de 0,5 à 10 m, hauteur de 0,3 à 6 m.

Un tableau avec `link` et `trigger` `"enter"` ou `"both"` ouvre son lien quand on marche devant lui, dans son rayon. La hauteur se compte depuis ses bords : il se touche si les pieds sont entre 4 m sous son bord bas et 0,5 m au-dessus de son bord haut.

**Combinaisons possibles** :

- anneau ou panneau, avec un lien, un portail, une commande, une radio ou une musique ;
- objet du modèle (`mesh`), avec un lien, un portail ou une commande ;
- modèle posé (`model`), seul (décor) ou avec un lien, un portail, une commande, une radio ou une musique (§ 5.23) ;
- projecteur (`light`), seul : un projecteur ne porte ni lien, ni portail, ni commande, ni radio, ni musique (une zone `light` qui en porte une est refusée) (§ 5.25) ;
- tableau (`image`), seul ou avec un lien (`link`), un portail (`portal`), une commande (`ha`), une radio (`radio`) ou une musique (`music`). Avec une radio ou une musique, l'image du tableau sert de pochette tant que `poster` n'est pas donné ; avec un portail ou une commande, `radius` et `trigger` s'appliquent au tableau comme à un anneau ;
- écran vidéo (`video`), seul ou avec un lien (`link`), un portail (`portal`) ou une commande (`ha`) : la vidéo montre ce que l'action ouvre (§ 5.21) :
  - `link` : le titre devient un lien dans la barre sous l'écran (titre = `label`, sinon nom de la vidéo ; `frame` pour la fenêtre flottante) ; le clic sur l'image reste pause / lecture ;
  - `portal` et `ha` : l'action part en s'approchant, à moins de `actionRadius` ;
  - `trigger` et `cone` sont ignorés et signalés ;
- point d'arrivée (`arrival`), seul.

Les autres combinaisons (écran vidéo ou objet du modèle (`mesh`) avec une radio ou une musique) ne sont pas encore possibles : la zone n'est pas affichée et un message le dit. Une zone sans rien à montrer ni à faire n'est pas affichée non plus. Deux choses à voir, ou deux actions : la première de la liste ci-dessus est gardée, les autres sont signalées.

**Titre d'un lien YouTube (1.13.5).** La bulle d'un lien YouTube montre `linkTitle` (le titre de la vidéo) ; sans lui, elle montre `youtube.com`. Le titre n'est pas demandé par le navigateur des visiteurs : on le met dans le fichier une fois, avec

```
python glb2html.py --link-titles NOM.zones.json
```

La commande interroge le service oEmbed de YouTube (il faut un accès réseau) pour chaque lien YouTube sans `linkTitle`, l'écrit dans le fichier (liste de zones, ou fichier de réglages avec `zones`), garde l'original dans `NOM.zones.json.bak`, signale un lien dont le titre est introuvable (vidéo privée, réseau) et ne touche ni un `linkTitle` déjà écrit ni un autre lien. À relancer quand on ajoute un lien, puis régénérer la page.

**Ancien format (jusqu'à la 1.12.34)**. Les zones avec `type` et `target` sont toujours lues, et gardent leur comportement d'avant pour le cône : sans clé `cone`, un cône pour un portail, une radio, une musique ou un déclenchement autre que `click`. `glb2html.py` dit combien il en a lu ; le viewer et `glb2html.py` les réécrivent au nouveau format dès qu'ils enregistrent les zones. Pour réécrire un fichier à la main d'un coup (liste de zones ou fichier `.reglages.json`) :

```
python glb2html.py --convert-zones NOM.zones.json
```

L'original est gardé à côté (`NOM.zones.json.bak`). Correspondance :

- `"type": "spawn"` : `"arrival": true` ;
- `"type": "portal"` : `target` devient `portal` ;
- `"type": "url"` : `target` devient `link` ;
- `"type": "ha"` : `target` devient `ha` ;
- `"type": "image"` : `target` devient `image` ;
- `"type": "video"` : `target` devient `video`, `folder` devient `videoFolder` ;
- `"type": "cast"` : `streams` devient `radio`, `link` devient `posterLink` ;
- `"type": "audio"` : `folder` devient `music`, `link` devient `posterLink`.

L'exemple contient dix-sept zones, une de chaque cas :

| `id`              | Sorte    | Ce qu'elle montre                                                                              |
| ----------------- | -------- | ---------------------------------------------------------------------------------------------- |
| `default`         | arrivée  | point d'entrée de la région                                                                    |
| `gallery`         | arrivée  | seconde arrivée, visée par un portail                                                          |
| `to-gallery`      | portail  | vers un autre point de la même région (`portal` vide, `spawn` = `gallery`), en marchant dedans |
| `to-other-region` | portail  | vers une autre région, panneau, clic ou marche                                                 |
| `website`         | lien     | ouvre une page web, panneau                                                                    |
| `light-on`        | commande | appel d'une adresse (par exemple un webhook Home Assistant), privée, avec confirmation         |
| `door-info`       | lien     | liée à l'objet `Door#2` du modèle                                                              |
| `back-home`       | portail  | nom affiché au-dessus de la zone (`showName`)                                                  |
| `painting-1`      | image    | tableau sur un mur : fichier `paintings/painting-1.jpg`, hauteur d'après l'image               |
| `dance-floor`     | radio    | deux flux (`radio`) joués à moins de 25 m en promenade (§ 5.19)                             |
| `ambiance`        | musique | fichiers son du dossier `audio` (avec `audio/playlist.json`), joués à moins de 20 m en promenade (§ 5.20) |
| `screen-clip`     | vidéo    | écran sur un mur : un fichier (`clip.mp4`), avec son (§ 5.21)                                 |
| `screen-list`     | vidéo    | écran sur un mur : une liste, le dossier `videos` (avec `videos/playlist.json`) (§ 5.21)      |
| `video-page`      | lien     | adresse YouTube ouverte dans une fenêtre flottante de la page (`frame`, § 5.7.1)              |
| `screen-link`     | vidéo    | écran avec un lien : le titre est un lien dans la barre sous l'écran, ouvert dans une fenêtre flottante (`frame`) (§ 5.21) |
| `screen-portal`   | vidéo    | écran avec un portail vers l'arrivée `gallery`, déclenché à moins de 3 m (`actionRadius`) (§ 5.21)                          |
| `statue`          | modèle   | fichier `statue.glb` posé à part, taille 1,5, solide (§ 5.23)                                                              |

**Un exemple par sorte multimédia.** Un fichier JSON n'accepte pas de commentaires : chaque exemple a son titre juste au-dessus, et son `id` dit ce qu'il montre. Ce sont des zones complètes, écrites comme la page les écrit : seules les clés utiles à la zone y figurent, et les réglages par défaut sont omis. Une zone s'ajoute à la liste du fichier `NOM.zones.json`, entre les accolades de la liste `[ ... ]`.

**Écran vidéo, un seul fichier, avec du son**

```json
{
 "id": "screen-clip",
 "label": "Welcome video",
 "x": 20,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "clip.mp4",
 "sound": true,
 "w": 4
}
```

**Écran vidéo, une liste lue dans le dossier (`playlist.json`)**

```json
{
 "id": "screen-list",
 "label": "Videos of the region",
 "x": 25,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "radius": 30,
 "video": "",
 "videoFolder": "videos",
 "w": 3.2
}
```

**Écran vidéo, une liste écrite dans la zone (`tracks`)**

```json
{
 "id": "screen-tracks",
 "label": "Trailers",
 "x": 25,
 "y": 24,
 "z": -38,
 "yaw": 3.14,
 "radius": 30,
 "video": "",
 "tracks": [
  "01-trailer.mp4",
  "https://ADRESSE/clip2.mp4"
 ],
 "sound": true,
 "w": 3.2,
 "h": 1.8
}
```

**Écran vidéo avec un lien : le titre ouvre la page (`link`)**

```json
{
 "id": "screen-link",
 "label": "Making of",
 "x": 30,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "making-of.mp4",
 "w": 3.2,
 "link": "https://ADRESSE/making-of",
 "frame": true
}
```

**Écran vidéo avec un portail : il part en s'approchant (`portal`, `actionRadius`)**

```json
{
 "id": "screen-portal",
 "label": "Gallery preview",
 "x": 35,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "gallery.mp4",
 "w": 3.2,
 "portal": "",
 "spawn": "gallery",
 "actionRadius": 3
}
```

**Musique : les fichiers son d'un dossier**

```json
{
 "id": "ambiance",
 "label": "Ambient music",
 "x": 50,
 "y": 22,
 "z": -45,
 "music": "audio",
 "poster": "audio/cover.jpg",
 "posterLink": "https://ADRESSE/album",
 "cone": true
}
```

**Musique : une liste écrite dans la zone (`tracks`)**

```json
{
 "id": "ambiance-2",
 "label": "Cafe music",
 "x": 52,
 "y": 22,
 "z": -45,
 "radius": 15,
 "music": "",
 "tracks": [
  "01-intro.mp3",
  "https://ADRESSE/son.mp3"
 ]
}
```

**Radio : plusieurs flux (`radio`, le nom d'abord)**

```json
{
 "id": "dance-floor",
 "label": "Dance floor radio",
 "x": 60,
 "y": 22,
 "z": -30,
 "radius": 25,
 "radio": [
  [
   "Main stream",
   "https://ADRESSE/flux"
  ],
  [
   "",
   "https://ADRESSE/flux2"
  ]
 ],
 "poster": "radio-cover.jpg",
 "posterLink": "https://ADRESSE/radio"
}
```

**Radio : une pochette et un lien par flux (3e élément du flux)**

Clés du 3e élément : `poster`, `link`, `frame`, `gain` (volume du flux) et `desc` (description du flux : 8 lignes et 600 caractères au plus, `\n` pour un saut de ligne, texte brut, le même pour toutes les langues).

```json
{
 "id": "dance-floor",
 "x": 60,
 "y": 22,
 "z": -30,
 "radius": 25,
 "radio": [
  ["Jazz", "https://ADRESSE/jazz", {"poster": "jazz.webp", "link": "https://ADRESSE/jazz-page", "frame": true, "desc": "Jazz\nSwing"}],
  ["Rock", "https://ADRESSE/rock", {"poster": "rock.webp", "link": "https://ADRESSE/rock-page", "gain": 0.6}],
  ["Pop", "https://ADRESSE/pop"]
 ],
 "poster": "radio-cover.jpg",
 "posterLink": "https://ADRESSE/radio",
 "posterFrame": true
}
```

**Tableau avec un lien (`link`)**

```json
{
 "id": "painting-1",
 "label": "Painting 1",
 "x": 118.5,
 "y": 27.2,
 "z": -85.98,
 "image": "paintings/painting-1.jpg",
 "w": 1.5,
 "link": "gallery.html"
}
```

**Lien en fenêtre flottante (`frame`)**

```json
{
 "id": "video-page",
 "label": "Presentation video",
 "x": 8,
 "y": 22,
 "z": -24,
 "shape": "board",
 "link": "https://www.youtube.com/watch?v=VIDEO_ID",
 "frame": true
}
```

**Tableau qui ouvre une vidéo YouTube dans la fenêtre flottante, au clic, à E ou en marchant devant**

```json
{
 "id": "video-board",
 "label": "YouTube video",
 "x": 10.8,
 "y": 11.6,
 "z": -28.9,
 "radius": 3,
 "trigger": "both",
 "image": "youtube.png",
 "link": "https://www.youtube.com/watch?v=VIDEO_ID",
 "frame": true,
 "showName": true
}
```

**Modèle 3D posé à part (`model`)**

```json
{
 "id": "statue",
 "label": "Statue",
 "x": 12,
 "y": 22,
 "z": -30,
 "yaw": 1.57,
 "model": "statue.glb",
 "scale": 1.5,
 "solid": true
}
```

Dans une région en tuiles, une zone liée retrouve son objet grâce à l'étiquette `extras.ref` que `glb2tiles.py` écrit dans les objets des tuiles. Cette étiquette est dans les fichiers `.glb` des tuiles, **pas** dans `NOM.zones.json`.

**Projecteur (`light`)**

```json
{
 "id": "projo1",
 "label": "Projecteur de la scène",
 "x": 1.8,
 "y": 14,
 "z": -8,
 "light": true,
 "color": "#ffd9a0",
 "intensity": 3,
 "range": 25,
 "angle": 30,
 "aim": [1.8, 9, -11.65]
}
```

Le même projecteur, avec un point visé qui va et vient entre deux points (la source ne bouge pas) :

```json
{
 "id": "projo2",
 "x": 1.8,
 "y": 14,
 "z": -8,
 "light": true,
 "intensity": 3,
 "sweep": [[-5, 9, -11], [8, 9, -11]],
 "speed": 1.5,
 "loop": "pingpong"
}
```

## 11.5 `default.json` : la région par défaut

| Champ    | Type  | Défaut | Ce qu'il fait                                               | Option      |
| -------- | ----- | ------ | ----------------------------------------------------------- | ----------- |
| `region` | texte | —      | région ouverte quand l'adresse n'a pas de `?region=` (§ 11.12) | `--default` |

## 11.6 `regions.json` : la carte des mondes

Une **liste** de régions (forme simple), ou, depuis la v47, un **objet** avec un en-tête : `{"showUrl": false, "regions": [ ... ]}`. Les deux formes sont lues partout (carte `carte.html`, carte autonome, carte ouverte par M, coquille). Une fiche sans `name` ou sans `url` est ignorée.

| Champ de l'en-tête | Type    | Défaut  | Ce qu'il fait                                                                                                                                                             | Option |
| ------------------ | ------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| `showUrl`          | booléen | `false` | affiche l'adresse sous chaque tuile de la page carte ; la case de la page carte, une fois cochée ou décochée par le visiteur, l'emporte (choix retenu par son navigateur) | —      |
| `credit`           | booléen | (absent : oui) | `false` retire l'icône « Réalisé avec Web_3d » de `carte.html` hébergée (§ 7.62) ; carte autonome : `--map-page` avec `--no-credit` | —      |
| `regions`          | liste   | —       | les fiches de régions (tableau suivant)                                                                                                                                   | —      |

`--register` et `--scan-sites` gardent l'en-tête et la forme du fichier (liste ou objet). Le viewer aussi depuis la v50 : « Importer regions.json » accepte les deux formes, « Exporter regions.json » rend la forme importée avec son en-tête, et chaque fiche garde tous ses champs (§ 9.13).

| Champ      | Type          | Défaut      | Ce qu'il fait                                                                                     | Option           |
| ---------- | ------------- | ----------- | ------------------------------------------------------------------------------------------------- | ---------------- |
| `id`       | texte         | tiré du nom | identifiant court, unique dans la carte (minuscules, chiffres, `-` et `_`, 40 caractères au plus)                                                           | —                |
| `name`     | texte         | —           | nom affiché, 60 caractères au plus                                                                | `--region-name`  |
| `url`      | texte         | —           | adresse de la page : complète (`https://...`) ou relative (`index.html?region=Region`), 600 caractères au plus ; `http://` aussi, aucun autre schéma (`javascript:`, `data:`...)            | `--region-url`   |
| `x`, `y`   | nombre entier | `0`         | place sur la grille, comme dans OpenSim (x vers l'est, y vers le nord) ; entre -1 000 000 et 1 000 000                            | `--region-xy`    |
| `spawn`    | texte         | `""`        | arrivée utilisée en venant de la carte (vide = `default`) ; même forme que l'`id` d'une zone, 40 caractères au plus                                         | `--region-spawn` |
| `presence` | texte         | `""`        | serveur de présence de cette région, s'il n'est pas celui de la page (pour compter les visiteurs) ; doit commencer par `ws://` ou `wss://` (300 caractères au plus), sinon il est ignoré | —                |
| `room`     | texte         | `""`        | salon de présence de cette région ; lettres, chiffres, `_`, `.`, `-` et espaces, 64 caractères au plus (les autres signes sont retirés)                                                                 | `--room`         |
| `thumb`    | texte         | `""`        | vignette : image intégrée (`data:image/...`) ou adresse d'une image                               | `--thumb`        |

## 11.7 `NOM.tiles.json` : l'index des tuiles

`glb2tiles.py` l'écrit ; il ne se modifie **pas à la main**. La page n'en lit que quelques champs : `tiles` (pour chaque tuile `file`, `min`, `max`, `bytes`, `triangles`), `nodeRefs` et `overview.file`. Les autres servent au compte rendu.

| Champ            | Type            | Ce qu'il contient                                                                                                                                                                                                                                                                             |
| ---------------- | --------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`        | nombre entier   | version du format (1)                                                                                                                                                                                                                                                                         |
| `generator`      | texte           | outil et version qui ont écrit le fichier                                                                                                                                                                                                                                                     |
| `source`         | texte           | nom du `.glb` découpé                                                                                                                                                                                                                                                                         |
| `extent`         | objet           | boîte de toute la région : `min` et `max`, chacun x, y, z                                                                                                                                                                                                                                     |
| `params`         | objet           | réglages du découpage : `budgetMB`, `budgetTriangles`, `minCell`, `wholeWeightMB`, `wholeExtent`, `thresholdMB`, `thresholdTriangles`, `outlier` (options `--budget`, `--budget-triangles`, `--min`, `--whole-weight`, `--whole-extent`, `--threshold`, `--threshold-triangles`, `--outlier`) |
| `warnings`       | liste de textes | avertissements du découpage                                                                                                                                                                                                                                                                   |
| `roots`          | objet           | objets gardés entiers (`whole`) et répartis (`split`)                                                                                                                                                                                                                                         |
| `duplication`    | nombre          | géométrie de toutes les tuiles divisée par celle du modèle (1 = rien en double)                                                                                                                                                                                                               |
| `nodeRefs`       | nombre          | 1 si les objets portent `extras.ref` (zones liées possibles), 0 avec `--no-refs`                                                                                                                                                                                                              |
| `replacedImages` | objet           | images illisibles remplacées par du gris : `distinct`, `occurrences`, `grey`                                                                                                                                                                                                                  |
| `waterHeight`    | nombre          | niveau d'eau de l'OAR en mètres (repère de la région), inscrit par `oar2glb.py` dans le GLB et repris ici ; absent des index plus anciens ; `glb2html.py` en fait `seaM` (1.10.26) |
| `top`            | nombre          | hauteur (m) du dessus de la région sans ses objets en altitude (`extras.far` = 2, plus de 600 m) ; la page cadre la vue d'ensemble dessus ; absent s'il n'y en a pas (1.16.15) |
| `sculptUV`, `sculptV` | nombre entier | marque des prims sculptées remises à l'endroit, recopiée depuis `asset.extras` du GLB d'origine (1.15.78) : nombre de meshes retournés ; `sculptUV` = correctif de la 1.15.77, `sculptV` = ancien correctif (1.15.15, à refaire) ; absente si le GLB n'en porte pas. `glb2tiles.py` la met aussi dans `asset.extras` de chaque tuile et de la vue d'ensemble ; `tools/regions_a_refaire.py` la lit |
| `tiles`          | liste           | une fiche par tuile (ci-dessous)                                                                                                                                                                                                                                                              |
| `excluded`       | objet           | seulement avec `--exclude` : motifs, limites, nombre d'objets retirés, triangles et octets gagnés, noms les plus fréquents                                                                                                                                                                    |
| `overview`       | objet           | seulement avec la vue d'ensemble : `file` (le `.glb`), poids, triangles, objets gardés et omis, durée, `params` (`budgetMB`, `budgetTriangles`, `minExtent`, `maxExtent`, `resolution`, `terrainStep`)                                                                                        |

Chaque fiche de `tiles` :

| Champ                         | Type               | Ce qu'il contient                               |
| ----------------------------- | ------------------ | ----------------------------------------------- |
| `file`                        | texte              | chemin du `.glb` de la tuile, relatif à l'index |
| `level`, `i`, `j`             | nombre entier      | niveau et place de la tuile dans la grille      |
| `min`, `max`                  | liste de 3 nombres | boîte de la tuile                               |
| `instances`                   | nombre entier      | nombre d'objets dans la tuile                   |
| `triangles`                   | nombre entier      | triangles de la tuile                           |
| `bytes`                       | nombre entier      | poids du fichier                                |
| `geometryBytes`, `imageBytes` | nombre entier      | dont géométrie, dont images                     |
| `replacedImages`              | nombre entier      | images remplacées par du gris dans cette tuile  |

## 11.8 `NOM.reglages.json` : l'état de travail du viewer

Écrit par le bouton « Enregistrer dans un fichier » du viewer, relu par « Charger un fichier » et par `glb2html.py --settings`. Contrairement à `NOM.config.json`, il est **imbriqué** (§ 11.12).

| Champ            | Type          | Ce qu'il contient                                                                                                             |
| ---------------- | ------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `v`              | nombre entier | version du format : toujours `1`                                                                                              |
| `file`           | texte         | nom du `.glb` ouvert dans le viewer                                                                                           |
| `saved`          | texte         | date et heure de l'enregistrement                                                                                             |
| `cfg`            | objet         | les réglages : mêmes noms et même sens que dans `NOM.config.json` (§ 11.3), plus cinq réglages propres au viewer (ci-dessous) |
| `zones`          | liste         | toutes les zones, privées comprises (format du § 11.4)                                                                        |
| `camera`         | objet         | `camDir`, `target`, `zoom` : le cadrage choisi dans le viewer                                                                 |
| `profile`        | texte         | `"public"` ou `"private"` (menu « Profil d'export »)                                                                          |
| `thisReg`        | objet         | fiche de cette région pour la carte : `name`, `url`, `x`, `y`, `spawn`, `thumb` (§ 11.6)                                      |
| `cmd`            | objet         | champs du récapitulatif de commande : `script`, `glb`, `dest`, `mapPage`                                                      |
| `targetExplicit` | oui / non     | la cible de la caméra a été déplacée à la main                                                                                |

Les cinq réglages de `cfg` propres au viewer : `pixelScale`, `fpsMax` et `ovOnly` (rendu léger, essais dans le viewer), `guide` (guide de la zone calme affiché dans le viewer) et `ignoreViz` (objets traversés montrés en fil de fer). `--settings` ne les reprend pas.

## 11.9 `disposition.json` : la place des fenêtres

Écrit par Réglages, « Enregistrer » (section « Disposition des fenêtres »), relu par « Charger » (§ 7.44).

| Champ    | Type          | Ce qu'il contient                                                                                                                                                                                                                                                                                                     |
| -------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app`    | texte         | toujours `"web3d-layout"` : un autre fichier est refusé                                                                                                                                                                                                                                                               |
| `v`      | nombre entier | version du format : `1`                                                                                                                                                                                                                                                                                               |
| `layout` | objet         | `wins` : pour chaque fenêtre (`H` aide, `I` informations / état, `L` arrivées, `S` son), `pile` (`"L"` pile de gauche, `"R"` pile de droite, `"F"` libre), `home` (`"L"` ou `"R"`, la pile où la fenêtre revient au double-clic), et pour une fenêtre libre `x`, `y` en pixels ; `order` : ordre des fenêtres dans chaque pile |
| `ls`     | objet         | état des fenêtres : `glb2html_help`, `glb2html_state`, `glb2html_spawn`, `glb2html_sound` (`"1"` affichée, `"0"` masquée), `glb2html_helpFold`, `glb2html_stateFold`, `glb2html_spawnFold`, `glb2html_soundFold` (`"1"` repliée), `glb2html_helpW`, `glb2html_stateW`, `glb2html_spawnW`, `glb2html_soundW` (largeur en pixels), `glb2html_padPos` (position du pavé déplaçable), `glb2html_optsPos` et `glb2html_optsSize` (place et taille de Réglages, 1.15.286)                                                  |

## 11.10 Fichiers du serveur de présence

Le serveur les écrit lui-même ; on ne les modifie à la main que serveur arrêté. Les valeurs « hachées » sont des empreintes : on ne peut pas retrouver la clé ou l'adresse IP d'origine, ce qui protège les visiteurs. Les empreintes des exemples sont fabriquées et ne correspondent à personne.

**`presence_identities.json`** (option `--identities`) : les pseudos réservés (la commande de console `oublier <pseudo>` en libère un sans toucher au fichier, § 10.19).

| Champ   | Type  | Ce qu'il contient                                                                                                                                                                                                            |
| ------- | ----- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `salt`  | texte | « sel » secret tiré au hasard au premier démarrage, mélangé aux clés avant de les hacher. Le changer libère tous les pseudos                                                                                                 |
| `names` | objet | pour chaque pseudo simplifié (minuscules, sans accents ni espaces), l'empreinte de la clé du navigateur qui le possède                                                                                                       |
| `users` | objet | pour chaque empreinte : `name` (pseudo tel qu'écrit), `key` (pseudo simplifié), `first` et `last` (première et dernière venue, en secondes depuis 1970). Un pseudo inutilisé depuis `--name-ttl-days` jours (365) est libéré |

**`presence_bans.json`** (option `--bans`) : une liste de bannissements.

| Champ    | Type   | Ce qu'il contient                                                                                                                       |
| -------- | ------ | --------------------------------------------------------------------------------------------------------------------------------------- |
| `key`    | texte  | empreinte de la clé du navigateur banni (vide pour un visiteur sans clé)                                                                |
| `ip`     | texte  | empreinte de son adresse IP                                                                                                             |
| `until`  | nombre | fin du bannissement en secondes depuis 1970 ; `0` = définitif. Un bannissement terminé est retiré du fichier à la vérification suivante |
| `name`   | texte  | pseudo au moment du bannissement                                                                                                        |
| `reason` | texte  | raison donnée                                                                                                                           |
| `added`  | nombre | date du bannissement en secondes depuis 1970                                                                                            |
| `room`   | texte  | facultatif (1.13.24) : salon pour lequel le bannissement vaut ; posé par un créateur depuis la page. Absent : le bannissement vaut pour tout le serveur (console, anciens fichiers) |

**Historique du chat** (option `--history-file`) : ce n'est pas un fichier JSON d'un seul bloc, mais **un message par ligne**, chaque ligne étant un petit JSON. Jamais d'adresse IP.

| Champ  | Type          | Ce qu'il contient                                                           |
| ------ | ------------- | --------------------------------------------------------------------------- |
| `n`    | nombre entier | numéro du message                                                           |
| `t`    | nombre entier | heure en secondes depuis 1970 (c'est elle qui compte pour `--history-days`) |
| `d`    | texte         | la même heure lisible (jj/mm/aaaa hh:mm:ss)                                 |
| `room` | texte         | salon                                                                       |
| `name` | texte         | pseudo                                                                      |
| `text` | texte         | message                                                                     |

Les messages plus vieux que `--history-days` jours (30 par défaut) sont retirés au démarrage ; avec `--history-days 0`, rien n'est retiré.

**Journal des visites** (option `--visits`, v48) : comme l'historique, **une visite par ligne**, chaque ligne étant un petit JSON. Jamais d'adresse IP.

| Champ   | Type          | Ce qu'il contient                                                                                                                                                |
| ------- | ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `room`  | texte         | salon                                                                                                                                                            |
| `start` | nombre entier | arrivée en secondes depuis 1970 (c'est elle qui compte pour `--visits-days`)                                                                                     |
| `dur`   | nombre entier | durée de la connexion en secondes                                                                                                                                |
| `walk`  | nombre entier | secondes passées en promenade                                                                                                                                    |
| `v`     | texte         | empreinte du navigateur (10 caractères), différente de la clé du journal `presence.log` : sert à compter les visiteurs distincts et à fusionner les reconnexions |
| `name`  | texte         | pseudo du promeneur, seulement avec `--visits-names`                                                                                                             |

Les visites plus vieilles que `--visits-days` jours (365 par défaut) sont retirées au démarrage puis toutes les 6 heures, avec les lignes illisibles ; avec `--visits-days 0`, rien n'est retiré.

**`presence_visits_keys.json`** (option `--visits-keys`, v48) : les clés du journal des visites, écrites par la commande `visits-key`.

| Champ   | Type  | Ce qu'il contient                                                                                                                                                                                                           |
| ------- | ----- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rooms` | objet | pour chaque salon : `salt` (sel tiré au hasard), `hash` (empreinte SHA-256 du sel suivi de la clé en majuscules, sans tirets ni espaces), `added` (création, en secondes depuis 1970). La clé elle-même n'est jamais écrite |

**`presence_radios.json`** (option `--radios`, 1.10.34) : une **liste** d'adresses de flux radio (`https://…`), écrite à la main et relue sans relancer le serveur (§ 10.25). Le serveur lit le titre du morceau de ces flux seulement ; toute autre adresse demandée par une page reste sans titre.

**`presence_creators.json`** (option `--creators`, v51) : les créateurs accueillis, écrit à la main et relu sans relancer le serveur (§ 10.10). Un objet `{"creators": [...]}` ; pour chaque créateur :

| Champ        | Type            | Ce qu'il contient                                                                                                                                            |
| ------------ | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `id`         | texte           | identifiant unique : lettres, chiffres, `-` et `_`, 32 au plus                                                                                               |
| `prefix`     | texte           | préfixe de ses salons, sans point ; absent = `id` ; `""` = l'hôte, qui garde tous les salons n'appartenant à aucun créateur (une seule entrée)               |
| `origins`    | liste de textes | origines de ses pages (`https://alice.example`, `null` pour une page ouverte depuis le disque et pour le viewer, écrit entre guillemets ; sans guillemets, il est ignoré avec un avertissement) ; une origine n'appartient qu'à un créateur |
| `maxWalkers` | nombre entier   | promeneurs au plus sur tous ses salons ; `0` ou absent = seulement les limites générales                                                                     |
| `maxRooms`   | nombre entier   | salons ouverts en même temps au plus ; `0` ou absent = sans limite propre                                                                                    |
| `off`        | booléen         | `true` : suspendu, ses nouvelles connexions sont refusées                                                                                                    |
| `note`       | texte           | note libre de l'hôte, ignorée par le serveur                                                                                                                 |

## 11.11 Noms en anglais depuis la v43

Pour que tous les noms soient dans la même langue, la v43 a mis en anglais les derniers noms français : options des outils, valeurs dans les fichiers JSON et paramètres d'adresse. **Les anciens noms restent acceptés** : les commandes, les fichiers et les liens déjà écrits continuent de marcher. Un ancien nom est remplacé par le nouveau à la lecture ; quand un outil réécrit un fichier, il écrit le nouveau. `--update` garde tel quel un champ que l'on ne change pas : un ancien `tileMaxMo` reste donc dans `NOM.config.json`, et la page le lit toujours.

| Où                                     | Ancien nom                                                         | Nouveau nom                                                    |
| -------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------- |
| `glb2html.py`                          | `--maj`                                                            | `--update`                                                     |
| `glb2html.py`                          | `--tile-max-mo`, `--tile-max-tri`                                  | `--tile-max-mb`, `--tile-max-triangles`                        |
| `glb2html.py`                          | `--zone-marker discret`, `portee`, `aucun`                         | `--zone-marker dot`, `range`, `none`                           |
| `glb2html.py`                          | `--profile perso`                                                  | `--profile private`                                            |
| `glb2tiles.py`                         | `--budget-tri`, `--ov-budget-tri`                                  | `--budget-triangles`, `--ov-budget-triangles`                  |
| `glb2tiles.py`                         | `--entier-poids`, `--entier-etendue`                               | `--whole-weight`, `--whole-extent`                             |
| `glb2tiles.py`                         | `--seuil`, `--seuil-tri`, `--aberrant`                             | `--threshold`, `--threshold-triangles`, `--outlier`            |
| `glb2tiles.py`                         | `--exclure`, `--exclure-max-tri`, `--exclure-max-meshes`           | `--exclude`, `--exclude-max-triangles`, `--exclude-max-meshes` |
| `glb2tiles.py`                         | `--sans-references`, `--sans-vue-ensemble`, `--vue-ensemble-seule` | `--no-refs`, `--no-overview`, `--overview-only`                |
| `glb2tiles.py`                         | `--ov-seuil`, `--ov-seuil-max`, `--ov-terrain-pas`                 | `--ov-threshold`, `--ov-threshold-max`, `--ov-terrain-step`    |
| `glb2tiles.py`                         | `--bloc`, `--forcer`, `--sortie`                                   | `--block`, `--force`, `--output`                               |
| `oar2glb.py`                           | `--reperes`, `--terrain-seul`, `--sortie`                          | `--markers`, `--terrain-only`, `--output`                      |
| `oar2glb.py`                           | `--terrain oui`, `--terrain non`                                   | `--terrain yes`, `--terrain no`                                |
| `glb-stats.py`                         | `--bloc`, `--sortie`                                               | `--block`, `--output`                                          |
| `extraire_batiments.py` (1.6.3)        | `--filtre`, `--min-parties`, `--boite`                             | `--filter`, `--min-parts`, `--box`                             |
| `extraire_batiments.py` (1.6.3)        | `--voisin`, `--rayon`, `--rayon-nom`, `--parties-voisin`           | `--neighbor`, `--radius`, `--name-radius`, `--neighbor-parts`  |
| `extraire_batiments.py` (1.6.3)        | `--groupe`, `--nom`, `--tous`, `--exclure`, `--limite`             | `--group`, `--name`, `--all`, `--exclude`, `--limit`           |
| `extraire_batiments.py` (1.6.3)        | `--simuler`, `--oui`, `--fusionner`, `--sol`                       | `--dry-run`, `--yes`, `--merge`, `--ground`                    |
| `extraire_batiments.py` (1.6.3)        | `--sortie`, `--sans-cache`, `--vider-cache`                        | `--output`, `--no-cache`, `--clear-cache`                      |
| `iar2oar.py` (1.6.4)                   | `--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`   | `--list`, `--filter`, `--no-nested`, `--margin`, `--output`    |
| `gen_reference.py` (v44)               | `--outils`, `--sortie`, `--verifier`                               | `--tools`, `--output`, `--check`                               |
| `verif_trad.py` (v44)                  | `--glossaire`                                                      | `--glossary`                                                   |
| `NOM.config.json`                      | `tileMaxMo`, `tileMaxTri`                                          | `tileMaxMB`, `tileMaxTriangles`                                |
| `NOM.config.json`, `NOM.reglages.json` | `zoneMarker` : `discret`, `portee`, `aucun`                        | `dot`, `range`, `none`                                         |
| `NOM.config.json`, `NOM.reglages.json` | `profile` : `perso`                                                | `private`                                                      |
| `NOM.tiles.json`                       | `budgetMo`, `wholeWeightMo`, `thresholdMo`                         | `budgetMB`, `wholeWeightMB`, `thresholdMB`                     |
| adresse de la page                     | `?rayon=`                                                          | `?radius=`                                                     |
| adresse du viewer                      | `?tuiles=`                                                         | `?tiles=`                                                      |

Les deux outils de développement (`gen_reference.py`, `verif_trad.py`) ont suivi en v44, et les messages de `--update` commencent par `[update]`. Restent tels quels : `--analyse` (aussi de l'anglais britannique) et les valeurs qui sont des noms d'objets, comme `door, porte`. Dans l'aide des outils, les noms d'exemple des valeurs sont aussi en anglais (`FILE`, `PATH`, `NAME`, `DEGREES`, `SHELL.html`). L'historique (`CHANGELOG.fr.md`, `HISTORIQUE.md`) garde les noms de l'époque.

## 11.12 Fichiers JSON d'une région modulaire

Pour une page `Region.html` produite par `--modular` (ou par « Exporter la structure modulaire (.zip) » du viewer), le dossier contient :

Ces fichiers sont ceux d'une région à coquille propre (`--modular`). Pour plusieurs régions dans un même dossier avec **une seule** coquille, voir « Coquille unique pour plusieurs régions » plus bas.

| Fichier              | Rôle                                                                                    | Relu à chaque F5 |
| -------------------- | --------------------------------------------------------------------------------------- | ---------------- |
| `Region.html`        | coquille identique pour toutes les régions, elle déduit ses fichiers de son nom         | non              |
| `Region.glb`         | le modèle                                                                               | non              |
| `Region.config.json` | réglages de **rendu de la page** (voir plus bas)                                        | oui              |
| `Region.zones.json`  | zones, portails, arrivées                                                               | oui              |
| `zones.json`         | zones de secours, communes aux pages du dossier qui n'ont pas leur propre `.zones.json` | oui              |
| `lib/three-0.160.0/` | three.js, Draco, Meshopt, partagés par toutes les pages du dossier                      | non              |

### 11.12.1 Quel fichier de zones est lu

Dans l'ordre, et on s'arrête au premier qui donne une liste JSON valide :

1. `Region.zones.json`
2. `zones.json` du même dossier, **seulement si** le premier est absent, inaccessible (erreur HTTP) ou n'est pas une liste
3. sinon : aucune zone

Il n'y a **pas de fusion** : dès que `Region.zones.json` est lu, `zones.json` est ignoré. Un `zones.json` posé à côté d'une région qui a déjà son `.zones.json` n'a donc aucun effet.

Les zones marquées **privées** sont retirées à la lecture, dans l'un comme dans l'autre fichier, sauf si `profile` vaut `private` dans `Region.config.json`.

### 11.12.2 Region.config.json : le rendu de la page, pas le viewer

C'est le dictionnaire de réglages que la page lit au démarrage (le même que celui intégré dans une page autonome). Il est **à plat**. La liste complète de ses champs, avec leur type, leur valeur par défaut, leur rôle et l'option qui les règle, est au **§ 11.3** ; un exemple complet est dans `docs/samples/region.config.sample.json`.

`zones` y est **toujours vide** (`[]`) et `zonesLive` toujours vide : en modulaire, les zones sont uniquement dans `Region.zones.json`.

Le viewer ne lit jamais ce fichier : il travaille avec son propre fichier de réglages (ci-dessous).

### 11.12.3 `.reglages.json` et `.config.json` n'ont pas la même structure

`<nom>.reglages.json` est l'état de travail du viewer (« Enregistrer dans un fichier »). Il est **imbriqué** :

```
{ v, file, saved,
  cfg:     { rotate, hole, holeFade, ..., mapUrl, guide, ignoreViz },
  camera:  { camDir, target, zoom },
  zones:   [ ...toutes les zones, privées comprises ],
  profile, thisReg: { fiche de cette région pour la carte },
  cmd:     { script, glb, dest, mapPage } }
```

|              | `<nom>.reglages.json` (viewer)                 | `<page>.config.json` (page)              |
| ------------ | ---------------------------------------------- | ---------------------------------------- |
| Structure    | imbriquée (`cfg`, `camera`, ...)               | à plat                                   |
| Caméra       | sous-objet `camera`                            | à la racine (`camDir`, `target`, `zoom`) |
| Zones        | toutes, privées comprises                      | toujours vide                            |
| Carte        | seulement la fiche de cette région (`thisReg`) | carte complète résolue (`map`)           |
| Propre à lui | `guide`, `ignoreViz`, `cmd`, `thisReg`         | `seaSize`, `version`                     |
| Écrit par    | le viewer                                      | `glb2html.py`                            |
| Lu par       | le viewer, `glb2html.py --settings`            | la page exportée                         |

La conversion ne va que dans un sens :

```
<nom>.reglages.json  ->  glb2html.py --settings  ->  <page>.config.json + <page>.zones.json
```

Un `.config.json` ne peut pas être donné à `--settings` (le script cherche la clé `cfg` et refuse le fichier), ni rechargé dans le viewer (« fichier de réglages non reconnu »). Pour garder ses réglages, il faut donc conserver le `.reglages.json` : le `.config.json` n'en est qu'un produit dérivé.

### 11.12.4 Quel fichier modifier, et ce qui l'écrase

| Je veux changer...                    | Je modifie / je lance                                                | Ce qui peut l'écraser ensuite                                               |
| ------------------------------------- | -------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| un réglage de rendu (vagues, ciel...) | `--config-only` (voir ci-dessous), ou `Region.config.json` à la main | tout nouveau `--modular` ou `--config-only` réécrit `Region.config.json`    |
| une zone                              | `Region.zones.json` à la main, ou **Exporter zones (.json)** (§ 6.16)  | `--modular` avec `--zones` ou `--settings` ; `--config-only` avec `--zones` |
| l'état de travail du viewer           | **Enregistrer dans un fichier**                                      | rien (c'est la source)                                                      |

Sans `--zones` ni `--settings`, un `Region.zones.json` déjà présent (modifié à la main, par exemple) n'est pas écrasé. Dès qu'une source de zones est donnée, il est réécrit.

Changer un réglage sans toucher au `.glb`, à la coquille ni aux zones :

```
python glb2html.py --settings "Region-final.glb" --config-only --wave 2 -o "Region.html"
```

Les options de la ligne de commande l'emportent sur le `.reglages.json`. Les visiteurs voient le changement à leur prochain rechargement.

### 11.12.5 `NOM.scenes.json` : les scènes du DJ (1.15.72)

Fichier facultatif, à côté de `NOM.zones.json` ; il sert à la fenêtre DJ de la page avec coquille commune (`MANUEL.md` § 5.20, `TUTO_DJ.md` § 3.7 et 5.6). Une liste de scènes :

```json
[
 { "name": "1 Intro", "do": ["light @plateau off", "light projo-face off"] },
 { "name": "2 Spectacle", "do": ["light projo-face on", "wait 2", "light @plateau on", "perm scene start"] }
]
```

| Clé    | Type            | Règle                                                                       |
| ------ | --------------- | --------------------------------------------------------------------------- |
| `name` | texte           | 40 caractères au plus ; sans nom, la scène s'appelle « Scène N »            |
| `do`   | liste de textes | 200 commandes au plus, une par ligne de texte ; `#` commence un commentaire |

- 32 scènes au plus ; les suivantes sont ignorées.
- Commandes : `light ZONE|Z1,Z2|@GROUPE on|off`, `radio ZONE on|off`, `perm ZONE start|stop` (aussi `attente`, `video`, `lancer`, `arreter`), `live ZONE pause|resume|stop`, `mute on|off`, `wait SECONDES` (de 0 à 86 400) ; `light @os on|off` (lumières de l'OAR, 1.15.85), `night on|off` (ou `nuit` : nuit imposée à tous, ou choix rendu à chacun, 1.15.87), `day on|off` (ou `jour` : jour imposé à tous, ou choix rendu, 1.17.34).
- Réglages d'un projecteur (1.17.26) : `light CIBLE color NOM|RRGGBB strength 5..2000 sweep on|off|reset speed 0.05..50`, un ou plusieurs à la suite, ou `light CIBLE reset` ; détail : `TUTO_DJ.md` § 7.2.
- Un fichier absent, illisible ou qui n'est pas une liste donne « aucune scène », sans message.

## 11.13 `NOM.lights.json` : les lumières de l'OAR (1.15.81)

`oar2glb.py` l'écrit à côté du GLB (même nom que l'OAR), **seulement si l'OAR a des prims qui éclairent ou des objets en fullbright** (1.15.100) ; il retire l'ancien au début de chaque conversion. `oars2site.py` le copie dans le dossier de la région du site (`NOM/NOM.lights.json`), en GLB seul comme en tuiles, et le retire si la région reconvertie n'en a plus. `oar2glb.py --lights-only` (1.15.90) le réécrit sans refaire la conversion. **La page avec coquille commune le lit** (1.15.85, `MANUEL.md` § 5.26) : les lumières les plus proches du visiteur sont allumées (dix par défaut, clé `oarMaxLights`), et la prim qui porte chacune brille ; les objets de `bright` sont dessinés sans éclairage. En tuiles aussi (1.15.105) : un objet brille dès que sa tuile est chargée. Il peut se retoucher à la main (couleur, intensité, portée, retirer une fiche) ; une nouvelle conversion ou `--lights-only` l'écrase. Format figé : `version` 1, les clés nouvelles s'ajoutent sans changer les anciennes.

```json
{
 "version": 1,
 "generator": "oar2glb 1.15.100 (10/12/2026)",
 "frame": "gltf",
 "lights": [
  { "name": "Lanterne", "uuid": "…", "position": [144.068, 23.664, -124.368], "color": [1.0, 0.8, 0.5],
    "intensity": 1.0, "radius": 8.0, "falloff": 2.0, "cutoff": 0.0, "invisible": false, "faces": [5] },
  { "name": "Projo", "uuid": "…", "position": [100.0, 25.0, -98.0], "color": [1.0, 1.0, 1.0],
    "intensity": 1.0, "radius": 20.0, "falloff": 0.5, "cutoff": 0.0, "invisible": false,
    "projector": { "fov": 1.0, "focus": 3.0, "ambiance": 0.25, "texture": "…", "direction": [0.0, 0.0, -1.0] } }
 ],
 "bright": [
  { "name": "Globe", "uuid": "…", "position": [120.5, 26.1, -110.2], "faces": [0] }
 ]
}
```

| Clé         | Type                  | Ce qu'elle contient                                                                                                              |
| ----------- | --------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `version`   | nombre entier         | version du format (1)                                                                                                            |
| `generator` | texte                 | outil et version qui ont écrit le fichier                                                                                        |
| `frame`     | texte                 | `gltf` : le repère du GLB (X, Z, -Y d'OpenSim, en mètres ; Y est la hauteur)                                                     |
| `lights`    | liste                 | une fiche par prim qui éclaire ; les objets hors région (même règle que pour le GLB) n'y sont pas ; liste vide (`[]`) quand le fichier n'a que des objets de `bright` |
| `name`      | texte                 | nom de la prim dans l'OAR                                                                                                        |
| `uuid`      | texte                 | UUID de la prim                                                                                                                  |
| `position`  | liste de 3 nombres    | position de la prim, repère du GLB                                                                                               |
| `color`     | liste de 3 nombres    | rouge, vert, bleu de 0 à 1                                                                                                       |
| `intensity` | nombre                | intensité d'OpenSim (de 0 à 1) ; jusqu'à 3 pour une lampe réglée dans la page (1.16.88) |
| `radius`    | nombre                | portée en mètres                                                                                                                 |
| `falloff`   | nombre                | atténuation d'OpenSim (de 0 à 2)                                                                                                 |
| `cutoff`    | nombre                | valeur d'OpenSim, gardée telle quelle                                                                                            |
| `invisible` | oui / non             | la prim est invisible (elle est retirée du GLB, sauf `--keep-invisible`) ; la lumière existe quand même                         |
| `projector` | objet                 | seulement pour un projecteur : `fov` (angle en radians), `focus`, `ambiance`, `texture` (UUID de l'image projetée), `direction` (axe -Z de la prim, repère du GLB ; le sens réel du faisceau reste à vérifier sur un vrai OAR) |
| `faces`     | liste de nombres      | 1.15.88 : faces de la prim (0 à 8) en fullbright ou en glow dans l'OAR, celles qui brillent dans la page quand la lumière est allumée ; `[]` : aucune (rien ne brille) ; absente (fichier plus ancien, ou faces illisibles) : la page fait briller la face tournée vers le bas |
| `flicker`   | oui                   | 1.15.235, facultative : lumière d'une flamme (une partie du même objet lié, à 1,5 m au plus, joue une animation de texture par vignettes) ; la page la fait vaciller (`MANUEL.md` § 5.26) ; absente : lumière fixe |
| `night` | oui | 1.15.271, facultative : lampe qu'un script commande selon le soleil ; la page l'allume la nuit et l'éteint le jour (`MANUEL.md` § 5.26) ; absente : lumière permanente |
| `nightColor`, `dayColor` | listes de 3 nombres | 1.15.271, facultatives, avec `night` : couleur que le script donne à la lampe allumée et à la lampe éteinte (rouge, vert, bleu de 0 à 1) |
| `click` | oui / non | 1.16.16, facultative : lampe qu'un clic allume et éteint ; `true` : allumée dans l'OAR, `false` : éteinte. Intensité, portée et couleur sont celles de la lampe allumée |
| `tap` | liste de `{"n", "p"}` | 1.16.16, avec `click` : nom et place (repère du GLB) des parties à cliquer ; depuis la 1.16.40, aussi celles d'un interrupteur dans un autre objet |
| `off` | oui | 1.16.88, facultative : lampe éteinte depuis la page (`MANUEL.md` § 5.26) ; absente : allumée. La page lit une portée jusqu'à 60 m |
| `bright`    | liste                 | 1.15.100, facultative : une fiche par prim visible en fullbright qui ne porte pas de lumière : `name`, `uuid`, `position` (comme pour une lumière) et `faces` (faces en fullbright seulement ; un glow seul ne compte pas) ; la page dessine ces faces sans éclairage, de jour comme de nuit (`MANUEL.md` § 5.26) ; absente : aucun objet de ce genre |

Lu dans l'OAR (code d'OpenSim) : la lumière dans le XML de la prim (`LightEntry` et ses valeurs), sinon dans le paramètre supplémentaire 0x20 ; le projecteur seulement dans le paramètre 0x40. Un projecteur sans lumière allumée n'éclaire pas : il n'est pas écrit.

## 11.14 `NOM.particles.json` : les particules de l'OAR (1.15.240)

`oar2glb.py` l'écrit à côté du GLB (même nom que l'OAR), avec le dossier `NOM.particles/` des textures, **seulement si l'OAR a des systèmes de particules** ; sinon il retire les anciens. `oars2site.py` les copie dans le dossier de la région du site et les retire si la région reconvertie n'en a plus. `oar2glb.py --particles-only` les réécrit sans refaire la conversion ; `--no-particles` ne les écrit pas. **La page le lit** depuis la 1.15.243 (`MANUEL.md` § 3.4) ; une page autonome le contient, avec ses images (1.15.275, `MANUEL.md` § 6.18). Format figé : `version` 1.

Le bloc `<ParticleSystem>` de chaque prim est décodé comme le fait la visionneuse Second Life (`indra/llmessage/llpartdata.cpp`) : ce sont les valeurs qu'OpenSim envoie à la visionneuse, pas celles du script.

```json
{
 "version": 1,
 "generator": "oar2glb 1.15.240 (17/12/2026)",
 "frame": "gltf",
 "sources": [
  { "name": "Feu de camp", "uuid": "…", "position": [120.5, 22.1, -80.3], "rotation": [0.0, 0.0, 0.0, 1.0],
    "pattern": "explode", "burstRate": 0.0781, "burstCount": 2, "burstRadius": 0.0, "speed": [0.2, 0.0117], "angle": [0.0, 0.0],
    "newAngle": false, "objectRelative": false, "srcMaxAge": 0.0, "startAge": 0.0, "omega": [0.0, 0.0, 0.0], "accel": [0.0, 0.2, 0.0],
    "maxAge": 6.8984, "startColor": [0.2, 0.0, 0.0, 0.0], "endColor": [1.0, 1.0, 1.0, 0.0], "startScale": [0.0, 0.0], "endScale": [2.1875, 2.1875],
    "flags": ["interpColor", "interpScale", "wind", "emissive"], "texture": "8a3e…-….png" }
 ]
}
```

| Clé              | Type                 | Ce qu'elle contient                                                                                                                            |
| ---------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`        | nombre entier        | version du format (1)                                                                                                                          |
| `generator`      | texte                | outil et version qui ont écrit le fichier                                                                                                      |
| `frame`          | texte                | `gltf` : le repère du GLB (X, Z, -Y d'OpenSim, en mètres ; Y est la hauteur)                                                                   |
| `sources`        | liste                | une fiche par prim qui émet des particules ; les objets hors région (même règle que pour le GLB) et les systèmes illisibles n'y sont pas       |
| `name`, `uuid`   | texte                | nom et UUID de la prim                                                                                                                         |
| `position`       | liste de 3 nombres   | position de la prim, repère du GLB                                                                                                             |
| `rotation`       | liste de 4 nombres   | rotation de la prim dans le monde (racine × locale pour une partie liée), quaternion x, y, z, w du repère du GLB ; l'axe Z local d'OpenSim (direction des motifs `angle` et `cone`) y devient l'axe Y local |
| `pattern`        | texte                | `drop` (sans vitesse), `explode` (dans toutes les directions), `angle` (dans un plan), `cone`, `cone_empty`, `none`                            |
| `burstRate`      | nombre               | secondes entre deux salves (0,01 au moins)                                                                                                     |
| `burstCount`     | nombre entier        | particules par salve                                                                                                                           |
| `burstRadius`    | nombre               | distance de départ à la source, en mètres                                                                                                      |
| `speed`          | liste de 2 nombres   | vitesse de départ, minimale et maximale (m/s)                                                                                                  |
| `angle`          | liste de 2 nombres   | angles intérieur et extérieur des motifs `angle` et `cone` (radians)                                                                          |
| `newAngle`       | oui / non            | angles au sens « nouveau » de la visionneuse ; non : l'ancien calcul (une rotation de plus de l'angle extérieur)                             |
| `objectRelative` | oui / non            | vitesse et accélération dans le repère de la prim (drapeau de la source)                                                                       |
| `srcMaxAge`      | nombre               | durée de vie de la source en secondes ; 0 : sans fin                                                                                          |
| `startAge`       | nombre               | âge de la source au départ (secondes)                                                                                                          |
| `omega`          | liste de 3 nombres   | rotation du système (rad/s), repère du GLB                                                                                                     |
| `accel`          | liste de 3 nombres   | accélération des particules (m/s²), repère du GLB                                                                                             |
| `maxAge`         | nombre               | durée de vie d'une particule (secondes)                                                                                                        |
| `startColor`, `endColor` | listes de 4 nombres | rouge, vert, bleu, opacité de 0 à 1, au début et à la fin de la vie                                                                   |
| `startScale`, `endScale` | listes de 2 nombres | largeur et hauteur en mètres, au début et à la fin                                                                                    |
| `flags`          | liste de textes      | `interpColor`, `interpScale`, `bounce`, `wind`, `followSrc`, `followVelocity`, `targetPos`, `targetLinear`, `emissive`, `beam`, `ribbon`       |
| `glow`           | liste de 2 nombres   | facultative : éclat au début et à la fin (0 à 1)                                                                                               |
| `blend`          | liste de 2 nombres   | facultative : mélange source et destination (codes de la visionneuse ; sans la clé : alpha normal)                                            |
| `texture`        | texte ou `null`      | fichier PNG dans `NOM.particles/` (côté 256 pixels au plus, transparence gardée) ; `null` : pas de texture, ou texture absente de l'OAR ou illisible (la page prendra sa texture par défaut, comme la visionneuse) |
| `target`         | liste de 3 nombres   | facultative : position de l'objet cible quand c'est un autre objet de l'OAR ; sans la clé : la cible est la source elle-même (cible absente ou égale à la prim, comme dans la visionneuse) |

## 11.15 `NOM.doors.json` : les portes et tiroirs de l'OAR (1.15.272)

`oar2glb.py` l'écrit à côté du GLB (même nom que l'OAR), **seulement si un script de l'OAR ouvre quelque chose** ; sinon il retire l'ancien. `oars2site.py` le copie dans le dossier de la région du site et le retire si la région reconvertie n'en a plus. `oar2glb.py --doors-only` et `oars2site.py --doors-only` le réécrivent sans refaire la conversion ; `--no-doors` ne l'écrit pas. La page le lit à côté du GLB (`MANUEL.md` § 5.28) ; une page autonome le contient (1.15.275). Format figé : `version` 1.

```json
{"version": 1, "generator": "oar2glb 1.15.273 (22/12/2026)", "frame": "gltf", "doors": [
{"d":0.5,"moves":[{"parts":[{"n":"Porte","p":[10,30,-20]}],"c":[10,30,-20],"k":[[0,0,0,0,0,0,0,1],[0.5,0,0,0,0,-0.707107,0,0.707107]]}],"touch":[{"n":"Porte","p":[10,30,-20]}],"close":3}
]}
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `version` | nombre entier | version du format (1) |
| `generator` | texte | outil et version qui ont écrit le fichier |
| `frame` | texte | `gltf` : le repère du GLB (X, Z, -Y d'OpenSim, en mètres ; Y est la hauteur) |
| `doors` | liste | une fiche par porte ou tiroir ; les objets hors région n'y sont pas |
| `d` | nombre | durée de l'ouverture, en secondes |
| `moves` | liste | un mouvement par battant : `parts` (les parties déplacées, chacune avec son nom `n` et sa position `p`), `c` (le pivot) et `k` (les étapes) |
| `k` | liste de listes | étapes de 8 nombres : temps en secondes, déplacement x, y, z en mètres, rotation x, y, z, w (quaternion) autour du pivot ; axes du monde, à partir de la porte fermée |
| `touch` | liste | facultative : parties à cliquer (`n`, `p`) |
| `bump` | oui | facultative : s'ouvre au contact |
| `near` | liste | facultative : s'ouvre à l'approche ; chaque point a sa position `p` et son rayon `r` en mètres |
| `zones` | liste | facultative : boîtes invisibles qui l'ouvrent quand on les traverse : centre `p`, rotation `q`, demi-tailles `h` |
| `close` | nombre | facultative : secondes avant la fermeture automatique ; absente : la porte reste ouverte |
| `snd` | objet | facultative (1.16.6) : bruit à l'ouverture (`open`) et à la fermeture (`close`), chacun `[id, volume]` ; `id` : une clé de `sounds`, ou un texte vide pour un bruit de porte ordinaire, joué par la page |
| `sounds` | objet | facultative (1.16.6), à la racine : les sons cités, clé de 8 caractères et contenu du fichier OGG ou WAV en base64 ; 300 Ko au plus par son, 1,5 Mo pour la région |

Une partie est retrouvée dans le GLB par son nom et sa position, à 1 cm près.

**Les mêmes portes dans le GLB** (1.16.8) : `extras.oarDoor` sur les nœuds, et `asset.extras.doorSounds` (mêmes sons que `sounds`) dans l'en-tête du GLB ou de la tuile. Clés de `extras.oarDoor` : `k` (nom de la porte pour le salon), `d` (durée), `m` (mouvement du nœud dans son propre repère : pivot `c`, étapes `s` de 8 nombres comme `k` ci-dessus), `t` (1 : partie à cliquer) ; le premier nœud qui bouge porte aussi `close`, `snd`, `bump`, `near` et `zones`, dans son repère.

**Les places assises dans le GLB** (1.16.10) : `extras.sits` sur les nœuds, 32 places au plus : `p` (place, en mètres) et `f` (direction du regard), dans le repère du nœud, sans son échelle.

## 11.16 `extras.kfm` dans le GLB : les mouvements programmés (1.15.269)

Ce n'est pas un fichier : `oar2glb.py` l'écrit dans le nœud de l'objet, à l'intérieur du GLB, et `glb2tiles.py` le garde dans les tuiles. La page rejoue le mouvement (`MANUEL.md` § 3.4) ; un autre lecteur de GLB l'ignore.

```json
{ "name": "Pompe", "extras": { "kfm": { "d": 4.0, "k": [[0, 0, 0, 0, 0, 0, 0, 1], [2, 0, 0.5, 0, 0, 0, 0, 1], [4, 0, 0, 0, 0, 0, 0, 1]] } } }
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `d` | nombre | durée d'un cycle, en secondes |
| `k` | liste de listes | étapes de 8 nombres : temps en secondes, déplacement x, y, z, rotation x, y, z, w (quaternion), dans le repère du nœud, à partir de sa pose dans le fichier |
| `c` | liste de 3 nombres | facultative : centre de rotation, quand ce n'est pas l'origine du nœud |

## 11.17 `categories.json` : catégories et descriptions de la carte (1.15.276)

Facultatif, à côté de `regions.json`. `categories_carte.py` l'écrit depuis un tableau Excel (`MANUEL.md` § 9.23) ; `carte.html` le lit. Absent ou illisible : la carte marche sans catégories.

```json
{ "version": 1, "regions": { "atoll": { "cat": ["Island", "Nature"], "by": "Klaatou", "desc": { "fr": "Un lagon.", "en": "A lagoon." } } } }
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `version` | nombre | 1 |
| `regions` | objet | une entrée par région ; la clé est son dossier (`Region` dans `index.html?region=Region/Region`), en minuscules |
| `cat` | liste de textes | catégories, en anglais ; la page traduit celles qu'elle connaît ; `To Check` devient « À classer » |
| `by` | texte | facultatif : créateur, 80 caractères au plus |
| `desc` | objet | facultatif : `fr` et `en`, 800 caractères au plus chacun, affichés comme du texte |

## 11.18 `NOM.teleports.json` : les panneaux de téléportation de l'OAR (1.16.25)

`oar2glb.py` l'écrit à côté du GLB, **seulement si un téléporteur de l'OAR reste dans la région** ; sinon il retire l'ancien. `oars2site.py` le copie dans le dossier de la région du site. `--teleports-only` (les deux outils) refait ce seul fichier. Il peut se modifier à la main ; une nouvelle conversion l'écrase.

```json
{"version": 1, "generator": "oar2glb 1.16.25 (25/12/2026)", "frame": "gltf", "teleports": [
{"n":"Unicorn temple","at":[120,24,-88],"to":[181,22,-127],"f":[1,0,0]},
{"n":"Central Plaza","at":[83,23,-114],"to":[150,23,-100],"f":[0.7071,0,-0.7071],"tap":[{"n":"Central Plaza","p":[83,23,-114]}]}
]}
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `version` | nombre entier | version du format (1) |
| `frame` | texte | `gltf` : le repère du GLB (X, Z, -Y d'OpenSim, en mètres ; Y est la hauteur) |
| `teleports` | liste | une fiche par panneau, ou par bouton |
| `n` | texte | facultative : nom montré dans la fenêtre Arrivées ; absente : « Panneau » et la position |
| `no` | nombre entier | facultative (1.16.26) : numéro du bouton, ajouté au nom (« Alpha Centauri n° 7 », ou « Panneau n° 7 » sans `n`) |
| `at` | liste de 3 nombres | place du panneau |
| `to` | liste de 3 nombres | arrivée |
| `f` | liste de 3 nombres | facultative : direction du regard à l'arrivée |
| `tap` | liste | facultative : parties à cliquer (`n`, `p`) ; absente : siège-téléporteur, que la page reconnaît dans le GLB |
| `in` | oui | facultative : passage où l'on entre au lieu de cliquer ; pas dans la liste |
| `not` | liste | facultative (1.16.27), à côté de `teleports` : places assises lointaines du GLB (`n`, `p`) qui ne sont pas des téléporteurs ; la page n'y emmène pas |

## 11.19 `NOM.vehicles.json` : les véhicules de l'OAR (1.16.30)

`oar2glb.py` l'écrit à côté du GLB, **seulement si l'OAR a un objet à script de véhicule** ; sinon il retire l'ancien. `oars2site.py` le copie dans le dossier de la région du site. `--vehicles-only` (les deux outils) refait ce seul fichier. Il peut se modifier à la main ; une nouvelle conversion l'écrase.

```json
{"version": 1, "generator": "oar2glb 1.16.30 (26/12/2026)", "frame": "gltf", "vehicles": [
{"n":"Red bike","p":[120,24,-88],"t":"car","f":[1,0,0],"v":[2,15,30,60],"r":15,"a":0.9,"s":[120.2,24.7,-88],"seat":[119.55,24.15,-88],"d":[1,0,0],"snd":{"start":["1f2e3d4c",1],"loops":[[0,"5a6b7c8d",1],[15,"9e8f7a6b",1]]}}
], "sounds": {"1f2e3d4c": "T2dnUw..."}}
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `version` | nombre entier | version du format (1) |
| `frame` | texte | `gltf` : le repère du GLB (X, Z, -Y d'OpenSim, en mètres ; Y est la hauteur) |
| `vehicles` | liste | une fiche par véhicule |
| `n`, `p` | texte, liste de 3 nombres | partie qui désigne le véhicule : son nom et sa place |
| `t` | texte | `car`, `boat` ou `fly` |
| `f` | liste de 3 nombres | facultative : avant du véhicule |
| `v` | liste de nombres | facultative : vitesse de chaque rapport, en m/s ; absente : vitesses de la page |
| `r` | nombre | facultative : marche arrière, en m/s |
| `a` | nombre | facultative : temps de réponse du moteur, en secondes |
| `s`, `d` | listes de 3 nombres | facultatives : place du conducteur écrite dans le script, et direction de son regard |
| `seat` | liste de 3 nombres | facultative (1.16.31) : dessus de l'assise, une fois compté le déplacement du corps par l'animation de conduite ; passe avant `s` |
| `snd` | objet | facultative : `start` (son et volume) et `loops` (à partir de quelle vitesse, son, volume) |
| `sounds` | objet | facultative, à côté de `vehicles` : les sons, en base64 (4 Mo au plus par région) |

**Dans un GLB exporté** (1.16.32) : la même fiche, sans `n`, `p` ni `sounds`, est dans `scenes[0].extras.vehicle`, avec `version` à 1 ; places et directions dans le repère du fichier. Les sons sont dans `asset.extras.vehicleSounds`. À l'import, la page garde au plus 6 millions de caractères de sons importés.

## 11.20 `NOM.slides.json` et `NOM.slides/` : les objets qui changent d'image (1.16.36)

`oar2glb.py` les écrit à côté du GLB, **seulement si l'OAR a un tel objet** ; sinon il retire les anciens. `oars2site.py` les copie dans le dossier de la région du site. `--slides-only` (les deux outils) les refait seuls. Le fichier peut se modifier à la main ; une nouvelle conversion le réécrit. Les places sont dans le repère du GLB.

```json
{"version": 1, "generator": "oar2glb 1.16.36 (26/12/2026)", "frame": "gltf", "slides": [
{"tap": [{"n": "Tapis", "p": [100.0, 22.0, -90.0]}], "on": [{"n": "Tapis", "p": [100.0, 22.0, -90.0], "img": ["", "0a1b2c3d-0000-4000-8000-000000000001.jpg"]}]},
{"every": 10.0, "on": [{"n": "Ecran", "p": [120.0, 25.0, -90.0], "f": [1], "nf": 6, "img": ["", "0a1b2c3d-0000-4000-8000-000000000002.jpg", "0a1b2c3d-0000-4000-8000-000000000003.png"]}]}
]}
```

| Clé | Type | Rôle |
| --- | ---- | ---- |
| `every` | nombre | secondes par image : l'objet défile seul ; absente : au clic |
| `random` | booléen | facultative : ordre mélangé, le même pour tous |
| `tap` | liste | parties à cliquer (`n` : nom, `p` : place) : image suivante |
| `back` | liste | facultative : parties à cliquer : image précédente |
| `on` | liste | les parties qui changent, ensemble |
| `on[].n`, `on[].p` | texte, `[x, y, z]` | nom et place de la partie |
| `on[].f` | liste | facultative : numéros des faces ; absente : toutes |
| `on[].nf`, `on[].g` | nombre, liste | facultatives : nombre de faces de la partie, et repère d'une face dans une tuile compressée |
| `on[].img` | liste | fichiers de `NOM.slides/`, dans l'ordre ; `""` : l'image du GLB ; autant d'images pour chaque partie de `on` |

## 11.21 `NOM.effects.json` et `NOM.effects/` : les feux, fumées et fontaines au clic (1.16.41)

`oar2glb.py` les écrit à côté du GLB, **seulement si l'OAR a un tel objet** ; sinon il retire les anciens. `oars2site.py` les copie dans le dossier de la région du site. `--effects-only` (les deux outils) les refait seuls. Une fiche par partie ; les places sont dans le repère du GLB.

```json
{"version": 1, "generator": "oar2glb 1.16.41 (27/12/2026)", "frame": "gltf", "effects": [
{"n": "torch", "p": [74.0, 23.0, -233.0], "on": true, "particles": true, "sound": {"file": "0a1b2c3d-0000-4000-8000-000000000001.ogg", "gain": 1.0, "radius": 20.0}, "tap": [{"n": "torch", "p": [74.0, 23.0, -233.0]}]}
]}
```

| Clé | Type | Rôle |
| --- | ---- | ---- |
| `n`, `p` | texte, `[x, y, z]` | nom et place de la partie qui brûle, fume ou sonne |
| `on` | booléen | allumée dans l'OAR |
| `for` | nombre | facultative : effet bref, durée en secondes |
| `tap` | liste | parties à cliquer (`n` : nom, `p` : place) |
| `particles` | booléen ou objet | facultative ; `true` : source déjà dans `NOM.particles.json` ; objet : une source au même format, donnée par le script |
| `sound` | objet | facultative : `file` (fichier de `NOM.effects/`), `gain`, `radius` en mètres |
| `light` | objet | facultative : lampe commandée par un menu, au format de `NOM.lights.json` |
| `hide` | liste | facultative (1.16.42) : flammes dessinées, cachées quand le feu est éteint (`n`, `p`) |

## 11.22 `extras.pilote` dans le GLB : un objet rendu pilotable (1.16.49)

Ce n'est pas un fichier : la page l'écrit dans le nœud de l'objet, à l'export de la région, d'une tuile ou de l'objet seul, quand le créateur l'a rendu pilotable ou a réglé un véhicule de l'OAR (`MANUEL.md` § 5.30). Elle le relit à l'ouverture. Une fiche mal formée est ignorée. Blender la garde si **Custom Properties** est coché à l'export.

```json
{ "name": "Voiture", "extras": { "pilote": { "t": "car", "f": [1, 0, 0], "m": 40, "b": 1, "s": [0.4, 0.6, -0.3], "d": [1, 0, 0], "i": null } } }
```

| Clé | Type | Ce qu'elle contient |
| --- | --- | --- |
| `t` | texte | genre : `car`, `moto`, `boat`, `fly`, `heli` ou `sub` (`moto` et `heli` depuis la 1.16.53) |
| `f` | liste de 3 nombres | avant du véhicule, dans le repère de l'objet |
| `m` | nombre | vitesse maximale, en m/s, de 1 à 400 ; les rapports en viennent |
| `b` | 0 ou 1 | bruit du moteur |
| `s` | liste de 3 nombres, ou `null` | place du conducteur, dans le repère de l'objet ; `null` : place d'origine |
| `d` | liste de 3 nombres, ou `null` | direction du regard du conducteur ; seulement avec `s` |
| `i` | liste de 2 nombres, ou `null` | inclinaison du conducteur, en radians (1.16.51) ; seulement avec `s` |

## 11.23 `assistant.json` : l'assistant IA de la page d'accueil (1.16.60)

Écrit à la main, à côté de `assistant_server.py` ou donné par `--config`. Il contient des clés : ne jamais le publier. Exemple : `assistant.sample.json`. Installation : `PROCEDURES_SIMPLES.md` § 28.

| Clé | Type | Défaut | Ce qu'elle contient |
| --- | --- | --- | --- |
| `origins` | liste de textes | vide | adresses des sites autorisés à poser des questions ; obligatoire |
| `services` | liste d'objets | vide | les IA, dans l'ordre où les essayer (tableau suivant) |
| `scripts` | texte | vide | page écrite par `scripts_oar.py`, relative à ce fichier |
| `map` | texte | vide | carte des mondes (1.16.87) : adresse `https://...` ou dossier qui contient `regions.json` et `categories.json` ; vide : le premier site de `origins` qui les a |
| `perVisitorPerDay` | nombre | `10` | questions par visiteur et par jour |
| `perDay` | nombre | `300` | questions par jour, tous visiteurs réunis |
| `maxWaiting` | nombre | `4` | questions traitées en même temps ; au-delà, « occupé » |
| `log` | texte | vide | journal des questions, relatif à ce fichier ; vide : pas de journal |
| `guide` | objet | vide | 1.16.98 : Orbia, le guide IA (tableau plus bas) ; absent : aucune question d'Orbia n'est acceptée |

**`guide`**, lu par `orbia.py` et par l'assistant (`MANUEL.md` § 10.33) :

| Clé | Type | Défaut | Ce qu'elle contient |
| --- | --- | --- | --- |
| `key` | texte | vide | la clé donnée à `presence_server.py --guide-key`, 8 caractères au moins |
| `regions` | liste de textes | vide | noms des régions où va Orbia, comme sur la carte ; `"*"` : toutes |
| `presence` | texte | vide | adresse `wss://...` du serveur de présence ; nécessaire seulement avec `"*"` quand la carte montre plusieurs serveurs : la clé n'est envoyée qu'à celui-là |

**Une IA de `services`** :

| Clé | Type | Défaut | Ce qu'elle contient |
| --- | --- | --- | --- |
| `name` | texte | `?` | nom écrit dans la console |
| `url` | texte | (obligatoire) | adresse de l'IA, jusqu'à `/v1` ; elle doit parler comme OpenAI (`/chat/completions`) |
| `key` | texte | (absente) | clé du service. Vide, ou absente pour Groq et OpenRouter : l'IA est sautée. Absente pour une IA locale : elle est appelée sans clé |
| `model` | texte | `local` | nom du modèle |
| `perDay` | nombre | `0` | demandes par jour à cette IA ; `0` : sans limite |
| `memory` | nombre | `1500` | 1.17.8 : caractères de conversation et de souvenirs qu'Orbia donne à cette IA, en plus des 14 000 environ de chaque question (60 000 au plus ; `0` : aucun). Compter un jeton pour 3,5 caractères, dans la limite du contexte de l'IA et, en ligne, de son débit par minute |
| `timeout` | nombre | `60` | attente de la réponse, en secondes |
| `parallel` | nombre | `1` | demandes en même temps à cette IA |
| `extra` | objet | vide | champs ajoutés à la demande, propres au service : `max_tokens` (700 sans lui), `reasoning`, `reasoning_effort`, `chat_template_kwargs` |
