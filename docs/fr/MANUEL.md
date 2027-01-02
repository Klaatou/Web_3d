# Manuel de Web_3d (1.17.0)

> **Résumé.** Ce manuel suit le projet de bout en bout, thème par thème : pour commencer, avec le vocabulaire (chapitre 1), les outils (2), convertir un OAR (3), mesurer et découper une grosse région (4), le viewer et les zones (5), fabriquer la page (6), la page côté visiteur (7), les régions en tuiles (8), la carte des mondes (9), le serveur de présence (10), la référence des fichiers JSON (11), le dépannage (12) et, en annexe, ce que chaque version a apporté (13). Pour **toutes les options** des outils, avec leur effet et les valeurs par défaut de leurs paramètres, en français et en anglais : `docs/REFERENCE_OPTIONS.md` (générée depuis les outils par `gen_reference.py`). Pour **faire une tâche pas à pas** : `PROCEDURES.md`. Langue de la page et des outils : § 7.49, § 7.51 et § 7.50.

## 1. Pour commencer

Web_3d transforme une région OpenSim (sauvegarde `.oar`) en une **page web 3D** où l'on se promène avec un navigateur : on peut y voir les autres visiteurs, discuter, et traverser des portails vers d'autres endroits. Les visiteurs n'ont rien à installer.

### 1.1 Quelques mots du vocabulaire

| Mot | Ce que c'est |
| --- | --- |
| **Région** | un morceau de monde OpenSim (terrain, bâtiments, objets). Dans les noms de fichiers de ce manuel, `NOM` est le nom de ta région : `NOM.oar`, `NOM.glb`, `NOM.zones.json`… |
| **OAR** (`NOM.oar`) | la sauvegarde d'une région OpenSim. |
| **GLB** (`NOM.glb`) | un fichier de modèle 3D que les navigateurs savent afficher. `oar2glb.py` le fabrique à partir de l'OAR. |
| **Tuiles** | une région très lourde est découpée en morceaux (les tuiles), que la page charge au fur et à mesure de la promenade. |
| **Viewer** (`glb-viewer.html`) | une page que tu ouvres toi-même, avec ton `.glb` : elle sert à regarder le modèle, à régler son affichage (mer, rotation, caméra…), à poser les zones et à préparer la carte des mondes (chapitre 5). |
| **Zone** | un endroit du modèle auquel on attache quelque chose : un **point d'arrivée** (où apparaît le visiteur), un **portail** (qui mène à un autre endroit ou à une autre région), un panneau, un lien web, une commande Home Assistant, une image sur un mur, une zone privée. Les zones sont enregistrées dans `NOM.zones.json`. |
| **Page** | le fichier `.html` que les visiteurs ouvrent. Elle existe en deux formes (ci-dessous). |
| **Page autonome** | un seul fichier `.html` qui contient tout, le modèle compris. Simple à envoyer, mais il faut tout refaire à chaque changement. |
| **Page avec coquille** | la **coquille** est la page générique `index.html` : un lecteur commun qui sait afficher n'importe quelle région du dossier. Chaque région garde ses données dans des fichiers à côté (`NOM.glb`, `NOM.config.json`, `NOM.zones.json`) ; on l'ouvre par `index.html?region=NOM`. C'est la forme à préférer quand il y a plusieurs régions. |
| **Présence** | un serveur facultatif qui montre les autres visiteurs et porte le chat. |
| **Carte des mondes** | une page (`carte.html`) qui présente les régions d'un site et mène à chacune. |

### 1.2 Trois chemins

| Chemin | Pour qui | Où |
| --- | --- | --- |
| **Paquet prêt à l'emploi** (`galerie-photos.zip`, `region-simple.zip`, `salle-concert.zip`) | essayer sans rien fabriquer | page des versions du dépôt GitHub ; `GUIDE.md` § 1.1 |
| **De l'OAR à la page** | avoir sa propre région dans une page | chapitres 3 (convertir), 5 (viewer et zones), 6 (page) |
| **Les outils un par un** | régions lourdes, site de plusieurs régions, carte, présence | chapitres 2 et 4 à 10 |

`GUIDE.md` raconte le chemin dans l'ordre, tâche après tâche ; `PROCEDURES.md` donne les procédures pas à pas ; ce manuel est la description complète, thème par thème.

### 1.3 Où chercher

Pour retrouver un document ou une procédure, voir `INDEX.md`.

| Je veux… | Chapitre |
| --- | --- |
| savoir à quoi sert chaque fichier de `dist` | 2 |
| convertir un OAR en `.glb` | 3 |
| mesurer ou découper une région énorme | 4 |
| régler le modèle et poser arrivées, portails, panneaux, liens, images | 5 |
| fabriquer ou mettre à jour la page | 6 |
| savoir ce que le visiteur peut faire (touches, vol, chat…) | 7 |
| charger une région en tuiles dans la page | 8 |
| relier plusieurs régions par une carte | 9 |
| voir les autres visiteurs, modérer, tenir un journal | 10 |
| connaître les champs des fichiers JSON | `REFERENCE_JSON.md` (ex-chapitre 11) |
| comprendre une panne | 12 |
| savoir ce que chaque version a apporté | 13 |

## 2. Les outils et leurs fichiers

Les fichiers prêts à l'emploi sont déjà dans le dossier `dist/` du dépôt : inutile de les fabriquer pour les utiliser. `python build.py` ne sert que si tu modifies `src/` ou `tools/` ; il assemble tout dans `dist/` (on n'édite jamais `dist/` à la main).

| Fichier de `dist` | Rôle | Chapitre |
| --- | --- | --- |
| `oar2glb.py` | convertit un OAR en `.glb` et refait le terrain complet | 3 |
| `extraire_batiments.py` | sort d'un OAR et de son `.glb` un `.glb` par groupe d'objets, recentré | 3 |
| `iar2oar.py` | transforme un IAR (inventaire OpenSim) en OAR minimal | 3 |
| `oars2site.py` | transforme un dossier d'OAR en site web, une région après l'autre (document à part : CONVERTIR_OARS.md) | document à part |
| `diag_carte.py` | diagnostique pourquoi la carte n'affiche pas les pseudos (interroge le serveur de présence avec et sans la clé) | 9 |
| `web3d_gui.py` | ouvre les outils dans une fenêtre : liste des outils, exemples d'usages de base, aide des options, lancement, raccourcis Windows | 3.9 |
| `glb-stats.py` | mesure un `.glb` ; doit rester à côté de `glb2tiles.py` | 4 |
| `glb2tiles.py` | découpe un `.glb` énorme en tuiles et fabrique `NOM.overview.glb` (la vue d'ensemble) | 4 |
| `glb-viewer.html` | le viewer : on y ouvre un `.glb` pour le régler et y poser les zones | 5 |
| `glb2html.py` | fabrique la page (autonome ou avec coquille) et tient à jour les sites : `--update`, `--register`, `--map-page`, `--scan-sites`, `--audio-list` (liste de lecture d'une zone audio, § 5.20) | 6 |
| `index.html` | la coquille : la page générique qui affiche les régions d'un dossier (voir le vocabulaire, § 1.1) | 6 |
| `carte.html` | la carte des mondes | 9 |
| `presence_server.py` | le serveur de présence et de chat (a besoin du module Python `websockets`) | 10 |
| `favicon.ico` | l'icône par défaut des pages | 6 |

Pour **toutes** les options de chaque outil, avec leur effet et les valeurs par défaut de leurs paramètres : `docs/REFERENCE_OPTIONS.md`.

## 3. Convertir un OAR en GLB (`tools/oar2glb.py`)

`oar2glb.py` transforme une sauvegarde de région OpenSim (`.oar`) en un seul fichier `.glb` prêt pour le viewer et pour `glb2html.py`. Il lance convoar¹, répare sa sortie et assemble le tout. La sortie est écrite à côté de l'OAR : `NOM.oar` donne `NOM.glb`.

¹ **Prérequis** :  **oar2glb.py** s'appuie sur le convertisseur externe **convoar.exe**
  Déjà fourni dans ce dépôt, dans `dist/convoar/` (copie de https://github.com/Misterblue/convoar/tree/master/dist, Apache-2.0, voir `THIRD-PARTY.md`)
  Copie sans les fichiers `*.pdb` ni `NLog.xml` ; essayée par Klaatou sous Windows (conversion d'une petite région, 10/11/2026) et sous Linux avec Mono (§ 3.11).
  Sans convoar.exe, oar2glb.py ne peut pas effectuer la conversion OAR → GLB.

**Matériaux PBR.** convoar date de mai 2022 (.NET Framework 4.8, bibliothèques OpenSim du dépôt de cette époque) et ne lit pas les matériaux PBR d'OpenSim 0.9.3 : une face en PBR ne garde, au mieux, que sa texture ou sa couleur classique. Depuis la 1.9.12, `oar2glb.py` les lit lui-même dans l'OAR et les applique au GLB, une fois convoar passé (§ 3.10 ; `--no-pbr` pour s'en passer).

### 3.1 Les commandes (PowerShell, une seule ligne)

Se placer d'abord dans le dossier du script : `cd "P:\_OpenSim\SL&OS\Web_3d"`.

| Besoin                                                                      | Commande                                                                                 |
| --------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Conversion normale                                                          | `python oar2glb.py "J:\...\NOM.oar"`                                                       |
| Conversion qui garde les dossiers intermédiaires (nécessaire pour `--diag`) | `python oar2glb.py "J:\...\NOM.oar" --keep`                                                |
| Retrouver les animaux dans le viewer (mât rouge de 15 m à chacun)           | `python oar2glb.py "J:\...\NOM.oar" --keep --markers`                                      |
| Garder les prims invisibles                                                 | `python oar2glb.py "J:\...\NOM.oar" --keep-invisible`                                      |
| Vérifier ce que le script voit, sans rien modifier                          | `python oar2glb.py "J:\...\NOM.oar" --diag`                                                |
| Idem, en désignant le GLB ou le `.gltf` à comparer                          | `python oar2glb.py "J:\...\NOM.oar" --diag --glb "J:\...\NOM-GLTF\fichier.gltf"`             |
| Ne pas attendre « Entrée » à la fin                                         | ajouter `--nopause`                                                                      |
| Sans les matériaux PBR d'OpenSim 0.9.3                                      | ajouter `--no-pbr`                                                                       |
| Textures PBR plus petites (GLB plus léger, moins de mémoire graphique)      | ajouter `--pbr-size 256`                                                                 |
| Alléger les textures ordinaires (GLB plus léger, textures moins utiles à qui les enregistre) | ajouter `--tex-size 1024` (pixels) et/ou `--tex-quality 60` (compression JPEG) ; voir § 3.12 |
| Essayer des valeurs de textures sans refaire la conversion | `python oar2glb.py --tex-only "J:\...\NOM.glb" --tex-size 1024` (écrit `NOM-tex1024.glb` à côté ; l'original n'est jamais modifié) |
| Écrire une mention de droits dans le GLB (preuve d'origine, n'empêche pas la copie) | ajouter `--copyright "© NOM 2026"` (reprise par `glb2tiles.py` dans chaque tuile ; voir `MODELE_DE_MENACE.md` § 8) |
| Ajouter le terrain complet à un GLB existant, sans relancer convoar         | `python oar2glb.py "J:\...\NOM.oar" --terrain-only "J:\...\NOM.glb"` (écrit `NOM-terrain.glb`) |
| Relire seulement les lumières de l'OAR, sans convoar (1.15.90)             | `python oar2glb.py "J:\...\NOM.oar" --lights-only` (réécrit `NOM.lights.json` à côté de l'OAR ; le GLB n'est pas touché ; § 3.4) |
| Relire seulement les portes de l'OAR, sans convoar (1.15.272) | `python oar2glb.py "J:\...\NOM.oar" --doors-only` (réécrit `NOM.doors.json` à côté de l'OAR ; le GLB n'est pas touché ; § 3.4) |

Avant de refaire une conversion, supprimer l'ancien dossier intermédiaire : `Remove-Item -Recurse -Force "J:\...\NOM-GLTF*"`.

### 3.2 Les options

| Option                    | Effet                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--keep`                  | garde le dossier `NOM-GLTF` (images, tampons, `.gltf`) ; indispensable pour lancer ensuite `--diag`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `--keep-invisible`        | garde les prims entièrement transparents (retirés par défaut)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `--markers`               | ajoute un mât rouge de 15 m à chaque animal riggé posé ; le nom du nœud donne l'animal et sa taille ; à retirer en relançant sans l'option                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--diag`                  | ne modifie rien et ne lance pas convoar : liste chaque partie de l'OAR (voir plus bas)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `--glb CHEMIN`            | avec `--diag` : GLB ou `.gltf` à comparer ; par défaut le `.gltf` du dossier `NOM-GLTF`, sinon le `NOM.glb` voisin                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `--max N`                 | hauteur maximale (m) d'un objet ; au-delà il est retiré ; défaut 10000 (1.16.15 ; avant : 600). À côté de la région, un objet est gardé jusqu'à 1 100 m du bord                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `--convoar CHEMIN`        | chemin de `convoar.exe` (défaut : variable `CONVOAR`, sinon `convoar` du PATH, sinon `convoar/convoar.exe` ou `convoar.exe` à côté de `oar2glb.py`) ; s'il est introuvable, le message donne l'adresse de téléchargement                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `--reencode`              | **à éviter** : réencode les textures avant convoar ; sur Jungle_Isle il faisait manquer environ 150 textures sur 353 (textures grises). À n'utiliser que si convoar affiche beaucoup d'erreurs « unhandled number of components » ou plante dans `OpenJPEG.DotNetDecode64` (code retour 3221225477). Les textures que Pillow ne sait pas lire sont remplacées par un gris 4x4 (liste dans `NOM-reenc-illisibles.txt`, à côté de l'OAR) pour ne pas les laisser au décodeur de convoar ; les sculpt maps restent intactes ; 8 cœurs au plus et envoi par lots de 512 pour limiter la mémoire |
| `--nopause`               | ne pas attendre « Entrée » à la fin (la pause est aussi supprimée quand il n'y a pas de console, avec `--terrain-only` et `--tex-only`, et avec `--help` ou `-h` depuis la 1.10.3)                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--terrain auto\|yes\|no` | terrain complet depuis la carte de hauteurs (voir plus bas) ; `auto` par défaut                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `--terrain-patch N`       | côté d'un patch de terrain en mètres, de 2 à 255 ; défaut 64                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `--terrain-only GLB`      | ne lance pas convoar : ajoute le terrain complet à ce GLB et écrit `NOM-terrain.glb` à côté (l'original n'est jamais modifié)                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `--output FICHIER`        | avec `--terrain-only` ou `--tex-only` : fichier de sortie à la place de `NOM-terrain.glb` ou du nom choisi par `--tex-only` (jamais l'original) ; avec `--lights-only` : le fichier de lumières à écrire                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `--no-pbr`                | ne pas appliquer les matériaux PBR d'OpenSim 0.9.3 (convoar les ignore : les prims gardent alors un matériau ordinaire) ; voir § 3.10 |
| `--pbr-size N`            | côté maximal, en pixels, des textures PBR ajoutées au GLB (défaut 512 ; 0 = taille d'origine) ; demande Pillow (`pip install pillow`) ; voir § 3.10 |
| `--tex-size N`            | réduit les textures ordinaires du GLB : toute texture dont le plus grand côté dépasse N pixels est ramenée à N (0 = rien, sinon de 16 à 8192 ; exemples 1024, 512, 256) ; JPEG, ou PNG si elle est transparente ; ne touche pas aux textures PBR ; demande Pillow (`pip install pillow`) ; voir § 3.12 |
| `--tex-quality Q`         | compresse les textures ordinaires en JPEG de qualité Q (de 1 à 95), sans changer leurs pixels ; seul, recompresse les textures opaques ; avec `--tex-size`, règle aussi la qualité des textures réduites (85 si absent) ; demande Pillow ; voir § 3.12 |
| `--tex-only GLB`          | ne lance pas convoar : applique `--tex-size` et/ou `--tex-quality` à ce GLB et écrit `NOM-tex1024.glb`, `NOM-q60.glb` ou `NOM-tex1024-q60.glb` à côté (l'original n'est jamais modifié ; aucun OAR nécessaire) |
| `--copyright TEXT`        | mention de droits écrite dans le GLB (champ `asset.copyright` de glTF, invisible pour le visiteur) ; elle suit le fichier s'il est copié et sert de preuve d'origine, sans rien empêcher ; `glb2tiles.py` la reprend dans chaque tuile (`MODELE_DE_MENACE.md` § 8) |
| `--doors-only` | ne lance pas convoar : relit seulement les portes de l'OAR et réécrit `NOM.doors.json` (ou le fichier de `--output`) ; le GLB n'est pas touché (1.15.272, § 3.4) |
| `--teleports-only` | ne lance pas convoar : relit seulement les panneaux de téléportation de l'OAR et réécrit `NOM.teleports.json` (ou le fichier de `--output`) ; le GLB n'est pas touché (1.16.25, § 5.29) |
| `--vehicles-only` | ne lance pas convoar : relit seulement les véhicules de l'OAR et réécrit `NOM.vehicles.json` (ou le fichier de `--output`) ; le GLB n'est pas touché (1.16.30, § 5.30) |
| `--slides-only` | ne lance pas convoar : relit seulement les objets qui changent d'image et réécrit `NOM.slides.json` et le dossier `NOM.slides` (ou à côté du fichier de `--output`) ; le GLB n'est pas touché (1.16.36, § 5.31) |
| `--effects-only` | ne lance pas convoar : relit seulement les feux, fumées et fontaines au clic et réécrit `NOM.effects.json` et le dossier `NOM.effects` (ou à côté du fichier de `--output`) ; le GLB n'est pas touché (1.16.41, § 5.32) |
| `--sounds-only` | ne lance pas convoar : relit seulement les sons d'ambiance et réécrit `NOM.sounds.json` et le dossier `NOM.sounds` (ou à côté du fichier de `--output`) ; le GLB n'est pas touché (1.17.40, § 3.4) |
| `--no-doors` | ne pas écrire `NOM.doors.json` (1.15.272) |

### 3.3 Terrain complet des régions de plus de 256 m (v29)

convoar ne produit qu'**un** nœud « Terrain » dont l'étendue plafonne (par exemple 257 x 267 m sur une région de 1 024 m : un seizième de la région n'a pas de sol). La carte de hauteurs complète est dans l'OAR (`terrains/*.r32`, un échantillon par mètre). `oar2glb.py` s'en sert pour construire le sol :

- **Patches.** Des carrés de P x P mètres (`--terrain-patch`, 64 par défaut), chacun un mesh de (P+1)² sommets. Les bords sont partagés entre voisins (mêmes hauteurs, mêmes normales, mêmes couleurs : pas de fissure, éclairage continu). Le dernier patch d'une rangée est plus petit quand n-1 n'est pas un multiple de P. Chaque patch est un objet racine nommé `Terrain i,j` (i : colonne vers l'est, j : rangée vers le nord). Repère monde : X = x, hauteur = h, Z = -y. Un seul matériau « terrain » (blanc, métal 0, rugosité 1, simple face), indices 16 bits, **pas de coordonnées de texture** : l'aspect vient de la couleur par sommet (`COLOR_0`).
- **Normales** par différences centrées sur toute la carte (une seule différence aux bords de la carte).
- **Couleur par sommet** d'après l'altitude `a` au-dessus du niveau d'eau et la pente :

| Situation               | Couleur (rouge, vert, bleu)                                                           |
| ----------------------- | ------------------------------------------------------------------------------------- |
| `a` ≤ 0 (sous l'eau)    | sable humide (166, 150, 104)                                                          |
| 0 < `a` ≤ 1 m           | sable sec (214, 196, 142)                                                             |
| 1 à 4 m                 | passage progressif du sable sec à l'herbe                                             |
| `a` ≥ 4 m               | herbe, dégradé léger de (98, 146, 66) à `a` = 4 m vers (132, 140, 78) à `a` = 80 m    |
| pente de 32 à 38 degrés | passage progressif vers la roche grise (122, 120, 116) ; au-delà de 38 degrés : roche |

- **Niveau d'eau.** `WaterHeight` lu dans `settings/*.xml` de l'OAR, sinon 20 m (défaut d'OpenSim). Le journal dit quelle valeur est utilisée et d'où elle vient.
- **Quand remplacer.** `--terrain auto` (défaut) : si le nœud « Terrain » de convoar existe et couvre moins de 95 % de la carte (boîtes comparées en repère monde), il est retiré de la scène et les patches sont ajoutés. Sinon (région de 256 m, terrain déjà complet, pas de nœud « Terrain ») le GLB n'est **pas modifié** : il est identique à celui de `--terrain no`. `--terrain yes` ajoute toujours les patches (et retire le « Terrain » de convoar s'il existe) ; `--terrain no` ne fait rien. Un GLB qui contient déjà des patches n'en reçoit pas d'autres. Le filtre des objets hors région ne retire jamais les patches.
- **Jamais deux terrains superposés** (1.11.11 et 1.11.12). Quand le GLB contient des patches `Terrain i,j`, `oar2glb.py` retire le maillage de tout nœud « Terrain » de convoar qui l'aurait encore au-dessus d'eux (garde-fou `terrain_doublon`, une ligne `[terrain]` dans le journal) ; `glb2tiles.py` ne tuile pas un nœud racine nommé exactement `Terrain`, qui a un maillage et pas d'`extras.terrain`, dès qu'au moins une racine porte `extras.terrain` : il n'est ni dans les tuiles ni dans la vue d'ensemble (sans patches, rien ne change). Un GLB, des tuiles ou une vue d'ensemble faits avec l'ancien code se refont (retuiler). Tests : `tests/terrain.py` et `tests/glb2tiles.py`.
- **`--terrain-only GLB`** (sans relancer convoar, pour un GLB de plusieurs Go) : le GLB n'est **pas chargé en entier**. L'en-tête JSON est réécrit, le chunk binaire est recopié par morceaux de 8 Mo, les nouveaux tampons sont ajoutés à la fin. Sortie `NOM-terrain.glb` à côté de l'original (ou `--output`) ; l'original n'est jamais écrasé, et rien n'est écrit si le terrain de convoar est déjà complet. Les données de l'ancien « Terrain » restent dans le fichier, inutilisées (quelques Mo). Aucune pause « Entrée » à la fin.
- **Journal.** Ligne `[terrain] carte N x N échantillons (1 m) ; niveau d'eau E m (origine) ; K patch(es) de P m ; V sommets ; B Mo ajoutés ; durée`. Un OAR sans carte de hauteurs donne `cet OAR n'a pas de carte de hauteurs ... rien n'est modifié` (code de retour 0, aucune erreur).
- **Hors lot** : textures de terrain d'OpenSim (les quatre textures mélangées selon l'altitude), niveau de détail du terrain pour la vue d'ensemble.

Test : `python tests/terrain.py` (OAR et GLB synthétiques).

### 3.4 Ce que le script corrige

- **Animaux riggés (animesh).** La géométrie que convoar écrit pour ces meshes est inutilisable (hippopotames géants, éléphants minuscules ou envolés, formes partagées entre animaux). Le script la reconstruit depuis le fichier `.llmesh` de l'OAR : positions, normales, UV, triangles, puis `bind_shape_matrix` ; l'échelle du prim est ignorée. Les morceaux d'un même animal restent ensemble. L'animal est centré sur la position de la racine de l'objet et ses pieds sont posés sous la boîte racine (à l'altitude de la racine si elle est elle-même riggée). Les textures viennent de convoar (face n du mesh = matériau n). Aucune règle ne dépend du nom d'un animal. Un animal dont la taille calculée sort de 0,1 à 12 m reste tel que convoar l'a produit (le journal le dit).
- **Prims invisibles.** Sont retirés : les prims dont toutes les faces sont à alpha 0 ou portent une texture invisible standard, les nœuds dont tous les matériaux sont transparents, et la boîte racine d'un animesh (prim simple, racine d'un objet dont tous les autres morceaux sont des meshes riggés). Les enfants d'une racine retirée restent.
- **Textures.** Le script compare les images annoncées par le `.gltf` aux fichiers présents ; s'il en manque, il relance convoar (2 essais de plus au maximum) en gardant les images déjà écrites.
- **Positions des régions plus grandes que 256 m** et objets hors région : traitement inchangé. Le terrain de ces régions est complété par les patches (voir « Terrain complet »).
- **Meshes vides (1.15.116).** convoar écrit sans géométrie (sans `primitives`) un mesh de l'OAR qui n'en a pas ; glTF exige au moins une primitive, la page s'arrête (« Cannot read properties of undefined ») et Blender refuse le fichier. Le script retire ces meshes (les nœuds qui s'en servaient restent, avec leurs enfants) et les listes `children` devenues vides. **Reconvertir** un OAR dont le GLB est refusé de cette façon.
- **Parties d'objet à une position aberrante (1.15.117).** Une partie (lien) d'un objet peut venir de l'OAR à des milliards de mètres (9,8e31 m relevé) : la boîte de la région s'étend alors à l'infini, et la page ne montre rien (vue, sol, découpage en tuiles). Le script applique à chaque nœud enfant la règle des objets hors région (taille de la région + 10 m en horizontal, `--max` en hauteur) : la partie part avec ses enfants, le reste de l'objet reste, une ligne `[hors région]` du journal la nomme. Les patches de terrain ne sont jamais retirés.
- **Prims sculptées (1.15.15, refait en 1.15.77).** convoar écrit leurs coordonnées de texture à l'envers (arbres, palmes, herbes, fleurs). Le script les remet à l'endroit dans le repère de la texture de chaque prim : répétitions, décalage et rotation de la face sont lus dans l'OAR, si bien qu'une texture tournée de 90° est retournée sur le bon axe. Un mesh partagé avec une prim non sculptée, ou par des sculpts dont la texture est transformée différemment, est laissé tel quel (une ligne `[sculpts]` le dit). Le GLB porte la marque `asset.extras.sculptUV`, que `glb2tiles.py` recopie dans `NOM.tiles.json`, les tuiles et la vue d'ensemble (1.15.78). **Comme la visionneuse (1.15.236, 1.15.237).** Quand la carte du sculpt se lit dans l'OAR (JPEG 2000, avec Pillow), le script ne garde pas la forme de convoar : il la refait avec les règles du code de la visionneuse Second Life (taille de la grille d'après les proportions de la carte, image lue de bas en haut, coutures de la sphère, du tore et du cylindre, drapeaux *invert* et *mirror*, coordonnées de texture, sens des triangles), puis applique la transformation de texture de la face, décalage pris dans le bon sens. convoar n'a ni la même grille pour une carte non carrée (512 × 8 : 6 × 257 sommets au lieu de 5 × 257 ; touffes de palmes coupées en tranches) ni les mêmes lignes (une rangée de décalage : couronnes de palmier coupées). Les normales sont recalculées (somme des faces, coutures moyennées), proches de celles de la visionneuse sans être identiques. La forme refaite doit tenir dans la même boîte que celle de convoar ou, depuis la 1.16.3, passer par les mêmes points à quelques sommets près (convoar lit parfois des pixels abîmés de la carte et hérisse une palissade de pointes) ; sinon celle de convoar est gardée. Carte absente ou illisible : forme de convoar, coordonnée v retournée comme avant. Une ligne `[sculpts]` le dit. Un GLB qui ne porte que l'ancienne marque `sculptV` (conversions de la 1.15.15 à la 1.15.76) est à refaire depuis l'OAR : `CONVERTIR_OARS.md` § 9. **Plantes en touffes (1.15.193, 1.15.198).** Sur un sculpt en touffes (grille dont des rangées sont écrasées en un point : fleurs, herbes hautes), une texture à sujet unique et marges transparentes (`wild flowers pink`, `field multi-color flowers`) apparaît coupée au bord de la carte, le morceau manquant revenant de l'autre côté : la première rangée de chaque plante tombe à une phase quelconque de la texture. Le script la ramène sur l'entier le plus proche, seulement si la texture n'est pas tournée, si chaque plante couvre un nombre entier de périodes et si la texture a des marges transparentes (mesure avec Pillow) ; herbe, écorce, textures sans marges, absence de Pillow : rien ne change. Les meshes `repeat 0` sont examinés aussi (1.15.198), mais leur effet visible n'est pas démontré. Pour désactiver : `--no-plant-snap` (avec `oars2site.py` : `--oar2glb-arg=--no-plant-snap`) ; pour mettre à jour une région déjà convertie en gardant son `config.json` : `oars2site.py --force --html-arg=--update`.
- **Lumières (1.15.81).** Les prims qui éclairent (lumière ponctuelle, projecteur) ne vont pas dans le GLB : le script les écrit dans `NOM.lights.json`, à côté du GLB, seulement si l'OAR en a (format : `REFERENCE_JSON.md` § 11.13). La page les allume (1.15.85, § 5.26). Depuis la 1.15.88, chaque lumière dit aussi quelles faces de sa prim sont en fullbright ou en glow (clé `faces`) : ce sont elles qui brillent dans la page. Depuis la 1.15.100, le fichier liste aussi les objets en fullbright **sans lumière** (clé `bright` ; une face seulement en glow ne compte pas, car OpenSim l'éclaire comme le reste) : la page les dessine sans éclairage, et le fichier est écrit même pour un OAR sans lumière qui en a. **`--lights-only`** (1.15.90) relit seulement les lumières, en quelques secondes et sans convoar, et réécrit `NOM.lights.json` à côté de l'OAR (ou dans le fichier de `--output`) ; le GLB n'est pas touché. Depuis la 1.15.271, une lampe qu'un script commande selon le soleil est marquée `night` dans ce fichier, et écrite même si elle était éteinte quand l'OAR a été fait (§ 5.26). C'est ainsi que `regions_a_refaire.py --lumieres` met à jour une arborescence entière (`CONVERTIR_OARS.md` § 9).
- **Animations par vignettes (1.15.221 à 1.15.228).** Dans OpenSim, un script (`llSetTextureAnim`) montre une case à la fois d'une planche (flammes de torches, feux de camp, bougies) ; convoar écrit la planche entière, une grille de petites flammes. Par défaut, le script donne aux faces animées **une seule case**, découpée à sa taille d'origine dans la planche de l'OAR (la plus remplie), et remet leurs UV à 0..1 : image fixe, lisible par tout lecteur de GLB. Avec **`--anim-play`** (1.15.223), il garde la planche et décrit l'animation dans le matériau (`extras.texAnim`) : la page la joue comme OpenSim (case « Textures animées (flammes, eau…) », § 7.45), et un autre lecteur de GLB voit la planche entière. `--no-anim-frame` laisse la planche de convoar. Avec `oars2site.py` : `--oar2glb-arg=--anim-play`. Une conversion de l'OAR est nécessaire (`CONVERTIR_OARS.md` § 11).
- **Sons d'ambiance (1.15.231).** Les sons en boucle des objets, les boîtes à sons scriptées et les lecteurs d'ambiance, sur minuterie ou qui enchaînent leurs sons avec des pauses (1.17.40), deviennent des zones musique d'ambiance (`X.sounds.json` et dossier `X.sounds/` à côté du GLB) ; `oars2site.py` les ajoute à `NOM.zones.json` sans toucher aux zones existantes et copie les fichiers dans `NOM/sons/` (`CONVERTIR_OARS.md` § 3, et § 5.20 pour les clés de zone). Régions déjà converties : `oars2site.py ... --sounds-only`. `--no-sounds` désactive.
- **Rotations continues (1.15.238).** Une partie qui tourne sans arrêt dans OpenSim (`llTargetOmega` : roue, éolienne, enseigne, ventilateur) garde dans l'OAR sa vitesse angulaire (`AngularVelocity`), déjà calculée par le script : c'est la valeur que la visionneuse reçoit. Le script la pose sur le nœud de la partie (`extras.spin`, en rad/s, axe dans le repère du nœud parent) et la page fait tourner l'objet comme la visionneuse : autour de son origine, ses parties liées avec lui ; une partie liée tourne sur elle-même. Sont écartées : les parties physiques et celles qui étaient en mouvement à la sauvegarde (leur vitesse n'est qu'un instantané), et les vitesses trop faibles pour la visionneuse. Les rotations par à-coups des scripts (`llSetRot`, `llLookAt`…) ne sont pas converties. Dans la page, un objet ne tourne que s'il est dans le champ et à moins de 150 m, jamais quand le visiteur a demandé moins d'animations ; il n'entre pas dans la fusion des éléments, et la promenade le heurte dans la position où il était au chargement. Une ligne `[rotations]` du journal donne les comptes. Pour désactiver : `--no-spin` (avec `oars2site.py` : `--oar2glb-arg=--no-spin`). Une région déjà convertie est à reconvertir pour en profiter.
- **Particules (1.15.240).** Les systèmes de particules des prims (fumées, flammes, jets d'eau, pluie, bulles) sont lus dans l'OAR et décodés comme le fait la visionneuse Second Life ; le script les écrit dans `NOM.particles.json`, à côté du GLB, avec leurs textures en PNG dans le dossier `NOM.particles/` (format : `REFERENCE_JSON.md` § 11.14). Une texture absente de l'OAR ou illisible laisse la texture par défaut. `oars2site.py` les copie dans le dossier de la région. **La page les affiche depuis 1.15.243** : plans face à la caméra, sans éclairage, un lot par texture et par fusion (additive pour les particules « émissives »), avec les motifs, accélérations, interpolations de couleur et de taille et durées de vie du fichier. Limites : pas de vent, de rubans, de faisceaux ni de halo ; l'alpha varie linéairement ; au plus 2000 particules en tout et 400 par source ; une source n'émet que si elle est à moins de 140 m (clairsemée au-delà de 60 m) et dans le champ de la caméra, ou à moins de 30 m (1.15.244 : une source hors champ proche ne paraît plus éteinte quand on se retourne) ; salves de 256 particules au plus ; la texture par défaut est un disque doux généré par la page. **`--particles-only`** les relit sans convoar, en quelques secondes, et réécrit le fichier et le dossier à côté de l'OAR (se combine avec `--lights-only`) ; **`--no-particles`** ne les écrit pas. Une ligne « particules » du journal donne les comptes.
- **Parties fantômes (1.15.241).** Une partie dont les drapeaux de l'OAR contiennent `Phantom` ne collisionne pas dans OpenSim : on la traverse. Le script pose `extras.phantom` sur le nœud de chaque partie de l'objet (`true` pour une partie fantôme, `false` pour les autres parties du même objet) ; la page ne les met ni dans la grille de collision ni dans la fusion des éléments : on les traverse et on les voit toujours. Une partie solide liée à une racine fantôme reste solide. Seuls les drapeaux de la partie comptent (pas ceux de son inventaire). Une conversion de l'OAR est nécessaire.
- **Physique « aucune » (1.16.34).** Une partie liée réglée ainsi dans l'OAR (`PhysicsShapeType` à 1 ; jamais la racine) ne collisionne pas dans OpenSim : elle est écrite comme une partie fantôme. C'est souvent le cas de l'eau, des arbres et des détails d'un grand décor.
- **Prims souples (1.15.259, 1.15.261).** Une prim souple d'OpenSim (« flexi » : cheveux, feuilles, fleurs, drapeaux) ne collisionne jamais dans OpenSim : elle est traversable dans la page, même sans drapeau `Phantom`. Le script écrit ses réglages dans `extras.flexi` de son nœud, dans le GLB (aucun fichier à côté) : `s` souplesse (0 à 3), `t` tension, `d` frottement, `g` gravité, `w` vent, `f` force propre ; ce sont les valeurs par défaut de la visionneuse quand l'OAR ne les donne pas. La page (1.15.261) plie ces prims avec le calcul de la visionneuse : elles pendent, ou montent si la gravité est négative, et celles qui ont du vent ondulent. OpenSim donne le vent de la région ; la page en invente un, doux et variable. Une prim sans vent prend sa courbe une fois, puis ne coûte plus rien. Seulement à moins de 60 m du visiteur, 250 prims agitées au plus (les plus proches). L'export d'un objet écrit la prim droite. Case « Prims souples » dans Réglages, zone « Scripts et objets OpenSim ».
- **Textes flottants (1.15.263).** Le texte qu'un script a posé au-dessus d'un objet (`llSetText`) est enregistré dans l'OAR avec sa couleur. Le script l'écrit dans `extras.texts` du nœud, dans le GLB ; la page l'affiche comme la visionneuse : au-dessus de la prim, de taille fixe à l'écran, plein jusqu'à 8 m, effacé à 12 m, caché par le décor ; 60 au plus, les plus proches. Les textes portés par une prim invisible sont gardés (sur une autre partie de l'objet, ou dans l'en-tête du GLB et `X.tiles.json` quand tout l'objet est invisible). Un texte entièrement transparent est laissé de côté. C'est le texte du moment où l'OAR a été fait : il ne change plus. Case « Textes flottants » dans Réglages, zone « Scripts et objets OpenSim ».
- **Mouvements programmés (1.15.269, 1.15.270).** Un objet qu'un script fait voyager ou balancer avec `llSetKeyframedMotion` (pompe à pétrole, drone, navette, manège) garde son trajet dans l'OAR. Le script l'écrit dans `extras.kfm` du nœud, dans le GLB (`REFERENCE_JSON.md` § 11.16), et la page le rejoue comme OpenSim : ligne droite et rotation d'une étape à l'autre, en boucle ou en aller-retour. Le trajet est réglé sur l'heure : tous les visiteurs voient l'objet à peu près au même endroit. Il est joué à moins de 300 m et dans le champ. Un objet qui se balance sur place est solide, et le solide suit le mouvement ; un objet qui se déplace de plus de 50 cm se traverse, sauf **Rendre solide** (§ 7.72). Pris en main ou conduit, l'objet revient d'abord à sa place de départ, puis reprend son mouvement là où on le pose. Laissés immobiles : objet arrêté dans l'OAR, aller simple, boucle qui ne revient pas à son départ. Limite : dans une région en tuiles, un objet qui voyage disparaît quand sa tuile de départ est déchargée. Une ligne « mouvements » du journal donne les comptes. Case « Mouvements programmés » dans Réglages. Une conversion de l'OAR est nécessaire.
- **Portes et tiroirs (1.15.272, 1.15.273).** Le script **joue à blanc** les scripts d'ouverture de l'OAR et écrit le mouvement obtenu (battant, coulissant, double porte, tiroir) dans `NOM.doors.json`, à côté du GLB (format : `REFERENCE_JSON.md` § 11.15) ; aucun modèle de script n'est supposé. La page ouvre ces portes au clic, au contact, à l'approche ou par une zone invisible, et les referme seules si le script le prévoit (§ 5.28). **`--doors-only`** refait ce fichier sans convoar ni GLB ; `oars2site.py --doors-only` le fait pour tout un site (`CONVERTIR_OARS.md` § 11) ; `--no-doors` s'en passe. Restent immobiles : les portes qui s'ouvrent par changement de taille, de forme ou de transparence, et les scripts à liste d'accès ou à menu. Une ligne « portes » du journal donne les comptes et nomme les objets dont le script était trop long à jouer ; l'avancement s'affiche toutes les 5 secondes.
- **Places assises (1.16.10).** Les places réglées par `llSitTarget` sont écrites sur les nœuds (`extras.sits`), celles des boules de pose invisibles sur une autre partie du même objet. La page y assoit l'avatar (§ 7.70).
- **Animations de texture continues (1.15.241).** Un défilement, une rotation ou un zoom de texture (`llSetTextureAnim` avec `SMOOTH`, `ROTATE` ou `SCALE` : pétales qui tombent, eau, nuages, balancement lent) est joué avec `--anim-play`, comme les animations par vignettes : le script copie le matériau de chaque face animée et y écrit `extras.texAnim` (drapeaux, tailles, début, longueur, cadence du `TextureAnimation` de l'OAR), et la page rejoue la formule de la visionneuse (`llviewertextureanim.cpp`). La case « Textures animées » (§ 7.45) les commande. Les UV du GLB gardent la transformation de texture de la face : le décalage de l'animation s'y ajoute (la visionneuse le remplace ; sans différence pour une face sans décalage propre, le journal en donne le nombre). Les rotations de texture suivent le sens déduit du code de la visionneuse, non comparé à une capture. Une conversion de l'OAR est nécessaire.
- **Caractères interdits en XML (1.15.94).** OpenSim écrit parfois des caractères de contrôle dans un objet, sous la forme `&#x1;` ou en octet brut, souvent dans le texte d'un script ou une description. Le lecteur XML de Python refusait alors tout l'objet, noté « illisible » : ses lumières manquaient, et les corrections de la conversion (sculpts, PBR) ne lui étaient pas appliquées. Ces caractères sont maintenant retirés avant la lecture ; le journal donne le nombre d'objets nettoyés. Le GLB lui-même est fait par convoar, qui lit l'OAR avec le code d'OpenSim.

### 3.5 Lire le journal (`oar2glb.log`, à côté du script)

| Ligne                                                                                 | Sens                                                                                                        |
| ------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `[riggé] 'Nom' reconstruit depuis l'OAR : N face(s), M sommets...`                    | un morceau d'animal a été reconstruit ; les chiffres « convoar » à côté montrent ce que convoar avait écrit |
| `[riggé] 'Nom' : 5 morceau(x)... pieds à 27.11 m (dessous de la boîte racine)`        | animal posé ; taille L x l x h et altitude des pieds                                                        |
| `[riggé] ... nœud GLB introuvable`                                                    | le morceau n'a pas été retrouvé dans le GLB ; lancer `--diag`                                               |
| `[riggé] ... taille obtenue ... implausible`                                          | garde-fou : l'animal est laissé tel que convoar l'a produit                                                 |
| `[invisible] node N 'Nom' retiré : ...`                                               | prim retiré, avec la raison                                                                                 |
| `[correctif] N mesh(es) riggé(s) remis à l'échelle, M prim(s) invisible(s) retiré(s)` | récapitulatif                                                                                               |
| `[contrôle] 'Nom' pieds à ... : dans la boîte de N objet(s)`                          | objets dont la boîte englobante contient le centre de l'animal (indice si un animal est dans un rocher)     |
| `[GLB] N texture(s) absente(s) sur M`                                                 | images manquantes, remplacées par du gris                                                                   |
| `[terrain] ...`                                                                       | décision (couverture du terrain de convoar) puis résumé des patches ajoutés                                 |
| `[sculpts] N mesh(es) sculpté(s) : coordonnée v retournée dans le repère de leur texture ...` | prims sculptées remises à l'endroit (§ 3.4)                                                          |
| `[sculpts] mesh N laissé tel quel : ...`                                              | mesh sculpté non touché, avec la raison                                                                     |
| `[lumières] N lumière(s), dont M projecteur(s), écrite(s) dans NOM.lights.json ...`   | lumières de l'OAR écrites à côté du GLB (§ 3.4)                                                             |
| `[lumières] N lampe(s) commandée(s) par le soleil ...` | lampes que la page n'allume que la nuit (1.15.271, § 5.26) |
| `[mouvements] N objet(s) à mouvement programmé rejoués par la page ...` | mouvements écrits dans le GLB (1.15.269, § 3.4) ; la suite de la ligne compte ceux laissés immobiles |
| `[portes] N porte(s), écrite(s) dans NOM.doors.json ...` | portes et tiroirs (1.15.272, § 3.4) ; la suite compte les scripts sans mouvement simple et les scripts illisibles |
| `[portes] N porte(s) avec bruit ...` | bruit des portes (1.16.6, § 5.28) ; la suite compte les sons lus dans l'OAR et les portes dont le son y manque |
| `[portes] N porte(s) sur M écrite(s) aussi dans le GLB` | 1.16.8, § 5.28 ; les autres n'ont pas de nœud à leur nom et à leur place, la page les cherche avec `NOM.doors.json` |
| `[sièges] N place(s) assise(s) écrite(s) dans le GLB ...` | places assises (1.16.10, § 3.4) ; la suite compte celles des parties invisibles et celles laissées (objet entièrement invisible) |
| [portes] N objet(s) au script trop long... | scripts arrêtés à la limite de calcul ; les autres portes sont faites (1.15.273) |
| `[OAR] N objet(s) : caractères interdits en XML (du type &#x1;) retirés avant lecture` | objets relus après le retrait de ces caractères (1.15.94, § 3.4)                                         |
| `[OK] ...glb (taille, meshes, textures)`                                              | fin normale                                                                                                 |

### 3.6 Diagnostic : `--diag`

À lancer après une conversion faite avec `--keep`. Le journal est `oar2glb.diag.log`. Chaque partie de l'OAR donne une ligne : nom, UUID, racine ou enfant, riggé oui/non, échelle du prim, échelle de `bind_shape_matrix`, transparent oui/non, boîte racine d'animesh oui/non, et le nœud GLB trouvé avec la méthode (UUID du prim, UUID du mesh, nom + position). Les animaux et prims invisibles affichent en plus le résumé du `TextureEntry`, la matrice complète, le domaine de position et le matériau GLB. Une ligne « nœud introuvable » sur un animal ou un prim transparent signifie que le correctif ne s'appliquera pas à lui.

Depuis la 1.15.75, `--diag` termine par la liste des prims qui éclairent : un titre (nombre de lumières, dont les projecteurs), puis une ligne par lumière (nom, UUID, position X, Y, Z d'OpenSim, couleur `#rrggbb`, intensité, rayon, atténuation ; une prim invisible est signalée, car elle est retirée du GLB) et, pour un projecteur, une ligne de plus (angle, focus, ambiance, texture, axe -Z de la prim ; le sens réel du faisceau reste à vérifier sur un vrai OAR). Cette liste ne demande ni `--keep` ni GLB ; elle ne modifie rien.

### 3.7 Extraire des objets d'une région : `extraire_batiments.py`

`tools/extraire_batiments.py` (fabriqué dans `dist/`) sort d'une région OpenSim, à partir de l'OAR et du GLB fabriqué par `oar2glb.py`, **un GLB par groupe d'objets**, recentré. Son nom vient des bâtiments d'un gros OAR de maisons pour lequel il a été écrit, mais **c'est une extraction d'objets** : un groupe peut être un bâtiment, un meuble, un arbre, un véhicule ; « bâtiment » se lit « objet » dans ses messages et ses fichiers. Il ne modifie ni l'OAR ni le GLB : il écrit seulement le dossier de sortie (`batiments` par défaut) et son cache.

| Pour | Commande |
| --- | --- |
| Voir les groupes de l'OAR | `python extraire_batiments.py OAR GLB --list [--filter REGEX] [--min-parts N] [--box REGEX]` |
| Voir, pour chaque boîte de livraison, le groupe voisin | `python extraire_batiments.py OAR GLB --list --box RAKis --neighbor` |
| Extraire des groupes par leur numéro | `python extraire_batiments.py OAR GLB --group 12 --group 15,18,100-150 -o DOSSIER` |
| Extraire par le nom | `python extraire_batiments.py OAR GLB --name "Jewel Box House"` |
| Ajouter un sol d'essai de 5 m autour | `python extraire_batiments.py OAR GLB --group 12 --ground 5` |
| Un seul fichier pour plusieurs groupes | `python extraire_batiments.py OAR GLB --group 12 --group 15 --merge "Maison et garage"` |
| Dire combien de groupes seraient extraits | `python extraire_batiments.py OAR GLB --all --min-parts 5 --box RAKis --exclude Rail --dry-run` |

- **Numéro d'un groupe** : son rang dans l'OAR ; il ne change pas tant que l'OAR est le même. Chaque groupe choisi donne `NNNN_nom.glb` et `NNNN_nom.json` ; avec `--merge`, tous les groupes choisis donnent un seul fichier nommé d'après l'argument.
- **Recentrage** : le milieu de l'objet en x et z est à 0 et le sol à y = 0 (hauteur du terrain de l'OAR sous ce milieu, sinon le point le plus bas). Le `.json` voisin garde les coordonnées d'origine OpenSim (x, y du milieu, altitude du sol), la taille et les groupes.
- **Sol d'essai** (`--ground MARGIN`) : une dalle plane de couleur unie, de 0,3 m d'épaisseur, dont le dessus est à -2 cm, qui dépasse de l'objet de `MARGIN` mètres ; on peut marcher dessus. Le nœud s'appelle « sol d'essai » (`extras.essai`), pour le retirer ensuite.
- **Boîtes de livraison** : un cube de 1,2 m dont le nom correspond à `--box`. `--all` les saute ; `--neighbor` cherche le groupe voisin de chaque boîte, d'abord par le nom du bâtiment (celui de la boîte sans son suffixe, à moins de `--name-radius` mètres), sinon par la position seule (`--radius` mètres, groupes d'au moins `--neighbor-parts` parties) ; les trois distances par défaut (80, 25 et 5) sont des estimations à calibrer ; affichage seulement.
- **`--all`** refuse de prendre les groupes d'une seule partie (rails, panneaux...) sans `--min-parts N` ou `--yes`.
- **Cache** : la première fois, la lecture de l'OAR et la mesure du GLB sont longues ; leur résultat est gardé dans le dossier `extraire_batiments.cache`, créé **dans le dossier où la commande est lancée** (jamais à côté du script, pour ne rien écrire dans `dist/`), et relu tant que l'OAR, le GLB, `glb2tiles.py` et `oar2glb.py` n'ont pas changé (chemin, taille, date). On peut déplacer ce dossier avec sa commande. `--no-cache` l'ignore, `--clear-cache` le supprime. Les fichiers du cache sont des « pickle » : ne pas les récupérer d'une autre source.
- **Les deux autres outils** : `glb2tiles.py` et `oar2glb.py` sont cherchés dans le dossier de `--tools`, sinon de la variable `WEB3D_TOOLS`, sinon à côté du script.
- **Options et langue** : toutes les options sont dans `docs/REFERENCE_OPTIONS.md` ; `--lang` et `WEB3D_LANG` : § 7.50 ; les anciens noms français restent acceptés : `REFERENCE_JSON.md` § 11.11.
- **Essayé** : tests automatiques sur un OAR et un GLB fabriqués par `tests/extraire_batiments.py` ; par Klaatou, sur une vraie région, sous Windows (08/11/2026).

### 3.8 Extraire des objets d'un IAR (inventaire) : `iar2oar.py`

`tools/iar2oar.py` (fabriqué dans `dist/`) transforme une archive d'inventaire OpenSim (IAR) en **OAR minimal**, que la suite traite comme une région (`oar2glb.py`, puis `extraire_batiments.py`). Il ne modifie jamais l'IAR et n'importe rien d'`oar2glb.py` ni de `glb2tiles.py`.

| Pour | Commande |
| --- | --- |
| Voir ce que contient l'IAR (n'écrit rien) | `python iar2oar.py MON.iar --list [--filter REGEX] [--no-nested]` |
| Fabriquer l'OAR | `python iar2oar.py MON.iar -o inventaire.oar [--filter REGEX] [--no-nested] [--margin 4]` |
| Puis fabriquer le GLB | `python oar2glb.py inventaire.oar` |
| Puis lister et extraire | `python extraire_batiments.py inventaire.oar inventaire.glb --list` |

- Chaque objet d'inventaire (asset `object.xml`) devient un ou plusieurs groupes de l'OAR ; le groupe porte le nom de l'élément d'inventaire (la racine de l'objet est renommée), pour que `--name` et `--filter` fonctionnent.
- Un objet « combiné » (`CoalescedObject`) est séparé en ses groupes, qui gardent leur disposition relative.
- Les objets contenus dans le contenu d'un autre (boîtes, `TaskInventory`) sont ajoutés aussi, jusqu'à 3 niveaux, une seule fois chacun ; leur nom est « parent / nom » ; `--no-nested` les ignore.
- Les positions d'origine se chevauchent : chaque groupe (ou objet combiné) reçoit une case sur une grille, séparée de ses voisines par `--margin` mètres (4 par défaut), sans terrain (le sol d'un extrait est alors son point le plus bas). La taille de la région grandit par pas de 256 m si besoin. **Estimation** : l'étendue d'un groupe pour sa case est calculée avec les positions et les échelles des parties, sans les rotations.
- L'octet nul qui termine les XML de l'IAR est retiré ; seuls les assets utiles à la 3D sont copiés (meshes, textures, matériaux).
- **Non pris en charge** : attachements et vêtements (pas d'avatar). **Essayé** : tests automatiques sur un IAR fabriqué par `tests/iar2oar.py` ; par Klaatou, sur un vrai IAR de 34 éléments (OAR produit, GLB fait avec convoar, ouvert dans Blender, 06/11/2026), puis avec la version entrée dans le dépôt (08/11/2026). Les erreurs de texture de convoar sur un IAR peuvent venir de l'IAR lui-même (assets absents ou vides) : les faces concernées sont grises.
- Options, langue, anciens noms : comme au § 3.7.

### 3.9 Lanceur graphique : `web3d_gui.py`

`tools/web3d_gui.py` (fabriqué dans `dist/`) ouvre les outils dans une fenêtre, sans taper de commande : on choisit l'outil dans une liste, on remplit les options, il lance l'outil et montre sa sortie. Il lit les options dans l'outil lui-même (rien ne peut manquer, aucun outil n'est modifié). Il demande `tkinter` (livré avec Python sous Windows ; sous Linux, le paquet `python3-tk`).

| Pour | Commande |
| --- | --- |
| Ouvrir la fenêtre | `python web3d_gui.py` |
| L'ouvrir sur un outil | `python web3d_gui.py --tool oar2glb` |
| Voir ce que créeraient les raccourcis, sans rien écrire | `python web3d_gui.py --shortcuts --dry-run` |
| Créer les raccourcis | `python web3d_gui.py --shortcuts` |
| Les supprimer | `python web3d_gui.py --remove-shortcuts` |

- **Les outils** : `glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`, `glb-stats`, `oars2site`, `renommer_region`, `ou_est`, `verif_radios`, `config_regions` (`--tool NAME`). Sous le choix de l'outil, une ligne « Fonction : » dit en une phrase ce que fait l'outil choisi (1.10.4). Le serveur de présence n'y est pas : il reste lancé, ce n'est pas une commande d'un instant.
- **La fenêtre** : en haut, la liste des outils et un champ de recherche, puis la liste « Exemples » ; au milieu, une ligne par option (case à cocher, liste de choix, nombre, chemin avec les boutons Fichier… et Dossier…, « option seule » pour une valeur facultative, champ de plusieurs lignes pour une option répétable comme `--group` ou `--exclude`, oui/non pour les paires `--x` et `--no-x`) ; en bas, l'aide de l'option sous le curseur, la commande qui en résulte, les boutons Lancer (Ctrl+Entrée), Arrêter, Copier la commande et Tout effacer, puis la sortie de l'outil.
- **Les exemples** : la liste « Exemples » propose 2 à 6 usages de base de l'outil affiché (pour `extraire_batiments` : lister les groupes, en extraire un par son numéro ou par son nom, en réunir plusieurs, simuler l'extraction de tout). Choisir un exemple **efface les champs puis les remplit** : la commande équivalente se met à jour et l'aide dit de remplacer les noms d'exemple (`Atoll.glb`, `ADRESSE`, `MA_CLE`…) par les siens. Rien ne se lance tout seul ; on peut modifier les champs avant de cliquer sur Lancer. La liste est inactive pendant un lancement et revient à son invite quand on change d'outil. Les exemples sont écrits dans la table `EXEMPLES` de `web3d_gui.py` (titres dans `src/i18n`, clés `py.gui.ex.*`) ; un exemple qui ne correspond pas aux options de l'outil installé (version plus ancienne) affiche un message au lieu de remplir les champs.
- **Les champs à corriger** : un nombre illisible ou un choix hors de la liste est marqué d'un « ! » (jamais par la couleur seule), et Lancer le refuse en disant lequel.
- **Les valeurs par défaut** : affichées à droite de la ligne. Quand l'aide de l'option décrit le défaut sans le chiffrer (`--spectate` : actif dès qu'une `--presence-url` est donnée ; `-o` : « <nom> - Offline.html » à côté du `.glb`), la ligne dit « défaut : voir l'aide ».
- **Les raccourcis** (Windows) : `--shortcuts` crée huit fichiers `.lnk` sur le bureau : « Web_3d - lanceur » et un par outil (sept outils depuis la 1.10.3). Ils lancent `pythonw.exe` (pas de fenêtre console noire) et portent l'icône du projet (`favicon.ico`, à côté du script). Relancer `--shortcuts` remplace les raccourcis existants ; `--shortcuts-folder FOLDER` choisit un autre dossier ; `--dry-run` dit ce qui serait fait. Si Python est déplacé ou réinstallé, relancer `--shortcuts`.

![Les huit raccourcis sur le bureau Windows](../images/raccourcis.png)

- **L'icône de la fenêtre** (1.10.3) : sous Windows, la fenêtre prend l'icône du projet (`favicon.ico`, à côté du script, celle des raccourcis). Ailleurs, Tk ne lit pas l'ICO : Pillow le lit et pose l'icône, et sans Pillow l'icône par défaut reste. Une icône absente n'arrête jamais le lanceur.

- **Langue et version** : `--lang` et `WEB3D_LANG` (§ 7.50), `--version`.
- **Essayé** : tests automatiques sous Linux avec un écran virtuel (`tests/gui.py` : les options de chaque outil, une par une, acceptées par le vrai parseur de l'outil ; chaque exemple de chaque outil accepté par ce parseur et rechargé à l'identique par la fenêtre) ; par Klaatou sous Windows : la fenêtre, la liste des outils et les raccourcis avec l'icône du projet (08/11/2026), la liste d'exemples (10/11/2026). **Python 3.10 à 3.14** : les outils s'ouvrent (`--help`) sous ces versions (`tests/python_recent.py`, essayé dans le bac à sable) ; `glb2html.py` ne s'ouvrait pas sous Python 3.14 avant la 1.10.4 (`BooleanOptionalAction` y refuse `metavar`) ; essayé par Klaatou sous 3.14 et 3.12 (12/11/2026). Essayé par Klaatou sous Windows (capture du 13/11/2026) : l'icône de la fenêtre (barre de titre), `glb-stats` dans la liste, la ligne « Fonction » et les huit raccourcis. **Non essayé** : macOS, Linux avec un vrai écran, les sélecteurs de fichier.

### 3.10 Matériaux PBR d'OpenSim 0.9.3 (1.9.12 à 1.9.14)

convoar (mai 2022) ne lit pas les matériaux PBR. `oar2glb.py` les lit lui-même dans l'OAR et, une fois convoar passé, donne à chaque face concernée son vrai matériau glTF : couleur de base, métal et rugosité, normale, occlusion, émissif, facteurs, mode alpha, double face, et les surcharges propres à l'objet. C'est automatique quand l'OAR contient du PBR ; `--no-pbr` l'empêche.

**Ce qui est lu dans l'OAR** (d'après le code d'OpenSim, puis vérifié sur un OAR réel) :

| Où | Ce que c'est |
| -- | ------------ |
| paramètre supplémentaire `0x80` (`<ExtraParams>`) de la prim | un matériau PBR (UUID) par face |
| `assets/UUID_prmat.dat` | le matériau : un en-tête LLSD binaire autour d'un glTF 2.0 en texte (couleur, métal/rugosité, normale, occlusion, émissif) |
| `<MatOvrd>` | surcharges par face : `bc` couleur de base, `mf` métal, `rf` rugosité, `ec` émissif, `am` mode alpha, `ac` seuil alpha, `ds` double face, `tex` textures de remplacement, `ti` transformations de texture (écrites en `KHR_texture_transform`) |
| matériau `968cbad0-4dad-d64e-71b5-72bf13ad051a` | le matériau par défaut d'OpenSim, jamais écrit dans un OAR : pris pour un matériau vierge (blanc, métal 1, rugosité 1, comme le glTF et le viewer Second Life), auquel les surcharges s'appliquent |

**Règles d'application**

- La primitive glTF *j* reçoit le matériau de la face *j* (convoar écrit une primitive par face qui a de la géométrie, dans l'ordre des faces).
- Une sphère entière n'a qu'**une** face dans OpenSim. La petite calotte que convoar en fait une seconde primitive prend le matériau de la face 0 (sinon elle montrait un disque d'une autre texture). Les sphères creuses ou coupées, et les autres formes, ne reçoivent pas cette règle.
- Un maillage partagé par des prims de matériaux différents est copié.
- Dans une surcharge `tex`, un UUID nul veut dire « pas de surcharge » et `ffffffff-ffff-ffff-ffff-ffffffffffff` « retire la texture » (d'après le code du viewer Second Life).

**Textures.** Les textures PBR (JPEG 2000 dans l'OAR) sont lues dans une **seconde lecture de l'OAR**, décodées avec **Pillow** (`pip install pillow`), réduites à `--pbr-size` pixels de côté (512 par défaut ; 0 garde la taille d'origine), puis rangées dans le GLB en JPEG (PNG si elles sont transparentes). Sans Pillow, les matériaux sont appliqués sans leurs textures, avec un message. Une région qui montre un millier de matériaux PBR donne un GLB lourd : `--pbr-size 256` l'allège, et allège aussi la mémoire de la carte graphique.

**Dans le journal** : `[PBR] N prim(s) avec matériau PBR, M matériau(x), K texture(s), B octets ajoutés`, puis, s'il y a lieu, des avertissements : prims PBR sans nœud dans le GLB, matériaux cités mais absents de l'OAR, textures absentes ou illisibles.

**Essayé** : l'OAR de la sandbox de la grille BloodMoon Pack, 1,45 Go (794 objets, 7 240 textures ; merci à son propriétaire, Vlad : voir les crédits du README), converti sous Windows avec `--pbr-size 256` en environ 2 min 12 s (11/11/2026) : 359 prims PBR, 291 matériaux, 1 007 textures, GLB de 73,7 Mo ; vu dans Blender, dans `glb-viewer.html` et dans la page : normales, métal et reflets visibles, billes grises là où OpenSim les montre grises. Klaatou a vu la mémoire monter à 61 Go pendant la conversion, sans qu'elle redescende ensuite : l'origine n'est pas établie (pas de relevé par processus). **Non essayé** : le mode tuiles avec ce GLB ; les sphères creuses ou coupées ; les formes autres que sphères, cubes et cylindres ; un OAR de cette taille sous Linux ; une comparaison côte à côte avec un viewer OpenSim (seulement des captures regardées à l'œil).

### 3.11 Sous Linux : convoar avec Mono (1.9.11)

Sous Linux, `oar2glb.py` lance `convoar.exe` avec `mono` (chemin absolu, `LC_ALL=C` pour des nombres en `0.5`, et `LD_LIBRARY_PATH` qui commence par le dossier de `convoar.exe` pour la bibliothèque openjpeg fournie). Le dossier `dist/convoar/` est celui de Windows et sert tel quel. Un programme sans `.exe` (script, `convoar` du PATH) est lancé comme avant.

Paquets à installer (Debian 13, Ubuntu), en `root` :

```bash
apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil
```

Sans `mono`, `oar2glb.py` s'arrête avec ce message et cette liste. Ensuite : `python3 oar2glb.py ~/NOM.oar --nopause`. Pour les textures PBR : `pip install pillow`.

**Pourquoi pas le port .NET 8 de convoar.** Essayé (forks `net8-pbr`, 11/11/2026), il démarre sous Linux mais s'arrête au premier `System.Drawing.Bitmap` (`PlatformNotSupportedException` : .NET 8 n'accepte `System.Drawing.Common` que sous Windows). Mono, avec le `convoar.exe` d'origine, fonctionne.

**Essayé** : Debian 13 (Mono 6.12) avec un petit OAR de 4 objets : la géométrie du GLB est identique, octet pour octet, à celle d'une conversion sous Windows (seul l'encodeur JPEG de `libgdiplus` change un peu les textures) ; Ubuntu 24 (Mono 6.8) avec des extraits de la sandbox BloodMoon Pack, PBR compris. **Vos retours sont les bienvenus** (autres distributions, grandes régions, macOS) pour valider complètement cette voie. Point connu : sur un extrait de 20 objets, convoar sous Mono n'a pas écrit son fichier `.buf` (`BAssetStorage.cs:138`, `WriteAsync` sans `await` dans le code d'origine) ; non corrigé.

### 3.12 Alléger les textures et lire leurs tailles (1.10.20 à 1.10.23)

Pourquoi : la page télécharge le GLB, donc ses textures. Les réduire allège le GLB et rend les textures enregistrées moins utiles (sans empêcher de les copier : tout ce que la page affiche est téléchargeable, voir `MODELE_DE_MENACE.md` § 5) ; la géométrie n'est pas touchée et la région est plus floue de près. Deux réglages indépendants, qui se combinent :

- **`--tex-size N`** change le nombre de pixels : N vaut 0 (rien) ou de 16 à 8192 (par exemple 1024, 512, 256) ; une texture dont le plus grand côté dépasse N est ramenée à N, en JPEG, ou en PNG si elle est transparente.
- **`--tex-quality Q`** compresse en JPEG de qualité Q (de 1, très dégradé, à 95, proche de l'original) sans changer les pixels ; seul, il recompresse les textures opaques (l'original est gardé si ce n'est pas plus léger) ; avec `--tex-size`, il règle aussi la qualité des textures réduites (85 si absent). Une texture transparente n'est jamais recompressée : seul `--tex-size` l'allège.
- Les images des matériaux PBR ne sont pas concernées (`--pbr-size`, § 3.10).
- **Tableau des tailles** : à la fin de chaque conversion, `oar2glb.py` affiche le nombre et le poids des textures ordinaires par tranche de plus grand côté (jusqu'à 256, de 257 à 512, de 513 à 1024, de 1025 à 2048, au-delà), avant toute réduction. `glb-stats.py NOM.glb` donne le même tableau pour un GLB déjà fait, avec les images PBR à part. Il sert à choisir N : regarde où est le poids.
- **`--tex-only GLB`** applique `--tex-size` et/ou `--tex-quality` à un GLB déjà fait, sans refaire la conversion : il écrit `NOM-tex1024.glb`, `NOM-q60.glb` ou `NOM-tex1024-q60.glb` à côté (ou le fichier de `--output`) ; l'original n'est jamais modifié, le GLB n'est pas chargé en entier, et rien n'est écrit si rien ne change. Il affiche le poids avant et après et la durée.

**Essayé** : avec un faux convoar et des GLB faits à la main (`tests/tex_size.py`, `tests/tex_tableau.py`, `tests/tex_seul.py`) ; le résultat de `--tex-only` est identique, octet pour octet, à celui des mêmes options données à la conversion. **Non essayé** : un vrai OAR avec le vrai convoar, Windows, la durée et la mémoire sur un GLB de plusieurs centaines de Mo, l'aspect des textures réduites dans la page.

### 3.13 Le niveau d'eau de l'OAR place la mer des pages (1.10.26)

Pourquoi : avant, la mer d'une page n'avait aucun lien avec la région (une constante, dans un repère que le viewer décale selon le modèle). Elle vient maintenant de l'OAR.

- `oar2glb.py` lit le `WaterHeight` des fichiers `settings/` de l'OAR (20 m, l'eau d'OpenSim, s'il n'y en a pas) et l'inscrit dans le GLB (`asset.extras.waterHeight` et `waterSource`, `oar` ou `default`). Il l'affiche : `[eau] niveau d'eau de la région : N m (lu dans ...)` ; sans `WaterHeight`, il avertit. `glb2tiles.py` le reprend dans l'index des tuiles (`waterHeight`, `REFERENCE_JSON.md` § 11.7).
- `glb2html.py` en fait la clé de config `seaM` : la mer, en mètres du repère de la région, comme le curseur de Réglages (§ 9.19). Le viewer place la mer à `seaM` plus le décalage du modèle : c'est ce qui évite une mer trop haute ou trop basse.
- Priorités : `--water-from OAR` (lit le niveau d'un OAR), puis `--sea-m M`, puis le niveau d'eau du GLB (ou de l'index des tuiles), sauf si `--sea-y` est donné : `--sea-y` garde son ancien sens (repère de la page) et pas de `seaM`.
- Corriger une région déjà convertie, sans la reconvertir : `python glb2html.py --update -o "region.html" --shared-shell --water-from "NOM.oar"` écrit `seaM`, qui l'emporte sur l'ancien `seaY` ; `--update --sea-m 9` l'écrit à la main (9 = la valeur du curseur qui convient) ; `--update --sea-y 12` retire `seaM`. Un OAR sans `WaterHeight` est refusé.
- Le curseur de Réglages part de `seaM` ; le choix du visiteur (retenu dans son navigateur) le remplace ; « Valeurs d'origine » y revient. Les pages sans `seaM`, c'est-à-dire toutes les anciennes, ne changent pas.

**Essayé** (Chromium sous Linux, `tests/mer_auto.py`) : niveau inscrit avec et sans `WaterHeight`, mer à `seaM` plus décalage, curseur, `--update` sous toutes ses formes, mode tuiles. **Non essayé** : une vraie région de boutique, Windows et Edge ; quand l'OAR n'a pas de `WaterHeight`, la mer reste à 20 m (aucune estimation d'après le terrain) ; `glb-viewer.html` n'utilise pas encore le niveau automatique, sa ligne « mer » reste `seaY`.

## 4. Mesurer et découper une grosse région

Pour une région énorme : mesurer avec `glb-stats.py` (par `--analyse` de `glb2tiles.py`), découper avec `glb2tiles.py`, compresser les tuiles. Pour charger le résultat dans la page : chapitre 8.

### 4.1 Découper un GLB énorme en tuiles (`tools/glb2tiles.py`, v28 ; `--exclude` et pause en v29 ; images invalides et vue d'ensemble en v31)

`glb2tiles.py` découpe un GLB trop lourd en **tuiles autonomes** : chacune est un GLB valide (ouvrable seul dans `glb-viewer.html`), avec ses propres nœuds, meshes, matériaux et images, aux coordonnées d'origine (aucun recentrage). Cet outil **écrit les tuiles, leur liste et (v31) une vue d'ensemble légère de toute la région** ; c'est la coquille qui les charge autour de l'avatar (v30, voir § 8). Python standard seulement. Le GLB d'entrée n'est jamais chargé en entier : l'en-tête JSON est lu, puis les indices, positions et images par morceaux.

`glb-stats.py` doit rester **à côté** de `glb2tiles.py` (fonctions de mesure communes) ; `python build.py` met les deux dans `dist/`.

#### 4.1.1 Les commandes (PowerShell, une seule ligne)

| Pour                                                        | Commande                                                                                                                                                      |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Voir la version                                             | `python glb2tiles.py --version`                                                                                                                               |
| Mesurer et obtenir une recommandation, sans rien écrire     | `python glb2tiles.py "P:\...\Region.glb" --analyse`                                                                                                           |
| Découper (recommandation « découper »)                      | `python glb2tiles.py "P:\...\Region.glb"`                                                                                                                     |
| Découper même si la recommandation est « pas de découpage » | `python glb2tiles.py "P:\...\Region.glb" --force`                                                                                                             |
| Écrire ailleurs qu'à côté du GLB                            | `python glb2tiles.py "P:\...\Region.glb" --output "P:\...\tuiles"`                                                                                            |
| Découper sans la vue d'ensemble                             | `python glb2tiles.py "P:\...\Region.glb" --no-overview`                                                                                                       |
| Refaire **seulement** la vue d'ensemble (tuiles intactes)   | `python glb2tiles.py "P:\...\Region.glb" --overview-only` avec **les mêmes options de découpage** (`--output`, `--budget`, `--exclude`…) que la première fois |
| Écarter les « boîtes de livraison » d'un fournisseur        | `python glb2tiles.py "P:\...\Region.glb" --analyse --exclude "Freebies 20"` puis la même commande sans `--analyse`                                            |

Commencer par `--analyse` : elle donne les mesures de `glb-stats.py`, les 10 meshes les plus lourds (octets compactés, étendue en mètres), les 10 instances les plus éloignées du centre médian (valeurs aberrantes), le nombre de tuiles prévu avec les paramètres choisis, le facteur de duplication prévu, le nombre d'objets racine gardés entiers ou répartis, et une phrase de recommandation : « pas de découpage nécessaire » ou « découper : budget N Mo, T tuiles, duplication F ». Un GLB léger répond « pas de découpage nécessaire » et rien n'est écrit (même sans `--analyse`, sauf avec `--force`).

#### 4.1.2 Les paramètres

| Option                                 | Défaut        | Sens                                                                                                                                                                                                               |
| -------------------------------------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `--budget`                             | 32            | Mo par tuile (poids autonome : primitives distinctes compactées + images distinctes)                                                                                                                               |
| `--budget-triangles`                   | 1500000       | triangles par tuile (le poids en Mo ne suffit pas : un bloc peut avoir 5 M de triangles pour 70 Mo)                                                                                                                |
| `--min`                                | 16            | côté minimal d'une cellule, en m : on ne subdivise plus en dessous                                                                                                                                                 |
| `--whole-weight`                       | 16            | Mo : un objet racine plus léger que cela peut rester entier                                                                                                                                                        |
| `--whole-extent`                       | 256           | m : …et plus petit que cela (les deux conditions ensemble ; l'étendue seule ne décide pas)                                                                                                                         |
| `--threshold`, `--threshold-triangles` | 150 (350 avec `--compress`), 20000000  | sous ces deux valeurs : « pas de découpage nécessaire »                                                                                                                                                            |
| `--outlier`                            | 1000          | m : une instance plus loin que cela du centre médian, ou plus grande, est signalée                                                                                                                                 |
| `--block`                              | 256           | côté des blocs de la partie `glb-stats` de `--analyse`                                                                                                                                                             |
| `--output`                             | à côté du GLB | dossier de sortie                                                                                                                                                                                                  |
| `--force`                              |               | découper même sous les seuils                                                                                                                                                                                      |
| `--exclude REGEX`                      |               | retire du découpage les objets racine dont le nom correspond (insensible à la casse, répétable ; voir ci-dessous)                                                                                                  |
| `--exclude-max-triangles`              | 24            | triangles au plus dans l'objet racine, tous meshes compris, pour être exclu                                                                                                                                        |
| `--exclude-max-meshes`                 | 1             | meshes au plus dans l'objet racine pour être exclu                                                                                                                                                                 |
| `--no-refs`                            |               | ne pas écrire `extras.ref` / `extras.box` dans les nœuds des tuiles (format de la v31 : zones liées à un objet impossibles en mode tuiles)                                                                         |
| `--no-overview`                        |               | ne pas écrire `NOM.overview.glb`                                                                                                                                                                                     |
| `--overview-only`                      |               | n'écrire que `NOM.overview.glb` et sa mention dans `NOM.tiles.json` ; le découpage recalculé doit retrouver exactement les tuiles de `NOM.tiles.json` (sinon : erreur « ne correspond pas », utiliser les mêmes options) |
| `--ov-budget`, `--ov-budget-triangles` | 25, 1500000   | Mo et triangles de toute la vue d'ensemble                                                                                                                                                                         |
| `--ov-threshold`                       | 3             | m : les objets dont la plus grande dimension est plus petite sont omis (le budget peut relever ce seuil)                                                                                                           |
| `--ov-threshold-max`                   | 24            | m : si le budget oblige à omettre des objets plus grands que cela, la résolution baisse                                                                                                                            |
| `--ov-resolution`                      | 10            | cellules sur la plus grande dimension d'une primitive pour le regroupement de sommets (plus grand = plus fin et plus lourd)                                                                                        |
| `--ov-terrain-step`                    | 4             | m : pas du réseau du terrain dans la vue d'ensemble                                                                                                                                                                |
| `--nopause`                            |               | ne pas attendre Entrée à la fin (la pause est aussi supprimée quand il n'y a pas de console : script, tâche planifiée ; et avec `--help` ou `-h` depuis la 1.10.3)                                                                                             |
| `--copyright TEXT`                     |               | mention de droits écrite dans chaque tuile et dans la vue d'ensemble (champ `asset.copyright` de glTF) ; par défaut celle du GLB d'origine s'il en a une (`oar2glb.py --copyright`) ; sans l'une ni l'autre, rien n'est écrit |

#### 4.1.3 Exclure des objets (`--exclude`, v29)

Certains catalogues posent à côté de chaque bâtiment une « boîte de livraison » (cube texturé de 12 triangles, un seul mesh) dont le nom se termine par celui du fournisseur, par exemple « City Stores - Box - RAKis Freebies 2019 ». `--exclude "Freebies"` les retire, **à condition** que l'objet racine ait aussi au plus `--exclude-max-triangles` triangles (tous meshes compris) **et** au plus `--exclude-max-meshes` meshes. Sans ces garde-fous le nom du fournisseur retirerait aussi de vrais bâtiments (« Jewel Box House V17 with Stairs - RAKis Freebies 2 » : 143 meshes, conservé). La décision ne dépend **jamais de l'étendue** : la boîte englobante d'un petit mesh qui partage un tampon de sommets avec d'autres est gonflée, jusqu'à plusieurs dizaines de mètres pour un cube de 12 triangles.

- Plusieurs `--exclude` s'additionnent. Une expression invalide donne un message clair (`Expression régulière invalide pour --exclude`) et rien n'est lu.
- Les nœuds retirés sont l'objet racine et tous ses descendants ; aucun autre objet ne change. Les exclus n'entrent ni dans les tuiles ni dans les calculs de poids, de triangles et de budget (la recommandation « pas de découpage » retire aussi leurs octets de la taille du GLB). Le GLB d'origine n'est pas modifié ; la partie `glb-stats` de `--analyse` décrit le fichier d'origine.
- `--analyse` et le rapport final donnent : le nombre d'objets exclus, les triangles retirés, les octets gagnés (géométrie et images qu'aucun objet conservé n'utilise ; **0** quand tous les exclus partagent leurs primitives ou leurs images avec des objets conservés, par exemple un cube commun : le rapport le dit alors, et chiffre les octets partagés non gagnés), le nombre d'objets au nom correspondant mais conservés par les garde-fous, et les 20 noms les plus fréquents avec leur nombre. `NOM.tiles.json` reçoit une clé `excluded` (motifs, garde-fous, `count`, `triangles`, `bytesSaved`, `bytesShared`, `names`) seulement quand `--exclude` est utilisé.

#### 4.1.4 Références d'objets (v32) : lier une zone à un objet en mode tuiles

Chaque nœud copié dans une tuile reçoit dans ses `extras` : **`ref`**, sa référence stable dans le modèle d'origine, et **`box`**, la boîte (monde, 6 nombres en m) de **l'objet entier**, même quand il est réparti sur plusieurs tuiles (chaque morceau porte la même boîte). `NOM.tiles.json` porte `"nodeRefs": 1`.

- **Règle de la référence** (celle de `nom#index` du mode GLB unique, calculée sur le GLB entier) : le **nom** du nœud (à défaut le nom de son mesh) s'il est unique dans tout le modèle ; sinon **`nom#index`**, index = rang du nœud parmi les nœuds de ce nom, dans l'ordre de parcours (pré-ordre, enfants dans l'ordre du fichier). Les objets retirés par `--exclude` comptent dans les rangs (une référence ne change pas quand on exclut autre chose). Un nœud sans nom n'a pas de référence ; une référence de plus de 200 caractères n'est pas écrite.
- Ces références sont celles des **noms du GLB**, pas celles que verrait le viewer en ouvrant le même GLB entier (le chargeur de three.js renomme les doublons) : une zone liée écrite en mode tuiles s'utilise en mode tuiles.
- **Coût mesuré** (GLB synthétique de 40 000 nœuds) : +0,5 s sur 8 s, +3 Mo sur 230 Mo de tuiles.
- Des tuiles écrites **avant la v32** n'ont pas ces extras : les zones liées y restent ignorées. `glb2tiles.py --analyse` (et `--overview-only`) le signalent quand `NOM.tiles.json` existe déjà sans `nodeRefs` ; `glb2html.py --tiles` aussi, s'il y a des zones liées. Il faut **refaire le découpage** (sans `--overview-only`).

#### 4.1.5 Images vides ou invalides (v31)

Une image embarquée **de 0 octet**, d'un **autre format** que PNG, JPEG ou WebP, ou **tronquée** fait échouer le chargement de la tuile dans le navigateur (« THREE.GLTFLoader: Couldn't load texture ») : mesuré dans Chromium, `createImageBitmap` échoue aussi sur un PNG, un JPEG ou un WebP coupé, pas seulement sur une image vide. Sur la région « Free House Gallery 4X4 », 778 images sur 19 799 étaient dans ce cas (toutes avec un `bufferView` de `byteLength` 0).

- À l'écriture, chaque image de ce genre est remplacée par **un PNG gris de 4 x 4 pixels** (gris 128, celui des textures remplacées par `oar2glb.py`), **écrit une seule fois par tuile** et partagé par toutes les références de cette tuile (nom `image-remplacee`). Les matériaux, les textures et les coordonnées de texture ne changent pas.
- Vérification sans décoder : PNG = blocs chaînés jusqu'à `IEND` ; JPEG = marqueur de fin `FFD9` en dernier (aux zéros et espaces de bourrage près) ; WebP = taille RIFF contenue dans le fichier. Seuls l'en-tête, la fin et les en-têtes de blocs sont lus (jamais l'image entière). Un fichier qui serait décodé par Chromium malgré une fin inhabituelle serait remplacé à tort : le nombre rapporté permet de s'en apercevoir.
- `--analyse` et le rapport final donnent « Images vides ou invalides remplacées… : N distincte(s), M occurrence(s) » (une occurrence = une image écrite dans une tuile). `NOM.tiles.json` reçoit `"replacedImages": {"distinct": N, "occurrences": M, "grey": 128}` et chaque tuile son propre nombre.

#### 4.1.6 Vue d'ensemble (`NOM.overview.glb`, v31)

But : en vue globale, voir **toute** la région ; en promenade, voir **au loin** au-delà des tuiles chargées. Les tuiles détaillées restent la seule source des collisions et du sol.

- **Écrite avec les tuiles** (ou seule avec `--overview-only`), à côté de `NOM.tiles.json`, et référencée dans `NOM.tiles.json` (clé `overview` : `file`, `bytes`, `triangles`, `terrainTriangles`, `objects`, `candidates`, `omitted`, `effectiveMinExtent`, `effectiveTerrainStep`, `resolution`, `seconds`, `foliage`, `shapes`, `colors`, `params`).
- **Un nœud par fichier de tuile**, nommé comme la tuile (`NOM.tiles/T_3_2_5.glb`, et `extras.tile`) : la page masque la cellule dès que la tuile détaillée est **affichée** et la réaffiche quand la tuile est déchargée ou en échec. Les objets d'une cellule sont exactement ceux de la tuile : pas de double affichage, pas de trou pendant le chargement.
- **Des couleurs, et une image pour les feuillages (1.16.4).** Les couleurs sont des **couleurs de sommets** : chaque matériau devient une couleur unie, la **couleur moyenne de sa texture** si Pillow est installé (moyenne en espace linéaire, pondérée par l'opacité), sinon sa **couleur de base**. Les couleurs de sommets du terrain sont conservées. Un sol d'un seul tenant (60 m et plus, image non répétée) prend la couleur de l'image sous chaque sommet. Sans normales : la page affiche la vue d'ensemble en ombrage plat.
- **Feuillages (1.16.4, avec Pillow).** Un matériau `BLEND` ou `MASK` dont l'image a de vrais trous aux bords francs garde son image, réduite à 112 pixels et rangée avec les autres dans une seule planche (256 images au plus), découpée au seuil de 0,35 : deux matériaux en tout, donc deux appels de dessin par tuile. Une image répétée est coupée à chaque répétition. Un matériau `BLEND` dont l'image est pleine compte comme opaque. Le verre, les ombres floues, les voiles et les objets à squelette sont omis.
- **Pièces séparées (1.16.22).** Les rondelles d'un massif de fleurs ou les touffes d'un arbre ne sont jamais réunies entre elles : l'image s'étirerait de l'une à l'autre. Une pièce plate devient un carré ; s'il y en a trop, une partie est gardée, répartie partout et agrandie (3 fois au plus).
- **Formes répétées (1.16.23).** Des objets de même forme et de mêmes matières sont reconnus, même recopiés dans le GLB et même à des tailles différentes (rapport de 2 au plus entre les étirements des trois axes). La forme est écrite une seule fois, dans un nœud `web3d-formes` (un enfant `f0`, `f1`… par forme), et chaque copie tient en 38 octets (`extras.poses`, en base64 : forme, tuile, place, échelle, orientation). La page recopie les formes dans chaque tuile au chargement : autant d'appels de dessin qu'avant. Une page plus ancienne ne montre pas ces objets dans la vue d'ensemble : mettre la page à jour avec l'outil. Clé `shapes` du rapport : nombre de formes (`count`) et de copies (`instances`).
- **Finesse selon la place (1.16.4, 1.16.23).** Avec les réglages par défaut, la vue est d'abord essayée plus fine (objets de 1 m et 30 cellules, puis 1,5 m et 20, puis 2,5 m et 14) et gardée si toute la région tient dans 16 Mo (avant compression) et 1 500 000 triangles ; sinon les réglages par défaut (3 m, 10 cellules) s'appliquent. Quand la place manque, les feuillages ont d'abord 30 % du budget, puis ce que les autres objets laissent, et sont simplifiés davantage (jusqu'à 4 cellules) pour garder le plus d'arbres possible. Un `--ov-threshold` ou un `--ov-resolution` donné à la main est respecté tel quel.
- **Chaque primitive UNIQUE est simplifiée une seule fois**, puis recopiée avec la matrice de chacune de ses instances (jamais simplifiée par instance). Méthode : regroupement de sommets sur une grille de côté (plus grande dimension de la primitive) / `--ov-resolution` ; un sommet par cellule (moyenne), triangles dégénérés et doublons retirés. Python standard seulement ; Pillow est facultatif (couleurs moyennes).
- **Terrain simplifié à part.** Les pièces marquées `extras.terrain` (patches d'`oar2glb.py`) sont rééchantillonnées sur un **réseau régulier commun** de pas `--ov-terrain-step` : hauteur et couleur interpolées dans les triangles d'origine, une case appartient à une seule pièce (donc à une seule tuile). Un point du réseau sur un bord commun reçoit la même hauteur des deux côtés : **aucune fente entre les patches** (testé). Le terrain prend au plus la moitié des budgets ; sinon son pas grossit (× 1,5) jusqu'à ce qu'il tienne (dit dans le journal).
- **Objets omis.** Ceux dont la plus grande dimension est sous `--ov-threshold` (3 m par défaut : à 600 m, distance à laquelle la vue d'ensemble fait l'essentiel de l'image, 3 m couvrent environ 8 pixels sur un écran de 1 080 pixels de haut avec le champ de vision de 38 degrés ; à 210 m, limite du rayon de chargement, 22 pixels). Ce choix vient d'un calcul de taille à l'écran, **pas d'une mesure sur ta région** : `--analyse` imprime le nombre d'instances et de triangles au-dessus de 1, 2, 3, 4, 8, 16, 32 et 64 m pour décider sur tes données. Si le budget est atteint, les **plus grands objets sont gardés d'abord** et le seuil effectif monte (`effectiveMinExtent`) ; au-delà de `--ov-threshold-max` la résolution baisse et le calcul est refait.
- **Budgets** : 25 Mo et 1 500 000 triangles pour toute la région (`--ov-budget`, `--ov-budget-triangles`). Le rapport donne le poids, les triangles (dont le terrain), les objets gardés sur candidats, les objets omis (trop petits / par le budget / à squelette), les primitives translucides omises, les couleurs (moyennes de texture, illisibles, Pillow absent) et le temps.
- **Le GLB n'est jamais chargé en entier** (même lecture par morceaux de 4 Mo au plus que pour les tuiles), avec une progression (« [vue d'ensemble : primitives] … ») ; les pièces de terrain sont lues une à une.
- **Durée.** Débit mesuré sur des GLB synthétiques de taille croissante (0,5 ; 2 ; 8 ; 24 millions de triangles uniques) : environ 1,8 million de triangles uniques par seconde, linéaire (0,3 ; 1,2 ; 4,5 ; 13 s), soit 14 à 680 Mo de GLB pour 25 à 164 Mo de mémoire ; 20 000 petits meshes (4 millions de triangles, 40 000 instances) : 15 s, 377 Mo ; terrain de 1 024 m en 256 patches de 4 225 sommets : 3,6 s, 57 Mo. L'estimation pour la région de 1,3 Go est donnée dans `CHANGELOG.fr.md` (v31).

- **Images de la région (1.17.3).** Les 1 024 images qui comptent le plus (surface couverte et contraste) sont dans la vue d'ensemble, en 64 pixels : fenêtres, toits, murs. Les autres pièces gardent leur couleur moyenne. `--ov-images N` règle leur nombre ; 0 : couleurs unies. Une carte graphique qui en accepte moins montre celles qu'elle peut. Une page plus ancienne lit toujours ces vues et montre les couleurs unies.
- **Refaire la vue d'ensemble des régions déjà en ligne (1.17.2).** `glb2tiles.py --overview-site SITE` la refait d'après les tuiles publiées, même compressées : ni OAR ni GLB d'origine. Seuls changent `NOM.overview.glb` et sa fiche dans `NOM.tiles.json` ; l'ancienne reste si une tuile manque ou ne se lit pas, ou si la place manque sur le disque. `--only`, `--dry-run` ; `--force` refait aussi celles de la même version. Environ deux minutes pour une région de 124 tuiles. Pas à pas : `PROCEDURES_SIMPLES.md` § 5.

#### 4.1.7 Comment le découpage se décide

- Quadtree adaptatif sur le plan X,Z (Y est la hauteur), uniquement sur les cellules non vides. Une cellule est subdivisée tant que son poids autonome dépasse `--budget` **ou** ses triangles dépassent `--budget-triangles`, et que son côté dépasse `--min`.
- Un **objet racine** (nœud de premier niveau de la scène) reste **entier**, dans la cellule du centre de sa boîte, si son poids autonome ≤ `--whole-weight` **et** son étendue ≤ `--whole-extent`. Sinon il est **réparti instance par instance** : chaque instance va dans la cellule de son propre centre, et les nœuds parents sont recopiés (sans mesh) avec leurs transformations d'origine.
- Un objet qui porte un **skin** n'est jamais réparti : son objet racine entier va dans la tuile du centre de sa boîte, avec le skin, les nœuds de joints (même s'ils sont hors de l'objet) et les `inverseBindMatrices`.
- Les meshes partagés entre tuiles sont **dupliqués** dans chaque tuile qui les utilise (tuiles autonomes). La duplication réelle est écrite dans le rapport.
- Les sommets de chaque primitive sont **compactés** : seuls les sommets indexés sont gardés et renumérotés, avec le plus petit type d'indices (16 bits si possible). Les triangles sont identiques.
- Un mesh **unique** plus lourd que le budget (terrain, mer) ne peut pas être réparti à ce stade : sa cellule reste telle quelle, hors budget, avec un avertissement (nom, étendue, Mo).
- Un GLB compressé (Draco, meshopt) est refusé avec un message clair. Accessors `sparse` : refusés avec un message.

#### 4.1.8 Fichiers produits

`NOM.tiles/T_<niveau>_<i>_<j>.glb` (niveau et position de la cellule dans le quadtree), `NOM.tiles.json` (UTF-8 sans BOM) et `NOM.overview.glb` (v31), à côté du GLB `NOM.glb` :

```
{
 "version": 1,                      version du format
 "generator": "glb2tiles v28 (21/10/2026)",
 "source": "NOM.glb",
 "extent": {"min": [x,y,z], "max": [x,y,z]},     étendue globale du contenu
 "params": {"budgetMB": 32, "budgetTriangles": 1500000, "minCell": 16, "wholeWeightMB": 16, "wholeExtent": 256,
            "thresholdMB": 350, "thresholdTriangles": 20000000, "outlier": 1000},
 "warnings": ["..."],               tuiles hors budget, valeurs aberrantes, extensions non recopiées
 "roots": {"whole": 1700, "split": 125},         objets racine gardés entiers / répartis
 "duplication": 1.8,                somme des octets de géométrie des tuiles / géométrie unique du GLB
 "nodeRefs": 1,                     extras.ref / extras.box dans les nœuds des tuiles (v32 ; 0 avec --no-refs)
 "replacedImages": {"distinct": 778, "occurrences": 1200, "grey": 128},    images vides ou invalides remplacées (v31)
 "waterHeight": 20.0,              niveau d'eau de l'OAR, repère de la région (1.10.26 ; absent des index plus anciens)
 "overview": {"file": "NOM.overview.glb", "bytes": 23000000, "triangles": 1400000, "terrainTriangles": 131072,
              "objects": 21000, "candidates": 30000, "omitted": {"small": 9000, "skinned": 12, "translucentPrimitives": 800, "budget": 0},
              "effectiveMinExtent": 3, "effectiveTerrainStep": 4, "resolution": 10, "seconds": 95.0, "foliage": {"images": 82, "resolution": 10}, "shapes": {"count": 540, "instances": 6200}, "colors": {...}, "params": {...}},   (v31)
 "tiles": [{"file": "NOM.tiles/T_3_2_5.glb", "level": 3, "i": 2, "j": 5,
            "min": [x,y,z], "max": [x,y,z],   boîte du contenu réel de la tuile (un objet qui déborde de sa cellule reste couvert)
            "instances": 812, "triangles": 410233,
            "bytes": 21345678, "geometryBytes": 9001234, "imageBytes": 12000000, "replacedImages": 2}]
}
```

Relancer réécrit les `T_*_*_*.glb` du dossier `NOM.tiles/` ; **ensuite** (v31), les `T_*_*_*.glb` d'une exécution précédente qui ne figurent plus dans le nouvel index sont **supprimés** et le rapport en donne le nombre (les autres fichiers du dossier ne sont pas touchés). `--overview-only` ne touche à aucune tuile.

#### 4.1.9 Lire le journal (`glb2tiles.log`, à côté du script)

Première ligne : `[glb2tiles] v31 (22/10/2026)`. L'avancement est écrit toutes les 5 % ou 10 s. Le rapport final donne : nombre de tuiles, médiane / 90 % / maximum du poids et des triangles, duplication réelle, nombre de racines entières et réparties, avertissements, temps total. `python glb2tiles.py --version` affiche la version sans journal ni pause.

Dans `--analyse`, la ligne « Lecture » indique les octets lus. Les positions ne sont lues que pour les primitives qui n'utilisent qu'une partie d'un tampon de sommets partagé (la boîte de l'accessor serait trop grande) ; les autres boîtes viennent de l'en-tête.

### 4.2 Compresser les tuiles et les régions : `glb2tiles.py --compress` et `--compress-site`

`--compress` compresse chaque `.glb` écrit (tuiles et vue d'ensemble) avec `gltfpack` (`-cc -kn -ke -km -vpf -vtf`, jamais `-tc`) : fichiers environ deux fois plus petits, mêmes noms de nœuds, mêmes `extras`, mêmes matériaux. `gltfpack` est cherché dans le `PATH`, sinon lancé par `npx` (Node requis) ; s'il manque, rien n'est modifié. Un fichier déjà compressé est sauté (jamais recompressé). `NOM.tiles.json` n'est pas modifié. La page lit ces fichiers sans réglage (décodeur `meshopt` intégré). `oars2site.py` compresse d'office (1.15.281) ; pour des tuiles déjà découpées : `glb2tiles.py --compress-site` (`CONVERTIR_OARS.md` § 11). Les faces d'un objet dont une partie seulement brille restent séparées, si `NOM.lights.json` est à côté des tuiles.

**Régions en un seul GLB (1.15.285).** `--compress-site` traite aussi les régions sans tuiles (`NOM.glb`, sans `NOM.tiles.json`), et `oars2site.py` les compresse d'office. Toutes les faces y restent séparées : la page recentre ces régions d'après leurs morceaux, et des faces réunies décaleraient le décor par rapport aux zones. Avant de remplacer l'original, le fichier compressé est comparé avec lui : mêmes objets, noms, places et faces. Au moindre écart, ou si le GLB contient des animations, l'original reste et la région est signalée. Les zones, les objets déplacés ou effacés et les modifications gardées par le serveur continuent de désigner les bons objets.

**Ce qu'il faut savoir.** Un fichier compressé ne se décompresse pas à l'identique : l'original vient de l'OAR, ou d'une copie faite avant. Les sommets bougent de 2 mm au plus (mesuré sur une région). Les images ne changent pas : une région faite surtout de textures maigrit peu. `glb2tiles.py` ne découpe pas un GLB compressé. Le copyright inscrit par `--copyright` est gardé depuis la 1.15.285 ; les tuiles compressées avant l'ont perdu. Mesuré par Klaatou le 23/12/2026 : 126 régions en tuiles, de 26,5 à 11,1 Go en 16 minutes.

## 5. Poser les zones (le viewer)

Le viewer (`glb-viewer.html`) est la page que tu ouvres avec ton `.glb`. Elle sert à **regarder** le modèle, à **régler** son affichage (mer, rotation, caméra, fiche de la région…), à **poser les zones** (points d'arrivée, portails, panneaux, liens, images, zones privées : voir le vocabulaire, § 1.1), à **capturer la vignette** de la carte des mondes et à **exporter** la page autonome, les zones (`NOM.zones.json`) et `regions.json`. Champs de `NOM.zones.json` : `REFERENCE_JSON.md` § 11.4. Pour que la page publiée voie les changements : § 6.16.

**Liste des types de zones.** Il y en a dix. À l'écran, une zone peut être un panneau, un anneau au sol, une image, une vidéo, un modèle, ou un objet de la région.

- **Point d'arrivée** (`arrival`) : où l'on apparaît, § 5.4.
- **Portail** (`portal`) : passage vers une autre région, ou un autre endroit.
- **Lien web** (`link`) : ouvre une page, aussi dans une fenêtre flottante, § 5.7.1.
- **Image** (`image`) : tableau sur un mur, ou diaporama d'un dossier, § 5.11 et § 5.24.
- **Écran vidéo** (`video`) : une vidéo ou une liste, § 5.21.
- **Radio** (`radio`) : flux d'une webradio, § 5.19.
- **Musique** (`music`) : fichiers son du site, playlist, § 5.20.
- **Modèle** (`model`) : petit fichier `.glb` posé à part, § 5.23.
- **Projecteur** (`light`) : lumière dirigée vers un point, § 5.25.
- **Commande Home Assistant** (`ha`) : agit dans la maison du créateur.

**Format des zones (1.12.35).** Dans `NOM.zones.json`, une zone se décrit par ce qu'on voit (`image`, `video`, `mesh`, `model`, sinon un anneau ou un panneau) et ce qui se passe (`link`, `portal`, `ha`, `radio`, `music`, ou `arrival` pour un point d'arrivée) : la liste complète et les combinaisons possibles sont dans `REFERENCE_JSON.md` § 11.4. L'ancien format (`type`, `target`) reste lu ; `glb2html.py --convert-zones FICHIER` le réécrit. **Nom selon la langue et titre d'un lien (1.13.5)** : `labels` (`{"fr": "...", "en": "..."}`) donne le nom de la zone dans la langue de la page ; `linkTitle` est le titre montré dans la bulle d'un lien à la place de l'adresse, et `glb2html.py --link-titles FICHIER` le remplit pour les liens YouTube (§ 11.4 de `REFERENCE_JSON.md`). **Dans l'éditeur du viewer (1.13.11)**, la fiche de chaque zone a, sous « Nom affiché », les champs « Nom affiché en français » et « Nom affiché en anglais » (`labels`, 60 caractères au plus ; vider les deux retire la clé), et les zones qui ouvrent un lien (zone lien, tableau avec lien, écran vidéo à action lien) ont « Titre du lien » (`linkTitle`, 120 caractères au plus).

### 5.1 La règle qui explique 90 % des pannes

Chaque zone a deux noms :

| Champ           | À quoi il sert                                 | Qui le lit                                             |
| --------------- | ---------------------------------------------- | ------------------------------------------------------ |
| **Identifiant** | le nom technique de la zone                    | les portails, la carte des mondes, les liens `#spawn=` |
| **Nom affiché** | le texte vu par le visiteur (« E : Empereur ») | uniquement l'écran                                     |

**Un portail désigne toujours une arrivée par son Identifiant, jamais par son Nom affiché.**
L'identifiant est automatiquement mis en minuscules, et tout caractère autre que lettre non accentuée, chiffre, `-` ou `_` y devient un tiret (`Salle du Trône` devient `salle-du-tr-ne`). Écris-le directement en minuscules, sans accent ni espace, pour éviter les surprises.

Exemple juste :

- Arrivée : Identifiant `empereur`, Nom affiché `Salle de l'Empereur`
- Portail : Point d'arrivée `empereur`

### 5.2 Poser une zone

Dans le viewer, section **Zones : panneaux, portails, liens, commandes** :

1. **Type à poser** : choisis le type (arrivée, portail, lien web, commande Home Assistant, ou **image** sur un mur, § 5.11).
2. Pose-la, au choix :
   - clique sur **Poser une zone par un clic sur la scène**, puis clique dans la scène ;
   - ou, en promenade, place-toi au bon endroit et appuie sur **P** (un cercle sous tes pieds, ou un panneau 2 m devant toi, tourné vers toi).
3. La zone apparaît dans la liste : ouvre sa fiche pour la régler.
4. **Voir cette zone** recadre la vue dessus ; **Supprimer** l'efface.
5. **Placer ici (dernier point cliqué)** copie x, y, z du dernier clic simple sur le modèle dans la position de la zone : clique sur le modèle (les coordonnées s'affichent dans « picked »), ouvre la fiche, puis clique sur ce bouton.

### 5.3 Clic et double-clic (vue globale du viewer)

| Geste                         | Effet                                                                                                                                                                                                                                                   |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **clic simple** sur le modèle | affiche, dans le bloc « picked » et la barre d'état, le **nom de l'élément** et les **coordonnées du point touché** (x, y, z, 2 décimales). Rien ne bouge : ni la cible, ni le cercle d'atterrissage.                                                   |
| **double-clic** sur le modèle | choisit la **cible** de la vue et le **point d'atterrissage** (comme dans la page exportée). En mode tuiles (§ 8), le double-clic fonctionne aussi sur la **vue d'ensemble** : la cible se place sur le point lointain et les tuiles s'y chargent. |

Deux cercles à ne pas confondre :

- le **petit cercle** (noir et blanc, posé sur le sol) est le **repère d'atterrissage** : il montre où l'avatar apparaîtra en appuyant sur F. Il suit la cible, donc il ne change qu'au double-clic ;
- le **grand cercle** (cylindre translucide avec son nom) est une **zone** : son rayon est celui de la fiche de la zone. **Il n'existe que dans le viewer** (voir § 7.13).

### 5.4 Point d'arrivée

C'est l'endroit où un visiteur apparaît.

| Champ                | Réglage                                                                |
| -------------------- | ---------------------------------------------------------------------- |
| Identifiant          | le nom que les portails utiliseront (`empereur`, `temple`, `default`…) |
| Nom affiché          | libre                                                                  |
| Position X / Y / Z   | Y est la hauteur                                                       |
| Orientation (degrés) | la direction dans laquelle le visiteur regarde en arrivant             |

Pose-le en promenade avec **P**, en regardant dans la direction voulue : position et orientation sont prises d'un coup.

L'arrivée d'identifiant **`default`** est spéciale : c'est là qu'arrive un visiteur quand rien d'autre n'est précisé (portail sans point d'arrivée, arrivée demandée introuvable, venue depuis la carte sans réglage). Mets-en une dans chaque région.

**Arrivée `default` et ouverture sans lien (v33)** : si la région a une arrivée `default`, la page s'ouvre **cadrée sur elle** (la cible de la caméra devient sa position) et **F démarre à son point, avec son orientation** (tant que la cible n'a pas été déplacée, par exemple au double-clic). Une cible donnée explicitement sur la ligne de commande (`--target`) garde la priorité pour le cadrage : voir la règle exacte au § 7.21.

### 5.5 Portail vers un autre endroit de la même région

| Champ                           | Réglage                                             |
| ------------------------------- | --------------------------------------------------- |
| Page de destination             | **vide** (le nom de la page elle-même marche aussi) |
| Point d'arrivée dans cette page | l'**Identifiant** de l'arrivée visée                |
| Déclenchement                   | voir § 5.8                                            |

Effet : fondu au noir, puis le visiteur est posé sur l'arrivée, orienté comme elle. La page n'est pas rechargée : il reste connecté à la présence et au chat.

Si l'arrivée n'existe pas, un message « Point d'arrivée … introuvable dans cette région » s'affiche.

### 5.6 Portail vers une autre région

| Champ                           | Réglage                                                                                                                                                                                                                         |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Page de destination             | l'autre page : `autre-region.html` si elle est dans le même dossier, sinon son adresse complète `https://…/autre-region.html`. Avec une coquille commune (`REFERENCE_JSON.md` § 11.12) : `index.html?region=AutreRegion` (le `#spawn=` s'ajoute après) |
| Point d'arrivée dans cette page | l'**Identifiant** d'une arrivée **de l'autre page** (vide = `default`)                                                                                                                                                          |

Effet : fondu, chargement de l'autre page, le visiteur y arrive directement en promenade, avec son pseudo.

À vérifier :

- l'autre page doit exister à cette adresse et avoir la promenade activée ;
- l'arrivée visée doit exister **dans l'autre page**, pas dans celle-ci ;
- seules les adresses `http`, `https` et les fichiers locaux sont acceptés.

### 5.7 Panneaux

#### 5.7.1 Lien web

| Champ       | Réglage     |
| ----------- | ----------- |
| Adresse web | `https://…` |

Approche-toi et appuie sur **E** (ou clique) : la page s'ouvre dans un nouvel onglet.

**Fenêtre flottante (1.12.3 à 1.12.6).** Avec la case **« Ouvrir dans une fenêtre flottante de la page »** de la fiche de la zone (clé `frame: true`, liens `url` et tableaux image avec `link` ; 1.12.34 pour les tableaux), l'adresse s'affiche dans une fenêtre déplaçable et redimensionnable de la page, sans la quitter : une vidéo YouTube, une page web. Mêmes déclenchements que les autres liens (clic, E, en marchant dedans, les deux). **Le clavier reste à la page** (1.12.24) : un lecteur qui prend le focus à son chargement le rend à la page, pour que E et la marche continuent de répondre ; un clic dans le lecteur le lui redonne.

- **YouTube** : les formes `watch?v=`, `youtu.be/`, `shorts/`, `live/` et `embed/` deviennent un lecteur `youtube-nocookie.com/embed/ID` (départ `t=` ou `start=` en secondes). Une liste (`&list=`) joue la vidéo dans sa liste ; `playlist?list=` ouvre le lecteur de la liste. Seules les listes `PL…` sont documentées par YouTube : un mix `RD…` peut être refusé.
- **Pas de cadre**, le lien s'ouvre comme avant : une adresse `hop://`, une adresse `http` depuis une page en `https` (contenu mixte bloqué par le navigateur), une adresse de la même origine que la page.
- **En marchant dedans (`enter`)** : la fenêtre s'ouvre avec un bouton « Charger (contacte HÔTE) » ; aucun site n'est contacté avant le clic du visiteur.
- **La fenêtre** s'ouvre à gauche, centrée en hauteur ; son titre est le nom de la zone ; le bouton **↗** ouvre l'adresse dans un nouvel onglet **et ferme** la fenêtre (pour les sites qui refusent d'être encadrés) ; la croix la ferme et arrête la lecture ; une seule fenêtre à la fois.
- **Limite connue** : Edge **sans accélération matérielle** (rendu logiciel de WebGL) peut laisser un rectangle fantôme de la couleur du ciel, de la taille du lecteur, quand la fenêtre est déplacée hors du centre. C'est un défaut de dessin du navigateur, pas de la page ; non corrigé. Le bouton ↗ est le recours.
- **Essayé** : `tests/zone_frame.py` (adresse donnée au cadre, YouTube et listes, `http` et `hop`, `enter` sans chargement, déplacement, croix, ↗). **Non essayé** : l'affichage réel du lecteur (pas d'accès à YouTube ici), Windows et Edge, le toucher, la lecture automatique.

Une adresse `hop://` (hypergrid OpenSim, Second Life) est acceptée **ici et dans le lien d'un tableau (§ 5.11)**, pas dans un portail ni dans une commande. Elle s'ouvre dans le même onglet : le navigateur demande confirmation, puis lance le programme enregistré pour `hop://` sur l'ordinateur du visiteur (son viewer). **Sans programme enregistré, rien ne se passe** : voir `PROCEDURES.md` § 13. Le panneau de la zone porte alors le sous-titre « Monde virtuel ». **Depuis la 1.10.16**, le « Déclenchement » d'une zone lien web peut être « en marchant dedans » ou « les deux » (clé `trigger` : `"enter"` ou `"both"`, § 5.8) : l'adresse s'ouvre dès qu'on entre dans le cercle, et la zone reçoit un repère (cône, § 7.17). C'est prévu pour un `hop://` (même onglet, confirmation du navigateur) ; une adresse web s'ouvre dans un nouvel onglet que le navigateur peut bloquer faute de clic (non essayé).

Formats acceptés pour l'adresse (aussi pour la page de destination d'un portail) :

| Format                  | Exemple                         | Remarque                                                                              |
| ----------------------- | ------------------------------- | ------------------------------------------------------------------------------------- |
| adresse web             | `https://monsite.fr/ile.html`   | marche partout                                                                        |
| fichier `.html` relatif | `autre-ile.html`                | relatif à la page qui contient la zone                                                |
| fichier local           | `file:///P:/web/autre-ile.html` | **sans guillemets** ; ne marche que si la page elle-même est ouverte depuis le disque |

Les espaces s'écrivent `%20` (`file:///P:/mes%20pages/ile.html`). Toute autre forme (`javascript:`, `ftp:`…) est refusée.

#### 5.7.2 Commande Home Assistant

| Champ                             | Réglage                                        |
| --------------------------------- | ---------------------------------------------- |
| Adresse du webhook Home Assistant | l'adresse du webhook de ton automatisation     |
| Demander confirmation             | coché : le visiteur doit valider avant l'envoi |

Effet : envoi d'une requête POST au webhook avec deux valeurs, `zone` (le nom affiché) et `visitor` (le pseudo). Une même commande ne peut pas repartir avant 3 s. La page ne reçoit pas la réponse de Home Assistant : « Commande envoyée » veut dire envoyée, pas exécutée.

### 5.8 Déclenchement, forme et taille

**Déclenchement** (portails ; liens web depuis la 1.10.16) :

| Choix              | Effet                                                                  |
| ------------------ | ---------------------------------------------------------------------- |
| en marchant dedans | le portail part dès qu'on entre dans le cercle                         |
| au clic            | il faut cliquer dessus (v35 : la touche E ne déclenche plus les zones) |
| les deux           | l'un ou l'autre                                                        |

Un portail ou un lien « en marchant dedans » sur lequel on arrive ne se déclenche pas tout de suite : il faut en sortir puis y rentrer. Deux portails qui se renvoient l'un vers l'autre ne font donc pas de ping-pong.

**Forme** :

| Choix         | Réglage de taille                                                 |
| ------------- | ----------------------------------------------------------------- |
| cercle au sol | Rayon (m)                                                         |
| panneau       | Largeur, Hauteur, et Portée d'approche pour l'invite « clic » (m) |

### 5.9 Lier une zone à un élément du modèle

Pour qu'un objet de la scène serve lui-même de déclencheur (une porte, une boîte…) :

1. Dans la fiche de la zone, clique sur **Lier à un élément**.
2. Clique sur l'objet dans la scène.
3. La fiche indique l'élément lié. Le champ de taille devient « Distance de déclenchement… (m, depuis l'élément) ».

Le visiteur déclenche alors la zone en cliquant sur l'objet, ou avec E quand il en est assez près. **Délier** remet la zone à sa position propre.

**Un seul morceau est lié** : celui sur lequel tu as cliqué. Si plusieurs objets du modèle portent le même nom (fréquent dans un OAR), la zone mémorise `nom#index` (le rang de l'objet parmi ceux de ce nom) au lieu du nom seul : les autres objets de même nom ne sont pas touchés.

**Limite : 10 m.** Un élément dont une dimension dépasse 10 m est refusé avec le message « Élément trop grand (L × l × h m) : probablement fusionné avec un bâtiment dans l'OAR… ». Cause : un objet appartenant à un **linkset** OpenSim est fusionné avec lui dans le GLB ; il n'existe plus seul, et on ne peut pas le lier. Deux remèdes :

- le **délier dans OpenSim** (Unlink) avant d'exporter l'OAR, puis régénérer le GLB ;
- ou garder le bâtiment tel quel et poser dessus une **zone cercle** (Forme : cercle au sol), avec le bouton **Placer ici** pour la positionner.

### 5.10 Zones privées

**Privé (absent de l'export public)** coché : la zone reste dans tes exports « private », mais disparaît des exports « public ». Le choix se fait dans **Profil d'export** :

- **private : toutes les zones** (appelé « perso » avant la v43)
- **public : sans les zones privées**

Une arrivée privée disparaît aussi de l'export public : un portail public qui la vise tombera sur `default`.

### 5.11 Tableau sur un mur (`image`)

Une zone de type `image` plaque une image contre un mur du modèle.

- **Poser** : dans le viewer, type « Image (tableau sur un mur) », puis clic sur un mur. La zone se tourne vers la face touchée et se place 2 cm devant. Le sol et le plafond sont refusés (« Clique sur un mur (une surface verticale) pour poser une image. »). Une zone image n'est jamais liée à un objet (`mesh` reste vide) et se déclenche toujours au clic.
- **Taille** : `w` est la largeur en mètres (1,2 par défaut ; de 0,1 à 100) et `h` la hauteur (de 0 à 100). **`h` = 0 (valeur par défaut) : la hauteur suit le rapport de l'image.**
- **Lien (clé `link`, facultative)** : un clic sur le tableau, ou la touche E devant lui, ouvre ce lien dans un nouvel onglet, comme un lien (avec `"frame": true`, 1.12.34 : dans la fenêtre flottante, § 5.7.1, par exemple un tableau qui ouvre une vidéo YouTube ; `trigger` `"enter"` ou `"both"` ouvre le lien en marchant devant le tableau, dans son rayon `radius`, comme un lien) ; infobulle et curseur main au survol. C'est une adresse `http(s)` ou un chemin **relatif à l'adresse de la page ouverte** (pas au dossier de la région) : `galerie.html` pour un fichier à côté de `index.html`, `pages/galerie.html` dans un sous-dossier ; `../` sort du dossier de la page. Sans `link`, le tableau ne réagit pas (ni invite, ni action). Seuls `http(s)` et `hop://` passent : `javascript:` et tout autre schéma sont refusés (« Lien invalide »). Un lien `hop://` s'ouvre dans le même onglet (§ 5.7.1). Un tableau dont l'image est introuvable n'est ni cliquable ni « zone proche ». À la main : ajouter `"link": "galerie.html"` à la zone dans `NOM.zones.json`. Dans l'éditeur : champ « Lien (page ouverte au clic ou à E, facultatif) ». Les pages et le viewer d'avant la 1.1.1 ignorent `link`, et **un `glb-viewer.html` d'avant la 1.1.1 qui enregistre des zones perd les `link`** : garder le viewer et la page à la même version.
- **Tableau qui fait aussi autre chose (1.12.36)** : `image` se combine avec `portal`, `ha`, `radio` ou `music` : le tableau devient le portail, la commande, la radio ou la musique, avec leurs clés (`spawn`, `confirm`, `tracks`…), et `radius` et `trigger` valent comme pour un anneau (un tableau-portail avec `"trigger": "enter"` se déclenche en marchant devant). Pour une radio ou une musique, l'image du tableau sert de pochette dans la fenêtre Son tant que `poster` n'est pas donné. Pas de zone au sol : le tableau est la zone. Toujours refusés (un message le dit) : écran vidéo avec une action, objet du modèle avec radio ou musique.
- **Lisible des deux côtés (1.5.4)** : le tableau et sa légende sont faits de deux plans dos à dos : l'image et le texte se lisent à l'endroit devant comme derrière, jamais en miroir. Il n'y a pas d'option mono ou bi-face. Il en va de même des panneaux des zones. Contre un mur, le verso est caché.
- **Panneau `zhop` des paquets (1.6.0)** : `region-simple` et `galerie-photos` contiennent une zone image d'identifiant `zhop` (ajoutée par Klaatou, commit `b3b35b6`) : image `medias/hop.jpg` (« Lien vers OpenSim ») et lien `hop://` incomplet, à personnaliser. Mode d'emploi : `readme.html` § 8 (région simple), `galerie.html` § 4 (galerie).
- **Poser, en vue globale ou en promenade** : le clic de pose marche dans les deux cas. En promenade (souris capturée), il pose la zone là où vise le centre de l'écran ; la **touche P** pose en plus un tableau 2,2 m devant toi, à 1,6 m au-dessus des pieds, face à toi. Dans les deux cas, ajuster ensuite la position dans les champs de la zone.
- **Repérer les zones image (page exportée)** : dans « Réglages », la case **« Numéros des zones image (repérage) »** (décochée à chaque ouverture, jamais mémorisée) affiche un gros numéro à plat devant chaque zone image (dans le plan de l'image, pas tourné vers toi), même si son image manque encore : c'est l'emplacement qui compte. Le numéro est celui du nom de fichier visé (`12`, `12.jpg` et `12-Cezanne.jpg` donnent 12 ; `paintings/painting-1.jpg` donne 1), à défaut le nom affiché de la zone, puis son `id`. Les numéros sont masqués par le décor et ne sont pas cliquables. La case n'existe que si la région a au moins une zone image.
- **Image** : clé `image` de la zone : un nom de fichier, ou une adresse `http(s):` ou `data:`.
- **Où la page cherche** : avec la coquille (`index.html?region=dossier/NOM`), dans le **dossier de la région** (à côté du `.glb`), et non à côté de la page ; pour une page rangée dans le dossier de la région ou une page autonome, à côté de la page. Dans les deux cas, le **sous-dossier `medias`** d'abord, puis le dossier lui-même : les images déjà en place continuent de marcher. Le nom de ce sous-dossier est la clé facultative `mediaDir` de `NOM.config.json` (`"medias"` par défaut, `""` pour aucun sous-dossier, ou un autre nom ; le générateur, lui, cherche toujours `medias`).
- **Nom complet ou numéro seul** : `12-Cezanne.jpg` est un nom complet. Avec `12` seul, la page essaie `12.jpg`, `12.jpeg`, `12.png`, `12.webp`, `12.gif`, `12.avif` dans cet ordre et garde le premier fichier trouvé (clé facultative `imageExts`, par exemple `"png,jpg"`). Les extensions absentes donnent des réponses 404 dans la console du navigateur : c'est normal.
- **Légende** (petit texte sous l'image) : la première ligne non vide de `12.txt` (UTF-8, 200 caractères au plus ; relu à chaque chargement de la page : modifier le fichier suffit, sans relancer le générateur) ; sinon le texte entre le premier `-` du nom de fichier et l'extension (`1-Soleil_couchant.jpg` donne « Soleil couchant », `_` devient espace) ; sinon pas de légende. Une image introuvable n'a pas de légende non plus.
- **Compléter les noms** : un nom du type `12-Titre.jpg` ne peut pas être deviné par la page (un site hébergé ne peut pas lister un dossier). Si tu écris `12` alors que seul `12-Titre.jpg` existe, l'éditeur (après « Choisir le dossier de la région », § 5.12) et le générateur `glb2html.py` (à la génération, avec `--update` et avec `--zones-only`, aussi pour les zones d'une page modulaire) **écrivent le vrai nom** et l'annoncent. Si `12.jpg` (ou `12` avec une autre extension) existe, le nom `12` reste tel quel. Extensions cherchées : jpg, jpeg, png, webp, gif, avif, bmp ; `12` ne prend pas `120-…` ; si plusieurs fichiers correspondent, le premier par ordre alphabétique est pris et signalé. Après avoir ajouté ou renommé une image, relance seulement les zones (`PROCEDURES.md` § 5).
- **Mode hébergé seulement** : ouverte du disque (`file://`), la page ne peut pas charger l'image (le navigateur la refuse comme texture WebGL) et n'affiche rien ; une adresse `data:` marche partout mais alourdit la page. Mesuré en Chromium.
- **Image introuvable** : rien dans la page exportée. Dans l'éditeur : un panneau « image introuvable : … » et, sous le champ, une ligne « Cherchée à : … ».
- **Toujours à jour** : avant chaque image, chaque fichier de légende et chaque `.glb` entier d'une page modulaire, la page envoie une requête `HEAD` sans cache, compose une empreinte (`ETag` ou `Last-Modified`, plus la taille) et lit le fichier à l'adresse `fichier?v=empreinte` : dans le cache du navigateur si l'empreinte est connue (aucun retéléchargement d'un fichier inchangé), sur le réseau sinon. Un fichier remplacé, plus récent **ou plus vieux** (un ancien dossier remis en place avec ses anciennes dates), est donc repris au rechargement (F5). Sans empreinte possible (ni `ETag` ni `Last-Modified`, ou `HEAD` refusé), la page recharge le fichier en entier à chaque ouverture ; si `fetch` est impossible (autre site sans CORS, `file://`), elle revient au chargement direct. Les tuiles, `index.html`, `lib/` et `favicon.ico` gardent le cache normal du navigateur.
- **GIF animés (1.6.15)** : un GIF d'au moins deux images s'anime dans la page. Les navigateurs n'exposent pas l'image en cours d'un GIF animé (constaté sous Chromium : le dessin sur un canevas donne toujours la première image, même pour un GIF affiché et animé à l'écran) : la page décode donc le GIF elle-même et dessine l'image courante dans la texture, selon les durées écrites dans le fichier. Elle ne change d'image que tant que le plan est dans le champ de la caméra, mesure au moins 8 pixels de large à l'écran et fait partie des 8 plus grands plans animés (environ 15 changements par seconde au plus) ; hors de vue ou trop petit, la page ne se redessine pas pour lui. Un GIF d'une seule image reste fixe, ainsi qu'un GIF dont les images décodées dépasseraient 64 Mo (un avertissement est écrit dans la console). Si le système demande moins d'animations (`prefers-reduced-motion`), le GIF reste sur sa première image. « Copier le diagnostic » (§ 7.53) ajoute une ligne « Animations GIF » : combien de GIF sont décodés, combien de changements d'image ont eu lieu, et si le système demande moins de mouvement. Seules les images lues par la page elle-même s'animent (fichiers relatifs, adresses `data:`, dossier choisi dans l'éditeur) : une image d'un autre site, chargée sans CORS, reste fixe. Essayé : le décodeur, comparé pixel pour pixel à PIL (`tests/gif_decode.py`) ; l'animation sous Chromium et Linux, avec un GIF d'essai de 1 pixel (`tests/gif_anim.py`). Par Klaatou : l'animation s'affiche sous Windows et sous Firefox (08/11/2026). Non essayé : Safari, un GIF de grande taille dans le navigateur ; les PNG animés et les WebP animés ne sont pas traités.
- **Diagnostic** : « Copier le diagnostic » (§ 7.53) donne une ligne par zone image : la zone, sa cible, le fichier effectivement lu (dossier `medias` ou dossier de la région), et la légende avec sa source (nom du fichier ou fichier texte), ou « masquée ».
- **PNG transparent (1.13.41)** : la partie transparente d'un PNG, d'un WebP ou d'un GIF fixe laisse voir le mur ou le ciel derrière. La couleur cachée des pixels d'alpha 0 (rouge, blanc ou noir selon le logiciel de dessin) était mélangée à celle des pixels voisins par le filtrage de la carte graphique et dessinait un liseré coloré au bord de la découpe : la page la remplace par celle du pixel opaque voisin (6 pixels au plus ; l'alpha n'est pas modifié ; une image sans pixel d'alpha 0 est lue telle quelle). Les GIF animés ne sont pas concernés. Une ombre douce (pixels semi-transparents) garde le mélange normal.
- **Diaporama (1.13.42)** : un tableau peut faire défiler les images d'un dossier, pour tous les visiteurs en même temps (§ 5.24).
- **Tests** : `tests/image_zone.py`, `image_legende.py`, `image_numero.py`, `image_medias.py`, `image_noms_gen.py`, `image_cache.py`, `image_cache_vieux.py`, `image_diag.py`, `image_dossier.py`, `lien_image.py` (lien d'un tableau), `zones_numeros.py`, `pose_promenade.py`, `image_png_alpha.py` (PNG transparent), `image_diaporama.py` (diaporama).
- **Non essayé** : zone image en région en tuiles, mur à face inclinée, Windows et Edge pour le détail (la touche P en promenade n'a été essayée qu'en Chromium).

### 5.12 Éditeur : dossier de la région et aperçu des images

Sous le champ « Image » d'une zone `image`, le bouton **« Choisir le dossier de la région (aperçu des images) »** (viewer, `glb-viewer.html`) fait lire les images dans le dossier de la région, celui du `.glb` (sous-dossiers acceptés, `..` refusé), au lieu de les chercher à côté de la page du viewer. Le dossier est lu en lecture seule ; il est mémorisé par région, avec celui de l'enregistrement des zones (§ 5.15) : c'est la même autorisation. Edge et Chrome seulement.

- Sans dossier choisi, ou si l'image n'y est pas, elle est cherchée à côté de `glb-viewer.html` et une ligne « Cherchée à : … » le dit.
- Après le choix du dossier, tous les noms d'image sans extension sont complétés d'un coup (« N nom(s) d'image complété(s) d'après le dossier »). En ouvrant une zone dont le nom n'a pas d'extension, il est complété si le dossier est déjà autorisé ; sinon la ligne sous le champ dit de choisir le dossier.
- L'étiquette d'une zone image reste entière même quand le mur a des reliefs devant elle.
- **Non essayé** : le vrai sélecteur de dossier sous Windows et Edge (essayé avec un dossier de remplacement).

### 5.13 Rotation de la région

Quand l'OAR arrive tourné (ou l'île inversée nord-sud sur la carte), la section **Région** du viewer propose **Rotation de la région** : 0, 90, 180 ou 270° autour de l'axe vertical. Le modèle tourne, et du même angle, autour du centre de la région : les zones (position et orientation), les points d'arrivée, la cible et le cercle d'atterrissage, le trou de la mer. Les zones liées suivent leur élément. La barre d'état annonce « Région tournée de N° : M zone(s) déplacée(s). Recapture la vignette. »

La rotation est mémorisée comme les autres réglages, et reprise dans la commande (`--rotate 180`), dans `.reglages.json` et dans `<page>.config.json`. La page générée applique la rotation au chargement ; les zones du fichier sont déjà dans le repère tourné : ne tourne pas deux fois.

**Après une rotation**, la vignette de la carte ne correspond plus au modèle :

1. section **Carte des mondes** : **Capturer la vignette (vue du dessus)** ;
2. **Ajouter / mettre à jour cette région dans la carte** ;
3. **Exporter regions.json** (puis régénérer ou republier les pages qui l'embarquent).

### 5.14 Poser des zones dans une région en tuiles (viewer, v32)

Le viewer (`glb-viewer.html`) ouvre une région découpée en tuiles et la montre **dans le repère du modèle d'origine** (aucun recentrage) : les coordonnées de zones, d'arrivées, de caméra et du trou de la mer qu'il produit sont directement celles que `glb2html.py --tiles` attend. Il affiche la vue d'ensemble partout et charge les tuiles détaillées **autour de la cible** (avec le même chargeur et les mêmes limites que la page : rayon 150 m, 200 Mo, 8 millions de triangles).

**Pas à pas** (Edge ou Chrome récents) :

1. Ouvre `glb-viewer.html` (double-clic sur le fichier, ou dans un navigateur).
2. Clique sur **« Ouvrir une région en tuiles (dossier) »** et choisis le **dossier qui contient `NOM.tiles.json`** (celui où `glb2tiles.py` a écrit `NOM.tiles.json`, `NOM.overview.glb` et le dossier `NOM.tiles`). Ou **glisse ce dossier** dans la fenêtre. Le navigateur peut demander de confirmer l'envoi des fichiers : rien n'est envoyé nulle part, il les lit sur place, un par un, quand une tuile est nécessaire. S'il y a plusieurs régions dans le dossier, une liste « Région du dossier » apparaît.
3. Le texte sous les boutons dit ce qui est ouvert (tuiles, vue d'ensemble, références d'objets). La région apparaît en entier ; les tuiles autour de la cible (le petit cercle noir et blanc au sol) se chargent.
4. **Déplace la cible** : double-clic sur le terrain (même sur la vue d'ensemble : les tuiles de cet endroit se chargent). Molette pour zoomer, glisser pour tourner, clic droit + glisser pour déplacer.
5. Dans la section **« Zones »**, choisis le type, clique **« Poser une zone par un clic sur la scène »**, puis clique sur le sol ou un objet **une fois la tuile affichée**. Si tu cliques hors d'une tuile chargée (sur la vue d'ensemble), le viewer te le dit en texte (« Pas de tuile détaillée chargée à cet endroit… »), charge la tuile, et tu cliques de nouveau quelques secondes plus tard. Tout le reste est comme en mode GLB unique : rayon et hauteur, portails (§ 5.5, 6), arrivées (§ 5.4), panneaux, Home Assistant (§ 5.7, 8), touche P en promenade.
6. **Lier une zone à un objet** (§ 5.9) : dans la fiche de la zone, **« Lier à un élément »**, puis clic sur l'objet. La zone prend la position de l'objet. Une zone liée n'est visible que lorsque la tuile de l'objet est chargée (le texte de la fiche le dit : « tuile non chargée » ; **« Voir cette zone »** la charge). Si le viewer répond que l'élément n'a pas de référence, les tuiles datent d'avant la v32 : refaire le découpage (§ 4.1).
7. Section **« Coordonnées (m) »** : le point visé (clic simple sur le modèle) et la cible, en texte (x, y, z, une décimale), avec **« Copier le point visé »** et **« Copier la cible »**.
8. **Exporter les zones** : « Exporter zones (.json) » écrit **`NOM.zones.json`** (NOM = nom de la région) dans ton dossier de téléchargements. Pour **compléter** une région déjà faite : ouvre la région, « Importer zones (.json) » avec le `NOM.zones.json` existant, ajoute les nouvelles zones, exporte de nouveau.
9. **Régénérer la page** : renseigne « Chemin de glb2html.py » et clique sur **« Générer la ligne de commande PowerShell »** : le viewer écrit la commande complète (`--tiles`, `--zones`, `-o`, coquille commune, hauteur de la mer, présence, chat…). Lance-la depuis le dossier de `glb2html.py`, en corrigeant le chemin de `NOM.zones.json` s'il n'est pas à côté. Si la page existe déjà et que la coquille `index.html` a changé de version, supprime-la d'abord (une coquille existante différente n'est jamais écrasée : l'avertissement le dit).

Autre façon d'ouvrir : par adresse, si le viewer est servi en http (par exemple `python -m http.server` lancé dans un dossier qui contient `glb-viewer.html` et, en dessous, la région) : `http://localhost:8000/glb-viewer.html?tiles=region/NOM.tiles.json`. Le chemin est relatif à la page, sans `..`, sans `:`, `?` ni `#`.

**Ce qui est différent du mode GLB unique** : pas d'export HTML autonome ni de `.zip` (il n'y a pas de GLB unique ; les boutons sont désactivés) ; pas de rotation de la région (repère d'origine ; avec `glb2html.py --tiles --rotate`, les zones doivent déjà être dans le repère tourné) ; le trou de la mer est relatif au **centre de la région** (comme dans la page) ; la mer est à 20 m par défaut (`--sea-y` pour la changer, la commande l'écrit) ; le filaire des éléments traversables ne montre que les tuiles déjà chargées ; le texte d'une fiche de zone liée (« tuile non chargée ») ne se met à jour qu'au prochain changement de la liste (modifier ou ajouter une zone, cliquer une zone dans la scène), pas au moment où la tuile arrive ; la zone, elle, apparaît aussitôt dans la scène.

Test : `python tests/v32.py` (région synthétique de 16 tuiles : zones libre, portail, arrivée et liées posées dans le viewer, export, puis page générée).

### 5.15 Enregistrer les zones directement dans le dossier de la région (viewer)

En mode tuiles, section « Zones » du viewer : bouton **« Enregistrer les zones dans le dossier de la région »**.

1. **Edge ou Chrome** (API File System Access) : le bouton demande **une seule fois** le dossier de la région (celui qui contient `NOM.tiles.json`, accès en lecture-écriture). Il est mémorisé pour la session (et dans IndexedDB quand le navigateur l'accepte, pour ne pas le redemander ; une confirmation d'accès peut être redemandée par le navigateur).
2. `NOM.zones.json` y est écrit (NOM = nom de `NOM.tiles.json` sans extension), **après avoir gardé l'ancien sous `NOM.zones.bak.json`** (une seule copie, écrasée à chaque enregistrement).
3. Le viewer affiche en texte le dossier, le fichier, la date jj/mm/aaaa et l'heure. (Le navigateur ne donne pas le chemin complet, seulement le nom du dossier.) Si le dossier choisi ne contient pas `NOM.tiles.json`, rien n'est écrit.
4. **Sans l'API (Firefox, Safari), ou si l'accès est refusé** : le fichier est téléchargé et le viewer dit « enregistre ce fichier dans le dossier de la région, sous le nom NOM.zones.json, en remplaçant l'ancien ». Choix du dossier annulé : rien n'est écrit.

**La coquille relit `NOM.zones.json` à chaque ouverture** : après cet enregistrement, **F5 suffit** dans le navigateur, **sans régénérer la page** — sauf si tu changes les options de la page (`--zone-marker`, `--target`, `--presence-url`…), qui sont dans `NOM.config.json`.

### 5.16 Réglages mémorisés

Le viewer mémorise **tout** (zones comprises, mais aussi trou, vagues, caméra, rotation, carte, fiche de région…) **par fichier `.glb`** dans le navigateur (clé : nom + taille du fichier). Il enregistre seul, environ toutes les 1,5 s après une modification. Au rechargement du même `.glb`, tout est restauré, et la barre d'état indique « Réglages restaurés depuis la mémoire du navigateur (N zone(s)) ».

Conséquences :

- une zone ajoutée ou supprimée est retrouvée telle quelle au rechargement ; pour **supprimer une zone**, ouvre sa fiche et clique sur **Supprimer** (attends 2 s avant de fermer l'onglet) ;
- la mémoire est propre au navigateur et à l'adresse de la page du viewer : un autre navigateur ou un autre ordinateur ne voit rien. Pour transporter les réglages : **Enregistrer dans un fichier** (`.reglages.json`) puis **Charger depuis un fichier**, ou `glb2html.py --settings` ;
- **Oublier les réglages de ce fichier** (section Réglages mémorisés) efface la mémoire de ce `.glb` : les valeurs actuelles restent à l'écran, mais ne sont plus protégées, et elles seront mémorisées de nouveau à la prochaine modification. Pour repartir de zéro : cliquer ce bouton puis recharger la page du viewer et rouvrir le `.glb`.

### 5.17 Langue du viewer

Le viewer (`glb-viewer.html`) a la même liste « **Langue / Language** » que les pages exportées (Auto, puis chaque langue disponible), le même repli (anglais, puis français, puis la clé) et le même paramètre `#lang=`. Tous ses textes sont traduits (réglages, boutons, messages, aide), y compris la section « Clavier » (Auto / AZERTY / QWERTY) et les commandes qu'il fabrique ; les noms de zones que tu saisis ne le sont jamais. Les pages que le viewer exporte (HTML autonome, `.zip` modulaire) contiennent la même coquille que `glb2html.py` : leur langue se règle sur la page exportée, pas dans le viewer.

### 5.18 Essayé et non essayé (1.1.0)

- **Essayé** : tests automatiques en Chromium (zone image, noms, légende, `medias`, revalidation, diagnostic, matériaux, pointeur, WebGL absent, marque, console). Par Klaatou : les images d'une vraie région s'affichent ; la sélection du dossier de la région et l'aperçu des images marchent (30/10/2026) ; avec `--solid-materials`, on ne voit plus à travers les murets d'un vrai modèle ; Edge lancé avec l'option SwiftShader ouvre les régions.
- **Non essayé** : Windows et Edge pour le détail (vrai sélecteur de dossier) ; zones image en région en tuiles ; mur à face inclinée ; étiquette du pointeur en mode tuiles.
- **Constaté une fois, non reproduit** : un titre d'image manquant (cause non confirmée : en cas de retour, la ligne « Image » de « Copier le diagnostic » donne la cible, le fichier lu et la source de la légende) ; une pose d'image par clic sur un muret qui plaçait l'image derrière la face visible (les zones se règlent alors à la main : `x` ou `z` à quelques centièmes de mètre de la face).

### 5.19 Radio dans la région (`radio`, 1.10.32 à 1.10.35)

Une zone de type `cast` fait jouer un **flux radio** (Icecast ou SHOUTcast, le même qu'une « music URL » de parcelle OpenSim) aux visiteurs qui passent à portée en promenade.

- **Poser** : dans le viewer, type « Radio (flux Icecast / SHOUTcast à portée) », puis clic au sol (ou touche P en promenade).
  - Champs : « Adresse du flux » (la première adresse de `radio`, `https://…`), bouton **« Essayer le flux (5 s) »** (le viewer lit le flux cinq secondes et dit « Flux : lecture » ou « Flux illisible (cause) »), « Portée » (`radius`, 0,5 à **200 m** ; 20 par défaut ; les autres sortes restent limitées à 50), le repère (cône) et la position.
  - Une zone radio n'est jamais liée à un objet, n'a ni clic ni invite « E », et ne se déclenche pas : elle joue d'elle-même.
  - **Cône** : dans l'ancien format, **par défaut** (1.10.35), comme un portail, pour que l'on voie qu'une radio est là ; dans le format unifié, **pas de cône** sans `"cone": true` (depuis la 1.12.41). Une radio sans cône, sans modèle et sans tableau n'a plus rien à cliquer : la ligne de la fenêtre État et sa flèche ▲ restent.
- **Dans la page** : en promenade seulement (rien en vue globale), le flux de la zone radio la plus proche **dont on est à portée** (en x et z ; de 4 m sous la zone à 8 m au-dessus) joue, avec un volume qui baisse avec la distance : `(1 - distance / portée)` x le **volume radio / musique** de la fenêtre Son (50 par défaut, § 7.66).
  - Une seule radio à la fois.
  - Hors portée ou en vue globale, le flux est **arrêté** (plus téléchargé).
  - Le navigateur n'autorise le son qu'après une première action du visiteur : jusque-là, la ligne « Radio » dit « un clic ou une touche pour l'entendre », et le flux part à la première action.
- **Plusieurs flux dans une zone** (1.11.13 ; `streams` de la 1.11.26 à la 1.12.34, `radio` depuis la 1.12.35) : la clé **`radio`** est un tableau de paires `["label", "url"]`, le **nom d'abord** (`""` sans nom ; 500 flux au plus, 60 caractères pour un nom, 600 pour une adresse) : `"radio": [["Oldies Radio", "https://…/stream"], ["Jazz Radio", "https://…/jazz.mp3"]]`.
  - Déplacer, ajouter ou retirer un flux, c'est déplacer, ajouter ou retirer une paire.
  - Une adresse vide retire sa paire.
  - Les anciennes clés **`streams`**, **`urls`**, **`labels`** et **`target`** (ancien format) sont toujours lues ; seule `radio` est écrite (viewer, `--update`, `--zones`).
  - Avec plusieurs flux, le bloc État (touche I) montre au-dessus de la ligne « Radio » une **liste** : choisir un flux le joue, même s'il avait échoué (il est alors réessayé) ; une erreur est mémorisée **flux par flux**. Le flux choisi est **retenu pour la zone** (1.13.3) : on le retrouve en quittant puis en revenant dans la zone, après un rechargement de la page et à la visite suivante (clé du navigateur propre à la région, § 7.66) ; si l'adresse retenue n'existe plus dans la zone, c'est le premier flux, et une radio à un seul flux ne retient rien. **Numéros** (1.13.57) : chaque choix de la liste commence par son numéro (« 01- », « 02- », au moins deux chiffres, trois à partir de 100 flux), et le titre de la fenêtre Son donne le flux écouté et le nombre de flux : « Son · Radio (2/4) » ; avec un seul flux, pas de compteur.
  - `radio` se saisit à la main dans `NOM.zones.json` (le champ « Adresse du flux » du viewer règle la première adresse et garde son nom et les autres flux).
  - **Attention à la syntaxe** : une virgule oubliée entre le nom et l'adresse rend tout le fichier invalide.
  - Chaque adresse doit figurer dans `--radios` pour avoir son titre (§ 10.25).
- **Nom du flux et bulle** (1.11.26) : la liste et la ligne « Flux » montrent le nom du flux ; sans nom, l'adresse. La bulle de la ligne Radio a deux lignes quand la zone a un `label` et plusieurs flux : « Zone radio : label de la zone », puis « Flux : nom du flux actif (n/N) ». Avec `"label": ""` sur la zone, la bulle commence par le flux actif (pratique pour des noms de flux seuls, sans nom de zone).
- **Distance et hors de portée** (1.11.17 et 1.11.18) : la ligne « Radio » donne la distance à la zone et sa portée, puis (1.13.63, corrigé en 1.13.64) l'**atténuation due à la distance** : `(37 m / 50 m 26%)`, 100% sur la source et 0% en limite de portée. Ce pourcentage ne tient pas compte de ton curseur Son ni du gain du flux : la **bulle** de cette partie (3 lignes) donne le niveau réellement envoyé et sa décomposition, par exemple « Niveau envoyé : 13% = distance 26% × curseur Son 50% × flux 100% ». La ligne « Musique » fait de même (sans gain de flux).
  - En dépassant la portée, la ligne **reste** (jusqu'à 2 fois la portée) avec « hors de portée » et la distance qui **clignote** (par l'opacité, jamais par la couleur ; avec « mouvement réduit » du système : gras et souligné) ; le flux est arrêté, donc plus téléchargé ; il repart au retour dans la portée.
  - Au-delà de 2 fois la portée, la ligne disparaît.
  - Tout est calculé dans la page : rien n'est envoyé au serveur.
- **Le titre du morceau** (1.10.34) : la page l'affiche après le nom de la zone quand le serveur de présence le lui donne (§ 10.25, option `--radios`).
  - Sans serveur, sans l'option, pour une adresse hors de sa liste ou pour une radio qui n'écrit pas ses titres dans le flux : le nom de la zone seul.
  - Depuis la 1.11.1, la page ne demande le titre au serveur que si le flux est réellement écouté (case radio cochée, sons actifs, volume supérieur à 0, flux sans erreur ni contenu mixte) : radio décochée, le serveur ne lit plus rien pour ce visiteur.
- **La radio ne joue pas ?** La ligne « Radio » du bloc État (touche I) et le diagnostic donnent la cause telle que le navigateur la donne (`MEDIA_ERR_SRC_NOT_SUPPORTED`…).
  - Trois cas rencontrés :
    - **(1)** une page `https` (GitHub Pages) ne peut pas lire un flux `http` : le navigateur refuse le contenu mixte ; la page le dit ; il faut un flux `https`
    - **(2)** certaines radios **refusent** la lecture depuis un site tiers (réponse HTTP 403 selon l'en-tête `Referer` ; le navigateur ne montre que « flux refusé ou illisible », sans détail) : c'est leur règle d'usage, à respecter ; prendre un flux dont le propriétaire accepte la diffusion sur un site (un DJ de grille OpenSim, un Icecast à soi, une webradio libre)
    - **(3)** un serveur SHOUTcast v1 répond `ICY 200 OK`, que les navigateurs refusent parfois (non essayé ici).
  - Une zone en erreur est réessayée quand on y revient après être sorti de sa portée.
- **Droits** : diffuser publiquement de la musique protégée demande des autorisations ; pour une démo, un flux libre de droits ou dont le propriétaire a donné son accord.
- **Pochette et lien** (1.12.26) : trois clés facultatives de la radio, `poster`, `posterLink` et `posterFrame` (1.13.46) (`link` jusqu'à la 1.12.34).
  - `poster` : une **image**, en nom de fichier relatif au dossier de la région, ou en adresse `https://…`, avec son extension (`"poster": "pochette.jpg"`). La fenêtre Son la montre en pochette (96 px au plus, 128 au toucher) quand cette radio est celle qui parle. Image introuvable : rien n'est montré. Le bouton **▾** à droite de la pochette, en haut (1.13.50), la **replie** : la fenêtre se réduit et garde le nom du flux et ses titres, et le bouton **▸** passe tout à gauche du choix du flux (au début de la ligne de la case de lecture quand il n'y a qu'un flux) ; il la déplie. Le choix est retenu d'une session à l'autre.
  - `link` : l'adresse d'une page (`https://…` ou `hop://…`). Un clic sur la pochette, ou Entrée quand elle a le focus, l'ouvre dans un nouvel onglet. Sans `link`, la pochette n'est pas cliquable.
  - `posterFrame` (1.13.46) : `true` ouvre la page du lien dans une **fenêtre flottante** de la page (déplaçable, avec un bouton ↗ pour passer en nouvel onglet) au lieu d'un nouvel onglet. Sans `posterLink`, ignoré. Un site qui refuse d'être affiché dans un cadre y reste vide : le bouton ↗ l'ouvre alors dans un onglet ; une adresse `http` depuis une page `https`, ou de la même adresse que la page, s'ouvre toujours dans un nouvel onglet. Non essayé ici avec un site réel : seulement des pages servies en local.
  - Viewer : champs « Pochette » et « Lien de la pochette » de la zone, et la case « Ouvrir dans une fenêtre flottante de la page ». À la main dans `NOM.zones.json` : `"poster": "pochette.jpg", "link": "https://exemple.org/album"`. Les clés ne sont écrites que si elles sont remplies ; `poster`, `link` et `posterFrame` ne servent qu'aux zones `cast` et `audio`.
  - **Une pochette et un lien par flux** (1.13.46) : un flux peut porter un 3e élément `{ "poster": "...", "link": "...", "frame": true }` : `["Jazz Radio", "https://stream", {"poster": "jazz.webp", "link": "https://page", "frame": true}]`. La pochette, le lien et la fenêtre montrés sont ceux du **flux écouté** et changent quand on change de flux. Ce qui manque au flux vient de la zone : un flux sans `poster` garde la pochette de la zone (`poster`, sinon l'image du tableau), un flux sans `link` garde `posterLink` avec `posterFrame`. `frame` ne vaut qu'avec le `link` du même flux. La fenêtre porte le nom du flux. **Volume par flux** (1.13.49) : `{ "gain": 0.5 }` règle le volume du flux, de 0,01 à moins de 1, en plus du volume de la page ; sans `gain` le flux garde son volume. On ne peut que baisser (l'élément audio ne dépasse pas 1) : réglez à l'oreille les flux les plus forts pour les ramener au niveau des plus faibles. Un `gain` de 1 et plus, nul ou qui n'est pas un nombre est écarté. **Description par flux** (1.13.56) : `{ "desc": "Jazz\nSwing" }` ajoute un petit texte à droite de la pochette dans la fenêtre Son, celui du **flux écouté**. `\n` (antislash n, l'écriture JSON) fait un saut de ligne ; 8 lignes et 600 caractères au plus, texte brut (aucune balise n'est interprétée), le même pour toutes les langues. Le bouton de repli de la pochette replie aussi la description ; un flux sans pochette montre sa description seule. **Adresse du flux** (1.13.59) : la dernière ligne à droite de la pochette est l'adresse du flux écouté (soulignée, tronquée par « … », adresse complète dans l'infobulle) ; un clic l'ouvre dans la fenêtre flottante (↗ : nouvel onglet), ou dans un nouvel onglet si le cadre est refusé (`http` depuis une page `https`, adresse de la même origine que la page) ; elle accompagne la pochette ou la description, jamais seule. La pochette garde son lien (`link`). Seule la radio a un 3e élément ; la musique garde une pochette par zone. Le viewer ne montre pas ces champs par flux : les écrire à la main dans `NOM.zones.json` (changer l'adresse du premier flux dans le viewer garde son 3e élément).
- **Essayé** : tests automatiques (`tests/zone_cast.py`, `tests/radio_titre.py` : flux WAV servi en local, Chromium sous Linux) ; par Klaatou sous Windows et Edge : un flux Icecast public dans une page locale et dans la démo (GitHub Pages), le refus 403 d'une radio, une radio sans titre dans son flux.
  - Par un testeur sur un téléphone (18/11/2026 ; modèle et navigateur non relevés) : la région avec la radio à plusieurs flux, changement de flux compris : tout passe.
  - **Non essayé** : SHOUTcast v1, Firefox, Safari, une région en tuiles.

### 5.20 Musique : une playlist de fichiers son dans la région (`music`, 1.11.4)

Une zone de type `audio` fait jouer en boucle les **fichiers son d'un dossier** (mp3, ogg, wav...) aux visiteurs qui passent à portée en promenade. À la différence de la radio (§ 5.19), les sons sont des **fichiers de la région**, publiés avec elle : pas de serveur de flux, pas de droit d'un tiers à demander, mais les droits des morceaux restent les tiens.

- **Le dossier** : un sous-dossier de la région, par exemple `audio`, qui contient les fichiers son **et** un fichier `playlist.json`.
  - Il se range à côté du `.glb`, ou dans le sous-dossier `medias` (clé `mediaDir`) : la page le cherche comme les images (§ 5.11), `medias/audio` d'abord, puis `audio`.
  - Formats : mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm (ceux que le navigateur sait lire, donc selon le navigateur ; essayé par Klaatou : `.aac`).
- **Poser** : dans le viewer, type « Musique (fichiers son d'un dossier, joués en boucle à portée) », puis clic au sol (ou touche P en promenade).
  - Champs : « Dossier des pistes (sous-dossier de la région) » (`music`, par exemple `audio`), les boutons **« Mettre à jour la liste (playlist.json) »** et **« Essayer la première piste (5 s) »**, « Portée » (`radius`, 0,5 à **200 m**, 20 par défaut), le repère (cône) et la position.
  - Une zone audio n'est jamais liée à un objet, n'a ni clic ni invite « E » et joue d'elle-même.
  - Cône : comme la radio (ancien format : par défaut ; format unifié : `"cone": true`, depuis la 1.12.41).
- **Distance, boutons de piste** (1.11.16, 1.11.17, 1.11.18) : la ligne « Musique » donne, comme la radio, la distance et la portée, et reste hors de portée (jusqu'à 2 fois la portée) avec la distance qui clignote (§ 5.19). S'il y a plusieurs pistes, deux boutons **⏮** et **⏭** passent à la piste précédente ou suivante (la liste boucle) autour du compteur **n/N**.
- **Ordre de lecture** : alphabétique, majuscules ignorées, **nombres comparés comme des nombres** (`2-b.mp3` avant `10-c.mp3`). Pour imposer un ordre, numéroter les fichiers (`01-intro.mp3`, `02-...`). La liste est jouée dans l'ordre, puis recommence au début. Le viewer et la commande donnent le même ordre.
- **Sons d'ambiance** (1.15.234) : `"ambient": true` fait d'une zone musique un son d'ambiance. Il ne coupe plus rien : les 3 zones d'ambiance les plus proches à portée jouent ensemble, mélangées sous la radio, la musique et la vidéo, chacune avec sa liste, son hasard, ses silences et son jour ou nuit ; volume = (1 − distance / portée) × volume de l'ambiance. Réglages : case **« Sons d'ambiance »** (cochée par défaut, retenue par région) et **« Volume de l'ambiance »** (50 % par défaut, pour tout le site) ; la ligne « ♪ Ambiance » du bloc État dit ce qui joue (distance, silence). La conversion des OAR met `ambient` sur toutes les zones de sons qu'elle crée ; dans le viewer : case « Son d'ambiance ». Essayé : `tests/zone_ambiance.py`.
- **Couper un son d'ambiance** (1.16.44) : un clic sur son rond (repère `dot`) le coupe, un autre le remet (depuis la 1.16.101, ce rond n'est visible que si la case **Sons** du cartouche Affichage est cochée), pour tous les visiteurs et pour ceux qui arrivent. Rond caché dans l'objet : cliquer l'étiquette, que la même case affiche. La zone de jour et la zone de nuit d'un même objet vont ensemble.
- **Au hasard, silences, jour et nuit** (1.15.229) : trois clés facultatives, faites pour des sons d'ambiance (oiseaux, grillons, cris d'animaux) plutôt que pour de la musique.
  - `"shuffle": true` : chaque piste est tirée au sort (jamais deux fois de suite la même, la première aussi) ; ⏭ tire au sort, ⏮ revient dans l'ordre de la liste.
  - `"gap": 40` : après chaque piste, un silence de 0 à 40 secondes, tiré au hasard (0 à 3600 ; la ligne « Musique » dit « silence avant le son suivant ») ; avec `gap`, une piste seule ne boucle plus sans pause.
  - `"when": "day"` ou `"night"` : la zone ne joue que de jour, ou que de nuit (case **Nuit** de Réglages, ou nuit imposée par le DJ, § 5.27). Deux zones au même endroit, l'une `day` et l'autre `night`, se relaient : une seule joue à la fois, celle du moment, et le passage se fait dès que la case Nuit change.
  - Les trois sont sans effet sur une liste commune (`sync`, `live`), qui suit l'horloge du serveur. Dans le viewer : « Ordre au hasard », « Silence entre deux pistes » et « Joue » (toujours, le jour seulement, la nuit seulement). Essayé : `tests/zone_audio_hasard.py`.
- **`playlist.json`** : un site hébergé ne peut pas lister un dossier ; la page lit donc ce fichier, `{"tracks": ["01-intro.mp3", "02-suite.mp3"]}` (un simple tableau de noms est aussi accepté), relu à chaque entrée dans la zone : le modifier suffit, sans refaire la page.
  - **À refaire après chaque ajout, retrait ou renommage d'un fichier son**, de l'une de ces deux façons (même résultat) :
    - **(1)** la commande `python glb2html.py --audio-list "CHEMIN\NOM\audio"` (avec `--dry-run` : montre sans écrire ; un dossier sans son donne une liste vide et le dit)
    - **(2)** le bouton « Mettre à jour la liste (playlist.json) » du viewer (Edge ou Chrome ; il demande le dossier de la région, celui du `.glb`, la première fois, puis s'en souvient comme pour l'enregistrement des zones, § 5.15 ; il écrit `playlist.json` dans le dossier trouvé, `medias/audio` d'abord).
- **Sans `playlist.json`** : la zone peut porter à la place un tableau facultatif **`tracks`** (noms de fichiers relatifs à la région, ou adresses `http(s)://`, 500 au plus) ; c'est alors cette liste, dans l'ordre écrit, qui est jouée.
  - Le plus simple reste le dossier.
  - **Un son distant** : une adresse `https://` est acceptée telle quelle.
  - Une page servie en `https` (GitHub Pages) **refuse un son en `http`** (contenu mixte, comme pour la radio, § 5.19), il faut donc un `https`.
  - La page lit ce son avec un simple lecteur audio : le site distant doit accepter d'être joué depuis un autre site (certains serveurs refusent) ; **non essayé**.
  - **`tracks` se saisit à la main** dans `NOM.zones.json` (par exemple `"tracks": ["https://ADRESSE/son.mp3"]`) : le viewer n'a de champ que pour le dossier, et son export garde ce que tu as écrit.
- **Dans la page** : en promenade seulement (rien en vue globale), la zone audio **la plus proche dont on est à portée** (mêmes limites que la radio : en x et z, de 4 m sous la zone à 8 m au-dessus) joue, avec un volume qui baisse avec la distance : `(1 - distance / portée)` x le **volume radio / musique** de la fenêtre Son (50 par défaut, § 7.66).
  - Une seule zone audio à la fois.
  - Hors portée, la lecture **s'arrête**, et reprend **à la piste quittée** au retour.
  - Le navigateur n'autorise le son qu'après une première action du visiteur : jusque-là la ligne « Musique » dit « un clic ou une touche pour l'entendre ».
- **Radio ou musique, pas les deux** : dans Réglages, les cases **« Radio des zones »**, **« Musique des zones »** et **« Vidéos des zones »** s'excluent (cocher l'une décoche les autres). Avec toutes cochées (réglage de départ) et plusieurs sources à portée en même temps, **la plus proche en mètres parle**, la radio à égalité, puis la musique (un seul son à la fois, § 5.22 ; avant la 1.12.21, la plus forte l'emportait, entre radio et musique seulement).
- **Ça ne joue pas ?** La ligne « ♪ Musique : NOM » du bloc État (touche I) le dit : « liste de lecture introuvable : ... (HTTP 404) » (le dossier ou `playlist.json` n'est pas où la page le cherche : les deux emplacements essayés sont écrits), « liste illisible » (le JSON n'est pas un tableau de noms ni un objet avec `tracks`), « liste de lecture vide » (aucun son listé), « fichiers illisibles » (aucune piste ne se lit : format non géré, fichier absent).
  - **Une piste illisible est sautée** ; si toutes le sont, la zone est réessayée au retour dans sa portée.
  - Un dossier renommé ou un son ajouté sans refaire la liste : le son n'est tout simplement pas joué.
- **Mettre en ligne** : copier le dossier (sons et `playlist.json`) avec le reste de la région ; les zones (`NOM.zones.json`) disent seulement `"folder": "audio"`. Pas à pas, de la liste à la publication : `PROCEDURES_SIMPLES.md` § 15 et § 16.
- **Pochette et lien** (1.12.26) : deux clés facultatives de la musique, `poster` et `posterLink` (`link` jusqu'à la 1.12.34) ; `posterFrame` (1.13.46) comme pour la radio (§ 5.19).
  - `poster` : une **image**, en nom de fichier relatif au dossier de la région, ou en adresse `https://…`, avec son extension (`"poster": "pochette.jpg"`). La fenêtre Son la montre en pochette (96 px au plus, 128 au toucher) quand cette musique est celle qui parle. Image introuvable : rien n'est montré.
  - `link` : l'adresse d'une page (`https://…` ou `hop://…`). Un clic sur la pochette, ou Entrée quand elle a le focus, l'ouvre dans un nouvel onglet. Sans `link`, la pochette n'est pas cliquable.
  - Viewer : champs « Pochette » et « Lien de la pochette » de la zone. À la main dans `NOM.zones.json` : `"poster": "pochette.jpg", "link": "https://exemple.org/album"`. Les clés ne sont écrites que si elles sont remplies ; `poster` et `link` ne servent qu'aux zones `cast` et `audio`.
- **Durées dans `playlist.json`** (1.14.12) : `--audio-list` écrit aussi, à côté de `tracks`, un tableau **`durations`** (secondes, dans le même ordre que les pistes ; `null` pour un fichier dont la durée n'a pas pu être lue, avec un avertissement qui les nomme). Elles sont lues dans le fichier (wav, flac, ogg, opus, mp3, m4a ; sans outil externe). Elles ne servent qu'aux listes communes ci-dessous. `--no-durations` les omet, et `--dry-run` les montre sans écrire. **Refaire la liste** après un ajout, comme avant. La ligne de la liste montrée par la commande donne la durée en `m:ss`.
- **Playlist commune et live d'un DJ** (1.14.12 à 1.14.15) : par défaut, chaque visiteur joue la liste de son côté, à son rythme. Deux clés de la zone `audio` la rendent **commune**, jouée au même endroit pour tous grâce à l'heure du serveur de présence (§ 10.28) : il faut donc un serveur de présence joignable et des durées dans `playlist.json` (sinon la zone joue comme avant, chacun de son côté, avec un message dans la ligne « Musique »).
  - **`sync`** (liste d'attente) : `true` ou `"first"` : la liste démarre au **premier visiteur** qui arrive à portée, puis tourne **en boucle sans lui**, que des visiteurs soient là ou non ; un visiteur qui arrive plus tard est au même endroit que les autres, à 1,5 s près (la page se recale chaque seconde au-delà de 1,2 s d'écart). `"dj"` : la liste ne démarre que quand **le DJ la lance** (bouton « Lancer l'attente » ci-dessous) ; silence et ligne « en attente du DJ » avant. Les boutons ⏮ ⏭ sont cachés pour une liste commune.
  - **`live`** (liste du DJ) : le nom d'un second dossier (par exemple `"dj"`, avec ses sons et son `playlist.json`, durées comprises, à refaire avec `--audio-list` sur **les deux** dossiers). Il rend la zone commune (`sync` vaut alors `true` s'il manque). **`"live": "https://MON-SITE/live/dj.mp3"`** : pas de dossier, un fichier distant à **adresse fixe** (voir plus bas). **`"live": true`** : ni dossier ni adresse fixe, le DJ donne l'adresse au lancement.
  - **Le live passe devant l'attente** : tant qu'il joue, il coupe, **dans sa zone**, la liste d'attente, la radio, les écrans vidéo et les autres musiques (un visiteur hors de la zone n'entend rien de changé ; un visiteur qui a décoché lui-même « Musique des zones » n'entend pas non plus le live). Il se joue **une fois**, à la position de l'horloge, puis la liste d'attente reprend **là où l'horloge la met, comme si rien ne l'avait interrompue**. La ligne « Musique » dit « ♪ EN DIRECT : zone, piste ».
  - **Il s'entend aussi chez qui écoutait la radio** (1.17.36) : cocher la radio ou les vidéos décoche la musique, et ce visiteur n'entendait pas le live. Maintenant la case Musique se coche le temps du live, puis tout revient. Deux choix du visiteur sont respectés : décocher Musique lui-même (plus aucun live), ou cocher la radio pendant le live (pour ce live seulement). Et **qui lance une musique, un live ou un écran à son l'entend**.
  - **Qui est le DJ** (1.15.39) : **un seul visiteur par salon, désigné**. Le **créateur** (celui qui a la **clé du salon**, la même que pour le mode orateur et la modération, `visits-key ROOM`, § 10.3) se désigne lui-même (**Moi DJ**) ou désigne un autre visiteur (**Désigner DJ**), dans la fenêtre DJ décrite plus bas. Le DJ désigné lance, met en pause, arrête, éteint les projecteurs, coupe les radios et coupe les micros du public **sans clé** ; **Fin DJ** (par le créateur ou par le DJ) le retire, et il n'y a plus de DJ quand il quitte le salon ou passe spectateur. Le créateur lance aussi sans être DJ, avec sa clé. La clé n'est jamais journalisée côté serveur, et 5 clés refusées par minute et par adresse bloquent les essais suivants. Rien de tout cela ne demande la voix : cela marche aussi sur une page en http.
- **Lancer le live depuis la page** (1.14.15) : dans la fenêtre **DJ** (ou dans la section **DJ** de la fenêtre **Voix**), le bloc **« Musique et vidéo (DJ) »** (présent dès qu'une zone musique a `live` ou `sync: "dj"`, ou qu'un écran vidéo a `sync: "dj"`, même sans micro) donne, pour chaque zone, son état (arrêté, en cours, en pause) et :
  - le champ de la **clé du salon** (le même que celui du mode orateur, retenu dans le navigateur) ;
  - le champ **« Fichier distant »** (facultatif, voir plus bas) ;
  - **Lancer** : démarre le live pour tous les visiteurs (il calcule d'abord la durée totale du dossier d'après `playlist.json` ; **sans durées, un message prévient que les visiteurs ne l'entendront pas** : une page ne joue un live que si toutes les durées de sa liste sont connues, et le serveur l'éteint de toute façon au bout de 12 h au plus) ;
  - **Pause / Reprendre** : met le live en pause pour tous (la position est figée, la radio, les écrans et les autres musiques de la zone restent coupés, la ligne dit « ♪ EN PAUSE ») ; à la reprise la lecture repart de la position figée, et la **fin du live est décalée** de la durée de la pause ; un live en pause n'expire pas ;
  - **Arrêter** : arrête le live ; la liste d'attente reprend à sa position d'horloge ;
  - pour une zone `sync: "dj"` : un seul bouton (1.17.35), **Lancer l'attente** ou **Arrêter l'attente** selon l'état ; pour un écran vidéo `sync: "dj"` (§ 5.21) : **Lancer la vidéo** ou **Arrêter la vidéo**.
  - Erreurs, dites en message : clé refusée (5 essais par minute et par IP), trop d'essais, trop de listes dans le salon (64 au plus), aucun live en cours (pause d'un live absent), adresse refusée, durée inconnue.
- **La fenêtre DJ** (1.15.39 à 1.15.43) : le bouton **DJ** de la barre ouvre la fenêtre **DJ**. Il n'apparaît que pour le **DJ désigné** et pour le **créateur** (celui dont le navigateur a retenu la clé du salon, saisie une fois dans le champ de la fenêtre Voix (en mode orateur ou, sans voix, tant qu'aucune clé n'est retenue), dans la fenêtre Visites ou dans la fenêtre Modération, § 10.3). De haut en bas :
  - la ligne **« DJ : moi »**, **« DJ : NOM »** ou **« Pas de DJ »** ;
  - pour le **créateur seul** : le champ de la clé, **Moi DJ** (s'il ne l'est pas déjà), **Fin DJ** (s'il y a un DJ) et, pour chaque visiteur visible, **Désigner DJ** ; le DJ désigné n'a pas la clé et ne voit que **Fin DJ** ;
  - pour le DJ : la case **« Couper les micros du public »**, comme l'orateur (même effet, § 10.28) ; le muet ne tient que s'il y a un orateur ou un DJ dans le salon ;
  - **« Projecteurs (DJ) »** : une ligne par zone `light` (allumé / éteint) et le bouton **Éteindre** ou **Allumer** (§ 5.25) ; **« Radios (DJ) »** : une ligne par zone `cast` (joue / coupée) et le bouton **Couper la radio** ou **Remettre la radio** (§ 5.19). L'ordre vaut pour tous les visiteurs, sans stream ni live ; **64 projecteurs éteints et 64 radios coupées au plus** par salon ; quand le dernier visiteur part, le salon oublie ses projecteurs éteints et ses radios coupées (tout est rallumé) ;
  - **« Musique et vidéo (DJ) »** : le bloc décrit ci-dessus, ou « Aucune zone musique en live ou en attente du DJ dans cette région ».
  - **Groupes de projecteurs** (1.15.70) : les projecteurs d'un même `group` (§ 5.25) tiennent **une ligne** : « Groupe NOM : n / m allumés », le bouton **Tout éteindre** (tant qu'un projecteur du groupe est allumé) ou **Tout allumer**, et un triangle qui déplie les projecteurs du groupe (replié au départ). Les projecteurs sans groupe gardent leur ligne.
  - **Régler un projecteur en direct** (1.17.23) : le bouton **Régler**, sur la ligne d'un projecteur ou d'un groupe, ouvre une fenêtre à part : couleur (huit teintes, palette ou code `#rrggbb`), force (5 à 2000 %) et balayage (**Lancer**, **Arrêter**, vitesse de 0,1 à 50 m/s). Tous les visiteurs voient le changement aussitôt, y compris ceux qui arrivent ensuite. Détails au § 5.25.
  - **« Scènes »** (1.15.72) : un bouton **▶ Jouer** par scène du fichier `NOM.scenes.json` (voir plus bas) ; pendant une scène, sa ligne dit « NOM : ligne i / n » et son bouton devient **■ Arrêter**.
  - **« Lumières OpenSim »** (1.15.85) : si la région a un `NOM.lights.json` avec des lumières ou des objets fullbright, une ligne « Lumières OpenSim (N) : allumées / éteintes » (1.15.101 : N compte les lumières et les morceaux d'objets fullbright retrouvés dans le modèle) et un bouton qui les éteint ou les rallume **toutes d'un coup**, pour tous les visiteurs (§ 5.26) ;
  - **« Jour et nuit »** (1.15.87, refait en 1.17.34) : un bouton met le contraire de ce que l'on voit, **Mettre le jour** ou **Mettre la nuit**, chez tous les visiteurs ; **Libre** rend à chacun son propre réglage (§ 5.27). Le jour s'impose aussi dans une région qui s'ouvre de nuit. La ligne n'existe que si la fenêtre DJ existe déjà pour la région (projecteurs, lumières de l'OAR, radios ou musique du DJ).
  La section repliable **DJ** de la fenêtre Voix reprend les mêmes blocs (aussi réservée au DJ et au créateur).
- **Live par fichier distant** (1.14.15) : pour un morceau « à la demande » que le DJ renouvelle sans toucher à la région, il met un fichier son sur son hébergement (par exemple `https://MON-SITE/live/dj.mp3`) et le **renomme ou le remplace** quand il veut changer de morceau. Dans la zone, `"live": true`. Au lancement, il écrit l'adresse dans « Fichier distant » ; sa page **lit la durée du fichier** (de quoi fixer la fin du live) et l'envoie avec l'adresse, que le serveur transmet à tous (adresse en `http://` ou `https://` seulement, 600 caractères au plus, refusée sinon, **jamais tronquée**). Les visiteurs la jouent avec la **position de l'horloge** : un même live, au même endroit. Le serveur y joint une **version** (l'heure du lancement) que la page ajoute à l'adresse (`?v=…`) : renommer ou remplacer le fichier puis **relancer** donne un fichier neuf, sans le cache du navigateur ; la reprise après une pause ne change pas la version. Le fichier doit être **sur un hébergement web** que les visiteurs atteignent (aucun serveur chez le DJ n'est nécessaire) ; une page en `https` refuse une adresse en `http` ; et l'hébergeur doit laisser lire le fichier depuis une autre page (la lecture de la **durée** peut exiger plus que la simple lecture, selon l'hébergeur : sinon « Impossible de lire la durée du fichier distant » et le live ne démarre pas). **Non essayé** : un vrai hébergeur distant, le mp3.
- **Adresse fixe dans la zone** (1.14.17) : pour « passer un morceau par-ci par-là, puis reprendre l'attente », le plus simple est `"live": "https://MON-SITE/live/dj.mp3"` dans la zone (`http://` ou `https://`, 600 caractères au plus ; le champ « Fichier distant » de la fenêtre Voix la montre en indication). Pour changer de morceau, le DJ **remplace le fichier sous le même nom**, puis clique **Lancer** sans rien retaper : sa page relit la **durée du fichier tel qu'il est à cet instant** et la donne au serveur, le live joue **une fois** jusqu'à la fin du fichier, puis l'attente reprend à sa position d'horloge. Le champ « Fichier distant » reste utilisable pour jouer, cette fois-là, un autre fichier.
- **Dans le viewer** (1.14.17) : la fiche d'une zone Musique a trois champs en plus du dossier : **« Liste commune »** (non / oui dès le premier visiteur / oui quand le DJ la lance : `sync`), **« Live du DJ : dossier, ou adresse https d'un fichier »** (`live`) et la case **« Live : le DJ donne l'adresse du fichier au lancement »** (`live: true`). Un nom de dossier contenant `:` ou une adresse qui n'est pas en `http(s)://` est écarté.
- **Régie : enchaîner des morceaux sans cliquer** (1.14.18) : `tools/regie.py` joue les morceaux d'un **dossier local** à la suite, comme live d'une zone `"live": true`. Pour chaque morceau (ordre alphabétique, nombres comptés comme des nombres) : elle **copie** le fichier dans le dossier du site (`--publish`) sous un nom qui **alterne** (`dj-a.mp3`, `dj-b.mp3`, `dj-a.mp3`… : un fichier n'est jamais remplacé pendant qu'on le joue), dit au serveur de présence, avec la **clé du salon**, de lancer le live avec l'adresse (`--url-base`) et la **durée lue dans le fichier**, puis attend la fin du morceau moins `--overlap` secondes (1 par défaut : le suivant démarre un peu avant la fin, ce qui limite le trou et coupe la toute fin du précédent). Le dernier morceau fini, le live s'éteint seul et la liste d'attente reprend ; **Ctrl+C** arrête le live. Elle suit le DJ : s'il met le live en **pause** dans la fenêtre Voix, elle attend et décale la suite comme le serveur à la reprise ; s'il clique **Arrêter** (ou lance autre chose), elle s'arrête. **Si le DJ a déjà un live en cours** dans la zone (sa liste de dossier), la régie le **met de côté** (1.14.19) : il est figé en pause à sa position pendant que la régie passe ses morceaux, puis, à la fin (ou à Ctrl+C), il **revient en pause**, à l'endroit où il était, et le DJ n'a qu'à cliquer **Reprendre** (comme après une pause pour parler au micro) ; s'il clique **Arrêter** pendant la régie, tout est effacé. `--remplacer` garde l'ancien comportement : la régie prend la place du live, l'éteint à la fin, et la liste d'attente reprend. Exemple : `python regie.py --server ws://127.0.0.1:8765 --room SALON --zone scene --dir "C:\Musique\live" --publish "C:\Sites\region\live" --url-base https://MON-SITE/region/live` ; `--key CLE` (sinon la variable `WEB3D_KEY`, sinon la clé est demandée sans s'afficher ; elle n'est jamais écrite), `--loop` (recommence), `--from N` (commence au morceau N), `--dry-run` (montre la liste, les durées et les adresses, ne copie rien, ne se connecte pas), `--remplacer` (voir plus haut). Il faut `pip install websockets` et `glb2html.py` à côté (ou dans `../dist`) pour lire les durées (wav, flac, ogg, opus, mp3, m4a). La voix du DJ (mode orateur) se fait à part dans la fenêtre Voix : la régie n'y touche pas. **Ce n'est pas un flux continu** : il reste un petit trou entre deux morceaux (le temps que les navigateurs chargent le suivant), pas de fondu enchaîné, pas de voix mélangée au morceau ; pour un flux continu, voir la radio (§ 5.19, Icecast avec Liquidsoap). Essayé : `tests/regie.py` (vrai serveur de présence, trois morceaux, alternance des noms, durées, mauvaise clé, `--from`, erreurs, Ctrl+C, suivi de la pause du DJ, live du DJ mis de côté puis remis en pause, `--remplacer`). **Non essayé** : un vrai hébergeur distant (la copie dans un dossier du site suffit, sans SFTP), Windows, les mp3 dans un navigateur.
- **Régie : des commandes sans morceaux** (1.15.45) : `tools/regie.py` envoie aussi les ordres de la fenêtre DJ, avec la clé du salon, **sans dossier de morceaux ni `--zone`** : `--cmd "..."` (répétable), `--scenario FICHIER` (une commande par ligne, `#` pour un commentaire) ou `--interactif` (commandes tapées au clavier ; `help`, `quit`). Les noms de zone sont ceux des zones du site. Commandes : `light ZONE on|off` (projecteur allumé / éteint), `radio ZONE on|off` (radio sans stream : `on` la remet, `off` la coupe), `perm ZONE start|stop` (liste d'attente d'une zone musique, ou écran vidéo commun), `live ZONE pause|resume|stop` (live en cours d'une zone musique), `mute on|off` (`on` coupe les micros du public, `off` les rend ; il faut un orateur ou un DJ dans le salon) et `wait SECONDES` (pause dans un scénario). Un scénario **s'arrête à la première erreur** et indique la ligne ; en `--interactif`, l'erreur est affichée et on continue. Exemples : `python regie.py --server ws://127.0.0.1:8765 --room SALON --cmd "light projo1 off" --cmd "perm ecran start"` ; `python regie.py --server ws://127.0.0.1:8765 --room SALON --scenario spectacle.txt`. Essayé : `tests/regie_commandes.py`.
- **Régie : projecteurs par groupe ou par liste** (1.15.71) : `light @GROUPE on|off` (le groupe de la clé `group`, § 5.25) ou `light Z1,Z2 on|off` (une liste sans espace) ; 64 projecteurs au plus par ordre. Pour un groupe, `--zones NOM.zones.json` (fichier ou adresse `http(s)://`) dit où lire les groupes. Un groupe inconnu, `@GROUPE` sans `--zones`, un groupe pour une radio ou `--zones` hors du mode commandes sont refusés avant toute connexion ; `--dry-run` montre les projecteurs de chaque groupe. Exemple : `python regie.py --server ws://127.0.0.1:8765 --room SALON --zones region.zones.json --cmd "light @plateau off"`. Il faut un serveur de présence en 1.15.70 ou plus. Essayé : `tests/regie_commandes.py` (partie 7).
- **Régie et scènes : couleur, force, balayage** (1.17.26) : `light CIBLE color red strength 200 sweep on speed 3` (un réglage ou plusieurs ; `CIBLE` est une zone, `Z1,Z2` ou `@GROUPE`) et `light CIBLE reset`, qui rend les réglages du créateur. `sweep` prend `on`, `off` ou `reset` (le mouvement du créateur seul). Valeurs permises : `TUTO_DJ.md` § 7.2. Dans la régie, `sweep` et `speed` demandent `--zones`. Serveur de présence 1.17.23 ou plus ; 1.17.26 pour `sweep reset`, qu'un serveur plus ancien ignore. Essayé : `tests/scenes_reglages.py`.
- **Régie : lumières de l'OAR et nuit** (1.15.85, 1.15.87) : `light @os on|off` allume ou éteint toutes les lumières de l'OAR (`NOM.lights.json`) ; `night on|off` (ou `nuit`) impose la nuit à tous (`on`) ou rend le jour au choix de chacun (`off`). Ni l'un ni l'autre ne demande `--zones` ; le nom de groupe `os` est réservé. Les deux commandes valent aussi dans les scènes. Exemple : `python regie.py --server ws://127.0.0.1:8765 --room SALON --cmd "night on" --cmd "light @os on"`. Essayé : `tests/lumieres_page.py`, `tests/nuit.py`.
- **Régie dans une fenêtre** (1.17.10) : `python regie_gui.py` (dans `tools/`) fait la même chose avec des boutons : lumières et sons avec leur état, morceaux d'un dossier (pause, suivant, boucle), scénarios. La région se choisit par son dossier ; la clé du salon n'est jamais enregistrée, les dossiers et l'adresse web le sont (`.web3d_regie.json`, dans le dossier personnel). Mode d'emploi : `TUTO_DJ.md` § 7.3.
- **Scènes du DJ** (1.15.72) : `NOM.scenes.json`, à côté de `NOM.zones.json` (page avec coquille commune), est une liste `[{"name": "...", "do": ["light @plateau off", ...]}]` : 32 scènes de 200 commandes au plus, nom de 40 caractères. Les commandes sont celles de la régie (`light`, `radio`, `perm`, `live`, `mute`, `wait`, avec `@GROUPE` et `Z1,Z2`) ; un `#` commence un commentaire. La fenêtre DJ (DJ ou créateur) a une section **« Scènes »** : un bouton **▶ Jouer** par scène ; pendant qu'elle joue, sa ligne dit « NOM : ligne i / n », son bouton devient **■ Arrêter** et les autres sont désactivés. Les commandes partent de la page à 0,35 s d'intervalle ; fermer la page arrête la scène ; une commande qui ne peut pas partir (pas de connexion, `mute` sans voix) l'arrête et le dit. Une scène mal écrite (commande incomprise, zone absente ou d'un autre type, groupe inconnu, rien à jouer) est marquée « (erreur) » et désactivée, la bulle du bouton donne la ligne en cause. Le fichier est lu **à l'ouverture de la fenêtre DJ** seulement (relu à chaque ouverture, sauf pendant une scène) : un visiteur ne le demande jamais ; une page autonome n'a pas de scènes. Le serveur de présence ne change pas (les groupes demandent la 1.15.70). Essayé : `tests/scenes_dj.py` (page modulaire, deux onglets, vrai serveur). **Non essayé** : Windows, Edge. Démarrage pas à pas : `TUTO_DJ.md`, « Démarrage rapide ».
- **Mode démonstration** (1.17.35 ; remplace `djSolo` de la 1.17.33) : avec `"djDemo": true` dans `NOM.config.json` et l'option `--dj-demo SALON` du serveur de présence, **tout visiteur peut devenir le DJ, un seul à la fois, et tous voient ses effets** : lumières, jour et nuit, écrans, musiques, radios, scènes. Premier arrivé, premier servi : ouvrir la fenêtre DJ prend la place, la fermer la rend. Après 2 minutes sans commande, un autre peut la prendre ; après 5 minutes, la salle reprend les réglages du créateur. Le visiteur n'a **ni modération, ni micros, ni clé, ni droit sur les objets**, et ne peut pas donner l'adresse d'un live. Un vrai DJ passe devant. L'option est côté serveur pour qu'un visiteur ne puisse pas se l'accorder ailleurs ; plusieurs salons : `--dj-demo concert,scene`. Sans cette option, ou sans serveur de présence, chacun essaie pour lui seul. Le **créateur** d'une page sans serveur a lui aussi toutes ces commandes, pour lui. Essayé : `tests/dj_demo.py`, `tests/dj_seul.py`.
- **Atténuation quand l'orateur parle** (1.14.15) : quand un **orateur** (mode orateur, § 10.28) parle, la musique des zones passe à **30 %** de son volume, puis revient quand il se tait ; c'est le cas de la voix du DJ s'il a pris la parole. **Non essayé** avec une vraie voix (la fonction d'atténuation l'est, pas son déclenchement par WebRTC).
- **Limites** : un seul live à la fois par zone ; mp3, Windows et Edge non essayés pour la lecture synchronisée.
- **Essayé** : `tests/audio_durees.py`, `tests/presence_sync.py`, `tests/presence_sync_dj.py`, `tests/audio_sync_page.py`, `tests/audio_dj_page.py` (listes communes et live du DJ, deux onglets Chromium avec le vrai serveur de présence, sons wav) ; `tests/zone_audio.py` (commande `--audio-list`, page dans Chromium avec des pistes WAV d'une seconde : ordre, boucle, volume, reprise, piste sautée, listes absente / vide / illisibles, exclusion avec la radio ; viewer avec un dossier simulé, même ordre que la commande).
  - **Non essayé** : la lecture de vrais mp3 (le Chromium d'essai n'a pas de décodeur mp3), le vrai sélecteur de dossier sous Windows et Edge, Firefox et Safari, une région en tuiles, un dossier de plusieurs centaines de pistes.

### 5.21 Écran vidéo sur un mur (`video`, 1.12.7 à 1.12.14)

Une zone de type `video` est un **écran plaqué sur un mur**, comme un tableau « image » (§ 5.11), dont l'image est une **vidéo** (mp4, webm, m4v, ogv). **Depuis la 1.13.7**, un écran **vu** (dans le champ de la caméra, à moins de `zoneInfoDist`, 150 m par défaut) charge le début de son fichier et montre sa **première image**, en pause, aux proportions de la vidéo, au lieu d'un pavé sombre ; un écran derrière soi ou hors du champ ne télécharge rien. Avant la 1.13.7, rien n'était téléchargé avant d'être à portée.

- **Poser** : dans le viewer, type « Vidéo (écran sur un mur) », puis clic sur le mur.
  - Champs : « Fichier ou adresse de la vidéo » (`video`), largeur (`w`, 2,4 m par défaut), hauteur (`h`, **0 = d'après le rapport de la vidéo**), « Portée » (`radius`, 20 m par défaut, 0,5 à **200 m**), « Son de l'écran » (`sound`), « Dossier de vidéos » (`videoFolder`, voir plus bas).
  - Pas de `mesh` ni de cône. Depuis la 1.12.42 un écran peut porter une **action** (lien, portail ou commande, voir « Action de l'écran » plus bas) ; sans action, il n'y a rien à cliquer sauf l'écran lui-même.
  - **Dans le viewer, l'écran est un panneau qui porte le nom du fichier : la vidéo n'y joue pas** (et le viewer ouvert comme un fichier local, sans serveur, ne charge pas la vidéo : il faut une page servie en `http`).
- **Écran commun** (`sync`, 1.15.44) : par défaut, chaque visiteur voit l'écran à son rythme. Avec **`sync`**, tous voient **la même vidéo au même endroit**, grâce à l'heure du serveur de présence (la même horloge que la liste d'attente d'une zone musique, § 5.20) : `true` ou `"first"` : l'écran démarre au **premier visiteur** qui arrive à portée et tourne **en boucle** pour tous ; `"dj"` : l'écran reste en attente (arrêté) jusqu'à ce que le **DJ** clique **Lancer la vidéo** dans la fenêtre DJ (§ 5.20), et **Arrêter la vidéo** l'arrête et revient à la première image (1.17.32) : une première image noire donne un écran éteint. Dans le viewer : le champ **« Écran commun (même image pour tous) »** (non / oui, dès le premier visiteur / oui, quand le DJ la lance).
  - **Durées nécessaires** : toutes les pistes de la liste doivent avoir leur durée dans `playlist.json` (refaire `--video-list`, qui l'écrit pour mp4, m4v et webm, ou le bouton « Mettre à jour la liste (playlist.json) » du viewer, qui mesure les fichiers). Pour **une vidéo seule**, la page lit la durée dans le fichier. Sans durées, ou sans serveur de présence, un écran `true` / `"first"` joue comme avant, chacun de son côté ; un écran `"dj"` reste à l'arrêt.
  - **Sur un écran commun**, le clic ne met pas en pause et la barre de pistes ne change pas de piste : la position vient de l'horloge. La page se recale chaque seconde quand l'écart dépasse 1,2 s. Le son suit la règle habituelle (`sound`, un seul écran parle, § 5.22).
  - **Limites** : 64 listes en cours au plus par salon (attentes, lives et écrans ensemble). Essayé : `tests/zone_video_dj.py`.
- **Le fichier** se cherche comme celui d'une image : un nom sans extension (`clip`) donne `medias/clip.mp4`, `.webm`, `.m4v`, `.ogv`, puis le dossier de la région ; avec extension, tel quel dans `medias` puis dans le dossier (un nom sans extension n'essaie pas `.mkv` ; avec son extension, des clips `.mkv` ont joué en ligne sous Firefox, essayé par Klaatou le 22/11/2026, les autres navigateurs ne sont pas essayés) ; une adresse `https://` ou un chemin `/…` tel quel (un autre site doit autoriser le CORS, sinon WebGL refuse la texture ; non essayé).
  - `javascript:`, `data:` et `blob:` sont refusés.
  - Fichier absent : l'écran disparaît et la console le dit.
- **Lecture** : à portée **et** dans le champ de la caméra, la vidéo joue en boucle, **muette** ; une seconde après avoir tourné le dos ou quitté la portée, ou si l'onglet est caché, elle se met en pause.
  - **Au plus 8 écrans jouent à la fois** (les plus proches).
  - **Aperçu** (1.13.7) : le début du fichier seulement (`preload="metadata"`), 4 chargements à la fois au plus ; la lecture charge le reste. En s'éloignant, l'écran reste sur l'image en cours.
  - Si le système demande le mouvement réduit (`prefers-reduced-motion`), seule la première image est montrée.
  - **La distance est mesurée depuis le visiteur** (hauteur des yeux) en promenade, depuis la caméra hors promenade ; le champ de vision se mesure toujours depuis la caméra.
  - Un écran n'est pas une « zone proche » : pas d'invite « clic ou E ».
- **Clic = pause / lecture** : un clic sur l'écran qui joue l'arrête, un autre le relance. L'arrêt dure tant que le visiteur reste à portée (en sortir et revenir relance seul ; tourner le dos ne l'annule pas). Le clic ne déclenche aucune action de zone et n'envoie rien à la présence. L'infobulle au survol le dit.
- **Clic hors de portée** (1.13.7) : un clic sur un écran vu mais hors de portée le **lance**, **sans son** (le son reste réservé à la portée), tant qu'il reste dans le champ ; un second clic l'arrête ; s'il sort du champ (une seconde de grâce), il s'arrête et ne repart qu'avec un nouveau clic. En entrant dans la portée, il joue comme d'habitude.
- **Du son** : `sound: true` (champ « Son de l'écran »).
  - **Un seul écran parle** : parmi les écrans à son qui jouent, le plus proche du visiteur ; les autres jouent, muets.
  - Volume = `(1 - distance / portée)` x le **volume radio / musique** de la fenêtre Son (§ 7.66), au moins 5 % de ce niveau.
  - Le son suit le réglage Son (case « Sons ») et ne démarre qu'après un premier clic ou une première touche dans la page.
  - **Si le navigateur refuse quand même le son** (erreur `NotAllowedError`), l'écran joue muet et le son est retenté 5 secondes plus tard ; un changement de piste ne coupe plus le son (1.12.14).
  - **Depuis la 1.12.21**, un écran à son ne se mélange plus à la radio ni à la musique des zones : une seule source parle (§ 5.22).
  - Le refus réel d'Edge n'est pas essayé ici.
- **Une liste de vidéos** (`videoFolder` ou `tracks`, avec `"video": ""`) : comme une musique (§ 5.20).
  - `tracks` est la liste écrite dans la zone (noms relatifs à la région ou adresses `http(s)://`, 500 au plus, saisie à la main) ; sans elle, la liste est le fichier `<dossier>/playlist.json` (`{"tracks": [...]}` ou un tableau de noms), cherché dans `medias/<dossier>/` puis `<dossier>/`.
  - Avec un fichier dans `video`, c'est lui qui gagne (un seul fichier).
  - Les pistes s'enchaînent dans l'ordre et reprennent à la première après la dernière ; **une liste d'une seule piste joue en boucle**.
  - Chaque piste a son rapport largeur / hauteur (l'écran s'adapte si `h` vaut 0).
  - Une piste illisible est sautée ; si aucune ne se lit, ou si la liste est vide, l'écran disparaît.
- **Faire `playlist.json`** : `python glb2html.py --video-list "CHEMIN\NOM\videos"` (mp4, webm, m4v, ogv ; ordre alphabétique, nombres comparés comme des nombres ; `--dry-run` montre sans écrire ; un dossier sans vidéo donne une liste vide et le dit), ou le bouton **« Mettre à jour la liste (playlist.json) »** de la fiche (Edge ou Chrome ; même mécanisme que pour l'audio, § 5.20).
  - À refaire après chaque ajout, retrait ou renommage.
- **Barre de pistes** (1.12.13) : sous un écran qui a **plusieurs pistes**, une barre noire de la largeur de l'écran affiche « 2/4 nom » et trois icônes dessinées : précédente, pause / lecture (l'icône suit l'état), suivante.
  - Elle est **escamotée** : visible quand la souris survole l'écran ou la barre, quand le viseur de la promenade (pointeur capturé) est sur l'écran, et 3 secondes après chaque clic ou changement de piste.
  - Un clic sur le texte de la barre ne fait rien.
  - Un écran à fichier unique ou à une seule piste n'a pas de barre (sauf s'il porte un lien, voir ci-dessous) : le clic sur l'écran reste pause / lecture.
- **Action de l'écran** (1.12.42) : la vidéo **montre ce que l'action ouvre**. Une seule action par écran : `link`, `portal` ou `ha` (`radio` et `music` sont refusés sur un écran, comme sur un objet du modèle).
  - **Poser** : dans la fiche de l'écran, le menu **« Action de l'écran »** (aucune, lien, portail, commande) montre les champs de l'action choisie (adresse, arrivée visée, confirmation, fenêtre flottante) et, pour un portail ou une commande, **« Distance de déclenchement (m) »** (`actionRadius`).
  - **Lien** (`link`) : le **titre** devient un segment cliquable de la barre sous l'écran, souligné et suivi d'une flèche dessinée (jamais de couleur seule). Titre = `label` de la zone, sinon nom de la vidéo. La barre existe aussi pour une vidéo seule (le titre, sans les trois icônes) ; avec une liste, le compteur « 2/4 » reste devant le titre et les trois icônes ne changent pas. `frame: true` ouvre la page dans la fenêtre flottante (§ 5.7.1). Un clic sur l'image reste pause / lecture.
  - **Portail et commande** (`portal`, `ha`) : l'action part **en s'approchant**, à moins de `actionRadius` (2 m par défaut, de 0,5 à 50), dans la même tranche de hauteur que les tableaux. La touche E reste inactive sur un écran. `radius` garde son sens : la portée de lecture. Avec `confirm`, la commande demande confirmation.
  - Un fichier vidéo introuvable cache l'écran mais ne retire pas l'action. `trigger` et `cone` sont ignorés et signalés, `actionRadius` aussi avec un lien ; un écran n'a jamais de cône.
- **Radio et musique en vue d'ensemble** (1.12.11) : hors promenade (vue d'ensemble, avant la promenade), la radio et la musique des zones jouent quand la **caméra** est à portée (distance en 3D, la hauteur compte), comme les écrans vidéo et les images ; la ligne « Radio » / « Musique » donne la distance de la caméra.
  - En orbite la caméra est souvent haute et loin : une zone de 20 m est alors rarement à portée.
  - Hors promenade, il n'y a ni invite ni entrée dans une zone.
- **Ça ne joue pas ?** La ligne **Vidéo** du Diagnostic (« Copier le diagnostic », touche I) donne, par écran, la zone, la cible, le fichier lu et l'état : « pas encore chargée », « prête, en pause », « lecture », « arrêtée par un clic », « échec (fichier introuvable ou illisible) », avec « piste N/total : nom » pour une liste et « son N % » ou « son demandé mais muet » (réglage Son coupé, pas encore de clic, ou un écran plus proche parle).
- **Mettre en ligne** : copier les vidéos (et `playlist.json`) avec le reste de la région ; les zones disent seulement le nom, ou `"folder": "videos"`. Pas à pas : `PROCEDURES_SIMPLES.md` § 17.
- **Essayé** : `tests/zone_video.py` (nettoyage JavaScript = Python, depuis la 1.13.7 première image hors de portée (en pause, proportions, dessinée à l'écran, rien demandé pour un écran hors du champ) et clic hors de portée (lancement sans son, second clic, arrêt hors du champ), lecture muette en boucle, pause en tournant le dos et en s'éloignant, plafond de 8, texture réellement dessinée, mouvement réduit, son avant le démarrage, un seul écran parle) et `tests/zone_video_liste.py` (listes, ordre, piste sautée, barre, icônes, délai de 3 s).
  - **Non essayé** : le volume réseau de l'aperçu sur un gros fichier réel, Edge sans accélération matérielle, le refus réel de lecture avec son sous Edge, de gros fichiers, un serveur sans CORS, le toucher, un essai à deux écrans réels.
  - **Depuis la 1.12.42** : `tests/zone_video_liste.py` (titre-lien d'une vidéo seule et d'une liste, clic sur le titre), `tests/zones_unifiees.py` (écran avec portail : téléporte à moins de `actionRadius`, pas à la portée de lecture) et `tests/editeur_video_action.py` (fiche du viewer). Depuis la 1.12.43, `zone_video.py` et `zone_video_liste.py` cherchent ffmpeg dans le PATH, puis dans `tests/ffmpeg.chemin.txt` (`DEVELOPPEMENT.md`).

### 5.22 Une seule source sonore à la fois, bouton muet et touche N (1.12.21)

Avant la 1.12.21, la radio, la musique et le son d'un écran vidéo pouvaient parler en même temps. Les trois passent maintenant par **un seul arbitrage**, dans la page, et une fenêtre flottante qui charge une page (YouTube par exemple) leur laisse la parole.

- **Qui parle** : parmi la radio, la musique et les écrans à son qui jouent (à portée et, pour un écran, dans le champ de la caméra), la source la **plus proche en mètres** du visiteur ; à égalité, la radio, puis la musique, puis la vidéo. Hors promenade, la caméra remplace le visiteur (§ 5.21). Quand on tourne le dos à l'écran, il ne parle plus et la radio reprend.
  - **Un geste du visiteur** passe devant la distance : choisir un flux de la radio, passer à la piste suivante ou précédente de la musique, ou **cliquer sur un écran** (lecture ou pistes de sa barre) rend cette source prioritaire tant que sa zone reste à portée. Si sa case était décochée, elle est cochée. **Cette priorité s'efface quand un écran à son entre dans le champ** (on s'en approche, on se tourne vers lui) : il passe alors devant, comme au départ (1.12.25).
  - Les sources qui ne parlent pas sont **arrêtées**, mais leur ligne reste affichée avec « (une autre source parle) », ainsi que le choix du flux de la radio et les boutons ⏮ ⏭ de la musique : s'en servir leur rend la parole.
  - **Une source muette ne compte pas** (1.17.33) : une radio coupée par le DJ, ou une liste `"sync": "dj"` qu'il n'a pas lancée, laisse la parole aux autres. Choisir un flux d'une radio coupée dit pourquoi elle se tait ; pour un essai pour soi seul (`djDemo` sans serveur), la radio revient.
  - **Radio plus rapide à partir** (1.17.35) : sur une page lourde, le navigateur faisait passer les images avant le flux, et le son venait avec beaucoup de retard. Pendant la connexion, la page ralentit l'image un court instant.
  - **Les écrans vidéo continuent de jouer, muets** ; seul le son est arbitré (§ 5.21).
- **Cases** (Réglages et fenêtres État et Son) : « Radio des zones », « Musique des zones » et la nouvelle « **Vidéos des zones** » (cochées au départ). **Cocher l'une décoche les deux autres**, partout ; avec les trois cochées (départ), la règle ci-dessus s'applique ; avec une seule cochée, seule celle-là parle. La case « Sons » de Réglages et le volume de la fenêtre Son s'appliquent aux trois.
- **Fenêtre Son** : une ligne **« ♪ Vidéo : NOM (distance / portée) »** apparaît quand un écran à son joue et parle, avec sa case ; le titre de la fenêtre dit alors « Vidéo ».
- **Bouton muet et touche N** : un bouton haut-parleur barré (à gauche du volume, fenêtre Son ; fond noir quand le son est coupé) et la touche **N** coupent ou rétablissent d'un coup la radio, la musique et les sons des écrans. Les cases et le volume ne changent pas ; le muet dure jusqu'au prochain appui ou au rechargement de la page. Un message en bas de la page le confirme.
- **Fenêtre flottante** (option `frame` d'un lien, § 5.7.1) : tant qu'elle contient une page **YouTube**, la radio, la musique et les sons des écrans se taisent (leur ligne dit « son coupé : touche N ou fenêtre flottante »), car le son d'une vidéo YouTube de la fenêtre ne peut pas être coupé par la page ; ils reviennent à sa fermeture, ou dès que le visiteur fait un **geste sur une source** (cocher sa case, choisir un flux, passer une piste, cliquer sur un écran) : la page ne peut pas arrêter le lecteur YouTube, qui continue de jouer en même temps (au visiteur de le mettre en pause). **Une autre page ne change rien au son de la page** (1.12.22). **Exception (1.13.59)** : la fenêtre ouverte par l'**adresse du flux** de la fenêtre Son (voir § 5.19) joue ce flux : la radio de la page se tait tant qu'elle est ouverte, et un geste sur une source (choisir un flux, par exemple) la ferme, sinon le flux jouerait deux fois.
  - Non essayé : mettre en pause une vidéo YouTube de la fenêtre depuis la page (l'API de lecteur n'est pas utilisée).
- **Essayé** : `tests/arbitrage_son.py` (plus proche, priorité d'un geste, cases exclusives, ligne Vidéo, muet par touche et par bouton, fenêtre flottante) ; le gain de l'écran y est simulé (sa portée est testée par `zone_video.py`). **Non essayé** : deux écrans à son et une radio réels ensemble, un vrai YouTube, le toucher.

### 5.23 Modèle 3D posé à part (`model`, 1.12.39 et 1.12.40)

Une zone `model` pose un **fichier `.glb` à part** (un poste de radio, une statue, un meuble) dans la région, avec sa position, sa rotation et sa taille, sans toucher au modèle de la région.

- **Poser** : dans le viewer, type « Modèle 3D (fichier .glb posé à part) », puis clic à l'endroit voulu.
  - Champs : « Fichier du modèle (.glb) » (`model`), « Taille (1 = telle quelle) » (`scale`, de 0,01 à 100), « Inclinaison avant / arrière » (`pitch`) et « Inclinaison sur le côté » (`roll`) en degrés dans le viewer et en radians dans le fichier, comme `yaw`, et « Solide (on ne le traverse pas) » (`solid`).
  - `x`, `y`, `z` (ou `pos`) sont l'**origine du `.glb`**.
  - Le champ « Fichier du modèle » existe aussi dans les fiches lien, portail, commande, radio et musique : le modèle y porte l'action.
- **Le fichier** se cherche comme une image : relatif au dossier de la région, ou adresse complète. Introuvable ou illisible : rien n'est posé et la console écrit un avertissement (pas d'erreur). Page ouverte depuis le disque (`file://`) : le navigateur refuse la lecture, comme pour les listes de pistes.
  - **Dans le viewer (1.13.12)**, le modèle se lit dans le **dossier de la région** que tu choisis avec le bouton « Choisir le dossier de la région (aperçu du modèle) » de la fiche (Edge ou Chrome, comme pour les images) : le fichier du dossier passe avant celui qui serait à côté de `glb-viewer.html`, un sous-dossier est accepté, et le choix est retenu. Sans dossier choisi, le viewer cherche le modèle à côté de `glb-viewer.html` (viewer servi en http). Modèle introuvable : la zone est posée quand même et exportée correctement, seul le modèle n'apparaît pas dans le viewer.
- **Décor ou porteur d'une action** :
  - `model` seul est un **décor** : ni rayon, ni repère, ni nom (`radius`, `showName` et `cone` sont signalés comme ignorés).
  - Avec `link`, `portal`, `ha`, `radio` ou `music`, il **porte l'action** : cliquable comme un tableau, cône si `cone` est vrai, déclenchement en marchant (`trigger`). Exemple : un poste de radio posé sur une zone radio.
  - **Depuis la 1.12.40**, le modèle d'une radio ou d'une musique est cliquable : il ouvre ou ferme la fenêtre Son, seulement à portée, comme le cône. `link`, `portal` et `ha` déclenchés en marchant (`enter`) restent sans clic.
- **Solide** : avec `solid: true`, les triangles du modèle s'ajoutent à la grille de collision de la marche (sol et murs) et ses objets aux rayons de téléportation (double clic) et d'occlusion des clics. Sans `solid`, on traverse le modèle. Le marqueur d'atterrissage et la pose de zones du viewer ignorent le modèle.
- **Chargement à la demande** : un modèle se charge quand le visiteur (la caméra hors promenade) est à moins de `modelLazy` mètres de sa zone.

| Option | Config | Effet |
| --- | --- | --- |
| `--model-lazy M` | `modelLazy` | distance de chargement, de 0 à 500 m, **150 par défaut**. `0` : tous les modèles sont chargés au départ, sans plafond. Sinon **16 modèles au plus** en même temps (le plus loin est libéré) et 2 chargements à la fois. Dans le viewer, tout se charge ; le curseur « Distance de chargement des modèles de zone », section « Promenade (hauteur d'avatar) », règle seulement la valeur `modelLazy` du script et du zip exportés (1.13.29). `glb2html.py --update --model-lazy 60` l'applique à une page déjà publiée (§ 9.3) |

- **Mesure** (bac à sable, Chromium logiciel, serveur local : **estimation** pour un vrai réseau) : 30 modèles de 20 Ko, 0,8 Mo et 9 Mo, dont 8 proches. À la demande : 6 chargés en 1,8 s, 42 Mo de mémoire JavaScript. Avec `--model-lazy 0` : 30 chargés en 20 s, 110 à 130 Mo. La page est prête en 0,4 s dans les deux cas.
- **Essayé** : `tests/zone_model.py` (chargement, taille, plafond de 16, `pitch`, `roll`, position `pos`, modèle à 1 km non chargé, fichier absent, clic sur un modèle avec lien, clic sur le modèle d'une radio et d'une musique, `solid` qui arrête le visiteur et pas le modèle sans `solid`, `--model-lazy 0`, viewer).
  - **Non essayé** : un `.glb` de plusieurs Mo sur un vrai réseau, `solid` sur un vrai bâtiment, Edge, le toucher (clic sur un modèle).
- Référence des clés : `REFERENCE_JSON.md` § 11.4.

### 5.24 Diaporama sur un tableau (`image` avec `imageFolder`, 1.13.42)

Un tableau `image` peut **faire défiler les images d'un dossier**, au même rythme et dans le même ordre pour tous les visiteurs. C'est un tableau ordinaire (§ 5.11 : `w`, `h`, `link`, `radius`…) dont l'image est remplacée par un dossier.

- **Écrire la zone** (dans `zones.json`, format de fichier ; le viewer n'a pas encore de champs pour cela, mais il garde ces clés quand il enregistre) :

```json
{ "id": "diapo", "image": "", "imageFolder": "1", "x": 0, "y": 3, "z": -4.98, "w": 3, "every": 8, "fade": 1, "shuffle": false }
```

  `"image": ""` est nécessaire (sans la clé `image`, la zone n'a rien à montrer et est ignorée). `imageFolder` est un sous-dossier de la région, cherché dans `medias/` puis à côté du `.glb`, comme les dossiers de musique et de vidéos (§ 5.20, § 5.21).
- **Liste des images** : la clé `tracks` (noms de fichiers, 500 au plus) si elle est écrite, sinon le fichier `DOSSIER/diaporama.json` (`{ "tracks": [ "1-a.jpg", "2-b.png" ] }` ou un simple tableau de noms). Un site hébergé ne peut pas lister un dossier : la liste est un fichier. Pour le faire : `python glb2html.py --image-list "CHEMIN\DOSSIER"` (avec `--dry-run` : montre sans écrire) range les images du dossier (jpg, jpeg, png, webp, gif, avif ; pas les sous-dossiers) par ordre alphabétique, les nombres comparés comme des nombres (`2-a` avant `10-b`). À refaire quand on ajoute ou retire une image.
- **Réglages** : `every` = durée d'une image en secondes (8 par défaut ; de 1 à 3600) ; `fade` = durée du fondu enchaîné en fin d'image, en secondes (1 par défaut ; de 0 à 30, jamais plus que `every` ; 0 = changement net) ; `shuffle` à `true` = ordre mélangé (`false` par défaut : l'ordre de la liste). Ces clés ne sont écrites dans la zone que si elles diffèrent de ces valeurs.
- **Même image pour tous** : la page calcule l'image affichée avec l'horloge UTC de l'ordinateur du visiteur : numéro = partie entière de (heure ÷ `every`), modulo le nombre d'images. Aucun serveur, aucune position, aucun échange : deux visiteurs, où qu'ils soient dans la région, voient la même image au même instant, et un visiteur qui arrive en cours de route tombe sur l'image en cours. **Limite** : l'écart entre deux horloges se retrouve tel quel dans l'affichage (une horloge réglée avec 3 s d'avance montre l'image suivante 3 s plus tôt) ; avec un réglage automatique de l'heure, l'écart est de l'ordre de la seconde. `shuffle` donne le même ordre à tous : il dépend seulement de l'`id` de la zone et du nombre d'images (changer l'un des deux change l'ordre).
- **Chargement** : seules l'image en cours et la suivante sont chargées (les autres sont libérées de la mémoire) ; un tableau hors du champ de la caméra ne fait rien et se remet à l'heure dès qu'on le regarde. L'image en cours s'affiche dès qu'elle est lue ; en attendant, le tableau reste invisible. Une image absente est sautée (le tableau garde la précédente).
- **Formes** : chaque image garde son rapport (avec `h` = 0 la hauteur suit l'image en cours, la largeur `w` reste fixe). Les PNG transparents sont traités comme au § 5.11 ; pendant le fondu, l'image suivante apparaît par-dessus l'image en cours (avec un PNG transparent, l'une se voit à travers l'autre). Avec le réglage « mouvement réduit » du système, il n'y a pas de fondu.
- **Légende** : le texte après le premier `-` du nom de fichier de l'image en cours (`1-Soleil_couchant.jpg` donne « Soleil couchant »). Pas de fichier texte `NOM.txt` en diaporama.
- **Limites** : les GIF y sont montrés fixes (première image) ; pas de lien propre à chaque image (le `link` du tableau vaut pour tout le diaporama) ; pas d'aperçu depuis le dossier choisi dans l'éditeur (la liste est lue sur le site) ; la liste `diaporama.json` ne se met pas à jour toute seule.
- **Diagnostic** : « Copier le diagnostic » (§ 7.53) donne la zone, le fichier en cours et la légende.
- **Essayé** : `tests/image_diaporama.py` (six images unies, horloge pilotée : l'image de chacun des six créneaux et le retour à la première chez deux visiteurs placés différemment ; fondu à mi-parcours ; ordre mélangé identique chez les deux ; deux images seulement demandées au départ ; légende ; `--image-list`), `zones_unifiees.py` et `zone_video_liste.py` (clés identiques en Python et en JavaScript).
- **Non essayé** : un vrai réseau, Edge, des horloges réellement décalées, plusieurs diaporamas à la fois à grande distance, des images de plusieurs Mo.

### 5.25 Projecteur : une lumière dirigée vers un point (`light`, 1.15.8 à 1.15.13)

Une zone `light` pose un **projecteur** dans la région : une lumière en cône, qui part de la position de la zone (`x`, `y`, `z`, ou `pos`) et éclaire ce qu'elle vise.

- **Ce qu'il fait** : un projecteur seul, sans action (une zone `light` avec un lien, un portail, une commande, une radio ou une musique est refusée). Pas de rayon, pas de nom affiché, pas de cône de portail.
- **Réglages** (clés de la zone, `REFERENCE_JSON.md` § 11.4) :
  - `color` : couleur de la lumière, `#rrggbb` (blanc par défaut) ;
  - `intensity` : de 0,05 à 20, **1** par défaut ; 1 est faible, 3 est net ;
  - `range` : portée en mètres **depuis le projecteur**, de 1 à 200, 20 par défaut. Au-delà, plus rien n'est éclairé : si le point visé est plus loin que la portée, il reste dans le noir. Ce n'est pas une distance au visiteur ;
  - `angle` : demi-angle du faisceau en degrés, de 5 à 89, 35 par défaut ;
  - `aim` : point visé fixe `[x, y, z]` ; sans lui, le projecteur vise 1 m sous lui.
- **Éclairage de base : `--ambient`** (clé `ambient`, de 0 à 1, **1** par défaut = comme avant). Moins de 1 rend toute la région plus sombre, ce qui fait ressortir les projecteurs : sans cela, un projecteur ne se voit presque pas en plein jour. Exemple : `"ambient": 0.3` dans `NOM.config.json`, ou `--ambient 0.3`.
- **Huit projecteurs** s'allument à la fois (1.17.27 ; quatre avant) : les huit plus proches du visiteur (de la caméra hors promenade). La clé `maxSpots` de `NOM.config.json` (mode « Zones », **Lumières…**, § 7.77) fixe le nombre de départ de la région (`"maxSpots": 12`, 16 au plus) ; le visiteur le change dans **Réglages**, **Projecteurs ensemble**. Le rendu léger le ramène à 4. Une petite carte graphique peut en accepter moins. Une région qui a moins de projecteurs n'en crée pas plus. Une région qui a plus de projecteurs allumés que le nombre choisi le dit au DJ, dans sa fenêtre. Les autres sont éteints et se rallument quand on s'approche. Le jeu de lumières est fixe : changer le nombre de lumières obligerait le navigateur à recompiler toutes les matières, ce qui fige l'image.
- **Faisceaux visibles** (1.17.30) : le faisceau de chaque projecteur se voit dans l'air, comme avec de la fumée. Il a sa couleur, suit sa **force** et son balayage, et s'arrête un peu après le point visé (à la portée, sans point visé). Il ressort la nuit ou avec un `--ambient` bas ; en plein jour, il n'en reste presque rien. Le curseur **Faisceaux des projecteurs** de **Réglages** dose l'effet, de 0 (aucun) à 200 % ; la clé `beams` de `NOM.config.json` donne la valeur de départ de la région (de 0 à 2, 1 par défaut) : mode « Zones », **Lumières…** (§ 7.77). Un seul projecteur : sa clé `beam`, de 0 à 2, **Faisceau visible** dans ses **Réglages**. Le rendu léger les coupe. Depuis la 1.17.31, le faisceau part de la face du projecteur, qui brille de sa couleur quand il est allumé, et un mur l'arrête. Essayé : `tests/faisceaux.py`.
- **Murs** (1.17.31) : un mur, un plancher ou un toit arrête la lumière du projecteur et son faisceau, comme pour les lampes de l'OAR (§ 5.26) ; un meuble, un feuillage ou une vitre les laisse passer. Même case dans **Réglages**, **« Murs qui arrêtent la lumière des lampes et des projecteurs »**. Un projecteur posé **dans** un mur ou derrière lui n'éclaire donc plus la pièce : l'avancer. Essayé : `tests/faisceaux_murs.py`.
- **Halo** (1.17.32) : un projecteur qui vise la caméra l'éblouit d'un halo de sa couleur. Il suit sa force et le réglage des faisceaux, faiblit quand on sort du faisceau, et un mur l'arrête.
- **Balayage** (`sweep`, `speed`, `loop`) : la source reste fixe et le **point visé se déplace** :
  - `sweep` : 2 à 64 points `[x, y, z]` (les points invalides et ceux au-delà de 64 sont ignorés ; moins de 2 points valides : pas de balayage). Avec un balayage, `aim` n'est plus utilisé ;
  - `speed` : vitesse du point visé en mètres par seconde, de 0,05 à 50, 2 par défaut ;
  - `loop` : `"pingpong"` (par défaut) : aller-retour ; `"cycle"` : du dernier point on revient au premier ;
  - **même balayage pour tous** : la position est calculée avec l'horloge du serveur de présence quand la page y est connectée (deux visiteurs voient alors le même point visé au même instant), sinon avec l'horloge `Date.now()` de l'ordinateur du visiteur (à l'écart près de leurs horloges) ;
  - **coût** : le point visé est mis à jour 30 fois par seconde au plus, et seulement pour les projecteurs allumés et les corps visibles à moins de `zoneInfoDist` mètres. Un balayage lointain ou éteint ne force pas l'affichage en continu.
- **Corps du projecteur** : un petit cylindre gris foncé (contour clair) à l'origine de la lumière, face avant tournée vers le point visé ; il suit le point visé pendant un balayage. Sa taille suit l'intensité : la surface de la face avant est proportionnelle à l'intensité (rayon 0,08 m × racine de l'intensité, au moins 0,04 m). Il ne reprend pas la couleur de la lumière. La case **« Corps des projecteurs »** de **Réglages** (cochée par défaut, retenue par le navigateur) l'affiche ou le masque ; elle n'existe que si la région a des projecteurs (vérifié à l'ouverture de Réglages). La touche T ne le concerne pas. Dans l'éditeur de zones, il est toujours affiché.
- **Rendu léger** : les projecteurs alourdissent chaque image ; ils sont donc **éteints par défaut en rendu léger**. La case **« Lumières »** du cartouche Qualité (« Projecteurs » avant la 1.15.101 ; cochée hors rendu léger, décochée en rendu léger) les allume ou les éteint dans les deux cas, avec les lumières de l'OAR (§ 5.26) ; elle n'existe que si la région a des projecteurs, des lumières d'OAR ou des objets fullbright. Cocher ou décocher « Rendu léger » remet la case à la valeur du mode choisi. Le choix est retenu par le navigateur (§ 7.45).
- **Groupe** (`group`, 1.15.70) : des projecteurs qui portent la même clé `group` (minuscules, chiffres, `-` et `_`, 40 caractères au plus) forment un groupe, que le DJ allume ou éteint **d'un seul clic** (fenêtre DJ, § 5.20) et que la régie et les scènes du DJ nomment `@GROUPE`. Un ordre de groupe vise 64 projecteurs au plus ; un groupe qui dépasserait 64 projecteurs éteints dans le salon est refusé en entier. Il faut un serveur de présence en 1.15.70 ou plus : un serveur plus ancien ignore l'ordre de groupe sans rien dire. Dans le viewer : champ « Groupe » de la fiche du projecteur. Essayé : `tests/projecteurs_groupe.py`, `tests/zone_light.py`.
- **Réglages en direct** (1.17.23), par le créateur ou le DJ désigné, avec le bouton **Régler** de la fenêtre DJ (§ 5.20) :
  - la couleur et la force données remplacent celles de la zone ; le reste (place, portée, angle) ne change pas ;
  - **balayage** : un projecteur qui a un trajet (`sweep`) le suit ; un projecteur sans trajet tourne en cercle autour du point visé (rayon : un tiers de la distance, de 0,5 à 6 m). Arrêté, il reste où il est. Changer la vitesse ne le fait pas sauter ;
  - un point sur le bouton (**Régler ●**) signale un projecteur changé ; **Réglages du créateur** lui rend les valeurs de la zone ;
  - rien n'est écrit dans les fichiers, et tout est oublié quand le dernier visiteur part ou quand le serveur de présence redémarre ;
  - il faut un serveur de présence en 1.17.23 ou plus. Avec un serveur plus ancien, ou sans serveur, seul le créateur voit ses changements ; un message le dit dans le premier cas ;
  - essayé : `tests/projecteurs_direct.py`.
- **Poser dans le viewer** : type de zone **« Projecteur (lumière dirigée vers un point) »**, puis :
  - touche **P** en promenade : le projecteur se place 4 m au-dessus de toi et vise le sol 3 m devant toi ;
  - ou clic dans la scène (après le bouton d'ajout de zone) : 4 m au-dessus du point touché, qui devient le point visé ;
  - la fiche règle la couleur, l'intensité (3 au départ), la portée, le demi-angle et le point visé ; « Viser le dernier point touché » vise le dernier point cliqué ;
  - **balayage** : une zone de texte « Balayage » (un point `[x, y, z]` par ligne, avec ou sans crochets), « Ajouter le dernier point touché » (si le projecteur n'a pas encore de balayage, son point visé actuel devient le premier point), « Effacer le balayage », la vitesse et la fin du trajet ; les champs du point visé fixe disparaissent tant qu'il y a un balayage ;
  - pas de champ d'orientation : un projecteur se dirige par son point visé.
- **Ce que montre l'éditeur** : un **cône filaire jaune de la longueur de la portée** (au-delà du cône, rien n'est éclairé), une ligne et un losange au point visé et, avec un balayage, le trajet (ligne jaune, refermée en boucle, losange à chaque point). L'éditeur ne bouge pas : le cône vise le premier point.
- **Limites** : lumières physiques simples (pas d'ombres portées) ; les scripts d'un OAR ne sont pas repris ; ses lumières sont lues à part, dans `NOM.lights.json` (§ 5.26).
- **Essayé** : `tests/zone_light.py` (miroir Python / JavaScript des clés et des bornes, quatre projecteurs au plus et les plus proches, ambiante, rendu léger et case Lumières, corps (taille, orientation, case de Réglages), balayage (instants donnés en aller-retour et en boucle, mouvement dans la page), pose et fiche du viewer).
  - **Non essayé** : Edge, Windows, une vraie carte graphique, le coût en images par seconde sur un petit portable, des horloges réellement décalées.
### 5.26 Lumières de l'OAR dans la page (`NOM.lights.json`, 1.15.85 à 1.15.294)

Les prims qui éclairent dans OpenSim (lumière ponctuelle, projecteur) sont relevées par `oar2glb.py` dans `NOM.lights.json` (§ 3.4, format : `REFERENCE_JSON.md` § 11.13). La page avec coquille commune lit ce fichier à côté du GLB et allume ces lumières ; rien n'est à poser dans le viewer.

- **Combien (1.15.245, 1.15.268)** : **dix** par défaut (quatre avant la 1.15.268) ; la clé `oarMaxLights` de `NOM.config.json`, écrite à la main (comme `Creator`), la fixe : `"oarMaxLights": 6` allume six lumières en même temps. Depuis la 1.15.294, le maximum n'est plus 20 : il dépend de la carte graphique du visiteur (20 au moins, 200 au plus). Le visiteur la change avec le curseur **« Allumées ensemble »** de Réglages, zone Scripts et objets OpenSim, retenu par son navigateur ; **« Valeurs d'origine »** revient au nombre de la région. Chaque lumière alourdit le dessin : le rendu léger les éteint toutes, et un navigateur sans accélération matérielle en souffre plus. Test : `tests/lumieres_max.py`.
- **Lesquelles** : les **dix plus proches** (ou le nombre choisi) du visiteur (de la caméra hors promenade), recalculées quatre fois par seconde ; elles s'ajoutent aux projecteurs des zones `light` (huit par défaut). Le jeu de lumières est fixe, pour la même raison qu'au § 5.25.
- **Comment** : couleur, portée (`radius`) et atténuation (`falloff`) d'OpenSim ; l'intensité est celle d'OpenSim, ramenée pour qu'une lampe à 3 m du sol (un lampadaire) éclaire le sol comme les projecteurs (estimation, à juger à l'œil). Un projecteur d'OpenSim devient une lumière ponctuelle.
- **Portée (1.15.294)** : le curseur **« Portée »** de Réglages, de × 1 à × 5, multiplie la distance éclairée autour de chaque lampe ; valeur de départ : clé `oarRange` de `NOM.config.json`, à écrire à la main (`"oarRange": 2`). Il n'allume pas de lampes plus lointaines : c'est « Allumées ensemble » qui le fait. Des halos qui se recouvrent s'ajoutent : baisser alors « Lumières OpenSim ».
- **Dosage** (1.15.99) : le curseur **« Lumières OpenSim »** de Réglages, de 0 à 300 % par pas de 10 (100 % : l'intensité de l'OAR), multiplie l'intensité de ces lumières chez le visiteur ; 0 % les éteint. Il ne touche ni l'éclat des objets ni les projecteurs. Le choix est retenu par le navigateur avec les autres réglages de la région, et **« Valeurs d'origine »** le remet à la force de départ. La ligne n'apparaît que si la région a des lumières d'OAR.
- **Force de départ** (1.15.104) : le créateur la choisit avec `--oar-light K` (clé `oarLight` de `NOM.config.json`, de 0 à 3, **0.2** par défaut depuis la 1.16.42 ; 1 = l'intensité de l'OAR ; un `1` écrit par une version plus ancienne vaut 0.2, car c'était l'ancien défaut ; ligne « Lumières OpenSim : force de départ » du viewer, section « Promenade (hauteur d'avatar) » ; gardée par `--update`). Le curseur part alors de K × 100 % : `--oar-light 0.5` donne 50 %, `--oar-light 2` donne 200 %. Le choix qu'un visiteur a fait dans Réglages, retenu par son navigateur, reste prioritaire.
- **L'objet brille** (1.15.88) : la prim qui porte une lumière allumée brille, comme le fullbright ou le glow qu'un script d'OpenSim allume avec elle. Une face blanche sans texture prend la couleur de la lumière ; une face texturée ou colorée garde sa texture ou sa couleur (1.15.267 : un lampadaire noir reste noir) ; une face transparente (globe de verre) prend la couleur de la lumière, et un objet lumineux de 60 cm au plus (ampoule) brille 2,5 fois plus que sa texture (1.15.268 : choix d'affichage, plus lumineux qu'OpenSim). Ce sont les faces données par la clé `faces` du fichier ; un fichier plus ancien, sans cette clé, fait briller la seule face tournée vers le bas (dessous d'une tête de lampadaire), ou l'objet entier s'il n'a qu'une face. La prim est retrouvée par son nom et sa position, à 1 cm près.
- **Flammes** (1.15.235) : une lumière dont l'objet joue une animation de texture par vignettes (feu de camp, bougie, foyer), sur la même prim ou une prim liée à 1,5 m au plus, reçoit la clé `flicker` ; la page la fait **vaciller** (intensité entre environ 0,8 et 1,2 fois, un peu plus rouge quand elle baisse), et l'objet avec elle, seulement quand le visiteur est à moins de deux fois sa portée. Pour une région déjà convertie : `oar2glb.py --lights-only` (quelques secondes, le GLB n'est pas touché).
- **Ce qui n'éclaire pas** : une prim seulement en fullbright, sans lumière dans l'OAR, n'éclaire rien ni dans OpenSim ni dans la page. Elle **brille** quand même (1.15.100) : ses faces fullbright (clé `bright` du fichier) sont dessinées sans éclairage, avec leur couleur et leur texture, de jour comme de nuit (la boule d'un lampadaire reste claire dans la nuit). Elle est retrouvée comme l'objet d'une lumière (nom et position) ; 4096 objets au plus. Des vitres en fullbright dans l'OAR brillent aussi : c'est le rendu d'OpenSim. Une lumière éteinte par un interrupteur quand l'OAR a été fait est absente ; une lampe commandée par le soleil est reconnue (point suivant).
- **Lampes de nuit** (1.15.271) : une lampe qu'un script d'OpenSim allume et éteint selon le soleil (`llGetSunDirection` ou l'heure du soleil, avec `PRIM_POINT_LIGHT`) porte la clé `night`. La page l'allume **quand il fait nuit** (case Nuit, ou nuit imposée, § 5.27) et l'éteint le jour, avec les couleurs écrites dans son script ; les points lumineux de la vue d'ensemble suivent. Les autres lumières ne changent pas. Pour une région déjà convertie : `oar2glb.py --lights-only` (le GLB n'est pas touché). Test : `tests/lampes_nuit.py`.
- **Lampes au clic** (1.16.16) : si le script de l'OAR allume et éteint la lampe quand on la touche, un clic (à 15 m au plus) fait de même dans la page, pour tous les visiteurs, avec un court message. L'état revient à celui de l'OAR quand le salon se vide. **Interrupteur dans un autre objet** (1.16.40) : si son script donne l'ordre par un canal (`llRegionSay`, `llSay`…), un clic sur l'interrupteur allume ou éteint toutes les lampes qui l'écoutent, où qu'elles soient dans la région ; les groupes du script sont respectés, son menu (appui long) est laissé. La partie d'une lampe rendue transparente quand elle est éteinte manque si elle l'était dans la sauvegarde : la lumière s'allume, pas cette forme. Pas repris : lampe ou feu dont le clic n'ouvre qu'un menu. Régions déjà converties : `oars2site.py --lights-only`.
- **Région en tuiles** (1.15.105) : les lumières y sont, et les objets y brillent aussi (objet qui porte une lumière, objets fullbright) : un objet est retrouvé dès que sa tuile est chargée et oublié quand elle est déchargée ; la case « Lumières » et `@os` valent aussi pour les tuiles chargées ensuite. La vue d'ensemble (tuiles lointaines, réglage « Vue globale : vue d'ensemble seule », § 7.46) ne contient pas les objets de moins de 3 m : à leur place, un **point lumineux** de taille fixe à l'écran marque chaque lumière (de sa couleur) et chaque objet fullbright (en blanc) tant que sa tuile détaillée n'est pas chargée (1.15.107) ; il suit la case « Lumières » et `@os`. Sur un ciel clair de jour, ces points paraissent blancs.
- **Interrupteur** : la case **« Lumières »** du cartouche Qualité (« Projecteurs » avant la 1.15.101) les allume ou les éteint avec les projecteurs (§ 5.25) ; décochée, elle rend aussi aux objets fullbright leur matière d'origine, éclairée par la scène (1.15.101). Elle apparaît aussi pour une région qui n'a que des objets fullbright. Avec un serveur de présence, le créateur et le DJ éteignent ou rallument le tout pour tous, objets fullbright compris, d'un seul bouton (« Lumières OpenSim », fenêtre DJ, § 5.20), par la régie ou par une scène (`light @os on|off`).
- **Retoucher** : le fichier peut se modifier à la main (couleur, intensité, portée, retirer une lumière) ; une nouvelle conversion ou `oar2glb.py --lights-only` l'écrase.
- **Régler une lampe depuis la page** (1.16.88) : en promenade, clic long sur la lampe, puis **Régler la lumière**. La fenêtre donne **Allumer / Éteindre**, la couleur (huit teintes nommées, une palette ou un code comme `#ff9a3c`), la force (5 à 300 %, 100 % étant le maximum d'OpenSim) et la portée (0,5 à 60 m) ; tout se voit aussitôt, et **Réglages d'origine** revient à l'OAR. Si l'objet contient plusieurs lampes, les flèches passent de l'une à l'autre ; un losange montre 4 secondes celle qu'on règle. Pour une lampe invisible ou hors d'atteinte : cartouche Affichage, genre « Lampes », puis clic long sur son repère. **Qui** : tout visiteur, sauf avec `--no-edit-objects`, où il faut être créateur ou DJ. **Partage** : les autres le voient, les arrivants aussi, avec un `presence_server.py` 1.16.88 ; le réglage d'un visiteur ou du DJ disparaît quand la région se vide, celui du créateur est gardé (case Garder, § 7.74). Une lampe au clic ou un feu s'allume par son propre interrupteur : cet état-là n'est ni gardé ni exporté. Lampes de l'OAR seulement. **Garder pour de bon** : bouton **Exporter les lumières** (§ 7.73). **Essayé** : `tests/lampe_reglage.py`.
- **Faire éclairer un objet** (1.16.89) : en promenade, clic long sur un objet qui n'éclaire pas (de l'OAR ou importé, sauf le terrain), puis **Faire éclairer**. Une lampe blanc chaud, 100 %, 8 m, apparaît en son centre, et la même fenêtre s'ouvre, avec un réglage de plus : la **hauteur** au-dessus du bas de l'objet. **Ne plus faire éclairer** la retire. La lampe suit l'objet déplacé ou conduit, et s'éteint avec lui s'il est effacé. L'objet éclaire autour de lui ; ses propres faces ne brillent pas. Mêmes droits, même partage et même garde que le réglage d'une lampe, avec un `presence_server.py` 1.16.89 ; ces lampes comptent parmi celles allumées ensemble. Exports d'objet, de tuile et de région : `extras.lumiere` dans le GLB (rien dans `NOM.lights.json`). **Essayé** : `tests/objet_eclaire.py`.
- **Murs** (1.15.278, 1.15.279) : les murs, les planchers et les toits arrêtent ces lumières ; une cheminée n'éclaire plus l'herbe derrière la maison. Les vitres, les feuillages, les meubles et les petits objets les laissent passer, ainsi que l'objet qui contient la lampe (abat-jour, lanterne), les portières de voiture et un objet conduit ou en main (1.16.55). Un mur à texture transparente laisse passer la lumière. Case **« Murs qui arrêtent la lumière des lampes et des projecteurs »** de Réglages, cochée par défaut, décochée en rendu léger. Les projecteurs des zones `light` (§ 5.25) traversent toujours les murs. Test : `tests/lumieres_murs.py`.
- **Page autonome** (un seul `.html`) : les lumières y sont depuis la 1.15.275 (§ 6.18).
- **Essayé** : `tests/lumieres_page.py` (quatre plus proches, recentrage et rotation du modèle, couleur, intensité, atténuation, faces qui brillent, interrupteur commun, fenêtre DJ, scènes, régie, force de départ `--oar-light`) ; `tests/lumieres_tuiles.py` (région de deux tuiles, rotation de 90°, éclat et fullbright, case Lumières, tuile déchargée puis rechargée, points de la vue d'ensemble avec la case Lumières et `@os`). **Non essayé** : Edge, Windows, une vraie carte graphique, une vraie région de la boutique en tuiles.

### 5.27 Nuit (1.15.87)

- **Pour le visiteur** : la case **« Nuit (région vue de nuit) »** de Réglages. L'éclairage de base tombe à 15 % de sa valeur (`ambient`, § 5.25), le ciel et le brouillard deviennent bleu nuit ; les projecteurs et les lumières de l'OAR ressortent. Le choix est retenu par le navigateur, région par région.
- **Pour le créateur** : `--night` (clé `night` de `NOM.config.json`, ligne « Nuit par défaut » du viewer) ouvre la région de nuit ; chaque visiteur peut encore décocher la case.
- **Nuit ou jour imposé à tous** (avec un serveur de présence) : le créateur ou le DJ clique **Mettre la nuit** ou **Mettre le jour** (fenêtre DJ, § 5.20), ou envoie `night on` ou `day on` (1.17.34) par la régie ou une scène. Chez chaque visiteur, la case Nuit montre ce qu'il voit, grisée, avec un message ; **Libre** (`night off` ou `day off`) rend à chacun son propre réglage. Comme pour les projecteurs éteints, le salon oublie cet ordre quand le dernier visiteur part. Une page d'avant la 1.17.34 ignore le jour imposé. Essayé : `tests/fenetres_jour.py`.
- **Essayé** : `tests/nuit.py` (case, mémoire du navigateur, `--night`, nuit imposée et rendue, page sans serveur de présence, page autonome). **Non essayé** : Edge, Windows.

### 5.28 Portes et tiroirs de l'OAR (`NOM.doors.json`, 1.15.272 à 1.15.275)

Les portes et les tiroirs qu'un script ouvre dans OpenSim s'ouvrent aussi dans la page, en promenade. Rien n'est à poser dans le viewer : `oar2glb.py` écrit `NOM.doors.json` (§ 3.4), la page le lit à côté du GLB.

- **Clic simple** sur une porte : elle s'ouvre ou se ferme. **Clic long** (une demi-seconde) : la bulle habituelle de l'objet (Prendre, Effacer…, § 7.70). Le double-clic et les touches **U** et **J** ne changent pas.
- **Sans clic** : selon le script d'origine, la porte s'ouvre aussi quand on la touche, quand on s'en approche ou quand on traverse une zone invisible, et se referme seule après le délai prévu.
- **Solide** : fermée ou ouverte, une porte arrête l'avatar là où on la voit, même si son nom contient « door » ou « porte » (noms que la promenade laisse d'habitude traverser, `--walk-ignore`). Pendant le mouvement, on la traverse. Une porte sans script d'ouverture reconnu reste traversable comme avant.
- **Pour tous** : une porte ouverte est vue des autres visiteurs du salon et des arrivants, même avec `--no-edit-objects`. Il faut un `presence_server.py` 1.15.272 ou plus récent ; avec un plus ancien, ou sans serveur, chacun ne voit que ses propres ouvertures.
- **Bruit** (1.16.6) : une porte dont le script joue un son l'ouvre et la ferme avec ce son, au volume du script, jusqu'à 20 m et plus faible de loin ; les autres visiteurs l'entendent aussi. Quand le script cite un son absent de l'OAR (fréquent avec les objets gratuits), la page joue un bruit de porte ordinaire (1.16.7 : de vrais enregistrements). Depuis la 1.16.20, elle n'emprunte plus jamais le son d'un autre objet. Une porte au script muet reste silencieuse. Le volume est celui des **sons d'ambiance** (Réglages) ; décochés, les portes se taisent. Les sons sont dans `NOM.doors.json` : pour une région convertie avant la 1.16.6, refaire les portes seules (`CONVERTIR_OARS.md` § 11).
- **Réglages** : case **« Portes qui s'ouvrent »** de la zone « Scripts et objets OpenSim » (§ 7.45). Décochée, les portes se ferment, ne s'ouvrent plus et se traversent comme avant.
- **Exports** (§ 7.73) : la porte est écrite fermée.
- **Dans le GLB** (1.16.8) : la conversion écrit aussi les portes, leur déclencheur et leurs sons dans le GLB, et le découpage en tuiles les garde. Une porte déplacée puis exportée s'ouvre donc à sa nouvelle place, et le GLB se suffit à lui-même. Pour une région convertie avant, `NOM.doors.json` reste lu, et **Exporter région** ou **Exporter tuile** met ses portes dans le GLB. Quand une porte est aux deux endroits, celle du GLB l'emporte. Exception (1.16.20) : un `NOM.doors.json` refait par `--doors-only` avec la 1.16.20 ou une version plus récente corrige le bruit des portes du GLB, et leur mouvement si elles n'ont pas été déplacées.
- **Région en tuiles** et **page autonome** (1.15.275, § 6.18) : les portes y marchent aussi.
- **Restent immobiles** : portes qui s'ouvrent par changement de taille, de forme ou de transparence, scripts à liste d'accès ou à menu. Le créateur peut rendre ouvrable une porte sans script (1.16.5, § 7.72).
- **Essayé** : `tests/portes_oar.py` (interprète des scripts, clic, clic long, contact, approche, fermeture seule, deux visiteurs et un arrivant, tuiles) ; par Klaatou le 22/12/2026 : des portes de maisons et de frigos. **Non essayé** : l'écran tactile.

### 5.29 Panneaux de téléportation de l'OAR (`NOM.teleports.json`, 1.16.25)

Les téléporteurs qui restent dans la région marchent dans la page, en promenade. Rien n'est à poser dans le viewer : `oar2glb.py` lit les scripts et écrit `NOM.teleports.json` (`REFERENCE_JSON.md` § 11.18).

- **Clic simple** sur le panneau, à 15 m au plus : l'avatar est emmené. Un panneau à plusieurs boutons a une destination par bouton.
- **Fenêtre Arrivées** (touche **L**, § 7.24) : sous vos arrivées, le groupe **Panneaux de la région** donne une ligne par destination, même celles des tuiles pas encore chargées.
- **Nom** : le texte flottant du panneau, sinon le mot que le script met à la place de « S'asseoir », sinon le nom de l'objet. Un bouton qui ne porte qu'un numéro prend le nom de son panneau : « Alpha Centauri n° 7 » (1.16.26). Un nom dessiné dans une image n'est pas lu. Sans nom utile : « Panneau » et la position. Pour choisir un nom, écrire la clé `n` dans le fichier, ou poser une arrivée au même endroit : elle remplace la ligne.
- **Passages** où l'on entre au lieu de cliquer (jeux) : cliquables, pas dans la liste.
- **Laissés** : vers une autre région ou une autre grille (le journal en donne le nombre), et les panneaux à menu. Depuis la 1.16.26, aussi les destinations en 0, 0, 0 ou dans le vide (ni sol ni plancher dessous, à 12 m au plus : 1.16.27), et les places assises lointaines qui ne sont pas des téléporteurs (siège mal réglé, reste d'un ancien réglage sur un panneau à menu). Dans la page, une arrivée sans rien dessous à 40 m affiche un message et n'emmène pas ; depuis la 1.16.28, sa ligne disparaît de la liste dès l'entrée en promenade (région en tuiles : quand sa tuile est chargée).
- **Régions déjà converties** : `oars2site.py ... --teleports-only`, sans reconvertir.

### 5.30 Véhicules de l'OAR (`NOM.vehicles.json`, 1.16.30)

Un objet qui porte un script de véhicule se conduit avec **J** comme dans OpenSim. Rien n'est à poser dans le viewer : `oar2glb.py` joue le script à blanc et écrit `NOM.vehicles.json` (`REFERENCE_JSON.md` § 11.19).

- **Monter** : **J**, ou **Conduire** dans la bulle (§ 7.70). Le véhicule part vers l'avant prévu par le script ; un message donne le rapport et la vitesse.
- **Rapports** : **Maj + flèche droite** (supérieur) et **Maj + flèche gauche** (inférieur), ou **Maj + D** et **Maj + Q**. Au doigt : les deux boutons du pavé qui servent d'habitude au pas de côté. Départ sur le premier rapport d'au moins 8 m/s.
- **Bloqué** (1.16.35) : contre un mur, au bord de la région ou à la rive pour un bateau, le rapport revient à 1, avec le message. Frotter un mur en roulant ne change pas le rapport.
- **Place du conducteur** : l'assise du véhicule, d'après l'animation de conduite rangée dans l'OAR (1.16.31). Sans animation lisible : la place écrite dans le script.
- **Bruits du moteur** : ceux du script, au volume des sons d'ambiance. Les autres visiteurs les entendent aussi, jusqu'à 60 m, de plus en plus faibles avec la distance et du bon côté ; les 4 véhicules les plus proches au plus (1.16.31). Un visiteur qui arrive n'entend un véhicule déjà conduit qu'à son prochain mouvement.
- **Bateau** : il reste sur l'eau et la rive l'arrête. **J** à flot : l'avatar reste à bord.
- **Sous-marin** (1.16.33) : tout objet dont le nom contient « submarine » ou « sous-marin », avec ou sans script. Dans l'eau, **Page Bas** (ou **C**) plonge, **Page Haut** (ou **Espace**) remonte et s'arrête à la surface : 2,5 m/s, deux fois plus vite avec **Maj**. Il garde sa profondeur, se pose sur le fond et y reste. Il plonge aussi dans une page sans vol.
- **Lac posé en objet** (1.16.34) : une partie nommée « water », « lake », « pond », « river », « sea », « ocean », « eau », « lac », « étang », « rivière » ou « mer », transparente, à plat et d'au moins 3 m de côté compte comme de l'eau. L'avatar y coule, les bateaux y flottent, les sous-marins y plongent. Les autres parties du même objet (la berge) restent solides. **Rendre solide** sur l'objet permet de marcher de nouveau dessus.
- **Engin volant** : **Page Haut** décolle tout de suite. Avec `--no-fly`, il roule.
- **Script non compris** : le véhicule se conduit aux vitesses de la page, **Maj** comprise.
- **Exporter puis importer** (1.16.32) : un véhicule exporté seul (**Exporter**, § 7.73) emporte ses vitesses, son siège, son avant et ses bruits. Importé dans une autre région, il se conduit pareil, pour tous les visiteurs. **Exporter région** et **Exporter tuile** ne les écrivent pas, sauf la vitesse, l'avant, la place et le genre d'un véhicule importé ou réglé par le créateur (1.16.49) ; un GLB exporté avant la 1.16.32 ne les a pas.
- **Fumée et phares** (1.16.52) : les particules et les lampes d'un objet le suivent quand il est conduit, déplacé ou animé, et s'éteignent quand il est effacé. L'objet exporté seul emporte ses particules ; un objet déplacé les retrouve aussi dans une tuile ou une région exportée. **Limites** : une source portée par une partie invisible est donnée à l'objet de 12 m au plus dont elle touche la boîte (20 cm de marge) ; dans une région exportée, la fumée d'un objet effacé reste dans `NOM.particles.json` ; un objet exporté seul n'emporte pas ses lampes.
- **Objet sans script de véhicule**, même s'il a la forme d'une voiture : place au centre et avant deviné ; **Y** le corrige.
- **Rendre pilotable** (1.16.49, créateur) : bouton de la bulle, sur un objet entier. Genre : voiture, moto, bateau, engin volant, hélicoptère ou sous-marin. **Tourner l'avant de 90°**, puis par 10° ou 1° (1.16.56) ; une flèche le montre. Recliquer le genre refait l'avant (1.16.58). **Moins vite** et **Plus vite** : vitesse maximale, d'où viennent quatre rapports et la marche arrière. **Avec bruit** ou **Sans bruit** : un moteur propre à chaque genre, au volume des sons d'ambiance ; il monte avec la vitesse, rapport par rapport pour une voiture ou une moto (1.16.53). Un véhicule de l'OAR prend celui d'une moto ou d'un hélicoptère si son nom le dit (`moto`, `bike`, `scooter`, `chopper` ; `heli`, `copter`). **Essayer** prend le volant.
  - **Place du conducteur** : au volant, clic long sur l'avatar, régler, puis **Garder cette place pour tous**.
  - **Bruit** (1.16.51) : un véhicule de l'OAR dont le script n'a pas de bruit de moteur prend aussi celui de la page, sauf vélos, voiliers et autres engins sans moteur, reconnus à leur nom. Au volant, le pavé de l'avatar a **Moteur : avec bruit** ou **sans bruit** (créateur, pour tous).
  - **Véhicule de l'OAR** : le même menu (**Régler le véhicule**) corrige son avant, sa vitesse, son genre ou sa place ; ses bruits et la proportion de ses rapports restent. **Réglages d'origine** l'annule.
  - **Partage et export** : pour tous et pour les arrivants, avec un `presence_server.py` 1.16.49 ; écrit dans le GLB (`extras.pilote`) par **Exporter région** et **Exporter tuile**, et dans l'objet exporté seul. Une reconversion de l'OAR refait le GLB : le réglage n'y est plus, sauf ce que le serveur garde. **Ne plus piloter** retire le réglage.
  - **Essayé** : `tests/pilotable.py`.
- **Laissés** : klaxons, alarmes, fumée, menus, passagers, gestes du conducteur.
- **Régions déjà converties** : `oars2site.py ... --vehicles-only`, sans reconvertir.
- **Essayé** : `tests/vehicules.py`, et 60 scripts réels au banc. **Non essayé** : l'écran tactile.

### 5.31 Objets qui changent d'image (`NOM.slides.json`, 1.16.36)

Un objet dont le script change l'image (écran, tableau, store, tapis, panneau libre / occupé) la change aussi dans la page. Rien n'est à poser dans le viewer : `oar2glb.py` joue le script à blanc, note les images et leur ordre, et écrit `NOM.slides.json` et le dossier `NOM.slides` (`REFERENCE_JSON.md` § 11.20).

- **Seul** : l'image change au rythme du script, d'après l'horloge ; tous les visiteurs voient la même en même temps. Pas de fondu, comme dans OpenSim.
- **Clic simple**, à 15 m au plus : image suivante, vue par tous les visiteurs et par ceux qui arrivent. Après la dernière, l'image de l'OAR revient. Un objet qui ouvrait un menu d'images passe lui aussi à la suivante ; un bouton « précédente » marche s'il est une partie de l'objet.
- **Pour tous** : même quand le script réservait le clic au propriétaire.
- **Images** : 1 024 pixels de côté au plus, chargées à 60 m de l'objet.
- **Tapis photographiés sur fond blanc** (1.16.37) : pour un objet posé à plat, mince et d'au moins 1 m de côté, le blanc qui part du bord de l'image devient transparent : le sol se voit autour du tapis. OpenSim montre ce blanc. Écrans, tableaux, panneaux et feuilles gardent leur fond, comme un tapis presque tout blanc.
- **Réglages** : la case **Images qui changent** rend à chaque objet l'image de l'OAR. Le rendu léger la décoche.
- **Laissés** : distributeurs, rangements de textures, jeux, plans à zones cliquables, sols à menu (carrés d'herbe). Un script non compris est compté et nommé dans le journal : l'objet garde son image ; un tableau (zone image) peut être posé à la place.
- **Régions déjà converties** : `oars2site.py ... --slides-only`, sans reconvertir. Dans une tuile compressée avant la 1.16.36, une face réunie avec d'autres faces de même aspect garde son image.
- **Essayé** : `tests/images_script.py`, et 60 scripts réels. **Non essayé** : une vraie région.

### 5.32 Feux, fumées et fontaines au clic (`NOM.effects.json`, 1.16.41)

Un objet dont le script allume et éteint des particules au clic (bougie, torche, foyer, brouillard, arrosoir, pluie) le fait aussi dans la page. Rien n'est à poser dans le viewer : `oar2glb.py` joue le script à blanc et écrit `NOM.effects.json` et le dossier `NOM.effects` (`REFERENCE_JSON.md` § 11.21).

- **Clic simple**, à 15 m au plus : flammes, son et lumière s'allument ou s'éteignent ensemble, pour tous les visiteurs et pour ceux qui arrivent.
- **Menu** (« Fire On », « Fire Off ») : un seul clic le remplace. Les réglages du menu (rayon, intensité) sont laissés.
- **Éteint à la sauvegarde** : le feu est éteint à l'arrivée, un clic l'allume.
- **Effet bref** (nuage de papillons, halo d'un téléporteur) : il s'arrête seul, à la durée donnée par le script.
- **Son** : le bruit en boucle du script, dans les sons d'ambiance. Un son déjà posé en zone par la conversion suit le feu.
- **Réglages** : case **Particules** décochée, un effet qui n'a que des particules ne réagit plus.
- **Laissés** : véhicules, scripts non compris, bruit unique au clic.
- **Flamme dessinée** (1.16.42) : une flamme animée sur un plan, à 1,5 m au plus du feu et dans le même objet, disparaît avec lui, même quand le script OpenSim la laisse.
- **Partie trop petite** (1.16.42) : si seul le cœur de la flamme (moins de 8 cm) porte le script, la partie visible la plus proche se clique aussi : le pied d'un chandelier allume ou éteint toutes ses bougies.
- **Son posé sur le feu** (1.16.44) : un son d'ambiance à la même place, ou sur une autre partie du même objet à 3 m au plus, se tait et revient avec le feu, même quand le script OpenSim le laisse.
- **Feu sans script au clic** (1.16.45) : une torche ou un feu de camp qui brûle toujours dans OpenSim s'éteint et se rallume aussi d'un clic, à 15 m au plus : flamme dessinée, particules, lumière et son. Un clic long ouvre le menu. Un feu se reconnaît au nom de l'objet ou de ses parties, à ses particules, ou à une flamme animée près d'une lumière chaude ; la flamme dessinée demande une région convertie avec `--anim-play`.
- **Tous les feux** (1.16.44 ; pour tout visiteur depuis la 1.16.57) : bouton du cartouche Affichage (§ 7.45), pour tous les feux de la région. Quand tout est éteint, un clic rallume un seul feu.
- **Régions déjà converties** : `oars2site.py ... --effects-only`, sans reconvertir.
- **Essayé** : `tests/effets.py`, et 432 familles de scripts réels. **Non essayé** : une vraie région.

## 6. Fabriquer la page (`glb2html.py`)

`glb2html.py` fabrique la page à partir du `.glb`. Deux formes (voir le vocabulaire, § 1.1) : la page **autonome**, un seul `.html` qui contient tout ; la page **avec coquille** (`--shared-shell`), où une `index.html` commune affiche toutes les régions du dossier. Toutes les options : `docs/REFERENCE_OPTIONS.md`.

### 6.1 Coquille unique pour plusieurs régions (`--shared-shell`, v26)

Une seule coquille (par défaut `index.html`) sert toutes les régions d'un même dossier, avec un seul `lib/`. Chaque région n'ajoute que trois fichiers. La région s'ouvre à **`index.html?region=NOM`**, où NOM est le nom des fichiers sans extension (`?region=NOM.html` est accepté : l'extension est retirée).

```
dossier/
  index.html            la coquille, identique pour toutes les régions
  lib/three-0.160.0/    partagé
  region.glb   region.config.json   region.zones.json
  Jungle.glb Jungle.config.json Jungle.zones.json
```

| Besoin                         | Commande (PowerShell, une seule ligne)                                                                                                                                 |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Générer une région             | `python glb2html.py "region.glb" --settings --shared-shell --register regions.json -o "region.html"`                                                                       |
| Autre nom de coquille          | `--shared-shell monde.html` (adresse `monde.html?region=region`)                                                                                                         |
| Changer un réglage             | `python glb2html.py --settings "region.glb" --config-only --shared-shell --wave 2 -o "region.html"`                                                                        |
| Changer les zones seules       | `python glb2html.py -o "region.html" --zones-only --zones zones.json`                                                                                                    |
| Mettre à jour une région (v34) | `python glb2html.py --update -o "region.html" --shared-shell --sea-y 12` : applique **seulement** les options données, garde le reste de la config et les zones (§ 6.15) |
| Corriger la mer d'une région déjà convertie (1.10.26) | `python glb2html.py --update -o "region.html" --shared-shell --water-from "NOM.oar"` : lit le niveau d'eau de l'OAR et l'écrit en `seaM` ; sans l'OAR, `--sea-m 9` (mètres du repère de la région, comme le curseur) ; `--sea-y` retire `seaM` (§ 3.13) |

Règles :

- **Fichiers de zones et de config (1.13.13).** Avant d'écraser un `NOM.zones.json` ou un `NOM.config.json` qui existe et dont le contenu change, le script garde l'ancien sous `NOM.zones.json.bak` ou `NOM.config.json.bak` (le plus récent seulement, il remplace le `.bak` précédent). Quand `--zones` désigne **le `NOM.zones.json` de la région lui-même** (`--zones-only`, `--config-only`, génération), le fichier est lu pour vérification (zones refusées, clés ignorées) et **jamais réécrit** : une réécriture en profil public en aurait retiré les zones `private`. `--update` et `--tiles` faisaient déjà ainsi.
- `-o` désigne la **région** : son nom sans extension donne NOM. `region.html` n'est pas écrit ; sont écrits `region.glb`, `region.config.json`, `region.zones.json`, plus `index.html` et `lib/three-0.160.0/` **s'ils sont absents**. Une coquille existante n'est jamais écrasée (les autres régions la partagent) : si elle diffère de celle de la version courante, le script avertit ; la supprimer pour la renouveler.
- `--register` écrit l'adresse `index.html?region=NOM` dans `regions.json` (sauf `--region-url` ou fiche du `.reglages.json`). Les portails et la carte ajoutent `#spawn=…` après la query string : `index.html?region=NOM#spawn=default&name=…`. « ● vous êtes ici » reconnaît la région par son salon, puis par l'adresse complète (query string comprise).
- **Sans paramètre `region`**, la coquille se comporte comme avant : elle déduit ses fichiers du nom de la page (`index.html` charge `index.config.json`, `index.glb`, `index.zones.json`). Les pages déjà publiées et leurs coquilles continuent donc de marcher, sans rien changer. Sans paramètre ni fichier correspondant, la page affiche « Erreur : … introuvable (HTTP 404) » avec le nom du fichier cherché.
- **Sécurité.** NOM doit être un seul nom de fichier. Sont refusés, avec un message d'erreur dans la page et **aucune requête réseau** : un nom vide, contenant `/` `\` `:` `?` `#` ou `..` (même encodés dans l'adresse), ou commençant par un point. Sans cela, `?region=https://autre-site/x` ferait charger config, zones et modèle depuis un site étranger (portails piégés, webhooks Home Assistant envoyés ailleurs). Le script refuse de la même façon un `-o` dont le nom serait refusé.
- Viewer : « Exporter la structure modulaire (.zip) » donne la même structure (`index.html`, `NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `lib/`) ; la case « Coquille commune » du récapitulatif pour le script ajoute `--shared-shell` à la place de `--modular`. Le `.zip` écrase `index.html` à la décompression : pour un dossier qui a déjà plusieurs régions, ne copier que les fichiers de NOM si la coquille n'a pas changé.
- Comme tout mode modulaire, la page demande http/https (pas d'ouverture depuis le disque).

### 6.2 Une coquille pour tout un site

Organisation conseillée : à la racine du site, une seule coquille `index.html`, le dossier `lib`, `regions.json` et `default.json` ; un dossier par région. Adresse d'une région : `index.html?region=dossier/NOM`. Pour mettre une région à jour **et** la coquille de la racine, donner le chemin de la coquille à `--shared-shell` :

`python glb2html.py --update -o "P:\site\dossier\NOM.html" --shared-shell "P:\site\index.html"`

Avec `--shared-shell` sans chemin, la coquille et un dossier `lib` sont écrits **dans le dossier de la région**, où ils ne servent pas avec cette organisation. Autre moyen après `python build.py` : copier `dist\index.html` à la place de `index.html` (la ligne `const LIB` reste `./lib`). `--update` compare la coquille au contenu de celle qu'il contient lui-même : il faut lancer le `glb2html.py` de `dist`, fabriqué en dernier (une copie plus ancienne ailleurs écrit son ancienne coquille). Une coquille modifiée à la main est renouvelée, l'ancienne gardée sous un nom daté (`index.avant-AAAAMMJJ-HHMMSS.html`).

### 6.3 Une seule ligne pour le dossier `lib`

La coquille (le fichier `index.html` commun à toutes les régions d'un dossier) commence par une ligne `const LIB = './lib';` : c'est **la seule ligne à modifier** pour mettre le dossier `lib` ailleurs (par exemple `'../lib'`, ou une adresse `https://…/lib`). La table d'import de three.js et le chemin des décodeurs Draco sont construits à partir de cette ligne par un petit script exécuté avant tout module. Valeurs acceptées : les mêmes que `--lib-url` (§ 6.5) ; une valeur refusée est ignorée.

### 6.4 `--update` garde la ligne

Ordre de priorité du dossier `lib` : l'option `--lib-url` si elle est donnée ; la ligne `const LIB` d'une coquille existante si elle n'est pas `./lib` ; la clé `libUrl` de `NOM.config.json` ; sinon `./lib`. Quand la ligne de la coquille l'emporte, `--update` l'écrit dans son compte rendu et aligne `libUrl`. Une coquille enregistrée avec des fins de ligne Windows (CRLF) est reconnue identique. Une nouvelle région créée dans un dossier dont la coquille a été modifiée à la main garde le même dossier `lib`, sans avertissement.

### 6.5 Dossier lib : `--lib-url`

`--lib-url CHEMIN` : chemin relatif (par exemple `../lib`) ou adresse `http(s)` complète où trouver three.js et ses modules. Il est écrit dans la ligne `const LIB = './lib';` au début de la coquille (§ 6.3) quand la coquille est écrite, et retenu dans la config (`libUrl`) pour que `--update` le retrouve. Chemin relatif : `lib/three-X/` est créé à cet endroit s'il est absent ; adresse complète : rien n'est copié. Une coquille existante n'est jamais écrasée : pour changer le dossier d'une coquille déjà en place, modifie à la main la ligne `const LIB` (§ 6.3) ou utilise `--update --lib-url CHEMIN` (copie datée de l'ancienne). Valeurs refusées : `?`, `#`, `\`, guillemets, autres schémas (`javascript:`), chemins commençant par `/`.

### 6.6 Régions dans des sous-dossiers

`?region=` accepte `dossier/nom` ou `a/b/nom` : segments faits de lettres, chiffres, point (pas au début), tiret, souligné, espace et parenthèses ; jamais `..`, `:`, `\`, `?`, `#`, ni chemin commençant par `/`. La config, le GLB ou les tuiles, les zones (et `zones.json` de ce dossier) et la vue d'ensemble se résolvent à partir du **dossier de la région** (les chemins de la config sont relatifs à ce dossier). Fabriquer : `glb2html.py NOM.glb --shared-shell P:\site\index.html -o P:\site\sous\dossier\Ile.html` (le chemin de la coquille désigne le dossier parent ; la région doit être dessous ; coquille, `lib/` et `default.json` sont écrits dans ce dossier parent ; combine avec `--lib-url`). L'adresse devient `index.html?region=sous/dossier/Ile`.

### 6.7 Région par défaut (`default.json`)

Quand l'adresse de la coquille n'a pas de paramètre `region`, elle essaie dans l'ordre : (a) `NOM.config.json` du nom de la page (comportement d'avant) ; (b) **`default.json`** du dossier, de la forme `{"region": "NOM"}` ; (c) la **première entrée de `regions.json`** dont l'adresse est relative et dont le paramètre `?region=NOM` est valide ; (d) sinon un message d'une phrase qui dit quoi faire. Le nom suit les mêmes contrôles de sécurité que `?region=`. `glb2html.py --shared-shell` écrit `default.json` la **première fois** qu'il fabrique une région dans un dossier où il n'existe pas ; **`--default`** fait de la région fabriquée la région par défaut même si `default.json` existe. `--update` ne l'écrase jamais, sauf avec `--default`.

### 6.8 `dist\index.html`

`python build.py` dépose maintenant la coquille prête dans `dist\index.html` (dossier `lib` : `./lib`), identique octet pour octet à celle que `glb2html.py` écrit. Elle peut être copiée dans un dossier de régions à la place de `--update` ; si le dossier `lib` est ailleurs, il faut reporter la ligne `const LIB`. `--update` reste nécessaire pour mettre à jour la configuration d'une région.

### 6.9 Icône des pages (`favicon.ico`)

Les pages (coquille `index.html`, page autonome, `carte.html`, `glb-viewer.html`) portent par défaut une icône incorporée : le globe « Web 3D » seul, sans son anneau, la même image que le `favicon.ico` d'exemple (depuis la 1.15.293). **Pour la changer, place un fichier `favicon.ico` à côté de la page** : s'il existe, la page l'adopte, sans refaire aucune page. `python build.py` écrit un `favicon.ico` d'exemple dans `dist\` (quatre tailles : 16, 32, 48 et 64 px) ; copie-le avec `index.html`, puis remplace-le par le tien (un fichier ICO à plusieurs tailles donne le meilleur rendu). **Un `favicon.ico` déjà posé à côté de la page reste préféré à l'icône incorporée** : après avoir remplacé `index.html`, recopie aussi le nouveau `favicon.ico` (le logo, depuis la 1.6.14) si tu n'as pas posé le tien, sinon l'onglet garde l'ancienne icône. Les navigateurs gardent aussi les icônes d'onglet en cache : après un changement, ouvre l'adresse du fichier `favicon.ico` directement et recharge-la (Ctrl+F5), puis recharge la page (comportement général des navigateurs, non essayé ici). Sans ce fichier, la page garde l'icône incorporée, et le serveur web voit une demande `favicon.ico` sans réponse. Pour un site à coquille partagée (§ 6.2), un seul `favicon.ico` à côté de `index.html` suffit ; une page autonome rangée dans un autre dossier a besoin du sien à côté d'elle. Safari n'a pas été essayé.

### 6.10 « À propos de la région »

Un fichier texte à côté de `NOM.config.json` décrit la région : `NOM.about.fr.txt`, `NOM.about.en.txt`, ou `NOM.about.txt` pour toutes les langues. La page cherche d'abord le fichier de sa langue, puis `NOM.about.txt` ; sans fichier, il n'y a ni panneau, ni touche, ni case. La première ligne est le titre, le reste le texte (texte brut, jamais de HTML, 20 000 caractères au plus). Le nom de fichier doit être celui de la région, le même que `NOM.config.json` : une région `houses` demande `houses.about.fr.txt`.

Le panneau s'ouvre à l'entrée dans la région. Le bouton « Ne plus afficher » et la case « Afficher l'à propos à l'entrée » de la fenêtre Réglages décident s'il s'ouvre aux visites suivantes ; ce choix est gardé **par région**, dans le navigateur (si le stockage est indisponible, le panneau s'ouvre à chaque entrée). Pour le rouvrir : la touche `?` (reconnue par le caractère imprimé, donc sur AZERTY comme sur QWERTY ; sans effet dans une zone de saisie) ou le bouton « À propos de la région » de l'aide. Échap le ferme. Il ne grise pas la page : elle reste visible et utilisable derrière le cadre (depuis la 1.4.12). Il n'existe pas dans une page autonome (sans coquille). Depuis la 1.4.9 : les adresses `http://` et `https://` du texte sont des liens (soulignés, ouverts dans un nouvel onglet ; la ponctuation qui les suit reste du texte) ; le bouton « Aide des visiteurs » ouvre `aide.html` quand ce fichier est à côté de la coquille (les paquets en ont un) ; le même lien « Aide des visiteurs » est dans la fenêtre Aide (touche H), même sans fichier « À propos » ; le bouton de l'aide s'appelle « À propos de la région (touche ?) ».

### 6.11 Titre affiché : la clé `title`

`NOM.config.json` accepte une clé facultative `title` (60 caractères au plus) : c'est le titre de l'onglet du navigateur. Sans elle, le titre est le salon (`room`), comme avant. `--title` de `glb2html.py` l'écrit (il était ignoré en mode coquille) et `--update` la garde s'il n'est pas redonné. Les fichiers et le salon restent en minuscules (un site hébergé distingue les majuscules) : on met le nom lisible dans `title`. `--scan-sites` s'en sert pour nommer une **nouvelle** fiche de la carte.

### 6.12 Option `--light`

`glb2html.py --light` : la page s'ouvre en rendu léger tant que le visiteur n'a rien choisi ; `--no-light` revient au rendu normal (par défaut). L'option est reprise par `--update`. Dans le viewer, la case « Page exportée ouverte en rendu léger (--light) » fait de même pour les pages exportées ; trois lignes de la rubrique du rendu (résolution, images par seconde, vue d'ensemble seule) règlent le viewer lui-même.

`glb2html.py --merge-static` : la page fusionne au chargement les éléments opaques qui partagent une matière (moins d'appels de dessin, même image) ; `--no-merge-static` (par défaut) ne fait rien. L'option est reprise par `--update`. Voir le cartouche « Qualité » au § 7.45.

### 6.13 Transparences, et matériaux rendus pleins : `--solid-materials`

**Automatique depuis la 1.16.1.** OpenSim marque « transparent » tout ce dont l'image a une couche de transparence, même un mur plein. Au chargement, la page regarde l'image de chaque matériau `BLEND` et le range :

| Ce que montre l'image | Ce que fait la page |
| --- | --- |
| Aucun trou (mur, meuble), ou pas d'image et une couleur pleine | opaque |
| De vrais trous aux bords francs (feuillage, grille, frange) | découpé, opaque ailleurs : cache ce qui est derrière |
| Du plein avec des parties vitrées (porte à carreaux) | reste transparent, mais cache les transparences placées derrière |
| Vitre, voile, fumée, ombre floue, halo, eau, image animée | inchangé |

Les transparences qui restent sont dessinées de la plus loin à la plus proche. Rien n'est à régler ni à reconvertir : la page suffit (GLB unique, tuiles, GLB importés, zones modèle). Les exports gardent le matériau d'origine. **Limite** : deux vitres qui se croisent, ou un grand objet transparent qui en entoure d'autres, peuvent encore se dessiner dans le mauvais ordre. Test : `tests/transparences.py`.

**À la main**, pour ce que l'image ne dit pas :

Un matériau glTF en mode `BLEND` n'écrit pas dans le tampon de profondeur (`depthWrite = false` dans le chargeur three.js) : un mur fait de ce matériau laisse voir à travers lui les objets transparents placés derrière (constaté sur un vrai modèle). L'option `--solid-materials TEXTES` (clé `solidMaterials` de la config, vide par défaut : rien ne change) rend pleins les matériaux dont le nom contient un des textes (séparés par des virgules, casse ignorée ; `=nom` : nom exact) : non transparents, profondeur écrite, et les texels à moitié transparents ou plus sont retirés (`alphaTest` à 0,5 ; sans ce seuil, les texels d'alpha nul, noirs en dessous, formeraient une plaque noire). Le réglage vaut pour la page exportée, l'éditeur et les tuiles ; `--update` garde la clé. Dans le viewer, le champ **« Matériaux rendus pleins »** des réglages (section du rendu, sous le seuil des feuillages) la règle à chaud, l'enregistre avec les réglages et l'exporte en `--solid-materials`. Le feuillage garde son traitement. Pour connaître le nom d'un matériau : clique sur le mur (§ 7.61, ligne « matériau : … »). Test : `tests/solid_materiaux.py`.

### 6.14 Mettre à jour une région déjà publiée

La coquille (`index.html`), `core.js` et `NOM.config.json` changent ; **les tuiles et `NOM.tiles.json` ne changent pas** (aucun redécoupage). Supprimer la coquille `index.html` de la région (une coquille existante et différente n'est jamais écrasée), régénérer la page **sans `--zones`** (le `NOM.zones.json` existant est conservé), relancer `presence_server.py` (§ 7.29).

### 6.15 `glb2html.py --update` : mettre à jour une région sans rien ressaisir

| Option     | Effet                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `--update` | lit `NOM.config.json` existant, **n'applique que les options explicitement données** (une valeur égale à la valeur par défaut, mais donnée, est appliquée), garde tout le reste (clés inconnues comprises) et `NOM.zones.json` (réécrit seulement avec `--zones`), écrit la version courante, **renouvelle la coquille** si elle diffère de celle de cette version (ancienne copie gardée sous `index.avant-AAAAMMJJ-HHMMSS.html`) et écrit `lib/` s'il manque. Sans `NOM.config.json`, échoue en proposant la commande sans `--update`. Exclut `--settings` |

Forme : `python glb2html.py --update -o "NOM.html" [--shared-shell [COQUILLE.html]] [--tiles "NOM.tiles.json" | "NOM.glb"] [options]`. Sans `--shared-shell`, la page `NOM.html` doit exister. La coquille est **partagée par les autres régions du dossier** : elles gardent leur comportement (les anciennes configurations restent comprises ; aucune clé de config n'est nouvelle en v34). Le compte rendu liste les clés changées. Le profil (`--profile`) ne filtre les zones qu'à l'écriture de la liste : ajouter `--zones` pour la réécrire.

### 6.16 Publier les changements

Les zones se règlent dans le viewer, mais une page déjà publiée ne les voit qu'après publication :

| Ta page est…                            | Que faire après avoir modifié les zones                                                                         |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **autonome** (un seul .html)            | **Exporter HTML autonome**, puis remplacer l'ancienne page                                                      |
| **modulaire** (coquille + .glb + .json) | **Exporter zones (.json)**, renommer en `<nom de la page>.zones.json`, remplacer l'ancien, puis F5 dans la page |

Les zones peuvent aussi être sauvées et rechargées avec **Exporter zones (.json)** / **Importer zones (.json)**, par exemple pour les copier d'une région à l'autre.

**Après un changement de version** de glb2html (comme v21 → v22), les pages existantes gardent l'ancien comportement : il faut les régénérer. En modulaire, c'est la coquille `.html` qui change : régénère-la, un simple remplacement des `.json` ne suffit pas.

### 6.17 Essayé et non essayé (1.4)

- **Essayé** : tests automatiques en Chromium pour chaque point ci-dessus (`tuile_ici`, `apropos`, `compress`, `titre`). Par Klaatou : le nom de la tuile et les trois lignes, le panneau à propos et la touche `?`, le titre « Houses » dans l'onglet, le renommage de la région Houses, la compression à la main de ses 106 tuiles (1 434 Mo avant, environ 650 Mo après).
- **Non essayé** : `--compress` sur une vraie région, `gltfpack` sous Windows (`npx.cmd`), Edge pour le détail, la touche `?` sur un clavier AZERTY réel pour les tests automatiques (simulée).

### 6.18 Page autonome d'une région OpenSim : portes, lumières, particules (1.15.275)

Une page **autonome** (un seul `.html`) contient les portes, les lumières et les particules de l'OAR, avec les images des particules. Avant la 1.15.275, seule la page avec coquille commune les avait.

- **Avec `glb2html.py`** : rien à ajouter à la commande. Le script prend `NOM.doors.json`, `NOM.lights.json`, `NOM.particles.json` et le dossier `NOM.particles/` s'ils sont **à côté du GLB et portent le même nom que lui** ; c'est là que `oar2glb.py` et `oars2site.py` les écrivent. Il affiche `[OAR] dans la page : ...` avec les comptes. Un fichier abîmé est signalé et ignoré.
- **Avec le viewer** : ouvrir le **dossier** de la région (bouton « Ouvrir dossier glTF », ou glisser le dossier dans la fenêtre), pas le `.glb` seul : un navigateur ne peut pas aller chercher les fichiers voisins d'un fichier choisi. La ligne d'état donne les comptes. « Exporter HTML autonome » et le `.zip` de la structure modulaire les contiennent alors. Le viewer les garde pour l'export mais ne les joue pas lui-même.
- **Poids** : de 0,2 à 2 Mo de plus sur trois régions mesurées (Gravity, The Oil Fields, Winx).
- **Déjà dans le GLB**, donc présents sans rien faire : mouvements programmés, objets qui tournent, prims souples, textes flottants, textures animées.
- **Pas dans la page** : les sons d'ambiance (fichiers à part) et les scènes du DJ.
- `--modular` et `--shared-shell` ne copient pas ces fichiers : c'est `oars2site.py` qui les met dans le site, ou une copie à la main dans le dossier de la région.
- **Essayé** : `tests/page_autonome_oar.py` (page ouverte depuis le disque, viewer, `.zip`). **Non essayé** : Edge, Windows.

### 6.19 Page autonome ou page de site : ce qui change (1.16.85)

Depuis la 1.16.85, la page **autonome** contient aussi les **avatars proposés** (femme, homme, renard), les **dix danses** et l'**orbe de danse**. Avant, elle n'avait que les formes simples et l'avatar personnel : un navigateur interdit à une page ouverte depuis le disque de lire les fichiers voisins.

- **Avec `glb2html.py`** : rien à ajouter à la commande. `--no-avatars` fait une page plus légère, sans eux.
- **Avec le viewer** : case « Avatars proposés, danses et orbe dans le HTML autonome », cochée d'office.
- **Poids** : 2,7 Mo de plus par page. Avec `--no-walk`, ils ne sont pas mis : ils ne serviraient pas.
- **Orbe sans serveur de présence** : le visiteur est seul, il peut la poser et choisir la danse (bouton « Orbe de danse » du Menu). Avec un serveur de présence, elle reste réservée au créateur et au DJ.
- **Fichiers pris** : ceux qui sont livrés avec Web_3d. Un avatar ajouté par toi dans le dossier `avatars` de ton site n'est pas mis dans la page autonome.
- **Une page autonome d'avant** ne change pas : il faut la refaire.

| | Page autonome, ouverte depuis le disque | Page avec coquille, servie par un site |
| --- | --- | --- |
| Ouverture | double clic, sans site ni réseau | adresse `http` ou `https` |
| Fichiers | un seul `.html` | `index.html`, `lib`, `avatars` et les fichiers de chaque région |
| Région en tuiles | non : un seul GLB | oui |
| Changer un réglage ou une zone | refaire la page | modifier le fichier JSON, puis recharger |
| Avatars proposés, danses, orbe | dans la page (sauf `--no-avatars`) | dossier `avatars` à côté de `index.html` |
| Avatar personnel (GLB, VRM) | oui | oui |
| Portes, lumières, particules, véhicules, panneaux et effets de l'OAR | dans la page (§ 6.18) | fichiers à côté du GLB |
| Images des zones image | non, sauf adresse `data:` (§ 5.11) | oui |
| Zones `model`, listes de musique, sons d'ambiance | non | oui |
| Scènes du DJ | non | oui |
| Autres visiteurs, chat | avec `--presence-url`, si le serveur accepte l'origine `null` | avec un serveur de présence |

Une page autonome déposée sur un site garde ce qu'elle contient et peut en plus lire les images, les sons et les modèles posés à côté d'elle.

- **Essayé** : `tests/avatars_autonome.py` (page ouverte depuis le disque, viewer, page allégée, serveur de présence). **Non essayé** : Edge, Windows, téléphone.

## 7. La page côté visiteur

Ce chapitre décrit ce que voit le visiteur et ce qu'il peut faire dans la page : touches, promenade, vol, vues, souris, écran tactile, chat, aide, fenêtres, réglages, langue, informations et diagnostic. Les zones elles-mêmes se posent dans le viewer (chapitre 5).

### 7.1 Les touches

| Touche                                  | Effet                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **F** (v36)                             | **entre en promenade et en sort**, en vue globale comme en promenade (comme **P**) ; le vol se bascule avec **Début** (en v35, F basculait le vol). **À la sortie (v31)**, le petit cercle d'atterrissage et la cible de la vue globale se posent **au sol, sous le dernier endroit où se trouvait l'avatar** ; la caméra revient à la **même distance et dans la même direction** de cette cible qu'avant l'entrée en promenade (elle ne revient plus à l'endroit exact d'où tu étais parti). En mode tuiles, les tuiles autour de l'avatar restent donc chargées. |
| **P** (v35)                             | **entrer dans la promenade / en sortir** (le bouton « Promenade (P) » reste en vue globale ; il n'y a plus de bouton « Quitter la promenade »). Dans le **viewer**, P pose une zone en promenade : on en sort avec **F**, **Maj+P** ou le bouton                                                                                                                                                                                                                                                                                                                    |
| **E** (v36)                             | **déclenche la zone proche** (déclenchement « au clic » ou « les deux », comme avant la v35 ; un portail ou un lien « en marchant dedans » part à l'entrée de son rayon, § 5.8). Le nom de la zone proche s'affiche en bas : « clic ou E : … ». **E ne fait rien d'autre** (il ne saute plus et ne monte plus)                                                                                                                                                                                                                                                                   |
| **Page Haut** (v35)                     | **appui bref au sol = saut** (comme Espace) ; **maintenu plus de 0,4 s au sol = décoller** ; en vol, maintenu = monter                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Espace** (v36)                        | au sol : saut ; **en vol, maintenu : monter**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **T** (v36)                             | affiche ou masque les **repères de portail** (petits cônes, § 7.17) ; le choix est mémorisé ; la clé `cone` d'une zone force ou supprime son cône                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **N** (1.12.21)                         | **coupe ou rétablit** d'un coup la radio, la musique et les sons des écrans vidéo (§ 5.22) ; les cases et le volume ne changent pas                                              |
| **Début** (v33)                         | décoller ou atterrir (bascule ; v36 : F ne bascule plus le vol). En vol : **Page Haut** ou **Espace** maintenu monte, **C** / **Page Bas** descend, pas de gravité, les murs restent solides, jamais sous le sol. Retirable avec `--no-fly` (§ 7.7)                                                                                                                                                                                                                                                                                                                |
| **M** (v35)                             | **en promenade : bascule vue subjective / troisième personne** ; hors promenade : ouvre la carte des mondes (comme avant). **Ctrl+M ouvre la carte des mondes partout**. **v36 : la touche est reconnue par la lettre imprimée « m »**, pas par sa place : sur un clavier AZERTY c'est la vraie touche M (avant, c'était la touche « , »)                                                                                                                                                                                                                           |
| **Fin**, **Alt + clic** (v35)           | remettre la caméra **derrière l'avatar** (troisième personne). **Alt + clic sur le décor** centre la vue dessus (1.16.81) ; sur l'avatar ou dans le vide, il la remet derrière l'avatar. **Alt + glisser** orbite la caméra (à la troisième personne la souris orbite déjà ; en vue subjective, Alt + glisser regarde autour comme la souris ; en caméra libre, elle tourne autour du point cliqué, et **Alt + clic** sur le décor ne la ramène pas)                                                                                                                                                                                                                                                                                                                                                 |
| **molette** (v35)                       | en promenade, la page ne défile pas. **Troisième personne** : règle la distance de la caméra (1 à 30 m, 4 m par défaut, mémorisée) ; **caméra libre** : avance / recule la caméra le long du regard ; vue subjective : rien (§ 7.9)                                                                                                                                                                                                                                                                                                                                |
| **double appui** sur W, S, ↑ ou ↓ (v35) | **course** tant que la touche reste enfoncée (deux appuis à moins de 300 ms) ; **Maj** reste une course. Pas de course permanente (Ctrl+R recharge la page)                                                                                                                                                                                                                                                                                                                                                                                                         |
| **V** (v33)                             | changer de vue : subjective → troisième personne → caméra libre → subjective. La vue courante est écrite en texte dans le bloc d'état (« Vue : … », v34)                                                                                                                                                                                                                                                                                                                                                                                                            |
| **R** (v33)                             | **retour à l'arrivée** : en promenade, téléporte à l'arrivée `default` (à défaut, à la cible de départ) en attendant la tuile ; en vue globale, recadre la cible et la caméra sur ce point. Le bouton « Retour à l'arrivée (R) » fait la même chose                                                                                                                                                                                                                                                                                                                 |
| **Retour arrière** (1.15.295)           | **revenir à l'endroit d'avant le dernier saut**, saut par saut, aussi dans une autre région ou un autre site (§ 7.75) |
| **Entrée** (v33)                        | ouvrir la saisie du chat ; **Entrée envoie et garde la saisie ouverte**, **Échap** la ferme. Les flèches restent dans le texte tant que la saisie est ouverte ; après Échap, elles déplacent de nouveau l'avatar (§ 7.25)                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **B** (1.11.1)                          | replie / déplie le **bloc de chat** (rien ne reste à l'écran quand il est replié) ; un message, l'arrivée ou le départ d'un autre visiteur le déplie ; **Entrée** le déplie aussi (§ 7.25)                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Page Haut** / **Page Bas** (v34)      | en vol, monter / descendre (en plus de **Espace** maintenu / **C**, v36) ; la page ne défile pas. **Descendre jusqu'au sol pose l'avatar** : le vol s'arrête tout seul. Bouton « Voler / Atterrir » dans la barre du bas pour qui n'a pas de touche Début (§ 7.8)                                                                                                                                                                                                                                                                                                  |
| **Échap** (v34)                         | libère la souris en promenade. La souris reste alors **libre** jusqu'à **G** ou au bouton « Capturer la souris » (§ 7.10) ; **un clic ne la capture jamais** (après la v52)                                                                                                                                                                                                                                                                                                                                                                                     |
| **G** (v34) | **bascule la capture de la souris** (après la v52) : capture si elle est libre, la libère si elle est capturée. Le bouton « Capturer la souris » ne fait que capturer (un pointeur capturé ne peut rien cliquer) ; **un clic ne la capture jamais** |
| **O** (v37)                             | ouvre / ferme la fenêtre **Réglages** (bascule, comme **H** et **I**) ; **R** est déjà pris par le retour à l'arrivée                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| **I** (v34)                             | la fenêtre **Informations / État** (v36 : ancien « bloc d'état » : vue, mode, souris, clavier, position, tuiles) : masquée → déployée ; réduite → déployée ; déployée → masquée. **H** fait de même pour l'aide seule (§ 7.38, § 7.40)                                                                                                                                                                                                                                                                                                                              |
| **K** (v46)                             | affiche ou masque le **pavé de déplacement** (les **flèches à l'écran** ; comme le bouton « Flèches (K) » et la case des Réglages ; choix retenu par le navigateur ; même place en AZERTY et en QWERTY, § 7.34)                                                                                                                                                                                                                                                                                                                                                                                  |
| **L** (v40)                             | la fenêtre **Arrivées** : liste des points de téléportation de la région ; un clic sur un nom y téléporte (en promenade) ou y fait entrer en promenade (en vue globale). Même cycle que **H** et **I** ; absente si la région n'a aucune arrivée                                                                                                                                                                                                                                                                                                                    |

Les portails ne fonctionnent qu'en promenade.

### 7.2 Touches Firestorm / touches de cette page

Colonne de gauche : les défauts du visualiseur officiel d'après le wiki de Second Life (Quick Start Guide, « Keyboard Shortcuts »), que Firestorm reprend à ma connaissance ; ils n'ont pas été comparés ici à une installation de Firestorm.

| Commande                        | Firestorm                                                 | Cette page                                                                                                                                                              |
| ------------------------------- | --------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Marcher avant / arrière         | W ou ↑ / S ou ↓                                           | W ou ↑ / S ou ↓ (ZQSD en AZERTY ; v36 : l'aide affiche les lettres réelles)                                                                                             |
| Pas de côté                     | A / D (ou Maj + flèches)                                  | A / D (Q / D en AZERTY)                                                                                                                                                 |
| Tourner                         | ← / →                                                     | ← / → (à la troisième personne : tourne la caméra)                                                                                                                      |
| Courir                          | double appui sur W / S / ↑ / ↓ ; Ctrl+R bascule la course | **Maj**, ou **double appui** (moins de 300 ms) sur W, S, ↑ ou ↓, tant que la touche est maintenue. **Pas de course permanente** (Ctrl+R recharge la page du navigateur) |
| Sauter                          | E ou Page Haut (appui bref)                               | **Page Haut** (appui bref) ou **Espace** (v36 : E ne saute plus)                                                                                                        |
| Voler / atterrir                | Début                                                     | **Début** ou le bouton « Voler / Atterrir » (v36 : F ne bascule plus le vol)                                                                                            |
| Décoller                        | E ou Page Haut maintenu                                   | **Page Haut** maintenu **plus de 0,4 s** au sol : vol + montée                                                                                                          |
| Monter en vol                   | E ou Page Haut                                            | **Page Haut** ou **Espace** maintenu                                                                                                                                    |
| Descendre en vol                | C ou Page Bas                                             | **C** ou **Page Bas** maintenu ; **atterrissage automatique** au sol                                                                                                    |
| Vue subjective                  | M                                                         | **M** bascule vue subjective / troisième personne ; **V** fait tourner les trois vues (dont la caméra libre)                                                            |
| Orbiter la caméra               | Alt + glisser                                             | **Alt + glisser** (à la troisième personne, la souris orbite déjà autour de l'avatar sans le tourner)                                                                   |
| Caméra derrière l'avatar        | Échap                                                     | **Fin**, ou **Alt + clic** sur l'avatar (Échap est réservé au navigateur : il libère la souris)                                                                                       |
| Zoom caméra                     | molette                                                   | **molette** (3e personne : distance de la caméra ; caméra libre : avance / recule)                                                                                      |
| Carte du monde                  | Ctrl+M                                                    | **Ctrl+M** partout ; **M** seul l'ouvre aussi hors promenade                                                                                                            |
| Chat                            | Entrée                                                    | **Entrée**                                                                                                                                                              |
| Replier le chat                 | (n'existe pas)                                            | **B** (1.11.1, § 7.25)                                                                                                                                                  |
| Entrer / sortir de la promenade | (n'existe pas)                                            | **P** ou **F** (v36)                                                                                                                                                    |
| Toucher un objet, une zone      | clic                                                      | **clic** ou **E** (v36) ; un portail ou un lien « en marchant dedans » part à l'entrée de son rayon                                                                                |
| Se téléporter                   | (carte, double-clic selon le réglage)                     | **double-clic**                                                                                                                                                         |
| Flèches à l'écran               | (n'existe pas)                                            | **K** ou le bouton « Flèches (K) » les cache ou les montre (v46, § 7.34)                                                                                                  |

Gardées telles quelles : ZQSD / WASD / flèches, Espace, Entrée, G, R, V, H, I, Maj.

### 7.3 Touches : F et P, E, vol

- **F** et **P** entrent en promenade et en sortent (vue globale comme promenade). Dans le **viewer**, P pose une zone en promenade ; on en sort avec **F**, **Maj+P** ou le bouton.
- **F ne fait plus basculer le vol.** Voler / atterrir : **Début**, le bouton « Voler / Atterrir », ou **Page Haut** maintenu plus de 0,4 s au sol. Monter en vol : **Page Haut** ou **Espace** maintenu. Descendre : **Page Bas** ou **C** (atterrissage automatique au sol). Sauter au sol : **Espace**, ou **Page Haut** en appui bref.
- **E** redevient la touche d'action des zones (déclenchement « au clic » ou « les deux ») : l'invite dit « clic ou E : … ». E ne fait rien d'autre (il ne saute plus, ne monte plus).

### 7.4 Disposition du clavier : AZERTY ou QWERTY

La marche garde les touches **physiques** (celles qui sont Z, Q, S, D sur un clavier AZERTY sont W, A, S, D sur un QWERTY) : rien ne change pour jouer. L'**aide** et la fenêtre **Informations / État** affichent les lettres **réelles** de ta disposition (« Z Q S D » ou « W A S D », jamais les deux à la fois). La disposition est détectée avec `navigator.keyboard.getLayoutMap()` quand le navigateur l'a (Chrome, Edge ; seulement en https ou sur localhost), sinon avec la langue du navigateur (fr, fr-FR et fr-BE : AZERTY ; le reste : QWERTY). Réglage visiteur **« Disposition du clavier : Auto / AZERTY / QWERTY »** (Réglages, mémorisé) ; même réglage dans le viewer. **M** (vue subjective / troisième personne en promenade, carte des mondes sinon ; Ctrl+M : carte partout) se reconnaît à la **lettre imprimée « m »**, pas à la place de la touche : sur un clavier AZERTY c'est la vraie touche M (avant la v36, c'était la touche « , »).

### 7.5 Vol et saut

- Au sol, **Page Haut** : un appui bref fait **sauter** (comme Espace) ; **maintenu plus de 0,4 s**, l'avatar **décolle** et monte tant que la touche est tenue. Relâchée, il reste en vol, immobile en hauteur.
- **Début** bascule le vol (v36 : F ne le fait plus) ; le bouton « Voler / Atterrir » reste. Descendre jusqu'au sol (C ou Page Bas) pose l'avatar : le vol s'arrête tout seul (v34). Avec `--no-fly`, rien de tout cela ne fait voler : Page Haut saute seulement.

### 7.6 Troisième personne

- La **souris orbite la caméra** autour de l'avatar (lacet et tangage propres à la caméra) **sans le tourner** ; à l'arrêt l'avatar garde son orientation : on peut tourner autour de lui et voir son devant.
- Quand une touche de marche est pressée, **l'avatar se tourne vers sa direction de déplacement** (rotation lissée, quelques dixièmes de seconde) ; la marche avant va **dans la direction de la caméra**. La caméra ne traverse ni sol ni mur, comme avant.
- **La présence transmet l'orientation de l'avatar**, pas celle de la caméra : tourner la caméra de 180° sans marcher ne change rien pour les autres visiteurs. Vue subjective et caméra libre sont inchangées. **M** (ou V) change de vue ; en passant à la vue subjective le regard garde la direction de la caméra.

### 7.7 Vol, trois vues, « Aller à »

- **Vol** (`--fly`, défaut ; `--no-fly` le retire de la page et de l'aide) : **Début** décolle ou atterrit. En vol, **Page Haut** (ou **Espace** maintenu, v36) monte et **C** descend (même vitesse que la marche, **Maj** accélère), pas de gravité, les murs bloquent comme au sol, l'avatar ne descend jamais sous le sol des tuiles chargées. Vers une tuile pas encore prête, l'avatar continue (1.16.20 ; avant, il s'arrêtait au bord, comme à pied) ; il ne peut y descendre qu'une fois la tuile chargée. À l'atterrissage la gravité le ramène sur le sol (ou sur un toit). La présence transmet la hauteur normalement. En vol, E déclenche la zone proche comme au sol (v36).
- **Vues** (**V**) : subjective (la vue d'avant) ; **troisième personne** (la caméra tourne autour de l'avatar, à 4 m, se rapproche si un mur est derrière lui, ne passe jamais sous le sol, la souris règle la hauteur) ; **caméra libre** (l'avatar reste sur place, les touches de déplacement et les flèches déplacent et tournent la caméra, **Page Haut** et **C** la montent et la descendent, elle ne traverse pas le sol). En caméra libre, **V** de nouveau rend la main à l'avatar (v36 : **F** quitte la promenade, comme **P**). L'avatar est dessiné avec le même modèle que les autres visiteurs, avec le nom et la couleur du visiteur. La vue est écrite en texte dans le panneau d'aide (v34 : « Vue : troisième personne » et « Mode : à pied » dans le bloc d'état, § 7.38).
- **« Aller à x, y, z »** (panneau d'aide) : mètres, **repère du modèle d'origine en mode tuiles, repère de la page (modèle recentré) en mode GLB unique** (le panneau le dit). Formats : `68.2, 39, -823.3` ; `68.2 39 -823.3` ; `68,2 ; 39,0 ; -823,3` (virgule décimale avec points-virgules). En promenade : téléportation, avec l'attente de la tuile ; en vue globale : la cible se déplace.

### 7.8 Vol

**Page Haut** monte, **Page Bas** descend (en plus de **Espace** maintenu et **C**, v36), sans défilement de la page. **Début** garde la bascule. Quand on descend jusqu'au sol, **l'avatar atterrit tout seul** (le vol s'arrête, la gravité reprend) ; il ne passe jamais sous le sol. Le bouton **« Voler / Atterrir »** de la barre du bas (visible en promenade, absent avec `--no-fly`) bascule le vol ; son état (`aria-pressed`) et la ligne « Mode : … » le disent en texte.

### 7.9 Caméra libre et molette

- **Troisième personne** : la **molette** règle la distance de la caméra (de **1 à 30 m**, **4 m par défaut**, mémorisée dans le navigateur, clé `glb2html_tpsDist`), avec le recul devant un mur et la protection du sol déjà en place. **Fin** remet la caméra derrière l'avatar à la distance par défaut.
- **Caméra libre** : la molette **avance ou recule la caméra le long du regard**, d'un pas proportionnel à la distance caméra-avatar (15 %, au moins 0,5 m et au plus 20 m par cran), jamais sous le sol. La **vitesse des touches** est `max(vitesse de marche, 0,5 x distance caméra-avatar)` m/s, plafonnée à **60 m/s** ; **Maj la multiplie par 3**. **Alt + glisser** fait tourner la caméra autour du point cliqué, qui vient au centre de la vue (1.16.81), et **Alt + molette** s'en approche ou s'en éloigne (1.16.54) ; dans le vide, elle tourne autour de l'avatar, le regard sur lui. **Fin** la remet derrière l'avatar, à 4 m.
- **Vue subjective** : la molette ne fait rien. Dans tous les cas la page ne défile pas en promenade (sur la vue ; l'aide et l'état gardent leur défilement).

### 7.10 Souris libre après Échap

En promenade, quand le pointeur est libéré (Échap, ou perte du focus), la page mémorise **« souris libre »**, écrit « Souris : libre (G ou bouton « Capturer la souris » pour la reprendre) » dans le bloc d'état et **ne redemande plus le verrouillage** : un clic simple, un double-clic (téléportation à l'endroit du curseur) et un clic sur une zone fonctionnent à l'endroit du curseur ; glisser avec le bouton enfoncé tourne toujours la vue. **Capturer** : touche **G** (elle bascule : si la souris est déjà capturée, elle la libère) ou bouton **« Capturer la souris »** (barre du bas ; il ne fait que capturer, un pointeur capturé ne peut pas le cliquer). L'état est remis à zéro à chaque entrée en promenade, mais **un clic ne capture jamais la souris** (après la v52 ; avant, le premier clic la capturait) : la capture est toujours volontaire, par **G** ou par le bouton. Sans capture, glisser avec le bouton enfoncé tourne la vue.

### 7.11 Bouton « Recentrer la vue »

Dans la barre du bas, hors promenade seulement : le bouton **« Recentrer la vue »** remet le cadrage d'ouverture de la région (même centre, même angle, même distance qu'à la fin du chargement). **R** reste le retour à l'arrivée : en vue globale, il centre la vue sur l'arrivée en gardant l'angle et la distance.

### 7.12 Indicateur de course, boussole, fenêtres redimensionnables, touche O

- La ligne **Mode** de la fenêtre Informations / État affiche **« à pied · course »** ou **« en vol · course »** tant que la course est active (touche **Maj** tenue, ou double appui rapide en cours), puis revient à « à pied » ou « en vol ».
- **Boussole** : en haut de la page, au centre, le cap en texte, point cardinal puis degrés (« NE 45° »). C'est l'orientation de l'**avatar** en promenade, de la **caméra** en vue globale. Convention OpenSim : le nord est la direction **-Z** du modèle (z = -y d'OpenSim) ; la rotation de la région (`rotate`) est prise en compte. Lettres : français N, NE, E, SE, S, SO, O, NO ; anglais N, NE, E, SE, S, SW, W, NW. Case **« Boussole »** dans les Réglages visiteur (cochée par défaut, mémorisée). Options de `glb2html.py` : `--compass` / `--no-compass` (config `compass`, défaut activée) et `--north DEGRES` (config `northDeg`, défaut 0) pour un GLB qui ne vient pas d'OpenSim : le décalage est **ajouté** au cap affiché (180 : face à -Z, la boussole indique S). `--update` les applique.
- **Ligne d'état** : le cartouche en bas de l'écran donne l'allure, la vue et la position de l'avatar, ou le point regardé en vue globale. Case **« Ligne d'état en bas de l'écran »** de Réglages, à côté de Boussole et de Flèches à l'écran (1.15.286 ; cochée par défaut, mémorisée).
- **Parenthèses qui palpitent** (1.13.68) : de petites parenthèses « ( ( • ) ) » battent sous le nom d'un avatar **dont tu entends la voix** (la voix de proximité ou privée qui t'arrive réellement), sous le tien en vue à la troisième personne quand tu parles, et **au-dessus de la zone dont tu entends la source** (flux radio ou piste de musique qui joue, volume non nul ; la source qui gagne l'arbitrage). Elles sont cerclées de noir : lisibles sans dépendre de la couleur. `--no-pulse` les retire de toute la région (case « Parenthèses » de l'éditeur) ; il n'y a pas de case côté visiteur. **Limite** : les écrans vidéo n'en ont pas.
- **Fenêtres Aide et Informations** : un **bord droit à tirer** (curseur de redimensionnement, double trait sur le bord) règle la largeur de chacune, de **260 px** à **70 %** de la fenêtre du navigateur ; la largeur est **mémorisée** dans le navigateur. Le texte se reflue et la **hauteur suit le contenu** (la barre de défilement de l'aide n'apparaît que si la fenêtre du navigateur est trop basse : à 260 px de large l'aide demande environ 730 px de hauteur). Les deux fenêtres restent empilées en bas à gauche : quand l'aide perd de la hauteur, elle descend pour rester collée aux informations. Les 440 px / 45 % de la v34 sont les valeurs par défaut.
- Touche **O** : ouvre / ferme la fenêtre **Réglages** (R est déjà pris).

### 7.13 Ce que voit le visiteur : les liens se comportent comme sur le web

Dans le **viewer** (édition), chaque zone non liée garde son **cylindre translucide**, toujours visible, pour la repérer et la positionner (les panneaux aussi) ; une zone liée à un élément y est entourée d'un contour. Rien de tout cela n'est exporté.

Dans la **page exportée** (autonome ou modulaire), il n'y a **aucun cylindre** pour les zones lien web, commande Home Assistant et portail :

| Zone                  | Ce qui est ajouté dans la scène                                                                   | Au survol                                                                                                                  |
| --------------------- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| **liée à un élément** | **rien**                                                                                          | le curseur devient une **main**, l'élément reçoit un léger **contour**, une **infobulle** affiche le nom et la destination |
| **non liée**          | un **marqueur discret au sol** (petit disque plat de 0,4 m, semi-transparent, avec un anneau fin) | même chose : main, infobulle, le marqueur s'éclaircit                                                                      |

L'infobulle donne le **nom** puis la **destination** : l'adresse web pour un lien, « Région : adresse (#arrivée) » pour un portail (« cette région » si la destination est vide), « Commande : nom » pour une commande Home Assistant (l'adresse du webhook n'est **jamais** affichée), le **nom du flux** pour une radio (1.13.2 : celui qui joue si c'est la radio qu'on écoute, sinon le flux retenu (1.13.3) ou le premier ; sans nom, l'adresse du flux). Le **nom** est celui de la langue de la page quand la zone a des `labels` (1.13.5) ; pour un lien, la 2e ligne est le **titre** de la page (`linkTitle`) quand il est écrit, sinon `youtube.com` pour un lien YouTube. Un **clic** suit le lien. Un portail réglé « en marchant dedans » reste sans survol (il se déclenche seul).

Aucun panneau de texte permanent : le nom ne s'affiche qu'au survol, ou quand on est à portée (« clic : … » en bas de l'écran).

**Toujours afficher le nom** (fiche de la zone, **décochée par défaut**) : garde un nom visible en permanence, au-dessus de l'élément ou du marqueur ; pour une zone non liée de forme « panneau », c'est le panneau complet qui est affiché.

*Changement depuis la v23* : les zones non liées de forme « panneau » ne sont plus dessinées dans la page exportée, sauf si **Toujours afficher le nom** est coché.

### 7.14 Marqueurs de zones dans la page exportée

| Option          | Valeur                                  | Effet                                                                                                                                                                                      |
| --------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `--zone-marker` | `dot` (défaut ; `discret` avant la v43) | comportement d'avant : disque plat de 0,4 m semi-transparent et anneau fin                                                                                                                 |
|                 | `range` (`portee` avant la v43)         | **anneau fin et net au rayon réel de la zone**, sans cylindre ; un trait d'un pixel est ajouté à l'anneau plat pour qu'il reste tracé de loin                                              |
|                 | `none` (`aucun` avant la v43)           | aucun marqueur ; la zone reste cliquable et se déclenche comme avant                                                                                                                       |
| `--show-spawns` | (aucune)                                | dessine aussi les **arrivées** : petit disque de 0,3 m et anneau fin au sol. Sans cette option, les arrivées ne sont **jamais** dessinées dans la page exportée (seulement dans l'éditeur) |

Ils concernent les portails et les zones libres (lien web, commande). Réglage dans le viewer : section « Zones » (menu « Marqueur des portails et zones libres », case « Dessiner les arrivées ») ; il figure dans le récapitulatif de la ligne de commande. Config : `zoneMarker`, `showSpawns`.

### 7.15 Zone de survol et de clic des marqueurs

| Option                       | Rayon de la zone de survol / de clic (disque invisible au sol)                                                                                        |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--zone-marker range`        | **le rayon de l'anneau visible** (rayon réel de la zone ; 2 m au moins pour un panneau) : l'infobulle apparaît en survolant l'anneau ou son intérieur |
| `--zone-marker dot` (défaut) | le rayon de la zone borné entre **0,6 m** (comme avant) et **1 m**                                                                                    |
| `--zone-marker none`         | 0,6 m, comme avant                                                                                                                                    |

### 7.16 Infobulle et clic des zones : `--zone-info-dist`

| Option               | Config         | Effet                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--zone-info-dist M` | `zoneInfoDist` | distance, **en promenade**, jusqu'à laquelle l'infobulle, le clic et le **nom affiché** (« Toujours afficher le nom ») des zones fonctionnent. **150 m par défaut depuis la v37** (40 m en v35 et v36), de **5 à 500** (hors bornes : ramené à la borne). Réglable dans le viewer (section « Promenade »), repris dans la ligne de commande. Un nom plus loin que cette distance est masqué en promenade et réapparaît en vue globale |

`glb2html.py --update --zone-info-dist 60` suffit à l'appliquer à une région déjà publiée (§ 9.3).

### 7.17 Repères de portail (cônes) : `--zone-cone`, touche T

Au-dessus de chaque zone qui en a un (voir « Qui a un cône » plus bas), la page dessine un petit **cône pointé vers le bas** (environ 0,35 m de large, 0,5 m de haut, sommet à 2 m au-dessus du centre de la zone ; teinte claire neutre, contour sombre : il se lit sans dépendre de la couleur). Il s'ajoute à `--zone-marker` (il ne le remplace pas). Visible jusqu'à `--zone-info-dist` (150 m par défaut depuis la v37) ; survoler le cône affiche la même infobulle que la zone, avec la **distance** au visiteur (§ 7.18). Depuis la v37 sa **taille apparente est constante** (§ 7.18). **T** affiche ou masque tous les cônes (choix mémorisé). `--no-zone-cone` les masque au départ (config `zoneCone`) ; les arrivées n'ont de cône qu'avec `--show-spawns`. **Qui a un cône (1.12.41)** : dans le **format unifié**, seule une zone qui porte `"cone": true` en a un ; absente ou `false`, pas de cône. Dans l'**ancien format** (zones avec `type`), la clé facultative `cone` (1.10.16) vaut `true` (un cône même pour une zone « au clic ») ou `false` (jamais de cône, même pour un portail) ; absente, l'ancien comportement s'applique : cône pour les portails, les radios, les musiques et les zones « en marchant dedans » ou « les deux ». Un écran vidéo n'a jamais de cône. Elle ne change rien pour les arrivées (`--show-spawns`) ni pour les tableaux, et T masque toujours tous les cônes. Dans l'éditeur du viewer : la liste « Repère (cône) au-dessus de la zone » (selon le déclenchement, toujours, jamais) ; le fichier de zones n'écrit la clé que si le cône est allumé. Référence : `REFERENCE_JSON.md`.

### 7.18 Repère de portail (cône) : taille constante, distance

Le cône garde la **même taille apparente** : son échelle suit la distance à la caméra (distance / 12, entre 1 et 12), sa pointe reste au même point et sa forme ne change pas. Il reste visible jusqu'à `zoneInfoDist`, **150 m par défaut** (plage de 5 à 500). Son infobulle ajoute la **distance au visiteur**, arrondie au mètre et mise à jour quand on bouge : « Portail → château · 120 m » (en vue globale : distance à la caméra).

### 7.19 Arrivée occupée

Quand l'avatar est posé sur un point (ouverture, `#spawn=`, `#pos=`, arrivée par défaut, **R**, portail interne ou vers une autre région, « Aller à »), si un autre visiteur en promenade se trouve à moins de **1 m** (2 m en hauteur), le **nouvel arrivant** est décalé sur le point libre le plus proche : anneaux de 1,2, 2,4 puis 3,6 m, sol à moins de 1 m d'écart de hauteur, aucun mur entre les deux points, aucun visiteur à moins de 1 m. **(Règle remplacée en v37 : voir § 7.20 ; les anneaux sont maintenant autour de l'occupant.)** Si la présence n'est pas encore connectée, le contrôle est refait à la réception de la liste des visiteurs, seulement si l'avatar n'a pas bougé de plus de 0,3 m (on ne déplace jamais quelqu'un qui marche). Sans place libre à moins de 3,6 m, l'avatar est posé à l'endroit demandé. Les visiteurs en vue globale sont invisibles : ignorés.

### 7.20 Arrivée occupée, améliorée

Le point libre choisi est le plus proche de l'**occupant** (et non du point demandé) : anneaux de **1,5, 2,0 puis 3,0 m** autour de lui (16 candidats par anneau), mêmes conditions de sol, de mur et de distance aux autres visiteurs qu'en v36 ; dans l'anneau, le candidat le plus proche du point demandé. L'arrivant est ensuite **tourné vers l'occupant** (le plus proche s'il y en a plusieurs). Une ligne est écrite dans la console du navigateur : « arrivée occupée : décalé de X m (anneau R m) ».

**Depuis la 1.15.93**, le candidat retenu est le plus proche du point situé **1,5 m devant l'occupant** (selon son regard), et non plus du point demandé : celui-ci est presque toujours sur l'occupant, toutes les places d'un anneau étaient donc à égale distance, la première (à l'est) gagnait et l'on arrivait souvent dans son dos. Arrivée dans la région, « Aller à » et Rejoindre (§ 7.71) : **face à face**. Un lien ou un portail qui impose une orientation la garde : arrivée devant l'occupant, tourné comme le lien le dit.

### 7.21 Arrivée par défaut et retour à l'arrivée

Règle exacte, **sans lien** (ni `#spawn=` ni `#pos=`) :

| Situation                                                        | Cadrage de départ (cible de la caméra)                                         | Touche F (sans avoir déplacé la cible) |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------ | -------------------------------------- |
| la région a une arrivée `default`, pas de `--target`             | **la position de cette arrivée**                                               | **son point et son orientation**       |
| la région a une arrivée `default`, `--target` donné              | la cible donnée                                                                | la cible (comme avant)                 |
| pas d'arrivée `default`                                          | la cible (celle de la configuration, ou le centre de l'étendue en mode tuiles) | la cible (comme avant)                 |
| configuration écrite avant la v33 (sans la clé `targetExplicit`) | la cible (comme avant)                                                         | la cible (comme avant)                 |

Avec un lien (`#spawn=`, `#pos=`), le cadrage et la promenade se font à l'arrivée demandée. En mode tuiles, c'est ce point qui sert de référence de chargement au départ.

Le viewer écrit `targetExplicit` à vrai quand la cible de sa caméra n'est pas la cible par défaut (même test que la ligne de commande `--target`). Une arrivée `default` placée dans le viewer ne change donc rien à une page dont tu as cadré la caméra à la main.

**Retour à l'arrivée** : bouton « Retour à l'arrivée (R) » ou touche **R**. En promenade : téléportation à l'arrivée `default` (à défaut : à la cible de départ), avec « Chargement du sol… » si la tuile n'est pas prête, comme un portail interne. En vue globale : la cible et la caméra se déplacent sur ce point (même décalage de caméra).

### 7.22 Copier ma position, « Aller à »

« **Copier ma position** » (panneau d'aide) copie, selon la liste à côté (mémorisée) : **URL** = l'adresse de la page avec `#pos=x,y,z,cap` ; **xyz** = `68.2, 39.0, -823.3` (mètres, point décimal, une décimale) ; **[x, y, z]** (1.12.38) = `[68.2, 39.0, -823.3]`, à coller tel quel dans la clé `pos` d'une zone (`REFERENCE_JSON.md` § 11.4). Le champ « **Aller à** » accepte les deux, ainsi que les formats d'avant ; avec une adresse complète contenant `#pos=x,y,z,cap`, il reprend aussi l'orientation. Depuis la 1.14.4, coller une adresse `#pos=…` dans la barre d'adresse d'une page déjà ouverte (même page, seul le fragment change) déplace aussi l'avatar, sans recharger la page ; une valeur invalide est ignorée.

### 7.23 Copier dans le presse-papiers

Tous les boutons « copier » (lien personnel, lien de ma position, point visé, cible, commande) utilisent `navigator.clipboard.writeText` dans un **contexte sécurisé** (https, localhost), et sinon, **en http sur une adresse publique**, un repli : champ temporaire hors écran, sélection, `document.execCommand('copy')`, suppression. La page affiche **« Copié »** quelques secondes. Si tout échoue, le champ du lien reste **affiché et sélectionné**, avec « Copie impossible : le texte est sélectionné, fais Ctrl+C ».

### 7.24 Fenêtre « Arrivées » (touche L)

Sous la fenêtre **Informations / État**, la fenêtre **Arrivées** liste les points d'arrivée de la région (`default` d'abord, puis par nom ; l'étiquette remplace l'identifiant quand elle existe). Au survol, une bulle rappelle son rôle : liste des points de téléportation disponibles (TP).

- **En promenade**, un clic sur un nom téléporte à cette arrivée.
- **En vue globale**, un clic sur un nom fait entrer en promenade à cette arrivée.
- Sous les arrivées, le groupe **Panneaux de la région** (1.16.25) liste les destinations des téléporteurs de l'OAR (§ 5.29).
- **L** fait tourner la fenêtre comme **H** et **I** : masquée → déployée ; réduite → déployée ; déployée → masquée. Le titre « ▾ Arrivées » la réduit ou la déplie. Les états sont mémorisés dans le navigateur (clés `glb2html_spawn` et `glb2html_spawnFold`).
- Une région sans arrivée n'a pas cette fenêtre ; **L** le dit par un message, et l'aide ne cite pas **L**.

### 7.25 Chat

- **Saisie persistante** : **Entrée** ouvre la saisie, **Entrée envoie et la garde ouverte** (champ vidé), **Échap** la ferme et rend les touches à la promenade. Tant qu'elle est ouverte, les lettres **et les flèches** restent dans le texte (les flèches déplacent le curseur) ; après Échap, les flèches déplacent de nouveau l'avatar. (Jusqu'à la 1.1.8, les flèches déplaçaient l'avatar pendant la saisie.) L'état est écrit dans l'aide. Rien ne change pour qui n'utilise pas le chat.
- **Bloc repliable** (1.11.1) : la touche **B** replie / déplie le bloc de chat (ni délai ni case dans Réglages). Replié, il ne reste rien à l'écran. Un message reçu, l'arrivée ou le départ d'un autre visiteur le déplie, et il reste déplié jusqu'à ce qu'on le replie avec **B** ; **Entrée** le déplie et ouvre la saisie. Le rejeu de l'historique à la connexion ne le déplie pas. Le choix est mémorisé dans le navigateur (clé `web3d.chat.fold`). **Saisie restée ouverte sans le focus** (1.12.20) : après un message envoyé avec **Entrée** (la saisie reste ouverte), un clic sur la scène retire le focus au champ sans le fermer ; **Entrée** lui rend alors le focus, **Échap** la ferme, **B** la ferme et replie le bloc (avant, ces trois touches n'agissaient plus). Écran tactile : « ✕ Fermer » ferme la saisie et replie le bloc. **Hors ligne** (présence non connectée), **Entrée** n'ouvre pas la saisie et écrit « Chat indisponible : hors ligne » dans le chat (réparé en 1.15.109 : avant, une erreur de page et rien d'affiché). **Essayé par Klaatou** (15/11/2026) : la touche B et le dépli à l'arrivée d'un visiteur ; son système et son navigateur ne sont pas notés. **Non essayé** : écran tactile réel.
- **Enregistrer le chat** : bouton sous le chat. Télécharge un fichier texte UTF-8 (avec marque d'ordre des octets, lisible dans le Bloc-notes, fins de ligne Windows) : une ligne `jj/mm/aaaa hh:mm:ss | Nom | texte` par message reçu ou envoyé **depuis ton arrivée**. Tout se passe dans le navigateur : **rien n'est stocké côté serveur pour toi**. Précision : le serveur de présence garde en mémoire les derniers messages d'un salon (`--history`, 200 par défaut depuis la v37) et les rejoue à l'arrivée d'un visiteur ; ils s'affichent mais **ne sont pas dans le fichier** (ils précèdent l'arrivée).
- **Heures (1.14.23)** : bouton « Heures » sous le chat. Il affiche ou masque l'heure devant chaque message (`hh:mm`, ou `jj/mm hh:mm` si le message n'est pas du jour) ; le choix est retenu sur l'appareil. Au survol d'un message, une bulle donne la date complète. L'heure est celle du serveur de présence, y compris pour l'historique rejoué à l'arrivée ; à défaut, l'heure de réception dans la page. Le texte copié n'est pas modifié.
- **Longueur des messages (1.16.100)** : 500 caractères au plus, dans le chat et en privé (200 avant) ; le serveur de présence peut fixer moins (`--max-chat`), et la page suit sa limite. La bulle au-dessus de l'avatar montre le message entier ; un texte long y est écrit plus petit, dans une bulle un peu plus large.
- **Adresses cliquables (1.17.24)** : une adresse `http(s)://` écrite dans le chat ou en privé devient un lien, aussi dans l'historique. Celle d'une région du même site s'ouvre dans le même onglet, comme un portail, avec ton pseudo (**Ctrl + clic** : nouvel onglet) ; les autres s'ouvrent dans un nouvel onglet.
- **Poignée d'agrandissement (1.14.23)** : le petit carré ◤ en haut à gauche du bloc de chat. Glisser vers la gauche et vers le haut élargit le bloc et allonge le journal ; la taille est retenue sur l'appareil, un double-clic rend la taille d'origine. Absente sur écran tactile.
- **Messages privés** (1.12.30 ; clic sur l'avatar : 1.12.31) : dans un salon dont le serveur les accepte (pas `--no-dm`), un visiteur **en promenade** écrit à un autre : **clic sur son pseudo** dans le chat (y compris sur une ligne rejouée de l'historique : la page retrouve alors le visiteur par son pseudo), **clic sur son avatar ou son nom** dans la scène (une question « Écrire un message privé à X ? » évite un clic involontaire), bouton **Message** de la fenêtre « Visiteurs » (§ 7.71, 1.15.92), ou **`/mp pseudo message`** dans la saisie (sans message, `/mp pseudo` ouvre seulement la fenêtre ; la complétion `@` aide). Chaque correspondant a **sa fenêtre flottante** (déplaçable, **–** la réduit, **✕** la ferme). Un MP reçu ouvre sa fenêtre **réduite, qui clignote** (en-tête inversé, sans couleur), sans prendre le focus ni couper la marche ; elle s'agrandit d'un clic sur **–**. **Fermer une fenêtre ne supprime pas son texte** : tout reste dans la page, **sans limite tant que la page est affichée**, et réapparaît à la réouverture (clic sur le pseudo, nouveau MP) ; au plus 8 fenêtres ouvertes à la fois (les plus anciennes se réduisent). **Enregistrer** (dans la fenêtre) télécharge cette conversation en fichier texte UTF-8, comme le chat. **Ignorer** (dans la fenêtre, ou `/ignore pseudo`) masque **les MP, les messages du chat et les bulles** de cette personne ; la liste est gardée **dans ce navigateur** (stockage local `web3d.ignore`), survit au rechargement et à un changement de pseudo, mais pas à un changement de navigateur ni d'identifiant ; **Ne plus ignorer** quelqu'un (1.15.108) : **clic sur son avatar ou son nom** dans la scène (question « Tu ignores X. Ne plus l'ignorer ? », posée même quand le serveur refuse les messages privés, et même s'il est le seul autre visiteur), bouton **Rétablir** de la fenêtre « Visiteurs » (§ 7.71), **Ignorés (n)** d'une fenêtre de message privé (qui liste les personnes et les rétablit), ou `/unignore pseudo` (`/unignore tous` ou `/unignore all` pour tout le monde). Les commandes `/mp`, `/ignore` et `/unignore` sont rappelées dans le groupe Chat de l'aide (H) ; leur réponse (confirmation, pseudo inconnu, mode d'emploi) s'écrit **dans le chat**, en ligne système, et dans le message en haut de l'écran (1.15.109 ; avant, seulement ce message, loin du chat : une testeuse a cru que `/unignore` ne faisait rien). Ce message en haut reste affiché 6 s (4 s avant la 1.15.109). Limites : l'historique rejoué à l'arrivée n'est pas filtré ; un visiteur sans identifiant persistant n'est ignoré que le temps de sa connexion ; le serveur ne garde ni ne journalise le texte des MP (seule la paire expéditeur → destinataire figure dans la console).
- **Pseudo cité** : quand ton pseudo figure dans un message reçu **en mot entier**, sans tenir compte des majuscules, avec ou sans `@` devant (`@alice`, `ALICE,`, `l'alice` oui ; `Alicex`, `Alicia` non), le message est affiché **en gras et précédé de « @ »**, la **bulle de l'auteur clignote** 6 fois (visible 150 ms, cachée 150 ms) et un **bip court** est joué (Web Audio, volume modéré, sans fichier ; seulement après une première interaction avec la page, règle des navigateurs). Trois cases dans « Réglages » : gras, clignotement (cochées par défaut), son (décochée par défaut), mémorisées dans le navigateur. Aucun changement côté serveur. Tout est redondant avec le texte : rien ne dépend de la couleur.
- **Complétion `@`** : quand le texte se termine par `@` suivi de lettres, une liste de **5 pseudos au plus** (visiteurs en ligne dont le pseudo commence par ces lettres) s'affiche au-dessus de la saisie ; **flèches haut et bas** pour choisir (le choix est marqué par `▶`, en gras et en inversé), **Tab ou Entrée** insèrent `@Pseudo ` (Entrée n'envoie pas tant que la liste est ouverte), **Échap** ferme la liste sans fermer la saisie. Liste vide : rien n'est affiché.

### 7.26 Compteur du chat

Le nombre entre parenthèses du titre de l'onglet (« (3) Région ») et du bouton « Chat » compte les messages des autres visiteurs reçus pendant que le chat est fermé ou l'onglet caché (l'historique rejoué à l'arrivée n'est pas compté) ; il revient à zéro **à l'ouverture du chat**, même sans lire les messages (comportement voulu).

### 7.27 Pseudo cité : clignotement continu

Quand un message cite mon pseudo, l'alerte clignote sur **ma page seulement** : une demi-seconde visible, une demi-seconde cachée, sur l'**étiquette du nom de l'auteur** (qui reste même quand sa bulle a disparu), sa **bulle** si elle existe encore, et la **ligne du message** dans le chat. **Sans limite de durée** : le clignotement continue jusqu'à ma première action (touche, clic, mouvement de l'avatar, envoi d'un message), puis tout reste visible. Plusieurs citations avant mon action clignotent toutes. Le texte n'est pas seulement une couleur : l'élément disparaît et réapparaît. (Remplace les 6 clignotements de 300 ms de la v33.)

### 7.28 Pseudo, lien personnel, page de lancement

- **`#name=PSEUDO`** dans l'adresse règle le pseudo (mémorisé dans le navigateur) ; les portails et la carte l'ajoutent déjà.
- Réglages → **« Copier mon lien personnel (à garder SECRET !) »** : sert à retrouver son pseudo réservé sur un autre appareil ou un autre navigateur ; y ouvrir ce lien suffit. Le bouton copie l'adresse de la page avec `#name=PSEUDO&key=CLE`, où CLE est la **clé d'identité du navigateur** (32 caractères hexadécimaux, `glb2html_uid`, celle que le serveur associe au nom réservé). **Ce lien est un secret : quiconque l'ouvre prend l'identité** (le nom réservé). À l'ouverture, une clé au bon format devient celle du navigateur ; si ce navigateur en a déjà une **différente**, un message à l'écran demande confirmation avant de la remplacer. La clé est ensuite **retirée de l'adresse visible**. Une clé au mauvais format est ignorée (et retirée). Aucune modification du serveur.
- **Page carte** (`--map-page`) : champ **« Mon pseudo »** en haut, mémorisé dans le navigateur ; les liens vers les régions reçoivent `#spawn=…&name=PSEUDO`.

### 7.29 Couleur de l'avatar (client et serveur)

Réglages → « Choisir la couleur de mon avatar » : la valeur est mémorisée dans le navigateur et **envoyée dans le message `hello`** (entier de 0 à 0xFFFFFF). `presence_server.py` l'accepte si c'est **un entier entre 0 et 0xFFFFFF** ; sinon (hors bornes, flottant, texte, booléen, null, liste) il la **rejette sans rien dire** et tire une couleur au hasard, comme avant, puis la diffuse comme couleur actuelle. Un ancien client (sans couleur) fonctionne ; un ancien serveur ignore simplement le champ. Depuis la v34, le changement est **envoyé aussitôt** (§ 7.30). **Le nom affiché reste le repère principal** (étiquette au-dessus de l'avatar) ; rien n'est basé sur la couleur seule. La **forme** de l'avatar (quille, humanoïde, robot, animal doux ; masculin ou féminin) se choisit à côté de la couleur : § 7.69.

**À faire côté serveur : relancer `presence_server.py` avec la nouvelle version** (la couleur choisie n'est prise en compte que par la v33 du serveur). Commande type (une seule ligne, à adapter à tes options) :

```
python .\presence_server.py --host 0.0.0.0 --port 8765 --log presence.log --log-days 30 --log-ip raw
```

(Depuis la v37 l'exemple de lancement recommandé est `python .\presence_server.py --log presence.log --log-ip raw --log-days 0` ; voir § 10.21 pour `--log-days 0`, l'historique du chat et les données personnelles.)

### 7.30 Couleur en direct

Changer la couleur dans les Réglages pendant la connexion envoie `{"t":"color","color":N}` (au plus toutes les 300 ms, la dernière valeur part toujours). `presence_server.py` accepte un **entier de 0 à 0xFFFFFF** (sinon ignoré sans rien dire), ignore deux changements à moins de 0,2 s, met le visiteur à jour et diffuse `{"t":"color","id":…,"color":N}` aux autres ; un visiteur qui arrive ensuite reçoit la couleur à jour. L'avatar du visiteur lui-même (vue à la troisième personne) la prend aussi. Compatible : un ancien serveur ignore le message, un ancien client n'en envoie pas. **Relancer `presence_server.py`** pour en profiter.

### 7.31 Sons

Réglages visiteur : zone **Sons** : case générale **« Tous les sons »** (cochée) avec un **volume** de 0 à 100 (50), puis, sous **Avertissements**, quatre cases cochées : « Chat : mon pseudo est cité », « Chat et messages privés : nouveau message » (une note ; pour un message du chat, quand la page n'a pas le focus ; pour un message privé, quand sa fenêtre est réduite ou la page à l'arrière-plan ; pour une demande de conversation vocale privée, toujours ; onglet caché ou autre fenêtre au premier plan ; jamais pour tes propres messages ni pour l'historique rechargé à la connexion ; au plus un bip toutes les 2 s ; si le message te cite et que le bip « cite » est coché, seul celui-là sonne), « Arrivée d'un visiteur » (deux notes montantes), « Départ d'un visiteur » (deux notes descendantes). Les sons sont synthétisés (Web Audio), sans fichier ; les sons d'arrivée et de départ ne concernent que les visiteurs **en promenade** de ton salon (jamais les spectateurs, jamais toi, jamais ceux déjà présents quand tu arrives), au plus un son d'arrivée et un de départ toutes les 2 s. `tests/chat_bip.py` (vrai serveur de présence, faux contexte audio) vérifie le bip des messages. Le navigateur n'autorise le son qu'après une première action de ta part sur la page. Les anciens réglages du bip (clé `sound`) sont ignorés.

### 7.32 Ligne d'état

Une ligne toujours visible donne, sans ouvrir la fenêtre Informations : le **mode** écrit en gras (« Promenade » ou « Vue globale »), puis en promenade l'allure (à pied, en vol, course), la vue (subjective, troisième personne, caméra libre) et la position `x y z` ; en vue globale, la cible. Elle est en bas au centre ; sur un écran de moins de 1361 px de large, et sur un écran tactile, elle passe en haut, sous la boussole (et sous le bloc du pseudo). Aucune information n'y est portée par une couleur.

### 7.33 Flèches à l'écran

Un pavé de 3 x 3 boutons, au-dessus de la ligne d'état, se clique à la souris ou se touche du doigt. **Appui maintenu = touche tenue** : le mouvement dure tant que le bouton est enfoncé.

En promenade (les flèches reprennent les touches du clavier : la marche ne change pas) :

| Rangée | Gauche                               | Milieu                                                | Droite                                      |
| ------ | ------------------------------------ | ----------------------------------------------------- | ------------------------------------------- |
| haut   | tourner à gauche (←)                 | avancer (Z ou W, ↑)                                   | tourner à droite (→)                        |
| milieu | pas de côté à gauche (Q ou A)        | **Courir** : un clic l'allume, un clic l'éteint (Maj) | pas de côté à droite (D)                    |
| bas    | monter, en vol seulement (Page Haut) | reculer (S, ↓)                                        | descendre, en vol seulement (Page Bas ou C) |

En vue globale :

| Rangée | Gauche                   | Milieu                                     | Droite                   |
| ------ | ------------------------ | ------------------------------------------ | ------------------------ |
| haut   | tourner la vue à gauche  | déplacer la vue en avant                   | tourner la vue à droite  |
| milieu | déplacer la vue à gauche | **recentrer la vue** (cadrage d'ouverture) | déplacer la vue à droite |
| bas    | éloigner (−)             | déplacer la vue en arrière                 | rapprocher (+)           |

Déplacer et rapprocher ne font pas la même chose : **déplacer** fait glisser la caméra et le point visé ensemble, à hauteur et distance constantes (le paysage défile, les tuiles se chargent autour du nouveau point) ; **rapprocher / éloigner** garde le point visé et change seulement la distance de la caméra, comme la molette.

Le centre du pavé remplace le bouton « Recentrer la vue » : ce bouton ne revient dans la barre que si les flèches sont cachées. En promenade, la souris capturée (par **G** ou le bouton) ne peut pas cliquer les flèches : **Échap** ou **G** la libère, **G** ou le bouton « Capturer la souris » la reprend.

L'invite de zone et la proposition de rendu léger remontent au-dessus du pavé.
**Pavé déplaçable** (1.11.24) : une **poignée** au-dessus du pavé le déplace en la glissant (souris et doigt) ; un **double-clic** sur la poignée le remet à sa place. La position est gardée par le navigateur (clé `glb2html_padPos`), recadrée si la fenêtre devient plus petite, et incluse dans le fichier de disposition (§ 7.44) : enregistrer, charger, tout comme au premier lancement. **Non essayé** : le toucher sur un vrai appareil.
### 7.34 Cacher ou montrer les flèches

Trois moyens, qui font la même chose et sont retenus par le navigateur : la touche **K** (même place en AZERTY et en QWERTY), le bouton « Flèches (K) » de la barre (« Flèches (K) : cachées » quand elles le sont ; sur écran tactile, le bouton « Flèches » de la colonne), et la case « Flèches à l'écran (K) » des Réglages. Les flèches sont affichées par défaut.

### 7.35 Écran tactile (téléphone, tablette)

La page passe en mode tactile quand le navigateur annonce un écran tactile comme pointeur principal (réglage « Commandes tactiles » : Auto ; Oui force le mode tactile, Non le refuse, par exemple sur un ordinateur à écran tactile). En mode tactile :

- la barre de boutons est remplacée par une **colonne de boutons** en bas à droite : « Promenade » (« Sortir » en promenade), « Sauter », « Voler » (« Atterrir » en vol), « Vue », « Chat » (avec le nombre de messages non lus), « Flèches », « Menu » ; le bouton actif a un bord épais ;
- le **menu** donne : Aide, Informations, Arrivées, Carte des mondes, Retour à l'arrivée (en promenade), Recentrer la vue (quand les flèches sont cachées), **Effacés (n)** et **Modifiés (n)** (en promenade, quand il y en a ; le second pour le créateur seulement : § 7.72 et § 7.74) et **Plein écran** quand le navigateur le permet (pas sur iPhone, où Safari ne l'accorde qu'aux vidéos) ;
- les fenêtres Aide, Informations et Arrivées sont **réduites à l'ouverture** (sans changer le réglage retenu) et ont un bouton **✕** pour les fermer ;
- les flèches sont grandes (56 px), en bas à gauche ;
- en promenade, **glisser le doigt** sur la scène fait regarder autour de soi : on tire le décor (doigt vers la droite, regard vers la gauche) ; une bulle l'explique à la première promenade. En vue globale, les gestes restent ceux d'avant (un doigt : tourner ; deux doigts : déplacer et zoomer) ;
- « Chat » ouvre un vrai champ de saisie (le clavier du téléphone s'ouvre) avec « Envoyer » et « ✕ Fermer » ; flèches et colonne se cachent pendant la saisie ;
- l'écran tourné à l'horizontale est pris en charge : la colonne passe sur deux ou trois colonnes ;
- « Capturer la souris » n'existe pas (rien à capturer au doigt).

Sur un petit écran de téléphone, la page reste chargée : fenêtres et chat peuvent se refermer pour dégager la vue.

### 7.36 Bulles

Chaque bouton de la barre et chaque flèche a une bulle : son rôle et sa touche (la lettre suit la disposition du clavier). Sur écran tactile, **un appui long** (une demi-seconde) montre la bulle ; sur un bouton à action unique, l'appui long ne déclenche pas l'action.

### 7.37 Non testé (v46)

Un vrai téléphone, une vraie tablette, iPhone et iPad, Edge, Windows, le plein écran réel.

**Essayé depuis (03/12/2026)** : un **iPad** (Safari), par une testeuse, dans la région concert : mode tactile, colonne de boutons, promenade, **vol**, tous les mouvements, chat (clavier de la tablette), carte des mondes, passage d'un portail vers PalmIsland. Elle a tout visité. **Reste non essayé** : un téléphone, Edge, Windows, le plein écran (absent sur iPad), le pavé de flèches déplaçable à la poignée (la testeuse ne l'a pas mentionné).

### 7.38 Panneau d'aide sélectionnable et bloc d'état

- Le **texte de l'aide** (touche **H**) se sélectionne à la souris et se copie avec **Ctrl+C**, sans bouton « copier » ; **Ctrl+C n'est plus intercepté** par la promenade (la touche **C** seule continue de descendre en vol). L'aide reçoit la souris : le survol des marqueurs de zones ne marche plus **sous** l'aide, il marche partout ailleurs. Son encombrement est borné (largeur de 440 px au plus et 45 % de la fenêtre, hauteur de 42 % de la fenêtre avec défilement).
- Nouveau **bloc d'état**, séparé de l'aide, en dessous d'elle, avec le texte sélectionnable aussi : `Vue : …` (subjective, troisième personne, caméra libre, ou globale en orbite), `Mode : à pied` / `Mode : en vol`, `Souris : …` (§ 7.10), `Position avatar : x … y … z … · yaw … rad` (le `yaw`, en radians avec 2 décimales, est l'orientation : la même valeur que celle du `yaw` de « Copier ma position » et des zones ; en vue globale, la ligne « Position cible » n'a pas de `yaw`), puis les lignes des tuiles et de la vue d'ensemble. L'aide ne garde que les touches et les réglages.
- **H** masque l'aide seule (l'état reste). **I** masque ou affiche le bloc d'état (choix mémorisé dans le navigateur, clé `glb2html_state`).
- L'étiquette « Vue : troisième personne · au sol » est remplacée par deux lignes : « Vue : troisième personne » et « Mode : à pied ».

### 7.39 Aide en groupes, panneaux repliables

- L'aide est écrite en **groupes courts**, une ligne par groupe, sans phrases : **Déplacement**, **Vol**, **Vue**, **Souris**, **Chat**, **Zones**, **Page** (en vue globale : **Vue globale**, **Promenade**, **Zones**, **Page**). La mention « Ctrl+C copie » et l'explication de la sélection ont disparu ; le texte reste sélectionnable.
- (1.11.1) Dans chaque ligne, le texte avant le premier « : » (touches, gestes) est en **gras** ; les titres de groupes sont en gras et en majuscules. Le groupe **Chat** gagne la ligne « B : replier / déplier le bloc de chat » (§ 7.25) ; « flèches : marcher » remplace l'ancien libellé du déplacement. **Essayé par Klaatou** (15/11/2026).
- L'aide et le bloc d'état ont chacun une **barre de titre** (« ▾ Aide », « ▾ État ») : un clic la **replie** (« ▸ Aide », seule la barre reste) ou la déplie. Le titre dit l'état en texte (flèche et `aria-expanded`), jamais par la couleur. L'état replié ou déplié est **mémorisé dans le navigateur** (clés `glb2html_helpFold` et `glb2html_stateFold`). **H** et **I** continuent de masquer entièrement l'aide et l'état.
- Le bouton « Quitter la promenade (F) » est supprimé (la touche **P** suffit). En vue globale, le bouton s'appelle « Promenade (P) ».

### 7.40 Aide et informations : trois temps

La fenêtre « État » s'appelle **Informations / État**. **H** (aide) et **I** (informations) font tourner la fenêtre : **masquée → affichée déployée** ; **réduite → déployée** ; **déployée → masquée**. Le clic sur la barre de titre réduit / déploie ; l'état (masqué, réduit, déployé) est mémorisé dans le navigateur.

**Croix de fermeture** (1.15.297) : les fenêtres Aide, Informations et Arrivées ont un bouton **✕** en haut à droite, sur ordinateur aussi ; avant, il n'était visible que sur écran tactile. La touche (**H**, **I**, **L**) rouvre la fenêtre. Les cadres À propos, Carte des mondes et Journal des visites ont la même croix en haut, en plus de leur bouton « Fermer ». Essayé : `tests/v46.py`, `tests/v35.py`, `tests/apropos.py`.

### 7.41 Lien « Manuel complet » et bulle du diagnostic

La fenêtre d'aide (**H**) se termine par un lien **« Manuel complet (en ligne) »** vers ce manuel sur GitHub, en français si la page est en français, en anglais sinon (il faut une connexion Internet). Le viewer a le même lien sous le bouton « Copier le diagnostic ». Ce bouton a maintenant une bulle qui explique ce qu'il copie et ce qu'il ne copie jamais.

### 7.42 Bulles des fenêtres

Au survol du titre, chaque fenêtre dit son rôle et sa touche : **Aide** (H), **Informations / État** (I), **Arrivées** (L), puis comment la réduire, la déplacer et la remettre dans sa pile. Le bouton **Réglages** a aussi sa bulle (O).

### 7.43 Fenêtres déplaçables

Les fenêtres **Aide**, **Informations / État** et **Arrivées** se déplacent en **glissant leur titre**. Il y a deux piles :

- **la pile de gauche**, en bas de l'écran : la place d'origine des trois fenêtres ;
- **la pile de droite**, sous le bouton **Réglages** : quand Réglages s'ouvre, elle descend d'autant ; quand il se ferme, elle remonte.

Une fenêtre lâchée sur une pile s'y accroche, à la hauteur où on la lâche. Lâchée ailleurs, elle reste **libre**, exactement où on l'a posée, au-dessus de la vue. Un **double-clic sur le titre** la renvoie à la dernière pile où elle était accrochée (la gauche si elle n'en a jamais connu d'autre). Si la fenêtre du navigateur rétrécit, une fenêtre libre est ramenée dans l'écran ; sa position retenue ne change pas.

Un **clic** sur le titre réduit ou déplie toujours la fenêtre, mais **250 ms après le clic** quand il est fait à la souris : un double-clic ne la replie donc pas. Le bord droit garde son rôle de la v37 (tirer pour changer la largeur) ; la largeur de la fenêtre Arrivées se règle aussi. Le **coin en bas à droite** (1.16.26) règle la largeur et la hauteur des quatre fenêtres Aide, Informations, Arrivées et Son, retenues par le navigateur ; une fenêtre dont le contenu est plus court garde sa hauteur. Dans la pile de gauche, ancrée en bas, la fenêtre grandit vers le haut.

### 7.44 Disposition retenue et fichier de disposition

La disposition (pile ou position de chaque fenêtre, ordre dans les piles) est retenue par le navigateur (clé `glb2html_layout`), avec les états ouvert / réduit et les largeurs. Elle dépend du navigateur et de l'adresse de la page.

Dans **Réglages**, rubrique **Disposition des fenêtres** :

- **« Enregistrer la disposition »** télécharge un fichier `disposition.json` (dossier Téléchargements, ou l'emplacement que le navigateur demande) ;
- **« Charger une disposition »** ouvre le choix de fichier et applique le `.json` choisi aussitôt, sans recharger la page. Un fichier qui n'est pas une disposition est refusé et rien ne change ;
- **« Tout comme au premier lancement »** (1.15.286 ; « Disposition d'origine » avant) remet les fenêtres (Aide, État, Arrivées et Son, § 7.66) dans la pile de gauche, le pavé de flèches, Réglages, Qualité et Affichage à leur place, efface les largeurs et les tailles, et **rouvre ce qui a été fermé ou replié** : aide, informations, cartouches Qualité et Affichage, boussole, flèches, ligne d'état, à propos. Les autres réglages ne changent pas.

Une page web ne peut pas écrire d'elle-même dans un fichier choisi à l'avance : l'enregistrement passe donc par un téléchargement.

### 7.45 Rendu léger

Sans carte graphique (rendu logiciel, par exemple « Microsoft Basic Render Driver » dans Edge), ou sur une très grosse région, chaque image coûte cher et la page répond lentement. Le **rendu léger** allège l'image : moins de pixels calculés, moins d'images par seconde et, en vue globale, la vue d'ensemble seule.

**Propositions d'effets (1.12.28)** : quand la page propose le rendu léger ou les reflets, elle ne pose plus la question d'office : une **icône clignotante** (✦, noir et blanc, fixe si le système demande moins de mouvement) apparaît en haut à droite, à côté de « Réglages ». Un clic sur l'icône affiche la ou les questions (Oui / Non), qui se comportent comme avant. Réglages > **« Propositions d'effets : icône clignotante / message »** (retenu sur l'appareil) : « message » affiche les questions tout de suite, sans icône.

**Cartouche « Qualité » et fusion des éléments (1.14.22)** : en haut à droite, sous « Réglages », un cartouche regroupe les trois réglages qui allègent ou alourdissent l'image, appliqués en direct : **Haute résolution**, **Rendu léger** et **Fusion des éléments** (survol d'une ligne : bulle d'explication). Une ligne chiffre le résultat : appels de dessin, triangles, images par seconde. La **fusion** réunit au chargement les éléments opaques qui partagent une matière, par cellules de 16 m : l'image ne change pas, mais le nombre d'appels de dessin baisse (sur les régions de démonstration : de 3 493 à 991 pour la salle de concert, de 1 469 à 689 pour PalmIsland, sans effet sur ShowRoom3D). Les éléments transparents ou invisibles, les zones, les noms ignorés de la promenade et les régions en tuiles ne sont pas touchés ; décocher la case rend l'état d'origine. Le **rendu léger** inclut la fusion. Le cartouche est ouvert à la première visite, puis replié ; la croix **×** (dans le cartouche ouvert) le retire, et Réglages > **« Afficher le cartouche Qualité »** le rétablit (retenu sur l'appareil, région par région). La fusion est aussi dans Réglages. Si la page est lente en mesure (plus de 50 ms par image), la proposition de rendu léger est faite même avec une carte graphique.

**Décor détaillé (1.16.21)**, dans le même cartouche, pour une région en tuiles : **Normal** (200 Mo et 8 millions de triangles de tuiles, comme avant), **Loin** (le double) ou **Très loin** (le triple). Plus loin demande plus de mémoire graphique. Par défaut : Loin sur un ordinateur d'au moins 8 Go de mémoire, Normal ailleurs et en rendu léger. Le choix est retenu par le navigateur. Une région dont le créateur a baissé `tileMaxMB` ou `tileMaxTriangles` garde ses limites.

**Précisions sur le cartouche (1.14.24 à 1.14.30)** : décocher « Rendu léger » (cartouche ou Réglages) remet la résolution, le plafond d'images, la vue d'ensemble seule et l'anticrénelage aux valeurs normales, mais **laisse la fusion telle qu'elle est** (la cocher l'active toujours, comme le dit la bulle). Les bulles du cartouche s'ouvrent au survol ou au focus clavier, jamais pour le focus laissé par un clic de souris. Dans la ligne de mesure, les images par seconde (ou « image fixe ») passent sur leur propre ligne. **Réglages ne dépasse plus de l'écran** : le bouton, le cartouche et le panneau forment une colonne limitée à la hauteur de la fenêtre, et le panneau défile à l'intérieur.

**Lumières (1.15.9, 1.15.101)** : les projecteurs des zones `light` (§ 5.25), les lumières de l'OAR et l'éclat des objets fullbright (§ 5.26) sont éteints en rendu léger. Si la région en a, le cartouche gagne une case **« Lumières »** (« Projecteurs » avant la 1.15.101) qui les allume ou les éteint dans les deux modes (décochée en rendu léger, cochée sinon). Une région qui n'en a pas voit le même cartouche qu'avant.

**Cartouche « Affichage » (1.16.39)** : sous le cartouche Qualité, replié au départ.

- **Repères à travers les murs** : une case par genre (portails et téléporteurs, portes, lampes, véhicules, sièges), **toutes décochées au départ**. Une case n'est là que si la région a ce genre d'objet. Cochée, elle pose sur l'image le signe, le nom et la distance des **30 repères les plus proches**, tous genres confondus ; une étiquette qui en couvrirait une plus proche se réduit à son signe. Dans une région en tuiles, les sièges ne sont connus que dans les parties chargées ; les autres genres se voient de loin. Le choix est retenu par le navigateur, pour toutes les régions.
- **Cônes des zones (T)** : rien ne change ; les zones dont la clé `cone` est vraie montrent le leur dès l'arrivée.
- **Sons** et **Zones cliquables** (1.16.44) : deux genres de repères de plus. Les sons : ambiance, musique et radio ; un son coupé le dit. Leur repère au sol suit la même case : décochée, comme au départ, il est caché et ne se clique plus (1.16.101). Un clic sur le repère d'un son d'ambiance le coupe ou le remet pour tous. Les zones cliquables : liens, commandes, images avec lien, écrans vidéo, et depuis la 1.16.45 feux, fumées, fontaines et objets qui changent d'image ; un clic sur le repère d'un feu l'éteint ou le rallume.
- **Tous** et **Distance** (1.16.47) : la première case coche ou décoche tous les genres de repères ; le curseur ne montre que ceux à cette distance au plus (de 5 à 300 m, dernier cran : sans limite). Les 30 plus proches restent le maximum. Choix retenus par le navigateur.
- **Clic long sur un repère** (1.16.47) : un petit menu avec **S'approcher** : l'avatar se place devant, tourné vers lui, à la place la plus dégagée d'où on le voit. Depuis la vue globale, la promenade commence là. Pour un son, le créateur a aussi **Effacer** (§ 7.72). Le clic long marche aussi sur le rond ou le cône d'un son.
- **Éteindre tous les feux** ou **Rallumer tous les feux** (1.16.44) : tout visiteur peut le faire (1.16.57 ; avant, le créateur seul), et l'effet vaut pour tous.
- **Affichages** : les cases de la zone du même nom dans Réglages (§ 7.48), toujours d'accord avec elles.
- **Reflets métalliques** (1.16.42) : force en cours et nombre de matériaux métalliques chargés ; la case les allume ou les éteint. C'est le même réglage que le curseur de Réglages.
- **Écran propre** : tout disparaît sauf la région (cônes et repères compris), le clavier et la souris marchent toujours. **Échap** ramène les boutons, comme un **appui long** au doigt, ou la touche Entrée quand elle ouvre le chat ; sinon ils reviennent seuls après 30 s (réglable : 10 s, 30 s, 60 s, 300 s, jamais).
- La croix masque le cartouche ; Réglages > Affichages > **« Cartouche « Affichage » »** le rend.

**Fenêtres Qualité et Affichage (1.16.39)** : les deux se déplacent en glissant leur titre, s'agrandissent ou se réduisent par le coin en bas à droite, et reviennent à leur place d'un double-clic sur le titre. Place et taille sont retenues par le navigateur et par le fichier de disposition (§ 7.44). **Non essayé** : Windows, Edge, écran tactile réel.
**Scripts et objets OpenSim (1.15.239, zone de Réglages depuis la 1.15.286)** : une case par animation reprise de l'OAR : **« Textures animées »** (animations de texture par vignettes, `--anim-play`), **« Objets qui tournent »** (§ 3.4, 1.15.238), **« Flammes qui vacillent »** (§ 5.26), **« Particules »** (§ 3.4, 1.15.243), **« Prims souples »** (§ 3.4, 1.15.261), **« Mouvements programmés »** (§ 3.4, 1.15.269), **« Portes qui s'ouvrent »** (§ 5.28, 1.15.272) et **« Textes flottants »** (§ 3.4, 1.15.263). S'y ajoutent **« Murs qui arrêtent la lumière des lampes et des projecteurs »**, la force et le nombre des lumières de la région, et le corps des projecteurs (§ 5.25, § 5.26). Une case n'apparaît que si la région a de quoi l'utiliser (en tuiles, à mesure qu'elles arrivent), et la zone est cachée quand il n'y en a aucune. Toutes sont cochées par défaut ; **le rendu léger les décoche** (sauf « Textes flottants » et « Portes qui s'ouvrent ») et le décocher les recoche. Décocher une case remet la texture sur sa vignette de repos, l'objet dans sa position du fichier, la flamme à son intensité de base ou la prim souple droite, et la page ne redessine plus pour elle. Le choix est retenu par le navigateur pour tout le site, avec les réglages du rendu léger. La case « Textures animées » commande aussi les défilements, rotations et zooms continus de texture (§ 3.4, 1.15.241).

Dans **Réglages**, la case **« Rendu léger »** se trouve sous **« Haute résolution »**. La cocher applique les valeurs préconisées ; la décocher rend les valeurs normales de la page. Le choix est retenu par ce navigateur, pour cette région.

### 7.46 Réglages fins

Le bouton **« Réglages fins… »**, à côté de la case, ouvre une petite fenêtre à gauche de Réglages ; elle se cache quand Réglages se ferme. Chaque réglage s'applique aussitôt, que la case soit cochée ou non :

| Réglage                            | Normal                                    | Préconisé | Effet                                                                 |
| ---------------------------------- | ----------------------------------------- | --------- | --------------------------------------------------------------------- |
| Résolution du rendu                | 100 %                                     | 50 %      | moins de pixels calculés ; le navigateur agrandit l'image, plus floue |
| Images par seconde (au plus)       | sans limite                               | 15        | laisse du temps au navigateur entre deux images (fenêtres, clavier)   |
| Vue globale : vue d'ensemble seule | non                                       | oui       | hors de la promenade, aucune tuile détaillée n'est chargée            |
| Rayon des tuiles détaillées        | celui de la page (`--tile-radius`, 150 m) | 80 m      | moins de tuiles autour de l'avatar                                    |
| Anticrénelage                      | oui                                       | non       | bords lissés ; pris au prochain chargement de la page                 |

Les deux réglages de tuiles n'apparaissent que sur une région en tuiles. **« Valeurs préconisées »** remet les cinq valeurs de la colonne « Préconisé ». **« Valeurs d'origine »**, en bas de Réglages, remet aussi le rendu léger aux valeurs de la page, les reflets métalliques à 0 % et la proposition des reflets (§ 7.65). Les valeurs préconisées sont une estimation : elles n'ont pas été mesurées sur Edge en rendu logiciel.

Avec la vue d'ensemble seule, les tuiles détaillées se chargent quand on entre en promenade et repartent quand on en sort. Les zones liées à un objet d'une tuile ne sont donc visibles qu'en promenade.

### 7.47 Proposition automatique

Quand la page voit un rendu sans carte graphique (« Basic Render Driver », « SwiftShader », « llvmpipe »), un message en bas de l'écran, au-dessus des boutons, propose d'activer le rendu léger : **Oui** applique les valeurs préconisées, **Non** garde le rendu normal. La question n'est posée qu'une fois ; on change d'avis dans Réglages.

### 7.48 Fenêtre Réglages : zones, bulles, place et taille (1.15.280, 1.15.286)

Les réglages sont rangés en **zones encadrées** :

- **Qualité et fichiers** : haute résolution, rendu léger et ses réglages fins, fusion, reflets métalliques, propositions d'effets, export compressé ;
- **Affichages** : boussole, flèches à l'écran, ligne d'état, cartouches Qualité et Affichage, nuit, numéros des zones image, à propos ;
- **Scripts et objets OpenSim** : animations reprises de l'OAR, murs et lumières de la région (§ 7.45) ;
- **Mer** : visible, animée, vagues, hauteur ;
- **Sons** : tous les sons et leur volume, sources (radio, musique, vidéos), ambiance, avertissements ;
- **Avatar** : couleur, forme, lien personnel ;
- **Chat** : nombre de messages gardés, pseudo cité ;
- **Commandes et langue** : clavier, commandes tactiles, langue ;
- **Disposition des fenêtres** : enregistrer, charger, tout comme au premier lancement (§ 7.44).

Une ligne n'apparaît que si la région en a l'usage, et une zone vide est cachée. **« Valeurs d'origine »** est en bas de la fenêtre.

- **Bulles « ? »** : au bout de chaque ligne, une explication s'ouvre au survol, au clic ou au doigt. Cliquer sur le « ? » ne change pas la case.
- **Place** : la fenêtre se déplace par son titre.
- **Taille** : tirer le coin en bas à droite. Deux colonnes si la fenêtre est assez large, sinon une seule, avec des ascenseurs si besoin : une petite fenêtre laisse voir l'effet des réglages dans la région.
- La place et la taille sont gardées par le navigateur (`glb2html_optsPos`, `glb2html_optsSize`) et par le fichier de disposition. **Double-clic sur le titre** : place et taille d'origine.
- **Essayé** : `tests/reglages_fenetre.py` et `tests/reglages_zones.py`, dans les cinq langues, avec une taille de téléphone. **Non essayé** : un vrai écran tactile.

### 7.49 Langue de la page

Toute l'interface (aide, réglages, informations, invites, messages de chargement et d'erreur, chat, carte, page « carte des mondes », viewer) existe en **français** et en **anglais** (complets) en **italien**, en **allemand** et en **espagnol** (traductions faites par Claude, non relues par des locuteurs natifs ; les outils Python n'ont aucune de ces trois langues, voir § 7.50). Réglage visiteur **« Langue / Language »** : **Auto** (la première langue de `navigator.languages` qui est disponible, sinon l'anglais), puis chaque langue disponible. Changer la langue recharge la page. Le paramètre **`#lang=en`** (ou `#lang=fr`, `#lang=it`, `#lang=de`, `#lang=es`, `#lang=auto`) dans l'adresse est prioritaire et mémorisé ; il se combine avec `#spawn=`, `#pos=`, `#name=`. Les textes que **tu** saisis (noms de zones, panneaux, pseudos) ne sont jamais traduits.

### 7.50 Langue des outils Python : `--lang`, `WEB3D_LANG`

`glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `extraire_batiments.py`, `iar2oar.py`, `diag_carte.py`, `oars2site.py`, `renommer_region.py`, `ou_est.py`, `verif_radios.py`, `config_regions.py`, `web3d_gui.py` et `presence_server.py` (et `glb-stats.py`, utilisé par `glb2tiles.py`) affichent leurs messages, leurs avertissements, leurs erreurs et leur aide (`--help`) en français ou en anglais. **Choix de la langue** : `--lang fr`, `--lang en` ou `--lang auto` (par défaut) ; sinon la variable d'environnement `WEB3D_LANG` ; sinon la langue du système ; sinon l'anglais. `--lang` l'emporte sur `WEB3D_LANG`. Les options elles-mêmes (`--budget`, `--exclude`…) et les commandes de modération du serveur (`liste`, `ejecter`, `bannir`, `bans`, `debannir`, `aide`) ne changent pas de langue. Les fichiers de sortie (JSON, journaux des outils) gardent leurs clés ; les journaux sont écrits dans la langue choisie. **Les outils existent en français, en anglais, en italien, en allemand et en espagnol** : `--lang it`, `--lang de`, `--lang es`, ou un système dans l'une de ces langues (depuis la 1.14.3, les 1052 clés `py.*` sont traduites ; l'italien, l'allemand et l'espagnol sont des traductions de Claude, non relues par des locuteurs natifs ; une clé absente retombe sur l'anglais, puis sur le français).

**Fichiers autonomes** : `build.py` intègre les textes de `src/i18n/*.json` (clés `py.*`) dans chaque outil de `dist\` (seulement les textes de cet outil et les textes communs, depuis la 1.4.10) : un outil copié seul sur une autre machine garde toutes ses langues (c'est un choix de fabrication). Depuis les sources (`tools\`, `src\`), les outils lisent `i18n_py.py` et `i18n\` à côté d'eux ou dans `src\`. Ajouter une langue : § 7.51, aucun code à modifier. Une nouvelle option d'un outil doit avoir sa clé `py.*` dans **les deux** fichiers (`python tests/i18n.py` le vérifie) ; `python build.py` refait `docs/REFERENCE_OPTIONS.md` (comme `python gen_reference.py`, à la main ; français puis anglais dans chaque case « Effet »), `python tests/doc_options.py` vérifie qu'aucune option n'y manque et qu'aucune description n'est vide.

### 7.51 Ajouter une langue (sans toucher au code)

1. Copie `src/i18n/en.json` en `src/i18n/<code>.json` (le code est celui de `navigator.language` : `de`, `es`, `pt`…).
2. Traduis les **valeurs** (jamais les clés). `_name` = le nom de la langue dans cette langue (« Deutsch »). `{0}`, `{1}`… sont des marqueurs à garder tels quels (ils peuvent changer de place) ; les clés qui finissent par `.one` / `.other` (pluriel) peuvent aussi avoir `.zero`, `.two`, `.few`, `.many` si ta langue le demande. Une clé absente est remplacée par l'anglais, puis le français, puis la clé elle-même : une traduction partielle fonctionne (c'était le cas des clés `py.*` de l'italien, de l'allemand et de l'espagnol avant la 1.14.3).
3. Les clés commençant par `page.`, `core.`, `viewer.`, `map.` et `common.` sont celles des pages et du viewer ; celles qui commencent par `py.` sont celles des outils Python (`--lang`, § 7.50).
4. Fabrique avec `python build.py` (le dossier de langue se choisit avec `--i18n DOSSIER`) : la liste « Langue / Language » propose la nouvelle langue, les pages et les outils de `dist\` l'embarquent. Aucun code à modifier. `python tests/i18n.py` vérifie les fichiers de langue : le français et l'anglais ont **exactement les mêmes clés** ; une autre langue peut être incomplète mais n'a **aucune clé inconnue du français**, aucune valeur vide, un `_name` et **les mêmes marqueurs** que le français pour les clés qu'elle traduit ; aucune clé inutilisée dans le code.

### 7.52 Paramètres du lien après `#`

Le séparateur est **`&`** ; **`#` est aussi accepté** : `#name=Klaatou&lang=en` et `#name=Klaatou#lang=en` sont équivalents (`name`, `lang`, `spawn`, `pos`, `key`). Une seule fonction (`hashParams`) lit le lien dans la page, la coquille et la page carte.

### 7.53 Bouton « Copier le diagnostic »

En bas de la fenêtre **Informations / État** (touche **I**), le bouton **« Copier le diagnostic »** copie dans le presse-papiers un texte à coller tel quel dans une conversation d'aide : il remplace les relevés de la console F12. Le bouton reste visible quand la fenêtre est réduite ; il ne garde pas le focus (Espace et Entrée restent à la promenade et au chat). Le même bouton est en haut du panneau du viewer (`glb-viewer.html`). La fenêtre **État** affiche aussi la ligne **« Version : page X · configuration Y »** : X est la version de la page (celle d'`index.html` pour un site à coquille, de `glb2html.py` pour une page autonome), Y la clé `version` de `NOM.config.json`, écrite à la préparation de la région : elle ne change pas quand on remplace `index.html`. (La fenêtre Aide affichait avant cette seconde version sous le nom « glb2html », ce qui trompait.)

Le texte contient : la version du code (et celle de la configuration de la région si elle diffère), la date, la durée depuis l'ouverture, l'adresse de la page, la langue, le clavier, le navigateur, la taille de la fenêtre, la carte graphique vue par WebGL, le rendu de la dernière image (triangles, appels de dessin, géométries, textures), la mémoire JavaScript (Chrome et Edge seulement), les tuiles (prêtes, en cours, en échec) et leurs durées (première et dernière prêtes, médiane et maximum par tuile), les lignes affichées dans la fenêtre Informations / État, l'état de la présence, puis **les 10 dernières erreurs et avertissements** de la page (erreurs non attrapées, promesses rejetées, `console.error`, `console.warn`, fichiers qui ne se chargent pas).

**Rien de privé** : l'hôte de la page et de tout serveur est remplacé par `ADRESSE`, les adresses IP aussi ; la partie `#` de l'adresse (pseudo, clé) n'est jamais copiée.

Depuis la 1.10.9, un clic copie le texte **et l'affiche dans une fenêtre « Diagnostic »**, au centre de l'écran : texte sélectionnable en lecture seule, message de copie en haut, croix ou Échap pour la fermer ; un nouveau clic la rouvre et met le texte à jour. Depuis la 1.10.10, sa largeur suit le contenu (820 px au plus, 90 % de l'écran), la hauteur de la zone de texte aussi (80 % de l'écran au plus), elle se redimensionne dans les deux sens (coin en bas à droite) et les lignes longues sont repliées. Si le navigateur refuse la copie (page en `http://` hors `localhost`), le message le dit et le texte est sélectionné dans la fenêtre : **Ctrl+C**. La fenêtre cache le centre de l'écran : la fermer avant de regarder l'image de la page. Le texte contient aussi la ligne « Reflets métalliques » (§ 7.65). Une page fabriquée avec `--no-walk` n'a pas de fenêtre Informations / État, donc pas de bouton.

### 7.54 Diagnostic (v42)

« Copier le diagnostic » ajoute deux lignes : les réglages du rendu léger en cours, et le nombre d'images rendues par seconde sur les 5 dernières secondes, avec ce qui force le rendu continu (mer animée, autres visiteurs, promenade, tuiles en chargement ; « rien » quand la page ne redessine qu'à la demande).

### 7.55 Diagnostic (v45)

« Copier le diagnostic » ajoute la ligne « Connexion de présence » : la connexion s'est-elle ouverte (oui ou non), dernier code de fermeture et dernière raison. Les adresses restent remplacées par `ADRESSE`.

### 7.56 Diagnostic (v46)

« Copier le diagnostic » ajoute la ligne « Commandes tactiles » : mode tactile oui ou non, réglage, écran tactile détecté, nombre de points de contact.

### 7.57 La page dit pourquoi la présence s'est coupée

Quand la connexion au serveur de présence se ferme, la ligne de présence (fenêtre Informations / État, panneau du viewer) ne dit plus toujours « serveur injoignable » : elle donne ce que le navigateur sait.

- **la connexion ne s'est jamais ouverte** : « connexion jamais établie (adresse, port ou pare-feu à vérifier) » ;
- **la connexion s'était ouverte, puis le serveur ou le réseau l'a coupée** : « connexion ouverte puis fermée (code N) », suivi de la raison envoyée par le serveur quand il en donne une ;
- **le navigateur a refusé de créer la connexion** (page en https avec une adresse `ws://`, ou port interdit) : « refusé par le navigateur ».

Limite : le navigateur ne donne jamais la cause d'une connexion qui ne s'ouvre pas (code 1006, sans raison). La page ne peut donc pas distinguer un nom introuvable, un port fermé, un pare-feu ou un blocage du navigateur ; seul un serveur qui coupe une connexion déjà ouverte fournit un code et une raison.

### 7.58 Essais de connexion à la présence

Quand la page n'arrive pas à joindre le serveur de présence, elle réessaie à intervalles croissants (1,5 s, 3 s, 4,5 s, jusqu'à 15 s). Elle **s'arrête maintenant** : après **5 essais** si la connexion ne s'est jamais ouverte (adresse fausse, serveur éteint, pare-feu), après **12** si elle s'était ouverte puis a été perdue (redémarrage du serveur). La cartouche du pseudo dit alors « essais arrêtés : recharge la page pour réessayer ». Un nouveau passage en promenade refait un essai. Les nombres sont les constantes `PRES_TRIES_NEVER` et `PRES_TRIES_LOST` de `core.js`.

### 7.59 Navigateurs

Essayé dans Chromium (`tests/v45_lib.py`). **Firefox : Klaatou a essayé l'affichage des régions et des cartes (12/11/2026) ; un tiers (NightshadeCeres) a aussi rapporté que la région s'affiche (Firefox 159.0.1, macOS Ventura 13.7.8, paquet `region-simple`) ; le reste n'a pas été essayé dans Firefox. Non essayé : Safari.** Le fichier `tests/essai_importmap.html` (à ouvrir dans le navigateur ; résultat écrit en toutes lettres) vérifie qu'un navigateur accepte une table d'import construite par un script ; si l'essai échoue dans un navigateur, la coquille ne démarre pas dedans.

### 7.60 Quand WebGL est indisponible

Quand le navigateur refuse de créer le contexte WebGL (accélération matérielle coupée : Edge et Chrome récents ne se replient plus sur le rendu logiciel), la page de région et le viewer affichent un message avec les pistes, au lieu de rester sur « Chargement… » :

- ouvrir la page dans Firefox ;
- ou lancer Edge avec l'option `--enable-unsafe-swiftshader`, de préférence dans un profil réservé à ces pages : `Start-Process msedge -ArgumentList "--enable-unsafe-swiftshader","--user-data-dir=C:\EdgeWebGL",ADRESSE` (essayé le 30/10/2026 : les régions s'ouvrent) ;
- ou réactiver l'accélération matérielle.

Pour vérifier : `edge://gpu` (ou `chrome://gpu`), ligne WebGL. Test (Chromium sans WebGL) : `tests/webgl_absent.py`. Non essayé ici : Windows, carte graphique.

### 7.61 Pointeur : le nom du bâtiment

L'étiquette de la clé `names` (`--names`) et le panneau « Visé » du viewer donnent en gras le nom de l'**objet racine**, c'est-à-dire le plus haut ancêtre nommé : le nom du bâtiment. Le sous-élément est en petit (« élément : … »). Avant, le sous-élément était en gras. Les enveloppes techniques (modèle, tuiles, vue d'ensemble) sont ignorées. Le chargeur three.js remplace les espaces des noms par `_` et numérote les doublons ; l'étiquette montre le nom d'origine du fichier. Les noms utilisés par les zones (champ `mesh`) ne changent pas. Le guide du trou (« Afficher le guide du trou (non exporté) ») est décoché par défaut ; une valeur déjà enregistrée dans un fichier de réglages garde la priorité. Test : `tests/pointeur_objet.py`. **Non essayé** : l'étiquette en mode tuiles.

### 7.62 Icône « Réalisé avec Web_3d » (1.6.13)

Tout en bas à droite de la page (en vue globale comme en promenade) et de la carte (`carte.html`, § 9), une petite icône carrée (32 px, pas plus haute que les boutons de la page) porte le logo de Web_3d. Au survol ou au focus clavier, une bulle dit « Réalisé avec Web_3d : voir le projet sur GitHub » ; un clic ouvre `https://github.com/Klaatou/Web_3d` dans un nouvel onglet (`noopener`). Le chat est placé juste au-dessus ; sur écran tactile, la colonne de boutons remonte aussi et l'icône se cache quand la saisie du chat occupe le bas de l'écran. L'image est le fichier `src/credit.png` (PNG carré de 64 px), intégré à la page et à la carte par `python build.py` (jeton `__CREDIT_ICON__`) : **pour changer le logo, remplace ce fichier et refais le build**. Le même PNG sert d'icône d'onglet par défaut des pages (§ 6.9). **Retirer l'icône (1.10.13).** `glb2html.py --no-credit` (défaut `--credit`) écrit `"credit": false` dans la configuration de la région : la page n'ajoute pas l'icône (la clé n'existe que dans ce cas). Pour une région déjà publiée : `python glb2html.py --update -o NOM.html --shared-shell index.html --no-credit` (`--update` sans option garde le choix, `--update --credit` le retire), ou `"credit": false` ajouté à la main dans `NOM.config.json`. Pour la carte : `--map-page FILE --no-credit` (carte autonome) ; pour `carte.html` hébergée, `"credit": false` à la racine de `regions.json`, qui doit alors être l'objet `{"credit": false, "regions": [ ... ]}` (`REFERENCE_JSON.md` § 11.6). Seule l'icône du coin est retirée : le lien texte « Réalisé avec Web_3d » du pied de la carte reste. Le temps pendant lequel l'icône reste visible avant son retrait, au chargement de la configuration, n'est pas mesuré. Elle n'est pas dans `glb-viewer.html` (l'éditeur). Essayé : Chromium sous Linux (`tests/credit.py` : lien, forme, place, bulle en français et en anglais, chat au-dessus, promenade, écran tactile simulé, carte, sans icône avec `credit: false`, `--update` et `--map-page`). Non essayé : Windows et Edge, Firefox, Safari, un vrai écran tactile.

### 7.63 Bouton « Promenade (P) » qui clignote (1.8.5)

En vue globale, si le visiteur ne fait rien pendant **8 secondes** (ni souris, ni molette, ni clavier, ni toucher), le bouton « Promenade (P) » clignote pour montrer qu'on peut entrer dans la région à pied : fond et texte alternent entre noir sur blanc et blanc sur noir, un cycle de 1,2 s (moins de 3 éclats par seconde), sans dépendre de la couleur. La moindre action arrête le clignotement ; 8 secondes d'inactivité le relancent. Une fois entré en promenade, le bouton ne clignote plus jusqu'au rechargement de la page. Si le système demande un mouvement réduit (`prefers-reduced-motion`), il ne clignote pas : sa bordure devient épaisse. Le délai de 8 secondes est une estimation, la constante `IDLE` de `src/template.html` ; rien ne se règle dans la page. Sur écran tactile la barre de boutons est masquée : aucun effet. Le libellé reste « Promenade (P) ». Test : `tests/bouton_promenade.py`. **Non essayé** : Edge, Windows, écran tactile réel.

### 7.64 Lien Discord dans la fenêtre d'aide (1.8.5)

La fenêtre d'aide (**H**) se termine par le lien « Discord (questions, aide, nouveautés) » vers le serveur Discord du projet (nouvel onglet), après le lien « Manuel complet (en ligne) » et, s'il existe, le lien « Aide des visiteurs ». Il est dans toutes les pages générées ; son texte est la clé `page.help.discord`, en français et en anglais. Test : `tests/bouton_promenade.py`.

### 7.65 Reflets métalliques (1.10.7 à 1.10.11)

Un matériau métallique (`metalness` supérieure à 0,05 : les métaux PBR d'OpenSim, mais aussi tout matériau sans `metallicFactor`, que le glTF tient pour métallique ; et les matériaux **brillants** des anciens OAR : sur PalmIsland, 27 matériaux portent un `metallicFactor` de 0,25, 0,5 ou 0,75 écrit dans le GLB, la page les compte même si la région n'a aucun matériau PBR) ne reçoit pas la lumière d'ambiance : il ne reflète que son environnement, que la scène n'avait pas. Les métaux paraissaient donc plus sombres dans la page que dans Blender (mesuré, Chromium : une sphère grise métallique de rugosité 0,7, vue de dessus, donne 52 sur 255, la même non métallique 249). La page crée un petit environnement (ciel, horizon clair, sol chaud, un point lumineux, filtré une seule fois) et ne le donne qu'aux matériaux métalliques ; le reste de la scène ne change pas. Les GLB des paquets (`region.glb`, `galerie.glb`) déclarent `metallicFactor` à 0 : ils ne sont pas touchés.

- **Le curseur** : « Reflets métalliques : N % » dans Réglages, de 0 à 200 % par pas de 5. 0 % : aucun reflet, aucun environnement créé. Le choix est retenu avec les autres réglages (clé `metal` de `glb2html_opts_SALON`).
- **Par défaut : 0 %**, partout. Quand la région contient des matériaux métalliques et que les reflets sont à 0 %, une icône clignotante l'annonce ; son clic affiche la barre : « Cette région contient N matériaux brillants ou métalliques. Activer les reflets à 60 % ? », avec Oui et Non (en rendu sans carte graphique, elle ajoute que cela peut ralentir). Oui règle le curseur à 60 %. La proposition n'est faite **qu'une fois pour tout le site** (depuis la 1.15.232 ; avant, une fois par région) : Oui, Non ou un réglage du curseur valent réponse, retenue dans le navigateur (`glb2html_metal_asked`), et la valeur choisie (Oui ou curseur, `glb2html_metal`) s'applique à toutes les régions du site. Sur une région en tuiles, la page regarde toutes les 2 s pendant 2 minutes, les tuiles arrivant peu à peu.
- **« Valeurs d'origine »** (bas de Réglages) remet les reflets à 0 %, efface la réponse retenue et la page repropose aussitôt les reflets si la région a des métaux.
- **Le diagnostic** (§ 7.53) ajoute « Reflets métalliques : N % ; matériaux métalliques chargés : A sur B, dont C avec reflets ». En mode tuiles, seuls les matériaux déjà chargés sont comptés. La mer n'est pas comptée (1.10.14) : avant, elle l'était à tort comme un métal (`metalness` 0,1), et la page proposait les reflets sur toute région qui a une mer.
- **Le coût** : sous SwiftShader (rendu logiciel, mesuré dans le bac à sable à 1440 x 900), une surface métallique avec reflets coûte environ 3 fois plus par image (9 puis 25 ms sur un sol, 27 puis 85 ms sur trois sphères). **Le coût sur une vraie carte graphique n'est pas mesuré.** Pour le mesurer : décocher « Rendu léger » (il plafonne à 15 images par seconde), marcher en regardant des métaux, puis comparer la ligne « Images rendues par seconde » du diagnostic à 0 % et à 60 %. Le **60 %** proposé est une **estimation**, à ajuster sur de vrais OAR PBR.
- **Essayé** : tests automatiques (`tests/reflets_metal.py`, Chromium sous Linux) ; par Klaatou, l'effet d'éclairage devant les sphères de la sandbox complète. **Non essayé** : la comparaison avec Blender ou un viewer OpenSim, Windows, Edge, Firefox, Safari.

- **Lesquels ?** (1.15.84) `glb-stats.py NOM.glb --metal` les liste : pour chaque matériau, sa valeur et son origine probable (brillance Faible, Moyenne ou Élevée d'OpenSim, que convoar convertit en 0,25, 0,5 et 0,75 ; autre valeur : matériau PBR ou GLB d'une autre source), son image, et les objets qui l'utilisent (nom de la prim, position X, Y, Z d'OpenSim, pour aller les voir en promenade avec la ligne d'état). Sur une région en tuiles, le lancer sur le GLB d'origine (`NOM.glb` à côté de l'OAR) ou sur `NOM.overview.glb`.

### 7.66 Zone radio : la ligne « Radio » et les réglages du son (1.10.32 à 1.10.35)

- **La ligne « ♪ Radio : NOM »** du bloc État (touche I) apparaît tant qu'une zone radio (§ 5.19) est à portée en promenade : « NOM — Artiste – Titre » quand le flux joue et que le serveur donne le titre ; « (connexion…) », « (un clic ou une touche pour l'entendre) », « (son coupé dans Réglages) », ou « flux refusé ou illisible (CAUSE) » avec le code du navigateur. Le diagnostic (§ 7.53) la reprend. Un flux refusé ou illisible est aussi dit une fois par un message en bas de l'écran.
- **Case et bulle de la ligne** (1.11.13, 1.11.19, 1.11.20) : chaque ligne « Radio » et « Musique » du bloc État porte une **case** qui fait la même chose que la case de Réglages (couper ou reprendre cette source ; cocher l'une décoche l'autre, et les deux cases suivent). Au **survol** de la ligne, une **bulle** donne la zone, le flux ou la piste en cours (n/N), le titre quand on le connaît, la distance, la portée, l'état (à portée, ou hors de portée : son arrêté) et les commandes. La bulle est celle du navigateur : elle vient après environ une seconde, ne suit pas la souris et n'existe pas au toucher.
- **Réglages** : la case **« Sons »** (« Tous les sons » depuis la 1.15.286) et son **volume** existent maintenant sans serveur de présence (avant, seulement avec) ; les cases citation, message, arrivée et départ restent liées au serveur. Nouvelle case **« Radio des zones »** (cochée ; mémorisée dans ce navigateur, clé `radio` de `glb2html_visitor`) : décochée, aucune radio ne joue et la ligne dit « son coupé ». Le volume des Sons ne règle plus la radio (curseur de la fenêtre Son, § 7.66 ci-dessous).
- **Musique des zones** (1.11.4) : la ligne **« ♪ Musique : NOM — piste »** du bloc État (touche I) donne, comme la ligne Radio, l'état d'une zone audio (§ 5.20) à portée : piste en cours, « (chargement...) », « (un clic ou une touche pour l'entendre) », « (son coupé dans Réglages) », ou la cause (liste introuvable, vide, illisible, fichiers illisibles). Nouvelle case **« Musique des zones »** de Réglages (cochée ; mémorisée comme la radio, clé `music` de `glb2html_visitor`) ; elle **s'exclut avec « Radio des zones »** : cocher l'une décoche l'autre. Le volume des Sons ne règle plus la musique (curseur de la fenêtre Son).
- **Fenêtre Son** (1.11.24, 1.11.25) : une petite fenêtre **Son** reprend les lignes Radio et Musique du bloc État (texte, distance, précédent / suivant avec n/N, case pour couper la source, liste des flux) pour suivre le son une fois la fenêtre État fermée. Les lignes du bloc État ne changent pas. **Ouvrir** : la **flèche ▲** de la ligne Radio ou Musique ouvre Son **et ferme la fenêtre État** ; un **clic sur le cône** d'une zone radio ou audio à portée l'affiche ou la ferme (hors de portée : rien ; ce clic n'est pas signalé au serveur de présence). **Fermer** : la croix ✕. Son se déplace, s'accroche aux piles, se redimensionne par son bord droit, a sa taille qui suit son contenu, et fait partie de la **disposition des fenêtres** (§ 7.44) : enregistrée, chargée et remise à zéro avec les autres. Le **titre** dit le type de la zone active, la plus proche (ou celle dont la case est cochée ; une seule est active à la fois) : « Son · Radio » ou « Son · PL Audio » (« Sound · Audio playlist » en anglais). **Volume** (1.11.28, 1.11.29) : une icône haut-parleur (dessin noir, 0, 1 ou 2 ondes selon le niveau) dans l'en-tête, à gauche de la croix, déplie un **curseur** de 1 à 100 (50 par défaut) qui règle **la radio et la musique des zones**, indépendamment du volume des Sons de Réglages (qui ne règle plus que les bips ; sans valeur retenue, le curseur reprend la valeur des Sons). Échap le replie. Pour couper : la case de la ligne Radio ou Musique. Valeur gardée par le navigateur (`srcVolume`), pas dans la disposition. `tests/fenetre_son.py` (Chromium sur Linux) ; **non essayé** : Windows, Edge, le toucher.
- **Vidéo, muet et touche N** (1.12.21) : la fenêtre Son a une ligne **« ♪ Vidéo : NOM »** (avec sa case « Vidéos des zones ») quand un écran à son parle, et un **bouton muet** (haut-parleur barré, à gauche du volume) qui coupe ou rétablit radio, musique et vidéos ; la touche **N** fait la même chose. Cocher une source décoche les deux autres, et l'aide (H) porte une ligne « N : couper / rétablir le son des zones » (§ 5.22).
- **Ce que la page retient dans le navigateur** (relevé 1.12.33, hors réglages déjà cités) : position et largeur de la fenêtre Son (`glb2html_sound`, `glb2html_soundFold`, `glb2html_soundW`), place du pavé (`glb2html_padPos`), repères de portail (`glb2html_cones`), langue (`glb2html_lang`), pseudo (`glb2html_name`), format de copie de la position (`glb2html_copyfmt`), panneau « À propos de la région » masqué (`web3d.about.hide.` suivi du nom de la région), rendu léger (`glb2html_light`, pour tout le site depuis la 1.15.233 ; avant, `glb2html_light_` suivi du salon), clé du salon (`glb2html_visits_` suivi du salon, la même pour Visites, Voix, DJ et Modération, 1.14.32) et flux choisi de chaque radio à plusieurs flux (`glb2html_radio_` suivi du salon, 1.13.3). Rien de tout cela ne quitte le navigateur ; « Valeurs d'origine » et la disposition (§ 7.44) n'en effacent qu'une partie.

### 7.67 Voix entre visiteurs : fenêtre « Voix » (1.13.15)

Quand le serveur de présence a la voix (par défaut ; `--no-voice` la coupe, § 10.28), un bouton **Voix** apparaît dans la barre pendant la promenade. Il ouvre une fenêtre flottante (déplaçable, réductible) :

- **Activer micro + écoute** : le navigateur demande l'autorisation du micro (refusée : message, rien ne démarre) ; **Écouter seulement** : sans micro. **Couper la voix** ferme tout.
- **Parler** : tiens la touche **X** (ou le bouton « Parler »), ou coche **Micro ouvert en continu**. Tant que ce n'est pas le cas, ton micro est fermé : personne ne t'entend. **La touche X et le bouton « Parler » décochent « Micro ouvert en continu »** (1.13.27) : on parle tant que la touche est tenue, puis le micro se ferme ; la touche X marche aussi quand une case ou le curseur de volume a le focus. Le bouton « Parler » reste noirci tant que le micro est ouvert, case cochée comprise (1.13.26). Chaque bouton, case et champ de la fenêtre a une **bulle explicative** (au survol de la souris ; pas de bulle au toucher). Le rond noir de l'onglet est le témoin d'enregistrement du navigateur tant que le micro est ouvert : ce n'est pas un défaut. La fenêtre « Modération » (§ 7.68) s'ouvre sous la fenêtre « Voix ».
- **Le bouton « Voix » de la barre** (1.14.29) : noir quand la voix écoute ; **rouge, précédé d'un point**, quand le micro est ouvert (touche X, bouton « Parler » ou case « Micro ouvert en continu ») ; le point évite que l'information repose sur la couleur seule. Il reste noir quand le micro est ouvert mais coupé (orateur avec micros du public coupés, DJ en direct à portée), puisqu'il ne transmet alors rien. **Explications en bulle** (1.14.26) : celle de la voix privée est la bulle du titre « Voix privée », celle du mode orateur est la bulle du bouton « Donner la parole » (qui nomme le visiteur et rappelle la clé du salon) ; ce ne sont plus des lignes de texte permanentes.
- **Voix de proximité** : tu entends les visiteurs à **30 m ou moins**, plus fort quand ils sont près, nul à 30 m, et placés à gauche ou à droite selon leur direction (son spatial). Chaque paire de visiteurs proches a son propre lien : à trois ou plus proches les uns des autres, tout le monde entend tout le monde ; mais A à 20 m de B et B à 20 m de C n'entendent pas forcément l'autre bout (A et C à 40 m). Un lien se ferme au-delà de 36 m. **8 liens au plus** par visiteur (les plus proches). La liste « Visiteurs proches » de la fenêtre montre les visiteurs **réellement à 30 m ou moins** : avec un lien de voix, son état ; sans lien : « voix inactive » quand ta voix est active (la leur ne l'est pas), « voix inconnue (ta voix est coupée) » quand la tienne est coupée (la page ignore alors les annonces des autres, 1.14.32). « Personne à portée (30 m) » ne s'affiche que si personne n'est à moins de 30 m. Cette liste ne donne que la proximité ; pour parler à un seul visiteur, voir « Voix privée » ci-dessous.
- **Voix privée** (1.13.65) : une conversation vocale à deux, **à n'importe quelle distance**. Dans la fenêtre Voix, section « Voix privée », le bouton « Voix privée » à côté d'un visiteur lui envoie une invitation (la voix et le micro s'activent chez toi si besoin). Il reçoit une question Oui / Non (30 s) et peut aussi répondre depuis la fenêtre Voix. S'il accepte, **seul ce visiteur t'entend et tu n'entends que lui** : tes liens de voix avec les autres sont fermés (ils ne t'entendent plus, tu ne les entends plus) et leurs propositions de lien sont ignorées ; sa voix est jouée directement, sans effet de position, même au-delà de 36 m. Le micro reste régi par la touche X, « Micro ouvert en continu » et le muet d'un DJ en direct. Fin : bouton « Terminer » (de l'un ou de l'autre), départ du partenaire, voix coupée, ou prise de parole d'un orateur (la voix privée est refusée pendant un orateur). Un refus, un visiteur déjà en voix privée ou sans réponse en 30 s annule l'invitation. À la fin, la voix de proximité reprend toute seule. Les autres visiteurs ne sont pas prévenus : ils voient simplement les deux visiteurs sans lien de voix. Un visiteur ignoré ne peut ni inviter ni être invité. Rien ne change côté serveur : la signalisation passe par les messages `rtc` déjà relayés, et le son ne passe toujours pas par le serveur.
- **La voix peut ne pas passer** : la liaison directe échoue sur certains réseaux (pare-feu d'entreprise, réseau mobile, deux box strictes, ou serveur STUN absent ou injoignable). La fenêtre l'indique alors pour ce visiteur : connecté, connexion…, ou **impossible (réseau)** ; il n'est alors pas entendu et ne t'entend pas non plus (dans les deux sens), sans autre message. La page réessaie après 60 s. Ce n'est **pas garanti** : seuls les cas essayés (même machine, test à trois navigateurs) sont vérifiés. Une évolution est possible : un serveur relais (TURN), non prévu pour l'instant (§ 10.28).
- **Mode orateur** : il sert à une conférence (tout le salon entend un visiteur, quelle que soit la distance). Il faut la **clé du salon**, la même que celle du journal des visites (`visits-key ROOM` dans la console du serveur, § 10.28) : tape-la dans le champ de la fenêtre (elle est gardée dans ce navigateur, **par salon**, au même endroit que celle du journal des visites, `glb2html_visits_` suivi du salon : tapée une fois dans l'une des fenêtres (Visites, Voix, DJ, Modération), les autres la reprennent, 1.14.32 ; le champ est masqué par CSS et non de type mot de passe, pour que le gestionnaire de mots de passe ne s'y accroche pas ; sur un navigateur qui ne sait pas le masquer, il reste de type mot de passe, 1.13.27), puis **Devenir orateur**, ou **Donner la parole** en face d'un autre visiteur. La liste ne propose pas un visiteur à portée dont la voix est inactive quand la tienne est active (1.14.31) ; quand la tienne est coupée, sa voix est inconnue d'ici : il reste proposé, avec la mention « voix inconnue (ta voix est coupée) » (1.14.32). **Fin de l'orateur** (avec la clé) l'arrête ; l'orateur s'arrête aussi s'il quitte le salon ou coupe sa voix. Jusqu'à **20 auditeurs** (estimation : l'orateur envoie sa voix à chacun, son ordinateur et sa connexion en sont la limite) ; au-delà, prévoir une radio (Icecast). Un visiteur ignoré (Ignorer, § 7.25) n'est ni entendu ni relié.
- **Couper les micros du public** (1.13.19) : pour une conférence où le public ne doit pas couvrir l'orateur, l'orateur coche **Couper les micros du public** dans sa fenêtre « Voix » (la clé du salon est demandée, comme pour le reste du mode orateur). Tant que c'est coché, **le micro de chaque visiteur est fermé** (la touche X et « Micro ouvert en continu » sont sans effet, la fenêtre affiche « Micro coupé par l'orateur. »), seule la voix de l'orateur est entendue, l'orateur n'entend pas le public, et les arrivants sont muets dès leur arrivée. **Pour les questions**, l'orateur clique **Donner la parole** : le visiteur choisi devient l'orateur (tout le salon l'entend) et les autres restent muets ; pour reprendre, l'ancien orateur clique **Devenir orateur** avec la clé. Le muet tombe quand l'orateur s'arrête, quitte le salon ou passe spectateur : tout le monde est alors libre. **Limite** : la voix passe de navigateur à navigateur, sans serveur : le muet est appliqué par la page de chacun. Une page modifiée peut garder son micro ouvert, mais les pages à jour ne jouent alors que la voix de l'orateur. Ce n'est pas une garantie de sécurité : c'est suffisant entre amis ou pour une conférence ordinaire.
- **Micro coupé pendant un DJ en direct** (1.13.21) : si le créateur de la région a déclaré un flux « direct » (`--live`, § 10.29) et qu'un DJ est branché dessus, **le micro de chaque visiteur à portée de la zone radio de ce flux est fermé**, qu'il écoute la radio ou non, orateur compris : la touche X et « Micro ouvert en continu » sont sans effet et la fenêtre affiche « Micro coupé : DJ en direct. ». Les visiteurs hors de portée gardent leur voix. Le micro est rendu en sortant de la zone ou quand le DJ s'arrête (le serveur relève le statut toutes les 10 s par défaut). Les radios de base, qui diffusent en continu, ne coupent rien. **Flux imposé** (1.13.67) : si le flux en direct est dans la liste des flux de la zone radio, la **liste des flux est verrouillée sur lui** (grisée, info-bulle « DJ en direct ») pour tous les visiteurs de la zone, jusqu'à la fin du direct ; leur choix précédent revient ensuite. Un visiteur dont la case Radio est décochée n'entend pas plus le DJ : seul le choix du flux est imposé. Rien à ajouter dans `zones.json` ni dans `--live` : le flux direct doit déjà être dans la zone (adresse identique) et dans le fichier `--live`. **Limite** : comme pour le muet du public, c'est la page de chacun qui l'applique.
- **Ton adresse IP** : parler à quelqu'un se fait en **liaison directe de navigateur à navigateur** ; chaque visiteur relié à toi voit donc ton adresse IP (comme tout serveur auquel on se connecte), et le serveur STUN donné par `--ice` (§ 10.28) voit celle de chaque visiteur qui l'interroge. Écoute seule : tu es relié de la même façon.
- Aucune voix n'est enregistrée ni passe par le serveur de présence (il ne relaie que les messages de connexion).

**Non essayé** : Windows, Edge, vrai réseau avec serveur STUN, écran tactile, plus de trois visiteurs. Essayé : `tests/voix_page.py` (deux à quatre Chromium avec micro simulé sur une même machine).

### 7.68 Fenêtre « Modération » : éjecter et bannir depuis la page (1.13.24)

Les créateurs de la région n'ont plus besoin de l'hôte du serveur pour éjecter ou bannir : la page le fait avec la **clé du salon** (celle du journal des visites, § 10.3 ; la même que pour le mode orateur).

- **Le bouton « Modération »** apparaît dans la barre quand la page est connectée au serveur de présence **et** que l'adresse porte `#mod` (par exemple `https://…/index.html#mod`) ou qu'une clé du salon est déjà mémorisée par le navigateur (`glb2html_visits_` suivi du salon : la même clé que le journal des visites, le mode orateur et le DJ, tapée dans l'une de ces fenêtres, 1.14.32). Les visiteurs ordinaires ne le voient pas.
- **La fenêtre** (déplaçable, repliable) demande la clé du salon, qui est renvoyée **à chaque action** (jamais journalisée côté serveur). Elle liste les autres visiteurs du salon, spectateurs compris, chacun avec **Éjecter** et **Bannir**, au-dessus de deux champs : la durée du ban en minutes (60 par défaut, 0 = définitif, 525 600 au plus, soit un an : une durée plus longue est ramenée à un an) et un motif facultatif (80 caractères). Plus bas, la liste des bannissements de ce salon, avec **Débannir**. La liste est redemandée à l'ouverture de la fenêtre, après chaque action, au bouton « Actualiser » et quand un visiteur arrive ou part du salon (un contrôle local toutes les 5 s, sans aucun message tant que rien ne change, 1.14.32). Un créateur qui regarde en vue globale (spectateur) peut modérer.
- **Le ban d'un créateur ne vaut que pour son salon** : le visiteur banni peut entrer dans les autres salons du serveur. Les bannissements de la console de l'hôte (`bannir`) restent valables pour tout le serveur. Un créateur ne voit et ne lève que les bannissements posés depuis la page pour son salon ; l'hôte les voit tous avec `bans`, suivis de « [salon X] ».
- **Journal** : lignes « bannissement » et « éjection » comme à la console, suivies de « (depuis la page, par …) » ; lignes « modération » pour une clé refusée. Les mêmes 5 clés refusées par minute et par adresse que pour le journal des visites.
- **Essayé** : `tests/presence_mod.py` (vrai serveur, protocole) et `tests/mod_page.py` (vraie page, Chromium). **Non essayé** : Windows, Edge, tactile.

### 7.69 Forme de l'avatar : quille, humanoïde, robot, animal doux (1.14.34 à 1.14.36)

Réglages → « Forme de mon avatar » : une liste **masculin / féminin**, puis une **rangée de quatre vignettes** cliquables (quille, humanoïde, robot, animal doux), dessinées à la variante et à la couleur choisies (§ 7.29). Le type choisi est repéré par un **cadre épais et une étoile** devant son nom, pas seulement par la couleur. Le choix est mémorisé dans le navigateur ; par défaut : la quille masculine, c'est-à-dire l'avatar d'avant.

- **Formes** : toutes dessinées par la page, sans aucun fichier à fournir. La quille féminine a une calotte et deux couettes ; l'humanoïde a un petit nez (repère de direction) et, en féminin, de longs cheveux dans le dos ; le robot a une visière et, en féminin, un nœud ; l'animal doux a des oreilles et une petite queue ronde, et, en féminin, un nœud et des joues rosées. La couleur choisie teint le corps ou les vêtements ; la peau, les cheveux et les pièces du robot gardent leur teinte. Le **nom, la bulle de chat et le losange** restent à la même hauteur pour toutes les formes : le repérage ne dépend toujours pas de la couleur.
- **Marche** : les bras et les jambes des humanoïdes et des robots se balancent selon la vitesse réellement parcourue (aussi chez les autres visiteurs, dont la position est lissée par la page) ; l'animal fait de petits rebonds ; la quille ne bouge pas. À l'arrêt, tout revient au repos.
- **Vignettes** : dessinées par un moteur de rendu à part, libéré aussitôt (aucun contexte WebGL de plus ne reste ouvert), et refaites quand la variante ou la couleur change. Si le navigateur ne sait pas les dessiner, les quatre noms restent cliquables.
- **Protocole** : la forme est un **entier de 0 à 7** (type × 2 + variante : 0 et 1 quille, 2 et 3 humanoïde, 4 et 5 robot, 6 et 7 animal doux), **envoyé dans `hello` (champ `av`, seulement s'il n'est pas 0)** et, en cours de connexion, par `{"t":"av","av":N}` (au plus toutes les 300 ms côté page, la dernière valeur part toujours). `presence_server.py` accepte un entier de 0 à 7 ; toute autre valeur (hors bornes, flottant, texte, booléen, null, liste, objet) est **ignorée sans rien dire** (quille). Il ignore deux changements à moins de 0,2 s, ne diffuse rien pour un spectateur, met le visiteur à jour et diffuse `{"t":"av","id":…,"av":N}` aux autres ; `welcome` et `join` portent `av` seulement s'il n'est pas 0, donc un visiteur qui arrive ensuite voit la forme à jour. Compatible : un ancien client n'envoie rien (quille) ; un ancien serveur ou un ancien client ignore simplement le champ, et le visiteur apparaît en quille. **Relancer `presence_server.py`** (version 1.14.34 ou plus) pour que les autres visiteurs voient le choix.
- **Taille** (1.16.74) : Réglages, « Taille », de 0,20 à 5 m, pour toute forme et tout avatar GLB ; retenue pour chacun. Sur le réseau : un **entier de 20 à 500 (centimètres)**, champ `cm` de `hello` et message `{"t":"avcm","cm":N}`, même cadence que la forme ; 175 n'est jamais envoyé ; une valeur invalide est ignorée. Dans `avatars.json` : `size` (mètres, facultatif) donne la taille prévue, `sex` (`f`, `m`, ou `x` pour « autre ») la catégorie.
- **Menu de la barre** (1.16.84) : la barre du bas ne montre que Menu, Promenade, Voler, Voix et DJ ; tous les autres boutons cités dans ce manuel sont dans **Menu**, par groupes (Se déplacer, Objets, Outils). Les raccourcis clavier ne changent pas. **Essayé** : `tests/menu_barre.py`.
- **Passe-muraille** (1.16.82) : bouton, en promenade, pour soi seul : les murs et les objets n'arrêtent plus, sans rien changer à l'écran (1.16.83) ; sols, étages, marches et rampes portent toujours. Une étiquette rappelle le mode ; un clic dessus le coupe. Coupé en quittant la promenade. **Orbe de danse** : un second clic sur son bouton l'efface pour tous ; elle n'est gardée que si le créateur coche Garder. **Essayé** : `tests/passe_muraille.py`.
- **Pseudos** (1.16.81) : Réglages, « Cacher les pseudos hors vue subjective » (3e personne et caméra libre). **Caméra** (1.16.81) : Alt + clic centre la vue sur un point du décor, depuis toutes les vues ; Alt + glisser tourne autour, Alt + molette s'en approche ; marcher rend la vue d'avant. **Assise** (1.16.81) : l'avatar s'assoit au milieu du siège, ou contre le dossier ; le pavé règle toujours le reste. **Essayé** : `tests/vue_assise.py`.
- **Démarche** (1.16.79) : Réglages, « Démarche », sauf sur « féminin » : la marche du fichier, ou une marche souple pour tout avatar à squelette humain. Partagée avec un `presence_server.py` 1.16.79.
- **Orbe de danse** (1.16.77) : bouton « Orbe de danse » de la fenêtre DJ (1.16.81), en promenade, pour le créateur. Un clic sur l'orbe fait danser le visiteur ; un pas ou un autre clic l'arrête. Clic long, **Choisir la danse** : dix danses, la même pour tous les danseurs de l'orbe. **Faire danser**, dans la bulle d'un **objet radio ou son** (6 m au plus, avec une zone radio, musique ou son à sa place ; 1.17.39), en fait autant. **Ne plus faire danser** l'annule. **Danser sans orbe** (1.17.39), pour tous les visiteurs : en 3e personne, debout, **clic long sur son propre avatar**, puis une danse ; un pas l'arrête. Il faut le dossier `avatars` à côté de la page (une page autonome a déjà tout dedans, § 6.19) et un `presence_server.py` 1.16.77 pour le partage. **DJ** (1.16.79) : le DJ désigné a aussi le bouton et le choix de la danse, même avec `--no-edit-objects` ; son orbe n'est pas gardée quand la région se vide, sauf case Garder. Exports : `extras.danse`. **Essayé** : `tests/danse.py`.
- **Essayé** : `tests/avatars_serveur.py` (vrai serveur : champ, valeurs invalides, cadence, spectateur, compatibilité) et `tests/avatars_page.py` (vraie page, Chromium sans tête : les 8 formes, hauteurs, couleur, nez, Réglages, vignettes, marche, ancien serveur). **Non essayé** : le rendu sur un poste sans accélération graphique (les essais utilisent le rendu logiciel de Chromium).

### 7.70 Prendre / conduire un objet (1.15.16 à 1.15.189)

En mode promenade, deux façons de choisir l'objet de la région :

- **Clic sur l'objet** (1.15.112) : une bulle donne son nom, la taille de l'objet entier (en m) et des boutons : **Prendre (U)** et **Conduire (J)** quand le bord de l'objet est à 6 m au plus ; **S'approcher (N m)** au-delà (l'avatar arrive au sol, 1,5 m devant le bord de l'objet, tourné vers lui ; l'arrivée de **R** ne change pas) ; **Poser (U)** pour l'objet pris ; **Descendre (J)** pour l'objet conduit ; **Rendre fantôme** / **Rendre solide**, **Effacer** / **Restaurer**, **Élément** et **Exporter** (§ 7.72 et § 7.73). Le terrain n'est jamais proposé (« Terrain : ne se déplace pas ») ; un objet porté par un autre visiteur est « déjà pris ». Par la bulle, aucune limite de taille. Sur une porte de l'OAR, le clic simple l'ouvre ou la ferme : la bulle demande un **clic long** (1.15.272, § 5.28). La bulle existe aussi pour une page fabriquée sans `--names` ; elle se ferme quand l'avatar s'éloigne de plus de 1 m.
- **S'asseoir** (1.16.10, pour tous les visiteurs) : le bouton est dans la bulle quand on clique sur un siège, un banc, un lit, un muret, à 15 m au plus. L'avatar s'assoit le dos au dossier ; sans dossier, face à l'endroit d'où il vient. Si la région a été convertie avec la 1.16.10, les places réglées dans OpenSim (`llSitTarget`) sont utilisées : un canapé peut en avoir plusieurs, on prend la place libre la plus proche du clic. Depuis la 1.16.48, tous les objets ont le bouton, sauf le terrain : sans vraie place (mur, tapis, toit), il vient en dernier dans la bulle, et l'avatar s'assoit au point cliqué, le dos à la paroi ; le pavé (clic long sur l'avatar) règle le reste.
- **Siège-téléporteur** (1.16.16) : un panneau ou un siège dont la place assise est à plus de 12 m emmène d'un simple clic, s'il y a un sol à l'arrivée ; la souris y devient une main.
  - **Assis** : la souris tourne la tête. Les flèches gauche et droite aussi en vue subjective ; en troisième personne, elles tournent l'avatar sur son siège (1.16.46). Avancer, reculer, aller de côté ou **Espace** : debout, à la place d'avant. Voler, conduire ou se téléporter lève aussi.
  - **Siège qui bouge** (balançoire, objet déplacé) : l'avatar le suit.
  - **Régler sa place** (1.16.46) : en troisième personne ou en vue libre, un **clic long sur son avatar** (ou sur le losange au-dessus de sa tête) ouvre le pavé : tourner, avancer, reculer, côtés, **Monter**, **Descendre**, **S'allonger** ou **S'asseoir**, **Précis** (1 cm, 1°), **Remettre à l'origine**, **Terminé**. Le siège ou la cabine ne gêne pas le clic, le reste du décor si. Pavé ouvert, en troisième personne, les touches de déplacement bougent l'avatar au lieu de le lever. Même chose au volant (**J**) : le pavé seulement, les touches conduisent. Décalage de 3 m au plus.
  - **Incliner** (1.16.51) : dans le même pavé, vers l'avant, vers l'arrière, à gauche et à droite, par 15°, ou 1° avec **Précis** ; **Pivoter** : un quart de tour. Le corps tourne autour du bassin. Les autres le voient avec un `presence_server.py` 1.16.51.
  - **Réglage retenu** par le navigateur, pour ce siège ou ce véhicule dans cette région : on le retrouve en se rasseyant. Les autres visiteurs vous voient à la place réglée ; allongé, il faut un `presence_server.py` 1.16.46 (avec un plus ancien, ils vous voient assis). Un avatar animal ne s'allonge pas.
  - **Pour tous** : les autres vous voient assis, et une place prise ne se prend pas deux fois. Il faut un `presence_server.py` 1.16.10 ou plus récent ; avec un plus ancien, ils vous voient debout au même endroit.
  - **Limites** : deux poses, assis et allongé sur le dos ; les poses et les animations de l'OAR (danse, lit, couples) ne sont pas reprises.
- **Touches U et J** : sur l'objet visé au centre de l'écran, à 6 m au plus ; au clavier, un objet de plus de 100 m de large est refusé (« trop grand »).

Ensuite :

- **U** (1.15.181) : prendre l'objet et le **déplacer librement** ; **U** de nouveau le pose où il est. L'objet ne suit plus l'avatar (l'accroche ne reste que pour la conduite avec **J**) : les **flèches** ou **Z / Q / S / D** le bougent seul, dans le regard de la caméra, à 1 m/s (**Maj** : 3 m/s) ; **Page Haut** / **Page Bas** (ou **Espace** / **C**) le montent et le descendent. Il n'y a ni collision ni sol : l'objet peut s'enfoncer dans le décor, et l'avatar reste sur place. **Ctrl** : 1 cm par appui et 1 degré. L'objet reste où il a été posé. Sans serveur de présence, c'est pour cette visite seulement : rien n'est enregistré (pour le garder, § 7.73) ; avec un serveur de présence, le déplacement est vu des autres visiteurs et gardé par le serveur (1.15.246, § 7.74).
- **Pavé de déplacement** (1.15.181 à 1.15.206) : il s'ouvre à droite quand on prend un objet ou qu'on importe un GLB, avec le titre « Placer : nom ». Boutons : tourner autour de la verticale (15°, ou 1° en **Précis**), flèches, **Monter**, **Descendre**, basculer vers l'avant ou l'arrière (tangage, 15° ou 1°), rouler à gauche ou à droite (roulis, 15° ou 1°), **Retourner** (demi-tour autour de l'axe droite de la caméra), **Pivoter** (quart de tour), **Agrandir** et **Réduire** (taille de l'objet, 10 % par appui, 1 % en **Précis** ; 1.15.206), **Précis** (1 cm, 1° et 1 %), **Caméra libre** (la vue d'avant revient à la fermeture), **Remettre à l'origine** (1.15.211 : position, orientation et taille d'avant la première prise de la visite, ou la place de l'import pour un GLB importé ; l'objet reste en main) et **Poser**. Les rotations se font autour du centre de l'objet, dans le repère de la caméra ; un appui maintenu se répète. La fenêtre se déplace en glissant son titre (1.15.208) ; un double-clic sur le titre la remet à sa place, « Tout comme au premier lancement » aussi. Le changement de taille garde le pied de l'objet à la même hauteur et son centre au même endroit à l'horizontale : l'objet grandit vers le haut. La taille va de 1 % à 100 fois celle d'origine ; elle est conservée à l'export (objet, tuile ou région).
- **Molette** : elle règle la caméra, jamais l'objet (depuis la 1.15.182). En caméra libre, **Alt** + glisser tourne la caméra autour du point cliqué, ou de l'objet si on clique dans le vide.
- **J** : conduire l'objet. L'avatar est assis dans l'objet, visible pour lui et pour les autres au même endroit (1.16.30 ; avant, le conducteur ne se voyait pas). Un véhicule d'OpenSim a ses vitesses et ses rapports (§ 5.30). L'objet avance avec **Z / S** ou **haut / bas**, tourne avec **Q / D** ou **gauche / droite**. **J** prend (1.16.59) l'objet choisi par la bulle, sinon celui que vise le centre de l'écran, sinon le véhicule le plus proche, à 6 m au plus.
- **Y** (au volant seulement) : tourne le cap de l'objet conduit de 90 degrés vers la gauche par appui, progressivement (0,35 s) ; quatre appuis font un tour complet. Un objet pris se tourne avec le pavé, pas avec **Y**.
- **Vol** (objet conduit avec **J** ; porté avec **U**, **Page Haut** / **Page Bas** montent et descendent l'objet sans tangage) : **Page Haut** maintenu monte, **Page Bas** maintenu descend et pose. L'objet tangue dans le sens du déplacement : nez en bas en descente, nez en haut en montée, jusqu'à 30 degrés, vitesse verticale 5 m/s (x2 avec **Maj**). À la pose, le nez revient droit.
- **Troisième personne** (1.15.114) : à l'époque où l'objet pris suivait l'avatar, il gardait sa place par rapport à la caméra, et non par rapport au corps de l'avatar. Depuis la 1.15.181, l'objet pris ne suit plus l'avatar ; seule la conduite (**J**) l'accroche encore à lui.
- **Région en tuiles** (1.15.113) : la bulle, **U** et **J** marchent ; l'objet pris n'est plus déchargé avec sa tuile, et un objet que le découpage a réparti sur plusieurs tuiles se déplace en entier. Il faut un découpage avec références (`glb2tiles` v32 ou plus, sans `--no-refs`) ; sinon un message demande de refaire le découpage.
- **Aide** : **H** liste une ligne **U** (qui donne le pavé, **Ctrl** et **Alt** + glisser), une ligne **J** (celle de **J** donne **Y**), une ligne pour le clic sur un objet et une ligne sur **Élément** et **Maj** + clic (1.15.291), dans les cinq langues de la page.
- **Essayé** : `tests/prendre_objet.py` (prendre, déplacement libre, pavé, **Précis** et **Ctrl**, rotations, caméra libre, GLB importé), `tests/conduire_objet.py` (conduire), `tests/menu_objet.py` (bulle du clic, fantôme, exports), `tests/tuiles_objet.py` (région en tuiles : prendre, pavé, effacer et restaurer, fantôme, GLB importé, exports), vol en **J**, **Y** par pas de 90 degrés. **Non essayé** : l'écran tactile. Le partage des déplacements entre visiteurs est essayé par `tests/objets_partages.py` (§ 7.74).

### 7.71 Visiteurs : repérer et rejoindre (1.15.92 à 1.15.95, 1.15.108)

**Ouvrir** : clic (ou toucher) sur le nombre de visiteurs, « N visiteurs en ligne », en haut à gauche, quand la présence est connectée ; un second clic ferme la fenêtre « Visiteurs de la région ». Pas de touche : toutes les lettres sont déjà prises. La fenêtre se déplace par sa barre de titre et se réduit avec **–**.

- **Liste** : les visiteurs de la région **en promenade** (les spectateurs n'ont pas de position), du plus proche au plus loin. Pour chacun : un carré à la couleur de son avatar, son pseudo (« (ignoré) » si tu l'ignores), une **flèche** par rapport à ton regard (8 directions : ↑ devant, → à droite, ↓ derrière, etc.), la **distance** horizontale et, à partir de 3 m d'écart, « (12 m plus haut) » ou « (12 m plus bas) ». En promenade, la distance part de ton avatar ; en vue globale, du **centre de la vue** (1.15.95 ; avant, de la caméra, et le chiffre suivait le zoom). La liste est relue chaque seconde, **seulement tant que la fenêtre est ouverte**.
- **Repérer** : une **colonne** à la couleur du visiteur s'élève au-dessus de lui, avec un chevron pointé vers lui (contour noir) et une étiquette « pseudo · distance ». Elle se voit de loin et **à travers les murs**, en promenade comme en vue globale ; sa taille suit la distance (lisible à 1 km, 1.15.95). Un seul repère à la fois ; le bouton reste enfoncé ; un second clic l'enlève. Le repère s'efface quand tu arrives près du visiteur (à moins de 4 m après en avoir été à plus de 6 m, ou après Rejoindre), quand il quitte la région (message « X a quitté la région. ») ou à la déconnexion.
- **Rejoindre** : en promenade, téléportation à côté du visiteur, **devant lui et tourné vers lui** (place libre à 1,5, 2 ou 3 m, § 7.20) ; s'il vole, arrivée au sol sous lui ; dans une région en tuiles, la page attend que sa tuile soit chargée. En vue globale, la caméra se centre sur lui, sans entrer en promenade. Le visiteur rejoint n'a rien à accepter.
- **Message** : ouvre la fenêtre de message privé (§ 7.25), seulement si le serveur accepte les messages privés (pas `--no-dm`) et que tu n'ignores pas ce visiteur.
- **Rétablir** (1.15.108) : sur la ligne d'un visiteur ignoré, à la place de Message. Un clic : tu ne l'ignores plus (ses messages du chat, ses bulles et ses messages privés s'affichent de nouveau), message « X n'est plus ignoré », Message revient. Utile quand il est le seul autre visiteur : sans correspondant, aucune fenêtre de message privé n'est ouverte, donc pas de panneau « Ignorés ».
- Seulement les visiteurs de la **même région** (même salon) : rejoindre quelqu'un d'une autre région n'est pas prévu. Le serveur de présence n'a pas changé : la page connaît déjà les positions.
- **Essayé** : `tests/rejoindre.py` et `tests/rejoindre_tuiles.py` (région en tuiles, visiteur sur une tuile non chargée, vue globale), `tests/designorer.py` (Rétablir, clic sur un ignoré, avec et sans messages privés) ; par Klaatou (10/12/2026) : la liste, Rejoindre et l'arrivée de face. **Non essayé** : écran tactile.

### 7.72 Modifier la région depuis la page : créateur, effacer, fantôme, élément, importer un GLB (1.15.119 à 1.15.289)

**Qui est le créateur.** La page reconnaît le créateur de deux façons : le navigateur retient la **clé du salon** (la même que pour le journal des visites, le mode orateur et la modération, § 7.67 et § 7.68), ou le fichier `NOM.config.json` contient `"Creator": true` (1.15.131, § 11.3 de `REFERENCE_JSON.md`). Avec `Creator`, un **point rouge clignotant** s'affiche en haut à gauche de la page (son infobulle rappelle de retirer la clé en production) et la page se comporte comme si la clé du salon était retenue : les fenêtres DJ, Visites et Modération s'ouvrent sans clé. **Côté serveur** (1.15.242), un message d'une page dont le `config.json` déclare `Creator` est accepté **comme si elle avait la clé du salon** (DJ, projecteurs, nuit imposée à tous, modération, journal des visites) ; l'option `--no-trust-creator` de `presence_server.py` remet la clé obligatoire. **Sans serveur de présence**, le créateur a quand même la ligne **Nuit** et les projecteurs dans la fenêtre DJ : « Imposer la nuit », éteindre et allumer s'appliquent chez lui, sans clé ; **Importer GLB**, **Exporter tuile** et **Exporter région** ne dépendent pas du serveur. Le créateur a en plus : le bouton **Importer GLB**, le bouton **Exporter tuile** (régions en tuiles) et le bouton **Exporter région** (région en un seul GLB), § 7.73.

**Ce que fait tout visiteur.** Depuis la 1.15.246, ce qu'on fait avec un objet (déplacer, tourner, changer la taille, effacer, restaurer, importer un GLB et, depuis la 1.15.255, rendre fantôme) est **vu des autres visiteurs et des arrivants**, par le serveur de présence, salon par salon (§ 7.74). Depuis la 1.15.255, ce que fait le **créateur** est gardé par le serveur ; ce que fait un visiteur est oublié quand le salon se vide (case **Garder**, § 7.74). Le fichier de la région, lui, ne change pas : pour garder un changement dans la région, le créateur exporte (§ 7.73). Toutes ces actions se font par la bulle du clic sur l'objet (§ 7.70).

- **Effacer** (1.15.128, **Restaurer** : 1.15.172 ; « Effacer (visite) » jusqu'à la 1.15.257) : l'objet disparaît (image et collision). Sa place reste cliquable : la bulle propose alors **Restaurer**. Un GLB importé s'efface en entier. Le terrain n'est pas effaçable. Un clic au même endroit atteint ce qui reste derrière l'objet effacé (1.15.195) ; la bulle d'un objet effacé n'a pas d'**Exporter**. Le bouton **Effacés (n)** de la barre (en promenade, s'il y a des objets effacés) liste les objets effacés, du plus proche au plus loin, avec **S'approcher** (1.15.196 : l'avatar arrive au sol, 1,5 m devant le bord de l'objet, tourné vers lui, comme **S'approcher** de la bulle ; la liste reste ouverte ; message « Impossible de s'approcher de cet objet (tuile non chargée ?) » si l'objet n'est pas chargé), **Restaurer** par ligne et **Tout restaurer**. Avec un serveur de présence (1.15.246), un objet effacé reste effacé au rechargement tant qu'il n'est pas restauré, et la liste contient aussi les objets effacés avant l'arrivée, même dans une tuile pas encore chargée : la ligne n'a alors pas de distance, et **Restaurer** marche (1.15.250). Sur écran tactile, le bouton est dans le **Menu** et la liste s'ouvre au centre de l'écran (1.15.249). « Copier le diagnostic » (§ 7.53) donne une ligne « Objets effacés » : nombre dans la liste, modification permise ou non, à pied ou non (1.15.253).
- **Effacer un son** (1.16.47, créateur) : clic long sur le rond, le cône ou le repère (cartouche Affichage, **Sons**) d'un son d'ambiance, d'une musique ou d'une radio, puis **Effacer**. Il se tait pour tous et pour les arrivants ; le son de jour et celui de nuit d'un même objet partent ensemble. Il reste dans **Effacés (n)**, d'où il se restaure. Un tableau ou un modèle qui joue un son ne s'efface pas ainsi.
- **Rendre fantôme** / **Rendre solide** (1.15.184) : un objet fantôme se traverse (la grille de collision l'ignore) mais garde son aspect : portes, rideaux, grilles. Le bouton s'appelle **Rendre solide** quand l'objet est déjà fantôme. En tuiles, toutes les copies chargées du même objet suivent. Un fantôme se garde à l'export (§ 7.73). Depuis la 1.15.255, il est vu des autres visiteurs et des arrivants (§ 7.74).
- **Rendre solide de force** (1.15.262) : le bouton dit ce que l'objet fait vraiment. **Rendre solide** apparaît sur tout objet qu'on traverse, même jamais rendu fantôme : partie `Phantom` de l'OAR, prim souple, matière au nom de feuillage (`leaf`, `tree`, `plant`…), nom exclu par `--walk-ignore`. Après le clic, tout l'objet arrête l'avatar. Un objet dont une partie se traverse et l'autre non a les deux boutons. Pour une seule partie (le tronc d'un arbre, pas ses feuilles), activer d'abord **Élément**. Le choix fait sur un objet entier remplace ceux faits avant sur ses éléments.
- **Rendre ouvrable** (1.16.5, créateur seulement) : une porte sans script, qu'on traversait jusque-là, devient une porte qui s'ouvre au clic et qui arrête l'avatar quand elle est fermée. Une fois le bouton pressé, choisir **Gonds à gauche**, **Gonds à droite** ou **Coulissante** : la porte bouge aussitôt, pour montrer le résultat. Gauche et droite sont celles de l'écran ; une porte à gonds s'ouvre en s'éloignant de vous.
  - **Régler la porte** (le même bouton, une fois la porte faite) : **Inverser** (l'autre sens), **Reste ouverte** ou **Se referme après** 3, 5, 10 ou 30 s, **Avec bruit** ou **Sans bruit** (1.16.6), **Ouvrir / fermer** (essai), **Ne plus ouvrir** (elle redevient une partie ordinaire). Ces réglages, comme ceux d'un véhicule, sont dans une fenêtre à part (1.16.59) : on la déplace par son titre, elle garde sa place, et **×** la ferme.
  - **Au degré près** (1.16.54, porte à gonds) : **Position fermée** (− rouvre, + ferme davantage, par 10° ou 1°, autour de la charnière), **Ouverture** (de 10 à 180°, par 10° ou 1°) et **Charnière** (flèches : 2 cm à gauche, à droite, vers le fond ou vers vous). Le résultat se voit aussitôt.
  - **Portière de voiture** (1.16.54) : activer **Élément**, cliquer sur la portière, **Rendre ouvrable**, puis le côté de la charnière. Elle s'ouvre vers l'extérieur, de 60°. Dessinée ouverte, elle est refermée dans l'axe de la voiture et s'ouvre jusqu'à la place dessinée. **Ne plus ouvrir** la remet comme dans le fichier, pendant la même visite. Sont prises pour des voitures : les véhicules et les objets de 2,5 à 9 m de long et de 2,8 m de haut au plus. Il faut un `presence_server.py` 1.16.54 pour partager la charnière déplacée.
  - **Exports** (1.16.55) : l'objet exporté seul, la région et les tuiles modifiées gardent leurs portes, écrites fermées. Un objet importé garde les siennes ; elles ne se règlent plus dans la page.
  - **Blender** (1.16.56) : dans la page, décocher « Compresser les GLB » avant d'exporter ; dans Blender, cocher **Include > Data > Custom Properties** à l'export. Les portes et le véhicule reviennent. Ne pas joindre une portière à la carrosserie ni appliquer ses transformations.
  - **Voiture sur un socle tournant** (1.16.56) : **Élément**, clic sur le socle, **Effacer** ; elle s'arrête de tourner. Décocher **Élément**, cliquer sur la voiture, **Exporter**.
  - **Porte dans une maison** : activer d'abord **Élément** et cliquer sur le battant. Pour que la poignée ou la vitre suive, l'ajouter au groupe (**Ajouter une partie**) avant de presser **Rendre ouvrable**.
  - **Porte double** : régler un battant, puis l'autre, puis **Relier à la porte précédente** : elles s'ouvrent ensemble.
  - **Pour tous** : les autres visiteurs et les arrivants ont la porte (§ 7.74), l'export l'écrit dans le fichier (§ 7.73). Il faut un `presence_server.py` 1.16.5 ou plus récent pour la partager.
  - **Limites** : un battant de 6 m de large et 1,2 m d'épaisseur au plus ; une porte faite d'un seul morceau avec son mur ne peut pas s'ouvrir ; un GLB importé non plus.
- **Élément** (1.15.129, refait en 1.15.288) : bouton à bascule (**Élément (on)** quand il est actif). Le clic vise alors une seule partie de l'objet (une porte, une vitre, un toit), et non l'objet entier. Prendre, Conduire, Effacer, Restaurer, Rendre fantôme, Rendre solide et Exporter agissent sur cette partie seule. Avant la 1.15.288, l'objet entier restait choisi dans une région en tuiles, et partout pour une partie à une seule matière. Aucune région n'est à reconvertir.
  - La bulle dit ce qui sera pris, même sans `--names` : « Élément : Porte », « Élément : partie principale de « Maison » », ou « Élément : Caisse (objet entier) » quand l'objet n'a qu'une partie.
  - La **partie principale** (le prim racine d'OpenSim, sous lequel les autres sont rangées) se prend seule aussi. Exception : une partie principale souple reste prise avec tout l'objet.
  - Un contour jaune et noir entoure ce qui est choisi (1.15.289), visible à travers les murs. La bulle s'ouvre un peu à l'écart, pour laisser cliquer les parties voisines.
- **Plusieurs parties à la fois** (1.15.289) : un objet lié d'OpenSim est une liste à plat. Un foyer de cheminée, par exemple, est fait de bûches, de pierres et d'un manteau, et rien dans le fichier ne dit que ces parties vont ensemble. Avec **Élément** activé, on compose donc le groupe soi-même :
  - **Maj + clic** sur une partie l'ajoute au groupe, ou l'en retire si elle y est déjà. Maj + clic active **Élément** s'il ne l'était pas. Il n'ouvre ni porte ni zone.
  - **Ajouter une partie** : bouton à bascule de la bulle. Tant qu'il est actif, un clic simple fait comme Maj + clic : utile au doigt, ou sans clavier.
  - **Élargir** : ajoute d'un coup les parties du même objet qui touchent celles déjà choisies, à 3 cm près. Les parties de plus de 3 m (murs, sols, toits) restent de côté, sauf si une partie aussi grande est déjà choisie. Le bouton s'emploie plusieurs fois de suite, jusqu'à avoir tout le groupe. C'est le plus simple pour des petites pièces difficiles à viser : cliquer une grande pièce voisine, puis Élargir.
  - La bulle annonce « Élément : 6 parties », avec la taille de l'ensemble. Si elle s'est refermée, un clic simple sur une partie choisie la rouvre avec tout le groupe ; un clic ailleurs repart d'une nouvelle sélection.
  - Prendre (ou **U** sur une partie du groupe), déplacer, tourner, agrandir, remettre à l'origine, Effacer, Restaurer, Rendre fantôme, Rendre solide et Exporter valent pour tout le groupe, qui reste assemblé. Un groupe ne se conduit pas (**J**).
  - Avec un serveur de présence, chaque partie garde sa propre référence. Pendant le déplacement, les autres visiteurs voient les parties bouger l'une après l'autre ; tout est à sa place une fois le groupe posé. Le serveur n'a pas changé.
- **Importer GLB** (1.15.139 à 1.15.186 ; depuis la 1.15.280 pour tout visiteur en promenade, sauf `"noImport": true` ou `"noEdit": true` dans `NOM.config.json`, qui le réservent au créateur) : un fichier GLB de 50 Mo au plus (après compression si la case **Compresser les GLB** est cochée, voir plus bas) est placé **devant l'avatar** (message « GLB importé, devant toi ») et le pavé de déplacement s'ouvre (§ 7.70) pour le poser où l'on veut, même enfoncé dans le décor. L'objet importé est **un seul objet** : on peut le prendre, le tourner, l'effacer, le rendre fantôme, comme les autres, et il est **solide** par défaut. En tuiles, il va dans le groupe des objets déplacés : il reste quand sa tuile est déchargée (1.15.184) et il est écrit dans l'export de la tuile où l'on s'est tenu pour l'importer ; un import reçu d'un autre visiteur sans tuile mémorisée est écrit dans la tuile qui contient sa position (1.15.254).
- **Limite** : dans une région en tuiles sans références d'objets (`glb2tiles` avant la v32, ou `--no-refs`), les objets des tuiles ne se déplacent pas (un message demande de refaire le découpage) ; l'import d'un GLB reste possible.
- **Essayé** : `tests/menu_objet.py`, `tests/tuiles_objet.py` et `tests/prendre_objet.py` (bulle, fantôme, effacer / restaurer, import, pose solide, en un seul GLB comme en tuiles) ; `tests/element_partie.py` et `tests/element_groupe.py` (une partie, la partie principale, un groupe : un seul GLB, éléments fusionnés, tuiles, second visiteur, exports rouverts). Élément et le groupe essayés par Klaatou le 23/12/2026 (This_n_That, et un seul vitrail déplacé dans une maison de Free House Gallery II). Essayé à la main par Klaatou le 15/12/2026 : Green Valley (tuiles) et une région en un seul GLB. **Non essayé** : l'écran tactile.

### 7.73 Exporter : objet, tuile, région (1.15.119 à 1.15.289)

**Compressé ou non (1.15.283, 1.15.284).** La case **« Compresser les GLB »** de Réglages (« Exporter en GLB compressé » avant la 1.16.43), cochée par défaut et retenue pour tout le site, vaut pour les trois exports : objet, tuile (seule ou en `.zip`) et région, quel que soit le fichier de départ. Cochée : fichier plus léger, à réimporter dans une page Web_3d ou à remettre à la place de la tuile ou de la région. Décochée : fichier ordinaire, pour Blender et les autres logiciels. La compression porte sur la forme des objets, pas sur les images transparentes : un petit objet fait surtout d'images, comme un buisson, ne maigrit pas. Une très grosse région peut demander une minute. Mesuré sur la salle de concert : 9,1 Mo ordinaire, 5,3 Mo compressé.

**À l'import (1.16.43).** La même case vaut pour **Importer GLB**. Cochée : le fichier est compressé avant d'être posé et envoyé aux autres visiteurs ; ses images PNG sans transparence passent en JPEG si c'est plus léger, sans changer de taille ; les reliefs et les reflets gardent leur format. Le message d'import donne le poids avant et après. Décochée : le fichier part tel quel. Un fichier déjà compressé n'est pas touché. La limite de 50 Mo se compte sur le fichier envoyé, donc après compression. Un GLB fait surtout d'images maigrit peu : s'il est refusé, réduire la taille de ses images.

**Le principe depuis la 1.15.188.** Les exports du créateur **corrigent le fichier d'origine** au lieu de le reconstruire. Noms, hiérarchie, `extras` et textures non touchées restent identiques, octet pour octet pour les images ; il change seulement : les nœuds effacés sont retirés, les objets déplacés prennent leur nouvelle position, rotation et échelle **dans leur propre nœud**, les objets importés sont ajoutés sous un nœud englobant, et l'état fantôme est écrit (voir plus bas). Sans compression, le fichier garde donc la taille de l'original, à l'objet importé près (mesuré le 15/12/2026 : une tuile de 21 Mo donne 21,4 Mo, une région de 11,5 Mo donne 12 Mo avec un objet importé ; avant, la reconstruction à plat donnait 36 Mo et 31,7 Mo, et plusieurs minutes de calcul).

- **Exporter** (bulle du clic, 1.15.119) : **l'objet seul**, fichier `OBJET.glb`. Avec **Élément** (§ 7.72), seulement la partie ou le groupe choisi, en un seul GLB, qui garde le nom de l'objet. L'objet garde la rotation et l'échelle qu'il a dans le monde (1.15.185), il est centré et son bas est à y = 0. Les textures de couleur sont écrites en PNG, les modes de transparence (`BLEND` / `MASK`) sont gardés, les maillages entièrement invisibles sont sautés, les normales ont une longueur de 1. Le bouton est offert à tous, sauf pour une page dont `NOM.config.json` porte `"noExport": true` : alors le créateur seul le voit. Cette clé s'écrit par `--no-export` de `glb2html.py` et de `oars2site.py` (1.15.200 ; `--allow-export` la retire ; `oars2site.py` met `--no-export` par défaut à une région neuve, pas à une mise à jour `--update`) ou avec `tools/config_regions.py` ; **ce n'est pas une protection** : les fichiers `.glb` des tuiles restent publics. Pas de bouton quand l'objet est à plus de 6 m (**S'approcher** d'abord). Depuis la 1.15.283, le fichier est compressé (meshopt, textures opaques en JPEG) : il se réimporte dans une page Web_3d à jour ; décocher **Compresser les GLB** dans Réglages pour Blender et les autres logiciels, qui ne lisent pas tous ce format.
- **Exporter tuile** (1.15.132, créateur, région en tuiles) : la **tuile où se tient l'avatar**, fichier `T_x_y-modifie.glb` (par exemple `T_1_0_0-modifie.glb`). Le bouton affiche « Export en cours... » et se désactive pendant l'export (1.15.188), comme **Exporter région**. Une ligne d'état, à la fin de la barre de boutons (en français, quelle que soit la langue de la page), dit « Tuile T_x_y - modifiee, non enregistree » (avec le nombre d'objets effacés et déplacés), « enregistree » après l'export, ou « rien a enregistrer », puis « Ailleurs non enregistrees » avec les autres tuiles modifiées. Un objet que le découpage a réparti sur plusieurs tuiles se retrouve dans plusieurs fichiers : exporter chacune des tuiles modifiées (la ligne d'état les liste). Le message de fin d'export donne le décompte : effacés, déplacés, importés, fantômes (1.15.256).
- **Exporter les tuiles modifiées (n)** (1.15.256, créateur, région en tuiles) : le bouton apparaît dès que **deux tuiles** au moins sont modifiées. Il télécharge un seul fichier, `tuiles-modifiees.zip`, avec un `T_x_y-modifie.glb` par tuile qui a des objets effacés, déplacés, importés ou fantômes ; le message donne le nombre de tuiles et le décompte total. Sortir les fichiers du zip et remplacer chaque tuile comme une tuile exportée seule (plus bas). **Non essayé** à la main dans une région en tuiles.
- **Sons effacés** (1.16.47) : ils sont dans `NOM.zones.json`, pas dans le GLB. Si des sons ont été effacés ou restaurés, **Exporter région** et **Exporter tuile** donnent un `.zip` avec le GLB et le `NOM.zones.json` à jour, et `tuiles-modifiees.zip` le contient aussi. Le bouton **Exporter les zones (n)** donne ce fichier seul. À copier dans le dossier de la région. Le fichier du site est relu en entier : zones privées et autres clés sont gardées. Un son effacé y reste, avec `"removed": true` : la page l'ignore, et une reconversion (`oars2site.py`) ne le remet pas. Pour le remettre plus tard : enlever cette clé, ou décocher « Son effacé » dans le viewer.
- **Lampes réglées** (1.16.88, § 5.26) : elles sont dans `NOM.lights.json`, pas dans le GLB. Le bouton **Exporter les lumières (n)** donne ce fichier à jour, à copier dans le dossier de la région ; les exports de tuile et de région le mettent aussi dans leur `.zip`. Seules les lampes réglées y changent. Une nouvelle conversion de l'OAR l'écrase : en garder une copie.
- **Objets PBR** (1.17.4) : les images de métal, de rugosité, de relief et d'ombres, et la répétition des images, sont gardées dans le fichier ; un métal exporté avant la 1.17.4 redevient noir à l'import : l'exporter de nouveau. Un tel objet est plus lourd. À l'import, il reçoit les **Reflets métalliques** de la page (§ 7.65) ; s'ils sont à 0, la page propose de les activer.
- **Exporter région** (1.15.130, refait en 1.15.189, créateur, région en **un seul GLB**) : tout le fichier corrigé, `SALON-modifie.glb`. Le bouton **n'apparaît qu'après une première modification** du créateur (déplacement, effacement, restauration, fantôme, import) et reste caché dans une région en tuiles. Le créateur doit être reconnu dès l'ouverture de la page (clé du salon retenue, ou `Creator`) : la page garde alors le GLB d'origine en mémoire ; sinon le message « Export complet : fichier d'origine non conservé, recharge la page » s'affiche.
- **Pendant un export** (1.16.35) : le bandeau « Export en cours… Ne pas quitter la région avant la fin. » reste affiché jusqu'au téléchargement. Fermer l'onglet, prendre un portail ou changer de région par la carte fait demander confirmation par le navigateur. À la fin, un message donne le nom du fichier de l'objet.
- **Fantôme** (1.15.189) : un objet fantôme est écrit avec `extras.ghost = true` (par l'export de tuile et par l'export de région) ; l'extra est retiré quand l'objet est redevenu solide. À l'ouverture, la page relit cet extra : le fichier rechargé garde ses objets traversables, sans que les visiteurs aient à faire quoi que ce soit. De même, un objet rendu solide de force est écrit avec `extras.solid = true` (1.15.262).
- **Porte rendue ouvrable** (1.16.5) : écrite fermée, avec `extras.door` sur le battant (`g` : numéro de la porte dans le fichier ; `v` : `[genre, côté, sens, angle, fermeture, lien, bruit]`, genre 0 à gonds ou 1 coulissante, fermeture en secondes, 0 : reste ouverte, bruit 0 ou 1, absent : 1) et sur les parties qui le suivent (`g` seul). La page relit cet extra à l'ouverture, en un seul GLB comme en tuiles.
- **Partie principale changée seule** (1.15.288) : dans le fichier exporté, sa forme passe dans un nœud à part, rangé sous le nœud d'origine (nom suivi de `__own`, `extras.ownPart = true`). Les autres parties restent où elles étaient, et l'image ne change pas.
- **Remplacer le fichier.** Copier le fichier exporté dans le dossier du site et lui rendre le nom d'origine : `T_x_y.glb` dans le dossier `NOM.tiles` pour une tuile (l'index `NOM.tiles.json` n'est pas touché) ; `NOM.glb` pour une page modulaire ; pour une page autonome (un seul `.html`), refabriquer la page avec `glb2html.py` à partir du fichier exporté, remis au nom d'origine dans le dossier de la région : c'est par ce nom que les portes, les lumières et les particules sont retrouvées (§ 6.18). Garder l'original à côté tant que le résultat n'est pas vérifié dans la page.
- **Limites connues** : après **Effacer**, les maillages restés sans nœud demeurent dans le fichier : il ne rétrécit pas. Dans une région en un seul GLB, la référence d'un objet est son nom, avec son rang quand plusieurs nœuds portent le même nom ; des noms très répétés rendent donc le repérage moins sûr. L'original d'une région en un seul GLB reste en mémoire pour le créateur seulement.
- **Essayé** : `tests/menu_objet.py` (export de l'objet seul, export de région : effacé, déplacé, fantôme, importé, bouton, validateur glTF sans erreur), `tests/tuiles_objet.py` (export de tuile : références, noms, hiérarchie et images identiques, validateur glTF sans erreur, fantôme), et par Klaatou le 15/12/2026 (Green Valley : tuile de 21,4 Mo ; `2Worlds_City.glb` : 12 Mo pour 11,5 Mo). **Non essayé** : l'ouverture du fichier exporté dans Blender pour une région en un seul GLB après plusieurs modifications.

### 7.74 Objets partagés entre visiteurs, case « Garder » et option `--no-edit-objects` (1.15.246 à 1.15.255)

**Ce qui est partagé.** Tout ce que le menu Placer (le pavé de déplacement, § 7.70) fait à un objet est vu en direct : **déplacement, rotation, tangage, roulis, taille, remise à l'origine**. Il en va de même pour **Effacer** et **Restaurer**, pour **Rendre fantôme** et **Rendre solide** (1.15.255 ; avant, personnel), et pour **Importer GLB** : le GLB est envoyé au serveur de présence (50 Mo au plus par fichier, option `--import-max-mb`), qui le rend aux autres visiteurs, déjà présents ou arrivés après. Chez les autres visiteurs, un objet posé ou importé est **solide** : leur grille de collision est refaite dès qu'il est posé (1.15.251) ou reçu (1.15.253, aussi dans une région en tuiles quand aucune tuile n'est chargée sous l'avatar). Un arrivant reçoit les GLB importés même si le modèle de la région n'est pas encore prêt : la page redemande toutes les 1,5 s jusqu'à réussir (1.15.252).

**Ce qui est gardé : le créateur et la case « Garder » (1.15.255).** Une modification (déplacé, effacé, fantôme, importé) faite par le **créateur** (§ 7.72) est gardée d'office. Celle d'un **visiteur** est vue en direct, mais **oubliée quand le salon se vide** (dernier visiteur parti) et jamais écrite sur disque. Le bouton **Modifiés (n)** (créateur seulement, en promenade ; sur écran tactile, dans le **Menu**) ouvre la liste des objets modifiés : pour chacun, son nom, ce qui a changé (effacé, fantôme, déplacé, importé) et une case **Garder**. Cochée, l'objet est gardé, aussi après un redémarrage du serveur ; décochée, il est oublié quand le salon se vide, et le fichier d'un GLB importé est alors supprimé. **Clé du salon saisie après l'arrivée** (1.15.265) : le serveur en est prévenu aussitôt, sans recharger la page ; ce que cette page a modifié depuis son arrivée est gardé aussi. Avant la 1.15.265, il fallait recharger la page puis refaire la modification. **Tout garder** et **Ne rien garder** (1.15.266) cochent ou décochent toute la liste d'un coup. La fenêtre se déplace par son titre et s'agrandit par son coin en bas à droite (souris) ; sa place et sa taille sont retenues par le navigateur ; double-clic sur le titre : place et taille d'origine.

**Retrouver un objet modifié (1.17.25)** : dans la liste **Modifiés**, le bouton **Voir** place l'avatar devant l'objet, tourné vers lui ; une flèche et un cadre le montrent 20 secondes, même à travers les murs. Pour un objet effacé, c'est sa place. **Retour arrière** ramène où l'on était.

**Ce que garde le serveur.** Pour chaque salon : la dernière place et la taille de chaque objet déplacé (3000 au plus), la liste des objets effacés, celle des objets fantômes, celle des objets solides de force (1.15.262), les portes rendues ouvrables (1.16.5) et les GLB importés (500 au plus et 2 Go au plus, options `--import-max-count` et `--import-room-mb`). Seuls les objets gardés sont écrits dans le dossier de l'option `--objects-dir` (défaut `presence_objets`, à côté du script ; `--objects-dir ""` : en mémoire seulement, perdu à l'arrêt) et relus au démarrage : un fichier `SALON_hash.json` par salon (nom du salon nettoyé, 40 caractères au plus, puis 8 caractères d'empreinte) et un fichier `SALON_hash.identifiant.NOM.glb` par GLB importé, `NOM` étant le nom d'origine nettoyé, 40 caractères au plus (1.15.251 ; les fichiers plus anciens, `SALON_hash.identifiant.glb`, restent lus). Un arrivant reçoit cet état avec le message `welcome` (`objs`, `objdel`, `objimp`, `objghost`, `objsolid`, `objdoor`, `objkeep`) ; la page applique ce qu'elle trouve, et retente pendant 3 minutes pour un objet d'une tuile pas encore chargée. Le fichier de la région n'est jamais modifié : pour garder un changement pour de bon, le créateur l'exporte (§ 7.73) et remplace le fichier sur le serveur ; **Garder** sert surtout aux essais.

**Remettre un salon à zéro.** Arrêter le serveur de présence (il garde l'état en mémoire et réécrirait le fichier), supprimer dans le dossier `--objects-dir` le fichier `SALON_hash.json` du salon et ses GLB importés (`SALON_hash.*.glb`), relancer le serveur. À faire après avoir remplacé le fichier de la région par un export : sinon le serveur continue d'envoyer ses modifications en plus de celles du fichier, et un GLB importé apparaît deux fois.

**Mise à jour du serveur.** Les lots 1.15.246, 1.15.251, 1.15.255, 1.15.262 et 1.15.265 changent `presence_server.py` : après `python build.py`, relancer le serveur depuis le `presence_server.py` de `dist\` (`PROCEDURES.md` § 6, étape 8).

**`--no-edit-objects` / `--allow-edit-objects`** (`glb2html.py`, défaut : permis, comme `--no-export`). L'option écrit `"noEdit": true` dans `NOM.config.json` : un visiteur ne peut plus **prendre, déplacer, effacer, restaurer ni importer** (la bulle n'a plus Prendre ni Effacer, le bouton « Effacés » disparaît, un message « L'auteur de cette page ne permet pas de modifier les objets » s'affiche). Le créateur (§ 7.72) garde tout. Le **serveur refuse aussi** ces messages d'un visiteur dans un salon fermé. `--update` ne touche à la clé que si l'une des deux options est donnée.

**Conduire a son propre drapeau** : `--no-drive-objects` / `--allow-drive-objects` écrit `"noDrive": true` ; sans lui, **Conduire reste permis même avec `noEdit`** (l'objet conduit est vu des autres, le serveur accepte ses positions), et inversement. Le créateur garde tout.

**Déclaration du salon.** Depuis la 1.15.246, la page envoie dans son `hello` si elle est celle d'un créateur (`Creator`, § 7.72) et si le salon est fermé aux modifications. Un `cr: true` (DJ, lumières, nuit, modération, journal des visites sans clé) n'est accepté **que dans un salon où une page s'est déclarée créateur** ; la déclaration est gardée avec les objets du salon. C'est une protection contre les accidents : le serveur ne peut pas lire `NOM.config.json`, donc un client qui triche peut se déclarer créateur. Contre cela, la clé du salon (`--no-trust-creator`, § 7.72) reste la seule vraie barrière.

**Limites.** Les messages du serveur font jusqu'à 64 Ko depuis la 1.15.246 (4 Ko avant) pour porter les morceaux de GLB. Un objet d'une tuile non chargée est repris plus tard ; un arrivant qui n'a pas la dernière version de la page ne voit pas ces changements. **Redémarrer le serveur de présence une fois** pour la 1.15.246.

**Essayé** : `tests/objets_partages.py` (vrai serveur, plusieurs pages Chromium : place, rotation, taille, effacement, import, salon fermé, client qui triche, déclaration du salon, redémarrage du serveur). **Non essayé** : tuiles, import très gros, Windows, Edge.

**Quand un DJ est actif** (1.16.89), les visiteurs ne modifient plus rien jusqu'à la fin du DJ ou son départ : ni importer, ni prendre, déplacer, tourner, changer de taille, effacer, restaurer, rendre fantôme ou solide, ni régler une lampe ou faire éclairer un objet. Un message le dit, et les boutons disparaissent. Un objet qu'un visiteur tenait retourne à la place où il était avant d'être pris. Ce qui était déjà fait reste. Le créateur garde tout, le DJ garde ses droits. Restent permis à tous : portes, interrupteurs, sièges, danse, conduite. Rien à régler ; le serveur refuse aussi ces messages (`presence_server.py` 1.16.89).

### 7.75 Revenir en arrière et lieux visités (1.15.295)

- **Revenir** : la touche **Retour arrière**, ou le bouton **« Revenir »**, ramène à l'endroit d'avant le dernier saut (double-clic, « Aller à », R, arrivée, portail, « Rejoindre », carte) ; chaque appui remonte d'un saut, aussi vers une autre région ou un autre site.
- **Lieux** : le bouton **« Lieux »** ouvre la liste des endroits quittés, du plus récent au plus ancien : un clic y retourne. **☆** garde un lieu et lui donne un nom, **×** l'efface, « Garder ici » garde l'endroit où tu es. Le dernier endroit est noté aussi quand tu fermes la page.
- **Où c'est enregistré** : dans le navigateur, séparément pour chaque site (environ 20 000 lieux ; ensuite les plus anciens sans étoile s'effacent).
- **Un seul historique pour tous les sites** : dans la fenêtre Lieux, « Nouveau fichier… » crée `lieux_web3d.json` sur le PC ; sur chaque autre site, « Fichier existant… » et ce même fichier. La page le tient ensuite à jour. Il faut Edge, Chrome ou un navigateur du même genre, et une page en `https` (ou locale). Si le navigateur redemande l'autorisation, le bouton affiche « Lieux (!) » : l'ouvrir, puis « Autoriser ».
- **Ailleurs** (Firefox, téléphone) : « Enregistrer une copie » et « Récupérer une copie ».
- Passer un portail ou la carte de la page dit à la page suivante, dans l'adresse (`#from=`), l'endroit quitté ; elle l'efface aussitôt de la barre d'adresse. L'autre site doit avoir une page en 1.15.295 ou plus.
- Test : `tests/lieux.py`.

### 7.76 Sauvegarde perso : fenêtre « Versions » (1.16.90, 1.16.94)

En promenade, **Menu**, **Objets**, **Versions**. La fenêtre liste ce que **vous** avez modifié pendant la visite : objets déplacés, effacés, fantômes ou solides, lampes, GLB importés ; pour un créateur, aussi portes, véhicules et danses. Un F5 ne l'oublie pas ; fermer l'onglet, si.

- **Enregistrer sur mon disque** : un fichier zip, au nom de la région et à la date du jour, avec vos GLB importés en entier. Ni les modifications ni les imports des autres n'y sont ; conduire un objet n'est pas une modification.
- **Restaurer un fichier** : chaque objet revient à sa place. Un objet introuvable dans la région est listé et reste dans le fichier. Un fichier d'une autre région demande une confirmation. Avec `--no-edit-objects`, rien n'est touché.
- **Dans une région en ligne** (1.16.94, `presence_server.py` 1.16.94) : la restauration ouvre une **version**, sous votre pseudo. Elle part de la région telle que son créateur la garde, sans les essais passagers des autres, plus votre fichier. Les visiteurs présents reçoivent un message ; dans la même fenêtre, chacun affiche **La région** ou une version, et change quand il veut. Une étiquette en haut de l'écran rappelle la version affichée ; un clic dessus revient à la région.
- **Ce qui se passe dans une version** : ceux qui l'affichent peuvent la modifier ensemble, et eux seuls le voient ; le même objet peut être déplacé autrement dans la région. Portes, interrupteurs et objets conduits restent vus par tous, en temps réel, sauf un GLB importé dans une version, qui n'existe que là. Tout le monde se voit et se parle ; quelqu'un peut donc sembler assis dans le vide. Le créateur qui affiche une version peut l'exporter (§ 7.73).
- **Fin d'une version** : bouton **Fermer ma version**, ou une minute après le départ de l'auteur (une coupure ou un F5 ne la ferme pas). Chacun revient à la région ; le serveur n'en garde rien. Une version par visiteur, dix par région. Tant qu'un DJ est actif, tout le monde est dans la région, et les versions se rouvrent ensuite.
- **Poser dans la région** (1.17.13, `presence_server.py` 1.17.13) : quand le fichier contient des GLB importés, la page demande **Poser dans la région** ou **En faire ma version**. Posés, ils sont vus de tous, sans rien choisir, et plusieurs fichiers posés par plusieurs visiteurs sont visibles ensemble. Ils partent une minute après celui qui les a posés (un F5 ou une coupure ne les enlève pas), ou tout de suite avec **Retirer mes objets posés** ; quand tous sont partis, la région est de nouveau celle d'origine. Restent ceux que le créateur garde (case **Garder**) ; les siens sont gardés d'office, comme toutes ses modifications. Le même fichier posé par deux visiteurs ne fait pas de double, et reste tant que l'un des deux est là.
- **Ce qui n'est pas posé** : ce que le fichier change aux objets de la région (déplacés, effacés, lampes), et, pour un visiteur, portes, véhicules et danses. La page le dit ; une version le montre. Une version montre la région telle que son créateur la garde, donc sans les objets posés par les visiteurs.
- **Deux lots au même endroit** : la page nomme les objets importés qui occupent la même place ; **Reprendre tout le lot** permet de décaler le sien. Rien n'est bloqué. Un import fait à la main, lui, reste jusqu'à ce que la région soit vide, comme avant. Essayé : `tests/poser_lot.py`.
- **Emporter ses objets dans une autre région** (1.17.12) : restaurer le zip là-bas, accepter l'avertissement, puis **Amener tout devant moi**. Tous vos objets importés arrivent ensemble, avec les mêmes places entre eux, en main d'un seul bloc ; U les pose. Ensuite, chacun se reprend seul avec Prendre, ou tous ensemble avec **Reprendre tout le lot** : le lot revient en main là où il est, sans venir devant vous. Les objets de l'ancienne région qui n'existent pas ici sont listés et laissés. Un nouvel enregistrement appartient à la nouvelle région, avec ses places à elle. Essayé : `tests/imports_ici.py`.
- **Contenu** : `sauvegarde.json` (places, effacés, réglages) et un dossier `imports`. Un zip refait par un autre outil est lu aussi.
- **Essayé** : `tests/sauvegarde_perso.py`, `tests/versions.py`.

### 7.77 Créer, déplacer et régler les zones dans la page : mode « Zones » (1.17.11, 1.17.12, 1.17.18 à 1.17.21)

Pour le créateur (`"Creator": true` ou clé du salon), en promenade : **Menu**, **Objets**, **Zones**. Chaque zone porte une étiquette à son nom, jusqu'à 60 m, 40 au plus (les plus proches).

- **Choisir une zone** : clic sur son étiquette, ou sur ce qu'elle montre (tableau, écran, modèle). Le pavé s'ouvre.
- **Déplacer** : les flèches du pavé (10 cm) ou du clavier, Page Haut et Page Bas ; Maj va plus vite ; **Précis** ou Ctrl : 1 cm et 1°. Un tableau, un écran ou un panneau glisse le long de son mur, même de biais.
- **Tourner** : tableaux, écrans, panneaux, modèles et points d'arrivée (une flèche montre le sens du regard).
- **Projecteur** : **Déplacer le point visé** choisit ce que les flèches bougent, le point éclairé ou le projecteur. Son balayage : voir plus bas.
- **Sons de jour et de nuit** au même endroit : ils bougent ensemble.
- **Annuler les changements de cette zone** remet sa place et ses réglages ; **U** ou **Poser** la lâche.
- **Une zone liée à un élément du modèle** (`mesh`) suit cet élément : elle ne se déplace pas ici.
- **Pendant le mode**, portails, liens, portes et sons ne réagissent pas aux clics ; le double-clic téléporte toujours.

**Ajouter une zone** (1.17.12) : la liste du pavé, sans zone choisie. Neuf genres : portail, lien, tableau, écran vidéo, modèle 3D, musique ou son, radio, projecteur, point d'arrivée. La zone apparaît à 3 m devant l'avatar, déjà choisie.

- Un tableau ou un écran se plaque sur le mur visé au centre de l'écran, à moins de 10 m.
- Un projecteur se place 4 m au-dessus de ce qu'il éclaire.
- Le premier point d'arrivée d'une région s'appelle `default` : c'est l'entrée.
- **Depuis la fenêtre DJ** (1.17.25) : **+ Projecteur**, **+ Musique**, **+ Radio**, **+ Écran vidéo** posent une zone que le DJ commande ; **Fermer** ramène à la fenêtre DJ.

**Réglages** ouvre une fiche : nom, fichier ou adresse, taille, rayon, déclenchement, et ce qui est propre au genre (couleur, intensité, portée, angle et groupe d'un projecteur, par exemple). Le résultat se voit aussitôt.

- Une vidéo, un modèle ou un dossier de sons doit déjà être dans le dossier de la région ; une image du PC se pose directement (voir plus bas). Une image ou un modèle introuvable est signalé dans la fiche.
- Ce qui n'est pas dans la fiche se règle dans le fichier et n'est jamais perdu : fondu d'un diaporama, radio à plusieurs flux, zone privée, pochette.
- **Musique et écran vidéo** (1.17.25) : **Liste commune** (`sync`) et, pour une musique, **Live du DJ** (`live`), § 5.20.
- **À enregistrer** (1.17.25) : au-dessus du bouton, le pavé nomme ce qui a changé, zone par zone.

**Poser une image du PC** (1.17.18) : la glisser depuis un dossier sur la page, à l'endroit du mur voulu ; le mode « Zones » s'ouvre tout seul. Ou bien, sans zone choisie, **Poser des images…** : elle va sur le mur visé au centre de l'écran.

- L'image se voit aussitôt, pour vous seul. **Enregistrer** la copie dans le dossier `medias` de la région, puis écrit le fichier des zones.
- **Plusieurs images à la fois** font un diaporama sur un seul tableau, dans l'ordre des noms (2 avant 10). Elles vont dans `medias/diaporama_1` (ou le numéro libre suivant). La fiche règle la durée d'une image et l'ordre au hasard.
- **Nom déjà pris** par une autre image : la nouvelle s'appelle `photo_2.jpg`, rien n'est écrasé. La même image n'est pas copiée deux fois. Les signes interdits dans un nom de fichier deviennent `_`.
- **Très grande image** (plus de 2048 pixels de côté, ou de 4 Mo) : la page propose de la réduire, en JPEG, ou en WebP si elle a des parties transparentes. Un GIF n'est jamais réduit.
- **Changer l'image d'un tableau** : sa fiche, **Choisir un fichier…**.
- Formats : jpg, png, webp, gif, avif. Le texte après le premier `-` du nom devient la légende, comme pour les autres tableaux.
- Sans accès au dossier, un `NOM.medias.zip` est téléchargé avec le fichier des zones : le décompresser dans le dossier de la région.

**Balayage d'un projecteur** (1.17.19) : la lumière suit un trajet, le projecteur reste fixe.

- Choisir le projecteur, regarder le sol ou un mur (une croix marque le centre de l'écran), puis **Ajouter un point au balayage**. Le point éclairé d'avant devient le début du trajet. Regarder ailleurs, recommencer : 64 points au plus.
- Le trajet se dessine avec un numéro par point. Un clic sur un numéro le choisit : les flèches le déplacent, **Supprimer le point** l'enlève, et un ajout se place juste après lui. **Déplacer le point**, relâché : les flèches bougent de nouveau le projecteur.
- La fiche règle la vitesse et la fin du trajet, aller-retour ou en boucle. S'il ne reste qu'un point, le projecteur redevient fixe.

**Scènes du DJ** (1.17.19) : sans zone choisie, **Scènes du DJ…** (page avec coquille commune).

- Les cases allument ou éteignent chaque projecteur, et les lumières de l'OAR, **pour vous seul**, tant que la fenêtre est ouverte.
- Donner un nom, puis **Enregistrer comme scène** : l'état des cases devient une scène de `NOM.scenes.json`. Le même nom remplace la scène, si elle n'a que des lumières.
- **Avec couleur, force et balayage** (1.17.26) : la scène garde aussi les réglages du moment, faits avec **Régler** dans la fenêtre DJ ; ils sont montrés ici, et la case est cochée d'elle-même s'il y en a. Un projecteur allumé jamais réglé est rendu aux réglages du créateur.
- **Voir** montre les lumières d'une scène ; on peut aussi la renommer, la monter, la supprimer. Un projecteur absent de la région est nommé.
- **Enregistrer**, dans le pavé, écrit le fichier ; l'ancien reste en `NOM.scenes.bak.json`. Musique et attentes s'écrivent à la main (§ 5.20) et ne sont jamais touchées. Un dossier dont les scènes diffèrent de celles de la page est refusé.
- Une scène se joue dans la fenêtre **DJ**. Huit projecteurs éclairent à la fois (§ 5.25), les plus proches du visiteur.

**Lumières** (1.17.31) : sans zone choisie, **Lumières…** (page avec coquille commune). Vous seul voyez les réglages jusqu'à l'enregistrement, qui les écrit dans `NOM.config.json`.

- **La région s'ouvre de nuit** (`night`) et **Éclairage de base** (`ambient`) : plus la région est sombre, plus les projecteurs et leurs faisceaux ressortent.
- **Faisceaux des projecteurs** (`beams`) et **Projecteurs allumés ensemble** (`maxSpots`), § 5.25.
- Ce sont les valeurs de départ : un visiteur qui a réglé la sienne la garde.

**Mer** (1.17.20) : sans zone choisie, **Mer…** (page avec coquille commune). Vous seul voyez les réglages jusqu'à l'enregistrement ; une croix marque le point visé.

- **Afficher la mer**, sa couleur, son niveau en mètres. **Mettre l'eau au niveau visé** : regarder un quai ou une plage, l'eau s'y met.
- **Vagues animées** : leur hauteur, et les **zones calmes** où elles s'effacent (rayon où l'eau est plate, et largeur du fondu autour, 1.17.36). C'est l'ancien « trou » du viewer : l'eau y reste. La première existe toujours ; **Ajouter une zone calme ici** en crée une au point visé, 9 au plus (1.17.21).
- **Ajouter un trou ici** : un cercle où l'eau n'est pas dessinée, sur toute sa hauteur, pour une cave ou une cale. Viser le fond. 16 au plus par région (1.17.21) ; deux trous qui se touchent n'en font qu'un, pour une cave en longueur. Rien n'y flotte : un bateau a besoin d'eau.
- **Trous et zones calmes** se choisissent par leur numéro. Le rayon se règle, les flèches de la fenêtre déplacent de 50 cm (Ctrl : 10 cm), **Mettre ici** envoie au point visé, **Retirer** enlève.
- **À quoi sert une zone calme** : garder l'eau plate autour de l'île (sinon les vagues passent à travers les pontons, les caves et les maisons au ras de l'eau), dans un lagon, dans un port. C'est un cercle : il ne suit pas les côtes. Celle d'origine convient à une île au centre d'une région de 256 m ; une grande région ou une île décalée demande de la déplacer ou d'en ajouter. La fenêtre montre le rayon vraiment plat ; dans le fichier, `radius` (ou `hole`) est le rayon où les vagues ont la moitié de leur hauteur, et `fade` la moitié de la largeur du fondu. La mer n'a un point que tous les 10 m environ : la fenêtre en tient compte.
- **Enregistrer** écrit dans `NOM.config.json` les seules valeurs changées ; l'ancien fichier reste en `NOM.config.bak.json`.
- Un visiteur qui règle lui-même la mer dans Réglages garde son choix, jusqu'à ce que le créateur la change de nouveau.
- Sans la page : `--sea-hole X Z R` et `--calm-zone X Z R F` de `glb2html.py`, répétables, ou `"seaHole": [{ "x": 12, "z": -40, "radius": 8 }]` et `"calmZones": [{ "x": 80, "z": 20, "radius": 30, "fade": 10 }]` dans le fichier, dans le repère des zones.

**Copier** pose la copie à côté ; celle d'un tableau reste sur le même mur, et le point visé d'un projecteur suit. **Supprimer** retire la zone ; **Rétablir** fait revenir la dernière supprimée, jusqu'à l'enregistrement.

**Enregistrer** écrit `NOM.zones.json` dans le dossier de la région, choisi une fois et retenu par le navigateur. Une région sans zones : le fichier est créé, et le dossier se reconnaît à son `NOM.config.json`.

- L'ancien fichier est gardé en `NOM.zones.bak.json`, une seule copie, remplacée à chaque enregistrement.
- Seul ce qui a changé est écrit : les zones privées, que la page ne voit pas, et les autres clés restent. Une zone réglée qui était à l'ancien format (`type`, `target`) passe au format actuel. Après une suppression, les zones sans `id` reçoivent celui que la page leur donnait. Un dossier sans ce fichier, ou un fichier qui n'a pas les mêmes zones, est refusé et rien n'est écrit.
- Il faut Edge ou Chrome, et une page ouverte en `https` ou sur `localhost`. Ailleurs, le fichier est téléchargé : le copier dans le dossier de la région.
- **Le dossier choisi doit être celui que le site montre.** Chez un hébergeur, enregistrer dans la copie du PC, puis l'envoyer.
- Avant l'enregistrement, vous seul voyez les changements, et un F5 les efface. La région reste ouverte aux visiteurs pendant ce temps.
- Après, les visiteurs les voient en rechargeant la page. Quand le site montre déjà le nouveau fichier, une ligne du chat le dit à ceux qui sont là ; sinon, la page rappelle d'envoyer le fichier chez l'hébergeur.

Pas encore dans la page : copier une vidéo, un son ou un modèle dans la région. Les copier à la main dans son dossier. Essayé : `tests/zones_deplacer.py`, `tests/zones_creer.py`, `tests/zones_images.py`, `tests/zones_balayage.py`, `tests/zones_mer.py`.

### 7.78 Région privée : un mot de passe à l'entrée (1.17.16)

Avec une clé `password` dans `NOM.config.json`, la page demande le mot de passe avant de charger quoi que ce soit d'autre : ni modèle, ni zones, ni nom de la région. Le navigateur le retient. Le serveur de présence n'y est pour rien : il sert au chat et aux avatars, comme ailleurs.

- **Le mettre ou le changer** : créateur (`"Creator": true` ou clé du salon), en promenade, **Menu**, **Objets**, **Région privée**. La page écrit dans le dossier de la région, comme le mode « Zones » (§ 7.77) : Edge ou Chrome, sur le PC qui a ce dossier. Le mot de passe y est brouillé ; l'ancien fichier reste en `NOM.config.bak.json`.
- **À la main** : `"password": "sesame"`. Il est alors lisible par qui ouvre le fichier.
- **Après un changement**, l'ancien mot ne marche plus, même dans un navigateur qui l'avait retenu. Un invité encore là est renvoyé à l'entrée dans la minute. Une région qui était ouverte ne renvoie personne : ceux qui y sont restent jusqu'à leur F5.
- **Ouvrir à tous** vide la clé.
- **La carte** : `glb2html.py --scan-sites` n'y met pas une région privée, et l'en retire ; sa place (x, y) est affichée. Refaire la page avec `glb2html.py` garde le mot de passe.
- **Ce que ça protège** : l'entrée, contre les curieux. Les fichiers ne sont pas chiffrés : qui connaît leur adresse peut les télécharger. Une page autonome n'a pas de mot de passe.

Essayé : `tests/region_privee.py`.

## 8. Charger une région en tuiles dans la page (`glb2html.py --tiles`, v30)

Une région de plusieurs centaines de Mo ou de plusieurs Go ne tient pas dans un navigateur : après `glb2tiles.py` (§ 4.1), la **coquille** charge seulement les tuiles proches de l'avatar et décharge les lointaines, et (v31) affiche au loin la **vue d'ensemble légère** `NOM.overview.glb` quand elle existe. Sans le champ `tiles` dans `NOM.config.json`, la page se comporte exactement comme avant (un seul `NOM.glb`).

### 8.1 Les commandes (PowerShell, une seule ligne)

| Pour                          | Commande                                                                                                               |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Découper                      | `python glb2tiles.py "P:\regions\4X4.glb" --exclude "Freebies"` (écrit `4X4.tiles.json` et `4X4.tiles\` à côté du GLB) |
| Mettre la région dans le site | `python glb2html.py --shared-shell -o "P:\site\4X4.html" --tiles "P:\regions\4X4.tiles.json"`                          |
| Ouvrir                        | `http://…/index.html?region=4X4` (la coquille commune, comme `REFERENCE_JSON.md` § 11.12)                                                     |
| Essayer un autre rayon        | `index.html?region=4X4&radius=300`                                                                                     |
| Changer un réglage            | relancer la même commande avec l'option : rien de lourd n'est recopié                                                  |

`-o` désigne la région (son nom sans extension). Pas de `.glb` en entrée. `--tiles` seul (sans `--shared-shell`) donne une coquille propre `4X4.html`. Sont écrits : `4X4.config.json` (champ `tiles`), `4X4.zones.json` (si absent ou si une source de zones est donnée), la coquille et `lib/` s'ils manquent. **`4X4.tiles.json` et le dossier des tuiles ne sont copiés que s'ils ne sont pas déjà à côté de la page** : mettre `-o` dans le dossier des tuiles évite toute copie (« tuiles déjà à côté de la page : rien n'est copié ») ; sinon le script copie ce qui manque ou a une autre taille, fichier par fichier, et dit combien. Il n'y a pas de `4X4.glb`. Comme tout mode modulaire, la page demande http/https.

### 8.2 Les paramètres (dans `NOM.config.json`, avec leurs options)

| Clé / option                                | Défaut    | Sens                                                                                                                                                              |
| ------------------------------------------- | --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tileRadius` / `--tile-radius`              | 150       | m : charger les tuiles dont la **boîte** (min / max de `NOM.tiles.json`) est à moins de ce rayon de l'avatar, en plan X,Z (distance 0 = l'avatar est dans la boîte) |
| `tileMargin` / `--tile-margin`              | 60        | m : décharger au-delà de rayon + marge (hystérésis : pas de va-et-vient à la limite)                                                                              |
| `tileMaxMB` / `--tile-max-mb`               | 200       | Mo de tuiles chargées en même temps (poids des fichiers `.glb`)                                                                                                   |
| `tileMaxTriangles` / `--tile-max-triangles` | 8 000 000 | triangles de tuiles chargées en même temps                                                                                                                        |
| `tileConcurrency` / `--tile-concurrency`    | 4         | téléchargements simultanés                                                                                                                                        |

`?radius=NNN` dans l'adresse remplace `tileRadius` pour cette ouverture (10 à 5 000). Ces clés n'existent dans la config que pour une région en tuiles.

### 8.3 Ce que fait la page

- **Départ.** Les tuiles autour du point de départ se chargent d'abord, les plus proches en premier : l'arrivée du lien (`#spawn=…`, sinon l'arrivée `default`) si la page est ouverte par un portail, sinon la cible de la caméra. « Chargement… » reste affiché jusqu'à ce que les tuiles qui contiennent ce point soient prêtes (ou en échec) ; les autres arrivent ensuite. Un sol partiel est normal tant que tout n'est pas là : une tuile ne contient que ses patches de terrain et ses objets.
- **Pendant la visite.** Le point de référence est l'avatar en promenade, ou la cible (le cercle d'atterrissage) en vue globale. Toutes les 250 ms : déchargement des tuiles au-delà de rayon + marge, chargement de celles du rayon. Si `tileMaxMB` ou `tileMaxTriangles` serait dépassé, les tuiles **chargées les plus lointaines** (d'au moins 30 m plus lointaines que celle à charger, sauf si celle-ci contient l'avatar) partent d'abord, et seulement si la place gagnée suffit (1.15.304 : avant, des tuiles partaient et revenaient en boucle, et les feuillages lointains clignotaient) ; une tuile qui contient l'avatar est chargée même si elle dépasse seule le budget (avertissement en console).
- **Mémoire.** Une tuile déchargée libère ses géométries, matériaux, textures et images décodées. Le budget compte le **poids des fichiers** : des textures décodées pèsent bien plus en mémoire graphique que leur fichier compressé ; en cas de page lourde, baisser `tileMaxMB` ou `tileRadius`. La grille de collision de chaque tuile coûte environ 36 octets par triangle de sol et de mur, plus l'index : à 8 millions de triangles, compter plusieurs centaines de Mo.
- **Promenade et collisions.** Une grille de collision est construite par tuile, par tranches pour ne pas figer l'image, et supprimée avec la tuile. Sol et murs ne viennent que des tuiles prêtes. L'avatar **n'avance jamais vers un point dont une tuile n'est pas prête** : il reste sur place, le texte « Chargement du sol… » s'affiche, et il repart dès que la tuile est prête (jamais de chute). **F** attend la tuile sous l'avatar avant de démarrer la promenade (F de nouveau : annuler) ; un portail interne ou un double-clic vers une zone non chargée attend de même. Les patches de terrain ont des bords communs : le sol se prolonge d'une tuile à l'autre sans marche.
- **Tuile en échec** (fichier absent, HTTP 404, GLB illisible) : message en haut de la page et dans la ligne d'information, avertissement en console, nouvelle tentative 3 s, 6 s, 12 s… jusqu'à 30 s après. Les autres tuiles ne sont pas retardées. Un avatar ne traverse pas la boîte d'une tuile en échec (même règle que « pas prête »).
- **Ligne d'information** (texte seul), dans le panneau d'aide en bas à gauche (masquable avec H), sinon dans un petit cadre : « Tuiles : 7 chargées / 106 · 74 Mo · 2,10 M triangles », avec « · 2 en cours » et « · 1 en échec (nouvelle tentative) » quand il y en a, puis (v31) « · Vue d'ensemble (à part) : 23,1 Mo · 1,40 M triangles » : la vue d'ensemble est comptée à part, hors des 200 Mo / 8 M triangles du budget.
- **Vue d'ensemble (v31).** Si `NOM.tiles.json` mentionne `overview`, la page la charge **en premier** (avant toute tuile), avec les mêmes règles de sécurité de chemin que les tuiles. Elle montre toute la région en géométrie légère, sans image. Chaque cellule (un nœud par fichier de tuile) est **masquée dès que la tuile détaillée correspondante est affichée** et réaffichée quand la tuile est déchargée ou en échec : jamais les deux, jamais de trou pendant un chargement. Elle ne sert **ni aux collisions, ni au sol, ni à « Chargement du sol… »** (la promenade attend toujours la tuile), et n'entre pas dans le budget `tileMaxMB` / `tileMaxTriangles`. Un **double-clic** dessus en vue globale place la cible sur le point lointain ; le sol réel est repris quand sa tuile est prête. Si elle est introuvable ou illisible : avertissement en console, « Vue d'ensemble indisponible » dans la ligne d'information, la région fonctionne comme en v30.
- **Vue globale.** Avec la vue d'ensemble, la caméra se cadre sur **toute la région** (distance maximale, brouillard et plan lointain suivent l'étendue). Sans elle (ancien `NOM.tiles.json` ou `--no-overview`), comme en v30 : seules les tuiles chargées autour de la cible, et la caméra se cadre sur le rayon de chargement.
- **Sortie de promenade (v31).** F pour sortir place la cible de la vue globale au sol sous l'avatar et garde le décalage de caméra d'avant l'entrée en promenade ; le chargeur suit cette cible, donc les tuiles autour de l'avatar ne sont pas déchargées.

### 8.4 Repère, rotation, mer, zones

- **Repère.** Celui du modèle d'origine : **aucun recentrage** (les tuiles gardent leurs coordonnées). Les coordonnées des zones, arrivées, cible de caméra et trou de la mer sont donc dans ce repère, pas dans celui du viewer (qui recentre le modèle entier, ce qu'on ne peut pas faire avec des tuiles). `--rotate` (0, 90, 180, 270) tourne la racine des tuiles autour de l'axe vertical passant par l'origine ; comme au § 9.1, les valeurs stockées sont dans le repère déjà tourné, et la cible par défaut écrite par `--tiles` l'est aussi.
- **Cible et mer par défaut.** Sans `--target`, la cible de caméra est le centre de l'étendue des tuiles, à 20 m de hauteur ; sans `--sea-y`, la mer est au niveau d'eau inscrit dans l'index des tuiles (`waterHeight`, § 3.13), sinon à 20 m (l'eau d'OpenSim). La mer est centrée sur le centre de l'étendue ; le trou (`--hole`, `--hole-x`, `--hole-z`) est relatif à ce centre. Pour retirer la mer : `--no-sea`.
- **Zones libres** (cylindres à coordonnées, arrivées, portails, panneaux) : comme avant. **Zones liées à un objet** (champ `mesh`, v32) : si les tuiles portent les références d'objets (`glb2tiles.py` v32, § 4.1), la zone **apparaît quand la tuile qui contient l'objet est chargée** et disparaît quand elle est déchargée : cliquable, touche E à moins de `radius` m de l'objet, comme en mode GLB unique. Un objet réparti sur plusieurs tuiles : la zone suit la **boîte de l'objet entier** (stockée dans les tuiles), dès qu'**un** morceau est chargé. Tuiles d'avant la v32 : zone **ignorée**, avec « zone « id » ignorée : liée à l'élément « … » … (tuiles écrites sans références d'objets : redécouper avec glb2tiles v32) » en console, et un avertissement de `glb2html.py` à la génération. Présence, chat, carte des mondes, portails : inchangés. Le viewer ouvre maintenant une région en tuiles (§ 5.14).
- **Position affichée (v32).** Le panneau d'aide (touche H, en bas à gauche) donne en texte la **position de la cible** en vue globale, ou de l'**avatar** en promenade : « Position cible (vue globale) : x 123.5 · y 15.0 · z -77.7 m », en mètres, une décimale, dans le repère du modèle d'origine : celui des zones. Pratique pour noter un endroit.

### 8.5 Limites de cette version

- La vue d'ensemble est grossière : les petits objets (sous `--ov-threshold`), le verre et les objets à squelette n'y figurent pas, les couleurs sont unies, le terrain est au pas de 4 m ; à la limite d'une tuile chargée, la hauteur du sol peut différer de quelques décimètres entre la tuile (1 m) et la vue d'ensemble (4 m).
- Les meshes partagés entre tuiles sont dupliqués dans chaque tuile qui les utilise (tuiles autonomes) : plus de Mo téléchargés.
- Un mesh unique plus lourd que le budget de `glb2tiles.py` reste dans une seule tuile (pas de découpage par triangles).
- Une tuile très lourde en triangles reste coûteuse à analyser : la construction de sa grille de collision est découpée, pas supprimée.
- Pas encore de textures de terrain d'OpenSim (couleurs par sommet de `oar2glb.py`).

### 8.6 Démarrage avec une arrivée (`#spawn=`, `#pos=`) dans une région en tuiles

**Ce qui se passait (mesuré, 22/10/2026).** Avec un lien `#spawn=chateau`, le chargeur prenait l'arrivée pour référence pendant **4 secondes seulement**, puis revenait à la cible de caméra par défaut. Si la tuile de l'arrivée n'était pas prête à ce moment-là (tuile lourde, processeur ou réseau lents), elle était **déchargée et son téléchargement abandonné**, les tuiles autour de la cible se chargeaient à sa place, et la page attendait 120 secondes avant de continuer, **derrière un écran noir sans aucun texte**. Reproduit sur une région synthétique de 16 tuiles dont deux de plus d'un million de triangles (23 Mo, `tests/glbfab.py`), processeur ralenti 10 fois (outils de développement de Chromium) : écran noir **121,6 s**, avatar en promenade à **125,7 s** ; avec la v33 : promenade à **7,1 s**. Sans ralentissement : 2,6 s avant, 1,6 s après. La cause mesurée est la fenêtre de 4 s (la tuile de l'arrivée, déchargée, était redemandée plus tard) ; la construction de la grille de collision n'en était pas la cause sur cette région synthétique (142 ms de calcul pour 1 million de triangles sans ralentissement, 2 s à x10).

**Ce que fait la v33.**

- Le point d'arrivée demandé (`#spawn=ID`, ou `#pos=x,y,z,yaw`, ou l'arrivée `default` à l'ouverture sans lien) est la **référence du chargeur jusqu'à ce que la promenade démarre** (ou que la cible de la vue globale soit déplacée), jamais la cible de caméra.
- La ou les tuiles qui contiennent ce point démarrent **avant la vue d'ensemble et avant toute autre tuile** ; **aucune autre tuile ne démarre** tant que celles-là ne sont pas prêtes (ou en échec).
- Leur grille de collision passe en premier dans la file, avec un **budget de temps par image de 40 ms** (6 ms pour les autres tuiles). Pendant une promenade, la grille de la tuile qui contient l'avatar passe **toujours** avant les autres.
- **Jamais d'écran noir sans texte** : dès le début, « Chargement du sol… 0/1 tuile prête · 3 s » (tuiles prêtes sur tuiles attendues, temps écoulé), sur fond noir et texte blanc encadré. **Après 15 s**, l'écran noir est retiré : on voit la scène (vue d'ensemble comprise) avec le texte, et la promenade démarre dès que la tuile est prête. Après 60 s, le texte ajoute « attente longue (tuile lourde ou réseau lent) » ; le délai de 120 s n'existe plus. **Depuis la 1.8.6**, pour une région en tuiles ouverte par un lien avec une arrivée (`#spawn=` ou `#pos=`), ce fond noir n'est plus posé du tout : la vue globale, puis la vue d'ensemble dès qu'elle est prête, restent visibles sous le texte, comme quand on vient de la vue globale ; la promenade démarre dès que la tuile est prête, par un changement net de vue. Une région en GLB unique garde le fondu noir pendant son chargement, court. La durée du chargement ne change pas. Test : `tests/demarrage_lien.py`.
- Si le chargement échoue, le message d'erreur n'est plus caché derrière l'écran noir.

**`#pos=x,y,z[,yaw]`** (nombres seulement, point décimal, valeurs bornées à ±100 000 ; autre chose est ignoré) : arrivée anonyme à ce point, avec les mêmes règles de chargement. Le repère est celui du modèle d'origine en mode tuiles, celui de la page (modèle recentré) en mode GLB unique. Le panneau d'aide propose **« Copier le lien de ma position »** : adresse de la page (avec `?region=`) suivie de `#pos=x,y,z,yaw` (2 décimales), lisible à l'ouverture ; sans clipboard, le lien est écrit dans un champ du panneau.

**`#look=x,y,z`** (1.16.14), à ajouter après `#pos=` : une fois l'avatar posé, la page le place là où l'on voit ce point, tourné vers lui, et montre le point pendant 20 secondes par une flèche visible à travers les murs. Même repère que `#pos=`. Les liens de `scripts_oar.py` s'en servent.

**Une ligne par tuile dans la console** (touche F12 du navigateur) quand elle devient prête ou échoue, à coller dans le chat de diagnostic :

```
[tuile] NOM.tiles/T_3_0_1.glb prête : 14.0 Mo · 1002668 triangles · attente avant téléchargement 0 ms · téléchargement 278 ms · analyse du GLB 28 ms · attente en file de grille 53 ms · construction de la grille 142 ms de travail (1004 ms écoulées) · total 1310 ms
[tuile] NOM.tiles/T_3_2_4.glb : échec après 2100 ms (HTTP 404)
```

« Construction de la grille » = temps de calcul réellement consommé ; « écoulées » = temps d'horloge entre l'entrée dans la file et la fin (comprend le rendu des images). `viewer.tilesState().log` (console du navigateur : `__viewer.tilesState().log`) donne les mêmes valeurs en nombres.

### 8.7 `glb2html.py --tiles --zones` avec le fichier déjà en place

Si `--zones FICHIER` désigne **le `NOM.zones.json` de destination** (même chemin une fois résolu, absolu ou relatif), rien n'est copié, rien n'est réécrit, rien n'échoue : le script dit « zones déjà en place ». Le fichier n'est donc pas filtré par le profil `public` ni reformaté. Sans `--zones`, un `NOM.zones.json` existant est de toute façon conservé.

### 8.8 La ligne des tuiles

En région en tuiles, la fenêtre Informations / État (touche I) donne, chacun sur sa ligne : les tuiles chargées (`Tuiles : N chargées / total · Mo · triangles`, avec « en cours » et « en échec »), la ou les tuiles sous l'avatar en promenade (`Tuile(s) sous l'avatar : T_3_0_5.glb` ; deux noms quand les boîtes se chevauchent ; rien hors promenade) et la vue d'ensemble. Le poids affiché est celui des fichiers **réellement reçus** ; le budget `tileMaxMB` continue de compter les `bytes` de `NOM.tiles.json` (poids d'avant compression), donc une région compressée charge autant de tuiles qu'avant. Le viewer affiche la même mention. `tilesState()` donne `here` (tuiles sous l'avatar), `got` (poids reçu) et `bytes` (budget).

### 8.9 Région en tuiles renommée

`NOM.overview.glb` garde dans chaque nœud le chemin de sa tuile tel qu'il était au découpage (`NOM.tiles/T_3_0_0.glb`). Jusqu'à la v51, renommer à la main les dossiers et les chemins de l'index laissait la vue d'ensemble **visible sous les tuiles détaillées** : surfaces superposées, moirures et plaques sombres sur le terrain et les rochers (cas de Klaatou, région Houses, 25/10/2026). Depuis la v52, la page retrouve la cellule par le **nom du fichier de la tuile** quand le chemin complet ne correspond pas (nom unique dans une région ; sinon la cellule reste visible, jamais de trou). Pour renommer une région en tuiles : renommer `NOM.tiles`, `NOM.overview.glb`, `NOM.tiles.json`, `NOM.config.json` et `NOM.zones.json`, corriger dans l'index les chemins `file` des tuiles et `overview.file`, corriger le champ `tiles` de la config, puis copier la coquille `index.html` de la v52. Il n'y a pas à régénérer la vue d'ensemble.

## 9. Carte des mondes

La carte des mondes (`carte.html`) présente les régions d'un même site à partir de `regions.json`, qui se prépare dans le viewer ou avec `glb2html.py --scan-sites`. Format de `regions.json` : `REFERENCE_JSON.md` § 11.6. Les paquets `galerie-photos.zip` et `region-simple.zip` ont leur propre carte, avec une seule région : `site/carte.html`, `site/regions.json` (la fiche) et `site/vignette.jpg` (320 x 320 pixels) ; leur script de renommage tient la fiche à jour. C'est une page de présentation que le créateur peut compléter d'autres fiches.

### 9.1 Carte des mondes

Dans la section **Carte des mondes**, le champ **Point d'arrivée des visiteurs (identifiant)** dit où arrive quelqu'un qui vient de la carte. Le viewer indique sous ce champ :

- ✔ si cette arrivée existe dans la région ;
- ⚠ sinon (le visiteur apparaît alors au point de départ habituel de la touche F).

### 9.2 Créer la carte des mondes

1. **Chaque région est enregistrée dans un même `regions.json`**, à côté des pages (un seul dossier de pages, une coquille commune). Pour chaque région déjà générée, une commande `--update --register`, **une seule ligne PowerShell** (nom, position sur la grille OpenSim, vignette facultative de 140 Ko au plus à côté de la page) :
   
   `python glb2html.py --update -o "NOM.html" --shared-shell --register regions.json --region-name "Nom affiché" --region-xy 1000,1001 --thumb vignette.png`
   
   La fiche reçoit l'adresse `index.html?region=NOM`, le salon et le serveur de présence de la config de la région. Redonner la commande met la fiche à jour (identifiée par le salon), sans doublon.

2. **Générer la page web de la carte** : `python glb2html.py --update -o "NOM.html" --shared-shell --map-page carte.html` (elle lit les régions de `regions.json` enregistrées dans la config de la région `NOM`). Pour qu'elle contienne toutes les régions, exécute-la **après** les enregistrements, ou donne `--map regions.json --map-page carte.html`.

3. **L'ouvrir par le serveur web**, pas depuis le disque : le dossier contenant `carte.html`, `index.html`, `lib/` et les régions est servi en http(s) (`python -m http.server` pour un essai, ou n'importe quel serveur web), puis ouvre `http://ADRESSE/carte.html`. Chaque lien de la carte ouvre la région à son point d'arrivée, avec le pseudo saisi en haut de la page.

4. **Les pages des régions** affichent la carte avec la touche **M** (**Ctrl+M** en promenade) : `--map-url http://ADRESSE/regions.json` (plusieurs adresses séparées par des virgules, fusionnées) les fait relire `regions.json` à chaque ouverture, sans régénérer les pages.

**Depuis la v47** : la page carte peut aussi être une `carte.html` universelle, sans région dedans, qui relit `regions.json` à chaque ouverture (§ 9.7).

### 9.3 `--update` et la carte des mondes

`glb2html.py --update` accepte maintenant aussi `--register FICHIER`, `--region-name`, `--region-xy`, `--region-url`, `--region-spawn`, `--thumb`, `--map`, `--map-url` et `--map-page FICHIER.html` : il applique ce qui est donné et garde tout le reste (config et zones, comme avant). Le salon et la présence de la fiche viennent de la config existante quand tu ne les redonnes pas.

**Avec `--update`, les chemins relatifs de `--register`, `--map`, `--map-page` et `--thumb` sont relatifs au dossier de la page (celui de `-o`)**, et non au dossier des outils ni au dossier de lancement ; le message de fin le rappelle avec le dossier. Un chemin absolu est respecté. `--region-name`, `--region-url`, `--region-xy`, `--region-spawn` et `--thumb` sans `--register` sont ignorés avec un avertissement.

**Sans `--update`**, l'ancien comportement est conservé (un chemin relatif de `--register` est cherché dans le dossier de lancement, sinon dans le dossier des outils, où il est créé) ; quand le fichier n'est pas à côté de la page `-o`, une ligne dit où `regions.json` est écrit et propose `--update` ou un chemin complet.

### 9.4 La tuile de la carte

Sous le nom, une ligne de texte (jamais de couleur seule) : « 3 visiteurs » puis « 1 promeneur » sur deux lignes (v52 ; en anglais « 3 visitors · 1 walker » sur une ligne). Depuis la 1.15.301, une région vide n'affiche rien. Les visiteurs comptent les promeneurs **et** les spectateurs (pages ouvertes en vue globale) ; les promeneurs ne sont indiqués que s'il y en a. La ligne n'apparaît que si la fiche a un salon (`room`) et un serveur de présence (`presence`, ou celui de la page). Le mot « visiter → » a disparu : une **bulle** au survol dit ce que fait le clic (« Cliquer pour entrer dans la région (arrivée : default) »). La région où l'on se trouve garde « ● vous êtes ici ». Au doigt, il n'y a pas de survol, donc pas de bulle. Même affichage sur la page carte et dans la carte ouverte par M.

### 9.5 Adresse facultative

L'adresse sous chaque tuile est **masquée par défaut**. Elle s'affiche si `showUrl` vaut `true` dans l'en-tête de `regions.json` (`REFERENCE_JSON.md` § 11.6), ou si le visiteur coche la case « Afficher les adresses » en haut de la page carte (à côté du pseudo). Le choix du visiteur est retenu par son navigateur et l'emporte sur le fichier. Une adresse invalide garde son message « (adresse invalide) ». L'adresse s'affiche sous la vignette, **hors du lien** : on peut la sélectionner à la souris et la copier (après la v52 ; dans un lien, un clic-glissé ne sélectionne pas le texte), et le zoom au survol reste sur la vignette. La grille n'est redessinée que si les données ont changé, et jamais tant qu'un texte de la grille est sélectionné (les compteurs attendent la fin de la sélection).

### 9.6 `regions.json` avec en-tête

Deux formes, la liste simple et l'objet `{"showUrl": ..., "regions": [...]}` (`REFERENCE_JSON.md` § 11.6). `--register` lit et réécrit le fichier en gardant l'en-tête et la forme. Un ancien `glb2html.py` efface une liste qui n'en est pas une : ne pas l'utiliser sur un fichier avec en-tête.

### 9.7 Deux façons de faire la carte

- **Mode autonome** : `--map-page` écrit une page avec la liste des régions dedans. Elle s'ouvre depuis le disque et se régénère quand la liste change (sauf avec `--map-url`, qui la fait relire `regions.json`). Le `showUrl` de l'en-tête y est repris.
- **Mode hébergé** : `python build.py` écrit `dist\carte.html`, une page identique pour tous les sites, **sans région dedans**. Elle lit `regions.json` à côté d'elle à chaque ouverture, comme `index.html` lit les `NOM.config.json`. On la copie une seule fois à côté de `index.html` : `Copy-Item "P:\site\web_3d\dist\carte.html" "P:\site\carte.html"`. Plus rien à régénérer quand `regions.json` change. Elle demande un serveur web : ouverte depuis le disque, elle le dit ; sans `regions.json`, elle dit « Impossible de lire regions.json ».

Les deux modes cohabitent.

### 9.8 Non testé (v47)

Un vrai téléphone (pas de bulle au doigt), Edge, Windows, les lignes PowerShell elles-mêmes.

### 9.9 La commande

`cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites" --dry-run`

`--dry-run` affiche ce qui changerait sans rien écrire ; la même ligne sans `--dry-run` écrit `Sites\regions.json`. Le dossier donné est celui de la coquille commune (`index.html` à la racine) ; sans `index.html`, un avertissement le signale.

### 9.10 Ce que fait le parcours

- Une fiche par fichier `NOM.config.json` trouvé dans le dossier et ses sous-dossiers (les dossiers `lib`, `_bak` et ceux qui commencent par un point sont ignorés, ainsi qu'un fichier sans champ `room`).
- Adresse de la fiche : `index.html?region=dossier/NOM` ; salon et serveur de présence : ceux de la config (`room`, `presenceUrl`).
- Une fiche existante est reconnue par son salon, sinon par son adresse. Son nom, sa place (`x`, `y`), son arrivée (`spawn`) et son `id` sont gardés : seuls l'adresse, le salon, le serveur et la vignette sont mis à jour. Le nom d'une nouvelle fiche est celui du fichier : à changer une fois dans `regions.json`, il est gardé ensuite.
- Une nouvelle région reçoit la première case libre de la ligne `y = 0` (jamais une place déjà prise : deux fiches à la même place font passer la carte en simple liste).
- Les fiches des créateurs (adresse complète en `http` ou `https`) ne sont jamais touchées. L'en-tête (`showUrl`) et la forme du fichier (objet ou liste) sont gardés. Sans `regions.json`, le fichier est créé avec l'en-tête.
- Rien n'est supprimé : une fiche locale dont la région n'est plus dans le dossier est signalée « orpheline » et gardée.
- **Deux configs de même salon (1.13.31)** : si deux `NOM.config.json` ont le même `room` (config copiée d'une autre région sans changer le salon, ancien dossier gardé), le scan le signale sur la sortie d'erreur (`[AVERTISSEMENT] salon … partagé par …`) et laisse ces régions de côté : leur fiche n'est ni ajoutée, ni modifiée, ni retirée, même avec `--prune-missing`. Donne un salon différent à chacune (clé `room` de `NOM.config.json`) : le scan reprend alors normalement. `--register` n'est pas touché : il met à jour par salon.

### 9.11 Les vignettes

Une image `NOM.jpg` (ou `.jpeg`, `.png`, `.webp`) à côté de `NOM.config.json` devient la vignette de la fiche, par un chemin relatif (`houses/NOM.jpg`) : `regions.json` reste léger, et le chemin marche depuis `carte.html` comme depuis la carte ouverte par M, toutes deux à la racine. Sans image, la vignette déjà notée est gardée.

Caractéristiques conseillées : **image carrée de 320 x 320 pixels**, JPEG de qualité moyenne (quelques dizaines de Ko, estimation). La tuile l'affiche en carré d'environ 155 pixels de côté (`aspect-ratio: 1`) ; 320 pixels restent nets sur les écrans à haute densité. Une image qui n'est pas carrée est recadrée au centre (`object-fit: cover`).

### 9.12 Non testé (v49)

Windows, les chemins de Klaatou, les lignes PowerShell elles-mêmes.

### 9.13 Importer et exporter `regions.json`

Section « Carte des mondes » du viewer :

- **Importer regions.json** accepte la liste simple comme l'objet avec en-tête (`{"showUrl": ..., "regions": [...]}`, `REFERENCE_JSON.md` § 11.6). Avant la v50, la forme objet était refusée (« tableau attendu ») : c'est celle qu'écrit `--scan-sites` quand il crée le fichier.
- **Exporter regions.json** rend la forme importée : objet avec le même en-tête, ou liste. L'en-tête est retenu par le navigateur, comme la liste des régions. Sans import, l'export est une liste simple.
- Chaque fiche garde tous ses champs, dont `presence` (serveur de présence d'une région externe), qui était perdu à l'import.
- Un fichier sans régions est refusé avec le message « fichier de carte attendu : liste de régions, ou objet {"regions": [...]} ».

### 9.14 Ajouter ou mettre à jour cette région

Le bouton **Ajouter / mettre à jour cette région dans la carte** met à jour sur place la fiche du même salon, comme `--register` : sa place dans la liste ne change plus, un champ vide (la vignette non capturée, par exemple) n'efface pas l'ancien, et les champs que le viewer n'affiche pas (`presence`...) restent. Le nom, l'adresse, la place et l'arrivée viennent des champs du viewer.

### 9.15 Non testé (v50)

Edge, Windows.

### 9.16 `carte.html` : décompte, total, deux lignes

Au-dessus de la grille : « 12 régions · Total : 3 visiteurs · 2 promeneurs ». Chaque salon est compté une fois ; avec un ancien serveur qui ne répond pas `visitors`, seuls les promeneurs sont comptés (pas de visiteurs inventés). Dans les tuiles et dans le total, un nombre n'est jamais compté deux fois : « 2 visiteurs, dont 1 en promenade » quand il y a des spectateurs et des promeneurs, « 1 promeneur » quand tous les visiteurs marchent, « 1 visiteur » quand personne ne marche, « aucun visiteur » sinon. Avec un serveur de présence lancé avec `--map-names-key SECRET` (8 caractères au moins ; éteint par défaut), la tuile ajoute des lignes de pseudos, mais **seulement pour une carte ouverte avec cette clé** : `carte.html#pseudos=SECRET` (la même chose derrière l'adresse d'une région pour la carte ouverte par M ; plusieurs paramètres se séparent par `&` ou par `#`, comme `#name=Zoe#pseudos=SECRET`). D'abord les promeneurs, le plus récent en premier, cinq au plus puis « et 2 autres » ; puis « en vue globale : » avec les visiteurs qui ne marchent pas (leur pseudo est celui que leur page envoie ; un promeneur qui repasse en vue globale garde le sien). Sans la clé, ou avec une mauvaise clé, la réponse du serveur ne contient aucun pseudo : seulement les nombres. La partie `#` de l'adresse reste dans le navigateur et n'est pas envoyée au serveur web ; la clé, elle, est envoyée au serveur de présence, **en clair sur une adresse `ws://`** : utilisez `wss://` si elle doit rester secrète. Le serveur compare la clé à temps constant et n'écoute plus après 5 clés fausses par minute et par adresse. Gardez l'adresse avec la clé pour vous : la donner, c'est donner accès aux pseudos. L'ancienne option `--map-names` (1.3.1) n'existe plus : elle ne donne aucun pseudo et le serveur le dit au démarrage. Le pseudo est une donnée personnelle : n'activez l'option que si vos visiteurs en sont informés. `tests/carte_pseudos.py` (vrais serveurs, Chromium) vérifie la clé, l'ordre, la limite de cinq, les deux langues, les 5 essais par minute et un pseudo piégé.

**Clé des pseudos dans la page (1.10.5 et 1.10.6).** Sous la grille, avant le pied de page, un bloc **replié** « Clé des pseudos » (un clic ou Entrée sur le titre l'ouvre) contient un champ masqué (case « Afficher la clé »), une note et une ligne d'état. La clé saisie est **mémorisée dans ce navigateur, en clair** (`glb2html_map_key`) ; champ vide : clé oubliée. Priorité : `#pseudos=` de l'adresse (non mémorisé), sinon la clé mémorisée ; la carte de la région (touche M) reprend aussi la clé mémorisée quand l'adresse n'en donne pas. Le bloc reste replié à chaque ouverture, mais la clé sert quand même. La ligne d'état dit par exemple « clé mémorisée dans ce navigateur (14 caractères) ; acceptée par le serveur » : la clé n'est jamais affichée, seulement sa longueur ; la page sait si elle est acceptée parce que le serveur n'ajoute les pseudos (`names`) à sa réponse qu'avec la bonne clé. Verdicts : en attente du serveur, acceptée, non acceptée (fausse, trop d'essais, ou serveur sans clé), acceptée par une partie des serveurs seulement. **Une clé refusée par un serveur ne lui est plus renvoyée** tant qu'on ne la modifie pas ou qu'on ne recharge pas la page (avant, la carte la renvoyait à chaque relevé, toutes les 10 s, et usait les 5 essais par minute que le serveur accorde à chaque adresse). Le bloc disparaît sans serveur de présence. Contrôle : `tests/carte_pseudos.py` (section 7b). **Non essayé** : Windows, Edge, Firefox, Safari.

### 9.17 Surveillance des arrivées (son et repère)

Une case en haut de `carte.html`, « Surveillance des arrivées (son et repère) », mémorisée dans ce navigateur (clé `glb2html_map_alert`). Elle n'apparaît que si au moins une région a un serveur de présence (sinon il n'y a rien à surveiller, comme dans la démo en ligne). Cochée :

- Une **hausse du nombre de visiteurs** d'un salon de la carte entre deux relevés est une arrivée : deux notes montantes (660 puis 880 Hz, comme l'arrivée d'un promeneur dans la page), au plus un bip toutes les 2 s, et la **tuile de la région est marquée** : contour en pointillés qui clignote, fond jaune et texte « ● arrivée hh:mm » (jamais la couleur seule ; pas de clignotement si le système demande de réduire les animations). Le repère reste jusqu'au survol de la tuile ; décocher la case l'efface. La ligne d'état dit « dernière arrivée : région, hh:mm ».
- Le **premier relevé** d'un serveur ne sonne jamais (il sert de base). Une arrivée et un départ dans le même intervalle de relevé s'annulent : pas de bip.
- Le navigateur interdit tout son avant un clic ou une touche dans la page : après un rechargement, la case cochée affiche « le son démarre au premier clic dans la page ». Cocher la case est déjà un clic.
- **Délais** : en tête du script de `carte.html` (dans le dépôt, `MAP_PAGE_TEMPLATE` de `src/gen_tpl.py`), `const POLL_MS = 10000;` (relevé normal) et `const POLL_ALERT_MS = 5000;` (case cochée), en millisecondes. Le délai est relu à chaque tour et dès que la case change. Chaque relevé ouvre une connexion brève par serveur de présence : augmenter ces valeurs allège le serveur (charge non mesurée).

La surveillance ne concerne que `carte.html` (et la carte autonome `--map-page`) ; la carte ouverte par M garde les sons de la page (§ 7.31).

### 9.18 Vignette agrandie au survol

Au survol d'une tuile qui a une vignette, **à la souris seulement** (pas au doigt), la vignette s'affiche en grand, 400 px au plus, replacée pour rester dans la fenêtre. C'est le même code dans `carte.html` et dans la carte ouverte par M. Les vignettes conseillées font 320 x 320 px (§ 9.11) : l'image est agrandie, pas améliorée. Une tuile sans vignette n'a rien à agrandir.

### 9.19 Case « Afficher la mer »

Dans Réglages, avant « Mer animée », seulement si la page a une mer (pas faite avec `--no-sea`). Décochée : la mer disparaît de la scène, « Mer animée » et « Hauteur des vagues » sont grisés. Le choix est retenu avec les autres réglages (clé `glb2html_opts_SALON`) ; « Valeurs d'origine » remet celui de la page. Utile pour une région sans eau faite sans `--no-sea` (la mer est active par défaut). La hauteur de la mer ne sert qu'à poser le plan d'eau : masquer la mer ne change aucune collision. Une page faite avec `--no-sea` ignore un ancien choix retenu.

**Hauteur de la mer (1.9.15).** Une ligne « Hauteur de la mer : N m » (curseur de -50 à 250 m) suit « Hauteur des vagues », avec la case. Elle est en mètres dans le repère de la région (l'eau d'OpenSim est à 20 m), s'applique en direct, est retenue avec les autres réglages (`seaM`, même clé) et grisée quand la mer est masquée ; « Valeurs d'origine » remet celle de la page. Pourquoi : le viewer recentre le modèle chargé (la moyenne des origines de meshes passe à y = 15) et `--sea-y` comme `seaY` sont dans ce repère décalé ; sur une région dont beaucoup d'objets sont très hauts, la mer pouvait se retrouver au-dessus du terrain et cacher le bas des murs (constaté sur la sandbox BloodMoon Pack, 11/11/2026 : terrain vers -2,8 m, mer à 10 m). Le curseur affiche la valeur de la page convertie dans le repère de la région. `--sea-y` et `seaY` gardent leur sens. En mode tuiles il n'y a pas de recentrage (décalage 0) : vérifié dans Chromium (`tests/mer_auto.py`, 1.10.26). Depuis la 1.10.26, la valeur de départ de la page est `seaM` quand la config en a un (§ 3.13).

**Rayures bleues sur le sol, vues de loin (1.15.298).** Corrigé : la mer est maintenant dessinée à sa vraie hauteur. Avant, elle était tirée vers la caméra pour l'affichage, et couvrait de loin un sol placé 1 à 3 m plus haut. Il n'y a donc plus de hauteur à chercher : mettre la vraie, celle de l'OAR (20 m par défaut dans OpenSim, § 3.13). En vue globale, les façades et les routes ne se rayent plus non plus : le plan le plus proche dessiné par la caméra suit la distance (2 m au plus) ; en promenade il reste à 10 cm. Mesuré sur la région Houses et dans `tests/mer_hauteur.py`.

### 9.20 Non testé (v52)

Le son réel (le test remplace `AudioContext`), Edge, Windows, un vrai téléphone, un onglet gardé longtemps en arrière-plan (le navigateur peut ralentir ses minuteries : non mesuré), la charge du serveur à 5 s. Le renommage de § 8.9 a été confirmé par Klaatou sur sa région Houses (25/10/2026).

### 9.21 `--scan-sites --prune-missing`

`--prune-missing` retire de `regions.json` les fiches locales dont la région est introuvable dans le dossier des sites (les fiches externes sont gardées). `--dry-run` montre la liste sans rien écrire. Sans cette option, rien n'est supprimé : ces fiches sont seulement signalées.

### 9.22 Diagnostiquer les pseudos de la carte : `diag_carte.py`

`tools/diag_carte.py` (fabriqué dans `dist/`) dit pourquoi la carte n'affiche pas les pseudos (§ 9.16). Il interroge le serveur de présence comme le fait la carte, **avec la clé puis sans**, et dit ce qui manque. Il ne modifie rien et demande le module Python `websockets` (`pip install websockets`).

| Pour | Commande |
| --- | --- |
| Interroger le serveur | `python diag_carte.py ws://ADRESSE:8765 CLE` |
| Serveur public qui n'accepte que certains sites | `python diag_carte.py wss://ADRESSE CLE https://VOTRE-SITE` |

- **Les arguments** : l'adresse du serveur de présence (`ws://` ou `wss://`, la même que dans la configuration des régions), la clé des pseudos (`--map-names-key` du serveur) et, si le serveur n'accepte que certains sites (`--origins`, `--creators`), l'adresse de **ton site**, sans chemin.
- **Codes de sortie** : 0 serveur bon ; 1 serveur injoignable ; 2 ancien serveur (il donne les pseudos sans clé) ; 3 aucun pseudo avec la clé ; 4 origine refusée. Le refus d'origine est reconnu par la réponse HTTP 403 ou la fermeture 4003, jamais d'après le texte du message d'erreur (un serveur injoignable dont le numéro de port contient `403` n'est donc plus pris pour un refus).
- **Langue et version** : `--lang` et `WEB3D_LANG` (§ 7.50), `--version`.
- **Essayé** : tests automatiques avec un faux serveur de présence (six cas, `tests/diag_carte.py`) ; par Klaatou, contre un vrai serveur de présence (08/11/2026).

### 9.23 Recherche, catégories et régions occupées (`carte.html`, 1.15.276)

En haut de `carte.html` et de la carte autonome `--map-page` (pas dans la carte ouverte par M), une barre reste visible quand on descend. Sur un écran étroit (700 px au plus) ou très bas, elle défile avec la page.

- **Régions occupées** : après le total, « dans 3 régions : » puis un bouton par région, la plus fréquentée d'abord, avec le nombre de visiteurs. Un clic amène à la vignette et l'encadre 2,5 secondes. La bulle du bouton (1.15.302) donne l'heure de la dernière arrivée, surveillance cochée ou non ; « déjà occupée » si quelqu'un y était avant l'ouverture de la carte. Au-delà de cinq, « et 4 autres » déplie la suite. **Occupées** ne montre que ces régions.
- **Chercher** : nom, créateur, catégories et description, sans tenir compte des accents ni des majuscules ; tous les mots doivent être présents.
- **Catégories** et **A-Z** (1.15.301) : ces deux boutons déplient les rangées de catégories et de lettres, repliées au départ pour laisser la place aux régions ; le navigateur retient le choix. Rangée repliée, le bouton dit la catégorie choisie.
- **Catégories**, dépliées : un bouton par catégorie, avec le nombre de régions ; un second clic l'annule. « Boutique (boîtes fermées) » (1.15.303, `Shop box` dans le tableau) désigne des boîtes de vente OpenSim non ouvertes : leurs objets sont à l'intérieur et ne s'exportent pas hors d'OpenSim ; la bulle du bouton et celle de la région le disent. Une région qui a deux catégories apparaît dans les deux.
- **Lettres** : un clic range les régions par ordre alphabétique et va à la lettre ; `#` regroupe les autres signes.
- **Tout** efface la recherche et les filtres, et revient à l'ordre de `regions.json`.
- **Bulle** : sous la vignette agrandie (§ 9.18), le nom, le créateur, les catégories et la description, en français sur une page en français, en anglais sinon. Au doigt, le bouton **i** de la vignette l'ouvre.

La recherche et les lettres n'apparaissent qu'à partir de 12 régions, ou s'il y a des catégories. Pendant la lecture de `regions.json`, la page dit « Chargement… ».

**Les catégories et les descriptions** viennent de `categories.json`, à côté de `regions.json` (format : `REFERENCE_JSON.md` § 11.17). Il est facultatif : sans lui, la carte n'a pas de catégories. `categories_carte.py` (racine du dépôt) l'écrit depuis un tableau Excel : `python .\categories_carte.py "TABLEAU.xlsx" "P:\site" --dry-run` montre le résultat, la même ligne sans `--dry-run` écrit le fichier. À relancer après chaque retouche du tableau, ou quand une région change de nom de dossier.

| Colonne du tableau | Contenu |
| --- | --- |
| `NOM` | nom de l'OAR ou du dossier de la région |
| `Creator` | créateur, facultatif |
| `Labels_EN` | catégories en anglais, séparées par une barre verticale ; une catégorie inconnue de la page garde ce nom |
| `Note_source_FR`, `Note_source_EN` | descriptions |
| `Confidence`, `Ok ?` | une seule suffit : la description n'est écrite que si l'une contient `Sure`, `Ok`, `Oui`, `Yes` ou `x` |

L'outil ne modifie jamais le tableau. Il affiche les lignes sans région, les régions sans ligne et les descriptions qu'il n'écrit pas parce qu'elles contiennent une note de travail (« à vérifier », « doublon »...). **`categories.json` est public**, comme `regions.json` : relis les noms et les descriptions avant de le copier sur un serveur.

Non testé : Windows, Edge, un vrai téléphone. Test : `tests/carte_categories.py`.

## 10. Serveur de présence

Le serveur de présence (`presence_server.py`) fait voir les autres visiteurs et porte le chat. Ce chapitre couvre le lancement, la modération, le journal des visites et l'accueil des créateurs ; l'installation du serveur public est décrite dans `PROCEDURES.md` § 11. Fichiers du serveur : `REFERENCE_JSON.md` § 11.10.

### 10.1 Serveur de présence (v47)

La réponse à une demande `rooms` ajoute `visitors` (promeneurs et spectateurs, par salon) à `rooms` (promeneurs) et `spectators` (total). Avec un ancien serveur, la carte n'affiche que les promeneurs : relancer le `presence_server.py` de `dist\` après `python build.py`.

### 10.2 À quoi il sert

Le créateur d'une région (par exemple un artiste qui présente sa galerie) voit combien de personnes l'ont visitée, quand et combien de temps, même s'il n'était pas là. Les visites sont notées par le serveur de présence dans un fichier à part ; le créateur les consulte depuis la page de sa région, avec une clé. Il ne reçoit qu'un résumé, jamais le fichier.

### 10.3 Côté hôte : le serveur de présence

1. Lancer le serveur avec `--visits visits.jsonl` (un chemin relatif désigne le dossier du script, comme `--log`). `--visits-days N` règle la conservation (365 jours par défaut ; `0` = tout garder). `--visits-names` note aussi le pseudo (désactivé par défaut) : celui des promeneurs et, depuis la 1.10.13, celui des visiteurs restés en vue globale, tel que leur page l'envoie. Ce dernier n'est **pas réservé** (n'importe quel navigateur peut en envoyer un) ; si le visiteur se met à marcher, son pseudo réservé le remplace. Une visite n'est écrite qu'à sa fin (déconnexion) : celles qui sont déjà écrites n'ont jamais de pseudo. La boucle de `lance_presence.sh` garde en mémoire sa ligne de commande : après avoir ajouté l'option, relancer la session `tmux` (procédures § 11) ; un simple `Ctrl+C` du serveur ne suffit pas (la console dit « pseudos : non » ou « pseudos : oui » au démarrage) :
   `python ".\presence_server.py" --log presence.log --log-ip raw --log-days 0 --history-file chat.jsonl --history-days 0 --visits visits.jsonl`
2. Dans la console du serveur, taper `visits-key ROOM`, où ROOM est le salon : la valeur `room` de la config de la page (par défaut, le nom de la page). La clé s'affiche **une seule fois**, par exemple `K7QF-29MD-XR4P` ; seule son empreinte est gardée, dans `presence_visits_keys.json` (option `--visits-keys`). Refaire la commande donne une nouvelle clé : l'ancienne ne marche plus. `visits-key ROOM off` retire la clé ; `visits-key` seul liste les salons qui ont une clé. `cle-visites` est accepté à la place de `visits-key`. **Retrouver la clé** (1.14.32) : le serveur n'en garde que l'empreinte et ne peut pas la redonner ; l'option `--visits-keys-note` (vide par défaut : rien n'est écrit) fait écrire aussi, à chaque `visits-key`, la date, le salon et la clé **en clair** dans le fichier que tu lui donnes (créé lisible par son seul propriétaire sous Linux ; le retrait par `off` y est noté). Choisis toi-même son nom et son emplacement, garde-le sur la machine du serveur, hors dépôt et hors sauvegardes partagées : quiconque le lit peut modérer, donner la parole et lancer le DJ dans le salon concerné. **La casse compte** dans le nom du salon, comme partout dans le serveur (`Houses` et `houses` sont deux salons) : si le nom tapé n'existe qu'avec une autre casse, la console le signale. La commande `rooms` (alias `salons`) liste les salons connus, avec leur casse exacte : visiteurs connectés (dont promeneurs), nombre de visites et date de la dernière, clé ou non. Un salon jamais visité et sans clé n'y figure pas : son nom est la valeur `room` de `NOM.config.json`, par défaut le nom de la page.
3. Envoyer au créateur l'adresse de sa page suivie de `#visits`, et la clé : `https://ADRESSE/index.html?region=galerie#visits`.

### 10.4 Côté créateur : la fenêtre « Journal des visites »

Il ouvre ce lien, depuis n'importe quel appareil, sans rien installer. La région s'ouvre avec la fenêtre « Journal des visites ». Sans `#visits`, le bouton « Journal des visites… » de la fenêtre Informations (I), à côté de « Copier le diagnostic », ouvre la même fenêtre ; il n'existe que sur une page qui a un serveur de présence. Il tape la clé (majuscules ou minuscules, tirets ou espaces : peu importe), puis « Afficher » ou Entrée :

- tableau « Par jour » : Date, Visites, Visiteurs distincts, Durée totale, Durée médiane, Avec promenade ;
- tableau « Visites des 30 derniers jours » : Arrivée, Durée, Promenade (oui ou non), et Pseudo si le serveur a `--visits-names` (1000 visites au plus) ;
- bouton « Télécharger (CSV) » : les deux tableaux pour un tableur, durées en secondes, séparateur `;` en français et `,` en anglais.

La clé acceptée est retenue par le navigateur, **par salon** : la fenêtre Voix (mode orateur, DJ) et la fenêtre Modération la reprennent, et inversement (1.14.32). La fois suivante, le résumé s'affiche directement. « Oublier la clé » l'efface (à faire sur un ordinateur partagé). Échap ou « Fermer (Échap) » ferme la fenêtre ; la région reste utilisable derrière.

Messages possibles : clé refusée ; trop d'essais (5 clés refusées par minute et par adresse IP, puis une minute d'attente) ; serveur lancé sans `--visits` ; serveur trop ancien (avant la v48) ; serveur qui ne répond pas ; page sans serveur de présence.

### 10.5 Ce qui est compté

- **Une visite** est une connexion au serveur de présence : une page ouverte (spectateur, quand `spectate` est actif, ce qui est le cas par défaut avec une adresse de présence) ou une promenade. Le temps passé en promenade est noté à part (colonne « Avec promenade »).
- **Reconnexions** : un rechargement de page, une coupure du réseau ou un passage entre promenade et vue globale moins de 2 minutes après la fin compte comme la même visite (même navigateur, même salon).
- **Visiteurs distincts** : comptés par l'empreinte du navigateur. Un même visiteur sur deux appareils compte deux fois ; un navigateur qui efface ses données compte comme un nouveau visiteur.
- **Ne sont pas comptés** : les pages sans serveur de présence, les visiteurs dont la connexion échoue (pare-feu, page https avec une adresse `ws://`), les pages fabriquées avec `--no-spectate` tant qu'on ne se promène pas. La consultation du journal compte elle-même comme une visite (la page est ouverte). Le nombre de pages servies se lit dans le journal du serveur web (Apache).
- Les jours suivent l'horloge de la machine du serveur.
- Une visite est écrite quand elle se termine. Arrêt propre du serveur (Ctrl+C) : les visites en cours sont écrites. Arrêt brutal du serveur ou de la machine : elles sont perdues.

### 10.6 Données personnelles

Le fichier des visites ne contient **jamais d'adresse IP**. L'empreinte du navigateur est une donnée pseudonyme, le pseudo (avec `--visits-names`) une donnée personnelle (le journal n'est pas public, mais c'est une donnée à protéger) : informer les visiteurs et garder une durée raisonnable (`--visits-days`). Le journal `presence.log` ne change pas. Sur une adresse `ws://`, la clé circule en clair : pour un accès depuis l'extérieur, page et présence en https et `wss://` (procédures § 11).

### 10.7 Fichiers

Format du fichier des visites et de `presence_visits_keys.json` : `REFERENCE_JSON.md` § 11.10. Exemples : `docs/samples/visits.sample.jsonl` et `docs/samples/presence_visits_keys.sample.json` (clé d'exemple `ABCD-EFGH-JKMN`, à ne jamais utiliser).

### 10.8 Non testé (v48)

Windows (Ctrl+C dans la console Windows), Edge, un vrai téléphone, Tailscale Funnel, les lignes PowerShell elles-mêmes.

### 10.9 À quoi ça sert

L'hôte d'un serveur de présence accueille les régions d'autres créateurs, hébergées où ils veulent. Sans précaution, toute page qui connaît l'adresse du serveur peut s'y brancher et prendre le salon d'un autre, et ajouter une origine (`--origins`) demande de relancer le serveur. Avec `--creators`, le serveur n'accepte que les pages déclarées, chacune dans ses propres salons. Sans `--creators`, rien ne change.

### 10.10 Le fichier des créateurs

Lancement : ajouter `--creators presence_creators.json` à la ligne du serveur (chemin relatif au dossier du script). Le fichier s'écrit à la main, à partir de `docs/samples/presence_creators.sample.json` (champs au `REFERENCE_JSON.md` § 11.10). Il est relu sans relancer le serveur : une modification compte pour les connexions suivantes (vérification au plus toutes les 2 s) ; les connexions déjà ouvertes restent (pour en couper une : `ejecter`).

- **Origine** : le début de l'adresse de la page, sans chemin : `https://alice.example`, avec le port s'il n'est pas le port habituel (`http://localhost:8000`). Une page ouverte depuis le disque et le viewer ont l'origine `null`.
- **Préfixe** : le créateur `alice` n'ouvre que des salons `alice.NAME` (casse du préfixe ignorée) ; la valeur `room` de sa config doit donc commencer par `alice.`. Une seule entrée peut avoir `"prefix": ""` : l'hôte, qui garde tous les salons n'appartenant à aucun créateur (ses salons actuels ne changent pas de nom).
- **Limites** : `maxWalkers` (promeneurs au plus sur tous ses salons ; au-delà, « salon complet », aussi au passage en promenade), `maxRooms` (salons ouverts en même temps). Les limites générales (`--max-per-room`, `--max-total`, `--max-per-ip`) s'appliquent toujours.
- **`"off": true`** suspend le créateur.
- Fichier absent : toute connexion est refusée. Fichier illisible (par exemple pendant qu'on l'écrit) : la liste précédente est gardée. Entrée invalide : signalée dans la console et ignorée.

### 10.11 Ce que voit le visiteur

La page affiche « présence refusée : » suivi de la raison, et ne réessaie pas (recharger la page une fois corrigé) : page non déclarée sur ce serveur, créateur suspendu, salon qui n'appartient pas au créateur, trop de salons ouverts. Le viewer affiche la même raison. Le serveur ferme la connexion avec le code 4003, que montre « Copier le diagnostic ».

### 10.12 Console et journal

- `creators` (alias `createurs`) relit le fichier et liste chaque créateur : préfixe, actif ou suspendu, salons ouverts, promeneurs, origines.
- Chaque refus est noté « refus » dans `presence.log` avec sa raison ; une connexion acceptée se reconnaît au préfixe de son salon.
- Les clés du journal des visites restent par salon : `visits-key alice.galerie`.
- `version` affiche la version de `presence_server.py` suivie de sa marque (empreinte, § 13.2) : la même que celle listée par `python build.py` pour ce fichier, utile pour vérifier qu'un serveur est à jour après un `scp`.

### 10.13 Accueillir un créateur

Procédures § 6, point 7. Note à remettre au créateur : `docs/fr/CREATEURS.md` (en anglais : `docs/en/CREATORS.md`).

### 10.14 Limites

- L'origine est annoncée par le navigateur : elle empêche une autre page web de prendre un salon, pas un programme écrit exprès qui annoncerait une fausse origine. Contre lui restent `--max-per-ip`, `ejecter` et `bannir`.
- Une page en https ne peut joindre qu'un serveur en `wss://` (procédures § 11).
- Les compteurs de la carte des mondes (requête des salons) suivent la même règle d'origine.

### 10.15 Non testé (v51)

Windows, Edge, `wss://` derrière Funnel, page d'un créateur sur un autre domaine.

### 10.16 Connexions vides

Une connexion ouverte sur le port du serveur de présence puis refermée sans rien envoyer (préconnexion d'un navigateur, test de port, robot) remplissait la console d'une longue trace « opening handshake failed » avec les versions 14 à 16 de `websockets`. Depuis la v51, elle donne une ligne courte « vide » dans la console et dans `presence.log`, avec l'adresse de l'appelant (masquée selon `--log-ip`) et le nombre de connexions vides, au plus une ligne par minute et par adresse. C'est sans danger ; les autres erreurs de `websockets` restent affichées en entier.

`tests/v51_vides.py` : avec la version installée, puis avec une ancienne version donnée par la variable `WS_OLD` (essayé ici avec 13.1, 14.2 et 15.0.1). Non testé : Windows, Edge.

### 10.17 Adresse de présence « même nom que la page »

Une adresse de présence peut s'écrire avec une étoile à la place du nom : `ws://*:8765`. La page remplace l'étoile par le nom avec lequel elle a été ouverte : ouverte par `http://localhost:8096`, elle vise `ws://localhost:8765` ; ouverte par l'adresse réseau ou le nom public de la machine, elle vise cette même adresse. Une page ouverte depuis le disque, et le viewer, visent `127.0.0.1`. La règle « la présence au même endroit que la page » (procédures § 11) est ainsi tenue d'office.

Pourquoi : chaque config ou fiche portait une seule adresse (adresse réseau, adresse IP publique ou nom public), juste pour un seul des chemins d'accès. Une page ouverte par le nom public qui vise une adresse du réseau local est coupée par Edge avant l'envoi de la requête : la carte reste sans compteur et le serveur note une connexion « vide » à chaque interrogation (toutes les 10 s pour `carte.html`, toutes les 8 s pour la fenêtre Carte). Ce blocage est déduit des constats de Klaatou ; il n'est pas reproduit ici et n'a pas été essayé sous Edge.

L'étoile vaut partout : `--presence-url`, `presenceUrl` de `NOM.config.json`, champ `presence` de `regions.json`, champ de présence du viewer. Le serveur rappelle cette forme au démarrage. Limite : pour un visiteur venu d'Internet, le port du serveur de présence doit être joignable sous le même nom que la page (redirection de la box, ou Funnel, procédures § 11).

`tests/v51_etoile.py` (Chromium) : page ouverte par `127.0.0.1` puis par `localhost`, fenêtre Carte, `carte.html`, journal des visites, viewer ouvert depuis le disque, `ws://0.0.0.0` toujours corrigé, message d'erreur avec l'adresse résolue. Non testé : Windows, Edge.

### 10.18 Serveur de présence : requêtes HTTP ordinaires

Avec `websockets` 14 à 16, une requête HTTP ordinaire sur le port du serveur (navigateur qui ouvre son adresse, robot, test) écrivait une trace complète (« opening handshake failed », `InvalidUpgrade`, « invalid Connection header: keep-alive »), alors que le client reçoit bien « 426 Upgrade Required ». Le journal écrit à la place une ligne `requête http` : adresse, chemin, hôte, agent et raison, au plus une par minute et par adresse. Elle dit qui est venu. Tout caractère de contrôle (échappement de terminal, sonnerie) est remplacé par une espace, dans cette ligne comme dans tout le journal. Une requête illisible (sondage du Bureau à distance Windows, connexion chiffrée sur ce port, octets quelconques) donne aussi une seule ligne « requête illisible » avec la sorte reconnue et le début de la requête, au plus une par minute, par adresse et par sorte. Les autres erreurs restent affichées en entier. **Relancer le serveur de présence** depuis `dist\`. Les versions récentes de `websockets` (17.3 essayée) n'écrivent pas cette trace : rien à filtrer.

### 10.19 Pseudos : la commande `oublier`

Un pseudo est réservé par le premier navigateur qui le prend (fichier `presence_identities.json`) ; un autre navigateur qui le demande reçoit le pseudo suivi de `#XXXX`, toujours le même d'une visite à l'autre (1.17.7). Sa page ouvre alors une **fenêtre qui reste jusqu'à la réponse** : le visiteur prend un autre pseudo, ou garde le suffixe ; dans ce cas elle ne revient pas pour ce pseudo, sauf s'il le redemande lui-même en haut à gauche. « Visiteur » (et ses traductions) n'est réservé par personne : qui n'a rien choisi s'appelle « Visiteur#XXXX », sans fenêtre. Pour **libérer** un pseudo sans arrêter le serveur ni toucher au fichier, tape dans la console du serveur : `oublier <pseudo>` (casse, accents et espaces sans importance : « Zoé Test » et « zoetest » désignent le même pseudo). Le propriétaire perd la réservation ; le premier navigateur qui demande ensuite ce pseudo l'obtient. S'il est connecté, la console le signale : son nom affiché ne change pas avant sa prochaine connexion. L'opération est inscrite au journal (« pseudo libéré », avec le code `#XXXX` de l'ancien propriétaire). Un propriétaire qui change de navigateur retrouve son pseudo avec « Copier mon lien personnel » (Réglages) depuis l'ancien navigateur. Pour **voir** les pseudos réservés avant d'en libérer un : `pseudos [filtre]` (le filtre garde ceux qui contiennent ce morceau de texte) affiche le pseudo, le code `#XXXX` de son propriétaire, sa dernière venue, la date où il sera libéré s'il reste inutilisé (`--name-ttl-days`), et « (connecté) » si son propriétaire est en ligne. Depuis la 1.10.28 le registre est **borné** : `--max-names N` (10 000 par défaut) pseudos réservés au plus ; au-delà, un nouveau venu garde son pseudo suivi de `#XXXX`, non réservé (un navigateur qui a déjà un pseudo réservé peut encore en changer). Un navigateur ne change de pseudo qu'une fois toutes les 2 s : un message plus rapide est ignoré (avant, un script pouvait inscrire des pseudos sans fin, chacun réécrivant `presence_identities.json`). Tests : `tests/presence_noms.py`, `tests/pseudo_pris.py`.

### 10.20 Adresses IPv6 : limite et bannissements par préfixe `/64`

Un abonné a en général plusieurs adresses IPv6, qui changent : compter ou bannir l'adresse exacte se contournait en changeant la fin de l'adresse. **`--max-per-ip` et `bannir` comptent maintenant l'IPv6 par préfixe `/64`** (les 64 premiers bits, le réseau de l'abonné) ; l'IPv4 est inchangée, et une IPv4 écrite en IPv6 (`::ffff:1.2.3.4`) compte comme l'IPv4. La console et le journal montrent toujours l'adresse complète (selon `--log-ip`). Un bannissement fait avant ce changement reste valable pour l'adresse exacte visée ; un nouveau couvre tout le préfixe. Un réseau qui partage un même `/64` entre plusieurs personnes compte pour un seul visiteur : relève `--max-per-ip` si besoin.

### 10.21 Historique du chat

- `presence_server.py --history N` : derniers messages rejoués aux nouveaux arrivants, **200 par défaut** (20 avant), 0 = aucun.
- `--history-file FICHIER` (désactivé par défaut) : chaque message est ajouté au fichier, une ligne JSON par message : `{"n":numéro,"t":secondes Unix,"d":"jj/mm/aaaa hh:mm:ss","room":salon,"name":pseudo,"text":texte}`. **Jamais l'adresse IP.** Le fichier est relu au démarrage : l'historique survit aux relances (jusqu'à 20 000 messages par salon en mémoire).
- `--history-days N` (défaut 30 ; **0 = tout conserver**) : au démarrage, les messages plus anciens ne sont ni relus ni conservés (le fichier est réécrit sans eux).
- **Protocole** : le client envoie `{t:'history', before:N, n:50}` (N = numéro du plus ancien message affiché) ; le serveur répond `{t:'history', msgs:[…], more:true|false}` pour son salon (au plus 100 messages, une demande toutes les 0,2 s). Chaque message (accueil, diffusion, page d'historique) porte en plus `n` et `t`/`ts` ; les anciens clients les ignorent. Un ancien serveur ne répond pas : le bouton « Messages plus anciens » se masque après 4 s.
- **Page** : le panneau de chat ouvert est **défilable**. Réglage visiteur **« Messages d'historique affichés »** (200 par défaut, de 20 à 2000, mémorisé). Bouton **« Messages plus anciens »** (par paquets de 50, insérés en haut ; masqué si `more` vaut false ou si le serveur ne répond pas). **Titre de l'onglet** : « (3) NomDeLaRégion » = messages non lus quand la page est cachée ou le chat réduit, remis à zéro à l'ouverture du chat (comportement voulu : ouvrir le chat vaut lecture de tous les messages, même sans les avoir fait défiler). **« N messages vous citent »** avec un bouton « Aller au premier » (ces messages gardent le clignotement du § 7.27 jusqu'à ma première action).
- **Données personnelles.** Les messages (pseudo, texte, heure) sont des données personnelles : informe tes visiteurs, limite la durée avec `--history-days`, protège le fichier. De même **`--log-days 0` conserve les journaux sans limite** (la rotation nocturne continue mais plus aucun fichier n'est supprimé) : à n'utiliser que si tu l'assumes.
- Commande de lancement du serveur (une seule ligne ; **relancer le serveur** pour profiter de l'historique) : `python .\presence_server.py --log presence.log --log-ip raw --log-days 0` ; ajoute `--history-file chat.jsonl` pour garder l'historique entre deux relances.

### 10.22 Adresses IP dans le journal : `--log-ip raw`

L'option existante `--log-ip` accepte `hash` (défaut : empreinte de 8 caractères), `raw` (**adresse en clair**) ou `none`. Avec `raw`, l'adresse figure **dès la connexion**, dans la console et dans le journal (`--log`) : `connexion | salon=… | Nom [id 3, clé a1b2c3, ip ADRESSE]`. Vérifié par `tests/v33.py` (défaut : empreinte ; `raw` : adresse en clair, dans la console et dans le fichier).

**Rappel : une adresse IP est une donnée personnelle.** Informe tes visiteurs que le journal les enregistre (et à quelle fin), limite la durée de conservation avec `--log-days` (30 jours par défaut ; le journal tourne chaque nuit), et ne publie jamais le journal.

### 10.23 Test de la présence

`tests/v45.py` : serveur absent, serveur qui ferme avec un code et une raison, constructeur refusé par le navigateur, anglais, viewer.

### 10.24 Serveur de présence : console et lignes « requête http »

- Les séquences que le terminal envoie dans la console (réponses de `tmux`, flèches, molette, couleur du texte) sont retirées de la ligne avant l'exécution : avant, elles faisaient répondre « commande inconnue » aux premières commandes après `tmux attach`. Commande `version` (§ 10.12). Test : `tests/console.py`.
- Derrière un relais (`--proxy-header`, par exemple Tailscale Funnel), les lignes « requête http » donnent maintenant l'adresse du visiteur et non celle du relais. Les lignes « connexion vide » et « requête illisible » gardent l'adresse du relais (`127.0.0.1` : **ne jamais la bannir**). Visible avec `websockets` 14 à 16 (la 17 n'écrit plus cette trace). Test : `tests/http_proxy.py`.
- Depuis la 1.10.28, avec `--proxy-header`, l'adresse retenue (journal, limite par adresse, bannissements) est la **dernière** de l'en-tête : c'est la seule écrite par le relais de confiance. nginx, Caddy et Cloudflare ajoutent l'adresse du client en fin d'un en-tête que le client a pu envoyer lui-même ; Tailscale l'écrase. Avant, la première adresse était prise, et un client pouvait la choisir. Test : `tests/presence_noms.py`.

### 10.25 Titres des radios : `--radios` (1.10.34 et 1.10.35)

Le serveur peut donner aux pages le **titre du morceau** des zones radio (§ 5.19).

- **`--radios FICHIER`** : liste JSON des adresses de flux autorisées (exemple `docs/samples/presence_radios.sample.json`), relue quand le fichier change ; absente ou illisible : aucun titre. Le serveur **n'interroge jamais une autre adresse** que celles du fichier : une page ne peut pas lui faire lire n'importe quoi. **`--radios-every N`** : secondes entre deux lectures d'un flux écouté (30 par défaut, 5 au moins). Sans `--radios` : « pas de titre des radios » au démarrage. **Contrôle (1.13.51)** : `python tools\verif_radios.py presence_radios.json NOM.zones.json` liste les flux d'un `NOM.zones.json` absents du fichier et donne les lignes à ajouter ; `--ajouter` les écrit à la suite (copie `.bak`) ; plusieurs fichiers de zones sont acceptés. Il liste aussi, sous `[EN TROP]` (1.13.53), les adresses du fichier qu'aucune zone donnée n'utilise (information : elles servent peut-être à une autre région ; rien n'est retiré). L'adresse doit être identique au caractère près, et en `http://` ou `https://`.
- **Comment** : la page envoie `{"t": "radio", "url": …}` en entrant dans une zone radio (`url` vide en sortant ; une demande par seconde au plus ; depuis la 1.11.1 la page n'envoie la demande que si le flux est réellement écouté, la retire sinon, et espace ses demandes d'au moins 1,5 s) ; le serveur répond `{"t": "radio", "url": …, "title": …}` tout de suite, puis à chaque changement ; adresse hors liste : réponse sans `title`. Le titre est lu **dans le flux** (en-tête `Icy-MetaData: 1` ; le serveur saute `icy-metaint` octets, lit le bloc `StreamTitle='…';`, puis coupe : ~16 Ko par lecture, 1 Mo d'`icy-metaint` au plus) : Icecast et SHOUTcast, sans adresse de statut. Une lecture par flux toutes les N secondes **tant qu'un visiteur l'écoute** (tous salons confondus), aucune sinon.
- **Plusieurs flux** (1.11.13) : chaque adresse du tableau `radio` d'une zone (la deuxième valeur de chaque paire) doit figurer dans le fichier ; une adresse absente joue sans titre (« hors de --radios »).
- **Journal** : lignes « radio » : « titre demandé pour URL » ou « adresse hors de --radios, pas de titre : URL » à chaque demande ; « titre « … » » à chaque changement ; « pas de titre : CAUSE » : le flux n'envoie pas de métadonnées ICY (avec la valeur d'`icy-metaint`), flux coupé avant le bloc, bloc sans `StreamTitle`, **titre vide dans le flux**, ou l'erreur avec son message. Un titre vide est le cas d'une radio qui ne met pas ses titres dans le flux (son site les prend ailleurs) : Icecast envoie le titre courant au branchement, puis seulement quand il change ; une telle radio ne donnera jamais de titre ici. Pour le savoir en quelques secondes depuis le serveur : `curl -s -H "Icy-MetaData: 1" --max-time 20 URL | strings | grep --line-buffered -o "StreamTitle='[^']*'"` (première ligne : le titre courant, s'il est envoyé).
- **Essayé** : `tests/radio_titre.py` (faux serveur Icecast local, vrai serveur de présence) ; par Klaatou sur la VM : un flux Icecast public qui envoie `icy-metaint` mais un titre vide. **Non essayé** : un serveur SHOUTcast v1 (réponse `ICY 200 OK` : `urllib` la refuse, le titre reste vide, le flux joue quand même).

### 10.26 Promeneur muet : `--idle-walk` (1.10.37)

Une page de promeneur laissée **en arrière-plan** (autre onglet, fenêtre réduite) n'envoie plus sa position : le navigateur gèle la boucle d'animation, qui envoie au moins une position par seconde quand l'onglet est visible, même sans bouger. La connexion reste. Avant la 1.10.37, ce visiteur restait compté et montré aux autres, immobile et sans réponse, jusqu'à sa déconnexion.

- **`--idle-walk MIN`** : minutes sans position après lesquelles un promeneur devient **muet** (3 par défaut, estimation ; `0` = jamais). Muet : les autres pages le voient partir, un nouveau venu ne le reçoit pas, il ne compte plus (carte des mondes, requête `rooms`, pseudos de la carte) et son temps de promenade du journal des visites est suspendu. Il **n'est pas déconnecté** : il garde sa place dans `--max-per-room` et dans le maximum d'un créateur, et sa radio continue de jouer. À sa première position suivante (retour sur l'onglet), il réapparaît et est de nouveau compté. Un visiteur immobile dont l'onglet est visible n'est jamais muet.
- **Journal** : lignes « promenade » : « muet (aucune position depuis N min) : retiré de l'affichage et des comptes » puis « de retour (position reçue) ». Console : `liste` affiche le rôle « muet ». Au démarrage : « promeneur muet après N min sans position » ou « promeneurs muets : jamais ».
- **Choix de l'auteur** : `--idle-walk 0` sur sa VM (un auditeur de radio en arrière-plan reste compté présent) ; voir `PROCEDURES.md` § 11.
- **Essayé** : `tests/promeneur_muet.py` (vrai serveur, positions coupées). **Non essayé** : un vrai onglet en arrière-plan ; Windows.

### 10.27 Messages privés : `--no-dm` et message `dm` (1.12.29 à 1.12.31)

Le serveur de présence transmet des **messages privés** (MP) d'un promeneur à un autre du même salon. Ce que voit le visiteur (fenêtres, Ignorer, Enregistrer, commandes `/mp`, `/ignore`, `/unignore`) est décrit au § 7.25.

- **`--no-dm`** : refuse les MP. Le message `welcome` porte alors `dm: false` (vrai sinon, absent chez un ancien serveur) ; la page masque la fonction.
- **Protocole** : le client envoie `{t:'dm', to:id, text}` (`to` = numéro du visiteur). Le destinataire reçoit `{t:'dm', id, name, k, text, ts}` ; l'expéditeur reçoit le même message avec `self:true` (id, nom et clé du destinataire), qui lui sert d'écho. Un échec répond `{t:'dmerr', to, why}`, avec `why` = `off` (`--no-dm`), `rate` (trop vite), `gone` (visiteur parti, spectateur ou d'un autre salon) ou `self` (à soi-même).
- **Qui** : **promeneurs seulement** (un spectateur ne peut ni envoyer ni recevoir) ; même cadence que le chat (`--chat-gap`, `--chat-burst`).
- **Clé `k`** : empreinte courte (12 caractères) de l'identifiant interne du visiteur, stable entre deux connexions du même navigateur, non réversible. Depuis la 1.12.30 elle est publiée avec les données publiques d'un visiteur (`welcome`, `join`) : c'est ce qui permet à « Ignorer » de masquer une personne même si elle change de pseudo. Un visiteur sans identifiant persistant a une clé qui change à chaque connexion.
- **Données personnelles** : le texte d'un MP n'est ni diffusé, ni gardé dans l'historique, ni écrit dans le journal ou la console (seul l'événement « expéditeur -> destinataire » y figure).
- **Essayé** : `tests/presence_mp.py` (vrai serveur) et `tests/presence_mp_page.py` (page, Chromium). **Non essayé** : Windows, Edge, écran tactile.

### 10.28 Voix : `--no-voice`, `--ice`, messages `rtc` et `speaker` (1.13.14 et 1.13.15)

La voix est du **WebRTC de navigateur à navigateur** : l'audio ne passe pas par le serveur de présence, qui ne fait que relayer les messages de connexion. Ce que voit le visiteur est au § 7.67.

- **`--no-voice`** : coupe la voix (`welcome` porte `voice: false`, la page masque le bouton). Par défaut, elle est active.
- **`--ice stun:HÔTE:PORT`** (répétable, 4 au plus ; `stuns:` accepté) : adresses de serveurs STUN données aux navigateurs (`welcome.ice`) pour que la voix traverse Internet entre visiteurs derrière une box, par exemple `--ice stun:stun.l.google.com:19302` (STUN public de Google, non essayé ici). Sans `--ice`, la voix ne marche qu'entre visiteurs du même réseau local. **La voix peut ne pas passer** entre certains visiteurs (pare-feu, réseau mobile, box strictes) : seul un serveur TURN (relais) y remédierait ; il n'est **pas géré pour l'instant** et fera peut-être l'objet d'une évolution : il faudrait un serveur à part (coturn) sur une machine avec ports UDP ouverts, ce que Tailscale Funnel (TCP 443, 8443, 10000) ne permet pas (un VPS convient).
- **Protocole** : `{t:'rtc', to:id, d}` est relayé au visiteur `to` du même salon, qui reçoit `{t:'rtc', id, d}` (rien pour l'expéditeur) ; `d` : 3000 caractères au plus ; 200 messages par 10 s et par visiteur ; erreurs `{t:'rtcerr', to, why}` (`off`, `rate`, `gone`, `self`) ; promeneurs seulement ; contenu jamais gardé ni journalisé.
- **Playlist commune** (1.14.13, 1.14.15) : `{t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop'|'pause'|'resume'|'restore', key?, len?, url?, over?, c?}`. `get` (sans clé) : la liste permanente est créée au premier appel (son `t0` est l'heure du serveur), la réponse `{t:'sync', zone, list, t0, now, c?}` va à l'appelant seul (`off:true` si la liste live n'existe pas) ; `start`, `stop`, `pause`, `resume` demandent la **clé du salon** et sont diffusés à tout le salon, spectateurs compris. `len` : durée du live en secondes (sans `len`, il s'éteint au bout de 12 h ; obligatoire avec `url`) ; `url` : fichier distant (`http(s)://`, 600 caractères au plus, refusée sinon, live seulement) ; `v` (version) et `pause` (position figée, en secondes) sont ajoutés à la réponse quand ils existent ; `resume` décale `t0` et la fin de la durée de la pause. `over:true` (avec `start` du live, 1.14.19) : **insertion** qui met de côté le live en cours (figé en pause, gardé dans l'entrée) ; `restore` le remet en place, **en pause**, à sa position (ou éteint la liste s'il n'y avait rien dessous) ; si l'insertion expire sans `restore`, le live de dessous revient aussi. Erreurs `{t:'syncerr', zone, why}` : `key`, `rate`, `full` (64 listes par salon), `url`, `len`, `none` (pause ou reprise d'un live absent, `restore` sans insertion) ; 0,2 s au plus entre deux messages d'un visiteur ; clé de 5 refus par minute et par IP comme les autres clés. `welcome` porte `now` (heure du serveur) et `sync` (listes en cours). Les listes sont gardées en mémoire (un redémarrage les efface) ; la console note le lancement et l'arrêt, jamais la clé.
- **Orateur** : `{t:'speaker', key, to?}` (la clé du salon ; `to` donne la parole à un autre), `{t:'speaker', key, off:true}` ou `{t:'speaker', off:true}` (par l'orateur lui-même, sans clé). Le salon reçoit `{t:'speaker', id}` (0 : personne) ; `welcome` porte `speaker`. Erreurs `speakererr` : `off`, `key`, `rate`, `gone`, `nospeaker`. La clé est celle du journal des visites (`visits-key ROOM`, § 10.3), **sans option `--visits` nécessaire** ; 5 refus par minute et par IP, limite partagée avec le journal des visites ; la clé n'est jamais journalisée. L'orateur tombe quand il quitte, ou passe spectateur ; pas quand il est inactif.
- **Muet du public** (1.13.19) : `{t:'speaker', key, mute:true|false}` coupe ou rend les micros du public (il faut un orateur ou un DJ, sinon `speakererr` `nospeaker`) ; le salon reçoit `{t:'speaker', id, mute:true}` (`mute` absent : micros libres) et `welcome` porte `mute`. L'état est gardé quand la parole passe à un autre visiteur et tombe avec l'orateur. Le serveur ne fait que mémoriser et annoncer l'état : le muet est appliqué par les pages (§ 7.67).
- **Console** (1.13.21) : `orateurs` liste les salons (orateur, micros du public coupés ou libres, nombre de visiteurs coupés par un DJ) ; `orateur <n°|nom>` donne la parole à ce visiteur dans son salon (un spectateur est refusé) ; `orateur off <salon>` retire l'orateur ; `muet <salon> on|off` coupe ou rend les micros du public (il faut un orateur ou un DJ). Le nom du salon est celui qu'affiche `orateurs` (la casse peut différer s'il n'y a qu'un salon de ce nom). Alias anglais : `speakers`, `speaker`, `mute`. Ces commandes n'ont pas besoin de la clé du salon : l'accès à la console suffit ; le journal les note en lignes « orateur ».
- **Adresses IP** : les visiteurs reliés pour se parler voient l'adresse IP les uns des autres, et le STUN voit celle de chacun. À dire aux visiteurs (§ 7.67) ; la page n'affiche aucun avertissement.
- **Essayé** : `tests/presence_voice.py` (serveur) et `tests/voix_page.py` (page, Chromium). **Non essayé** : Windows, Edge, vrai STUN, écran tactile.

### 10.29 Micros coupés pendant un DJ en direct : `--live`, `--live-every`, message `live` (1.13.21)

Le serveur peut couper les micros des visiteurs qui sont à portée de la zone radio d'un **DJ en direct** (§ 7.67). Sans `--live`, il ne le fait jamais : « pas de muet de DJ » au démarrage.

- **`--live FICHIER`** : liste JSON des flux « direct », chacun écrit comme dans le tableau `radio` de la zone (§ 5.19), par exemple `["https://radio.example.org:8000/live"]`. Un élément peut aussi être un objet `{"url": …, "status": …}` quand l'adresse de statut n'est pas `status-json.xsl` à la racine du serveur du flux. Le fichier est relu quand il change ; absent : « fichier des flux direct absent » et aucun muet ; illisible : la liste précédente est gardée. Le serveur **n'interroge jamais une autre adresse** que celles du fichier. **`--live-every N`** : secondes entre deux lectures du statut (10 par défaut, 5 au moins). Les radios de base n'y figurent pas : elles ne coupent rien.
- **Ce qu'il faut côté Icecast** : un montage « direct » (par exemple `/live`) où le DJ se branche, replié (`fallback-mount`) sur le montage de base : le flux est **en direct quand un point de montage de même chemin a une source connectée** dans `status-json.xsl`, le statut public d'Icecast. Un montage `hidden` n'y figure pas ; AzuraCast et les autres régies ne sont pas lus.
- **Comment** : la page envoie `{t:'live', urls:[…]}` : les flux de la zone radio où se trouve le visiteur, à portée, qu'il l'écoute ou non (liste vide en sortant ; une demande par seconde au plus, la page espace les siennes d'au moins 1,5 s ; les spectateurs sont ignorés ; seuls les flux du fichier comptent). Le serveur lit le statut **tant qu'un visiteur est dans la zone d'un flux direct**, jamais sinon, et envoie `{t:'live', on:true|false}` à chaque visiteur dont l'état change (avec `on:true`, le message porte aussi `urls`, les flux en direct de sa zone, 1.13.67 ; il est renvoyé si ces flux changent) ; un arrivant pendant le direct le reçoit tout de suite. Statut illisible une fois : l'état est gardé ; deux fois de suite : les micros sont rendus.
- **Journal** : lignes « direct » : « DJ en direct : micros coupés dans la zone », « fin du direct : micros rendus », « statut d'Icecast illisible (CAUSE) ».
- **Essayé** : `tests/presence_live.py` (vrai serveur de présence, faux Icecast, console) et `tests/live_page.py` (vraie page, Chromium avec micro simulé). **Non essayé** : un vrai Icecast (la forme de `status-json.xsl` vient de sa documentation), Windows, Edge, AzuraCast.

### 10.30 Modération depuis la page : message `mod`, `--no-mod`, bannissements par salon (1.13.24)

Les créateurs éjectent et bannissent depuis la page (§ 7.68), sans passer par la console de l'hôte.

- **Mise en route** : aucune option à ajouter au lancement du serveur (la modération est active, `--no-mod` la coupe). Dans la console, `visits-key SALON` donne la clé du salon (affichée une seule fois, elle remplace l'ancienne). Le créateur ouvre sa page avec `#mod` à la fin de l'adresse (`&mod` si l'adresse a déjà un `#`), clique sur « Modération » et colle la clé, que son navigateur mémorise.
- **Message** : `{t:'mod', key, act, …}` avec la clé du salon (celle du journal des visites et du mode orateur ; § 10.3). `act` vaut `list` (réponse `{t:'mod', ok, peers, bans}` : les autres visiteurs du salon et les bannissements du salon), `kick` ou `ban` avec `to` (numéro du visiteur ; `ban` accepte `minutes`, 0 = définitif, 60 par défaut, 525 600 au plus (un an), et `reason`), `unban` avec `at` (identifiant d'une ligne de `bans`). Après une action, la réponse est la liste à jour. Erreurs `{t:'moderr', why}` : `off`, `key`, `rate`, `gone`, `self`.
- **Limites** : le salon de l'appelant seulement, jamais un autre ; spectateurs permis ; une demande toutes les 0,3 s au plus ; 5 clés refusées par minute et par adresse (la même limite que le journal des visites et le mode orateur) ; motif de 80 caractères.
- **`--no-mod`** : refuse ces messages (`moderr` `off`) ; la console de l'hôte reste disponible.
- **Bannissements par salon** : un ban posé depuis la page porte `room` dans le fichier `--bans` et ne vaut que pour ce salon (clé de visiteur et adresse). Un ban sans `room`, comme tous les anciens et ceux de la console, vaut pour tout le serveur : le fichier existant reste valable tel quel. La console `bans` écrit « [salon X] » après les bans de salon ; `debannir N` lève aussi ceux-là.
- **Journal** : lignes « bannissement » et « éjection » suivies de « (depuis la page, par …) », lignes « modération » (clé refusée, trop d'essais) ; la clé n'est jamais écrite.
- **Essayé** : `tests/presence_mod.py` et `tests/mod_page.py`. **Non essayé** : Windows, Edge.

### 10.31 Presence objets : `obj`, `objtake` / `objdrop` (1.15.30 a 1.15.32)

Un objet deplace se voit par les autres promeneurs, un porteur a la fois :

- **Position** : la page envoie la position de son objet porte ou conduit dans `obj`, comme `pos` pour l'avatar. Les autres pages deplacent l'objet.
- **Prise** : `{t:'objtake', ...}`. Le serveur ne garde qu'un porteur par objet. Si un autre promeneur le tient deja, le serveur repond `{t:'objtakeerr', err:'already taken'}` : la page affiche « deja pris » et ne prend pas l'objet.
- **Pose** : `{t:'objdrop', ...}` libere le verrou. Les autres promeneurs voient l'objet a l'endroit ou il a ete pose.
- **Objets posés par une sauvegarde** (1.17.13) : `impup` avec `z: true` ; `pose` (`own` : références auxquelles je tiens, `e` : places et réglages, comme `verset`), réponse `posed` ; `poseoff` : je retire les miens ; `impoff` (`refs`) : ces objets ont quitté la région. L'accueil porte `pose: true`, et `z: true` sur les imports posés.
- **État gardé** (1.15.246 à 1.15.255) : `objdel` (effacer / restaurer), `objghost` (champs `ghost` et `solid` : fantôme, solide de force ou comme dans le fichier), `objdoor` (1.16.5 : porte rendue ouvrable, créateur seulement), `objveh` (1.16.49 : objet rendu pilotable, créateur seulement), `objdance` (1.16.77 : objet qui fait danser, créateur seulement), `objlight` (1.16.88 : lampe réglée, 1.16.89 : objet qu'on fait éclairer ; tout visiteur si les objets sont modifiables, sinon créateur et DJ), `objkeep` (case Garder, créateur seulement), `creator` (1.15.265 : clé du salon saisie ou effacée après l'arrivée) ; pour les GLB importés, `impup` (envoi en morceaux), `impget` et `impdata` (demande et réception par une autre page). Le serveur les diffuse aux autres pages et rend l'état aux arrivants dans `welcome` (§ 7.74).
- **Portes** (1.15.272) : `{t:'door', k, open, c}` : `k` désigne la porte, `open` dit si elle est ouverte, `c` est le nombre de secondes avant sa fermeture (absent : elle reste ouverte). Permis à tout promeneur, même avec `--no-edit-objects` ; les portes ouvertes sont rendues aux arrivants dans `welcome` et oubliées quand le salon se vide (§ 5.28).
- **Vieux serveur** (avant 1.15.30) : il ignore `obj`. L'objet bouge alors en local seulement, les autres ne le voient pas. Mets a jour le serveur (PROCEDURES.md § 6, etape 8).
- **Essaye** : lots presence 1.15.30 a 1.15.32 : mouvement visible par un autre promeneur, message « deja pris ». **Non essaye** : un deplacement enregistre.

### 10.32 Assistant IA de la page d'accueil : `assistant_server.py` (1.16.60 à 1.17.28)

Un programme à part, facultatif, sans lien avec le serveur de présence. Installation pas à pas : `PROCEDURES_SIMPLES.md` § 28 ; réglage : `REFERENCE_JSON.md` § 11.23 ; options : `REFERENCE_OPTIONS.md`.

- **Ce qu'il fait** : la page envoie une question ; il cherche les paragraphes utiles dans la documentation, les donne à une IA avec la fiche du visiteur, et rend la réponse avec trois liens au plus vers la documentation. Une demande à l'IA par question, une de plus pour traduire une question qui n'est ni en français ni en anglais. Il répond dans la langue de la question.
- **Documentation** : lue sur GitHub au démarrage puis une fois par jour, avec une copie sur le disque ; `--docs` lit un dossier `docs` déjà là. Une question mal servie se corrige souvent par une ligne de l'index : ses phrases « Je veux… » guident la recherche.
- **Les IA** sont essayées dans l'ordre du fichier. Éteinte, occupée, sans réponse ou au bout de son quota, une IA passe la main à la suivante ; après un échec, elle n'est pas rappelée pendant 30 s.
- **Objets à script** : avec la page de `scripts_oar.py` (clé `scripts`), il dit dans quelles régions sont les voitures, les cascades ou les portes, avec un lien qui ouvre la région devant l'objet.
- **La carte des mondes** (1.16.87) : il connaît les régions du site, leurs créateurs, leurs catégories et leurs descriptions, et le nombre de visiteurs du moment. On peut demander « Quelles régions a faites Ada ? », « Avez-vous des châteaux ? », « Une région avec une marina ? », « Où aller pour voir du monde ? ». Six régions citées au plus ont leur lien.
  - **Rien à régler** : il lit `regions.json` et `categories.json` (§ 9.23) sur le premier site de `origins` qui les a, puis toutes les dix minutes ; quand la carte a changé, il l'écrit dans sa fenêtre avec les nouveaux nombres (1.17.39). La clé `map` donne une autre adresse ou un dossier du disque.
  - **Les comptes et les listes** sont faits par le programme, pas par l'IA. Un créateur écrit de plusieurs façons est réuni quand un autre nom est entre parenthèses dans le tableau : `Ada Nord (Studio Nord)` réunit `Ada Nord`, `Ada-Nord` et `Studio Nord`. Dans le tableau, une faute de frappe fait deux créateurs.
  - **Questions comprises** (1.16.91), en français et en anglais : un nom mal écrit par le visiteur (`Ada Nort` pour `Ada Nord`) ou un seul mot du nom (« les régions de Nord ») ; « régions en ligne », c'est-à-dire présentes sur la carte, alors que « qui est en ligne ? » demande les visiteurs ; la suite de la question d'avant (« elles », « ses châteaux », « qui l'a créée ? »). Il ne retient que la dernière question.
  - **Visiteurs** : demandés au serveur de présence au moment de la question, comme le fait `carte.html`, et gardés 15 secondes ; des nombres seulement, jamais de pseudo. Serveur muet : il dit que le nombre est inconnu.
  - **Ce qui manque** au tableau (créateur, description) est dit « non renseigné ».
- **Questions générales** (1.16.92) : à « c'est quoi l'hypergrid ? », si la documentation ne répond pas, l'IA répond avec ce qu'elle sait, et le programme ajoute que cela ne vient pas du site et reste à vérifier. Pour Web_3d, les régions, les personnes, les touches, les commandes et les adresses, sa consigne lui interdit de le faire : elle dit qu'elle ne sait pas.
- **Catégories** (1.16.101) : « SF » est compris, et l'IA doit rapprocher les mots du visiteur des catégories de la carte.
- **Limites** : 300 caractères par question, 10 questions par visiteur et 300 en tout par jour, 4 à la fois. Une question restée sans réponse ne compte pas.
- **Journal** (clé `log`) : questions et réponses, sans adresse IP. Il montre ce qui manque dans la documentation.
- **Relance** (1.16.67) : il regarde toutes les 3 secondes son programme, `assistant.json` et les documents de `--docs`. Quand leur contenu change, il se relance dans la même fenêtre, sans perdre les réponses en cours ni remettre les limites du jour à zéro. **r** puis **Entrée** le demande à la main. Si le nouveau réglage ou le nouveau programme est mauvais, il le dit et continue avec l'ancien. La page des scripts est relue sans relance.
- **Échanges avec la page** : `POST /ask` reçoit `question`, `lang` (`fr` ou `en`) et, facultatif, `previous` (la question d'avant) ; il rend `answer`, `sources` (`title`, `url`) et `service`. Refus : 400 demande mal formée, 403 site non autorisé, 413 trop long, 429 limite du jour, 503 trop de questions à la fois ou aucune IA. `GET /health` dit s'il tourne et sa version.
- **Questions de suite** (1.17.28) : l'assistant de la page d'accueil se souvient de ses dernières réponses, comme Orbia. Après « une région sur Star Trek ? », la question « donne-moi le lien » porte sur la région qu'il vient de nommer, et le lien s'affiche sous la réponse ; l'adresse vient de la carte, jamais de l'IA. Il garde au plus dix échanges, pendant quinze minutes, en mémoire seulement : rien n'est écrit avec l'adresse du visiteur, et une relance les efface. La page ne change pas.
- **Sur un serveur Linux** : modèle de service `deploy/web3d-assistant.service` (**non essayé**).
- **Essayé** : `tests/assistant_server.py`, avec de fausses IA ; par Klaatou le 28/12/2026 : une IA locale, Groq, OpenRouter, français, anglais, italien, allemand, tunnel Cloudflare. La carte (1.16.87) : avec un vrai `presence_server.py` et de fausses IA. **Non essayé** : la relance sous Windows ; la carte lue à travers Cloudflare.

### 10.33 Orbia, le guide IA dans les régions : `orbia.py` (1.16.96 à 1.17.24)

Orbia est une IA qui entre dans une région comme un visiteur, sous la forme d'une boule qui flotte à hauteur de tête dans un anneau doré (boule bleue sur le site de Klaatou), et répond aux questions dans le chat. Installation pas à pas : `PROCEDURES_SIMPLES.md` § 34.

**Ce qu'elle fait** (`orbia.py`, 1.16.98)

- **Elle vient** 15 à 25 secondes après l'arrivée d'un visiteur en promenade, descend à quelques mètres de lui, se présente en une phrase, en français et en anglais, puis se tait. Un nouveau venu est salué à son tour, au plus une phrase par région toutes les trois minutes, et une fois par jour et par personne. Cette phrase n'est pas gardée dans l'historique du chat. Elle peut être dans plusieurs régions à la fois.
- **L'appeler** : écrire son nom n'importe où dans une phrase du chat (« Orbia, qui a créé cette région ? » ; « Orbi » marche aussi), ou lui écrire en privé, sans son nom : elle répond alors en privé. Elle vient se placer en face de celui qui l'appelle, à trois mètres (1.17.8 ; avant : un peu à sa droite). « Orbia, viens » la fait venir.
- **À la hauteur de la tête** (1.16.99) : elle monte ou descend selon la taille de l'avatar à qui elle s'adresse, debout ou assis.
- **Une boule à soi** (1.17.5) : un fichier `avatars/orbia.glb`, à côté de `index.html`, donne l'aspect de la boule, ramené à 40 cm ; l'anneau reste doré. Sur le site de Klaatou, elle est bleue : Orbia n'y est plus dorée. Elle tourne lentement sur elle-même. Sans ce fichier, ou s'il ne se lit pas : la sphère dorée d'origine.
- **Elle palpite** (1.16.99) de la question à la fin de sa réponse : la sphère gonfle et s'éclaire une fois par seconde. Tout le monde le voit, même pour une question privée, dont le texte reste privé. Si le visiteur demande moins d'animations à son système, elle s'éclaire seulement.
- **La faire taire** : « Orbia, laisse-moi ». S'il n'y a personne d'autre, elle s'en va, et revient quand quelqu'un d'autre arrive ou à la visite suivante. Sinon elle reste ; il suffit de dire son nom pour la rappeler. Les tournures courantes sont reconnues sans IA ; les autres (« j'aimerais rester un peu seule »), dans toutes les langues, le sont par l'IA (1.16.100).
- **Réponses** : en un message de 500 caractères au plus, deux si la réponse est longue ; la suite est dans la documentation (1.16.100 ; avant : trois messages de 200). Si le serveur est réglé plus court (`--max-chat`), elle coupe en conséquence.
- **Le lien d'une région** (1.17.24) : « donne-moi le lien », « comment y aller ? » : elle répond avec l'adresse, à cliquer dans le chat. Elle sait de quelle région il s'agit, même si c'est elle qui vient de la nommer. L'adresse vient de la carte du site (`regions.json`) ; l'IA ne l'écrit pas, elle ne peut donc pas l'inventer. Le journal la garde (`links`).
- **Sa mémoire** (1.17.8) est le journal de l'assistant : pas d'autre fichier.
  - **La conversation** : les dix derniers échanges au plus avec le même visiteur, questions et réponses, pendant quinze minutes.
  - **Les souvenirs** : ses échanges plus anciens, sans limite de date. L'IA reçoit les trois derniers, puis ceux qui parlent du même sujet, tant qu'il y a de la place. Cette place se règle pour chaque IA (`memory`, `REFERENCE_JSON.md` § 11.23).
  - **Reconnaître quelqu'un** : par l'identifiant de son navigateur (`k`) ; dans les lignes d'avant la 1.17.8, qui ne l'ont pas, par son pseudo. Qui n'a pas choisi de pseudo (« Visiteur#XXXX ») a une conversation, mais pas de souvenirs.
  - **En privé** : ces échanges sont retenus aussi, et ne ressortent qu'en privé.
  - **« Orbia, oublie-moi »** (1.17.14) : elle ne s'approche plus de ce visiteur et ne le salue plus, à ses visites suivantes non plus, et ne se sert plus de leurs échanges d'avant. Il l'appelle par son nom : elle revient, comme avant. S'il est seul, elle reste connectée sans se montrer, pour pouvoir l'entendre. Ces visiteurs sont dans `orbia_away.json`, à côté de `assistant.json`.
  - **Le journal reste entier** : « oublie-moi » n'y efface rien, il y ajoute une ligne (`forget`). Orbia le dit au visiteur.
  - **Sans journal** (`log` vide) : elle se souvient jusqu'à l'arrêt de l'assistant.
- **Ce qui ne lui est pas adressé** ne la regarde pas : ni gardé, ni envoyé à une IA.
- **D'où viennent ses réponses** : de `assistant_server.py` (§ 10.32), par la même documentation, la même carte, les mêmes IA et les mêmes limites. `orbia.py` n'a ni clé d'IA ni directives. L'assistant reçoit en plus la région, son créateur, sa description, le nombre de visiteurs en promenade, qui parle et s'il est seul, la date et la version du programme (1.17.8) et, depuis la 1.16.102, ce que son `config.json` permet aux visiteurs : poser un objet (`noImport`, `noEdit`), déplacer les objets (`noEdit`), conduire (`noDrive`), voler (`fly`). Assistant arrêté : elle ne vient pas ; s'il s'arrête pendant une visite, elle le dit.
- **Les autres sujets** (1.17.17) : elle répond à toute question générale (langues, histoire, sciences, vie courante) avec ce que son IA a appris, et le programme ajoute « Réponse générale, à vérifier ». Sur Web_3d, les régions et les personnes, elle ne répond jamais de mémoire. L'assistant de la page d'accueil, lui, reste à Web_3d et OpenSim.
- **Journal** : celui de l'assistant, avec en plus le pseudo (`who`) et la région (`region`). Depuis la 1.17.8, aussi l'identifiant du navigateur (`k`) et le texte des messages privés, marqués `private` : protéger ce fichier, et prévenir les visiteurs.
- **Refuser Orbia dans une région** : `"noGuide": true` dans son `config.json` (`tools/config_regions.py`, `--no-guide`). Elle le lit avant de venir, et le relit après dix minutes au moins. Chat coupé (`"chat": false`) ou fichier illisible : elle ne vient pas.
- **Où elle va** : les régions de `guide.regions`, dans `assistant.json` (`REFERENCE_JSON.md` § 11.23), qui doivent être sur la carte du site avec leur salon. Ce réglage est relu quand il change. Quand `orbia.py` ou `assistant_server.py` change, elle finit sa réponse, puis se relance seule dans la même fenêtre et revient (1.16.101) ; un fichier abîmé est refusé, et l'ancienne version continue. **r** puis **Entrée** dans sa fenêtre la relance à la demande ; au lancement, elle écrit quel fichier tourne, et sa version (1.17.8).
- **Une seule `orbia.py`** par serveur : une seconde prend la place de la première, qui réessaie dix minutes plus tard.

**Ce que le serveur de présence en sait** (1.16.96)

- **La clé** : `presence_server.py --guide-key SECRET` (8 caractères au moins). Seul un programme qui la présente entre comme guide. Sans cette option, personne ne le peut. `--guide-name` change le nom (par défaut Orbia).
- **Son nom est protégé** : un visiteur qui le demande, même suivi de « (IA) », reçoit un nom `Visiteur#...`. La page écrit « (IA) » après le nom du guide, partout.
- **Elle ne compte pas** : ni dans le nombre de visiteurs de la page, ni sur la carte des mondes, ni dans le journal des visites, ni dans `--max-per-ip` et `--max-per-room`.
- **Quand elle est là** : un guide par salon, et seulement s'il y a quelqu'un ; quand la région se vide, le serveur la fait partir. Elle arrive sans message ni son.
- **Ce qu'elle peut faire** : bouger, parler dans le chat, écrire en privé. Le serveur ignore tout le reste : objets, portes, DJ, versions. Elle n'apparaît pas dans les listes de la voix.
- **Où la trouver** : fenêtre « Visiteurs » (clic sur le nombre de visiteurs), pour la rejoindre ou lui écrire.
- **Une page plus ancienne** la montre comme un visiteur ordinaire.
- **Essayé** : `tests/guide_ia.py` ; `tests/orbia.py`, avec le vrai serveur de présence, le vrai assistant et une fausse IA. **Non essayé** : une vraie région, une vraie IA, Windows.

## 11. Référence des fichiers JSON (v43)

La référence des fichiers JSON, champ par champ, est un document à part : `REFERENCE_JSON.md`. Elle couvre `NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, les fichiers du serveur de présence et les fichiers JSON d'une région modulaire. Les exemples, complets et valides, sont dans `docs/samples/`. **La numérotation 11.1 à 11.12 est conservée** : un renvoi « § 11.x » écrit dans ce manuel ou ailleurs désigne la section du même numéro de `REFERENCE_JSON.md`.

## 12. Dépannage

| Symptôme                                         | Cause probable                                                                                                        | Remède                                                                                                                                                                   |
| ------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Rien ne se passe en entrant dans un portail      | pas en promenade                                                                                                      | appuie sur P (ou F en vue globale)                                                                                                                                       |
|                                                  | déclenchement réglé « au clic »                                                                                       | clique sur le portail (v35 : E ne le déclenche plus), ou passe en « en marchant dedans »                                                                                 |
|                                                  | tu étais déjà dans le cercle en arrivant                                                                              | sors du cercle puis rentre                                                                                                                                               |
| « Point d'arrivée … introuvable »                | le portail contient le **Nom affiché** au lieu de l'**Identifiant**                                                   | recopie l'Identifiant exact de l'arrivée (§ 5.1)                                                                                                                           |
| Arrivée au mauvais endroit dans une autre région | l'arrivée visée n'existe pas dans l'**autre** page, ou elle est privée et la page est publique                        | crée-la dans l'autre page, ou décoche Privé                                                                                                                              |
| Écran noir après un portail interne              | page générée avant la v22                                                                                             | régénère la page                                                                                                                                                         |
| « Portail sans destination valide »              | adresse mal écrite, ou protocole non accepté                                                                          | `https://…` ou nom de fichier `.html`                                                                                                                                    |
| La zone marche dans le viewer, pas dans la page  | page pas republiée                                                                                                    | voir § 6.16                                                                                                                                                                |
| Commande HA « envoyée » mais rien ne bouge       | webhook faux, ou automatisation désactivée                                                                            | teste le webhook directement depuis Home Assistant                                                                                                                       |
| Une zone supprimée revient après rechargement    | le viewer restaure les réglages mémorisés pour ce fichier, ou l'ancien `.reglages.json` / `zones.json` a été rechargé | supprime-la (**Supprimer**), attends 2 s (mémorisation automatique), ou **Oublier les réglages de ce fichier** (§ 5.16) ; vérifie aussi `zones.json` / `<page>.zones.json` |
| La liaison prend un objet de 30 m                | (avant v23) l'objet est fusionné avec un bâtiment dans l'OAR ; la limite était de 30 m                                | v23 : limite de 10 m et message explicite ; délie l'objet dans OpenSim (Unlink) ou pose une zone cercle (§ 5.9)                                                            |
| Le cercle d'atterrissage « saute »               | (avant v23) chaque clic simple déplaçait la cible                                                                     | v23 : seul le **double-clic** le déplace ; le clic simple affiche nom et coordonnées                                                                                     |
| L'île est inversée nord-sud sur la carte         | l'OAR est exporté dans l'autre orientation                                                                            | **Rotation de la région** : 180° (§ 9.1), puis recapturer la vignette, mettre à jour la région dans la carte et réexporter `regions.json`                                 |

### 12.1 Convertir un OAR

| Symptôme                                    | Cause probable                                                       | Remède                                                                          |
| ------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Beaucoup de textures grises                 | `--reencode`, ou images non écrites par convoar                      | relancer sans `--reencode` ; lire `[GLB] N texture(s) absente(s)`               |
| Un animal invisible ou à la mauvaise place  | nœud non retrouvé, ou animal caché                                   | `--keep --markers`, puis `--diag` ; envoyer `oar2glb.log` et `oar2glb.diag.log` |
| Un animal avec la mauvaise texture          | l'ordre des faces du mesh ne suit pas celui des matériaux de convoar | signaler l'animal avec son journal                                              |
| Des prims transparents qu'on voulait garder | retirés par défaut                                                   | `--keep-invisible`                                                              |
| « convoar introuvable »                     | chemin différent                                                     | `--convoar "P:\...\convoar.exe"`                                                |

`python oar2glb.py --version` affiche la version (`oar2glb v29 (22/10/2026)`) sans rien lancer ; la première ligne du journal (`oar2glb.log`, `oar2glb.diag.log`) la rappelle : `[oar2glb] v29 (22/10/2026)`. Joindre ce journal à tout signalement donne donc la version utilisée. Le fichier est fabriqué dans `dist/` par `python build.py`.

Test du script : `python tests/oar2glb.py` (OAR synthétique et faux convoar, sans réseau).

### 12.2 Découper en tuiles

| Symptôme                                                                     | Cause probable                                                                                        | Que faire                                                                                                            |
| ---------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| « GLB compressé »                                                            | le GLB utilise Draco ou meshopt                                                                       | décompresser le GLB d'abord (hors de ce lot)                                                                         |
| « glb-stats.py introuvable »                                                 | le script est seul dans son dossier                                                                   | copier `glb-stats.py` à côté                                                                                         |
| « Tuile … hors budget »                                                      | un mesh unique (terrain, mer) dépasse le budget, ou la cellule minimale est atteinte                  | normal à ce stade : voir la feuille de route (découpage par triangles)                                               |
| Beaucoup de tuiles pour un petit GLB                                         | `--budget` trop petit ou duplication forte                                                            | relancer `--analyse` avec d'autres valeurs                                                                           |
| « THREE.GLTFLoader: Couldn't load texture » sur une tuile faite avant la v31 | image de 0 octet ou tronquée dans le GLB                                                              | refaire le découpage avec la v31 (images remplacées par un gris)                                                     |
| « Le découpage recalculé … ne correspond pas à NOM.tiles.json »                | `--overview-only` lancé avec d'autres options de découpage                                            | reprendre exactement les options du découpage d'origine                                                              |
| « Pillow absent » dans le rapport                                            | la vue d'ensemble utilise la couleur de base des matériaux (souvent blanche pour un matériau texturé) | `pip install pillow` puis `--overview-only`                                                                          |
| Vue d'ensemble trop lourde ou objets manquants                               | budget atteint, `effectiveMinExtent` monté                                                            | `--ov-budget` / `--ov-budget-triangles` plus grands, ou `--ov-threshold` plus haut ; lire les lignes « objets omis » |
| Instance à 3 000 m signalée                                                  | un prim géant ou un objet égaré                                                                       | l'outil la garde ; la corriger dans le modèle si c'est une erreur                                                    |

Test : `python tests/glb2tiles.py` (GLB synthétiques, sans navigateur ni réseau) ; `python tests/v31.py` (images invalides, vue d'ensemble, sortie de promenade).

### 12.3 Région en tuiles dans la page

| Symptôme                                             | Cause probable                                                                                                                                       | Que faire                                                                                                                           |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| « Erreur de chargement : … NOM.tiles.json : HTTP 404 » | `NOM.tiles.json` n'est pas à côté de la page, ou le champ `tiles` de la config est faux                                                                | relancer `glb2html.py --tiles` ; vérifier le dossier                                                                                |
| « adresse de tuiles refusée »                        | le champ `tiles` contient `..`, `:`, `?`, `#` ou commence par `/`                                                                                    | un chemin relatif simple (`NOM.tiles.json`)                                                                                           |
| Sol partiel, trous                                   | tuiles hors du rayon, ou en échec                                                                                                                    | monter `tileRadius` (ou `?radius=`), voir la ligne d'information et la console                                                      |
| « Chargement du sol… » qui reste                     | une tuile en échec devant l'avatar                                                                                                                   | corriger le fichier ; la page réessaie seule                                                                                        |
| Au loin, rien ou un trou                             | pas de vue d'ensemble (région découpée avant la v31, ou `--no-overview`)                                                                             | `glb2tiles.py … --overview-only` avec les options d'origine, puis relancer `glb2html.py --tiles` (copie le fichier avec les tuiles) |
| « Vue d'ensemble indisponible »                      | `NOM.overview.glb` absent à côté de la page, ou illisible                                                                                              | le copier à côté de `NOM.tiles.json` ; relancer `glb2html.py --tiles`                                                                 |
| Page lourde, ralentie                                | trop de textures chargées                                                                                                                            | baisser `tileMaxMB`, `tileMaxTriangles` ou `tileRadius`                                                                             |
| Les zones liées n'apparaissent pas                   | la tuile de l'objet n'est pas chargée (elles n'existent que tuile chargée), ou les tuiles datent d'avant la v32 (ignorées, avertissement en console) | s'approcher / `?radius=` ; sinon refaire le découpage avec `glb2tiles.py` v32 (§ 4.1), ou utiliser des zones libres à coordonnées    |
| Les zones sont décalées                              | elles viennent du viewer (repère recentré)                                                                                                           | les écrire dans le repère du modèle d'origine                                                                                       |
| Les zones posées à la main se sont décalées après une reconversion | la région est en un seul GLB : la page la centre sur la moyenne de ses morceaux, et leur nombre a changé (ou la région est passée en tuiles, qui gardent le repère d'origine) | reconvertir avec `oars2site.py --html-arg=--update`, qui les recale (1.15.300) ; sinon reposer les zones, ou corriger `x`, `y`, `z` du même écart pour toutes ; les zones de sons écrites par la conversion suivent seules |

Test : `python tests/tuiles.py` (région synthétique de 16 tuiles, Chromium sans tête) et `python tests/v31.py` (vue d'ensemble dans la coquille, sortie de promenade).

## 13. Annexe : ce que chaque version a apporté

Le détail, version par version, est dans `HISTORIQUE.md` (récit) et `CHANGELOG.fr.md` (liste complète, avec les tests). La liste ci-dessous (un titre en gras par version ou groupe de lots) dit seulement où chaque ajout se trouve aujourd'hui dans ce manuel.

**Ajouts 1.17.2 à 1.17.28 (30/12/2026 au 01/01/2027)**

- Projecteurs en direct pour le DJ, palette à cliquer, huit à la fois, clé `maxSpots` (1.17.23, 1.17.26, 1.17.27, § 5.20, § 5.25)
- Couleur, force et balayage dans les scènes et la régie (1.17.26, § 5.20, § 7.77) ; régie dans une fenêtre (1.17.10, § 5.20)
- Poser depuis la fenêtre DJ ; **Voir** un objet modifié (1.17.25, § 7.77, § 7.74)
- Mode « Zones » dans la page : créer, déplacer, régler, images du PC, balayages, scènes, mer et trous dans l'eau (1.17.11, 1.17.12, 1.17.18 à 1.17.21, § 7.77)
- Région privée, mot de passe à l'entrée (1.17.16, § 7.78)
- Orbia : mémoire, « oublie-moi », tous les sujets, lien d'une région, sa propre boule (1.17.5 à 1.17.9, 1.17.14, 1.17.15, 1.17.17, 1.17.24, § 10.33)
- Assistant de la page d'accueil : questions de suite et lien d'une région (1.17.28, § 10.32)
- Adresses cliquables dans le chat (1.17.24, § 7.25) ; pseudo déjà pris : une fenêtre (1.17.7, § 10.19)
- Poser une sauvegarde dans la région, **Amener tout devant moi** (1.17.12, 1.17.13, § 7.76)
- Vue d'ensemble refaite sans reconvertir, avec des images (1.17.2, 1.17.3, § 4.1.6) ; objets PBR exportés avec leur matière (1.17.4, § 7.73)

**Ajouts 1.16.68 à 1.16.103 (28/12/2026 au 30/12/2026)**

- Orbia, le guide IA dans les régions : `orbia.py` (1.16.96 à 1.16.102, § 10.33)
- Messages de 500 caractères, bulles entières (1.16.100, § 7.25)
- Repère au sol des sons caché tant que la case **Sons** est décochée (1.16.101, § 5.20, § 7.45)
- Sauvegarde perso, fenêtre **Versions**, sur son disque puis partagée (1.16.90, 1.16.94, § 7.76)
- Régler une lampe, faire éclairer un objet (1.16.88, 1.16.89, § 5.26) ; un DJ actif bloque les modifications des visiteurs (1.16.89, § 7.74)
- Assistant IA : carte des mondes, noms mal écrits, questions générales (1.16.87, 1.16.91, 1.16.92, § 10.32)
- Avatars proposés, danses et orbe dans la page autonome (1.16.85, § 6.19)
- Avatar personnel, avatars proposés, taille, démarches, danse, passe-muraille, bouton **Menu** (1.16.69 à 1.16.84, § 7.69)
- Alt + clic : la caméra tourne autour d'un point (1.16.81, § 7.9)

**Ajouts 1.16.60 à 1.16.67 (28/12/2026)**

- Assistant IA de la page d'accueil, relance dans la même fenêtre (§ 10.32)

**Ajouts 1.16.30 à 1.16.59 (26/12/2026 au 28/12/2026)**

- Véhicules de l'OAR, sous-marins, bruits de moteur, objets rendus pilotables (1.16.30 à 1.16.35, 1.16.49 à 1.16.53, 1.16.56, 1.16.58, § 5.30)
- Feux, fumées et fontaines qu'un clic allume et éteint, bouton « tous les feux » (1.16.41, 1.16.42, 1.16.44, 1.16.45, 1.16.57, § 5.32)
- Objets dont un script change l'image (1.16.36, 1.16.37, § 5.31)
- Cartouche **Affichage** : repères à travers les murs, écran propre, S'approcher (1.16.39, 1.16.44, 1.16.47, § 7.45)
- Interrupteurs de lampes, lumières OpenSim à 20 % par défaut (1.16.40, 1.16.42, § 5.26)
- S'asseoir sur tous les objets, régler sa place, s'allonger (1.16.46, 1.16.48, § 7.70)
- Portières, portes réglées au degré, gardées dans les exports (1.16.54 à 1.16.56, § 7.72)
- Compression des GLB importés, limite comptée après compression (1.16.43, § 7.73)

**Ajouts 1.15.302 à 1.16.29 (24/12/2026 au 26/12/2026)**

- S'asseoir, places assises des OAR (1.16.10, § 7.70)
- **Rendre ouvrable**, bruit et gond des portes, portes écrites dans le GLB (1.16.5 à 1.16.8, 1.16.20, § 5.28, § 7.72)
- Lampes au clic (1.16.16, § 5.26) ; panneaux de téléportation des OAR (1.16.25 à 1.16.28, § 5.29)
- Vue d'ensemble des régions en tuiles : arbres, sol, fleurs (1.16.4, 1.16.22, 1.16.23, § 4.1.6) ; **Décor détaillé** (1.16.21, § 7.45)
- Objets en altitude et autour de la région gardés, `--missing-objects` (1.16.15, § 3.2)
- Transparences : murs, feuillages, vitres (1.16.1, § 6.13)
- Carte des mondes : dernière arrivée, « Boutique (boîtes fermées) » (1.15.302, 1.15.303, § 9.23)

**Ajouts 1.15.293 à 1.15.301 (23/12/2026 et 24/12/2026)**

- Carte des mondes : en-tête réduit, catégories et lettres repliées, rien d'écrit sur une région vide (1.15.301, § 9.4, § 9.23)
- Reconversion : `oars2site.py` recale les zones posées à la main (1.15.300, § 12)
- Plus de rayures bleues sur le sol vu de loin ; façades et routes nettes en vue globale (1.15.298, « Hauteur de la mer » dans Réglages)
- Croix de fermeture sur toutes les fenêtres de consultation, sur ordinateur aussi (1.15.297, § 7.40)
- Icône d'onglet des pages : le globe seul, incorporé (1.15.293, § 6.9)
- Lumières de l'OAR : jusqu'à 200 ensemble selon la carte graphique, curseur **Portée**, clé `oarRange` (1.15.294, § 5.26)
- **Revenir** (Retour arrière) et fenêtre **Lieux**, historique commun à plusieurs sites (1.15.295, § 7.75)

**Ajouts 1.15.288 à 1.15.292 (23/12/2026)**

- **Élément** prend une seule partie, en tuiles aussi, partie principale comprise ; la bulle dit ce qui sera pris (1.15.288, § 7.72)
- Plusieurs parties à la fois : Maj + clic, **Ajouter une partie**, **Élargir**, contour (1.15.289, § 7.72)
- Export d'une partie ou d'un groupe, partie principale changée seule (1.15.288, 1.15.289, § 7.73)
- Aide de la page (**H**) sur **Élément** ; allemand, espagnol et italien relus, plus aucun texte de la page en anglais (1.15.291, § 7.70)
- `oar2glb.py` : plus de terrain en double quand les messages ne sont pas en français (1.15.292)

**Ajouts 1.15.277 à 1.15.286 (23/12/2026)**

- Les descriptions non validées de la carte sont nommées par `categories_carte.py` (1.15.277, § 9.23)
- Les murs, planchers et toits arrêtent les lumières de l'OAR (1.15.278, 1.15.279, § 5.26)
- Importer un GLB permis à tous par défaut, clé `noImport` ; un objet exporté garde vent, rotation, vignettes et textes (1.15.280, § 7.72, § 7.73)
- Tuiles compressées d'office à la conversion, `--compress-site` (1.15.281, 1.15.282, § 4.2)
- Exports compressés ou non, selon une case de Réglages : objet, tuile, région (1.15.283, 1.15.284, § 7.73)
- Compression des régions en un seul GLB, copyright gardé (1.15.285, § 4.2)
- Fenêtre Réglages en zones, bulles « ? », taille réglable, case de la ligne d'état, « Tout comme au premier lancement » (1.15.286, § 7.48, § 7.44)

**Ajouts 1.15.259 à 1.15.276 (22/12/2026)**

- Clé du salon saisie après l'arrivée : le serveur est prévenu, les modifications sont gardées (1.15.265, § 10.31)
- Liste **Modifiés** : Tout garder, Ne rien garder, fenêtre déplaçable et redimensionnable (1.15.266, § 7.74)
- Une face lumineuse garde sa texture ; globes et ampoules allumés ; dix lumières OpenSim par défaut, curseur dans Réglages (1.15.267, 1.15.268, § 5.26)
- Mouvements programmés des OAR, le solide suit le mouvement (1.15.269, 1.15.270, § 3.4)
- Lampes de nuit des OAR (1.15.271, § 5.26)
- Portes et tiroirs des OAR (1.15.272, § 5.28) ; `oars2site.py --doors-only` (1.15.273, `CONVERTIR_OARS.md` § 11)
- Page autonome avec les portes, les lumières et les particules de l'OAR (1.15.275, § 6.18)
- Carte des mondes : recherche, catégories, régions occupées, descriptions, `categories_carte.py` (1.15.276, § 9.23)

**Ajouts 1.15.191 à 1.15.256 (15/12/2026 au 18/12/2026)**

- `oar2glb.py` : plantes des sculpts recalées sur leur texture, `--no-plant-snap` (1.15.193, 1.15.198, § 3.4)
- Objets effacés : le clic les traverse, liste « Effacés (n) » avec S'approcher (1.15.195, 1.15.196, § 7.72)
- `oars2site.py --tiles-arg` (1.15.197, `CONVERTIR_OARS.md` § 4) ; `--no-export` / `--allow-export` (1.15.200, § 7.73)
- `renommer_region.py` (1.15.201, 1.15.212, 1.15.219, `CONVERTIR_OARS.md` § 10)
- Fenêtre « Placer » : Agrandir / Réduire, fenêtre déplaçable, « Remettre à l'origine » (1.15.206, 1.15.208, 1.15.211, § 7.70)
- Créateur reconnu par la clé du salon (1.15.209, 1.15.210, § 7.72) ; `Creator` vaut la clé du salon, `--no-trust-creator` (1.15.242, § 7.72)
- Lanceur graphique : cinq outils de plus, `ou_est`, `verif_radios` et `config_regions` en français et en anglais (1.15.213 à 1.15.217, § 3.9)
- `oar2glb.py` : animations par vignettes, une case fixe ou `--anim-play` (1.15.221 à 1.15.228, § 3.4) ; sons d'ambiance (1.15.231, § 3.4) ; sculpts refaits comme la visionneuse (1.15.236, 1.15.237, § 3.4) ; objets qui tournent, particules, parties fantômes, textures continues, prims souples, textes flottants (1.15.238, 1.15.240, 1.15.241, 1.15.259, 1.15.261, 1.15.263, § 3.4) ; mise à jour des régions déjà converties (`CONVERTIR_OARS.md` § 11)
- Zones musique : `shuffle`, `gap`, `when`, sons d'ambiance `ambient` (1.15.229, 1.15.234, § 5.20)
- Vrai nom des régions dans la carte des mondes, `noms_regions.py` (1.15.230, `CONVERTIR_OARS.md` § 3)
- Choix radio / musique / vidéo par région, reflets et rendu léger pour tout le site (1.15.232, 1.15.233, § 7.65, § 7.66)
- Lumières des flammes qui vacillent, `oarMaxLights` (1.15.235, 1.15.245, § 5.26)
- Réglages : animations OpenSim et case « Particules » ; particules dans la page (1.15.239, 1.15.243, 1.15.244, § 7.45, § 3.4)
- Objets partagés entre visiteurs, `--no-edit-objects`, `--no-drive-objects`, limites d'import (1.15.246, 1.15.247, § 7.74)
- Effacés dans le menu tactile et gardés au rechargement (1.15.249, 1.15.250, § 7.72) ; collisions des objets posés ou importés chez les autres, nom d'origine des imports, arrivants (1.15.251 à 1.15.253, § 7.74) ; case **Garder**, bouton **Modifiés (n)**, fantômes partagés (1.15.255, § 7.74) ; **Exporter les tuiles modifiées (n)** (1.15.254, 1.15.256, § 7.73)

**Ajouts 1.15.116 à 1.15.190 (11/12/2026 au 15/12/2026)**

- `oar2glb.py` : les meshes vides de convoar et les parties d'objet à une position aberrante sont retirés (§ 3.4)
- Exporter (bulle du clic) : l'objet seul, orientation, échelle et centre gardés, textures PNG, normales de longueur 1 (§ 7.73)
- Déplacement précis d'un objet pris : **Ctrl**, pas de 1 cm et 1 degré ; **Élément** pour viser une partie de l'objet (§ 7.70, § 7.72)
- Effacer / Restaurer, Rendre fantôme / Rendre solide, même un objet traversable d'origine (1.15.262, § 7.72)
- Rendre ouvrable une porte sans script : gonds ou coulissante, portes doubles, partagé et exporté (1.16.5, § 7.72)
- Créateur : `"Creator": true` dans `NOM.config.json` (point rouge) ou clé du salon retenue ; `"noExport": true` (§ 7.72, § 7.73)
- Importer GLB : un objet unique, solide, que l'on place avec le pavé de déplacement (§ 7.72)
- Pavé de déplacement : flèches, monter / descendre, taille, tourner, basculer, rouler, Retourner, Pivoter, Précis, Caméra libre ; la molette ne tourne plus l'objet, **Alt** + glisser tourne autour de lui (§ 7.70)
- Exporter tuile et Exporter région : le fichier d'origine corrigé (nœuds effacés retirés, déplacés, importés, fantômes), à la taille de l'original ; « Export en cours... » pendant l'export (§ 7.73)
- État fantôme ou solide conservé dans les exports (`extras.ghost`, `extras.solid`) et relu à l'ouverture (§ 7.73)
- Le bouton **Exporter région** n'apparaît qu'après une modification du créateur (§ 7.73)

**Ajouts 1.15.111 à 1.15.115 (11/12/2026)**

- Clic sur un objet : nom, taille, Prendre, Conduire, S'approcher, Poser, Descendre (§ 7.70)
- Prendre, poser et conduire un objet dans une région en tuiles (§ 7.70)
- Objet porté stable à la troisième personne (§ 7.70)

**Ajouts 1.15.108 à 1.15.110 (10/12/2026)**

- Ne plus ignorer un visiteur : clic sur lui, bouton Rétablir de la fenêtre « Visiteurs » (§ 7.25, § 7.71)
- Commandes `/mp`, `/ignore`, `/unignore` dans l'aide (H) ; leur réponse s'écrit aussi dans le chat ; message en haut affiché 6 s (§ 7.25)
- Chat ouvert hors ligne : ligne « Chat indisponible : hors ligne » réparée (§ 7.25)

**Ajouts 1.15.104 à 1.15.107 (10/12/2026)**

- Force de départ des lumières de l'OAR : `--oar-light`, clé `oarLight` (§ 5.26)
- Région en tuiles : les objets brillent aussi (éclat des lumières, objets fullbright) (§ 5.26)
- Vue d'ensemble des tuiles : un point lumineux par lumière de l'OAR et par objet fullbright (§ 5.26)

**Ajouts 1.15.85 à 1.15.101 (10/12/2026)**

- Lumières de l'OAR dans la page (`NOM.lights.json`) : les quatre plus proches, éclat de la prim, interrupteur commun `@os` (§ 5.26)
- Curseur « Lumières OpenSim » de Réglages (§ 5.26)
- Objets fullbright sans lumière dessinés sans éclairage, clé `bright` (§ 5.26)
- Case « Lumières » du cartouche Qualité, auparavant « Projecteurs » (§ 5.25, § 7.45)
- Nuit : case de Réglages, `--night`, nuit imposée par le créateur ou le DJ (§ 5.27)
- `oar2glb.py --lights-only` (§ 3.4)

**Ajouts 1.15.92 à 1.15.95 (10/12/2026)**

- Fenêtre « Visiteurs » (clic sur le nombre de visiteurs) : liste avec direction et distance, Repérer (colonne vue de loin et à travers les murs), Rejoindre, Message (§ 7.71)
- Arrivée sur une place occupée : devant l'occupant, face à face (§ 7.20)

**Ajouts 1.15.16 a 1.15.32 (07/12/2026)**

- Prendre / conduire un objet : **U** pour porter, **J** pour conduire, molette, fleches, **Y** par pas de 90 degres (§ 7.70)
- Vol d'objet : **Page Haut** / **Page Bas**, tangage dans le sens du deplacement, jusqu'a 30 degres, 5 m/s (§ 7.70)
- Aide **H** : lignes **U**, **J**, **Y**, francais et anglais (§ 7.70)
- Avatar sans serveur : choix couleur et forme dans Reglages des que le mode promenade est actif, meme sans `presenceUrl` (§ 7.29)
- Presence objets : `obj`, `objtake` / `objdrop`, un porteur, « deja pris » (§ 10.31)

**Nouveautés de la v33 (22/10/2026)**

- Démarrage avec une arrivée (`#spawn=`, `#pos=`) dans une région en tuiles (§ 8.6)
- Arrivée par défaut et retour à l'arrivée (§ 7.21)
- Marqueurs de zones dans la page exportée (§ 7.14)
- Vol, trois vues, « Aller à » (§ 7.7)
- Chat (§ 7.25)
- Couleur de l'avatar (client et serveur) (§ 7.29)
- Adresses IP dans le journal : `--log-ip raw` (§ 10.22)
- Enregistrer les zones directement dans le dossier de la région (viewer) (§ 5.15)
- `glb2html.py --tiles --zones` avec le fichier déjà en place (§ 8.7)
- Mettre à jour une région déjà publiée (§ 6.14)

**Nouveautés de la v34 (22/10/2026)**

- Panneau d'aide sélectionnable et bloc d'état (§ 7.38)
- Zone de survol et de clic des marqueurs (§ 7.15)
- Vol (§ 7.8)
- Souris libre après Échap (§ 7.10)
- Couleur en direct (§ 7.30)
- `glb2html.py --update` : mettre à jour une région sans rien ressaisir (§ 6.15)
- Pseudo, lien personnel, page de lancement (§ 7.28)

**Nouveautés de la v35 (22/10/2026)**

- Aide en groupes, panneaux repliables (§ 7.39)
- Touches Firestorm / touches de cette page (§ 7.2)
- Vol et saut (§ 7.5)
- Troisième personne (§ 7.6)
- Infobulle et clic des zones : `--zone-info-dist` (§ 7.16)
- Copier dans le presse-papiers (§ 7.23)
- `--update` et la carte des mondes (§ 9.3)
- Créer la carte des mondes (§ 9.2)
- Caméra libre et molette (§ 7.9)

**Nouveautés de la v36 (23/10/2026)**

- Touches : F et P, E, vol (§ 7.3)
- Disposition du clavier : AZERTY ou QWERTY (§ 7.4)
- Aide et informations : trois temps (§ 7.40)
- Repères de portail (cônes) : `--zone-cone`, touche T (§ 7.17)
- Arrivée occupée (§ 7.19)
- Sons (§ 7.31)
- Copier ma position, « Aller à » (§ 7.22)
- Langue de la page (§ 7.49)
- Ajouter une langue (sans toucher au code) (§ 7.51)
- Langue du viewer (§ 5.17)
- Langue des outils Python : `--lang`, `WEB3D_LANG` (§ 7.50)

**Nouveautés de la v37 (23/10/2026)**

- Indicateur de course, boussole, fenêtres redimensionnables, touche O (§ 7.12)
- Repère de portail (cône) : taille constante, distance (§ 7.18)
- Arrivée occupée, améliorée (§ 7.20)
- Pseudo cité : clignotement continu (§ 7.27)
- Paramètres du lien après `#` (§ 7.52)
- Historique du chat (§ 10.21)
- Région par défaut (`default.json`) (§ 6.7)
- Dossier lib : `--lib-url` (§ 6.5)
- Régions dans des sous-dossiers (§ 6.6)

**Nouveautés de la v39 (23/10/2026)**

- Bouton « Copier le diagnostic » (§ 7.53)

**Nouveautés de la v40 (24/10/2026)**

- Fenêtre « Arrivées » (touche L) (§ 7.24)
- Bouton « Recentrer la vue » (§ 7.11)
- Lien « Manuel complet » et bulle du diagnostic (§ 7.41)

**Nouveautés de la v41 (24/10/2026)**

- Bulles des fenêtres (§ 7.42)
- Fenêtres déplaçables (§ 7.43)
- Disposition retenue et fichier de disposition (§ 7.44)

**Nouveautés de la v42 (24/10/2026)**

- Rendu léger (§ 7.45)
- Réglages fins (§ 7.46)
- Proposition automatique (§ 7.47)
- Option `--light` (§ 6.12)
- Fenêtre Réglages : zones, bulles, place et taille (§ 7.48)
- Diagnostic (§ 7.54)

**Nouveautés de la v45 (24/10/2026)**

- La page dit pourquoi la présence s'est coupée (§ 7.57)
- Diagnostic (§ 7.55)
- Test de la présence (§ 10.23)
- Une seule ligne pour le dossier `lib` (§ 6.3)
- `--update` garde la ligne (§ 6.4)
- `dist\index.html` (§ 6.8)
- Navigateurs (§ 7.59)

**Nouveautés de la v46 (25/10/2026)**

- Ligne d'état (§ 7.32)
- Flèches à l'écran (§ 7.33)
- Cacher ou montrer les flèches (§ 7.34)
- Écran tactile (téléphone, tablette) (§ 7.35)
- Bulles (§ 7.36)
- Compteur du chat (§ 7.26)
- Diagnostic (§ 7.56)
- Une coquille pour tout un site (§ 6.2)
- Non testé (§ 7.37)

**Nouveautés de la v47 (25/10/2026)**

- La tuile de la carte (§ 9.4)
- Adresse facultative (§ 9.5)
- `regions.json` avec en-tête (§ 9.6)
- Deux façons de faire la carte (§ 9.7)
- Serveur de présence (§ 10.1)
- Non testé (§ 9.8)

**Nouveautés de la v48 (25/10/2026) : journal des visites**

- À quoi il sert (§ 10.2)
- Côté hôte : le serveur de présence (§ 10.3)
- Côté créateur : la fenêtre « Journal des visites » (§ 10.4)
- Ce qui est compté (§ 10.5)
- Données personnelles (§ 10.6)
- Fichiers (§ 10.7)
- Non testé (§ 10.8)

**Nouveautés de la v49 (25/10/2026) : mise à jour de `regions.json` depuis le dossier des sites**

- La commande (§ 9.9)
- Ce que fait le parcours (§ 9.10)
- Les vignettes (§ 9.11)
- Non testé (§ 9.12)

**Nouveautés de la v50 (25/10/2026) : la carte des mondes dans le viewer**

- Importer et exporter `regions.json` (§ 9.13)
- Ajouter ou mettre à jour cette région (§ 9.14)
- Non testé (§ 9.15)

**Nouveautés de la v51 (25/10/2026) : créateurs sur le serveur de présence**

- À quoi ça sert (§ 10.9)
- Le fichier des créateurs (§ 10.10)
- Ce que voit le visiteur (§ 10.11)
- Console et journal (§ 10.12)
- Accueillir un créateur (§ 10.13)
- Limites (§ 10.14)
- Non testé (§ 10.15)
- Connexions vides (§ 10.16)
- Adresse de présence « même nom que la page » (§ 10.17)

**Nouveautés de la v52 (25/10/2026)**

- `carte.html` : décompte, total, deux lignes (§ 9.16)
- Surveillance des arrivées (son et repère) (§ 9.17)
- Vignette agrandie au survol (§ 9.18)
- Case « Afficher la mer » (§ 9.19)
- Serveur de présence : requêtes HTTP ordinaires (§ 10.18)
- Région en tuiles renommée (§ 8.9)
- Non testé (§ 9.20)

**Ajouts de la 1.0.0 (après la v52)**

- Icône des pages (`favicon.ico`) (§ 6.9)
- Pseudos : la commande `oublier` (§ 10.19)
- Adresses IPv6 : limite et bannissements par préfixe `/64` (§ 10.20)
- Essais de connexion à la présence (§ 7.58)
- Numérotation des versions (§ 13.1)

**Ajouts de la 1.1.0 (après la 1.0.0)**

- Zone `image` : un tableau sur un mur (§ 5.11)
- Éditeur : dossier de la région et aperçu des images (§ 5.12)
- Matériaux rendus pleins : `--solid-materials` (§ 6.13)
- Pointeur : le nom du bâtiment (§ 7.61)
- Quand WebGL est indisponible (§ 7.60)
- Versions : un numéro par fichier, marque, commande `version` (§ 13.2)
- Serveur de présence : console et lignes « requête http » (§ 10.24)
- Documents ajoutés ou revus depuis la 1.0.0 (§ 13.3)
- Essayé et non essayé (§ 5.18)

**Ajouts de la 1.4 (lots 1.4.2 à 1.4.7)**

- La ligne des tuiles (§ 8.8)
- « À propos de la région » (§ 6.10)
- Compresser les tuiles et les régions : `glb2tiles.py --compress`, `--compress-site` (§ 4.2)
- Titre affiché : la clé `title` (§ 6.11)
- `--scan-sites --prune-missing` (§ 9.21)
- Essayé et non essayé (§ 6.17)

**Ajouts de la 1.4 (lots 1.4.8 à 1.4.13)**

- « À propos de la région » : liens cliquables et bouton « Aide des visiteurs » (§ 6.10)
- manuel refait par thèmes en 13 chapitres (§ 1.3)
- chaque outil Python n'embarque que ses propres textes (§ 7.50)
- cartes des paquets : `carte.html`, `regions.json`, `vignette.jpg` (`GUIDE.md`)

**Ajouts de la 1.5 (1.5.0 à 1.5.4)**

- Version affichée par les paquets : celle de la release (§ 13.2)
- zones `url` et `image` : liens `hop://` (chapitre 5)
- tableaux et légendes lisibles des deux côtés (§ 5.11)

**Ajouts de la 1.6.0**

- Panneau `zhop` « Lien vers OpenSim » des paquets (§ 5.11)

**Ajouts de la 1.7.0 (lots 1.6.1 à 1.6.19)**

- `extraire_batiments.py` (§ 3.7) et `iar2oar.py` (§ 3.8)
- référence des fichiers JSON à part (`REFERENCE_JSON.md`) et `INDEX.md`
- mise à jour d'un paquet déjà publié (`PROCEDURES_SIMPLES.md` § 10)
- icône « Réalisé avec Web_3d » (§ 7.62)
- logo en icône d'onglet (§ 6.9)
- GIF animés (§ 5.11)
- lignes « Animations GIF » et « Version : page … » du diagnostic (§ 7.53)

**Ajouts de la 1.8.0 (lots 1.7.1 à 1.7.22)**

- `diag_carte.py` : diagnostic des pseudos de la carte (§ 9.22)
- essais réels de `extraire_batiments.py` et d'`iar2oar.py` (§ 3.7, § 3.8)
- GIF animés vérifiés sous Windows et Firefox (§ 5.11)
- schémas SVG du README (`DEVELOPPEMENT.md` § 6)
- lanceur graphique `web3d_gui.py` avec raccourcis Windows (§ 3.9)
- lien vers le serveur Discord

**Ajouts de la 1.9.0 (lots 1.8.1 à 1.8.18)**

- Bouton « Promenade (P) » qui clignote (§ 7.63)
- lien Discord dans la fenêtre d'aide (§ 7.64)
- plus de fond noir à l'ouverture par lien sur une région en tuiles (§ 8.6)
- convoar fourni dans `dist/convoar/` (§ 3)
- `build.py` refait `docs/REFERENCE_OPTIONS.md`
- dossier `deploy/`
- liste d'exemples d'usages de base dans le lanceur graphique (§ 3.9)

**Ajouts de la 1.10.0 (lots 1.9.1 à 1.9.23)**

- Matériaux PBR d'OpenSim 0.9.3 appliqués par `oar2glb.py` : `--no-pbr`, `--pbr-size` (§ 3.10)
- conversion sous Linux avec Mono (§ 3.11)
- curseur « Hauteur de la mer » dans Réglages (§ 9.19)
- le lanceur graphique ouvre `oar2glb` sans console
- `tests/tout.py` (toute la suite en une commande, `DEVELOPPEMENT.md`)
- `CHANGELOG.fr.md` et `CHANGELOG.md` (anglais)

**Ajouts de la 1.11.0, 1re partie (lots 1.10.1 à 1.10.17)**

- Python 3.14 : `glb2html.py` s'ouvre de nouveau, Python 3.10 à 3.14 (§ 3.9)
- lanceur : icône de la fenêtre, `glb-stats`, ligne « Fonction » (§ 3.9)
- plus de pause « Entrée » après `--help` (§ 3)
- sortie des outils redirigée dans un fichier Windows (cp1252) : le caractère impossible devient `?`
- carte : bloc replié « Clé des pseudos » (§ 9.16)
- reflets métalliques (§ 7.65)
- diagnostic dans une fenêtre (§ 7.53)
- journal des visites : pseudos des visiteurs restés en vue globale (§ 10.3)
- option `--no-credit` (§ 7.62)
- la mer n'est plus comptée comme métal (§ 7.65)
- zones lien web déclenchées en marchant dedans et clé `cone` par zone (§ 5.7.1, § 5.8, § 7.17)
- démo Sandbox_BMoG (PBR, zone de saut vers BloodMoon)

**Ajouts de la 1.11.0, 2e partie (lots 1.10.18 à 1.10.29)**

- Réduction des textures ordinaires `--tex-size` et `--tex-quality`, tableau de leurs tailles, `--tex-only` (§ 3.12)
- niveau d'eau de l'OAR et mer automatique `seaM`, `--sea-m`, `--water-from` (§ 3.13, § 9.19)
- nouvel outil `oars2site.py` (document CONVERTIR_OARS.md), qui copie `carte.html` dans le site
- serveur de présence : registre des pseudos borné `--max-names` (§ 10.19) et dernière adresse de l'en-tête du relais (§ 10.24)
- tests `presence_noms.py`, `editeur_cone.py`, `tex_size.py`, `tex_tableau.py`, `tex_seul.py`, `oars2site.py`, `mer_auto.py`

**Ajouts de la 1.11.0, 3e partie (lots 1.10.30 à 1.10.38)**

- Lanceur : boutons Fichier et Dossier pour `OAR` et `GLB`, pas de bouton Dossier pour un seul fichier (§ 3.9)
- **zones radio** `cast` : flux Icecast / SHOUTcast à portée en promenade, volume par distance, cône par défaut (§ 5.19), ligne « Radio » du bloc État et cases Sons / Radio des zones sans présence (§ 7.66), titre du morceau lu dans le flux par le serveur (`--radios`, § 10.25)
- serveur : plus de `KeyError` à deux déconnexions simultanées (§ 10.25)
- promeneur muet sans position depuis `--idle-walk` minutes, ni compté ni montré (§ 10.26)

**Ajouts de la 1.11.1 et de la 1.11.2 (lots 1.11.1 à 1.11.3)**

- **bloc de chat repliable**, touche **B** (§ 7.25, § 7.1, § 7.2)
- aide : touches et titres en gras (§ 7.39)
- la page ne demande le titre de la radio que si on l'écoute (§ 5.19, § 10.25)
- **nouvelle icône du projet** (globe « Web 3D » : `favicon.ico` et icône « Réalisé avec Web_3d »)

**Ajouts de la 1.11.4 (lots 1.11.4 et 1.11.5)**

- **zones audio** `audio` : les fichiers son d'un dossier jouent en boucle à portée en promenade, ordre alphabétique (§ 5.20)
- `playlist.json` faite par `glb2html.py --audio-list` ou par le bouton du viewer (§ 5.20, § 6)
- case « Musique des zones » exclusive avec « Radio des zones » et ligne « Musique » du bloc État (§ 7.66)
- tutoriels `PROCEDURES_SIMPLES.md` § 14 (radio) et § 15 (playlist)

**Ajouts de la 1.11.6 à la 1.11.12 (lots 1.11.6 à 1.11.12)**

- message des reflets « brillants ou métalliques » (§ 7.65)
- icône des onglets sans l'anneau jaune (§ 6.9)
- tutoriels `PROCEDURES_SIMPLES.md` § 14 à § 16 (radio, playlist, mettre à jour les zones d'une région en ligne)
- zones audio : formats, https, `tracks` (§ 5.20)
- carte des mondes : la grille suit la largeur de la page (§ 9)
- **jamais deux terrains superposés** : `oar2glb.py` 1.11.11 et `glb2tiles.py` 1.11.12 (§ 3.3)

**Ajouts de la 1.11.13 à la 1.11.23 (lots 1.11.13 à 1.11.23)**

- **radio à plusieurs flux** (clés `urls` et `labels`, devenues `streams` en 1.11.26), liste des flux et erreur mémorisée flux par flux (§ 5.19)
- case pour couper la radio ou la musique sur la ligne du bloc État (§ 7.66)
- boutons **⏮** et **⏭** et compteur n/N pour la playlist (§ 5.20)
- ligne qui donne la distance à la source, reste affichée hors de portée jusqu'à 2 fois la portée, distance qui clignote (§ 5.19, § 5.20)
- info-bulle sur les lignes Radio et Musique (§ 7.66)

**Ajouts de la 1.11.24 à la 1.11.29 (lots 1.11.24 à 1.11.29)**

- **pavé de flèches déplaçable** (§ 7.33)
- **fenêtre Son** (radio et musique, flèche ▲, clic sur le cône, titre avec le type de la zone, dans la disposition) (§ 7.66)
- **`streams`** : flux de la radio en paires `[label, url]` (§ 5.19, `REFERENCE_JSON.md`)

**Ajouts de la 1.11.30 à la 1.11.35 (lots 1.11.30 à 1.11.35)**

- curseur de volume de la fenêtre Son à la couleur des autres curseurs (§ 7.66)
- `CREATEURS.md` : flux radio et liste `--radios`
- vue d'ensemble à jour (fenêtre Son, `streams`, volume)
- documents et mécanique de livraison (`REPRISE.md` § 8)

**Ajouts de la 1.12.3 à la 1.12.15 (lots 1.12.3 à 1.12.15)**

- **zones lien en fenêtre flottante** (`frame`, YouTube et listes, ouverte à gauche, ↗ qui ferme) (§ 5.7.1)
- **zones `video`** : écran sur un mur, portée depuis le visiteur, son, clic pause / lecture, listes de vidéos et `--video-list`, barre de pistes escamotable (§ 5.21)
- **radio et musique en vue d'ensemble**, portée depuis la caméra (§ 5.21)
- documents des lots 1.12.3 à 1.12.14 (`REFERENCE_JSON`, manuel, `PROCEDURES_SIMPLES.md` § 17, historiques)

**Ajouts de la 1.12.16 à la 1.12.35 (lots 1.12.16 à 1.12.35)**

- saisie du chat restée ouverte sans le focus : **B**, **Entrée** et **Échap** agissent de nouveau (1.12.20, § 7.25)
- **une seule source sonore à la fois** (radio, musique, son des écrans vidéo, fenêtre flottante YouTube), ligne Vidéo et **bouton muet** de la fenêtre Son, touche **N** (1.12.21 à 1.12.25, § 5.22, § 7.66) ; la source la plus proche en mètres parle (1.12.25) ; la fenêtre YouTube ne garde plus le clavier (1.12.24)
- **pochette (`poster`) et lien (`link`)** des zones radio et musique, montrés dans la fenêtre Son (1.12.26, § 5.19, § 5.20, `REFERENCE_JSON.md`)
- `oar2glb.py` : noms de convoar à barre oblique inverse finale réparés, OAR abîmé signalé sans trace (1.12.27, CONVERTIR_OARS.md)
- **propositions d'effets** : icône clignotante à la place de la bulle, choix dans Réglages (1.12.28, § 7.45)
- **messages privés** entre promeneurs : serveur (message `dm`, `--no-dm`, 1.12.29, § 10.27), page (fenêtres flottantes, Ignorer, Enregistrer, `/mp`, `/ignore`, 1.12.30, § 7.25), clic sur l'avatar avec confirmation (1.12.31)
- **tableau image qui ouvre son lien dans la fenêtre flottante** (`frame: true` et `trigger` sur une zone `image` avec `link`, 1.12.34, § 5.7.1, § 5.11)
- **format unifié des zones** : ce qu'on voit (`image`, `video`, `mesh`) et ce qui se passe (`link`, `portal`, `ha`, `radio`, `music`, `arrival`), messages pour les clés ignorées et les zones refusées, `glb2html.py --convert-zones`, tableau accroché haut atteignable (1.12.35, § 5, `REFERENCE_JSON.md` § 11.4)
- **tableau avec portail, commande, radio ou musique** : `image` se combine avec `portal`, `ha`, `radio`, `music` ; l'image sert de pochette par défaut (1.12.36, § 5.11, `REFERENCE_JSON.md` § 11.4)
- documents : exemples JSON, listes plus lisibles, README, vue d'ensemble, index, guide, procédures ; historiques remis dans l'ordre (1.12.16 à 1.12.19 et 1.12.32) ; contrôle de tous les documents contre le code (1.12.33 : fenêtre Son dans le fichier de disposition, clés mémorisées dans le navigateur, § 7.66)

**Ajouts de la 1.12.38 à la 1.12.43 (lots 1.12.38 à 1.12.43)**

- **clé `pos`** : `[x, y, z]` pour la position d'une zone, et format « [x, y, z] » de « Copier ma position » (1.12.38, `REFERENCE_JSON.md` § 11.4)
- **zone `model`** : un fichier `.glb` posé à part, avec `scale`, `pitch`, `roll`, `solid`, chargement à la demande `--model-lazy` (1.12.39, § 5.23)
- **clic sur le modèle d'une radio ou d'une musique** (1.12.40, § 5.23)
- **cône à `false` par défaut dans le format unifié** (1.12.41, § 7.17)
- **actions sur les écrans vidéo** : lien (titre dans la barre), portail et commande à l'approche, clé `actionRadius` (1.12.42, § 5.21)
- **tests vidéo** : ffmpeg trouvé dans le PATH ou dans `tests/ffmpeg.chemin.txt` (1.12.43, `DEVELOPPEMENT.md`)
- documents des lots 1.12.39 à 1.12.43 (`REFERENCE_JSON.md`, manuel, procédures, historiques, exemples)

**Ajouts de la 1.13.2 à la 1.13.4 (lots 1.13.2 à 1.13.4)**

- **bulle d'une radio** : le nom du flux (celui qui joue, sinon le flux retenu ou le premier ; sans nom, l'adresse) à la place de l'adresse et de « … +N » (1.13.2, § 7.13)
- **flux choisi retenu par zone** : retrouvé au retour dans la zone, après un rechargement et à la visite suivante, clé `glb2html_radio_` du navigateur (1.13.3, § 5.19, § 7.66)
- documents des lots 1.13.2 et 1.13.3 (manuel § 5.19, § 7.13 et § 7.66, historiques)

**Ajouts de la 1.13.5 (lots 1.13.5 et 1.13.6)**

- **nom de zone selon la langue** : clé `labels` `{fr, en}` (ou le même objet dans `label`), la page prend le nom de sa langue, sinon `label`, sinon l'id (1.13.5, § 7.13, `REFERENCE_JSON.md` § 11.4)
- **titre d'un lien dans la bulle** : clé `linkTitle`, remplie à la génération par `glb2html.py --link-titles` (le navigateur du visiteur ne contacte jamais YouTube) ; sans titre, `youtube.com` pour un lien YouTube (1.13.5, § 7.13)
- documents du lot 1.13.5 (`REFERENCE_JSON.md` § 11.4, manuel § 5 (format des zones), § 7.13, historiques)

**Ajouts de la 1.13.7 (lots 1.13.7 et 1.13.8)**

- **première image des écrans vidéo** : un écran vu (à moins de 150 m) montre sa première image, en pause, aux bonnes proportions, au lieu d'un pavé sombre (1.13.7, § 5.21)
- **clic hors de portée** : lance un écran vidéo, sans son ; un second clic l'arrête (1.13.7, § 5.21)
- documents du lot 1.13.7 (manuel § 5.21, `REFERENCE_JSON.md` § 11.4, historiques)

**Ajouts de la 1.13.11 (lot 1.13.11)**

- **éditeur du viewer** : champs « Nom affiché en français » et « Nom affiché en anglais » (`labels`) et « Titre du lien » (`linkTitle`) dans la fiche d'une zone (1.13.11, § 5)

**Ajouts de la 1.13.23 et de la 1.13.24 (lots 1.13.23 et 1.13.24)**

- **aide (H)** : groupe « Voix » (bouton Voix, touche X, micro coupé) quand la voix est disponible (1.13.23, § 7.67)
- **modération depuis la page** : fenêtre « Modération » (éjecter, bannir, débannir avec la clé du salon, bouton affiché avec `#mod` ou une clé mémorisée, § 7.68) ; serveur : message `mod`, `--no-mod`, bannissements par salon (`room`), § 10.30 (1.13.24)

**Ajouts de la 1.13.14 à la 1.13.16 (lots 1.13.14 à 1.13.16)**

- **voix entre visiteurs** (WebRTC de navigateur à navigateur) : serveur (`--no-voice`, `--ice`, messages `rtc` et `speaker`, 1.13.14, § 10.28), page (bouton et fenêtre « Voix », son spatial à 30 m, touche X, mode orateur par la clé du salon, 1.13.15, § 7.67) ; muet du public en mode orateur (1.13.19, § 7.67 et § 10.28) ; micros coupés pendant un DJ en direct (1.13.21, § 7.67 et § 10.29) et commandes de console `orateurs`, `orateur`, `muet` (§ 10.28) ; correctif 1.13.18 : dans chaque paire de visiteurs, les deux s'entendent ; l'adresse IP est vue des visiteurs reliés (§ 7.67)

**Ajouts de la 1.13.13 (lot 1.13.13)**

- **glb2html.py** : `NOM.zones.json` et `NOM.config.json` écrasés → l'ancien reste en `.bak` ; `--zones` désignant le fichier de zones de la région lui-même : lu pour vérification, jamais réécrit (§ 6.1)

**Ajouts de la 1.13.12 (lot 1.13.12)**

- **viewer** : le modèle d'une zone `model` se lit dans le dossier de la région choisi par le bouton de la fiche, comme les images ; plus besoin de copier le `.glb` à côté de `glb-viewer.html` (1.13.12, § 5.23)

Tout ce qui suit est dans la **1.1.0** (publiée le 31/10/2026). Le détail, lot par lot, est dans `CHANGELOG.fr.md`.

### 13.1 Numérotation des versions

À partir de la **1.0.0** (la v52 est devenue la 1.0.0), les versions suivent le schéma `X.Y.Z` (majeur.mineur.correctif). Une publication qui ajoute une fonction donne `1.1.0`, `1.2.0`... ; une publication de correctifs seuls donne `1.0.1` ; un changement qui casse l'existant (renommage sans alias, format de fichier incompatible) donne `2.0.0`. Le fichier `VERSION` s'écrit `1.1.0 (31/10/2026)` et l'étiquette Git `v1.1.0`. Une publication est **décidée par l'auteur**. Entre deux publications, `VERSION` prend un numéro de correctif à chaque lot livré (`1.0.1`, `1.0.2`...) : c'est le compteur de lots, décrit sous « Non publié » dans `CHANGELOG.fr.md` ; à la publication, le numéro mineur monte si des fonctions ont été ajoutées (la 1.0.4 est devenue la 1.1.0). Chaque fichier fabriqué porte en plus **son propre numéro** (§ 13.2). Les étiquettes `v14` à `v52` restent dans l'historique ; `tests/vNN.py` et `patch_vNNx.py` gardent leurs noms.

### 13.2 Versions : un numéro par fichier, marque, commande `version`

- **`VERSION`** est le **compteur de lots** : un numéro de correctif par patch livré (`1.0.1` à `1.0.4`), puis `1.1.0` à la publication (§ 13.1).
- **Chaque fichier fabriqué** qui porte un numéro (`glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py`) affiche **son propre numéro**, qui ne change que lorsque le contenu de CE fichier change. `build.py` fabrique tout avec un numéro neutre, compare l'empreinte de chaque fichier à celle de `VERSIONS.json` (fichier du dépôt : dernière empreinte et numéro du dernier lot qui a modifié le fichier) et ne donne le numéro du lot qu'aux fichiers modifiés. `python build.py` affiche le numéro de chaque fichier et marque ceux qui ont changé dans le lot ; il met `VERSIONS.json` à jour (jamais à la main ; à commiter avec le lot ; non modifié avec `--out`).
- **Où le voir** : ligne `[OK]` du générateur, panneau d'aide de la page, titre du viewer, « Copier le diagnostic ». Le numéro affiché est celui du fichier qui a fabriqué la page : page exportée = `glb2html.py`, coquille = `index.html`, viewer = `glb-viewer.html`.
- **À la 1.1.0**, aucun fichier fabriqué n'a changé depuis la 1.0.4 : `glb2html.py` et `glb-viewer.html` affichent `1.0.4`, `index.html` `1.0.3`, `carte.html`, `presence_server.py`, `oar2glb.py` et `glb2tiles.py` `1.0.1`. Le numéro de la publication (`1.1.0`) est celui du fichier `VERSION` et de l'étiquette Git.
- **Marque** : `build.py` liste à la fin de chaque build, pour chaque fichier de `dist\`, les 8 premiers caractères de son SHA-256. `presence_server.py`, `oar2glb.py` et `glb2tiles.py` l'affichent (« VERSION, empreinte XXXXXXXX ») avec `--version`, sur la ligne de démarrage et en première ligne du journal ; le serveur la donne aussi par la commande de console `version` (§ 10.12). Elle change si et seulement si le fichier change (`tests/marque.py`) ; elle ne se compare qu'entre builds du même système (fins de ligne CRLF sous Windows). Elle remplace le fichier `REVISION` du 30/10/2026, supprimé.

### 13.3 Documents ajoutés ou revus depuis la 1.0.0

- `docs/fr/CREATEURS.md` et `docs/en/CREATORS.md` : note à remettre à un créateur accueilli sur un serveur de présence (§ 10.13).
- `PROCEDURES.md` : § 9.1, point 8 (écran noir de la console de la VM) ; § 5.5 (ajouter ou remplacer une image) ; § 5.9 (WebGL, images) ; `web3d-presence.service` écrit avec `UTILISATEUR`.
- `docs/samples/` : la zone `painting-1` (type `image`) dans `region.zones.sample.json`.
- `README.md` et `README.fr.md` : refonte (présentation, glossaire, fonctions, deux sortes de page, paquets, schémas SVG de `docs/images/`) ; `DEVELOPPEMENT.md` § 6 (images du README) ; `diag_carte.py` : § 9.22, `PROCEDURES.md` § 7, `PROCEDURES_SIMPLES.md` § 4.
