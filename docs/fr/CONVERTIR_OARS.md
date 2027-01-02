# Convertir un dossier d'OAR en site web (`oars2site.py`)

`oars2site.py` transforme un dossier de sauvegardes de région OpenSim (`.oar`, `.tgz`) en un site web complet, une région après l'autre. Il ne fait que lancer les outils existants, dans l'ordre : `oar2glb.py`, `glb2tiles.py`, `glb2html.py` (mode coquille commune), puis la mise à jour de la carte des mondes. Il ne modifie ni les OAR ni les outils.

## 1. Ce qu'il faut

- Python 3 et Pillow (`pip install pillow`).
- Les outils `oar2glb.py`, `glb2tiles.py` et `glb2html.py` : ils sont dans `dist/`, à côté de `oars2site.py`. Sous Linux, voir `MANUEL.md` § 3.11 (convoar avec Mono).
- convoar : le dossier `convoar/` de `dist/`, **à côté de `oar2glb.py`** (ou l'option `--convoar` de `oar2glb.py`, par `--oar2glb-arg`). Si les outils sont copiés ailleurs, copier aussi ce dossier. Depuis la 1.15.82, `oars2site.py` le vérifie avant le premier OAR (`oar2glb.py --check-convoar`) : convoar introuvable, il s'arrête sans rien convertir.
- De la place sur le disque et du temps : convertir un OAR est lourd (§ 8).

## 2. Lancer

Une seule ligne PowerShell, le premier dossier contient les OAR, le second sera le site :

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site"
```

Pour voir ce qui serait fait, sans rien écrire :

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --dry-run
```

Les OAR sont traités un par un, jamais en parallèle. Un OAR déjà converti (son `NOM.config.json` est plus récent que l'OAR) est sauté ; un OAR qui échoue est noté dans son journal, ne laisse pas de dossier à moitié fait si la région est nouvelle, et le suivant continue. Le code de sortie est 1 si au moins un OAR a échoué.

## 3. Ce qui est produit

Dans le dossier du site :

- `index.html`, `lib/`, `default.json` et `regions.json` à la racine : la coquille commune, créée une fois puis tenue à jour ; `regions.json` alimente la carte des mondes ;
- `carte.html` à la racine : la page de la carte des mondes, copiée au début si elle n'existe pas (une carte déjà là n'est jamais écrasée) ;
- la mer de chaque région vient du niveau d'eau de l'OAR (clé `seaM` de `NOM.config.json`, manuel § 3.13) ; un OAR sans `WaterHeight` garde 20 m, avec un avertissement dans le journal ;
- un dossier par région, `NOM/`, avec `NOM.config.json`, `NOM.zones.json` et le GLB : `NOM.glb`, ou `NOM.tiles.json`, `NOM.tiles/` et `NOM.overview.glb` quand `glb2tiles.py` décide qu'il faut des tuiles (régions lourdes) ; et, si l'OAR a des prims qui éclairent, `NOM.lights.json` (1.15.81 ; la page les allume, `MANUEL.md` § 5.26) ;
- et, si l'OAR a des sons d'ambiance (1.15.231), des **zones musique** ajoutées à `NOM.zones.json` et leurs fichiers dans `NOM/sons/` ; ce sont des zones d'ambiance (`ambient`, 1.15.234 : jusqu'à 3 à la fois, sous la musique sans la couper). Sont convertis : les sons en boucle inscrits dans un objet (feux, fontaines, vagues), les scripts qui lancent un son en boucle au démarrage, les lecteurs d'ambiance sur minuterie sans toucher ni déplacement (au hasard, silence estimé d'après la minuterie), et les boîtes de Grey (une zone de jour, une de nuit ; ce sont les seules boîtes retirées du GLB). Portée : celle de l'objet, plafonnée à 30 m (0 devient 20 m). Les sons au toucher, portes, véhicules et poses ne sont pas convertis : le journal les compte par nom de script. Les zones gardent un identifiant stable (`son-X-Y-Z`) : une reconversion n'ajoute que celles qui manquent et ne change jamais une zone déjà là (une copie `NOM.zones.json.bak` est gardée). Une zone retirée à la main revient à la reconversion suivante. `--oar2glb-arg=--no-sounds` désactive le tout. Une région déjà convertie reçoit ses sons avec `--force --html-arg=--update` ;
- et, si l'OAR a des systèmes de particules (1.15.240), `NOM.particles.json` et le dossier `NOM.particles/` (leurs textures) ; la page les affiche depuis la 1.15.243 (`MANUEL.md` § 3.4). Comme `NOM.lights.json`, ils sont remplacés à chaque conversion et retirés si l'OAR n'en a plus ;
- et, si l'OAR a des portes ou des tiroirs à script (1.15.272), `NOM.doors.json` : la page les ouvre (`MANUEL.md` § 5.28). Remplacé à chaque conversion et retiré si l'OAR n'en a plus ;
- une région est ensuite à l'adresse `index.html?region=NOM/NOM`, servie par n'importe quel serveur web statique.

Le nom de la région vient du nom du fichier, réduit aux lettres, chiffres, `_` et `-` : `Plage Sud.oar` donne `Plage_Sud`. Deux OAR qui donnent le même nom arrêtent l'outil avant tout travail.

Le nom montré dans la carte des mondes et dans l'onglet (1.15.230) est celui de l'OAR, sans son extension et avec les `_` lus comme des espaces : `Anawigi's Garden.oar` donne le dossier `Anawigi_s_Garden` et le nom « Anawigi's Garden », `Green_Valley.oar` le nom « Green Valley ». Il est écrit comme titre (`title`) dans la config d'une région neuve ; une mise à jour (`--html-arg=--update`) garde le titre de la config. Pour un `regions.json` fait avant la 1.15.230 : `python .\noms_regions.py "DOSSIER Sites" "DOSSIER OARs"` (avec `--dry-run` : montre sans écrire) remet le nom de l'OAR dans chaque fiche qui porte encore le nom du dossier ; un nom choisi à la main reste tel quel, une copie `regions.json.bak-AAAAMMJJ-HHMMSS` est gardée.

## 4. Les options principales

| Option                        | Effet                                                                                   |
| ----------------------------- | --------------------------------------------------------------------------------------- |
| `--only`                      | expression régulière : seulement les OAR dont le nom correspond                         |
| `--tex-size`                  | réduit les textures ordinaires à N pixels de côté au plus (§ 5)                         |
| `--tex-quality`               | compresse les textures ordinaires en JPEG de qualité Q (§ 5)                            |
| `--pbr-size`                  | côté maximal des textures PBR (défaut 512)                                              |
| `--split`                     | `auto` (défaut : une région déjà en un seul GLB dans le site le reste, 1.16.2 ; sinon `glb2tiles.py` décide : tuiles au-delà de 350 Mo avant compression ou de 20 millions de triangles), `never` (un seul GLB) ou `always` (des tuiles) |
| `--thumbs`                    | dossier de vignettes `NOM.jpg`, `NOM.png` ou `NOM.webp` pour la carte des mondes        |
| `--no-compress`               | ne compresse ni les tuiles ni le GLB de la région ; par défaut ils le sont (1.15.281, 1.15.285 ; gltfpack, ou Node par `npx` ; § 11) |
| `--force`                     | refait les régions déjà converties (écrase leur config et leurs zones)                  |
| `--doors-only` | refait seulement `NOM.doors.json` des régions déjà dans le site, sans convoar ; ni GLB ni config touchés (1.15.273, § 11) |
| `--lights-only` | refait seulement `NOM.lights.json` des régions déjà dans le site, lampes au clic comprises, sans convoar ; ni GLB ni config touchés (1.16.16) |
| `--teleports-only` | refait seulement `NOM.teleports.json` des régions déjà dans le site (panneaux de téléportation), sans convoar ; ni GLB ni config touchés (1.16.25) |
| `--vehicles-only` | refait seulement `NOM.vehicles.json` des régions déjà dans le site (véhicules), sans convoar ; ni GLB ni config touchés (1.16.30) |
| `--slides-only` | refait seulement `NOM.slides.json` et `NOM.slides/` des régions déjà dans le site (objets qui changent d'image), sans convoar ; ni GLB ni config touchés (1.16.36) |
| `--effects-only` | refait seulement `NOM.effects.json` et `NOM.effects/` des régions déjà dans le site (feux, fumées, fontaines au clic), sans convoar ; ni GLB ni config touchés (1.16.41) |
| `--sounds-only` | relit seulement les sons d'ambiance des régions déjà dans le site et ajoute à `NOM.zones.json` ceux qui n'y sont pas, sans convoar ; rien n'est retiré ni remplacé, l'ancien fichier est gardé en `.bak` ; un son retiré à la main du fichier revient (1.17.40) |
| `--missing-objects` | refait les régions qui ont perdu des objets en altitude ou autour de la région (1.16.15, § 11) |
| `--reuse-glb`                 | utilise un `NOM.glb` déjà présent à côté de l'OAR au lieu de lancer `oar2glb.py`        |
| `--keep-work`                 | garde les fichiers de travail de chaque région                                          |
| `--work`                      | dossier de travail et de journaux (défaut : à côté du site)                             |
| `--timeout-min`               | arrête une étape après ce nombre de minutes                                             |
| `--vendor`                    | dossier local de three.js, pour travailler hors ligne                                   |
| `--tools`                     | dossier des trois outils (défaut : à côté du script, puis `dist`)                       |
| `--oar2glb-arg`, `--tiles-arg`, `--html-arg` | argument supplémentaire transmis à `oar2glb.py`, à `glb2tiles.py` (1.15.197 ; par exemple `--tiles-arg=--exclude --tiles-arg="Freebies 20"` écarte les boîtes de livraison) ou à `glb2html.py` (répétable) |
| `--no-export`, `--allow-export` | 1.15.200 : **`--no-export` est le défaut d'une région neuve** : `noExport: true` dans `NOM.config.json`, le bouton **Exporter** d'un objet est caché aux visiteurs (le créateur le garde ; ce n'est pas une protection, les fichiers `.glb` restent publics, `MANUEL.md` § 7.73). `--allow-export` laisse le bouton. Avec `--html-arg=--update` la configuration existante est gardée telle quelle, sauf si l'une des deux options est donnée |
| `--lang`                      | langue des messages : `fr`, `en` ou `auto`                                              |

Toutes les options, avec leurs valeurs par défaut : `docs/REFERENCE_OPTIONS.md`.

## 5. Régler les textures

`--tex-size` change le nombre de pixels ; `--tex-quality` règle la compression JPEG sans changer les pixels ; les deux peuvent se combiner. Le GLB est plus léger et les textures moins utiles à qui l'enregistre ; la géométrie n'est pas touchée et la région est plus floue de près. Les textures transparentes restent en PNG (réduites si elles sont trop grandes, jamais recompressées) et les images des matériaux PBR ne sont pas concernées.

Pour choisir N sans deviner :

1. À la fin de chaque conversion, `oar2glb.py` affiche le nombre et le poids des textures ordinaires par tranche de plus grand côté, avant toute réduction. Il est dans le journal de la région, `NOM_work/logs/NOM.log`. Exemple (images d'essai) :

```
[textures] 3 textures ordinaires, 0.9 Mo (plus grand côté : 512 px), tailles d'origine :
    jusqu'à 256 px : 1 textures, 0.0 Mo
    257 à 512 px : 2 textures, 0.9 Mo
```

2. Pour un GLB déjà fait, `glb-stats.py NOM.glb` donne le même tableau.
3. Pour essayer des valeurs sans refaire la conversion, `oar2glb.py --tex-only NOM.glb --tex-size 1024` écrit `NOM-tex1024.glb` à côté de l'original, qui n'est jamais modifié, et affiche le poids avant et après et la durée. Copie ensuite le fichier choisi à la place du GLB de la région dans le site.

## 6. Journaux et rapport

Les fichiers de travail et les journaux sont écrits hors du dossier du site (par défaut `NOM_DU_SITE_work`, à côté de lui), pour qu'ils ne soient jamais servis par le serveur web :

- `logs/NOM.log` : tout ce que les outils ont affiché pour la région, dans la langue du script ;
- `logs/_scan-sites.log` : la mise à jour de `regions.json` ;
- `conversion_report.json` : pour chaque OAR, son état (`ok`, `skipped` ou `failed`), son adresse, son mode (`glb` ou `tiles`) et sa durée, pour que les scripts d'un site s'en servent.

Le dossier de travail d'une région est supprimé à la fin, y compris après un échec : le journal suffit à comprendre.

Deux messages du journal ne sont pas des pannes de l'outil (lot 1.12.27) :

- **« barre oblique inverse finale non doublée dans des noms (défaut de convoar) : réparée »** : convoar a écrit un nom d'objet qui finit par une barre oblique inverse sans la doubler, ce qui rendait le `.gltf` invalide (« Invalid control character ») ; `oar2glb.py` le répare tout seul, il n'y a rien à faire ;
- **« l'OAR est abîmé »** : l'archive est incomplète ou corrompue (téléchargement interrompu, disque) ; la conversion de cette région s'arrête avec ce message, sans trace. Télécharge ou exporte l'OAR de nouveau.

Cas connu, non traité : sur une région essayée, convoar s'est terminé sans écrire son fichier `.buf` (code retour 0) ; cette région échoue, la cause n'est pas établie.

Toutes les régions échouent d'emblée avec « oar2glb a échoué (code 1) » : voir le journal de la première. « convoar introuvable » veut dire que le dossier `convoar/` n'est pas à côté de `oar2glb.py` (§ 1) ; depuis la 1.15.82, `oars2site.py` s'arrête avant le premier OAR dans ce cas.

## 7. Le GLB publié peut être téléchargé

La page charge la région en téléchargeant son GLB (ou ses tuiles) et ses fichiers JSON par HTTP ordinaire. Web_3d ne les chiffre pas et ne les cache pas : toute personne qui peut ouvrir la page peut enregistrer le GLB, avec la géométrie et les textures de l'OAR, et un nom de région illisible n'y change rien, car `default.json` le donne.

Pour des OAR payants, c'est donc à toi de décider ce que tu acceptes de montrer :

- dégrader les textures (§ 5) ;
- ne montrer que des OAR gratuits ou une région d'aperçu ;
- côté serveur web, hors de Web_3d : exiger une connexion pour le dossier du site, ou refuser les requêtes qui ne viennent pas de tes propres pages (cela arrête les liens depuis d'autres sites, pas un visiteur décidé).

## 8. Limites et ce qui n'est pas essayé

- Une seule mesure de charge : un OAR de 1,45 Go a pris environ 2 min 12 s avec `--pbr-size 256`, sous Windows, et la mémoire est montée à 61 Go (cause non établie). Lance les plus gros OAR d'abord en essai, un à la fois.
- Essayé avec un faux convoar seulement : dossier d'OAR converti en site, OAR sauté, échec qui ne bloque pas les autres, tuiles puis retour à un GLB seul, vignettes, `carte.html` copiée, échec de `glb2html.py` sans dossier à moitié fait, options de textures, langues, délai dépassé.
- Non essayé : un vrai OAR avec le vrai convoar, Windows, macOS, et une grande région par le chemin des tuiles.

## 9. Reconvertir après une correction : `regions_a_refaire.py`

Quand `oar2glb.py` corrige un défaut de conversion (par exemple les prims sculptées à l'envers, 1.15.15 puis 1.15.77), les régions déjà converties gardent le défaut jusqu'à une nouvelle conversion. `tools/regions_a_refaire.py` dit lesquelles refaire ; il ne modifie rien. Il est dans `tools/` du dépôt et peut être copié à côté de `oar2glb.py` (il s'en sert pour lire l'OAR).

**Avec le seul dossier des OAR** (aucun GLB ni site n'est regardé, 1.15.79) :

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" --outils "P:\chemin\outils"
```

Une ligne par OAR : nombre de prims sculptées, dont celles à texture tournée (celles que la 1.15.15 retournait sur le mauvais axe), nombre de lumières, dont les projecteurs ; état « A RECONVERTIR » (sculpts), « lumieres a reprendre plus tard » (lumières seules), « rien » ou « ILLISIBLE ». L'outil ne sait pas si une région a déjà été reconvertie : chaque OAR concerné reste listé. Il termine par une ligne PowerShell qui lance `oar2glb.py` sur chaque OAR à reconvertir ; chaque GLB s'écrit à côté de son OAR. Avec `--lancer` (1.15.82), il la lance lui-même, OAR par OAR, et termine par un bilan.

**Avec le dossier des OAR et le dossier du site** (régions converties par `oars2site.py`) :

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" "P:\chemin\site" --outils "P:\chemin\outils"
```

Pour chaque OAR qui a des prims sculptées, il lit la marque `sculptUV` de la région dans le site : dans `NOM.tiles.json`, sinon dans `NOM.overview.glb`, sinon dans `NOM.glb` (1.15.78). Avec la marque : « ok (corrige, marque) » ; sans : « A REFAIRE ». Aucun de ces fichiers lisible : la date de `NOM.config.json` décide (option `--avant jj/mm/aaaa`, aujourd'hui par défaut). Il termine par la commande `oars2site.py ... --force --only "^(...)$"` pour les seules régions à refaire ; avec `--lancer` (1.15.82), il la lance lui-même (la ligne est longue : copiée à la main, elle peut perdre son guillemet final, et PowerShell attend alors la suite avec `>>`). **`--force` écrase la config et les zones de ces régions** : sauvegarde-les d'abord si tu les as retouchées.

**Les lumières seules : `--lumieres`** (1.15.90). Le critère devient les lumières de l'OAR, et le dossier des OAR est lu **avec ses sous-dossiers** (les dossiers `-GLTF` de convoar sont sautés) ; le site est facultatif. Pour chaque OAR qui a des lumières ou des objets fullbright sans lumière (1.15.100), il regarde `NOM.lights.json` : dans `site\NOM\` avec un site (une région pas encore dans le site : rien à faire), à côté de l'OAR sans site. Le fichier est « ok (lumieres a jour) » s'il a été écrit par `oar2glb.py` 1.15.100 ou plus récent (celui qui écrit les objets fullbright), sinon « A RESCANNER ». L'outil termine par une ligne PowerShell qui relit chaque OAR à rescanner avec `oar2glb.py --lights-only --output` : quelques secondes par OAR, **sans convoar, le GLB n'est pas touché**, la config et les zones non plus ; `--lancer` la lance lui-même.

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" "P:\chemin\site" --lumieres --outils "P:\chemin\outils" --lancer
```

Deux OAR du même nom dans deux sous-dossiers écrivent dans la même région du site : le dernier lu l'emporte. Un OAR abîmé (archive tronquée, gzip invalide) est noté « ILLISIBLE » et la liste continue (1.15.91) : il faut le retélécharger. Le fichier de lumières peut compter moins de lumières que le rapport : les objets hors de la région en sont écartés, comme du GLB.

| Option             | Effet                                                                                                                               |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| `--outils DOSSIER` | dossier de `oar2glb.py` (avec `convoar\` à côté) et de `oars2site.py`, cité dans les commandes ; par défaut `dist\` du dépôt quand l'outil est lancé depuis `tools\` ; un script absent : pas de commande, le rapport le dit (1.15.80) |
| `--avant JJ/MM/AAAA` | avec le site : date limite du critère de date                                                                                     |
| `--lumieres`       | les lumières seules : sous-dossiers compris, site facultatif ; relit les fichiers de lumières périmés avec `oar2glb.py --lights-only` (1.15.90) |
| `--lancer`         | après le rapport, lance la commande : `oars2site.py` avec le site, `oar2glb.py` OAR par OAR sans site (1.15.82)                     |

Pas de commande non plus (1.15.82) si `oar2glb.py` du dossier des outils est plus ancien que 1.15.82, ou s'il ne trouve pas convoar : le rapport dit pourquoi.

Ce que le rapport ne voit pas : une région convertie sans `oars2site.py` et rangée ailleurs que dans le dossier du site.

## 10. Renommer une région ou un groupe de régions : `renommer_region.py`

`tools\renommer_region.py` (1.15.201) renomme un dossier d'un arbre Sites et tout ce qui en dépend. Sans argument, il ouvre une fenêtre : tu parcours jusqu'au dossier d'une région (ou d'un groupe de régions), tu donnes le nouveau nom, **Aperçu** liste tout ce qui changera et ne touche à rien, **Renommer** applique.

Ce qui est renommé :
- le dossier, et dedans les fichiers `NOM.*` (`NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `NOM.lights.json`, `NOM.jpg`, `NOM.tiles.json`, `NOM.overview.glb`, le dossier `NOM.tiles`, leurs `.bak`) ;
- dans `NOM.tiles.json` : `source`, `file` des tuiles et de la vue d'ensemble ; dans `NOM.config.json` : la clé `tiles` et la carte (`map`) ;
- dans tout l'arbre : les adresses `index.html?region=ANCIEN/ANCIEN` (portails des `NOM.zones.json` des autres régions, `regions.json`, `default.json`, cartes), en gardant la forme écrite (`%20` ou espace) ;
- dans `regions.json` : `url`, vignette (`thumb`) et, si la case est cochée, `name` ; la case « mettre à jour la fiche de la région dans regions.json » (`--no-regions-json` pour la décocher) laisse ce fichier entièrement intact.

Ce qui ne bouge pas par défaut : le **salon** (`room`, `id`). Sa clé de créateur est rangée sur le serveur de présence sous ce nom, et les visites sous `glb2html_visits_SALON` dans le navigateur : le renommer fait perdre le statut de créateur. La case « Renommer aussi le salon » le fait quand même.

Chaque JSON modifié garde son ancienne version en `.bak` à côté, avec sa mise en forme (indentation, fin de ligne). Si un renommage échoue en route (dossier tenu ouvert par un autre programme), tout est remis comme avant. Les adresses complètes (`https://…`) sont suivies aussi et signalées dans l'aperçu : vérifie qu'elles pointent bien vers ton site.

En ligne de commande : `python renommer_region.py DOSSIER NOUVEAU_NOM` montre l'aperçu ; `--apply` applique ; `--rename-room` renomme aussi le salon ; `--keep-name` garde `name` ; `--root DOSSIER` donne la racine de l'arbre si elle n'est pas reconnue (le parent qui a `index.html` et `default.json`, `regions.json` ou `lib\`).

Depuis 1.15.212, la fenêtre, les messages et l'aide existent en français et en anglais : `--lang fr` ou `--lang en`, sinon la variable d'environnement `WEB3D_LANG`, sinon la langue du système. `python build.py` en écrit aussi une copie autonome dans `dist\renommer_region.py`.

Depuis 1.15.219, l'outil sait aussi renommer le dossier `site` d'un **paquet d'exemple** (région « à plat » : `index.html`, `default.json` avec le nom de la région et les fichiers `NOM.*` dans le même dossier, sans dossier à part pour la région). Il faut choisir ce dossier lui-même : le dossier ne change pas de nom, seuls les fichiers `NOM.*` sont renommés, et `default.json` et `regions.json` suivent (adresse `?region=NOM`). Mêmes règles que pour un arbre Sites, donc le salon (`room`, `id`) ne change que si on le demande. Les scripts de renommage des paquets (`renommer-region` et leurs équivalents) restent utilisables sans l'outil ; contrairement à eux, l'outil renomme aussi les textes « À propos » `NOM.about.*.txt`.

## 11. Mettre à jour les régions déjà converties (lots 1.15.221 à 1.15.273)

Ces lots ont changé ce que `oar2glb.py` tire de l'OAR. Une région convertie avant n'en profite qu'après une nouvelle conversion :

| Ce qui change                                                                    | Lots                 | Où                                     |
| -------------------------------------------------------------------------------- | -------------------- | -------------------------------------- |
| flammes et autres animations par vignettes : une case fixe, ou jouées par la page | 1.15.221 à 1.15.228  | GLB                                    |
| sons d'ambiance en zones musique                                                  | 1.15.231, 1.15.234   | `NOM.zones.json`, `NOM/sons/`          |
| lumières des flammes qui vacillent                                                | 1.15.235             | `NOM.lights.json`                      |
| sculpts refaits comme la visionneuse                                              | 1.15.236, 1.15.237   | GLB                                    |
| objets qui tournent                                                               | 1.15.238             | GLB                                    |
| particules                                                                        | 1.15.240             | `NOM.particles.json`, `NOM.particles/` |
| parties fantômes, textures qui défilent, tournent ou zooment                      | 1.15.241             | GLB                                    |
| prims souples : traversables, pliées par la page                                  | 1.15.259, 1.15.261   | GLB                                    |
| textes flottants (`llSetText`)                                                    | 1.15.263             | GLB                                    |
| mouvements programmés (pompes, drones, navettes) | 1.15.269 | GLB |
| lampes de nuit | 1.15.271 | `NOM.lights.json` |
| portes et tiroirs | 1.15.272, 1.15.273 | `NOM.doors.json` |
| panneaux de téléportation | 1.16.14, 1.16.25 | GLB et `NOM.teleports.json` |
| véhicules | 1.16.30 | `NOM.vehicles.json` |
| objets qui changent d'image | 1.16.36 | `NOM.slides.json` et `NOM.slides/` |
| feux, fumées, fontaines au clic | 1.16.41 | `NOM.effects.json` et `NOM.effects/` |

La ligne qui refait tout en gardant la configuration de chaque région :

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --force --html-arg=--update --oar2glb-arg=--anim-play
```

- `--force` refait les régions déjà converties ; `--html-arg=--update` garde `NOM.config.json` (titre, réglages, clés écrites à la main comme `Creator` ou `oarMaxLights`) et `NOM.zones.json`. Sans lui, la configuration et les zones sont écrasées (§ 4). Depuis la 1.15.300, les zones posées à la main (arrivées, portails, panneaux, projecteurs), la vue de départ et la mer sont **recalées** quand le nouveau modèle change le repère de la page (nombre de morceaux différent, ou passage en tuiles) ; une ligne du journal donne l'écart, les anciens fichiers restent en `.bak`.
- `--oar2glb-arg=--anim-play` fait jouer les animations de texture par la page (flammes, textures continues). Sans lui, une case fixe est posée et les textures continues ne bougent pas (`MANUEL.md` § 3.4).
- Les zones déjà dans `NOM.zones.json` ne changent pas ; seules les zones de sons qui manquent sont ajoutées (§ 3).
- `NOM.lights.json`, `NOM.doors.json`, `NOM.particles.json` et `NOM.particles/` sont réécrits à chaque conversion.
- Une seule région : `--only "^NOM$"`. Des objets à écarter (boîtes de livraison) : `--tiles-arg=--exclude --tiles-arg="NOM D'OBJET"` (§ 4).
- `regions_a_refaire.py` (§ 9) ne repère pas les régions converties avant ces lots.

**La compression seule** (1.15.281, 1.15.285) : compresser les régions déjà converties, sans les reconvertir. La première ligne montre, la seconde fait :

```powershell
python .\glb2tiles.py --compress-site "P:\chemin\site" --dry-run
```

```powershell
python .\glb2tiles.py --compress-site "P:\chemin\site"
```

- Une ligne par région (taille avant et après), puis un bilan ; une région déjà compressée ne change pas, la commande peut être arrêtée et relancée. `--only "^NOM$"` : une seule région.
- Retire aussi les tuiles `T_*.glb` d'une conversion précédente que `NOM.tiles.json` ne cite plus.
- Une région en un seul GLB est comparée à l'original avant de le remplacer ; au moindre écart, ou si le GLB a des animations, l'original reste et la région est comptée en erreur (`MANUEL.md` § 4.2).
- Un GLB retouché à la main (export de la page mis à la place de l'original) garde ses modifications ; en faire une copie avant si la version ordinaire doit resservir. C'est `--force` (reconversion de l'OAR) qui les écraserait.
- Node est nécessaire (ou `gltfpack` dans le `PATH`). Les originaux non compressés ne sont pas gardés.

**Les portes seules** (1.15.273), sans refaire les GLB :

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --doors-only
```

- Une ligne par région (`[12/266] Nom : 14 porte(s) (3 s)`), puis un bilan ; un journal par région, `logs/NOM.doors.log`, dans le dossier de travail (§ 6).
- Une région dont `NOM.doors.json` est plus récent que l'OAR est sautée, sauf avec `--force`. Un OAR qui n'a pas de région dans le site est compté, pas converti.
- **Bruit des portes** (1.16.6) : pour l'ajouter à des régions déjà converties, relancer cette commande avec `--force`.
- Les lumières (lampes de nuit, lampes au clic) se refont de même avec `--lights-only`, ou OAR par OAR : `oar2glb.py --lights-only` (`MANUEL.md` § 3.4). Les mouvements programmés demandent la conversion complète.

**Objets en altitude ou autour de la région** (1.16.15) : `oar2glb.py` les retirait au-delà de 600 m de haut ou de 10 m du bord. Pour les reprendre dans les régions déjà converties, avec la conversion complète, en gardant réglages et zones :

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --missing-objects
```

Seules les régions dont le journal (`logs/NOM.log`) montre de tels objets sont refaites. `--dry-run` les liste sans rien faire. Si la commande est interrompue, la relancer : les régions déjà refaites ne le sont pas de nouveau.

## 12. Tous les scripts des OAR, repris ou non : `scripts_oar.py`

Cet outil (1.16.13, dans `tools/`) lit les OAR, sans convoar et sans rien modifier. Il liste **tous** les scripts, région par région, avec la place de l'objet et ce que la page en fait :

```powershell
python .\tools\scripts_oar.py "P:\chemin\OAR" --site "P:\chemin\site" --sortie "P:\chemin\scripts_oar.html"
```

- Quatre états : **Repris**, **En partie**, **Non repris**, **Sans objet** (rien à voir ni à entendre : réglages, messages entre scripts). Ils valent pour une région convertie avec la version de l'outil.
- Deux fichiers : une page à ouvrir dans le navigateur (bilan, filtres par région, effet et état, recherche) et le même tableau en CSV. Pour ce qui n'est pas repris, la page dit ce qu'on peut poser à la place, avec les destinations, adresses, images ou animations trouvées.
- `--site` : chaque place devient un lien qui ouvre la région devant l'objet, si elle est dans ce dossier. Le site doit être servi (`python -m http.server 8000` dans son dossier) ; `--adresse`, ou la case de la page, pour une autre adresse.
- `--region MOT` : seulement les OAR dont le nom contient ce mot. Les sous-dossiers sont lus. `--max` : hauteur au-delà de laquelle la conversion retire les objets (10 000 m).
- **Les fois suivantes** (1.16.15) : `python .\tools\scripts_oar.py` suffit, l'outil reprend les dossiers et l'adresse (gardés dans `.scripts_oar.json`, dans le dossier personnel) et ne lit que les OAR nouveaux ou changés. Après une mise à jour de l'outil, il les relit tous ; `--relire` le force.
- `--textes MOT` (relit tous les OAR) : écrit aussi, dans un `.txt`, le texte des scripts dont l'effet contient ce mot (`--textes "lampes"`), les plus répandus d'abord.
- Les scripts sont lus, pas exécutés (sauf ceux des portes) : un script qui contient une fonction sans s'en servir est cité quand même. La musique et le média des **parcelles** y sont aussi.
