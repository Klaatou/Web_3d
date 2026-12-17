# Journal des versions

Les dates sont au format jj/mm/aaaa.

Version anglaise : [`CHANGELOG.md`](CHANGELOG.md).

## Non publié

### 17/12/2026 : 1.15.240 - particules des OAR : conversion (NOM.particles.json)
- Diagnostic des 262 OAR de Klaatou (`diag_particules.py`, hors dépôt) : 4 579 systèmes dans 167 OAR, aucun illisible (4 537 à l'ancien format de 86 octets) ; motifs cône 2 148, explosion 2 021, angle 369, chute 32 ; 3 072 sans texture, 1 460 avec une texture de l'OAR, 47 avec une texture absente ; jusqu'à 25 000 particules vivantes par source (fontaines, pluie).
- `oar2glb` : `particules_decoder` décode le bloc `<ParticleSystem>` comme la visionneuse Second Life (`indra/llmessage/llpartdata.cpp` : `unpackBlock`, `unpack`, `unpackSystem`, `unpackLegacy` ; `lldatapacker.cpp` : `unpackFixed`) : ancien et nouveau format, éclat, mélange, crc 0 = nul, bloc inconnu = illisible ; `parse_object` garde `ps`. `particules_json` : une fiche par source (position et rotation monde en glTF, motif, salves, vitesses, angles, âges, rotation du système et accélération en glTF, couleurs de 0 à 1, tailles, drapeaux nommés, éclat, mélange, cible quand c'est un autre objet) ; objets hors région ignorés. `particules_ecrire` : `X.particles.json` et le dossier `X.particles/` (textures de l'OAR en PNG, `PS_TEX_MAX` = 256 px, transparence gardée ; absente ou illisible : `null`), anciens retirés. Options `--particles-only` (sans convoar, se combine avec `--lights-only`) et `--no-particles`. Messages `py.oar2glb.ps_*`, `erreur_particles_only_seul`, `erreur_ps_lights_output`, aides (cinq langues).
- `oars2site` : `NOM.particles.json` et `NOM.particles/` suivent la région dans le site (aussi avec `--reuse-glb`) et sont retirés si la région n'en a plus.
- La page ne les affiche pas encore (lot suivant).
- Documents : `REFERENCE_JSON` § 11.14 (nouveau) et tableau des fichiers, manuel § 3.4 (FR et EN) ; `REFERENCE_OPTIONS.md` refait par le build.
- Tests : `tests/particules_oar.py` (nouveau), `tests/oars2site.py` (particules dans le site, retirées à la reconversion). Tournés aussi : `oar2glb`, `rotation_oar`, `lumieres_oar`, `sons_oar`, `sculpt_visionneuse`, `anim_frames`, `pbr_oar`, `regions_a_refaire`, `i18n`, `textes_outils`, `python_recent`, `doc_options`. Non testé ici : convoar (faux convoar des tests), vrais OAR, Windows.

### 17/12/2026 : 1.15.239 - cases « Animations OpenSim » dans Réglages
- Demande de Klaatou : pouvoir couper chacune des animations reprises des OAR, qui alourdissent le rendu.
- Page (`src/template.html`) : groupe « Animations OpenSim » de Réglages, sous « Rendu léger » : cases « Textures animées (flammes, eau…) » (`optOarTex`), « Objets qui tournent » (`optOarSpin`), « Flammes qui vacillent » (`optOarFlicker`) ; une case n'est montrée que si la région en a l'usage (`oarFxSync`, à chaque ouverture de Réglages), le groupe est caché sinon. État dans `LIGHT` (clés `animTex`, `spin`, `flicker` : `true` en normal, `false` dans le préréglage léger) : retenu pour tout le site dans `glb2html_light`, décoché par le rendu léger, recoché en le décochant. Bulle du rendu léger du cartouche Qualité (FR, EN) : « animations OpenSim arrêtées ».
- `src/core.js` : réglages `oarAnimTex`, `oarSpin`, `oarFlicker` (absent = actif) : `texAnimTick`, `spinTick` et `oarFlickerTick` ne font plus rien quand ils sont à `false` ; en les coupant, `texAnimReset` (vignette de repos), `spinReset` (pose du fichier, gardée par `spinBind`) et `oarFlickReset` (intensité, teinte et éclat de base). `oarFxCount` (nombre de textures animées, d'objets qui tournent, de flammes).
- Messages `page.opt.oarfx`, `page.opt.oarfx.tex`, `page.opt.oarfx.spin`, `page.opt.oarfx.flicker` (cinq langues).
- Documents : manuel § 7.45 (FR et EN).
- Test : `tests/animations_oar_cases.py` (nouveau). Tournés aussi : `rotation_oar`, `anim_texture_page`, `lumieres_flammes`, `lumieres_page`, `zone_light`, `v42`, `fusion`, `reflets_metal`, `i18n`, `smoke`. Non testé ici : Windows, Edge, vraie carte graphique, région en tuiles.

### 17/12/2026 : 1.15.238 - objets qui tournent (llTargetOmega)
- Diagnostic des 262 OAR de Klaatou (`diag_rotation.py`, hors dépôt) : 3 226 parties avec `AngularVelocity` ; là où le script se lit, la valeur est la même (à 2 % près) ; les 21 désaccords venaient de la lecture des scripts (vitesse écrite `TWO_PI`, variables), pas du XML. `AngularVelocity` est la valeur calculée qu'OpenSim envoie à la visionneuse (axe déjà tourné par `llGetRot`) ; les « script seul » (XML à zéro) ne tournent pas au chargement.
- `oar2glb` : `rotation_partie` (lue par `parse_object`, clé `spin`) : vitesse angulaire de la partie ; écartée si la partie est physique (drapeau `Physics`) ou en mouvement (`Velocity` au-delà de `SPIN_VMAX` = 0,01 m/s), ignorée sous `SPIN_MIN` = 0,00316 rad/s (seuil de la visionneuse). `rotations_ecrire` : `extras.spin` = [x, y, z] (rad/s) sur le nœud de la partie, axe ramené du repère d'OpenSim (région pour une racine, racine pour une partie liée) au repère monde glTF puis au repère du nœud parent ; marque `asset.extras.spin` (nombre de nœuds). Option `--no-spin`. Message `py.oar2glb.rot_ecrites` (cinq langues), aide `py.oar2glb.help.no_spin` (FR, EN).
- Page (`src/core.js`) : `spinBind` (modèle et tuiles), `spinTick` : q ← dQ · q comme la visionneuse (`indra/newview/llviewerobject.cpp`, `applyAngularVelocity` : `setRotation(getRotation() * dQ)`), angle = vitesse × horloge de la page (deux copies d'un nœud dans deux tuiles restent en phase) ; seulement dans le champ et à moins de `SPIN_DIST` = 150 m ; rien sous `prefers-reduced-motion`. Les objets qui tournent n'entrent pas dans la fusion (`mergeBuild`) ; la grille de collision garde la pose lue. `spinInfo` (tests). Les rotations par à-coups (`llSetRot`, `llSetLocalRot`, `llRotLookAt`, `llLookAt` : 3 056 parties) ne sont pas converties.
- Documents : manuel § 3.4 (FR et EN).
- Test : `tests/rotation_oar.py` (nouveau). Tournés aussi : `oar2glb`, `anim_frames`, `sculpt_visionneuse`, `sculpt_v`, `lumieres_oar`, `lumieres_flammes`, `lumieres_page`, `lumieres_tuiles`, `sons_oar`, `pbr_oar`, `oars2site`, `fusion`, `anim_texture_page`, `prendre_objet`, `glb2tiles`, `hors_region_enfants`, `mesh_vide`, `marque`, `regions_a_refaire`, `i18n`, `textes_outils`, `python_recent`, `smoke`. `extras.spin` vérifié dans une tuile de `glb2tiles`. Non testé ici : convoar (ne tourne pas dans le bac à sable), vrai OAR, page en tuiles, Windows, Edge, vraie carte graphique.

### 17/12/2026 : 1.15.237 - sculpts refaits comme la visionneuse (forme et texture)
- Constat de Klaatou : après la 1.15.236, les palmiers de Garden Center restaient coupés en tranches. Mesuré : leur carte fait 512 × 8 ; la visionneuse en tire 5 × 257 sommets, convoar 6 × 257 avec d'autres lignes : chaque palme couvrait 0,8 image au lieu d'une. La forme elle-même diffère : pas rattrapable par les seules coordonnées de texture.
- `oar2glb` : `sculpt_resolution` et `sculpt_refaire` reprennent le code de la visionneuse Second Life (`indra/llmath/llvolume.cpp` : `sculpt_calc_mesh_resolution`, `sculptGenerateMapVertices`, `LLVolumeFace::createSide` ; `indra/llimagej2coj` : image décodée de bas en haut) : grille, coutures (sphère, tore, plan, cylindre), invert / mirror, coordonnées de texture, sens des triangles ; normales recalculées (somme des faces, coutures moyennées). `flip_sculpt_v` remplace la forme de convoar quand la carte se lit (toute taille jusqu'à 1024 pixels) et que la forme refaite tient dans la même boîte (2 % près) ; sinon message `py.oar2glb.sculpt_forme_0` et forme de convoar. `sculpt_rangees` (1.15.236) retiré : la refabrication le remplace. `parse_object` garde `stype` (type complet) ; `sflags` retiré. Messages `sculpt_refaits_0` et `sculpt_forme_0` (cinq langues, `sculpt_rangees_0` retiré).
- Documents : manuel § 3.4 (FR et EN).
- Tests : `tests/sculpt_visionneuse.py` (nouveau) remplace `tests/sculpt_rangees.py`. Tournés aussi : `sculpt_v`, `plantes_phase`, `oar2glb`, `anim_frames`, `regions_a_refaire`, `lumieres_oar`, `sons_oar`, `pbr_oar`, `tex_*`, `terrain`, `oars2site`, `marque`, `hors_region_enfants`, `mesh_vide`, `i18n`, `textes_outils`, `python_recent`, `convoar_dist`. Retraitement ici des GLB de Klaatou (Garden Center : 314 sculpts refaits sur 320 ; Anawigi's Garden : 72) et rendu dans Chromium : palmiers de Garden Center entiers, ceux d'Anawigi inchangés (corrects). Non testé ici : convoar (ne tourne pas dans le bac à sable), Windows.

### 17/12/2026 : 1.15.236 - sculpts : texture placée comme la visionneuse (couronnes de palmier)
- Constat de Klaatou : couronnes de palmier d'Anawigi's Garden coupées en tranches verticales. Mesuré sur l'OAR : couronne sculptée (carte 64 × 64, type plan), texture répétée 8 fois et tournée de 270° ; le centre de chaque palme tombait au quart de l'image au lieu du milieu.
- Cause : la visionneuse lit la carte du sculpt de bas en haut, convoar de haut en bas ; le retournement `1 - v` (1.15.15, 1.15.77) compensait le sens à une rangée près (rangée `r` de convoar = rangée `31 - r` de la visionneuse sur une carte aux lignes doublées, pas `32 - r`) ; × 8 répétitions = un quart d'image. Second défaut de la même famille : le centre du retournement prenait le décalage V dans le mauvais sens (convoar écrit `V = 1 - v` après la transformation, comme en 1.15.228) ; 23 sculpts sur 495 (Anawigi's Garden) et 30 sur 796 (Garden Center) décalés de plus de 5 % d'image.
- `oar2glb` : `sculpt_te`, `sculpt_brut`, `sculpt_uv` (coordonnées de sculpt retrouvées puis transformation refaite) ; `sculpt_rangees` (rangée de la visionneuse qui lit les mêmes pixels, sinon la demi-rangée) ; `sculpt_cartes` (cartes 64 × 64 lues dans l'OAR, JPEG 2000 par Pillow, une fois) ; `parse_object` garde `smap` et `sflags` ; le scan garde le chemin de l'OAR. Carte absente, illisible, d'une autre taille, ou drapeaux invert / mirror : `1 - v` comme avant. Message `py.oar2glb.sculpt_rangees_0` (cinq langues). La correction des touffes de plantes (1.15.193) reste après.
- Documents : manuel § 3.4 (prims sculptées), FR et EN.
- Tests : `tests/sculpt_rangees.py` (nouveau) ; `tests/sculpt_v.py` (décalage V 0,2 : `0,6 - v` au lieu de `1,4 - v`). Tournés aussi : `oar2glb`, `plantes_phase`, `anim_frames`, `regions_a_refaire`, `lumieres_oar`, `sons_oar`, `pbr_oar`, `tex_*`, `terrain`, `oars2site`, `marque`, `i18n`, `python_recent`. Rendu ici dans Chromium des 10 couronnes d'Anawigi's Garden avant / après (coordonnées recalculées sur le GLB de Klaatou) : palmes entières. Non testé ici : convoar (ne tourne pas dans le bac à sable), Windows, Garden Center reconverti.

### 17/12/2026 : 1.15.235 - lumières des flammes qui vacillent
- `oar2glb` (`lumieres_json`) : clé facultative `flicker` sur une lumière dont l'objet lié a une partie animée par vignettes (animation de texture « frames ») à `FLAMME_DIST` = 1,5 m au plus (la même partie ou une voisine) ; un défilement, une partie à plus de 1,5 m ou un autre objet lié ne comptent pas. Format 1 inchangé. Message « [lumières] N flamme(s) » à la conversion et avec `--lights-only` (`py.oar2glb.lum_flammes`, cinq langues).
- Page (`src/core.js`) : `oarFlickerTick` (appelé à chaque image, calcul 20 fois par seconde au plus) : intensité de la PointLight × `oarFlick` (trois sinus, environ 0,78 à 1,22, déphasés par lumière ; réglage à juger à l'œil), teinte un peu plus rouge quand elle baisse, éclat de l'objet (`emissiveIntensity`) modulé de même ; seulement pour une flamme allumée dont le visiteur est à moins de deux fois la portée, sinon retour à la base ; case Lumières, `@os` et dosage inchangés. `oarLightInfo` donne `flicker` et `base`.
- Documents : `REFERENCE_JSON` (clé `flicker`), manuel § 5.26 (FR et EN).
- Test : `tests/lumieres_flammes.py` (échoue sur la 1.15.234) ; tournés aussi : `lumieres_oar`, `lumieres_page`, `lumieres_tuiles`, `zone_light`, `i18n`, `smoke`. Non testé ici : Windows, Edge, vraie carte graphique, vrai OAR (Green Valley : à relever avec `--lights-only`).

### 17/12/2026 : 1.15.234 - sons d'ambiance : jusqu'à 3 à la fois, sous la musique sans la couper
- Clé de zone `ambient` (zone `music`) : `src/core.js` (`ZONE_KEYS`, `zoneIn`, `zoneOut`, `cleanZone` ; `zoneTick` : les `AMB_MAX` = 3 zones d'ambiance les plus proches à portée, à part du choix de la musique, rappel `onAmbient`), miroir `src/gen_tpl.py`.
- Page (`src/template.html`) : lecteur `AMB` (un canal par zone : liste, hasard, silences, gain de distance × volume d'ambiance), mélangé sous la radio, la musique et la vidéo ; Réglages : case « Sons d'ambiance » (par région) et « Volume de l'ambiance » (pour tout le site) ; ligne « ♪ Ambiance » du bloc État. Viewer : case « Son d'ambiance ».
- `oar2glb` : toutes les zones de sons créées depuis un OAR sont des zones d'ambiance. Documents : `REFERENCE_JSON`, manuel § 5.20, `CONVERTIR_OARS` (FR et EN).
- Test : `tests/zone_ambiance.py` ; `tests/sons_oar.py`.

### 17/12/2026 : 1.15.233 - rendu léger : réponse et réglages pour tout le site
- Page (`src/template.html`, `LIGHT`) : la réponse à la proposition du rendu léger et ses réglages sont retenus pour tout le site (clé `glb2html_light`) ; avant, par région, et la proposition revenait à chaque région sur un ordinateur sans carte graphique. Le rayon des tuiles et la fusion ne sont retenus que s'ils diffèrent du défaut de la région où ils sont réglés. Les anciens réglages par région sont ignorés (la proposition revient une dernière fois).
- Test : `tests/v42.py`.

### 17/12/2026 : 1.15.232 - choix radio / musique / vidéo par région, reflets métalliques pour tout le site, dossiers de sons sans doublons
- Page (`src/template.html`) : les cases « Radio des zones », « Musique des zones » et « Vidéos des zones » sont retenues par région (clé `glb2html_src_SALON`) ; avant, elles l'étaient pour tout le site, et une radio cochée dans une région coupait la musique de toutes les autres. Les anciens choix (clé `glb2html_visitor`) sont ignorés : chaque région repart avec les trois cases cochées.
- Reflets métalliques : la réponse à la proposition et la valeur choisie (curseur, « Oui ») valent pour tout le site (`glb2html_metal_asked`, `glb2html_metal`) ; la question ne revient plus à chaque région. « Valeurs d'origine » efface les deux.
- `oar2glb` (`sons_zones`) : le nom du dossier de sons ne dépend plus de l'ordre de l'inventaire : les mêmes sons donnent un seul dossier (Green Valley : trois dossiers identiques).
- Tests : `tests/sons_oar.py`, `tests/radio_titre.py`, `tests/reflets_metal.py`.

### 17/12/2026 : 1.15.231 - sons d'ambiance des OAR convertis en zones musique
- `oar2glb` : `sons_sources` trouve, par partie, les sons en boucle inscrits (`SoundID`, `SoundFlags`), les boîtes de Grey (script « Environmental Effects » : zone de jour, zone de nuit, boîte retirée du GLB), les scripts `llLoopSound` au démarrage et les lecteurs sur minuterie (au hasard si le script tire au sort, silence estimé d'après `llSetTimerEvent`) ; les scripts au toucher, capteur, déplacement ou poses sont comptés, non convertis. `sons_zones` / `sons_ecrire` : `X.sounds.json` (zones au format unifié, identifiant `son-X-Y-Z`, portée plafonnée à 30 m) et `X.sounds/sons/<dossier>/` (un dossier par liste de sons identique, `playlist.json`). Option `--no-sounds`.
- `oars2site` (`sons_site`) : zones ajoutées à `NOM.zones.json` (identifiants absents seulement, copie `.bak`), fichiers dans `NOM/sons/`.
- Page et `glb2html` : clé de zone `oar` (position dans le repère du GLB brut) : `zonesOarPlace` (`src/core.js`) place la zone sur l'objet avec la matrice du modèle (GLB seul ou tuiles), à chaque chargement et à chaque `setZones` ; une zone déplacée perd `oar`. Miroir `clean_zones` / `zone_in` / `zone_out`. Documents : `REFERENCE_JSON`, `CONVERTIR_OARS` (FR et EN).
- Test : `tests/sons_oar.py`. Non essayé : région en tuiles avec des zones `oar`, vrai convoar.

### 17/12/2026 : 1.15.230 - vrai nom des régions dans la carte des mondes (espaces, apostrophes)
- `oars2site` (`nom_affiche`) : le nom de l'OAR (sans extension, `_` lus comme des espaces, 60 caractères au plus) est donné à `glb2html` par `--title` pour une région neuve ; `--scan-sites` le reprend dans `regions.json` (`Anawigi's Garden` au lieu de `Anawigi_s_Garden`). Le dossier et l'adresse gardent `nom_region`. Pas de `--title` avec `--html-arg=--update` (le titre de la config est gardé), ni quand `--html-arg` en donne un, ni quand le nom est celui du dossier.
- Nouvel outil `noms_regions.py` (racine du dépôt) : corrige un `regions.json` déjà fait (fiches qui portent encore le nom du dossier ; nom choisi, fiche externe ou sans OAR intacts ; `--dry-run` ; copie datée ; fins de ligne gardées). Document : `CONVERTIR_OARS` § 3 (FR et EN).
- Tests : `tests/oars2site.py` (titre, mise à jour, `noms_regions.py`) ; `tests/zone_audio_hasard.py` : le serveur du test ne trace plus les sons abandonnés par la page (`ConnectionAbortedError` sous Windows, sans effet sur le résultat).

### 17/12/2026 : 1.15.229 - zones musique au hasard, avec silences, de jour ou de nuit (sons d'ambiance)
- Trois clés facultatives d'une zone `music` : `shuffle` (piste tirée au sort, jamais deux fois de suite la même, première piste aussi), `gap` (silence de 0 à `gap` secondes tiré au hasard entre deux pistes, 0 à 3600) et `when` (`"day"` ou `"night"` : la zone ne joue que de jour ou que de nuit, d'après la case Nuit du visiteur ou la nuit imposée). Faites pour remplacer les boîtes à sons scriptées des OAR (Green Valley : oiseaux le jour, hibou, loup, grillons la nuit). Sans effet sur une liste commune (`sync`, `live`).
- `src/core.js` : `ZONE_KEYS`, `zoneIn`, `zoneOut`, `cleanZone` (miroir dans `src/gen_tpl.py` : `ZONE_KEYS`, `zone_in`, `zone_out`, `clean_zones`) ; `zoneTick` ignore une zone audio dont `when` ne correspond pas à `nightOn()` (deux zones au même endroit : une seule joue). `src/template.html`, lecteur `MUSIC` : tirage au sort (`rndIdx`), silence (`gapT`, ligne « silence avant le son suivant », clé `page.music.gap`), une piste seule ne boucle plus quand `gap` est réglé. `src/viewer_tpl.html` : champs « Ordre au hasard », « Silence entre deux pistes » et « Joue ». Documents : `REFERENCE_JSON` et manuel § 5.20 (FR et EN).
- Test : `tests/zone_audio_hasard.py` (Python et JavaScript identiques, jour et nuit, hasard, silence).

### 17/12/2026 : 1.15.228 - correctif : flammes à décalage de texture vertical (foyer, bougie) : UV hors de la vignette, traînées étirées
- `oar2glb` (`uv_te_inverse`) : convoar écrit V = 1 - v (repère glTF) APRÈS la transformation de texture d'OpenSim ; dans ce repère le décalage vertical (`offsetV`) et la rotation changent de sens, et l'inversion appliquée aux faces animées (1.15.221) ne le faisait pas. Les flammes dont `offsetV` n'est pas nul (foyer « Fire PIt » : 0,125 ; bougie : 0,125) sortaient avec des UV décalés (V de -1,576 à -0,576 au lieu de 0 à 1) : texture étirée en traînées (bord de texture répété). Le feu de camp déjà validé n'avait que des décalages nuls, ce qui cachait le défaut. Relevé avec `diag_uv_anim.py` sur les tuiles d'une région réelle : la loi prédit exactement le centre V observé (bougie : -0,194).
- Test : `tests/anim_frames.py` (modèle de convoar corrigé ; bougie réelle : le centre V retombe à 0,5).

### 17/12/2026 : 1.15.227 - correctif : les « Fire Prim » des torches sont retrouvées (convoar garde l'espace finale du nom)
- `oar2glb` (`match_nodes`, `nom_cle`) : convoar nomme le nœud de la prim « Fire Prim » `'Fire Prim '`, avec une espace à la fin, et la correspondance par nom comparait le nom exact : les 5 flammes simples des torches de Green Valley restaient sans nœud, leur planche de 16 vignettes entière à côté de la flamme animée. Les noms sont comparés sans espace aux bouts, espaces multiples réduits et sans casse. Cela vaut pour tous les usages de `match_nodes` (matériaux PBR, prims invisibles, animations), pas seulement les flammes.
- Rattrapage (`match_secours`) : plus de test de dimensions (convoar écrit dans les accesseurs le min / max du tampon de sommets commun : tous les nœuds avaient les mêmes dimensions, 12,55 x 14,77 x 14,82 pour Green Valley). Il cherche, à moins de 0,6 m, un nœud libre dont le nom commence par celui de la prim (ou l'inverse).
- Le journal de diagnostic de la 1.15.226 ne montre plus les dimensions.
- Test : `tests/anim_frames.py` (espace finale, casse, nom plus long, nom sans rapport, nœud trop loin).

### 17/12/2026 : 1.15.226 - diagnostic : le journal de conversion montre les nœuds voisins d'une prim animée sans nœud
- `oar2glb` : pour chaque prim animée toujours sans nœud après le rattrapage de la 1.15.224 (trois au plus), le journal ajoute ses dimensions et les quatre nœuds du GLB les plus proches : indice, nom, distance, dimensions, et la partie qui l'a déjà pris ou « libre ». Rien ne change dans le GLB produit : c'est pour comprendre pourquoi les « Fire Prim » des torches de Green Valley ne sont pas retrouvées.

### 17/12/2026 : 1.15.225 - correctif de la 1.15.224 : la région ne s'affichait plus (« Converting circular structure to JSON »)
- Page (`src/core.js`, `texAnimAdd`) : la 1.15.224 rangeait l'entrée d'animation dans `material.userData`, or elle référence les maillages (qui référencent le matériau) : structure circulaire, et le chargement des tuiles recopie les matériaux en JSON, d'où l'erreur et la région absente. L'entrée est maintenant dans une `WeakMap` (`TA.byMat`), hors du matériau.
- Test : `tests/anim_texture_page.py` vérifie que `JSON.stringify(material.userData)` et `material.clone()` passent (il échoue avec la 1.15.224).

### 17/12/2026 : 1.15.224 - flammes : prims animées retrouvées par position et dimensions, et une seule animation par matériau partagé n'est plus figée hors champ
- `oar2glb` (`match_secours`) : une prim animée que `match_nodes` ne retrouve pas par son nom (convoar nomme parfois autrement les nœuds, par exemple la flamme « Fire Prim w LITE Smoke » de chaque torche) est maintenant cherchée par la position (moins de 0,6 m) et les dimensions (triées, à 20 % près) parmi les nœuds à maillage encore libres : sans cela sa planche de 16 vignettes restait entière à côté de la flamme animée. Le journal dit combien de prims sont retrouvées ainsi et liste (nom et position) celles qui restent sans nœud.
- Page (`src/core.js`, `texAnimAdd` / `texAnimTick`) : un matériau est partagé par tous les maillages de la même planche (les deux flammes d'une torche, cinq torches) ; l'animation n'avait qu'une entrée par matériau, liée au PREMIER maillage enregistré : hors champ ou à plus de 150 m, il figeait toutes les autres flammes. Une entrée par matériau, avec tous ses maillages (sphère englobante prise à l'enregistrement, donc aussi en mode fusion) : l'animation tourne si l'un d'eux est vu.
- Tests : `tests/anim_frames.py` (nœud au nom inconnu retrouvé ; dimensions différentes ou nœud trop loin : pas de fausse correspondance), `tests/anim_texture_page.py` (matériau partagé, premier maillage hors champ : échoue avec l'ancien code ; relance du lancement de Chromium jusqu'à trois fois).

### 17/12/2026 : 1.15.223 - flammes jouées par la page : `--anim-play` garde la planche et la page l'anime comme OpenSim
- `oar2glb --anim-play` (désactivé par défaut ; la vignette fixe de la 1.15.221 reste le défaut, lisible par tout lecteur de GLB, Blender compris) : les faces animées gardent la planche ENTIÈRE de l'OAR (vignettes de 256 pixels au plus, donc 1024 x 1024 pour une planche 4 x 4), et leur matériau porte `extras.texAnim` = grille (`sx`, `sy`), `seq` (les vignettes dans l'ordre de lecture, depuis le début de l'animation, avec retour à 0), `rate` (vignettes par seconde), `loop` / `pingpong` / `reverse` (drapeaux LOOP, PING_PONG et REVERSE d'OpenSim) et `rest` (la vignette la plus remplie, montrée quand rien ne joue). Les UV des faces reviennent à 0..1 comme en 1.15.221. Une seule vignette ou une cadence de 0 reste une vignette fixe. `asset.extras.animPlay` marque le GLB. Un autre lecteur du GLB voit la planche entière (comme avant la 1.15.221) : c'est pourquoi c'est une option : `oars2site.py ... --oar2glb-arg=--anim-play`.
- Page (`src/core.js`, `fixMaterials`, `texAnimAdd` / `texAnimTick`) : chacun de ces matériaux reçoit sa propre copie de la texture (même image) et la page déplace `repeat` / `offset` d'une vignette à la fois (colonne = n modulo sx, rangée = n div sx, rangée 0 en haut, retrait d'un demi-pixel pour que la voisine ne bave pas), à 25 images par seconde au plus. Le rendu reste à la demande : l'image n'est redessinée que si une vignette change ET que la prim est dans le champ, à moins de 150 m. La vignette de repos est montrée avec `prefers-reduced-motion`. Deux flammes ne démarrent pas en phase. Tuiles : les `extras` du matériau passent tels quels par `glb2tiles`.
- Test : `tests/anim_frames.py` (mode jouer : planche entière, `extras.texAnim`, drapeaux, vignette de repos, vignette fixe pour une cadence de 0 ou une seule vignette) et `tests/anim_texture_page.py` (nouveau, Chromium sans tête : repeat / offset sur la grille, les vignettes se suivent, cadence 0 reste au repos, sans boucle s'arrête à la dernière, la case affichée a la bonne couleur : colonnes et rangées ne sont pas échangées). Non essayé : une vraie région dans un vrai navigateur, les régions en tuiles, Windows.

### 17/12/2026 : 1.15.222 - correctif : le raccourci de correspondance « UUID du prim » d'`oar2glb` ne dépend plus de la langue
- `match_nodes` (`tools/oar2glb.py`) comparait la méthode de correspondance au texte français « UUID du prim » alors que la méthode est le texte traduit : avec `--lang en` (ou un système en anglais) le raccourci « un nœud nommé d'après l'UUID du prim, seul candidat » ne partait jamais et le nœud n'était accepté que s'il était à moins de 2 m de la position de l'OAR. Un drapeau remplace la comparaison (la seule de ce genre dans l'outil).
- Test : `tests/match_langue.py` (nœud loin de la position de l'OAR, fr et en ; échoue sur 1.15.221 en anglais).

### 17/12/2026 : 1.15.221 - flammes et autres animations par vignettes : une seule vignette, à la taille native de la texture
- Symptôme : dans une région convertie, les plans de flamme (torches, feux de camp : des boîtes très fines) montrent toutes les cases de leur planche à la fois, une grille de petites flammes, et des bandes étirées pour le feu de camp. Dans OpenSim, un script (`llSetTextureAnim`) montre une case à la fois ; un GLB n'a pas d'animation, et convoar réduit chaque texture à 256 pixels (`--textureMaxSize`) : une planche de 1024 x 1024 en 4 x 4 cases donne des cases de 64 pixels.
- `oar2glb` lit maintenant le `<TextureAnimation>` de chaque prim de l'OAR (mode vignettes : ANIM_ON, sans SMOOTH, ROTATE ni SCALE), découpe UNE case dans la planche D'ORIGINE de l'OAR à sa taille native (256 pixels dans le cas de Green_Valley, 512 au plus), et donne cette texture aux faces animées, dans une copie de leur matériau (émission comprise ; les autres faces et les matériaux partagés ne changent pas). La case retenue est la plus remplie quand la planche est transparente (une flamme pleine), sinon la plus proche de la moyenne des cases. La transformation de texture de la face (répétition, décalage, rotation), que le visualiseur ignore pendant l'animation, est annulée dans les UV, qui reviennent à 0..1 (vérifié sur les UV que convoar a écrits pour le feu de camp : la transformation calculée depuis l'OAR donne exactement les mêmes plages).
- Les animations de défilement, de rotation et de zoom (eau, papillons, chutes, lumière) ne sont pas touchées : la texture entière est déjà la bonne image fixe, sauf si leur texture est une planche que joue une animation par vignettes de la région : elles reçoivent la même case. Une face dont la texture manque dans l'OAR garde ce que convoar a fait. Le numéro de face de l'animation est respecté (255 = toutes).
- `--no-anim-frame` désactive. Les régions déjà converties sont à reconvertir (`oars2site.py --force --html-arg=--update` garde le `config.json`).
- Test : `tests/anim_frames.py` (lecture de l'animation, inverse de la transformation, case choisie, échange de matériau et de texture, UV, une seule face, défilement sur une planche, maillage partagé, texture absente, second passage). Essayé sur les GLB de la torche et du feu de camp de Green_Valley recomposés (convoar lui-même n'a pas pu être lancé ici) : les quatre boîtes de flamme du feu de camp reçoivent leur case, les UV reviennent à 0..1.

### 16/12/2026 : 1.15.220 - correctif : les scripts de renommage des paquets d'exemple renomment aussi le texte « À propos »
- Symptôme : après un renommage par le script d'un paquet (galerie-photos, salle-concert), le texte « À propos de la région » disparaissait : la page le cherche sous le nom de la région (NOM.about.LANGUE.txt, à côté de NOM.config.json) et le script le laissait sous l'ancien nom.
- Les six scripts concernés (un `.sh` et un `.ps1` par paquet ; les `.bat` et `.command` ne font que les lancer) renomment maintenant aussi ces textes, et refusent, sans rien changer, si l'un des nouveaux noms existe déjà. Le paquet region-simple n'a pas de texte « À propos » : rien ne change pour lui.
- Test : `tests/paquets.py` (les textes suivent, reviennent au nom d'origine, conflit refusé sans rien changer), avec le script `.sh` de chaque paquet. Les scripts `.ps1` (Windows) ne sont pas essayés ici : à vérifier une fois sous Windows.
- Les paquets publiés (zips) ne changent que si on les refabrique avec `fabriquer_paquets.py`.

### 16/12/2026 : 1.15.219 - `renommer_region` renomme aussi le dossier `site` d'un paquet d'exemple
- Un paquet d'exemple range sa région « à plat » : `index.html`, `default.json` et les fichiers `NOM.*` dans le même dossier `site`, sans dossier à part. L'outil refusait cette racine (« c'est la racine de l'arbre »). Il la reconnaît maintenant quand elle contient `index.html` et un `default.json` qui donne le nom de la région, avec NOM.config.json, NOM.glb ou NOM.tiles.json à côté.
- Le dossier garde son nom ; les fichiers `NOM.*` sont renommés, `default.json` et la fiche de `regions.json` suivent (adresse ?region=NOM, sans dossier). Même règle que pour l'arbre Sites : le salon (`room`, `id`) ne change que sur demande (`--rename-room`).
- Comparé au script de renommage des paquets (`renommer-region`), avec le salon : même résultat, aux trois différences voulues près. L'outil renomme aussi les textes « À propos » NOM.about.*.txt (le script du paquet les laisse sous l'ancien nom, et la page ne les trouve plus), met l'`id` de la fiche en minuscules comme `glb2html`, et peut changer la mise en page d'un JSON qu'il réécrit.
- Test : `tests/renommer_plat.py` (nouveau : paquets `region-simple` et `salle-concert`, aperçu, renommage, aller-retour, nom pris, comparaison avec le script du paquet, ligne de commande).
- Documentation : guide de conversion des OAR § 10 et procédures simples § 3 (fr/en).

### 16/12/2026 : 1.15.218 - documents : procédures simples § 3 réécrit, historiques, état de reprise
- Les procédures simples, § 3 (fr/en), décrivaient un ancien script « hors dépôt » (avec `--dry-run` et `--remplacer`) : elles décrivent maintenant `tools\renommer_region.py` (fenêtre, aperçu, `--apply`, `--rename-room`, `.bak`) et rappelle que les paquets d'exemple ont leur propre script sans Python. § 11 : douze outils dans la fenêtre.
- Historiques (fr/en) : lots 1.15.204 à 1.15.218.
- Fichier de reprise : état au 16/12/2026 jusqu'au lot 1.15.218, suite du travail et leçons.

### 16/12/2026 : 1.15.217 - le lanceur graphique propose cinq outils de plus
- `web3d_gui` (le lanceur) propose maintenant `oars2site`, `renommer_region`, `ou_est`, `verif_radios` et `config_regions`, avec leurs options lues dans l'outil lui-même, une ligne « Fonction » et des exemples (3, 3, 2, 2 et 3). `renommer_region` et `config_regions` ouvrent leur propre fenêtre quand on les lance sans argument.
- Non ajoutés : `glb-images-check`, `glb-terrain-alt` et `regions_a_refaire` (diagnostics sans option) et `regie` (tourne en continu).
- Correctif : la description de `renommer_region` contenait des deux-points, ce qui faussait la ligne « Fonction » du lanceur ; reformulée (fr/en).
- Documentation : liste des outils du lanceur et des outils bilingues dans le manuel (fr/en).
- Test : `tests/gui.py` (chaque option et chaque exemple des 12 outils, fenêtre comprise).

### 16/12/2026 : 1.15.216 - correctif des tests : sortie des outils lue en UTF-8 sous Windows
- Symptôme : `tests/petits_outils.py` (1.15.215) s'arrêtait sous Windows sur une erreur de décodage (octet 0xe9) : une sortie redirigée d'un outil Python y est en cp1252, pas en UTF-8. `tests/verif_radios.py` avait le même risque, car les messages de `verif_radios` ont maintenant des accents.
- Les deux tests demandent la sortie en UTF-8 aux outils qu'ils lancent. Aucun outil n'est modifié.

### 16/12/2026 : 1.15.215 - `ou_est`, `verif_radios` et `config_regions` en français et en anglais
- Ces trois outils de `tools\` n'existaient qu'en français. Leurs messages, leur aide (`--help`) et la fenêtre de `config_regions` suivent maintenant la langue : option `--lang fr|en|auto`, variable `WEB3D_LANG`, sinon la langue du système, comme les autres outils.
- Chacun a sa copie autonome dans `dist\` (`ou_est.py`, `verif_radios.py`, `config_regions.py`), fabriquée par `build.py` avec les textes embarqués ; les sources de `tools\` restent les fichiers à modifier.
- Les options de `config_regions` et celles de `ou_est` ont maintenant un texte d'aide (utile au lanceur graphique, qui les affiche).
- Tests : `tests/petits_outils.py` (nouveau : aide, position donnée par `ou_est`, rapport de `verif_radios`, aperçu et écriture de `config_regions`, fenêtre, en français et en anglais), `tests/textes_outils.py` et `tests/python_recent.py` couvrent les trois outils ; `tests/verif_radios.py` force le français.

### 16/12/2026 : 1.15.214 - correctif : lanceur graphique, une ligne par option même quand deux options posent la même variable
- Symptôme : après la 1.15.213, `tests/gui.py` montrait 3 échecs (86 lignes pour 87 options, filtre vide, retour à `glb2html`). `--no-export` et `--allow-export` posent la même variable : la fenêtre n'en affichait qu'une.
- `tools/web3d_gui.py` : chaque option garde sa propre clé, même si une autre pose la même variable.
- Test : `tests/gui.py` (partie fenêtre) repasse à 0 échec.

### 16/12/2026 : 1.15.213 - correctif : le lanceur graphique traite `--no-export` et `--allow-export` comme des cases à cocher
- Symptôme : dans `web3d_gui`, pour `glb2html`, les options `--no-export` et `--allow-export` (1.15.200) étaient lues comme des champs texte qui attendent une valeur : la ligne de commande construite était refusée par l'outil. `tests/gui.py` échouait depuis la 1.15.200 (« les 87 options, une par une »).
- Cause : ces deux options sont déclarées en `store_const` (elles posent la même variable à vrai ou à faux), alors que le lanceur ne reconnaissait comme cases à cocher que `store_true` et `store_false`.
- `tools/web3d_gui.py` : toute option sans valeur de type `store_const` (dont `store_true` et `store_false` sont des cas particuliers) devient une case à cocher.
- Test : `tests/gui.py` (déjà écrit : il repasse à 0 échec).

### 16/12/2026 : 1.15.212 - `renommer_region.py` en français et en anglais
- La fenêtre, les aperçus, les refus, le compte rendu, les messages de la ligne de commande et l'aide de `tools\renommer_region.py` passent par le système de langues des outils (clés `py.renommer.*`, fr et en) : `--lang fr` ou `--lang en`, sinon `WEB3D_LANG`, sinon la langue du système.
- `python build.py` écrit aussi `dist\renommer_region.py`, copie autonome (textes intégrés, comme `glb-stats.py`).
- Documents : le guide de conversion des OAR, § 10 (FR et EN).
- Tests : `tests/renommer_region.py` (messages français fixés par `WEB3D_LANG=fr` ; nouveaux essais en anglais : aperçu, refus, écriture, `--lang` qui l'emporte sur `WEB3D_LANG`, aide, aucune clé brute `py.`) ; `tests/textes_outils.py` contrôle aussi cet outil (aucun texte d'un autre outil, chaque clé citée existe en fr et en, `--help` sans clé brute).
- `REPRISE.md` mis à jour (état 1.15.211, décisions, leçons, idée « gel serveur » gardée en réserve).

### 16/12/2026 : 1.15.211 - fenêtre « Placer » : bouton « Remettre à l'origine »
- Nouveau bouton dans la fenêtre « Placer » (avant « Poser ») : il remet l'objet en main à sa position, son orientation (rotation, bascule, roulis) et sa taille d'avant sa première prise de la visite, quels que soient les déplacements, poses et reprises faits depuis. L'objet reste en main et la fenêtre reste ouverte ; un message confirme.
- L'état d'origine est noté à la première prise de l'objet dans la visite ; pour un objet importé, c'est l'endroit où il a été posé à l'import. Rien n'est enregistré : à la fermeture de la page, tout revient comme avant de toute façon (sauf export).
- Nouvelles clés `page.move.reset`, `page.move.reset.tip` et `page.carry.reset` (fr, en).
- Test : `tests/prendre_objet.py` (sans et avec fusion des éléments : déplacement, rotation, taille, bascule, roulis annulés ; boutons toujours actifs ensuite ; après plusieurs poses et reprises la remise va à l'origine, pas à l'état de la dernière prise).

### 16/12/2026 : 1.15.210 - correctif : la bulle du point rouge « Creator » s'affiche enfin
- Cause : le point rouge est rangé dans le bloc `#dock`, qui ne reçoit pas la souris (`pointer-events: none`) ; le point n'était donc jamais survolé et sa bulle (`title`) ne pouvait pas apparaître.
- Le point reçoit maintenant la souris (et le clavier : Tab) et affiche une bulle de la page, qui explique le paramètre : mode créateur actif (`Creator: true` dans le `config.json`), ce qu'il débloque (import de GLB, export des modifications, prise d'objets de plus de 100 m, import posé en vol) et qu'il faut l'enlever en production. Le point cesse de clignoter pendant le survol.
- Le texte de `page.creatorDot.tip` (fr, en) est réécrit ; l'ancien `title` du point est supprimé (la bulle de la page le remplace).
- Test : `tests/boutons_promenade.py` (bulle cachée sans survol, visible et explicative au survol) ; `tests/tuiles_objet.py` suit le nouveau texte.

### 16/12/2026 : 1.15.209 - correctif : créateur reconnu par la clé du salon
- Le test « créateur » de la prise d'objet (limite de 100 m levée, import posé en vol) ne regardait que `Creator` du `config.json` et un drapeau mal écrit (`__CREATOR` au lieu de `__CREATOR__`) : un créateur reconnu seulement par la clé du salon (fenêtre Visites) voyait l'import et l'export, mais restait bloqué par « Objet trop grand » et ses imports se posaient sur le relief.
- Même famille : la limite de 100 m n'était de toute façon jamais levée pour un créateur, même avec `Creator: true` (l'indicateur était mis à 1e9, donc toujours vrai, alors que le seuil est une constante) ; il est maintenant mis à faux.
- `src/core.js` : ce test utilise maintenant le test commun déjà présent (`isCreator162` : `Creator` de la config, drapeau de la page, clé du salon), comme tous les autres endroits ; l'option `creator` en minuscules, qui n'existait nulle part dans la documentation, disparaît.
- Test : `tests/prendre_objet.py` (créateur par la clé du salon prend le mur de 120 m ; il échoue sur la 1.15.208).

### 16/12/2026 : 1.15.208 - la fenêtre « Placer » se déplace
- La fenêtre « Placer : nom » (pavé de U / Prendre / import GLB) se déplace en glissant son titre, à la souris ou au doigt ; double-clic sur le titre : retour à la place d'origine.
- La fenêtre reste dans l'écran ; sa position est gardée par le navigateur (clé `glb2html_movePos`) et par le fichier de disposition ; « Disposition d'origine » la remet aussi à sa place.
- Glisser le titre ne touche pas à l'objet ni à la caméra.
- Nouvelle phrase d'aide `page.move.grip` (fr, en).
- Test : `tests/prendre_objet.py` (déplacement, bords de l'écran, boutons après déplacement, position gardée après rechargement, double-clic).

### 16/12/2026 : 1.15.207 - correctif : les boutons de la page ne suivaient plus l'entrée en promenade (depuis la 1.15.195)
- Symptôme : plus de bouton « Importer GLB » (créateur) en promenade, « Capturer la souris », « Voler / Atterrir » et « Exporter » jamais affichés, « Recentrer la vue » jamais caché, le bouton « Promenade (P) » toujours affiché.
- Cause : la liste « Effacés (n) » (1.15.195) enveloppe le gestionnaire de la promenade (`const ow = viewer.onWalk; viewer.onWalk = …`), mais `onWalk` n'avait pas de lecteur dans `core.js` : `ow` valait `undefined` et le gestionnaire principal de la page (boutons, aide, voler, import, export) était remplacé, donc plus jamais appelé. Un seul autre gestionnaire est enveloppé de cette façon (`onVoice`) et il a son lecteur.
- `src/core.js` : `onWalk` a maintenant un lecteur (`get onWalk()`).
- Nouveau test `tests/boutons_promenade.py` (région avec et sans `Creator: true`) : en promenade, Recentrer caché, Capturer la souris affiché, Importer GLB affiché pour le créateur seulement ; retour en vue globale : boutons de promenade cachés ; « Recentrer la vue » ramène la caméra au cadrage d'ouverture. Il échoue sur la 1.15.206 et passe avec ce lot.

### 16/12/2026 : 1.15.206 - pavé de déplacement : Agrandir / Réduire, titre « Placer »
- `src/core.js` : `moveScale(k)` et `viewer.moveSize(sg)` : taille de l'objet en main (U, Prendre, import) multipliée par 1,1 (par 1,01 en **Précis**) ; le pied de l'objet et son centre horizontal ne bougent pas, il grandit vers le haut ; limites de 0,01 à 100 pour l'échelle du nœud ; Réduire annule exactement Agrandir.
- `src/template.html` : deux boutons **Agrandir** et **Réduire** dans le pavé ; titre du pavé « Placer : nom » (au lieu de « Déplacer : nom », le pavé ne fait pas que déplacer) ; info-bulle complétée. Clés `page.move.bigger`, `page.move.smaller` ; `page.move.title` et `page.move.tip` modifiées (fr et en).
- La taille est écrite à l'export comme la position et la rotation (objet seul, tuile, région) : vérifié sur l'export de tuile.
- Manuel § 7.70 (FR et EN) et annexe ; `tests/tuiles_objet.py` : taille ×1,1, pied et centre inchangés, retour exact, ×1,01 en précis, maximum, taille écrite dans l'export de la tuile.

### 16/12/2026 : 1.15.205 - `carryMoveBy` retirée
- `src/core.js` : la fonction `carryMoveBy` (déplacer l'objet pris de dx, dy, dz) et son exposition `window.carryMoveBy` : aucun appelant dans le code, le pavé de flèches qui l'appelait ayant été retiré en 1.15.170. Comportement inchangé.

### 16/12/2026 : 1.15.204 - code mort : conditions gardées par `typeof` sur des noms qui n'existent pas
- Relevé par `eslint --no-undef` sur `core.js` et sur les scripts de `template.html` et `viewer_tpl.html` (les noms injectés à la fabrication et ceux de `core.js` sont déclarés comme globaux : plus aucune alerte réelle).
- `src/template.html` (4 endroits : liens `hop:` des zones et du collage, étiquette du clic) et `src/viewer_tpl.html` (clic sans référence) : le terme `!((typeof n !== 'undefined' && …) || (typeof PICK !== 'undefined' && …))` copié de `core.js` en 1.15.149 portait sur `n` et `PICK`, qui n'existent pas dans ces scripts : toujours vrai, retiré. Comportement inchangé.
- `src/core.js` : même terme à deux endroits (zones sans référence en tuiles, `carryTake`) : la branche `n` (jamais définie là) est retirée, la branche `PICK` (définie dans `createViewer`) est gardée. `isCreator168()` : les tests sur `C`, `isCreator` et `isCreatorDev` (jamais définis) sont retirés. Dernière ligne du fichier : l'exposition de `restoreDeleted`, `carryMoveBy`, `carryTake`, `carryDrop` sur `window`, placée hors de `createViewer` où ces noms n'existent pas, donc jamais exécutée et sans lecteur : retirée (`restoreDeleted` reste exposé par l'objet `viewer`).
- Comportement inchangé ; tests `menu_objet`, `prendre_objet`, `tuiles_objet` et le reste de la famille navigateur identiques avant / après.

### 16/12/2026 : 1.15.203 - historiques à jour
- `HISTORIQUE.md` et `HISTORY.md` : une ligne par lot de 1.15.191 à 1.15.203 (ils s'arrêtaient à 1.15.190).

### 16/12/2026 : 1.15.202 - textes en dur en français passés par les fichiers de langue ; couple CHANGELOG remis d'équerre
- `src/template.html` : la ligne d'état de la tuile (`refreshTileStatus`, `#tileStatus`), le libellé « Import... » du bouton pendant l'import et l'info-bulle du point rouge du créateur (`#creatorDot`) passent par `tr()` / `data-i18n-title` ; la liste « Ailleurs non enregistrées » de l'export de tuile utilise la même clé pour chaque tuile. Nouvelles clés `page.tileStatus.modified`, `.saved`, `.clean`, `.item`, `page.import.busy`, `page.creatorDot.tip` (fr et en ; les autres langues retombent sur l'anglais).
- `src/i18n/fr.json` : `page.pick.fine` devient « Élément » (accents) ; `page.exportTile.others` : « Ailleurs non enregistrées : ».
- `CHANGELOG.fr.md` : 20 titres (27, 28 et 29/10/2026, 18/11/2026, « Lot 2 », « Lot 3 ») étaient indentés de deux espaces, donc pris pour du texte ; remis en titres. `CHANGELOG.md` : le code en ligne qui reproduit un texte de l'écran ou un exemple reste celui du français (`?v=empreinte`, `Chargement...`, `Exporter tout (modifie)`, `[export] mat <nom> ... <LxH>`). `verif_trad` sur le couple : 0 erreur (5 avant).
- `tests/tuiles_objet.py` : contrôle de la ligne d'état de la tuile modifiée (accents compris) et des nouvelles clés.

### 16/12/2026 : 1.15.201 - `tools/renommer_region.py` : renommer une région ou un groupe de régions d'un arbre Sites
- Nouvel outil à fenêtre (Tk) et en ligne de commande : on choisit le dossier, on donne le nouveau nom, l'aperçu liste tout, puis il renomme le dossier, les fichiers `NOM.*` (tuiles et `.bak` compris) et suit les adresses `region=` dans `regions.json`, `default.json`, les portails des autres régions et les cartes.
- Le salon (`room`, `id`) n'est pas renommé par défaut (sa clé de créateur en dépend) : case ou `--rename-room`. Chaque JSON modifié garde un `.bak` et sa mise en forme ; en cas d'échec en route, tout est remis comme avant.
- Texte en français seulement, comme `tools/config_regions.py`. `CONVERTIR_OARS.md` § 10 (FR et EN).
- Nouveau test `tests/renommer_region.py` (aller-retour identique à l'octet, tuiles, espaces, groupe, échec en route, ligne de commande, fenêtre sous Xvfb, vraie région rouverte dans Chromium sous son nouveau nom).

### 16/12/2026 : 1.15.200 - --no-export / --allow-export : bouton Exporter caché aux visiteurs
- `glb2html.py` : `--no-export` écrit `noExport: true` dans la configuration (clé présente seulement dans ce cas) ; `--allow-export` la retire ; sans option, rien ne change (la dernière des deux options l'emporte). Avec `--update`, la configuration existante est gardée telle quelle, sauf si l'une des deux options est donnée. `noExport` ne fait que cacher aux visiteurs le bouton **Exporter** d'un objet (le créateur le garde) : **ce n'est pas une protection**, les `.glb` des tuiles restent publics.
- `oars2site.py` : `--no-export` est le **défaut d'une région neuve** (transmis à `glb2html.py`) ; `--allow-export` l'inverse ; avec `--html-arg=--update` (ou `--html-arg=--no-export` / `--allow-export`) le défaut n'est pas ajouté, la configuration existante est gardée. Les régions déjà converties gardent leur configuration : `tools/config_regions.py` règle `noExport` de plusieurs régions à la fois.
- Textes d'aide FR et EN ; `docs/REFERENCE_OPTIONS.md` régénéré ; `CONVERTIR_OARS.md`, `REFERENCE_JSON.md` et `MANUEL.md` § 7.73 (FR et EN).
- Nouveau test `tests/sans_export.py` (clé écrite ou absente, `--update`, bulle d'un visiteur et du créateur dans Chromium) ; `tests/oars2site.py` : défaut d'une région neuve, `--allow-export`, `--update` avec et sans option.

### 16/12/2026 : 1.15.199 - documents : plantes des sculpts, S'approcher des effacés, entrée 1.15.198 corrigée
- Manuel § 3.4 (FR et EN) : recalage des plantes de sculpts sur leur texture (1.15.193, 1.15.198) et option `--no-plant-snap`.
- Manuel § 7.72 (FR et EN) : bouton **S'approcher** de chaque ligne de la liste « Effacés (n) » (1.15.196).
- `CHANGELOG.md` et `CHANGELOG.fr.md`, entrée 1.15.198 : l'effet sur les feux de cheminée et les crèches n'était pas démontré, texte corrigé ; `CHANGELOG.fr.md`, entrée 1.15.193 : une faute de frappe (« s'chaque »).

### 16/12/2026 : 1.15.198 - oar2glb : plantes des sculpts « repeat 0 » recalées aussi
- Une face de sculpt dont la répétition de texture est nulle (`repeat 0`) a une transformation singulière : `flip_sculpt_v` laissait le mesh tel quel, donc le recalage des plantes (1.15.193) ne s'y appliquait pas non plus. Ces meshes ne sont toujours pas retournés (v inchangé), mais la règle de recalage est appliquée à leurs UV ; si elle ne change rien, le mesh reste intact et le message est affiché comme avant.
- **Correction (1.15.199) : l'effet de ce lot n'est pas démontré.** L'entrée d'origine disait que les feux de cheminée de Free House Gallery II et de Dragonfyre et les crèches de Santa_s_Village étaient des meshes `repeat 0` : ce n'est pas démontré. Mesuré le 16/12/2026 après ce lot : les mêmes meshes restent « laissés tel quel » dans les journaux (Dragonfyre, Santa_s_Village, Swamp, Uptown), et un essai de diagnostic sur Swamp a donné une transformation dégénérée (répétition en v nulle, rotation de 90°), sans grille de plantes. Le lot est inoffensif (test passé) mais n'a probablement aucun effet visible.
- `tests/plantes_phase.py` : cas `repeat 0` (recalé sans retournement, marque `sculptUV`, inchangé avec `--no-plant-snap`).

### 16/12/2026 : 1.15.197 - oars2site : option `--tiles-arg`
- `oars2site.py` transmet maintenant des arguments à `glb2tiles.py` (`--tiles-arg`, répétable, comme `--oar2glb-arg` et `--html-arg`). Cas d'usage : écarter les « boîtes de livraison » d'une région convertie par lot, `--tiles-arg=--exclude --tiles-arg="Freebies 20"` (jusqu'ici, seul un lancement à la main de `glb2tiles.py` le permettait).
- `tests/oars2site.py` : une option refusée par `glb2tiles` fait échouer la région avec le message de `glb2tiles`.

### 16/12/2026 : 1.15.196 - liste « Effacés (n) » : S'approcher par ligne
- Chaque ligne de la liste des objets effacés a un bouton **S'approcher** : l'avatar est posé devant l'objet (comme S'approcher de la bulle), la liste reste ouverte pour **Restaurer** ensuite.

### 16/12/2026 : 1.15.195 - objets effacés : le clic traverse, plus d'Exporter, liste « Effacés (n) »
- Le pointage et la téléportation au clic testaient la visibilité du mesh seul : les enfants d'un objet effacé (groupe) interceptaient encore le clic, et ce qui restait derrière devenait inaccessible (la bulle Restaurer revenait toujours). Un mesh dont un ancêtre est caché est maintenant ignoré (`visibleUp`, `src/core.js`).
- La bulle d'un objet effacé ne propose plus **Exporter** (Restaurer seul).
- Nouveau bouton **Effacés (n)** dans la barre (en promenade, seulement s'il y a des objets effacés) : liste du plus proche au plus loin, **Restaurer** par ligne, **Tout restaurer**. La liste est oubliée au rechargement (visite seule), comme avant.
- Nouveau test `tests/efface_derriere.py` (Chromium) : clic derrière un objet effacé, objet seul et groupe, Restaurer.

### 16/12/2026 : 1.15.194 - une tuile reconvertie de même taille est recopiée dans le site
- `place_tiles` (`src/gen_tpl.py`) laissait en place toute tuile déjà présente de même taille (« ni vérifiées ni recopiées ») : une reconversion qui ne change que des valeurs (UV des plantes recalées par 1.15.193, par exemple) laissait les anciennes tuiles dans le site, et `oars2site --force` semblait réussir sans rien changer. Une tuile est maintenant recopiée si sa taille diffère OU si la source est plus récente que la copie du site (à 2 s près) ; une tuile inchangée n'est toujours pas relue ni recopiée.
- Nouveau test `tests/tuiles_place.py` : tuile absente, inchangée, de même taille mais plus récente, de taille différente, deuxième passage.

### 15/12/2026 : 1.15.193 - oar2glb : plantes de sculpts recalées sur leur texture
- Les sculpts en touffes (grille dont des rangées sont écrasées en un point : fleurs, herbes hautes) couvrent chaque plante par un nombre entier de périodes de texture, mais la première rangée de la plante tombe à une phase quelconque : une texture à sujet unique et marges transparentes (`wild flowers pink`, `field multi-color flowers`) est coupée au bord de la carte et le morceau manquant réapparaît de l'autre côté. `flip_sculpt_v` (`tools/oar2glb.py`) ramène maintenant la première rangée de chaque plante sur l'entier le plus proche (la dérive de phase d'une plante à l'autre est comprise). Seulement si la texture n'est pas tournée, si chaque plante couvre un nombre entier de périodes, et si la texture a des marges transparentes (part de pixels opaques sur la ligne de bord < 3 % une fois recalée, >= 10 % à la phase actuelle, mesurée avec Pillow) ; herbe, écorce, textures sans marges et absence de Pillow : rien ne change. Option `--no-plant-snap` pour désactiver. Pour mettre à jour une région déjà convertie en gardant son `config.json` : `oars2site.py --force --html-arg=--update`.
- Nouveau test `tests/plantes_phase.py` : champ de 24 plantes à phase qui dérive, plantes à une période exacte, texture sans marges, texture tournée, une seule plante recalée.

### 15/12/2026 : 1.15.192 - tuiles : une tuile remplacée n'est plus servie depuis l'ancienne copie du navigateur
- `urlSource().buf()` (`src/core.js`) lisait les tuiles et la vue d'ensemble par un simple `fetch` : un fichier de tuile remplacé sur le serveur (même nom, date plus ancienne ou plus récente) pouvait encore venir du cache du navigateur après un rechargement, et une tuile corrigée semblait inchangée. La lecture passe maintenant par `freshFetch`, comme les images de zone : une requête HEAD sans cache donne l'empreinte (ETag ou Last-Modified, et taille), puis le fichier est lu à `?v=empreinte`, dans le cache s'il y est (aucun nouveau téléchargement tant que le fichier n'a pas changé). `freshFetch` accepte un signal d'abandon facultatif, transmis par le chargement des tuiles. Quand la requête HEAD est impossible (autre site sans CORS), `fetch` simple comme avant.
- Nouveau test `tests/tuiles_cache.py` : une tuile remplacée sous le même nom avec une date ancienne, puis avec la date du jour, puis laissée telle quelle ; la page doit montrer le nouveau contenu et ne pas retélécharger une tuile inchangée.

- `verif_trad.py` sur le manuel et sur les procédures échouait après 1.15.190 (« code en ligne traduit ») : les noms de fichiers d'exemple du § 7.73 et du § 14 étaient traduits (nom de l'objet, nom du salon). Ils sont maintenant `OBJET.glb` et `SALON-modifie.glb` dans les deux langues, comme `NOM` ailleurs.
- Aucun changement de code. Les 4 erreurs du couple CHANGELOG existaient déjà avant la 1.15.190.

### 15/12/2026 : 1.15.190 - documents des lots 1.15.116 à 1.15.189
- Les documents avaient du retard depuis la 1.15.115. Écrits d'après le code et les tests du 15/12/2026, en français et en anglais.
- `docs/fr/MANUEL.md`, `docs/en/MANUAL.md` : § 3.4 (meshes vides, parties à une position aberrante), § 7.70 réécrit (déplacement libre avec U, pavé, molette et Alt + glisser, vol seulement en conduite), nouveaux § 7.72 (créateur, Effacer / Restaurer, fantôme, Élément, Importer GLB) et § 7.73 (Exporter objet, tuile et région : le fichier d'origine corrigé, fantôme conservé, remplacement du fichier), annexe 13.
- `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md` : § 10 (touches) et nouveau § 14 (modifier une région depuis la page, puis remplacer le GLB).
- `docs/fr/INDEX.md`, `docs/en/INDEX.md`, `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` : lignes et sections pour 1.15.116 à 1.15.190.
- `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md` : clés `Creator` et `noExport` de `NOM.config.json`, jusqu'ici non documentées.
- Aucun changement de code. Relevé en écrivant : la ligne d'état des tuiles est en français quelle que soit la langue de la page (`src/template.html`, `refreshTileStatus`) ; à traduire dans un lot suivant.

### 15/12/2026 : 1.15.189 - Exporter tout corrige le GLB d'origine ; l'état fantôme est conservé à l'export ; bouton affiché seulement après une modification
- Constat de Klaatou (région en GLB unique `2Worlds_City.glb`) : Exporter tout donnait 31,7 Mo pour un original de 11,5 Mo (reconstruction à plat, toutes les textures réencodées) ; l'état fantôme (collision seule) n'était écrit dans aucun export ; le bouton disait « Exporter tout (modifié) » même sans modification.
- `src/core.js` : `pickExportFull` corrige les octets du GLB d'origine (`monoPatchedGLB`, gardé dans `MONO.orig` pour le créateur) : nœuds effacés retirés, nœuds déplacés avec leur nouvelle transformation dans leur nœud d'origine, objets importés ajoutés sous un nœud englobant avec `extras.ref` ; noms, hiérarchie et textures non touchées restent identiques. Aides communes `glbAddImported` et `glbFinish` avec l'export de tuile.
- État fantôme : écrit en `extras.ghost = true` (retiré quand l'objet redevient solide) par l'export de tuile et par l'export complet, relu au chargement (`ghostFromFile`) : un fichier rechargé garde ses objets fantômes.
- `src/template.html`, `src/i18n/*.json` : Exporter tout affiche « Export en cours... » et se désactive pendant l'export, comme Exporter tuile ; le bouton s'appelle « Exporter région » et n'apparaît qu'après une modification du créateur (`viewer.edited` : déplacement, effacement, restauration, fantôme, import).
- Limites connues : l'original du GLB unique n'est gardé en mémoire que pour le créateur ; après Effacer, les maillages orphelins restent dans le binaire.
- `tests/menu_objet.py`, `tests/tuiles_objet.py` : export complet (effacé, déplacé, fantôme, importé, validateur 0 erreur), bouton occupé, bouton caché puis visible, fantôme relu du fichier, `extras.ghost` dans l'export de tuile, tests en tuiles du pavé, de la caméra libre et d'Effacer / Restaurer d'un objet importé.

### 15/12/2026 : 1.15.188 - Exporter tuile corrige le GLB d'origine de la tuile au lieu de le reconstruire
- Constat de Klaatou (Green Valley, tuiles) : la tuile exportée (36 Mo) doit remplacer le `T_1_0_0.glb` d'origine (21 Mo), mais elle était reconstruite à plat par `writeGLB` : plus de hiérarchie, de noms d'origine, d'`extras.ref` / `box`, et chaque texture ré-encodée en PNG (environ 250 encodages, plusieurs minutes en rendu logiciel). Mesuré sur ses deux fichiers : tous les maillages étaient à la même place, seules la structure et la taille différaient.
- `src/core.js` : `pickExportTile` relit le fichier de la tuile (`TL.src.buf`) et le corrige (`tilePatchedGLB`) : les nœuds dont l'`extras.ref` est effacé sont retirés de la scène (et du tableau des nœuds) ; les objets déplacés reçoivent leur transformation actuelle dans leur nœud d'origine (aussi les objets répartis sur plusieurs tuiles : chaque tuile a sa copie du nœud) ; les objets importés sont ajoutés sous un nœud englobant qui porte leur `ref`, leur `box` et leur transformation, seule partie qui passe par `writeGLB` (nouvelles `glbSplit`, `glbJoin`, `glbMerge`). Hiérarchie, noms, extras et images d'origine restent identiques octet pour octet ; les tableaux vides sont retirés.
- Limite connue : les maillages restés sans nœud après Effacer restent dans le binaire, le fichier ne rétrécit pas.
- `tests/tuiles_objet.py` : export avec un GLB importé, avec des objets déplacés (caisse, auto), après Effacer ; refs, noms, hiérarchie et images d'origine identiques, nœud englobant avec `ref`, indices cohérents, et gltf-validator si `GLTF_VALIDATOR` désigne un dossier avec `validate.js` (0 erreur).

### 15/12/2026 : 1.15.187 - Exporter tuile remarche quand la tuile contient un GLB importé ; Exporter tout masqué en tuiles
- Constat de Klaatou (Green Valley, tuiles) : Exporter tuile répond toujours « Export tuile impossible », modifiée ou non ; le bouton Exporter tout est affiché alors qu'il ne peut pas marcher en tuiles.
- Cause (console de Klaatou) : `TypeError: Converting circular structure to JSON` dans `pickExportTile`, à `tile.grp.clone(true)`. `importGLBFromFile` (`src/core.js`, 1.15.160) pose `userData.importedRoot = grp` sur chaque nœud du groupe importé, **y compris le groupe lui-même** : `grp.userData.importedRoot` vaut `grp`. `Object3D.copy` copie `userData` par `JSON.stringify`, qui échoue sur cette boucle. Tout clone d'un arbre contenant un objet importé échouait (export de tuile, d'objet, de région complète).
- `src/core.js` : `importedRoot` devient une propriété non énumérable (`Object.defineProperty`), invisible pour `JSON.stringify` ; la lecture ne change pas. Les clones ne la gardent pas, ce dont un export n'a pas besoin.
- `src/template.html` : le bouton Exporter tout est masqué en tuiles (`pickExportFull` refusait déjà avec `tiles`).
- `tests/tuiles_objet.py` : Exporter tuile avec un GLB importé dans la tuile (échoue avant, passe après).

### 15/12/2026 : 1.15.186 - en tuiles, un GLB importé est solide là où on le pose ; Rendre fantôme / solide agit sur lui
- Constat de Klaatou (1.15.185, œuf réexporté puis importé dans une autre région, en tuiles) : l'objet importé reste traversable, et Rendre fantôme puis Rendre solide ne change rien.
- Cause (`src/core.js`, `importGLBFromFile`, ligne de 1.15.143) : après l'import, `W.grid` était remplacée par une grille de collision **figée** de toute la scène (`buildCollisionGrid(model)` ; en tuiles, `model` est la racine des tuiles). Les tuiles, les objets déplacés et les fantômes ne passent que par la grille des tuiles : après un import, plus rien ne la remettait en place. L'objet importé, déplacé avec le pavé puis posé, n'était solide qu'à l'endroit de l'import, et un objet rendu fantôme ou solide ne changeait plus la collision. Le test de 1.15.184 ne déplaçait pas l'objet importé avant de le poser : il ne l'a pas vu.
- `src/core.js` : en tuiles, l'import refait la grille des objets déplacés (`mgridBuild`) et garde la grille des tuiles. Même classe : Retourner, Pivoter, Basculer, Rouler et Redresser de la bulle (1.15.150 à 1.15.163, appelables par `pickAct`) refaisaient la même grille figée ; ils passent par `regridRef` (1.15.184).
- `tests/tuiles_objet.py` : GLB importé, déplacé de 25 m avec le pavé puis posé : il arrête l'avatar à sa nouvelle place, plus à la place de l'import ; Rendre fantôme puis Rendre solide sur lui (en échec sur 1.15.185).

### 15/12/2026 : 1.15.185 - Exporter (objet seul) : orientation et échelle du monde gardées, objet centré ; normales de longueur 1
- Constat de Klaatou, sur `City-Egg.glb` exporté par le bouton Exporter depuis une autre région : l'œuf importé se comporte mal (taille, pose, collision). Mesuré dans le fichier : un seul nœud, `translation [-227.6, -22.08, 240.74]`, rotation nulle, échelle 1, et les 6 654 normales de longueur 0,5 (erreurs `ACCESSOR_VECTOR3_NON_UNIT` du validateur glTF).
- Cause (`src/core.js`) : `pickExport` donne au clone la position, la rotation et l'échelle de l'objet dans le monde, puis `writeGLB` annule le repère de sa racine (`premultiply(rootInv)`, déduplication de 1.15.133) avant de retirer le centre : l'objet perdait sa rotation et son échelle du monde (un objet redressé ressortait couché) et sortait décalé de moins le centre au lieu d'être centré. Les normales étaient recopiées telles quelles.
- `src/core.js` : `pickExport` passe à `writeGLB` un groupe neutre qui contient le clone : rotation et échelle gardées, objet centré, le bas à y = 0 (comportement voulu en 1.15.119). `writeGLB` écrit des normales de longueur 1 (export objet, tuile et complet). Exporter tout et Exporter tuile ne changent pas autrement (leur racine est déjà neutre).
- `tests/menu_objet.py` : export d'une caisse tournée (0,5 rad) et étirée (2, 1, 1) : rotation et échelle gardées, centrée, bas à y = 0, normales de longueur 1 (en échec sur 1.15.184).
- **Réexporter** l'œuf depuis sa région d'origine : le fichier actuel a déjà perdu son orientation.

### 15/12/2026 : 1.15.184 - bouton Rendre fantôme / Rendre solide ; en tuiles, un GLB importé n'est plus perdu avec sa tuile ; Effacer et Restaurer gardent la grille des tuiles
- Demande de Klaatou : un bouton « Rendre fantôme » dans la bulle (portes traversables, aspect inchangé) ; les objets importés semblaient traversables et doivent être solides par défaut ; tout cela aussi en tuiles.
- Objets importés : depuis 1.15.181, l'import ouvre le pavé et la pose refait la grille de collision ; mesuré ici sur 1.15.183, l'objet importé posé est déjà solide, en GLB unique comme en tuiles (le constat de Klaatou date d'avant 1.15.181). Défaut trouvé en vérifiant les tuiles (`src/core.js`, `importGLBFromFile`) : le GLB était ajouté à la tuile où se tient l'avatar ; quand cette tuile se décharge puis se recharge, l'objet importé disparaît (mesuré sur 1.15.183 : 0 mesh importé après un aller-retour de 600 m).
- `src/core.js` : un GLB importé en tuiles va dans le groupe des objets déplacés (`TL.moved`, jamais déchargé, grille `mgrid`) : il reste après le déchargement de sa tuile. Rendre fantôme (`ghostToggle`, ensemble `GHOST`, visite seule comme Effacer) : l'objet est ignoré par la grille de collision (`userData.ghost`), sans changer d'aspect (demande de Klaatou), toutes les copies chargées de la même référence, fantômes réappliqués quand une tuile se charge (`applyGhostTo`). `regridRef` refait les grilles touchées : GLB unique, toute la grille ; tuiles, les tuiles qui contiennent l'objet et les objets déplacés. Même classe : Effacer et Restaurer (1.15.128, 1.15.166) refaisaient en tuiles une grille non tuilée de toute la scène à la place de celle des tuiles ; ils passent par `regridRef`.
- `src/template.html` : bouton Rendre fantôme / Rendre solide dans la bulle (proche, porté, loin) ; messages d'Effacer et de Restaurer traduits (ils étaient en français en dur depuis 1.15.172), message d'effacement impossible traduit.
- Textes (fr, en, it, de, es) : `page.pick.ghost`, `page.pick.solid`, `page.carry.ghost`, `page.carry.solid`, `page.carry.delete`, `page.carry.restore`, `page.carry.deletefail`.
- Tests : `tests/menu_objet.py` (fantôme : traversable, aspect inchangé, bouton Rendre solide ; solide de nouveau) ; `tests/tuiles_objet.py` (fantôme puis solide en tuiles ; GLB importé posé qui arrête l'avatar et reste après le déchargement de sa tuile, en échec sur 1.15.183) ; `tests/prendre_objet.py` (GLB importé posé solide).
- Limite : comme Effacer, le fantôme ne dure que la visite et n'est pas partagé avec les autres visiteurs.

### 15/12/2026 : 1.15.183 - pavé : roulis (15° ou 1° en précis), le troisième axe de rotation
- Demande de Klaatou : il manquait un axe de rotation. Le pavé avait le lacet (tourner, Pivoter) et le tangage (Basculer, Retourner) ; il manquait le roulis.
- `src/core.js` : `moveFlip(angle, fwd)` tourne autour de l'axe avant de la caméra quand `fwd` est vrai (roulis), autour de l'axe droite sinon (tangage), centre en place ; `moveRoll` : 15 degrés ou 1 en précis.
- `src/template.html` : boutons ↶ (roulis gauche) et ↷ (roulis droite) sur la ligne de Pivoter ; libellés 15° ou 1° selon Précis.
- Textes (fr, en, it, de, es) : `page.move.tiltf` et `page.move.tiltb` nomment le tangage ; nouveaux `page.move.rolll`, `page.move.rollr`.
- `tests/prendre_objet.py` : roulis en précis (1 degré, sans tangage) et hors précis (15 degrés, centre en place).

### 15/12/2026 : 1.15.182 - pavé : basculer (15° ou 1° en précis) ; la molette reste à la caméra ; caméra libre : Alt + glisser autour de l'objet
- Demande de Klaatou (après 1.15.181) : en caméra libre on ne peut pas tourner autour de l'objet, la molette tournant l'objet ; il manque la rotation sur l'autre axe, Retourner n'ayant pas de mode précis.
- `src/core.js` : la molette ne tourne plus l'objet en main (branche de 1.15.17 retirée) : elle règle la caméra comme sans objet. Alt + glisser en caméra libre tourne autour du centre de l'objet en déplacement libre (`CARRY.cyOff`, hauteur du centre au-dessus du pivot, notée à la prise et à chaque nouvelle base), autour de l'avatar sinon. `moveTilt` : bascule autour de l'axe droite de la caméra, 15 degrés ou 1 en précis, centre en place (même calcul que Retourner). `camPos` : position de la caméra (tests).
- `src/template.html` : boutons ⤵ (basculer vers l'avant) et ⤴ (vers l'arrière) avec Retourner, Pivoter sur une ligne ; libellés 15° ou 1° selon Précis.
- Textes (fr, en, it, de, es) : `page.carry.take`, `page.help.take`, `page.move.tip` (plus de molette pour tourner ; Alt + glisser) ; nouveaux `page.move.tiltf`, `page.move.tiltb`.
- `tests/prendre_objet.py` : rotation par les boutons (la molette ne tourne plus l'objet), basculer en précis (1°) et hors précis (15°), Ctrl + molette sans effet sur l'objet, Alt + glisser autour de l'objet en caméra libre.

### 15/12/2026 : 1.15.181 - U = déplacement libre par pavé (l'objet ne suit plus l'avatar), Ctrl : 1 cm et 1°, pavé ouvert à l'import
- Demande de Klaatou : remplacer l'accroche de l'objet à l'avatar par un pavé de déplacement (l'accroche ne reste que pour la conduite J), rotation précise au degré avec Ctrl, caméra libre pendant le déplacement, pavé ouvert à chaque import de GLB ; l'œuf importé restait bloqué par le décor alors que le placement doit être libre, même enfoncé dans le décor.
- Cause du blocage (`src/core.js`, `carryTick`) : l'objet pris était placé par rapport à l'avatar (`W.pos`) ; il ne pouvait aller que là où l'avatar marche, et le mode précis de 1.15.126 gardait ce décalage.
- `src/core.js` : U, Prendre et la fin d'un import ouvrent le **déplacement libre** (`CARRY.free`, centre `fx` / `fz`, hauteur du pivot `fy`) : flèches / ZQSD et Page Haut / Page Bas (ou Espace / C) bougent l'objet seul, dans le regard de la caméra, 1 m/s (Maj : 3 m/s), sans collision ni sol (il peut s'enfoncer) ; l'avatar reste sur place. **Ctrl** ou **Précis** : 1 cm par appui (`MOVE_DIR`, `moveStep`) ; molette : 15 degrés par cran, **1 degré** avec Ctrl ou Précis, autour du centre. Retourner : demi-tour autour de l'axe droite de la caméra, centre en place (`moveFlip`, puis `carryRebase`). Caméra libre : les touches bougent la caméra, l'objet reste. J sur un objet en déplacement libre : nouvelle base à sa place actuelle (`carryRebase`), puis conduite comme avant. Le vol avec un objet porté en U et son tangage disparaissent (la conduite J les garde). Nouvelles entrées de `viewer` : `moving`, `movePrecise`, `moveStep`, `moveTurn`, `moveFlip`, `movePivot`, `moveBy` (coordonnées du monde).
- `src/template.html` : pavé `#movePad` à droite, à part de la bulle (la bulle se ferme quand il s'ouvre ; ses boutons gardent leurs clics, aucun écouteur sur le document) : tourner ±15° (±1° en précis), flèches, Monter, Descendre, Retourner, Pivoter, Précis, Caméra libre (retour à la vue d'avant à la fermeture), Poser ; appui maintenu répété. Bulle : Retourner, Pivoter et Précis retirés (ils sont dans le pavé).
- Textes (fr, en, it, de, es) : `page.carry.take`, `page.help.take` (et `.nofly`) décrivent le pavé ; nouveaux `page.move.title`, `page.move.up`, `page.move.down`, `page.move.precis`, `page.move.cam`, `page.move.tip`.
- Tests : `tests/prendre_objet.py` (déplacement libre, objet enfoncé sous le sol, pavé, Précis et Ctrl au cm et au degré, Retourner, Pivoter, caméra libre, Poser, import d'un GLB ouvert dans le pavé et enfoncé ; le vol en U et la troisième personne accrochée retirés) ; `tests/menu_objet.py` et `tests/tuiles_objet.py` : bulle actuelle (Effacer, Element, Exporter) et déplacement par `moveBy`.
- Les autres visiteurs voient le déplacement en direct, comme avant (message `obj` de la présence) ; le serveur ne garde pas la position : un visiteur qui arrive après voit l'objet à sa place d'origine ; un GLB importé n'est vu que par celui qui l'importe. Documents (manuel § 7.70) : lot suivant.

### 15/12/2026 : 1.15.180 - Ctrl+C copie de nouveau le texte de l'aide
- Constat (suite complète sur 1.15.179, ici) : test `v34` rouge, « Ctrl+C n'est pas intercepté (copie possible) » ; vert sur 1.15.118.
- Cause : 1.15.126 (déplacement précis avec Ctrl) a retiré `e.ctrlKey` de la garde de l'écouteur des touches de déplacement (`src/core.js`) ; C (descendre) étant une touche de déplacement, Ctrl+C recevait `preventDefault` et la copie ne marchait plus.
- `src/core.js` : la garde laisse passer Ctrl+C seulement ; Ctrl + flèches et Ctrl + ZQSD gardent le déplacement précis (en précis, monter et descendre se font avec Page Haut / Page Bas, C n'y sert pas).

### 15/12/2026 : 1.15.179 - `carryName` rétablie : plus de « carryName is not defined » (Pris, Posé, Effacer, J, Retourner)
- Constat (tests `menu_objet` lancés sur `main` 1.15.178) : `ReferenceError: carryName is not defined` dès qu'un objet est pris ; `eslint` (`no-undef`) trouve 6 appels sans définition : `deleteNode` (Effacer), `carryDisplayName`, montage J, Retourner, descente (`driveStop`), et le getter `carrying` de la page.
- Cause : la seule définition, `const carryName = n => (n.userData && n.userData.name) || n.name || '?';` (1.15.16), a disparu dans le commit 1.15.172 (`f87544b`), avec la réécriture de la ligne `carryNodeOf` juste au-dessus. 1.15.173 a retiré une autre ligne, `const carryName = …` locale de 1.15.151 (une chaîne, pas une fonction), en croyant qu'elle masquait une fonction qui n'existait plus. Conséquences constatées par Klaatou depuis : pas de message Pris / Posé, Effacer cache l'objet puis plante avant de renvoyer l'état (pas de bouton Restaurer), J plante au montage.
- `src/core.js` : ligne rétablie telle quelle, juste après `carryNodeOf`. Les autres noms que signale `eslint` (`C`, `isCreator`, `isCreatorDev`, `n`, `restoreDeleted`…) sont tous gardés par `typeof` : code mort, sans plantage, laissé tel quel dans ce lot.
- `src/core.js` : trois commentaires de 1.15.119, 1.15.125 et 1.15.134 écrivaient sans accent le nom de la région d'essai ; test `modulaire` rouge (« aucun nom de région écrit dans la coquille », même cause qu'en 1.15.111) ; accent remis.
- Non fait dans ce lot : `tests/menu_objet.py` attend encore l'ancienne bulle (sans Effacer, Élément, Retourner, Pivoter, Exporter) ; à mettre à jour dans le lot suivant.

### 14/12/2026 : 1.15.178 - tentative de correction restauration/placement (ÉCHEC) (GPT)

- Le patch a tenté de conserver la racine sélectionnée lors de l'effacement et de corriger les coordonnées de pose en mode Créateur.
- Résultat rapporté par Klaatou : comportement identique ; restauration toujours non fiable et objet importé toujours bloqué lors de la pose basse.
- Ces deux problèmes restent ouverts. Le prochain diagnostic doit repartir du diff réellement appliqué et du chemin d'exécution dans la page.

### 14/12/2026 : 1.15.177 - tentative de repiquage des objets effacés (ÉCHEC) (GPT)

- Le patch a mémorisé les nœuds effacés et tenté de les repiquer à leur ancienne position.
- Résultat rapporté : le comportement reste intermittent ; le menu U/J reste parfois affiché et le menu Restaurer n'apparaît pas de façon fiable.
- Ne pas considérer la restauration comme corrigée.

### 14/12/2026 : 1.15.176 - messages de prise/pose rétablis ; autres corrections non validées (GPT)

- Klaatou confirme le retour des messages de prise et de pose après application du patch.
- Les changements proposés pour l'effacement/restauration et la pose de l'import n'ont pas résolu les problèmes observés. Ne pas les présenter comme fonctionnels.
- Les sources et le build issus de ce lot restent à vérifier dans le checkout local avant commit.

### 14/12/2026 : 1.15.174 - REVERT clic _hideOutside, menu de nouveau visible

- Revert de l'ajout clic de 173 : on enlève les deux document.addEventListener('click', _hideOutside, ...) dans template.html, retour à pointerdown seul comme 172.
- Cause : le listener clic de l'ancien show() restait en attente quand la bulle se cachait par timeout. Au clic suivant, le clic canvas rouvrait via doPick, puis le vieux clic document recachait aussitôt. Menu qui clignote puis plus de menu.
- On garde 173 pour shadowing carryName et Effacé / Restauré.
- git add corrigé : src/template.html VERSION dist/ VERSIONS.json, dist/ est bien commité avec ce lot. On s'arrête là.

### 14/12/2026 : 1.15.173 - Fix Pris shadowing carryName + menu clic ailleurs + Effacé / Restauré

- src/core.js : on supprime la ligne 4586 const carryName = (PICK && PICK.node && PICK.node.name) ? ... : '' qui shadowait la fonction carryName. carryName(node) ligne 4606 plantait en TypeError, onCarry('take') jamais appelé, pas de message Pris, bulle restée ouverte après Prendre.
- src/template.html onCarry 2074 : Efface devient Effacé, Restaure devient Restauré. La vraie ligne avant 173 disait Efface / Restaure, infinitif, pas Effacé / Restauré.
- src/template.html _hideOutside 2364 : écoute aussi clic, pour fermer après réouverture par doPick.
- Raté de ce lot : l'ajout clic tue le menu suivant, voir 174. dist/ non commité dans ce lot, git add trop étroit.

### 14/12/2026 : 1.15.172 - FIX menu sur vraies lignes : menu permanent + messages + Effacer -> Restaurer

- Vrai code trouvé dans les dumps : le menu U/J n'est pas un #pickMenu séparé, c'est #nameTag .pickActs (template.html). show() en 2329-2364, onCarry en 2074, bt.onclick en 2346.
- Correction 1 - onCarry 2074 : il ne connaissait pas delete / restore, donc toast('') = pas de message. Ajout delete : 'Effacé : ' + nom, restore : 'Restauré : ' + nom.
- Correction 2 - bt.onclick 2346 : Effacer ne montrait Restaurer que si pickAct('delete') renvoyait un état. S'il renvoyait null, la bulle se fermait. Maintenant Effacer force l'état deleted, donc le bouton Restaurer apparaît à tous les coups.
- Correction 3 - show 2363 : auto-masquage seulement sans boutons (if (!acts)). Avec boutons, ça restait ouvert jusqu'à un clic ailleurs qui n'arrivait jamais depuis 139-163. Maintenant auto-masquage après 7 s même avec boutons, plus pointerdown hors bulle qui ferme la bulle.
- Test attendu : clic objet -> Prendre -> message Pris, Poser -> message Posé, Effacer -> bouton Restaurer, clic ailleurs -> bulle qui se ferme. Pas de pavé, pas de croix, pas de polling.

### 14/12/2026 : 1.15.171 - REVERT : on vire tous les pavés 164-170, retour au menu U/J d'origine

- Constat de Klaatou : pavé flèches transparent, clics qui traversent vers le menu U/J dessous, menu impossible à fermer, toujours pas de messages prise / pose, Effacer toujours pareil.
- Cause : pavé 170 z-index sous le menu, clics qui traversent, stopPropagation en capture qui bloque le pointerdown du document qui masquait le menu auto. Pavés 164-170 ont cassé le masquage auto, les messages onCarry, Effacer -> Restaurer.
- Correction : on vire tous les pavés / toasts / polling / croix 164-170, on vire carryMoveBy 164-170, retour au menu U/J d'origine masquage auto + messages onCarry. Plus de pavé.
- Limite : 139-163 ont aussi touché le menu, donc le revert 164-170 seul ne suffit pas. Menu permanent + messages manquants à réparer sur le vrai code du menu (voir 1.15.172).

### 14/12/2026 : 1.15.170 - Pavé séparé + croix X + restauration z-index (RATÉ)

- Pavé flèches séparé du menu U/J, avec croix de fermeture, z-index restauré.
- Constat de Klaatou : pavé transparent, clics qui traversent vers le menu U/J dessous, menu impossible à fermer, toujours pas de messages prise / pose, Effacer toujours pareil.
- Cause : pavé z-index sous le menu, clics qui traversent, stopPropagation en capture qui bloque le pointerdown du document qui masquait le menu auto.
- Ce lot fait partie de la série pavés 164-170 qui a cassé le masquage auto, les messages onCarry, Effacer -> Restaurer. Revert en 1.15.171.

### 14/12/2026 : 1.15.169 - REPAIR : pavé flèches DANS le menu U/J, pas en div séparé

- Constat de Klaatou : le pavé flèches apparaît au clic mais n'a pas d'effet, s'efface dès qu'on clique sur un de ses boutons, le menu U/J reste toujours visible, Effacer a toujours le même comportement.
- Cause : les pavés 164/165/167/168 étaient des div fixes séparés, hors du menu. Un clic sur un bouton du pavé déclenchait le pointerdown global qui efface la sélection avant le stopPropagation du clic, donc la sélection s'effaçait, le menu se cachait, le pavé se cachait. Le pavé et le menu se battaient.
- Correction : on vire TOUS les pavés séparés 164/165/167/168 + toasts + polling, on insère le pavé DANS le menu lui-même (après Retourner), avec stopPropagation sur pointerdown + mousedown + clic. Il partage le afficher / cacher du menu, donc un clic sur une flèche déplace l'objet et le menu reste visible. J reste Conduire, pas Descendre.
- Limite : Effacer -> Restaurer dépend toujours du vrai code du menu. Si Effacer ne bascule pas sur Restaurer après ça, coller le vrai dump du menu, correction sur le vrai code, plus de devinette.

### 14/12/2026 : 1.15.168 - pavé en bas à gauche, synchro sur vrai CARRY, J = Conduire, bypass Créateur robuste

- Constat de Klaatou (capture) : oeuf 17 x 16 x 8,6 m, menu Prendre (U) / Conduire (J), pavé centré sur le menu, clics qui traversent, pavé qui dit Poser alors que l'objet n'est pas pris.
- Correction : pavé en bas à gauche, clic stopPropagation, pavé synchro sur texte du menu Prendre -> Poser (pas sur touche U seule), J renommé Conduire, isCreator168() teste window.__CREATOR, C.creator, cfg.Creator, isCreator() fonction, isCreator booléen, isCreatorDev().
- Résultat : le pavé s'effaçait toujours au clic (pointerdown avant clic), corrigé par 1.15.169.

### 14/12/2026 : 1.15.167 - SECOURS : Restaurer flottant + pavé flottant + Créateur passe à travers tout

- Correction : deleteNode sauve window.__lastDeletedRef, bouton orange Restaurer flottant qui le scrute, pavé qui bascule sur touche U, carryTake limit = 1e9 pour Créateur, carryPlace pose directe pour Créateur.
- Résultat : pavé qui ment (Poser alors que le menu dit encore Prendre), pavé superposé au menu, clics qui traversent. Remplacé par 1.15.168 / 1.15.169.

### 14/12/2026 : 1.15.166 - REPAIR : on vire pavé / polling 164/165, retour au menu U/J/Effacer/Restaurer qui marchait

- Correction : on vire __CARRY_STATE165, on vire les divs pavés, restoreDeleted groupe + mesh, deleteNode sans importedTop.
- Résultat : menu toujours visible, Effacer ne bascule toujours pas sur Restaurer. Cause racine : divs pavés séparés, corrigée par 1.15.169.

### 14/12/2026 : 1.15.165 - pavé + message via polling __CARRY_STATE165, fusion masquée en tuiles

- Correction : carryTake/carryDrop posent window.__CARRY_STATE165, pavé qui le scrute toutes les 200 ms, fusion masquée en tuiles.
- Bug du patch lui-même : fonctions en 1 ligne, insertion avant la fonction au lieu de dedans, corrigé en test, puis toujours raté parce que le polling ne connaît pas le vrai CARRY. Remplacé par 1.15.166 REPAIR.

### 14/12/2026 : 1.15.164 - pavé flèches via window.onCarry

- Tentative : pavé via window.onCarry, messages via onCarry('take'/'drop').
- Bug : dans template.html onCarry est un callback local passé à core.js, pas window.onCarry, et le template ne gère que delete / taken / tooBig, pas take / drop. Donc pas de pavé, pas de message. Remplacé par 1.15.165.

### 14/12/2026 : 1.15.163 - case fusion re-cliquable en tuiles (mauvais)

- Constat : fusion devenue cochable en tuiles, question si elle a un effet en tuiles.
- Tentative : rendue cochable, mais elle n'a aucun effet en tuiles. Annulée en 1.15.165/1.15.166 : masquée en tuiles.

### 14/12/2026 : 1.15.162 - Effacer / Restaurer objet importé entier, fusion masquée, enfoncement Créateur

- Tentative : deleteNode utilise importedTop, restoreDeleted rallume groupe + meshes, carryPlace bypass sol Créateur.
- Bug : importedTop changeait la ref, donc Restaurer ne retrouvait plus les objets normaux. Annulée en 1.15.166.

### 14/12/2026 : 1.15.161 - Basculer / Rouler / Redresser pour objets importés

- Ajout : contrôles Basculer / Rouler / Redresser pour objets importés.

### 14/12/2026 : 1.15.160 - objet importé comme objet unique, clic sur couverture / ombre sélectionne tout

- Correction : clic sur sous-élément sélectionne importedTop.

### 14/12/2026 : 1.15.159 - import GLB : vrai pivot + rotation sur autre axe

- Correction : pivot au vrai centre, rotation sur autre axe.

### 14/12/2026 : 1.15.158 - import GLB : pavé flèches pour objet pris par U (première tentative)

- Première tentative de pavé flèches, div séparé, n'a pas tenu.

### 14/12/2026 : 1.15.157 - REVERT vers 1.15.153, vitesse / qualité restaurées

- Constat : après 1.15.154-1.15.156, chargement très lent, image dégradée / crénelée avec rendu lumière activé.
- Correction : retour à 1.15.153, rendu lumière désactivé, chargement 2 s, bonne image. Ne pas changer config.json pour retina / antialias.

### 14/12/2026 : 1.15.156 / 1.15.155 / 1.15.154 - corrections import qui ont cassé chargement / clic / FINE / carryName

- Tentatives qui ont cassé le chargement / clic, annulées par 1.15.157.

### 14/12/2026 : 1.15.153 - import GLB : corrections carryNodeFine / FINE / carryName

- Correction : erreurs carryNodeFine, FINE, carryName.

### 14/12/2026 : 1.15.152 - 1.15.150 - import GLB : messages prise / pose, brouillons pavé flèches

- Brouillons messages prise / pose et pavé flèches, n'ont pas tenu.

### 14/12/2026 : 1.15.149 - 1.15.145 - import GLB : couverture / ombre, orientation, Retourner

- Corrections : objet importé comme objet unique, orientation oeuf, Retourner a marché une fois.

### 14/12/2026 : 1.15.144 - 1.15.140 - import GLB : premières corrections

- Premières corrections import GLB, J gardé, objet placé dans la région, inclus dans export tuiles + mono-GLB.

### 14/12/2026 : 1.15.139 - import GLB depuis la page visite

- Demande : import GLB depuis la page visite, placer dans la région, inclus dans export tuiles + mono-GLB, J gardé.

### 14/12/2026 : 1.15.138 - export textures : correction emissiveMap, validé dans Blender

- Correction : emissiveMap, textures revenues, validées dans Blender.

### 14/12/2026 : 1.15.137 - sauté

- Sauté.

### 14/12/2026 : 1.15.136 - export textures : correction multi-matériaux

- Correction : export multi-matériaux.

### 14/12/2026 : 1.15.135 - export textures : debug

- Debug export.

### 14/12/2026 : 1.15.134 - export textures : multi-matériaux

- Correction : multi-matériaux.

### 14/12/2026 : 1.15.133 - export GLB : déduplication writeGLB

- Correction : déduplication writeGLB.

### 14/12/2026 : 1.15.132 - tuiles : indicateur + export tuiles

- Correction : indicateur de tuile quand sur tuile modifiée, tour des tuiles modifiées.

### 14/12/2026 : 1.15.131 - Créateur=True + point rouge + bulle

- Correction : NOM.config.json Creator=True débloque les fonctions créateur, point rouge clignotant en haut à gauche, bulle au survol pour retirer en production.

### 14/12/2026 : 1.15.130 - export GLB complet, déplacements U + suppressions visite

- Correction : export GLB complet avec déplacements U + suppressions visite, créateur seulement.

### 14/12/2026 : 1.15.129 - 1.15.126 - changelog + reprise

- Changelog 1.15.126-1.15.138, mise à jour REPRISE.md.

### 13/12/2026 : 1.15.138 - export tuile / objet : emissiveMap, textures blanches corrigées

- Constat de Klaatou : l'export de tuile avait l'air OK dans la page, mais dans Blender rochers / arbres / bois sortaient blancs, alors que les textures étaient dans le fichier. F12 montrait presque tous les mats texturés en `col 0,0,0,1 map true emi ffffff emiI 1`, les sans texture en `emi 000000`.
- Cause, dans `src/core.js`, `writeGLB` : en glTF, quand un matériau a une `emissiveTexture`, `emissiveFactor` vaut `[1,1,1]` par défaut. Les GLB d'origine OpenSim ont `emissiveMap` = même image que `map`. L'export recopiait `emissive` = blanc mais oubliait `emissiveMap`. Dans le GLB exporté : émissive blanc pur, sans texture pour la moduler -> tout lavé en blanc, même si `baseColorTexture` était là.
- Correction, dans `src/core.js` : `items` porte aussi `emissiveMap` + `emissive * emissiveIntensity` (bake). `imgBytes` convertit aussi les images `emissiveMap` (même objet image que `map` -> même index de texture, pas de doublon). Clef `matMap` inclut l'index émissif, `mDef` écrit `emissiveTexture` quand il y en a une. Sécurité : si `emissiveMap` existe mais sans index, `emissiveFactor` est forcé à `[0,0,0]` au lieu de blanc. Log F12 : ajout `emiMap true/false`.
- Vérifié par Klaatou : tuile ré-ouverte dans Blender, textures revenues (rochers, bois). F12 montre maintenant `emi ffffff emiI 1 emiMap true` sur les mats texturés.
- Vocabulaire : geo = géométrie (positions, normales, UV, indices), mat = matériau (couleur base, métal / rugosité, émissive, alpha), image = image de texture (octets PNG).

### 13/12/2026 : 1.15.137 - NON PUBLIÉ, sauté

- Prévu : garde-fou global + toast immédiat sur export de tuile, pour bloquer un 2e clic.
- Sauté : en 1.15.136 le bouton passe déjà en `Export en cours...` et reste désactivé, donc le garde-fou en plus n'était pas utile. Numéro gardé vide pour ne pas faire de trou.

### 13/12/2026 : 1.15.136 - export tuile : émissive + COLOR_0, logs lisibles, anti double-clic

- Correction, dans `src/core.js`, `writeGLB` : `emissiveFactor` exporté (était perdu), couleurs de sommets `COLOR_0` exportées quand la géométrie a un attribut `color` (étaient perdues). Clef `matMap` + clef `geoMap` incluent émissive et `COLOR_0`, donc deux meshes qui ne diffèrent que par l'émissive ou la couleur de sommets ne partagent plus un seul matériau / une seule géométrie.
- Logs, en F12 : format lisible, `col r,g,b,a` au lieu de `Array(4)`, plus `emi` (hex), `emiI`, `metal`, `rough`, `COLOR_0 true/false`. Logué seulement quand utile (avec texture + `COLOR_0` ou émissive non noire, ou sans map).
- Anti double-clic, dans `src/template.html` + `src/core.js` : bouton export tuile désactivé + texte `Export en cours...` pendant l'export, réactivé en `finally`. `pickExportTile` a un garde-fou `_exportTileBusy`.
- Vérifié par Klaatou : export de tuile OK avec toutes les textures, le bouton passe bien en `Export en cours...`.

### 13/12/2026 : 1.15.135 - export tuile / objet : logs de debug

- Correction, dans `src/core.js`, `writeGLB` : log F12 par groupe de matériau, `[export] mat <nom> color <col> map true/false img <LxH> groups <n> matIdx <i>`, variante `no-map`. Si une texture est présente, `col` est forcé à blanc `[1,1,1,opacité]` pour qu'un `baseColor` noir n'assombrisse pas la texture.
- But : voir, pour chaque mesh, s'il a une texture, sa taille, et s'il est découpé par groupes, pour diagnostiquer le bug des textures manquantes (voir 1.15.134 / 1.15.136 / 1.15.138).

### 13/12/2026 : 1.15.134 - writeGLB multi-matériau par groupes

- Constat : un mesh à plusieurs matériaux (ex : une boîte à 6 faces, une lionne) sortait tout noir ou avec une seule texture.
- Cause, dans `src/core.js`, `writeGLB` : un mesh = un matériau, le premier seulement. Les autres groupes / matériaux étaient jetés.
- Correction : découpage par `geometry.groups` (`{start, count, materialIndex}` sur les indices). Une entrée `items` par groupe, avec son propre matériau (`map`, `col`, `metal`, `rough`, `transparent`, `opacity`, `alphaTest`). Même TRS pour tous les groupes du même mesh. Sans groupes -> un seul groupe pour tout le mesh.
- Vocabulaire : geo = géométrie, mat = matériau, image = image de texture. Un groupe = une tranche du tampon d'indices qui utilise un seul matériau.

### 13/12/2026 : 1.15.133 - writeGLB dedup, TRS par noeud, partage geo / mat / image - 69 Mo -> 9,5 Mo

- Constat de Klaatou : `Nebadon_Large_Structures.glb` d'origine 4,90 Mo, premier export complet 68,76 Mo, Blender blanc / ne répond plus. Disque `C:` à 0,15 Go libre.
- Cause, dans `src/core.js`, `writeGLB` : matrice monde bakée dans chaque sommet, une géométrie + un matériau + une copie d'image par mesh, même quand identiques.
- Correction : plus de matrice monde bakée, chaque noeud exporte son TRS (translation / rotation / échelle). Dedup par contenu : geo partagée quand positions + indices + UV + normales identiques, mat partagé quand `col` + `metal` + `rough` + `transparent` + `opacity` + `alphaTest` + index de texture identiques, image partagée quand même objet image (une seule conversion PNG). 24721 matériaux -> 78 dans le cas testé.
- Vérifié par Klaatou : export 9,53 Mo, environ le double de l'original, acceptable, s'ouvre dans Blender.
- Vocabulaire : geo = géométrie, mat = matériau, image = image de texture (octets PNG). Dedup = une seule copie dans le fichier, plein de meshes qui pointent dessus.

### 13/12/2026 : 1.15.132 - tuiles : indicateur tuile modifiée non enregistrée + export tuile seule

- Demande de Klaatou : quand on est sur une tuile modifiée non enregistrée, l'afficher, pour ne pas rater une modif en marchant vers les tuiles voisines. Avertir si les modifs touchent d'autres tuiles et ne seraient pas enregistrées.
- Correction : indicateur d'état de tuile (modifiée / non enregistrée) dans la page, rafraîchi en marchant. `Exporter tuile` n'exporte que la tuile courante (avec ses déplacements U / suppressions), pas toute la région. Avertissement si les modifs en cours touchent d'autres tuiles.

### 13/12/2026 : 1.15.131 - Creator=True dans NOM.config.json débloque créateur sans clef de salon

- Demande de Klaatou : fonctions créateur sans la clef de salon, pour le travail local.
- Correction : si `NOM.config.json` a `Creator: true`, les fonctions créateur sont débloquées sans la clef de salon. Point rouge clignotant en haut à gauche + bulle au survol qui prévient de le retirer en production. `NOM.config.json` n'est jamais commité, il va seulement dans un dossier de site, pas dans le dépôt Web_3D.
- Sécurité : en production, ne pas laisser `Creator=True` activé.

### 13/12/2026 : 1.15.130 - export GLB complet, créateur seul + fix // onWalk

- Demande de Klaatou : export GLB complet créateur seul, avec déplacements U et suppressions.
- Correction, dans `src/core.js` : `pickExportFull` exporte toute la région (avec déplacements U / suppressions appliqués) en un seul GLB. Créateur seul, reconnu par la clef de salon retenue par le navigateur, pas par le serveur de présence. Aussi corrigé un commentaire `//` au milieu d'une ligne `onWalk` (cassait la ligne).

### 13/12/2026 : 1.15.129 - mode Élément générique

- Demande de Klaatou : générique partout, pas seulement `Club_House.glb`. Aussi pour le déplacement U, pas seulement la suppression.
- Correction : le mode Élément sélectionne un seul élément dans un objet trop gros (ex : une porte dans une maison), partout, pour le déplacement U et pour la suppression. Plus de liste d'objets en dur.

### 13/12/2026 : 1.15.128 - suppression temporaire, visite seule

- Demande de Klaatou : permanence en option d'abord, puis seulement suppression temporaire visite seule, comme les déplacements U. Pas de `NOM.config.json`, pas de téléchargement, pas de modif de GLB pour l'instant.
- Correction : la suppression cache l'objet pour la visite seulement. Il revient au rechargement / départ. Aucun changement permanent.

### 13/12/2026 : 1.15.127 + 1.15.126 - déplacement précis de l'objet porté, Ctrl + flèches / lettres, pas de 1 cm

- Demande de Klaatou : objet attrapé en U déplacé point par point. Shift c'est courir, donc utiliser Ctrl à la place. Pas de 1 cm, pas 5 cm.
- Correction : mode précis pour l'objet porté, `Ctrl` + flèches / lettres, pas de 1 cm. Bouton `Précis` dans la page. Marche aussi sur le sous-élément sélectionné (voir 1.15.129).

### 13/12/2026 : 1.15.133 - Export GLB dedup, Blender ne plante plus

- Constat de Klaatou : GLB d'origine 4,9 Mo, exporte apres un immeuble supprime 68,7 Mo, Blender blanc, ne repond plus. `Dump-GLB-Stats.py` : origine 4818 nodes, 397 meshes, 78 materiaux, 23 images ; exporte 24721 nodes, 24721 meshes, 24721 materiaux, 342 images, bin 44,5 Mo.
- Cause, dans `src/core.js`, `writeGLB` : il bakait la matrice monde dans chaque sommet (`pos.applyMatrix4(m)`), donc 2 fois la meme fenetre a 2 endroits devenaient 2 geometries differentes, impossibles a partager. Et il creait 1 materiau + 1 mesh + 1 node par mesh, sans dedupliquer.
- Ce que ca veut dire, geo / mat / image : **geo, la forme** (sommets, triangles, exemple la forme d'une fenetre, d'un mur, d'un toit ; 397 formes pour 4818 objets, la meme fenetre sert pour 100 immeubles, elle ne doit etre ecrite qu'une fois) ; **mat, la peinture** (couleur, metallique, rugosite, transparent ou pas, et quelle texture il utilise ; 78 peintures pour 4818 objets) ; **image, la texture** (le fichier image lui-meme ; 23 images pour 78 peintures, la meme image de brique sert pour plusieurs peintures).
- Correction : on ne bake plus la position dans la forme. La forme reste a sa place d'origine, et c'est le noeud qui dit `translation / rotation / scale` : « mets cette fenetre la-bas ». On partage : meme forme = ecrite une fois, meme peinture = ecrite une fois, meme image = ecrite une fois (image dedupliquee par objet image, pas par objet texture).
- Resultat : Nebadon 24721 meshes / 24721 materiaux / 342 images -> ~397 meshes / ~78 materiaux / ~23 images. 68,7 Mo -> 9,53 Mo avec un immeuble en moins. Il reste plus gros que les 4,9 Mo d'origine parce que les textures sont re-encodees en PNG et qu'il n'y a pas de compression Draco / meshopt, mais Blender l'ouvre. Disque plein (0,15 Go libre) aussi constate pendant le test : `gltfpack -vpf` en `ENOSPC`, Blender sans place pour ses temporaires.

### 13/12/2026 : 1.15.132 - Tuiles : indicateur tuile modifiee non enregistree + export tuile seule

- Demande de Klaatou : en tuiles, savoir quand on est sur une tuile modifiee non enregistree, et pouvoir marcher vers les tuiles voisines pour les verifier, avec un avertissement si les modifs touchent d'autres tuiles et ne seraient pas enregistrees.
- Correction : `tileMods()` / `tileStatus()` dans `src/core.js` (effaces = noeuds `visible = false` dans leur tuile avec `ref` dans `DELETED`, deplaces = `TL.movedRefs` + `movedTiles`), bandeau `#tileStatus` dans `#bar` rafraichi toutes les 800 ms : « Tuile tile_0_0 - modifiee, non enregistree (2 effaces, 1 deplace) » en orange, « enregistree » en vert apres export, « rien a enregistrer » sinon, plus « Ailleurs non enregistrees : tile_0_1 (1 efface) ».
- Bouton `Exporter tuile` : createur seul, tuiles seules, visible quand on marche. Il clone la tuile ou on est telle quelle, deja en coords monde (`grp = gltf.scene`, ajoute tel quel sous `TL.root`), prune les `DELETED`, rajoute les prims de `TL.moved` qui ont cette tuile dans `movedTiles`, `writeGLB(clone, 0,0,0)`, fichier `tile_0_0-modifie.glb` a remplacer. Il memorise un snapshot `SAVED_TILE_MODS` pour dire si la tuile est encore modifiee apres.
- Correction dans le patch : `//` au milieu de la ligne `onWalk` + `await` dans une fonction non `async` auraient re-commente le `};` et re-bloque sur `Chargement...` comme en 1.15.130. Passe en `/* ... */` + appel synchrone.

### 13/12/2026 : 1.15.131 - Creator=True dans NOM.config.json debloque createur sans clef salon

- Demande de Klaatou : `Creator=True` dans `NOM.config.json` doit debloquer le createur sans serveur de presence, avec un point rouge clignotant en haut a gauche et une bulle au survol qui avertit de le retirer en production.
- Correction : `pickExportFull` verifie `cfg.Creator` ou `window.__CREATOR__` ou la clef salon retenue ; `template.html` : div `#creatorDot` rouge clignotant + bulle « Mode createur - retirer Creator=True en production », bouton `Exporter tout (modifie)` visible createur seul.
- Ne pas commiter `NOM.config.json` : c'est une config de site, locale, pas un fichier du repo `Web_3D`. Le patch 1.15.131 en avait cree un a la racine par erreur, retire du suivi par `git rm --cached NOM.config.json` + ajout a `.gitignore`, commit de retrait. La vraie config du site, c'est celle dans le rep de site, pas celle-la.

### 13/12/2026 : 1.15.130 - Export GLB complet avec modifs, createur seul

- Demande de Klaatou : export complet du GLB avec les deplacements U et les effacements, createur seul, GLB unique seulement, tuiles bloquees.
- Correction : `pickExportFull()` dans `src/core.js` : clone remis a position 0 / quaternion identite pour retrouver les coords d'origine, sinon `cfg.rotate` serait bake 2 fois. Les deplacements U sont deja dans les positions locales. Les `DELETED` sont elagues du clone en parallele de l'original, sinon `writeGLB` re-exporterait les enfants d'un groupe efface. Bouton `Exporter tout (modifie)` dans `#bar`, createur seul.
- Correctif `onWalk` : un `//` au milieu de la ligne `onWalk` commentait le `};` et bloquait la page sur `Chargement...`. Passe en `/* ... */`.

### 13/12/2026 : 1.15.129 - Selection de sous-element generique, partout

- Demande de Klaatou : selection de sous-element generique partout ou c'est possible, pas seulement `Club_House`, et pour le deplacement U, pas seulement pour l'effacement.
- Correction : `objRef` / `carryNodeOf` / `PICK` utilisent le sous-element touche, pas seulement le batiment parent. Le deplacement U et l'effacement agissent sur le sous-element selectionne, avec son `wrapper` et ses prims.

### 13/12/2026 : 1.15.128 - Effacement temporaire seulement

- Demande de Klaatou : d'abord permanence optionnelle, puis seulement temporaire comme les deplacements U. L'objet revient quand le visiteur part / recharge. Pas de `NOM.config.json`, pas de modification du GLB pour le permanent pour l'instant.
- Correction : touche / bouton d'effacement dans le menu du clic, `DELETED` en memoire, noeud `visible = false`, reapparait au rechargement. Le permanent dans le GLB d'origine est repousse a plus tard, createur seul.

### 13/12/2026 : 1.15.127 - Deplacement precis : pas de 1 cm, Ctrl au lieu de Shift

- Demande de Klaatou : deplacement point par point avec U, pas de 5 cm, 1 cm. Shift c'est courir, donc utiliser Ctrl a la place.
- Correction : `CARRY` / `carryMove` : pas de 1 cm, touche Ctrl pour le deplacement precis, Shift reste courir. Le pas est applique sur les 3 axes, avec le recentrage du clone.

### 13/12/2026 : 1.15.126 - Deplacement precis point par point avec U

- Demande de Klaatou : deplacement precis point par point avec U, pour placer un objet au centimetre pres, pas a la volee.
- Correction : mode `CARRY` precis, deplacement par pas, avec la touche U pour prendre / poser, et le pas affiche. Premiere version, corrigee en 1.15.127 pour le pas de 1 cm et Ctrl.

### 12/12/2026 : 1.15.125 - export d'objet : sommets partagés (convoar), boîte recentrée

- Constat de Klaatou : après la 1.15.124, le GLB exporté avait toujours son axe de rotation à un angle extérieur dans Blender, alors que `Dump-BBox.py` montrait déjà un `GLOBAL` centré en X / Z.
- Cause, dans `src/core.js` : `writeGLB` copiait tout le tableau de sommets, et `pickExport` calculait la boîte avec `Box3.setFromObject` ; pour un mesh dont le tableau de sommets est partagé avec toute la région (convoar), la boîte faisait 69 m et le centre tombait hors de l'objet. Même cause que la boîte de collision / `nodeBox`, déjà corrigée, mais pas à l'export.
- Correction : `writeGLB` ne copie que les sommets utilisés par l'indice (`used` / `order`, remappage), `pickExport` calcule la boîte sur les sommets utilisés seulement (`usedBox`, mêmes exclusions que `writeGLB` : invisible et 100 % transparent + opacité 0).
- Vérifié par Klaatou avec `Dump-BBox.py` sur `Lounge-&-Umbrellas (2).glb` : `GLOBAL min [-4.09, 0, -4.09]`, `max [4.09, 4.49, 4.09]`, `centre [0, 2.24, 0]`, `taille [8.18, 4.49, 8.18]`, origine au centre au sol. Reste un point Blender, hors fichier : le bouton du milieu orbite la caméra, pas l'objet (`A` puis `Numpad .` / `View` > `Frame Selected` pour recentrer la vue) ; la petite brique `Good_Year_Blimp_20_98` restée dans la scène, sélectionnée par `A`, décalait le centre ; supprimée, rotation OK.

### 12/12/2026 : 1.15.124 - export d'objet : saute les meshes 100 % invisibles

- Constat : après la 1.15.123, la coque noire devenue invisible dans Blender était toujours dans le fichier.
- Correction, dans `src/core.js`, `writeGLB` : saute les meshes dont tous les matériaux sont `transparent` + `opacité 0`, tableau compris ; les semi-transparentes (vitres, 0.5) restent.
- Effet : les coques ne sont plus du tout dans le GLB exporté, pas juste invisibles.

### 12/12/2026 : 1.15.123 - export d'objet : alphaMode BLEND / MASK

- Correction, dans `src/core.js` : `transparent` / `opacity` / `alphaTest` gardés par mesh ; matériau GLTF `alphaMode` `BLEND` si transparent ou opacité < 1, `MASK` + `alphaCutoff` si `alphaTest` > 0.
- Vérifié par Klaatou : la coque noire devenue invisible dans Blender, mais toujours dans le fichier.

### 12/12/2026 : 1.15.122 - export d'objet : textures baseColor en PNG

- Correction : textures (`map` → `baseColorTexture`, conversion en PNG par `canvas`, déduplication par objet texture, texture illisible sautée sans casser l'export, `writeGLB` en `async`).
- Vérifié par Klaatou : parasol + table en osier OK, les 2 transats noirs.

### 12/12/2026 : 1.15.121 - export d'objet : orientation corrigée (objet tourné de 90°)

- Constat de Klaatou : l'export 1.15.120 sortait bien un GLB, mais pas tourné dans le bon sens. Exemple du mini avion à l'aéroport : dans la page pieds en bas, pointe en haut, ailes gauche-droite ; dans Blender pieds à droite, ailes haut-bas.
- Cause, dans `src/core.js` : `writeGLB` faisait `invRoot * matrixWorld`, donc il annulait la rotation monde du clone et le recentrage. L'export sortait dans les coordonnées locales de l'objet, pas dans son orientation monde.
- Correction : `writeGLB` bake la matrice monde entière de chaque mesh, puis soustrait juste le centre de la boîte en X / Z et le bas de la boîte en Y (option B, inchangée) ; `pickExport` ne bouge plus `clone.position`, il passe le décalage à `writeGLB`. Le même mini avion arrive dans Blender pieds en bas, pointe en haut.
- Limite inchangée : géométrie + couleur + métal / rugosité, pas encore les textures.

### 12/12/2026 : 1.15.120 - export d'objet sans GLTFExporter.js (plus de .js à copier)

- Constat de Klaatou : pas envie de copier des .js à droite à gauche, les HTML savent trouver les lib three.js.
- Cause : la 1.15.119 faisait un `import('three/addons/exporters/GLTFExporter.js')`, et l'importmap réclamait le fichier, mais il avait été retiré de `bin/`, donc `build.py` ne le copiait plus vers `dist/lib` (404). Les HTML trouvent les lib parce que `build.py` les a copiées une fois de `bin/` vers `dist/lib`, pas par magie.
- Correction : plus de `GLTFExporter.js` du tout. `src/core.js`, `writeGLB` : écrivain GLB minimal intégré, avec le three.js déjà chargé (positions, normales, UV, indices, couleur + métal / rugosité) ; `src/gen_tpl.py` : `GLTFExporter.js` retiré de `CORE_FILES`. Aucun fichier à copier, plus d'import dynamique.
- GLB généré valide (en-tête `glTF` v2, JSON lisible), testé en bac à sable. Limite : pas encore les textures, un mesh à plusieurs matériaux sort avec le premier matériau.

### 12/12/2026 : 1.15.119 - export d'objet : bouton Exporter dans le menu du clic

- Demande de Klaatou : bouton Exporter dans le menu du clic sur un objet, à côté des boutons U et J, donc il faut être près de l'objet ; télécharge le GLB de cet objet seul, utilisable ailleurs.
- Règles : si `noExport` vrai dans `NOM.config.json`, pas de bouton sauf pour le créateur (identifié par sa clef retenue par la page) ; nom de fichier = nom de l'objet nettoyé + `.glb`, repli `objet.glb` ; recentrage option B : boîte centrée, centre à 0,0,0, bas à y=0, orientation + échelle monde gardées ; textes i18n fr, en, it, de, es ; toast + ligne `[export]` en console F12.
- Première version avec `GLTFExporter.js` en import dynamique : bouton présent, mais 404 `Failed to fetch .../lib/three-0.160.0/GLTFExporter.js` (importmap OK, fichier absent de `dist/lib`). Remplacée par la 1.15.120.

### 11/12/2026 : 1.15.118 - tests `prendre_objet` et `conduire_objet` : tangage mesuré touche encore enfoncée

- CI #213 (commit 1.15.116, qui ne touche que `oar2glb.py`) : 192 tests sur 193, `prendre_objet` rouge sur un seul contrôle : « [vol avec fusion] en descente le nez est en bas (tangage < -15 degrés) », mesuré -10,1.
- Cause, dans le test : position et tangage lus **après** le relâchement de Page Haut / Page Bas ; dès le relâchement, le tangage visé revient à 0 (`src/core.js`, `pitchT`, constante de temps 1/8 s) : une image lente en rendu logiciel entre le relâchement et la mesure suffit (de -30 à -10 degrés en 0,14 s environ). La montée avait le même défaut, et `conduire_objet` aussi. Dans `prendre_objet`, 1 s de descente après 1 s de montée pouvait en plus poser la caisse avant la mesure.
- `tests/prendre_objet.py` (vol en U) et `tests/conduire_objet.py` (vol au volant) : mesure touche encore enfoncée, puis relâchement ; descente de 0,6 s dans `prendre_objet` (comme `conduire_objet` depuis 1.15.40). Seuils et code de la page inchangés.

### 11/12/2026 : 1.15.117 - `oar2glb.py` : une partie d'objet à une position aberrante est retirée (région invisible dans la page)

- Constat de Klaatou : Green Valley (GLB fait en 1.15.116) s'affiche dans Blender, mais la page ne montre rien, en un seul GLB comme en tuiles.
- Cause, relevée dans le GLB joint (valide pour le validateur de Khronos, chargé par three.js ici) : 8 nœuds enfants (parties de liens : « Primitive », « outside rocks small ») ont une position aberrante venue de l'OAR (9,8e31 m, -9,1e19 m, 4,6e19 m en hauteur) ; la boîte englobante de la région va jusqu'à 9,8e31 m, et tout ce que la page règle sur cette boîte (vue, sol, découpage en tuiles) part à l'infini. `drop_far` ne contrôlait que les nœuds racines de la scène (journal : « 0 objet(s) hors région retiré(s) »).
- `tools/oar2glb.py`, `drop_far` : même règle (taille de la région + 10 m en horizontal, `--max` en hauteur) pour chaque nœud enfant, en position monde (`Tree.world`) ; la partie part avec ses propres enfants, le reste de l'objet reste ; une ligne `[hors région]` par partie retirée ; les patches de terrain ne sont jamais retirés ; une liste `children` devenue vide est retirée à l'écriture (`drop_empty_children`, 1.15.116).
- Nouveau test `tests/hors_region_enfants.py` (échoue sur 1.15.116). Le GLB joint, passé par la nouvelle `drop_far` : boîte de la région ramenée à quelques centaines de mètres (non essayé ici : la page avec ses textures). **Reconvertir** Green Valley.

### 11/12/2026 : 1.15.116 - `oar2glb.py` : les meshes vides de convoar sont retirés (GLB illisible par la page et par Blender)

- Constat de Klaatou : l'OAR Epic Citadel (même échec avec la copie de The Oar Shop et celle d'Outworldz, par `oars2site.py` ou `oar2glb.py`) donnait un GLB que la page refusait (« Erreur de chargement : Cannot read properties of undefined (reading 'length') ») et que Blender ne lisait pas (« couldn't parse the gltf »), alors que le journal finissait par `[OK]`.
- Cause, relevée dans le GLB joint : le mesh 609 n'a pas de champ `primitives` (son `uniqueHash` est l'empreinte SHA-256 du vide) : convoar l'écrit ainsi pour un mesh de l'OAR sans géométrie (19 nœuds « personnage fille nonne » / « nun »). glTF exige au moins une primitive par mesh ; le chargeur de three.js lit `primitives.length` et s'arrête, Blender refuse le fichier entier. `oar2glb.py` ne contrôlait pas ce cas.
- `tools/oar2glb.py` : `drop_empty_meshes` retire les meshes sans primitive, enlève `mesh`, `skin` et `weights` des nœuds qui s'en servaient (leurs enfants restent, aucun nœud n'est retiré) et renumérote les autres meshes ; appelée après la lecture du glTF de convoar et juste avant l'écriture du GLB ; même classe : `drop_empty_children` retire, avant l'écriture, les listes `children` devenues vides quand le retrait des prims invisibles enlève le dernier enfant d'un nœud (erreur `EMPTY_ENTITY` du validateur, nœuds 25 et 1107 du GLB joint) ; ligne du journal `[mesh vide] N mesh(es) vide(s) de convoar retiré(s)` avec les noms des objets ; nouveau texte `py.oar2glb.mesh_vide` en fr, en, it, de, es.
- Nouveau test `tests/mesh_vide.py` (échoue sur 1.15.115). Le GLB joint, réparé par ces deux fonctions, est valide pour le validateur glTF de Khronos (0 erreur ; avant : 3) et se charge dans three.js ici (non essayé : Blender). **Reconvertir** les OAR dont le GLB est refusé de cette façon.

### 11/12/2026 : 1.15.115 - documents : clic sur un objet, objets en tuiles, objet porté à la troisième personne

- Les documents ne parlaient pas encore des lots 1.15.111 à 1.15.114 ; le manuel disait encore « refusé dans une région en tuiles ».
- `MANUEL.md` / `MANUAL.md` § 7.70 : bulle du clic sur un objet (nom, taille, Prendre et Conduire à 6 m au plus, S'approcher, Poser, Descendre, terrain jamais proposé, « déjà pris », aucune limite de taille par la bulle, 100 m au clavier), troisième personne, région en tuiles (découpage avec références), aide (H), tests `menu_objet` et `tuiles_objet` ; annexe « Ajouts 1.15.111 à 1.15.115 ».
- `PROCEDURES.md` § 10 (FR et EN) : ligne « clic sur un objet » ajoutée ; deux erreurs corrigées : la molette tourne l'objet porté de 15 degrés par cran (elle ne le rapproche pas) et **Y** ne tourne que l'objet conduit (`src/core.js` : `CARRY.ang` à la molette, `carryYaw`).
- `INDEX.md`, `VUE_ENSEMBLE.md` / `OVERVIEW.md` (ligne d'état et ligne « Se promener »), historiques 1.15.111 à 1.15.115.

### 11/12/2026 : 1.15.114 - objet porté (U) stable à la troisième personne

- Constat de Klaatou : à la troisième personne, l'objet porté basculait de droite à gauche selon les mouvements de l'avatar, le placement précis était impossible. Cause : l'objet était placé dans le repère du cap de l'avatar (`W.yaw`), or à la troisième personne l'avatar pivote vers sa direction de marche (la marche suit la caméra, `W.tyaw`) : chaque flèche changeait donc le cap, donc l'endroit où l'objet se trouvait.
- Correction : à la troisième personne, hors conduite, le cap de référence de l'objet porté est celui de la caméra (`W.tyaw`) ; l'objet garde sa place par rapport à la caméra, les flèches et la rotation de la caméra le déplacent de façon prévisible. Première personne, vue libre et volant : inchangé (cap de l'avatar, `W.yaw`).
- `src/core.js` : `carryYaw()` ajouté, utilisé par `carryTake`, `carryTick`, `carryPlace` et `driveToggle`. `tests/prendre_objet.py` : nouveau contrôle `troisieme` (recul, pas de côté, rotation de la caméra : le décalage objet − avatar reste le même dans le repère de la caméra).
- Non testé : Windows, Edge, écran tactile.

### 11/12/2026 : 1.15.113 - mode tuiles : prendre, poser et conduire un objet (U, J et menu du clic), objets répartis compris

- Demande de Klaatou : U, J et le menu du clic (1.15.112) marchent aussi dans une région en tuiles. Un objet pris sort de sa tuile vers un groupe « objets déplacés » (`TL.moved`) qui n'est jamais déchargé : il reste où on le pose pendant la visite, même quand sa tuile se décharge puis se recharge (la copie de la tuile rechargée est retirée à l'arrivée).
- Objet réparti par glb2tiles (plus de `--whole-weight` ou `--whole-extent`) : chaque tuile a une copie du nœud de l'objet (même `extras.ref`, même transformation d'origine) avec ses seuls morceaux. À la prise, les copies des tuiles chargées sont réunies dans l'objet pris ; celles des tuiles chargées ensuite le rejoignent à leur arrivée, déjà à leur place dans l'objet déplacé. Tant qu'une tuile n'est pas chargée, l'objet est incomplet.
- Collisions : la grille de la tuile d'origine est refaite à la prise (plus de mur fantôme), une grille propre aux objets déplacés est refaite à chaque prise et pose ; la grille composite des tuiles la lit partout. Matières et textures d'un objet déplacé gardées quand sa tuile d'origine est libérée ; lumière et objet fullbright gardés aussi.
- Présence : référence de l'objet = `extras.ref` de glb2tiles (même règle qu'en GLB unique) ; un objet déplacé par un autre visiteur sort aussi de sa tuile (grilles non refaites, comme en GLB unique).
- Tuiles sans références (avant la v32, `--no-refs`) : le menu le dit (aussi sans `--names`), U et J ne prennent rien ; le message « pas disponible en mode tuiles » disparaît (`page.carry.tiles` remplacé par `page.carry.norefs`, 5 langues).
- Au volant, une tuile pas encore prête devant : arrêt et « Chargement du sol… » (avant : arrêt sans message).
- Limite : la vue d'ensemble (une seule géométrie par tuile) montre encore un objet de 3 m ou plus à sa place d'origine quand sa tuile détaillée est déchargée.
- `src/core.js` : `TL.moved`, `TL.movedRefs`, `TL.mgrid`, `tilesAdopt`, `tileAbsorbMoved`, `movedAttach`, `mgridBuild`, `tileRegrid`, `refsKeep`, `refsAddTree`, `objRef` ; `TG` lit `TL.mgrid` ; `disposeTile` garde les matières et textures des objets déplacés ; `carryTake`, `carryDrop`, `carryState`, `objSend`, `objApply`, `driveStep`, `refreshCollision`, `closeTiles`, `loadTiles`, `tileStart`. `src/template.html` : messages `norefs`. Test nouveau `tests/tuiles_objet.py` ; notes « non testé » de `prendre_objet`, `conduire_objet`, `menu_objet` mises à jour.
- Non testé : Windows, Edge, présence en tuiles (autre visiteur), vue d'ensemble, lumière d'un objet déplacé. Documents en retard : manuel (U, J, menu du clic, mode tuiles).

### 10/12/2026 : 1.15.112 - menu du clic sur un objet : Prendre, Conduire, S'approcher, taille de l'objet

- En promenade, un clic sur un objet ouvre une bulle avec son nom, la taille de l'objet entier (longueur × largeur × hauteur) et des boutons : **Prendre (U)** et **Conduire (J)** à 6 m au plus, **S'approcher (N m)** au-delà (l'avatar arrive au sol à 1,5 m du bord de l'objet, tourné vers lui, et la bulle propose alors Prendre et Conduire), **Poser (U)** et **Conduire (J)** sur l'objet porté, **Descendre (J)** sur l'objet conduit. Les boutons agissent sur l'objet cliqué (même unité que U : le nœud placé sous l'enveloppe du modèle), sans viser le centre de l'écran.
- Le menu existe même sans `--names` (la bulle ne montre alors que le nom, la taille et les boutons ; rien pour le sol) ; avec `--names`, l'élément et la matière restent affichés.
- Pas de limite de taille au clic (la taille est montrée avant) ; le terrain (`Terrain i,j` d'oar2glb, `extras.terrain`, ancien nœud `Terrain`) n'est jamais proposé ; mode tuiles et objet tenu par un autre visiteur : message, pas de bouton. U au clavier garde la limite de 100 m (visée tolérante).
- La bulle à boutons reste ouverte jusqu'à un clic ailleurs ou 1 m de marche ; les boutons ne prennent pas le focus (U, J et les flèches restent actifs). S'approcher ne change pas l'arrivée (R). Aide (H), groupe Objets : ligne du clic.
- `src/core.js` : `carryTake(node, limit)` sorti de `carryToggle`, `driveToggle` inchangé, `PICK`, `nodeBox` (boîte de l'objet entier, fusion faite ou non), `isTerrainObj`, `carryState`, `carryNear`, `pickAct` (API `viewer.pickAct`), `pickTick` ; `pickNdc` ajoute `info.carry` en promenade. `src/template.html` : bulle `#nameTag` aussi sans `--names`, boutons `.pickActs`. Textes fr, en, it, de, es : `page.pick.size/take/drive/drop/leave/near/terrain`, `page.help.pick`. Test nouveau `tests/menu_objet.py`.
- Non testé : Windows, Edge, écran tactile, mode tuiles, objet tenu par un autre visiteur.

### 10/12/2026 : 1.15.111 - test `modulaire` rouge : un commentaire de `core.js` contenait le nom de la région d'essai

- CI #206 : `tests/modulaire.py` échouait sur « aucun nom de région écrit dans la coquille ». Le commentaire ajouté en 1.15.107 dans `src/core.js` (« la plus petite boite qui le contient ») contient `boite`, nom de la région d'essai du test, et il est recopié dans la coquille. Le mot devient « boîte ». Aucun changement de comportement.

### 10/12/2026 : 1.15.110 - documents : ne plus ignorer un visiteur, commandes du chat, chat hors ligne

- Les documents ne parlaient pas encore des lots 1.15.108 et 1.15.109.
- `MANUEL.md` / `MANUAL.md` § 7.25 : « Ne plus ignorer » (clic sur l'avatar ou le nom, même sans messages privés et seul avec l'ignoré ; bouton Rétablir ; panneau « Ignorés » ; `/unignore pseudo`, `/unignore tous` ou `/unignore all`), commandes rappelées dans l'aide (H), réponse écrite dans le chat, message en haut affiché 6 s ; Entrée hors ligne : « Chat indisponible : hors ligne » (réparé) ; § 7.71 : titre, puce « Rétablir », `tests/designorer.py` ; annexe « Ajouts 1.15.108 à 1.15.110 ».
- `INDEX.md` (ne plus ignorer), `VUE_ENSEMBLE.md` / `OVERVIEW.md` (ligne des messages privés), historiques 1.15.108 à 1.15.110.

### 10/12/2026 : 1.15.109 - commandes du chat : réponse écrite aussi dans le chat, message en haut affiché 6 s, ligne « hors ligne » réparée

- Constat de Klaatou : `/unignore` s'exécutait sans réaction visible pour une testeuse. Reproduit dans Chromium : la confirmation existait, mais seulement dans le message en haut au centre de l'écran (`toast`, 4 s), loin du chat où le visiteur regarde ; de même pour toutes les réponses de `/ignore`, `/unignore` et `/mp` (confirmations, pseudo inconnu, mode d'emploi, MP indisponibles).
- `src/template.html` : dans `sendLine`, chaque réponse passe par `say` (message en haut **et** ligne système du chat) ; `mpIgnore` et `mpUnignore` prennent cette fonction (par défaut le seul message en haut : clic sur un visiteur, bouton Rétablir, panneau « Ignorés » inchangés) ; `/unignore` sans pseudo donne son mode d'emploi (avant : « Aucun visiteur nommé « » en ligne ») ; message en haut affiché 6 s au lieu de 4 (toute la page).
- Même classe : `viewer.onChat` n'a pas de lecteur (`src/core.js`, `set onChat` seul), donc `viewer.onChat({ system: true, … })` de `openChat` (chat ouvert hors ligne) levait une erreur au lieu d'écrire « Chat indisponible : hors ligne » ; le rappel est maintenant nommé `chatAdd`, appelé directement.
- Texte : `page.mp.usage.unignore` (cinq langues ; it, de, es de ma main, non relus). `tests/designorer.py` : sections 5 et 6. Non essayé : Windows, Edge, écran tactile.

### 10/12/2026 : 1.15.108 - ne plus ignorer un visiteur : clic sur lui, bouton Rétablir de la fenêtre « Visiteurs », commandes du chat dans l'aide (H)

- Constat de Klaatou : un visiteur ignoré ne se rétablissait que par `/unignore`, absent de l'aide (H), ou par le panneau « Ignorés » d'une fenêtre de message privé, qui ne s'ouvre pas quand le seul autre visiteur est l'ignoré. Diagnostic (`src/template.html`) : `viewer.onPeerClick` ne donnait sur un ignoré que le message « Tu ignores X : rétablis-le avec /unignore X », et rien du tout sans messages privés (le test `dmOK` passait avant) ; la fenêtre « Visiteurs » (1.15.92) marquait la ligne « (ignoré) » et cachait Message, sans moyen de le rétablir.
- `src/template.html` : `mpUnignore(k)` (seule façon de ne plus ignorer : panneau « Ignorés », `/unignore`, clic, fenêtre « Visiteurs ») ; clic sur un visiteur ignoré : question « Tu ignores X. Ne plus l'ignorer ? » (Oui / Non, même boîte `#mpAsk`), posée aussi sans messages privés (l'ignorance masque aussi le chat et les bulles) ; fenêtre « Visiteurs » : bouton **Rétablir** sur la ligne d'un ignoré (`WHO_DM.unign`), Message revient ensuite ; groupe Chat de l'aide (H) : ligne `/mp`, `/ignore`, `/unignore` (ou tous).
- Textes : `page.help.chat.cmds`, `page.mp.ask.unignore`, `page.who.restore.tip` (fr, en, it, de, es ; it, de, es de ma main, non relus).
- Nouveau test `tests/designorer.py` (vrai `presence_server.py`, avec et sans `--no-dm`). Non essayé : Windows, Edge, écran tactile. Documents (manuel § 7.71 et messages privés) en retard.

### 10/12/2026 : 1.15.107 - vue d'ensemble des tuiles : un point lumineux par lumière de l'OAR et par objet fullbright

- Demande de Klaatou. Diagnostic : `glb2tiles.py` ne garde dans la vue d'ensemble que les objets d'au moins 3 m (`--ov-threshold`, `tools/glb2tiles.py`) et n'y met qu'une matière par tuile (couleurs de sommets) : la lampe et l'objet fullbright n'y sont pas, rien n'y brillait (1.15.105).
- `src/core.js` : `oarOvBuild` (un seul objet `Points`, taille fixe à l'écran, dégradé rond, mélange additif, sans brouillard ; un point par lumière de `NOM.lights.json` à sa couleur et par objet de `bright` en blanc ; position passée par la transformation du modèle comme les `PointLight` ; tuile d'un point : la plus petite boîte qui le contient), refait à la lecture du fichier, à la vue d'ensemble prête et au changement de région ; `oarOvSync` (index des points dont la cellule de vue d'ensemble est affichée, appelé par `ovSync` au chargement et au déchargement d'une tuile) ; case Lumières et `@os` (`lightTick`, `oarStateApply`) ; `oarOverviewInfo()` pour les tests. Rien en un seul GLB ni sans vue d'ensemble ; aucune reconversion (le fichier de lumières suffit, `regions_a_refaire.py --lumieres --lancer` pour une région sans fichier).
- `tests/lumieres_tuiles.py` : section 5 (3 points à leur place, rotation 0 et 90°, cachés tuile chargée, montrés tuile déchargée, case Lumières, `@os` par la régie avec un vrai `presence_server.py`). Vu à l'écran ici (Chromium logiciel) : sur un ciel clair, les points paraissent blancs. Non essayé : Windows, Edge, vraie région de la boutique.
- `MANUEL.md` / `MANUAL.md` § 5.26 et annexe, `HISTORIQUE.md` / `HISTORY.md`. Après le patch : `python build.py`.

### 10/12/2026 : 1.15.106 - documents : force de départ des lumières de l'OAR (`--oar-light`), lumières de l'OAR en tuiles

- Les documents ne parlaient pas encore des lots 1.15.104 et 1.15.105 et disaient que les objets ne brillaient pas en tuiles.
- `MANUEL.md` / `MANUAL.md` § 5.26 : titre (jusqu'à 1.15.105), « Valeurs d'origine » revient à la force de départ, nouvelle puce « Force de départ » (`--oar-light`, clé `oarLight`, ligne du viewer, exemples), « pas en tuiles » retiré deux fois, nouvelle puce « Région en tuiles » (objets retrouvés au chargement de leur tuile, vue d'ensemble sans éclat), tests `lumieres_page` et `lumieres_tuiles` ; annexe (ajouts 1.15.104 et 1.15.105).
- `REFERENCE_JSON.md` § 11.3 : clé `oarLight` ; § 11.13 : éclat en tuiles aussi.
- `INDEX.md`, `HISTORIQUE.md` / `HISTORY.md` (1.15.104 à ce lot).
- Le patch prend la version suivante dans `VERSION`. Vérifié : `verif_trad.py` sur les six paires et les CHANGELOG, `renvois`, `readme_liens`.

### 10/12/2026 : 1.15.105 - région en tuiles : éclat des objets qui portent une lumière de l'OAR et objets fullbright

- Demande de Klaatou : les mêmes lumières dans les régions en tuiles. Diagnostic (essai ici sur une même région, en un seul GLB et en tuiles, avec et sans `--rotate 90`) : les `PointLight` de l'OAR étaient déjà bien placées en tuiles ; seuls l'éclat des objets (1.15.88) et les objets fullbright sans lumière (1.15.100) manquaient : `oarGlowBind` sortait d'office en tuiles (`TL.on`).
- `src/core.js` : `oarBindIn(scope, t)` (recherche par nom et position à 1 cm, comme avant, dans le modèle ou dans le groupe d'une tuile) ; `oarTileBind` à chaque tuile chargée, `oarTileDrop` à son déchargement (ses entrées retirées) ; `oarStateApply` applique tout de suite l'état de la case Lumières et de `@os` (aussi au modèle unique, comme le faisait déjà l'éclat des objets fullbright).
- Limite : la vue d'ensemble (tuiles lointaines, vue globale avec « vue d'ensemble seule ») n'a plus d'objets nommés : rien n'y brille ; un objet brille dès que sa tuile est chargée.
- `tests/lumieres_tuiles.py` (nouveau) : région de deux tuiles, lumières à leur place, éclat et fullbright dans la tuile chargée, case Lumières, tuile déchargée (entrées retirées) puis rechargée (éclat revenu), rotation de 90°, page sans erreur. Non essayé : Windows, Edge, vraie région de la boutique.
- **Reste à mettre à jour** : manuel § 5.26 (« pas en tuiles » retiré), `REFERENCE_JSON.md` § 11.13, historiques ; après le patch : `python build.py`.

### 10/12/2026 : 1.15.104 - clé `oarLight` de `NOM.config.json` (`--oar-light`) : force de départ des lumières de l'OAR

- Demande de Klaatou : le créateur règle la force des lumières de l'OAR que le curseur « Lumières OpenSim » de Réglages (1.15.99) montre au départ.
- `src/gen_tpl.py` : `OAR_LIGHT` (1 par défaut), option `--oar-light K` (de 0 à 3, bornée), clé `oarLight` de `NOM.config.json`, relue et gardée par `--update` (même chemin que `ambient`).
- `src/template.html` : le curseur part de la clé (`oarLight` × 100 %) au lieu de 100 % ; « Valeurs d'origine » y revient ; le choix du visiteur, retenu par salon, reste prioritaire. `src/core.js` n'est pas touché (il lisait déjà `cfg.oarLight`, borné de 0 à 3).
- `src/viewer_tpl.html` : ligne « Lumières OpenSim : force de départ (0 à 3) » (section Promenade, sous l'éclairage de base), ligne de commande `--oar-light`, constante `OAR_LIGHT` du `glb2html.py` exporté, clé gardée dans la config exportée.
- `src/i18n/*.json` : `py.glb2html.oar_light_help` et `viewer.row.oarlight` en fr, en, it, de, es.
- `docs/samples/region.config.sample.json` : clé `oarLight` (test `samples`).
- `tests/lumieres_page.py` : section 4 ter (clé écrite et bornée, curseur à 50 %, intensité moitié dès l'ouverture, Valeurs d'origine, option dans l'aide et dans le viewer). Non essayé : Windows, Edge, région en tuiles.
- **Reste à mettre à jour** : manuel § 5.26 et § 6, `REFERENCE_JSON.md` § 11.3 (clé `oarLight`), historiques ; après le patch : `python build.py` (refait aussi `docs/REFERENCE_OPTIONS.md`).

### 10/12/2026 : 1.15.103 - documents : dosage des lumières de l'OAR, objets fullbright sans lumière, case « Lumières »

- Les documents ne parlaient pas encore des lots 1.15.99 à 1.15.101 (code et CHANGELOG seulement) et citaient la case « Projecteurs » du cartouche Qualité, devenue « Lumières ».
- `MANUEL.md` / `MANUAL.md` : § 3.4 (clé `bright`, fichier écrit sans lumière), § 5.20 (ligne « Lumières OpenSim (N) » : lumières et objets fullbright), § 5.25 (case Lumières), § 5.26 (titre, curseur « Lumières OpenSim », objets fullbright qui brillent, case Lumières et `@os`), § 7.45 (case Lumières), annexe (ajouts 1.15.85 à 1.15.101).
- `REFERENCE_JSON.md` § 11.13 : fichier écrit aussi pour les objets fullbright, clé `bright` (exemple et tableau), `lights` peut être vide.
- `CONVERTIR_OARS.md` / `CONVERT_OARS.md` § 9 : version minimale des fichiers de lumières 1.15.100 ; `tools/regions_a_refaire.py` : texte d'aide (1.15.100 au lieu de 1.15.94).
- `INDEX.md`, `HISTORIQUE.md` / `HISTORY.md` (1.15.99 à ce lot) ; `CHANGELOG.md` : `glb2html_opts_SALON` dans l'entrée 1.15.99 (seule erreur de `verif_trad` sur la paire des CHANGELOG).
- Le patch prend la version suivante dans `VERSION`. Vérifié : `verif_trad.py` sur les six paires (0 erreur), `renvois`, `readme_liens`, `regions_a_refaire`.

### 10/12/2026 : 1.15.102 - aide des options lisible : `REFERENCE_OPTIONS.md` et lanceur graphique (`%(default)s` remplacé, suffixe des options oui / non retiré)

- `docs/REFERENCE_OPTIONS.md` montrait le texte brut des aides : `(default: %(default)s)` sur 32 options oui / non (suffixe ajouté par `argparse.BooleanOptionalAction` selon la version de Python, absent de 3.11.18, 3.12 et 3.13 essayées ici, d'où un fichier différent selon la version de Python et `doc_options` en échec d'une machine à l'autre) et `%(default)g` / `%(default)d` non remplacés dans 22 aides (« défaut %(default)g »).
- `gen_reference.py` et `tools/web3d_gui.py` (même défaut dans la zone d'aide du lanceur) : `aide_lisible` retire ce suffixe puis remplace les `%(...)` comme `--help` (formateur d'argparse) ; dans la référence, la colonne Défaut d'une option oui / non donne la forme active (par exemple `--walk`, `--no-night`).
- `tests/doc_options.py` : aucun `%(` brut, aucun suffixe, `--walk` par défaut. `docs/REFERENCE_OPTIONS.md` est refait par `python build.py`, identique quelle que soit la version de Python (essayé ici avec 3.11 et 3.13, et avec le suffixe simulé ; non essayé : Windows).
- **Reste à mettre à jour** : rien d'autre ; après le patch : `python build.py` (qui refait `docs/REFERENCE_OPTIONS.md`, à commiter).

### 10/12/2026 : 1.15.101 - case « Lumières » (ex-« Projecteurs ») et interrupteur `@os` : ils éteignent aussi les objets fullbright

- Demande de Klaatou : le fullbright est surtout lié à des lumières ; tout éteindre doit l'éteindre aussi ; la case Projecteurs du cartouche Qualité devient « Lumières ».
- `src/core.js` : `oarBrightTick` : objets fullbright sans lumière (1.15.100) éteints (matière d'origine, éclairée par la scène) quand la case est décochée (`cfg.spots` faux) ou quand `@os` est éteint, rallumés sinon ; appelé avec les lumières (250 ms au plus) et dès la pose ; `lightTick` tourne aussi pour une région qui n'a que des objets fullbright ; `oarBrightCount()`.
- `src/template.html` : la case Lumières apparaît aussi pour une région qui n'a que des objets fullbright ; la ligne « Lumières OpenSim (N) » de la fenêtre DJ compte lumières + objets fullbright et apparaît aussi sans lumière ; une scène `light @os` est acceptée dans ce cas.
- `src/i18n/*.json` : `page.q.spots` (Lumières, Lights, Luci, Lichter, Luces) et sa bulle, en cinq langues. En rendu léger, la case est décochée par défaut : la cocher rend les lumières et le fullbright.
- `tests/lumieres_page.py` : case Lumières et `@os` sur l'objet fullbright (A et B), ligne DJ à 7, case présente sur la région sans lumière. Non essayé : Windows, Edge, rendu à l'œil.
- **Reste à mettre à jour** : manuel (case Projecteurs devenue Lumières, § 5.26 et § 5.20), `REFERENCE_JSON.md` § 11.13, historiques ; après le patch : `python build.py`.

### 10/12/2026 : 1.15.100 - éclat des objets fullbright sans lumière (clé `bright` de `NOM.lights.json`)

- Constat de Klaatou : la boule des lampadaires d'airport (fullbright dans l'OAR, sans lumière) s'assombrit de nuit ; `NOM.lights.json` ne listait que les prims qui portent une lumière (`tools/oar2glb.py`, `lumieres_json` : `if not li: continue`).
- `tools/oar2glb.py` : `te_faces_lumineuses(..., fullbright_seul=True)` (faces fullbright seulement : un glow seul reste éclairé par la scène dans OpenSim) ; `lumieres_json` écrit la clé facultative `bright` (nom, uuid, position dans le repère du GLB, faces) pour les prims visibles sans lumière qui ont des faces fullbright ; le fichier est aussi écrit pour un OAR sans lumière qui a de tels objets (`lights` vide) ; format 1 inchangé, fichier identique à avant sans objet fullbright ; message `py.oar2glb.lum_eclat` (cinq langues) à la conversion et avec `--lights-only`.
- `src/core.js` : la page lit `bright` (4096 au plus) ; l'objet est retrouvé comme pour l'éclat des lumières (nom + position à 1 cm, n-ième face = n-ième primitive) ; ses faces sont dessinées sans éclairage : couleur de base en `emissive`, texture en `emissiveMap`, couleur diffuse à 0 (même aspect de jour et de nuit ; ni `@os` ni la case Projecteurs ne les touchent) ; pas en tuiles (comme l'éclat des lumières) ; `oarBrightInfo()` pour les tests.
- `tools/regions_a_refaire.py` : `analyser_oar` compte aussi les objets fullbright sans lumière ; `--lumieres` les signale et les fait relire ; **version minimale des fichiers de lumières : 1.15.100** (toute la boutique repasse « A RESCANNER »).
- Tests : `lumieres_oar` (clé `bright`, glow seul, `--lights-only` sans lumière), `lumieres_page` (objet qui brille, entrées invalides ignorées, insensible à `@os`, fichier sans lumière), `regions_a_refaire` (version minimale). Non essayé : Windows, Edge, vrai OAR (airport), rendu à l'œil, région en tuiles.
- **Reste à mettre à jour** : manuel § 3.4 et § 5.26, `REFERENCE_JSON.md` § 11.13 (clé `bright`), `CONVERTIR_OARS.md` § 9 (version minimale), historiques ; après le patch : `python build.py`, puis `regions_a_refaire.py --lumieres --lancer` avec le nouvel `oar2glb.py` recopié.

### 10/12/2026 : 1.15.99 - curseur « Lumières OpenSim » dans Réglages (dosage des lumières de l'OAR)

- Demande de Klaatou : doser les lumières de l'OAR (`NOM.lights.json`), d'abord par un curseur dans Réglages.
- `src/template.html` : ligne « Lumières OpenSim : N % » sous les reflets métalliques, de 0 à 300 % par pas de 10, 100 % par défaut, bulle ; mémorisée par salon avec les autres réglages (`glb2html_opts_SALON`), remise à 100 % par « Valeurs d'origine » ; montrée seulement si la région a des lumières d'OAR (visibilité revue à chaque ouverture de Réglages, le fichier arrivant après la page). La touche O met aussi à jour la case « Corps des projecteurs » (seul le bouton le faisait).
- `src/core.js` : `cfg.oarLight` (facteur 0 à 3, 1 par défaut) multiplie l'intensité des PointLight de l'OAR ; il entre dans leur signature, donc appliqué au tour suivant (250 ms au plus). L'éclat des objets et les projecteurs (zones `light`) ne changent pas.
- `src/i18n/*.json` : `page.opt.oarlight` et `page.opt.oarlight.tip` en fr, en, it, de, es.
- `tests/lumieres_page.py` : section 4 bis (100 % par défaut, 50 % divise par deux, 0 % éteint sans toucher l'éclat, gardé après rechargement, retour à 100 %) ; ligne cachée sur une région sans lumières.
- Non essayé : Windows, Edge, région en tuiles, rendu à l'œil.
- **Reste à mettre à jour** : manuel § 5.26 (curseur), clé de `config.json` (lot suivant), historiques ; après le patch : `python build.py`.

### 10/12/2026 : 1.15.98 - documents : lumières de l'OAR dans la page, nuit, `--lights-only`, `regions_a_refaire.py --lumieres`, caractères interdits en XML

- Les documents disaient encore que la page ne lisait pas `NOM.lights.json` (les lots 1.15.85 à 1.15.94 n'avaient changé que le code et les CHANGELOG).
- `MANUEL.md` / `MANUAL.md` : § 3.1 et 3.2 (`--lights-only`, `--output`), § 3.4 (la page allume les lumières, clé `faces`, `--lights-only`, caractères interdits en XML), § 3.5 (ligne du journal de la 1.15.94), § 5.20 (lignes « Lumières OpenSim » et « Nuit pour tous » de la fenêtre DJ ; régie `light @os`, `night on|off`), § 5.25 (limites), nouveaux § 5.26 (lumières de l'OAR dans la page : quatre plus proches, intensité, éclat, interrupteur, retouche à la main) et § 5.27 (nuit : case du visiteur, `--night`, nuit imposée par le créateur ou le DJ).
- `REFERENCE_JSON.md` : tableau des fichiers (`NOM.lights.json` lu par la page), clé `night` de `NOM.config.json`, commandes de scène `light @os` et `night`, § 11.13 (lu par la page, `--lights-only`, retouche à la main, clé `faces`).
- `CONVERTIR_OARS.md` / `CONVERT_OARS.md` § 9 : `--lumieres` (sous-dossiers, site facultatif, version minimale 1.15.94, commande `--lights-only`, `--lancer`, deux OAR du même nom, ILLISIBLE, moins de lumières dans le fichier que dans le rapport).
- `INDEX.md` (deux entrées), `HISTORIQUE.md` / `HISTORY.md` (1.15.97 et ce lot) ; `tools/regions_a_refaire.py` : texte d'aide et commentaire (version minimale `VERSION_MIN_LUM`, 1.15.94, au lieu de 1.15.90).
- Le patch prend la version suivante dans `VERSION`. Vérifié : `verif_trad.py` sur les cinq paires (0 erreur, comme avant), `renvois`, `readme_liens`, `doc_options`, `regions_a_refaire`.

### 10/12/2026 : 1.15.97 - deux tests fragiles rendus fiables : `v34` (triple-clic dans l'aide), `zone_light` (balayage)

- Constat de Klaatou (`tests/tout.py` complet sur main 1.15.93) : `v34` et `zone_light` en échec ; la page elle-même est correcte dans les deux cas.
- `tests/v34.py` : le triple-clic se faisait au milieu du premier bloc de l'aide. L'aide est limitée en hauteur et défile ; depuis 1.15.92 ce bloc est plus haut (503 à 537 px dans la fenêtre du test), et son milieu tombait sous la partie visible (y = 315 pour un bas à 313) : le clic allait au canvas (`elementFromPoint`). Le clic se fait maintenant 10 px sous le haut du bloc. L'ancien test échoue sur main 1.15.92 et après et passe en 1.15.91, essayé.
- `tests/zone_light.py` : le point visé du balayage était relevé deux fois, à 900 ms d'écart, et devait avoir bougé de plus d'une unité ; un demi-tour au bout du trajet entre les deux relevés peut le ramener presque au même endroit (8,04 puis 8,23). Trois relevés maintenant (0, 450, 900 ms) et plus d'une unité entre deux d'entre eux : en 900 ms il y a au plus un demi-tour, la demi-période étant de 2,5 s.
- Le patch prend la version suivante dans `VERSION` (un autre lot peut être commité avant lui).
- Tests : `v34`, `zone_light`. Non essayé : Windows.

### 10/12/2026 : 1.15.96 - documents : fenêtre « Visiteurs », arrivée de face, historiques 1.15.84 à 1.15.96

- `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` : § 7.71 nouveau (fenêtre « Visiteurs » : ouverture par le nombre de visiteurs, liste, Repérer, Rejoindre, Message, distance en vue globale depuis le centre de la vue, régions en tuiles, ce qui est essayé) ; § 7.20 (depuis la 1.15.93 : place la plus proche du point 1,5 m devant l'occupant, face à face ; un lien orienté garde son orientation) ; § 7.25 (bouton Message de la fenêtre « Visiteurs ») ; annexe § 13 (ajouts 1.15.92 à 1.15.95).
- `docs/fr/INDEX.md` et `docs/en/INDEX.md` : ligne « repérer un autre visiteur, le rejoindre ». `docs/fr/VUE_ENSEMBLE.md` et `docs/en/OVERVIEW.md` : point « Visiteurs ». `README.fr.md` et `README.md` : fonctions « Présence et chat ».
- `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` : lignes 1.15.84 à 1.15.96 (ils s'arrêtaient à 1.15.83).
- Aucun code ; textes de la page déjà traduits en fr, en, it, de, es (1.15.92).

### 10/12/2026 : 1.15.95 - fenêtre « Visiteurs » en vue globale : distance depuis le centre de la vue, colonne du repère visible de loin

- Remarques de Klaatou après l'essai de Rejoindre dans une région en tuiles : repérer les visiteurs sur une grande région en vue globale.
- `src/core.js` : en vue globale, `peerList` et l'étiquette du repère (`markTick`) mesurent la distance et l'écart de hauteur depuis le centre de la vue (`controls.target`) et non plus depuis la caméra, placée à distance de cadrage (sur une région en tuiles, un visiteur presque au centre affichait « 984 m (243 m plus bas) », chiffre qui suivait le zoom) ; la flèche reste donnée par rapport au regard de la caméra. En promenade, rien ne change.
- `src/core.js` : la colonne du repère s'élargit deux fois plus vite avec la distance (largeur × distance / 12 au lieu de / 25 : 2 pixels à 1 km avant) et grandit aussi en hauteur au-delà de 100 m (60 m fixes avant : à 1 km elle restait entièrement cachée derrière l'étiquette).
- Tests : `tests/rejoindre.py` (31 contrôles, + distance en vue globale depuis le centre de la vue) ; `tests/rejoindre_tuiles.py` (nouveau, 10 contrôles : région de 16 tuiles, visiteur à 500 m sur une tuile non chargée, Rejoindre attend la tuile puis arrivée au sol, devant lui, tourné vers lui ; Repérer et distance en vue globale). Les deux contrôles de distance échouent sur 1.15.94. Vérifié sur capture : la colonne dépasse l'étiquette à environ 1 km. Non testé ici : Windows, Edge.

### 10/12/2026 : 1.15.94 - les objets d'OAR aux caractères interdits en XML (`&#x1;`) sont relus au lieu d'être sautés

- Constat de Klaatou (OAR de la boutique, `regions_a_refaire.py --lumieres --lancer`) : 416 objets sautés avec « illisible (reference to invalid character number) », dont plus de 130 dans `4-freedom` seul. OpenSim écrit des caractères de contrôle (souvent dans un texte de script ou une description) sous la forme `&#x1;` et les relit sans contrôle ; le lecteur XML de Python refuse le fichier entier. Leurs lumières manquaient dans `NOM.lights.json`, et les corrections faites à la conversion (sculpts, PBR) ne leur étaient pas appliquées.
- `tools/oar2glb.py` : `xml_caracteres_valides` retire, avant la lecture, les caractères interdits en XML 1.0 (contrôles hors tabulation, LF, CR ; demi-codets ; FFFE, FFFF), en référence ou en octet brut ; les autres références sont gardées. Utilisée par `parse_object` ; `oar_scan` donne une ligne avec le nombre d'objets nettoyés (`py.oar2glb.car_xml_retires`, cinq langues ; it, de, es écrits par moi).
- `tools/regions_a_refaire.py` : même nettoyage dans `analyser_oar` (lumières comptées) ; `VERSION_MIN_LUM` = 1.15.94 : les fichiers de lumières écrits avant sont notés « A RESCANNER ».
- `tools/iar2oar.py` : même nettoyage à la lecture des objets et des éléments d'inventaire de l'IAR (`sans_car_invalides` ; l'outil n'importe rien d'`oar2glb.py`).
- Inchangé : le GLB lui-même est fait par convoar, qui lit l'OAR avec le code d'OpenSim ; si ces objets manquaient aussi dans le GLB n'est pas vérifié ici.
- Tests : `tests/lumieres_oar.py` (objet avec `&#x1;`, objet avec un octet brut 0x02 : relus, lumières trouvées, un message ; l'ancien code les saute, essayé ; caractères gardés et retirés ; `regions_a_refaire` compte la lumière) ; `tests/regions_a_refaire.py` (version minimale 1.15.94). Relancés : `iar2oar`, `oar2glb`, `i18n`, `dist_a_jour`. Non essayé : Windows, les OAR de la boutique.

### 10/12/2026 : 1.15.93 - arrivée sur une place occupée : devant l'occupant (Rejoindre, arrivée dans la région, liens)

- Constat de Klaatou (1.15.92) : après Rejoindre, il regardait le dos du visiteur rejoint ; question : l'arrivée dans une région se fait-elle aussi en face ?
- Cause : `dodgeSpot` (`src/core.js`), qui sert à toutes les arrivées sur une place occupée (`walkStart` : arrivée dans la région ; `teleportTo` : liens, portails, Aller à, Rejoindre), choisit dans l'anneau de places libres autour de l'occupant la plus proche du point demandé ; ce point est à moins d'un mètre de l'occupant (souvent sur lui), toutes les places d'un anneau sont donc à peu près à égale distance et la première (à l'est de l'occupant) gagnait, quelle que soit son orientation.
- Correction : `dodgeSpot` prend la place libre la plus proche du point situé 1,5 m **devant** l'occupant (son `tyaw`), avec les mêmes contrôles (sol, murs, autres visiteurs). Rejoindre et l'arrivée dans la région : l'arrivant est tourné vers lui (`dodgeNow`, inchangé), face à face. Lien ou portail à orientation imposée : arrivée devant l'occupant, mais l'orientation du lien est gardée (essayé de la faire céder au face à face : `tests/zone_video_dj.py` échoue, le second visiteur ne voit plus les écrans ; abandonné).
- Test : `tests/rejoindre.py` (29 contrôles) : arrivée devant Tom, de nouveau devant lui après qu'il s'est retourné, arrivée dans la région devant Ugo placé au point d'arrivée, lien orienté vers la place d'Ugo ; ces contrôles échouent sur 1.15.92. Tests qui téléportent : seuls `conduire_objet`, `prendre_objet` et `v37` (« après une touche : tout reste visible ») échouent ici, comme sur 1.15.92.

### 10/12/2026 : 1.15.92 - fenêtre « Visiteurs » : repérer et rejoindre un autre visiteur

- Demande de Klaatou : rejoindre un autre visiteur sans lui demander sa position, avec une liste des visiteurs et un repère sur celui qu'on choisit.
- `src/template.html` : le nombre de visiteurs (`#presenceStatus`, classe `whoLink`) devient cliquable quand la présence est en ligne ; il ouvre et ferme la fenêtre « Visiteurs de la région » (`#whoWin`, déplaçable, réductible). Une ligne par visiteur en promenade (les spectateurs n'ont pas de position), du plus proche au plus loin : carré à la couleur de son avatar, pseudo (« (ignoré) » s'il est ignoré), flèche de direction par rapport au regard (8 directions), distance horizontale, écart de hauteur à partir de 3 m ; boutons **Repérer** (enfoncé quand le repère est sur ce visiteur ; recliquer l'enlève ; un seul repère à la fois), **Rejoindre**, **Message** (message privé, seulement si le serveur accepte les MP et que le visiteur n'est pas ignoré ; `WHO_DM` relie la fenêtre au bloc du chat). La liste n'est relue que toutes les secondes **et seulement fenêtre ouverte** ; les lignes sont gardées d'un passage à l'autre et réordonnées seulement si l'ordre change (un clic n'est jamais perdu) ; les boutons perdent le focus après le clic (les touches de déplacement reviennent à la scène). Aide : ligne « clic sur le nombre de visiteurs » dans les deux listes (promenade et vue globale). Aucune touche : toutes les lettres sont déjà prises.
- `src/core.js` : `peerList()` (visiteurs visibles : distance et direction depuis l'avatar en promenade, depuis la caméra en vue globale), `markPeer(id | null)`, `joinPeer(id)`, `marked`, `onMarkEnd`. **Repère** : colonne verticale de 60 m à la couleur du visiteur, chevron pointé vers le bas au-dessus de son losange (contour noir), étiquette « pseudo · distance » ; couche 1 (`overTop`) sans test de profondeur : vu à travers les murs ; taille à peu près constante à l'écran au-delà de 9 m ; suit la couleur du visiteur s'il la change ; caché tant que le visiteur ne se promène pas. Il s'efface à l'arrivée près du visiteur (à moins de 4 m après en avoir été à plus de 6 m, ou après Rejoindre), quand le visiteur part (`removePeer` ; message « X a quitté la région. ») ou à la déconnexion (`clearPeers`). **Rejoindre** passe par `goTo` : en promenade, la téléportation existante (`teleportTo`, attente de la tuile, place libre à 1,5, 2 ou 3 m autour du visiteur et arrivée tournée vers lui par `dodgeSpot`) ; visiteur en vol : arrivée au sol sous lui ; en vue globale : la caméra se recentre sur lui sans entrer en promenade.
- `src/i18n/*.json` : 15 textes (`page.who.*`, `page.help.who`) en fr, en, it, de, es (it, de, es de ma main, non relus par un locuteur natif).
- `presence_server.py` inchangé (les positions des visiteurs sont déjà connues de la page). Rejoindre un visiteur d'une autre région n'est pas prévu.
- Test : `tests/rejoindre.py` (nouveau, 24 contrôles : liste, ordre, flèches et distances, repère unique, Rejoindre au sol et en vol, vue globale, Message, départ du visiteur repéré, relecture seulement fenêtre ouverte). Non testé ici : Windows, Edge, écran tactile.

### 10/12/2026 : 1.15.91 - `regions_a_refaire.py` : un OAR abîmé (flux gzip invalide) est noté ILLISIBLE au lieu d'arrêter l'outil

- Constat de Klaatou (OAR de la boutique, `--lumieres --lancer`) : arrêt sur `zlib.error: Error -3 while decompressing data: invalid stored block lengths`, pendant la lecture de l'OAR qui suit `4-freedom.oar`. Une donnée compressée invalide ne lève ni `TarError` ni `OSError` mais `zlib.error`, que les trois boucles de lecture ne prenaient pas.
- `tools/regions_a_refaire.py` : `ERR_ARCHIVE` (`tarfile.TarError`, `OSError`, `EOFError`, `zlib.error`) dans les trois boucles (avec site, OAR seuls, `--lumieres`) : l'OAR est noté ILLISIBLE avec le message de l'erreur, la liste continue.
- Test `tests/regions_a_refaire.py` : OAR fabriqué au flux gzip invalide (`zlib.error`) : ILLISIBLE avec `--lumieres`, aucun arrêt sans option ; l'ancien code s'arrête (essayé). Non essayé : Windows.

### 10/12/2026 : 1.15.90 - `oar2glb.py --lights-only` (relit seulement les lumières, sans convoar) ; `regions_a_refaire.py --lumieres` relit toute une arborescence

- Demande de Klaatou : avoir les faces lumineuses (1.15.88) de ses régions déjà converties sans tout reconvertir, et pour toute une arborescence d'OAR.
- `tools/oar2glb.py` : option `--lights-only` : relit l'OAR (`oar_scan`, quelques secondes, sans convoar ; le GLB n'est pas touché) et réécrit `NOM.lights.json` à côté de l'OAR, ou dans le fichier de `--output` (dossiers créés) ; même contenu que la conversion complète (positions lues dans l'OAR) ; aucune lumière : l'ancien fichier est retiré ; refusée avec `--tex-only`, `--terrain-only` ou `--diag`. Message `py.oar2glb.lum_ecrites` : « la page ne les utilise pas encore » retiré (elle les utilise depuis la 1.15.85). Textes `py.oar2glb.help.lights_only`, `py.oar2glb.lum_aucune`, `py.oar2glb.erreur_lights_only_seul`, aide de `--output` (cinq langues ; it, de, es de ma main).
- `tools/regions_a_refaire.py --lumieres` : OAR du dossier ET de ses sous-dossiers (`oars_arbo`, dossiers `X-GLTF` sautés), site facultatif ; pour chaque OAR qui a des lumières, `X.lights.json` est « à jour » s'il a été écrit par oar2glb 1.15.90 ou plus récent (champ `generator`, `lumieres_a_jour`), sinon « A RESCANNER » ; cherché à côté de l'OAR sans site, dans `site\NOM\NOM.lights.json` avec un site (région absente du site : rien à faire) ; termine par une ligne PowerShell (une commande `oar2glb.py --lights-only --output` par OAR, séparées par `;`) ; `--lancer` la lance lui-même, bilan et code 1 en cas d'échec. `outils_prets` : version minimale en paramètre, convoar non demandé pour les lumières. Rapport des OAR seuls : « lumières (voir --lumieres) ».
- Essai sur la région airport : `--lights-only` en quelques secondes, fichier identique à celui de la conversion du 09/12/2026 à la clé `faces` près.
- Tests : `tests/lumieres_oar.py` (`--lights-only` : même fichier que la conversion, convoar absent, GLB intact, `--output`, OAR sans lumière, refus avec `--diag`) ; `tests/regions_a_refaire.py` (oar2glb trop ancien, sous-dossier, fichier d'avant 1.15.90 à rescanner, à jour, ligne de commande, `--lancer`, site). Relancés : `oar2glb`, `oars2site`, `doc_options`, `i18n`, `dist_a_jour`. Non essayé : Windows, PowerShell (la ligne de commande).

### 10/12/2026 : 1.15.89 - tests : Chromium en rendu logiciel pour de bon (`--use-angle=swiftshader`), contexte WebGL perdu signalé par `fusion`

- Constat de Klaatou : `fusion` échouait chez lui (Windows) à chaque passage, sur `main` aussi (1.15.87) : la page sans fusion ne dessinait rien (5 appels comptés, aucun dessiné, image vide). Cause : contexte WebGL perdu ; three.js sort alors de `render()` avant tout dessin et avant la remise à zéro du compteur (`WebGLRenderer.js:1146` et `1207`). L'ancienne option `--use-gl=swiftshader` est ignorée par les Chromium récents sous Windows : le rendu passe sur la vraie carte graphique (occupée par le LLM de Klaatou). Preuve : le même test, lancé avec `--use-gl=angle --use-angle=swiftshader` (option des tests récents, `lumieres_page`, `nuit`), passe chez lui.
- Les 62 tests qui lançaient Chromium avec `--use-gl=swiftshader` passent à `--use-gl=angle`, `--use-angle=swiftshader` (aucun autre changement). `tests/fusion.py` vérifie d'abord que le contexte WebGL des deux pages est actif (`isContextLost`) et le dit en clair sinon. Aucun code de la page ni `dist\` ne change.
- Essayé ici : suite complète (187 tests) avec les nouvelles options ; détection vérifiée dans les deux sens (`WEBGL_lose_context` : faux puis vrai). Non essayé : Windows pour les 61 autres tests.

### 10/12/2026 : 1.15.88 - lumières de l'OAR : la face lumineuse de l'objet qui porte la lumière brille tant qu'elle est allumée

- Constat de Klaatou (région airport, de nuit) : le sol est éclairé, mais le pavé lumineux sous le panneau ne change pas entre allumé et éteint ; puis : sur un pavé, une seule face doit briller. Dans OpenSim, c'est le fullbright ou le glow, réglés face par face, souvent basculés par script avec la lumière.
- `tools/oar2glb.py` : `te_faces_lumineuses` lit dans le TextureEntry les faces (0 à 8) marquées fullbright (bit `0x20` de l'octet de matériau) ou glow (octet non nul) ; `X.lights.json` reçoit la clé `faces` (liste, vide si aucune ; absente si le TextureEntry ne se lit pas) ; format toujours `version` 1. Région airport : panneau `[5, 6, 7, 8]` (face 5 = dessous d'un pavé), plafonniers cylindriques toutes les faces, « roof lamp » aucune.
- `src/core.js` : `oarGlowBind` retrouve l'objet source de chaque lumière : convoar ne garde pas l'UUID dans le GLB (0 nœud sur 1329 dans `airport.glb`), d'où le nom d'origine du nœud (`userData.name`) ET la position dans le repère du GLB brut, à 1 cm près (`OAR_GLOW_TOL`) ; sur la région airport, les 8 lumières retrouvées à 1 mm près au plus, le nœud suivant à 4,7 cm au moins. Faces qui brillent : celles de `faces` (face n = n-ième primitive du nœud dans le GLB : vérifié sur le panneau, primitive 0 dessus, 5 dessous) ; fichier sans `faces` (conversions d'avant) : la seule face tournée vers le bas (normales moyennées par les indices : convoar fait partager un même tampon de sommets aux primitives), ou l'objet entier s'il n'a qu'une face ; jamais les prims enfants d'un ensemble lié. Matière clonée (une matière partagée ferait briller d'autres objets) ; faces exclues de la fusion (`mergeBuild`), fusion refaite si le fichier arrive après elle. `oarGlowTick` (dans `oarTick`) : émissif = couleur de la lumière, intensité = `intensity`, tant qu'elle est allumée ; état d'origine rendu par `@os` éteint ou la case « Projecteurs ». Région en tuiles : rien. API `oarGlowCount`, `oarGlowInfo` (tests).
- Essai sur la région airport (Chromium SwiftShader) : ancien `airport.lights.json` : une face par objet (8), le dessous du panneau ; avec `faces` : 17 faces, dessous du panneau seul, rien sur « roof lamp » ; toujours séparées après « Fusionner les éléments » ; dessous du panneau blanc allumé, gris éteint.
- Tests : `tests/lumieres_page.py` (objets sources au même nom et à la même position : une face, deux faces avec `faces` [0, 7] (7 ignorée), deux faces sans `faces` (celle du dessous) ; contrepoids qui gardent le recentrage ; le sol à la même matière au départ ne brille pas ; extinction par `spots` et par `@os` chez deux visiteurs) ; `tests/lumieres_oar.py` (TextureEntry du panneau réel, glow d'une seule face, TextureEntry incomplet ou illisible, pas de clé `faces` alors). Relancés : `fusion`, `nuit`, `zone_light`. Non essayé : Windows, Edge, vraie carte graphique, conversion complète par convoar (seule la lecture de l'OAR change).

### 10/12/2026 : 1.15.87 - nuit : case Nuit, nuit par défaut (`--night`), nuit imposée à tous par le créateur ou le DJ

- Demande de Klaatou : voir une région de nuit (les projecteurs et les lumières de l'OAR ressortent), et pouvoir l'imposer ponctuellement à tous.
- `src/core.js` : `ambientApply` multiplie l'éclairage de base par `NIGHT_K` (0,15) et passe le ciel, le brouillard et la lumière hémisphérique en `NIGHT_SKY` (`0b1430`) quand `cfg.night` est vrai ou que `@jour` est éteint (`LIGHT.off`) ; `setCfg` (`night`, `skyColor`), `lightMsg`, `lightWelcome` et `lightReset` l'appellent.
- Nuit imposée : identifiant réservé `@jour` dans le message `light` (éteint = nuit pour tous, allumé = jour rendu au choix de chacun), même autorisation que les projecteurs (clé du salon ou DJ) ; `presence_server.py` inchangé, un visiteur qui arrive reçoit l'état dans l'accueil.
- `src/template.html` : case « Nuit » dans Réglages (`visNight`), choix gardé par région (`glb2html_night_` + salon) ; sans choix : défaut du créateur (`C.night`) ; nuit imposée : case cochée et grisée, message à chaque changement. Fenêtres DJ et Voix : ligne « Nuit pour tous : non / imposée » avec « Imposer la nuit » / « Rendre le jour » (`lightZones` ajoute `@jour` seulement là où la fenêtre DJ existe déjà : projecteurs, lumières de l'OAR, zones DJ ou radio ; ailleurs, pas de bouton Voix en plus et `--no-voice` respecté : la régie `night on|off` marche partout). Scènes : `night on|off` (ou `nuit`).
- Générateur : `--night` / `--no-night` (`NIGHT`, `build_cfg`, `MAJ_KEYS`, lecture du `config.json`) ; viewer : ligne « Nuit par défaut », `liveConfig`, ligne de commande et export de `glb2html.py` (`NIGHT`). `tools/regie.py` : `night on|off` (envoie `light @jour off|on`), ligne de l'aide.
- Textes `page.opt.night`, `page.opt.night.imposed`, `page.night.on`, `page.night.off`, `page.vc.night`, `page.vc.night.impose`, `page.vc.night.free`, `page.vc.night.st.on`, `page.vc.night.st.off`, `py.glb2html.night`, `viewer.row.night` (cinq langues ; it, de, es de ma main).
- `night` ajouté au modèle `docs/samples/region.config.sample.json` et aux `config.json` des trois paquets (`samples` : exactement les clés écrites par `glb2html.py`). Suite complète (187 tests) passée sur la première version du lot : `voix_cle_http` et `voix_page` rouges (bouton Voix montré partout), d'où la restriction ci-dessus ; `conduire_objet` rouge une fois, vert relancé seul.
- Test `tests/nuit.py` (nouveau : jour sans choix, case Nuit (ciel, ambiante 0,18, image plus sombre 115 contre 203), choix gardé au rechargement, `--night` en coquille et en page autonome, page sans présence et page avec présence sans zone DJ : pas de bouton Voix, la régie y impose quand même la nuit, nuit imposée chez un visiteur au jour choisi (case grisée, message), arrivée d'un troisième, jour rendu, scènes, régie). Non essayé : Windows, Edge, vraie carte graphique.

### 10/12/2026 : 1.15.86 - lumières de l'OAR : décroissance d'OpenSim (`falloff`)

- Constat de Klaatou sous Windows (lampadaire) : c'est le haut du mât, à quelques centimètres de la lampe, qui s'éclaire, pas le sol. Cause : décroissance fixe 2 (1/d²) de la 1.15.85, alors qu'OpenSim baisse plus doucement sur tout le rayon.
- `src/core.js` (`oarLightsSet`, `oarTick`) : décroissance de chaque `PointLight` = `falloff` du fichier (borné à 0..2 ; absent : 2) ; intensité = `intensity` x `LIGHT_K` x 3^(`falloff` - 2) (`OAR_REF` = 3 m, hauteur d'un lampadaire) : même éclairement qu'avant à 3 m, moins de surexposition près de la lampe, flaque plus large pour un `falloff` faible (**estimation**, à juger à l'œil). `oarLightInfo` donne aussi `decay`.
- Mesure en Chromium SwiftShader (vue de dessus, lampe à 3 m, `ambient` 1, luminance du sol sous la lampe puis à 4 pas de 60 pixels) : `falloff` 2 : 205, 179, 161, 141, 129 ; `falloff` 0,75 : 205, 186, 177, 161, 147 ; `falloff` 0 : 206, 191, 190, 178, 165 ; éteinte : 130, 110, 114, 115, 115. Sans la correction d'intensité, `falloff` 0,75 saturait (252 à 208).
- Test `tests/lumieres_page.py` : `falloff` absent (décroissance 2, intensité inchangée) et `falloff` 0,75 (décroissance et intensité). `zone_light` relancé. Non essayé : Windows, Edge, vraie carte graphique.

### 09/12/2026 : 1.15.85 - lumières de l'OAR dans la page (`NOM.lights.json`), un interrupteur `@os` pour le créateur et le DJ

- Demande de Klaatou : la page lit les lumières écrites par `oar2glb.py` (1.15.81) sans nouvelle conversion, et le créateur peut les allumer et les éteindre toutes d'un coup (« groupe OS »).
- Coquille (`gen_tpl.py`) : cherche `NOM.lights.json` à côté de `NOM.glb` (`cfg.lightsUrl`) ; absent : rien ne change. Page autonome de `glb2html.py` et viewer : pas de lumières de l'OAR dans ce lot.
- `src/core.js` : `oarLightsSet` lit le format `version` 1 (1024 entrées au plus ; sans `position` ou d'`intensity` nulle : ignorées ; `color` et `intensity` bornées à 0..1, `radius` à 0,1..20) ; 4 `PointLight` à part (nombre fixe, créé à la lecture : une seule recompilation des matières), réaffectées toutes les 250 ms aux lumières les plus proches du visiteur, avec les projecteurs (`oarTick` appelé par `lightTick`) ; position = point du fichier (repère du GLB brut) passé par la matrice du modèle (rotation `rotate`, recentrage de la page, racine des tuiles) ; intensité = `intensity` x `LIGHT_K` (60, comme les projecteurs ; **estimation**, à juger à l'œil), portée = `radius`, décroissance 2 ; un projecteur d'OpenSim (`projector`) est traité comme une lumière ponctuelle. `cfg.spots === false` (case « Projecteurs », rendu léger) les éteint aussi. API : `oarLights`, `oarLightCount`, `oarLightInfo` (état des `PointLight`, pour les tests).
- Interrupteur : identifiant réservé `@os` dans `LIGHT.off`, même message `light` que les projecteurs (clé du salon ou DJ) ; `presence_server.py` inchangé (il garde les noms sans les contrôler) : rien à redéployer sur la VM. Un visiteur qui arrive reçoit l'état dans l'accueil.
- `src/template.html` : fenêtres DJ et Voix : une ligne « Lumières OpenSim (N) : allumées / éteintes » avec un bouton (`lightZones` ajoute une zone fictive `@os` après les projecteurs) ; la case « Projecteurs » apparaît aussi pour une région qui n'a que des lumières de l'OAR ; scènes du DJ : `light @os on|off` (nom de groupe `os` réservé ; sans lumières de l'OAR : scène en erreur « groupe »). Textes `page.vc.light.os`, `page.vc.light.os.on`, `page.vc.light.os.off`, et `page.q.spots.tip` (cinq langues ; it, de, es de ma main).
- `tools/regie.py` : `light @os on|off` sans `--zones` (`cibles`) ; ligne de l'aide.
- Test `tests/lumieres_page.py` (nouveau : entrées ignorées, 4 plus proches, recentrage d'un GLB au nœud décalé, `rotate` 90, couleur, intensité et portée, déplacement du visiteur, sol plus clair vu de dessus (171 contre 134 en Chromium SwiftShader, `ambient` 1), région sans fichier, `spots`, fenêtre DJ chez deux visiteurs, arrivée d'un troisième, scènes, régie). Une région sans `NOM.lights.json` donne un 404 dans la console du navigateur (fichier facultatif, comme `NOM.about.txt`) : ajouté aux 404 voulus de `tests/compress.py` et `tests/v31.py`. Suite complète (186 tests) : tout vert, `v37` (clignotements) vert une fois relancé seul. Famille relancée : `zone_light`, `projecteurs_groupe`, `scenes_dj`, `regie_commandes`, `samples`, `zones_unifiees`, `zone_model`, `i18n`, `modulaire`, `lumieres_oar`. Non essayé : Windows, Edge, vraie carte graphique, région en tuiles, vrai OAR.
- Test rendu sûr après le premier essai sous Windows (10/12/2026) : le test lisait les lumières aussitôt après avoir placé le visiteur, avant leur réaffectation (toutes les 250 ms) : elles étaient encore choisies d'après la caméra d'avant ; il attend maintenant que chaque lumière attendue ait sa `PointLight`. Le serveur ignore un second message `light` d'un même visiteur à moins de 0,2 s : pause de 0,4 s avant chaque commande du créateur.

### 09/12/2026 : 1.15.84 - `glb-stats.py --metal` : quels matériaux la page compte pour les reflets métalliques

- Demande de Klaatou : la page propose les reflets pour N matériaux sans dire lesquels. Mesuré sur PalmIsland reconverti : 27 matériaux sur 210, de facteur 0,25 (17), 0,5 (6) et 0,75 (4) ; c'est la **brillance** d'OpenSim (Faible, Moyenne, Élevée) que convoar convertit en facteur métallique (brillance / 256, `GltfClassesBespoke.cs`).
- `tools/glb-stats.py` : option `--metal` (seule cette liste est donnée) ; `section_metal` : matériaux de facteur métallique supérieur à 0,05 (seuil `METAL_MIN` de la page ; facteur absent = 1, règle de glTF), triés par valeur décroissante ; pour chacun : valeur, origine probable (brillance Faible / Moyenne / Élevée d'OpenSim, ou autre valeur : PBR ou GLB d'une autre source), image de la texture de base, nombre d'objets, puis jusqu'à 8 objets (nom du nœud, position X, Y, Z d'OpenSim) et « et N autre(s) ». Ne lit que l'en-tête JSON du GLB. Textes `py.stats.help.metal`, `py.stats.metal_*` (cinq langues).
- `docs/*/MANUEL.md` § 7.65 : « Lesquels ? ». `docs/REFERENCE_OPTIONS.md` change au build (nouvelle option).
- Test `tests/glb_stats_metal.py` (nouveau : seuil, facteur absent, origines, image, position d'un enfant, limite à 8, tri, GLB sans métal, français et anglais ; échoue sur le code d'avant). Essai sur PalmIsland : objets « Bar Neon », « Bubble Lamps » vers (147, 125, 24). Non essayé : Windows, un GLB en tuiles.

### 09/12/2026 : 1.15.83 - documents : sculpts, lumières, `NOM.lights.json`, `regions_a_refaire.py`

- `docs/*/MANUEL.md` § 3.4 : prims sculptées (correctif dans le repère de la texture, marque `sculptUV`, recopiée par `glb2tiles.py`) et lumières (`NOM.lights.json`) ; § 3.5 : lignes `[sculpts]` et `[lumières]` du journal ; § 3.6 : liste des lumières de `--diag`.
- `docs/*/REFERENCE_JSON.md` : `NOM.lights.json` dans le tableau des fichiers ; § 11.7 : clés `sculptUV` et `sculptV` de `X.tiles.json` ; nouveau § 11.13 : format de `NOM.lights.json` (exemple, tableau des clés, origine dans l'OAR). Pas de fichier d'exemple dans `docs/samples/` : il viendra avec le lot de la page qui lira ce fichier.
- `docs/*/CONVERTIR_OARS.md` : convoar à côté de `oar2glb.py` (§ 1) et arrêt de `oars2site.py` sans convoar (1.15.82) ; « toutes les régions échouent d'emblée » (§ 6) ; `NOM.lights.json` dans le site (§ 3) ; nouveau § 9 : `regions_a_refaire.py` (seul dossier des OAR, avec le site, `--outils`, `--avant`, `--lumieres`, `--lancer`, garde-fous).
- `docs/*/HISTORIQUE.md` : lots 1.15.75 à 1.15.83.
- Contrôles : `verif_trad.py` sur les quatre paires (aucune erreur), `tests/readme_liens.py`.

### 09/12/2026 : 1.15.82 - garde-fous convoar ; `regions_a_refaire.py --lancer`

- Constat de Klaatou : `oars2site.py` lancé avec un dossier d'outils sans `convoar\` a échoué sur chaque OAR l'un après l'autre (161 échecs annoncés) ; la très longue commande donnée par `regions_a_refaire.py` a aussi perdu son guillemet final au copier-coller.
- `tools/oar2glb.py` : option `--check-convoar` : affiche le `convoar.exe` qui serait utilisé (`--convoar`, variable `CONVOAR`, PATH, dossier `convoar` à côté du script) et sort avec 0 s'il existe, 1 sinon ; rien n'est converti et aucun journal n'est écrit (une conversion en cours dans le même dossier garde le sien). Textes `py.oar2glb.help.check_convoar`, `py.oar2glb.convoar_trouve_0` (cinq langues).
- `tools/oars2site.py` : sauf avec `--reuse-glb`, demande `--check-convoar` à `oar2glb.py` (1.15.82 ou plus récent, avec les `--oar2glb-arg`) avant le premier OAR ; convoar introuvable : arrêt, aucune région convertie, aucun site créé (`py.oars2site.erreur_convoar`, cinq langues).
- `tools/regions_a_refaire.py` : `outils_prets` : pas de commande si le script manque, si `oar2glb.py` du dossier des outils est plus ancien que 1.15.82 (il retournerait mal les sculpts et n'écrirait pas les lumières) ou s'il ne trouve pas convoar. Nouvelle option `--lancer` : après le rapport, lance lui-même `oars2site.py` (avec le site) ou `oar2glb.py` OAR par OAR (sans site), avec un bilan ; plus de ligne à copier. Antislashs de la documentation du script doublés (avertissement `invalid escape sequence` de Python 3.12 et plus).
- Tests : `tests/regions_a_refaire.py` (faux outils : version trop ancienne, convoar absent, `--lancer` avec et sans site, échec compté) ; `tests/oars2site.py` (arrêt avant le premier OAR, `--check-convoar` sans journal) ; échouent sur le code d'avant. Non essayé : Windows.

### 09/12/2026 : 1.15.81 - `oar2glb.py` écrit les lumières de l'OAR dans `X.lights.json` ; `oars2site.py` le porte dans le site

- But : reconvertir les OAR une seule fois ; la page lira ce fichier dans des lots suivants, sans nouvelle conversion (format figé, `version` 1).
- `tools/oar2glb.py` : `lumieres_json` ; après l'écriture du GLB, `X.lights.json` à côté (même nom que l'OAR), seulement si l'OAR a des lumières ; un ancien `X.lights.json` est retiré au début de chaque conversion. Contenu : `version`, `generator`, `frame` (`gltf` : repère du GLB, X, Z, -Y d'OpenSim, en mètres), `lights` : pour chaque prim qui éclaire, `name`, `uuid`, `position`, `color` (0 à 1), `intensity`, `radius`, `falloff`, `cutoff`, `invisible`, et pour un projecteur `projector` : `fov` (radians), `focus`, `ambiance`, `texture` (UUID), `direction` (axe -Z de la prim ; sens réel du faisceau à vérifier sur un vrai OAR). Objets hors région ignorés (même règle que `drop_far`, sur la racine). `axe_projecteur` sert aussi à `--diag`. Message `py.oar2glb.lum_ecrites` (cinq langues).
- `tools/oars2site.py` : le fichier suit le GLB dans le dossier de travail (aussi avec `--reuse-glb`), puis est copié en `site\NOM\NOM.lights.json` (GLB seul ou tuiles) ; une région reconvertie sans lumière perd l'ancien fichier.
- Tests : `tests/lumieres_oar.py` (contenu, repère, projecteur, prim invisible, hors région, conversion complète avec un faux convoar, retrait à la reconversion) ; `tests/oars2site.py` (fichier dans le site, pas à côté de l'OAR, en GLB seul et en tuiles, retiré quand l'OAR n'a plus de lumière) ; échouent sur le code d'avant. Essai sur l'OAR de PalmIsland (convoar sous Mono) : 12 lumières écrites. Non essayé : Windows. Documents en retard : `docs/*/CONVERTIR_OARS.md` et le manuel ne citent pas encore `X.lights.json`.

### 09/12/2026 : 1.15.80 - `regions_a_refaire.py` : commandes avec le dossier des outils (`--outils`)

- Rapport sur les seuls OAR : il se termine par une ligne PowerShell qui lance `oar2glb.py` sur chaque OAR à reconvertir (`foreach ($o in @(...)) { python "...\oar2glb.py" $o --nopause }`) ; chaque GLB s'écrit à côté de son OAR.
- Nouvelle option `--outils DOSSIER` : dossier de `oar2glb.py` (avec `convoar\` à côté) et de `oars2site.py`, cité en chemin complet dans les commandes ; par défaut `dist\` du dépôt quand l'outil est lancé depuis `tools\`, sinon le dossier de l'outil (il peut donc être copié à côté des outils). Script absent du dossier : la commande n'est pas donnée et le rapport le dit. Aucun chemin d'installation n'est écrit dans le code.
- Avec le dossier du site, la commande `oars2site.py` utilise aussi ce dossier (chemins complets) au lieu de `.\oars2site.py` à lancer depuis le dossier des outils.
- Chemins entre guillemets doubles, `` ` `` et `$` neutralisés pour PowerShell.
- Test `tests/regions_a_refaire.py` (commande par défaut avec `dist\`, `--outils` sans puis avec `oar2glb.py`, dossier contenant `$`, commande `oars2site.py` avec site ; échoue sur le code d'avant). Non essayé : Windows, PowerShell (la ligne n'a pas été exécutée ici).

### 09/12/2026 : 1.15.79 - `regions_a_refaire.py` avec le seul dossier des OAR : rapport sans GLB ni site

- Lancé avec un seul argument (le dossier des OAR), l'outil ne regarde aucun GLB ni site : une ligne par OAR avec le nombre de sculpts, dont ceux à texture tournée (rotation de la face 0 qui n'est pas un multiple de 180° : ceux que la 1.15.15 retournait sur le mauvais axe ; un `TextureEntry` illisible compte comme tourné), le nombre de lumières, dont les projecteurs ; état « A RECONVERTIR » (sculpts), « lumieres a reprendre plus tard » (lumières seules), « rien » ou « ILLISIBLE » ; bilan, liste des régions à reconvertir, aucune commande. L'outil ne sait pas si une région a déjà été reconvertie : chaque OAR concerné reste listé.
- `analyser_oar` remplace `compter_lumieres` (un seul passage sur l'archive, même critère de sculpt que `a_des_sculpts`, rotation lue par `oar2glb.te_uv_face0`) ; avec le dossier du site, rien ne change.
- Correction de l'entrée 1.15.77 : PalmIsland a 44 sculpts à texture tournée de 90° ou 270°, pas 45 (39 à 90°, 5 à 270° ; recompté sur son OAR).
- Test `tests/regions_a_refaire.py` (rapport sur les seuls OAR : sculpts tournés de 90° et 270° comptés, pas ceux de 0° ni 180°, lumières seules, OAR vide, OAR illisible, bilan sans commande ; échoue sur le code d'avant). Essai sur l'OAR de PalmIsland : 147 sculpts dont 44 à texture tournée, 12 lumières. Non essayé : Windows, un dossier de nombreux OAR.

### 09/12/2026 : 1.15.78 - la marque des sculpts suit la région en tuiles ; `regions_a_refaire.py` la lit partout

- Défaut connu depuis la 1.15.15 : `glb2tiles.py` ne recopiait pas `asset.extras` du GLB d'origine ; la vue d'ensemble d'une région en tuiles n'avait donc jamais la marque des sculpts, et `regions_a_refaire.py` la classait « A REFAIRE » même reconvertie. Une région sans tuiles (`NOM.glb` dans le site) n'était jugée que sur la date.
- `tools/glb2tiles.py` : `MARQUES_SOURCE` (`sculptV`, `sculptUV`) ; les marques présentes dans `asset.extras` du GLB d'origine sont recopiées dans `X.tiles.json` (au premier niveau, comme `waterHeight`), dans `asset.extras` de chaque tuile et de la vue d'ensemble. Les autres extras d'`asset` ne sont pas recopiés. `X.tiles.json` n'est pas compressé par `--compress` : la marque y est sûre (gltfpack peut réécrire `asset`, non vérifié).
- `tools/regions_a_refaire.py` : `region_corrigee` ; le premier fichier présent décide : `NOM.tiles.json`, puis `NOM.overview.glb`, puis `NOM.glb` ; aucun lisible : la date de `NOM.config.json`, comme avant.
- Tests : `tests/glb2tiles.py` (marque recopiée partout, rien sans marque, niveau d'eau toujours repris) ; `tests/regions_a_refaire.py` (`X.tiles.json` avec et sans marque, région sans tuiles avec `sculptUV` et avec `sculptV` seule) ; échouent sur le code d'avant. Essai sur PalmIsland reconverti (1.15.77) puis découpé : `PalmIsland.tiles.json` porte `sculptUV`, la région est « ok (corrige, marque) ». Non essayé : Windows, `--compress`.

### 09/12/2026 : 1.15.77 - sculpts : retournement dans le repère de la texture (palmes à texture tournée remises à l'endroit)

- Constat de Klaatou sur PalmIsland après la 1.15.15 : palmiers redressés sauf un bouquet à l'ouest de l'île. Mesuré ici sur son OAR (convoar 2.0.6 sous Mono, rendus avant / après) : les groupes « palm 116 » et « Primitive » ont des palmes dont la texture est tournée de 90° ; convoar les donnait à l'endroit, la 1.15.15 les retournait.
- Cause : convoar applique aux UV la transformation de texture de la face (répétitions, décalage, rotation : `PrimToMesh.cs`, `TransformTexCoords` de libopenmetaverse) ; son erreur porte sur `v` **avant** cette transformation. Retourner `v` après coup ne vaut que pour une texture non tournée (et à un décalage près) ; avec une rotation de 90° ou 270°, c'est `u` qu'il faut retourner. PalmIsland : 44 sculpts tournés de 90° ou 270°, 1 de 180°, sur 147 (44 et non 45 : recompté en 1.15.79).
- `tools/oar2glb.py` : `te_uv_face0` lit répétitions, décalages et rotation de la face 0 dans le `TextureEntry` (formats de libopenmetaverse) ; `parse_object` les garde (`uvt`) pour les sculpts ; `sculpt_uv_matrice` donne UV' = M F M⁻¹ (UV − c) + c ; `flip_sculpt_v` l'applique par mesh ; un mesh partagé par des sculpts de transformations différentes, ou au `TextureEntry` illisible, est laissé tel quel (message `py.oar2glb.sculpt_v_mixte_0`, cinq langues) ; message `py.oar2glb.sculpt_v_0_mesh_es` précisé.
- **Nouvelle marque `asset.extras.sculptUV`** (au lieu de `sculptV`) ; un GLB qui porte l'une ou l'autre n'est jamais retraité. `tools/regions_a_refaire.py` ne tient plus une région pour corrigée que si sa vue d'ensemble porte `sculptUV` : **les régions converties entre la 1.15.15 et la 1.15.76 sont à reconvertir** (celles qui ont des sculpts). Défaut connu, non corrigé : `glb2tiles.py` ne recopie pas `asset.extras` dans la vue d'ensemble d'une région en tuiles, qui reste donc « A REFAIRE » après reconversion.
- Tests : `tests/sculpt_v.py` (lecture du `TextureEntry`, matrice, rotation 90° et 270°, décalage, mesh partagé de transformations différentes, `TextureEntry` illisible, marque ; échoue sur le code d'avant) ; `tests/regions_a_refaire.py` (marques `sculptV` seule et `sculptUV`). Rendu de PalmIsland reconverti : les deux groupes de l'ouest à l'endroit, « palm group » toujours à l'endroit. Non essayé : Windows, d'autres OAR.

### 09/12/2026 : 1.15.76 - `regions_a_refaire.py --lumieres` : les régions dont l'OAR a des lumières

- `tools/regions_a_refaire.py` : nouvelle option `--lumieres` ; pour chaque OAR du dossier : « A RESCANNER (N lumière(s), dont M projecteur(s)) », « ok (aucune lumière) » ou « ILLISIBLE », avec « pas encore dans le site » quand la région n'y est pas ; bilan et liste des régions. Aucune commande `oars2site` n'est donnée : la conversion des lumières n'existe pas encore, une reconversion n'y changerait rien.
- Lecture des lumières par `lumiere_partie` de `tools/oar2glb.py` (lot 1.15.75), sans seconde implémentation ; une forme XML illisible est sautée. Sans `--lumieres`, le classement des sculpts ne change pas.
- Test `tests/regions_a_refaire.py` (nouveau : les deux modes ; échoue sur le code d'avant). Non essayé : Windows, un vrai dossier d'OAR.

### 09/12/2026 : 1.15.75 - `oar2glb.py --diag` relève les lumières et les projecteurs de l'OAR

- Premier pas vers les lumières des OAR : relevé seulement, rien n'est encore converti (ni dans le GLB, ni dans les zones).
- Formats lus dans le code d'OpenSim (`SceneObjectSerializer.cs`, `PrimitiveBaseShape.cs`) : lumière dans le XML de la prim (`<LightEntry>`, `LightColorR/G/B`, `LightIntensity`, `LightRadius`, `LightFalloff`, `LightCutoff`), à défaut dans le paramètre supplémentaire 0x20 de `<ExtraParams>` ; projecteur seulement dans le paramètre 0x40 (UUID de la texture, FOV en radians, focus, ambiance). `<LightEntry>false</LightEntry>` l'emporte sur un 0x20 resté dans le bloc ; un projecteur sans lumière allumée n'est pas compté.
- `tools/oar2glb.py` : `extra_param`, `lumiere_partie`, clé `light` de chaque partie (`parse_object`), `diag_lumieres` appelé après `diag`. Sortie : un titre (nombre de prims qui éclairent, dont les projecteurs), une ligne par lumière (nom, UUID, position monde X, Y, Z d'OpenSim, couleur `#rrggbb`, intensité, rayon, atténuation, prim invisible signalée car retirée du GLB par défaut), et pour un projecteur une ligne de plus (angle, focus, ambiance, texture, axe -Z de la prim dans le repère de la région ; le sens réel du faisceau reste à vérifier sur un vrai OAR) ; OAR sans lumière : une ligne qui le dit.
- Textes `py.oar2glb.lum_*` (5 clés) et aide de `--diag` en cinq langues (it, de, es de ma main, non relus). `docs/REFERENCE_OPTIONS.md` change au build (aide de `--diag`).
- Test `tests/lumieres_oar.py` (nouveau : lecture XML, 0x20, 0x40, cas refusés, puis `--diag` sur un OAR fabriqué, en français et en anglais ; échoue sur le code d'avant). Non essayé : Windows, un vrai OAR avec lumières.

### 09/12/2026 : 1.15.74 - README et vue d'ensemble : DJ, groupes, scènes

- `README.fr.md` et `README.md` : la ligne « DJ et régie » est réécrite pour un lecteur qui ne connaît rien (le DJ, les groupes de projecteurs, les scènes, renvoi au « Démarrage rapide » du tutoriel du DJ).
- `VUE_ENSEMBLE.md` et `OVERVIEW.md` : ligne d'état remise à la version 1.15.74.
- Aucun code ne change. Non essayé : Windows, Edge.

### 09/12/2026 : 1.15.73 - documents des lots 1.15.70 à 1.15.72 : démarrage rapide du tutoriel du DJ, groupes, scènes, régie

- `TUTO_DJ.md` et `DJ_TUTORIAL.md` : nouvelle section **« Démarrage rapide »** (un premier spectacle à copier : une musique, trois projecteurs dont deux en groupe, trois scènes, dix minutes) ; § 3.1 (groupes), nouveau § 3.7 (scènes), § 5.5 (clé `group`), nouveau § 5.6 (`NOM.scenes.json`), § 7.2 (`light @GROUPE`, `light Z1,Z2`, `--zones`).
- `MANUEL.md` et `MANUAL.md` : § 5.25 (clé `group`), § 5.20 (groupes dans la fenêtre DJ, section « Scènes », régie par groupe, scènes du DJ). `REFERENCE_JSON.md` : clé `group` (§ 11.4), ligne `NOM.scenes.json` (§ 11.1), nouveau § 11.12.5. `INDEX.md`, `PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md` (§ 19), historiques (lignes 1.15.70 à 1.15.73).
- Exemple `docs/samples/region.scenes.sample.json` ; les deux projecteurs de `region.zones.sample.json` ont le groupe `stage` ; `tests/samples.py` : 15 exemples, et chaque commande de l'exemple de scènes est comprise par la régie.
- Aucun code ne change. Textes comparés au code : `src/gen_tpl.py` (`lgrp`, `scenesUrl`), `src/template.html` (`scLoad`, `scLine`, `scPlay`), `tools/regie.py` (`lire_groupes`, `analyser`), `src/presence_server.py` (message `light` avec `zones`). L'exemple du démarrage rapide a passé `clean_zones` et l'analyseur de la régie.
- Non essayé : Windows, Edge.

### 09/12/2026 : 1.15.72 - scènes du DJ : un bouton joue une suite de commandes (`NOM.scenes.json`)

- Nouveau fichier facultatif `NOM.scenes.json`, à côté de `NOM.zones.json` (mode modulaire) : `[{"name": "Ouverture", "do": ["light @plateau off", "radio console couper", "wait 3", "light face on"]}]`, 32 scènes de 200 lignes au plus, nom de 40 caractères. Les commandes sont celles de la régie (`tools/regie.py`) : `light ZONE|Z1,Z2|@GROUPE on|off`, `radio ZONE on|off`, `attente ZONE lancer|arreter` et `video ZONE lancer|arreter` (aussi `perm ... start|stop`), `live ZONE pause|resume|stop`, `mute on|off`, `wait SECONDES`, mêmes synonymes, `#` pour un commentaire.
- Fenêtre DJ (DJ ou créateur seulement) : section « Scènes », un bouton « ▶ Jouer » par scène ; pendant une scène, sa ligne dit « Ouverture : ligne 3 / 4 », son bouton devient « ■ Arrêter » (la suite n'est pas jouée) et les autres sont désactivés ; un message dit la fin, l'arrêt, ou la ligne où un ordre n'a pas pu partir. Les commandes partent de la page à 0,35 s d'intervalle (le serveur jette un ordre du même genre arrivé moins de 0,2 s après le précédent) : fermer la page arrête la scène.
- Une scène mal écrite (commande incomprise, zone absente ou d'un autre type, groupe inconnu, aucune commande) est montrée « (erreur) », désactivée, la ligne en faute dans la bulle. Les zones sont vérifiées contre celles de la page (projecteur pour `light`, radio pour `radio`, zone musique ou écran `sync: "dj"` pour `attente` / `video`, zone musique avec `live` pour `live`).
- Le fichier n'est lu qu'à l'ouverture de la fenêtre DJ (relu à chaque ouverture, sauf pendant une scène) : un visiteur ne le demande jamais. La coquille passe son adresse à la page (`scenesUrl`, `src/gen_tpl.py`) ; une page autonome n'a pas de scènes. Le serveur de présence ne change pas.
- Textes `page.dj.sc.*` (17 clés) en cinq langues (it, de, es de ma main, non relus).
- Test `tests/scenes_dj.py` (nouveau : page modulaire, deux onglets, vrai serveur ; échoue sur le code d'avant). Suite complète relancée ici : voir le message de livraison.
- Non essayé : Windows, Edge. Documents (manuel, tutoriel du DJ, `REFERENCE_JSON`) : à la validation.

### 09/12/2026 : 1.15.71 - régie : projecteurs par groupe (`light @GROUPE`) ou par liste (`light Z1,Z2`)

- `tools/regie.py` (mode commandes) : `light @scene off` allume ou éteint d'un seul ordre les projecteurs du groupe `scene` (clé `group`, 1.15.70), lus dans le fichier de zones du site donné par la nouvelle option `--zones` (fichier ou adresse `http(s)://`, nom du groupe ramené comme dans les zones : minuscules, chiffres, `-` et `_`) ; `light face,jardin off` fait de même pour une liste (sans espace, doublons retirés). 64 projecteurs au plus par ordre ; l'ordre est réussi quand le salon a vu chaque projecteur changer.
- Refusés avant toute connexion (code 2) : groupe inconnu (les groupes connus sont cités), `@GROUPE` sans `--zones`, groupe ou liste pour une radio, `--zones` hors du mode commandes. `--dry-run` montre les projecteurs de chaque groupe ou liste.
- Sans réponse avec une liste, le message cite un serveur de présence plus ancien que 1.15.70 (il ignore la liste) ; erreur `full` expliquée (plus de 64 projecteurs éteints dans le salon).
- Test `tests/regie_commandes.py` : partie 7 (7 contrôles, rouges avec l'ancienne régie, verts après). Aucun fichier de `dist\` ne change (la régie est dans `tools\`).
- Non essayé : Windows. Documents (tutoriel du DJ, manuel) : à la validation.

### 09/12/2026 : 1.15.70 - groupes de projecteurs (clé `group`), allumés et éteints d'un coup par le DJ

- Zones `light` : nouvelle clé `group` (interne `lgrp`) : minuscules, chiffres, `-` et `_`, 40 caractères au plus (comme un identifiant), écrite seulement si elle est remplie ; une valeur qui n'est pas du texte est ignorée. Miroir `zone_in` / `zone_out` / `clean_zones` (`src/gen_tpl.py`) et `zoneIn` / `zoneOut` / `cleanZone` (`src/core.js`) ; sur une zone qui n'est pas un projecteur, message `ignored`.
- Viewer : champ « Groupe » dans la fiche d'un projecteur.
- Serveur de présence : `{t:'light', zones:[...], op:'on'|'off', key?}` allume ou éteint jusqu'à 64 projecteurs d'un seul message (un message par projecteur ne marcherait pas : le serveur ne garde qu'un `light` toutes les 0,2 s par visiteur) ; doublons et éléments qui ne sont pas du texte ignorés ; `get` ignoré avec une liste ; un groupe qui dépasserait 64 projecteurs éteints est refusé en entier (`lighterr` `full`). Le serveur rediffuse un message `light` par projecteur : une page plus ancienne suit donc aussi un groupe. **Un serveur plus ancien ignore la liste sans rien dire : `presence_server.py` est à redéployer sur la VM.**
- Fenêtres DJ et Voix : une ligne par groupe (« Groupe scene : 2 / 4 allumés »), un bouton pour tout le groupe (« Tout éteindre » tant qu'un projecteur du groupe est allumé, sinon « Tout allumer ») et un triangle qui déplie les projecteurs du groupe (replié par défaut) ; les projecteurs sans groupe gardent leur ligne.
- Textes : `page.vc.light.grp`, `page.vc.light.grp.on`, `page.vc.light.grp.off`, `page.vc.light.grp.tip`, `viewer.zf.light.group`, en cinq langues (it, de, es de ma main, non relus par un locuteur natif).
- Tests : `tests/projecteurs_groupe.py` (nouveau, serveur et page : 8 échecs sur le code d'avant, vert après) ; `tests/zone_light.py` (miroir de `group`, champ Groupe du viewer). Relancés ici et verts : `zone_light`, `dj_fenetre`, `regie_commandes`, `voix_cle_http`, `v42`, `i18n`, `smoke`, `presence_voice`, `presence_sync`, `live_page`, `zone_video_dj` ; `audio_dj_page` : un échec sur trois lancements (instabilité déjà notée, sans lien avec les projecteurs).
- Non essayé : Windows, Edge. Documents (manuel, `REFERENCE_JSON` § 11.4, tutoriel du DJ) : à la validation.

### 09/12/2026 : 1.15.69 - règle 30 : dernier « their » pour une personne

- `CHANGELOG.fr.md` (ligne en anglais de l'entrée du serveur de présence, option `--creators`) : « the origins of their pages » devient « the origins of his pages » (un créateur), comme dans `CHANGELOG.md`.
- Relecture de tous les « they / them / their / themselves » de l'arbre (hors `dist\`, bibliothèques et archives) : plus aucun ne désigne une seule personne ; ceux qui restent désignent des choses ou plusieurs personnes (visiteurs, créateurs).

### 08/12/2026 : 1.15.68 - relecture : l'historique est complété des lots 1.15.51 à 1.15.67

- `HISTORIQUE.md` (et `HISTORY.md`) : le tableau s'arrêtait à la 1.15.50 ; une ligne par lot de la 1.15.51 à la 1.15.68 est ajoutée, reprise des titres du CHANGELOG (les dates et versions de toutes les autres lignes ont été comparées au CHANGELOG : aucun écart).

### 08/12/2026 : 1.15.67 - relecture : renvois erronés vers les procédures

- `MANUEL.md` § 10 (quatre endroits) : « procédures § 9.1 » visait une section qui n'existe pas ; la règle « la présence au même endroit que la page » et le conseil `wss://` sont dans `PROCEDURES.md` § 11. « Procédures § 5.6, point 7 » (note aux créateurs) est `PROCEDURES.md` § 6, point 7.
- `PROCEDURES.md` § 11 : « relance toujours le serveur après `python build.py` (section 6, étape 6) » est l'étape 8 (l'étape 6 est le journal des visites).
- `PROCEDURES_SIMPLES.md` § 14 : le bouton d'essai du flux dit « Flux : lecture (5 s) » (`viewer.zf.cast.playing`), pas seulement « Flux : lecture ». Tous les autres renvois des documents vers le manuel et vers les procédures ont été comparés aux titres (seule reste l'ancienne numérotation citée dans `HISTORIQUE.md`, volontairement).

### 08/12/2026 : 1.15.66 - relecture : limites de `regions.json`, nombre de tests, trois zips, vue d'ensemble, numéros de lignes périmés

- `REFERENCE_JSON.md` § 11.6 (français et anglais) : les limites des fiches de carte appliquées par `clean_map` (`src/gen_tpl.py:843-871`) sont écrites : `id` et `spawn` 40 caractères (minuscules, chiffres, `-` et `_`) ; `url` 600 caractères, `http(s)://` ou relative, tout autre schéma écarté ; `x`, `y` entre -1 000 000 et 1 000 000 ; `presence` doit commencer par `ws://` ou `wss://` (300 caractères), sinon il est vidé sans message ; `room` 64 caractères, autres signes retirés.
- `DEVELOPPEMENT.md` : la suite compte plus de 170 fichiers (`tests/tout.py --liste` en donne 179), pas 70 ; la release a trois zips (un par dossier de `paquets/`, `fabriquer_paquets.py:45`), pas deux.
- `VUE_ENSEMBLE.md` : ligne d'état portée à 1.15.66 (elle disait 1.15.32) ; l'option pour retirer l'icône n'est plus dans « Ce qui reste à faire » (la clé `credit` et `--no-credit` existent, manuel § 7.62).
- `MODELE_DE_MENACE.md` et `ETUDE_MEGAREGION.md` : numéros de lignes remis à ceux du code actuel (`frameSrc`, `sandbox`, `esc()`, texte du chat par nœuds, `max_size`, `safeRel`, `lib_url`). `CREATEURS.md` a été vérifié contre le code : rien à changer.

### 08/12/2026 : 1.15.65 - le seuil de transparence des feuillages est limité à 0..0,5

- `foliageCutout` était documenté de 0 à 0,5 (`REFERENCE_JSON.md`, aide de `--foliage-cutout`, curseur du viewer) mais le générateur acceptait de 0 à 1 : `--foliage-cutout 0.8` était écrit tel quel. Il est maintenant limité à 0..0,5 aux deux endroits où la valeur entre (`clamp` de la ligne de commande, `src/gen_tpl.py:2720`, et `build_cfg`, qui couvre aussi `--update` et les réglages mémorisés, `:1654`). Défaut (0,12) et viewer inchangés.
- Ajouté : `tests/foliage_borne.py` (sept valeurs par `build_cfg`, et la limite de la ligne de commande). Lancer `python build.py` (le générateur est dans `dist/glb2html.py`).
- Pas changé : un `NOM.config.json` modifié à la main est lu tel quel par la page, comme pour toute clé numérique.

### 08/12/2026 : 1.15.64 - relecture : `REFERENCE_JSON.md`, un projecteur n'a ni rayon, ni nom, ni cône

- `REFERENCE_JSON.md` § 11.4, lignes `radius`, `showName` et `cone` (français et anglais) : la colonne « concerne » citait `model` seul comme exception (décor : ni rayon, ni repère, ni nom) mais pas `light`, que le code traite de la même façon (`deco = v in ("model", "light")`, `src/gen_tpl.py:266` ; ces clés sont signalées comme ignorées). `light` est ajouté aux trois cellules ; `showName` ne citait pas non plus `model` seul.

### 08/12/2026 : 1.15.63 - relecture : le muet du public demande un orateur ou un DJ

- Depuis la 1.15.38 (vérifié en 1.15.40), le muet du public est accepté quand le salon a un orateur **ou un DJ** (`src/presence_server.py:1194`, commande `muet` de la console, et `:2285`, message `speaker` avec `mute`) ; seul un salon sans l'un ni l'autre est refusé (`nospeaker`). Les textes disaient encore qu'il fallait un orateur : aide de la console du serveur (`muet <salon> on|off`) et message « pas d'orateur » (cinq langues ; le texte français garde « pas d'orateur », que `tests/presence_live.py` cherche), `MANUEL.md` (message `speaker` avec `mute`, et commandes de la console), `PROCEDURES.md` § 6 étape 5. Corrigé ; le tutoriel du DJ disait déjà « un orateur ou un DJ ». Italien, allemand, espagnol : même changement, non relu par un natif.
- L'aide de la console est incluse dans `dist/presence_server.py` : lancer `python build.py`.

### 08/12/2026 : 1.15.62 - relecture : le message « zone vide » cite aussi `light`

- Message « zone non affichée : rien à montrer ni à faire (il faut link, portal, ha, radio, music, image, video, model ou arrival) » (`core.zmsg.empty` de la page et `py.glb2html.zmsg.empty` du générateur, cinq langues) : un projecteur est une zone qui n'a besoin de rien d'autre, et le code l'exempte de ce message comme image, video et model (`src/core.js:2848`, `src/gen_tpl.py:261`), mais la liste ne le nommait pas. `light` est ajouté à la liste. Italien, allemand, espagnol : le même mot ajouté, non relu par un natif.
- Les messages sont inclus dans `dist/index.html`, `dist/carte.html` et `dist/glb2html.py` : lancer `python build.py`.

### 08/12/2026 : 1.15.61 - relecture : durée d'un ban depuis la page

- `MANUEL.md` (modération, fenêtre et message) : un ban demandé depuis la page (message `mod`) est limité à 525 600 minutes, soit un an (`src/presence_server.py:1381` : `min(minutes, 525600)`) ; une durée plus longue est ramenée à un an. Le manuel disait seulement « 60 par défaut, 0 = définitif ».
- Remarqué, pas modifié : la commande `bannir` de la console (`src/presence_server.py:1480`) n'applique pas cette limite.

### 08/12/2026 : 1.15.60 - relecture : la haute résolution est « au moins » quatre fois plus lourde

- Infobulle de la case « Haute résolution » (`page.q.retina.tip`, cinq langues) et `REFERENCE_JSON.md` (`retina`), français et anglais : « environ quatre fois plus lourde » devient « au moins quatre fois plus lourde ». La page dessine avec un ratio de pixels d'au moins 2 et d'au plus 3 (`src/core.js:432` : `min(max(devicePixelRatio, 2), 3)`) : quatre fois plus de pixels sur un écran 2x, jusqu'à neuf sur un écran 3x. L'aide de `--retina` disait déjà « rendu x2 minimum » et ne change pas.
- Les textes de la page sont inclus dans `dist/index.html` et `dist/carte.html` : lancer `python build.py`. Italien, allemand, espagnol : même changement de formule, non relu par un natif.

### 08/12/2026 : 1.15.59 - relecture : `readme.html` des paquets contre le code

- `paquets/region-simple/site/readme.html`, `paquets/salle-concert/site/readme.html` (section 2, depuis un OAR), français et anglais : « Il faut Windows, Python 3.9 » était faux deux fois. `oar2glb.py` marche aussi sous Linux avec Mono (essayé sur Debian 13, petites régions ; macOS non essayé : `GUIDE.md` § 1.2, `tools/oar2glb.py:827`), et il demande Python 3.8 (mesuré avec `vermin` : 3.8 ; 3.9 est le minimum de `glb2html.py`, pas de la conversion). Même formulation que `GUIDE.md` § 1.2.
- Vérifié et laissé tel quel : les `README.txt` des trois paquets et les lanceurs disent Python 3.7 (mesuré : 3.7).

### 08/12/2026 : 1.15.58 - relecture : manuel § 5.25 et § 7.70 contre le code

- `MANUEL.md` § 5.25 (projecteurs) : « même balayage pour tous » disait que le balayage utilisait l'horloge `Date.now()` de l'ordinateur du visiteur, sans serveur. Depuis la 1.15.38 il utilise l'horloge du serveur de présence quand la page y est connectée (`lightNowMs`, `src/core.js`), et `Date.now()` sinon.
- `MANUEL.md` § 7.70 (prendre / conduire un objet), quatre erreurs : la molette **tourne** un objet porté, de 15 degrés par cran (elle ne le rapproche ni ne l'éloigne) ; **Y** ne marche **qu'au volant** (cap de 90 degrés vers la gauche par appui), pas sur un objet porté ; l'objet est celui que l'on vise au centre de l'écran, à moins de 6 m, et il est refusé dans une région en tuiles (pas « près d'un objet ») ; **H** montre une ligne **U** et une ligne **J**, la touche **Y** étant dans la ligne **J**.
- `README.fr.md`, `README.md` : la ligne des touches U, J et Y, ajoutée en 1.15.57, disait que **Y** tourne l'objet : corrigée de la même façon.

### 08/12/2026 : 1.15.57 - relecture : `README.fr.md` et `README.md` contre le code

- `README.fr.md`, `README.md` : les projecteurs (manuel § 5.25), la fenêtre DJ et la régie `tools/regie.py`, les touches U, J et Y (manuel § 7.70) et l'effet de `--no-fly` sur la touche de décollage manquaient ; la ligne des tests disait `v51.py` pour le dernier fichier de version (c'est `v52.py`) et ne donnait pas `python tests/tout.py`. Toutes les autres options, commandes de console, touches, paragraphes du manuel, chiffres (53 radios, 6 images, 6 régions de la démo) et versions de Python ont été vérifiés contre le code et sont justes.
- `docs/fr/GUIDE.md`, `docs/en/GUIDE.md` : le titre du § 1.2 disait « Windows seulement » alors que le texte dessous décrit Linux avec Mono : il dit maintenant « Windows ; Linux avec Mono ».

### 08/12/2026 : 1.15.56 - relecture : `docs/fr/INDEX.md` et les entrées anglaises du CHANGELOG des lots du DJ

- `docs/fr/INDEX.md` : la phrase sur les noms des documents anglais ne citait pas le tutoriel du DJ : elle le cite maintenant, comme l'index anglais cite le français (la paire passe de 1 erreur à aucune).
- `CHANGELOG.md` : les entrées anglaises des lots du DJ portaient des libellés français de l'interface et un code `sig` que les entrées françaises n'avaient pas, et un `welcome` sans marques de code ; `wait SECONDES` et `NOM.config.json` étaient traduits en mots anglais. Elles sont remises en accord avec les entrées françaises (la paire passe de 4 erreurs à aucune).

### 08/12/2026 : 1.15.55 - tutoriel du DJ : le code anglais redevient celui du français

- `docs/en/DJ_TUTORIAL.md` : les blocs de code et les codes en ligne avaient été traduits (espaces réservés `ADRESSE`, `SALON`, `NOM`, `CHEMIN`, identifiants de zones `projo1`, `ecran-dj`, noms de morceaux, `MON-SITE`) : ils redeviennent ceux du français, comme dans le manuel et la référence JSON, pour qu'une commande copiée dans l'une ou l'autre langue marche pareil. Les libellés et les commentaires restent en anglais ; les alias français des commandes sont expliqués sans marques de code.
- `verif_trad.py` : `DJ_TUTORIAL.md` et `TUTO_DJ.md` sont maintenant connus comme les deux versions d'un même document (`EQUIV`), et les dossiers `../en/` et `../fr/` sont traités comme un seul. La paire passe de 19 erreurs à aucune.

### 08/12/2026 : 1.15.54 - traductions des textes du DJ (it, de, es) et corrections

- `src/i18n/it.json`, `de.json`, `es.json` : les **56 clés qui manquaient** sont traduites (projecteurs `page.vc.light.*` et `viewer.zf.light.*`, radios du DJ `page.vc.radio.*`, `page.radio.cut`, objets pris et conduits `page.carry.taken` et `page.help.*`, bouton Projecteurs `page.q.spots*`, éclairage `ambient`, trois messages `sculpt_v` d'`oar2glb`). Elles retombaient sur l'anglais.
- Corrections : de `page.dj.off` (« Ihre » devient « Deine », tutoiement partout) ; it `page.dj.end.tip` et `page.dj.mute.box.tip` (« relatore » devient « oratore », comme les boutons) ; es `page.dj.end.tip` (le bouton s'appelle « Terminar como orador ») ; de : « Warteliste » et « Warteschlange » deviennent « Warteschleife » (musique d'attente, pas file d'attente) dans `page.vc.live.perm*` et `page.dj.pl.none`.
- Les 5 langues : `page.vc.live.err.nokey` renvoyait au « champ du mode orateur » (introuvable sans voix) : il renvoie au champ « Clé du salon ». `page.dj.me.tip` disait « tu es DJ par défaut », ce qui est faux (le créateur lance avec sa clé sans être DJ, `djStart`) : il dit « Te désigner comme DJ (clé du salon) ».
- Manuel FR et EN § 5.20 : le champ de la clé se trouve aussi dans la fenêtre Voix sans voix (1.15.52) et dans la fenêtre Visites.
- Non relu par un locuteur natif : les 168 nouveaux textes it / de / es sont de ma main. `dist/` à refaire par la construction.

### 08/12/2026 : 1.15.53 - règle 30 : « he », jamais « they », pour une personne (pages des paquets)

- `paquets/region-simple/site/readme.html`, `paquets/salle-concert/site/readme.html` et `paquets/galerie-photos/site/galerie.html` : « when they start walking » devient « when he starts walking » (le visiteur) et « what to send them » devient « what to send him » (celui qui tient une carte partagée), soit 6 passages.
- `CHANGELOG.fr.md` : la citation anglaise de l'entrée sur les messages privés dit « his name … to write to him » (comme `CHANGELOG.md`).
- Laissés tels quels : « they / them » qui désignent des choses (fichiers, zones, matériaux, radios, touches) ou plusieurs personnes (« what your visitors see when they click »).
- `dist/` à refaire par la construction (le numéro de version change).

### 08/12/2026 : 1.15.52 - fenêtre Voix sans voix : un champ pour saisir la clé du salon

- `src/template.html` (`vDraw`) : quand la voix n'est pas disponible (page en http, ou pas en promenade), la fenêtre Voix n'offrait aucun endroit pour saisir la clé : `djSection` (1.15.40) n'affiche le champ que si une clé est déjà mémorisée, donc le créateur ne pouvait pas faire apparaître le bouton DJ depuis cette fenêtre (seules les fenêtres Visites et Modération la mémorisaient).
- Le champ « Clé du salon » est maintenant affiché dans la fenêtre Voix tant qu'aucune clé n'est mémorisée, s'il y a un live, un projecteur ou une radio et que l'utilisateur n'est pas le DJ désigné ; la clé saisie fait apparaître le bouton DJ. Avec la voix, rien ne change (le champ du mode orateur existait déjà).
- La clé est mémorisée sans vérification par le serveur, comme dans Modération et le mode orateur : le serveur refuse une mauvaise clé à la première commande.
- Essais : `tests/voix_cle_http.py` (champ présent sans clé, bouton DJ après saisie, champ absent une fois la clé mémorisée, rien sans zone DJ). Non testé ici : Windows, Edge. `dist/` à refaire par la construction.

### 08/12/2026 : 1.15.51 - règle 30 : « he », jamais « they », pour une personne dans les textes anglais

- Les « they / them / their / themselves » qui désignent une personne au singulier (DJ, créateur, visiteur, orateur, hôte, propriétaire, marcheur) deviennent « he / him / his / himself », verbe accordé (« he clicks », « he puts »), dans `CHANGELOG.md`, `README.md` et `docs/en/` (manuel, tutoriel du DJ, procédures, référence JSON, historique, guide, aperçu, créateurs, modèle de menaces).
- `src/i18n/en.json` : `page.vc.pv.tip`, `page.vc.pv.btn.tip`, `page.vc.sp.give.tip`, `viewer.zf.audio.sync.none`, `py.presence.commandes_tape_les_ici_puis_entree`, la ligne du propriétaire, `py.presence.spk.spectator`, `page.mp.ignore.tip` et deux autres. `dist/` à refaire par la construction.
- Laissés tels quels : « they / them / their » qui désignent des choses (zones, fichiers, durées, touches) ou plusieurs personnes (« the other visitors … they see »).

### 08/12/2026 : 1.15.50 - documents du DJ, des écrans communs et de la régie relus contre le code

- `docs/fr/MANUEL.md` § 5.20 : « Qui est le DJ » dit le DJ désigné (un par salon, désigné par le créateur, sans clé pour lancer, éteindre, couper) ; la durée absente d'un live n'est plus présentée comme « fin au bout de 12 h » mais comme « les visiteurs ne l'entendront pas » ; nouvelle entrée « La fenêtre DJ » (bouton DJ de la barre, Moi DJ, Désigner DJ, Fin DJ, muet du public, Projecteurs, Radios, limites de 64) ; nouvelle entrée « Régie : des commandes sans morceaux » (`--cmd`, `--scenario`, `--interactif`, commandes `light`, `radio`, `perm`, `live`, `mute`, `wait`) ; boutons « Lancer la vidéo » et « Arrêter la vidéo ».
- `docs/fr/MANUEL.md` § 5.21 : écran commun (`sync` `true` / `"first"` / `"dj"`), durées nécessaires, pas de pause ni de changement de piste au clic, recalage à 1,2 s.
- `docs/fr/REFERENCE_JSON.md` : `sync` vaut aussi pour `video`.
- `docs/fr/PROCEDURES_SIMPLES.md` : § 15 (fenêtre DJ, clé du créateur, DJ désigné, régie sans morceaux) et § 17 (écran commun).
- `docs/fr/HISTORIQUE.md` : lignes des lots 1.15.15 à 1.15.24 et 1.15.40 à 1.15.50, qui manquaient.
- Même chose en anglais (`docs/en/`). Aucun code modifié.

### 08/12/2026 : 1.15.49 - le viewer prévient quand une durée n'a pas pu être mesurée ; textes des options de listes

- `src/viewer_tpl.html` : après « Mettre à jour la liste (playlist.json) », l'état cite les fichiers dont le navigateur n'a pas pu mesurer la durée (clé `viewer.zf.audio.dur.miss`, cinq langues) : sans durées, une liste ne peut pas être commune.
- `src/i18n/*.json` : `py.glb2html.audio.dur.miss` et `py.glb2html.nodur.help` citaient seulement wav, flac, ogg, opus, mp3 et m4a pour les durées (mp4, m4v et webm sont lus depuis la 1.15.44) et ne parlaient que de `--audio-list` ; `py.glb2html.audio.help` oubliait oga, weba et webm. `docs/REFERENCE_OPTIONS.md` suit.
- Tests : `audio_durees_page` (+ l'avertissement du viewer).

### 08/12/2026 : 1.15.48 - relecture des textes du tutoriel du DJ contre le code

- `src/viewer_tpl.html` : le bouton « Mettre à jour la liste (playlist.json) » de la fiche d'une zone n'écrivait jamais de durées : pour une liste de vidéos il effaçait celles de `--video-list`, et un écran commun restait sans horloge ; il garde maintenant les durées déjà écrites (musique et vidéo) et mesure celles des fichiers nouveaux avec le navigateur (`mediaDuration`, null si le navigateur ne sait pas lire le fichier).
- `src/template.html`, `src/i18n/*.json` : la fenêtre DJ écrivait « attente arrêté » et « vidéo arrêté » (clés `page.vc.live.st.off.perm` et `.vid`, accord en français, espagnol et italien) ; `page.vc.live.err.nodurs` (cinq langues) disait que le live n'aurait « pas de fin annoncée », alors que la page ne joue pas un live dont la liste n'a pas de durées.
- `docs/fr/TUTO_DJ.md`, `docs/en/DJ_TUTORIAL.md` : recalage à 1,2 s (et non 1,5 s) ; « DJ : moi » ; sections absentes et message des Playlists ; live sans durées non joué ; micros du public (case de la fenêtre DJ pour le DJ nommé, bouton dans Voix pour le créateur) ; ligne « Saisis la clé du salon » retirée (cas impossible depuis la fenêtre DJ) ; limites de 64 précisées ; bouton du viewer décrit tel qu'il est.
- `src/gen_tpl.py` : docstring d'`audio_list` (les durées des vidéos sont écrites depuis la 1.15.44).
- Tests : `audio_durees_page` (+ viewer : liste de vidéos, durée mesurée d'un fichier nouveau).

### 08/12/2026 : 1.15.47 - tutoriel du DJ en anglais

- `docs/en/DJ_TUTORIAL.md` (nouveau) : traduction anglaise de `docs/fr/TUTO_DJ.md`, avec les libellés anglais de l'interface (Turn off, Cut the radio, Start the waiting list, Start the video, Designate DJ…).
- `docs/fr/TUTO_DJ.md` : renvoie à la version anglaise ; `docs/en/INDEX.md` : ligne « run a region as a DJ » et correspondance `TUTO_DJ.md`.
- Pas de changement de code.

### 08/12/2026 : 1.15.46 - tutoriel du DJ

- `docs/fr/TUTO_DJ.md` (nouveau) : tutoriel complet. Pour le DJ : la fenêtre DJ, projecteurs, radios, attente et live, écrans vidéo communs, micros du public, messages d'erreur. Aide-mémoire du créateur (le seul qui modifie les JSON et le contenu du site) : la clé du salon réservée au créateur et la désignation du DJ ; toutes les syntaxes de zones avec exemples (musique, `sync` `true` / `"first"` / `"dj"`, `live` dossier / adresse fixe / `true`, radio, écrans vidéo communs, projecteurs fixes et balayants) ; fabrication des listes avec `--audio-list` et `--video-list` (ordre, durées, `--dry-run`, `--no-durations`) ; la régie (enchaînement de morceaux, commandes, scénario) ; liste de contrôle avant un spectacle.
- `docs/fr/INDEX.md` : ligne « animer une région en DJ ».
- La section « Ce que permet le mode DJ » ouvre le tutoriel : possibilités son, image, lumière, et ce que le mode DJ ne fait pas.
- Pas de changement de code. Version anglaise : à faire sur demande.

### 08/12/2026 : 1.15.45 - régie : les commandes de la fenêtre DJ (projecteurs, radios, listes communes, live, micros)

- `tools/regie.py` : nouveau mode commandes, sans dossier de morceaux : `--cmd "..."` (répétable), `--scenario FICHIER` (une commande par ligne, `#` commentaire), `--interactif` (clavier ; `help`, `quit`). Commandes : `light ZONE on|off`, `radio ZONE on|off` (on : remise, off : coupée), `perm ZONE start|stop` (attente d'une zone musique ou écran vidéo commun ; synonymes `attente`, `video`), `live ZONE pause|resume|stop`, `mute on|off` (micros du public), `wait SECONDES`, avec des synonymes français (allumer, eteindre, couper, remettre, lancer, arreter, reprendre, rendre). Mêmes ordres que la fenêtre DJ, avec la clé du salon.
- Tout est vérifié avant la première commande (code 2 et numéro de ligne si une ligne est fausse) ; un scénario s'arrête à la première erreur (code 1, ligne indiquée) ; en interactif, l'erreur est affichée et on continue. `--dry-run` : analyse sans connexion. L'enchaînement de morceaux (`--dir`, `--publish`, `--url-base`, `--zone`) reste un autre mode, inchangé.
- `src/presence_server.py` : un spectateur (la régie en est un) peut envoyer `speaker` avec la clé et `mute` (micros du public coupés ou rendus), rien d'autre ; avant, le serveur ignorait tout message d'un spectateur sauf sync, light, radiocut et mod. Le serveur doit être relancé.
- Tests : `regie_commandes` (nouveau : analyse et synonymes, `--cmd` vu par un spectateur, scénario, mauvaise clé jamais écrite, mute sans puis avec DJ, interactif).

### 08/12/2026 : 1.15.44 - écrans vidéo communs, lancés et arrêtés par le DJ

- `src/core.js` : un écran vidéo accepte `sync` (`true` / `"first"` : la liste démarre au premier visiteur ; `"dj"` : elle démarre à la demande du DJ), comme une zone musique. Piste et position viennent de l'horloge du serveur de présence (liste `perm` de la zone, aucun changement du serveur) : tous les visiteurs voient la même image au même endroit ; recalage chaque seconde (dérive > 1,2 s) ; l'enchaînement des pistes suit l'horloge. Un écran commun ne se met pas en pause et ne change pas de piste au clic ; sans horloge (hors ligne), un écran `"first"` joue comme avant, un écran `"dj"` attend.
- `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html` : nettoyage de zone JavaScript et Python identiques (`sync` sur un écran vidéo), export de l'éditeur, liste « Écran commun » dans l'éditeur du viewer.
- `src/gen_tpl.py` : `--video-list` écrit aussi les durées (`durations`) : lecteurs `.mp4` / `.m4v` (boîte moov) et `.webm` / `.mkv` (EBML) sans outil externe ; sans durées, une liste de plusieurs vidéos ne peut pas être commune (une seule vidéo : la page prend la durée du fichier).
- `src/template.html` : fenêtre DJ et section DJ de Voix : un écran vidéo `"dj"` a ses boutons « Lancer la vidéo » / « Arrêter la vidéo » (clé du créateur, ou DJ désigné sans clé).
- `src/i18n/*.json` : `page.vc.live.vperm`, `.start`, `.stop`, `viewer.zf.video.sync` (fr, en, de, es, it).
- Tests : `zone_video_dj` (nouveau : vrai serveur de présence, deux onglets : rien avant le lancement, Lancer / Arrêter, même position chez les deux, enchaînement des pistes sur l'horloge, écran `first`, écran ordinaire non verrouillé ; durées webm et mp4).

### 08/12/2026 : 1.15.43 - fenêtre DJ : boutons en fin de ligne, la clé reste au créateur

- `src/template.html` : projecteurs et radios (Voix et DJ) : le texte d'état et le bouton sont sur la même ligne, le bouton en fin de ligne (alignés à droite, comme « Désigner DJ »).
- `src/template.html` : fenêtre DJ : la clé du salon, « Moi DJ » et « Désigner DJ » n'apparaissent que pour le créateur (clé mémorisée) ; un DJ désigné ne les voit pas (il n'a pas la clé et n'en a pas besoin) ; « Fin DJ » reste visible pour lui et pour le créateur.
- `src/i18n/*.json` : clé `page.dj.valid` retirée (devenue inutilisée au lot 1.15.42, ce qui faisait échouer `i18n`).
- Tests : `dj_fenetre` (+ boutons en fin de ligne, DJ désigné sans clé, le créateur met fin au DJ d'un autre).

### 08/12/2026 : 1.15.42 - fenêtre DJ : lignes en double, hauteur qui suit le contenu, radio en un bouton

- `src/template.html` : fenêtre DJ : la ligne « DJ validé » (même condition que « DJ : moi », `djMe`) est retirée ; « Moi DJ » n'apparaît que si on n'est pas DJ, « Fin DJ » que s'il y a un DJ.
- `src/template.html` : la fenêtre DJ prend la hauteur de son contenu (plafond de 92 % de l'écran, puis ascenseur) au lieu de 380 px fixes ; Voix et Modération gardent leur hauteur, car Modération se place sous Voix en comptant 380 px.
- `src/template.html` : radios (`radioCutBlock`, dans Voix et dans DJ) : un seul bouton « Couper la radio » / « Remettre la radio », qui bascule comme celui des projecteurs.
- Tests : `dj_fenetre` (nouveau : fenêtre DJ avec le vrai serveur, deux onglets : boutons, taille, radio bascule, attente lancée et arrêtée depuis la fenêtre DJ, Fin DJ).

### 08/12/2026 : 1.15.41 - --no-fly interdit tout vol sauf au créateur ; textes des lots 1.15.25 à 1.15.39o

- `src/core.js` : avec `--no-fly` (`"fly": false` dans la configuration), personne ne vole : ni l'avatar seul, ni avec un objet porté (U), ni au volant (J), par Page Haut maintenu comme par Début ; un seul contrôle, `canFly()`, aux cinq endroits qui font décoller (la 1.15.40 laissait voler l'objet conduit, et le décollage au volant par Page Haut ne regardait pas l'option) ; atterrir reste toujours possible. Le créateur vole quand même : la page lui donne `viewer.flyCheck` (clé du salon mémorisée, comme pour le bouton DJ et la Modération ; le vol ne se passe que dans la page, le serveur n'a rien à vérifier). `viewer.canFly` en lecture.
- `src/template.html` : bouton de vol, groupe Vol de l'aide, lignes U / J de l'aide et messages de prise et de montée suivent `canFly` (sans vol, textes sans Page Haut / Page Bas).
- Textes : nouvelles clés `page.help.take.nofly`, `page.help.drive.nofly`, `page.carry.take.nofly`, `page.drive.mount.nofly` ; it / de / es : `page.carry.take`, `page.drive.mount` et `page.drive.flip` décrivaient encore Y comme une inversion avant / arrière et ne parlaient pas du vol ; apostrophe droite partout dans les chaînes de la 1.15.36.
- `CHANGELOG.fr.md` : entrées 1.15.30 à 1.15.39 réécrites avec leurs accents ; 1.15.38 et 1.15.39 disent ce qui ne marchait pas (corrigé en 1.15.40) ; même correction dans `CHANGELOG.md`.
- Tests : `conduire_objet` (+ vol interdit : à pied, au volant, aide, message, puis créateur).

### 08/12/2026 : 1.15.40 - relecture des lots 1.15.25 à 1.15.39o

- Page (`src/template.html`) : le bouton Voix redevient noir / rouge et la musique baisse de nouveau quand l'orateur parle : la fenêtre DJ chaînait `viewer.onVoice` sans accesseur de lecture, ce qui effaçait le gestionnaire d'origine (accesseur `onVoice` ajouté dans `src/core.js`).
- DJ désigné sans clé (`src/core.js`, `src/template.html`) : projecteurs, radios, playlists et micros du public marchent sans clé pour le DJ désigné (`lightCmd`, `radioCutCmd`, `voiceMute` n'envoie pas de clé, `djStart` et les boutons ne demandent plus la clé au DJ) ; conditions DJ par `voiceInfo().djMe` (au lieu de `djId === me`) ; section DJ de Voix (bouton DJ compris) seulement pour le DJ ou un créateur, la clé saisie la fait apparaître aussitôt ; type de zone `pl` inexistant retiré.
- `presence_server.py` : muet du public sans orateur : il tient avec un DJ (la fin de l'orateur ne le rend plus s'il y a un DJ, la fin du DJ le rend s'il n'y a pas d'orateur) ; sans orateur ni DJ, réponse `nospeaker` (le muet était perdu sans rien dire) ; même règle pour la commande `mute` de la console ; cadence de `radiocut` séparée du titre radio (`radiocut_t` ; `radio_t` figurait deux fois dans `__slots__`) ; un visiteur qui passe spectateur lâche ses objets (`objdrop`), comme à la déconnexion.
- `src/core.js` : Y au volant : le gabarit (avant, arrière, côtés) tourne dans le bon sens (il tournait comme pour -90° ; visible sur un objet dont le centre n'est pas au milieu) ; l'objet conduit vole aussi avec `--no-fly` (touche Début comprise) ; objets tenus par les autres oubliés à la déconnexion du serveur ; une case, un bouton radio ou un curseur réglé à la souris rend le focus (les touches de la promenade ne restent plus bloquées), au clavier il le garde.
- Textes : accents des nouvelles chaînes françaises (projecteurs, radios, DJ) ; clés inutilisées `page.dj.err.key`, `.rate`, `.gone` retirées (5 langues) ; `page.vc.err.nospeaker` cite le DJ ; `page.dj.pl.none` ne cite plus le type `pl`.
- Tests : `v34`, `v35`, `presence_sync`, `presence_voice` (+ muet par le DJ désigné sans orateur), `audio_dj_page`, `live_url_page` (section DJ ouverte par la clé), `conduire_objet` (descente de 0,6 s : la caisse se posait avant la mesure du tangage).
- `docs/REFERENCE_OPTIONS.md` régénéré (le dépôt gardait `(default: %(default)s)` brut sur les options oui / non).

### 07/12/2026 : 1.15.33 - balayage des projecteurs synchronisé

- `presence_server.py` / page (`src/core.js`, `src/template.html`) : balayage (`sweep`, `speed`, `loop`) sur une horloge commune, même point visé pour tous les visiteurs.
- Les projecteurs d'une zone `light` balaient ensemble, sans dérive entre visiteurs.

### 07/12/2026 : 1.15.34 - présence des projecteurs, serveur et page

- `presence_server.py` : relais `light` (allumé / éteint, par projecteur) ; la page envoie `light` à la bascule, le reçoit et l'applique.
- Allumer ou éteindre un projecteur est partagé : un visiteur bascule, tous le voient.

### 07/12/2026 : 1.15.35 - DJ de Voix en http, bulle pour une clé fausse

- Page : la section DJ de Voix marche en http (sans voix) ; une clé DJ fausse affiche une bulle au lieu d'échouer en silence.
- Le DJ pilote projecteurs et radios sans voix.

### 07/12/2026 : 1.15.36 - radio du DJ sans flux

- Page : le DJ peut couper / remettre la radio (`radiocut`) sans flux ; le serveur relaie `radiocut` par zone `cast`.
- Couper / remettre la radio marche dans Voix et dans la fenêtre DJ.

### 07/12/2026 : 1.15.37 - le DJ coupe les micros, bascule des projecteurs

- Page : le DJ peut couper / rendre les micros du public (« Couper les micros du public ») et basculer chaque projecteur (allumé / éteint).
- Case de muet dans la section DJ de Voix et dans la fenêtre DJ, un bouton de bascule par projecteur.

### 07/12/2026 : 1.15.38 - le DJ coupe les micros sans orateur

- `presence_server.py` : le DJ désigné peut couper / rendre les micros du public sans être orateur et sans clé (`DJS[room] == pid`).
- *Ne marchait pas* : le serveur effaçait le muet aussitôt posé quand il n'y avait pas d'orateur ; corrigé en 1.15.40.

### 07/12/2026 : 1.15.39 - désignation du DJ, fenêtre DJ (a à o)

- `presence_server.py` : `DJS[room]` comme `SPEAKERS` ; `{t:'dj', key, to?:id}` désigne le DJ (soi-même sans `to`, le créateur par défaut), `{t:'dj', off:true}` arrête le DJ ; `welcome` envoie `dj` ; le serveur accepte du DJ playlists, projecteurs, radios et muet sans clé (la page, elle, demandait encore la clé : corrigé en 1.15.40) ; le DJ est effacé à son départ ou quand il passe spectateur.
- Page : fenêtre DJ à part, repliable (ouvrir DJ ferme Voix et inversement) ; section DJ de Voix gardée ; bouton DJ et partie DJ de Voix seulement pour le DJ ou un créateur (clé mémorisée, comme la Modération) ; la signature de la fenêtre DJ inclut `lightState` et `radioCutState`, pour que projecteurs et radios s'y redessinent ; `V.mute` vaut aussi quand le DJ a coupé (orateur ou DJ).
- Fenêtre DJ : « Moi DJ » / « Fin DJ », case « Couper les micros » (seulement pour le DJ), « Désigner DJ » par visiteur, projecteurs allumés / éteints, radios coupées / remises, playlists sans flux.

### 07/12/2026 : 1.15.32 - verrou des objets : objtake / objdrop, objet déjà pris

- `presence_server.py` : `OBJ_HOLD` par salon `{ref: pid}` ; `objtake` : si l'objet est libre, note le porteur et diffuse, sinon `objtakeerr` ; `objdrop` : seul le porteur libère ; `obj` ignoré si l'objet est tenu par un autre ; le promeneur muet et la déconnexion libèrent, un salon vide efface tout.
- Page (`src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`) : envoi de `objtake` à la prise, de `objdrop` à la pose ; refus local si l'objet est déjà tenu ; si un autre le prend, ou sur `objtakeerr`, pose forcée et message `page.carry.taken` : « Objet déjà pris par un autre visiteur ».

### 07/12/2026 : 1.15.31 - présence des objets, page : envoi et réception de obj

- `src/core.js` : `objSend` toutes les 90 ms si l'objet porté a bougé (plus de 0,004) ou au bout d'1 s ; envoi `{t:'obj', ref, p, q}` ; `objApply` retrouve le nœud par `ref`, défait la fusion si besoin, le pose dans le monde ou en local par son parent, ignore son propre objet.
- Réception de `obj` après `pos`, envoi dans `presenceTick`.

### 07/12/2026 : 1.15.30 - présence des objets, serveur : relais obj

- `presence_server.py` : relais `{t:'obj', ref, p, q}` comme `pos`, cadence de 0,04 s, `obj_t` propre, séparé de `pos` ; contrôle de `ref` (300 caractères au plus), de `p` (3 nombres) et de `q` (4 nombres) ; diffusion à tous sauf l'expéditeur.
- VM : `presence_server 1.15.32 (07/12/2026)`, empreinte `3597d898` (après 1.15.32).

### 07/12/2026 : 1.15.29 - avatar sans serveur, correctifs tests

- `src/template.html` : choix de la couleur et de la forme d'avatar dans Réglages dès que `C.walk` est vrai, même sans `C.presenceUrl` ; le lien personnel reste sous serveur.
- Tests : après l'atterrissage on attend que le nez revienne droit (retour en douceur) ; le message de montée cite `Y` pour tourner et `V` pour la vue.

### 07/12/2026 : 1.15.28 - tests vol U/J, Y 90°

- `tests/prendre_objet.py` : vol en `U` : `PageUp` fait monter l'objet porté (nez en haut), `PageDown` le fait descendre (nez en bas), jusqu'au sol il se pose, nez droit.
- `tests/conduire_objet.py` : vol en `J` : `PageUp` maintenu fait décoller et monter (nez en haut), `PageDown` fait descendre et se poser, nez droit ; `Y` : cap + 90° par appui, en douceur, sans tourner le camion ; deux appuis = 180°.

### 07/12/2026 : vol des objets (U, J), tangage dans l'axe de marche, Y par pas de 90°, aide H

- **1.15.25** : vol des objets en U et en J : Page Haut / Page Bas pour monter / descendre, Espace pour monter en vol, C pour descendre, tangage (nez haut en montée, nez bas en descente).
- **1.15.26** : tangage dans l'axe de marche (plus à 90°) ; Y au volant par pas de 90° progressifs (0,35 s), objet immobile, seul le cap tourne ; 2 appuis = 180°, 4 appuis = tour complet.
- **1.15.27** : aide H, groupe Objets (U, J) ; textes `page.carry.take`, `page.drive.mount`, `page.drive.flip` mis à jour (vol, Y 90°).
  (après la 1.15.0)

### 06/12/2026 : la fusion ne recopie plus les tableaux de sommets partagés (lot 1.15.24)

- **Corrigé** : avec « fusion des éléments » (`mergeStatic`), la page d'Arcadia Asylum restait blanche puis échouait au chargement (Klaatou, 06/12/2026). Cause : pour chaque pièce, la fusion recopiait le tableau de sommets entier de la pièce ; convoar met jusqu'à 4 275 pièces sur un même tableau (relevé par Klaatou sur `arcadiaasylumstuff.glb`), qui était donc recopié des milliers de fois. Le lot 1.15.23 a rendu le cas plus fréquent : les boîtes étant justes, les pièces d'un même tableau tombent dans beaucoup plus de groupes fusionnés.
- **Changé** : une pièce indexée ne recopie que les sommets qu'elle utilise (renumérotés) ; chaque attribut partagé n'est lu qu'une fois pour toute la fusion. Le clic sur un élément fusionné retrouve toujours la pièce d'origine (la table compte les triangles, inchangés).
- **Test** : `tests/conduire_objet.py` : dans la page avec fusion, le bloc qui contient le camion à sommets partagés ne contient que ses sommets utilisés (l'ancien code en met trois fois plus) ; `tests/fusion.py` passe.

### 06/12/2026 : objets dont les pièces partagent leurs sommets (lot 1.15.23)

- **Corrigé** : dans les GLB issus de convoar, toutes les pièces d'un objet lié peuvent partager un seul tableau de sommets, chacune n'en utilisant qu'une partie. Three.js donnait alors à chaque pièce la boîte du tableau entier, et la mesure de conduite lisait le tableau entier. Chez Klaatou (06/12/2026), un camion d'environ 16 m mesurait 65 × 54 m : caméra arrière bloquée à 30 m, vue avant 30 m devant et en hauteur, descente à 25 m, démarrage bloqué par tout ce qui était à 25 m de côté. La grille de collision n'était pas touchée (elle lit les triangles par leurs indices).
- **Changé** : au chargement (GLB unique et tuiles), la boîte et la sphère des pièces qui partagent leurs sommets sont recalculées sur leurs seuls sommets indexés. Cela corrige aussi la prise avec U (centre, objet « trop grand »), la taille affichée au clic, le seuil de taille de la fusion et le masquage hors champ, qui gardait affichées des pièces hors de l'écran. La mesure de conduite lit les sommets par les indices.
- **Ajouté** : en vue avant au volant, la molette recule (vers soi) ou avance la caméra le long de l'objet.
- **À savoir** : la fusion (`mergeStatic`) recopie encore le tableau entier de chaque pièce (mémoire et temps de fusion en trop, pas d'erreur d'affichage) : à traiter à part.
- **Test** : `tests/conduire_objet.py` : camion dont cabine et plateau partagent un tableau qui contient aussi des sommets inutilisés jusqu'à 48 m : boîtes justes, avatar au centre réel, caméra à 7 m, vue avant au nez et molette, descente à 1,8 m ; avec et sans `mergeStatic`.

### 06/12/2026 : conduite revue avec le gabarit réel de l'objet, Y et vue avant (lot 1.15.22)

- **Cause commune corrigée** : la conduite traitait tout objet comme un carré de sa plus grande dimension (un camion de 15 m = 7,5 m de « rayon » dans tous les sens). D'où, chez Klaatou le 06/12/2026 : caméra trop loin, descente à 8 m et du mauvais côté, démarrage bloqué dans une rue (les rayons de collision partaient à ±5 m sur les côtés, dans les façades). À la montée, le gabarit réel est maintenant mesuré sur les parties visibles de l'objet : longueur devant et derrière, largeur à gauche et à droite, hauteur.
- **Changé** : « l'avant » est l'axe long de l'objet, dans le sens le plus proche du regard (pour un objet presque carré : l'axe le plus proche du regard). Viser un camion de côté ne le fait plus rouler en crabe.
- **Ajouté** : **Y** au volant inverse l'avant et l'arrière (l'objet ne tourne pas). Lettre imprimée « y », QWERTZ compris.
- **Ajouté** : **V** (ou M) au volant alterne vue de derrière et vue avant : caméra au nez de l'objet, aux 3/4 de sa hauteur (au moins à hauteur des yeux) ; la souris regarde autour sans braquer, Fin recentre le regard.
- **Changé** : collision par 3 à 9 rayons répartis sur la vraie largeur, de portée égale à la longueur devant (derrière en marche arrière) ; caméra de derrière à 3,5 m de l'arrière de l'objet ; descente à gauche à la demi-largeur + 0,8 m (puis droite, arrière, avant si bloqué). Fin au volant remet la caméra à cette distance. La molette règle la distance sans l'enregistrer.
- **À savoir** : l'axe long se lit sur les axes du nœud de l'objet dans le GLB ; un prim invisible mais avec un matériau opaque compte encore dans le gabarit. Pas encore de ligne d'aide pour J et Y.
- **Test** : `tests/conduire_objet.py` : camion de 8 × 2 m visé de côté (avant = longueur), caméra à 7,5 m, Y, vue avant (position, souris sans braquer, Fin), rue bordée de bornes à 1,7 m de ses flancs (départ immédiat), descente à gauche à 1,8 m ; avec et sans `mergeStatic`.

### 06/12/2026 : conduite, caméra libre à la souris et visée tolérante (lot 1.15.21)

- **Corrigé** : au volant la caméra était recalée de force derrière l'objet : la souris ne servait plus à rien. Elle garde maintenant son décalage par rapport au cap : derrière au départ, la souris (ou la touche Fin) le change, et il est conservé quand l'objet tourne.
- **Corrigé** : caméra de conduite 20° au-dessus de l'avatar (la 1.15.20 la mettait en dessous), à 3 m au moins.
- **Ajouté** : visée tolérante pour J et U : si le centre de l'écran ne tombe sur rien, ou sur un objet trop grand (sol, mur derrière), on cherche dans un petit cône autour du centre. Franchement à côté : toujours « Rien à prendre ».
- **Test** : `tests/conduire_objet.py` : orbite à la souris au volant et décalage conservé en tournant, visée à côté de 0,2 rad qui prend quand même la caisse, visée à 0,6 rad qui ne prend rien.

### 06/12/2026 : conduite, cap et caméra corrigés (lot 1.15.20)

- **Corrigé** : au volant, « l'avant » est maintenant celui des quatre axes de l'objet le plus proche du regard (de la caméra si tu étais à la troisième personne), et l'avatar se tourne dessus. Avant, c'était le regard lui-même : viser l'objet en biais le faisait partir de travers (retour de Klaatou du 06/12/2026).
- **Corrigé** : la caméra de conduite est basse et proche (2 m + 1,6 fois le demi-gabarit, 3 m au moins, 30 m au plus) avec l'inclinaison de la touche Fin ; avant, elle reprenait l'inclinaison du regard et une distance trop grande, donc très au-dessus. À la descente en vue subjective, le regard retrouve son inclinaison d'avant.
- **À savoir** : les axes sont ceux du nœud de l'objet dans le GLB : un objet dont la racine est tournée de façon inhabituelle peut avoir un avant inattendu ; la molette de la souris règle la distance de la caméra au volant. Descente : à vérifier de nouveau, le côté choisi dépend du cap.
- **Test** : `tests/conduire_objet.py` : visée en biais (cap à 0 rad, caméra derrière), distance 3 m et inclinaison 0,12, trajectoire droite.

### 06/12/2026 : conduire un objet avec J (lot 1.15.19)

- **Ajouté** : touche **J** : monter sur l'objet visé (à 6 m au plus, comme U) ou sur celui qu'on porte déjà ; J (ou U) pour descendre. Au volant l'avatar est caché et la caméra passe à la troisième personne, derrière l'objet. Flèches (ou W A S D) : accélérer, freiner puis reculer, braquer (le braquage agit en proportion de la vitesse) ; Maj : deux fois plus vite. Vitesses provisoires : 9 m/s en avant, 3 m/s en arrière, à régler à l'usage.
- **Comportement** : « avant » = là où l'avatar regardait au moment de monter. L'objet suit la hauteur du sol sans s'incliner. Il ne traverse pas les murs : il glisse le long, un ressaut de plus de 0,6 m ou le bord de la région l'arrête. Descendre pose l'avatar à côté et l'objet devient solide à sa nouvelle place (fusion refaite). Saut, vol et vues subjective ou libre sont inactifs au volant ; la molette ne tourne plus l'objet ; quitter la promenade fait descendre.
- **À savoir** : local et temporaire comme U : les autres visiteurs voient l'avatar glisser mais pas l'objet bouger (la présence des objets fera un lot à part, avec le serveur). Indisponible en mode tuiles. Pas d'aide à l'écran pour J pour l'instant.
- **Ajouté** : `tests/conduire_objet.py` (région synthétique, avec et sans `mergeStatic`) : montée, vue, vitesses avant et arrière, arrêt, braquage, caméra derrière, mur, descente à côté, solidité à la nouvelle place, J avec objet porté, U au volant, sortie de promenade.

### 06/12/2026 : l'objet pris ne saute plus, molette inversée (lot 1.15.18)

- **Corrigé** : à la prise (U), l'objet sautait pile devant l'avatar à 2,5 m (plus pour un grand objet), quelle que soit sa place réelle : il paraissait déplacé plus loin. Il garde maintenant sa place par rapport à l'avatar (distance et direction mesurées à la prise, dans le repère de son regard) : il ne bouge pas à la prise, et suit l'avatar en tournant avec lui. Le sol est sondé de la même façon à la prise et à chaque image : pas de saut vertical non plus.
- **Changé** : sens de la molette inversé (demande de Klaatou du 06/12/2026) : molette vers soi = l'objet tourne à gauche, molette vers l'avant = à droite.
- **Test** : `tests/prendre_objet.py` vérifie que la caisse ne bouge pas à la prise, qu'elle garde sa place relative en suivant l'avatar, que le centre du poteau reste en place pendant la rotation, et le nouveau sens de la molette ; avec et sans `mergeStatic`.
- **À savoir** : quand l'avatar tourne, l'objet tourne autour de lui mais garde son orientation propre (seule la molette la change). Non essayé : Windows, Edge, mode tuiles, un grand objet sur une vraie région.

### 06/12/2026 : rotation de l'objet porté à la molette (lot 1.15.17)

- **Ajouté** : quand un objet est en main (touche **U**), la molette de la souris le tourne autour de la verticale, de 15° par cran (le défilement se cumule : un pas tous les 100 px, donc un pavé tactile ne l'emballe pas ; molette vers soi = tourne à droite). Le zoom de la molette est suspendu tant que l'objet est en main. L'objet pivote autour de son centre (le décalage entre son origine et son centre tourne avec lui) et reste devant l'avatar ; l'orientation reste après la dépose (la grille de collision est refaite à ce moment-là, avec l'objet orienté ; pas de test dédié à la collision d'un objet tourné). Pas de touche de clavier : L (arrivée suivante) et K (pavé de flèches) sont déjà pris, choix de Klaatou du 06/12/2026. Le message « Objet pris » le dit, dans les cinq langues.
- **Ajouté** : `tests/prendre_objet.py` : un poteau dont l'origine est à 1 m de son centre ; crans de molette dans les deux sens, 45° puis retour à 0, centre qui reste à 2,5 m devant l'avatar, petit défilement qui ne tourne pas, cumul à 120 px, orientation gardée après la pose, molette sans effet quand rien n'est porté, reprise depuis l'orientation actuelle ; avec et sans `mergeStatic`.
- **À savoir** : sans molette (écran tactile), pas de rotation pour l'instant. Non essayé : trackpad réel, Windows, Edge, mode tuiles.

### 06/12/2026 : touche U, prendre et déplacer un objet de la région (lot 1.15.16)

- **Ajouté** : en promenade, **U** prend l'objet visé au centre de l'écran (à 6 m au plus de l'avatar). L'objet est le groupe lié d'OpenSim, c'est-à-dire le nœud placé directement sous la racine du GLB (un immeuble compris). Il suit l'avatar, 2,5 m devant lui (davantage pour un grand objet), posé sur le sol ; **U** le lâche. Un objet de plus de 100 m est refusé (message), quitter la promenade lâche l'objet. Messages `page.carry.*` dans les cinq langues (it, de, es non relues).
- **Comportement** : local et temporaire (rien n'est enregistré, le rechargement remet l'objet à sa place, les autres visiteurs ne voient rien) ; la grille de collision est refaite à la prise (sans l'objet) et à la dépose (avec lui à sa nouvelle place) ; la fusion des éléments (`mergeStatic`) est défaite pendant le port, puis refaite ; mode GLB unique seulement (en tuiles, U répond « pas disponible ») ; pas de rotation dans ce lot.
- **Ajouté** : `tests/prendre_objet.py` (région synthétique, page exportée avec et sans `mergeStatic` : prise, port à 2,5 m, pied au niveau du sol, dépose, collision à la nouvelle place et plus à l'ancienne, objet trop loin, objet trop grand, sortie de promenade, aucune erreur JavaScript).
- **À savoir** : le temps de reconstruction de la grille sur une grande région n'est pas mesuré (estimation : une à deux reconstructions par prise et par dépose). Non essayé : mode tuiles, Windows, Edge, une vraie région d'OAR.

### 06/12/2026 : prims sculptées dessinées à l'envers (lot 1.15.15)

- **Corrigé** : convoar écrit la coordonnée de texture `v` des prims sculptées (sculpts de type 1 à 4 : sphère, tore, plan, cylindre) à l'envers, donc les arbres, palmes, herbes et fleurs construits en sculpts sortaient avec leur cime ou leurs feuilles à l'envers dans le GLB (mesuré : rendu dans un three.js nu, sans le code de la page, le GLB est déjà à l'envers ; les prims ordinaires et les meshes sont corrects). `oar2glb.py` retourne maintenant `v` (`1 - v`) de ces prims après la conversion (`flip_sculpt_v`) : chaque mesh sculpté reçoit ses propres sommets (le tampon de sommets de convoar est partagé par tous les meshes et n'est pas modifié), les prims ordinaires et les meshes ne sont pas touchés, un mesh partagé avec une prim non sculptée est laissé tel quel (message), et le GLB reçoit `asset.extras.sculptV` (nombre de meshes retournés) pour qu'un GLB déjà traité ne soit jamais retourné deux fois. Les fichiers `.bin` sont lus par projection en mémoire, jamais chargés en entier.
- **Mesuré ici** (vraie conversion avec convoar sous Mono, puis GLB rendu dans un three.js nu) : un arbre mort construit sur un cylindre sculpté (16 meshes sculptés retournés dans cette région) et les palmiers d'une région de plage (plans sculptés, 103 meshes sculptés retournés) : avant, à l'envers ; après, à l'endroit. Le GLB grossit des sommets dupliqués des meshes sculptés (+3,5 Mo sur une région de palmiers de 12,9 Mo, mesuré) ; les anciens sommets partagés restent dans le fichier.
- **Ajouté** : `tests/sculpt_v.py` (glTF et OAR synthétiques, sans convoar : reconnaissance des sculpts, `v` retourné et rien d'autre de changé, prim ordinaire intacte, mesh partagé refusé, pas de second retournement, mesh illisible laissé tel quel).
- **À savoir** : les GLB déjà convertis sont à reconvertir (la correction se fait à la conversion), et les sites ou tuiles qui en viennent aussi. Les sculpts de type 1 et 2 sont retournés comme les autres, mais aucun n'a été vu rendu. Non essayé : Windows, et la page elle-même sur une région reconvertie.

### 06/12/2026 : documents des projecteurs (lot 1.15.14)

- **Fait** : `MANUEL.md` § 5.25 (projecteur : clés, `--ambient`, quatre au plus, balayage, corps, rendu léger, pose et fiche du viewer, éditeur, limites, essais) et § 7.45 (case « Projecteurs ») ; `REFERENCE_JSON.md` § 11.3 (`ambient`) et § 11.4 (`light`, `color`, `intensity`, `range`, `angle`, `aim`, `sweep`, `speed`, `loop`, exemples) ; `INDEX.md` ; exemples `docs/samples/` (deux projecteurs dans `region.zones.sample.json`, `ambient` dans `region.config.sample.json`) et leur `README`. Français et anglais.
- **Corrigé** : `tests/samples.py` échouait depuis la 1.15.8 (deux contrôles : l'exemple de configuration n'avait pas `ambient`, l'exemple de zones n'avait pas de zone de chaque sorte, dont `light`) ; il passe, avec 19 zones dans l'exemple (18 en profil public). Il n'avait pas été lancé avec les lots 1.15.8 à 1.15.13.
- **Reste à faire** : traductions de la fiche du viewer en allemand, espagnol et italien (les clés retombent sur l'anglais) ; aide de `--zone-cone` : à revoir seulement si les repères changent ; `PROCEDURES_SIMPLES.md` (pas de procédure pas à pas pour les projecteurs).

### 06/12/2026 : balayage des projecteurs (lot 1.15.13)

- **Demande** (Klaatou) : un projecteur dont la source reste fixe et dont le point visé se déplace, coordonnées en `[x,y,z]`.
- **Fait** (fichier de zones, `src/gen_tpl.py` et `src/core.js`, miroir) : trois clés pour une zone `light` : **`sweep`** (2 à 64 points `[x, y, z]`, au-delà de 64 ou points invalides : ignorés ; moins de 2 points valides : pas de balayage), **`speed`** (m/s, 0,05 à 50, défaut 2) et **`loop`** (`"pingpong"`, aller-retour, par défaut ; ou `"cycle"` : retour du dernier point au premier). Valeurs par défaut jamais écrites. Avec un balayage, `aim` n'est plus utilisé (il resterait lu si on retire le balayage).
- **Fait** (`src/core.js`) : le point visé est calculé à partir de l'horloge `Date.now()` : tous les visiteurs voient le même balayage au même instant (à l'écart près de leurs horloges). Mise à jour 30 fois par seconde au plus, et seulement pour les projecteurs allumés (les quatre plus proches) et les corps visibles à moins de `zoneInfoDist` : une région dont les balayages sont loin ou éteints ne force pas l'affichage en continu. Le corps du projecteur suit le point visé. API `viewer.lightAim(id, t)` pour les essais.
- **Fait** (`src/viewer_tpl.html`) : fiche du projecteur : zone de texte « Balayage » (un point `[x, y, z]` par ligne), bouton « Ajouter le dernier point touché » (si le projecteur n'a pas encore de balayage, son point visé actuel devient le premier point), « Effacer le balayage », vitesse, fin du trajet. L'éditeur ne bouge pas : il montre le trajet (ligne jaune, refermée en boucle, losange à chaque point) et le faisceau vers le premier point.
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (miroir Python / JavaScript du balayage : bornes, 64 points, points invalides ; calcul du point à des instants donnés en aller-retour et en boucle ; point visé et corps qui bougent dans la page ; fiche du viewer). **Non essayé ici** : Edge, Windows, l'effet sur un petit portable (coût en images par seconde).
- **Reste à faire** : documents (`REFERENCE_JSON.md`, manuel, traductions de la fiche en allemand, espagnol et italien, aide de `--zone-cone` avec les documents).

### 06/12/2026 : corps des projecteurs, version simplifiée avec case dans Réglages (lot 1.15.12)

- **Demande** (Klaatou) : le corps du projecteur n'a pas à reprendre la couleur de la lumière (un cylindre gris ou noir suffit), et la bascule ne doit pas être la touche T des cônes de portail : une case à cocher dans Réglages.
- **Fait** (`src/core.js`) : le corps est un cylindre **gris foncé** avec un contour clair (visible sur fond sombre comme sur fond clair) ; sa taille suit toujours l'intensité (rayon 0,08 m × racine de l'intensité, au moins 0,04 m). La touche T ne le concerne plus : elle ne commande que les cônes de portail, comme avant.
- **Fait** (`src/template.html`) : case **« Corps des projecteurs »** dans Réglages, mémorisée comme les autres choix du visiteur (cochée par défaut). Elle n'apparaît que si la région a des zones `light` (vérifié à l'ouverture de Réglages). Dans l'éditeur, le corps est toujours affiché.
- **Textes** : les messages de la touche T, l'aide des touches et la ligne du viewer reviennent à leur texte d'avant le lot 1.15.11, dans les cinq langues ; nouvelle ligne `page.opt.spotbody` dans les cinq langues.
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (couleur grise, case présente seulement avec des projecteurs, décocher masque les corps, choix retenu après rechargement, T sans effet sur eux). **Non essayé ici** : Edge, Windows, l'aspect sur votre écran.

### 06/12/2026 : corps visible des projecteurs (lot 1.15.11)

- **Demande** (Klaatou) : voir où est un projecteur, avec une bascule comme celle des cônes de zones.
- **Fait** (`src/core.js`) : chaque projecteur a un **corps** : un petit cylindre à l'origine de la lumière, face avant (la plus large) tournée vers le point visé, de la couleur de la lumière, avec un contour sombre (lisible sans dépendre de la couleur). Sa taille suit l'intensité : la surface de la face avant est proportionnelle à l'intensité (rayon 0,08 m × racine de l'intensité, au moins 0,04 m : 0,08 m à l'intensité 1, 0,14 m à 3, 0,36 m à 20).
- **Bascule** : le corps suit les repères de portail : la touche **T** les affiche ou les masque ensemble (choix mémorisé, défaut `--zone-cone` / `--no-zone-cone`) ; dans l'éditeur de zones, il est toujours affiché. Pas de réglage en plus. Textes mis à jour dans les cinq langues (message de la touche T, aide des touches, ligne du viewer) ; l'aide longue de `--zone-cone` et la documentation le seront avec les documents.
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (un corps par projecteur, rayon selon l'intensité, couleur, orientation vers le point visé, T masque et réaffiche, toujours affiché dans l'éditeur). **Non essayé ici** : Edge, Windows, l'aspect sur votre écran ; le corps garde une taille réelle (pas de grossissement avec la distance, contrairement aux cônes de portail).

### 06/12/2026 : pose et réglage des projecteurs dans le viewer (lot 1.15.10)

- **Fait** (`src/viewer_tpl.html`) : le type **« Projecteur »** rejoint la liste des zones à poser. Touche **P** en promenade : le projecteur se place 4 m au-dessus de vous et vise le sol 3 m devant vous. Clic dans la scène (bouton d'ajout de zone) : 4 m au-dessus du point touché, qui devient le point visé. Valeur de départ : intensité 3 (les autres réglages gardent leur défaut, donc rien d'écrit dans le fichier).
- **Fait** : fiche du projecteur dans la liste des zones : couleur, intensité, portée, demi-angle, point visé (x, y, z) et bouton « Viser le dernier point touché » ; les bornes sont rappelées à la saisie (comme dans le fichier). Pas de champ de cap (sans objet pour un projecteur).
- **Fait** (`src/core.js`) : dans l'éditeur, le faisceau se voit : cône filaire jaune **de la longueur de la portée**, ligne et losange jaunes au point visé. Un point visé plus loin que la portée se voit tout de suite : le losange sort du cône, donc rien n'est éclairé là (c'était la question « pourquoi viser ce que la portée n'atteint pas »).
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (type dans la liste, pose par P, pose par clic, champs de la fiche, bornes rappelées, export identique au fichier de zones). **Non essayé ici** : Edge, Windows, l'aspect du cône sur votre écran.
- **Reste à faire** : mouvement des projecteurs (lot suivant) ; documents (`REFERENCE_JSON.md`, manuel, traductions).

### 06/12/2026 : case « Projecteurs » du cartouche Qualité (lot 1.15.9)

- **Constat** (Klaatou) : les projecteurs de la zone `light` n'apparaissaient pas ; cause : « Rendu léger » était actif, et il les coupait (lot 1.15.8). Edge est laissé en rendu logiciel volontairement : la page se met souvent en rendu léger.
- **Fait** (`src/template.html`) : nouveau réglage `spots` dans l'état du rendu léger (`LIGHT.st`), retenu par région dans le navigateur avec les autres. Défaut : allumé hors rendu léger, **éteint en rendu léger** (comme avant) ; la case **« Projecteurs »** du cartouche Qualité permet de les allumer ou de les éteindre dans les deux cas. Cocher ou décocher « Rendu léger » (ou le bouton de préréglage) remet la case à la valeur par défaut du mode choisi. La case n'existe que si la région a au moins une zone `light` (`viewer.lightCount()`, `src/core.js`) : une région sans projecteur voit le même cartouche qu'avant.
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (case présente seulement avec des projecteurs, décochée et projecteurs à 0 en rendu léger, cochée : allumés, décochée : éteints, valeur retenue après rechargement, bascule du rendu léger). **Non essayé ici** : Edge sans accélération graphique, Windows, coût en images par seconde sur un petit portable.
- **Reste à mettre à jour** : documents (`REFERENCE_JSON.md`, manuel, traductions) ; pose des projecteurs dans le viewer ; mouvement des projecteurs.

### 05/12/2026 : zone `light` (projecteur) et réglage `ambient` (lot 1.15.8)

- **Demande de Klaatou** : poser des projecteurs dans une région (étape 1 : projecteurs fixes ; le déplacement des projecteurs et les véhicules viennent ensuite).
- **Zone `light`** (format du fichier : `"light": true`, position `x`, `y`, `z` ou `pos`) : `color` (`#rrggbb`, défaut `#ffffff`), `intensity` (0,05 à 20, défaut 1), `range` (portée en mètres, 1 à 200, défaut 20), `angle` (demi-angle du cône en **degrés**, 5 à 89, défaut 35), `aim` (point visé `[x, y, z]`, défaut : droit vers le bas). Une valeur par défaut n'est jamais écrite. Un projecteur ne porte aucune action (message « combinaison impossible ») et n'a ni `radius`, ni `cone`, ni `showName`. Miroir Python (`zone_in`, `zone_out`, `clean_zones`) et JavaScript (`zoneIn`, `zoneOut`, `cleanZone`) ; clés internes `lcol`, `lint`, `lrng`, `lang`, `laim`.
- **Rendu** (`src/core.js`, `lightsBuild`, `lightTick`) : un jeu **fixe** de projecteurs (`THREE.SpotLight`), autant que de zones `light` avec **4 au plus** ; three.js recompile toutes les matières quand le nombre de lumières change, donc ce nombre ne varie plus après le chargement des zones. Toutes les 250 ms, les projecteurs sont réaffectés aux zones les plus proches du visiteur ; les autres restent à intensité 0. Coupés par **Rendu léger** (clé interne `spots`). Intensité physique : `intensity` x 60 candelas, décroissance au carré de la distance.
- **`ambient`** (0 à 1, défaut 1 : région inchangée) : multiplie l'éclairage de base (ambiante, deux soleils, hémisphérique). Option `--ambient`, clé `ambient` de `NOM.config.json`, ligne du viewer (reportée aux sept endroits), constante `AMBIENT` du script exporté. Une région plus sombre fait ressortir les projecteurs.
- **Viewer** : le type `light` est lu, relu et réécrit sans perte (nom du type dans la liste des zones) ; **la pose et l'édition d'un projecteur dans le viewer sont le lot 1.15.9** (pas encore).
- **Essayé ici** (Chromium, rendu logiciel) : `tests/zone_light.py` (miroir Python / JavaScript, valeurs par défaut, aller-retour, pixels avec et sans projecteur, `ambient`, nombre fixe de projecteurs, affectation aux plus proches). **Non essayé ici** : Edge sans accélération graphique, Windows, carte graphique réelle, coût en images par seconde sur un petit portable.
- **Reste à mettre à jour** : documents (`REFERENCE_JSON.md`, manuel, traductions) : lot 1.15.10 ; mouvement des projecteurs : lot suivant.

### 05/12/2026 : `chat_heures` et `mod_page` / `mod_rate` : attentes (lot 1.15.7)

- **Constat** (CI job 102) : `chat_heures` (poignée sans effet, rien de mémorisé) et `mod_page` (« avec #mod : le bouton apparaît ») en rouge ; les 168 autres tests verts.
- **`chat_heures`** : l'attente du calque `#fade` du lot 1.15.2 n'était pas dans `main` : `tests/chat_heures.py` n'avait pas été ajouté au commit (seule la documentation y était) ; il est ajouté avec ce lot. Le calque noir `#fade` (`src/template.html:175-176`) reçoit la souris tant qu'il est actif : relevé ici, `elementFromPoint` sur la poignée renvoie `fade` à l'échec.
- **`mod_page`, `mod_rate`** : `modBtn` est calculé une fois 1,5 s après le démarrage puis toutes les 5 s (`src/template.html:2886-2890`) ; les tests ne laissaient que 2,2 s après « online ». Cinq vérifications « le bouton apparaît » attendent maintenant jusqu'à 12 s ; les vérifications « pas de bouton » gardent leur délai. Le bouton peut donc apparaître jusqu'à 5 s après la connexion : comportement de la page non modifié.
- **Essayé ici** : `chat_heures` 1 échec sur 6 avant, 14 réussites sur 14 après ; `mod_page` passe ; l'échec de `mod_page` n'a pas été reproduit, le diagnostic vient du code.
- **Fichiers** : `tests/mod_page.py`, `tests/mod_rate.py`, `VERSION`, documents. Aucun code de la page ni `dist\` modifié.

### 05/12/2026 : `fusion` : cause trouvée, le cercle d'atterrissage (lot 1.15.6)

- **Constat** (CI jobs 99 et 101, ma machine, celle de Klaatou) : « défaire la fusion à chaud » compte 39 appels de dessin au lieu de 43. Le relevé du lot 1.15.5, pris sur un échec réel de Klaatou, nomme les 4 appels manquants : `Mesh [MeshBasicMaterial] geo=RingGeometry par=Group`, sans zone, projetés au centre de l'image.
- **Cause** (`src/core.js`) : ce sont les deux anneaux du cercle d'atterrissage de la vue globale (`landing`, 3807-3813), tracés chacun en deux passes (matière transparente à double face), soit 4 appels. `landing.visible` n'est mis à jour que par `landingTick`, appelé à chaque image de la page (3834-3836 et 3893) : il vaut `!walking`. Le test finit sa marche par `walkStop()` puis mesure aussitôt, par un rendu manuel ; si aucune image de la page ne passe entre les deux (machine lente, rendu logiciel chargé), le cercle est encore masqué. Le comportement de la page est juste : le cercle paraît à l'image suivante. C'était une course dans le test, pas un défaut de la défusion.
- **Preuve** (ici, deux exécutions identiques) : après une marche, `walkStop()` et le rendu dans le même bloc JavaScript donnent 16 appels ; deux images plus tard, 20 (page fusionnée), soit exactement 4 de plus.
- **Correctif** (test seulement) : le test attend deux images de la page après avoir défait la fusion et placé la caméra, avant de compter.
- **Essayé ici** : l'expérience ci-dessus, `fusion` six fois de suite sans échec, `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne change. Non essayé : Windows, Edge.
- **Classe du défaut** : `fusion` est le seul test qui compte les appels de dessin ; les autres mesures juste après un changement de vue n'ont pas été relues.
- **Fichiers** : `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 05/12/2026 : diagnostic de `fusion`, troisième étape (lot 1.15.5)

- **Constat** (CI, job 101, commit du lot 1.15.3) : `fusion` échoue encore (43 appels au départ, 39 juste après avoir défait la fusion), mais le relevé du lot 1.15.3 est utile : les objets qui manquent sont exactement 4 `Mesh [MeshBasicMaterial]` sans nom, et aucun ne s'ajoute. Ce sont des objets créés par la page, pas des éléments du modèle fusionné. Un échec reproduit ici avec une première version de ce relevé montre que ce **ne sont pas** des repères de zone (`marker` et zone vides) : les 4 se projettent exactement au centre de l'image, en profondeur 1 (`ndc` 0 ; 0 ; 1), avec `frustumCulled` actif. Ce relevé reste à confirmer ; ce lot ajoute le type de géométrie et le parent pour les nommer.
- **Changement** (test seulement) : chaque appel relevé porte maintenant le type de repère (`userData.marker`), l'identifiant de la zone parente, la position à l'écran (coordonnées normalisées), le drapeau `frustumCulled`, le type de géométrie et le parent ; le test imprime aussi le champ de vision, le ratio, la fenêtre et le canvas de la caméra, au départ et après. Le prochain échec nommera les 4 objets. Ce lot ne corrige rien.
- **Essayé ici** : `fusion` passe (deux exécutions), la liste compte autant d'éléments que d'appels ; `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne change. Non essayé : Windows, Edge.
- **Fichiers** : `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 05/12/2026 : `v33` : les cinq visiteurs de la complétion ne doivent pas devenir muets (lot 1.15.4)

- **Constat** (CI, job 100, commit du lot 1.15.1) : `v33` échoue à « @Bo : liste de 3 pseudos (Bob, Bobby, Boris) » : la liste ne contient que Bob, et `getPresence().peers` ne donne que `['Bob']`. Ce test avait passé aux jobs 98 et 99 ; rien de ce lot n'y touche.
- **Cause** (`src/presence_server.py`, `idle_walker`, réglage `--idle-walk`, 3 minutes par défaut) : un promeneur sans position depuis 3 minutes devient muet et le serveur diffuse `leave` ; `walk0` démarre à la connexion. Le test connecte Bobby, Boris, Carl, Cora et Dan par un simple `hello` (aucune position) puis fait 3 minutes d'autres vérifications avant la complétion : sur une machine lente, les cinq sont retirés de la liste de Alice, et il ne reste que Bob, une vraie page qui envoie sa position. Reproduit ici à l'identique avec `--idle-walk 0.1` (même message, `['Bob']`) ; le test entier dure 3 min 46 s ici.
- **Correctif** (test seulement) : le serveur de cette section est lancé avec `--idle-walk 0`. Aucune autre vérification de `v33` ne dépend de la mise en sourdine (elle a ses propres tests, `promeneur_muet`). Ici `v33` passe en entier (4 min 19 s).
- **Essayé ici** : `v33` complet avec le correctif, et l'échec reproduit sans lui ; `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne change. Non essayé : Windows, Edge.
- **Reste à faire** : d'autres tests connectent des clients qui n'envoient que `hello` (une trentaine de fichiers) ; seuls ceux qui durent plus de 3 minutes sont exposés ; je ne les ai pas relus un par un.
- **Fichiers** : `tests/v33.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 05/12/2026 : diagnostic de `fusion`, suite (lot 1.15.3)

- **Constat** : lancé chez Klaatou après le lot 1.15.2, `fusion` échoue (« on retrouve 43 appels » : 39) et les deux listes de différences sont vides : les mêmes objets sont dessinés avant et après avoir défait la fusion. Le relevé par `onBeforeRender` ne voyait que 41 des 43 appels, et deux mesures prises à deux rendus différents ne suffisent pas.
- **Changement** (test seulement) : le test relève chaque vrai appel de dessin en enveloppant `renderBufferDirect` du moteur pendant un rendu (nom de l'objet, type de matière, groupe), **dans le même rendu que le compteur d'appels**. En cas d'échec il imprime les appels et la liste au départ et après, puis les appels du départ qui manquent ou qui s'ajoutent. Aucune cause n'est encore connue : ce lot ne corrige rien.
- **Essayé ici** : `fusion` (passe), la liste compte autant d'éléments que d'appels, et un essai où un objet est caché à la main imprime bien son nom ; `dist_a_jour`, `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne change. Non essayé : Windows, Edge.
- **Fichiers** : `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 05/12/2026 : `chat_heures` (calque `#fade`) et diagnostic de `fusion` (lot 1.15.2)

- **Constat** (CI, job 99, 170 tests) : deux tests rouges de plus que le job 98, `chat_heures` et `fusion`, sans changement de code entre les deux jobs.
- **`chat_heures`** : le calque noir `#fade` (`src/template.html`, plein écran, `pointer-events: auto` tant qu'il porte la classe `on`) couvre la page un instant au chargement. Le test saisissait la poignée du chat à la souris juste après un rechargement : le clic tombait sur `#fade` et la taille n'était ni changée ni retenue. Reproduit ici 2 fois sur 4, avec `document.elementFromPoint` qui répondait `fade`. Le test attend maintenant que `#fade` n'ait plus la classe `on` avant de saisir la poignée ; la page ne change pas.
- **`fusion`** : « défaire la fusion à chaud » a compté 39 appels de dessin au lieu de 43, une seule fois sur deux jobs ; le test passe ici 11 fois sur 11, même à six exécutions en parallèle. **Cause non trouvée, aucun correctif.** Le test relève maintenant la liste des objets réellement dessinés (nom et nombre de sommets, par `onBeforeRender`) au départ et après avoir défait la fusion (la liste compte 41 objets pour 43 appels : deux appels échappent à `onBeforeRender`, non identifiés), et, en cas d'échec, imprime ceux qui manquent ou qui s'ajoutent : le prochain échec dira lesquels.
- **Essayé ici** : `chat_heures` (8 passages sur 8 ; l'ancien test échouait 2 fois sur 4), `fusion`, `zone_cast`, `dist_a_jour`, `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne change. Non essayé : Windows, Edge.
- **Reste à faire** : les autres tests qui cliquent à la souris, aux coordonnées, juste après un chargement peuvent avoir le même défaut ; je ne les ai pas relus un par un.
- **Fichiers** : `tests/chat_heures.py`, `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 05/12/2026 : `voix_proches` remis au vert (lot 1.15.1)

- **Constat** (CI, jobs 98 et 99, 170 tests) : `voix_proches` rouge ; le journal dit `Ben — voice unknown (your voice is off)` alors que le test attendait « voix inactive ».
- **Cause** : mon lot 1.14.32 a voulu dire « voix inconnue » quand la voix de Klaatou est coupée (`src/template.html`, fenêtre Voix : `page.vc.st.idle` seulement si sa voix est ouverte, `page.vc.st.unknown` sinon) ; je n'avais pas relancé ce test. Le code de la page est juste, le test était périmé.
- **Correctif** (test seulement) : la fenêtre doit dire « voix inconnue » quand la voix du visiteur local est coupée ; un contrôle nouveau vérifie « voix inactive » quand elle est ouverte et que l'autre visiteur n'a pas de lien de voix (texte `page.vc.st.idle`, qu'aucun test ne vérifiait plus).
- **Essayé ici** : `voix_proches` et `voix_page` verts, `verif_trad` à 0 erreur ; patch lancé deux fois (la seconde refuse sans rien changer), Python 3.11. Aucun code de la page ni `dist\` ne changent. Non essayé : Windows, Edge, vraie voix.
- **Fichiers** : `tests/voix_proches.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

## 1.15.0 (05/12/2026)

### 05/12/2026 : publication 1.15.0 : formes d'avatar, playlist commune et DJ en direct, cartouche « Qualité », heures du chat, voix affinée

- **Publication** : la 1.15.0 (05/12/2026), décidée par Klaatou, réunit les lots 1.14.1 à 1.14.38 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.14.0. Ce lot ne change que `VERSION` et les documents (titre du manuel, vue d'ensemble, historiques, ce journal) ; `dist\` et `VERSIONS.json` ne changent pas.

- **Numéros par fichier fabriqué** : `diag_carte.py`, `extraire_batiments.py`, `iar2oar.py`, `oars2site.py`, `web3d_gui.py` 1.14.3 ; `glb2tiles.py`, `oar2glb.py` 1.14.8 ; `presence_server.py` 1.14.34 ; `carte.html`, `glb-viewer.html`, `glb2html.py`, `index.html` 1.14.36. **`presence_server.py` change** (1.13.67 à 1.14.34) : les hébergeurs doivent le remplacer pour avoir la playlist commune, les clés par salon et la forme d'avatar vue par les autres.

- **Essayé par Klaatou** : le choix de la forme d'avatar au fil des lots 1.14.34 à 1.14.36 (ses retours ont changé le dessin et la présentation), la page copiée sur la démo et le serveur de présence mis à jour sur sa machine virtuelle (04/12/2026). **Non essayé ici** (bac à sable Linux, rendu logiciel de Chromium) : Windows, Edge, Firefox, Safari, un vrai écran tactile, la voix avec de vrais micros, le rendu sans carte graphique, le gain de la fusion des éléments sur une vraie carte graphique.

- **Dette de documentation connue** : aucune de bloquante ; l'aide (H) n'a pas de ligne pour les nouveautés de la voix et du cartouche (aucune de ses lignes n'est fausse) ; `REPRISE.md` est en retard sur `main`. Les traductions italien, allemand et espagnol sont de Claude, non relues par des locuteurs natifs.

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip`, `region-simple.zip` et `salle-concert.zip`, refaits par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.15.0), anglais puis français :
  
  > **Web_3d 1.15.0: choose your avatar's shape, shared playlist with a live DJ, a "Quality" box and chat times**
  > 
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.14.34) to get the shared playlist, one room key per room and the avatar shapes seen by the others.
  > 
  > ### What's new
  > 
  > **1. Avatar shapes**
  > 
  > - In Settings, each visitor picks a **male or female** variant and one of four shapes shown as thumbnails: the pin (default, as before), a humanoid, a robot and a soft animal. The chosen one is marked by a thick frame and a star, so colour is never the only clue. The shapes are drawn by the page itself (no file), take the chosen colour, and arms and legs swing as the visitor walks.
  > - The other visitors see your shape if the presence server is up to date; with an old server they see a pin.
  > 
  > **2. Shared playlist and live DJ**
  > 
  > - An audio zone can play a **shared playlist** (`sync`): everyone in the room hears the same track at the same moment. The DJ can start a **live** (`live`) from the Voice window, with a pause, a fade of the playlist and a remote file at a fixed address. `regie.py` chains the tracks of a local folder as a live, and `--audio-list` writes the track durations.
  > 
  > **3. "Quality" box**
  > 
  > - A box under "Settings" groups **High resolution**, **Light rendering** and **Merging of elements** (`--merge-static`, off by default): the page merges at load the opaque elements that share a material, which cuts the draw calls without changing the picture. A line shows the draw calls, the triangles and the frames per second. Settings no longer runs off the screen.
  > 
  > **4. Chat**
  > 
  > - Each message has its **time** (tooltip, and a "Times" button that shows it before the line), and a handle at the top left of the chat block widens it.
  > 
  > **5. Voice**
  > 
  > - The Voice button turns **red**, preceded by a dot, when your microphone is open. The room key is kept **per room** and shared by the Visits, Voice, DJ and Moderation windows; a nearby visitor shows "voice unknown" when your own voice is off; the floor list only offers visitors who can be given it; the Moderation window no longer refreshes all the time. `--visits-keys-note` writes the room keys to a file on the server host (with the risk that implies).
  > 
  > **6. Addresses and volume**
  > 
  > - Pasting an address with `#pos=` in the address bar moves your avatar. The volume tooltip of radios, music and videos is rewritten.
  > 
  > **7. Protecting a region's content**
  > 
  > - `--copyright TEXT` writes a rights notice into the GLB (invisible to the visitor; it follows the file if copied). A new threat model document says what Web_3d does and does not protect.
  > 
  > **8. Languages**
  > 
  > - The new texts of the page, the viewer and the Python tools exist in English, French, Italian, German and Spanish (Italian, German and Spanish are Claude's translations, not reviewed by native speakers: corrections welcome).
  
  > **Web_3d 1.15.0 : choisir la forme de son avatar, playlist commune avec DJ en direct, cartouche « Qualité » et heures du chat**
  > 
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.14.34) pour avoir la playlist commune, une clé par salon et les formes d'avatar vues par les autres.
  > 
  > ### Nouveautés
  > 
  > **1. Formes d'avatar**
  > 
  > - Dans Réglages, chaque visiteur choisit une variante **masculine ou féminine** et l'une de quatre formes présentées en vignettes : la quille (par défaut, comme avant), un humanoïde, un robot et un animal doux. La forme choisie est repérée par un cadre épais et une étoile : la couleur n'est jamais le seul repère. Les formes sont dessinées par la page elle-même (aucun fichier), prennent la couleur choisie, et les bras et les jambes se balancent quand le visiteur marche.
  > - Les autres visiteurs voient votre forme si le serveur de présence est à jour ; avec un ancien serveur, ils voient une quille.
  > 
  > **2. Playlist commune et DJ en direct**
  > 
  > - Une zone audio peut jouer une **playlist commune** (`sync`) : tout le salon entend la même piste au même moment. Le DJ peut lancer un **direct** (`live`) depuis la fenêtre Voix, avec une pause, une atténuation de la playlist et un fichier distant à adresse fixe. `regie.py` enchaîne les morceaux d'un dossier local comme direct, et `--audio-list` écrit les durées des pistes.
  > 
  > **3. Cartouche « Qualité »**
  > 
  > - Un cartouche sous « Réglages » regroupe **Haute résolution**, **Rendu léger** et **Fusion des éléments** (`--merge-static`, désactivée par défaut) : la page fusionne au chargement les éléments opaques qui partagent une matière, ce qui réduit les appels de dessin sans changer l'image. Une ligne donne les appels de dessin, les triangles et les images par seconde. Réglages ne dépasse plus de l'écran.
  > 
  > **4. Chat**
  > 
  > - Chaque message a son **heure** (bulle, et un bouton « Heures » qui l'affiche devant la ligne), et une poignée en haut à gauche du bloc de chat l'agrandit.
  > 
  > **5. Voix**
  > 
  > - Le bouton Voix devient **rouge**, précédé d'un point, quand votre micro est ouvert. La clé du salon est retenue **par salon** et partagée par les fenêtres Visites, Voix, DJ et Modération ; un visiteur proche est « voix inconnue » quand votre voix est coupée ; la liste de la parole ne propose que les visiteurs possibles ; la fenêtre Modération ne se rafraîchit plus en permanence. `--visits-keys-note` écrit les clés des salons dans un fichier chez l'hébergeur du serveur (avec le risque que cela suppose).
  > 
  > **6. Adresses et volume**
  > 
  > - Coller dans la barre d'adresse une adresse avec `#pos=` déplace votre avatar. La bulle du volume des radios, de la musique et des vidéos est réécrite.
  > 
  > **7. Protéger le contenu d'une région**
  > 
  > - `--copyright TEXTE` écrit une mention de droits dans le GLB (invisible pour le visiteur ; elle suit le fichier s'il est copié). Un nouveau modèle de menace dit ce que Web_3d protège et ne protège pas.
  > 
  > **8. Langues**
  > 
  > - Les nouveaux textes de la page, du viewer et des outils Python existent en anglais, français, italien, allemand et espagnol (l'italien, l'allemand et l'espagnol sont des traductions de Claude, non relues par des locuteurs natifs : corrections bienvenues).

### 05/12/2026 : documents en retard (lot 1.14.38)

- **Demande de Klaatou** : finir les documents avant la publication 1.15.0.
- **Fait** (documents seulement) : `HISTORIQUE.md` et `HISTORY.md` : une ligne par lot, de 1.14.22 à 1.14.38 ; manuel FR et EN : § 7.45 (précisions sur le cartouche « Qualité » des lots 1.14.24 à 1.14.30 : « Rendu léger » et fusion, bulles, ligne de mesure, Réglages dans la hauteur de l'écran) et § 7.67 (bouton Voix rouge précédé d'un point, explications de la voix privée et du mode orateur en bulle). Les initiales de Klaatou, écrites par erreur dans les entrées des lots 1.14.22 et 1.14.23, sont remplacées par son nom.
- **Pas touché** : l'aide (H) ne change pas, aucune de ses lignes n'est devenue fausse (le bouton Voix y est décrit sans couleur).

### 04/12/2026 : documents des lots 1.14.34 à 1.14.36 (lot 1.14.37)

- **Demande de Klaatou** : mettre à jour les documents du choix de la forme de l'avatar, puis préparer une version publiée.
- **Fait** (documents seulement) : manuel FR et EN : nouveau § 7.69 (forme de l'avatar : rangée de quatre vignettes, variante masculin ou féminin, repère par cadre épais et étoile, marche animée, champ `av` de 0 à 7 dans `hello`, `welcome`, `join` et le message `{"t":"av"}`, compatibilité, essais faits et non faits) et renvoi depuis le § 7.29 ; `PROCEDURES.md` FR et EN (ligne de dépannage : les autres me voient en quille) ; `README.fr.md` et `README.md` (couleur et forme d'avatar).
- **En retard** : `HISTORIQUE.md` et `HISTORY.md` s'arrêtent avant le lot 1.14.22 ; le manuel (§ 7.45 et le reste de la fenêtre Voix) et l'aide (H) ne disent pas encore les lots 1.14.24 à 1.14.30.

### 04/12/2026 : rangée de quatre vignettes pour choisir la forme (lot 1.14.36)

- **Demande de Klaatou** : voir les choix possibles d'un coup plutôt qu'une seule vignette, avec un repère sur celui qui est choisi.
- **Fait** : dans les Réglages, la variante (masculin ou féminin) se choisit dans la liste, puis le type dans une rangée de quatre vignettes cliquables (quille, humanoïde, robot, animal doux) à la variante et à la couleur choisies. Le type choisi est repéré par un cadre épais et une étoile devant son nom, donc sans dépendre de la couleur. La rangée se refait quand la variante ou la couleur change ; si le navigateur ne sait pas dessiner les vignettes (pas de WebGL), les quatre noms restent cliquables. Les quatre vignettes sont dessinées avec un seul moteur de rendu à part, libéré aussitôt. La liste des types et la vignette unique du lot 1.14.35 disparaissent.
- **Tests** : `tests/avatars_page.py` : quatre vignettes différentes, repère (cadre et étoile), rangée refaite avec la variante et la couleur, clic sur une vignette.

### 04/12/2026 : vignette de l'avatar choisi, animal sans « bouche » (lot 1.14.35)

- **Demande de Klaatou** : voir une vignette du modèle choisi ; l'animal doux a un ventre clair qu'on prend pour sa bouche.
- **Fait** : dans les Réglages, sous les deux listes de forme, une vignette de l'avatar choisi, de trois quarts et à la couleur choisie (ou celle tirée par le serveur) ; elle se refait à chaque changement de forme ou de couleur, et reste masquée si le navigateur ne sait pas la dessiner (pas de WebGL). Elle est dessinée par un moteur de rendu à part, libéré aussitôt : aucun contexte WebGL de plus ne reste ouvert. L'animal doux n'a plus de tache claire sous le museau ; une petite queue ronde, de la couleur choisie, la remplace (visible de dos).
- **Tests** : `tests/avatars_page.py` : vignette présente, non vide, différente selon la forme et la couleur ; plus de tache claire sur l'animal.

### 04/12/2026 : choix du type d'avatar (lot 1.14.34)

- **Demande de Klaatou** : proposer quelques avatars plus jolis que la quille, en version masculine ou féminine, avec un petit nez pour les humanoïdes.
- **Fait** : quatre types dessinés par la page elle-même (aucun fichier) : quille (défaut, les formes d'avant ; féminine : calotte et couettes), humanoïde (petit nez, cheveux longs dans le dos pour la féminine), robot (visière, noeud pour la féminine) et animal doux (oreilles, ventre clair). Choix dans les Réglages, à côté de la couleur (type, puis masculin ou féminin), retenu dans le navigateur. La couleur choisie teinte le corps ou les vêtements ; le losange au-dessus de la tête et le nom ne bougent pas, donc le repérage ne dépend toujours pas de la couleur. Les bras et les jambes des humanoïdes et des robots se balancent quand le visiteur marche (vitesse réellement parcourue, y compris pour les autres visiteurs) ; l'animal fait de petits rebonds.
- **Serveur de présence** : champ `av` (entier de 0 à 7 : type × 2 + variante) dans `hello`, message `{t:'av'}` pour changer en cours de connexion (au plus un toutes les 0,2 s, valeur invalide ignorée), rediffusé comme la couleur ; le champ n'apparaît dans `welcome` et `join` que s'il n'est pas 0. Un ancien client ou serveur ignore simplement le champ : le visiteur apparaît en quille.
- **Tests** : `tests/avatars_page.py` (les 8 formes, hauteurs du nom, de la bulle et du losange inchangées, couleur, changement en direct entre deux pages, ancien serveur) et `tests/avatars_serveur.py` (validation du champ, limite de cadence, compatibilité).
- **À faire plus tard** : manuel, aide (H) et tableau du protocole.

### 04/12/2026 : documents du lot 1.14.32 (lot 1.14.33)

- **Demande de Klaatou** : mettre à jour les documents du lot 1.14.32, sans aucun nom de fichier d'exemple pour les clés (le nom est le choix de l'hôte).
- **Fait** (documents seulement) : manuel FR et EN : § 7.67 (clé retenue par salon et partagée avec Visites, DJ et Modération, « voix inconnue (ta voix est coupée) », liste « Donner la parole » avec le cas de la 1.14.31), § 7.68 (clé reprise, liste redemandée seulement à l'ouverture, après une action, au bouton « Actualiser » et à l'arrivée ou au départ d'un visiteur), § 10.3 (option `--visits-keys-note` : retrouver la clé, avec son risque), § 10.4 (clé partagée) et ligne « Ce que la page retient dans le navigateur » ; `PROCEDURES.md` point 6 ; `CREATEURS.md` ; modèle de menace (fichier des clés en clair).
- **En retard** : `HISTORIQUE.md` et `HISTORY.md` s'arrêtent avant le lot 1.14.22 ; le manuel (§ 7.45 et le reste de la fenêtre Voix) et l'aide (H) ne disent pas encore les lots 1.14.24 à 1.14.30.

### 04/12/2026 : clé du salon retenue par salon, « voix inconnue », Modération sans rafraîchissement permanent, clés écrites à la demande (lot 1.14.32)

- **Demande de Klaatou** : la clé saisie dans la fenêtre Visites n'était pas reprise par Voix, DJ et Modération ; la fenêtre Voix disait « voix inactive » d'un visiteur proche alors que sa propre voix était coupée (capture du 04/12/2026) ; la fenêtre Modération redemandait la liste toutes les 5 s ; retrouver la clé créée par `visits-key ROOM`, que le serveur ne peut pas redonner (il n'en garde que l'empreinte).
- **Fait** (`src/template.html`, `src/presence_server.py`, `src/i18n/*.json`) : (1) la clé du salon est retenue **par salon** au même endroit que celle du journal des visites (`glb2html_visits_ROOM`) pour Visites, Voix, DJ et Modération ; l'ancien emplacement unique (`web3d.vkey`) n'est plus lu et est effacé à la prochaine saisie (clé à retaper une fois) ; le bouton Modération apparaît donc aussi quand une clé a été acceptée par Visites ; (2) voix coupée chez soi, un visiteur proche est « voix inconnue (ta voix est coupée) » dans la liste des proches et dans « Donner la parole » (la page ignore les annonces des autres tant que la sienne est coupée) ; voix active : comportement de la 1.14.31 inchangé ; clé `page.vc.st.unknown` en cinq langues ; (3) la fenêtre Modération demande la liste à l'ouverture, après chaque action, au bouton « Actualiser » et quand les visiteurs du salon changent (le contrôle toutes les 5 s est local : aucun message tant que rien ne change) ; (4) option `--visits-keys-note FICHIER` du serveur de présence (vide par défaut : rien n'est écrit) : chaque `visits-key ROOM` écrit aussi la date, le salon et la clé **en clair** dans ce fichier (créé en 0600 sous Linux), le retrait (`off`) y note « clé retirée » ; messages `py.presence.vkey.note`, `py.presence.vkey.note.err`, `py.presence.vkey.note.off` et `py.presence.help.visits_keys_note` en cinq langues. Le serveur de présence de la VM doit être remplacé pour (4).
- **Risque de (4)** : le fichier donne la modération, la parole et le DJ du salon à qui le lit ; à garder sur la machine du serveur, hors dépôt et hors sauvegardes partagées.
- Tests : `tests/mod_page.py` et `tests/mod_rate.py` (nouvel emplacement, ancien ignoré, clé d'un autre salon ignorée, aucune demande de liste en 12 s sans changement, liste redemandée à l'arrivée d'un visiteur), `tests/voix_page.py` (voix inconnue), `tests/console.py` (fichier des clés).

### 04/12/2026 : fenêtre Voix, la liste de la parole ne propose plus que les visiteurs possibles (lot 1.14.31)

- **Demande de Klaatou** : le blocage de 1.14.28 ne se voyait que dans la bulle du bouton ; mieux vaut ne lister que les visiteurs à qui la parole peut être donnée.
- **Fait** : la liste « Mode orateur » n'affiche plus un visiteur à portée dont la voix est inactive (aucun lien de voix alors que la tienne est active) ; un visiteur lointain reste listé, sa voix étant inconnue d'ici. Le bouton désactivé et sa bulle (`page.vc.sp.give.off`, cinq langues) disparaissent. La liste « Voix privée » ne change pas : l'invitation active la voix chez celui qui accepte.
- Test : `tests/voix_page.py` (contrôle du lot 1.14.28 adapté : le visiteur sans voix n'a plus qu'une ligne, celle de la voix privée).

### 04/12/2026 : Réglages ne dépasse plus de l'écran avec le cartouche Qualité (lot 1.14.30)

- **Constat** : la CI (passage nº 85) était rouge sur `v42` (« Réglages tient dans la hauteur de l'écran »), échec présent depuis le lot 1.14.22.
- **Cause** : la hauteur maximale du panneau Réglages valait `calc(100vh - 60px)`, calculée comme s'il suivait directement le bouton ; le cartouche Qualité s'insère entre les deux (`insertBefore(q, optsPanel)`). Fenêtre de 700 px : le panneau commençait à 186 px et finissait à 826 px, le bas de Réglages sortait de l'écran et restait hors d'atteinte (fenêtre fixe). Visible sur les écrans bas ; le test était juste, le code fautif.
- **Fait** : `#opts` devient une colonne limitée à la hauteur de l'écran (bouton, cartouche, panneau) ; le panneau prend la place restante et défile à l'intérieur ; bouton, cartouche et pile de fenêtres gardent leur taille ; le bouton reste aligné à droite. Aucun test modifié : `v42` vérifie déjà ce point.
- Aucune clé i18n.

### 04/12/2026 : bouton Voix rouge quand le micro est ouvert (lot 1.14.29)

- **Demande de Klaatou** : le bouton « Voix » doit aussi indiquer que le micro est ouvert (touche X ou « Micro ouvert en continu »), en devenant rouge au lieu de seulement noir.
- **Fait** : la voix qui écoute garde le bouton noir ; le micro ouvert (touche X, bouton Parler ou case continue) le rend **rouge, précédé d'un point** (le point évite que l'information ne repose que sur la couleur). Le bouton reste noir quand le micro est ouvert mais coupé (orateur avec micros du public coupés, DJ en direct à portée), puisqu'il ne transmet alors rien.
- Test : `tests/voix_page.py` (contrôle ajouté : classe, couleur et point). Aucune clé i18n.

### 04/12/2026 : fenêtre Voix, « Donner la parole » désactivé pour un visiteur sans voix (lot 1.14.28)

- **Constat de Klaatou** : la parole pouvait être donnée à un visiteur dont la voix n'était pas activée.
- **Cause** : la liste proposait tous les visiteurs de la région (`others`), et le serveur de présence accepte n'importe quel visiteur du salon : il ne sait pas qui a la voix active, cette information n'existe que dans les liens de voix entre navigateurs.
- **Fait** : quand ta voix est active, le bouton « Donner la parole » est désactivé pour un visiteur à portée que la fenêtre affiche « voix inactive » (aucun lien de voix) ; sa bulle (`page.vc.sp.give.off`, cinq langues) le dit. Un visiteur lointain reste proposé : on ne peut pas connaître sa voix d'ici. Le bouton « Voix privée » reste proposé à tous : l'invitation active la voix chez celui qui accepte.
- Test : `tests/voix_page.py` (contrôle ajouté). Une clé i18n dans les cinq langues, traductions de Claude non relues par des locuteurs natifs.

### 04/12/2026 : cartouche « Qualité », les images par seconde passent à la ligne (lot 1.14.27)

- **Demande de Klaatou** : la ligne de mesure du cartouche (« 701 appels de dessin · 213 k triangles · 9.8 images/s ») est trop large.
- **Fait** : la dernière partie (images par seconde, ou « image fixe ») passe sur sa propre ligne, dans les cinq langues, sans changer les textes (coupure au dernier « · »).
- Test : `tests/fusion.py` (contrôle ajouté). Aucune clé i18n.

### 04/12/2026 : fenêtre Voix, deux explications passent en bulle (lot 1.14.26)

- **Demande de Klaatou** : l'explication de la voix privée devrait être la bulle du titre, et celle du mode orateur une bulle, plutôt qu'une ligne de texte permanente.
- **Fait** : la bulle du titre « Voix privée » porte l'explication (`page.vc.pv.tip`) ; la ligne « Pour désigner l'orateur… » disparaît : le bouton « Donner la parole » avait déjà sa bulle (`page.vc.sp.give.tip`, qui nomme le visiteur et rappelle la clé du salon). La clé `page.vc.sp.tip` devient inutile et est retirée des cinq langues. Le message « Voix privée indisponible pendant un orateur » reste affiché.
- Test : `tests/voix_page.py` (contrôle ajouté).

### 04/12/2026 : les bulles du cartouche « Qualité » ne restent plus ouvertes après un clic (lot 1.14.25)

- **Constat de Klaatou** : la bulle d'une case du cartouche reste affichée après un clic, même quand la souris survole une autre case ; deux bulles se superposent.
- **Cause** : la règle CSS ouvrait la bulle aussi sur `:focus-within`, et la case cliquée garde le focus jusqu'à ce qu'il aille ailleurs.
- **Fait** : la bulle s'ouvre au survol (`:hover`) ou quand la case a le focus clavier (`:focus-visible`), jamais pour le focus laissé par un clic de souris. Deux règles séparées : un navigateur trop ancien pour `:has()` perd seulement la bulle au clavier, pas celle du survol.
- Test : `tests/fusion.py` (contrôle ajouté : aucune bulle après un clic, survol, Maj+Tab). Aucune clé i18n.

### 04/12/2026 : décocher « Rendu léger » ne décoche plus la fusion (lot 1.14.24)

- **Constat de Klaatou** (région du concert, Comet) : décocher « Rendu léger » décochait aussi « Fusion des éléments ».
- **Cause** : la case appliquait tout le préréglage « normal », dont `merge: !!C.mergeStatic`, soit `false` quand la région n'a pas été générée avec `--merge-static` (cartouche « Qualité » et case de Réglages, `template.html`).
- **Fait** : décocher « Rendu léger » (cartouche ou Réglages) remet la résolution, le plafond d'images, la vue d'ensemble seule et l'anticrénelage aux valeurs normales, mais laisse la fusion telle qu'elle est ; le cocher l'active toujours, comme le dit la bulle. « Réinitialiser » de Réglages garde son effet complet.
- **Pas touché** (à décider par Klaatou) : le plafond de 15 images par seconde du rendu léger (`fpsMax`), la bulle qui reste ouverte après un clic (`:focus-within`), « Haute résolution » et « Rendu léger » cochables ensemble.
- Test : `tests/fusion.py` (contrôle ajouté, qui échoue sur l'ancien code). Aucune clé i18n.

### 04/12/2026 : heure des messages du chat et poignée d'agrandissement (lot 1.14.23)

- **Demande de Klaatou** : retrouver dans la page de la région les horodatages que contient déjà le fichier enregistré, et pouvoir élargir le bloc de chat.
- **Fait** : le serveur envoyait déjà l'heure de chaque message (`ts` en direct, `t` dans l'historique) et la page l'ignorait. Chaque ligne porte maintenant son heure : bulle au survol (date complète) et bouton **« Heures »** sous le chat qui l'affiche devant la ligne (`hh:mm`, ou `jj/mm hh:mm` hors du jour ; retenu sur l'appareil). L'affichage passe par le CSS : le texte copié ne change pas. À défaut d'heure du serveur, l'heure de réception.
- **Poignée** ◤ en haut à gauche du bloc : glisser vers la gauche et le haut élargit le bloc et allonge le journal ; taille retenue sur l'appareil, double-clic = taille d'origine ; absente sur écran tactile.
- Aucun changement du serveur de présence. Test : `tests/chat_heures.py` (8 contrôles). 3 clés i18n dans les cinq langues ; manuels fr/en § 7.25.

### 04/12/2026 : fusion des éléments opaques et cartouche « Qualité » du visiteur (lot 1.14.22)

- **Demande de Klaatou** : un visiteur au portable de 14 ans trouve la région du concert lente. Réduire les appels de dessin sans changer l'aspect ni les noms d'objets.
- **Fait** : option `--merge-static` / clé `mergeStatic` (désactivée par défaut). Au chargement, les meshes opaques qui partagent une matière sont fusionnés par cellules de 16 m (le masquage hors champ reste efficace). Ni les éléments transparents ou invisibles, ni les zones, ni les noms ignorés de la promenade, ni le mode tuiles ne sont touchés. Les originaux restent en mémoire : la fusion est réversible à chaud. Clic, collisions, tableau des noms inchangés. GLB et `oar2glb` inchangés.
- **Cartouche « Qualité »** (page visiteur) : trois réglages (Haute résolution, Rendu léger, Fusion des éléments), bulle d'explication au survol, mesure en direct (appels de dessin, triangles, images par seconde). Le rendu léger inclut la fusion. La question « rendu léger » du premier lancement est étendue à la lenteur mesurée (seuil 50 ms par image).
- **Mesures** (SwiftShader, 3 vues) : concert 3493/2017/1947 → 991/454/584 appels ; PalmIsland 1469/1240/1104 → 689/622/543 ; hobbit 786/726/366 → 651/595/314. Gain sur carte graphique réelle non mesuré.
- **Retouches après essai de Klaatou** : la fusion est aussi dans Réglages (synchronisée avec le cartouche) ; une croix **×**, dans le coin du cartouche ouvert, le retire, et Réglages > « Afficher le cartouche Qualité » le rétablit en refermant Réglages (choix retenu par le navigateur, région par région). Manuels fr/en : § 7.45 et option `--merge-static`.
- Test : `tests/fusion.py` (36 contrôles). 16 clés i18n dans les cinq langues ; les docs restent en français et en anglais.

### 03/12/2026 : traductions it / de / es des lots 1.14.12 à 1.14.19 (lot 1.14.21)

- **Demande de Klaatou** : vérifier que toutes les traductions sont à jour. Le contrôle a trouvé 45 clés présentes en français et en anglais, mais absentes de `it.json`, `de.json` et `es.json` (lots de la playlist commune et du live du DJ) : l'italien, l'allemand et l'espagnol retombaient sur l'anglais.
- **Fait** : les 45 clés sont traduites dans les trois langues : `page.vc.live.*` (27, bloc « Playlist live (DJ) » de la fenêtre Voix), `page.music.*` (4), `viewer.zf.audio.*` (6, champs `sync` et `live` de l'éditeur du viewer) et `py.*` (8 : six messages du serveur de présence, `py.glb2html.audio.dur.miss` et `py.glb2html.nodur.help`). Les marqueurs `{0}` et `{1}` sont gardés. Aucun changement de code.
- **Essayé** : `build.py` (cinq fichiers de `dist\` changent), puis `tests/dist_a_jour`, `i18n`, `v36_lang`, `v36_viewer_lang`, `presence_sync_dj`, `audio_durees`, `audio_dj_page`, `live_url_page`, `samples` et `renvois` verts ; comparaison des cinq langues : 2300 clés chacune, aucune manquante ; `verif_trad` à 0 erreur sur les deux CHANGELOG et les deux historiques.
- **Limites** : traductions de Claude, non relues par des locuteurs natifs. Les messages de `tools/regie.py` sont écrits en français en dur, hors des fichiers de langue : ils ne sont traduits dans aucune langue. L'affichage à l'écran dans les trois langues n'est pas essayé : les textes sont vérifiés dans `dist\`, pas dans un navigateur.
- **Documents** : `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.21`. Après le patch : `python build.py` (`dist\index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` et `presence_server.py` changent).

### 03/12/2026 : origine du théâtre de la salle de concert, essai sur iPad (lot 1.14.20)

- **Demande de Klaatou** : noter l'origine du théâtre du paquet salle-concert (objet « TLG - ForrestTheater - RAKis Freebies 2019 » de l'OAR « Free House Gallery I ») et le premier essai tactile sur un vrai appareil.
- **Fait** : section « Origine des éléments et licences » dans `paquets/salle-concert/README.txt` (FR et EN : la licence MIT ne couvre pas les modèles ni les images, crédit « RAKi's Freebies », auteur non identifié avec certitude, licence d'origine inconnue, retrait sur demande par issue GitHub ou Discord) ; même mention dans `THIRD-PARTY.md` ; manuel § 7.37 (FR et EN) : essai sur un iPad (Safari) par une testeuse, avec ce qui reste non essayé.
- **Essayé** : relecture des textes ; tests `paquets` et `renvois` (documents seulement, aucun code changé).
- **Limites** : l'auteur du théâtre n'est pas identifié et sa licence n'est pas connue (message envoyé à Outworldz le 03/12/2026, sans réponse à ce jour) ; l'origine des images de `medias/` et de la console DJ n'est pas notée ; l'essai sur iPad vient du récit de Klaatou, sans capture ni journal.

### 03/12/2026 : la régie met le live du DJ de côté et le remet en pause (lot 1.14.19)

- **Demande de Klaatou** : une seule zone live sur un dossier ; la régie qui passe des morceaux se comporte comme une pause de la liste du DJ, qui revient ensuite « comme après une pause pour parler au micro ».
- **Fait** : le serveur de présence accepte `over:true` au lancement d'un live (le live en cours est figé en pause et gardé dans l'entrée, `under`) et l'opération `restore` (remet le live de dessous en pause à sa position, ou éteint s'il n'y avait rien) ; l'expiration d'une insertion fait aussi revenir le live de dessous. `tools/regie.py` lance ses morceaux en insertion, envoie `restore` à la fin et à Ctrl+C ; `--remplacer` garde l'ancien comportement (arrêt à la fin). Deux textes de console ajoutés (FR/EN). Manuel (§ 5.20, § 10.28) et procédures simples (FR/EN) mis à jour.
- **Essayé** : `tests/presence_sync_dj.py` (27 vérifications dont 11 pour l'insertion : mise de côté, `restore`, expiration, double insertion, erreurs), `tests/regie.py` (scénario 7 : le live du DJ revient en pause à sa position ; avec `--remplacer` il est éteint), suite de régression complète (v37 : clignotement connu, vert au second passage).
- **Limites** : le retour en pause n'a pas été essayé de bout en bout dans un vrai navigateur avec la régie ; Windows, mp3, hébergeur distant non essayés ; si le DJ clique Arrêter pendant la régie, tout est effacé (le live de dessous aussi) ; pas de bouton « Suivant » (le DJ reprend à la position exacte).

### 03/12/2026 : régie du DJ, enchaînement de morceaux d'un dossier local (lot 1.14.18)

- **Demande de Klaatou** : une petite application qui enchaîne les morceaux d'un dossier local comme live d'une zone, en alternant deux fichiers, sans que le DJ clique à chaque morceau ; les essais se font avec une simple copie de fichier dans le dossier du site.
- **Fait** : `tools/regie.py` (script en ligne de commande, hors `dist/`) : lit les morceaux du dossier (ordre alphabétique, nombres comptés comme des nombres) et leurs durées (par `glb2html.py`, sans outil externe) ; pour chacun, le copie dans le dossier du site sous `dj-a` ou `dj-b` en alternance (copie en un seul remplacement, jamais pendant qu'il joue), envoie au serveur de présence l'ordre `sync` de lancement avec la clé du salon, l'adresse et la durée, attend la fin du morceau moins `--overlap` (1 s par défaut) et passe au suivant ; le suivant est copié pendant que le courant joue. Options : `--key` (ou `WEB3D_KEY`, sinon demandée sans affichage, jamais écrite), `--loop`, `--from N`, `--dry-run`. Ctrl+C envoie l'arrêt du live. Elle suit le DJ : pause (elle attend), reprise (elle décale la suite comme le serveur), arrêt ou autre lancement (elle s'arrête). Après le dernier morceau, le live s'éteint seul et l'attente reprend. Le serveur n'a pas changé. Documents : manuel § 5.20, `PROCEDURES_SIMPLES.md` § 15 (FR et EN).
- **Essayé** : `tests/regie.py` (19 vérifications, vrai serveur de présence : ordre naturel, `--dry-run`, trois morceaux avec alternance `dj-a` / `dj-b` / `dj-a`, durées, écarts, fichiers copiés sans reste `.tmp`, extinction en fin de liste, mauvaise clé, clé jamais écrite, `--from`, dossier vide, durée illisible, recouvrement hors limites, Ctrl+C, pause et reprise du DJ, arrêt par le DJ) ; `live_url_page`, `renvois`, `i18n`, `dist_a_jour` verts ; `verif_trad` 0 erreur.
- **Limites** : un petit trou subsiste entre deux morceaux (chargement du suivant dans chaque navigateur), pas de fondu enchaîné, la voix du DJ reste à part (mode orateur) ; copie locale seulement (pas de SFTP) ; Ctrl+C non essayé sous Windows ; `regie.py` n'est pas encore dans `dist/` (à lancer depuis `tools/`, avec `dist/glb2html.py` trouvé à côté ou dans `../dist`).

### 03/12/2026 : live du DJ avec l'adresse fixe d'un fichier distant, champs dans le viewer (lot 1.14.17)

- **Demande de Klaatou** : figer une zone sur l'adresse d'un fichier distant que le DJ remplace sous le même nom, pour passer un morceau de temps en temps puis reprendre la liste d'attente ; et saisir `sync` et `live` dans le viewer.
- **Fait** : la clé `live` d'une zone musique accepte l'adresse `http(s)://` d'un fichier (600 caractères au plus), lue et réécrite à l'identique par `core.js` et `gen_tpl.py` (`sync` vaut `first` s'il manque) ; un nom de dossier contenant `:` est maintenant écarté (une adresse ftp ne devient plus un « dossier »). Dans la fenêtre Voix, **Lancer** sans rien taper joue le fichier de la zone : la page du DJ relit la durée du fichier tel qu'il est à cet instant et la donne au serveur ; le champ « Fichier distant » montre l'adresse de la zone et reste utilisable pour un autre fichier ; la page ne cherche pas de dossier live pour une adresse. Viewer : la fiche d'une zone Musique a les champs « Liste commune » (non / dès le premier visiteur / quand le DJ la lance), « Live du DJ : dossier, ou adresse https d'un fichier » et la case « Live : le DJ donne l'adresse du fichier au lancement ». Documents : manuel § 5.20, `REFERENCE_JSON.md`, `PROCEDURES_SIMPLES.md` § 15 (FR et EN).
- **Essayé** : `tests/live_url_page.py` (adresse conservée par `gen_tpl.py` puis `core.js`, adresse ftp et nom avec `:` écartés, `live: true` inchangé, Lancer sans rien taper chez deux onglets Chromium : durée lue, même position d'horloge, ligne EN DIRECT, pause, fin du fichier et retour de l'attente, aucune erreur de page, champs de l'éditeur présents dans `glb-viewer.html`) ; `audio_dj_page`, `presence_sync*`, `audio_sync_page`, `zone_audio`, `zones_unifiees`, `gui`, `v36_viewer_lang` et les autres tests verts ; `verif_trad` 0 erreur.
- **Limites** : l'éditeur du viewer n'a été essayé que par la présence de ses champs dans la page (pas de clic dans Edge) ; le fichier distant doit être sur un hébergeur qui laisse la page lire sa durée ; mp3, Windows, Edge non essayés ; exemple `live` du paquet salle-concert non fait.

### 03/12/2026 : documents de la playlist commune et du live du DJ (lot 1.14.16)

- **Demande de Klaatou** : documenter la playlist commune, le live du DJ, la pause, le fichier distant et l'atténuation ; cinquième lot de cinq (documents seulement, aucun changement de code).
- **Fait** : manuel § 5.20 (durées dans `playlist.json`, listes communes `sync` et `live`, bloc « Playlist live (DJ) » de la fenêtre Voix, pause et reprise, live par fichier distant et version `?v=`, atténuation, limites, essais) ; manuel § 10.28 (message `sync`, ordres `start` / `stop` / `pause` / `resume`, erreurs `syncerr`) ; `REFERENCE_JSON.md` (clés `sync` et `live`) ; `PROCEDURES_SIMPLES.md` § 15 (« Faire un live en trois étapes ») ; `INDEX.md` (une ligne) ; versions FR et EN.
- **Essayé** : `verif_trad` (0 erreur) sur les cinq paires de documents, `renvois`.
- **Reste** : champs `sync` et `live` dans l'éditeur du viewer (code) ; exemple `live` dans le paquet salle-concert ; mention des deux dans `CREATEURS.md` si utile.

### 03/12/2026 : le DJ lance son live depuis la page, pause, atténuation, fichier distant (lot 1.14.15)

- **Demande de Klaatou** : le DJ doit pouvoir lancer sa playlist live depuis la page, la mettre en pause pour parler, et la musique doit baisser quand il parle en mode orateur ; une seconde source « à la demande » : l'adresse d'un fichier mp3 sur le web que le DJ alimente en renommant un de ses fichiers ; quatrième lot de cinq.
- **Fait** : serveur : ordres `pause` et `resume` du message `sync` (clé du salon ; la position est figée et diffusée dans `pause`, à la reprise `t0` est décalé de la durée de la pause, un live en pause n'expire pas) ; `start` accepte `url` (http ou https, 600 caractères au plus, refusée et jamais tronquée) avec `len` obligatoire, et `v` (version du fichier, ajoutée à l'adresse pour passer le cache du navigateur) ; erreurs `syncerr` `url`, `len`, `none`. Page : `live: true` (zone sans dossier live, le DJ donne l'adresse d'un fichier) ; la fenêtre **Voix** a un bloc « Playlist live (DJ) » (même champ de clé que le mode orateur) avec, par zone, l'état, un champ « Fichier distant », Lancer / Pause (Reprendre) / Arrêter ; la durée du fichier distant est lue au lancement par la page du DJ ; pour une zone `sync: "dj"`, Lancer / Arrêter l'attente. En pause, la lecture s'arrête chez tous et la ligne dit « ♪ EN PAUSE » ; la radio, les écrans et les autres musiques restent coupés. Atténuation : quand l'orateur parle, la musique de zone descend à 30 % (voix du DJ en mode orateur, toutes zones).
- **Essayé** : `tests/presence_sync_dj.py` (pause, reprise, pas d'expiration en pause, url, len, mauvaise clé) et `tests/audio_dj_page.py` (deux onglets Chromium : bloc de la fenêtre Voix, lancement d'un fichier distant par l'interface, position d'horloge identique, pause, position gelée, reprise, atténuation × 0,3, arrêt et retour de l'attente) ; `presence_sync`, `audio_sync_page`, `zone_audio`, `zones_unifiees`, `presence_*`, `i18n`, `gui`, `v35`, `v36_viewer_lang`, `v37`, `samples`, `dist_a_jour` verts.
- **Limites** : l'atténuation sur la voix réelle (WebRTC) n'est pas essayée en navigateur (seule la fonction `duck` l'est) ; le fichier distant doit être sur un hébergeur qui autorise la lecture depuis la page (une lecture simple n'exige pas CORS, la lecture de la durée peut l'exiger selon l'hébergeur) ; mp3 non essayé dans un navigateur ; Windows et Edge non essayés ; l'éditeur du viewer n'a pas encore `sync` et `live`.
- **Reste à mettre à jour** : manuel (§ 5.20), `REFERENCE_JSON.md`, procédures (« faire un live en trois étapes »), exemple salle-concert, éditeur du viewer ; après le patch : `python build.py` (`dist/` et `VERSIONS.json` sont refaits, à commiter).

### 03/12/2026 : la page joue la playlist commune (lot 1.14.14)

- **Demande de Klaatou** : une playlist d'attente permanente qui tourne pour tous au même endroit, et une playlist « live » lancée par le DJ qui coupe toutes les autres sources de sa zone ; le DJ est le créateur de la région (musiques hébergées avec la page) ; troisième lot de cinq. Le DJ ne peut pas encore la lancer depuis la page (lot suivant) : le message `sync` du serveur sert à l'essai.
- **Fait** : deux clés pour une zone `music` : **`sync`** (`true` : la liste d'attente démarre au premier visiteur qui arrive à portée et tourne ensuite en boucle, sans lui ; `"dj"` : elle démarre à la demande du DJ ; silence en attendant) et **`live`** (nom du dossier de la liste du DJ, avec son `playlist.json` ; rend la zone commune, `sync` devient `true` s'il manque), lues et réécrites à l'identique par `core.js` et `gen_tpl.py`. La page garde l'écart entre son horloge et celle du serveur (estimé à l'accueil, affiné par la plus courte réponse à `get`) et calcule la piste et la position de lecture d'après `t0` et les durées de `playlist.json` : un visiteur qui arrive plus tard est au même endroit que les autres, à environ 1,5 s près (recalage chaque seconde au-delà de 1,2 s d'écart). Un live en cours passe devant l'attente ; il ne joue qu'une fois, puis l'attente reprend là où l'horloge la met, comme si rien ne l'avait interrompue. Dans la portée de sa zone, le live coupe la radio, les écrans vidéo et les autres musiques ; hors de sa zone rien ne change ; si le visiteur a décoché « Musique des zones », le live ne s'impose pas. Boutons ⏮ ⏭ cachés pour une liste commune ; ligne « ♪ EN DIRECT : … » ; « en attente du DJ » avant un départ `"dj"`. Sans serveur de présence joignable (ou sans durées dans `playlist.json`, avec un message), la zone joue comme avant, chaque visiteur de son côté.
- **Essayé** : `tests/audio_sync_page.py` (17 vérifications, deux onglets Chromium, vrai `presence_server.py` : même `t0`, arrivée 4 s plus tard, radio plus proche, live par la clé du salon, radio coupée dans la zone et pas hors de la zone, fin du live, retour de l'attente à l'heure, arrêt par la clé ; il a trouvé un défaut corrigé avant livraison : la radio ne reprenait pas à la fin du live) ; `zone_audio`, `zones_unifiees`, `zone_video_liste`, `image_diaporama`, `radio_*`, `zone_labels`, `v35`, `v36_viewer_lang`, `v37`, `gui`, `samples`, `presence_*`, `i18n` verts. Un échec isolé de `zone_audio` (sous charge) n'est pas revenu en deux nouvelles exécutions.
- **Limites** : l'éditeur du viewer ne propose pas encore `sync` et `live` (ils sont conservés quand on enregistre) ; sans durée dans `playlist.json` la zone n'est pas commune (relancer `--audio-list` sur les deux dossiers) ; le live se règle par durée du dossier, la durée d'un fichier distant viendra avec le lot du DJ ; mp3 non essayé dans un navigateur (le Chromium d'essai n'a pas ce décodeur, les essais sont en wav) ; Windows et Edge non essayés.
- **Reste à mettre à jour** : manuel (§ 5.20), `REFERENCE_JSON.md` (`sync`, `live`), procédures, exemple dans le paquet salle-concert, éditeur du viewer ; après le patch : `python build.py` (`dist/` et `VERSIONS.json` sont refaits, à commiter).

### 03/12/2026 : serveur de présence, playlist commune (lot 1.14.13)

- **Demande de Klaatou** : une playlist commune à tous les visiteurs, qui démarre au premier visiteur (liste permanente d'attente) ou à la demande du DJ (liste « live ») ; deuxième lot de cinq. La page ne s'en sert pas encore : rien ne change pour les visiteurs.
- **Fait** : `presence_server.py` garde, par salon, zone et liste, l'heure de départ `t0` (heure du serveur). Message `{t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop', key?, len?, c?}`. `get` : la liste permanente se crée au premier appel et tourne ensuite sans les visiteurs (jusqu'à l'arrêt du serveur) ; la réponse `{t:'sync', zone, list, t0, now, c}` ne va qu'à l'appelant (`off:true` si la liste live n'existe pas) ; `c` est renvoyé tel quel, pour que la page mesure son décalage d'horloge. `start` et `stop` demandent la clé du salon (celle du journal des visites et du mode orateur, mêmes 5 essais refusés par minute et par adresse) : tout le salon, spectateurs compris, reçoit `{t:'sync', ...}` (`off:true` à l'arrêt) ; `start` d'une liste déjà lancée la relance. `len` : durée totale annoncée d'un live (secondes) ; passé ce délai, le serveur l'oublie (12 h si `len` manque). Le message `welcome` porte `now` et `sync` (listes en cours). Erreurs `{t:'syncerr', zone, why}` : `key`, `rate`, `full` (64 listes par salon au plus). Cadence : une demande tous les 0,2 s par visiteur. La clé n'est jamais journalisée ; la console note les départs et arrêts.
- **Essayé** : `tests/presence_sync.py` (20 vérifications, vrai `presence_server.py`) ; `presence_voice`, `presence_live`, `presence_mod`, `presence_mp`, `presence_noms`, `ipv6`, `i18n`, `renvois` verts. L'état est en mémoire : un redémarrage du serveur relance la liste permanente à zéro.
- **Limites** : les lives n'ont pas de fin côté serveur sauf `len` ; l'heure envoyée à tous au `start` ne compense pas le temps de transport (quelques dizaines de ms, la page pourra affiner avec `get` et `c`). Non essayé sous Windows.
- **Reste à mettre à jour** : manuel (protocole, clé du salon), `REFERENCE_JSON.md`, procédures, après les lots page et bouton DJ. Après le patch : `python build.py` (`dist/` et `VERSIONS.json` sont refaits, à commiter).

### 03/12/2026 : durées des pistes dans `playlist.json` (lot 1.14.12)

- **Demande de Klaatou** : préparer une playlist commune à tous les visiteurs, démarrée par le premier visiteur ou par le DJ ; il faut d'abord connaître la durée de chaque piste (premier lot de cinq ; rien ne change encore pour les visiteurs).
- **Fait** : `glb2html.py --audio-list` écrit aussi `durations` (secondes, même ordre que `tracks`) dans `playlist.json`, lues dans les en-têtes des fichiers sans outil externe : wav, flac, ogg, opus, mp3 (toutes les trames sont comptées si l'en-tête Xing manque), m4a. `null` pour un fichier illisible ou d'un autre format (aac brut, webm), avec un avertissement qui le nomme ; la clé manque si aucune durée n'est lue (liste identique à l'ancienne) ; nouvelle option `--no-durations` ; `--video-list` et `--image-list` inchangés. La page (`audioTracks`, `core.js`) lit `durations` et renvoie `dur` pour chaque piste (`null` si absente ou invalide) ; le bouton « Mettre à jour la liste » du viewer garde les durées des fichiers qui restent. Messages en français et en anglais.
- **Essayé** : `tests/audio_durees.py` (WAV, et avec ffmpeg flac, ogg, opus, mp3 à débit constant, variable, sans en-tête Xing, avec ID3, mono 22 kHz, et m4a, tous comparés à ffprobe ; fichiers illisibles ; `--no-durations`, `--dry-run`) ; `tests/audio_durees_page.py` (Chromium : durées valides, invalides, noms retirés, ancien format, liste écrite dans la zone ; viewer) ; `zone_audio` et `i18n` verts. Le test de la page échoue sur l'ancien `core.js`.
- **Limites** : la durée d'un mp3 est celle de ses trames (identique à ffprobe, environ 0,04 s de plus que la durée demandée à l'encodeur) ; non comparée à celle qu'un navigateur annonce. Un fichier remplacé sous le même nom garde son ancienne durée si la liste est refaite par le bouton du viewer : relancer `--audio-list`.
- **Reste à mettre à jour** : manuel § 5.20 (durées, `--no-durations`), `REFERENCE_JSON.md`, procédures. Après le patch : `python build.py` (`docs/REFERENCE_OPTIONS.md` est refait, à commiter).

### 03/12/2026 : modèle de menace, canal de signalement précisé (lot 1.14.11)

- **Constat** : le § 7 disait « écrire au mainteneur par message privé » sans dire où ; GitHub n'a pas de message privé entre utilisateurs et le dépôt n'avait aucun canal de signalement.
- **Fait** : Klaatou a activé le signalement privé de GitHub (Security, Report a vulnerability) ; `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 7 le nomme, renvoie au serveur Discord pour les questions sans enjeu de sécurité et interdit les détails exploitables dans un ticket ou un salon public.
- **Documents** : les deux documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.11`. Aucun code ne change.

### 03/12/2026 : `--copyright` décrit dans le manuel (lot 1.14.10)

- **Constat** : l'option `--copyright` (lot 1.14.8) n'était décrite que dans `REFERENCE_OPTIONS.md`, le modèle de menace et les historiques ; le manuel ne la citait pas (tableaux d'options de `oar2glb.py` § 3.2 et de `glb2tiles.py` § 4.1.2, commandes § 3.1).
- **Fait** : une ligne `--copyright TEXT` dans chacun des deux tableaux et une ligne de commande au § 3.1, en français et en anglais ; renvoi à `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 8.
- **Documents** : `MANUEL.md` / `MANUAL.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.10`. Aucun code ne change : `python build.py` ne doit modifier aucun fichier.

### 03/12/2026 : freins à la copie du contenu, documentés (lot 1.14.9)

- **Demande de Klaatou** : documenter les autres freins (filigrane, refus du téléchargement direct), pour savoir si quelqu'un est intéressé et aider à configurer nginx ou autre.
- **Fait** : `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 8 : tableau de ce qui est fait, possible et pas fait (filigrane, refus par le serveur web, nom du fichier source dans l'index des tuiles) ; deux exemples de configuration, nginx (`valid_referers`) et Caddy (`not header Referer`), **non testés** et signalés comme tels.
- **Documents** : les deux documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.9`. Aucun code ne change.

### 03/12/2026 : mention de droits dans les GLB, `--copyright` (lot 1.14.8)

- **Demande de Klaatou** : rendre la copie d'une région plus difficile, ou au moins la rendre traçable ; la mention de droits dans le fichier est la première piste retenue.
- **Fait** : `oar2glb.py --copyright TEXT` écrit le champ `asset.copyright` de glTF dans le GLB ; `glb2tiles.py` reprend celui du GLB d'origine dans chaque tuile et dans la vue d'ensemble, ou prend `--copyright TEXT` (qui l'emporte). Sans mention, aucun champ n'est écrit. La mention est invisible pour le visiteur, suit le fichier s'il est copié et sert de preuve d'origine ; elle n'empêche rien. Messages d'aide en français, anglais, italien, allemand, espagnol ; nouveau test `tests/copyright_glb.py`.
- **Non testé de bout en bout** : `oar2glb.py --copyright` sur un vrai OAR (il faut convoar) ; le champ est écrit dans le même dictionnaire `asset` que celui qui est enregistré par `pack_glb`.
- **Documents** : `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 5, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.8`. Après le patch : `python build.py` (`oar2glb.py`, `glb2tiles.py`, `oars2site.py`, `web3d_gui.py` changent de numéro ; `docs/REFERENCE_OPTIONS.md` est refait, à commiter).

### 03/12/2026 : contenu affiché, copiable par nature (lot 1.14.7)

- **Demande de Klaatou** : un GLB (et le reste) se télécharge facilement, et peut être réimporté dans OpenSim pour copier la région d'un créateur ; il demande au moins de le dire, et de chercher des freins.
- **Fait** : `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 5 : tout ce que la page affiche est téléchargeable par nature, le projet ne propose que des freins (textures réduites, mode tuiles dont l'index liste toutes les tuiles, décision et licence du créateur) ; `MANUEL.md` / `MANUAL.md` § 3.12 : renvoi à ce paragraphe à côté de `--tex-size`.
- **Documents** : les quatre documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.7`. Aucun code ne change.

### 03/12/2026 : modèle de menace (lot 1.14.6)

- **Demande de Klaatou** : le document court noté « sur demande seulement » dans l'audit du 30/11/2026, à condition qu'il ne devienne pas un mode d'emploi pour attaquer le code.
- **Fait** : `docs/fr/MODELE_DE_MENACE.md` et `docs/en/THREAT_MODEL.md` (une page : ce qui est protégé, qui est de confiance, les garde-fous en place avec leur `fichier:ligne`, les risques acceptés, les règles à ne pas casser, comment signaler un problème). Il décrit la défense et ses limites, aucune manière de la contourner. Chaque garde-fou cité a été relu dans le code.
- **Documents** : les deux documents, `INDEX.md` (FR et EN), `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.6`, et `verif_trad.py` (sa table des noms de documents reçoit `THREAT_MODEL.md` = `MODELE_DE_MENACE.md`). Aucun code de l'application ne change.

### 03/12/2026 : bulle du curseur de volume Radio / Musique / Vidéos, traductions (lot 1.14.5)

- **Demande de Klaatou** : le texte `page.sound.vol` disait deux fois la même chose (le curseur ne change pas les bips, et le volume des Sons de Réglages ne change pas ces sources) ; il l'a réécrit dans `fr.json` (trois lignes, les bips ont leur propre volume) et demande les traductions.
- **Fait** : `page.sound.vol` réécrit de la même façon dans `en.json`, `it.json`, `de.json` et `es.json` (le marqueur `{0}` est gardé ; `fr.json` n'est pas touché par ce lot).
- **Documents** : `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.5`. Après le patch : `python build.py` (`dist\index.html`, `glb2html.py` et `glb-viewer.html` changent).

### 03/12/2026 : adresse #pos= collée dans la barre d'adresse (lot 1.14.4)

- **Demande de Klaatou** : « Copier ma position » (URL), puis Ctrl+F5 : coller l'adresse dans la barre d'adresse ne changeait pas la vue ; « fais marcher ça dans la barre d'adresse ».
- **Cause** : `#pos=` n'était lu qu'à l'ouverture (`src/template.html:373`) et aucun écouteur `hashchange` n'existait : quand seul le fragment change, le navigateur ne recharge pas la page.
- **Fait** : un écouteur `hashchange` (`src/template.html`, à côté du champ « Aller à ») relit `#pos=x,y,z[,yaw]` avec le même analyseur que « Aller à » (`parsePosLink`) et appelle `viewer.goTo` : téléportation en promenade, déplacement de la cible en vue globale. Une valeur invalide ou un fragment sans `#pos=` ne change rien. Nouveau test `tests/pos_hash.py` (échoue sur l'ancien code, passe sur le nouveau).
- **Documents** : `MANUEL.md` / `MANUAL.md` § 7.22, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.4`. Après le patch : `python build.py` (`dist\index.html`, `glb2html.py` et `glb-viewer.html` changent).

### 02/12/2026 : outils Python : messages en italien, allemand, espagnol (lot 1.14.3)

- **Demande de Klaatou** : traduire les messages `py.*` des outils (« tu es bien prudent… »), après la traduction de la page et du viewer.
- **Fait** : les **1052 clés `py.*`** de `fr.json` (aide, options, erreurs, avertissements, diagnostics, lanceur, serveur de présence) sont ajoutées à `src/i18n/it.json`, `de.json` et `es.json` (chacun passe de 1201 à 2253 clés, comme `fr.json` et `en.json`). Aucun code ne change : le repli (anglais, puis français, puis la clé) reste en place, `--lang it|de|es` ou la langue du système suffisent. Les marqueurs `{0}`, `{1}`, les noms d'options, les commandes de console du serveur et les retours à la ligne sont ceux du français ; les espaces de début et de fin aussi.
- **Traductions de Claude, non relues par des locuteurs natifs** (comme celles de la page). Les pages web ne grossissent pas : `build.py` n'intègre dans chaque outil que ses propres clés (par exemple `py.glb2html.*` pour glb2html) et `py.common.*`.
- **Documents** : `MANUEL.md` et `MANUAL.md` § 7, `README.fr.md`, `README.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.3`. Après le patch : `python build.py` (les outils de `dist\` changent de numéro : ils embarquent les fichiers de langue).

### 02/12/2026 : documents : « Lire un passage » de la CI corrigé (lot 1.14.2)

- **Demande de Klaatou** : « ok pour les documents » après la liste de ce qui restait à faire.
- **Fait** : `docs/fr/DEVELOPPEMENT.md` et `docs/en/DEVELOPMENT.md` § 7, ligne « Lire un passage » : elle disait qu'il n'y a pas d'annulation automatique du passage précédent ; c'est faux depuis le bloc `concurrency` du lot 1.13.44 (`.github/workflows/ci.yml:16-18`, `cancel-in-progress: true`).
- **Documents** : `DEVELOPPEMENT.md`, `DEVELOPMENT.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.2`. Aucun code ne change.

### 02/12/2026 : README : six régions en démo, la salle de concert, voix, diaporama, radio par flux (lot 1.14.1)

- **Demande de Klaatou** : éditer les README (nombreuses nouvelles fonctions) et annoncer la nouvelle région en démo.
- **Fait** : `README.fr.md` et `README.md` : « six régions » en démo, la **salle de concert** en « dernière venue » (lien `index.html?region=concert/concert`), le diaporama d'images, la radio à plusieurs flux avec pochette, lien, description et volume par flux, la voix entre visiteurs et la modération depuis la page, dans les puces « Placer des zones » et « Être plusieurs ». Le README du dépôt de démo est fait à part (script livré à Klaatou, à lancer dans `Web_3d_demo`).
- **Documents** : `README.fr.md`, `README.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.1`. Aucun code ne change.

## 1.14.0 (02/12/2026)

### 02/12/2026 : publication 1.14.0 : voix entre visiteurs, modération depuis la page, radio par flux, diaporama, trois langues et paquet `salle-concert`

- **Publication** : la 1.14.0 (02/12/2026), décidée par Klaatou, réunit les lots 1.13.1 à 1.13.77 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.13.0. Ce lot ne change que `VERSION` et les documents (titre du manuel, vue d'ensemble, historiques, ce journal) ; `dist\` et `VERSIONS.json` sont inchangés.

- **Numéros par fichier fabriqué** : `diag_carte.py`, `extraire_batiments.py`, `glb2tiles.py`, `iar2oar.py`, `oar2glb.py`, `oars2site.py`, `web3d_gui.py` 1.13.37; `glb-viewer.html`, `glb2html.py`, `index.html` 1.13.73; `carte.html` 1.13.69; `presence_server.py` 1.13.67. **`presence_server.py` change** (1.12.30 vers 1.13.67) : les hébergeurs doivent le remplacer pour avoir la voix, la modération depuis la page et le muet de DJ en direct.

- **Essayé par Klaatou** : le paquet `salle-concert` (ouverture, radios) et la démo en ligne avec la région `concert` (02/12/2026). **Non essayé ici** (bac à sable Linux, sans réseau pour les flux) : Windows, Edge, Firefox, Safari, un vrai écran tactile, le son des flux de radio, la voix avec de vrais micros.

- **Dette de documentation connue** : aucune de bloquante ; les couples de documents français / anglais donnent 0 erreur à `verif_trad` (02/12/2026). Les lignes « Reste à mettre à jour » des lots plus bas sont des notes du moment : la plupart sont rattrapées par les lots de documents suivants (relevé du 02/12/2026 dans le manuel). `REPRISE.md` est en retard (à la demande de Klaatou).

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip`, `region-simple.zip` et `salle-concert.zip`, refaits par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.14.0), anglais puis français :
  
  > **Web_3d 1.14.0: voice between visitors, per-stream radio covers, slideshows, three new languages and a concert hall package**
  > 
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.13.67) to get voice, moderation from the page and the live DJ mute.
  > 
  > ### What's new
  > 
  > **1. Voice between visitors**
  > 
  > - A **Voice** button and window: hold the **X** key to talk (or tick "Open microphone"), and hear the visitors near you, with sound that follows their position. Voice is on by default; `--no-voice` turns it off on the presence server.
  > - **Speaker mode**: one visitor addresses everybody, can give the floor, and can mute the audience's microphones.
  > - **Private voice**: a voice conversation between two visitors, at any distance, after an invitation the other one accepts.
  > - **Live DJ**: when the creator declares a live stream (`--live`), the microphones of the visitors near that radio zone are muted while the DJ is live, and the zone's stream list locks onto the DJ's stream.
  > - Small pulsing parentheses show who is speaking, and which radio or music zone you hear (`--pulse`, on by default).
  > 
  > **2. Moderation from the page**
  > 
  > - A "Moderation" window (with the room key) lets the creators of a region eject or ban a visitor and lift a ban, without access to the server console. A ban set from the page only applies to that room.
  > 
  > **3. Radio**
  > 
  > - Each stream of a radio zone can have its own **cover**, **link**, **description** and **volume** (`poster`, `link`, `frame`, `desc`, `gain`); the cover can be folded away; the chosen stream is remembered; the streams are numbered; the tooltip gives the stream's name and the level actually sent.
  > - `python verif_radios.py` checks the `--radios` file of the presence server.
  > 
  > **4. Pictures and screens**
  > 
  > - An image zone can be a **slideshow** (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`). Transparent PNG pictures no longer show a coloured fringe. Picture and video panels can be up to 100 m wide and high.
  > - Video screens show their first image, and a click starts one that is out of range (without sound).
  > 
  > **5. Languages**
  > 
  > - The page, the viewer and the map are now also in **Italian, German and Spanish**. The messages of the Python tools stay in English for these three languages.
  > 
  > **6. Tools and editor**
  > 
  > - The viewer's zone editor has a displayed name per language and a link title; the model of a `model` zone is read from the region's folder; `glb2html.py` keeps a `.bak` of the zones and the configuration and never rewrites a region's zones file by itself; `--scan-sites` warns when two configs share a room; a script exported with `--model-lazy` no longer crashes.
  > 
  > **7. A third ready-made package**
  > 
  > - `salle-concert.zip`: a 3D concert hall with a stage, a DJ console that plays 53 radios, and six large pictures. Replace the pictures in `site/medias/` and edit the radios in `concert.zones.json`; the readme explains how.
  > 
  > **8. Behind the scenes**
  > 
  > - Automatic tests run on GitHub at every push. Documents brought up to date, in English and French.
  
  > **Web_3d 1.14.0 : voix entre visiteurs, pochettes par flux de radio, diaporamas, trois nouvelles langues et un paquet salle de concert**
  > 
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.13.67) pour avoir la voix, la modération depuis la page et le muet de DJ en direct.
  > 
  > ### Nouveautés
  > 
  > **1. Voix entre visiteurs**
  > 
  > - Un bouton et une fenêtre **Voix** : tenir la touche **X** pour parler (ou cocher « Micro ouvert »), et entendre les visiteurs proches, avec un son qui suit leur position. La voix est active par défaut ; `--no-voice` la coupe sur le serveur de présence.
  > - **Mode orateur** : un visiteur s'adresse à tous, peut donner la parole et couper les micros du public.
  > - **Voix privée** : une conversation vocale entre deux visiteurs, à n'importe quelle distance, après une invitation que l'autre accepte.
  > - **DJ en direct** : quand le créateur déclare un flux en direct (`--live`), les micros des visiteurs proches de cette zone radio sont coupés pendant le direct, et la liste des flux de la zone se verrouille sur le flux du DJ.
  > - De petites parenthèses qui palpitent montrent qui parle, et quelle zone radio ou musique on entend (`--pulse`, actif par défaut).
  > 
  > **2. Modération depuis la page**
  > 
  > - Une fenêtre « Modération » (avec la clé du salon) permet aux créateurs d'une région d'éjecter ou de bannir un visiteur et de lever un bannissement, sans accès à la console du serveur. Un bannissement posé depuis la page ne vaut que pour ce salon.
  > 
  > **3. Radio**
  > 
  > - Chaque flux d'une zone radio peut avoir sa **pochette**, son **lien**, sa **description** et son **volume** (`poster`, `link`, `frame`, `desc`, `gain`) ; la pochette se replie ; le flux choisi est retenu ; les flux sont numérotés ; l'info-bulle donne le nom du flux et le niveau réellement envoyé.
  > - `python tools\verif_radios.py` contrôle que le fichier `--radios` du serveur de présence liste les flux de vos zones (sans cela, pas de titre de morceau).
  > 
  > **4. Images et écrans**
  > 
  > - Une zone image peut être un **diaporama** (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`). Les images PNG transparentes n'ont plus de liseré coloré. Les panneaux d'image et de vidéo peuvent faire jusqu'à 100 m de large et de haut.
  > - Les écrans vidéo montrent leur première image, et un clic lance un écran hors de portée (sans son).
  > 
  > **5. Langues**
  > 
  > - La page, le viewer et la carte existent aussi en **italien, allemand et espagnol**. Les messages des outils Python restent en anglais pour ces trois langues.
  > 
  > **6. Outils et éditeur**
  > 
  > - L'éditeur de zones du viewer a un nom affiché par langue et un titre de lien ; le modèle d'une zone `model` se lit dans le dossier de la région ; `glb2html.py` garde une sauvegarde `.bak` des zones et de la configuration et ne réécrit jamais de lui-même le fichier de zones d'une région ; `--scan-sites` signale deux configs de même salon ; un script exporté avec `--model-lazy` ne plante plus.
  > 
  > **7. Un troisième paquet prêt à l'emploi**
  > 
  > - `salle-concert.zip` : une salle de concert en 3D avec une scène, une console DJ qui joue 53 radios et six grands tableaux. On remplace les images de `site/medias/` et on modifie les radios dans `concert.zones.json` ; le readme explique comment.
  > 
  > **8. Dans les coulisses**
  > 
  > - Des tests automatiques tournent sur GitHub à chaque envoi. Documents mis à jour, en français et en anglais.

### 02/12/2026 : salle de concert : « Country Radio » retirée, 53 radios (lot 1.13.77)

- **Constat de Klaatou** : le flux « Country Radio » demande un identifiant : il ne peut pas être lu depuis une page. Il l'a retiré de la démo (`aacf418`) et du paquet (`a670e25` : `concert.zones.json` et la pochette `radios/country-radio.jpg`).
- **Fait** : `README.fr.md` et `README.md` disent 53 radios. Les entrées du lot 1.13.75 gardent « 54 » : c'était le nombre à l'époque.
- **Pas touché** : `deploy/presence_radios.json` garde l'adresse de ce flux (à retirer de la liste de la VM si le serveur ne doit plus suivre ce flux ; rien d'obligatoire).
- **Documents** : `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `README`, `VERSION` `1.13.77`. Aucun code ne change.

### 02/12/2026 : salle de concert : la documentation de la personnalisation (lot 1.13.76)

- **Demande de Klaatou** : prévoir dans `aide.html` ou `readme.html` l'explication des personnalisations possibles de la salle de concert : les noms des images, le modèle, les flux. Il a aussi donné la publication à venir : **1.14.0**.
- **Fait** : `paquets/salle-concert/site/readme.html` (français et anglais) : nouvelle **section 11**, « Personnaliser la salle de concert », en trois parties : **11.1** les six tableaux (tableau `fond`, `r1`, `r2`, `r3`, `l1`, `l2` avec le fichier à remplacer, la place et la largeur ; le nom de l'image est la clé `image` sans extension, six extensions acceptées, minuscules ; le tableau `fond` porte `"h": 10` et étire une image de proportions différentes ; ajouter ou retirer un tableau), **11.2** la console DJ (le modèle se cherche à côté de `concert.glb`, `scale`, `yaw`, `pitch`, `roll`, `solid`, `x`, `y`, `z` ; la zone `s1` porte aussi les radios : la retirer les retire), **11.3** les radios (une ligne par flux, `["nom", "adresse", {poster, link, frame, desc, gain}]`, pochettes dans `site/radios/`, ajouter, retirer, changer l'ordre, syntaxe et vérification par `python -m json.tool`, portée de 20 m par défaut et clé `radius`, flux illisible). La liste des fichiers (section 1) renvoie à ces parties et cite `site/radios/`. `aide.html` : un court paragraphe pour les visiteurs (la radio de la console, la liste numérotée, la pochette, la touche N), en français et en anglais. `README.txt` (français et anglais) : renvoi à la section 11.
- **Vérifié dans le code** : le nom d'image sans extension et les six extensions, `medias/` puis `site/` (`src/core.js`, chargement des zones image) ; `h` imposé quand il est donné (`src/core.js:3004`) ; portée d'une radio par défaut 20 m, de 0,5 à 200 m (`src/core.js:2504`) ; clés du 3e élément d'un flux et limites (manuel § 5.19, `REFERENCE_JSON.md`).
- **Constat** : le dossier `radios/` est maintenant dans le dépôt (53 images pour 54 flux) ; il manque **`radios/hotmix-classic-rock.png`**, cité par le flux « Hotmix Classic Rock » : sa pochette ne s'affichera pas tant que le fichier n'est pas ajouté.
- **Documents** : `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.13.76`. Aucun code ne change (`dist\` et `VERSIONS.json` identiques).
- **Non essayé** : lecture des nouvelles sections dans Edge, sous Windows.

### 02/12/2026 : paquet nº 3 `salle-concert` : salle de concert, console DJ et radios (lot 1.13.75)

- **Demande de Klaatou** : un troisième paquet prêt à l'emploi, la salle de concert qu'il a posée avec le viewer (GLB de la région, console DJ, images, JSON), avec les flux de radio de sa région de démonstration dans la console DJ ; capture d'écran ajoutée aux documents (« oui »).
- **Fait** : dossier `paquets/salle-concert/` (nom court `concert`, choisi par Klaatou) : `site/concert.glb` (8,7 Mo), `site/console_dj.glb` (0,9 Mo, modèle posé par la zone `s1`), `concert.config.json` (salon `concert`), `concert.zones.json` (six images `fond`, `l1`, `l2`, `r1`, `r2`, `r3`, plus la zone `s1` : modèle solide avec **54 flux de radio**, avec leur pochette, leur lien et leur description), `medias/` (les six images), `concert.about.fr.txt` et `concert.about.en.txt`, `vignette.jpg` (320 × 320, recadrée dans une capture), `regions.json`, `default.json`, `aide.html`, `readme.html` (adapté du paquet `region-simple` : les paragraphes de la maison d'exemple et du panneau `hop` sont remplacés par ceux des tableaux et de la console), `README.txt` FR/EN, lanceurs et scripts de renommage (Windows, Linux, macOS). Le zip fait 9,96 Mo (41 fichiers).
- **Pochettes des radios** : les zones citent `radios/NOM.jpg` (et `.png`, `.webp`) : la page les lit à l'adresse relative à `site/` (`viewer.imageUrl`, sans passer par `medias/`). Le dossier `radios/` n'est pas dans ce lot : Klaatou le copie dans `paquets/salle-concert/site/radios/`. Sans lui, la radio joue et les pochettes manquent.
- **`tests/paquets.py`** passe de deux à trois paquets (`COURT` : nom court de chaque paquet) ; les contrôles propres aux deux premiers (panneau `hop`, panneau d'aide) ne s'appliquent pas à la salle de concert, qui a les siens : six images, un modèle solide dont le fichier est dans `site\`, avec ses radios ; l'arrivée en promenade au point cible. Les lanceurs Windows et Linux des deux premiers paquets citent maintenant les trois zips.
- **Documents** : `README.fr.md` et `README.md` (trois paquets, capture `docs/images/salle_concert.jpg`), `GUIDE`, `VUE_ENSEMBLE` / `OVERVIEW`, `PROCEDURES` § 12, `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES`, `MANUEL` / `MANUAL`, `paquets/README.txt`.
- **Essayé ici** : `tests/paquets.py` : tout passe (les trois paquets, ouverture dans Chromium, lanceurs `sh`, renommage) ; la salle s'ouvre sans erreur, la console DJ se pose sur la scène et la radio apparaît dans la fenêtre d'état (« 01- Country Radio », 10 m / 20 m). Non essayé : le son des flux (pas de réseau dans le bac à sable), l'affichage des pochettes (dossier absent), Edge, Windows. **À compléter par Klaatou** : l'origine et la licence du modèle de la région, de la console et des images, qui ne sont pas indiquées dans le paquet.
- **Fichiers** : `paquets/salle-concert/` (nouveau), `tests/paquets.py`, `paquets/README.txt`, `paquets/galerie-photos/lancer-galerie.ps1` et `.sh`, `paquets/region-simple/lancer-region.ps1` et `.sh`, `docs/images/salle_concert.jpg`, `VERSION`, les documents cités, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 02/12/2026 : trois tests rouges remis au vert : `zone_video`, `samples`, `compress` (lot 1.13.74)

- **Constat** (journaux de la suite complète, 156 tests : 153 verts, 3 rouges) : `zone_video`, `samples` et `compress`.
- **`zone_video`** : c'était mon lot 1.13.73 (panneaux jusqu'à 100 m), que je n'avais pas relancé contre ce test : il attendait encore la borne de 10 m sur 6 m. Le test attend maintenant 100 m sur 100 m et essaie une valeur de 500 m × 150 m pour vérifier le plafond.
- **`samples`** : la clé `pulse` (lot 1.13.68) est écrite par `glb2html.py` mais manquait à `docs/samples/region.config.sample.json`. Ajoutée, à sa place (après `compass`), avec la valeur par défaut `true`.
- **`compress`** : `X.tiles.json` contient `seconds`, la durée de la vue d'ensemble arrondie à 0,1 s (`tools/glb2tiles.py`, entrée de la vue d'ensemble). Deux exécutions sur le même fichier donnent deux durées différentes dès qu'elles franchissent un dixième de seconde : le test comparait l'index octet pour octet et échouait au hasard (déjà noté « instable » dans `REPRISE.md`). Il ignore maintenant ce seul champ, une mesure et non un contenu ; le reste de l'index doit rester identique. Cause lue dans le code, non observée dans la panne : ici le test passait avec gltfpack (installé par npm).
- **Essayé ici** : `zone_video`, `samples` et `compress` verts ; `zone_grand_panneau`, `dist_a_jour` verts. Aucun code de l'outil ne change, `dist\` non plus. Non essayé : retour de la suite complète après ce lot.
- **Fichiers** : `tests/zone_video.py`, `tests/compress.py`, `docs/samples/region.config.sample.json`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 02/12/2026 : panneaux d'image et de vidéo jusqu'à 100 m de large et de haut (lot 1.13.73)

- **Demande de Klaatou** : en posant des images dans le théâtre, la largeur du panneau s'arrêtait à 10 m ; il faut un grand panneau de fond, 20 m peut-être, et la borne devrait aller jusqu'à 50, voire 100.
- **Cause lue** : borne posée au départ sans raison technique, en deux endroits qui doivent rester identiques : `cleanZone` (`src/core.js`, page et viewer) et `clean_zones` (`src/gen_tpl.py`, `glb2html.py`) ramenaient `w` à 10 m au plus et `h` à 6 m au plus. Avec `h` = 0 la hauteur suit l'image et n'était pas bornée.
- **Fait** : pour une zone `image`, `video` ou un tableau de portail, `w` va de 0,1 à 100 m et `h` de 0 à 100 m ; les autres zones (panneaux de texte, etc.) gardent 0,5 à 10 m et 0,3 à 6 m. Manuel (zone image) et référence JSON à jour dans les deux langues.
- **Essayé ici** : nouveau test `zone_grand_panneau` (sur l'ancien code : 6 échecs ; avec le correctif : tout passe, côté Python et côté page) ; `zones_unifiees`, `zone_apercu`, `i18n` et `dist_a_jour` verts ; `verif_trad` : 0 erreur sur les paires modifiées (Python 3.11 pour le patch). Non essayé : l'aspect d'un panneau de 50 m dans une vraie région, Edge, Windows.
- **Fichiers** : `src/core.js`, `src/gen_tpl.py`, `tests/zone_grand_panneau.py`, `VERSION`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG ; `dist\` refait par `python build.py`.

### 02/12/2026 : `verif_trad` : le README ne donne plus d'erreur (lot 1.13.72)

- **Demande de Klaatou** : pourquoi garder une erreur ? Tout lire et corriger sans rien perdre.
- **Cause lue** : la dernière erreur du README (`docs/fr/CONVERTIR_OARS.md` absent) n'était pas une différence de contenu : la table `EQUIV` de `verif_trad.py` ne connaissait pas `CONVERT_OARS.md`, seul document anglais sans équivalent déclaré. Les autres avertissements du README sont des choix de traduction légitimes (liens vers les images de l'autre langue, « walking » pour « promenade », « Tiled regions »).
- **Fait** : `CONVERT_OARS.md` ajouté à `EQUIV`. **Contrôle de non-perte** : les 153 puces retirées de `CHANGELOG.fr.md` au lot 1.13.71 ont toutes leur équivalent dans `CHANGELOG.md` (identique, ou la même puce sans la formule « décidée par Klaatou »).
- **Essayé ici** : `verif_trad` : 0 erreur sur les treize paires (README, CHANGELOG, historiques, manuel, procédures, procédures simples, vue d'ensemble, référence JSON, index, guide, développement, créateurs, convertir les OAR). Non essayé : rien d'autre que le contrôleur ne change ; `dist\` ne change pas.
- **Fichiers** : `verif_trad.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG.

### 02/12/2026 : la paire des deux CHANGELOG passe de 497 erreurs à 0 dans `verif_trad` (lot 1.13.71)

- **Demande de Klaatou** : corriger les 497 erreurs de `verif_trad` sur `CHANGELOG.fr.md` et `CHANGELOG.md`.
- **Cause lue** : (1) 156 puces rédigées en anglais figuraient en double dans `CHANGELOG.fr.md` (anciennes entrées bilingues, d'avant la séparation des deux fichiers) ; (2) dans `CHANGELOG.md`, des codes en ligne qui doivent être identiques dans les deux langues avaient été traduits ou omis (noms de fichiers, options, marqueurs comme `NOM.about.<langue>.txt`) ; (3) les notes de release GitHub gardent leur moitié française dans `CHANGELOG.fr.md`, que l'anglais ne reprend pas ; (4) les entrées `vNN` d'avant la 1.0.0 sont laissées en français dans `CHANGELOG.md`, ce qui faussait le glossaire.
- **Fait** : les 156 puces en double retirées de 76 entrées de `CHANGELOG.fr.md` (leur texte reste dans `CHANGELOG.md`) ; dans `CHANGELOG.md`, les codes remis identiques à l'original : 35 entrées par un script (un code anglais remplacé par le code français correspondant) et 23 corrigées une à une (accents graves ajoutés ou retirés, code ajouté) ; une puce de l'entrée 1.1.0 de `CHANGELOG.fr.md` complétée avec les noms des deux archives. `verif_trad.py` : la moitié française des notes de release (après la ligne `> ---`) n'est plus comparée, les entrées `vNN` sortent du glossaire, et `docs/en/` vaut `docs/fr/` (le README passe de 3 à 1 erreur).
- **Essayé ici** : `verif_trad` : 0 erreur sur les CHANGELOG, les historiques, le manuel, les procédures, les procédures simples, la vue d'ensemble, la référence JSON, l'index, le développement et les créateurs ; README : 1 erreur (au lieu de 3, hors lot). Patch : essai à blanc, application, second lancement refusé (Python 3.11). Non essayé : relecture du sens des entrées corrigées par une personne ; `dist\` ne change pas.
- **Fichiers** : `verif_trad.py`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : les petites parenthèses se voient devant un mur transparent (lot 1.13.70)

- **Constat de Klaatou** : devant le mur d'une salle on ne voyait rien ; seules les images des zones montraient des traces blanches. Sa première explication (contour trop fin) était fausse.
- **Cause** : `renderer.sortObjects = false` (`core.js`) fait ignorer tous les `renderOrder` ; les objets transparents sont dessinés dans l'ordre de la scène, et un mur en matériau transparent (BLEND) dessiné après le sprite le recouvrait. Mesuré ici sous Chrome : mur clair transparent, 0 pixel de différence entre source entendue et non entendue ; la même page avec `sortObjects` à `true`, parenthèses nettes ; mur clair opaque, déjà visibles (le tableau, opaque, les montrait).
- **Fait** : les sprites des parenthèses passent sur la couche 1 de three.js et sont dessinés dans une seconde passe (`overlayRender`), après tout le reste, sans effacer l'image ni la profondeur : celles d'un avatar gardent le test de profondeur (la profondeur n'est pas effacée ; non essayé ici avec un avatar derrière un mur). Même défaut, même correctif pour les étiquettes et les cadres de sélection de l'éditeur de zones (ils comptaient sur `renderOrder = 999`). Non touchés : `renderer.sortObjects` (réglage global, effet non mesuré sur les grosses régions) et le cône du point d'arrivée de l'éditeur (`depthTest: false` aussi ; non vérifié : il sert peut-être de cible de sélection).
- **Essayé ici** : nouveau test `pulse_mur` (mur clair opaque : 129 pixels changés ; mur clair transparent : 0 pixel sur le code précédent, 128 avec le correctif) ; `pulse`, `editeur_cone`, `editeur_labels`, `zone_labels`, `zone_cast`, `zone_apercu`, `zone_audio`, `zone_distance`, `zones_unifiees`, `editeur_video_action`, `smoke`, `i18n`, `renvois` et `dist_a_jour` verts (Python 3.11 pour le patch). Non essayé : Edge, Windows, éditeur de zones à l'écran derrière un mur transparent, avatar derrière un mur.
- **Fichiers** : `src/core.js`, `tests/pulse_mur.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG ; `dist\` refait par `python build.py`.

### 02/12/2026 : cinq chaînes de la page traduites en italien, allemand et espagnol (lot 1.13.69)

- **Demande de Klaatou** : cinq clés de la page ajoutées aux lots 1.13.46 à 1.13.59 n'existaient qu'en français et en anglais ; l'italien, l'allemand et l'espagnol retombaient sur l'anglais pour ces cinq textes.
- **Fait** : `page.sound.poster.fold`, `page.sound.poster.unfold`, `page.sound.stream.open`, `page.diag.radio` et `page.diag.radio.v` sont traduites dans `it.json`, `de.json` et `es.json`, au même endroit que dans `fr.json` (mêmes marqueurs `{0}` à `{5}`). Traduction de Claude, **non relue par des locuteurs natifs** : l'annonce de la prochaine publication demandera une vérification. Aucun changement de code ; les messages `py.*` des outils restent en anglais pour ces langues.
- **Essayé ici** : `i18n`, `v36_lang`, `v36_viewer_lang`, `smoke`, `renvois` et `dist_a_jour` verts (Python 3.11 pour le patch) ; `verif_trad` : 0 erreur sur les historiques, 497 sur la paire des CHANGELOG (inchangé). Non essayé : relecture par des locuteurs natifs, Edge, Windows.
- **Fichiers** : `src/i18n/it.json`, `src/i18n/de.json`, `src/i18n/es.json`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, les deux CHANGELOG ; `dist\` refait par `python build.py`.

### 02/12/2026 : petites parenthèses qui palpitent au-dessus de qui parle (lot 1.13.68)

- **Demande de Klaatou** : comme dans OpenSim, de petites parenthèses qui palpitent au-dessus d'un avatar qui parle, et au-dessus d'une zone flux ou son pour montrer la source que l'on entend, avec un indicateur pour les désactiver.
- **Fait** : « ( ( • ) ) » animé en trois temps, cerclé de noir. Au-dessus d'un visiteur dont la voix est réellement entendue (lien de voix ouvert et son qui passe), au-dessus de son propre avatar en vue à la troisième personne quand il parle, et au-dessus de la zone radio ou musique dont la source joue et se fait entendre (volume non nul). Option du générateur `--pulse` / `--no-pulse` (défaut : activées), reprise dans l'éditeur (case et script), le JSON de configuration (`pulse`) et la référence des options. Pas de case côté visiteur. Pas de parenthèses sur les écrans vidéo.
- **Essayé ici** : nouveau test `pulse` (deux Chromium avec micro simulé : parenthèses chez Ana au-dessus de Ben, au-dessus d'elle-même en vue 3e personne, retirées à la coupure de la voix ; zone entendue puis plus entendue ; `--no-pulse` : rien) ; `voix_page`, `voix_privee`, `voix_proches`, `zone_*`, `live_page`, `presence_*`, `arbitrage_son`, `editeur_*`, `v37`, `i18n`, `dist_a_jour`, `renvois`, `doc_options` verts. Non essayé : Edge, Windows, vrai flux audio (la source entendue est testée par `setHeard`, pas par un vrai flux).
- **Fichiers** : `src/core.js`, `src/template.html`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/*.json`, `tests/pulse.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : un DJ en direct impose son flux à la zone radio (lot 1.13.67)

- **Demande de Klaatou** : un processus DJ qui verrouille un flux pour tout le monde, sur le modèle du micro coupé pendant un DJ en direct.
- **Fait** : le message `live` du serveur porte aussi `urls`, les flux en direct de la zone du visiteur (renvoyé si ces flux changent). Si l'un d'eux est dans la liste des flux de la zone radio, la liste des flux (fenêtres État et Son) se verrouille sur lui : grisée, info-bulle « DJ en direct », choix forcé refusé, message à l'arrivée et à la fin du direct. À la fin, le choix retenu par le visiteur revient (le flux imposé n'est pas enregistré comme son choix). La case Radio décochée est respectée : seul le choix du flux est imposé. Aucun changement à faire dans `zones.json` ni dans `--live`.
- **Essayé ici** : `live_page` complété (liste libre, verrouillée sur le flux direct, choix forcé refusé, bulle, retour dans la zone pendant le direct, choix rétabli à la fin) ; `presence_live` adapté (le message porte `urls`) ; `radio_*`, `zone_*`, `fenetre_son`, `arbitrage_son`, `i18n` verts. Non essayé : Edge, Windows, vrai Icecast.
- **Fichiers** : `src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/live_page.py`, `tests/presence_live.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : zone_apercu adapté au texte des lignes Radio et Musique (lot 1.13.66, tests seulement)

- **Constat** : le job 36 est rouge sur `zone_apercu` (6 contrôles) : le test cherchait `(20 m / 40 m)` avec la parenthèse juste après la portée, alors que la ligne affiche depuis la 1.13.63 `(20 m / 40 m 50%)`.
- **Cause** : en 1.13.63 j'avais adapté `zone_distance` mais pas `zone_apercu`, qui lit le même texte, et je n'avais lancé que les tests liés au son sans lister tous ceux qui lisent ce texte.
- **Fait** : le test cherche `(20 m / 40 m` sans la parenthèse fermante (6 contrôles). Aucun autre test ne lit ce format (recherche sur tous les tests). Aucun fichier du produit ne change.
- **Essayé ici** : tous les tests `zone_*`, `radio_*`, `fenetre_son`, `arbitrage_son`, `bulle_radio` verts.
- **Fichiers** : `tests/zone_apercu.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : voix privée entre deux visiteurs (lot 1.13.65)

- **Demande de Klaatou** : un dialogue vocal privé avec un visiteur (avant, tout visiteur à 30 m ou moins entend le micro).
- **Fait** : fenêtre Voix, section « Voix privée » : bouton « Voix privée » à côté d'un visiteur, invitation avec question Oui / Non chez lui (30 s), réponse aussi depuis la fenêtre. Une fois acceptée : seul le partenaire entend ton micro et tu n'entends que lui, à n'importe quelle distance (voix directe, sans position) ; les autres liens de voix sont fermés et leurs offres ignorées. Fin par bouton, départ du partenaire, voix coupée ou orateur ; refusée pendant un orateur ; refus, occupé et délai de 30 s pris en charge. Signalisation par les messages `rtc` existants (`k: 'pv'`) : **le serveur ne change pas**.
- **Essayé ici** : nouveau test `tests/voix_privee.py` (trois Chromium avec micro simulé, vrai serveur de présence : refus, acceptation, tiers sans lien, tiers refusé car occupé, lien gardé à 80 m, non spatial, retour de la proximité pour les trois), trois passages sur trois ; `voix_page`, `voix_proches`, `i18n`, `dist_a_jour`, `renvois`, `samples` verts. Non essayé : Edge, Windows, vrai micro, mode orateur avec voix privée.
- **Limites** : les autres visiteurs ne sont pas prévenus (ils voient les deux sans lien de voix) ; le muet d'un DJ en direct coupe toujours le micro.
- **Fichiers** : `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/voix_privee.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : le pourcentage de la radio est l'atténuation due à la distance (lot 1.13.64)

- **Constat de Klaatou** : collé à la source, la ligne Radio affichait 37%, alors qu'il attendait 100% autour de la source puis une baisse jusqu'à 0%.
- **Cause** : la 1.13.63 affichait le niveau final (`lvl()`) = distance × curseur Son × gain du flux, donc jamais 100% (le curseur est à 50% par défaut, le flux peut avoir un gain inférieur à 1).
- **Fait** : le pourcentage est l'atténuation due à la distance seule (100% sur la source, 0% en limite de portée). Le niveau envoyé et sa décomposition passent dans la bulle, sur 3 lignes (clés `page.tip.dist.span.vol` pour la radio et `page.tip.dist.span.mus` pour la musique, 5 langues). Rien sur « coupé » : la partie entre parenthèses n'a pas de raison de parler du son coupé.
- **Fichiers** : `src/template.html`, `src/i18n/*.json`, `tests/zone_distance.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : volume envoyé affiché après la distance, avec info-bulle (lot 1.13.63)

- **Demande de Klaatou** : une indication de la puissance sonore à côté de la distance à la radio, `(7 m / 20 m 80%)`, avec une bulle explicative sur la partie entre parenthèses.
- **Fait** : les lignes « Radio » et « Musique » (fenêtres État et Son) ajoutent le **volume réellement envoyé au navigateur** après la portée : curseur Son × éloignement × réglage du flux ; 0% si coupé ou hors de portée. La partie entre parenthèses a une info-bulle (clés `page.tip.dist.span` et `page.tip.dist.span.vol`, 5 langues). La ligne « Vidéo » garde `(distance / portée)` avec une info-bulle sans volume (pas de calcul de volume par distance pour les écrans).
- **Essayé ici** : `zone_distance` complété (volume présent, bulle, volume qui baisse avec la distance), `bulle_radio`, `fenetre_son`, `radio_gain`, `radio_flux_lien`, `arbitrage_son`, `i18n`, `dist_a_jour`, `renvois` verts. Non essayé : Edge, Windows, vrai flux.
- **Fichiers** : `src/template.html`, `src/i18n/*.json`, `tests/zone_distance.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : la fenêtre Voix liste les visiteurs réellement à portée (lot 1.13.62)

- **Constat de Klaatou** : à côté d'un autre avatar, la zone « Visiteurs proches » de la fenêtre Voix ne change jamais et dit « Personne à portée (30 m) ».
- **Cause** : la liste ne montrait que les liens de voix (`peers`), qui n'existent que si les deux visiteurs ont activé la voix. Sans voix active, aucun lien, donc « Personne à portée » même à 2 m.
- **Fait** : `voiceInfo()` renvoie aussi `near` (visiteurs visibles à 30 m ou moins, sans lien de voix) ; la fenêtre les affiche avec « voix inactive » ; « Personne à portée » ne reste que s'il n'y a vraiment personne. La position est émise aussi voix coupée (toutes les 0,4 s en marche) pour que la liste soit à jour. `peers` et la logique des liens ne changent pas. Nouveau test `tests/voix_proches.py` ; `voix_page` inchangé et vert.
- **Essayé ici** : deux Chromium avec micro simulé, vrai serveur de présence. Non essayé : Edge, Windows, vrai micro. La conversation privée à un seul visiteur n'existe pas (la voix reste de proximité) : conception à part.
- **Fichiers** : `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/voix_proches.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : `arbitrage_son` attend le focus au lieu d'un délai fixe (lot 1.13.61)

- **Constat de Klaatou** (sortie de test chez lui) : « la page reprend le focus clavier (E et la marche continuent de marcher) » en échec, `IFRAME`.
- **Cause** : la page reprend le focus clavier à l'événement `load` de l'iframe, puis 4 fois jusqu'à 3 s après (`src/template.html`, `frameOpen`, `back`). Le test donne le focus à l'iframe et ne regarde que 1,5 s plus tard : sur un vrai réseau, le lecteur YouTube charge en plus de 1,5 s, donc aucune reprise n'a encore eu lieu. Dans le bac à sable (sans réseau) l'iframe échoue tout de suite, d'où des passages toujours verts. Reproduit sur l'ancien code (`main`) en retardant de 2,5 s les requêtes vers YouTube : même échec.
- **Fait** : test seulement. `tests/arbitrage_son.py` attend la condition (focus rendu à la page, 10 s au plus) au lieu de 1,5 s fixes. **Le code de la page ne change pas** : rendre le focus à chaque prise de focus de l'iframe empêcherait de saisir du texte dans une page ouverte en fenêtre flottante (formulaire, connexion).
- **Essayé ici** : avec requêtes YouTube retardées de 2,5 s, l'ancien test échoue et le nouveau passe ; sans retard, le test passe. Non essayé : Edge, Windows, vrai lecteur YouTube.
- **Fichiers** : `tests/arbitrage_son.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026 : un clic de modération juste après le rafraîchissement automatique n'est plus perdu (lot 1.13.60)

- **Constat** : job 29 de la CI rouge, `tests/mod_page.py` : « Débannir : le ban disparait » en échec, puis Bob ne pouvait pas revenir (le ban était resté).
- **Cause** : le serveur jette toute demande de modération arrivée moins de 0,3 s après la précédente du même visiteur (`presence_server.py`, erreur `rate`) ; la fenêtre Modération se rafraîchit toute seule toutes les 5 s (`src/template.html`, `setInterval`) : un clic Éjecter, Bannir ou Débannir tombant dans les 0,3 s qui suivent était perdu, avec seulement un toast « rate ». Environ 6 % des clics (0,3 s sur 5 s). Reproduit ici : un rafraîchissement 100 ms avant le clic donne exactement l'échec de la CI.
- **Fait** : les demandes de modération partent au moins 0,4 s l'une après l'autre (file d'attente dans `mAct`) ; le rafraîchissement automatique saute son tour quand une demande est en file ou vient de partir (moins de 1,5 s) ; une demande « liste » ne remet plus à zéro l'action en attente (le toast « fait » n'était plus affiché). Le serveur ne change pas (rien à redéployer).
- **Essayé ici** : `tests/mod_rate.py` (nouveau : le bouton Actualiser est cliqué 100 ms avant Éjecter, Bannir et Débannir ; échoue sur l'ancien code, passe 3 fois sur 3 avec le correctif) ; `tests/mod_page.py` inchangé, passe. Non essayé : Edge, Windows.
- **Fichiers** : `src/template.html`, `tests/mod_rate.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` ; `dist\` refabriqué.

### 02/12/2026 : bulle sur les listes de flux, adresse du flux dans la fenêtre Son (lot 1.13.59)

- **Demande de Klaatou** : (1) la bulle « Flux / Titre / Distance / Case / Liste » ne s'affichait qu'au survol de la ligne « Radio : … », pas au survol de la liste de choix du flux ; (2) en dernière ligne de la description, à côté de la pochette, l'adresse du flux écouté, cliquable, ouverte dans une fenêtre flottante.
- **Cause du (1)** : `radioTip` posait la bulle sur la ligne seule (`lrd.title`, `lrdS.title`) ; les listes `rsSel` et `rsSelS` sont des éléments à part, hors de la ligne. **Fait** : `show()` pose le même texte sur toutes les listes de flux (fenêtres État et Son), mis à jour avec la ligne.
- **Fait pour le (2)** : `#soundPosterLink`, lien souligné (la couleur ne porte rien), tronqué par « … », adresse complète et nom du flux dans l'infobulle ; dernière ligne de la colonne de droite (`#soundPosterTxt`, qui contient la description). Il suit le flux écouté sans recharger la pochette, accompagne la pochette ou la description (jamais seul) et se replie avec elles. Un clic ouvre la fenêtre flottante (une par flux) ; si le cadre est refusé (`http` depuis `https`, `hop:`, même origine que la page) : nouvel onglet ; Ctrl, Maj, Alt ou clic du milieu : laissés au navigateur. **La pochette ne change pas** : son lien reste celui du 3e élément du flux (`link`).
- **Son** : l'iframe ouvert sur l'adresse d'un flux est marqué (`data-stream`) ; tant qu'il est ouvert, la radio et la musique de la page se taisent (`srcFrameOn`), comme pour une fenêtre YouTube ; un geste sur une source (choisir un flux, cocher une case) ferme cette fenêtre (elle ne peut pas être arrêtée de la page, le flux jouerait deux fois). La ligne « son coupé : touche N ou fenêtre flottante » (au lieu de « fenêtre YouTube »).
- **Essayé ici** : `tests/radio_flux_lien.py` (nouveau, échoue sur l'ancien code) ; `radio_desc`, `radio_compte`, `radio_flux`, `radio_pochette`, `zone_pochette`, `fenetre_son`, `zone_frame`, `arbitrage_son` (texte attendu adapté), `bulle_radio`, `i18n`, `v36_lang`. Non essayé : Edge, Windows, **lecture réelle d'un flux Icecast dans la fenêtre flottante** (le test sert un fichier WAV d'une autre origine).
- **Fichiers** : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json` (clé `page.sound.stream.open`, texte de `page.radio.muted` et `page.music.muted`), `tests/radio_flux_lien.py`, `tests/arbitrage_son.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` ; `dist\` refabriqué.

### 02/12/2026 : la question du message privé garde « Oui » et « Non » sur la même ligne (lot 1.13.58)

- **Constat de Klaatou** (capture) : dans « Écrire un message privé à Klaatou ? », « Non » passait sous « Oui ».
- **Cause** : `#mpAsk` partageait avec `#lightAsk` et `#metalAsk` la largeur maximale de 340 px (`src/template.html`, règle `#lightAsk,#metalAsk,#mpAsk`) ; la phrase, qui contient le pseudo, et les deux boutons dépassaient la place disponible (312 px), le navigateur coupait entre les boutons (mesuré dans Chromium ; la coupure tombe ailleurs selon la police).
- **Fait** : largeur maximale de `#mpAsk` portée à 520 px (90 % de la fenêtre au plus) ; les deux boutons sont dans un groupe insécable (`.mpBtns`) : ils restent ensemble même si la phrase passe sur plusieurs lignes (pseudo long, téléphone). `#lightAsk` et `#metalAsk` ne changent pas.
- **Essayé ici** : `tests/mp_question.py` (nouveau : pseudo court, pseudo de 20 caractères, fenêtre de 360 px ; Oui et Non à la même hauteur et dans la boîte, une seule ligne pour un pseudo court, Oui et Non fonctionnent) ; il échoue sur l'ancien CSS. Non essayé : Edge, Windows, police Consolas.
- **Fichiers** : `src/template.html`, `tests/mp_question.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` ; `dist\` refabriqué (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 02/12/2026 : numéro du flux dans le titre de la fenêtre Son et dans la liste des flux (lot 1.13.57)

- **Demande de Klaatou** : le décompte des radios à côté du mot « Radio » dans le titre de la fenêtre Son, avec le flux écouté, et le numéro « 01- » à « xx- » dans la liste des flux.
- **Fait** : titre « Son · Radio (2/4) » (flux écouté / nombre de flux de la zone) quand la zone a plusieurs flux ; un seul flux : « Son · Radio » sans compteur ; il suit le choix du flux (liste de Son ou de l'État) et le changement de zone. Chaque choix des deux listes (fenêtres État et Son) commence par son numéro, « 01- », « 02- »… (au moins deux chiffres, trois à partir de 100 flux). `src/template.html` : `RADIO.sel()`, `RADIO.onSel()` (rappel appelé à chaque mise à jour des listes), titre de `soundP`. Aucune nouvelle chaîne : les fichiers de langue ne changent pas.
- **Essayé ici** : `tests/radio_compte.py` (nouveau : 4, 12, 105 flux, un seul flux, hors zone, choix par les deux listes, retour dans la zone) ; `fenetre_son` et `radio_flux` adaptés aux numéros. Non essayé : Edge, Windows.
- **Fichiers** : `src/template.html`, `tests/radio_compte.py`, `tests/fenetre_son.py`, `tests/radio_flux.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` ; `dist\` refabriqué (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 01/12/2026 : description d'un flux de radio dans la fenêtre Son (lot 1.13.56)

- **Demande de Klaatou** : à côté de la pochette, un petit paragraphe de description du flux, sur plusieurs lignes si besoin.
- **Fait** : nouvelle clé `desc` dans le 3e élément du flux : `["Jazz", "https://ADRESSE/jazz", {"poster": "jazz.webp", "desc": "Jazz 24h/24.\nNouveautés le lundi."}]`. `\n` (écriture JSON) fait un saut de ligne ; 8 lignes et 600 caractères au plus ; texte brut, aucune balise interprétée ; le même texte pour toutes les langues. Nettoyage dans `src/core.js` (`zoneIn`) et en miroir dans `src/gen_tpl.py` (`clean_zones`) : `\r\n` devient `\n`, les autres caractères de contrôle sont retirés, tout ce qui n'est pas du texte ou qui est vide est écarté. Affichage dans `src/template.html` : `#soundPosterDesc` à droite de la pochette, il suit le flux écouté, se replie avec la pochette (bouton de repli) ; un flux sans pochette montre sa description seule.
- **Essayé ici** : `tests/radio_desc.py` (nouveau : nettoyage Python et JavaScript identiques, description qui suit le flux, lignes gardées, balise non interprétée, repli, flux sans pochette). Non essayé : Edge, Windows.
- **Fichiers** : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `tests/radio_desc.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md` ; `dist\` refabriqué (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 01/12/2026 : le job navigateur de la CI devient bloquant (lot 1.13.55)

- **Demande de Klaatou** : rendre bloquant le job `navigateur`, puis lire les journaux au cas par cas s'il échoue. Passages verts relevés : nº 22 (144 sur 144), nº 23 et nº 25 (146 sur 146) ; le nº 24 a été annulé par le push suivant.
- **Fait** (`.github/workflows/ci.yml`) : ligne `continue-on-error: true` retirée du job `navigateur` ; commentaire d'en-tête mis à jour. Un échec de ce job rend maintenant le passage entier rouge (le push n'est pas empêché : aucune règle de protection de branche n'est configurée, à vérifier sur GitHub).
- **Fichiers** : `.github/workflows/ci.yml`, `docs/fr/DEVELOPPEMENT.md` § 7, `docs/fr/HISTORIQUE.md`. Aucun fichier de `dist\` ne change.

### 01/12/2026 : codes en ligne identiques en FR et EN dans les documents (lot 1.13.54)

- **Constat** : `verif_trad.py` donnait 3 erreurs sur le manuel (FR/EN) et 1 sur `REFERENCE_JSON` (FR/EN), présentes depuis le lot 1.13.46 : il n'avait pas été lancé pendant les lots.
- **Fait** : les codes en ligne sont rendus identiques dans les deux langues (exemple `["Jazz Radio", "https://stream", …]` du manuel, commande `python tools\verif_radios.py presence_radios.json NOM.zones.json`, exemple Rock de `REFERENCE_JSON` avec la même entrée `["Pop", "https://ADRESSE/pop"]`). Aucun code ni test touché.
- **Fichiers** : `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`.

### 01/12/2026 : `verif_radios.py` liste les adresses en trop (lot 1.13.53)

- **Demande de Klaatou** : voir aussi les flux du fichier `--radios` qui ne sont pas dans le `NOM.zones.json`.
- **Fait** : après le contrôle, `tools/verif_radios.py` liste sous `[EN TROP]` les adresses du fichier qu'aucune zone donnée n'utilise (dans l'ordre du fichier, sans doublon). C'est une information : elles servent peut-être à une autre région, rien n'est retiré, le code de sortie n'en tient pas compte.
- **Fichiers** : `tools/verif_radios.py`, `tests/verif_radios.py`, manuel § 7 (FR et EN).

### 01/12/2026 : bouton de repli de la pochette à gauche du choix du flux (lot 1.13.52)

- **Demande de Klaatou** : une fois la pochette repliée, le triangle de réouverture doit être tout à gauche du choix des flux.
- **Fait** : replié, le bouton ▸ se place juste avant la liste des flux, sur la même ligne et au même niveau (la liste reste entière : sa largeur maximale tient compte du bouton) ; sans liste (un seul flux, ou une musique), il reste au début de la ligne de la case de lecture. Déplié, il est toujours à droite de la pochette, en haut.
- **Fichiers** : `src/template.html`, `tests/radio_pochette.py`, manuel § 5.19 (FR et EN).

### 01/12/2026 : contrôle du fichier `--radios` (lot 1.13.51)

- **Demande de Klaatou** : un script qui contrôle que le fichier `--radios` du serveur de présence contient bien les flux d'un `NOM.zones.json`, et donne les lignes à ajouter.
- **Fait** : `tools/verif_radios.py` : `python tools\verif_radios.py presence_radios.json NOM.zones.json [AUTRE.zones.json ...]` liste les adresses absentes du fichier (dans l'ordre des zones, sans doublon) et les lignes à coller ; `--ajouter` les écrit à la suite (copie `.bak`, fichier créé s'il manque). Il comprend les trois écritures de la clé `radio` (une adresse, une liste d'adresses, une liste de `[nom, adresse, {...}]`) et la forme `{ "zones": [...] }`. Une adresse qui n'est pas en `http://` ou `https://` est signalée : le serveur l'ignore. Codes de sortie : 0 complet, 1 il manque des adresses, 2 fichier illisible.
- **Correction du journal du lot 1.13.50** : les langues sans le texte du bouton de repli retombent sur l'anglais, puis le français (`src/i18n.js`), et non sur le français seul.
- **Bouton de repli (retouche du lot 1.13.50)** : déplié, il est à droite de la pochette, en haut (`#soundPosterRow`) ; replié, il passe au début de la ligne de la case de lecture, au même niveau, sans ligne vide au-dessus.
- **Diagnostic** : une ligne « Niveau de la radio » donne le niveau envoyé au navigateur et ses facteurs (curseur Son × distance × flux, sons actifs, coupé). Origine : un volume jugé plus bas à chaque relance, dû à la distance à la radio (volume = (1 − distance / portée) × curseur : à 18 m d'une zone de 20 m, 10 %) ; la page ne réduit jamais le curseur (vérifié : valeur et niveau identiques sur 4 rechargements).
- **Fichiers** : `tools/verif_radios.py` (nouveau), `tests/verif_radios.py` (nouveau, sans navigateur), `src/template.html`, `src/i18n/fr.json` et `en.json` (`page.diag.radio`), `tests/radio_pochette.py`, manuel § 5.19 et § 7 (FR et EN).

### 01/12/2026 : replier la pochette de la fenêtre Son (lot 1.13.50)

- **Demande de Klaatou** : pouvoir replier la pochette pour réduire la fenêtre Son en gardant le nom du flux et ses titres.
- **Fait** : un bouton ▾ / ▸ au-dessus de la pochette la replie ou la déplie (texte et `aria-expanded`, pas de couleur seule). Il n'apparaît que lorsqu'une pochette est chargée. L'état est retenu d'une session à l'autre (réglage `posterFold` de `glb2html_visitor`) et reste replié quand on change de flux ou de zone. Les textes des quatre autres langues retombent sur l'anglais (puis le français) tant qu'ils ne sont pas traduits.
- **Fichiers** : `src/template.html`, `src/i18n/fr.json` et `en.json` (`page.sound.poster.fold`, `page.sound.poster.unfold`), `tests/radio_pochette.py`, manuel § 5.19 (FR et EN).

### 01/12/2026 : un volume par flux d'une radio (lot 1.13.49)

- **Demande de Klaatou** : les flux d'une même radio n'ont pas le même volume ; il veut les égaliser.
- **Fait** : le 3e élément d'un flux accepte `"gain"` (de 0,01 à moins de 1, arrondi à 3 décimales) : volume du flux, appliqué en plus du volume de la page. On ne peut que baisser : l'élément audio ne dépasse pas 1, donc le flux le plus fort sert de référence. Un gain de 1 et plus, nul ou qui n'est pas un nombre est écarté. Une normalisation automatique demanderait Web Audio, donc l'en-tête CORS de chaque serveur de flux (sinon le son devient muet) : écartée.
- **Fichiers** : `src/core.js` (`cleanZone`) et son miroir `src/gen_tpl.py` (`clean_zones`), `src/template.html` (`sg()`, volume de la radio), `tests/radio_gain.py` (nouveau : miroir Python et JavaScript, niveau réel de l'élément audio), manuel § 5.19 et `REFERENCE_JSON.md` (FR et EN).

### 01/12/2026 : le groupe Voix de l'aide suit la voix (lot 1.13.48)

- **Constat** : le passage nº 21 de la CI a échoué sur `voix_page` (« l'aide (H) a un groupe Voix quand la voix est disponible »), seul échec sur 144 tests.
- **Cause** : l'aide était construite au départ de la promenade, avant que le serveur de présence annonce la voix ; le groupe Voix n'y entrait que si la voix était déjà disponible à ce moment, et l'aide n'était plus refaite ensuite. Défaut réel de la page (une connexion lente laissait l'aide sans groupe Voix), pas seulement du test. Seule la voix est asynchrone parmi les conditions de l'aide.
- **Fait** : `src/template.html` : toutes les secondes, si la voix devient disponible ou ne l'est plus, l'aide est refaite. `tests/voix_page.py` attend le groupe jusqu'à 8 s au lieu de le lire une fois.

### 01/12/2026 : tests du lot 20 rendus fiables, adresse du lien visible sur la pochette (lot 1.13.47)

- **Demande de Klaatou** : les liens des pochettes ne s'ouvriraient pas sur le bon flux (souvent le premier lien ouvert) ; et le passage 20 de l'intégration continue a échoué sur `lien_image` et `zone_labels`.
- **Diagnostic** : le lien suit bien le flux dans tous les essais (liste de la fenêtre Son, flux à adresse audio identique, 6 flux, nouvel onglet) : `posterTick` relit flux, pochette et lien ensemble. La cause n'est donc pas trouvée dans la page ; hypothèse à vérifier : le site visé mémorise la dernière radio ouverte. L'infobulle de la pochette donne maintenant l'adresse qui sera ouverte.
- **Tests** : `lien_image` et les tests au même filtre ignorent le message externe « Permissions policy violation » de l'iframe YouTube ; l'aide `bulle()` de `bulle_radio`, `radio_memoire` et `zone_labels` n'accepte plus que la bulle de la zone survolée (`dataset.zone`), au lieu de la première bulle affichée.
- **Fichiers** : `src/template.html`, `tests/radio_pochette.py`, `tests/bulle_radio.py`, `tests/radio_memoire.py`, `tests/zone_labels.py`, `tests/lien_image.py`, `tests/double_face.py`, `tests/image_zone.py`, `tests/zone_model.py`.

### 01/12/2026 : une pochette et un lien par flux d'une radio, lien en fenêtre flottante (lot 1.13.46)

- **Demande de Klaatou** : la pochette de la fenêtre Son était celle de la zone, la même pour tous les flux d'une radio ; il veut une pochette (ou un logo) par flux, et pouvoir ouvrir le lien de la pochette dans la fenêtre flottante.
- **Fait** : un flux d'une radio accepte un 3e élément facultatif `{ "poster": "...", "link": "...", "frame": true }` (`["Jazz Radio", "https://flux", {"poster": "jazz.webp", "link": "https://page", "frame": true}]`). La fenêtre Son montre la pochette du **flux écouté** (elle change avec le flux), un clic ouvre son lien, dans la fenêtre flottante si `frame` (titre de la fenêtre = nom du flux), sinon dans un nouvel onglet. Ce qui manque au flux vient de la zone (`poster`, sinon l'image du tableau ; `posterLink`). Nouvelle clé de zone **`posterFrame`** (radio et musique, interne `pframe`) : le lien de la pochette de la zone s'ouvre dans la fenêtre flottante ; sans lien, elle est ignorée (comme `frame` d'un flux sans `link`). Les anciens fichiers ne changent pas.
- **Fichiers** : `src/core.js` (`cleanZone` : 3e élément des flux et `pframe` ; `zoneIn`, `zoneOut`, clés de zone) et son miroir `src/gen_tpl.py` (`clean_zones`, `zone_in`, `zone_out`) ; `src/template.html` (`posterTick` lit le flux écouté, `pstGo` ouvre la fenêtre flottante par `zoneFrame`, qui est `frameOpen` rendu accessible à la fenêtre Son ; une fenêtre par lien) ; `src/viewer_tpl.html` (case « Ouvrir dans une fenêtre flottante de la page » pour la radio et la musique ; changer l'adresse du premier flux garde maintenant son 3e élément : l'ancienne écriture le perdait).
- **Limites** : le viewer ne propose pas de champs de pochette par flux (à écrire à la main dans `NOM.zones.json`) ; la musique garde une pochette par zone ; une page qui refuse l'affichage dans un cadre reste vide dans la fenêtre (le bouton ↗ l'ouvre dans un onglet), et une adresse de la même origine que la page ou en `http` depuis une page `https` s'ouvre toujours dans un onglet (règle existante de `frame`). **Non essayé ici** : un site réel (jazzradio.fr) dans la fenêtre ; Edge, Windows.
- **Essayé ici** : nouveau test `tests/radio_pochette.py` (Chromium, liens servis en local sur une autre origine) : la pochette suit le flux (quatre flux), le lien d'un flux s'ouvre en fenêtre flottante ou en onglet, un seul cadre à la fois et un par lien, un flux sans pochette garde celle de la zone, `posterFrame` de la zone, miroirs Python et JavaScript identiques sur les mêmes cas, aller-retour `zone_out` puis `zone_in`, éditeur du viewer qui garde le 3e élément ; tests de la famille relancés (`zone_pochette`, `zones_unifiees`, `zone_cast`, `radio_flux`, `radio_memoire`, `bulle_radio`, `zone_labels`, `fenetre_son`, `editeur_labels`, `editeur_cone`, `samples`, `i18n`, `renvois`, `dist_a_jour`).
- **Documents** : `MANUEL.md` § 5.19 et § 5.20, `REFERENCE_JSON.md` (clés `radio` et `posterFrame`, exemple), exemple `region.zones.sample.json` (2e flux de `dance-floor`) et `docs/samples/README`.
- **Reste à mettre à jour** : relire le job navigateur du passage suivant.

### 01/12/2026 : `bulle_radio` : la bulle attend de s'afficher (lot 1.13.45)

- **Constaté** par Klaatou sur l'onglet Actions : le job navigateur du passage #18 (`1eda19a`) a 142 tests réussis sur 143 ; l'échec est `bulle_radio`, première vérification (vue globale, zone `salle`) : aucune bulle (`None`) ; les cinq suivantes passent (`tests_logs\bulle_radio.log`). Klaatou voit la bulle « Flux : … » s'ouvrir normalement dans sa vraie page : le défaut est dans le test, pas dans la page.
- **Cause probable, non reproduite** : le test lit la place du cône (`getCones`), puis survole deux fois à 150 ms d'écart. La boucle de rendu redimensionne le cône à chaque image (`coneScaleTick`, `src/core.js:2442` ; appelé en `src/core.js:3455`, dans le rendu) : sur un runner lent (rendu logiciel), la première image n'est pas passée quand le test lit la place, le cône change de taille et de hauteur après, et le survol tombe à côté. Le survol compte sur `zoneFromClick` (`src/core.js:3256`) qui ne retient que ce que le rayon touche.
- **Fait** (tests seulement) : l'aide `bulle` de `tests/bulle_radio.py`, `tests/radio_memoire.py` (le survol écrit à la main plus bas y passe aussi) et `tests/zone_labels.py` relit la place du cône et survole de nouveau jusqu'à ce que la bulle s'affiche, 5 s au plus. Elles gardent leur sens : une bulle qui ne vient jamais donne toujours `None` et le test échoue.
- **Essayé ici** : les trois tests passent. `bulle_radio` lancé six fois en parallèle sous charge processeur : aucun échec, donc l'échec du runner n'a pas été reproduit. Panne simulée (le premier `getCones` renvoie une place décalée de 300 px) : l'ancien test échoue comme sur le runner (`None`), le nouveau passe ; avec une bulle qui ne vient jamais le nouveau échoue après 5 s.
- **Reste à mettre à jour** : relire le job navigateur du passage suivant.

### 01/12/2026 : CI : un push annule le passage en cours (lot 1.13.44)

- **Constaté** : Klaatou arrête à la main les passages en cours quand il enchaîne les lots (45 min par passage du job navigateur).
- **Fait** (`.github/workflows/ci.yml`) : bloc `concurrency` (groupe `ci-${{ github.ref }}`, `cancel-in-progress: true`) : un nouveau push sur la même branche, ou un passage lancé à la main sur elle, annule le passage en cours. Les passages d'une demande de fusion forment un groupe à part. Le job navigateur reste non bloquant (`continue-on-error: true`) : il passera bloquant quand il aura été vert sur plusieurs passages de suite (décision de Klaatou).
- **Pas essayé ici** : une exécution de GitHub Actions (le fichier est vérifié comme YAML seulement) ; le premier push qui suit montrera l'annulation.
- **À savoir** : un passage annulé n'a pas de résultat ni de journaux complets ; relire le suivant.

### 01/12/2026 : documents du diaporama et du PNG transparent (lot 1.13.43)

- **Fait** (documents seulement) : `MANUEL.md` § 5.24 (écrire la zone, liste `diaporama.json` et `--image-list`, réglages, même image pour tous et sa limite d'horloge, chargement, formes, limites, essayé et non essayé) et § 5.11 (PNG transparent de la 1.13.41, renvoi au diaporama, nouveaux tests) ; `REFERENCE_JSON.md` : clés `imageFolder`, `every`, `fade`, `shuffle`, `tracks` aussi pour `image` ; `INDEX.md` : une ligne.
- **Vérifié ici** : une zone de diaporama modifiée dans l'éditeur du viewer (largeur changée) garde `imageFolder`, `tracks`, `every`, `fade` et `shuffle` à l'enregistrement.

### 01/12/2026 : diaporama d'une zone `image` (lot 1.13.42)

- **Demandé** par Klaatou : faire défiler les images d'un dossier (`./medias/1`) sur un tableau, avec le même affichage, dans la même séquence, pour tous les visiteurs, quelle que soit leur position.
- **Format de fichier de zones** : `{ "image": "", "imageFolder": "1", "every": 8, "fade": 1, "shuffle": false }` ; `tracks` (liste de noms) facultatif, sinon `DOSSIER/diaporama.json` (même recherche que les zones `audio` et `video` : `medias/DOSSIER/` puis `DOSSIER/`). Valeurs par défaut : 8 s par image, fondu de 1 s, ordre de la liste ; `every` 1 à 3600, `fade` 0 à 30 (plafonné à `every`). Ancien format interne : `folder`, `tracks`, `every`, `fade`, `shuffle` sur une zone `image`.
- **Synchronisation** (`src/core.js`, `imagePlane`, `slideTick`) : l'image affichée se déduit de l'horloge UTC du visiteur : numéro = partie entière de (heure / `every`) modulo le nombre d'images ; le fondu occupe les `fade` dernières secondes. Aucun serveur, aucune position : deux visiteurs voient la même image au même instant, à l'écart de leurs horloges près (une horloge mal réglée de quelques secondes décale d'autant). `shuffle` : ordre mélangé déterminé par l'identifiant de la zone et le nombre d'images, donc identique pour tous.
- **Chargement** : seules l'image courante et la suivante sont chargées, les autres sont libérées ; un tableau hors du champ de la caméra ne travaille pas. Titre : texte après le premier tiret du nom de fichier (pas de fichier `NOM.txt` en diaporama). Les GIF y sont affichés fixes (première image). Le bord des PNG transparents est traité comme en 1.13.41. Avec `prefers-reduced-motion`, pas de fondu.
- **`--image-list FOLDER`** (`glb2html.py`) : écrit `FOLDER/diaporama.json` avec les images du dossier (jpg, jpeg, png, webp, gif, avif), ordre naturel.
- **Miroirs** : `zone_in` / `zone_out` / `clean_zones` (Python) et `zoneIn` / `zoneOut` / `cleanZone` (JavaScript) ; `zones_unifiees` et `zone_video_liste` vérifient l'identité des deux côtés (ce dernier attendait qu'une image n'ait ni `folder` ni `tracks`, ce n'est plus vrai).
- **Essayé ici** : nouveau test `tests/image_diaporama.py` (six images unies, `Date.now` piloté) : couleur au centre pour les six images et le retour à la première, chez deux visiteurs placés différemment ; fondu à mi-parcours ; ordre mélangé identique chez les deux ; deux images seulement demandées au départ ; titre ; `--image-list`. Dans l'autre sens, un index qui dépend de la position du visiteur fait échouer le test.
- **Aussi** : `chat_replie` (échec du passage #13 sur le runner : « chat déplié par défaut ») lisait l'état après une pause fixe de 1,2 s alors que la page remet le bloc à jour toutes les secondes ; il attend maintenant le chat jusqu'à 5 s. Même famille que `v41` (1.13.40).
- **Pas encore** : champs du diaporama dans l'éditeur de zones du viewer ; pages du manuel (après validation de Klaatou).

### 01/12/2026 : PNG transparent : plus de liseré coloré au bord (lot 1.13.41)

- **Constaté** : une image à fond transparent (zone `image`) montrait un liseré à la frontière entre la partie transparente et la partie opaque. Cause : la couleur cachée des pixels d'alpha 0 (rouge, blanc, noir selon le logiciel de dessin) était mélangée à celle des pixels voisins par le filtrage linéaire de la carte graphique.
- **Fait** (`src/core.js`, chargement des images d'une zone `image`) : si l'image contient des pixels d'alpha 0, leur couleur est remplacée par celle du pixel opaque voisin (6 passes, soit jusqu'à 6 pixels) ; l'alpha n'est pas modifié. Une image sans pixel d'alpha 0 est chargée comme avant. Les GIF animés ne sont pas concernés.
- **Essayé ici** : nouveau test `tests/image_png_alpha.py` (PNG de 16 x 4 pixels : bande transparente à pixels rouges, bande de la couleur du ciel, bande bleue, bande noire à 50 %) : écart au ciel sur la frontière 95 avant, 0 après ; les tests `image_*`, `lien_image`, `gif_anim` et `gif_decode` passent.
- **Limite** : un PNG semi-transparent (ombre douce) garde le mélange normal ; seule la couleur des pixels totalement transparents est corrigée. Une marge de 6 pixels suffit pour les agrandissements courants ; au-delà, un halo reste possible sur une image très agrandie.

### 01/12/2026 : `v41` : attente du repli de l'aide au lieu d'une attente fixe (lot 1.13.40)

- **Constaté** par Klaatou sur l'onglet Actions : le job navigateur du passage #10 (`c24b0e4`) a 139 tests réussis sur 140 ; l'échec est `v41` : « un clic à la souris replie (après 250 ms), un clic au clavier déplie aussitôt (False, False) » (`tests_logs\v41.log`), alors que le passage #8 était vert.
- **Cause probable, non reproduite** : la page replie le titre 250 ms après un clic à la souris (`src/template.html`, clic sur le titre : le délai évite qu'un double-clic replie). Le test lisait l'état après une attente fixe de 350 ms ; sur un runner lent (rendu logiciel) le minuteur peut tarder au-delà. Même famille que `v33` (lot 1.13.32). `v41` passe ici (7 fois sur 7, dont 4 sous forte charge) : la cause n'est pas prouvée.
- **Fait** (`tests/v41.py` seulement) : le test attend le repli jusqu'à 3 s au lieu de 350 ms ; il vérifie toujours que le repli n'est pas immédiat (état lu juste après le clic) et qu'un clic au clavier déplie aussitôt.
- **Essayé ici** : `tests/v41.py` passe ; dans le sens opposé, avec un repli synchrone (sans minuteur) le test échoue comme l'ancien, avec un repli qui n'arrive jamais il échoue, et avec un repli retardé à 1,5 s l'ancien test échoue et le nouveau passe. Limite connue, inchangée : un minuteur à 0 ms n'est distingué ni par l'ancien ni par le nouveau test.
- **Reste à mettre à jour** : relire le job navigateur du passage suivant ; le rendre bloquant seulement quand il est vert de façon stable.

### 01/12/2026 : renvois du manuel : numéros de section en double et renvois morts (lot 1.13.39)

- **Demande** (Klaatou) : corriger les erreurs de renvois signalées au lot 1.13.38.
- **Cause** : le lot 1.13.15 (voix) a numéroté sa section « 7.60 » alors que « 7.60 Quand WebGL est indisponible » existait ; tous les renvois « § 7.60 » à la voix visaient donc deux titres. Trois autres renvois visaient un titre inexistant (`PROCEDURES_SIMPLES.md` § 5.5 et `PROCEDURES.md` § 5.5, qui n'ont pas de § 5.5 ; `ETUDE_MEGAREGION.md` : « manuel § 27.6 », numéro de l'ancien plan du manuel) et l'étude avait deux « ## 7 ».
- **Fait** (documents seulement ; `dist\` ne change pas) : « Voix entre visiteurs » devient **§ 7.67** et « Modération » **§ 7.68** (l'ordre du fichier est gardé) ; tous les renvois de `MANUEL.md`, `MANUAL.md`, `PROCEDURES.md`, `CREATEURS.md`, des deux README et des deux historiques sont suivis (WebGL reste au § 7.60) ; `PROCEDURES_SIMPLES.md` § 5 et `PROCEDURES.md` § 5 au lieu de § 5.5 ; `ETUDE_MEGAREGION.md` : `REFERENCE_JSON.md` § 11.6, et le second « 7 » devient « 9 ».
- **Classe entière du défaut** : nouveau test `tests/renvois.py` (aucune dépendance, tourne dans le job rapide du CI) : refuse un titre numéroté en double et un renvoi « FICHIER.md § N » ou « manuel § N » vers un titre inexistant, dans les README et `docs/` (hors historiques, qui suivent l'ancien plan).
- **Pas touché** : les anciennes entrées de ce journal et de `REPRISE.md` gardent le numéro de leur époque (« § 7.60 » y désigne la voix, « § 7.67 » la modération) ; `REPRISE.md` est remis à jour à la reprise.
- **Essayé ici** : le test échoue sur `main` (8 constats) et passe après le patch ; `verif_trad` sur les paires modifiées ; `tests/readme_liens.py`.

### 01/12/2026 : documents en retard : fenêtre Voix, salons partagés du scan, curseur `modelLazy`, CI, historiques (lot 1.13.38)

- **Demande** (Klaatou) : rattraper les documents en retard avant une prochaine publication.
- **Fait** (documents seulement, aucun comportement ; `dist\` ne change pas) : manuel § 7.60 (la touche X et le bouton Parler décochent le micro continu, bouton noirci, bulles, rond noir de l'onglet, champ de clé masqué par CSS, fenêtre Modération sous Voix : lots 1.13.26 et 1.13.27) ; manuel § 9.10 et `PROCEDURES_SIMPLES.md` § 4 (avertissement des salons partagés du scan : lot 1.13.31) ; manuel § 5.23 et `REFERENCE_JSON.md` (le curseur du viewer règle `modelLazy` du script et du zip exportés : lot 1.13.29) ; `DEVELOPPEMENT.md` § 7 nouveau (intégration continue : lots 1.13.28 et 1.13.32) ; `HISTORIQUE.md` et `HISTORY.md` : lots 1.13.26 à 1.13.38 ; tout en français et en anglais.
- **Lu dans le code avant d'écrire** : `src/viewer_tpl.html` (curseur `modelLazy` dans la section Promenade, valeur exportée dans le script et le zip, aucun chargement à la demande dans le viewer), `src/i18n/fr.json` (`py.glb2html.scan.dup`), `.github/workflows/ci.yml` (deux jobs, délais, pas de groupe `concurrency`).
- **Constaté, pas touché** : le manuel a deux sections numérotées 7.60 (« Quand WebGL est indisponible » et « Voix entre visiteurs ») ; les renvois « § 7.60 » à la voix sont donc ambigus. À renuméroter dans un lot à part (il faut corriger tous les renvois).
- **Reste à mettre à jour** : `REPRISE.md` (à la reprise) ; mise à jour du serveur de présence de la VM (1.13.24, voir `REPRISE.md` § 2.2).

### 01/12/2026 : l'interface en espagnol (lot 1.13.37)

- **Demande** (Klaatou) : même chose que pour l'italien et l'allemand, en espagnol.
- **Fait** : nouveau fichier `src/i18n/es.json` (**1164 clés** de la page, du viewer et de la carte, `_name` : « Español »), sans aucun changement de code ; `dist\` est reconstruit : la langue apparaît dans le réglage « Langue / Language » et Auto la choisit pour une locale `es-*`. Tutoiement (« tú »), comme le manuel. Les messages des outils Python (`py.*`) ne sont pas traduits : ils restent en anglais pour l'espagnol (repli prévu).
- **Traduction non relue par un locuteur espagnol** : faite par Claude ; vocabulaire homogène (cartel, portal, objetivo, caminar, sala, tesela, región…), marqueurs `{0}`, `{1}` identiques au français pour chaque clé, options (`--compass`…), noms de fichiers et `<page>` conservés. Toute correction se fait directement dans `es.json`.
- **Tests** : aucun changement (les cas « langue indisponible » utilisent le japonais et le portugais).
- **Documents** : manuel § 7.49 à § 7.51 (français et anglais), les deux README, `VUE_ENSEMBLE.md` et `OVERVIEW.md` citent maintenant l'espagnol.
- **Essayé ici** : `tests/i18n.py`, `v36_lang`, `v36_viewer_lang`, `doc_options`, `dist_a_jour` ; fabrication de `dist\` ; page, viewer et fenêtres ouverts en `#lang=es` dans Chrome. Non testé sous Windows ni sous Edge.

### 01/12/2026 : l'interface en allemand (lot 1.13.36)

- **Demande** (Klaatou) : même chose que pour l'italien (lot 1.13.34), en allemand.
- **Fait** : nouveau fichier `src/i18n/de.json` (**1164 clés** de la page, du viewer et de la carte, `_name` : « Deutsch »), sans aucun changement de code ; `dist\` est reconstruit : la langue apparaît dans le réglage « Langue / Language » et Auto la choisit pour une locale `de-*`. Tutoiement (« du »), comme le manuel. Les messages des outils Python (`py.*`) ne sont pas traduits : ils restent en anglais pour l'allemand (repli prévu).
- **Traduction non relue par un locuteur allemand** : faite par Claude ; vocabulaire homogène (Schild, Portal, Ziel, Gehen, Raum, Kachel, Region…), marqueurs `{0}`, `{1}` identiques au français pour chaque clé, options (`--compass`…), noms de fichiers et `<page>` conservés. Toute correction se fait directement dans `de.json`.
- **Tests** : `tests/v36_lang.py` prenait l'allemand et l'espagnol pour des langues indisponibles (cas « Auto ») ; il prend maintenant le japonais et le portugais, qui n'existeront pas.
- **Documents** : manuel § 7.49 à § 7.51 (français et anglais), les deux README, `VUE_ENSEMBLE.md` et `OVERVIEW.md` citent maintenant l'allemand (texte du lot 1.13.35).
- **Essayé ici** : `tests/i18n.py`, `v36_lang`, `v36_viewer_lang`, `doc_options`, `dist_a_jour` ; fabrication de `dist\` ; page, viewer et fenêtres ouverts en `#lang=de` dans Chrome (contrôle de la mise en page, l'allemand étant plus long). Non testé sous Windows ni sous Edge.
- **Reste à faire** : l'espagnol (lot suivant).

### 01/12/2026 : documents du lot 1.13.34 (lot 1.13.35)

- **Fait** (documents et un commentaire, aucun comportement) : manuel § 7.49 (l'italien existe, traduction non relue ; `#lang=it`), § 7.50 (les outils Python restent en français et en anglais : pour l'italien ils affichent l'anglais) et § 7.51 (une langue peut être partielle ; ce que contrôle `tests/i18n.py` pour le français et l'anglais, et pour les autres langues), en français et en anglais ; `README.fr.md` et `README.md` (phrase d'introduction et section « Langue ») ; `VUE_ENSEMBLE.md` et `OVERVIEW.md` ; le commentaire de `src/i18n.js` renvoyait au « § 21.9 » du manuel, qui n'existe pas : c'est le § 7.51 (`dist\` change donc au prochain `build.py`).
- **Pas touché** : `HISTORIQUE.md` et `HISTORY.md` (arrêtés avant ces lots, voir leur en-tête) ; le CHANGELOG fait foi.

### 01/12/2026 : l'interface en italien (lot 1.13.34)

- **Demande** (Klaatou) : un utilisateur d'une grille OpenSim veut passer ses régions en web 3D et avait commencé une traduction italienne très partielle ; l'italien est ajouté d'office, puis l'espagnol et l'allemand dans des lots séparés. Les contacts avec cet utilisateur étant épisodiques, la traduction est refaite entièrement.
- **Fait** : nouveau fichier `src/i18n/it.json` (**1164 clés** de la page, du viewer et de la carte, `_name` : « Italiano »), sans aucun changement de code (voir le manuel § 7.51) ; `dist\` est reconstruit : la langue apparaît dans le réglage « Langue / Language » et Auto la choisit pour une locale `it-*`. Les messages des outils Python (`py.*`) ne sont pas encore traduits : ils restent en anglais pour l'italien (repli prévu).
- **Traduction non relue par un locuteur de langue italienne** : faite par Claude, vocabulaire homogène (cartello, portale, bersaglio, cammino, stanza, regione…), marqueurs `{0}`, `{1}` identiques au français pour chaque clé. À faire relire par l'utilisateur italien ; toute correction se fait directement dans `it.json`.
- **Tests** : `tests/v36_lang.py` et `tests/v36_viewer_lang.py` attendaient une liste de langues figée (Auto, English, Français) ; ils lisent maintenant les fichiers de `src/i18n/`, une langue de plus ne les casse plus.
- **Essayé ici** : `tests/i18n.py`, `v36`, `v36_lang`, `v36_viewer_lang`, `tools_lang` ; fabrication de `dist\` ; page ouverte en `#lang=it` dans Chrome (contrôle visuel de la mise en page). Non testé sous Windows ni sous Edge.
- **Reste à mettre à jour** : le manuel § 7.49 à § 7.51 (« mêmes clés » dans `tests/i18n.py`) et la liste des langues dans le README et les procédures (documents du lot suivant) ; l'espagnol et l'allemand.

### 01/12/2026 : `tests/i18n.py` : une langue autre que le français et l'anglais peut être incomplète (lot 1.13.33)

- **Demande** (Klaatou) : un utilisateur a commencé une traduction italienne partielle, et l'ajout de l'italien, de l'espagnol et de l'allemand est décidé. Jusqu'ici le test exigeait pour chaque langue exactement les mêmes clés que le français ; un `it.json` partiel aurait fait échouer le job `rapide` de la CI (bloquant), et chaque lot ajoutant des clés aurait obligé à mettre toutes les langues à jour en même temps.
- **Fait** (`tests/i18n.py` seulement, aucun code de page ni d'outil) : le français et l'anglais restent complets et identiques. Une autre langue doit avoir `_name`, aucune valeur vide, **aucune clé inconnue du français** (sauf les formes de pluriel `.zero`, `.two`, `.few`, `.many` d'une paire `.one` / `.other`) et **les mêmes marqueurs** `{0}`, `{1}`… que le français pour chaque clé qu'elle traduit ; les clés manquantes ne sont pas une erreur (l'anglais, puis le français, les remplacent à l'exécution : `src/i18n.js`, `src/i18n_py.py`). Le test affiche une ligne `[INFO]` avec la part traduite.
- **Essayé ici** : sans autre langue (inchangé) ; avec un `it.json` partiel valide (passe) ; avec une clé inconnue, un marqueur faux, une valeur vide, un `_name` manquant (chacun échoue) ; fabrication de `dist\` avec ce fichier. Non testé sous Windows.
- **Reste à mettre à jour** : le manuel § 7.51 (français et anglais) dit encore que `tests/i18n.py` vérifie les « mêmes clés » ; à corriger avec les documents du lot de l'italien.

### 30/11/2026 : CI : `v33` indépendant de la lenteur de la machine, délai du job navigateur porté à 600 s (lot 1.13.32)

- **Trouvé par** le deuxième passage du job navigateur (CI nº 4, 30/11/2026) : 138 tests sur 140 réussis ; `v33` arrêté à 300 s après un échec (section 5 ter, « vol vers une tuile pas prête » : l'avatar s'arrête bien au bord, x 419,20 pour une limite de 420,0, mais `waiting` est faux) ; `chat_replie` (« chat déplié par défaut ») en échec.
- **Reproduit ici** (Chrome, processeur saturé par six boucles sur deux cœurs) : `v33` donne exactement les mêmes valeurs (419,2 ; 420,0 ; faux) et dure 391 s ; sans charge il passe.
- **Cause** (`src/core.js`, `tilesStatus`) : un pas de marche bloqué par une tuile manquante pose `TL.waitT` (`markWait`) et `waiting` ne reste vrai que 600 ms (`now - TL.waitT < 600`, temps réel). Le test lisait `tilesState()` dans un second appel après la marche : sur une machine lente l'aller-retour dépassait 600 ms. Le comportement de la page est correct.
- **Fait** : `tests/v33.py` lit `waiting` dans le même appel que la marche. `.github/workflows/ci.yml` : `--delai 600` au lieu de 300 (`v33` dépasse 300 s sur une machine chargée). Aucun fichier de `dist\`.
- **Non résolu** : `chat_replie` ne se reproduit pas ici (6 passages sur 6, charge comprise) et avait passé au premier passage de la CI ; cause inconnue, à surveiller au prochain passage. Les autres tests qui lisent `waiting` (`tuiles`, `v31`) le font avec une tuile en attente (`TL.pending`), sans la fenêtre de 600 ms.
- **Reste à mettre à jour** : relire le prochain passage du job navigateur.

### 30/11/2026 : `--scan-sites` : deux configs de même salon ne s'écrasent plus la fiche (lot 1.13.31)

- **Trouvé par** Klaatou en ajoutant une région à sa carte : `--scan-sites --prune-missing` voulait retirer la fiche de la nouvelle région, et deux autres fiches affichaient une « mise à jour » de leur adresse à chaque scan, en double.
- **Cause** (`src/gen_tpl.py`, `scan_sites`) : une fiche est reconnue d'abord par son `room`. Deux `NOM.config.json` de même `room` (config copié d'une autre région sans changer le salon, ancien dossier gardé) se rattachaient à la même fiche et lui réécrivaient chacun leur `url` (et `thumb`) à tour de rôle ; la fiche de la région copiée n'était jamais vue, donc retirée par `--prune-missing`.
- **Fait** : le scan signale sur la sortie d'erreur les configs qui partagent un `room` et les laisse de côté : leur fiche n'est ni ajoutée, ni modifiée, ni retirée (même avec `--prune-missing`). Dès que chaque région a son salon, le scan reprend normalement. Texte `py.glb2html.scan.dup` (français et anglais). `register_region` (`--register`) n'est pas touché : il met à jour par salon par conception.
- **Essayé ici** : `tests/v49.py`, nouvelle section 4 (deux salons partagés, fiche intacte, rien retiré, deuxième passage sans changement, sens inverse). Non testé sous Windows.
- **Reste à mettre à jour** : le manuel et les procédures (`--scan-sites`) ne mentionnent pas encore cet avertissement ; `python build.py` change `dist\glb2html.py` et `dist\glb-viewer.html` (qui embarque `glb2html.py`).

### 30/11/2026 : trois tests périmés remis d'équerre : `samples`, `v36_lang`, `v37` (lot 1.13.30)

- **Trouvé par** l'intégration continue (premier passage du job navigateur, 30/11/2026) ; aucun code de la page ni d'outil ne change, aucun fichier de `dist\`.
- **`tests/samples.py`** : l'exemple `presence_bans.sample.json` contient 3 bannissements depuis la 1.13.25 (entrée avec `room`) ; le test en attendait 2. Corrigé à 3.
- **`tests/v36_lang.py`** : la page est bien en français, mais le titre de groupe de l'aide s'affiche en capitales (`.grp b.gt{text-transform:uppercase}`, `template.html:211`) et `innerText` le rend ainsi (« DÉPLACEMENT ») ; le test cherchait « Déplacement ». Comparaison faite sans tenir compte de la casse.
- **`tests/v37.py`** : à 260 px de large l'aide a besoin de 1036 px de haut et en dispose de 878 (`max-height` de `#walkHint`, `overflow:auto`, mesuré dans Chromium sous Linux) : elle défile, comme prévu par le CSS. Le test exigeait l'absence de barre de défilement ; il accepte maintenant le défilement quand la hauteur maximale est atteinte. Cause probable de l'écart : la police monospace de Linux est plus large que Consolas (non testé sous Windows ici). Le groupe « Voix » (118 px) n'est pas seul en cause : sans lui le contenu ferait encore 918 px.
- **Reste à mettre à jour** : lire le prochain passage de l'intégration continue ; passer le job navigateur en bloquant quand il est vert.

### 30/11/2026 : viewer : `modelLazy` (--model-lazy) oublié depuis la 1.12.39, script exporté qui plantait (lot 1.13.29)

- **Trouvé par** l'intégration continue (premier passage du job navigateur, 30/11/2026) : `tests/v23.py` et `tests/modulaire.py` (clés de config du .zip du viewer différentes de celles du script, écart `modelLazy`), `tests/v33.py` (le script exporté par le viewer plante : `NameError: name 'MODEL_LAZY' is not defined`).
- **Cause** (`src/viewer_tpl.html`) : le lot 1.12.39 a ajouté `modelLazy` à `glb2html.py` (`build_cfg`, `--model-lazy`, constante `MODEL_LAZY`) sans le reporter dans le viewer : ni valeur par défaut, ni config du .zip, ni constante du script exporté, ni ligne de commande, ni bouton Réinitialiser, ni mémorisation des réglages, ni ligne de l'éditeur. Le script exporté appelait `build_cfg(model_lazy=MODEL_LAZY)` avec une constante jamais écrite.
- **Fait** : `modelLazy` (150 par défaut, de 0 à 500) ajouté à chacun de ces endroits, avec la ligne « Distance de chargement des modèles de zone » dans l'éditeur (français et anglais). Dans le viewer lui-même la valeur n'a pas d'effet à l'écran (`core.js` charge tous les modèles quand l'éditeur de zones est ouvert) ; elle sert aux fichiers exportés.
- **Reste à mettre à jour** : `python build.py` change `dist\glb-viewer.html` ; `REFERENCE_JSON.md` et le manuel § 5.21 ne disent pas encore que le viewer règle `modelLazy` ; les trois tests périmés relevés par le même passage (`samples`, `v36_lang`, `v37`) sont à traiter dans un lot à part.

### 30/11/2026 : intégration continue GitHub Actions (lot 1.13.28)

- **Demande** (Klaatou) : après l'audit de sécurité des dépôts, ajouter une intégration continue : les tests existaient mais ne protégeaient `main` que s'ils étaient lancés à la main.
- **Fait** : nouveau fichier `.github/workflows/ci.yml`, lancé à chaque push sur `main`, à chaque demande de fusion et à la demande. Job **rapide** (bloquant) : `python build.py`, `tests/dist_a_jour.py` (échoue si `dist\` n'est pas à jour), puis les tests qui n'utilisent pas `playwright`. Job **navigateur** (non bloquant, `continue-on-error`, jusqu'au premier passage réel relu) : Chromium sans tête, ffmpeg, `tests/tout.py --sauf "^gui$"`, journaux de `tests_logs\` gardés comme pièce jointe du passage. Python 3.11.
- **Mesuré ici** : sur Linux, 41 des 47 tests sans navigateur passent ; les 6 autres échouent parce que le bac à sable ne peut pas télécharger three.js (jsDelivr refusé). Tests avec navigateur : non mesurés ici. **Le workflow lui-même n'a pas pu être essayé ici** (GitHub Actions n'y tourne pas) : seule la syntaxe YAML est vérifiée.
- **Reste à mettre à jour** : lire le premier passage sur GitHub (onglet Actions) ; passer le job navigateur en bloquant quand il est vert ; documents pour les contributeurs (`docs/fr/DEVELOPPEMENT.md`) non touchés.

### 28/11/2026 : fenêtre Voix : la touche X décoche le micro continu, champ de clé sans mot de passe, fenêtres Voix et Modération décalées (lot 1.13.27)

- **Demande** (Klaatou) : (1) la touche X doit décocher « Micro ouvert en continu » ; (2) les fenêtres Voix et Modération s'ouvrent au même endroit et se recouvrent : mettre Modération sous Voix ; (3) fenêtre Voix laissée ouverte : l'icône de son gestionnaire de mots de passe clignote sur le champ de la clé, chaque seconde.
- **Cause du (3)** (`src/template.html`, `vDraw` et `mDraw`) : la fenêtre était entièrement refaite chaque seconde (Voix) ou toutes les 5 s (Modération), donc un nouveau champ `type="password"` était créé à chaque fois, et le gestionnaire de mots de passe le repérait de nouveau.
- **Fait** : (1) X, et le bouton Parler, décochent la case : on parle tant que la touche est tenue, puis le micro se ferme ; la touche X marche aussi quand la case ou le curseur de volume a le focus (avant : ignorée, parce que la fenêtre retenait toutes les touches et que le test de saisie de texte prenait ces champs pour du texte) ; (2) Modération s'ouvre sous Voix, sa hauteur s'adapte à l'écran ; (3) le champ de la clé est créé une fois et reste le même élément ; il est de type texte masqué par CSS (`-webkit-text-security`) quand le navigateur le gère, sinon il reste de type mot de passe ; la fenêtre n'est plus refaite quand rien n'a changé (même signature d'état).
- **Essayé ici** : `tests/voix_page.py` (nouvelle section : X décoche et on parle tant qu'elle est tenue, X avec le curseur au focus, bouton Parler, champ texte masqué et jamais recréé, fenêtres sans recouvrement) ; suite voix, DJ, modération et `smoke`.
- **Non essayé** : Windows, Edge (le gestionnaire de mots de passe de Klaatou), Firefox (le masquage CSS y est peut-être absent : la clé resterait alors de type mot de passe), le toucher.
- **Reste à mettre à jour** : manuel § 7.60 (touche X, bulles, désignation de l'orateur), historiques.

### 28/11/2026 : fenêtre Voix : bouton Parler noirci en continu, bulles explicatives, désignation de l'orateur (lot 1.13.26)

- **Demande** (Klaatou) : (1) avec « Micro ouvert en continu », le bouton « Parler (touche X) » doit rester noirci comme quand on tient X ; (2) des bulles explicatives sur les boutons, surtout pour le mode orateur, avec la façon de désigner le visiteur à qui on passe le rôle.
- **Cause du (1)** (`src/template.html`, `vDraw`) : la garde qui protège la saisie de la clé du salon sautait le redessin dès qu'un `INPUT` avait le focus ; la case cochée par le clic en est un, donc ni le redessin immédiat ni ceux d'une seconde n'avaient lieu (avec la touche X, la case n'a pas le focus : ça marchait). Même défaut pour la case « Couper les micros du public » (l'état « Micros du public coupés » ne s'affichait pas tout de suite).
- **Fait** : la garde ne vise plus que les champs de saisie et le curseur de volume, pas les cases ; une bulle (`title`) sur chaque bouton, case et champ de la fenêtre Voix, en français et en anglais ; celle de « Donner la parole » nomme le visiteur ; le texte au-dessus de la liste dit comment désigner l'orateur (« Donner la parole » en face du nom du visiteur, dans la liste, clé du salon requise).
- **Essayé ici** : `tests/voix_page.py` (nouvelle section : bouton noirci tout de suite et durablement, redevient normal case décochée, case du muet, bulles non vides, bulle nommant le visiteur) ; le test échoue sur le code d'avant.
- **Non essayé** : Windows, Edge, le toucher (pas de bulle `title` au toucher).
- **Rond noir de l'onglet** : pas un défaut, c'est le témoin d'enregistrement du navigateur tant que le flux du micro est ouvert (`vStop` le libère) ; inchangé.
- **Reste à mettre à jour** : manuel § 7.60 (bulles, désignation de l'orateur), historiques.

### 28/11/2026 : documents : modération depuis la page, aide voix (lot 1.13.25)

- **Demande** (Klaatou) : noter le lien à donner à un créateur et le paramètre de lancement du serveur de présence.
- **Fait** : manuel § 10.30 (mise en route : aucune option à ajouter, `visits-key SALON`, adresse suivie de `#mod` ou `&mod`), `REFERENCE_JSON.md` (champ `room` de `presence_bans.json`), exemple `presence_bans.sample.json`, README, `PROCEDURES_SIMPLES.md`.
- **Non fait** : `DEVELOPPEMENT.md` (rien à y changer).

### 28/11/2026 : modération depuis la page : éjecter et bannir par les créateurs, bannissements par salon (lot 1.13.24)

- **Demande** (Klaatou) : la modération (éjecter, bannir) n'existait que dans la console du serveur de présence, inaccessible aux créateurs des régions ; l'hôte ne peut pas toujours être joignable.
- **Fait** : fenêtre « Modération » dans la page (bouton affiché avec `#mod` dans l'adresse ou une clé du salon mémorisée) : liste des visiteurs du salon, Éjecter, Bannir (minutes, motif), liste des bans du salon, Débannir, avec la clé du salon (celle du journal des visites). Serveur : message `mod` (`list`, `kick`, `ban`, `unban`), réponse `moderr`, option `--no-mod`, mêmes limites d'essais de clé que le journal des visites. Un ban posé depuis la page porte `room` et ne vaut que pour ce salon ; les bans de la console et les anciens fichiers restent valables pour tout le serveur ; la console `bans` écrit « [salon X] ».
- **Essayé** : `tests/presence_mod.py` (24 contrôles), `tests/mod_page.py` (12), régressions `tests/presence_voice.py`, `tests/presence_live.py`, `tests/voix_page.py`, `tests/live_page.py`, `tests/v48.py`, `tests/v51.py`, `tests/ipv6.py`, `tests/oublier.py`, `tests/console.py`. **Non essayé** : Windows, Edge.
- **Documents** : manuel § 7.67 et § 10.30, procédure 5, `CREATEURS.md`, historique.

### 28/11/2026 : aide (H) : voix, touche X et bouton Voix (lot 1.13.23)

- **Demande** (Klaatou) : la fenêtre d'aide de la visualisation ne disait rien de la voix.
- **Fait** : en promenade, un groupe « Voix » apparaît dans l'aide (H) quand la voix est disponible : bouton Voix, touche X maintenue pour parler, micro coupé par l'orateur ou par un DJ en direct. Absent avec `--no-voice`. Clés `page.help.g.voice` et `page.help.voice.*` (fr, en). Test ajouté à `tests/voix_page.py`.

### 28/11/2026 : documents : micros coupés pendant un DJ en direct et commandes de console orateur / muet (lot 1.13.22)

- **Demande** (Klaatou) : « vas y pour les docs » après le lot 1.13.21.
- **Fait** : manuel (§ 7.60 : micro coupé pendant un DJ en direct ; § 10.28 : commandes de console `orateurs`, `orateur`, `muet`, à la place de « pas de commande console » ; nouveau § 10.29 : `--live`, `--live-every`, message `live`, ce qu'il faut côté Icecast ; annexe), procédures 5 (commandes) et 11 (voix et DJ), README, historiques (lots 1.13.21 et 1.13.22), en français et en anglais ; aucun changement de code. `docs/REFERENCE_OPTIONS.md` est refait par `python build.py` (les options `--live` et `--live-every` y sont déjà depuis la 1.13.21).
- **Non fait** : `PROCEDURES_SIMPLES.md`, `CREATEURS.md`, `REFERENCE_JSON.md` (le fichier `--live` n'est pas un fichier de configuration de région), `DEVELOPPEMENT.md`.

### 28/11/2026 : voix : muet pendant un DJ en direct (zone radio) et commandes de console orateur / muet (lot 1.13.21)

- **Demande** (Klaatou) : lot 2 du muet : quand un DJ est en direct sur un flux Icecast, les micros de ceux qui sont à portée de sa zone radio se coupent (les autres gardent leur voix) ; les radios de base, en continu, ne coupent rien. Et la console du serveur de présence gère les orateurs et le muet des salons.
- **Fait** (`src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n`, `tests/presence_live.py`, `tests/live_page.py`) : (1) serveur : option `--live FICHIER` (liste JSON des flux « direct » : l'adresse du flux comme dans la zone radio, ou un objet `{"url", "status"}` ; l'adresse de statut par défaut est `status-json.xsl` à la racine du serveur du flux) et `--live-every N` (10 s par défaut, 5 au moins) ; la page envoie `{t:'live', urls:[...]}` (les flux de la zone radio où se trouve le visiteur, à portée, qu'il écoute ou non ; liste vide en sortant), le serveur lit `status-json.xsl` tant qu'un visiteur est dans une zone dont un flux est « direct » : le flux est en direct quand un point de montage de même chemin a une source connectée (le montage direct, replié sur le montage de base, n'apparaît que lorsqu'un DJ est branché) ; chaque visiteur concerné reçoit `{t:'live', on:true|false}` quand son état change ; statut illisible une fois : état gardé, deux fois de suite : micros rendus ; (2) page : `voiceInfo().dj`, micro fermé tant que `dj` est vrai (même pour l'orateur), touche X et « Micro ouvert » sans effet, message « Micro coupé : DJ en direct. » ; (3) console : `orateurs` (par salon : orateur, micros du public, nombre de visiteurs coupés par un DJ), `orateur <n°|nom>` (donne la parole dans son salon), `orateur off <salon>`, `muet <salon> on|off` (il faut un orateur) ; l'aide les cite.
- **Essayé ici** : `tests/presence_live.py` (33 contrôles, serveur réel et faux Icecast : flux, DJ qui arrive et part, sortie de zone, cadence, statut illisible, console) et `tests/live_page.py` (page réelle, Chromium avec micro simulé).
- **Non essayé** : un vrai Icecast (seule la forme de `status-json.xsl` est reprise de sa documentation), Windows, Edge, plus de deux visiteurs ; un montage `hidden` n'apparaît pas dans le statut ; AzuraCast et les autres régies ne sont pas lus.
- **Reste à mettre à jour** : documents (manuel, procédures, README, historiques) au lot suivant. **Serveur public** : `presence_server.py` 1.13.21 à déployer, avec `--live` pour le muet de DJ ; sans lui la page reste comme avant.

### 27/11/2026 : documents : muet du public et explication du lot 1.13.18 (lot 1.13.20)

- **Demande** (Klaatou) : expliquer plus clairement le défaut du lot 1.13.18 (« offre », « plus petit identifiant » ne parlaient pas) et documenter le muet du public.
- **Fait** (documents seulement, aucun code) : entrée du lot 1.13.18 réécrite en clair ; `MANUEL.md` et `MANUAL.md` : § 7.60 (puce « Couper les micros du public » : case, micro fermé, questions par « Donner la parole », limite), § 10.28 (`mute`, `nospeaker`, `welcome.mute`) et annexe des ajouts ; procédure 6.11 ; README ; historiques (lots 1.13.17 à 1.13.20).
- **Non essayé** : la voix sur un vrai réseau, Windows, Edge.

### 27/11/2026 : voix : muet du public en mode orateur (lot 1.13.19)

- **Demande** (Klaatou) : l'orateur peut couper les micros du public (case dans la fenêtre « Voix », avec la clé du salon) ; pour les questions on réutilise « Donner la parole » ; fin de l'orateur : tout le monde est démuté ; l'état est donné aussi aux arrivants.
- **Fait** (`src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n`) : (1) serveur : message `{t:'speaker', key, mute:true|false}` (clé du salon, il faut un orateur : sinon `speakererr` `nospeaker`) ; l'état est diffusé dans `{t:'speaker', id, mute:true}` (`mute` absent = micros libres) et donné aux arrivants par `welcome` (`mute`) ; il tombe quand l'orateur s'arrête, part ou passe spectateur, et reste quand la parole passe à un autre visiteur ; (2) page : micro fermé pour tous sauf l'orateur, touche X et « Micro ouvert » sans effet (message « Micro coupé par l'orateur. »), case « Couper les micros du public » dans la fenêtre « Voix » de l'orateur ; (3) réception : tant que le muet est actif, seule la voix de l'orateur est jouée (une page modifiée qui émettrait quand même n'est pas entendue des pages à jour) et il n'y a plus de lien de proximité entre membres du public ; l'orateur n'entend pas le public.
- **Limite** : la voix passe de navigateur à navigateur, sans serveur : le muet est appliqué par la page de chacun ; une page modifiée peut l'ignorer chez elle. Ce n'est pas une garantie de sécurité.
- **Non essayé** : Windows, Edge, vrai réseau, plus de trois visiteurs.
- **Reste à mettre à jour** : rien (documents faits au lot 1.13.20). **Serveur public** : `presence_server.py` 1.13.19 à déployer (le muet n'existe pas sans lui).

### 27/11/2026 : voix : la voix de celui qui répond à l'offre est envoyée (lot 1.13.18)

- **Constat** (en essayant le lot suivant) : quand deux visiteurs proches se parlent, leurs navigateurs se connectent directement ; dans chaque paire, c'est celui qui est arrivé en premier dans le salon (le serveur donne un numéro à chacun à son arrivée) qui lance la connexion. **Dans chaque paire, le visiteur arrivé après n'envoyait pas sa voix à celui arrivé avant** : le premier arrivé n'entendait pas le second, alors que le second entendait le premier, et le lien s'affichait « connecté » des deux côtés. Rien à voir avec le mode orateur ni « Donner la parole » : ça touchait toute paire de visiteurs, orateur compris (un orateur arrivé après un auditeur n'était pas entendu de lui). Les essais du lot 1.13.15 ne mesuraient l'audio que dans un sens.
- **Cause** : `src/core.js`, `vOpen` préparait une ligne audio avec le micro des deux côtés ; côté visiteur arrivé après, la connexion en créait une autre (sans micro) à partir de la proposition de l'autre, et celle qui portait le micro restait inutilisée.
- **Fait** (`src/core.js`) : seul l'offreur crée sa ligne audio ; le répondeur, après réception de l'offre, passe ses lignes audio en envoi et réception et y branche son micro avant de répondre.
- **Tests** : `tests/voix_page.py` : nouveau contrôle de l'audio dans l'autre sens (échoue sans le correctif : 0 octet reçu).
- **Non essayé** : Windows, Edge, vrai réseau, plus de trois visiteurs.
- **Reste à mettre à jour** : aucun document ne décrit ce mécanisme.

### 27/11/2026 : documents : `visits-key ROOM` identique dans les deux langues (lot 1.13.17)

- **Constat** : `verif_trad.py` donnait 1 erreur sur le manuel et 1 sur les procédures depuis le lot 1.13.16 : le code en ligne `visits-key SALON` (FR) n'était pas identique à `visits-key ROOM` (EN) ; le contrôle n'avait pas été lancé avant la livraison de ce lot.
- **Fait** (documents seulement) : `MANUEL.md` (§ 7.60, § 10.28) et `PROCEDURES.md` (procédure 6.11) écrivent `visits-key ROOM`, comme le § 10.3 ; `verif_trad` : 0 erreur sur le manuel et les procédures.

### 27/11/2026 : documents : voix (lot 1.13.16)

- **Demande** (Klaatou) : adapter manuels et autres documents à la voix ; dans le manuel, préciser que se connecter à quelqu'un pour lui parler expose son adresse IP (la page, elle, n'affiche aucun avertissement) ; dire clairement que la voix peut ne pas passer sur certains réseaux et qu'un serveur relais (TURN) pourra faire l'objet d'une évolution.
- **Fait** (documents seulement, aucun code) : `MANUEL.md` et `MANUAL.md` : § 7.60 (fenêtre « Voix », portée 30 m, son spatial, touche X, mode orateur, adresse IP) et § 10.28 (`--no-voice`, `--ice`, messages `rtc` et `speaker`, TURN non géré, pas de commande console) et annexe des ajouts ; `PROCEDURES.md` et `PROCEDURES.md` EN : procédure 6.11 ; README FR et EN ; historiques FR et EN (lots 1.13.14 à 1.13.16).
- **Non essayé** : la voix sur un vrai réseau avec STUN.

### 27/11/2026 : page : voix entre visiteurs, fenêtre « Voix », mode orateur (lot 1.13.15)

- **Demande** (Klaatou) : suite du lot 1.13.14 : la page (micro, connexions, son spatial, champ de la clé, « Donner la parole »).
- **Fait** (`src/core.js`, `src/template.html`) : (1) moteur WebRTC dans la page : un lien audio par visiteur proche (ouvert à 30 m ou moins, fermé au-delà de 36 m, 8 liens au plus), le plus petit identifiant fait l'offre, signalisation par `rtc` ; (2) son spatial (PannerNode, volume linéaire de 1 m à 30 m) ; (3) mode orateur : sa voix est envoyée à chacun, sans distance (20 auditeurs au plus, estimation), l'orateur est annoncé par `speaker` ; (4) un lien en échec n'est pas retenté avant 60 s ; (5) bouton « Voix » (visible si le serveur a la voix) et fenêtre : démarrer micro + écoute ou écoute seule, couper, parler en tenant la touche X ou micro ouvert, volume, visiteurs proches avec leur état (connecté, connexion, impossible), orateur : champ de la clé du salon (gardée dans le navigateur, `web3d.vkey`), « Devenir orateur », « Fin de l'orateur », « Donner la parole » ; (6) API `voiceOK/voiceOn/voiceStart/voiceStop/voiceTalk/voiceVolume/voiceInfo/voiceStats/voiceSpeaker/voiceSpeakerOff` et `onVoice/onVoiceErr` ; (7) aucun message sur l'adresse IP (demande de Klaatou).
- **Corrigé pendant l'essai** : un « hi » envoyé avant que l'autre active sa voix était perdu et les deux ne se connectaient jamais ; un « hi » reçu reçoit maintenant toujours une réponse.
- **Tests** : nouveau `tests/voix_page.py` (27 contrôles, deux puis trois Chromium avec micro simulé : liens, audio reçu, touche X, distance, orateur à 100 m, coupure, écoute seule, micro refusé, `--no-voice`).
- **Pas de commande console** pour retirer un orateur (il se retire par la clé dans la page, en quittant ou en coupant sa voix).
- **Non essayé** : Windows, Edge, vrai réseau et vrai serveur STUN, écran tactile, plus de 3 visiteurs.
- **Reste à mettre à jour** : manuel, procédures, historiques.

### 27/11/2026 : serveur de présence : voix, première partie (signalisation et mode orateur par la clé du salon) (lot 1.13.14)

- **Demande** (Klaatou) : ajouter les dialogues à la voix entre visiteurs, sans serveur de plus pour l'audio (WebRTC de navigateur à navigateur : le serveur de présence ne fait que la signalisation) ; un « mode orateur » pour débloquer une séance (conférence) avant de passer par Icecast, à donner **sans** la console du serveur.
- **Fait** (`src/presence_server.py`) : (1) message `{t:'rtc', to, d}` relayé vers un visiteur du même salon, qui reçoit `{t:'rtc', id, d}` (rien pour l'expéditeur) ; erreurs `rtcerr` (`off`, `rate`, `gone`, `self`) ; `d` de 3000 caractères au plus (le serveur n'accepte que 4096 octets par message), 200 messages par 10 s et par visiteur ; jamais diffusé, gardé ni journalisé ; (2) options `--no-voice` et `--ice stun:ADRESSE:PORT` (répétable, 4 au plus, `stun:` ou `stuns:` seulement, aucune par défaut : rien ne part chez un tiers sans elle) ; le message `welcome` porte `voice`, `ice` et `speaker` ; (3) mode orateur : `{t:'speaker', key, to?}` avec la clé du salon (celle du journal des visites, créée par la commande `visits-key`) rend orateur le visiteur `to`, ou soi-même sans `to` ; `{t:'speaker', key, off:true}` l'arrête, et `{t:'speaker', off:true}` sans clé par l'orateur lui-même ; le salon (spectateurs compris) reçoit `{t:'speaker', id}` (0 : personne) ; erreurs `speakererr` (`off`, `key`, `rate`, `gone`) ; la parole se perd quand l'orateur part ou devient spectateur ; événement « orateur » au journal, jamais la clé ; ne demande pas `--visits`, seulement une clé de salon ; (4) la vérification de clé de `visits_answer` devient `vkey_check`, commune : mêmes 5 refus par minute et par adresse pour le journal des visites et pour le mode orateur. Huit textes dans `fr.json` et `en.json`.
- **Tests** : nouveau `tests/presence_voice.py` (relais, erreurs, trop gros, cadence, `--no-voice`, `--ice`, mode orateur, limite d'essais de clé, console sans contenu ni clé).
- **Pas encore fait** : la page (micro, connexions entre visiteurs, son spatial, champ de la clé, menu « Donner la parole ») : lot suivant. **Non essayé** : Windows, un vrai navigateur, un vrai serveur STUN.
- **Reste à mettre à jour** : manuel (options `--no-voice` et `--ice`, messages `rtc` et `speaker`), procédures, historiques, `REFERENCE_OPTIONS.md` (refait par `python build.py`).

### 24/11/2026 : glb2html.py : sauvegarde `.bak` des zones et de la config, fichier de zones de la région jamais réécrit par lui-même (lot 1.13.13)

- **Demande** (Klaatou) : la procédure « poser un modèle avec `glb2html.py` » faisait copier `NOM.zones.json` dans un dossier temporaire ; pourquoi ne pas l'éditer sur place et le donner au script, et pourquoi le script n'en garde-t-il pas une copie ?
- **Constat** (essayé) : `--zones-only --zones NOM.zones.json` (le fichier de la région lui-même) le relit puis le **réécrit en profil public** : les zones `private` (commande domotique…) en disparaissent, sans aucune sauvegarde. `NOM.config.json` est aussi écrasé sans sauvegarde par `--config-only`, `--update` et la génération. `--update` et `--tiles` savaient déjà ne pas réécrire un fichier donné comme source et destination à la fois.
- **Fait** (`src/gen_tpl.py`) : (1) `zones_same_file` : quand `--zones` désigne le `NOM.zones.json` de la région (`--zones-only`, y compris page autonome avec `--zones-live`, `--config-only`, génération d'un `.glb`), le fichier est lu pour vérification (le compte rendu signale zones refusées et clés ignorées) et n'est pas réécrit ; (2) `ecrire_avec_bak` : avant d'écraser `NOM.zones.json` ou `NOM.config.json` dont le contenu change, l'ancien est gardé sous `NOM.zones.json.bak` / `NOM.config.json.bak` (le plus récent seulement) et le script l'annonce ; contenu identique : pas de `.bak`. Un texte dans `fr.json` et `en.json`.
- **Tests** : nouveau `tests/zones_bak.py` (8 contrôles : première écriture sans `.bak` ; fichier de la région donné comme source jamais réécrit avec `--zones-only`, `--config-only` et en régénération, zone privée gardée ; autre source : `.bak` puis version publique ; même contenu : pas de `.bak` ; `.bak` de la config avec `--config-only` et `--update`).
- **Test adapté** : `tests/modulaire.py` attend maintenant `boite.config.json.bak` à côté des fichiers de la région (la commande `--config-only` du test modifie la config, donc l'ancienne est gardée).
- **Documents** : `PROCEDURES_SIMPLES.md` § 18 (variante réécrite : on édite `NOM.zones.json` sur place après une copie, le contrôle par `glb2html.py` est facultatif et sans risque, `-o` ne fait que nommer la région), manuel § 6.1 et annexe, historiques.
- **Non essayé** : Windows ; `--tiles` avec un fichier de zones tout juste modifié (chemin déjà protégé avant ce lot).

### 24/11/2026 : viewer : le modèle d'une zone `model` se lit dans le dossier de la région (lot 1.13.12)

- **Demande** (Klaatou) : une zone image se lit dans le dossier de la région choisi dans le viewer (par exemple `medias`) ; un modèle `.glb` non : il fallait le copier à côté de `glb-viewer.html` et servir le viewer en http.
- **Cause** : `src/core.js`, `mdlLoad` : le modèle était chargé par une simple requête web (`freshFetch(imageUrl(...))`) et ne passait pas par le lecteur de dossier (`imageResolver`) que le viewer donne aux images.
- **Fait** : dans le viewer, `mdlLoad` demande d'abord le fichier au dossier de la région choisi (même lecteur que les images, sous-dossier accepté) et garde la requête web habituelle si le dossier n'est pas choisi ou n'a pas le fichier. La page publiée n'a pas de lecteur de dossier : rien ne change pour elle. Le bouton « Choisir le dossier de la région (aperçu du modèle) » apparaît dans la fiche de toute zone qui porte un modèle (zone `model`, lien, portail, commande, radio, musique avec un `model`) ; le dossier est retenu comme pour les images. Deux textes dans `fr.json` et `en.json`.
- **Tests** : nouveau `tests/modele_dossier.py` (sans dossier : seul le modèle à côté de la page est lu, un fichier absent n'affiche rien ; mauvais dossier refusé ; bon dossier : le fichier du dossier passe avant celui de la page, sous-dossier lu, le modèle absent du dossier garde l'adresse habituelle ; rechargement : dossier retenu). 5 contrôles échouent sans le lot.
- **Documents** : manuel § 5.23 et annexe, `PROCEDURES_SIMPLES.md` § 18 (étape du viewer corrigée, **nouvelle variante sans le viewer avec `glb2html.py`**), historiques.
- **Non essayé** : Edge, Windows ; le vrai sélecteur de dossier (remplacé ici par un dossier OPFS, comme pour les images) ; un `.glb` de plusieurs Mo.
- Fichiers : `src/core.js`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/modele_dossier.py` (nouveau), `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/PROCEDURES_SIMPLES.md`, `docs/en/SIMPLE_PROCEDURES.md`, historiques FR et EN, `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

### 24/11/2026 : éditeur du viewer : nom par langue et titre du lien (lot 1.13.11)

- **Demande** (Klaatou) : l'éditeur du viewer ne montrait que le `label` brut : pas de champ pour `labels` (nom par langue) ni pour `linkTitle` (titre du lien, 1.13.5).
- **Cause** : `src/viewer_tpl.html`, `renderZoneList` : la fiche n'avait qu'un champ « Nom affiché » (`label`) ; `labs` et `ltitle` étaient gardés tels quels à la relecture (`getZones` / `setZones`) mais sans champ pour les saisir.
- **Fait** : deux champs sous « Nom affiché » pour toutes les zones, « Nom affiché en français » et « Nom affiché en anglais » (`labels`, 60 caractères) ; la saisie d'une langue relit la zone courante, donc ne perd pas l'autre ; vider les deux retire la clé. Un champ « Titre du lien » (`linkTitle`, 120 caractères) pour une zone lien, un tableau avec lien et un écran vidéo à action lien ; absent pour les autres zones. Trois textes dans `fr.json` et `en.json`.
- **Tests** : nouveau `tests/editeur_labels.py` (champs présents ou absents selon la zone, saisie des deux langues, titres, sens inverse : vider une langue, vider les deux, vider le titre ; page générée et `NOM.zones.json` : `labels` et `linkTitle` écrits seulement quand ils sont remplis).
- **Non essayé** : Edge, Windows ; le tactile.
- **Documents** : manuel § 5 et annexe, `REFERENCE_JSON.md` § 11.4 (lignes `labels` et `linkTitle`), historiques.
- Fichiers : `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/editeur_labels.py` (nouveau), `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, historiques FR et EN, `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

### 24/11/2026 : README : cinq régions ; manuel : mkv essayé sous Firefox (lot 1.13.10)

- **Demande** (Klaatou) : corriger la ligne de la démo des README (« deux régions » alors que la démo en compte cinq) et noter dans le manuel § 5.21 que les clips `.mkv` ont été essayés sous Firefox.
- **Fait** : `README.fr.md` et `README.md` ligne 9 : « cinq régions reliées par des portails » ; `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` § 5.21 (puce « Le fichier ») : un nom sans extension n'essaie pas `.mkv`, avec son extension des clips `.mkv` ont joué en ligne sous Firefox (essayé par Klaatou le 22/11/2026), les autres navigateurs ne sont pas essayés.
- **Vérifié** : `tests/readme_liens.py` ; `verif_trad.py` sur la paire du manuel : 0 erreur ; sur la paire des README : les 3 mêmes erreurs qu'avant le lot (noms de documents), inchangées.
- Fichiers : `README.fr.md`, `README.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, historiques FR et EN, `VERSION`, les deux CHANGELOG ; `dist\` est inchangé.

### 24/11/2026 : README : modèles 3D, image combinable, mini lecteur (lot 1.13.9)

- **Demande** (Klaatou) : annoncer dans le README les nouvelles zones (les modèles `.glb` posés à part, qu'il met aussi dans les régions de la démo).
- **Fait** : `README.fr.md` et `README.md` (liste des fonctions et section « Zones ») : modèles 3D posés à part (§ 5.23), une image peut être aussi un portail, une radio, une musique ou une commande (§ 5.11), la fenêtre flottante s'appelle « mini lecteur ».
- **Vérifié** : `tests/readme_liens.py` ; `verif_trad.py` sur les historiques : 0 erreur ; sur la paire des README : les 3 mêmes erreurs qu'avant le lot (noms de documents `docs/fr/…` et `docs/en/…`), inchangées.
- **Non fait** : la ligne de la démo du README (« deux régions reliées par des portails ») est périmée, la démo en compte cinq ; hors de ce lot.
- Fichiers : `README.fr.md`, `README.md`, historiques FR et EN, `VERSION`, les deux CHANGELOG.

### 23/11/2026 : documents du lot 1.13.7 (lot 1.13.8)

- **Demande** (Klaatou) : mettre à jour les documents du lot 1.13.7 (première image des écrans vidéo, clic hors de portée).
- **Fait** : `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` § 5.21 (paragraphe d'ouverture, aperçu, clic hors de portée, tests, non essayé) et l'annexe (§ 13, bloc « 1.13.7 ») ; `docs/fr/REFERENCE_JSON.md` et `docs/en/REFERENCE_JSON.md` § 11.4 (ligne `radius`) ; `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` : une ligne.
- **Vérifié** : `verif_trad` sur les trois paires : 0 erreur ; `readme_liens` passe.
- Fichiers : `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, les deux CHANGELOG ; `dist\` est inchangé.

### 23/11/2026 : les écrans vidéo montrent leur première image, et un clic les lance hors de portée (lot 1.13.7)

- **Demande** (Klaatou) : en arrivant dans une région, les écrans vidéo étaient des pavés noirs, même pas aux bonnes proportions ; ils doivent montrer leur première image (démarrés mais en pause), et un clic doit lancer un écran même hors de portée.
- **Cause** : `src/core.js`, `videoPlane` : l'écran était créé sombre (`color: 0x111111`) en 16/9, et la vidéo n'était créée qu'à la première demande de lecture, c'est-à-dire à portée (`radius`) et dans le champ.
- **Fait** : un écran dans le champ et à moins de `zoneInfoDist` (150 m par défaut) charge le début de son fichier (`preload="metadata"`, 4 chargements à la fois au plus) sans jouer : sa première image et ses proportions remplacent le pavé sombre ; un écran derrière le visiteur ou hors du champ ne charge rien. L'image courante d'une vidéo en pause est maintenant envoyée à la carte graphique (une `VideoTexture` ne suit que les images jouées : sans cela l'aperçu restait sombre). Hors de portée, un clic sur un écran le lance, sans son, tant qu'il reste dans le champ ; un second clic l'arrête ; sorti du champ, il s'arrête et ne repart pas sans nouveau clic. À portée, rien ne change.
- **Tests** : `tests/zone_video.py` mis à jour : les contrôles « rien n'est demandé hors de portée » décrivaient le comportement remplacé ; ils deviennent : première image chargée, en pause, aux bonnes proportions, dessinée à l'écran (pixels), `preload` metadata, aucune lecture, rien de demandé pour les écrans hors du champ ; nouveaux contrôles du clic hors de portée (lancement, second clic qui arrête, pas de reprise seule, arrêt en tournant le dos, pas de son pour un écran à son).
- **Vérifié** (bac à sable, Chromium) : `zone_video`, `zone_video_liste`, `editeur_video_action`, `arbitrage_son`, `lien_image`, `zones_unifiees`, `zone_labels`, `v24`, `v34`, `v40`, `build_reference`, `samples`, `dist_a_jour`, `i18n`, `doc_options` et `readme_liens` passent.
- **Non essayé** : Edge, Windows ; le volume réseau d'un gros fichier réel avec `preload="metadata"` (seulement un petit fichier d'essai ici).
- **Reste à mettre à jour** : le manuel (section des écrans vidéo), à la validation du lot.
- Fichiers : `src/core.js`, `tests/zone_video.py`, `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

### 22/11/2026 : documents du lot 1.13.5 (lot 1.13.6)

- **Demande** (Klaatou) : corriger les documents concernés par le lot 1.13.5 (noms de zone selon la langue, titre d'un lien YouTube).
- **Fait** : `docs/fr/REFERENCE_JSON.md` et `docs/en/REFERENCE_JSON.md` § 11.4 : nouvelles lignes `labels` (tableau « où elle est ») et `linkTitle` (tableau des réglages), `labels` dans les clés d'un point d'arrivée, nouveau paragraphe « Titre d'un lien YouTube » (option `--link-titles`) ; `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` : paragraphe du format des zones (§ 5), ce que montre la bulle (§ 7.13) et l'annexe (§ 13, bloc « 1.13.5 ») ; `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` : une ligne.
- **Vérifié** : `verif_trad` sur les quatre paires (référence, manuel, historiques)  : 0 erreur ; `readme_liens`, `i18n`, `dist_a_jour` passent.
- **Non fait** : `REPRISE.md` (livré seulement quand Klaatou le demande, règle 23) ; la référence des options (`docs/REFERENCE_OPTIONS.md`) vient déjà de `python build.py`.
- Fichiers : `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, les deux CHANGELOG ; `dist\` est inchangé.

### 22/11/2026 : noms de zone selon la langue et bulle d'un lien YouTube (lot 1.13.5)

- **Demande** (Klaatou) : le nom d'une zone doit suivre la langue de la page, et la bulle d'un lien YouTube doit montrer le titre de la vidéo, pas l'adresse.
- **Fait** : nouvelle clé facultative `labels` dans le fichier de zones, `{"fr": "...", "en": "..."}` (60 caractères au plus, les autres langues sont ignorées) : la page montre le nom de sa langue partout où un nom de zone s'affiche (bulle, liste et boutons des arrivées, invites, messages, fenêtres Son et État), sinon `label`, sinon l'id. Une zone sans `labels` se comporte comme avant ; le même objet `{"fr", "en"}` écrit dans `label` lui-même est lu comme `labels` (jamais affiché « [object Object] »). En interne la clé s'appelle `labs` (`labels` est déjà la liste des noms de flux de l'ancienne radio, toujours lue comme avant). Nouvelle clé facultative `linkTitle` sur une zone lien (ou un tableau image ou un écran vidéo qui ouvre un lien) : le titre de la page du lien, montré sur la 2e ligne de la bulle à la place de l'adresse. Sans elle, un lien YouTube montre `youtube.com` (pas toute l'adresse) ; un autre lien montre toujours son adresse.
- **D'où vient le titre** : pas du navigateur des visiteurs (un survol contacterait YouTube pour chaque visiteur). Nouvelle option `glb2html.py --link-titles FICHIER` (un fichier de zones, ou de réglages avec `zones`) : interroge une fois le service oEmbed de YouTube pour chaque lien YouTube sans `linkTitle`, écrit le titre dans le fichier (original gardé dans `FICHIER.bak`), puis s'arrête ; un lien dont le titre est introuvable reste tel quel et est signalé ; un `linkTitle` déjà écrit n'est jamais touché. Le titre est ensuite dans la page générée comme n'importe quelle autre clé.
- **Miroirs** : `zoneIn`, `zoneOut`, `cleanZone`, `cleanLabs` (`core.js`) et `zone_in`, `zone_out`, `clean_zones`, `clean_labs` (`gen_tpl.py`) écrits ensemble ; `docs/REFERENCE_OPTIONS.md` refait (nouvelle option).
- **Tests** : nouveau `tests/zone_labels.py` (35 contrôles : noms en `fr-FR` et `en-GB`, repli sur `label` puis sur l'id, bulle avec titre / sans titre / autre lien, JS et Python donnent les mêmes zones et la même sortie, aller-retour, liste `labels` de l'ancienne radio pas prise pour un nom, `--link-titles` sur une liste et sur un fichier de réglages avec un service oEmbed simulé, titre déjà écrit, lien non YouTube, titre introuvable, service injoignable, second passage).
- **Vérifié** (bac à sable, Chromium) : `zone_labels`, `zones_unifiees`, `zone_cast`, `radio_flux`, `radio_titre`, `bulle_radio`, `radio_memoire`, `zone_model`, `zone_frame`, `lien_image`, `zone_video`, `zones_url_cone`, `zone_audio`, `zone_apercu`, `zone_pochette`, `zone_distance`, `zones_numeros`, `image_zone`, `editeur_cone`, `editeur_video_action`, `arbitrage_son`, `v24`, `v34`, `v40`, `build_reference`, `samples`, `i18n`, `doc_options`, `readme_liens` et `dist_a_jour` passent.
- **Non essayé** : le vrai service oEmbed de YouTube (pas de réseau dans le bac à sable : simulé par `WEB3D_OEMBED`, variable qui n'existe que pour les tests) ; Edge, Windows.
- **Non fait** : l'éditeur du viewer montre et modifie toujours le `label` brut (les clés `labels` et `linkTitle` sont gardées et réécrites telles quelles).
- **Reste à mettre à jour** : `docs/REFERENCE_JSON` § 11.4 (clés `labels` et `linkTitle`), le manuel (noms de zone, bulle, option `--link-titles`) et les historiques, à la validation du lot.
- Fichiers : `src/core.js`, `src/template.html`, `src/gen_tpl.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zone_labels.py` (nouveau), `docs/REFERENCE_OPTIONS.md`, `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

### 22/11/2026 : documents des lots 1.13.2 et 1.13.3 (lot 1.13.4)

- **Demande** (Klaatou) : corriger les documents concernés par les lots radio 1.13.2 (bulle) et 1.13.3 (flux retenu).
- **Fait** : `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` : § 5.19 (le flux choisi est retenu pour la zone ; la phrase « quitter la zone ramène au premier flux » est retirée), § 7.13 (ce que montre la bulle d'une radio), § 7.66 (la clé `glb2html_radio_` dans la liste de ce que la page retient dans le navigateur) et l'annexe (§ 13, bloc « 1.13.2 à 1.13.4 ») ; `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` : une ligne par lot (1.13.2, 1.13.3, 1.13.4).
- **Vérifié** : `verif_trad` sur le manuel et sur les historiques : 0 erreur ; l'ancienne formulation (« premier flux », « first stream », « +N ») cherchée dans les documents et les README : seule la phrase ci-dessus était concernée.
- **Non fait** : `REPRISE.md` (§ 5, règle « quitter la zone ramène au premier flux »), livré seulement quand Klaatou le demande (règle 23).
- Fichiers : `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, les deux CHANGELOG ; `dist\` est inchangé.

### 22/11/2026 : le flux choisi sur une radio est retenu (lot 1.13.3)

- **Demande** (Klaatou) : la radio qu'on écoute doit être mémorisée, pour la retrouver au retour dans la région.
- **Cause** : `RADIO.set` (`template.html`) remettait le flux choisi au premier à chaque entrée dans la zone (`selIdx = 0`), et le choix n'était gardé nulle part. C'était la règle notée dans `REPRISE.md` (« quitter la zone ramène au premier flux ») ; ce lot la remplace.
- **Fait** : le flux choisi dans une zone radio à plusieurs flux est retenu **par zone**, sous la forme id de la zone -> adresse du flux, dans le navigateur (clé `glb2html_radio_` + région, comme les autres clés propres à une région). Il est retrouvé au retour dans la zone, après un rechargement de la page et à la visite suivante. Si l'adresse retenue n'existe plus dans la zone, c'est le premier flux ; une valeur retenue abîmée est ignorée ; une radio à un seul flux ne retient rien ; 200 zones au plus. La bulle d'une radio (lot 1.13.2) montre le flux retenu même quand cette radio n'est pas celle qui joue. Nouveautés de `template.html` : `pickIdx`, `pickSave`, `picks` ; `RADIO.idxOf` les utilise.
- **Tests** : nouveau `tests/radio_memoire.py` (12 contrôles : première visite, choix retenu, sortie et retour, flux unique, rechargement, bulle, adresse disparue, quatre sortes de valeur abîmée ; 5 échouent sans le lot) ; `tests/radio_flux.py` (le contrôle « quitter la zone ramène au premier flux » attend maintenant le flux choisi) et `tests/bulle_radio.py` (vue globale : le flux retenu) suivent la nouvelle règle.
- **Vérifié** (bac à sable, Chromium) : `radio_memoire`, `radio_flux`, `radio_titre`, `bulle_radio`, `zone_cast`, `arbitrage_son`, `zone_model`, `v24`, `v34`, `i18n` et `dist_a_jour` passent.
- **Non essayé** : Edge, Windows ; le choix fait dans la liste de la fenêtre Son (même `RADIO.setIdx` que la liste de la fenêtre État, testé par cette dernière).
- **Reste à mettre à jour** : section du manuel sur la radio (la phrase « quitter la zone ramène au premier flux », `docs/fr/MANUEL.md` ligne 750 et son équivalent anglais), à la validation du lot.
- Fichiers : `src/template.html`, `tests/radio_memoire.py` (nouveau), `tests/radio_flux.py`, `tests/bulle_radio.py`, `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

### 22/11/2026 : la bulle d'une radio donne le nom du flux (lot 1.13.2)

- **Demande** (Klaatou) : la bulle qui s'affiche sur une radio montrait l'adresse du flux ; elle doit montrer le nom du flux, et le mieux est le nom du flux choisi et en cours de diffusion.
- **Cause** : `zoneTipText` (`core.js`) construisait la deuxième ligne avec `streams[0][1]`, l'adresse du premier flux, suivie de « ... +N » quand il y en avait plusieurs ; le flux choisi dans la fenêtre Son (`selIdx`, dans `RADIO`) était hors de sa portée.
- **Fait** : la deuxième ligne est désormais le nom du flux choisi quand cette radio est celle qu'on écoute, sinon le nom de son premier flux (celui qui démarrerait) ; un flux sans nom garde son adresse ; le « ... +N » disparaît. Nouvelle fonction `castTipSub` et crochet `viewer.castTipIdx` dans `core.js`, renseigné par `template.html` avec le nouveau `RADIO.idxOf` ; la clé de cache de la bulle contient sa deuxième ligne (un changement de flux se voit au mouvement suivant de la souris).
- **Numérotation** : 1.13.2 ; le 1.13.1 reste réservé au lot du README, non appliqué.
- **Vérifié** (bac à sable, Chromium) : nouveau test `tests/bulle_radio.py` (échoue sur la 1.13.0, passe maintenant) ; `zone_cast`, `radio_flux`, `radio_titre`, `arbitrage_son`, `zone_model`, `v24`, `v34`, `i18n` et `dist_a_jour` passent.
- **Non essayé** : Edge, Windows, écrans tactiles (pas de survol).
- **Reste à mettre à jour** : manuel et procédures, s'ils décrivent la bulle d'une zone radio (à vérifier à la validation du lot).
- Fichiers : `src/core.js`, `src/template.html`, `tests/bulle_radio.py` (nouveau), `VERSION`, les deux CHANGELOG ; `dist\` et `VERSIONS.json` viennent de `python build.py`.

## 1.13.0 (21/11/2026)

### 21/11/2026 : publication 1.13.0 : écrans vidéo, messages privés, un seul son à la fois, zones unifiées et modèles posés

- **Publication** : la 1.13.0 (21/11/2026), décidée par Klaatou, réunit les lots 1.12.1 à 1.12.45 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.12.0. Ce lot ne change que `VERSION` et les documents (titre du manuel, vue d'ensemble, historiques, ce journal) ; `dist\` et `VERSIONS.json` sont inchangés.

- **Numéros par fichier fabriqué** : `index.html`, `glb-viewer.html`, `glb2html.py` 1.12.42 ; `carte.html` 1.12.39 ; `oar2glb.py` 1.12.27 ; `presence_server.py` 1.12.30 ; inchangés : `glb2tiles.py` 1.11.12, `oars2site.py` 1.10.25, `web3d_gui.py` 1.10.31, `diag_carte.py` 1.10.2, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. **`presence_server.py` change** (1.10.37 vers 1.12.30) : les hébergeurs doivent le remplacer pour avoir les messages privés.

- **Essayé par Klaatou** : les messages privés (21/11/2026, « ça marche ») ; le clic sur le modèle de la radio (1.12.40, « impec ») ; les tests vidéo passent chez lui (21/11/2026). **Non essayé ici** (bac à sable Linux) : Windows, Edge, Firefox, Safari, un vrai écran tactile ; à l'écran chez lui : le cône faux sur ses propres zones, un `.glb` lourd en `modelLazy` sur un vrai réseau, `solid` sur un vrai bâtiment, un écran vidéo avec `link` ou `portal` / `ha`.

- **Dette de documentation connue** : aucune ; les couples de documents français / anglais donnent 0 erreur à `verif_trad` (21/11/2026).

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, refaits par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.13.0), anglais puis français :
  
  > **Web_3d 1.13.0: mini player, video screens, one sound at a time, private messages**
  > 
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.12.30) to get private messages.
  > 
  > ### What's new
  > 
  > **1. Mini player (floating window)**
  > 
  > - A link zone, or an image zone that has a link, can now open its page, or a YouTube video or playlist, in a small floating window on top of the page. You can move it, resize it and close it; you never leave the region.
  > - It is not a video screen: the mini player floats over the page, while a video screen (next item) is part of the 3D scene, on a wall.
  > 
  > **2. Video screens (inside the 3D scene)**
  > 
  > - New zone type `video`: a screen on a wall of the region. The video starts when you walk up to it, a click pauses it, and only the nearest screen talks.
  > - A screen can play a list of videos (previous / next buttons), and can also be a link, a portal or a Home Assistant command.
  > 
  > **3. One sound at a time**
  > 
  > - The radio, the music, the video screens and the YouTube mini player no longer play over each other: you hear the nearest source. New mute button and **N** key (for No sound).
  > 
  > **4. Private messages**
  > 
  > - Click a visitor's avatar, or his name in the chat, to write to him, or type `/dm name message` (`/mp` and `/pm` work too). Each conversation has its own window: you can move it, shrink it or close it without losing the text, and a new message makes it blink. Buttons Ignore and Save the chat. Hosts can turn private messages off.
  > 
  > **5. Zones**
  > 
  > - An image zone can now also be a portal, a radio, a music player or a Home Assistant command: the picture itself is the door, the radio, and so on.
  > - New zone type `model`: place your own 3D model (a `.glb` file) in the region. On its own it is just decoration; give it a link, a portal, a command, a radio or a music and it becomes clickable.
  > - Radio and music zones also work in the overview of the region (outside walk mode).
  > - A radio or music zone can show an illustration (an image) in the Sound window, with an optional link that opens a web page in a new tab.
  > - Creators who have their own zone files in the old format can convert them using this script: `python glb2html.py --convert-zones FILE`; the original is preserved as a `.bak` file.
  > 
  > **6. Other changes**
  > 
  > - Effect proposals: when a region has shiny materials, the page used to pop up a message offering to turn on Reflections (and Light rendering). It now shows a blinking ✦ icon next to Settings; click it to see the question. Settings > "Effect proposals" brings the message back.
  > - The **B** key, which hides the chat panel, works again after a chat message is sent.
  > - The OAR conversion process (`oar2glb`, used by `oars2site`) no longer halts when `convoar` writes an object name ending in a backslash, and it now clearly indicates when an OAR file is corrupted.
  > - Documents and examples brought up to date, in English and French.
  
  > **Web_3d 1.13.0 : mini lecteur, écrans vidéo, un seul son à la fois, messages privés**
  > 
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.12.30) pour avoir les messages privés.
  > 
  > ### Nouveautés
  > 
  > **1. Mini lecteur (fenêtre flottante)**
  > 
  > - Une zone lien, ou une zone image qui a un lien, peut maintenant ouvrir sa page, ou une vidéo ou une liste YouTube, dans une petite fenêtre flottante par-dessus la page. On peut la déplacer, la redimensionner et la fermer ; on ne quitte jamais la région.
  > - Ce n'est pas un écran vidéo : le mini lecteur flotte au-dessus de la page, alors qu'un écran vidéo (point suivant) fait partie de la scène 3D, sur un mur.
  > 
  > **2. Écrans vidéo (dans la scène 3D)**
  > 
  > - Nouveau type de zone `video` : un écran sur un mur de la région. La vidéo démarre quand on s'en approche, un clic la met en pause, et seul l'écran le plus proche parle.
  > - Un écran peut jouer une liste de vidéos (boutons précédent / suivant), et servir aussi de lien, de portail ou de commande Home Assistant.
  > 
  > **3. Un seul son à la fois**
  > 
  > - La radio, la musique, les écrans vidéo et le mini lecteur YouTube ne se superposent pas : on entend la source la plus proche. Nouveau bouton muet et touche **N** (comme No sound).
  > 
  > **4. Messages privés**
  > 
  > - Un clic sur l'avatar d'un visiteur, ou sur son nom dans le chat, pour lui écrire, ou taper `/mp pseudo message`. Chaque conversation a sa fenêtre : on peut la déplacer, la réduire ou la fermer sans perdre le texte, et un nouveau message la fait clignoter. Boutons Ignorer et Enregistrer le dialogue. Les hébergeurs peuvent couper les messages privés (ils passent aussi par le serveur de présence).
  > 
  > **5. Zones**
  > 
  > - Une zone image peut maintenant être aussi un portail, une radio, une musique ou une commande Home Assistant : l'image elle-même est la porte, la radio, etc.
  > - Nouveau type de zone `model` : on pose son propre modèle 3D (un fichier `.glb`) dans la région. Seul, c'est un décor ; avec un lien, un portail, une commande, une radio ou une musique, il devient cliquable.
  > - Les zones radio et musique marchent aussi en vue d'ensemble de la région (hors Promenade).
  > - Une zone radio ou musique peut afficher une illustration (une image) dans la fenêtre Son, avec un lien facultatif qui ouvre une page web dans un nouvel onglet.
  > - Les Créateurs qui ont leurs propres fichiers de zones selon l'ancien format peuvent les convertir avec ce script : `python glb2html.py --convert-zones FICHIER` ; l'original est gardé en `.bak`.
  > 
  > **6. Autres changements**
  > 
  > - Propositions d'effets : quand une région a des matériaux brillants, la page affichait un message pour proposer d'activer les Reflets (et le Rendu léger). Elle affiche maintenant une icône ✦ qui clignote à côté de Réglages ; un clic affiche la question. Dans Réglages la case « Propositions d'effets » remet le message.
  > - La touche **B** qui masque le pavé du chat marche de nouveau après l'envoi d'un message du chat.
  > - La conversion des OAR (`oar2glb`, utilisé par `oars2site`) ne s'arrête plus quand `convoar` écrit un nom d'objet qui finit par une barre oblique inverse, et dit clairement quand un fichier OAR est abîmé.
  > - Documents et exemples remis à jour, en français et en anglais.

### 21/11/2026 : verif_trad à zéro erreur (lot 1.12.45)

- **Demande** (Klaatou) : corriger les 6 erreurs de `verif_trad` laissées par les lots 1.12.30 à 1.12.44.
- **Fait** : `docs/en/MANUAL.md` ligne 1240 : les commandes `/mp`, `/ignore` et `/unignore` s'écrivent comme dans le manuel français (`pseudo`, `tous`), le code en ligne étant identique dans les deux langues (la commande accepte `all` et `tous`) ; `docs/en/SIMPLE_PROCEDURES.md` § 18 : `NOM.zones.json` (et non `NAME.zones.json`).
- **Vérifié** : `verif_trad` sur le manuel et sur les procédures simples : 0 erreur.
- **Non fait** : rien.
- Fichiers : `docs/en/MANUAL.md`, `docs/en/SIMPLE_PROCEDURES.md`, historiques FR et EN, `VERSION`, les deux CHANGELOG.

### 21/11/2026 : documents des lots 1.12.39 à 1.12.43 (lot 1.12.44)

- **Demande** (Klaatou) : mettre les documents à jour, exemples JSON compris.
- **Fait** :
  - `REFERENCE_JSON.md` (FR, EN) § 11.4 : `model`, `scale`, `pitch`, `roll`, `solid`, `actionRadius`, `modelLazy` ; défaut du cône (faux dans le format unifié) ; combinaisons (écran vidéo avec `link`, `portal`, `ha` ; `model` seul ou porteur d'une action) ; trois exemples JSON ;
  - exemple `region.zones.sample.json` : 17 zones (`screen-link`, `screen-portal` ajoutés ; les README disaient 14 alors que le fichier en avait 15) ; README des exemples FR et EN ;
  - manuel : § 5.21 (action de l'écran), § 5.23 (nouveau, modèle posé à part, `--model-lazy`), § 5.19 et § 5.20 et § 7.17 (cône), annexe ;
  - `PROCEDURES.md`, `PROCEDURES_SIMPLES.md` (variante du § 17, nouveau § 18), `DEVELOPPEMENT.md` (ffmpeg des tests vidéo), index, historiques FR et EN.
- **Vérifié** : `samples.py` (17 zones, 16 publiques, écrans vidéo avec action), `doc_options`, `build_reference`, `readme_liens`, `i18n` ; les trois exemples JSON ajoutés à `REFERENCE_JSON.md` sont valides et identiques à ceux du fichier d'exemple.
- **Non fait** : `docs/REFERENCE_OPTIONS.md` est refait par `python build.py` chez Klaatou ; `CREATEURS.md` ne parle pas des zones : inchangé.
- Fichiers : `docs/` (documents ci-dessus), `docs/samples/`, `tests/samples.py`, `VERSION`, les deux CHANGELOG.

### 21/11/2026 : les tests vidéo trouvent ffmpeg tout seuls (lot 1.12.43)

- **Demande** (Klaatou) : `zone_video.py` et `zone_video_liste.py` s'arrêtent sur « ffmpeg absent » quand `ffmpeg.exe` n'est pas dans le PATH ; il faut que les tests le retrouvent.
- **Fait** : nouvelle aide `tests/ffmpeg_chemin.py` : ffmpeg est cherché dans le PATH, sinon dans le fichier `tests/ffmpeg.chemin.txt` (une ligne : le chemin complet de `ffmpeg.exe`, fichier personnel ignoré par git) ; les deux tests l'utilisent, le message d'absence dit où le mettre ; `tests/tout.py` ne la prend pas pour un test.
- **Vérifié** : l'aide dans les trois cas (PATH, fichier, rien) ; `zone_video_liste.py` lancé avec un PATH sans ffmpeg et le chemin dans le fichier ; `tout.py --liste` ne compte pas l'aide.
- **Non fait** : mention dans `docs/fr/DEVELOPPEMENT.md` (faite au lot 1.12.44).
- Fichiers : `tests/ffmpeg_chemin.py` (nouveau), `tests/zone_video.py`, `tests/zone_video_liste.py`, `tests/tout.py`, `.gitignore`.

### 21/11/2026 : actions sur les écrans `video` : lien, portail, commande (lot 1.12.42)

- **Demande** (Klaatou) : un écran `video` peut porter un lien, un portail ou une commande Home Assistant ; la vidéo montre ce que l'action ouvre.
- **Fait** :
  - `video` accepte une action parmi `link`, `portal`, `ha` ; `video` avec `radio` ou `music` reste refusé (message `combo`), comme `mesh` avec `radio` ou `music`.
  - **`link`** : le titre devient un segment cliquable de la barre sous l'écran (souligné et flèche dessinée, jamais de couleur) ; titre = `label` de la zone, sinon nom de la vidéo ; la barre existe aussi pour une vidéo seule (titre seulement, sans les trois icônes) ; avec une liste, le compteur « 2/4 » reste devant le titre et les trois icônes ne changent pas ; `frame: true` ouvre la fenêtre flottante ; le clic sur le plan reste pause / lecture.
  - **`portal` et `ha`** : l'action part **en s'approchant** (la touche E reste inactive sur un écran) ; nouvelle clé **`actionRadius`** (mètres, 2 par défaut, de 0,5 à 50) ; `radius` garde son sens (portée de lecture). Même tranche de hauteur que les tableaux (`boardReach`). Un fichier vidéo introuvable cache l'écran mais ne retire pas l'action.
  - `trigger` et `cone` (avec `video`) et `actionRadius` (avec `link`) sont signalés comme ignorés ; jamais de cône pour un écran (`coneAuto` / `cone_auto` excluent `video`).
  - clés internes `act` (`url`, `portal`, `ha`), `atarget`, `aradius` ; `cleanZone` / `clean_zones`, `zoneIn` / `zone_in` et `zoneOut` / `zone_out` restent miroirs exacts.
  - viewer : menu « Action de l'écran » (aucune, lien, portail, commande) avec ses champs et la distance de déclenchement.
- **Vérifié** : `tests/zones_unifiees.py` (cas Python et JavaScript, aller-retour de l'ancien format, un écran avec portail téléporte à moins de `actionRadius` et pas à la portée de lecture) ; `tests/zone_video_liste.py` (titre-lien d'une vidéo seule et d'une liste, clic sur le titre, reste de la barre et clic sur le plan inchangés) ; nouveau `tests/editeur_video_action.py` (formulaire du viewer, sens inverse, page et fichier de zones générés). Les trois échouent sans le correctif. `i18n`, `dist_a_jour`, `samples`, `zone_video`, `zone_model`, `zones_url_cone`, `zone_cast`, `zone_audio`, `editeur_cone`, `fenetre_son`, `arbitrage_son`, `image_zone`, `pose_promenade`, `v32`, `v36_viewer_lang`, `zone_frame`, `smoke` passent. Non testé ici : Edge, Windows, tactile.
- **Non fait** : documents (`REFERENCE_JSON.md`, manuel, procédures, historiques) à la validation de Klaatou.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `tests/zone_video_liste.py`, `tests/editeur_video_action.py`.

### 21/11/2026 : cône à `false` par défaut dans le format unifié (lot 1.12.41)

- **Demande** (Klaatou) : plus de mélange, le cône n'est plus allumé d'office pour certains genres seulement ; il faut le demander.
- **Fait** :
  - format unifié : sans la clé `cone`, **pas de cône** pour tous les genres (radio, musique, portail, ou toute zone avec un déclenchement `enter` ou `both`) ; `"cone": true` l'allume. `zoneIn` / `zone_in` donnent toujours un booléen ; `zoneOut` / `zone_out` n'écrivent la clé que si elle est vraie.
  - ancien format (présence de `type`) : lu tel quel, comportement d'avant (cône par défaut pour portail, radio, musique et déclenchement autre que `click`). **Une zone ancienne ouverte puis enregistrée par le viewer** garde son aspect : `zoneOut` écrit `"cone": true` quand l'ancien défaut allumait le cône (`coneAuto` en JS, `cone_auto` en Python, miroirs exacts de `coneFor`).
  - viewer : une zone posée a `cone: false` ; le choix « automatique / toujours / jamais » reste (pour les zones de l'ancien format).
  - exemple `region.zones.sample.json` : `"cone": true` ajouté aux trois portails et à la radio, qui gardent leur cône.
  - le cône reste la cible de clic d'une radio ou d'une musique sans visuel : sans lui (nouveau défaut), ouvrir la fenêtre Son se fait par ▲ dans la fenêtre État ou par un modèle ou un tableau cliquable.
- **Vérifié** : `tests/zones_unifiees.py` (défaut en Python et en JavaScript, ancien format écrit en clair, aller-retour comparé avec le cône d'avant rendu explicite) ; `tests/zone_model.py` (zones posées depuis le viewer : cône faux, rien d'écrit). Chaque nouveau contrôle échoue sans le correctif. `samples`, `zones_url_cone`, `zone_cast`, `zone_audio`, `editeur_cone`, `fenetre_son`, `arbitrage_son`, `image_zone`, `pose_promenade`, `v32`, `v36_viewer_lang`, `zone_video` passent.
- **Non fait** : documents (`REFERENCE_JSON.md`, manuel, procédures) à la validation de Klaatou.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `docs/samples/region.zones.sample.json`, `tests/zones_unifiees.py`, `tests/zone_model.py`.

### 21/11/2026 : le modèle d'une radio ou d'une musique est cliquable (lot 1.12.40)

- **Demande** (Klaatou) : le clic sur le modèle d'une radio (`radio.glb`) ne faisait rien, seul le cône ouvrait ou fermait la fenêtre Son.
- **Cause** : en 1.12.39, `mdlReady` (`src/core.js`) excluait `cast` et `audio` des cibles de clic d'un modèle, par copie de la règle de la zone radio sans modèle (`clickable`, qui n'a que le cône comme cible).
- **Fait** : les meshes du modèle d'une zone radio (`radio`) ou musique (`music`) entrent dans les cibles de clic ; le clic appelle le même gestionnaire que le cône (ouvre ou ferme la fenêtre Son, seulement à portée). Le déclenchement `enter` reste sans clic pour `link`, `portal` et `ha`. Une zone radio ou musique sans modèle ne change pas (le cône reste sa seule cible).
- **Vérifié** : `tests/zone_model.py` : deux cas ajoutés (clic sur le modèle d'une zone radio, puis d'une zone musique) ; sans le correctif les deux échouent, avec il passent ; `zones_unifiees`, `zone_cast`, `zone_audio`, `image_zone` passent.
- Fichiers : `src/core.js`, `tests/zone_model.py`.

### 21/11/2026 : zone `model`, un fichier .glb posé à part (lot 1.12.39)

- **Demande** (Klaatou) : poser un petit `.glb` (un poste de radio à l'emplacement d'une zone radio, par exemple) avec position, rotation et taille indépendantes, avec une collision possible, et un chargement qu'on puisse désactiver.
- **Fait** :
  - clé `model` : quatrième « ce qu'on voit » (avec `image`, `video`, `mesh`) ; le fichier est cherché comme une image (relatif au dossier de la région, ou adresse complète) ;
  - réglages : `x`, `y`, `z` (ou `pos`) = origine du `.glb` ; `yaw` (existant), `pitch` et `roll` (radians, comme `yaw` ; affichés en degrés dans le viewer) ; `scale` (0,01 à 100, 1 par défaut) ; `solid: true` (on ne traverse pas le modèle) ;
  - `model` seul est un décor (ni rayon, ni repère, ni nom : les clés `radius`, `showName`, `cone` sont signalées) ; avec `link`, `portal`, `ha`, `radio` ou `music` il porte l'action (cliquable comme un tableau, cône, déclenchement en marchant, poste de radio posé sur une zone radio) ;
  - `solid` : les triangles du modèle s'ajoutent à la grille de collision de la marche (sol et murs) et ses meshes aux rayons de téléportation (double clic) et d'occlusion des clics ; le marqueur d'atterrissage et la pose de zones du viewer l'ignorent ;
  - chargement à la demande : un modèle se charge quand le visiteur (ou la caméra hors promenade) est à moins de `modelLazy` mètres de sa zone (150 par défaut, option `--model-lazy M`, clé de config `modelLazy`) ; **`0` = tous chargés au départ, sans plafond** (désactive le chargement à la demande) ; sinon 16 modèles au plus en même temps (le plus loin est libéré), 2 chargements à la fois ; dans le viewer tout se charge ;
  - mesure dans le bac à sable (Chromium logiciel, serveur local, **estimation** pour un vrai réseau) : 30 modèles de 20 Ko, 0,8 Mo et 9 Mo, dont 8 proches : à la demande 6 chargés en 1,8 s et 42 Mo de mémoire JavaScript, `--model-lazy 0` 30 chargés en 20 s et 110 à 130 Mo ; la page est prête en 0,4 s dans les deux cas ;
  - un fichier introuvable ou illisible ne laisse rien dans la page et écrit un avertissement dans la console (pas d'erreur) ; page ouverte depuis le disque (`file://`) : le navigateur refuse la lecture, comme pour les listes de pistes ;
  - viewer : type « Modèle 3D » dans la liste, champs fichier, taille, inclinaison avant / arrière, inclinaison sur le côté, solide ; le champ « fichier du modèle » existe aussi sur les fiches lien, portail, commande, radio et musique ; la zone est écrite au format du fichier (`model`, `scale`, `pitch`, `roll`, `solid`) ;
  - miroirs exacts : `zoneIn` / `zoneOut` / `cleanZone` (`src/core.js`) et `zone_in` / `zone_out` / `clean_zones` (`src/gen_tpl.py`) ; clés internes `mdl`, `mscale`, `pitch`, `roll`, `solid` ; type interne `model` pour un modèle sans action.
- **Vérifié** : nouveau test `tests/zone_model.py` (chargement, taille, cap, pitch, roll, position `pos`, modèle à 1 km non chargé, fichier absent, clic sur un modèle avec lien, solide arrête le visiteur et pas le modèle sans `solid`, `--model-lazy 0`, plafond de 16 sur 20 modèles proches, viewer) ; en retirant exprès les murs de `solid`, le test échoue ; `zones_unifiees.py` étendu (six cas, Python et JavaScript identiques) ; `samples.py` (zone `statue` et clé `modelLazy` d'exemple) ; `i18n`, `dist_a_jour`, `build_reference`, `smoke`, `paquets`, `image_zone`, `zone_frame`, `zone_video`, `zone_video_liste`, `zone_cast`, `zone_audio`, `zone_pochette`, `zone_apercu`, `zone_distance`, `zones_url_cone`, `zones_numeros`, `lien_image`, `image_noms_gen`, `editeur_cone`, `tuiles`, `tuile_ici`, `pose_promenade`, `portail_interne`, `yaw_etat`, `v32`, `v34`, `v35`, `v36`.
- **Non fait** : documents (`REFERENCE_JSON.md`, manuel, procédures, historiques) à la validation de Klaatou ; `docs/REFERENCE_OPTIONS.md` est refait par `python build.py` chez Klaatou (option `--model-lazy`).
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zone_model.py`, `tests/zones_unifiees.py`, `tests/samples.py`, `docs/samples/region.config.sample.json`, `docs/samples/region.zones.sample.json`.

### 21/11/2026 : clé `pos` pour la position d'une zone (lot 1.12.38)

- **Demande** (Klaatou) : pouvoir recopier tel quel dans `zones.json` une coordonnée copiée depuis la fenêtre H, avec la syntaxe de `config.json` (`"target": [0, 13, 7]`).
- **Fait** :
  - clé `pos` : `[x, y, z]`, autre écriture de `x`, `y`, `z` ; avec les deux, `pos` gagne et un message le dit ; une liste qui n'a pas trois nombres est ignorée et signalée (`zoneIn` dans `src/core.js` et `zone_in` dans `src/gen_tpl.py`, miroirs exacts, messages `posboth` et `posbad`) ;
  - lecture seulement : le viewer et `glb2html.py` continuent d'écrire `x`, `y`, `z`, les fichiers existants restent valides ;
  - « Copier ma position » : nouveau format `[x, y, z]` (JSON), à côté de `URL` et `xyz` (qui ne changent pas).
- **Vérifié** : `zones_unifiees.py` (pos seul, pos avec x, y, z, pos invalide, arrivée avec pos ; JavaScript et Python identiques), `v36.py` (format copié, mémorisé).
- **Documents** : `REFERENCE_JSON.md` § 11.4, manuel (position copiée), procédures, historiques FR et EN.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `tests/v36.py`, documents ci-dessus.

### 21/11/2026 : fin des zones unifiées (lot 1.12.36)

- **Demande** (Klaatou) : finir les zones unifiées ; garder le petit script qui adapte les anciens JSON de zones, pour les rares créateurs qui auraient les leurs.
- **Fait** :
  - un tableau (`image`) se combine avec `portal`, `ha`, `radio` ou `music` : il devient le portail, la commande, la radio ou la musique ; pas de zone au sol ; `radius` et `trigger` valent comme pour un anneau (portail à l'approche) ; clé interne `pic` (miroirs exacts `zoneIn`/`zoneOut` et `zone_in`/`zone_out`, aller-retour sans perte) ;
  - sans `poster`, l'image du tableau sert de pochette dans la fenêtre Son ;
  - viewer : champ « image du tableau » dans les fiches portail, commande, radio et musique ;
  - restent refusés, avec message : écran vidéo avec une action, objet du modèle avec radio ou musique ;
  - le script d'adaptation `python glb2html.py --convert-zones FICHIER` (livré en 1.12.35, original gardé en `.bak`) est à donner aux créateurs qui ont leurs propres zones ; il est décrit dans `REFERENCE_JSON.md` § 11.4 et le manuel § 5.
- **Vérifié** : `zones_unifiees.py` (nouveaux cas tableau + portail / commande / radio / musique, Python et JavaScript identiques, tableau-portail déclenché en marchant dans le cercle), `image_zone.py`, `zone_frame.py`, `lien_image.py`, `image_noms_gen.py`, `paquets.py`, `samples.py`.
- **Non fait** : poser un fichier `.glb` à part (`model`).
- **Documents** : `REFERENCE_JSON.md` § 11.4, manuel § 5.11 et annexe, historiques FR et EN.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, documents ci-dessus.

### 21/11/2026 : format unifié des zones (lot 1.12.35)

- **Demande** (Klaatou) : simplifier les zones (« pas une usine à gaz ») ; la compatibilité avec l'ancien format n'est exigée que pour les zones des paquets publiés.
- **Fait** :
  - une zone se décrit par ce qu'on voit (`image`, `video`, `mesh`, sinon anneau ou panneau avec `shape`) et ce qui se passe (`link`, `portal`, `ha`, `radio`, `music`) ; `arrival` pour un point d'arrivée ; plus de `type` ni de `target` ; chaque clé a un seul sens (le lien de la pochette d'une radio ou d'une musique devient `posterLink`, le dossier des vidéos `videoFolder`) ;
  - lecture : `zoneIn` (`src/core.js`, dans `setZones` : page, coquille, zones relues, viewer) et `zone_in` (`src/gen_tpl.py`, dans `clean_zones`), miroirs exacts ; l'ancien format reste lu tel quel (c'est le format interne : rien ne coûte à le garder) ;
  - écriture au nouveau format partout : `glb2html.py` (`NOM.zones.json`, zones relues), viewer (export des zones, enregistrement dans le dossier de la région, export modulaire, fichier `.reglages.json`) ; les réglages par défaut ne sont pas écrits ;
  - messages : clé inconnue, clé qui ne sert pas à cette zone, deux choses à voir, deux actions, combinaison pas encore possible (tableau avec une autre action qu'un lien, écran vidéo avec une action, objet du modèle avec radio ou musique), zone vide ; affichés par `glb2html.py`, par le viewer à l'import, dans la console pour la page ;
  - `glb2html.py --convert-zones FICHIER` : réécrit une liste de zones ou un `.reglages.json`, l'original dans `FICHIER.bak` ;
  - tableau accroché haut : il se touche si les pieds sont entre 4 m sous son bord bas et 0,5 m au-dessus de son bord haut (avant : 3,5 m autour de son centre, un tableau haut était intouchable) ;
  - exemples (`docs/samples`), zones des paquets (galerie-photos, region-simple) et leurs notices au nouveau format.
- **Vérifié** : nouveau test `zones_unifiees.py` (Python et JavaScript identiques zone par zone et message par message, aller-retour de chaque type de l'ancien format, `glb2html.py` lit, signale et écrit le nouveau format, `--convert-zones` sur une liste et un fichier de réglages, tableau haut atteignable et contre-épreuve : échec avec l'ancienne règle de hauteur) ; batterie complète.
- **Non fait** (lot suivant) : les combinaisons nouvelles (tableau qui joue une musique, tableau-portail…) et la pochette prise sur l'image du tableau ; poser un fichier `.glb` à part (`model`).
- **Documents** : `REFERENCE_JSON.md` § 11.4 réécrit (tableaux par partie, combinaisons, ancien format et correspondance), exemples JSON convertis ; manuel (note au § 5, § 5.11, § 5.19 à § 5.21, § 10.25, annexe) ; index, vue d'ensemble, procédures, créateurs, `docs/samples/README` ; FR et EN.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `docs/samples/*.json`, `paquets/*/site/*.zones.json`, notices des paquets, documents ci-dessus, `dist\`.

### 21/11/2026 : un tableau image ouvre son lien dans la fenêtre flottante (lot 1.12.34)

- **Demande** (Klaatou) : une image qui ouvre le mini-lecteur YouTube (la clé `poster` d'une zone `url` est ignorée : elle ne sert qu'aux zones radio et musique).
- **Fait** : une zone `image` avec `link` accepte `"frame": true` ; le clic ou E ouvre le lien dans la fenêtre flottante, avec les mêmes règles que pour une zone `url` (YouTube, listes, repli en nouvel onglet pour `hop://`, contenu mixte et même origine). La clé n'est écrite que vraie, pour `url` et `image` (`cleanZone` et `clean_zones`). Un tableau avec `link` garde aussi son `trigger` (`"enter"`, `"both"` : le lien s'ouvre en marchant devant le tableau, dans son rayon `radius`, à la hauteur où l'invite « clic ou E » apparaît) ; avant, il était ramené à `"click"`. Case « Ouvrir dans une fenêtre flottante de la page » et choix du déclenchement dans la fiche d'un tableau de l'éditeur. Sans `frame` ni `trigger`, rien ne change.
- **Vérifié** : `lien_image.py` (tableau avec `frame` : E ouvre le lecteur YouTube, aucun onglet ; tableau `"enter"` : la fenêtre s'ouvre en marchant devant, échec sans la correction de hauteur) et `zone_frame.py` (clé gardée pour `url` et `image`, Python et JavaScript identiques) ; `dist\` refait.
- **Documents** : manuel § 5.7.1 et § 5.11 (lien du tableau), `REFERENCE_JSON.md` (`frame`), annexe, historiques FR et EN.
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `tests/lien_image.py`, `tests/zone_frame.py`, `dist\`, documents ci-dessus.

### 21/11/2026 : contrôle complet des documents contre le code (lot 1.12.33)

- **Demande** (Klaatou) : tout vérifier et tout mettre à jour, en français et en anglais.
- **Contrôlé contre le code** : tableau des zones (`cleanZone`, `clean_zones`), options de ligne de commande de tous les outils (y compris les anciens noms), renvois de section, fichiers cités, clés de configuration (`build_cfg` et `REFERENCE_JSON.md` § 11.3), libellés d'interface cités (`fr.json`, `en.json`), touches, valeurs par défaut du serveur de présence, clés `localStorage`, chemins cités dans `DEVELOPPEMENT.md`, `GUIDE.md` et `PROCEDURES.md`.
- **Corrigé** : `REFERENCE_JSON.md` § 11.9 ne citait ni la fenêtre Son (`S`) ni les clés `glb2html_sound`, `glb2html_soundFold`, `glb2html_soundW`, `glb2html_padPos` que le fichier de disposition enregistre ; manuel § 7.66 : nouvelle puce qui liste ce que la page retient dans le navigateur (jusqu'ici absent des documents).
- **Laissé tel quel** : les clés `landingMarker`, `metalEnv`, `roomDefault` et `imageBase` de la configuration ne sont posées par aucune option du générateur (réglage de la page ou valeur interne) ; elles n'entrent pas dans `REFERENCE_JSON.md`.
- Fichiers : `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026 : documents remis à jour pour les lots 1.12.16 à 1.12.31, historiques remis dans l'ordre (lot 1.12.32)

- **Demande** (Klaatou) : contrôler tous les documents et rattraper ce qui manquait, en gardant l'ordre chronologique là où il compte.
- **Constat** : (a) `HISTORIQUE.md` et `HISTORY.md` : les lignes des lots 1.12.15 à 1.12.26 étaient dans l'ordre inverse (chaque ligne avait été insérée au même endroit) et les lots 1.12.27 à 1.12.31 manquaient ; (b) annexe du manuel (§ 13) : l'arbitrage du son (lot 1.12.21) était rangé sous « 1.11.24 à 1.11.29 » et rien ne décrivait les lots après 1.12.15 ; (c) manuel § 10 : aucune section sur les messages privés côté serveur (`--no-dm`, message `dm`, clé `k`) ; (d) README, vue d'ensemble, index, guide et procédures ne disaient rien de la fenêtre Son, de l'arbitrage du son (touche N), des écrans vidéo (vue d'ensemble, index) ni des messages privés, et la vue d'ensemble affichait « version 1.12.0 » ; (e) `CONVERTIR_OARS.md` : les messages du lot 1.12.27 n'étaient décrits nulle part ; (f) deux affirmations devenues fausses : manuel § 5.20 (« la plus forte l'emporte » entre radio et musique, remplacé par la source la plus proche en mètres au lot 1.12.25) et § 7.25 (`--history` « 20 par défaut » : 200 depuis la v37) ; `PROCEDURES_SIMPLES.md` § 15 (deux cases qui s'excluent : trois depuis le lot 1.12.21) et § 14 (pochette et lien du lot 1.12.26 absents).
- **Fait** (documents seulement, aucun code) : historiques FR et EN remis dans l'ordre des lots avec les lignes 1.12.27 à 1.12.32 ; annexe du manuel (§ 13) : bullet de l'arbitrage du son remis à sa place, nouveau bloc « 1.12.16 à 1.12.32 » ; manuel § 7.25 (clic sur l'avatar, ligne rejouée de l'historique) et nouveau § 10.27 (`--no-dm`, protocole `dm` / `dmerr`, clé `k`, données personnelles) ; README FR et EN (touche N, fenêtre Son, arbitrage du son, messages privés, serveur) ; vue d'ensemble (état au 21/11/2026, écrans vidéo, lien en fenêtre flottante, une seule source sonore, messages privés, essais de Klaatou) ; index (quatre entrées) ; guide § 5 ; procédures § 6 (point 10) ; `PROCEDURES_SIMPLES.md` § 14 et § 15 ; `CONVERTIR_OARS.md` (messages du lot 1.12.27) ; manuel § 5.20 et § 7.25 (deux affirmations corrigées). Chaque document modifié l'est dans les deux langues.
- **Vérifié** : `verif_trad.py` sur chaque couple modifié (même nombre d'erreurs qu'avant le lot) ; numéros de section cités relus dans le manuel ; ancres du patch uniques ; rien dans `dist\` ne change.
- **Non fait, décidé avec Klaatou** : `REPRISE.md` (livré à part, règle 23).
- Fichiers : `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `README.fr.md`, `README.md`, `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/INDEX.md`, `docs/en/INDEX.md`, `docs/fr/GUIDE.md`, `docs/en/GUIDE.md`, `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md`, `docs/fr/PROCEDURES_SIMPLES.md`, `docs/en/SIMPLE_PROCEDURES.md`, `docs/fr/CONVERTIR_OARS.md`, `docs/en/CONVERT_OARS.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026 : messages privés, clic sur l'avatar ou le nom (lot 1.12.31)

- **Demande** (Klaatou) : le clic sur un pseudo du chat n'avait pas fonctionné à l'essai ; un clic sur l'avatar ou son nom serait utile, avec une confirmation en cas de clic involontaire.
- **Constat** : le clic sur un pseudo du chat fonctionne dans le test avec une vraie souris (Chromium) ; une cause probable à l'essai : pour un message **rejoué de l'historique**, l'identifiant du visiteur n'est plus celui d'aujourd'hui et le clic se terminait par « n'est plus là ». **Corrigé** : on retrouve alors le visiteur par son pseudo. Si le défaut persiste après ce lot, il faut décrire ce qui s'affiche (message, fenêtre, rien).
- **Fait** : clic simple sur l'avatar, son nom ou sa bulle dans la scène (`core.js`, `peerFromClick`, `viewer.onPeerClick`) : la page demande « Écrire un message privé à X ? » (Oui / Non, disparaît seule au bout de 10 s) et n'ouvre la fenêtre qu'après « Oui ». Un double clic reste la téléportation (le clic simple n'agit qu'après 350 ms sans second clic) ; un visiteur caché derrière un élément plein n'est pas atteint ; sans MP sur le serveur, le clic n'a aucun effet ; un visiteur ignoré n'ouvre rien. `getPresence().peers[].screen` donne la position à l'écran (tests). Le clic sur un pseudo du chat reste direct, sans confirmation.
- **Tests** : `tests/presence_mp_page.py` complété (clic sur l'avatar : question, Non, Oui).
- Fichiers : `src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp_page.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026 : messages privés entre promeneurs, côté page (lot 1.12.30)

- **Demande** (Klaatou) : suite du lot 1.12.29 : une fenêtre flottante par conversation, « Ignorer », enregistrement local ; fermer une fenêtre ne supprime pas son texte ; l'archive tant que la page est affichée n'a pas de limite.
- **Constat** : la clé `k` n'était publiée qu'avec les MP ; sans elle dans les données publiques (`welcome`, `join`), « Ignorer » ne pouvait masquer ni le chat public ni les bulles. **Serveur** (`presence_server.py`) : `Peer.public()` porte maintenant `k` (empreinte tronquée, non réversible).
- **Fait, page** (`core.js`, `template.html`) : `core.js` gère `dm` et `dmerr` (`viewer.sendDM`, `onDM`, `onDMErr`, `setIgnored`, `dmOK`), connaît la clé de chaque visiteur, et n'affiche ni ligne de chat ni bulle d'un visiteur ignoré. Page : une fenêtre flottante par correspondant (déplaçable, réduite ou fermée sans perdre le texte, 8 ouvertes au plus), MP reçu = fenêtre réduite qui clignote (en-tête inversé, sans couleur) sans prendre le focus, clic sur un pseudo du chat, `/mp pseudo message`, `/ignore pseudo`, `/unignore pseudo|tous`, boutons Enregistrer / Ignorer / Ignorés (n) par fenêtre, liste des ignorés dans le navigateur (`web3d.ignore`). Tout est masqué (pseudos non cliquables, `/mp` refusé) si le serveur ne propose pas les MP (`--no-dm`, ancien serveur).
- **Limites** : l'historique rejoué à l'arrivée n'est pas filtré par « Ignorer » (ses anciens messages n'ont pas de clé fiable) ; un visiteur sans identifiant persistant n'est ignoré que le temps de sa connexion.
- **Tests** : `tests/presence_mp_page.py` (réception réduite et clignotante sans focus, réponse et écho, fermeture sans perte, clic sur un pseudo, `/mp`, enregistrement avec BOM, ignorer chat, bulle et MP, mémorisation après rechargement, `/unignore`, serveur `--no-dm`). `tests/presence_mp.py` inchangé.
- **Non essayé ici** : Windows, Edge, tactile.
- Fichiers : `src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp_page.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 20/11/2026 : messages privés entre promeneurs, côté serveur (lot 1.12.29)

- **Demande** (Klaatou) : messages privés entre visiteurs, une fenêtre flottante par conversation, une fonction « Ignorer », enregistrement local des journaux. Ce premier lot est le serveur de présence et son protocole ; la page vient ensuite.
- **Fait** (`presence_server.py`) : nouveau message `dm` `{t:'dm', to:id, text}`. Le destinataire reçoit `{t:'dm', id, name, k, text, ts}` ; l'expéditeur reçoit le même message avec `self:true` et l'id, le nom et la clé du destinataire. `k` est une clé courte et stable du visiteur (empreinte de son identifiant interne), publiée seulement avec les messages privés, pour que la page puisse ignorer quelqu'un même s'il change de pseudo (sans `uid` persistant, elle change à chaque connexion). Un échec répond `{t:'dmerr', to, why}` avec `why` = `off`, `rate`, `gone` (inconnu, spectateur, autre salon) ou `self`. Cadence propre, mêmes valeurs que le chat (`--chat-gap`, `--chat-burst`). Promeneurs seulement : un spectateur ne peut pas écrire. Jamais diffusé, jamais gardé dans l'historique, jamais écrit dans la console (seulement l'événement, expéditeur -> destinataire). Nouvelle option `--no-dm` ; le message `welcome` porte `dm` (vrai sauf avec `--no-dm`), absent chez un ancien serveur : la page masquera alors la fonction.
- **Décisions** (Klaatou, 20/11/2026), pour les lots suivants (page) : fermer la fenêtre d'une conversation n'efface pas son texte (il réapparaît à la réouverture) ; l'archive d'une conversation gardée tant que la page est affichée n'a pas de limite de taille ; un seul mécanisme « Ignorer » (par clé, mémorisé dans le navigateur : messages privés, messages publics et bulles de la personne) ; enregistrement local par un bouton, même format de texte que l'enregistrement du chat.
- **Tests** : `tests/presence_mp.py` (remise et écho, tiers, erreurs, valeurs invalides, spectateur, stabilité de la clé, historique, cadence, `--no-dm`, console sans le texte). Sur la 1.12.28 il échoue dès la première vérification.
- **Non essayé ici** : Windows, Edge, tactile.
- Fichiers : `src/presence_server.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp.py`, `docs/REFERENCE_OPTIONS.md` (refait par le build), `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 19/11/2026 : propositions d'effets : icône clignotante au lieu de la bulle (lot 1.12.28)

- **Demande** (Klaatou) : plus de message qui s'impose (« Cette région contient 27 matériaux brillants… Activer les reflets à 60 % ? ») ; une icône qui clignote pour le proposer, avec un sélecteur.
- **Fait** (`template.html`) : la proposition du rendu léger et celle des reflets passent par `fxPropose` : par défaut une icône `#fxHint` (✦, clignotement noir et blanc de la barre « Marche », fixe en mouvement réduit, infobulle) apparaît à gauche de « Réglages » ; son clic affiche la ou les questions Oui / Non, inchangées. Toucher au curseur des reflets retire la proposition en attente. Réglages > « Propositions d'effets » : icône clignotante (défaut) ou message tout de suite ; retenu dans `glb2html_visitor` (`fxAsk`).
- **Tests** : `tests/reflets_metal.py` (section 9 : icône, clic, « Non » retenu, curseur, sélecteur, rechargement ; sections 8 et suivantes en mode message), `tests/v42.py` (passe par l'icône). `v36_lang` et `v37` échouaient déjà avant ce lot dans le bac à sable.
- **Non essayé ici** : Windows, Edge, tactile.
- Fichiers : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `tests/reflets_metal.py`, `tests/v42.py`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 19/11/2026 : oars2site : noms de convoar à barre finale et OAR abîmé (lot 1.12.27)

- **Constat** (Klaatou) : sur 195 régions, 5 échecs. Trois (`breakout-zone-oscc13-2013`, `knowledge-transfer-center`, `quest-for-illumination`) : `.gltf invalide : Invalid control character`, car convoar écrit `"name": "banc\",` (barre finale non doublée) ; une (`adult-dragonfyre-2023-update`) : archive abîmée, trace `zlib.error` ; une (`winterland`) : convoar n'écrit pas un `.buf` (non traité ici).
- **Fait** (`tools/oar2glb.py`) : `load_gltf` répare, seulement si la lecture normale échoue, les valeurs texte qui finissent par un nombre impair de barres (une barre ajoutée) et le dit dans le journal ; le motif qui double les barres isolées consomme maintenant les paires (un nom comme `C:\\x` n'était plus lu correctement). `oar_scan` transforme `zlib.error`, `EOFError` et `tarfile.ReadError` en message « l'OAR est abîmé » (télécharger ou exporter de nouveau), sans trace.
- **Test** : `tests/gltf_barre_finale.py` (noms cassés, CRLF, fichier valide inchangé, JSON réellement invalide, OAR abîmé, vide, tronqué).
- **Reste** : `winterland` (`.buf` jamais écrit par convoar, code retour 0) ; à décider.
- Fichiers : `tools/oar2glb.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/gltf_barre_finale.py`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 19/11/2026 : exemples : pochette et lien sur la zone radio (correction du lot 1.12.26, sans changement de version)

- **Constat** (Klaatou) : `poster` et `link` n'étaient que sur la zone `audio` de l'exemple, pas sur la zone radio.
- **Fait** : `dance-floor` (`cast`) porte `poster` et `link` dans `docs/samples/region.zones.sample.json` et dans l'exemple de `REFERENCE_JSON.md` (FR et EN) ; les deux `README` des exemples le disent. `tests/samples.py` passe (le nettoyage garde les clés).

### 19/11/2026 : manuel : pochette et lien des zones radio et musique (documentation du lot 1.12.26, sans changement de version)

- **Demande** (Klaatou) : les docs d'aide pour essayer une pochette sur une zone `cast`.
- **Fait** : § 5.19 (`cast`) et § 5.20 (`audio`) du manuel, en français et en anglais : clés `poster` et `link`, champs du viewer, exemple à la main dans `NOM.zones.json`. Fichiers : `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`.

### 19/11/2026 : pochette et lien des zones radio et musique (lot 1.12.26)

- **Demande** (Klaatou) : une pochette dans la fenêtre Son pour la radio et la musique qui parlent, avec un lien facultatif.
- **Fait** : les zones `cast` et `audio` acceptent `poster` (image : nom relatif à la région ou adresse `http(s)`, extension comprise) et `link` (adresse `http(s)` ou `hop://`, 600 caractères au plus) ; les clés ne sont écrites que si elles sont remplies. La fenêtre Son montre la pochette (96 px au plus, 128 au toucher) de la source qui parle, au-dessus des lignes ; avec `link`, un clic ou Entrée ouvre la page dans un nouvel onglet (`hop://` dans l'onglet) ; sans lien, la pochette n'est pas cliquable ; image introuvable ou zone sans pochette : rien. Viewer : champs « Pochette » et « Lien de la pochette » pour la radio et la musique.
- **Miroir** : `cleanZone` (`core.js`) et `clean_zones` (`gen_tpl.py`) écrivent les mêmes clés ; `poster` et `link` sont ignorés pour les autres sortes.
- **Non essayé ici** : Windows, Edge, vrai toucher. Pas de panneau 3D (plus tard).
- Fichiers : `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/samples/region.zones.sample.json`, `tests/zone_pochette.py`, historique, `VERSION` `1.12.26`. Reste à mettre à jour : manuel (§ 5.19 et 5.20).

### 19/11/2026 : la source la plus proche en mètres parle (lot 1.12.25)

- **Constat** (Klaatou) : (1) après ses essais de la fenêtre YouTube, l'écran ne prend plus le dessus sur la radio quand il s'en approche ; après F5, si ; (2) le nez sur la radio, c'est l'écran à 14 m qui parle.
- **Causes** (`template.html`) : (1) cocher une source, choisir un flux ou passer une piste la rend prioritaire (1.12.22), et la priorité reste tant que sa zone est à portée : la radio, grande, la gardait ; (2) le 1.12.22 donnait toujours la parole à l'écran qui joue (gain + 1), sans regarder la distance.
- **Fait** : la source la plus proche **en mètres** parle (le gain comparait des portées différentes) ; quand un écran à son entre dans le champ (nouveau parleur dans `onVideoTalk`), la priorité collée est effacée ; un geste ensuite la repose.
- Fichiers : `src/template.html`, `tests/arbitrage_son.py`, manuel (§ 5.22), historique, `VERSION` `1.12.25`.

### 19/11/2026 : la fenêtre flottante ne garde plus le clavier (lot 1.12.24)

- **Constat** (Klaatou, `tests/zone_frame.py`) : « autre zone https : une seule fenêtre » échoue chez lui, jamais ici (YouTube y est inaccessible) ; la ligne de diagnostic ajoutée au test donne `IFRAME` pour l'élément qui a le focus.
- **Cause** (`template.html`, `frameOpen`) : le vrai lecteur YouTube prend le focus clavier à son chargement ; les touches (E, et la marche en promenade) partent alors dans l'iframe et non dans la page.
- **Fait** : à la fin du chargement de l'iframe, puis 0,3, 0,8, 1,5 et 3 s plus tard, la page reprend le focus si c'est l'iframe qui l'a ; un clic dans le lecteur le lui redonne ensuite.
- **Limite** : le focus pris plus de 3 s après le chargement n'est pas repris ; essai sur un vrai lecteur par Klaatou (`zone_frame.py` et la marche avec la fenêtre ouverte).
- Fichiers : `src/template.html`, `tests/arbitrage_son.py`, manuel (§ 5.7.1), historique, `VERSION` `1.12.24`.

### 19/11/2026 : lecteur YouTube et icône du bouton muet (lot 1.12.23)

- **Constat** (Klaatou, essai du 1.12.22) : les deux icônes de haut-parleur (muet et volume) sont identiques quand le son n'est pas coupé ; le lecteur YouTube de la fenêtre ne démarre plus seul et ne gère plus sa playlist.
- **Cause** (`template.html`, `ytEmbed`) : le 1.12.22 avait ajouté `enablejsapi=1` à la ligne de l'adresse du lecteur avec un commentaire `//` au milieu de la ligne : la suite (`list`, la liste de lecture, et `autoplay`) était devenue du commentaire.
- **Fait** : ligne rétablie, `enablejsapi` retiré et la demande de pause avec lui (la page ne peut pas arrêter le lecteur : un geste sur une source reprend la main pour la radio, la musique et les écrans, et la vidéo YouTube continue) ; le bouton muet dessine toujours une croix sur le haut-parleur et passe en fond noir quand le son est coupé.
- Fichiers : `src/template.html`, `tests/arbitrage_son.py`, manuel (§ 5.22), historique, `VERSION` `1.12.23`.

### 19/11/2026 : correctifs de l'arbitrage du son (lot 1.12.22)

- **Constat** (Klaatou, essai du 1.12.21) : l'écran à son ne prend pas le dessus sur la radio ; après un clic sur l'écran, la ligne et le choix des flux de la radio disparaissent ; pas de bouton haut-parleur barré ; la fenêtre YouTube ne coupe pas la radio ; une page autre que YouTube n'a pas de raison de couper le son.
- **Causes** (`template.html`) : (1) la règle « le gain le plus fort » compare des portées différentes : une radio à grande portée gagnait même à 5 m d'un écran ; (2) l'arbitrage donnait `null` à la source qui ne parle pas, donc sa ligne et son choix de flux disparaissaient (le manuel disait pourtant qu'ils restaient) ; (3) le bouton avait la classe `sndV`, donc la même position que le bouton du volume, dessous ; (4) l'iframe n'est dans la page qu'après `load()` : `srcRefresh()` ne la voyait pas, seule la vidéo (relue en continu) se taisait ; (5) tout iframe coupait le son.
- **Fait** : un écran à son qui joue passe devant la radio et la musique (le geste du visiteur reste prioritaire) ; la source qui ne parle pas garde sa ligne (« une autre source parle »), son choix de flux et ⏮ ⏭ ; bouton muet à `right:70px` ; `srcRefresh()` aussi après l'ajout au document ; seule une page YouTube coupe les sources, et un geste sur une source (case, flux, piste, écran) la remet, avec une demande de pause au lecteur (`enablejsapi`, non essayée) ; textes « son coupé : touche N ou fenêtre YouTube ».
- Fichiers : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/arbitrage_son.py`, manuel (§ 5.22), historique, `VERSION` `1.12.22`.

### 19/11/2026 : une seule source sonore à la fois, bouton muet, touche N (lot 1.12.21)

- **Demande** (Klaatou) : que la musique, la radio, le son d'une vidéo et YouTube ne se superposent plus ; un bouton muet aussi pour les vidéos, dans la fenêtre Son.
- **Fait** (`template.html`, `core.js`) : un seul arbitrage pour la radio, la musique et le son des écrans vidéo (le plus proche parle ; un geste du visiteur passe devant : flux choisi, piste suivante ou précédente, clic sur un écran) ; `core.js` signale à la page l'écran à son le plus proche (`onVideoTalk`) et le clic du visiteur (`onVideoAct`) ; case « Vidéos des zones » (Réglages et fenêtre Son), exclusive avec les deux autres ; ligne « Vidéo » dans la fenêtre Son ; bouton muet (haut-parleur barré) et touche N ; une fenêtre flottante qui charge une page fait taire les trois sources (son d'un iframe non contrôlable).
- **Limites** : la pause d'une vidéo YouTube de la fenêtre n'est pas essayée ; deux vrais écrans avec une vraie radio ensemble non essayés.
- **Contrôle** : nouveau `tests/arbitrage_son.py` ; `fenetre_son`, `zone_video`, `radio_flux`, `zone_cast`, `touche_b`, `chat_replie` et `i18n` repassent.
- Fichiers : `src/template.html`, `src/core.js`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/arbitrage_son.py`, manuel (§ 5.22, § 7.66, touche N), historique, `VERSION` `1.12.21`.

### 18/11/2026 : touche B sans effet après un message envoyé (lot 1.12.20)

- **Constat** (Klaatou) : par moments la touche B n'a aucun effet, le bloc de chat ne bouge pas, alors que le chat fonctionne ; sans autre visiteur ; `--idle-walk` à 0 ; la durée d'ouverture de la page n'y est pour rien.
- **Cause** (`template.html`, gestionnaire de touches du chat) : après un envoi avec Entrée, la saisie reste ouverte ; un clic sur la scène retire le focus au champ (`core.js`, `blur`) sans fermer la saisie (`inp.hidden` reste faux). Entrée, Échap et B exigeaient `inp.hidden` ou le focus dans le champ : plus aucun ne pouvait agir. Reproduit dans un navigateur de test : message envoyé, clic sur la scène, B sans effet.
- **Correctif** : saisie ouverte sans le focus : **Entrée** lui rend le focus, **Échap** la ferme, **B** la ferme et replie le bloc. Rien ne change quand le champ a le focus ou que la saisie est fermée.
- **Contrôle** : nouveau `tests/touche_b.py` (envoi, clic sur la scène, B, Entrée, Échap ; B après choix d'un flux de radio, après marche).
- `VERSION` : `1.12.20`.

### 18/11/2026 : README remis à jour (zones multimédias)

- **`README.fr.md` et `README.md`** : la liste des fonctions ajoute les écrans vidéo et les liens en fenêtre flottante ; la section Zones citait encore seulement les images, elle liste maintenant radio, musique, vidéo et fenêtre flottante, avec les renvois au manuel (§ 5.7.1, 5.19 à 5.21).
- Aucun code touché : `dist\` ne change pas. `VERSION` : `1.12.19`.

### 18/11/2026 : manuel § 5.19 à 5.21 : puces denses découpées en sous-listes ; essai radio sur téléphone

- **Demande de Klaatou** : les puces très denses des zones radio, musique et vidéo du manuel sont découpées en sous-listes.

- **`MANUEL.md` et `MANUAL.md`** (§ 5.19, 5.20, 5.21) : chaque puce de plus de 420 caractères garde sa première phrase (le titre en gras) et passe ses phrases suivantes en sous-puces ; les « trois cas » de la radio qui ne joue pas et les deux façons de refaire `playlist.json` (**(1)**, **(2)**) deviennent des sous-puces de second niveau. Le texte n'est pas changé, il est seulement découpé.

- **Essayé** (§ 5.19) : un testeur a essayé, sur un téléphone, la région avec la radio à plusieurs flux, changement de flux compris : tout passe (modèle et navigateur non relevés).

- Aucun code touché : `dist\` ne change pas. `VERSION` : `1.12.18`.

### 18/11/2026 : listes plus lisibles dans les documents

- **Demande de Klaatou** : la cellule du `README` des exemples qui énumère les zones était illisible (et une virgule manquait avant « radio » depuis le lot 1.12.16).

- **`docs/samples/README.fr.md` et `README.md`** : la cellule de `region.zones.sample.json` est courte ; une section « Les zones de l'exemple » donne la liste, une ligne par sorte, avec les `id`.

- **Annexe du manuel** (§ 13, `MANUEL.md` et `MANUAL.md`) : le tableau « Version / Ce qu'elle a apporté » (cellules de 10 à 18 éléments séparés par des points-virgules) devient, par version, un titre en gras suivi d'une liste. Même contenu, mêmes renvois ; la phrase d'introduction dit « la liste » au lieu de « le tableau ».

- **Pas touché** : les cellules longues qui décrivent une seule option (`--reencode`, `--update`, touche F) : ce sont des explications, pas des énumérations.

- Aucun code touché : `dist\` ne change pas. `VERSION` : `1.12.17`.

### 18/11/2026 : exemples de zones multimédias (JSON) et fichier d'exemple remis à jour

- **Demande de Klaatou** : des exemples de blocs JSON avec tous les paramètres des zones multimédias.

- **`REFERENCE_JSON.md`** (FR et EN, § 11.4) : huit exemples complets (écran vidéo avec un fichier et du son, avec une liste lue dans un dossier, avec `tracks` ; musique avec un dossier, avec `tracks` ; radio à plusieurs `streams` ; tableau avec `link` ; lien avec `frame`), chacun sous un titre (un JSON n'a pas de commentaires : le titre et l'`id` disent ce qu'il montre). Le tableau de l'exemple passe à quatorze zones.

- **`docs/samples/region.zones.sample.json`** : 14 zones. **Remis à jour** : la radio `dance-floor` utilise `streams` (elle gardait l'ancienne clé `target`) ; **ajoutés** : `ambiance` (`audio`), `screen-clip` et `screen-list` (`video`), `video-page` (`url` avec `frame`). Le fichier est écrit par `clean_zones`, donc identique à ce que la page écrit. `tests/samples.py` : 13 zones publiques au lieu de 9.

- **Constat** : sur `main`, trois contrôles de `tests/samples.py` échouaient déjà (zones « déjà propres », « une zone de chaque sorte », profil `perso`) parce que l'exemple était resté à l'état de la 1.10.35 ; ils passent avec ce lot.

- Aucun code touché : `dist\` ne change pas. `VERSION` : `1.12.16`.

### 18/11/2026 : documents des lots 1.12.3 à 1.12.14 (zones lien en fenêtre flottante, écrans vidéo)

- **Demande de Klaatou** : mettre à jour d'un coup les documents en retard depuis le lot 1.12.3.

- **`REFERENCE_JSON.md`** (FR et EN, § 11.4) : huit sortes de zones ; type `"video"` ; `radius`, `w`, `h`, `target` pour l'écran vidéo ; `folder` et `tracks` valables pour `video` ; nouvelles clés `sound` et `frame` ; `cone` sans effet sur un écran vidéo.

- **Manuel** (`MANUEL.md`, `MANUAL.md`) : § 5.7.1 (fenêtre flottante, clé `frame`, YouTube et listes, cas sans cadre, **limite connue : Edge sans accélération matérielle peut laisser un rectangle fantôme**) ; nouveau § 5.21 (zone `video` : fichier, lecture, clic, son, listes, `--video-list`, barre de pistes, radio et musique en vue d'ensemble, diagnostic, essayé et non essayé) ; annexe (§ 13) : ligne des lots 1.12.3 à 1.12.15.

- **`PROCEDURES_SIMPLES.md`** (FR et EN) : nouveau § 17 « Mettre un écran vidéo dans une région » ; § 16 étape 3 : renvoi au § 17. `VUE_ENSEMBLE.md` et `OVERVIEW.md` : la vidéo sur un écran n'est plus une idée.

- **Historiques** (`HISTORIQUE.md`, `HISTORY.md`) : une ligne par lot, 1.12.3 à 1.12.15.

- Aucun code touché : `dist\` ne change pas. `VERSION` : `1.12.15`.

- **Reste à mettre à jour** : `REPRISE.md` (à la demande de Klaatou, règle 23).

### 18/11/2026 : écrans vidéo : le son ne retombe plus en muet au changement de piste

- **Signalé par Klaatou** : sur un écran à liste, le son arrivait environ 2 s après l'image à chaque changement de piste (le Diagnostic disait « son demandé mais muet »).
- **Cause** : un secours deviné d'après l'état « en pause » de l'élément coupait le son 5 s dès qu'une piste changeait, car le chargement d'une nouvelle piste met l'élément en pause un instant.
- **Correctif** : ce secours est supprimé. Le son n'est coupé que si le navigateur refuse réellement la lecture avec son (erreur `NotAllowedError`) : l'écran joue alors muet et le son est retenté 5 s plus tard.
- Tests : fin de piste et icônes précédente / suivante gardent le son ; refus simulé du navigateur. Le refus réel d'Edge n'est pas testé ici.

### 18/11/2026 : écrans vidéo : barre de pistes escamotable (icônes) ; son réglé avant le démarrage

- **Demande de Klaatou** : des icônes pour parcourir les vidéos d'une liste, sur une ligne d'état escamotable sous l'écran ; et le son démarrait un peu en retard.
- **Barre de pistes** : sous un écran qui a une **liste de plusieurs pistes**, une barre noire de la largeur de l'écran affiche « 2/4 nom » et trois icônes dessinées (pas de caractères, donc aucune dépendance aux polices) : précédente, pause / lecture (l'icône change selon l'état), suivante. Elle est **escamotée** : visible quand la souris survole l'écran ou la barre, quand le viseur de la promenade (pointeur capturé) est sur l'écran, et 3 secondes après chaque clic ou changement de piste. Un clic sur le texte de la barre ne fait rien. Un écran à fichier unique ou à une seule piste n'a pas de barre : le clic sur l'écran reste pause / lecture.
- **Les bords cliquables de la 1.12.12 sont retirés** : un clic sur l'écran, bords compris, est toujours pause / lecture. L'infobulle d'une liste parle de la barre.
- **Son** : il était appliqué à la décision de lecture suivante (jusqu'à ~150 ms après le démarrage muet) ; il est maintenant calculé pour tous les écrans à chaque décision et appliqué juste avant le premier `play()` de chaque piste. Cause établie par mesure : sans ce réglage, les trois démarrages du test étaient muets.
- Tests : `tests/zone_video_liste.py` (barre : survol, escamotage, icônes, texte, délai de 3 s, pas de barre sur fichier unique) et `tests/zone_video.py` (son avant le démarrage).

### 18/11/2026 : zones vidéo, étape 3 : listes de vidéos, précédente / suivante

- **Demande de Klaatou** : une liste de vidéos pour un même écran, comme les fichiers son d'une zone audio, avec précédente / suivante.
- **Clés `folder` et `tracks`** sur une zone `video` **sans `target`** : `tracks` est la liste écrite dans la zone ; sans elle, la liste est le fichier `<dossier>/playlist.json` (tableau de noms ou `{ "tracks": [...] }`), cherché dans `medias/<dossier>/` puis `<dossier>/`, comme pour l'audio. Avec un `target`, c'est lui qui gagne (un seul fichier). Un nom peut être une adresse `http(s)` ou un chemin `/…`.
- **Lecture** : les pistes s'enchaînent dans l'ordre et reprennent à la première après la dernière ; une liste d'une seule piste joue en boucle. Chaque piste a son rapport largeur / hauteur (l'écran s'adapte si `h` vaut 0). Une piste illisible est sautée ; si aucune ne se lit, ou si la liste est vide, l'écran disparaît (message dans la console).
- **Précédente / suivante** : un clic sur le **bord droit** (20 % de la largeur) de l'écran passe à la piste suivante, sur le **bord gauche** à la précédente ; ailleurs, pause / lecture comme en 1.12.10. Sans liste (ou une seule piste), tout l'écran reste pause / lecture. L'infobulle l'explique ; le Diagnostic donne « piste N/total : nom ».
- **Outil** : `glb2html.py --video-list DOSSIER` écrit `DOSSIER/playlist.json` (mp4, webm, m4v, ogv ; ordre alphabétique, nombres comparés comme des nombres), avec `--dry-run`. **Éditeur du viewer** : champ « Dossier de vidéos » et bouton « Mettre à jour la liste (playlist.json) » (choix du dossier de la région, comme pour l'audio).
- Tests : `tests/zone_video_liste.py` (nouveau).
- Limites : pas de lecture aléatoire ; les listes ne se lisent pas dans l'aperçu du viewer (le panneau de l'éditeur ne joue pas la vidéo) ; fichiers du viewer local non testés ; Edge sans accélération et gros fichiers non testés.

### 18/11/2026 : radio et musique des zones en vue d'ensemble (portée mesurée depuis la caméra)

- **Demande de Klaatou** : les médias doivent être disponibles tout le temps, comme les images et les écrans vidéo, pas seulement en promenade.
- **Hors promenade** (vue d'ensemble, avant la promenade), la radio et la musique des zones jouent quand la **caméra** est à portée : distance en 3D (la hauteur compte) de la caméra à la zone, ou à son élément si elle y est liée ; plus de fenêtre de hauteur −4 / +8 m. La ligne « Radio » / « Musique » donne la distance de la caméra, comme en promenade. En promenade, rien ne change : c'est le visiteur qui compte.
- Hors promenade, seules la radio et la musique sont suivies : pas d'invite « clic ou E », pas d'entrée dans une zone, pas d'éditeur (les zones ne jouent pas dans l'éditeur du viewer).
- Le son exige toujours un premier clic ou une première touche dans la page, et le réglage Son (cases Radio / Musique des zones, volume) s'applique comme avant.
- Piège : en orbite la caméra est souvent haut et loin ; une zone de 20 m n'est alors rarement à portée.
- Test ajouté : `tests/zone_apercu.py`. `tests/zone_cast.py` : le retour en vue globale n'exige plus que la ligne soit cachée (la caméra reste parfois dans la zone des 2 fois la portée : elle dit « hors de portée »).

### 18/11/2026 : zones vidéo : clic sur l'écran = pause / lecture

- **Demande de Klaatou** : arrêter ou relancer une vidéo en cliquant dessus, comme dans un lecteur.
- Un clic sur un écran qui joue l'arrête ; un nouveau clic la relance. L'infobulle au survol indique « clic : pause / lecture » (elle montrait la cible).
- L'arrêt par clic dure tant que le visiteur reste à portée : en sortant de la portée puis en revenant, l'écran rejoue seul. Tourner le dos ne l'annule pas.
- Le clic ne déclenche aucune action de zone et n'envoie rien à la présence. Sans effet sur un écran hors portée, pas encore chargé ou en échec ; un écran masqué (fichier absent) ne capte plus les clics.
- Diagnostic : l'état « arrêtée par un clic » s'ajoute aux états existants.

### 18/11/2026 : zones vidéo, étape 2 : le son (clé `sound`)

- **Clé `sound: true`** sur une zone `video` : l'écran a du son. Sans la clé, il reste muet comme en 1.12.7.
- **Un seul écran parle** : parmi les écrans à son qui jouent, le plus proche du visiteur ; les autres continuent de jouer, muets. Volume = (1 − distance / portée) × volume radio / musique de la fenêtre Son (minimum 5 % de ce niveau), comme les zones audio.
- Le son suit le réglage Son (case « Sons » cochée) et ne démarre qu'après un premier clic ou une première touche, exigence du navigateur. Si le navigateur refuse quand même le son, l'écran retombe en muet et réessaie 5 secondes plus tard.
- **Éditeur** : champ « Son de l'écran » (muet / avec son). **Diagnostic** : la ligne Vidéo indique « son N % » ou « son demandé mais muet ».
- Limites : la radio et la musique des zones continuent de jouer en même temps qu'un écran à son ; pas encore de liste de fichiers (étape 3).

### 18/11/2026 : zones vidéo : la portée suit le visiteur, pas la caméra

- **Défaut signalé par Klaatou** : en vue libre, la vidéo ne s'arrêtait pas quand le visiteur s'éloignait (la caméra restait près de l'écran).
- **Correction** : en promenade, la distance à l'écran est mesurée depuis le visiteur (hauteur des yeux), comme pour les zones audio ; le champ de vision (écran dans l'image ou non) reste mesuré depuis la caméra. Hors promenade, la caméra sert toujours de référence.
- Test ajouté : vue libre, caméra devant l'écran, visiteur loin → pause ; visiteur de retour à portée → lecture.

### 18/11/2026 : zones vidéo, étape 1 (type `video`)

- **Demande de Klaatou** : des écrans vidéo comme dans OpenSim, avec le même fonctionnement que les tableaux « image » pour la cible. Étapes décidées : 1) un écran avec un fichier, lecture à portée ; 2) le son selon la distance (`sound: true`) ; 3) une liste de fichiers (`folder`, `playlist.json`, comme les zones audio). Choix de Klaatou : muet par défaut, tous les écrans à portée jouent, le son seulement du plus proche (étape 2).
- **Zone `video`** : un tableau plaqué sur un mur (comme `image`) dont la texture est un fichier vidéo. Clés : `target` (nom de fichier ou adresse), `w`, `h` (0 = d'après le rapport de la vidéo), `radius` (20 m par défaut, 0,5 à 200), `x y z yaw`, `label`. Pas de `mesh`, `cone`, `link` ni `trigger` utile : rien à cliquer.
- **Nom du fichier** : comme une image. Nom nu (`clip`) : `medias/clip.mp4`, `.webm`, `.m4v`, `.ogv`, puis le dossier de la région ; avec extension : tel quel dans `medias/` puis dans le dossier ; adresse `https:` ou chemin `/…` tel quel (autre site : il doit autoriser le CORS, sinon WebGL refuse la texture). `javascript:`, `data:`, `blob:` refusés.
- **Lecture** : rien n'est demandé au serveur avant d'être à portée (`radius`) et dans le champ de la caméra. La vidéo joue alors, en boucle, **sans son**, et se met en pause une seconde après avoir tourné le dos ou quitté la portée, ou si l'onglet est caché. Au plus 8 vidéos jouent à la fois (les plus proches). Mouvement réduit demandé au système (`prefers-reduced-motion`) : première image seulement.
- **Éditeur** : type « Vidéo (écran sur un mur) », champs fichier, largeur, hauteur, portée ; dans l'éditeur l'écran est un panneau avec le nom du fichier, la vidéo ne joue pas. `Copier le diagnostic` donne une ligne par écran (fichier lu, état).
- **Code** : `core.js` (`videoPlane`, `videoTick`, `cleanZone`), `gen_tpl.py` (`clean_zones`, même résultat), `viewer_tpl.html`, `i18n`. Les écrans vidéo ne sont pas des zones proches (pas d'invite « clic ou E »).
- **Test** : `tests/zone_video.py` (23 contrôles, vidéos d'essai fabriquées avec ffmpeg, page servie en http) : nettoyage JavaScript = Python, rien de demandé hors de portée, nom nu, lecture muette en boucle, pause en tournant le dos et en s'éloignant, reprise, écran lointain chargé seulement à l'approche, fichier absent, `javascript:`, mp4 H.264, plafond de 8, texture réellement dessinée, mouvement réduit. Cinq défauts introduits exprès (jamais de pause, chargement immédiat, plus de plafond, texture non appliquée, pas de test de champ) le font échouer.
- **Change en `dist\`** après `python build.py` : `glb2html.py`, `index.html`, `glb-viewer.html`, `carte.html` (elle embarque le dictionnaire de langues). `VERSION` : `1.12.7`.
- **Limites de l'étape 1** : pas de son ; pas de légende `.txt` (le titre se lit dans le nom du fichier, après le premier tiret, comme les images) ; le fichier se télécharge en entier (`preload`) une fois à portée ; dans `glb-viewer.html` (fichiers locaux sans serveur), la vidéo ne se charge pas : il faut une page servie en http. Non essayé : Edge sans accélération matérielle (rendu logiciel), grosses vidéos, serveur sans CORS.

### 18/11/2026 : fenêtre flottante : ouverte à gauche, centrée en hauteur ; le ↗ ferme la fenêtre

- **Demande de Klaatou** : en bas à droite, la fenêtre laissait voir le rectangle fantôme d'Edge (sans accélération matérielle) juste au-dessus d'elle dès l'ouverture ; au centre gauche, plus de fantôme tant qu'on ne déplace rien.
- **Pourquoi ça marche** : le fantôme est le symétrique de la zone du lecteur par rapport à la ligne médiane de l'écran. Une fenêtre centrée en hauteur contient ce symétrique, qui est donc caché dessous. Une fois déplacée vers le haut ou le bas, le fantôme réapparaît (limite connue, voir 1.12.5).
- **Change** (`src/template.html`) : `#frameWin` est placée par `left:16px` et `top:calc((100vh - hauteur) / 2)` au lieu de `right:16px;bottom:72px`. Le glissement (qui pose `left`/`top`) n'est pas touché.
- **Bouton ↗** (demande de Klaatou) : ouvre l'adresse dans un nouvel onglet **et ferme** la mini-fenêtre (`src/template.html`).
- **Test** : `tests/zone_frame.py` passe à 28 contrôles (position d'ouverture : à gauche, et symétrique du lecteur contenu dans la fenêtre ; le ↗ ferme la fenêtre). Le contrôle de déplacement tire maintenant la fenêtre vers la droite (elle part de `left:16px` et butte à 0 vers la gauche).
- **Change en `dist\`** après `python build.py` : `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION` : `1.12.6`.

### 18/11/2026 : fenêtre flottante : retrait du masquage pendant le glissement

- **Constat de Klaatou** (Edge, accélération matérielle désactivée exprès pour garder le GPU à l'IA ; `edge://gpu` : WebGL, rastérisation et compositing en logiciel) : le rectangle fantôme de la couleur du ciel, de la taille du lecteur et symétrique par rapport à la ligne médiane de l'écran, apparaît dès l'ouverture et reste fixe à l'écran quand la scène bouge ; il ne recouvre aucun panneau de la page ; il disparaît quand les canvas sont masqués. Le masquage pendant le glissement (1.12.4) n'y change rien : le fantôme revient au lâcher. Un `will-change: transform` sur la fenêtre ou sur les canvas ne l'enlève pas non plus.
- **Cause** : défaut de dessin du compositeur logiciel d'Edge (couche du canvas WebGL sous un cadre d'un autre site), pas du code de la page. Non reproduit dans le bac à sable (Chrome, rendu logiciel). Limite connue : Edge sans accélération matérielle peut laisser un rectangle fantôme à côté du lecteur flottant.
- **Retiré** (`src/template.html`) : le masquage du cadre pendant le glissement et le numéro de saisie `grab` qui ne servait qu'à lui. Retour à `#frameWin.drag iframe{pointer-events:none}` et au retrait immédiat de `drag` du 1.12.3 ; les listes YouTube du 1.12.4 sont gardées.
- **Test** : `tests/zone_frame.py` passe à 26 contrôles (les deux contrôles du masquage sont retirés ; le déplacement par l'en-tête reste vérifié).
- **Change en `dist\`** après `python build.py` : `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION` : `1.12.5`.

### 18/11/2026 : fenêtre flottante : listes YouTube, plus de rectangle fantôme au déplacement

- **Constat de Klaatou** (capture) : en déplaçant la fenêtre flottante d'une zone lien YouTube, un rectangle vide de la couleur du ciel, de la taille du lecteur, reste affiché plus bas après le lâcher ; et le lien d'une liste (`&list=`) ne jouait que la vidéo.
- **Rectangle fantôme** : non reproduit dans le bac à sable (Chrome sous Linux, rendu logiciel, vraie vidéo dans un cadre d'un autre site : la fenêtre se déplace proprement). Cause non établie ; hypothèse : zone mal rafraîchie par le navigateur quand un lecteur d'un autre site se déplace au-dessus du fond 3D. **Correctif** (`src/template.html`) : pendant le glissement de l'en-tête, le cadre est masqué (`visibility:hidden`, la lecture continue) ; il est réaffiché deux images après le lâcher. À confirmer à l'écran chez Klaatou. **Défaut trouvé dans ce premier correctif** (le test `zone_frame.py` échouait chez Klaatou, rendu logiciel, images lentes) : le retrait différé de `drag` d'un lâcher précédent (deux `requestAnimationFrame`) s'appliquait aussi à une saisie faite entre-temps, donc le lecteur redevenait visible pendant le glissement. Reproduit en ralentissant `requestAnimationFrame` (250 ms). Corrigé par un numéro de saisie (`grab`) : le retrait ne s'applique que s'il n'y a pas eu de nouvelle saisie.
- **Listes** (`ytEmbed`, `src/template.html`) : `watch?v=ID&list=L` (aussi `youtu.be/ID?list=L`, `embed/ID?list=L`) joue la vidéo dans sa liste (`embed/ID?list=L`) ; `playlist?list=L` ouvre le lecteur de la liste (`embed/videoseries?list=L`). Un identifiant de liste n'est gardé que s'il fait 10 à 80 caractères parmi lettres, chiffres, `_` et `-` ; sinon la vidéo seule (ou, pour `playlist?list=` sans liste valide, l'adresse telle quelle). **Mix `RD…`** : YouTube ne documente que les listes `PL…` pour l'intégration ; un mix peut être refusé (le bouton ↗ reste le recours).
- **Test** : `tests/zone_frame.py` passe à 28 contrôles (liste d'un mix, liste seule, liste invalide, playlist sans liste, masquage pendant le glissement et retour après le lâcher, ressaisie avant la fin du lâcher précédent avec images ralenties). Trois défauts introduits exprès (masquage retiré, listes retirées, retrait différé non protégé) le font échouer. Famille zones relancée sans régression.
- **Change en `dist\`** après `python build.py` : `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION` : `1.12.4`.
- **Non essayé** : l'affichage réel du lecteur et de la liste (bac à sable sans accès à YouTube), le mix `RD…`, l'effet du masquage sur le rectangle fantôme (Edge, rendu logiciel), le toucher.
- **Reste à mettre à jour** : manuel (§ 5.7), `REFERENCE_JSON.md` (clé `frame`), procédures, historiques.

### 18/11/2026 : zones lien en fenêtre flottante (clé `frame`)

- **Demande de Klaatou** : montrer une vidéo YouTube ou une page dans la région, à la façon des écrans d'OpenSim, sans quitter la page.
- **Clé `frame`** (zone `url` seulement, écrite seulement si vraie ; `cleanZone` de `src/core.js` et `clean_zones` de `src/gen_tpl.py` identiques) : le lien s'ouvre dans une fenêtre déplaçable et redimensionnable de la page (`frameOpen`, `src/template.html`) au lieu d'un nouvel onglet. Mêmes déclenchements que les autres zones lien : `click`, touche E, `enter`, `both`.
- **YouTube** : les formes `watch?v=`, `youtu.be/`, `shorts/`, `live/` et `embed/` deviennent un lecteur `youtube-nocookie.com/embed/ID` (départ `t=` ou `start=` en secondes ; lecture automatique demandée au clic ou à E).
- **Pas de cadre** (le lien s'ouvre comme avant) : `hop://`, `http` depuis une page en https (contenu mixte bloqué par le navigateur), adresse de la même origine que la page (le `sandbox` ne la protégerait pas). Une adresse `http` est cadrée depuis une page qui n'est pas en https.
- **En marchant dedans (`enter`)** : la fenêtre s'ouvre avec un bouton « Charger (contacte HOTE) » ; aucun site n'est contacté avant le clic du visiteur.
- **Fenêtre** : titre = nom de la zone ; le bouton ↗ ouvre l'adresse d'origine dans un nouvel onglet (sites qui refusent d'être encadrés) ; la croix ferme et arrête la lecture ; une seule fenêtre à la fois ; `sandbox` et `referrerpolicy` posés sur le cadre ; hors du fichier de disposition des fenêtres.
- **Viewer** : case « Ouvrir dans une fenêtre flottante de la page » dans la fiche d'une zone lien. Textes fr et en : `page.frame.newtab`, `page.frame.close`, `page.frame.load`, `viewer.zf.frame`.
- **Test** : `tests/zone_frame.py` (nouveau, 22 contrôles : adresse donnée au cadre, YouTube, http et hop, page en https par interception des requêtes, enter sans chargement, déplacement, croix, miroir Python et JavaScript de la validation). Deux défauts introduits exprès (garde contenu mixte et même origine retirée ; chargement immédiat en `enter`) le font échouer. Famille zones relancée sans régression : `zones_url_cone`, `zone_cast`, `zone_audio`, `zone_distance`, `zones_numeros`, `image_zone`, `editeur_cone`, `radio_flux`, `i18n`, `modulaire`, `smoke`, `dist_a_jour`. `samples` (3 échecs) et `lien_image` (4 échecs) échouent à l'identique sur `main` dans le bac à sable.
- **Change en `dist\`** après `python build.py` : `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`. `VERSION` : `1.12.3`.
- **Non essayé** (bac à sable sans accès à YouTube ni aux autres sites) : l'affichage réel du lecteur et des pages, Edge et Windows, le toucher, la lecture automatique, les vidéos dont l'intégration est interdite ou qui demandent une connexion, un lecteur YouTube depuis une page ouverte comme fichier (essayer depuis une adresse https).
- **Reste à mettre à jour** : manuel (§ 5.7, éditeur), `REFERENCE_JSON.md` (clé `frame`), procédures, historiques.

### 17/11/2026 : annexe du manuel complétée, terrain en double au § 3.3, CHANGELOG et historiques corrigés

- **Constat** : le lot 1.12.1 avait remplacé l'entrée du lot 1.11.30 (les deux CHANGELOG) et sa ligne d'historique (`HISTORIQUE.md`, `HISTORY.md`) par ses propres textes ; son entrée de CHANGELOG était rangée sous la 1.12.0 et non sous « Non publié », et sa ligne d'historique au rang de la 1.11.30.
- **Corrigé** : entrée et lignes du lot 1.11.30 rétablies (texte du commit `45a459f`) ; entrée et lignes du lot 1.12.1 sous « Non publié » et après la publication 1.12.0.
- **Annexe du manuel (§ 13)** : trois lignes ajoutées, en français et en anglais (lots 1.11.6 à 1.11.12, 1.11.13 à 1.11.23, 1.11.30 à 1.11.35), avec les renvois aux paragraphes qui décrivent chaque ajout.
- **Manuel § 3.3** : puce « Jamais deux terrains superposés » (`oar2glb` 1.11.11, `glb2tiles` 1.11.12), en français et en anglais.
- **`REPRISE.md`** : état au lot 1.12.2 ; `presence_server.py` sur la VM relevé par Klaatou (1.10.37, empreinte `0168d70b`) ; démo à jour ; règle 27 présente dans `REGLES.md` ; dette de documentation mise à jour.
- Aucun code modifié. `VERSION` : `1.12.2`.

### 17/11/2026 : `REPRISE.md` à jour (publication 1.12.0)

- `REPRISE.md` : état au lot 1.12.1, dernière publication 1.12.0, numéros par fichier fabriqué, lots 1.11.24 à 1.11.35, dette de documentation.
- Aucun code modifié. `VERSION` : `1.12.1`.

## 1.12.0 (17/11/2026)

### 17/11/2026 : publication 1.12.0 : zones audio, radio à plusieurs flux, fenêtre Son et volume

- **Publication** : la 1.12.0 (17/11/2026), décidée par Klaatou, réunit les lots 1.11.1 à 1.11.35 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.11.0. Ce lot ne change que `VERSION` et les documents (titre du manuel, vue d'ensemble, historiques, ce journal) ; `dist\` et `VERSIONS.json` sont inchangés.

- **Numéros par fichier fabriqué** : `index.html`, `glb-viewer.html`, `glb2html.py` 1.11.34 ; `carte.html` 1.11.29 ; `glb2tiles.py` 1.11.12 ; `oar2glb.py` 1.11.11 ; inchangés : `presence_server.py` 1.10.37, `oars2site.py` 1.10.25, `web3d_gui.py` 1.10.31, `diag_carte.py` 1.10.2, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. Rien à refaire sur la VM : `presence_server.py` ne change pas.

- **Essayé par Klaatou** (17/11/2026) : la fenêtre Son et les curseurs de volume, la mise à jour de la démo. **Non essayé ici** (bac à sable Linux) : Windows, Edge, Firefox, Safari, l'écran tactile réel, un vrai flux mp3 dans la page, la mesure du volume de la musique (même formule que la radio, seule la radio est mesurée).

- **Dette de documentation connue** : l'annexe du manuel (§ 13) n'a pas de ligne pour les lots 1.11.13 à 1.11.23 ; le « terrain en double » (`oar2glb` 1.11.11, `glb2tiles` 1.11.12) n'a pas été relu dans le manuel § 3.

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, refaits par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.12.0), anglais puis français :
  
  > **Web_3d 1.12.0: audio zones, radio with several streams, Sound window and volume**
  > 
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead.
  > 
  > ### What's new
  > 
  > **1. Audio zones** (manual § 5.20)
  > 
  > - New zone type `audio`: the sound files of a folder play in a loop within range while walking; `playlist.json`, ⏮ / ⏭ buttons and a track counter; remote sounds through `tracks`.
  > 
  > **2. Radio zones** (manual § 5.19)
  > 
  > - A radio zone can offer several streams (`streams`, `[["name", "address"], ...]`), chosen from a list in the State block; the old keys `urls`, `labels` and `target` are still read.
  > - The Radio and Music lines show the distance and stay displayed (blinking distance) up to twice the range; tooltip with the zone and the stream name.
  > - A box on the line cuts the radio or the music.
  > 
  > **3. Sound window and volume** (manual § 7.66)
  > 
  > - A small **Sound** window follows the radio and the music (▲ arrow on the State lines, click on the zone cone); it is part of the window layout.
  > - Its own **volume** for the radio and the music (50 % by default), independent of the Settings "Sounds" volume (beeps).
  > - The arrow pad can be moved (§ 7.33).
  > 
  > **4. Other changes**
  > 
  > - The chat block folds with the **B** key and unfolds by itself on a message, an arrival or a departure; the help shows keys and titles in bold.
  > - New project icon; `oar2glb.py` never leaves two overlapping terrains in the GLB; `glb2tiles.py` no longer tiles the convoar "Terrain" when the "Terrain i,j" patches are there; the world map grid follows the page width.
  > - Documents: manual, overview, procedures, `CREATORS.md` (radio streams and the `--radios` list).
  > 
  > **Presence server hosts**: nothing to do, `presence_server.py` is unchanged (1.10.37).
  
  > **Web_3d 1.12.0 : zones audio, radio à plusieurs flux, fenêtre Son et volume**
  > 
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier.
  > 
  > ### Nouveautés
  > 
  > **1. Zones audio** (manuel § 5.20)
  > 
  > - Nouveau type de zone `audio` : les fichiers son d'un dossier jouent en boucle à portée en promenade ; `playlist.json`, boutons ⏮ / ⏭ et compteur de pistes ; sons distants par `tracks`.
  > 
  > **2. Zones radio** (manuel § 5.19)
  > 
  > - Une zone radio peut proposer plusieurs flux (`streams`, `[["nom", "adresse"], ...]`), au choix dans une liste du bloc État ; les anciennes clés `urls`, `labels` et `target` sont toujours lues.
  > - Les lignes Radio et Musique donnent la distance et restent affichées (distance qui clignote) jusqu'à 2 fois la portée ; bulle avec le nom de la zone et du flux.
  > - Une case sur la ligne coupe la radio ou la musique.
  > 
  > **3. Fenêtre Son et volume** (manuel § 7.66)
  > 
  > - Une petite fenêtre **Son** suit la radio et la musique (flèche ▲ sur les lignes de l'État, clic sur le cône de la zone) ; elle fait partie de la disposition des fenêtres.
  > - Un **volume** propre à la radio et à la musique (50 % au départ), indépendant du volume des « Sons » de Réglages (les bips).
  > - Le pavé de flèches est déplaçable (§ 7.33).
  > 
  > **4. Autres changements**
  > 
  > - Le bloc de chat se replie avec la touche **B** et se déplie seul à un message, une arrivée ou un départ ; l'aide met les touches et les titres en gras.
  > - Nouvelle icône du projet ; `oar2glb.py` ne laisse jamais deux terrains superposés dans le GLB ; `glb2tiles.py` ne tuile plus le « Terrain » de convoar quand les patches « Terrain i,j » sont là ; la grille de la carte des mondes suit la largeur de la page.
  > - Documents : manuel, vue d'ensemble, procédures, `CREATEURS.md` (flux radio et liste `--radios`).
  > 
  > **Hébergeurs d'un serveur de présence** : rien à faire, `presence_server.py` ne change pas (1.10.37).

### 17/11/2026 : `CREATEURS.md` : les flux radio et la liste `--radios`

- `CREATEURS.md` et `CREATORS.md` : § 2 (le créateur donne à l'hôte les adresses de ses flux `streams` pour avoir le titre du morceau), § 7 (ce que fait le serveur avec `--radios` : seulement les adresses listées, une connexion toutes les 30 s tant qu'un visiteur écoute, seul le titre est noté) ; l'état du serveur de démonstration passe au 17/11/2026 (`--visits-names` et `--radios` actifs, d'après la ligne de lancement donnée par Klaatou).
- **Non fait** : le promeneur muet (`--idle-walk`, absent de la ligne de lancement de la démo, donc sans effet là) et le registre des pseudos borné (`--max-names`) ne sont pas dans la note.
- Aucun code modifié. `VERSION` : `1.11.35`.

### 17/11/2026 : fenêtre Son : le curseur de volume prend la couleur des autres curseurs

- **Constat de Klaatou** : le curseur de volume de la fenêtre Son était noir, les autres curseurs de la page sont bleus. **Cause** : `#soundVolRow input` imposait `accent-color:#000` (`src/template.html`) ; les curseurs de Réglages et de la lumière n'en ont pas et gardent la couleur du navigateur.
- **Fait** : `accent-color` retiré du curseur ; `tests/fenetre_son.py` vérifie que sa couleur d'accent est celle du curseur de Réglages.
- **Non essayé** : l'aspect réel sous Windows, Edge et en tactile (le test compare les styles, pas l'image). Les cases à cocher des lignes Radio et Musique restent noires (`accent-color:#000`), à la demande de personne : à décider.
- `VERSION` : `1.11.34`.

### 17/11/2026 : vue d'ensemble à jour (fenêtre Son, `streams`, volume) ; `MODE_EMPLOI` = le manuel

- `VUE_ENSEMBLE.md` et `OVERVIEW.md` : la ligne Radio parle des flux multiples (`streams`) et de la fenêtre Son avec le volume propre à la radio et à la musique.
- **Correction** : l'entrée du lot 1.11.27 disait que `MODE_EMPLOI` n'existait pas dans le dépôt ; c'est l'ancien nom du manuel, devenu `docs/fr/MANUEL.md` à la v38, et le manuel était à jour. Même correction dans `REPRISE.md`.
- Aucun code modifié. `VERSION` : `1.11.33`.

### 17/11/2026 : `verif_trad` : le code en ligne de `streams` est le même en français et en anglais

- `verif_trad.py` donnait 3 erreurs sur les paires modifiées aux lots 1.11.27 et 1.11.29 (le code en ligne `["nom", "adresse"]` traduit en anglais) : `["label", "url"]` dans `MANUEL.md` / `MANUAL.md` et `REFERENCE_JSON.md` (fr et en). Ligne de l'annexe du manuel : lots 1.11.24 à 1.11.29. Le contrôle n'avait pas été lancé avant la livraison de ces lots.
- Aucun code modifié. `VERSION` : `1.11.32`.

### 17/11/2026 : mécanique de livraison déplacée de `REGLES.md` vers `REPRISE.md` (§ 8)

- `REPRISE.md` : nouveau § 8 (cadre et particularités, livrer une modification, avant toute livraison, ce que donne chaque livraison, textes visibles et documents) ; l'ancien § 8 devient le § 9. Le contenu vient des règles 10, 11, 13 à 16, 18, 19, 21, 23 et du bac à sable de `REGLES.md` (fichier du Projet, réécrit par Klaatou : ces règles n'y sont plus qu'un renvoi, numéros conservés ; la règle 25 y reste, car elle cite des noms qu'on ne peut pas écrire dans le dépôt).
- **Nouvelle convention** (décision de Klaatou) : dans une série de commandes PowerShell, seule la première commence par le `cd` ; § 0 et § 8.4 de `REPRISE.md`.
- Aucun code modifié. `VERSION` : `1.11.31`.

### 17/11/2026 : initiales retirées de l'entrée du lot 1.11.27 (règle 25)

- L'entrée du lot 1.11.27 nommait le relecteur par ses initiales ; remplacé par « Klaatou ». Aucun autre texte du dépôt ne les contient. Si le lot 1.11.27 a été commité avant cette correction, les initiales restent dans l'historique git.
- Aucun code modifié. `VERSION` : `1.11.30`.

### 17/11/2026 : volume radio / musique indépendant, icône du haut-parleur en dessin noir

- **Correction du lot 1.11.28** : le curseur de la fenêtre Son ne se multiplie plus avec le volume des Sons de Réglages (son maximum était celui de Réglages). Il règle seul la radio et la musique, de 1 à 100, **50 par défaut** ; le volume des Sons ne règle plus que les bips. Sans valeur retenue (premier démarrage après la mise à jour), le curseur reprend le volume des Sons, donc rien ne change à l'oreille.
- **Icône** : un dessin noir (SVG) à 0, 1 ou 2 ondes remplace les emoji, trop pâles.
- **Bulle** réécrite : elle dit ce que règle le curseur, que les bips et le volume des Sons sont séparés, et comment couper.
- Documents : manuel § 5.19, § 5.20, § 7.66 (et le texte de la fenêtre Son).
- Fichiers : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `tests/zone_cast.py`, `docs/*/MANUEL.md`, `VERSION` `1.11.29`. **Non essayé** : Windows, Edge, le toucher, l'aspect à l'écran.

### 17/11/2026 : volume propre à la radio et à la musique, dans la fenêtre Son

- **Nouveau** : une icône haut-parleur dans l'en-tête de la fenêtre Son, à gauche de la croix, déplie et replie un **curseur** de volume (1 à 100, 100 par défaut) qui ne règle que la **radio et la musique des zones**. Le volume réel est le volume des Sons de Réglages x ce curseur : les bips du chat et d'arrivée ne changent pas. Valeur gardée par le navigateur (`srcVolume` dans `glb2html_visitor`), pas dans le fichier de disposition. Le dessin de l'icône change avec le niveau (jamais la couleur). Échap replie le curseur. Pour couper, la case de la ligne (le minimum du curseur est 1).
- Fichiers : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `VERSION` `1.11.28`. **Non essayé** : Windows, Edge, le toucher, l'aspect des emoji. Reste à mettre à jour : manuel § 7.66.

### 17/11/2026 : documents des lots 1.11.24 à 1.11.26

- **Manuel** : § 5.19 (`streams`, nom du flux, bulle, attention à la virgule), § 7.66 (fenêtre Son), pavé déplaçable (§ 7.33), § 7.44 (disposition d'origine), § 10.25 (`streams` et `--radios`), annexe § 13.3 ; `PROCEDURES_SIMPLES.md` § 14 ; historiques fr et en.
- Aucun code modifié. `VERSION` : `1.11.27`. **Non vérifié** : la relecture par Klaatou ; `MODE_EMPLOI`, cité par le lot 1.11.24, est l'ancien nom du manuel (devenu `docs/fr/MANUEL.md` à la v38) : le manuel est à jour.

### 17/11/2026 : flux de la radio dans un seul tableau : `streams` = `[["nom", "adresse"], ...]`

- **Nouveau** : une zone radio (`cast`) liste ses flux dans un seul tableau de paires, le nom d'abord (`""` sans nom) : `"streams": [["Nom 1", "adresse1"], ["Nom 2", "adresse2"]]`. Déplacer, ajouter ou retirer un flux, c'est déplacer, ajouter ou retirer une paire. Seule `streams` est écrite (éditeur du viewer, `--update`, `--zones`).
- **Compatibilité** : les anciennes clés `urls`, `labels` et `target` sont toujours lues et converties en `streams` (les fichiers de zones et les pages déjà faits continuent de marcher). Un nom absent reste vide ; la page prend alors le nom de la zone, puis son id.
- **Bulle de la ligne Radio** : sans `label` de zone et avec plusieurs flux, elle commence par la ligne du flux (« Flux : ... »), plus par l'id de la zone.
- Fichiers : `src/core.js` (`cleanZone`, bulle de la zone), `src/gen_tpl.py` (`clean_zones`, même résultat), `src/template.html` (module radio), `src/viewer_tpl.html` (éditeur), `docs/*/REFERENCE_JSON.md`, `tests/radio_flux.py`, `tests/fenetre_son.py`, `VERSION` `1.11.26`. Reste à mettre à jour : manuel (§ 5.19), procédures, historique.

### 17/11/2026 : le titre de la fenêtre Son indique le type de la zone active

- Le titre de la fenêtre Son indique le type de la zone dont la ligne est affichée (la plus proche, ou celle dont la case est cochée : une seule est active à la fois) : « Son · Radio » ou « Son · PL Audio » (« Sound · Audio playlist » en anglais).
- Fichiers : `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `VERSION` `1.11.25`.

### 17/11/2026 : pavé de flèches déplaçable, fenêtre Son (radio et musique des zones) dans la disposition des fenêtres

- **Pavé** : poignée au-dessus du pavé de flèches ; glisser la poignée le déplace (souris et doigt), double-clic le remet à sa place ; position gardée par le navigateur (`glb2html_padPos`) et incluse dans le fichier de disposition (enregistrer / charger / remise à zéro).
- **Fenêtre Son** (nouvelle, quatrième fenêtre après H, I, L) : reprend les lignes Radio et Musique de la fenêtre État (texte, distance, précédent / suivant avec n/N, case « couper le son », choix du flux). La flèche de ces lignes l'ouvre **et ferme la fenêtre État** ; la croix la ferme. Déplaçable, redimensionnable par son bord droit, accrochable aux piles, enregistrée dans le fichier de disposition ; sa taille suit son contenu. Les lignes de la fenêtre État ne changent pas.
- **Clic sur le cône** : un clic sur le cône d'une zone radio ou audio à portée affiche ou ferme la fenêtre Son (un clic sur une zone hors de portée ne fait rien ; le clic n'est plus signalé au serveur de présence comme une activation de zone).
- Fichiers : `src/template.html`, `src/core.js`, `tests/v41.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `VERSION` `1.11.24`. Reste à mettre à jour : manuel (fenêtres, pavé), `MODE_EMPLOI`.

### 17/11/2026 : `REPRISE.md` allégé (601 lignes, 166 Ko, vers 150 lignes, 36 Ko)

- **Constat** : `REPRISE.md` doublait le CHANGELOG (journal des lots 1.7.12 à 1.11.12 : environ 49 Ko), empilait onze blocs « Décisions de la période » et onze blocs « Pièges de la période », et gardait trois paragraphes « Documents en retard » d'états différents (1.11.9, 1.11.1, 1.10.31). Chaque conversation le lit en premier.
- **Fait** : nouveau `REPRISE.md` classé par thème (début de conversation, projet, état, architecture, commandes, décisions arrêtées, à faire, documents en retard, pièges) ; un seul bloc « Documents en retard » ; état au 17/11/2026 (1.11.23, numéros par fichier) ; leçons du lot 1.11.20 ajoutées (relecture d'un lot du LLM local, numéros de version vérifiés avec `git log`, `git checkout -- .` efface les patchs non commités). L'ancien fichier est repris **tel quel** dans `REPRISE_ARCHIVE.md` (annexe « REPRISE.md du 15/11/2026 »). Lignes d'historique des lots 1.11.22 (oubliée) et 1.11.23.
- Aucun code modifié. `VERSION` : `1.11.23`. **Non vérifié** : que rien de capital ne manque (relecture de Klaatou souhaitée).

### 17/11/2026 : numéros de version des lots 1.11.13 à 1.11.16 corrigés

- **Constat** : les lots de Qwen portaient de mauvais numéros : `urls` et `labels` (lot 1.11.13) étaient dits 1.11.12 dans les commentaires du code, et l'entrée des boutons ⏮ ⏭ avec compteur annonçait `VERSION` 1.11.15 alors que le lot est la 1.11.16 (`git log`).
- **Correctif** : commentaires `1.11.12` → `1.11.13` (`src/core.js`, `src/template.html`) ; entrée des boutons avec compteur : 1.11.16 ; entrée 1.11.20 : « lots 1.11.13 à 1.11.16 ». Les entrées 1.11.12 et antérieures ne sont pas touchées. `VERSION` : `1.11.22`.

### 17/11/2026 : documents des lots 1.11.13 à 1.11.20 : radio à plusieurs flux, distance, hors de portée, bulles

- **Documents** : `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` : § 5.19 (plusieurs flux `urls` et `labels`, distance et hors de portée), § 5.20 (distance, boutons ⏮ ⏭ et compteur), § 7.66 (case et bulle des lignes), § 10.25 (chaque flux de `urls` dans `--radios`) ; `REFERENCE_JSON.md` (français et anglais : `target` d'une radio, nouvelles lignes `urls` et `labels`) ; `PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md` § 14 (renvoi) ; `HISTORIQUE.md` et `HISTORY.md` (lots 1.11.10 à 1.11.21).
- Aucun code modifié. `VERSION` : `1.11.21`. **Change en `dist\`** après `python build.py` : seulement `docs\REFERENCE_OPTIONS.md` (sa date de génération).

### 17/11/2026 : radio à plusieurs flux et lignes Radio / Musique : corrections de la relecture des lots 1.11.13 à 1.11.16

- **Constat** (relecture et mesures dans Chromium) : (1) `glb2html.py --zones` perdait `urls` et `labels` d'une zone radio (`clean_zones` de `gen_tpl.py` n'avait pas été adapté : la zone sortait avec `"target": ""`, donc muette, sans message) ; (2) après une erreur de flux, choisir un autre flux dans la liste ne le jouait pas (le drapeau d'erreur était par zone, la ligne affichait le nom du nouveau flux avec la cause de l'ancien) ; (3) la liste des flux était reconstruite à chaque appel de `selSync()` (24 mutations du DOM pour 6 pas d'un mètre : une liste ouverte pendant la marche risquait de se refermer) ; (4) dans l'éditeur du viewer, avec plusieurs flux, modifier l'adresse n'avait aucun effet (`urls` prime sur `target`) ; (5) décocher la case Radio ou Musique de la fenêtre État arrêtait le son mais la case correspondante de Réglages restait cochée (seule l'autre source était décochée).
- **Correctifs** : (1) `clean_zones` retient `urls`, `labels` et `target` (= première adresse) comme `cleanZone` de `core.js` (mêmes limites : 500 adresses, 600 et 60 caractères, caractères de contrôle retirés, une adresse vide retire son label) ; (2) l'erreur est mémorisée par zone **et** par flux (`bk()`), oubliée en quittant la zone et quand on choisit ce flux dans la liste (il est alors réessayé) ; (3) la liste n'est refaite que si la zone change (`selFor`) ; (4) l'éditeur réécrit aussi la première adresse de `urls` ; (5) la case de la fenêtre État met aussi à jour la case de Réglages de la même source. Ménage : commentaires de travail laissés dans le code retirés, commentaires supprimés par erreur rétablis (1.11.1, 1.10.34, rôle de `bad`), `1.11.x` remplacé par `1.11.13`, clé de langue inutilisée `page.opt.radio.stream` retirée (`tests/i18n.py` passe à nouveau), indentation de `page.opt.sounds`.
- **Test** : nouveau `tests/radio_flux.py` (18 vérifications : zones `--zones` avec `urls` et `labels`, même résultat en Python et en JavaScript sur des valeurs sales, liste des flux et labels, flux cassé puis autre flux, flux cassé réessayé, liste non refaite à chaque pas, retour au premier flux en quittant la zone, case de la fenêtre État, boutons ⏮ ⏭ et compteur n/N avec boucle, forme du correctif de l'éditeur). **Non essayé** : l'éditeur du viewer à l'écran (le correctif est lu dans le code), Windows et Edge.

### 17/11/2026 : zones radio et musique : info-bulle sur les lignes de la fenêtre État

- **Demande** : une bulle d'info au survol des lignes Radio et Musique, expliquant ce qu'elles contiennent (nom de la zone, titre, distances, commandes).
- **Fonction** (`src/template.html`, blocs `RADIO`, `MUSIC` et fenêtre État) : attribut `title` (info-bulle native du navigateur) sur chaque ligne, réécrit à chaque changement de la ligne et à chaque mètre ; la case et les boutons ⏮ ⏭ gardent leur propre bulle. Radio : zone, flux en cours (n/N s'il y en a plusieurs), titre du morceau quand il est connu, distance, portée et état (à portée, ou hors de portée : le son est arrêté), commandes (case ; liste des flux s'il y en a plusieurs). Musique : zone, piste en cours (n/N), distance, portée et état, commandes (case ; ⏮ ⏭ s'il y a plusieurs pistes). Onze clés de langue `page.tip.*` (français et anglais).
- **Limites** : la bulle native apparaît après environ une seconde, ne suit pas la souris et n'existe pas au toucher ; une bulle à soi serait possible, non faite.
- **Test** : `tests/zone_distance.py` (3 vérifications ajoutées : bulle de la radio à portée, hors de portée, bulle de la musique).

### 17/11/2026 : zones radio et musique : la ligne reste affichée hors de portée, la distance clignote

- **Demande** : en dépassant la portée, la ligne disparaissait de la fenêtre État ; elle doit rester, avec la distance, et signaler que la portée est dépassée en faisant clignoter la distance.
- **Cause** : `zoneTick` (`core.js`) ne retenait que les zones dont on est à portée (`d <= z.radius`) ; dehors, `onCast(null)` cachait la ligne.
- **Correctif** : `zoneTick` retient aussi la zone radio et la zone audio les plus proches **hors de portée, jusqu'à 2 fois la portée** (estimation à calibrer) ; `onCast` et `onAudio` reçoivent un 4e argument (hors de portée) ; `RADIO` et `MUSIC` arrêtent alors le flux (rien n'est téléchargé) et affichent « ♪ Radio : NOM — hors de portée (63 m / 50 m) » ; une zone à portée passe avant une zone hors de portée ; au retour dans la portée, un flux en erreur est réessayé ; au-delà de 2 fois la portée la ligne disparaît comme avant. La distance est un `<span>` (`srcFar`) : elle clignote par l'opacité (pas de couleur : daltonisme) ; avec « mouvement réduit » du système (`prefers-reduced-motion`), pas de clignotement : gras et souligné. Deux clés de langue (`page.radio.far`, `page.music.far`, français et anglais).
- **Test** : `tests/zone_distance.py` (ligne conservée hors de portée avec le clignotement, retirée au-delà de 2 fois la portée, flux arrêté, reprise au retour) ; `tests/zone_cast.py` adapté (la ligne reste désormais jusqu'à 2 fois la portée).

### 17/11/2026 : zones radio et musique : la ligne d'état indique la distance à la source

- **Demande** : après le nom de la radio et le titre, noter la distance à la source, pour expliquer la baisse du volume et prévenir de la coupure en s'éloignant.
- **Constat** : `zoneTick` (`core.js`) calculait déjà la distance à chaque image (volume `1 - d / portée`) mais ne rappelait la page que si la zone ou le gain (à 0,01 près) changeait ; les lignes « Radio » et « Musique » ne sont réécrites que sur changement d'état. Aucun message vers le serveur de présence : tout est local.
- **Correctif** : `onCast` et `onAudio` reçoivent la distance en 3e argument et sont rappelés aussi quand les mètres entiers changent (`castM`, `audM`) ; `RADIO.set` et `MUSIC.set` la gardent et réécrivent la ligne seulement si elle est en lecture ou en connexion ; `distTxt` ajoute « (37 m / 50 m) » (distance arrondie, portée de la zone). Pas d'affichage en cas d'erreur, de son coupé ou d'attente d'un clic. Aucune clé de langue ajoutée (unité identique en français et en anglais). La courbe du volume ne change pas (plancher de 5 % jusqu'à la limite de portée, puis coupure).
- **Test** : `tests/zone_distance.py`.

### 16/11/2026 : lecture audio : boutons ⏮/⏭ et compteur de pistes pour la playlist

- **Demande de Klaatou** : ajouter des boutons pour passer au morceau suivant et précédent dans une zone audio, et afficher le numéro de la piste en cours (ex: "1/14") entre les deux boutons.
- **Fonction** (`src/template.html`, bloc `MUSIC` et fenêtre d'État) : ajout des fonctions `next()` et `prev()` (qui bouclent aux extrémités) et de `trackIndex()` dans l'objet `MUSIC`. Ajout des boutons ⏮ et ⏭ et du compteur dans la fenêtre État, à côté de la ligne « ♪ Musique : … », visibles uniquement si la playlist comporte plus d'une piste.
- **Change en `dist\`** après `python build.py` : `index.html`, `glb-viewer.html` et `glb2html.py`. `VERSION` : `1.11.16`.

### 16/11/2026 : lecture audio : boutons ⏭ (suivant) et ⏮ (précédent) pour la playlist des zones audio

- **Demande de Klaatou** : ajouter un bouton pour passer d'un morceau à l'autre dans la playlist d'une zone audio (type `audio`), et un bouton pour revenir au morceau précédent.
- **Fonction** (`src/template.html`, bloc `MUSIC` et fenêtre d'État) : ajout des fonctions `next()` et `prev()` dans l'objet `MUSIC`. Ajout des boutons dans la fenêtre État, à côté de la ligne « ♪ Musique : … », visibles uniquement si la playlist de la zone en cours comporte plus d'une piste (`MUSIC.count() > 1`). L'index boucle : à la fin de la playlist, `next()` revient au premier morceau, et `prev()` au premier morceau passe au dernier.
- **Change en `dist\`** après `python build.py` : `index.html`, `glb-viewer.html` et `glb2html.py`. `VERSION` : `1.11.15`.

### 16/11/2026 : fenêtre État : case pour couper le son de la radio ou de la musique, à côté de la ligne

- **Demande de Klaatou** : une case juste à côté de la ligne « Radio : [nom] » (ou du titre de la piste pour une zone audio) de la fenêtre État, avec la même action que la case correspondante de Réglages : couper le son, et le reprendre au re-cochage ; l'état de la case doit suivre la logique de `RADIO.refresh0()`.
- **Fonction** (`src/template.html`, bloc d'état, `C.walk`) : chaque ligne « ♪ Radio : … » / « ♪ Musique : … » porte une case (`stateRadioCk` / `stateMusicCk`) devant son texte, qui passe dans un `<span>` (la case n'est plus écrasée par la réécriture de la ligne). Le changement de la case répète exactement l'action de la case Réglages : `VIS.radio` / `VIS.music` mis à jour, l'autre source décochée partout (cases Réglages `visRadio`/`visMusic` **et** l'autre case de l'État), `visSave()`, `audioArbitre()`, `RADIO.refresh()`, `MUSIC.refresh()`. L'état de la case est resynchronisé à chaque passage de `RADIO.show()` / `MUSIC.show()` — donc à chaque décision de `RADIO.refresh0()` / `MUSIC.refresh()`, y compris le passage « coupée » (`lvl() <= 0`) : cochée si `VIS.radio` / `VIS.music`, désactivée si les Sons sont coupés (comme les sous-cases de Réglages). Le texte de la ligne et « Copier le diagnostic » sont inchangés (la case n'apporte pas de texte au `textContent`).
- **Aussi dans ce lot** : la modification précédente, support du tableau `urls` et de `labels` pour les zones radio (plusieurs flux par zone, titres des flux, choix du flux dans la fenêtre État).
- **Change en `dist\`** après `python build.py` : `index.html`, `glb-viewer.html` et `glb2html.py` (ils intègrent le template). `VERSION` : `1.11.13`. **Non essayé** : un navigateur réel (le code suit exactement les chemins existants de `RADIO`/`MUSIC`).

### 15/11/2026 : glb2tiles : le « Terrain » de convoar n'est pas tuilé quand les patches « Terrain i,j » sont là

- **Constat** (région du bateau, site d'un tiers, sol encore rayé crème/marine mer coupée, alors que le doublon avait été retiré de la tuile) : la vue d'ensemble `region.overview.glb` (lue directement : 177 triangles de 26 m à y = 1,0000, couleur (3,16,29), sur x 12 à 252, z -12 à -252 de la cellule du bateau) est au même niveau que les cases de sable de 4 m des patches. Sans le fichier d'overview, le sol est propre.
- **Cause** : le nœud `Terrain` de convoar (16 384 sommets, matériau texturé) n'a pas `extras.terrain` ; `vue_ensemble` le traite donc comme un objet : simplifié en grands triangles, coloré par la moyenne de sa texture (un bleu très foncé), posé sur les patches. Mesuré sur la tuile d'origine : l'ancien code donne 200 triangles sombres dans l'overview, le nouveau 0. De plus, tuiler un GLB qui avait les deux terrains mettait les deux dans les tuiles.
- **Correctif** (`tools/glb2tiles.py`, `construire_racines`) : si au moins une racine porte `extras.terrain` et qu'une racine nommée exactement `Terrain` a encore un mesh et pas d'`extras.terrain`, cette racine n'est pas tuilée (même règle que `terrain_doublon` d'`oar2glb.py`) : ni dans les tuiles, ni dans l'overview. Sans patches, rien ne change. Le rapport du plan donne une ligne : nombre, triangles, Mo gagnés. Indépendant de `--exclude` (compteur à part).
- **Test** : `tests/glb2tiles.py`, 2 vérifications (avec patches : `Terrain` dans aucune tuile, le patch y est ; sans patches : `Terrain` gardé). La première échoue avec l'ancien code. La vérification du journal de `dist` dans le même fichier lit maintenant la sortie de l'outil en UTF-8 (l'outil écrit en UTF-8 exprès ; elle était lue avec la page de code Windows et ne pouvait pas passer). **Non couvert** : les tuiles et overviews déjà faits ne sont pas réparés : retuiler depuis le `region.glb` complet réparé.
- **Change en `dist\`** après `python build.py` : `glb2tiles.py`. `VERSION` : `1.11.12`.

### 15/11/2026 : oar2glb : jamais deux terrains superposés dans le GLB

- **Constat** (GLB d'une région du site d'un tiers) : le sol de la page était rayé, crème et vert qui se disputent l'écran. Le GLB contenait le nœud `Terrain` de convoar **avec son maillage** et les 16 patches `Terrain i,j` de `oar2glb.py`, au même niveau.
- **Garde-fou** : `terrain_doublon` (`oar2glb.py`), appelé après `terrain_pipeline` : si des patches `Terrain i,j` sont dans le GLB, le maillage de tout nœud `Terrain` de convoar qui l'a encore est retiré (même règle que `remove_node`), avec le message « [terrain] N nœud(s) « Terrain » de convoar avait encore son maillage au-dessus des patches (sol rayé) : maillage retiré ». Sans patches, ou sans nœud `Terrain` : rien ne change. **Non couvert** : `--terrain-only` (un GLB déjà fait se répare avec l'outil séparé `glb_terrain_fix.py`, hors dépôt).
- **Cause non établie** : le code actuel retire déjà ce maillage quand il ajoute les patches ; on ne sait pas par quelle étape des deux terrains se sont retrouvés ensemble dans ce GLB.
- **Vérifié** : sur le GLB réel, `terrain_doublon` donne les mêmes nœuds et la même scène que `glb_terrain_fix.py`. **Test** : `tests/terrain.py`, six contrôles ajoutés (doublon retiré et patch gardé, message, seconde passe sans effet, terrain de convoar seul non touché, patches seuls non touchés, nœud avec enfants).
- **Change en `dist\`** après `python build.py` : `oar2glb.py`. `VERSION` : `1.11.11`. **Non essayé** : une conversion complète avec le vrai convoar.

### 15/11/2026 : carte des mondes : la grille suit la largeur de la page

- **Constat de Klaatou** : `carte.html` montre les vignettes par rangs de 5, aussi large que soit la page ; quand on la réduit, le nombre de colonnes s'adapte.
- **Cause** : `main{max-width:1000px}` (`src/gen_tpl.py`, style de la page de carte) plafonnait la zone utile à 960 px ; 5 vignettes de 170 px et leurs espaces de 12 px en prennent 898, une sixième en demanderait 1090. Mesuré dans Chromium avant le correctif (14 régions) : 4 colonnes à 800 px, 5 à 1300 px, 5 à 1900 px.
- **Correctif** : `main{max-width:none}` : en disposition automatique (régions sans position distincte), la grille affiche autant de colonnes qu'il en tient. Le titre et le pied de page gardent la place qu'ils prennent. La disposition par positions (`x`, `y` distincts) suit toujours les coordonnées et ne change pas.
- **Test** : `tests/carte_largeur.py` (nouveau, 3 contrôles : 800 px, 1900 px, croissance). Échoue avant le correctif (5 colonnes à 1900 px), passe après.
- **Change en `dist\`** après `python build.py` : `carte.html`, `glb-viewer.html` et `glb2html.py` (ils embarquent le gabarit de la carte, dont la carte autonome `--map-page`). `VERSION` : `1.11.10`. **Non essayé** : Edge et Windows.

### 15/11/2026 : documents : zones audio, formats, son distant et `tracks`

- **Demande de Klaatou** : corriger la documentation des zones audio.
- **Manuel** (`MANUEL.md` et `MANUAL.md`, § 5.20) : « le mp3 et le m4a/aac sont lus partout » (jamais vérifié) remplacé par « selon le navigateur » (essayé par Klaatou : `.aac`) ; nouveau : un son distant en `https://` est accepté, une page en `https` refuse un son en `http` (contenu mixte), le site distant doit accepter d'être joué depuis un autre site (non essayé), `tracks` se saisit à la main dans `NOM.zones.json` (pas de champ dans le viewer). **`REFERENCE_JSON.md`** (clé `tracks`) et historiques (FR et EN).
- **Aucun changement de code**. `VERSION` : `1.11.9`.

### 15/11/2026 : icone des onglets sans l'anneau jaune

- **Demande de Klaatou** : l'icone est bien en bas a droite des pages, mais on ne voit rien dans les onglets du navigateur ; retirer l'anneau jaune pour avoir la sphere plus grosse.
- **Remplace** : `src/favicon.ico` seulement (ICO 16, 32, 48 et 64 px, fond transparent) : la sphere seule, recadree, occupe tout le carre (l'image utile n'en occupait que 43 sur 64 pixels) ; un arc jaune reste devant la sphere. `src/credit.png` (icone « Realise avec Web_3d » en bas a droite) ne change pas.
- **A faire apres `python build.py`** : `dist\favicon.ico` change ; **copier ce fichier a cote de chaque `index.html` publie** (la page l'utilise pour l'onglet ; sans lui, elle prend l'icone PNG incorporee, avec l'anneau). Les raccourcis du bureau (`web3d_gui.py --shortcuts`) la prennent aussi, mais l'Explorateur garde l'ancienne image en cache (voir `ie4uinit.exe -show`). `VERSION` : `1.11.8`.
- **Non essaye** : l'aspect dans un vrai onglet Edge ou Chrome sous Windows (vu seulement en images agrandies, fonds clair et sombre).

### 15/11/2026 : message des reflets : « brillants ou métalliques »

- **Demande de Klaatou** : la barre disait « matériaux métalliques (PBR) » pour PalmIsland, un ancien OAR sans PBR. Constaté dans le GLB : 27 matériaux sur 210 portent un `metallicFactor` de 0,25, 0,5 ou 0,75 (les matériaux brillants des anciens OAR) ; le compte de la page est exact, c'est le mot « PBR » qui trompait.
- **Texte** (`src/i18n`, FR et EN) : « Cette région contient N matériau(x) brillant(s) ou métallique(s). Activer les reflets à 60 % ? » (`This region contains N shiny or metallic material(s). Turn on the reflections at 60 %?`). **Test** : `tests/reflets_metal.py` (deux textes attendus). **Manuel** § 7.65 (FR et EN) : le message et le cas PalmIsland. La détection ne change pas.

### 15/11/2026 : tutoriels corrigés, et « mettre à jour les zones d'une région déjà en ligne »

- **Remarque de Klaatou** : après la commande `--audio-list`, le tutoriel faisait quand même cliquer « Mettre à jour la liste » dans le viewer (les deux font la même chose : mon tutoriel demandait les deux) ; la mise en ligne était trop succincte ; un débutant a besoin de l'exportation et de la mise à jour d'une région existante en détail.
- **`PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md`** : § 14 (radio) et § 15 (playlist) refaits : la liste de lecture se fait **une seule fois** (commande, ou bouton en variante), les zones existantes sont importées avant d'en ajouter une, la mise en ligne renvoie au nouveau **§ 16 « Mettre à jour les zones d'une région déjà en ligne »** : quel est ton cas (coquille commune, tuiles, page autonome), import des zones actuelles (sinon elles disparaissent de l'export), modification, export (`zones.json`), copie de l'ancien puis renommage en `NOM.zones.json` et remplacement, essai chez soi, publication de ce qui a changé seulement, vérification en ligne, retour en arrière.
- **Manuel** (§ 5.20) et **index** : renvois aux § 15 et § 16 ; historiques (FR et EN). **Aucun changement de code**. `VERSION` : `1.11.6`.

### 15/11/2026 : documents du lot 1.11.4 (zones audio) et tutoriels pas à pas

- **Demande de Klaatou** : les documents des zones audio, avec des tutoriels complets « je veux mettre une radio » et « je veux implanter une playlist ».
- **Manuel** (`MANUEL.md` et `MANUAL.md`) : nouveau § 5.20 (zone `audio` : dossier, ordre, `playlist.json` par la commande ou le bouton du viewer, `tracks`, portée et volume, radio ou musique, « ça ne joue pas ? », mise en ligne, essayé / non essayé) ; § 7.66 : ligne « Musique » et case « Musique des zones » ; `--audio-list` dans le tableau des outils ; ligne « Ajouts de la 1.11.4 » de l'annexe.
- **Tutoriels** (`PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md`) : § 14 « Mettre une radio dans une région » refait pas à pas (choisir le flux, poser, essayer, enregistrer, mettre en ligne, réessayer, titre) ; nouveau § 15 « Mettre une playlist de mes propres sons dans une région ».
- **`REFERENCE_JSON.md`** (FR et EN) : sept sortes de zones, `type`, `radius`, `cone`, nouvelles clés `folder` et `tracks`, exemple `ambiance`. **Index, vue d'ensemble, README, historiques** (FR et EN).
- **Aucun changement de code** (`dist\` et `VERSIONS.json` identiques). `VERSION` : `1.11.5`. **Pas fait** : un bouton du lanceur pour `--audio-list` (absent du lot 1.11.4 aussi). **Reste à mettre à jour** : rien de connu.

### 15/11/2026 : zones audio locales (nouveau type de zone `audio`)

- **Demande de Klaatou** : jouer des fichiers son (mp3 ou autres formats) d'un dossier, comme une playlist, en se promenant près d'une zone.
- **Nouveau type de zone `audio`** : un sous-dossier de fichiers son (`"folder": "audio"`) sert de playlist ; les fichiers sont joués dans l'ordre alphabétique (nombres comparés comme des nombres : `2` avant `10`, majuscules ignorées), en boucle, tant que le visiteur marche dans la portée (1 à 200 m). Volume = (1 - distance / portée) x volume des Sons ; seule la zone audio la plus proche joue. La zone n'est jamais liée à un élément et n'a pas d'invite « clic ou E ». Formats : mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm.
- **Liste de lecture** : un hébergement statique ne peut pas lister un dossier, la page lit donc `playlist.json` (`{"tracks": [...]}`, un simple tableau est accepté) dans le dossier, cherché comme les images (dossier de la région, sous-dossier `medias` d'abord). Une zone peut porter à la place un tableau `tracks` facultatif (noms ou adresses http(s)). Une piste illisible est sautée ; une liste absente, vide ou illisible est dite dans la nouvelle ligne « Musique ».
- **Produire `playlist.json`** : `python glb2html.py --audio-list "CHEMIN\NOM\audio"` (avec `--dry-run` aussi), ou le bouton « Mettre à jour la liste » de la zone dans le viewer (Chrome/Edge, dossier de la région connecté) ; les deux donnent le même ordre.
- **Radio et musique exclusives** : deux cases dans Réglages, « Radio des zones » et « Musique des zones » ; cocher l'une décoche l'autre. Les deux cochées (par défaut) : la plus forte des deux zones l'emporte, la radio à égalité.
- **Test** : `tests/zone_audio.py` (commande, page dans Chromium avec des pistes WAV, viewer avec un dossier simulé). Pas encore essayé par Klaatou ; lecture MP3 non essayée dans le bac à sable (pas de décodeur MP3). **Documents** : dans un lot ultérieur.

### 15/11/2026 : documents des lots 1.11.1 et 1.11.2

- **Demande de Klaatou** : mettre à jour les documents en retard pour la 1.11.1 (et l'icône de la 1.11.2).
- **Manuel** (`MANUEL.md` et `MANUAL.md`) : touche **B** dans les tableaux des touches (§ 7.1 et § 7.2) ; bloc de chat repliable (§ 7.25) ; aide : touches et titres en gras, ligne « B » du groupe Chat (§ 7.39) ; titre de la radio demandé seulement si on l'écoute, demandes espacées d'au moins 1,5 s (§ 5.19 et § 10.25) ; ligne « Ajouts de la 1.11.1 et de la 1.11.2 » de l'annexe (§ 13).
- **README** (`README.md` et `README.fr.md`) : ligne « B » du tableau des touches. **Historiques** (`HISTORIQUE.md` et `HISTORY.md`) : trois lignes (lots 1.11.1 à 1.11.3).
- **Essayé par Klaatou** (15/11/2026) : la touche B, le dépli à l'arrivée d'un visiteur, l'aide en gras ; son système et son navigateur ne sont pas notés. **Non essayé** : écran tactile réel (« Fermer » qui replie le bloc).
- **Aucun code ne change** (`dist\` et `VERSIONS.json` identiques). `VERSION` : `1.11.3`. **Reste à mettre à jour** : rien de connu.

### 15/11/2026 : nouvelle icone du projet (globe « Web 3D »)

- **Demande de Klaatou** : remplacer l'icone du projet par le globe « Web 3D » (partout ou elle sert).
- **Remplace** : `src/favicon.ico` (vrai fichier ICO, 16, 32, 48 et 64 px, fond transparent) et `src/credit.png` (64 px, icone « Realise avec Web_3d » et icone incorporee des pages : c'est la meme image). Le fichier fourni etait un PNG nomme `.ico` : converti en ICO.
- **Changent en `dist\` apres `python build.py`** : `favicon.ico`, `index.html`, `glb2html.py`, `glb-viewer.html`, `carte.html` (l'icone PNG est incorporee dans les pages). `VERSION` : `1.11.2`.
- **A savoir** : a 16 px (onglet) le texte « Web 3D » n'est pas lisible, on voit le globe et l'anneau ; les pages deja fabriquees gardent l'ancienne icone incorporee tant qu'elles ne sont pas refaites (`glb2html.py --update`) ; un `favicon.ico` pose a cote d'une page reste prefere a l'icone incorporee.

### 15/11/2026 : bloc de chat repliable (touche B), aide en gras, titre de la radio demandé seulement si on l'écoute

- **Demande de Klaatou** : pouvoir replier le chat, qu'il se déplie seul quand quelqu'un écrit, arrive ou part, et que l'aide mette en gras les touches et les titres ; puis, constat dans la console du serveur de présence : avec la radio décochée dans les Réglages, le serveur continuait de lire le titre du flux toutes les 30 s pour personne.
- **Bloc de chat** : la touche **B** replie / déplie le bloc de chat (« Bloc de chat »), sans délai ni case dans les Réglages. Replié, il ne reste rien à l'écran ; un message, l'arrivée ou le départ d'un autre visiteur le déplie, et il reste déplié jusqu'à ce qu'on le replie avec B. **Entrée** le déplie et ouvre la saisie. Le rejeu de l'historique à la connexion ne le déplie pas. L'état est gardé (`web3d.chat.fold`). Sur tactile, « Fermer » ferme la saisie et replie le bloc. Correction au passage : à l'ouverture de la saisie, le bloc était rendu visible après la prise de focus, donc le focus était perdu quand il était replié.
- **Aide** : dans chaque ligne, le texte avant le premier « : » (touches, gestes) est en gras ; les titres de groupes sont en gras et en majuscules. Nouvelle ligne « B : replier / déplier le bloc de chat » ; « flèches : marcher » remplace l'ancien libellé du déplacement.
- **Radio** : la page ne demande le titre du flux au serveur que si on l'écoute vraiment (case radio cochée, sons actifs, volume supérieur à 0, flux sans erreur ni contenu mixte) ; sinon elle retire sa demande, et le serveur cesse de lire le flux quand plus personne ne l'écoute. Comme le serveur ignore un message « radio » reçu moins d'1 s après le précédent (retrait compris), la page espace ses demandes d'au moins 1,5 s et envoie à l'échéance la dernière valeur voulue. `presence_server.py` n'est pas modifié.
- **Changent en `dist\`** : `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html` 1.11.1. `VERSION` : `1.11.1`.
- **Tests** : `tests/chat_replie.py` (nouveau, 16 contrôles : repli, dépli par message, arrivée, départ, Entrée, historique, aide en gras) ; `tests/radio_titre.py` étendu (radio décochée : aucune demande ; cochée : demande ; décochée de nouveau : demande retirée). Passent : `radio_titre`, `chat_replie`, `i18n`, `dist_a_jour`, `smoke`, `chat_fleches`, `apropos`, `v36`, `v37_chat`, `v46`. `v33` (trop long ici) échoue sur deux contrôles (curseur de la zone « aucun », clignotement de l'étiquette) **aussi sur la 1.11.0** ; son contrôle « @Bo » n'a pas pu être comparé (délai dépassé). **Non testé ici** : Windows, Edge, tactile réel.

## 1.11.0 (15/11/2026)

### 15/11/2026 : publication 1.11.0 : zones radio, reflets métalliques, textures allégées, mer automatique, `oars2site.py`

- **Publication** : la 1.11.0 (15/11/2026), décidée par Klaatou, réunit les lots 1.10.1 à 1.10.38 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.10.0. Ce lot ne change que `VERSION` et les documents (titre du manuel, lignes du § 13, vue d'ensemble, historiques, ce journal) ; `dist\` et `VERSIONS.json` sont inchangés.

- **Numéros par fichier fabriqué** : `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` 1.10.36 ; `presence_server.py` 1.10.37 ; `oar2glb.py`, `glb2tiles.py` 1.10.26 ; `oars2site.py` 1.10.25 ; `web3d_gui.py` 1.10.31 ; `diag_carte.py` 1.10.2 ; inchangés : `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. À faire sur la VM : `presence_server.py` 1.10.37 (`scp`, relance ; `--idle-walk 0` dans `lance_presence.sh`, décision de Klaatou).

- **Essayé par Klaatou** (Windows, Edge, démo) : les zones radio et leurs titres, les reflets, la mer automatique, le lanceur, `--tex-only`, la suite complète au 12/11 (93 tests sur 95, `websockets` 16.0). **Non essayé** : un vrai onglet en arrière-plan pour le promeneur muet ; `oars2site.py` avec le vrai convoar ; macOS ; Safari.

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, refaits par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.11.0 pour qu'ils contiennent les pages 1.10.36), anglais puis français :
  
  > **Web_3d 1.11.0: radio zones, metallic reflections, lighter textures, automatic sea, `oars2site.py`**
  > 
  > ### What's new
  > 
  > **1. Radio zones** (manual § 5.19)
  > 
  > - A new zone type `cast` plays an Icecast / SHOUTcast stream while walking within range, louder when closer; one radio at a time, stopped out of range and in the global view.
  > - The track title is shown when the presence server reads it in the stream (`--radios FILE`, manual § 10.25).
  > - The "Radio" line of the State block says why a stream does not play (mixed content, refused or unreadable stream).
  > 
  > **2. Web page**
  > 
  > - Metallic reflections: new "Metallic reflections" slider in Settings (0 % by default; the page offers 60 % when the region has metals; § 7.65); diagnostic shown in a resizable window (§ 7.53).
  > - Automatic sea: `oar2glb.py` reads the region's water height from the OAR and the page starts at it (`seaM`; `--sea-m`, `--water-from` to fix a region already converted; § 3.13).
  > - `url` zones open on entering (`trigger` `enter` / `both`, `hop://` in the same tab); `cone` key per zone (§ 5.7.1).
  > - `--no-credit` removes the "Made with Web_3d" icon; the world map remembers the nicknames key (§ 9.16).
  > 
  > **3. Conversion tools**
  > 
  > - Lighter textures: `oar2glb.py --tex-size`, `--tex-quality`, `--tex-only GLB` (on a GLB already made), table of texture sizes, `glb-stats.py` (§ 3.12).
  > - New `oars2site.py`: a folder of OARs becomes a complete site, one region after another, with the world map (`CONVERT_OARS.md`).
  > - Python 3.14: `glb2html.py` opens again. Tools no longer stop on a redirected output on Windows.
  > 
  > **4. Graphical launcher** (§ 3.9)
  > 
  > - Project icon, `glb-stats.py` in the list, "Function" line, File / Folder buttons for `OAR` and `GLB` parameters, no "press Enter" after `--help`.
  > 
  > **5. Presence server** (§ 10)
  > 
  > - Bounded nickname registry (`--max-names`), last address of the relay header, no more `KeyError` on simultaneous disconnections, visits log with the nicknames of visitors in the global view (`--visits-names`).
  > - Silent walker: a walker whose page is in the background is no longer counted nor shown after `--idle-walk` minutes (3 by default, `0` = never; § 10.26).
  > - Security review of the pages and the server (no page flaw found).
  > 
  > **6. Documentation**
  > 
  > - Manual § 3.12, § 3.13, § 5.19, § 7.65, § 10.25, § 10.26; `CONVERT_OARS.md`; simple procedures § 12 to § 14; `REFERENCE_JSON.md` (`cast` zones, `seaM`, `credit`).
  > 
  > ### Updating
  > 
  > - If you already have one of the packages, copy only `index.html` and `carte.html` into your folder.
  > - Do not unzip the new zip over it: that would overwrite your configuration, zones and images.
  > - Presence server hosts: replace `presence_server.py` and restart it; the new options are optional.
  
  > ---
  > 
  > **Web_3d 1.11.0 : zones radio, reflets métalliques, textures allégées, mer automatique, `oars2site.py`**
  > 
  > ### Nouveautés
  > 
  > **1. Zones radio** (manuel § 5.19)
  > 
  > - Un nouveau type de zone `cast` joue un flux Icecast / SHOUTcast en promenade à portée, plus fort quand on s'approche ; une radio à la fois, arrêtée hors de portée et en vue globale.
  > - Le titre du morceau s'affiche quand le serveur de présence le lit dans le flux (`--radios FICHIER`, manuel § 10.25).
  > - La ligne « Radio » du bloc État dit pourquoi un flux ne joue pas (contenu mixte, flux refusé ou illisible).
  > 
  > **2. Page web**
  > 
  > - Reflets métalliques : nouveau curseur « Reflets métalliques » dans Réglages (0 % par défaut ; la page propose 60 % quand la région a des métaux ; § 7.65) ; diagnostic affiché dans une fenêtre redimensionnable (§ 7.53).
  > - Mer automatique : `oar2glb.py` lit le niveau d'eau de la région dans l'OAR et la page démarre à ce niveau (`seaM` ; `--sea-m`, `--water-from` pour corriger une région déjà convertie ; § 3.13).
  > - Les zones `url` s'ouvrent en entrant (`trigger` `enter` / `both`, `hop://` dans le même onglet) ; clé `cone` par zone (§ 5.7.1).
  > - `--no-credit` retire l'icône « Réalisé avec Web_3d » ; la carte des mondes mémorise la clé des pseudos (§ 9.16).
  > 
  > **3. Outils de conversion**
  > 
  > - Textures allégées : `oar2glb.py --tex-size`, `--tex-quality`, `--tex-only GLB` (sur un GLB déjà fait), tableau des tailles de textures, `glb-stats.py` (§ 3.12).
  > - Nouvel outil `oars2site.py` : un dossier d'OAR devient un site complet, une région après l'autre, avec la carte des mondes (`CONVERTIR_OARS.md`).
  > - Python 3.14 : `glb2html.py` s'ouvre de nouveau. Les outils ne s'arrêtent plus sur une sortie redirigée sous Windows.
  > 
  > **4. Lanceur graphique** (§ 3.9)
  > 
  > - Icône du projet, `glb-stats.py` dans la liste, ligne « Fonction », boutons Fichier / Dossier pour les paramètres `OAR` et `GLB`, plus de « Entrée » après `--help`.
  > 
  > **5. Serveur de présence** (§ 10)
  > 
  > - Registre des pseudos borné (`--max-names`), dernière adresse de l'en-tête du relais, plus de `KeyError` à des déconnexions simultanées, journal des visites avec les pseudos des visiteurs en vue globale (`--visits-names`).
  > - Promeneur muet : un promeneur dont la page est en arrière-plan n'est plus compté ni montré après `--idle-walk` minutes (3 par défaut, `0` = jamais ; § 10.26).
  > - Audit de sécurité des pages et du serveur (aucune faille trouvée dans les pages).
  > 
  > **6. Documentation**
  > 
  > - Manuel § 3.12, § 3.13, § 5.19, § 7.65, § 10.25, § 10.26 ; `CONVERTIR_OARS.md` ; procédures simples § 12 à § 14 ; `REFERENCE_JSON.md` (zones `cast`, `seaM`, `credit`).
  > 
  > ### Mise à jour
  > 
  > - Si vous avez déjà un des paquets, copiez seulement `index.html` et `carte.html` dans votre dossier.
  > - Ne dézippez pas le nouveau zip par-dessus : cela écraserait votre configuration, vos zones et vos images.
  > - Hébergeurs d'un serveur de présence : remplacez `presence_server.py` et relancez-le ; les nouvelles options sont facultatives.

### 15/11/2026 : documents du lot 1.10.37 : promeneur muet (lot 1.10.38)

- **Fait** : manuel (français et anglais) : nouveau § 10.26 (`--idle-walk`, ce qu'est un promeneur muet, ce qu'il garde, lignes du journal, rôle « muet » de `liste`, choix de l'auteur), ligne des ajouts du § 13 (lots 1.10.30 à 1.10.38) ; `PROCEDURES.md` § 11 (français et anglais) : `--idle-walk 0` dans les options du serveur et dans `lance_presence.sh` (décision de Klaatou : un auditeur de radio en arrière-plan reste compté présent) ; historiques (lots 1.10.37 et 1.10.38). Aucun code ne change (`dist\` et `VERSIONS.json` identiques). `deploy\lance_presence.sh` n'est pas touché par ce lot : Klaatou l'a modifié lui-même.
- **Contrôle** : `verif_trad.py` sur les trois paires touchées (manuel, procédures, historiques) ; `dist_a_jour`.
- **Reste à mettre à jour** (règle 16) : rien de connu ; `REPRISE.md` (règle 23).

### 15/11/2026 : serveur : promeneur muet (aucune position depuis `--idle-walk` minutes) ni compté ni montré (lot 1.10.37)

- **Constat** (Klaatou, 14/11/2026) : un visiteur restait « présent » en promenade sur la démo sans bouger ni répondre. Sa page, ouverte sur une autre machine, était en arrière-plan : le navigateur gèle la boucle d'animation, d'où la page envoie ses positions (`src/core.js`, au plus une par seconde), mais la connexion reste ; le serveur n'avait aucun délai sur la dernière position reçue (`peer.last` ne servait qu'à la cadence de 40 ms).
- **Fait** (`src/presence_server.py`) : option **`--idle-walk MIN`** (minutes, défaut **3**, estimation ; `0` = jamais). Une boucle (`idle_loop`, pas de 20 s au plus) rend **muet** un promeneur sans position depuis ce délai (délai compté depuis sa dernière position ou son début de promenade) : les autres reçoivent `leave`, il sort de `walkers()` (liste envoyée aux nouveaux venus, compteurs de la requête `rooms` et de la carte, pseudos de la carte), son temps de promenade du journal des visites est suspendu, ligne de journal « muet (aucune position depuis N min) ». À sa première position suivante : `join` avec sa position, de nouveau compté, ligne « de retour (position reçue) ». Il **garde sa place** (`--max-per-room`, maximum d'un créateur : `walkers(room, True)`) tant qu'il est connecté. Un muet qui passe en vue globale ou se déconnecte ne provoque pas de second `leave`. Console : `liste` affiche « muet » comme rôle. Ligne de démarrage « promeneur muet après N min sans position » ou « jamais ».
- **Textes** (`src/i18n`, fr et en) : `py.presence.help.idle_walk`, `py.presence.idle_since`, `py.presence.idle_back`, `py.presence.idle_on`, `py.presence.idle_off`, `py.presence.role.idle`. Aucun changement de page.
- **Contrôle** : nouveau `tests/promeneur_muet.py` (`--idle-walk 0.05` : `leave` reçu, absent du `welcome` d'un nouveau venu, `rooms` ne compte que l'actif, place gardée avec `--max-per-room 2`, `join` avec la position au retour, un seul `leave` à la déconnexion, lignes du journal, `--idle-walk 0` jamais muet) ; sur le code 1.10.36 (`SANS_IDLE=1`) : 3 contrôles échouent. Passent aussi : `i18n`, `dist_a_jour`, `smoke`, `presence_noms`, `radio_titre`, `v51_vides`, `v52_http`, `http_proxy`, `correctifs_v52`, `python_recent`, `samples`. Numéros par fichier après le build : seul `presence_server.py` prend 1.10.37 ; `docs/REFERENCE_OPTIONS.md` refait (`--idle-walk`).
- **À faire sur la VM** : `scp` de `dist\presence_server.py`, relance (`systemctl restart web3d-presence`) ; le défaut de 3 min s'applique sans rien changer à `lance_presence.sh`.
- **Non essayé** : un vrai onglet en arrière-plan (le test coupe les positions) ; Windows ; la suite complète.
- **Reste à mettre à jour** (règle 16) : manuel § 10 (`--idle-walk`, lignes « muet » / « de retour », rôle « muet » de `liste`), `PROCEDURES.md` § 11 ; historiques ; `REPRISE.md` (règle 23).

### 14/11/2026 : documents des lots 1.10.30 à 1.10.35 (zones radio, titres, lanceur) ; textes « flux refusé ou illisible » et « titre vide dans le flux » (lot 1.10.36)

- **Manuel** (`MANUEL.md`, `MANUAL.md`) : nouveaux § 5.19 (zone `cast` : poser, jouer, titre, pourquoi une radio ne joue pas : contenu mixte, 403 selon le `Referer`, SHOUTcast v1 ; droits ; essayé / non essayé), § 7.66 (ligne « Radio » du bloc État, cases Sons et Radio des zones sans présence), § 10.25 (`--radios`, `--radios-every`, protocole `radio`, lecture dans le flux, lignes du journal, ligne `curl` pour savoir si une radio envoie ses titres) ; annexe § 13 : ligne des lots 1.10.30 à 1.10.36.
- **`REFERENCE_JSON.md`** : six sortes de zones, `type` `cast`, `radius` jusqu'à 200 pour une radio, `target` = adresse du flux, cône par défaut des radios, exemple `dance-floor`, fichier `presence_radios.json` (tableau 11.1 et § 11.10). **`PROCEDURES.md`** § 11 : `--radios presence_radios.json` dans les options et dans `lance_presence.sh`. **`PROCEDURES_SIMPLES.md`** / `SIMPLE_PROCEDURES.md` : nouveau § 14 « Mettre une radio dans une région ». **`HISTORIQUE.md`** / `HISTORY.md` : lots 1.10.30 à 1.10.36. **`VUE_ENSEMBLE.md`** / `OVERVIEW.md`, **`README.fr.md`** / `README.md`, **`INDEX.md`** (fr et en) : la radio dans la liste des fonctions et de l'index. **`docs/samples/README`** : ligne des zones ; exemple `dance-floor` → `https://ADRESSE/flux` (règle 18 : plus d'adresse réelle).
- **Code** (textes seulement) : la ligne « Radio » dit « flux **refusé ou** illisible » (le navigateur ne distingue pas un 403 d'un format inconnu) ; journal du serveur : « pas de titre : titre vide dans le flux (la radio n'y écrit pas ses titres) » au lieu d'une cause vide (`py.presence.radio.empty`).
- **Vérifié** : `verif_trad.py` sur les neuf paires touchées (0 erreur ; `README.fr.md` / `README.md` garde ses 3 erreurs déjà présentes sur `main`, liens `docs/fr/…` sans équivalent) ; tests `i18n`, `samples`, `zone_cast`, `radio_titre`, `dist_a_jour`, `smoke`, `readme_liens`, `lien_image`, `build_reference`. Numéros par fichier après le build : `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` et `presence_server.py` prennent 1.10.36.
- **Constat de Klaatou** (14/11/2026) : avec une radio qui écrit ses titres dans le flux et son adresse dans `presence_radios.json`, la ligne donne bien « ♪ Radio : NOM — Artiste – Titre » dans la démo (Edge, Windows).
- **Non essayé** : la suite complète. **Reste** : la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent), `presence_server.py` sur la VM (textes du journal seulement) ; `REPRISE.md` (règle 23).

### 14/11/2026 : serveur : `KeyError` à deux déconnexions simultanées ; journal des titres de radio ; cône par défaut sur une zone radio (lot 1.10.35)

- **`KeyError: 'SALON'`** (constat de Klaatou à l'arrêt du serveur par Ctrl+C, trace « connection handler failed ») : `handler`, bloc `finally` : entre `ROOMS[room].pop(peer.id)` et `if not ROOMS[room]`, le `await broadcast(...)` laisse passer le `finally` d'un autre visiteur qui vide et **supprime** le salon ; au retour, `ROOMS[room]` n'existe plus. Défaut présent depuis que les salons vides sont supprimés ; sans conséquence pour les visiteurs (il ne se produit qu'à des déconnexions simultanées). Correctif : `ROOMS.get(room)` et `ROOMS.pop(room, None)`.
- **Journal des titres** (`presence_server.py`) : lignes « radio » : « titre demandé pour URL » ou « adresse hors de --radios, pas de titre : URL » à chaque demande d'une page ; « titre « … » » à chaque changement, ou « pas de titre : CAUSE » (flux sans métadonnées ICY avec la valeur d'`icy-metaint`, flux coupé avant le bloc, bloc sans `StreamTitle`, ou l'exception avec son message). `radio_title_sync` rend `(titre, cause)`.
- **Cône par défaut** sur une zone radio (`core.js` `cleanZone` et `coneFor`, `gen_tpl.py`) : une radio sans repère n'était vue de personne (constat de Klaatou) ; `cone: false` le retire ; le viewer propose le choix (auto / toujours / jamais) sur la fiche de la zone.
- **Contrôle** : `tests/radio_titre.py` : lignes du journal (demande, deux titres, hors liste) et six déconnexions simultanées (sur le code 1.10.34 : `KeyError: 'r2'` trois fois ; avec le correctif : rien) ; `tests/zone_cast.py` : cône des deux zones radio, pas de cône pour la zone url au clic ; passent aussi `i18n`, `zones_url_cone`, `samples`, `dist_a_jour`. Numéros par fichier après le build : `index.html`, `glb-viewer.html`, `glb2html.py` et `presence_server.py` prennent 1.10.35 (`carte.html` ne change pas).
- **À faire sur la VM** : `scp` de `dist\presence_server.py`, relance (`systemctl restart web3d-presence`) ; puis, en entrant dans la zone de la démo, lire les lignes « radio » de la console.
- **Non essayé** : un vrai flux depuis le serveur ; Windows, Edge ; la suite complète.
- **Reste à mettre à jour** (règle 16) : comme les lots 1.10.32 et 1.10.34 (manuel § 5 : cône par défaut d'une zone radio ; § 10 : lignes « radio » du journal) ; la démo ; `REPRISE.md` (règle 23).

### 14/11/2026 : zones radio : le titre du morceau, lu dans le flux par le serveur de présence (lot 1.10.34)

- **Fait, serveur** (`src/presence_server.py`) : option **`--radios FICHIER`** (liste JSON des adresses de flux autorisées ; relue quand le fichier change ; absente ou illisible : aucun titre) et `--radios-every N` (secondes entre deux lectures, 30 par défaut, 5 au moins). Le serveur **n'interroge jamais une autre adresse** que celles du fichier (une page ne peut pas lui faire lire n'importe quoi). Le titre est lu **dans le flux** (`radio_title_sync` : en-tête `Icy-MetaData: 1`, `icy-metaint` octets sautés, bloc `StreamTitle='…';`, puis fermeture : ~16 Ko par relevé, 1 Mo d'`icy-metaint` au plus) : Icecast et SHOUTcast, sans adresse de statut. Une lecture par flux toutes les N s **tant qu'un visiteur l'écoute** (tous salons confondus), arrêt sinon. Messages : la page envoie `{t:"radio", url}` (url vide en sortant ; une demande par seconde au plus), le serveur répond `{t:"radio", url, title}` tout de suite puis à chaque changement ; adresse hors liste : réponse sans `title`. Ligne de démarrage « titres des radios pour N adresse(s) » ou « pas de titre des radios ». Exemple `docs/samples/presence_radios.sample.json` (README des exemples, français et anglais).
- **Fait, page** (`src/core.js` : `radioAsk(url)`, `onRadio`, message `radio`, redemande à la reconnexion ; `src/template.html` : `RADIO.title`) : la ligne devient « ♪ Radio : NOM — Artiste – Titre » quand le flux joue ; sans serveur, sans `--radios`, adresse hors liste ou flux sans métadonnées : NOM seul.
- **Textes** (`src/i18n`, fr et en) : `py.presence.help.radios`, `py.presence.help.radios_every`, `py.presence.radios_on`, `py.presence.radios_off`, `py.presence.radios.missing`, `py.presence.radios.bad`.
- **Contrôle** : nouveau `tests/radio_titre.py` (faux serveur Icecast local qui intercale les métadonnées seulement avec `Icy-MetaData: 1`, vrai serveur de présence avec `--radios` et `--radios-every 5`, page avec deux zones radio) : pas de lecture avant l'entrée, nom puis titre dans la ligne, lecture avec l'en-tête, changement de titre suivi, arrêt des lectures hors de la zone, adresse hors liste : flux joué sans titre, aucune erreur JavaScript ; `tests/samples.py` : 14 exemples. Passent aussi : `zone_cast`, `i18n`, `samples`, `dist_a_jour`, `v36`, `correctifs_v52`, `v51_vides`, `v52_http`, `http_proxy`, `python_recent`, `aide_sans_pause`. Numéros par fichier après le build : `index.html`, `glb-viewer.html`, `glb2html.py` et **`presence_server.py`** prennent 1.10.34 (`carte.html` ne change pas) ; `docs/REFERENCE_OPTIONS.md` est refait par `build.py` (deux options de plus : à commiter avec le lot).
- **À faire sur la VM** : `scp` de `dist\presence_server.py`, un `presence_radios.json` à côté avec les adresses des flux de la démo, `--radios presence_radios.json` dans `lance_presence.sh`, relance de la session `tmux`.
- **Non essayé** : un vrai flux Icecast ou SHOUTcast depuis le serveur (pas joignable d'ici) ; un serveur SHOUTcast v1 (réponse `ICY 200 OK` : `urllib` la refuse, le titre reste vide, le flux joue quand même) ; Windows, Edge ; la suite complète.
- **Reste à mettre à jour** (règle 16) : manuel (§ 10 : `--radios`, `--radios-every`, le protocole `radio` ; § 5 et § 7 avec le lot 1.10.32), `PROCEDURES.md` § 11 (ligne de `lance_presence.sh`), `REFERENCE_JSON.md` (`presence_radios.json`), historiques ; la démo (`index.html`, `glb-viewer.html`, `glb2html.py` changent) ; `REPRISE.md` (règle 23).

### 14/11/2026 : zone radio : la cause d'un flux illisible dans la ligne « Radio », réessai au retour dans la zone (lot 1.10.33)

- **Constat** (Klaatou) : la même zone radio joue sur une page servie en local et donne « flux illisible » sur la démo (GitHub Pages), alors que le flux s'ouvre dans un onglet. La page jetait la cause de l'événement `error` de `<audio>` ; une zone en erreur restait bloquée jusqu'au rechargement.
- **Fait** (`src/template.html`, `RADIO`) : la ligne « ♪ Radio : NOM : flux illisible (CAUSE) » et le message donnent le code (`MEDIA_ERR_ABORTED`, `MEDIA_ERR_NETWORK`, `MEDIA_ERR_DECODE`, `MEDIA_ERR_SRC_NOT_SUPPORTED`) et le message du navigateur ; le diagnostic reprend la ligne. Page `https` avec un flux `http:` : la page le dit (`page.radio.mixed`) au lieu de laisser le navigateur refuser en silence. La cause d'une zone est oubliée quand on sort de sa portée : le flux est réessayé au retour. Viewer : « Essayer le flux » donne aussi le code et le message.
- **Contrôle** : `tests/zone_cast.py` : la ligne contient `MEDIA_ERR_`, sortie de la zone en erreur, retour : nouvelle demande au serveur (compte des requêtes) ; `i18n`, `dist_a_jour`. Numéros par fichier après le build : `index.html`, `carte.html`, `glb-viewer.html` et `glb2html.py` prennent 1.10.33, les autres gardent le leur.
- **Non essayé** : le cas de la démo lui-même (pas joignable d'ici : la ligne dira la cause) ; le contenu mixte (pas de page `https` dans le bac à sable) ; Windows, Edge.
- **Reste à mettre à jour** (règle 16) : comme le lot 1.10.32 ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent) ; `REPRISE.md` (règle 23).

### 14/11/2026 : zones radio : un flux Icecast / SHOUTcast joue en promenade à portée (lot 1.10.32)

- **Fait** : nouveau type de zone **`cast`** (`src/core.js`, `src/gen_tpl.py`, `ZONE_TYPES`) : `target` = adresse du flux (`https://` de préférence : une page `https` refuse un flux `http`), `radius` = portée (0,5 à **200 m** ; les autres types restent à 50), anneau au sol ; ni clic, ni invite « E », ni lien à un élément, ni cône. En promenade, `zoneTick` retient la zone radio la plus proche dont on est à portée (en x et z ; de 4 m sous la zone à 8 m au-dessus) et son gain `1 - distance / portée` (0,05 au moins), et appelle `onCast(zone, gain)` à chaque changement ; `null` hors portée, en vue globale et quand les zones sont rechargées.
- **Page** (`src/template.html`, `RADIO`) : un seul `<audio>` (`preload="none"`), créé au premier besoin ; volume = gain x volume des **Sons** de Réglages ; hors portée ou en vue globale, le flux est **arrêté** (`src` retiré : plus téléchargé) ; le navigateur n'autorisant le son qu'après une action du visiteur, la ligne dit « un clic ou une touche pour l'entendre » et le flux part à la première action. Nouvelle ligne **« ♪ Radio : NOM »** du bloc d'état (connexion…, son coupé dans Réglages, flux illisible ; le diagnostic la reprend) ; un flux illisible (format, réseau, 404) est dit une fois (ligne et message) et la zone n'est plus réessayée jusqu'au rechargement. Réglages : la case **« Sons »** et le volume existent maintenant **sans serveur de présence** (les cases citation, message, arrivée, départ restent liées au serveur) ; nouvelle case **« Radio des zones »** (cochée, mémorisée : `radio` de `glb2html_visitor`).
- **Viewer** (`src/viewer_tpl.html`) : type « Radio » dans la liste, champ « Adresse du flux », bouton **« Essayer le flux (5 s) »** (`castTry`), champ « Portée » ; la radio **ne joue pas** en promenade dans le viewer (décision : seulement l'essai). Exemple : zone `dance-floor` dans `docs/samples/region.zones.sample.json` (flux SomaFM, Creative Commons).
- **Textes** (`src/i18n`, fr et en) : `core.kind.cast`, `page.opt.sound.radio`, `page.radio.*`, `viewer.kind.cast`, `viewer.zone.t.cast`, `viewer.zf.cast*`, `viewer.zf.r.cast`.
- **Contrôle** : nouveau `tests/zone_cast.py` (flux WAV servi en local : le Chromium du bac à sable n'a pas de décodeur MP3) : portées, type conservé, cases de Réglages sans présence, rien en vue globale ni hors portée, ligne « un clic ou une touche » avant la première action, démarrage après une touche, volume 0,45 au centre et presque nul au bord, arrêt à la sortie, deuxième zone, case décochée / recochée, volume à 100, flux illisible, retour en vue globale, aucune erreur JavaScript ; `tests/samples.py` : 9 zones d'exemple. Passent aussi : `i18n`, `samples`, `dist_a_jour`, `smoke`, `zones_url_cone`, `zones_numeros`, `v36` (sons), `chat_bip`, `image_zone`, `v34`, `version_page`, `marque`. Numéros par fichier après le build : `index.html`, `carte.html`, `glb-viewer.html` et `glb2html.py` prennent 1.10.32, les autres gardent le leur.
- **Essayé par Klaatou** (14/11/2026, hors page) : un flux Icecast (SomaFM, `audio/mpeg`, HTTP 206) lu dans Edge sous Windows par une balise `<audio>` ; le statut `/7.html` du serveur donne le titre du morceau.
- **Non essayé** : Windows, Edge, Firefox, Safari ; un vrai flux Icecast ou SHOUTcast dans la page (pas joignable du bac à sable) ; un serveur SHOUTcast v1 (réponse `ICY 200 OK`, que les navigateurs refusent parfois) ; le titre du morceau (lot suivant : par le serveur de présence) ; la suite complète.
- **Reste à mettre à jour** (règle 16) : manuel (§ 5 : la zone radio ; § 7 : la ligne « Radio » du bloc d'état et les cases Sons / Radio des zones de Réglages sans présence ; annexe § 13), `REFERENCE_JSON.md` (type `cast`, portée 200), `docs/samples/README.md` et `README.fr.md` (ligne de `region.zones.sample.json`), procédures, historiques, en français et en anglais ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent) ; `REPRISE.md` (règle 23).

### 14/11/2026 : lanceur sans bouton Dossier pour un seul fichier ; tests de `websockets` 16 (lot 1.10.31)

- **Lanceur** (`tools/web3d_gui.py`) : `--water-from` (métavar `OAR`), `--terrain-only` et `--tex-only` (métavar `GLB`) désignent toujours **un** fichier : `fichier_seul` retire leur bouton Dossier (les sorties, `convoar` et les autres champs de chemin gardent Fichier et Dossier). `tests/gui.py` : un contrôle de plus ; sens opposé (`fichier_seul` toujours faux) : un échec.
- **Tests de `websockets` 16** (constat de Klaatou, `websockets` 16.0, passage de la suite) : `v51_vides` et `v52_http` échouaient (« rien à filtrer »), `http_proxy` sautait ses contrôles. **Cause** : ces trois tests tenaient `websockets` 16 pour une version qui n'écrit plus la trace des connexions vides et des requêtes HTTP ; mesuré : la **16.0 l'écrit encore** (comme la 14 et la 15), la **17.4 ne l'écrit plus**. Le serveur est inchangé (il filtre cette trace, `aucune trace` passait déjà) ; les tests prennent maintenant 14 à 16 pour les anciennes versions (`correctifs_v52` : message). Échec identique sur le `main` d'avant 1.10.28 avec la 16.0 : sans rapport avec le lot 1.10.28. **Conséquence** : `http_proxy` (dernière adresse de l'en-tête, lot 1.10.28) n'avait jamais tourné avec la 16.0 ; il tourne maintenant et passe.
- **Documents** : manuel § 10.16, § 10.18 et § 10.24 (français et anglais) : « 14 à 16 » au lieu de « 14 et 15 ».
- **Contrôle** : avec `websockets` 16.0 puis 17.4 : `v51_vides`, `v52_http`, `http_proxy` passent ; avec la 16.0 : `correctifs_v52` passe ; `gui`, `dist_a_jour`.
- **Non essayé** : la partie fenêtre de `tests/gui.py` (pas de tkinter dans le bac à sable) ; Windows ; une `websockets` 14 ou 15 (`WS_OLD`) ; `presence_server.py` ne change pas (pas de `scp` vers la VM).

### 14/11/2026 : lanceur : boutons Fichier et Dossier pour les paramètres `OAR` et `GLB` (lot 1.10.30)

- **Cause** : `web3d_gui.py` (`champs_depuis` pour le genre du champ, et la création de la ligne pour les boutons) ne reconnaissait un fichier que par un mot du métavar (`FILE`, `FOLDER`, `DIR`), `.html` / `.json` ou deux listes de noms. `--water-from` (métavar `OAR`), `--terrain-only` et `--tex-only` (métavar `GLB`) n'en faisaient pas partie : champ texte sans boutons. Deux endroits décidaient séparément, avec le même critère recopié.
- **Fait** : `metavar_chemin` (métavars exacts `OAR`, `GLB`, `IAR` en plus des mots) et `a_boutons_fichier`, utilisées aux deux endroits. `--lib-url` (métavar `PATH`, accepte aussi une adresse web) reste un champ texte.
- **Contrôle** : `tests/gui.py` : trois champs ajoutés aux champs attendus et trois contrôles (boutons des trois champs, `--lib-url`, `--title` et `--exclude` sans boutons, aucun drapeau ni nombre avec boutons) ; sens opposé (`MV_CHEMIN` vidé) : deux échecs ; `dist_a_jour`.
- **Non essayé** : la partie fenêtre de `tests/gui.py` (pas de tkinter dans le bac à sable) et Windows.
- **Reste à mettre à jour** (règle 16) : rien (manuel § 3.9 décrit les boutons en général) ; `REPRISE.md` (règle 23).

### 14/11/2026 : documents du lot 1.10.28 (lot 1.10.29)

- **Fait** : manuel (français et anglais) : § 10.19 (registre des pseudos borné par `--max-names`, un changement de pseudo toutes les 2 s au plus), § 10.24 (dernière adresse de l'en-tête du relais avec `--proxy-header`), ligne des ajouts du § 13 (lots 1.10.18 à 1.10.29) ; `PROCEDURES.md` (Funnel, français et anglais : dernière adresse de l'en-tête) ; historiques (lots 1.10.28 et 1.10.29). Aucun code ne change (`dist\` et `VERSIONS.json` identiques).
- **Contrôle** : `verif_trad.py` sans erreur sur les trois paires touchées (manuel, procédures, historiques) ; `dist_a_jour`.
- **Reste à mettre à jour** (règle 16) : `REPRISE.md` (règle 23).

### 14/11/2026 : serveur de présence : registre des pseudos borné, dernière adresse de l'en-tête du relais (lot 1.10.28)

- **`presence_server.py`** (`src/presence_server.py`, `Registry`, `Peer`, `remote_ip`, `empty_conn_ip`) : (a) un script pouvait inscrire des pseudos sans fin (tout `uid` de 16 caractères est « persistant », le message `name` n'avait aucun délai minimal, et chaque pseudo nouveau réécrivait `presence_identities.json`) : nouvelle option **`--max-names N`** (défaut 10000 ; au-delà, un nouveau venu garde un nom suffixé, non réservé) et au plus un changement de pseudo toutes les 2 s par connexion ; (b) avec **`--proxy-header`**, l'adresse retenue est maintenant la **dernière** de l'en-tête (la seule écrite par le relais de confiance : nginx, Caddy et Cloudflare ajoutent l'adresse du client à la fin d'un en-tête que le client a pu envoyer lui-même ; `tailscale serve` l'écrase : la VM de la démo n'était pas touchée). Avant, un client pouvait apparaître sous une adresse de son choix dans le journal et contourner la limite par adresse et les bannissements par adresse.
- Tests : `tests/http_proxy.py` (dernière adresse), nouveau `tests/presence_noms.py` (3 contrôles : cadence des changements de pseudo, plafond du registre avec `--max-names 3`, dernière adresse de l'en-tête sur une connexion WebSocket ; les 3 échouent sur le `main` d'origine, lancé avec `SANS_MAXNAMES=1` car `--max-names` n'y existe pas).
- Textes : `py.presence.help.max_names` (fr, en). Reste à mettre à jour : manuel (§ 10, `--max-names`, en-tête du relais), `PROCEDURES.md` § 11 (rien ne change pour la VM).

### 14/11/2026 : documents des lots 1.10.18 à 1.10.26 (lot 1.10.27)

- **Fait** : manuel (français et anglais) : lignes de commandes du § 3.1 et options du § 3.2 (`--tex-size`, `--tex-quality`, `--tex-only`, `--nopause` et `--output` complétés), nouveau § 3.12 (alléger les textures et lire leurs tailles) et nouveau § 3.13 (le niveau d'eau de l'OAR place la mer des pages), § 9.19 (mer en tuiles vérifiée, départ du curseur), ligne `--update --water-from` de la table des commandes, exemple d'index des tuiles (`waterHeight`) et mer par défaut en tuiles, annexe § 13 (ligne des lots 1.10.18 à 1.10.27) ; `REFERENCE_JSON.md` (`seaM`, `waterHeight`) ; `PROCEDURES.md` (clés utiles) ; procédures simples § 12 (corriger la mer d'une région déjà publiée) et § 13 (alléger les textures) ; index (deux lignes) ; `CONVERTIR_OARS.md` et `CONVERT_OARS.md` (la mer) ; historiques (lots 1.10.18 à 1.10.27).
- **Contrôle** : `verif_trad.py` sans erreur sur les sept paires touchées (manuel, `REFERENCE_JSON.md`, `PROCEDURES.md`, procédures simples, index, mode d'emploi de `oars2site.py`, historiques) ; une première version de l'historique avait une erreur (un nom de document en code en ligne seulement en français), corrigée. `apropos_liens` et `readme_liens` passent ; `doc_options` échoue comme sur `main` (même contrôle : `REFERENCE_OPTIONS.md` est régénéré autrement par le Python 3.12 du bac à sable ; le build de Klaatou le refait). Aucun code ne change : `dist\` n'est pas touché. Les noms de fichiers, valeurs et résultats écrits dans les documents viennent des tests (faux convoar, GLB faits à la main, Chromium).
- **Non essayé** : la boucle PowerShell du § 12 des procédures (signalée « non essayé » dans le texte) ; les points « non essayé » des lots documentés (un vrai OAR, Windows, une vraie région de boutique).
- **Reste à mettre à jour** (règle 16) : rien de connu pour les lots 1.10.18 à 1.10.26 ; `REPRISE.md` (règle 23).

### 14/11/2026 : mer automatique : le niveau d'eau de l'OAR devient la hauteur de la mer des pages (lot 1.10.26)

- **Constat** (Klaatou, à propos d'une région d'une boutique d'OAR dont la mer coupait les bâtiments) : la mer d'une page n'avait aucun lien avec la région. `oar2glb.py` lisait le `WaterHeight` de l'OAR (20 par défaut) mais ne s'en servait que pour colorer le terrain ; les pages recevaient une constante (`seaY` -50 pour un GLB seul, 20 en mode tuiles), dans le repère recentré par le viewer dont le décalage dépend de chaque région. Le curseur « Hauteur de la mer » de Réglages est en repère région mais propre à chaque visiteur ; la config n'avait que `seaY`, dans l'autre repère : deux repères pour une même mer.
- **Fait** : `oar2glb.py` inscrit dans `asset.extras` du GLB `waterHeight` (lu dans `settings/*.xml` de l'OAR, sinon 20) et `waterSource` (`oar` ou `default`), affiche « [eau] niveau d'eau de la région : N m (lu dans ...) » et, sans `WaterHeight`, un avertissement. `glb2tiles.py` reprend `waterHeight` dans l'index des tuiles. `glb2html.py` : nouvelle clé de config `seaM` (mètres, repère de la région, de -50 à 250, comme le curseur) ; sans `--sea-y` explicite ni `--sea-m`, elle vaut le niveau d'eau du GLB (ou de l'index des tuiles, où l'ancien 20 fixe n'est plus qu'un repli) ; nouvelles options `--sea-m M` et `--water-from OAR` (lit le `WaterHeight` d'un OAR : pour corriger avec `--update` une région déjà convertie, sans reconversion) ; `--update` garde `seaM` ; `--update --sea-y` le retire (la mer revient au repère de la page) ; l'aide de `--sea-y` dit qu'il est dans le repère de la page. La page (`template.html`) : le curseur de Réglages part de `seaM` quand la config en a un ; le choix du visiteur le remplace ; « Valeurs d'origine » y revient. Les pages sans `seaM` (toutes les anciennes) ne changent pas. Deux textes pour `oar2glb.py`, sept pour `glb2html.py`, en français et en anglais.
- **Pas touché** : `glb-viewer.html` (sa ligne « mer » reste `seaY`, repère de la page), `--sea-y` et `seaY` gardent leur sens.
- **Contrôle** : nouveau `tests/mer_auto.py` (34 contrôles, Chromium : niveau d'eau inscrit par `oar2glb.py` avec et sans `WaterHeight`, conservé par `--tex-only` ; repris par l'index des tuiles ; `seaM` automatique, absent avec `--sea-y`, remplacé par `--sea-m` ; mer à `seaM` + décalage du modèle ; curseur de départ, choix du visiteur, « Valeurs d'origine » ; page ancienne inchangée ; `--update --water-from`, `--sea-m`, `--sea-y` et `seaM` conservé par un autre `--update` ; OAR sans `WaterHeight` et fichier qui n'est pas un OAR refusés ; mode tuiles sans décalage ; aide en français et en anglais). Sens opposé : huit défauts introduits exprès (la page ignore `seaM`, mer automatique désactivée, `--sea-y` explicite sans effet sur l'automatique, `--update --sea-y` sans retrait de `seaM`, index des tuiles sans niveau d'eau, `oar2glb.py` sans inscription, tuiles sans niveau d'eau, `--water-from` hors de `--update`) : le test échoue à chaque fois ; code restauré. Passent aussi, après `build.py` : `mer_hauteur`, `modulaire`, `v32`, `v34`, `v35`, `samples`, `oar2glb`, `glb2tiles`, `pbr_oar`, `tex_size`, `tex_tableau`, `tex_seul`, `oars2site`, `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `smoke`.
- **Non essayé** : la région de la boutique elle-même (sa config n'était pas lisible d'ici : le diagnostic vient du code et du `seaY: 20` qu'elle contient) ; un vrai OAR ; Windows et Edge ; `glb-viewer.html` n'utilise pas encore le niveau automatique ; quand l'OAR n'a pas de `WaterHeight`, la mer reste à 20 avec un avertissement (aucune estimation d'après le terrain) ; les GLB déjà faits n'ont pas de niveau d'eau : `--update --water-from` les corrige.
- **Reste à mettre à jour** (règle 16) : manuel (§ « Hauteur de la mer (1.9.15) » : `seaM`, `--sea-m`, `--water-from`, mer automatique ; § `oar2glb.py` : la ligne « [eau] »), `REFERENCE_JSON.md` (`seaM`), format des tuiles (`waterHeight`), historiques et procédures ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 14/11/2026 : `oars2site.py` copie `carte.html` et ne laisse pas de dossier à moitié fait (lot 1.10.25)

- **Constat** (Klaatou, en comparant le site produit à son schéma) : le site produit n'avait pas `carte.html` (la page de la carte des mondes), alors que `regions.json` était tenu à jour ; et, en cherchant, un échec de `glb2html.py` laissait un dossier de région vide dans le site.
- **Fait** : au début, `oars2site.py` copie `carte.html` (celle du dossier des outils, `dist\`) à la racine du site si elle n'y est pas ; une carte déjà là n'est jamais écrasée ; si le dossier des outils n'a pas `carte.html`, un avertissement s'affiche et la conversion continue ; `--dry-run` annonce la copie sans rien écrire. Une région nouvelle dont `glb2html.py` échoue ne laisse plus de dossier dans le site. Le retrait de l'autre mode (ancien GLB seul ou anciennes tuiles) se fait maintenant après la réussite de `glb2html.py` et non plus avant : une région déjà là dont la conversion échoue reste telle quelle (avant, son GLB était supprimé d'avance). Trois textes de plus en français et en anglais ; mode d'emploi français et anglais complétés.
- **Contrôle** : `tests/oars2site.py` complété (46 contrôles, 7 de plus : carte copiée, jamais écrasée, recopiée si supprimée, annoncée par `--dry-run`, outils sans `carte.html`, échec sur une région nouvelle sans dossier laissé, échec sur une région déjà là sans rien perdre). Sens opposé : carte jamais copiée, toujours écrasée, dossier non nettoyé après un échec, GLB supprimé avant la réussite, retrait de l'autre mode supprimé : un contrôle échoue à chaque fois ; code restauré. Un premier essai du contrôle d'échec ne distinguait rien (l'option refusée échoue avant toute création de dossier) : il provoque maintenant l'échec par un `three.js` absent (`--vendor` vers un dossier vide) pour une région nouvelle. Passent aussi : `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `smoke` ; `verif_trad.py` sans erreur sur le mode d'emploi.
- **Non essayé** : comme pour le lot 1.10.24 (un vrai OAR avec le vrai convoar ; Windows ; macOS ; une grande région par le chemin des tuiles ; durée et mémoire sur de vrais OAR ; lanceur graphique).
- **Reste à mettre à jour** (règle 16) : manuel (§ 3.1, § 3.2, § 3.10 : `--tex-size`, `--tex-quality`, `--tex-only`, `glb-stats.py`), historiques et procédures pour les lots 1.10.19 à 1.10.25 ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : nouvel outil `oars2site.py` : un dossier d'OAR devient un site web (lot 1.10.24)

- **Besoin** (Klaatou) : une boutique d'OAR voudrait montrer ses régions dans le navigateur ; il faut enchaîner, pour chaque OAR, `oar2glb.py`, `glb2tiles.py`, `glb2html.py` et la carte des mondes. Le script, d'abord écrit hors dépôt, entre dans le dépôt avec son mode d'emploi.
- **Fait** : nouveau `tools/oars2site.py`, fabriqué dans `dist\` avec son numéro de version et sa marque comme les autres outils, messages et aide en français et en anglais dans `src/i18n` (`--lang`). Pour chaque `.oar` ou `.tgz` d'un dossier, une région après l'autre : `oar2glb.py`, `glb2tiles.py` (qui décide seul des tuiles ; `--split never` ou `always` pour forcer), `glb2html.py --shared-shell`, puis `--scan-sites`. Une région déjà faite est sautée ; un échec est noté sans bloquer les autres ; code de sortie 1 si une région a échoué ; journaux, fichiers de travail et `conversion_report.json` hors du site. Options : `--only`, `--thumbs`, `--force`, `--reuse-glb`, `--keep-work`, `--work`, `--timeout-min`, `--vendor`, `--tools`, `--oar2glb-arg`, `--html-arg`, `--dry-run` ; `--tex-size`, `--tex-quality` et `--pbr-size` sont transmis à `oar2glb.py`, dont la version est contrôlée (1.10.20 et 1.10.21) ; un ancien GLB ou d'anciennes tuiles sont retirés du site quand on change de mode. Les outils lancés parlent la langue du script. Nouveaux documents `docs/fr/CONVERTIR_OARS.md` et `docs/en/CONVERT_OARS.md` (mode d'emploi, avec l'avertissement : le GLB publié peut être téléchargé) ; lignes ajoutées dans `README.md`, `README.fr.md`, `VUE_ENSEMBLE.md`, `OVERVIEW.md`, le § 2 du manuel (français et anglais) et les deux index ; `build.py`, `gen_reference.py` (`REFERENCE_OPTIONS.md`) et quatre tests (`marque`, `python_recent`, `textes_outils`, `tools_lang`) connaissent le nouvel outil.
- **Défaut trouvé par le test** : dans `dist\`, le bloc de traduction est intégré tel quel et `_I18N` n'existe plus ; la langue du script est donc lue par `langue_courante()`, valable depuis les sources et depuis `dist\`.
- **Contrôle** : nouveau `tests/oars2site.py` (39 contrôles, sur `dist\`, avec un faux convoar : liste sans rien écrire ; quatre OAR dont un nom à espace, un qui échoue et un dont le GLB existe déjà à côté ; site complet ; régions faites sautées ; tuiles puis retour à un GLB seul sans ancien fichier ; vignettes ; `--tex-size` et `--tex-quality` ; `--keep-work` ; `--reuse-glb` ; contrôle de version de `oar2glb.py` ; délai dépassé ; langues ; erreurs ; `--version` ; aide). Sens opposé : six défauts introduits exprès (nettoyage des anciens fichiers, langue non transmise, régions faites non sautées, dossier de travail gardé, contrôle de version, code de sortie) : le test échoue à chaque fois ; code restauré. `verif_trad.py` : mode d'emploi, manuel, index et vue d'ensemble sans erreur ; la paire des README avait déjà des erreurs de chemins propres à chaque langue, la nouvelle ligne en ajoute une du même type. Passent aussi : `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `readme_liens`, `apropos_liens`, `smoke`, `tex_size`, `tex_tableau`, `tex_seul`, `oar2glb`, `pbr_oar`, `sortie_cp1252`, `aide_sans_pause`, `terrain`, `glb2tiles`.
- **Non essayé** : un vrai OAR avec le vrai convoar ; Windows ; macOS ; une grande région par le chemin des tuiles ; la durée et la mémoire sur de vrais OAR (une seule mesure, de Klaatou sous Windows : un OAR de 1,45 Go en environ 2 min 12 s avec `--pbr-size 256`, mémoire montée à 61 Go, cause non établie) ; le lanceur graphique ne connaît pas encore l'outil.
- **Reste à mettre à jour** (règle 16) : manuel (§ 3.1, § 3.2, § 3.10 : `--tex-size`, `--tex-quality`, `--tex-only`, `glb-stats.py`), historiques et procédures pour les lots 1.10.19 à 1.10.24 ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : `oar2glb.py --tex-only GLB` : alléger les textures d'un GLB déjà fait (lot 1.10.23)

- **Besoin** (Klaatou) : essayer plusieurs valeurs de `--tex-size` et de `--tex-quality` sans refaire la conversion de l'OAR (longue sur une grande région), sur un GLB déjà fabriqué.
- **Fait** : option `--tex-only GLB` (comme `--terrain-only`, mais sans OAR : l'analyseur ne l'exige plus, un message clair le réclame hors `--tex-only`) : applique `--tex-size` et/ou `--tex-quality` aux textures ordinaires du GLB et écrit un nouveau GLB, `NOM-tex512.glb`, `NOM-q60.glb` ou `NOM-tex512-q60.glb` à côté de l'original, ou le fichier donné par `--output` ; l'original n'est jamais modifié (une sortie identique à l'original est refusée). Chaque image est lue puis traitée par la même fonction que lors d'une conversion : mêmes octets qu'avec l'option donnée directement à la conversion (testé). Les images des matériaux PBR (`pbr-…`) et celles qui ne sont pas dans le fichier ne sont pas touchées. Le JSON et la géométrie sont conservés ; les données binaires sont recopiées par morceaux de 8 Mo sans charger le GLB en entier ; les images modifiées passent par un tampon (en mémoire jusqu'à 256 Mo, puis sur disque) ; les décalages restent alignés sur 4 octets ; les zones `EXT_meshopt_compression` du tampon 0 sont recopiées et repointées. Aucun fichier n'est écrit si rien ne change. Affiche le tableau des tailles d'origine (lot 1.10.22), puis « N sur M modifiées : A Mo -> B Mo ; GLB : X Mo -> Y Mo (durée) ». Pas de pause finale (comme `--terrain-only`). Aide et exemple en français et en anglais.
- **Effet à connaître** : l'OAR est devenu un argument facultatif pour l'analyseur ; le lanceur graphique ne le marque donc plus comme obligatoire (un message clair s'affiche si on l'oublie).
- **Contrôle** : nouveau `tests/tex_seul.py` (48 contrôles : taille, qualité, les deux ; mêmes octets d'image que la conversion directe ; JSON hors décalages et types MIME inchangé ; géométrie recopiée à l'identique ; original intact ; GLB valide ; `--output` et refus ; GLB fait à la main avec image PBR, image hors du GLB, deux images sur une même vue, vue de 61 octets et zones meshopt ; rien à modifier ; lecture par morceaux de 777 octets ; fichiers invalides ou tronqués ; Pillow absent ; aide). Sens opposé : géométrie décalée (échec), images PBR non exclues (2 contrôles échouent), type MIME non mis à jour (4), alignement supprimé (échec), zones meshopt ignorées (1) ; code restauré. Passent aussi, après `build.py` : `tex_tableau`, `tex_size`, `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`, `textes_outils`, `python_recent`, `gui`.
- **Non essayé** : un vrai OAR avec le vrai convoar ; Windows ; la durée et la mémoire sur un vrai GLB de plusieurs centaines de Mo ou de Go avec des milliers d'images (non mesurées ; l'outil affiche la durée) ; le lanceur graphique à l'écran ; des GLB réellement compressés en Draco ou en meshopt (seuls des GLB fabriqués à la main ont servi).
- **Reste à mettre à jour** (règle 16) : manuel (§ 3.1, § 3.2, § 3.10 ; `--tex-only`), historiques, procédures ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : tableau des tailles de textures, dans `oar2glb.py` et `glb-stats.py` (lot 1.10.22)

- **Besoin** (Klaatou) : choisir la valeur de `--tex-size` sans tâtonner, sans connaître la taille d'origine des textures ; aucun outil ne donnait leur taille en pixels (`glb-stats.py` donnait seulement leur poids).
- **Fait** : à la fin de chaque conversion, `oar2glb.py` affiche le nombre et le poids des textures ordinaires par tranche de plus grand côté (jusqu'à 256 px, de 257 à 512, de 513 à 1024, de 1025 à 2048, plus de 2048 ; les tailles non lues à part), avec le plus grand côté et le poids total. Ce sont les tailles d'origine, avant toute réduction par `--tex-size` ou `--tex-quality` ; le compte rendu de la réduction (« N sur M réduites ») suit. `glb-stats.py` donne le même tableau pour un GLB déjà fait, avec les images des matériaux PBR (`pbr-…`) à part (`--tex-size` ne les touche pas). Les tailles sont lues dans les en-têtes des images (PNG, JPEG, GIF, BMP), sans les décoder et sans Pillow ; ce code de lecture est dupliqué dans les deux outils (à garder identique ; un test compare leurs résultats). `glb-stats.py` lit donc maintenant le début de chaque image : sa description (en-tête du fichier, aide en français et en anglais) ne dit plus « uniquement l'en-tête JSON ».
- **Contrôle** : nouveau `tests/tex_tableau.py` (27 contrôles : PNG, JPEG dont progressif et avec de gros segments avant la taille, GIF, BMP ; octets inconnus ou tronqués ; bornes des tranches ; GLB fait à la main avec images ordinaires, image hors du GLB et image d'un matériau PBR ; conversion complète avec faux convoar, avec et sans `--tex-size`, et sans Pillow ; aide de `glb-stats.py`). Sens opposé : tableau de `oar2glb.py` vidé (4 contrôles échouent), borne basse décalée (1), lecture des segments JPEG faussée (échec), images PBR non séparées (3) ; code restauré. `tests/tex_size.py` : un contrôle adapté (le tableau affiche maintenant une ligne « textures » à chaque conversion). Passent aussi, après `build.py` : `tex_size`, `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`, `textes_outils`, `python_recent`, `glb2tiles`, `terrain`, `gui`.
- **Non essayé** : un vrai OAR avec le vrai convoar ; Windows ; la durée de la lecture des en-têtes d'images sur un GLB de plusieurs Go avec des milliers d'images (non mesurée) ; les images d'un GLB qui ne sont pas dans le fichier (adresse ou `data:`) : leur taille est indiquée « non lue ».
- **Reste à mettre à jour** (règle 16) : manuel (§ 3.1, § 3.2, § 3.10 ; `glb-stats.py`), historiques, procédures ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : `oar2glb.py` : `--tex-size` et `--tex-quality` indépendants, aide réécrite (lot 1.10.21)

- **Constat** (Klaatou) : l'aide de `--tex-size` ne donnait ni les valeurs possibles de N ni la conséquence sur la qualité ; et `--tex-quality` n'agissait que sur les textures réduites par `--tex-size`, sans que ce soit dit : seul, il ne faisait rien. Or compresser sans changer les dimensions est un réglage à part.
- **Fait** : les deux options sont indépendantes. `--tex-size N` change le nombre de pixels (0 = rien, sinon de 16 à 8192). `--tex-quality Q` (1 à 95) compresse en JPEG sans changer les dimensions. Seul, `--tex-quality` recompresse toutes les textures opaques ; une texture dont la version compressée n'est pas plus légère garde ses octets d'origine. Avec les deux : les textures trop grandes sont réduites puis compressées à la qualité demandée, les autres textures opaques sont recompressées. Une texture transparente reste en PNG : réduite si elle est trop grande, jamais recompressée. Avec `--tex-size` seul, la qualité est 85, comme dans le lot 1.10.20.
- **Changement de comportement par rapport à 1.10.20** : `--tex-quality` seul n'avait aucun effet, il recompresse maintenant ; avec les deux options, les textures opaques plus petites que N sont maintenant recompressées (avant, seules les textures réduites l'étaient).
- **Aide** : réécrite en français et en anglais (valeurs de N avec exemples, plage de la qualité, effet sur le poids et sur l'aspect, textures transparentes, textures PBR) ; le compte rendu a un message par cas (taille seule, qualité seule, les deux) ; le message d'erreur de Pillow cite les deux options.
- **Contrôle** : `tests/tex_size.py` adapté et complété (51 contrôles : taille seule, qualité seule, les deux ; l'original gardé quand la recompression n'allège pas ; texture transparente jamais recompressée ; emballage et conversion complète ; valeurs refusées ; Pillow absent ; l'aide donne 0, 16 à 8192 et 1 à 95). Sens opposé : qualité seule rendue sans effet (10 contrôles échouent), garde de l'original supprimée (1), recompression des transparentes permise (5) ; code restauré. Passent aussi : `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`.
- **Non essayé** : un vrai OAR avec le vrai convoar ; Windows ; le poids gagné par la qualité seule sur de vraies textures (non mesuré) ; l'aspect dans la page ; le temps et la mémoire avec des milliers de textures.
- **Reste à mettre à jour** (règle 16) : manuel (§ 3.1, § 3.2, § 3.10, annexe § 13), historiques, procédures ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : `oar2glb.py --tex-size` : réduire les textures ordinaires du GLB (lot 1.10.20)

- **Besoin** (boutique d'OAR qui voudrait montrer ses régions dans le navigateur) : la page télécharge le GLB, donc toute personne qui ouvre la page peut l'enregistrer avec ses textures ; aucun outil n'offrait de réduire les textures ordinaires (`--pbr-size` ne touche que les textures PBR). Cela ne protège pas la géométrie ; cela rend le GLB plus léger (non mesuré) et les textures moins utiles à qui le télécharge.
- **Fait** : deux options dans `oar2glb.py`. `--tex-size N` (défaut 0 : rien ne change) : une texture ordinaire dont le plus grand côté dépasse N pixels est réduite au moment de l'emballage du GLB, en gardant ses proportions ; JPEG, ou PNG si elle a de la transparence (feuillages, grilles : ils restent découpés) ; une texture déjà assez petite ou illisible garde ses octets d'origine. `--tex-quality Q` (1 à 95, défaut 85) : qualité du JPEG. N doit valoir 0 ou être compris entre 16 et 8192 ; Pillow est demandé (message clair avant toute conversion s'il manque). Le compte rendu dit combien de textures ont été réduites et le poids avant et après. Les textures PBR ne sont pas concernées (`--pbr-size`).
- **Contrôle** : nouveau `tests/tex_size.py` (30 contrôles : réduction d'une grande texture opaque et d'une grande texture à transparence, palette avec transparence, RGBA tout opaque, petite texture et octets illisibles inchangés, emballage avec et sans réduction, conversion complète avec OAR minimal et faux convoar, valeurs refusées, Pillow absent). Sens opposé : transparence perdue exprès, puis réduction supprimée exprès : 6 contrôles échouent à chaque fois, code restauré. Passent aussi : `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`.
- **Non essayé** : un vrai OAR avec le vrai convoar ; Windows ; le temps et la mémoire avec des milliers de textures (non mesurés) ; l'aspect des textures réduites dans la page ; l'affichage des deux options dans le lanceur graphique (il lit l'analyseur de `oar2glb.py`).
- **Reste à mettre à jour** (règle 16) : manuel (options de `oar2glb.py`), procédures, historiques ; `REFERENCE_OPTIONS.md` est refait par `build.py` (à commiter avec le lot) ; `REPRISE.md` (règle 23).

### 13/11/2026 : test de l'éditeur de zones du viewer, menus Déclenchement et Cône (lot 1.10.19)

- **Constat** : l'éditeur de zones du viewer (`glb-viewer.html`) propose, pour une zone `url`, un menu « Déclenchement » (`trigger`) et un menu « Repère (cône) » (`cone`) depuis le lot 1.10.16 ; aucun test ne les faisait tourner (« non essayé » dans l'entrée 1.10.16).
- **Fait** (test seulement : aucun code ne change, `dist\` et `VERSIONS.json` identiques) : nouveau `tests/editeur_cone.py` (Chromium sans tête). Une zone ouverte par un clic sur son titre, comme à la souris : « au clic » + cône « toujours » donne `trigger` `click` et `cone` `true` ; « en marchant dedans » + « jamais » donne `enter` et `cone` `false` ; « selon le déclenchement » retire la clé `cone` ; « les deux » est enregistré. Le viewer n'affiche aucun cône (mode éditeur, voulu depuis la v36 : `coneFor` retourne faux quand l'éditeur est actif) : vérifié. Bout en bout : les zones sorties de l'éditeur, données à `glb2html.py`, donnent une page avec le cône des zones « au clic + toujours » et « en marchant dedans + selon le déclenchement », et sans celui de « en marchant dedans + jamais » et « au clic + selon le déclenchement ». Aucune erreur JavaScript.
- **Contrôle** : le test passe sur `main` ; sens opposé : menu « Cône » cassé exprès dans une copie de `dist\glb-viewer.html` (il n'écrit plus `cone`) : 3 contrôles échouent, copie restaurée. `smoke` et `dist_a_jour` passent. Klaatou a aussi vu la zone `url` avec cône et `hop://` marcher chez lui (démo et local), et `zones_url_cone.py` passer sous Windows, dans Edge et dans Comet.
- **Non essayé** : Windows, Edge, Firefox, Safari pour `editeur_cone.py` lui-même (Chromium sous Linux seulement) ; une zone `url` https déclenchée en marchant dedans (le navigateur peut bloquer l'ouverture d'un onglet sans clic).
- **Reste à mettre à jour** : rien pour ce lot ; `REPRISE.md` (règle 23) : la ligne « topic `therejs` » du § 6.2 est fausse (corrigé sur GitHub), à retirer à la prochaine reprise.

### 13/11/2026 : tests `v35` et `v36` : attendre l'état au lieu d'une pause de 300 ms (lot 1.10.18)

- **Constat** : `tests/v35.py` échouait de façon intermittente sur « un second clic les déplie » (une fois sur trois ou quatre dans le bac à sable, y compris sur `main` d'origine ; vu une fois pendant le lot 1.10.16). La page n'était pas en cause.
- **Cause** : à la souris, le titre d'un panneau repliable n'agit que 250 ms après le clic, pour qu'un double-clic ne replie pas (`template.html:1167`) ; le test attendait 300 ms fixes puis lisait l'état. Sur le Chromium logiciel, la page peut agir plus tard : le test lisait avant. Mesuré sur la section isolée : quand l'échec se produit, les deux clics sont espacés de 360 ms, le navigateur compte 1 pour chacun (pas de double-clic, aucun `dblclick`), et une lecture 1,5 s plus tard montre les deux panneaux dépliés. Même défaut que celui du lot 1.7.13 (pause fixe au lieu d'attendre la condition).
- **Fait** (tests seulement : aucun code ne change, `dist\` et `VERSIONS.json` identiques) : une fonction `attendre` dans `tests/v35.py` et `tests/v36.py` attend l'état voulu (8 s au plus ; si la condition ne vient pas, le contrôle qui suit l'échoue comme avant) à la place des six pauses de 300 ms : trois dans `v35.py`, trois dans `v36.py` (même classe de défaut).
- **Contrôle** : section isolée de `v35` (jusqu'à « un second clic les déplie ») relancée 8 fois : 8 réussites ; avant le correctif, environ 3 échecs sur 4 relances. `v35` complet : 2 passes, tout passe ; `v36` complet : 2 passes, tout passe. Sens opposé : avec le repli de la page volontairement cassé (essai temporaire, remis à l'état de `main`), `v35` échoue sur le repli (trois contrôles), le test détecte donc toujours un vrai défaut. `dist_a_jour` passe, build avec `--vendor` : `dist\` et `VERSIONS.json` inchangés.
- **Non essayé** : Windows, Edge. Le même motif (pause fixe) peut exister dans d'autres tests ; seuls ceux qui portent le commentaire « v41 : à la souris, le titre replie 250 ms après le clic » ont été repris (recherche dans `tests/`).

### 13/11/2026 : documents du lot 1.10.16 ; démo Sandbox_BMoG annoncée (lot 1.10.17)

- **Demandé par Klaatou** (le lot 1.10.16 marche chez lui) : mettre les documents à jour, avec la présentation de la démo Sandbox_BMoG.
- **Fait** (documents seulement : aucun code ne change, `dist\` et `VERSIONS.json` identiques, aucun fichier fabriqué ne change de numéro) :
  - `MANUEL.md` et `MANUAL.md` : § 5.7.1 (une zone lien web se déclenche aussi en marchant dessus ; pour un `hop://` : même onglet, confirmation du navigateur ; une adresse web s'ouvre dans un nouvel onglet que le navigateur peut bloquer faute de clic, **non essayé**), § 5.8 (déclenchement : portails et liens web), touches E et T et tableau des gestes, § 7.17 (clé `cone` par zone, liste de l'éditeur), tableau des ajouts après la 1.10.0 ;
  - `PROCEDURES.md` § 13 (régler « Déclenchement » sur « les deux » ou « en marchant dedans ») ; `VUE_ENSEMBLE.md` et `OVERVIEW.md`, `README.fr.md` et `README.md` : la démo Sandbox_BMoG (région de la grille OpenSim BloodMoon Pack, merci à Vlad ; matériaux PBR d'OpenSim 0.9.3 et leur nouvel éclairage ; cercle de saut `hop://` vers la même région de la grille) ; `HISTORIQUE.md` et `HISTORY.md` : lots 1.10.16 et 1.10.17.
- **Contrôle** : `verif_trad.py` sur les quatre couples modifiés (manuel, procédures, historique, vue d'ensemble) : 0 erreur, et le même nombre d'avertissements que sur `main` avant le lot ; passent `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `marque`, `dist_a_jour` ; build avec `--vendor` : `dist\` et `VERSIONS.json` inchangés ; `docs/REFERENCE_OPTIONS.md`, réécrit par le build du bac à sable, remis à l'état de `main`. `git grep` des noms interdits (règle 25) : aucun.
- **Non essayé** : le rendu des nouveaux paragraphes sur GitHub ; `doc_options` (il échoue dans le bac à sable avec ou sans ce lot).
- **Reste à mettre à jour** : la démo (`index.html`, `glb-viewer.html`, `glb2html.py` du lot 1.10.16 à recopier dans le dépôt de démo, `zones.json` de Sandbox_BMoG en `url` / `both`) ; `REPRISE.md` (règle 23).

### 13/11/2026 : zones « lien » déclenchées en marchant dessus ; repère (cône) réglable zone par zone, clé `cone` (lot 1.10.16)

- **Demandé par Klaatou** : une zone en cercle qui ouvre un `hop://` vers la région OpenSim (démo du bac à sable), déclenchée **aussi en marchant dessus**, avec le cône de repérage au-dessus, **réglable zone par zone dans le JSON** (pas seulement par la touche T).
- **Constat** : sa zone (type `portal` avec une clé `link`) ne faisait rien : `link` n'est lue que pour le type `image` (`core.js:1960`), et un portail ne lit pas `hop:` (`okUrl`). Avec le type `url` et le `hop://` dans `target`, le clic et E marchaient, mais pas la marche dessus : `trigger` était forcé à `click` pour tout type autre que `portal` (`core.js:1959`, `gen_tpl.py:205`), l'entrée dans la zone ne comptait que pour `portal` (`core.js:1286`, `1335`, `2446`) et le cône n'existait que pour un portail ou un déclenchement autre que `click` (`core.js:1987`).
- **Fait** :
  - une zone `url` accepte `trigger` : `click` (comme avant), `enter` ou `both` ; l'adresse s'ouvre alors quand on entre dans la zone (un `hop://` dans le même onglet : le navigateur demande confirmation) ; `ha` reste toujours au clic ;
  - clé **`cone`** facultative (`true` ou `false`) : `true` met un cône même sur une zone « au clic », `false` n'en met jamais (même sur un portail), absente : comme avant (cône pour un portail ou un déclenchement `enter` / `both`) ; la touche T masque toujours tous les cônes ; la clé n'est écrite que si elle vaut `true` ou `false` ; sans effet sur une arrivée (`--show-spawns`) et un tableau ;
  - éditeur du viewer : liste « Déclenchement » pour les zones `url`, et liste « Repère (cône) au-dessus de la zone » (selon le déclenchement / toujours / jamais) ; textes français et anglais ;
  - `docs/fr/REFERENCE_JSON.md` et `docs/en/REFERENCE_JSON.md` : `trigger`, nouvelle ligne `cone`, `zoneCone`.
- **Pour la zone de Klaatou** : `"type": "url"`, `"target": "hop://…"`, `"trigger": "both"` (ou `"enter"`), `"shape": "ring"`, et `"cone": true` si on veut le cône quel que soit le déclenchement ; supprimer `link`.
- **Contrôle** : nouveau `tests/zones_url_cone.py` (8 contrôles : déclenchement conservé, `ha` au clic, clé `cone`, liste des cônes, entrée dans une zone `url` `both` qui ouvre le `hop://` dans le même onglet, E sur une zone `url` au clic, la traverser ne l'ouvre pas) ; sur `main` d'origine 4 contrôles échouent, avec le correctif tout passe. Passent aussi `smoke`, `i18n`, `samples`, `dist_a_jour`, `marque`, `version_page`, `portail_interne`, `image_zone`, `v36` ; `verif_trad` sur `REFERENCE_JSON` : 0 erreur. `v35` : un échec (« un second clic les déplie ») à une passe, absent à la relance, et présent sur `main` d'origine : instable, sans rapport avec ce lot. Suite complète non lancée. Numéros par fichier : `glb2html.py`, `index.html` et `glb-viewer.html` prennent 1.10.16 ; `carte.html`, `presence_server.py` et les autres gardent leur numéro (rien à renvoyer sur la VM).
- **Non essayé** : Windows, Edge ; l'éditeur du viewer (les deux listes) ; un vrai viewer OpenSim enregistré pour `hop://`.
- **Reste à mettre à jour** (règle 16) : manuel (zones `url` : déclenchement, cône ; § 5 et touche T), `HISTORIQUE.md` / `HISTORY.md` ; la démo (`index.html`, `glb-viewer.html`, `glb2html.py` changent) ; `REPRISE.md` (règle 23).

### 13/11/2026 : documents à jour pour les lots 1.10.13 et 1.10.14 ; image des huit raccourcis (lot 1.10.15)

- **Demandé par Klaatou** : mettre les documents à jour (règle 16) ; sa capture du bureau Windows montre les huit raccourcis, la fenêtre du lanceur avec son icône et la ligne « Fonction ».
- **Fait** (documents seulement : aucun code ne change, `dist\` et `VERSIONS.json` identiques, aucun fichier fabriqué ne change de numéro) :
  - `MANUEL.md` et `MANUAL.md` : § 3.9 (la légende de l'image, et « Essayé par Klaatou sous Windows » pour l'icône de la fenêtre, `glb-stats`, la ligne « Fonction » et les huit raccourcis) ; § 7.62 (retirer l'icône : `--no-credit`, `--update`, `--map-page`, en-tête de `regions.json`, le lien du pied de la carte qui reste) ; § 7.65 (la mer n'est plus comptée) ; § 10.3 (pseudos des visiteurs restés en vue globale, non réservés ; une visite n'est écrite qu'à sa fin ; la boucle de `lance_presence.sh` garde sa ligne de commande : relancer la session `tmux`) ; § 13 ;
  - `REFERENCE_JSON.md` : clé `credit` de la configuration et de l'en-tête de `regions.json` ; `CREATEURS.md` ; `PROCEDURES.md` (§ 11 : `--visits-names` dans les deux lignes de lancement et dans « Choix de l'auteur » ; la clé de la carte n'entre pas dans le dépôt) ; `PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md` (légende) ; `INDEX.md` ; `HISTORIQUE.md` et `HISTORY.md` (lots 1.10.13 à 1.10.15) ;
  - **image** `docs/images/raccourcis.png` : remplacée par la capture de Klaatou, découpée sur les huit icônes du bureau (livrée à part, hors du patch).
- **Contrôle** : `verif_trad.py` sur les sept couples modifiés (manuel, procédures, procédures simples, index, historique, créateurs, référence JSON) : 0 erreur, comme avant le lot ; build avec `--vendor` : `dist\` et `VERSIONS.json` inchangés ; passent `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `samples`, `dist_a_jour`, `marque` ; `doc_options` non lancé (il échoue dans le bac à sable avec ou sans les lots de documents) ; `docs/REFERENCE_OPTIONS.md`, réécrit par le build du bac à sable, remis à l'état de `main`.
- **Non essayé** : le rendu des nouveaux paragraphes sur GitHub ; la barre des tâches (l'icône de la fenêtre n'est vue que dans la barre de titre).
- **Reste à mettre à jour** : la démo (les lots 1.10.13 et 1.10.14 changent `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py`) ; `REPRISE.md` (livré à la reprise, règle 23).

### 13/11/2026 : reflets : la mer n'est plus comptée comme un matériau métallique (lot 1.10.14)

- **Constaté par Klaatou** (capture et diagnostic de la démo `ShowRoom3D`, page 1.10.11) : la page propose les reflets (« Cette région contient 1 matériau métallique (PBR) ») alors que la région n'a pas de PBR (elle date d'avant l'extraction des PBR). Le diagnostic dit « Reflets métalliques : 0 % ; matériaux métalliques chargés : 1 sur 16, dont 0 avec reflets ».
- **Cause** (`src/core.js`, `metalInfo`) : le décompte parcourt toute la scène, **mer comprise**. Quand la mer est un matériau standard, elle a `metalness: 0.1` (`core.js:444`), au-dessus du seuil `METAL_MIN` de 0,05 : elle comptait pour un métal, et la page proposait des reflets sur toute région avec mer. Les tests des lots 1.10.7 à 1.10.11 étaient tous faits avec `--no-sea` : ils ne pouvaient pas le voir. Lu dans `galerie.glb` du paquet : 15 matériaux, aucun `metallicFactor` supérieur à 0,05 ; avec la mer, 16 : cohérent avec « 1 sur 16 » (le GLB de `ShowRoom3D` lui-même n'a pas été lu). Le nom `pbrmat-…` d'un matériau (vu dans l'infobulle) n'est écrit par aucun de nos outils (recherche dans le code) : il ne prouve pas que le matériau est PBR.
- **Fait** : `metalInfo` ignore le matériau de la mer (`m !== seaMat`) : plus de proposition ni de ligne de diagnostic fausse ; les matériaux de la région sont comptés comme avant. Le total du diagnostic ne compte plus la mer (ici « 0 sur 15 »).
- **Contrôle** : `tests/reflets_metal.py` : deux pages avec mer (animée et non animée) et sans aucun métal : aucune proposition, aucun matériau métallique compté, et la scène contient bien un matériau standard de `metalness` supérieure à 0,05 (la mer). Sur le code de la 1.10.13 les deux contrôles échouent, avec le correctif tout passe. Passent aussi `smoke`, `i18n`, `dist_a_jour`, `marque`, `version_page`, `image_diag`, `v39`, `v42`, `mer_hauteur`. Numéros par fichier : `index.html`, `glb-viewer.html` et `glb2html.py` prennent 1.10.14 ; `carte.html` et `presence_server.py` gardent 1.10.13 (rien à envoyer sur la VM).
- **Non essayé** : Windows, Edge ; la région `ShowRoom3D` elle-même.
- **Reste à mettre à jour** (règle 16) : manuel § 7.65 (le décompte exclut la mer), en français et en anglais ; la démo (`index.html`, `glb-viewer.html` et `glb2html.py` changent).

### 13/11/2026 : journal des visites : pseudos des visiteurs en vue globale ; option `--no-credit` (lot 1.10.13)

- **Demandé par Klaatou** : (1) que le journal des visites montre les pseudos, y compris ceux des visiteurs qui n'ont pas passé le mode promenade (le journal n'est pas public) ; (2) un paramètre pour ne pas avoir l'icône « Réalisé avec Web_3d » en bas à droite.
- **Constat** (1) : `--visits-names` existait, mais ne notait que les promeneurs (`presence_server.py` pose `vname` à l'entrée en promenade) : un visiteur resté en vue globale n'avait jamais de pseudo. Le `lance_presence.sh` envoyé par Klaatou n'avait pas l'option au début de la conversation. Le journal n'écrit une visite qu'à sa fin (déconnexion) : seules les visites qui se terminent après le relancement ont un pseudo.
- **Fait** :
  - **serveur** (`src/presence_server.py`) : avec `--visits-names`, le pseudo que la page d'un visiteur en vue globale envoie dans son `hello` est noté (`clean_name`). Il n'est **pas réservé** : n'importe quel navigateur peut en envoyer un. S'il se met à marcher, le pseudo réservé le remplace. Sans l'option rien n'est noté. Texte d'aide de `--visits-names` mis à jour ;
  - **`glb2html.py --no-credit`** (défaut `--credit`) : la configuration de la région reçoit `"credit": false` et la page n'ajoute pas l'icône (`src/template.html`). La clé n'existe **que** dans ce cas : la configuration d'exemple et `tests/samples.py` ne changent pas. `--update --no-credit` l'écrit, `--update` sans option la garde, `--update --credit` la retire (`merge_maj_cfg`) ;
  - **carte** : `--map-page FILE --no-credit` écrit `credit: false` dans la configuration de la page ; la carte hébergée (`carte.html`) lit `"credit": false` à la racine de `regions.json`, comme `showUrl` ;
  - le lien texte « Réalisé avec Web_3d » du pied de page de la carte reste (seule l'icône du coin est retirée) ; le chat et la colonne de boutons gardent leur place (bas à droite) ;
  - textes (`src/i18n`) : `py.glb2html.help.credit` et `py.presence.help.visits_names`, en français et en anglais.
- **Contrôle** : `tests/v48.py` : un spectateur nommé est noté avec `--visits-names` (échoue sur le code de la 1.10.12) et n'est pas noté sans l'option ; `tests/credit.py` : 10 contrôles ajoutés (page et carte sans icône, sans erreur JavaScript, lien du pied de la carte conservé, `--update` dans les quatre cas, `--map-page` avec et sans l'option), 6 échouent sur le code de la 1.10.12, tout passe avec le correctif. Passent aussi `i18n`, `samples`, `smoke`, `dist_a_jour`, `marque`, `version_page`, `textes_outils`, `gui`, `v47`, `carte_pseudos`, `v52`, `python_recent`. Numéros par fichier après le build : `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` et `presence_server.py` prennent 1.10.13, les autres gardent le leur.
- **À faire sur la VM** : envoyer `presence_server.py` de `dist\` par `scp`, puis `systemctl restart web3d-presence` (sans lui, le serveur de la VM n'écrit que les pseudos des promeneurs).
- **Non essayé** : Windows, Edge, Firefox, Safari ; la durée pendant laquelle l'icône reste visible avant d'être retirée au chargement de la configuration (non mesurée).
- **Reste à mettre à jour** (règle 16) : manuel (§ 10.3 : pseudos des visiteurs ; `--no-credit` et la clé `credit`), `REFERENCE_JSON.md` (clé `credit` de la configuration et de l'en-tête de `regions.json`) et `CREATEURS.md`, en français et en anglais ; la démo (`index.html`, `carte.html`, `glb-viewer.html` et `glb2html.py` changent).

### 13/11/2026 : documents à jour pour les lots 1.10.3 à 1.10.11 (lot 1.10.12)

- **Demandé par Klaatou** : mettre à jour les documents en retard (règle 16), à la reprise du 13/11/2026.
- **Fait** (documents seulement : aucun code ne change, `dist\` et `VERSIONS.json` identiques, donc aucun fichier fabriqué ne change de numéro) :
  - `MANUEL.md` et `MANUAL.md` : § 3.9 (sept outils avec `glb-stats`, ligne « Fonction », icône de la fenêtre, huit raccourcis, légende de l'image, Python 3.10 à 3.14 et le défaut de 3.14 corrigé en 1.10.4) ; plus de pause « Entrée » après `--help` (tableaux de `oar2glb.py` et de `glb2tiles.py`) ; § 7.46 (« Valeurs d'origine ») ; § 7.53 (le diagnostic dans une fenêtre) ; **nouveau § 7.65** (reflets métalliques : curseur, 0 % par défaut, proposition à 60 %, « Valeurs d'origine », ligne du diagnostic, coût, estimations) ; § 9.16 (bloc replié « Clé des pseudos », clé refusée non renvoyée) ; § 13 (ligne « Ajouts après la 1.10.0 ») ;
  - `PROCEDURES_SIMPLES.md` et `SIMPLE_PROCEDURES.md` (§ 11 : sept outils, légende de l'image ; clé des pseudos), `PROCEDURES.md` (clé des pseudos), `INDEX.md` (deux lignes), `HISTORIQUE.md` et `HISTORY.md` (une ligne) ;
  - dans le manuel anglais, le curseur et le bouton portent le nom de l'interface anglaise (« Metal reflections », « Default values ») ; `HISTORY.md` dit encore « Original values » dans l'ancienne ligne du lot 1.10.11, laissée telle quelle.
- **Contrôle** : `verif_trad.py` sur les cinq couples modifiés (manuel, procédures, procédures simples, index, historique) : 0 erreur ; sur le premier essai, deux erreurs (`glb2html_opts_SALON` et `glb2html_metal_asked_SALON` écrits `ROOM` en anglais) corrigées ; build avec `--vendor` : `dist\` et `VERSIONS.json` inchangés ; passent `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `samples`, `dist_a_jour`, `marque`. `doc_options` échoue (1 échec) avec ou sans ce lot : même résultat sur `main` d'origine dans le bac à sable (Python 3.12 écrit autrement les options `--x`/`--no-x`) ; `docs/REFERENCE_OPTIONS.md`, réécrit par le build du bac à sable, a été remis à l'état de `main`. Faits cités relus dans `src/` (curseur 0 à 200 par pas de 5, relevé toutes les 2 s pendant 60 essais, fenêtre de 820 px et 90 % de l'écran au plus, hauteur de la zone de texte 80 % au plus, clés du navigateur) et dans `tools/web3d_gui.py` (`for nom, fichier in OUTILS`, sept outils).
- **Non essayé** : Windows (icône de la fenêtre, huit raccourcis : lus dans le code, pas exécutés) ; le rendu des nouveaux paragraphes sur GitHub.
- **Reste à mettre à jour** : l'image `docs/images/raccourcis.png` montre encore sept raccourcis (la légende le dit) : capture à refaire chez Klaatou sous Windows ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` ont changé depuis la 1.10.0).

### 12/11/2026 : « Valeurs d'origine » remet aussi la proposition des reflets (lot 1.10.11)

- **Constaté par Klaatou** : après avoir remis les reflets à 0 % avec le curseur, la barre qui repère les métaux PBR ne revient pas, et il n'a aucun moyen de la rappeler.
- **Cause** (`src/template.html`) : toucher au curseur vaut réponse et est retenu pour la région (`glb2html_metal_asked_<région>`, lot 1.10.10), et rien ne l'effaçait.
- **Fait** : « Valeurs d'origine » (Réglages) efface aussi cette réponse, remet les reflets à 0 % et la page repropose aussitôt les reflets si la région contient des métaux. Sans autre manipulation dans le navigateur.
- **Contrôle** : `tests/reflets_metal.py` (section 8) : après un réglage du curseur, rechargement sans barre, puis « Valeurs d'origine » : reflets à 0 %, réponse effacée et barre de retour. Sur le code de la 1.10.10 ce contrôle échoue, avec le correctif tout passe. Passent aussi `mer_hauteur`, `v36`, `v36_lang`, `v42`, `v45_lib`, `v46`, `v52`, `smoke`, `samples`, `i18n`, `tuiles`, `dist_a_jour`, `marque`, `version_page`, `credit`, `icone`.
- **Non essayé** : Windows réel, Edge, Firefox, Safari (Chromium sous Linux seulement).
- **Reste à mettre à jour** (règle 16) : manuel (Réglages : « Valeurs d'origine » remet aussi la proposition des reflets), en français et en anglais ; la démo (`index.html`, `glb-viewer.html`, `glb2html.py` changent).

### 12/11/2026 : fenêtre du diagnostic ajustée ; la page propose les reflets quand elle voit des métaux PBR (lot 1.10.10)

- **Constaté et demandé par Klaatou** (capture) : la fenêtre du diagnostic n'est pas de la taille de ce qu'elle montre (lignes coupées, barre horizontale) et ne se redimensionne que verticalement ; et `index.html` doit repérer les PBR et proposer d'activer un certain pourcentage de reflets.
- **Fait** :
  - **fenêtre du diagnostic** (`src/core.js`, `diagShow`) : largeur selon le contenu (820 px au plus, 90 % de l'écran), redimensionnable dans **les deux sens** (`resize: both`, coin en bas à droite), lignes longues **repliées** (`white-space: pre-wrap` : plus de barre horizontale), hauteur de la taille du texte jusqu'à 80 % de l'écran ;
  - **proposition des reflets** (`src/template.html`) : quand la région contient des matériaux métalliques (`metalInfo`) et que les reflets sont à 0 %, une barre `#metalAsk`, du style de la proposition du rendu léger, dit « Cette région contient N matériaux métalliques (PBR). Activer les reflets à 60 % ? » avec Oui et Non (en rendu sans carte graphique elle ajoute « cela peut ralentir »). **Une seule fois par région** : Oui, Non ou un réglage du curseur sont retenus (`glb2html_metal_asked_<région>`) ; Oui règle le curseur à 60 % et le mémorise avec les autres réglages. Les tuiles arrivant peu à peu, la page regarde toutes les 2 s pendant 2 minutes. Textes `page.metal.*` en français et en anglais ;
  - **changement de comportement** : le défaut des reflets est maintenant **0 % partout** (lot 1.10.7 : 60 % avec une carte graphique, 0 % sinon) ; c'est la proposition qui les active, avec l'accord du visiteur. Le 60 % reste une estimation.
- **Contrôle** : `tests/reflets_metal.py`, nouvelle section 8 (10 contrôles : la barre et son texte avec 2 métaux, Oui, rechargement, Non, curseur, région sans métal, anglais, mode tuiles) ; `tests/v39.py` : taille et redimensionnement de la fenêtre. Sur le code de la 1.10.9 les deux échouent, avec le correctif tout passe. Passent aussi `v36`, `v36_lang`, `v40`, `v42`, `v45`, `v46`, `v47`, `v52`, `image_diag`, `gif_anim`, `version_page`, `i18n`, `smoke`, `samples`, `tuiles`, `mer_hauteur`, `paquets`, `dist_a_jour`, `marque`, `credit`, `icone`.
- **Non essayé** : Windows réel, Edge, Firefox, Safari ; l'aspect de la barre sur un écran tactile ou avec le pavé affiché (positions réglées d'après celles du rendu léger, sans les voir) ; deux barres ensemble (rendu léger et reflets).
- **Reste à mettre à jour** (règle 16) : manuel (Réglages : « Reflets métalliques » et la proposition ; le diagnostic dans une fenêtre), en français et en anglais ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent).

### 12/11/2026 : diagnostic : affiché dans une fenêtre en plus d'être copié, et correction d'une conclusion du lot 1.10.8 (lot 1.10.9)

- **Demandé par Klaatou** : que le diagnostic s'affiche dans une fenêtre en plus d'être placé dans le presse-papiers.
- **Fait** (`src/core.js`, `diagShow` ; `src/template.html`, `src/viewer_tpl.html`) : un clic sur « Copier le diagnostic » (fenêtre Informations / État de la page, panneau de `glb-viewer.html`) copie toujours le texte, et l'affiche aussi dans une fenêtre centrée : titre « Diagnostic », message de copie (le même que la bulle : « Diagnostic copié » ou « Copie impossible… »), croix et Échap pour la fermer, texte lisible et sélectionnable (`#diagOut`, lecture seule), hauteur limitée à l'écran. Un nouveau clic la rouvre et met le texte à jour. Si la copie est refusée, le texte est sélectionné comme avant. L'ancien champ caché sous le bouton (page) et dans le panneau (viewer) disparaît. Textes `core.diag.win.title` et `core.diag.win.close`.
- **Correction du lot 1.10.8** : j'avais conclu de la mesure de Klaatou (15 images par seconde à 0 % comme à 60 %) qu'il n'y avait « aucun coût mesurable » en rendu logiciel. C'était faux : son diagnostic montre une **NVIDIA GeForce RTX 3090** (rendu matériel, donc le défaut est 60 %), et le « Rendu léger » plafonnait à **15 images par seconde** (« images/s au plus : 15 ») : la mesure était bridée, elle ne disait rien du coût. Pour mesurer le coût des reflets : décocher « Rendu léger », marcher en regardant des métaux, puis comparer la ligne « Images rendues par seconde » à 0 % et à 60 %. L'entrée du lot 1.10.8 est corrigée en conséquence.
- **Contrôle** : `tests/v39.py` : la fenêtre (visible, texte, même message que la copie, tient dans l'écran, croix, nouveau clic, Échap, titre et croix en anglais, viewer) ; le contrôle « copie réussie, rien d'affiché » est remplacé. Sur le code de la 1.10.8 le contrôle de la fenêtre échoue, avec le correctif tout passe. `tests/gif_anim.py` ferme la fenêtre avant de lire l'image de la page (elle cache le centre de l'écran). Passent aussi `v36`, `v36_lang`, `v39`, `v40`, `v42`, `v45`, `v46`, `v47`, `v52`, `image_diag`, `version_page`, `reflets_metal`, `i18n`, `smoke`, `samples`, `tuiles`, `paquets`, `dist_a_jour`, `marque`, `credit`, `icone`.
- **Non essayé** : Windows réel, Edge, Firefox, Safari (Chromium sous Linux seulement) ; l'apparence sur de petits écrans (seul le contrôle « tient dans l'écran » est fait, avec une fenêtre de 1000 x 700).
- **Reste à mettre à jour** (règle 16) : manuel (le diagnostic s'affiche dans une fenêtre), en français et en anglais ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent). `REPRISE.md` dit que l'Edge de Klaatou est en rendu logiciel : à corriger (son diagnostic montre une RTX 3090 dans Chrome).

### 12/11/2026 : diagnostic : ligne « Reflets métalliques » (lot 1.10.8)

- **Demandé par Klaatou** : après son essai du curseur (effet d'éclairage bien visible devant les sphères du sandbox complet), une ligne dans le diagnostic pour savoir si une région contient des métaux et si le curseur agit. **Mesure de Klaatou** (RTX 3090, devant les sphères du sandbox) : 15 images par seconde avec 0 % comme avec 60 %, mais le « Rendu léger » plafonnait à 15 images par seconde : la mesure ne dit rien du coût (conclusion corrigée au lot 1.10.9).
- **Fait** (`src/core.js`, `diagText` et `metalInfo`) : le diagnostic copié par « Copier le diagnostic » contient « Reflets métalliques : N % ; matériaux métalliques chargés : A sur B, dont C avec reflets ». A, B et C comptent les matériaux standard uniques de la scène (en mode tuiles, seulement ceux déjà chargés) ; « métallique » veut dire `metalness` supérieure à 0,05, comme pour les reflets. Textes `core.diag.metal` et `core.diag.metal.v` en français et en anglais.
- **Contrôle** : `tests/reflets_metal.py`, nouvelle section 7 (3 contrôles : 2 matériaux métalliques sur 3 à 0 %, puis 2 avec reflets à 60 %, puis l'anglais) ; sur le code de la 1.10.7 les 3 échouent. Passent aussi `image_diag`, `v39`, `v40`, `v42`, `v45`, `v46`, `gif_anim`, `version_page`, `i18n`, `smoke`, `samples`, `tuiles`, `dist_a_jour`, `marque`.
- **Non essayé** : Windows, Edge (Chromium seulement) ; la ligne sur une région en tuiles dont les tuiles sont encore en chargement.
- **Reste à mettre à jour** (règle 16) : manuel (la ligne du diagnostic), en français et en anglais ; la démo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` changent).

### 12/11/2026 : viewer : reflets métalliques et curseur « Reflets métalliques » dans Réglages (lot 1.10.7)

- **Constaté et accepté par Klaatou** : les métaux PBR sont plus sombres dans la page que dans Blender ; il a accepté la proposition d'un environnement donné aux seuls matériaux métalliques, réglable dans Réglages.
- **Cause** (`src/core.js`, lumières lignes « AmbientLight », « DirectionalLight », « HemisphereLight » ; aucun `scene.environment`) : un matériau entièrement métallique (`metalness` 1) ne reçoit pas la lumière d'ambiance, il ne reflète que son environnement, et la scène n'en avait pas. Mesuré (Chromium, three 0.160.0, mêmes lumières que la page) : une sphère grise métallique de rugosité 0,7 donne 52 sur 255, la même non métallique 114 (vue de face) ; vue de dessus, 52 contre 249.
- **Fait** :
  - **environnement** : un petit décor (ciel, horizon clair, sol chaud, un point lumineux) filtré une fois (`PMREMGenerator`), créé à la première utilisation et **donné seulement aux matériaux de `metalness` supérieure à 0,05** (`metalApply`, appelé par `fixMaterials` pour le GLB unique et pour chaque tuile, et par `setCfg`) ; le reste de la scène ne change pas ;
  - **réglage** `cfg.metalEnv` (en %, 0 = aucun reflet et aucun environnement créé) et curseur « Reflets métalliques : N % » de Réglages (de 0 à 200 %), mémorisé avec les autres réglages (`metal` dans `glb2html_opts_*`) ; « Valeurs d'origine » le remet à la valeur de la page ;
  - **valeur par défaut selon le moteur de rendu** (`metalEnvDefault`, avec la détection de rendu logiciel qui propose déjà le rendu léger) : **60 % avec une carte graphique, 0 % en rendu logiciel** (Basic Render, SwiftShader, llvmpipe). Raison, mesurée sous SwiftShader à 1440 x 900 : une surface métallique avec reflets coûte environ 3 fois plus par image (9 puis 25 ms sur un sol, 27 puis 85 ms sur trois sphères). Le 60 % est une **estimation**, à ajuster en regardant de vrais OAR PBR ;
  - les GLB réels des paquets (`region.glb`, `galerie.glb`) déclarent `metallicFactor` à 0 : seuls les métaux PBR et les matériaux sans `metallicFactor` (par défaut 1 en glTF, comme le sol sans matériau de plusieurs tests) sont concernés.
- **Contrôle** : nouveau `tests/reflets_metal.py` (clarté mesurée sur capture d'écran, matériaux, valeur par défaut selon six noms de moteur de rendu, curseur et sa mémorisation, remplacement de modèle, mode tuiles, anglais) ; sur `main` d'origine il échoue dès le premier contrôle. `tests/tuiles.py` : le contrôle de mémoire après déchargement complet tient compte de l'environnement partagé, ressource créée une fois (accesseur de test `metalEnvReady`). Un premier essai avec 60 % partout faisait échouer `v46` (images plus lentes sous SwiftShader, l'avatar avançait de 0,37 m au lieu de plus de 0,5 m) : c'est ce qui a mené au défaut selon le moteur. Passent : `reflets_metal`, `v46`, `tuiles`, `mer_hauteur`, `solid_materiaux`, `double_face`, `terrain`, `image_diag`, `i18n`, `smoke`, `samples`, `credit`, `icone`, `v36`, `v36_lang`, `v35`, `v34`, `v42`, `v45_lib`, `v47`, `v52`, `paquets`, `dist_a_jour`, `marque`, `version_page`, `modulaire`.
- **Non essayé** : Windows, Edge, une vraie carte graphique (le chemin à 60 % n'est mesuré qu'en image fixe, pas en images par seconde), les noms de moteur de rendu réels de Windows (seule leur forme est testée), la comparaison avec Blender ou un viewer OpenSim. Observation non élucidée : une sphère de test aux triangles d'aire nulle aux pôles provoque « Cannot read properties of null (reading 'dot') » dans le lancer de rayon, même avec le code de la 1.10.5 ; effet sur de vraies régions inconnu.
- **Reste à mettre à jour** (règle 16) : manuel (Réglages : ligne « Reflets métalliques », valeur par défaut selon le moteur) et procédures, en français et en anglais ; la démo (`index.html`, `glb-viewer.html`, `glb2html.py` changent).

### 12/11/2026 : carte : la clé des pseudos devient discrète, en bas de page et repliée (lot 1.10.6)

- **Demandé par Klaatou** : les informations sur la clé des pseudos doivent être plus discrètes : en fin de page ou sur demande, par un bouton discret.
- **Fait** (`src/gen_tpl.py`, `carte.html`) : la rangée « Clé des pseudos » (champ, « Afficher la clé », note, ligne d'état) n'est plus sous la surveillance des arrivées. Elle est dans un bloc `<details>` placé **sous la grille, avant le pied de page**, **replié par défaut** : seul le titre « Clé des pseudos » se voit, en petit et atténué ; un clic (ou Entrée sur le titre) ouvre le bloc. Il reste replié à chaque ouverture de la page, même avec une clé mémorisée ou lue dans l'adresse (la clé continue de servir sans qu'on l'ouvre). Rien d'autre ne change : mémorisation, priorité de `#pseudos=`, ligne d'état, clé refusée non renvoyée, carte de la région (touche M). Le bloc disparaît toujours sans serveur de présence. Texte `map.key.title` en français et en anglais.
- **Contrôle** : `tests/carte_pseudos.py`, section 7b adaptée (15 contrôles) : bloc replié par défaut, sous la grille et avant le pied de page, titre seul visible, champ non affiché tant que le bloc est fermé, replié de nouveau après rechargement, puis les contrôles de la 1.10.5 sur le bloc ouvert. Sur la structure de la 1.10.5 les deux nouveaux contrôles de structure échouent, avec le correctif tout passe. Passent aussi `i18n`, `credit`, `icone`, `samples`, `smoke`, `v36_lang`, `v47`, `v51_etoile`, `v52`, `dist_a_jour`, `marque`, `paquets`.
- **Non essayé** : Windows réel, Edge, Firefox, Safari (Chromium seulement) ; l'apparence du titre replié (mesurée seulement par sa présence et sa visibilité, pas à l'œil). `index.html` et `carte.html` changent : à recopier dans la démo.
- **Reste à mettre à jour** (règle 16) : manuel (la carte : le bloc replié « Clé des pseudos ») et procédures, en français et en anglais.

### 12/11/2026 : carte : champ « Clé des pseudos » mémorisé et ligne d'état de la clé (lot 1.10.5)

- **Demandé par Klaatou** : une ligne d'état de la clé des pseudos et un champ « clé des pseudos » mémorisé dans le navigateur, pour ne plus manipuler `#pseudos=`.
- **Fait** (`carte.html` : `src/gen_tpl.py` ; carte de la région, touche M : `src/template.html`) :
  - **champ** « Clé des pseudos » sous la surveillance des arrivées : masqué, avec la case « Afficher la clé » ; la valeur est mémorisée dans le navigateur (`glb2html_map_key`, en clair) quand on la modifie ; champ vide : clé oubliée ; la rangée disparaît sans serveur de présence, comme la surveillance ;
  - **priorité** : `#pseudos=` de l'adresse, sinon la clé mémorisée ; une clé lue dans l'adresse n'est pas mémorisée ; la carte de la région (touche M) reprend la clé mémorisée quand l'adresse n'en donne pas ;
  - **ligne d'état** : « clé mémorisée dans ce navigateur (14 caractères) ; acceptée par le serveur ». La page sait si la clé est acceptée parce que le serveur ajoute `names` à sa réponse seulement avec la bonne clé (`presence_server.py`, `map_key_ok`). Verdicts : en attente, acceptée, non acceptée (fausse, trop d'essais, ou serveur sans clé), acceptée par une partie des serveurs seulement. La clé n'est jamais affichée, seulement sa longueur ;
  - **changement de comportement** : une clé refusée par un serveur ne lui est plus renvoyée (jusqu'à ce qu'on la modifie ou qu'on recharge la page). Avant, la carte la renvoyait à chaque relevé (toutes les 10 s) ; avec une clé mémorisée devenue fausse, cela aurait écrit une ligne dans le journal du serveur à chaque relevé et usé les 5 essais par minute que le serveur accorde à chaque adresse. Le serveur n'est pas modifié.
- **Contrôle** : `tests/carte_pseudos.py`, nouvelle section 7b (14 contrôles) : rangée et champ, « Afficher la clé », clé saisie acceptée par une partie des serveurs, mémorisée, renvoyée à chaque relevé, reprise après rechargement, carte de la région, champ vidé, mauvaise clé renvoyée une seule fois malgré plusieurs relevés, `#pseudos=` prioritaire sans écraser la clé mémorisée, anglais. Sur `main` d'origine la section échoue (pas de champ), avec le correctif tout passe. Passent aussi `i18n`, `credit`, `icone`, `samples`, `smoke`, `v34`, `v35`, `v36`, `v36_lang`, `v46`, `v47`, `v51_etoile`, `v52`, `paquets`, `dist_a_jour`, `marque`, `version_page`, `titre`.
- **Non essayé** : Windows réel, Edge, Firefox, Safari (Chromium seulement). `presence_server.py` n'est pas modifié : rien à envoyer sur la VM. Pour la démo, `index.html` et `carte.html` changent.
- **Reste à mettre à jour** (règle 16) : manuel (la carte : champ de la clé et ligne d'état) et procédures (clé des pseudos), en français et en anglais.

### 12/11/2026 : Python 3.14 : `glb2html.py` s'ouvre de nouveau ; le lanceur affiche la fonction de l'outil (lot 1.10.4)

- **Constaté par Klaatou** : « par moment », le lanceur écrit « ERREUR : impossible de lire les options de glb2html.py (TypeError : BooleanOptionalAction.__init__() got … ». **Demandé** : que le lanceur affiche la fonction principale de l'outil choisi.
- **Cause** (reproduite avec Python 3.14.6) : `--sea` et `--anim` passaient `metavar` à `argparse.BooleanOptionalAction` (`src/gen_tpl.py`). Python 3.12 le déclare déprécié, la 3.14 le refuse : `TypeError: BooleanOptionalAction.__init__() got an unexpected keyword argument 'metavar'`. Le défaut n'était pas dans le lanceur : `python glb2html.py` s'arrêtait de la même façon sous 3.14. Que le lanceur de Klaatou tourne parfois sous 3.14 est une déduction tirée du message d'erreur ; la version de Python qu'il utilise n'a pas été relevée. L'aide ne change pas sans `metavar` (mesuré : même ligne d'usage `[--sea | --no-sea]`). Les six autres outils s'ouvraient déjà sous 3.14.
- **Fait** : retrait des deux `metavar` ; nouvelle ligne « Fonction : … » sous le choix de l'outil du lanceur (`fonction_principale` reprend la description de l'outil sans son début « nom, version, empreinte : » ; retour à la ligne selon la largeur de la fenêtre ; texte `py.gui.function` en français et en anglais).
- **Contrôle** : nouveau `tests/python_recent.py` : (1) lecture du code, aucun `BooleanOptionalAction` ne reçoit `metavar`, `type` ni `choices` ; (2) `--help` des six outils avec les avertissements « déprécié » traités comme des erreurs ; (3) `WEB3D_PYTHONS` : autres interpréteurs. Sur `main` d'origine 3 échecs (lecture du code, avertissement sous 3.12, `TypeError` sous 3.14), avec le correctif tous passent, y compris avec de vrais Python 3.10, 3.11, 3.13 et 3.14. `tests/gui.py` : 4 contrôles de la ligne « Fonction ». Sous Python 3.14 passent : page fabriquée par `glb2html.py`, `gui` (83), `diag_carte`, `oar2glb`, `glb2tiles`, `textes_outils`, `i18n`, `console`, `tools_lang`, `correctifs_v52`, `sortie_cp1252`, `aide_sans_pause`. Sous 3.12 passent `gui`, `smoke`, `v52`, `v45_lib`, `marque`, `dist_a_jour`, `samples`, `build_reference`.
- **Non essayé** : Windows réel ; le navigateur sous Python 3.14 (Playwright non installé pour cette version : `smoke` et `v52` n'ont tourné que sous 3.12) ; le serveur de présence sous 3.14 seulement par `console` et `diag_carte`.
- **Reste à mettre à jour** (règle 16) : manuel § 3.9 (la ligne « Fonction ») et la mention des versions de Python essayées (3.10 à 3.14), en français et en anglais.

### 12/11/2026 : lanceur : icône de la fenêtre, `glb-stats` dans la liste, plus de pause « Entrée » après `--help` (lot 1.10.3)

- **Demandé par Klaatou** : (1) donner l'icône du projet à la fenêtre du lanceur graphique ; (2) mettre `glb-stats.py` dans la liste des outils du lanceur ; (3) que `glb2tiles.py` et `oar2glb.py` n'attendent plus Entrée après `--help`, à condition que rien d'autre ne change.
- **Fait** :
  - **icône** : `appliquer_icone` (`web3d_gui.py`). Sous Windows `iconbitmap` pose `favicon.ico` (le fichier des raccourcis) ; ailleurs Tk ne lit pas l'ICO, Pillow le lit et `iconphoto` le pose (sans Pillow l'icône par défaut reste). Jamais d'erreur : une icône absente n'arrête pas le lanceur ;
  - **`glb-stats`** : une ligne dans `OUTILS`, deux exemples (`py.gui.ex.glb_stats.1` et `.2`, en français et en anglais), le texte de `py.gui.desc` ; `--shortcuts` crée donc un raccourci de plus (huit en tout : la fenêtre et sept outils) ;
  - **pause** : `glb2tiles.py` et `oar2glb.py` ne demandent plus Entrée quand la ligne contient `--help` ou `-h`. Le reste est inchangé : un passage normal attend toujours Entrée dans une console, `--nopause`, `--version` et `--terrain-only` comme avant ; `extraire_batiments.py` et `iar2oar.py` n'avaient pas de pause.
- **Contrôle** : nouveau `tests/aide_sans_pause.py` (8 contrôles, faux terminal `pty`) : sur `main` d'origine 4 échecs (`--help` et `-h` des deux outils attendent Entrée), avec le correctif tous passent ; sens opposé : sans `--help` l'outil attend toujours Entrée. `tests/gui.py` : 4 contrôles d'icône (trouvée, appliquée, absente, fenêtre sans icône possible) et `glb-stats` (options lues, une par une, exemples) ; passé sous `xvfb-run` avec Pillow. Passent aussi `textes_outils`, `i18n`, `tools_lang`, `oar2glb`, `glb2tiles`, `correctifs_v52`, `console`, `dist_a_jour`, `marque`, `samples`, `build_reference`.
- **Non essayé** : Windows réel (`iconbitmap`, icône dans la barre des tâches, nouveaux raccourcis), macOS. La pause sous Windows (`pty` n'existe pas) : le test le dit et l'ignore.
- **Reste à mettre à jour** (règle 16) : manuel § 3.9 et `PROCEDURES_SIMPLES` § 5 (« six outils » ; les images « sept raccourcis » deviennent huit), en français et en anglais.

### 12/11/2026 : outils : un caractère hors de la page de code n'arrête plus l'outil quand sa sortie est redirigée (lot 1.10.2)

- **Point connu** (notes de la 1.10.0) : `glb2html.py` s'arrêtait sur `→` quand sa sortie va dans un tube ou un fichier Windows en cp1252 (`> journal.txt`).
- **Cause** : `sys.stdout` est encodé avec la page de code de la console ou du fichier, en mode strict ; `print` d'un caractère qu'elle ne connaît pas lève `UnicodeEncodeError`. `sys.stderr` n'est pas concerné (Python l'écrit en `backslashreplace`). Même défaut dans `oar2glb.py` (le `Tee` écrit sur `sys.__stdout__`), `diag_carte.py` et le serveur de présence (un pseudo ou un chemin hors cp1252 dans une ligne du journal).
- **Fait** : `errors="replace"` sur les flux de sortie, comme `extraire_batiments.py` et `iar2oar.py` le faisaient déjà : dans le bloc `__main__` de `glb2html.py` (`src/gen_tpl.py`) et de `diag_carte.py`, sur `sys.__stdout__` et `sys.__stderr__` avant le `Tee` de `oar2glb.py`, et sur `sys.stdout` de `presence_server.py`. Le caractère impossible à écrire devient `?` ; avec un flux UTF-8 rien ne change. `glb2tiles.py` et `glb-stats.py` écrivent déjà en UTF-8 : inchangés. Le lanceur graphique n'est pas concerné.
- **Contrôle** : nouveau `tests/sortie_cp1252.py` (12 contrôles : les quatre outils, sortie en cp1252 puis en UTF-8). Sur `main` d'origine 8 contrôles échouent (les quatre outils plantent sur `UnicodeEncodeError`), avec le correctif tous passent ; en UTF-8 la flèche est conservée dans les deux cas.
- **Non essayé** : Windows réel (le cp1252 est simulé par `PYTHONIOENCODING=cp1252` sous Linux). Serveur de présence de la VM : seule la sortie de la console change, l'envoi du fichier est facultatif.

### 12/11/2026 : documents : Firefox essayé par Klaatou avec les régions et les cartes (lot 1.10.1)

- **Constat de Klaatou** : Firefox a été essayé avec les régions et les cartes ; les documents disaient encore « non essayé » ou ne rapportaient que le résultat d'un tiers.
- **Fait** : `VUE_ENSEMBLE.md` et `OVERVIEW.md` : nouvelle ligne « Essayé par Klaatou dans Firefox » (affichage des régions et des cartes, 12/11/2026, sur son PC, version non notée) et la ligne « Non essayé » dit maintenant Firefox sous Linux au lieu de Windows et Linux (le PC de Klaatou tourne sous Windows : déduit du reste du projet, à corriger si c'est faux) ; `MANUEL.md` et `MANUAL.md` : la phrase sur Firefox à propos de la bibliothèque modulaire cite son résultat avant celui du tiers. Les lignes sur l'animation des GIF (déjà « essayée sous Firefox ») et sur l'icône « Réalisé avec Web_3d » (non essayée sous Firefox) ne changent pas.
- **Contrôle** : `verif_trad.py` sur les trois couples (manuel, vue d'ensemble, historique) : même résultat qu'avant ; `dist_a_jour.py` et `readme_liens.py` passent.
- **Non essayé** : rien de nouveau (documents seulement) ; la version de Firefox et le système de cet essai ne sont pas notés.

## 1.10.0 (12/11/2026)

### 12/11/2026 : publication 1.10.0 : matériaux PBR, Linux avec Mono, hauteur de la mer

- **Publication** : la 1.10.0 (12/11/2026), décidée par Klaatou, réunit les lots 1.9.1 à 1.9.23 (décrits plus bas, sous cette même rubrique). Le numéro mineur monte : des fonctions ont été ajoutées depuis la 1.9.0.

- **Nouveautés depuis la 1.9.0** :
  
  - **(1)** matériaux PBR d'OpenSim 0.9.3 : `oar2glb.py` les lit dans l'OAR et les applique au GLB (manuel § 3.10 ; `--no-pbr`, `--pbr-size N` ; Pillow nécessaire pour les textures).
  - **(2)** conversion sous Linux : `oar2glb.py` lance convoar avec Mono (manuel § 3.11).
  - **(3)** curseur « Hauteur de la mer » dans les Réglages de la page (manuel § 9.19).
  - **(4)** le lanceur graphique ouvre de nouveau `oar2glb` depuis ses raccourcis (il ne s'ouvrait pas sans console) ; exemple PBR dans sa liste.
  - **(5)** `tests/tout.py` : toute la suite de tests en une commande (`DEVELOPPEMENT.md`) ; `CHANGELOG.fr.md` créé et `CHANGELOG.md` devient la version anglaise ; image PBR et crédit dans le README ; documents à jour.

- **Numéros par fichier fabriqué** : `index.html`, `glb2html.py`, `glb-viewer.html`, `carte.html` 1.9.15 ; `oar2glb.py` 1.9.21 ; `web3d_gui.py` 1.9.17 ; inchangés : `glb2tiles.py` 1.4.10, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4, `diag_carte.py` 1.7.7, `presence_server.py` 1.6.19 (pas de `scp` vers la VM).

- **Essayé par Klaatou sous Windows** : la conversion d'un vrai OAR de sandbox de 1,45 Go avec PBR (`--pbr-size 256`), le résultat dans Blender et dans le viewer, le curseur de la mer, le lanceur, toute la suite de tests (93 tests sur 95 ; `v51_vides` et `v52_http` échouent avec websockets 16.0, qui ajoute seulement du bruit au journal du serveur de présence). **Essayé** : Linux avec Mono, sur Debian 13 (Klaatou) et Ubuntu 24 (bac à sable), petites régions. **Non essayé** : Edge, macOS, une grande région sous Linux, le curseur de la mer en mode tuiles.

- **Points connus** (à corriger plus tard, probablement en 1.10.1) : `glb2html.py` s'arrête sur `→` quand sa sortie va dans un tube ou un fichier Windows en cp1252 ; sans `--pbr-size`, une région qui a beaucoup de matériaux PBR donne un GLB lourd ; sous Mono, convoar n'a pas écrit son `.buf` sur un extrait de 20 objets.

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.10.0), anglais puis français :
  
  > **Web_3d 1.10.0: PBR materials, Linux, sea height**
  > 
  > ### What's new
  > 
  > **1. OpenSim 0.9.3 PBR materials**
  > 
  > - OARs that contain PBR materials are converted with their real materials: colour, metallic and roughness, relief (normal), occlusion, emissive, and each object's own settings.
  > - It is automatic. `--no-pbr` to skip it; `--pbr-size 256` for smaller textures (lighter GLB).
  > - Pillow is needed for the textures: `pip install pillow`.
  > - Tried on the BloodMoon Pack grid's sandbox (1.45 GB). Thanks to its owner, Vlad.
  > 
  > **2. Conversion on Linux**
  > 
  > - `oar2glb.py` runs convoar with Mono. The packages to install are in the manual, § 3.11.
  > - Tried on Debian 13 and Ubuntu 24. **Your feedback is welcome** (other distributions, large regions) to validate it completely.
  > 
  > **3. Web page: sea height**
  > 
  > - New "Sea height" slider in Settings.
  > - It fixes the case where the sea hid the lower part of buildings on some large regions.
  > - Existing pages do not change.
  > 
  > **4. Graphical launcher**
  > 
  > - `oar2glb` opens again from the launcher and its shortcuts (it did not open without a console).
  > - New PBR example in the list.
  > 
  > **5. Documentation**
  > 
  > - Manual: § 3.10 (PBR), § 3.11 (Linux), § 9.19 (sea).
  > - README with a PBR picture.
  > - Changelog in French (`CHANGELOG.fr.md`) and in English (`CHANGELOG.md`).
  > 
  > ### Updating
  > 
  > - If you already have one of the packages, copy only `index.html` and `carte.html` into your folder.
  > - Do not unzip the new zip over it: that would overwrite your configuration, zones and images.
  > 
  > ---
  > 
  > **Web_3d 1.10.0 : matériaux PBR, Linux, hauteur de la mer**
  > 
  > ### Nouveautés
  > 
  > **1. Matériaux PBR d'OpenSim 0.9.3**
  > 
  > - Les OAR qui contiennent des matériaux PBR sont convertis avec leurs vrais matériaux : couleur, métal et rugosité, relief (normale), occlusion, émissif, et les réglages propres à chaque objet.
  > - C'est automatique. `--no-pbr` pour s'en passer ; `--pbr-size 256` pour des textures plus petites (GLB plus léger).
  > - Pillow est nécessaire pour les textures : `pip install pillow`.
  > - Essayé sur la sandbox de la grille BloodMoon Pack (1,45 Go). Merci à son propriétaire, Vlad.
  > 
  > **2. Conversion sous Linux**
  > 
  > - `oar2glb.py` lance convoar avec Mono. Les paquets à installer sont dans le manuel, § 3.11.
  > - Essayé sur Debian 13 et Ubuntu 24. **Vos retours sont les bienvenus** (autres distributions, grandes régions) pour le valider complètement.
  > 
  > **3. Page web : hauteur de la mer**
  > 
  > - Nouveau curseur « Hauteur de la mer » dans Réglages.
  > - Il règle le cas où la mer cachait le bas des bâtiments sur certaines grandes régions.
  > - Les pages existantes ne changent pas.
  > 
  > **4. Lanceur graphique**
  > 
  > - `oar2glb` s'ouvre de nouveau depuis le lanceur et ses raccourcis (il ne s'ouvrait pas sans console).
  > - Nouvel exemple PBR dans la liste.
  > 
  > **5. Documentation**
  > 
  > - Manuel : § 3.10 (PBR), § 3.11 (Linux), § 9.19 (mer).
  > - README avec une image PBR.
  > - Journal des modifications en français (`CHANGELOG.fr.md`) et en anglais (`CHANGELOG.md`).
  > 
  > ### Mise à jour
  > 
  > - Si vous avez déjà un des paquets, copiez seulement `index.html` et `carte.html` dans votre dossier.
  > - Ne dézippez pas le nouveau zip par-dessus : cela écraserait votre configuration, vos zones et vos images.

### 11/11/2026 : tests : environnement UTF-8 rétabli dans `tout.py` (correction du lot 1.9.20) ; les serveurs de présence des tests ne se bloquent plus sur un tube plein (lot 1.9.23)

- **Constat de Klaatou** : deuxième passage complet sous Windows (24 min 31 s) : 79 OK et 16 à regarder, contre 83 OK et 12 au premier.
- **Correction du lot 1.9.20 (mon erreur)** : j'avais retiré `PYTHONIOENCODING=utf-8` et `PYTHONUTF8=1` de `tout.py` sur une hypothèse non vérifiée, que les échecs du premier passage en venaient. Ils n'en venaient pas : c'étaient le convoar `.py`, la pause, `marque`, `v48` et le réencodage (lots 1.9.21 et 1.9.22). Sans les deux variables, neuf tests qui passaient au premier passage ont échoué : `glb2tiles`, `image_medias`, `image_noms_gen`, `lien_image`, `oublier`, `portail_interne`, `v31`, `v32` et `v35`. Leurs journaux montrent la cause : un programme fils écrit sa sortie dans un encodage et le test la lit dans un autre (lettres accentuées transformées en charabia), et `glb2html.py` s'arrête sur `'charmap' codec can't encode character '\u2192'` quand sa sortie va dans un tube. Ces tests ne suivent pas la règle de `DEVELOPPEMENT.md` (un test qui lit la sortie d'un programme fils doit le lancer avec `PYTHONIOENCODING=utf-8`). `tout.py` fixe de nouveau les deux variables et lance chaque test avec `python -u` (plus d'enveloppe) ; `DEVELOPPEMENT.md` l'explique et donne la ligne pour un test seul sous Windows : `$env:PYTHONUTF8="1"; python .\tests\NOM.py`.
- **Problème d'outil vu en passant, non corrigé ici** : `glb2html.py` s'arrête sur `→` quand sa sortie va dans un tube ou un fichier Windows en cp1252 (`python glb2html.py ... > journal.txt`) ; le lanceur graphique n'est pas concerné. À décider plus tard : faire écrire les outils avec `errors="replace"`, comme le fait déjà `extraire_batiments.py`.
- **Tests de présence** (`v33`, `v34`, `v36`, `v37`, `v37_chat` : « timed out during opening handshake », ou une page qui n'est jamais « en ligne » ; pareil aux deux passages) : ils lancent `presence_server.py` avec `stdout=PIPE` et ne lisent jamais le tube. Un tube Windows garde 4 Ko ; le serveur écrit environ 490 octets au démarrage et environ 240 octets par visite (mesuré ici), donc au bout d'une quinzaine de visites il se bloque sur son prochain `print` et ne répond plus ; un tube Linux garde 64 Ko. **Cause non prouvée sous Windows** : elle colle au code, aux chiffres et aux symptômes (les tests passent ici, y compris avec websockets 16.0), et le nouveau passage tranche.
- **Fait** : nouvelle aide `tests/vider_tube.py` (`vider(proc)` : un fil lit le tube en continu ; `proc.stdout.read()` et `proc.communicate()` rendent ce qui a été lu, donc les tests qui relisent la sortie du serveur à la fin marchent toujours), utilisée par `h37.py` (donc `v37` et `v37_chat`), `v33.py`, `v34.py` et `v36.py` ; `tout.py` la saute comme `h37` et `glbfab`. Décrite dans `DEVELOPPEMENT.md` et `DEVELOPMENT.md`.
- **Contrôle** : l'aide sur un programme qui écrit 300 Ko : sans elle le programme se bloque sur le tube plein (même sous Linux), avec elle il se termine et `communicate()` rend les 300 Ko, et `read()` après un `kill` rend le début. `v36`, `v34`, `v37_chat`, `v37` et `v33` (158 contrôles, 12 minutes ici) passent ici avec l'aide ; `oar2glb`, `pbr_oar`, `i18n` passent avec le nouveau `tout.py`.
- **Non essayé** : Windows, qui tranche : le nouveau passage des 14 tests en échec là-bas. Restent ouverts, si cela règle ce qui précède : `v51_vides` et `v52_http` (websockets 16.0).

### 11/11/2026 : tests : `oar2glb` peut passer sous Windows (réencodage dans un interpréteur fils) ; `tout.py` montre la dernière trace d'erreur (lot 1.9.22)

- **Constat de Klaatou** : nouveau passage des cinq tests en échec sous Windows : `marque`, `terrain`, `textes_outils` et `v48` passent (`v48` avec un `[IGNORE]`) ; `oar2glb` échoue encore au bout de 52 s, son résumé s'arrêtant sur « 2 textures à réencoder sur 8 cœurs ».
- **Diagnostic** (reproduit sous Linux en forçant le mode de démarrage `spawn`, celui de Windows et de macOS) : `tests/oar2glb.py` appelle `T.reencode_oar(...)` dans son propre processus, et `reencode_oar` lance 8 processus. Avec `spawn`, chaque processus fils ré-importe le module principal, ici le fichier du test, qui n'a pas de garde `if __name__ == "__main__"` : tout le test se relance dans chaque fils, ce qui échoue avec `RuntimeError ... bootstrapping phase` puis `BrokenProcessPool`. `oar2glb.py --reencode` n'est pas concerné (l'outil a sa garde). `tout.py` cachait la trace : la sortie d'un processus fils est tamponnée quand elle va dans un tube, donc la trace (erreur standard) arrivait avant la fin de la sortie standard dans le journal, et le résumé n'en montrait que les dernières lignes.
- **Fait** : `tests/oar2glb.py` lance `reencode_oar` dans un interpréteur démarré avec `-c` (son module principal n'a pas de fichier à ré-importer), vérifie son code de retour et vérifie toujours les fichiers réencodés. `tests/tout.py` lance chaque test avec `python -u` (sans tampon pour ce seul processus, sans variable d'environnement) pour que le journal soit dans l'ordre, et son résumé montre maintenant les lignes `[ECHEC]` puis le dernier bloc `Traceback` (24 lignes au plus).
- **Contrôle** : `tests/oar2glb.py` passe sous Linux, y compris quand le processus principal est forcé en `spawn` (avant : `RuntimeError` et `BrokenProcessPool`) ; `reencode_oar` lancé depuis `-c` avec `spawn` forcé écrit son OAR ; `tout.py` essayé sur de faux tests (une sortie suivie d'une exception, un test qui utilise un groupe de processus `spawn` avec sa garde) et sur trois vrais tests. Aucun autre test n'utilise de groupe de processus.
- **Non essayé** : Windows, qui tranche : le nouveau passage d'`oar2glb` là-bas.

### 11/11/2026 : Windows : `oar2glb.py` accepte un convoar `.py` et ne trace plus d'erreur à sa pause ; tests `marque`, `v48`, `mono_linux` (lot 1.9.21)

- **Constat de Klaatou** : premier passage complet de la suite sous Windows avec `tests/tout.py` (21 min 49 s, 95 tests) : 83 OK, 12 à regarder. Causes trouvées, une par une :
  - `oar2glb` et `terrain` : les tests donnent à oar2glb un faux convoar écrit en Python. Sous Windows, `run_convoar` fabriquait toujours le lanceur `convoar_inv.exe`, qui demande un vrai `.exe` (`pe_platform` lisait un `.py` de 271 octets comme un fichier PE). Le code était le même en 1.9.10 (`exe = ensure_launcher(convoar) if os.name == "nt"`) : ces deux tests ne pouvaient pas passer sous Windows.
  - `textes_outils` : `oar2glb.py --help` finissait par la pause « Entrée ». Sous Windows, `isatty()` est vrai pour NUL (l'entrée vide d'un test), donc `input()` levait `EOFError` et affichait une trace ; `glb2tiles.py` l'attrapait déjà.
  - `marque` : le test lisait chaque ligne après « marques » de la sortie de `build.py` comme « nom empreinte » ; la ligne « [OK] docs/REFERENCE_OPTIONS.md : refait » le cassait. Il échouait aussi dans le bac à sable (cité dans `DEVELOPPEMENT.md`).
  - `v48` : le test arrête le serveur de présence avec `SIGINT`, qu'un processus fils ne reçoit pas sous Windows.
  - `v51_vides` et `v52_http` : reproduits ici avec websockets 16.0 (la version du passage sous Windows) ; ils passent avec la 17.4. Avec la 16.0, le serveur de présence ne filtre pas les lignes de journal « connexion vide » et « requête http ». Non corrigé dans ce lot, et sans rapport avec les lots depuis la 1.9.0.
  - `v33`, `v34`, `v36`, `v37`, `v37_chat` : délais dépassés à la poignée de main websocket, ou la page n'atteint jamais « en ligne ». Non reproduits ici (ils passent ici, y compris avec websockets 16.0) : à étudier avec les journaux de Windows.
- **Fait** : `commande_convoar(convoar, windows=None)` (`tools/oar2glb.py`) : sous Windows un `.exe` passe par le lanceur comme avant, un script `.py` est lancé avec `sys.executable`, tout autre programme tel quel (le paramètre permet aux tests d'essayer cette branche partout). La pause d'`oar2glb.py` attrape `EOFError`, comme `glb2tiles.py`. Tests : `marque` ne lit que les lignes « nom  empreinte » ; `v48` saute la partie arrêt propre sous Windows avec une ligne `[IGNORE]` ; `mono_linux` reçoit deux contrôles de la branche Windows.
- **Contrôle** : sous Linux (bac à sable) : `mono_linux`, `oar2glb`, `terrain`, `textes_outils`, `marque` (il échouait ici avant), `v48`, `gui`, `i18n`, `pbr_oar` et `dist_a_jour` passent.
- **Non essayé** : Windows, qui tranche : le nouveau passage de `oar2glb`, `terrain`, `textes_outils`, `marque` et `v48` là-bas. La branche `.exe` sous Windows ne change pas.
- **Reste ouvert** : les tests de présence ci-dessus ; websockets 16.0.

### 11/11/2026 : `tests/tout.py` : chaque test est lancé dans le même environnement que `python .\tests\NOM.py` (lot 1.9.20)

- **Constat de Klaatou** : au premier passage complet sous Windows, quatre tests ont échoué en quelques secondes : `marque`, `oar2glb`, `terrain` et `textes_outils` (les trois derniers passent ici dans le bac à sable ; `marque` y échoue déjà, comme dans le cloud, ce que dit `DEVELOPPEMENT.md`).
- **Cause soupçonnée (à confirmer par le nouveau passage)** : `tout.py` imposait `PYTHONIOENCODING=utf-8` et `PYTHONUTF8=1` dans l'environnement de chaque test. Ces variables sont héritées par les programmes que les tests lancent eux-mêmes (`subprocess.run(..., text=True)`), que les tests lisent avec l'encodage par défaut de Windows : leur texte pouvait être décodé autrement que dans un passage normal de `python .\tests\NOM.py`. Imposer ces variables était de toute façon une erreur de conception : le passage doit ressembler à celui que décrit `DEVELOPPEMENT.md`.
- **Fait** : `tests/tout.py` ne fixe plus aucune variable. Chaque test passe par une petite enveloppe (`python -c ... runpy.run_path`) qui met seulement la sortie de ce processus en UTF-8, pour que le journal soit lisible ; `sys.argv`, `__file__`, `__main__` et l'import des modules voisins (`h37`, `glbfab`) sont ceux d'un lancement direct.
- **Contrôle** : essayé sur 4 faux tests (réussite, échec, trop lent, un test qui importe un module voisin ; aucune variable d'environnement vue par le test, accents conservés dans le journal) et sur 8 vrais tests (`i18n`, `mer_hauteur`, `oar2glb`, `pbr_oar`, `terrain`, `textes_outils`, `gui`, `v52` : tous OK ici) ; syntaxe vérifiée pour Python 3.8.
- **Non essayé** : Windows (c'est l'objet de la correction) : le nouveau passage des quatre tests en échec décidera si c'était la cause.

### 11/11/2026 : README et manuel : crédit « Merci à son propriétaire, Vlad » ; `tests/tout.py` (lot 1.9.19)

- **Demande de Klaatou** : le propriétaire de la sandbox a accepté d'être nommé (son pseudo, Vlad). Le crédit dit maintenant « sandbox » (même en français) et « Merci à son propriétaire, Vlad » au lieu de « avec l'accord de son propriétaire » : README (légende et Crédits), manuel § 3.10, § 3.11 et § 9.19. Règle 25 : exception explicite, comme NightshadeCeres ; `REGLES.md` est mis à jour par Klaatou (règle 25 : « plus Vlad (accord du jj/mm/aaaa) »).
- **Fait** : nouveau `tests/tout.py`, qui lance chaque test de `tests\` l'un après l'autre et signale les échecs : `ECHEC` (code de retour non nul, ou une ligne `[ECHEC]` avec le code 0), `DELAI` (délai dépassé), `SUSPECT` (trace d'erreur affichée par un test qui se dit réussi) ; les parties `[IGNORE]` sont comptées. Sorties complètes dans `tests_logs\NOM.log`, résumé dans `tests_logs\resume.txt` (le dossier se cache de git). Options `--liste`, `--seulement`, `--sauf`, `--reprendre`, `--arreter`, `--delai`. Décrit dans `DEVELOPPEMENT.md` et `DEVELOPMENT.md`. Les deux scripts autonomes (hors du dépôt) affichent maintenant toute leur description avec `--help`.
- **Contrôle** : `tout.py` essayé sur 7 faux tests (réussite, échec, échec masqué par un code 0, trop lent, plantage, partie ignorée, trace suspecte : tous détectés, code de retour 1) et sur 5 vrais tests (tous OK) ; `readme_liens.py`, `dist_a_jour.py` passent ; `verif_trad.py` donne le même résultat qu'avant sur le manuel.
- **Non essayé** : Windows ; la durée complète de la suite.

### 11/11/2026 : README : image PBR et crédit de la grille du bac à sable ; deux fichiers égarés hors du dépôt (lot 1.9.18)

- **Demande de Klaatou** : utiliser l'image PBR, avec l'accord du propriétaire du bac à sable, en créditant sa grille par un lien et en disant que les données de test viennent de ce bac à sable.
- **Fait** : `docs/images/pbr.jpg` (1600 x 900, 215 Ko, recadrée d'une capture de la page ; elle avait été commitée à la racine du dépôt par le `git add -A` du lot 1.9.17 et se déplace avec `git mv`) ; image et légende dans les deux README après le paragraphe sur `oar2glb.py` ; crédit dans la rubrique « Crédits » des deux README et mention au § 3.10 du manuel (« Essayé »). Le lien `https://bloodmoonpack.com/grid/` est un lien public volontaire vers un tiers, comme ceux d'Outworldz et de NightshadeCeres déjà dans le README ; aucun nom de personne n'est écrit (règle 25).
- **Aussi** : `inspecter_objets.py` avait été commité à la racine du dépôt par le même `git add -A` ; il sort de git (`git rm --cached`, la copie locale reste) et `inspecter_objets.py` et `analyser_oar_pbr.py` entrent dans `.gitignore`. Ils restent des scripts autonomes (messages en français seulement, hors règles i18n), hors du dépôt tant qu'ils ne sont pas devenus de vrais outils : décision en attente.
- **Contrôle** : `tests/readme_liens.py`, `tests/apropos_liens.py`, `tests/dist_a_jour.py` passent ; `verif_trad.py` donne le même résultat qu'avant sur le README et le manuel.
- **Non essayé** : l'aspect de l'image sur GitHub.

### 11/11/2026 : `oar2glb.py` et `web3d_gui.py` : le lanceur ne pouvait pas ouvrir oar2glb sans console ; exemple PBR (lot 1.9.17)

- **Constat de Klaatou** : le lanceur graphique n'ouvre pas la partie oar2glb, ni par la liste des outils ni par son raccourci du bureau.
- **Diagnostic** : les raccourcis lancent `pythonw.exe`, qui n'a pas de console : `sys.__stdout__` et `sys.__stderr__` valent `None`. Au démarrage, `oar2glb.py` double la vraie console dans son journal (`Tee(sys.__stdout__, lf)`), donc sa première ligne affichée levait `AttributeError: 'NoneType' object has no attribute 'write'`, avant `parse_args` ; `lire_parser` (`web3d_gui.py`) n'attrapait que `SystemExit`, donc l'erreur laissait la fenêtre muette. Reproduit en mettant les deux flux à `None` : seul `oar2glb.py` échoue parmi les six outils, et déjà en 1.9.10 (les lots PBR n'y sont pour rien).
- **Fait** : `Tee` (`tools/oar2glb.py`) ignore un flux absent. `lire_parser` (`tools/web3d_gui.py`) attrape maintenant toute erreur de l'outil avant son `parse_args`, ne rend pas de parser et garde la raison dans `lire_parser.erreur` ; la ligne d'état l'affiche après le message « impossible de lire les options » existant. Nouvel exemple pour oar2glb dans le lanceur : `Atoll.oar --pbr-size 256` (`py.gui.ex.oar2glb.5`, français et anglais).
- **Contrôle** : `tests/gui.py` (lancé avec `xvfb-run` et Tk dans le bac à sable, partie fenêtre comprise) : trois nouveaux contrôles (les six outils lus sans console, un outil qui plante avant son `parse_args`, la raison effacée après une bonne lecture) passent, et le premier échoue sur l'ancien `dist\` ; `tests/i18n.py`, `oar2glb.py`, `pbr_oar.py`, `mono_linux.py`, `dist_a_jour.py` passent.
- **Non essayé** : Windows et un vrai `pythonw.exe` (l'absence de console est simulée) ; lancer une conversion depuis le lanceur.

### 11/11/2026 : documents : PBR, Linux avec Mono, hauteur de la mer (lot 1.9.16)

- **Demande de Klaatou** : mettre les documents à jour après les lots 1.9.11 à 1.9.15 (liste « en retard » de l'entrée 1.9.12).
- **Fait** : manuel (`MANUEL.md`, `MANUAL.md`) : note de bas de page et paragraphe PBR du § 3, deux lignes dans le tableau des commandes et deux dans celui des options (§ 3.1 et § 3.2), nouveaux § 3.10 (PBR) et § 3.11 (Linux avec Mono), paragraphe « Hauteur de la mer » du § 9.19 ; guide (ligne Linux) ; `README.md` et `README.fr.md` (PBR, Linux, ligne de `oar2glb.py`) ; procédures simples (paragraphe Linux et PBR) ; index (trois lignes) ; historique (lots 1.9.11 à 1.9.16). Français et anglais modifiés ensemble.
- **Contrôle** : `tests/readme_liens.py`, `tests/apropos_liens.py`, `tests/dist_a_jour.py` : passent (aucun code modifié).
- **Pas fait** : l'image PBR du README (en attente de l'accord du propriétaire du bac à sable ; le fichier recadré `pbr.jpg` est prêt) ; `REPRISE.md` (livré à la prochaine reprise, règle 23) ; les deux scripts autonomes `analyser_oar_pbr.py` et `inspecter_objets.py` restent hors du dépôt pour l'instant.

### 11/11/2026 : viewer et page : curseur de hauteur de la mer dans Réglages (lot 1.9.15)

- **Constat de Klaatou** : sur une région entière du bac à sable, la page coupait le bas de tous les murs et tableaux de billes (le visiteur, en montant, traversait le plan de la mer) ; décocher « Afficher la mer » montrait tout.
- **Diagnostic** : `setModel` (`src/core.js`) recentre le modèle pour que la moyenne des origines de meshes soit à y = 15, et `seaY` est dans ce repère décalé. Sur ce GLB la moyenne est de 38,8 m (beaucoup d'origines de meshes sont bien au-dessus du sol), donc le modèle est descendu d'environ 24 m : terrain vers -2,8 m, mer au `seaY` de la page, 10 m, soit environ 13 m au-dessus du sol. La page « région simple » avait `seaY: 10`, réglé pour une petite région.
- **Fait** : `src/core.js` : `cfg.seaM` (hauteur de la mer en mètres dans le repère propre de la région, celui de l'eau d'OpenSim : 20 m par défaut) et `seaShift()` (décalage vertical appliqué au modèle chargé ; 0 en mode tuiles, qui ne recentre pas) ; `seaYNow()` sert partout où la mer est placée (création, `setCfg`, `setModel`, tuiles). `src/template.html` : Réglages reçoit un curseur « Hauteur de la mer » (de -50 à 250 m, pas de 0,5) avec les autres lignes de la mer, appliqué en direct, retenu sur l'appareil comme les autres choix (`seaM`, même clé), grisé quand la mer est masquée, remis par « Valeurs d'origine ». Nouveaux textes `page.opt.seaY` et `page.opt.seaY.m` (français, anglais). `cfg.seaY` et `--sea-y` gardent leur sens (repère décalé) : les pages existantes ne changent pas.
- **Contrôle** : nouveau `tests/mer_hauteur.py` (valeur de départ, le curseur déplace la mer, choix retenu après rechargement, valeurs d'origine, grisé, anglais, page `--no-sea`, aucune erreur de page) : passe, et échoue sur l'ancien `dist\` (pas de `seaShift`) ; `tests/v52.py`, `v42.py`, `v37.py`, `i18n.py` et `dist_a_jour.py` passent.
- **Non essayé** : le mode tuiles avec le curseur (décalage 0 d'après la lecture du code, pas lancé) ; une vraie carte graphique, Edge, Windows.
- **En retard** : manuel (Réglages, hauteur de la mer, le recentrage), procédures simples, `HISTORIQUE.md`, `HISTORY.md`, et la liste de l'entrée 1.9.12.

### 11/11/2026 : `oar2glb.py` : PBR : le matériau par défaut d'OpenSim (lot 1.9.14)

- **Constat de Klaatou** : sur la région entière du bac à sable, beaucoup de billes restent beiges (texture par défaut de convoar).
- **Diagnostic** : `inspecter_objets.py` (autonome, hors du dépôt) montre que la plupart des objets beiges n'ont pas de PBR du tout (3 241 parties « Primitive » sans `0x80` ni `<MatOvrd>` : prototypes, sculpts, prims flexibles), mais que « Many PBRs » (97 parties, toutes avec `0x80` et `<MatOvrd>`) restaient beiges dans `region.glb` (15 nœuds). Le matériau PBR par défaut d'OpenSim, `968cbad0-4dad-d64e-71b5-72bf13ad051a` (`OpenSim.Framework.Constants.DefaultMaterial`), n'est jamais écrit dans un OAR ; les prims qui le citent n'ont que leurs surcharges. `pbr_appliquer` n'en trouvait aucun, donc ces faces gardaient le matériau de convoar et perdaient leurs surcharges (`tex`, `bc`, `mf`, `rf`...). C'est très probablement le matériau signalé absent dans l'essai complet (plusieurs tableaux le citent dans le rapport d'analyse).
- **Fait** (`tools/oar2glb.py`) : `PBR_DEFAUT` et `PBR_VIERGE` : le matériau par défaut est un matériau glTF vierge (blanc, métal 1, rugosité 1 : les défauts du glTF, qui sont aussi ceux du viewer Second Life, `LLGLTFMaterial`, `llgltfmaterial.cpp` ligne 67) et les surcharges s'y appliquent. Un UUID de matériau nul (pas de PBR sur cette face) n'est plus compté comme matériau absent.
- **Source vérifiée** (viewer Second Life, `llgltfmaterial.cpp`) : dans une surcharge `tex`, un UUID nul veut dire « pas de surcharge » et `ffffffff-ffff-ffff-ffff-ffffffffffff` « retire la texture », comme le faisait déjà `pbr_slots` ; cela règle le doute de la 1.9.12 dans le code, pas dans un viewer.
- **Contrôle** : `tests/pbr_oar.py` (matériau par défaut avec surcharges, sans surcharges, UUID nul laissé comme convoar l'a fait) : passe.
- **Non essayé** : une vraie conversion avec ces objets (mes extraits n'en contiennent pas ; l'extrait de 20 objets bute toujours sur le `.buf` non écrit par convoar sous Mono dans le bac à sable) ; Windows ; que les viewers OpenSim montrent le matériau par défaut en blanc, métal 1, rugosité 1 (pris des défauts du viewer Second Life).
- **Reste ouvert** : les sphères d'apparence coupée des rangées du haut (pas encore expliquées) ; les documents de la liste de l'entrée 1.9.12.

### 11/11/2026 : `oar2glb.py` : PBR : une sphère entière a une seule face (lot 1.9.13)

- **Constat de Klaatou** : dans la page, vu de derrière les tableaux de sphères, chaque sphère montre un disque d'une autre texture.
- **Diagnostic** : convoar (libomv) donne à une sphère entière deux primitives glTF (la sphère, 576 triangles, et une petite calotte, 48 triangles). La calotte recevait le matériau que l'OAR donne à la face 1, alors qu'OpenSim compte UNE seule face pour une sphère entière (`SceneObjectPart.GetNumberOfSides` : `SPHERE`, `ret = 1`, et des faces en plus seulement pour une coupe, un biais, une torsion ou un creux).
- **Fait** (`tools/oar2glb.py`) : la nouvelle `pbr_nb_faces` rend 1 pour une sphère entière (profil demi-cercle, chemin 32 ou 48, ni coupe, ni creux, ni biais, ni torsion, pas un sculpt) et `None` pour toute autre forme ; `pbr_appliquer` donne à une primitive au-delà des faces d'OpenSim le matériau de la face 0.
- **Contrôle** : `tests/pbr_oar.py` (sphère entière, creuse, coupée et tordue, cube/cylindre, et les deux primitives qui partagent le matériau de la face 0) : passe. Sur l'extrait de 3 objets de l'OAR du bac à sable (convoar sous Mono, dans le bac à sable) : de 98 à 75 matériaux, de 336 à 245 textures, GLB de 22,1 à 16,9 Mo ; rendu Chromium vu de derrière : les disques ont disparu.
- **Non essayé** : Windows ; les sphères creuses ou coupées (laissées comme avant : leurs faces en plus peuvent encore montrer des disques) ; d'autres formes pour lesquelles libomv fait plus de faces qu'OpenSim (à voir dans la page) ; l'aspect dans un vrai viewer OpenSim.
- **En retard** : les documents de la liste de l'entrée 1.9.12.

### 11/11/2026 : `oar2glb.py` : les matériaux PBR d'OpenSim 0.9.3 sont appliqués au GLB (lot 1.9.12)

- **Demande de Klaatou** : convoar ignore le PBR (il refait un matériau ordinaire depuis les anciennes textures : métal à 0). Une vraie région OpenSim 0.9.3 avec du PBR (un OAR de bac à sable de 1,45 Go) a d'abord été analysée avec le nouvel outil autonome `analyser_oar_pbr.py` (hors du dépôt).
- **Formats lus** (code d'OpenSim `master`, puis vérifiés sur cet OAR) : paramètre supplémentaire `0x80` de chaque prim (face, UUID du matériau) ; `assets/UUID_prmat.dat` (en-tête LLSD binaire autour d'un glTF 2.0 en texte) ; `<MatOvrd>` (surcharges par face en LLSD notation : `bc`, `mf`, `rf`, `ec`, `am`, `ac`, `ds`, `tex`, `ti`).
- **Fait** (`tools/oar2glb.py`) : `oar_scan` lit les données PBR des prims et les assets `*_prmat.dat` ; après `repair`, la nouvelle `pbr_appliquer` donne à la primitive glTF *j* le matériau de la face *j* (convoar écrit une primitive par face qui a de la géométrie, dans l'ordre des faces) : couleur de base, métal/rugosité, normale, occlusion (elle partage l'image métal/rugosité, comme dans OpenSim), émissive, facteurs, mode alpha, double face, et les surcharges (`KHR_texture_transform` pour `ti`). Un maillage partagé par des prims de matériaux différents est copié. Les textures (JPEG 2000 dans l'OAR) sont lues dans une seconde lecture de l'OAR, décodées avec Pillow, réduites à 512 px et stockées en JPEG (PNG si transparentes). Nouvelles options `--no-pbr` et `--pbr-size N` (0 = taille d'origine). Sans Pillow : matériaux sans textures, avec un message.
- **Contrôle** : nouveau `tests/pbr_oar.py` (formats, surcharges, maillages copiés, images dans le GLB final, cas sans Pillow) : passe. Sur l'extrait de 3 objets de l'OAR du bac à sable (74 prims PBR, 98 matériaux, 336 textures, GLB de 22 Mo), converti avec le `convoar.exe` fourni sous Mono dans le bac à sable : rendu dans Chromium avec three.js (normales, métal et brillance visibles sur les sphères) ; `glb2tiles.py --force` sur ce GLB garde `KHR_texture_transform`.
- **Non essayé** : Windows (étape PBR) ; une région complète du bac à sable (taille et durée de la seconde lecture d'un OAR de 1,45 Go : estimation seulement) ; le sens d'un UUID de texture nul dans une surcharge `tex` (pris pour « pas de surcharge » ; `ffffffff-ffff-ffff-ffff-ffffffffffff` pour « retire la texture ») ; les prims dont des faces n'ont pas de géométrie (la correspondance primitive/face suppose qu'aucune n'est sautée) ; le tri des PBR translucides dans le viewer ; l'aspect des surfaces métalliques dans le viewer (elles demandent de la lumière et des reflets).
- **Connu, à part** : sur l'extrait de 20 objets, convoar (Mono, bac à sable) n'écrit pas son `.buf` : son écriture d'assets n'attend pas la fin des écritures (`BAssetStorage.cs:138`, `stream.WriteAsync(...)` sans `await`) ; non corrigé ici.
- **En retard** : manuel (§ 3 : PBR, `--no-pbr`, `--pbr-size`, Pillow), procédures simples, README, `HISTORIQUE.md` et `HISTORY.md`.

### 11/11/2026 : `oar2glb.py` : sous Linux, convoar.exe se lance avec Mono (lot 1.9.11)

- **Demande de Klaatou** : proposer la conversion sous Linux. Un port .NET 8 de convoar (ses forks, branche `net8-pbr`) a d'abord été essayé : sur une VM Debian 13 il s'arrête au premier `System.Drawing.Bitmap` (`PlatformNotSupportedException`, `Terrain.cs:91`), donc il n'est pas poursuivi.
- **Constat de Klaatou** : le `convoar.exe` fourni dans `dist/convoar`, lancé à la main avec Mono sur la même VM (`LC_ALL=C mono convoar.exe --outputdir ... region.oar`), a écrit un `.gltf`, un `.buf` et trois images (contenu non vérifié).
- **Fait** : `run_convoar` (`tools/oar2glb.py`) passe maintenant par la nouvelle `commande_convoar`. Windows ne change pas (lanceur `convoar_inv.exe`). Ailleurs, un `convoar.exe` est lancé avec `mono` : chemin rendu absolu, `LC_ALL=C` (nombres en `0.5`), `LD_LIBRARY_PATH` commençant par le dossier de `convoar.exe` pour que la bibliothèque openjpeg fournie soit trouvée. Un programme sans `.exe` (un script, ou `convoar` trouvé dans le PATH) est lancé comme avant. Sans `mono` : arrêt avec un message qui donne les paquets Debian et Ubuntu (`py.oar2glb.erreur_mono_introuvable_0`, en français et en anglais).
- **Contrôle** : nouveau `tests/mono_linux.py` avec un faux `mono` (commande, `LC_ALL`, `LD_LIBRARY_PATH`, dossier courant, chemin relatif, `mono` absent, programme sans `.exe`) : passe ; le même test sur l'ancien `oar2glb.py` échoue (il essaie de lancer le `.exe` directement) ; `tests/oar2glb.py` et `tests/i18n.py` passent.
- **Non essayé** : une conversion complète par `oar2glb.py` sous Linux (seulement le lancement à la main ci-dessus) ; le PBR (inchangé : convoar ne lit aucun matériau PBR, et l'OAR du test était fait à la main, pas exporté par OpenSim) ; macOS (le `dllmap` de `OpenMetaverse.dll.config` attend un `.dylib` qui n'est pas fourni) ; Windows.
- **En retard** : manuel (§ 3 : Linux avec Mono), procédures simples, README (prérequis Linux), `HISTORIQUE.md` et `HISTORY.md`.

### 10/11/2026 : `CHANGELOG.md` : rubrique 1.0.0 traduite en anglais ; fin de la traduction (lot 1.9.10)

- **Demande de Klaatou** : arrêter la traduction à la rubrique 1.0.0.
- **Fait** : la rubrique 1.0.0 (entrées du 25/10/2026 au 29/10/2026) est maintenant en anglais : les intertitres sont traduits ; ces entrées portaient déjà un jumeau anglais de chaque puce française, donc les puces françaises sont retirées ici (elles restent dans `CHANGELOG.fr.md`) et les puces anglaises gardées telles quelles. La note sous le titre ne dit plus « traduction en cours » : elle dit que les entrées d'avant la 1.0.0 (de la v52 à la v1) restent en français, telles qu'elles ont été écrites. Elles ne sont pas traduites (décision de Klaatou).
- **Contrôle** : dans chaque lot, le nombre de puces anglaises gardées égale le nombre de puces françaises retirées (18 lots, tous équilibrés) ; les identifiants techniques sont ceux du texte anglais existant (non retapés) ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md` (le plan de traduction du § 6.1 est terminé : à retirer à la prochaine reprise).

### 10/11/2026 : `CHANGELOG.md` : rubriques 1.2.0 et 1.1.0 traduites en anglais (lot 1.9.9)

- **Demande de Klaatou** : continuer la traduction du journal, par les rubriques 1.2.0 et 1.1.0.
- **Fait** : les deux rubriques (entrées de publication et lots du 29/10/2026 au 01/11/2026, 1.0.1 à 1.1.8 et les entrées qui les précèdent) sont maintenant en anglais : les intertitres sont traduits ; ces entrées portaient déjà un jumeau anglais de chaque puce française, donc les puces françaises sont retirées ici (elles restent dans `CHANGELOG.fr.md`) et les puces anglaises gardées telles quelles ; les six lignes « Test » réduites à un nom de fichier et sans jumeau sont gardées, sous leur forme anglaise ; dans les deux entrées de publication, seules les notes anglaises de la release GitHub sont gardées et la formule « décidée par Klaatou » est retirée (ici et dans `CHANGELOG.md`) ; la note sous le titre dit maintenant que les rubriques de la 1.0.0 à la plus ancienne sont encore en français.
- **Contrôle** : pour chaque lot, les puces anglaises gardées sont celles que le contrôle de langue (mots-outils, puis lecture) classe comme anglaises ; la seule ligne douteuse (1.1.1) est le jumeau français d'une puce anglaise et est retirée ; les identifiants techniques sont ceux du texte anglais existant (non retapés) ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.0.0 à la plus ancienne (1.0.0, puis les rubriques v52 à v14, à décider avec Klaatou) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.md` : rubriques 1.4.0 et 1.3.0 traduites en anglais (lot 1.9.8)

- **Demande de Klaatou** : continuer la traduction du journal, par les rubriques 1.4.0 et 1.3.0.
- **Fait** : les deux rubriques (entrées de publication et lots 1.2.1 à 1.3.5) sont maintenant en anglais : les intertitres sont traduits ; ces entrées portaient déjà un jumeau anglais de chaque puce française, donc les puces françaises sont retirées ici (elles restent dans `CHANGELOG.fr.md`) et les puces anglaises gardées telles quelles ; dans les deux entrées de publication, seules les notes anglaises de la release GitHub sont gardées et la formule « décidée par Klaatou » est retirée (ici et dans `CHANGELOG.md`) ; la note sous le titre dit maintenant que les rubriques de la 1.2.0 à la plus ancienne sont encore en français.
- **Contrôle** : pour chaque lot, le nombre de puces anglaises gardées égale le nombre de puces françaises retirées ; les identifiants techniques sont ceux du texte anglais existant (non retapés) ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.2.0 à la plus ancienne (1.2.0, 1.1.0, 1.0.0, puis les rubriques v52 à v14, à décider avec Klaatou) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.md` : rubriques 1.5.1 et 1.5.0 traduites en anglais (lot 1.9.7)

- **Demande de Klaatou** : continuer la traduction du journal, par les rubriques 1.5.1 et 1.5.0.
- **Fait** : les deux rubriques (entrées de publication et lots 1.4.1 à 1.4.13) sont maintenant en anglais : les intertitres sont traduits ; ces entrées portaient déjà un jumeau anglais de chaque puce française, donc les puces françaises sont retirées ici (elles restent dans `CHANGELOG.fr.md`) et les puces anglaises gardées telles quelles ; dans les deux entrées de publication, seules les notes anglaises de la release GitHub sont gardées et la formule « décidée par Klaatou » est retirée (ici et dans `CHANGELOG.md`) ; la note sous le titre dit maintenant que les rubriques de la 1.4.0 à la plus ancienne sont encore en français.
- **Contrôle** : pour chaque lot, le nombre de puces anglaises gardées égale le nombre de puces françaises retirées ; les identifiants techniques sont ceux du texte anglais existant (non retapés) ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.4.0 à la plus ancienne (1.4.0, 1.3.0, 1.2.0, 1.1.0, 1.0.0, puis les rubriques v52 à v14, à décider avec Klaatou) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.md` : rubrique 1.6.0 traduite en anglais (lot 1.9.6)

- **Demande de Klaatou** : continuer la traduction du journal, par la rubrique 1.6.0.
- **Fait** : toute la rubrique 1.6.0 (entrée de publication et lots 1.5.2 à 1.5.4) traduite ; dans l'entrée de publication, la formule « décidée par Klaatou » est retirée (dans `CHANGELOG.md` et ici) ; les notes anglaises de la release GitHub et les puces « Fixed », déjà en anglais, sont gardées telles quelles ; la note sous le titre dit maintenant que les rubriques de la 1.5.1 à la plus ancienne sont encore en français. Les messages affichés par les outils et les libellés d'interface cités restent dans leur langue, suivis d'une traduction entre parenthèses.
- **Contrôle** : chaque traduction relue contre le texte français ; identifiants techniques (options, fichiers, tests, `fichier:ligne`) identiques dans les deux langues ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.5.1 à la plus ancienne (1.5.1, 1.5.0, 1.4.0, etc.) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.md` : rubrique 1.7.0 traduite en anglais (lot 1.9.5)

- **Demande de Klaatou** : continuer la traduction du journal, par la rubrique 1.7.0.
- **Fait** : toute la rubrique 1.7.0 (entrée de publication et lots 1.6.1 à 1.6.19, avec les entrées du 05/11/2026 au 07/11/2026) traduite ; dans l'entrée de publication, seules les notes anglaises de la release GitHub sont gardées (les notes françaises restent dans `CHANGELOG.fr.md`) et la formule « décidée par Klaatou » est retirée (dans `CHANGELOG.md` et ici) ; la note sous le titre dit maintenant que les rubriques de la 1.6.0 à la plus ancienne sont encore en français. Les messages affichés par les outils et les libellés d'interface cités restent dans leur langue, suivis d'une traduction entre parenthèses.
- **Contrôle** : chaque traduction relue contre le texte français ; identifiants techniques (options, fichiers, tests, `fichier:ligne`) comparés entre les deux langues ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.6.0 à la plus ancienne (1.6.0, 1.5.1 et 1.5.0, 1.4.0, etc.) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : documents : convoar ne reprend pas les matériaux PBR (lot 1.9.4)

- **Demande de Klaatou** : dire dans les documents que, vu l'ancienneté de convoar, aucun matériau PBR n'est récupéré pour l'instant, et dire si l'on peut envisager d'avancer là-dessus.
- **Fait, en français et en anglais** : manuel § 3 : nouvelle note « Limite : matériaux PBR » (convoar date de mai 2022 ; d'après la lecture de son code il ne lit pas les matériaux PBR ; non mesuré ; piste : les lire dans l'OAR depuis `oar2glb.py` ; rien n'est décidé) ; une phrase dans `README.md` et `README.fr.md`. Aucun code ne change (`dist\` identique).
- **Fondement** (lecture du code, pas de mesure) : `convoar/convoar.csproj:11` (.NET Framework 4.8), dernier commit de convoar le 26/05/2022, aucun traitement du PBR ou des matériaux glTF dans son code ; dans OpenSim, la référence du matériau d'une face est dans le paramètre `ExtraParams` `0x80` (`PrimitiveBaseShape.cs:1094`, `:1367-1383`), les assets de matériau sont écrits en `*_prmat.dat` (`ArchiveConstants.cs:129`), les réglages par face en `<MatOvrd>` (`SceneObjectSerializer.cs:622`, `:1886`) ; `oar_scan` ne lit rien de cela (`oar2glb.py:418`, `:459`).
- **Non testé** : un vrai OAR avec du PBR (aucun disponible) ; la sortie réelle de convoar sur du PBR.
- **Contrôle** : `python verif_trad.py` sur le couple du manuel ; aucune nouvelle erreur sur le couple des README.
- **En retard** : `REPRISE.md` (noter le sujet à la prochaine reprise) ; la traduction des rubriques de la 1.7.0 à la plus ancienne ; `REGLES.md` (règles 15 et 16).

### 10/11/2026 : `CHANGELOG.md` : rubrique 1.8.0 traduite en anglais (lot 1.9.3)

- **Demande de Klaatou** : continuer la traduction du journal, par la rubrique 1.8.0.
- **Fait** : toute la rubrique 1.8.0 (entrée de publication et lots 1.7.1 à 1.7.22, avec les entrées du 07/11/2026 et du 08/11/2026) traduite ; dans l'entrée de publication, seules les notes anglaises de la release GitHub sont gardées (les notes françaises restent dans `CHANGELOG.fr.md`) et la formule « décidée par Klaatou » est retirée (dans `CHANGELOG.md` et ici) ; la note sous le titre dit maintenant que les rubriques de la 1.7.0 à la plus ancienne sont encore en français. Les messages affichés par les outils et les libellés d'interface cités restent dans leur langue, suivis d'une traduction entre parenthèses.
- **Contrôle** : chaque traduction relue contre le texte français ; identifiants techniques (options, fichiers, tests, `fichier:ligne`) identiques dans les deux langues ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.7.0 à la plus ancienne (1.7.0, 1.6.0, 1.5.1 et 1.5.0, 1.4.0, etc.) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.md` traduit en anglais : en-tête et rubrique 1.9.0 (lot 1.9.2)

- **Constat de Klaatou** : après le lot 1.9.1, `CHANGELOG.md` avait encore un titre français, des intertitres français et une rubrique 1.9.0 en français, ce qui n'a pas de sens pour un lecteur anglophone.
- **Fait** : titre, introduction et intertitre « Unreleased » en anglais ; toute la rubrique 1.9.0 (entrée de publication et lots 1.8.1 à 1.8.18) traduite ; dans l'entrée de publication, seules les notes anglaises de la release GitHub sont gardées (les notes françaises restent dans `CHANGELOG.fr.md`) et la formule « décidée par Klaatou » est retirée (dans `CHANGELOG.md` et ici) ; l'entrée du lot 1.9.1 est reformulée dans le même style. Une note sous le titre dit que les rubriques de la 1.8.0 à la plus ancienne sont encore en français ; les prochains lots les traduisent, la plus récente d'abord (1.8.0, 1.7.0, 1.6.0, 1.5.1 et 1.5.0, 1.4.0, etc.), et la note est retirée au dernier.
- **Contrôle** : chaque traduction relue contre le texte français ; identifiants techniques (options, fichiers, tests, `fichier:ligne`) identiques dans les deux langues ; aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction des rubriques de la 1.8.0 à la plus ancienne ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

### 10/11/2026 : `CHANGELOG.fr.md` créé, `CHANGELOG.md` devient la version anglaise (lot 1.9.1)

- **Demande de Klaatou** : le journal des versions doit se lire en français et en anglais ; décidé : deux fichiers, comme `README.md` et `README.fr.md`.
- **Fait** : `CHANGELOG.fr.md` (copie du journal actuel, avec un lien vers la version anglaise). `CHANGELOG.md` sera la version anglaise : traduction par morceaux, la rubrique 1.9.0 d'abord, puis 1.8.0, 1.7.0 et les suivantes ; en attendant, il reste en français sous l'entrée anglaise ci-dessous. Les nouvelles entrées s'écrivent dans les deux fichiers, avec le même titre et les mêmes identifiants techniques. Les documents français qui renvoient au journal (manuel, vue d'ensemble, index, `README.fr.md`, référence JSON) renvoient maintenant à `CHANGELOG.fr.md` ; `HISTORIQUE.md` garde `CHANGELOG.md` (noms de l'époque). `verif_trad.py` tient `CHANGELOG.md` (cité par un document anglais) et `CHANGELOG.fr.md` (cité par son équivalent français) pour le même nom.
- **Vérifié** : aucun script ni test ne lit le journal ; aucun fichier de `dist/` ne change.
- **En retard** : la traduction de `CHANGELOG.md` (lots suivants) ; `REGLES.md` (règles 15 et 16 : une entrée dans chacun des deux fichiers) ; `REPRISE.md`.

## 1.9.0 (10/11/2026)

### 10/11/2026 : publication 1.9.0 : bouton Promenade qui clignote, lien Discord dans l'Aide, plus d'écran noir sur tuiles, convoar fourni, liste d'exemples du lanceur

- **Publication** : la 1.9.0 (10/11/2026) réunit les lots 1.8.1 à 1.8.18 (décrits plus bas, sous cette même rubrique). Nouveautés depuis la 1.8.0 : **(1)** en vue globale, le bouton « Promenade (P) » clignote après 8 s sans action (noir et blanc, jamais la couleur seule ; il s'arrête à la moindre action, et pour de bon après une première promenade) ; **(2)** lien vers le serveur Discord dans la fenêtre Aide ; **(3)** ouverture par un lien `#spawn=` ou `#pos=` sur une région en tuiles : plus d'écran noir, la vue globale reste visible pendant le chargement du sol ; **(4)** convoar fourni dans `dist\convoar\` (Windows seulement ; copie du dossier `dist` de son dépôt, sans les `*.pdb` ni `NLog.xml`, licences comprises), trouvé tout seul par `oar2glb.py` ; adresse de convoar corrigée dans les README, les manuels et l'outil ; **(5)** `web3d_gui.py` : une liste d'exemples d'usages de base pour chaque outil (elle remplit les champs) ; **(6)** `python build.py` refait `docs/REFERENCE_OPTIONS.md` ; ménage de la racine (dossier `deploy\`) ; tests corrigés sous Windows. Documents à jour (manuel § 3.9, § 7.63, § 7.64, procédures simples § 11, `DEVELOPPEMENT.md`). **Numéros par fichier fabriqué** : `index.html`, `glb2html.py`, `glb-viewer.html` 1.8.6 ; `carte.html` 1.8.5 ; `oar2glb.py` 1.8.11 ; `web3d_gui.py` 1.8.17 ; inchangés : `glb2tiles.py` 1.4.10, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4, `diag_carte.py` 1.7.7, `presence_server.py` 1.6.19 (pas de `scp` vers la VM). **Essayé par Klaatou sous Windows** : le lanceur et sa liste d'exemples, une petite conversion avec le convoar allégé. **Non essayé** : Edge, Safari, le lanceur sous macOS et Linux avec un vrai écran, la région « Houses » avec le chargement sans écran noir.

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.9.0), anglais puis français :
  
  > The two packages contain the new `index.html` and `carte.html` (and the `region-simple` readme has the corrected convoar address). If you already have one, copy only `index.html` and `carte.html` into your folder: do not unzip over it, that would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  > 
  > **Release** 1.9.0. New:
  > 
  > - in the global view, the "Walk (P)" button blinks after a few seconds without action (it stops at the first action, and for good after a first walk);
  > - the Help window links to the Discord server;
  > - opening a tiled region with a `#spawn=` or `#pos=` link no longer shows a black screen: the global view stays visible while the ground loads;
  > - convoar is now supplied in `dist/convoar/` (Windows only; copy of the `dist` folder of its repository, without debug symbols, licences included) and `oar2glb.py` finds it by itself; its address is corrected in the READMEs and manuals;
  > - `web3d_gui.py` (graphical launcher): a list of basic-use examples for every tool; choosing one fills the fields;
  > - `python build.py` regenerates `docs/REFERENCE_OPTIONS.md`; the repository root is tidied (`deploy/` folder); tests fixed under Windows;
  > - documentation: manual sections 3.9, 7.63 and 7.64, simple procedures section 11, `DEVELOPMENT.md`.
  > 
  > Tested on Windows by Klaatou: the graphical launcher and its examples list, a small conversion with the supplied convoar. The page changes were tested in Chromium under Linux. Not tried: Edge, Safari, the graphical launcher on macOS and on Linux with a real display.
  > 
  > ---
  > 
  > Les deux paquets contiennent le nouvel `index.html` et le nouveau `carte.html` (et le `readme.html` de `region-simple` donne la bonne adresse de convoar). Si vous en avez déjà un, copiez seulement `index.html` et `carte.html` dans votre dossier : ne décompressez pas le contenu par-dessus, cela écraserait vos fichiers de configuration, vos zones et vos images. Consultez la section 10 du fichier `docs/fr/PROCEDURES_SIMPLES.md`.
  > 
  > Version 1.9.0. Nouveautés :
  > 
  > - en vue globale, le bouton « Promenade (P) » clignote après quelques secondes sans action (il s'arrête à la moindre action, et pour de bon après une première promenade) ;
  > - la fenêtre Aide renvoie vers le serveur Discord ;
  > - l'ouverture d'une région en tuiles par un lien `#spawn=` ou `#pos=` n'affiche plus d'écran noir : la vue globale reste visible pendant le chargement du sol ;
  > - convoar est désormais fourni dans `dist/convoar/` (Windows seulement ; copie du dossier `dist` de son dépôt, sans les symboles de débogage, licences comprises) et `oar2glb.py` le trouve tout seul ; son adresse est corrigée dans les README et les manuels ;
  > - `web3d_gui.py` (lanceur graphique) : une liste d'exemples d'usages de base pour chaque outil ; en choisir un remplit les champs ;
  > - `python build.py` refait `docs/REFERENCE_OPTIONS.md` ; ménage de la racine du dépôt (dossier `deploy/`) ; tests corrigés sous Windows ;
  > - documentation : sections 3.9, 7.63 et 7.64 du manuel, section 11 des procédures simples, `DEVELOPPEMENT.md`.
  > 
  > Testé sous Windows par Klaatou : le lanceur graphique et sa liste d'exemples, une petite conversion avec le convoar fourni. Les changements de la page ont été testés dans Chromium sous Linux. Non testés : Edge, Safari, le lanceur graphique sous macOS et sous Linux avec un vrai écran.

### 10/11/2026 : documents : la liste d'exemples du lanceur (lot 1.8.18)

- **Demande de Klaatou** : mettre les documents à jour (règle 16) après le lot 1.8.17.
- **Fait, en français et en anglais** : manuel § 3.9 (la liste « Exemples » : ce qu'elle propose, qu'elle efface puis remplit les champs, qu'elle ne lance rien, son comportement pendant un lancement et au changement d'outil, la table `EXEMPLES`, le message d'un exemple qui ne correspond pas à l'outil installé ; ligne « Essayé » et « Non essayé » : la liste d'exemples n'a pas été essayée sous Windows), ligne de l'outil dans le tableau du § 3 et ligne « Ajouts de la 1.8.x » ; `PROCEDURES_SIMPLES.md` § 11 (une phrase) ; `HISTORIQUE.md` et `HISTORY.md` : lots 1.8.17 et 1.8.18. Aucun code ne change (`dist\` identique, `VERSIONS.json` aussi).
- **Contrôle** : `python verif_trad.py` sur les trois couples modifiés : 0 erreur, mêmes avertissements qu'avant.
- **En retard** : `REPRISE.md` (à refaire en fin de conversation).

### 10/11/2026 : liste d'exemples d'usages de base dans le lanceur graphique (lot 1.8.17)

- **Demande de Klaatou** : revoir le lanceur graphique ; pour chaque outil, des exemples d'usages de base.
- **Constat** : les outils ont déjà un bloc « Exemples » dans leur aide (`py.*.epilog`), mais le lanceur ne lisait que les options : ces exemples n'étaient visibles qu'avec `--help`, et écrits pour la console.
- **Fait** (`web3d_gui.py`) : une liste « Exemples » sous le choix de l'outil. Choisir un exemple efface les champs puis les remplit ; la commande équivalente se met à jour ; l'aide dit de remplacer les noms d'exemple (fichiers, adresse, clé) par les siens ; rien ne se lance tout seul. La liste est inactive pendant un lancement et revient à son invite quand on change d'outil. Table `EXEMPLES` : 5 exemples pour `glb2html`, 4 pour `glb2tiles`, 4 pour `oar2glb`, 6 pour `extraire_batiments`, 4 pour `iar2oar`, 2 pour `diag_carte` ; titres dans `src/i18n` (`py.gui.ex.*`, français et anglais), arguments écrits comme dans une console (noms d'exemple `Atoll.glb`, `ADRESSE`, `MA_CLE`). Fonction `lire_exemple` (l'inverse de `construire`, sans fenêtre) ; un exemple qui ne correspond pas aux options de l'outil installé affiche un message au lieu de planter.
- **Test** (`tests/gui.py`) : chaque exemple de chaque outil est accepté par le vrai parseur de son outil et a un titre en français et en anglais ; `lire_exemple` puis `construire` redonnent la même analyse que l'exemple ; avec fenêtre : choisir chaque exemple des six outils donne la commande équivalente, efface ce qui était saisi avant et ne laisse aucun champ marqué « ! ». Aucun outil n'est modifié (seul `dist\web3d_gui.py` change).
- **En retard** (règle 16, à faire à la validation de Klaatou) : manuel § 3.9 et procédures § 11 (la liste d'exemples), `HISTORIQUE.md`, `HISTORY.md` ; `REPRISE.md`.

### 10/11/2026 : documents à jour pour la 1.8.x (lot 1.8.16)

- **Demande de Klaatou** : mettre les documents à jour (règle 16) après les lots 1.8.1 à 1.8.15.
- **Fait, en français et en anglais** : manuel : nouveaux § 7.63 (bouton « Promenade (P) » qui clignote) et § 7.64 (lien Discord de la fenêtre d'aide), phrase sur la fin du fond noir sur tuiles dans le § 8.6, ligne « Ajouts de la 1.8.x » du tableau des nouveautés ; `PROCEDURES.md` : convoar fourni (§ 1.1) et ligne « Page noire avec `#spawn=…` » du tableau de dépannage ; `PROCEDURES_SIMPLES.md` : plus d'option `--convoar` dans l'exemple ; `DEVELOPPEMENT.md` : `build.py` refait la référence des options, `dist/convoar/` (non fabriqué, `-text`, `convoar_inv.*` ignorés), tests ajoutés, règles des tests sous Windows (`PYTHONIOENCODING`, entrée fermée, sortie lue pendant le test) ; `VUE_ENSEMBLE.md` : `deploy/` et `dist/convoar/` ; `HISTORIQUE.md` : lots 1.8.1 à 1.8.16. Aucun code ne change (`dist\` identique).
- **Contrôle** : `python verif_trad.py` sur les cinq couples modifiés (0 erreur exigée).
- **En retard** : `REPRISE.md` (à refaire en fin de conversation).

### 10/11/2026 : `tests/compress.py` montre l'erreur de gltfpack en cas d'échec (lot 1.8.15)

- **Constat de Klaatou** (Windows) : cinq contrôles de `tests/compress.py` échouent ; la compression de la première tuile (`T_1_0_0.glb`) donne une erreur de gltfpack dont le message, coupé à 400 caractères par le test, se termine par « sync.c, line 76 » ; les autres tuiles sont compressées. Les quatre autres échecs en découlent (fichier non compressé, non sauté à la relance).
- **Cause non établie** : le test passe ici (Linux, gltfpack par `npx`) ; rien dans `glb2tiles.py` n'a changé depuis la 1.4.10, et le seul changement de ce test, dans les lots précédents (1.8.12), est `PYTHONIOENCODING=utf-8` pour le programme `glb2tiles.py` lui-même. Hypothèse non vérifiée : l'erreur de la première tuile vient du premier lancement de gltfpack (installation par `npx`) ; seul un deuxième essai ou le message complet le dira. **Fait** : en cas d'échec, le test affiche les lignes « erreur, original laissé intact » en entier. Aucun correctif à l'aveugle.

### 10/11/2026 : `tests/console.py` lit la sortie du serveur pendant le test (lot 1.8.14)

- **Constat de Klaatou** (Windows) : « aide » reconnue 2 fois sur 6 et 3 lignes de version sur 9 ; la fin de la sortie (affichée par le lot 1.8.13) montrait l'aide puis une seule ligne de version.
- **Cause** : le test n'ouvrait la sortie du serveur qu'à la fin (`communicate()`). Un tube Windows ne garde que 4 Ko, l'aide en fait environ 2 : après deux aides, le serveur se bloque dans son `print` et ne traite plus rien. Sous Linux le tube garde 64 Ko, d'où l'absence d'échec ici. **Reproduit ici** en réduisant le tube à 4 Ko : 2 aides sur 6 et 3 lignes de version sur 9, comme chez Klaatou ; avec la sortie lue en continu : 6 sur 6 et 9 sur 9. Le serveur n'a aucun défaut (un vrai terminal lit sa sortie).
- **Fait** : un fil de lecture dans `session()` (comme `tests/v48.py` et `tests/v51.py`, qui le font déjà). **Test dans les deux sens** : avec le tube réduit à 4 Ko, le test échouait avant et passe après. `tests/ipv6.py` et `tests/oublier.py` écrivent la sortie dans un fichier : pas concernés. **Non testé** : Windows lui-même.

### 10/11/2026 : `correctifs_v52` ne reste plus bloqué sous Windows ; `console.py` montre sa sortie en cas d'échec (lot 1.8.13)

- **Constat de Klaatou** (Windows) : `tests/correctifs_v52.py` reste figé jusqu'à ce qu'il tape Entrée ; `tests/console.py` échoue (« aide » reconnue 2 fois sur 6, et 2 lignes de version au lieu de 9).
- **Cause du blocage** : le test lance `oar2glb.py --help` sans `--nopause` et sans fermer l'entrée ; dans une console, `oar2glb.py` attend Entrée en fin de programme, même après `--help` (`oar2glb.py:1835`, `sys.stdin.isatty()`). Sans console (bac à sable) rien ne bloque. Fait : `stdin=subprocess.DEVNULL` pour cet appel ; les autres tests qui lancent un outil avec `--help` ferment déjà l'entrée. Le comportement de l'outil ne change pas (« pause inutile après `--help` » reste une idée non décidée).
- **`console.py`, cause non établie** : le test passe ici (Linux) et la lecture de la console (`console_loop`, `for line in sys.stdin`) ne contient rien de propre à Windows ; l'hypothèse la plus plausible est que le serveur ne traite pas toutes les lignes avant que le test l'arrête, mais rien ne le prouve. **Fait** : en cas d'échec, le test affiche maintenant la fin de la sortie du serveur et le nombre de lignes de version obtenues, pour trancher au prochain essai sous Windows. Aucun correctif à l'aveugle.

### 10/11/2026 : trois tests lisent la sortie des processus en UTF-8 sous Windows (lot 1.8.12)

- **Constat de Klaatou** (Windows) : `tests/correctifs_v52.py` échoue (« avertissement : null sans guillemets, ignore », accents illisibles : « r�ateurs »).
- **Cause** : même défaut que le lot 1.8.10. Le serveur de présence écrit dans un tube en cp1252 sous Windows, et le test décode sa sortie en UTF-8 (`decode("utf-8")`) avant de chercher un texte accentué. Reproduit ici avec `PYTHONIOENCODING=cp1252`, **avant** le lot convoar aussi : il n'a aucun rapport avec lui.
- **Classe du défaut** (règle 7) : tous les tests qui décodent explicitement en UTF-8 la sortie d'un processus fils et y cherchent du texte accentué, sans forcer `PYTHONIOENCODING` : `tests/correctifs_v52.py`, `tests/console.py` et `tests/compress.py` (les autres le font déjà, ou lisent en texte avec l'encodage local, donc de façon cohérente).
- **Fait** : ces trois tests lancent leurs processus fils avec `PYTHONIOENCODING=utf-8`. Aucun code des outils ne change. **Test dans les deux sens** : avec la sortie en cp1252, les trois échouaient avant et passent après ; avec la sortie en UTF-8, ils passent. **Non testé** : Windows lui-même.

### 10/11/2026 : convoar fourni dans le dépôt, `dist\convoar\` ; adresse de convoar corrigée (lot 1.8.11)

- **Demande de Klaatou** : avoir convoar avec Web_3d, comme three.js, plutôt qu'à télécharger à la main ; décision : copier le dossier dans le dépôt (pas de téléchargement automatique).
- **Vérifié** (clone de `Misterblue/convoar`) : `convoar.exe` est dans le dossier **`dist`**, pas dans `bin` (25 DLL seulement) : l'adresse `.../tree/master/bin` était fausse dans `oar2glb.py` (`CONVOAR_URL`), les deux README, les deux manuels, `readme.html` du paquet `region-simple` et le test `correctifs_v52` ; elle devient `.../tree/master/dist` partout. `dist` : 148 fichiers, 19,6 Mo ; copie sans `*.pdb` (15 fichiers, symboles de débogage) ni `NLog.xml` (documentation de NLog, pas une configuration) : 132 fichiers, environ 11 Mo, 3,7 Mo compressés. Dernier commit de convoar : `be7abbedc0d7d295a76800b2fe2e1fc9a58a7934` (26/05/2022, version 2.0.6), licence Apache 2.0.
- **Fait** : `dist\convoar\` (fourni en zip, décompressé dans `dist\` ; `LICENSE`, `THIRDPARTYLICENSES\`, `ORIGINE.txt`, `SHA256SUMS.txt` avec l'empreinte de chaque fichier) ; `oar2glb.py` cherche convoar dans l'ordre : `--convoar`, variable `CONVOAR`, `convoar` du PATH, `convoar\convoar.exe` à côté de lui, `convoar.exe` à côté de lui (ancien emplacement, toujours accepté), et cite `convoar\convoar.exe` s'il n'en trouve aucun (`default_convoar()`) ; textes d'aide et d'erreur, README, manuels, `GUIDE.md` § 1.2, `readme.html` du paquet : convoar est fourni, l'adresse est celle de la source ; `.gitattributes` : `dist/convoar/** -text` (git ne touche pas aux fins de ligne : sinon les empreintes ne correspondent plus) ; `.gitignore` : `dist/convoar/convoar_inv.*` (lanceur que `oar2glb.py` fabrique à la première conversion) ; `tests/dist_a_jour.py` ignore `dist/convoar/` (copie fournie, pas fabriquée) ; `THIRD-PARTY.md`.
- **Licences** : convoar est sous Apache 2.0 ; ses composants sous licences BSD à trois clauses (OpenSimulator, libopenmetaverse, Radegast, LookingGlass, Intel) ou Apache 2.0 (InWorldz.PrimExporter) : les textes fournis par convoar sont recopiés dans `dist\convoar\THIRDPARTYLICENSES\`. **Non vérifié** : les licences des composants que convoar n'accompagne d'aucune licence (NLog, Mono.Addins, Nini, log4net, SmartThreadPool, nunit, openjpeg, zlib.net, `System.*`). Pas de `NOTICE` chez convoar. Aucune bibliothèque LGPL dans `dist`.
- **Test** : nouveau `tests/convoar_dist.py` (manifeste SHA-256, contenu, ordre de recherche de `default_convoar()`, attributs git) ; `tests/correctifs_v52.py` adapté (copie isolée de `oar2glb.py`). **Non testé** : convoar lui-même (pas de Windows ni de .NET dans le bac à sable) : **à essayer par Klaatou avec une petite conversion avant de committer** ; retirer `*.pdb` et `NLog.xml` ne change rien à l'exécution en .NET, mais n'a pas été essayé. Les 3,7 Mo compressés entrent dans l'historique public pour toujours.

### 10/11/2026 : `build.py` et `tests/build_reference.py` : sortie des processus lue en UTF-8 sous Windows (lot 1.8.10)

- **Constat de Klaatou** (Windows) : deux contrôles de `tests/build_reference.py` échouent (« relance sans changement », « date seule différente ») ; la console affiche « � jour (inchang�) ».
- **Cause** (reproduite ici avec `PYTHONIOENCODING=cp1252`) : sous Windows, un processus Python dont la sortie va dans un tube écrit dans la page de code du système (cp1252), alors que le test lisait cette sortie en UTF-8 : « à jour (inchangé) » devenait illisible et n'était pas reconnu. `build.py` lisait de la même façon la sortie de `gen_reference.py` (lignes `[manque]`). Le fichier écrit, lui, était correct (UTF-8).
- **Fait** : `build.py` et le test lancent leur processus fils avec `PYTHONIOENCODING=utf-8`. **Test dans les deux sens** : avec la sortie en cp1252 puis en UTF-8, le test passe en entier (il échouait en cp1252 avant). **Non testé** : Windows lui-même (à relancer chez Klaatou).

### 10/11/2026 : `build.py` refait `docs/REFERENCE_OPTIONS.md` (lot 1.8.9)

- **Demande de Klaatou** : que `gen_reference.py` soit lancé automatiquement par le build, au lieu d'une étape manuelle à ne pas oublier.
- **Fait** (`build.py`) : à la fin du build, quand la sortie est le vrai `dist\`, la référence des options est refaite depuis `dist\` fraîchement fabriqué (« [OK] docs/REFERENCE_OPTIONS.md : refait ») et réécrite seulement si son contenu change hors la ligne « Générée le jj/mm/aaaa » (sinon « à jour (inchangé) » : pas de modification chaque jour). Écrite en octets, LF partout. Avec `--out` ailleurs que `dist\` : rien n'est écrit, comme `VERSIONS.json` (donc `tests/dist_a_jour.py` ne change rien). Une option sans description est signalée (`[manque]`) sans arrêter le build ; un échec de la génération (par exemple `websockets` absent pour lire `presence_server.py`) donne un avertissement, pas une erreur. Environ 1,5 s de plus (mesuré). `python gen_reference.py` reste utilisable à la main. `git add -A` prend le fichier avec le lot.
- **Test** : nouveau `tests/build_reference.py` (copie du dépôt dans un dossier temporaire : fichier absent recréé, relance sans changement, date seule différente non réécrite, contenu différent réécrit, `--out` sans écriture). **Attention bac à sable** : Python 3.12 produit un texte un peu différent de celui de Klaatou ; les builds de vérification réécrivent le fichier, qui n'est jamais livré depuis le bac à sable. Manuels `MANUEL.md` § 7.50 et `MANUAL.md` : une phrase corrigée.

### 10/11/2026 : `REFERENCE_OPTIONS.md` déplacé dans `docs\` (lot 1.8.8)

- **Demande de Klaatou** : ranger `REFERENCE_OPTIONS.md` (fichier généré, bilingue) avec les documents.
- **Fait** : le fichier va dans `docs\REFERENCE_OPTIONS.md` (`git mv`). `gen_reference.py` l'écrit maintenant là par défaut (docstring, aide de `--output` et sortie par défaut) ; `tests/doc_options.py` et `tests/samples.py` le cherchent là ; les mentions des deux README, des manuels, guides, index, vues d'ensemble, procédures et du `readme.html` du paquet `region-simple` donnent le nouveau chemin (`docs/REFERENCE_OPTIONS.md`). Le contenu du fichier ne change pas. Les anciennes mentions de l'historique (`CHANGELOG.md`, `HISTORIQUE.md`, `HISTORY.md`) restent telles quelles.
- **En retard** : `REPRISE.md` et `REPRISE_ARCHIVE.md` citent encore le fichier à la racine (à corriger à la prochaine reprise, règle 23). Les paquets `region-simple.zip` et `galerie-photos.zip` ne contiennent le nouveau chemin qu'après la prochaine fabrication (`fabriquer_paquets.py`).

### 10/11/2026 : ménage de la racine du dépôt (lot 1.8.7)

- **Demande de Klaatou** : nettoyer le dépôt. Bilan : rien à supprimer (chaque fichier est cité par le code, les tests ou les documents).
- **Fait** : `lance_presence.sh` et `web3d-presence.service` déplacés dans `deploy\` (modèles pour la VM : aucun test ne les cite, les documents n'en donnent que le nom) ; `ETUDE_MEGAREGION.md` déplacé dans `docs\fr\` ; mentions corrigées dans `docs/fr/VUE_ENSEMBLE.md` et `docs/en/OVERVIEW.md`. Aucun code ne change (`dist\` identique).
- **Laissés à la racine** : `README.md`, `README.fr.md`, `LICENSE`, `THIRD-PARTY.md`, `CHANGELOG.md`, `VERSION`, `VERSIONS.json`, `build.py` (cité partout), `REPRISE.md` et `REPRISE_ARCHIVE.md` (règle 1 de `REGLES.md`), `REFERENCE_OPTIONS.md` (fichier généré, lu à la racine par `tests/doc_options.py`). `gen_reference.py`, `verif_trad.py` et `fabriquer_paquets.py` ne bougent pas : chacun calcule sa racine depuis son emplacement, quatre tests s'y réfèrent et une quarantaine de lignes de documents donnent leurs commandes ; un dossier `dev\` reste possible, en lot à part.
- **En retard** : `REPRISE.md` cite encore `ETUDE_MEGAREGION.md` à la racine (à corriger à la prochaine reprise, règle 23).

### 10/11/2026 : arrivée par lien (`#spawn=`) sur une région en tuiles : plus d'écran noir, la vue globale reste visible (lot 1.8.6)

- **Constat de Klaatou** : avec un lien `#spawn=default`, la fenêtre reste noire avec « Chargement du sol… N s » pendant tout le chargement d'une grosse région (Houses) ; depuis la vue globale, on voit la région.
- **Cause** (reproduite dans Chromium, région de 16 tuiles, tuiles retenues) : `template.html` posait le fond noir `#fade` dès l'ouverture quand le lien demande une arrivée ; il n'était retiré qu'après `viewer.loadBuffer`, qui attend la tuile de l'arrivée (15 s au plus, `core.js`). Mesure : vue d'ensemble prête à 4,7 s, écran noir (94 % de pixels sombres) jusqu'à l'arrivée de la tuile.
- **Fait** (`src/template.html`) : région en tuiles : plus de fond noir au démarrage par lien ; la vue globale, puis la vue d'ensemble dès qu'elle est prête, restent visibles sous le cadre « Chargement du sol… n/m tuiles prêtes · N s », comme depuis la vue globale. La promenade démarre toujours dès que la tuile est prête ; le passage à l'avatar est net, comme avec la touche P. Région en GLB unique : fondu noir inchangé. La durée du chargement ne change pas, seul l'affichage change. **Décision de la v33 modifiée** (« jamais d'écran noir sans texte » : le texte reste, le noir disparaît pour les tuiles).
- **Tests** : nouveau `tests/demarrage_lien.py` (tuiles : pas de noir, texte, promenade à l'arrivée des tuiles ; GLB unique : noir conservé) ; `tests/v33.py` : cinq lignes adaptées (le noir n'est plus attendu pour les tuiles). **Non testé** : Edge, Windows, vraie région Houses.

### 10/11/2026 : le bouton « Promenade (P) » clignote en vue globale, lien Discord dans l'Aide (lot 1.8.5)

- **Demande de Klaatou** : indiquer de façon visible, en vue globale, qu'il faut taper P pour passer en promenade ; lien Discord dans la fenêtre Aide (décision attendue du § 6.1 de `REPRISE.md` : oui).
- **Fait** (`src/template.html`) : en vue globale, après 8 s sans action (souris, molette, clavier, toucher), le bouton Promenade clignote (classe `pulse`, fond et texte noir/blanc en alternance, 1,2 s par cycle : pas de dépendance à la couleur, moins de 3 éclats par seconde). La moindre action l'arrête ; 8 s d'inactivité le relancent ; une fois entré en promenade, il ne clignote plus jusqu'au rechargement de la page ; le temps de chargement du modèle ne compte pas. Si le système demande un mouvement réduit : pas de clignotement, bordure épaisse. Le délai de 8 s est une estimation (constante `IDLE`). Le libellé reste « Promenade (P) ». Lien « Discord (questions, aide, nouveautés) » ajouté sous « Aide des visiteurs » dans la fenêtre Aide (`page.help.discord`, français et anglais), même adresse que les README.
- **Test** : `tests/bouton_promenade.py` (délai, alternance noir/blanc, arrêt à l'action, reprise, arrêt après la promenade, mouvement réduit, lien Discord en français et en anglais). **Non testé** : Edge, Windows, écran tactile réel (la barre y est masquée).
- **Note** : les deux commits du 10/11/2026 (sections « Where to start? » dans `README.md` et « Getting Started » dans `README.fr.md`, faits par Klaatou sur GitHub) ne touchent aucun code.

### 08/11/2026 : `REPRISE.md` : la règle 25 est déjà à jour (lot 1.8.4)

- **Erreur corrigée** : `REPRISE.md` (lot 1.8.3) disait que Klaatou devait mettre la règle 25 de `REGLES.md` à jour ; le `REGLES.md` du Projet contient déjà « plus NightshadeCeres (accord du 08/11/2026) ». Le § 5 le dit maintenant, et la puce correspondante du § 6.1 est retirée. Documents seulement ; aucun fichier de `dist/` ne change.

### 08/11/2026 : `REPRISE.md` à jour et allégé, annexe de `REPRISE_ARCHIVE.md` (lot 1.8.3)

- **Demande de Klaatou** : passer dans une nouvelle conversation avec un `REPRISE.md` à jour (règles 22 et 23) ; alléger le fichier (116 Ko).
- **Fait** : `REPRISE.md` (69 Ko) : en-tête réécrit (état après la 1.8.0, numéros par fichier, liste des lots 1.7.12 à 1.8.3), § 2.1 et § 6 réécrits, décisions et pièges du 08/11/2026 ajoutés (convoar conservé, lanceur graphique, Discord, exception à la règle 25, publication 1.8.0 ; commandes et pièges du bac à sable) ; § 1, 2.2, 2.3, 3, 4, 5 et 7 gardés tels quels (quatre petites mises à jour : sections 2.2 et 3). Tout ce qui a quitté le fichier (ancien en-tête, ancien § 2.1, ancien § 6.1 à 6.2) est repris **mot pour mot** dans l'annexe de `REPRISE_ARCHIVE.md` (192 Ko) : aucune ligne n'est perdue, sauf une puce du § 2.2 modifiée sur place (version de la VM de présence).
- **Contrôle** : mention du daltonisme et noms personnels absents du fichier (le seul nom propre ajouté est celui du testeur macOS, avec son accord).

### 08/11/2026 : `web3d_gui.py` : libellé de la commande plus clair (lot 1.8.2)

- **Constat de Klaatou** : « Commande (à taper dans le dossier de l'outil) » laisse croire qu'il faut taper la commande ; certains ne verront pas le bouton Lancer.
- **Fait** : le libellé devient « Commande équivalente (à titre d'information : le bouton Lancer l'exécute pour vous) » (anglais : « Equivalent command (for information: the Run button runs it for you): »). Texte seulement (`py.gui.command`), en français et en anglais ; aucun code ne change.
- **Non testé** : l'aspect de la fenêtre sous Windows (la ligne est plus longue qu'avant).

### 08/11/2026 : `tests/gui.py` : plus de message Tcl « application has been destroyed » (lot 1.8.1)

- **Constat de Klaatou** (Windows) : en lançant `tests/gui.py`, Tcl écrit « can't invoke "event" command: application has been destroyed » (procédure `ttk::ThemeChanged`) ; le test finit pourtant par « tout est passé ».
- **Cause probable** (non reproduite ici : Tk 8.6.14 sous Linux n'écrit rien) : le test ouvrait une première fenêtre Tk pour vérifier qu'un écran existe, la détruisait aussitôt, puis ouvrait celle du lanceur ; une tâche de thème restée en attente de la première s'exécutait ensuite, sa fenêtre étant déjà détruite.
- **Fait** : il n'y a plus de première fenêtre : le test crée directement la fenêtre du lanceur. Sans écran (erreur Tcl qui parle de « display »), il ignore la partie fenêtre comme avant ; toute autre erreur de la fenêtre est relancée, pas confondue avec l'absence d'écran. Aucun fichier de `dist/` ne change.
- **Test** : sans écran : `[IGNORE]` et code 0 ; avec écran : les 55 contrôles ; une faute volontaire (option inconnue donnée à un widget) fait échouer le test au lieu d'être ignorée. **Non testé** : sous Windows (disparition du message).

## 1.8.0 (08/11/2026)

### 08/11/2026 : publication 1.8.0 : lanceur graphique et raccourcis Windows, `diag_carte.py`, README et documents refaits

- **Publication** : la 1.8.0 (08/11/2026) réunit les lots 1.7.1 à 1.7.22 (décrits plus bas, sous cette même rubrique). Nouveautés depuis la 1.7.0 : **(1)** `web3d_gui.py`, lanceur graphique des six outils (`glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`) : liste d'outils, une ligne par option lue dans l'outil lui-même, aide de chaque option, ligne de commande, lancement et sortie, options répétables, `--tool`, boutons Fichier et Dossier ; **(2)** `--shortcuts` crée des raccourcis Windows sur le bureau (un pour la fenêtre, un par outil) avec l'icône du projet ; `--dry-run`, `--remove-shortcuts`, `--shortcuts-folder` ; **(3)** `diag_carte.py` entre dans `tools` et `dist` : il dit pourquoi la carte n'affiche pas les pseudos ; **(4)** README refaits (présentation, glossaire, schémas SVG, fonctions) avec un lien vers le serveur Discord ; **(5)** documents : manuel § 3.9 et § 9.22, procédures simples § 11, `DEVELOPPEMENT.md` § 6, `INDEX.md`, historiques, image des raccourcis ; **(6)** tests : `gui.py`, `diag_carte.py` et `readme_liens.py` nouveaux ; `v32`, `v37`, `textes_outils` et `tools_lang` corrigés (attentes de condition, entrée fermée, langue de Windows) ; **(7)** le nom du testeur macOS (NightshadeCeres, avec son accord) dans les documents. **Inchangés depuis la 1.7.0** : la page, le viewer, `glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `extraire_batiments.py`, `iar2oar.py`, le serveur de présence (1.6.19) et les deux paquets (leurs zips écrivent seulement « Web_3d 1.8.0 » dans `VERSION.txt`).

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py` après le passage de `VERSION` à 1.8.0), anglais puis français :
  
  > The two packages are unchanged since 1.7.0 (only the version written in their `VERSION.txt` changes): if you already have one, there is nothing to update. If you do update, do not unzip over your folder: it would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  > 
  > **Release** 1.8.0. New:
  > 
  > - `web3d_gui.py`: a graphical launcher for the tools (`glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`): choose the tool in a list, fill in the options (the help of each option shows under the pointer), see the resulting command, run it and read its output; `--tool NAME` opens it on one tool;
  > - `python web3d_gui.py --shortcuts` creates Windows shortcuts on the desktop (one for the window, one per tool) with the Web_3d icon; `--dry-run` shows what would be done, `--remove-shortcuts` removes them;
  > - `diag_carte.py`: tells you why the world map shows no nicknames (it queries the presence server with and without the key);
  > - the READMEs are rewritten (introduction, glossary, diagrams, features) and link to the Discord server;
  > - documentation: manual sections 3.9 (graphical launcher) and 9.22 (map nicknames), simple procedures section 11, `INDEX.md`;
  > - the page, the viewer, the other tools, the presence server and the packages are unchanged since 1.7.0.
  > 
  > Tested on Windows by Klaatou: the graphical launcher, the tool list, the file and folder pickers and the shortcuts. Reported earlier by NightshadeCeres: the macOS launcher and the region display work on macOS Ventura 13.7.8 with Firefox 159.0.1. Not tried: the graphical launcher on macOS and Linux, Safari.
  > 
  > ---
  > 
  > Les deux paquets n'ont pas changé depuis la 1.7.0 (seule la version écrite dans leur `VERSION.txt` change) : si vous en avez déjà un, il n'y a rien à mettre à jour. Si vous le faites, ne décompressez pas le contenu par-dessus votre dossier existant : cela écraserait vos fichiers de configuration, vos zones et vos images. Consultez la section 10 du fichier `docs/fr/PROCEDURES_SIMPLES.md`.
  > 
  > Version 1.8.0. Nouveautés :
  > 
  > - `web3d_gui.py` : un lanceur graphique des outils (`glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`) : on choisit l'outil dans une liste, on remplit les options (l'aide de chaque option s'affiche sous le curseur), on voit la commande obtenue, on la lance et on lit sa sortie ; `--tool NOM` l'ouvre sur un outil ;
  > - `python web3d_gui.py --shortcuts` crée des raccourcis Windows sur le bureau (un pour la fenêtre, un par outil) avec l'icône Web_3d ; `--dry-run` montre ce qui serait fait, `--remove-shortcuts` les supprime ;
  > - `diag_carte.py` : dit pourquoi la carte des mondes n'affiche pas les pseudos (il interroge le serveur de présence avec et sans la clé) ;
  > - les README sont refaits (présentation, glossaire, schémas, fonctions) et renvoient vers le serveur Discord ;
  > - documentation : sections 3.9 (lanceur graphique) et 9.22 (pseudos de la carte) du manuel, section 11 des procédures simples, `INDEX.md` ;
  > - la page, le viewer, les autres outils, le serveur de présence et les paquets n'ont pas changé depuis la 1.7.0.
  > 
  > Testé sous Windows par Klaatou : le lanceur graphique, la liste des outils, les sélecteurs de fichier et de dossier, les raccourcis. Signalé plus tôt par NightshadeCeres : le lanceur macOS et l'affichage de la région fonctionnent sous macOS Ventura 13.7.8 avec Firefox 159.0.1. Non testés : le lanceur graphique sous macOS et Linux, Safari.

### 08/11/2026 : `web3d_gui.py` : boutons Fichier et Dossier sur les champs de sortie (lot 1.7.22)

- **Constat** (en répondant à Klaatou, qui trouvait que les sélecteurs marchaient bien) : les champs de **sortie** n'avaient pas les boutons Fichier… et Dossier… : `-o` de `glb2html.py`, `--output` de `glb2tiles.py` et d'`oar2glb.py`, `-o` d'`extraire_batiments.py`, et `--convoar` d'`oar2glb.py`. **Cause** : le lanceur reconnaît un chemin par son type, son métavar ou son nom (`DEST_CHEMIN`), et le nom interne de ces options (`output`, `sortie`, `convoar`) n'y figurait pas.
- **Fait** : `output`, `sortie` et `convoar` ajoutés à `DEST_CHEMIN`. Les boutons proposent à la fois un fichier et un dossier, parce que plusieurs de ces champs acceptent l'un ou l'autre (`-o` de `glb2html.py` : « fichier .html, ou dossier ») ou un dossier (`glb2tiles.py`, `extraire_batiments.py`).
- **Test** : `tests/gui.py` : onze champs fichier ou dossier (entrées, sorties, `convoar`) doivent avoir les boutons ; une faute volontaire (retirer `sortie`) est détectée.

### 08/11/2026 : documents du lanceur graphique, image des raccourcis, nouveau lien Discord (lot 1.7.21)

- **Demande de Klaatou** : documenter le lanceur graphique ; ajouter son image des raccourcis ; mettre le lien Discord là où il est utile ; nouvelle invitation Discord sans expiration (l'ancienne est remplacée).
- **Fait** : manuel § 3.9 (lanceur `web3d_gui.py` : outils, fenêtre, champs à corriger, valeurs par défaut, raccourcis, essais), ligne dans le tableau du § 2, § 7.50, ligne « Ajouts de la 1.7 » de l'annexe, en français et en anglais ; `PROCEDURES_SIMPLES.md` § 11 (français et anglais) ; `INDEX.md` : deux lignes (fenêtre et raccourcis, poser une question) ; `README.md` et `README.fr.md` : ligne `web3d_gui.py` du tableau des fichiers fabriqués et nouveau lien Discord ; `VUE_ENSEMBLE.md` et `OVERVIEW.md` : version 1.7.21, `web3d_gui.py`, essais, lien Discord ; `HISTORIQUE.md` et `HISTORY.md` : lignes des lots 1.7.13 à 1.7.21 ; nouvelle image `docs/images/raccourcis.png` (capture de Klaatou : les sept raccourcis sur le bureau Windows).
- **Non fait** : le lien Discord dans la fenêtre Aide de la page (changement de code, à décider) ; `REPRISE.md` (livré à la reprise).

### 08/11/2026 : lien vers le serveur Discord dans les README (lot 1.7.20)

- **Demande de Klaatou** : un lien vers son serveur Discord dans le dépôt.
- **Fait** : une ligne sous le lien de la démo, en tête de `README.md` et de `README.fr.md` (« Questions, aide, nouvelles : rejoindre le serveur Discord »). Le lien est une invitation Discord publique ; elle n'a pas pu être ouverte ici : si l'invitation expire, le lien cesse de marcher (Discord permet de créer une invitation qui n'expire jamais).

### 08/11/2026 : raccourcis avec l'icône du projet, et `textes_outils` qui ne bloque plus dans une console (lot 1.7.19)

- **Demande de Klaatou** : les raccourcis créés par `--shortcuts` (1.7.18) montrent l'icône de Python ; ils doivent avoir l'icône du projet.
- **Fait** : `$s.IconLocation` pointe vers `favicon.ico` (à côté de `web3d_gui.py` dans `dist/`, copié par `build.py`, sinon dans `src/`) : c'est exactement l'image 64 x 64 de l'icône « Réalisé avec Web_3d » (`src/credit.png`), dans un fichier `.ico` de quatre tailles (16, 32, 48, 64). Sans ce fichier, les raccourcis gardent l'icône de Python et le script le dit. `--dry-run` indique l'icône retenue. Pour les raccourcis déjà créés : relancer `--shortcuts` les remplace.
- **Test** : `tests/gui.py` : l'icône est posée avant `Save` quand elle existe, et seulement dans ce cas ; `--dry-run` la nomme. **Non testé** : l'affichage de l'icône sous Windows (cache d'icônes de l'explorateur).
- **Constat de Klaatou** : `tests/textes_outils.py` s'arrêtait sous Windows par `TimeoutExpired` (60 s) sur `glb2tiles.py --help`, deux fois de suite. **Cause** : à la fin de `glb2tiles.py` (et de `oar2glb.py`), l'outil attend Entrée (« Entrée pour fermer ») quand l'entrée standard est une console et que `--nopause` n'est pas donné, **même après `--help`** (`glb2tiles.py` ligne 2249 : le `SystemExit` de `--help` est rattrapé, puis la pause). Le test lançait l'outil sans fermer son entrée : il héritait de la console de Klaatou. Dans le bac à sable l'entrée n'est pas une console, d'où des tests verts. **Reproduit** ici avec un pseudo-terminal comme entrée : `glb2tiles.py --help` et `oar2glb.py --help` ne finissent pas ; avec `--nopause` ou une entrée fermée, ils finissent en 0,1 s ; `extraire_batiments.py`, `iar2oar.py`, `diag_carte.py`, `glb2html.py` et `web3d_gui.py` n'ont pas ce défaut.
- **Fait** : `tests/textes_outils.py` lance les outils avec l'entrée fermée (`stdin=subprocess.DEVNULL`) ; les autres tests qui lancent ces deux outils ferment déjà l'entrée (`tools_lang.py`, `v37.py`) ou passent `--nopause`. Les outils ne sont pas modifiés (la pause est voulue pour les fenêtres ouvertes par double-clic).

### 08/11/2026 : `web3d_gui.py` : raccourcis Windows (lot 1.7.18)

- **Demande de Klaatou** : des raccourcis pour lancer l'interface, depuis le bureau ou ailleurs.
- **Fait** : `python web3d_gui.py --shortcuts` crée sept raccourcis (`.lnk`) : « Web_3d - lanceur » (la fenêtre) et un par outil (`--tool NOM`). Ils lancent `pythonw.exe`, donc sans fenêtre console noire ; le programme est celui qui a exécuté le script (si Python est déplacé ou réinstallé, relancer `--shortcuts`). `--dry-run` montre le plan sans rien écrire ni supprimer ; `--remove-shortcuts` supprime ceux-là seulement ; `--shortcuts-folder DOSSIER` choisit un autre dossier ; sans dossier, le bureau est demandé à PowerShell (une redirection OneDrive est suivie). La création passe par un script PowerShell écrit en UTF-8 avec BOM (accents dans les chemins) et lancé avec `-ExecutionPolicy Bypass` pour ce seul appel. Textes français et anglais (`py.gui.*`).
- **Test** : `tests/gui.py` : plan des raccourcis (un pour la fenêtre, un par outil), script PowerShell (apostrophe doublée, arguments entre guillemets), `--dry-run` (rien écrit), refus clair hors Windows, suppression (seuls les raccourcis de `web3d_gui.py` partent). Deux fautes introduites volontairement (apostrophe non doublée ; suppression de tout `.lnk`) sont détectées.
- **Non testé** : la création réelle des `.lnk` (Windows seulement), la détection du bureau, le comportement quand une stratégie de groupe interdit PowerShell. **Non fait** : Linux et macOS.

### 08/11/2026 : `web3d_gui.py` : tous les outils (lot 1.7.17)

- **Demande de Klaatou** : étendre le lanceur graphique aux autres outils ; constat de Klaatou : `--spectate` et `-o` n'affichaient aucune valeur par défaut.
- **Fait** : une liste « Outil » en haut de la fenêtre : `glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte` (les options de chacun sont lues dans l'outil, aucun outil n'est modifié) ; `--tool NOM` ouvre la fenêtre sur un outil (utile pour un raccourci). Option répétable (`--exclude`, `--group`) : un champ de plusieurs lignes, une ligne = une répétition de l'option. Boutons Fichier… et Dossier… aussi pour les arguments `oar`, `glb` et `iar`. Le changement d'outil est refusé pendant qu'un outil tourne.
- **Défaut décrit dans l'aide** : quand une option n'a pas de valeur par défaut chiffrée mais que son texte d'aide en parle, la ligne affiche « défaut : voir l'aide » (au lieu de rien) et le panneau d'aide dit « voir le texte ci-dessus ». Cas : `--spectate` (actif dès qu'une `--presence-url` est donnée) et `-o` (« <nom> - Offline.html » à côté du `.glb`, et non le dossier de lancement).
- **Test** : `tests/gui.py` : pour chacun des 6 outils, chaque option, seule, donne une ligne acceptée par le vrai parseur de l'outil ; option répétable ; changement d'outil ; défaut décrit dans l'aide. Une faute introduite volontairement (seule la première ligne répétée) est détectée.
- **Limites** : lire les options de `oar2glb.py` écrit son journal `oar2glb.log` à côté de l'outil (comportement de cet outil, déjà vrai pour `gen_reference.py`) ; `presence_server.py` n'est pas dans la liste (serveur qui reste lancé). **Non testé** : sous Windows.

### 08/11/2026 : `tools_lang` : contrôle « langue du système inconnue » ignoré sous Windows (lot 1.7.16)

- **Constat de Klaatou** : sous Windows en français, `tests/tools_lang.py` échoue sur « langue du système inconnue : anglais » (1 échec) ; les autres tests passent.
- **Cause** : `i18n_py.py` (`i18n_system_lang`) retombe sur la langue d'interface de Windows quand `LANG` ne donne aucune langue connue ; sur un Windows en français, l'aide sort donc en français. Ce repli existe depuis la v36, et `dist/glb2html.py` n'a pas changé dans le lot 1.7.14. Non reproduit ici : Linux n'a pas ce repli.
- **Fait** : le test ignore ce seul contrôle (ligne `[IGNORE]`) quand il tourne sous Windows et que la langue d'interface de Windows est le français ou l'anglais ; ailleurs il est inchangé. Aucun fichier de `dist/` ne change.
- **Non testé** : sous Windows ; la branche Windows a été essayée ici avec un faux `ctypes`.

### 08/11/2026 : nom du testeur macOS dans les documents (lot 1.7.15)

- **Demande de Klaatou** : mettre le nom du testeur macOS dans la documentation. **Accord** : NightshadeCeres l'a donné sur le fil de discussion de la démo (« of course »), vu par Klaatou le 08/11/2026.
- **Fait** : le nom apparaît dans `README.md` et `README.fr.md` (avec un lien vers son profil), dans le manuel (Firefox, français et anglais), dans la vue d'ensemble (français et anglais) et dans l'entrée du 07/11/2026 de ce fichier. Les notes de la 1.7.0 restent anonymes : elles sont alignées sur la description déjà publiée.
- **Exception à la règle 25** (aucun nom personnel dans le dépôt public) : seulement pour cette personne, avec son accord explicite.

### 08/11/2026 : lanceur graphique `web3d_gui.py` pour `glb2html.py` (lot 1.7.14)

- **Demande de Klaatou** : une interface graphique pour les outils, d'abord pour `glb2html.py`, avec l'aide des options ; pas de prévisualisation 3D.
- **Fait** : nouvel outil `tools/web3d_gui.py` (fabriqué dans `dist\\`, `tkinter` seulement, aucune autre dépendance). Une ligne par option de `glb2html.py` (70), lues dans l'outil lui-même par la technique de `gen_reference.py` : `glb2html.py` n'est pas modifié. L'aide de l'option s'affiche au survol et à l'entrée dans le champ ; filtre de recherche ; cases à cocher ; oui/non pour les options `--x` / `--no-x` ; listes pour les choix ; boutons Fichier… et Dossier… ; case « option seule » pour les options à valeur facultative ; virgule décimale acceptée ; valeur négative écrite `--option=-5` ; champ illisible marqué d'un « ! » (jamais par la couleur seule) et lancement refusé avec le message ; ligne de commande affichée et copiable ; bouton Lancer (Ctrl+Entrée) qui exécute l'outil et montre sa sortie ; bouton Arrêter. Textes français et anglais (`py.gui.*`). `build.py`, `gen_reference.py` et les tests `marque`, `textes_outils` et `tools_lang` connaissent le nouvel outil.
- **Test** : nouveau `tests/gui.py`. Sans fenêtre : les 70 options, une par une, donnent une ligne que le vrai parseur de `glb2html.py` accepte ; construction de la ligne ; vérification des champs. Avec écran (`xvfb-run`) : fenêtre, commande, filtre, aide, lancement réel de l'outil. Deux fautes introduites volontairement (oui/non inversé, virgule décimale gardée) sont détectées.
- **Non testé** : sous Windows (fenêtre, sélecteurs de fichier, presse-papiers, absence de fenêtre console) et sous macOS ; les sélecteurs de fichier ne sont pas ouverts par le test.
- **Non fait** : manuel, procédures et README (règle 16, à la validation) ; les autres outils (une ligne dans `OUTILS` pour chacun) ; prévisualisation 3D.

### 08/11/2026 : tests `v37` et `v32` : attendre la condition, pas une durée (lot 1.7.13)

- **Demande de Klaatou** : revoir les tests instables.
- **Cause** : `v37` lisait la boussole 250 ou 300 ms après un changement de cap, alors que la page la met à jour toutes les 100 ms (`compassTick`, `setInterval`) ; `v32` attendait 500 ms puis lisait la ligne des tuiles du viewer, remplie par `afterLoadTiles`, qui s'exécute après la fin de `loadTiles`. Sur un processeur lent (bac à sable à un seul cœur), la lecture arrivait avant la mise à jour : `v37` échouait sur « NE 45° » et `v32` sur deux contrôles, **même lancés seuls**.
- **Fait** : les pauses fixes deviennent des attentes de la condition (10 s au plus pour la boussole, assistant `attendre_js` dans `tests/v37.py` ; `wait_for_function` dans `tests/v32.py`) ; toutes les lectures de la boussole de `v37` qui suivaient une pause fixe sont corrigées (cap de la vue globale, N 0°, les cinq caps, case décochée, rotation, anglais). Le contrôle qui suit dit toujours si la condition est vraie : un vrai défaut échoue encore. Aucun fichier de `dist\\` ne change.
- **Mesuré** (bac à sable, Chromium, un cœur) : avant, `v37` et `v32` échouaient seuls ; après, ils passent. `v35`, `v36` et `v41` passent seuls et avec le processeur saturé par deux boucles : leur instabilité n'a pas été reproduite, ils ne sont pas modifiés. `image_dossier` échoue seul sur `main` : Chromium s'arrête (trace `int3` dans `chrome-headless-shell`) à l'ouverture de la seconde page du même contexte, aussi quand la première n'est pas fermée avant ; cause non élucidée, test non modifié.

### 08/11/2026 : documents à jour (lot 1.7.12)

- **Demande de Klaatou** : « il faut qu'on soit à jour » (règle 16, documents en retard).
- **Fait** : `diag_carte.py` : nouveau § 9.22 du manuel (français et anglais), ligne du tableau du § 2, `--lang` au § 7.50, étape 4 de `PROCEDURES.md` § 7 et paragraphe de `PROCEDURES_SIMPLES.md` § 4 ; images du README : nouveau § 6 de `DEVELOPPEMENT.md` / `DEVELOPMENT.md` (SVG dessinés à la main, `tests/readme_liens.py`) ; `INDEX.md` : deux lignes ajoutées ; les mentions « non testé » de `extraire_batiments.py` (§ 3.7) et d'`iar2oar.py` (§ 3.8) deviennent « essayé par Klaatou » (constat de Klaatou le 08/11/2026) ; GIF animés : vérifiés par Klaatou sous Windows et sous Firefox (§ 5.11) ; `VUE_ENSEMBLE.md` et `OVERVIEW.md` remis à l'état du 08/11/2026 (version, outils d'extraction et de diagnostic, essais, reste à faire) ; annexe du manuel (§ 13 : ligne « Ajouts de la 1.7 » et § 13.3) ; `HISTORIQUE.md` et `HISTORY.md` : lignes des lots 1.7.2 à 1.7.12.
- **Non fait** : `REPRISE.md` (livré seulement à la reprise, règle 23) ; aucun fichier de `dist\` ni `VERSIONS.json` ne change.

### 08/11/2026 : `REPRISE.md` mis à jour pour la reprise dans une nouvelle conversation

- **Demande de Klaatou** : reprise après 9 lots dans la même conversation (règle 22).
- **Fait** : état au 08/11/2026 (`VERSION` 1.7.11, numéro de chaque fichier fabriqué dont `diag_carte.py` 1.7.7) ; nouveau paragraphe des lots 1.7.2 à 1.7.11 avec la décision sur les noms français et les notes du bac à sable ; § 6.1 « À faire et à rappeler » remis à jour (tests corrigés, GIF vérifié sous Windows et Firefox, sujet convoar à reprendre, documents en retard) ; les trois renvois à `CLOUD_RAPPORT.md` disent où le retrouver dans l'historique git. Mise à jour par passages (le fichier fait 111 Ko), pas en entier. Aucun fichier de `dist\\` ne change.

### 08/11/2026 : README (fr et en) : schémas SVG corrigés, arbre du site en explorateur de fichiers

- **Demande de Klaatou** : un arbre du site plus proche de ce qu'on voit dans l'explorateur, avec `aide.html` et les fichiers `about` ; prise en compte des remarques d'un relecteur sur le schéma.
- **Fait** : `docs/images/site.en.svg` et `site.fr.svg` remplacent l'arbre en texte (fenêtre d'explorateur : chevrons, icônes de dossier et de fichier par type, colonnes « Nom » et « Rôle », accolade « une région » ; `aide.html` à la racine, `NOM.about.fr.txt` et `NOM.about.en.txt` dans le dossier de la région, d'après le manuel). Schéma « Comment ça marche » corrigé : entrée directe d'un `.glb` sans OAR, `NOM.tiles.json` ajouté aux tuiles (c'est lui que lit `glb2html.py --tiles`), étiquettes « GLB ou tuiles » sur les flèches vers le viewer et vers `glb2html.py`, étapes `3a` et `3b` séparées par « OU » avec les fichiers de réglages repris, viewer « exporte la page (sauf en tuiles) », cadre « Le modèle » en trait plein (le pointillé ne désigne plus que le facultatif). Aucun fichier de `dist\\` ne change.

### 08/11/2026 : README (fr et en) : le schéma « Comment ça marche » devient une image SVG

- **Demande de Klaatou** : un schéma plus lisible que le dessin en texte, et exact sur le viewer, qui exporte aussi la page.
- **Fait** : `docs/images/fonctionnement.en.svg` et `fonctionnement.fr.svg` (dessinés à la main, texte SVG modifiable ; fond blanc donc lisible en mode sombre ; rien n'est porté par la couleur seule : contour épais pour un outil, pointillés pour le facultatif, étapes numérotées, légende). Le schéma montre le modèle (GLB, tuiles facultatives), les deux façons de faire l'étape 3 (viewer interactif qui exporte la page ; `glb2html.py` en ligne de commande, indispensable pour une région en tuiles), la page et le serveur de présence facultatif. Le paragraphe sous le schéma est corrigé : le viewer ne fait pas que préparer, il exporte la page ; pour une région en tuiles il ne place que les zones. L'arbre d'un site reste en texte. Le test `tests/readme_liens.py` contrôle que les deux images existent. Rendu vérifié dans Chromium seulement, pas sur GitHub. Aucun fichier de `dist\` ne change.

### 08/11/2026 : README (fr et en) : schéma de la chaîne d'outils et arbre d'un site

- **Demande de Klaatou** : montrer l'organisation des outils et celle d'un site (coquille à la racine, un dossier par région).
- **Fait** : section « Comment ça marche » (OAR, `oar2glb.py`, GLB, `glb2tiles.py` pour les régions énormes, viewer pour les réglages et les zones, `glb2html.py`, page ; le serveur de présence est un programme à part auquel la page se connecte) ; arbre d'un site dans la section « Un site : une coquille, un dossier par région » (`index.html`, `carte.html`, `regions.json`, `default.json`, `lib/`, un dossier par région avec `NOM.glb` ou les fichiers de tuiles, `NOM.config.json`, `NOM.zones.json`, `medias/`), en texte simple, sans couleur, avec légendes en français et en anglais. Disposition relue dans le manuel § 6.2, § 6.7 et dans la section sur les zones image (dossier `medias` à côté du `.glb`). Aucun fichier de `dist\` ne change.

### 08/11/2026 : `diag_carte.py` entre dans le dépôt (tools, dist, messages fr/en, `--lang`, `--version`)

- **Demande de Klaatou** : intégrer l'outil de diagnostic de la carte, qui traînait à la racine du dépôt sans être cité nulle part.
- **Fait** : `diag_carte.py` passe de la racine à `tools/` (même mécanisme que `extraire_batiments.py` : ligne `MARK`, version, textes français et anglais dans `src/i18n`, `--lang`, `--version`, aide traduite), fabriqué dans `dist/` par `build.py` ; mêmes diagnostics et mêmes codes de sortie qu'avant (0 serveur bon, 1 injoignable, 2 ancien serveur, 3 aucun pseudo avec la clé, 4 origine refusée) ; l'exemple d'origine utilise `https://VOTRE-SITE` au lieu d'une adresse réelle ; ajouté à `build.py`, `gen_reference.py` (`REFERENCE_OPTIONS.md` régénéré), `tests/marque.py`, `tests/textes_outils.py`, `tests/tools_lang.py` et au tableau des fichiers des deux README ; nouveau test `tests/diag_carte.py` (faux serveur de présence : cas bon, ancien serveur, aucune clé, personne en ligne, injoignable, origine refusée, aide et version en français et en anglais). README anglais : les noms français `carte.html`, `lancer-*` et `renommer-*` sont traduits à leur première mention.
- **Défaut corrigé au passage** : l'ancien script décidait « origine refusée » d'après les chiffres du message d'erreur (`403` ou `4003`) ; un serveur injoignable dont le numéro de port contient `403` (par exemple 54003) était donc pris pour un refus d'origine. Le refus est maintenant reconnu par la réponse HTTP 403 ou la fermeture 4003, jamais par le texte ; le test essaie un port en `403`.
- **À compléter à la validation (règle 16)** : manuel et procédures (français et anglais) ne parlent pas encore de `diag_carte.py`.

### 08/11/2026 : README (fr et en) : fonctions, deux sortes de page, contenu des paquets, mise à jour

- **Demande de Klaatou** : présenter au néophyte ce que fait web_3d, la différence entre page autonome et page avec coquille, ce que contient un paquet et ce qui demande un serveur.
- **Fait** : phrase du GLB corrigée (c'est la page web_3d qui l'affiche, dans un navigateur ordinaire) ; nouvelles sections « Ce que l'on peut faire », « Deux sortes de page » (la page autonome se partage en un seul fichier, avec ses limites : zones image depuis le disque, pas d'export autonome en tuiles), « Paquets prêts à l'emploi » ; seul le serveur de présence demande autre chose qu'un hébergement web de base ; contenu d'un paquet (`site/` se publie, `presence/` jamais sur un hébergement web, lanceurs `.bat` Windows, `.sh` Linux, `.command` macOS) ; essayer chez soi et publier présentés comme deux choses séparées ; mise à jour : `aide.html` recopié seulement s'il n'a pas été adapté ; viewer en région en tuiles : zones seulement, plus la ligne de commande écrite ; phrase fausse corrigée (« les fichiers de `dist/` ne sont pas versionnés ») ; dernière étiquette `v49` retirée. Aucun fichier de `dist\` ne change.

### 08/11/2026 : README (fr et en) : présentation en tête, glossaire, étiquettes de version retirées

- **Demande de Klaatou** : un README plus léger à l'entrée, dans les deux langues, sans toucher au reste.
- **Fait** : le paragraphe qui dit ce qu'est web_3d passe juste après le lien de la démo, suivi de trois lignes de glossaire (OAR, GLB, tuiles) ; les étiquettes `vNN` du texte (tableau des fichiers, carte, fenêtres, commandes, rendu léger, journal des visites, hébergement) sont retirées, elles restent dans le CHANGELOG et l'historique ; la liste des tests `v23.py` à `v51.py` est conservée (ce sont des noms de fichiers). Aucun fichier de `dist\` ne change.

### 08/11/2026 : nouveau test `tests/readme_liens.py` : liens et images locaux des documents

- **Cause** : le GIF de démonstration du README (`docs/images/PalmIsland_demo.gif`) avait été supprimé du dépôt le 07/11/2026 (commit `74fe691`, balayé par un `git add -A`) sans que rien ne le signale ; le README n'affichait plus l'image.
- **Correctif** : le test vérifie que chaque image et chaque lien relatif de `README.md`, `README.fr.md` et de `docs/**/*.md` pointe vers un fichier existant ; il ignore les liens http(s), les ancres et les blocs de code. Essai dans les deux sens : GIF présent, le test passe ; GIF retiré, il échoue sur les deux README. Aucun fichier de `dist\` ne change.

### 08/11/2026 : `tests/image_zone.py` : message `file://` de Chromium ignoré

- **Cause** : ouverte depuis le disque, la page demande les images par `fetch`, que le navigateur refuse ; la page gère le refus (`.catch`, aucune erreur JavaScript : `pageerror` reste vide), mais Chromium écrit lui-même dans la console « URL scheme 'file' is not supported ». Le filtre du test ne connaissait que « Failed to load resource » et « blocked by CORS ».
- **Correctif** : ce message du navigateur est ajouté au filtre ; une vraie erreur de la page (`pageerror`) fait toujours échouer le test. Aucun fichier de `dist\` ne change.

### 08/11/2026 : `tests/marque.py` : cinq fichiers à marque, `--version` en français

- **Cause 1** : `--version` suit la langue du système (« fingerprint » en anglais) alors que le test cherche « empreinte » ; le test passe maintenant `--lang fr`.
- **Cause 2** : `extraire_batiments.py` et `iar2oar.py` portent une ligne `MARK` depuis les lots 1.6.3 et 1.6.4, mais le test les traitait encore comme des fichiers sans marque ; la liste des fichiers marqués (une constante `MARQUES`) en compte cinq.
- Aucun fichier de `dist\` ne change. Le test n'avait pas été corrigé avant ce lot (échecs déjà présents sur `main`).

### 07/11/2026 : notes de la release 1.7.0 alignées sur la description publiée

- **Demande de Klaatou** : le `CHANGELOG.md` reprend la description qu'il a publiée sur GitHub pour la 1.7.0 (listes, anglais puis français, avertissement « ne pas dézipper par-dessus », piège de l'ordre des extensions, précaution pour `aide.html`). **Fait** : le bloc « Notes de la release GitHub » de la 1.7.0 est remplacé par ce texte, en citation. **Une seule différence, signalée** : la puce « `carte.html` is published with the site » / « inclus dans la publication du site » laissait croire à une nouveauté de la 1.7.0, alors que la carte est dans les paquets depuis la v1.5.0 (`regions.json` et `vignette.jpg` y sont dans l'étiquette `v1.5.0`) ; ce qui est nouveau, c'est que les `README.txt` des paquets le disent. La puce est reformulée ainsi ici (et dans la puce « Publication » de la même entrée) ; la description de la release sur GitHub peut être corrigée de la même façon, en une ligne par langue. `VERSION` passe de `1.7.0` à `1.7.1` (compteur de lots ; pas une publication).

## 1.7.0 (07/11/2026)

### 07/11/2026 : publication 1.7.0 : scripts dans le dépôt, icône et logo, GIF animés, documentation réorganisée

- **Publication** : la 1.7.0 (07/11/2026) réunit les lots 1.6.1 à 1.6.19 (décrits plus bas, sous cette même rubrique). Nouveautés depuis la 1.6.0 : **(1)** `extraire_batiments.py` et `iar2oar.py` entrent dans le dépôt (messages français et anglais, `--lang`, noms d'options anglais avec les anciens noms français acceptés, cache dans le dossier courant) ; **(2)** documentation : `INDEX.md`, référence des fichiers JSON à part (`REFERENCE_JSON.md`), procédure de mise à jour d'un paquet déjà publié, avertissements « ne pas dézipper par-dessus » ; **(3)** icône « Réalisé avec Web_3d » en bas à droite de la page et de la carte, et le logo comme icône d'onglet par défaut (`favicon.ico` d'exemple remplacé) ; **(4)** GIF animés sur les zones image (décodeur dans la page) ; **(5)** fenêtre État : « Version : page … · configuration … », et « Copier le diagnostic » : ligne « Animations GIF » ; **(6)** paquets : cibles d'image sans extension (toute image), les `README.txt` des paquets disent que `carte.html` se publie avec le site (elle y est depuis la 1.5.0) ; **(7)** `REFERENCE_OPTIONS.md` régénéré, `--map-names` décrite. Retour d'un testeur : lanceur macOS et affichage de la région sous macOS Ventura 13.7.8 avec Firefox 159.0.1. **Mise à jour d'un paquet déjà publié** : copier `index.html` et `carte.html` (et `favicon.ico` si l'on n'a pas le sien), ne jamais dézipper par-dessus (`PROCEDURES_SIMPLES.md` § 10). `VERSION` passe de `1.6.19` à `1.7.0` ; aucun fichier fabriqué ne change à la publication (chacun garde le numéro de son dernier lot).

- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py`), telles que Klaatou les a publiées le 07/11/2026 (anglais, puis français), sauf la puce sur `carte.html`, reformulée ici parce que la carte est dans les paquets depuis la 1.5.0 :
  
  > Already have one of these packages? Do not unzip over your folder: it would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  > 
  > **Release** 1.7.0. New:
  > 
  > - animated GIFs on image zones (the page decodes the GIF itself, animates only the planes you can see, and keeps the first frame when the system asks for less motion);
  > - the Status window shows "Version: page … · configuration …" and "Copy diagnostics" gives an "Animated GIFs" line;
  > - the packages' image zones now use targets without extension, so any image type (jpg, jpeg, png, webp, gif, avif <- note that this is the order in which the image is searched for; if the target exists as both a .jpg and a .gif, the .jpg version will be displayed!) can be dropped in `medias/` under the same number;
  > - the packages' `README.txt` files now explain that `carte.html` is published with the site (it has been in the packages since 1.5.0): only the thumbnail and the name need adapting;
  > - `extraire_batiments.py` (one GLB per object group of an OAR) and `iar2oar.py` (OpenSim inventory archive to a minimal OAR) join the repository, with French and English messages, `--lang`, English option names (the old French names are still accepted);
  > - documentation: `INDEX.md`, the JSON reference as a separate document, the procedure to update a package that is already published, `REFERENCE_OPTIONS.md` regenerated;
  > - a small "Made with Web_3d" icon (the Web_3d logo) at the bottom right of the page and of the map, with a bubble linking to the repository; the logo is also the default tab icon (sample `favicon.ico` replaced).
  > 
  > **Upgrading a package**: copy `index.html` and `carte.html` and `aide.html` (be careful if you have customized your aide.html file!) from the new zip (and `favicon.ico` if you have not placed your own); do not unzip over your folder.
  > 
  > Reported by a tester: the macOS launcher and the region display work on macOS Ventura 13.7.8 with Firefox 159.0.1. Not tried: Safari, Firefox on Windows, GIF animation outside Chromium.
  > 
  > ---
  > 
  > Vous possédez déjà l'un de ces paquets ? Ne décompressez pas le contenu par-dessus votre dossier existant : cela écraserait vos fichiers de configuration, vos zones et vos images. Consultez la section 10 du fichier `docs/fr/PROCEDURES_SIMPLES.md`.
  > 
  > Version 1.7.0. Nouveautés :
  > 
  > - Les zones d'image prennent désormais en charge les GIF animés (la page décode elle-même le GIF, n'anime que les plans visibles et conserve la première image si le système demande une réduction des mouvements) ;
  > - La fenêtre « État » affiche désormais « Version : page … · configuration … », et la fonction « Copier le diagnostic » inclut une ligne « Animations GIF » ;
  > - Les zones d'image des paquets utilisent désormais des cibles sans extension, ce qui permet d'y placer n'importe quel type d'image (jpg, jpeg, png, webp, gif, avif <- attention : c'est l'ordre de recherche de l'image ; si la cible existe en .jpg ET en .gif, c'est le .jpg qui sera affiché !) dans le répertoire `medias/` en conservant le même numéro ;
  > - Les `README.txt` des paquets expliquent maintenant que `carte.html` se publie avec le site (elle est dans les paquets depuis la 1.5.0) : il suffit d'adapter la vignette et le nom ;
  > - Les scripts `extraire_batiments.py` (un fichier GLB par groupe d'objets d'un fichier OAR) et `iar2oar.py` (une archive d'inventaire OpenSim en un fichier OAR minimal) ont été ajoutés au dépôt ; ils proposent des messages en français et en anglais, une option `--lang`, ainsi que des noms d'options en anglais (les anciens noms en français restent toutefois acceptés) ;
  > - Côté documentation : ajout de `INDEX.md`, la référence JSON est désormais traitée dans un document séparé, une procédure de mise à jour pour les paquets déjà publiés a été ajoutée, et `REFERENCE_OPTIONS.md` a été régénéré ;
  > - Une petite icône « Made with Web_3d » (le logo Web_3d) apparaît en bas à droite de la page et de la carte, avec une bulle renvoyant vers le dépôt ; ce logo sert aussi d'icône par défaut pour l'onglet du navigateur (il remplace l'ancien `favicon.ico` de démonstration).
  > 
  > Mise à jour d'un paquet : copiez les fichiers `index.html` et `carte.html` et `aide.html` (attention si vous avez personnalisé votre aide.html !) depuis la nouvelle archive (ainsi que `favicon.ico`, si vous n'avez pas défini le vôtre) ; ne décompressez pas l'archive directement par-dessus votre dossier existant.
  > 
  > Signalé par un testeur : le lanceur macOS et l'affichage de la région fonctionnent sous macOS Ventura 13.7.8 avec Firefox 159.0.1. Non testés : Safari, Firefox sous Windows, ainsi que l'animation des GIF en dehors de l'environnement Chromium.

### 07/11/2026 : `--map-names` décrite ; `REFERENCE_OPTIONS.md` régénéré

- **Constaté** (`tests/doc_options.py`, 2 échecs déjà présents depuis avant le 06/11/2026) : (1) « `presence_server` `--map-names` : description absente (fr) » ; (2) « `REFERENCE_OPTIONS.md` est à jour » échoue. **Cause lue** : `--map-names` est une ancienne option (1.3.1), conservée pour avertir qu'elle n'a plus d'effet (les pseudos de la carte sont protégés par `--map-names-key`), déclarée avec `help=argparse.SUPPRESS` : cachée de l'aide, donc sans description ; c'était la seule option cachée des outils. **Fait** : elle reçoit une description en français et en anglais (clé `py.presence.help.map_names` : « ancienne option (1.3.1), sans effet (un avertissement le dit) : utiliser --map-names-key SECRET »), donc elle apparaît dans l'aide et dans `REFERENCE_OPTIONS.md` ; `src/presence_server.py` change (le fichier fabriqué reçoit le numéro de ce lot). **`REFERENCE_OPTIONS.md` régénéré** par `python gen_reference.py` après le build : il avait dérivé depuis le 30/10/2026 (la mention « (default: %(default)s) » restait dans la description des options `--walk`, `--names`, `--chat`, `--panel`, `--show-spawns`, `--compass`, `--fly`, `--sea`, `--anim`, `--retina`, `--light`, `--zone-cone` ; `--map-names-key` manquait). `VERSION` passe de `1.6.18` à `1.6.19`.

### 07/11/2026 : documents : icône, GIF, annexe du manuel, `favicon.ico`, renvoi mort

- **Demande de Klaatou** : mettre la documentation à jour (point fait le 07/11/2026 : 7 écarts constatés dans `main` 1.6.17). **Fait** : (1) manuel **§ 7.62** (fr et en) : l'icône « Réalisé avec Web_3d » (place, bulle, lien, tactile, image `src/credit.png` à remplacer puis `python build.py`, pas de réglage pour la retirer, essayé et non essayé) ; (2) **GIF animés** : une phrase dans `GUIDE.md` § 2 (fr et en), un paragraphe dans `README.txt` de `galerie-photos` (étape 4) et un point dans `galerie.html` § 1 (fr et en) : poser le GIF dans `medias/` et **changer la cible de la zone** (`"30.jpg"` devient `"30.gif"`), ce qui était le piège constaté ; (3) **`favicon.ico` dans la mise à jour d'un paquet** (constaté par Klaatou : l'onglet d'Edge gardait l'ancienne icône) : `PROCEDURES_SIMPLES` § 10, `README.txt` des deux paquets et manuel § 6.9 disent qu'un `favicon.ico` déjà posé à côté de la page reste préféré à l'icône incorporée (donc à recopier si on n'a pas le sien), et que les navigateurs gardent les icônes d'onglet en cache (comportement général, non essayé) ; (4) **annexe du manuel** (chapitre 13) : trois lignes ajoutées (1.4.8 à 1.4.13, 1.5.0 à 1.5.4, 1.6.0 à 1.6.17) ; (5) `VUE_ENSEMBLE` / `OVERVIEW` : « non essayé » complété (GIF sous Firefox, Safari et Windows ; icône sous Windows, Firefox, Safari et écran tactile réel) ; (6) renvoi mort « manuel § 38 » de `CREATEURS.md` et `CREATORS.md` remplacé par § 6.10. (7) **`tests/paquets.py` rouge sur `main` depuis le commit `74fe691`** : ce commit a retiré les extensions des cibles des zones image des deux paquets (`"1.jpg"` devient `"1"`, `"aide.jpg"` devient `"aide"`, `"hop.jpg"` devient `"hop"`, dans `galerie.zones.json` et `region.zones.json`) ; 6 échecs (image `zhop`, fichier de chaque zone dans `medias`, zone d'aide, pour chaque paquet). Une cible sans extension fait chercher à la page `jpg`, `jpeg`, `png`, `webp`, `gif` puis `avif`, donc un GIF posé sous le même numéro marche sans toucher au JSON (à condition de retirer le `.jpg`). **Le test suit la page** (une cible sans extension est résolue comme elle, une cible avec extension désigne ce fichier : les deux formes passent) ; les textes sur le GIF disent les deux cas. **Pas fait** : `REPRISE.md` (en retard sur `main`, à livrer à la reprise : règle 23) ; `REFERENCE_OPTIONS.md` et la description de `--map-names` (`doc_options` : 2 échecs déjà présents, un petit lot à part). Aucun code ni fichier de `dist\\` modifié. `VERSION` passe de `1.6.17` à `1.6.18`.

### 07/11/2026 : la fenêtre État affiche la version de la page (`index.html`)

- **Demande de Klaatou** : afficher la version d'`index.html` dans les informations. **Constat (lu dans `src/template.html`)** : la fenêtre **Aide** affichait en fin de ligne « glb2html {version} », mais ce numéro était la clé `version` de `NOM.config.json` (`C.version`), figée à la préparation de la région : il restait « 1.1.1 » après le remplacement d'`index.html`, d'où la confusion. **Fait** : (1) la fenêtre **État** (touche I) a une ligne **« Version : page X · configuration Y »** : X est le numéro de la page (`__CORE_VERSION__` : celui d'`index.html` pour un site à coquille, de `glb2html.py` pour une page autonome), Y la clé `version` de la configuration ; elle passe dans « Copier le diagnostic » (qui en avait déjà la substance dans sa ligne « Version ») ; (2) la fenêtre **Aide** n'affiche plus de version (clé `page.feat` : le terme « glb2html {5} » est retiré, fr et en) ; (3) `tests/version_page.py` (nouveau) : les deux lignes, en français et en anglais, avec la version lue dans `VERSIONS.json` ; (4) manuel § 7.53, procédures simples § 10 et `README.txt` des deux paquets (la phrase sur « le numéro affiché » corrigée). `dist\\` : `glb2html.py`, `index.html` et `glb-viewer.html` changent. `VERSION` passe de `1.6.16` à `1.6.17`.

### 07/11/2026 : « Copier le diagnostic » : ligne « Animations GIF »

- **Constaté par Klaatou** (sa galerie, `index.html` du build 1.6.15 copié) : le GIF s'affiche mais ne s'anime pas, et la fenêtre d'aide indique toujours « glb2html 1.1.1 (31/10/2026) ». **Lu dans le code** : ce numéro est la clé `version` de `NOM.config.json` (`C.version`, `src/template.html`), écrite à la préparation du paquet : il ne dit rien de la version de la page (le diagnostic donne les deux : version de la page, puis « version de la configuration »). Causes possibles de l'absence d'animation, dans l'ordre : ancien `index.html` encore servi (cache) ; **réglage de Windows « effets d'animation » désactivé, que le navigateur transmet comme `prefers-reduced-motion: reduce` et qui laisse, voulu, le GIF sur sa première image** ; plan trop petit à l'écran (moins de 8 px). **Fait** : une ligne **« Animations GIF »** dans « Copier le diagnostic », quand la page a des zones image : nombre de GIF décodés (`animInfo().planes`), nombre de changements d'image (`ticks`) et « mouvement réduit demandé par le système : oui/non » (clés `core.diag.anim`, fr et en). `imageDiag()` n'est pas modifié (`tests/image_diag.py` compare ses objets). `tests/gif_anim.py` : deux contrôles de plus (la page d'essai passe en `fr-FR`). Manuel § 5.11 (fr et en). `dist\\` : `glb2html.py`, `index.html` et `glb-viewer.html` changent. `VERSION` passe de `1.6.15` à `1.6.16`.

### 07/11/2026 : GIF animés sur les zones image

- **Demande de Klaatou** : pouvoir mettre des GIF animés sur les zones image. **Constat (lu dans `src/core.js`, `imagePlane`)** : les GIF étaient déjà acceptés (`gif` est dans `imageExts`) mais s'affichaient figés : la texture vient d'un `THREE.TextureLoader`, qui envoie l'image à la carte graphique une seule fois, donc la première image seulement. **Essais avant d'écrire le code** (Chromium sous Linux) : renvoyer la texture depuis la balise `img` ne sert à rien : `drawImage` d'un GIF animé donne **toujours la première image**, même quand l'image est rattachée à la page et animée à l'écran (captures d'écran : elle alterne ; canevas : elle ne change pas) ; un GIF fait par PIL se comporte comme celui fait à la main. **Fait** : (1) **la page décode le GIF elle-même** : `gifLzw` (LZW), `decodeGif` (palettes globale et locale, transparence, modes de disposition 0 à 3, entrelacement, durées des images ; 100 ms si la durée est nulle ou de 10 ms) ; elle garde les images composées (64 Mo décodés au plus, sinon image fixe et avertissement de la console, clé `core.image.gifbig`) ; `gifAnime(u)` ne lit en entier que les fichiers qui commencent par `GIF8`, et seulement les adresses `blob:` et `data:` (les images lues par la page elle-même, y compris celles du `freshFetch`) ; (2) un GIF d'au moins deux images devient une `CanvasTexture` (sans mipmaps) et son plan est inscrit dans `animPlanes` ; un GIF d'une image et tout autre format suivent le chemin ordinaire ; un plan dont la zone a été reconstruite est retiré ; (3) `animTick`, appelée par la boucle de rendu, change l'image d'après l'horloge **au plus 15 fois par seconde**, pour les plans visibles dans le champ de la caméra, d'**au moins 8 pixels de large** à l'écran, **les 8 plus grands** à la fois, et demande alors un rendu ; hors de vue ou trop petit : aucun travail (un critère de distance a été essayé d'abord puis abandonné : la caméra par défaut est à 82 m du centre d'une région de 40 m) ; **si le système demande moins d'animations** (`prefers-reduced-motion`), rien ne bouge ; (4) `animInfo()` (planes, ticks) pour les tests ; (5) `tests/gif_anim.py` (nouveau, GIF d'essai de 1 pixel écrit à la main) et `tests/gif_decode.py` (nouveau, décodeur contre PIL) ; (6) manuel § 5.11 (fr et en). **Limites** : une image d'un autre site chargée sans CORS reste fixe (le fetch échoue) ; PNG animés et WebP animés non traités ; Firefox, Safari et Windows non essayés ; le décodeur est comparé pixel pour pixel à PIL par `tests/gif_decode.py` (6 GIF : bruit, dégradé de 256 couleurs entrelacé, grande image de 200 x 150, transparence avec dispositions 1, 2 et 3 ; essai sauté si Node ou Pillow manquent) mais les essais dans le navigateur n'utilisent qu'un GIF de 1 pixel ; un GIF visible redessine la scène jusqu'à 15 fois par seconde (consommation). `dist\\` : `glb2html.py`, `index.html`, `glb-viewer.html` changent (`carte.html` n'a pas de zone image). `VERSION` passe de `1.6.14` à `1.6.15`.

### 07/11/2026 : le logo devient l'icône par défaut des pages et le `favicon.ico` d'exemple

- **Demande de Klaatou** : passer le logo en favicon. **Fait** : (1) **`src/favicon.ico`** (copié par `build.py` dans `dist\\`, et dans les paquets par `fabriquer_paquets.py`) est remplacé par un ICO fait du logo, aux quatre tailles 16, 32, 48 et 64 px (14,5 Ko ; l'ancien, 8 Ko, portait « 3D » en blanc sur bleu) ; (2) **l'icône incorporée par défaut** des quatre pages (coquille et page autonome : `src/template.html` ; carte : `src/gen_tpl.py` ; éditeur : `src/viewer_tpl.html`) n'est plus un SVG « 3D » mais le même PNG que l'icône du coin (`src/credit.png`, jeton `__CREDIT_ICON__`), donc **une seule image** à remplacer pour changer le logo des pages et de l'icône ; (3) `tests/icone.py` attend maintenant un PNG incorporé (et aucun jeton resté) ; (4) manuel § 6.9 (fr et en). Le patch vérifie l'empreinte SHA-256 de l'ancien `favicon.ico` avant de le remplacer et en garde une copie dans `_bak\\`. `dist\\` : `glb2html.py`, `index.html`, `carte.html` et `glb-viewer.html` changent, plus `favicon.ico`. Les zips ne changent qu'à la prochaine publication ; un site qui a déjà posé son `favicon.ico` à côté de ses pages garde le sien. `VERSION` passe de `1.6.13` à `1.6.14`.

### 07/11/2026 : icône « Réalisé avec Web_3d » sur la page et sur la carte

- **Demande de Klaatou** : une icône qui mène au dépôt, tout en bas à droite, sous le chat, carrée et pas plus haute que les boutons, avec une bulle et le lien vers le dépôt ; visible en vue globale comme en promenade, et sur la carte ; sans possibilité de la désactiver pour l'instant. **Fait** : `#credit` (32 px, hauteur des boutons de la page : 33 px) dans `src/template.html` (donc la coquille `index.html` et la page autonome) et dans le gabarit de la carte (`src/gen_tpl.py`) ; lien vers `https://github.com/Klaatou/Web_3d` dans un nouvel onglet (`noopener`) ; bulle au survol et au focus clavier (clé `common.credit.tip`, français et anglais) ; **le chat remonte de 38 px** (`bottom: 50px`) pour passer au-dessus ; **sur écran tactile** la colonne de boutons `#tcol` remonte de 38 px et l'icône se cache quand la saisie du chat occupe le bas ; le texte de pied de page de la carte (lot 1.6.10) reste. **L'image est le logo de Klaatou** (cube transparent, « 3D » et promeneur ; PNG carré de 64 px tiré de son fichier, coins transparents) : `src/credit.png`, écrit par le patch, injecté à la fabrication dans la page et la carte (`build.py`, jeton `__CREDIT_ICON__`) ; **pour la changer, remplacer ce fichier et relancer `python build.py`**. **Pas dans** `glb-viewer.html` (l'éditeur). `tests/credit.py` (nouveau) : lien, image chargée, aucun jeton `__CREDIT_ICON__` resté dans `dist\`, forme, place, bulle (fr et en), chat au-dessus, promenade, tactile, carte. `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES` § 10 : `aide.html` à recopier seulement si elle n'a pas été modifiée. **À rappeler à Klaatou dans quelque temps, s'il n'en reparle pas** : une option pour désactiver l'icône (clé de configuration `credit`, comme les autres réglages de la page). `dist\` : `glb2html.py`, `index.html`, `carte.html` et `glb-viewer.html` changent ; `VERSION` passe de `1.6.12` à `1.6.13`.

### 07/11/2026 : avertissement au téléchargement des paquets : ne pas dézipper par-dessus un paquet déjà en place

- **Demande de Klaatou** : prévenir, au téléchargement, de ne pas décompresser un zip quand on a déjà le paquet. **Constat** : la procédure de mise à jour (§ 10) disait déjà de dézipper à part, mais rien n'était visible **avant** le téléchargement, et le zip contient la configuration, les zones et les 30 images (ou le modèle) d'exemple, qui écraseraient ceux du créateur. **Fait** : un paragraphe en gras dans `README.md` et `README.fr.md` (au-dessus de « Dans les deux : dézipper ») ; une parenthèse en tête de « Pour commencer » / « To start » dans le `README.txt` de `galerie-photos` et de `region-simple` ; une phrase en tête de `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES` § 10 ; et dans `PROCEDURES.md` § 12 (publication d'une release) : l'avertissement à placer en tête des notes de la page de release GitHub. **Non fait** : la page de release elle-même (à remplir à la prochaine publication, par Klaatou) ; les pages HTML des paquets. Les zips ne changent qu'à la prochaine publication. `VERSION` passe de `1.6.11` à `1.6.12`.

### 07/11/2026 : `tests/paquets.py` : diagnostic plus complet du clic de la galerie

- **Constaté par Klaatou** (sa machine, après le lot 1.6.10) : l'échec « galerie-photos : un clic sur le panneau d'aide du comptoir ouvre aide.html » revient, avec `{'ouvert': [], 'clic': [625, 288], 'fenetre': [1200, 700, 1], 'about_ouvert': False, 'en_promenade': False}`. **Mesuré ici** : le clic tombe au **même point** (625, 288), dans la même fenêtre, et ouvre bien `aide.html` : la géométrie n'est donc pas en cause, et le lot 1.6.10 (textes, pied de la carte) non plus. **Cause inconnue** : le clic atteint la page mais ne déclenche pas la zone chez Klaatou. **Ajouté** : en cas d'échec, le test écrit aussi le nombre de zones connues de la page, la zone qui se trouve sous le point cliqué (`zonePickAt`) et l'état de chargement des images des zones. Lecture : `zones: 0` = les zones n'étaient pas chargées ; `zone_sous_clic: null` avec des zones = le panneau n'est pas sous le point ; zone trouvée mais clic sans effet = quelque chose masque le panneau ou le clic est refusé. `VERSION` passe de `1.6.10` à `1.6.11`.

### 07/11/2026 : mention de Web_3d dans `carte.html` et dans `aide.html` ; mise à jour d'un paquet déjà publié

- **Demande de Klaatou** : une « pub » pour le dépôt, et la procédure de mise à jour d'un paquet (« ne copier que les html »). **Fait** : (1) **`carte.html`** : le pied de page porte maintenant, après le texte existant, le lien « Réalisé avec Web_3d » (« Made with Web_3d ») vers `https://github.com/Klaatou/Web_3d` (clé `map.credit`, français et anglais ; le texte existant passe dans un `<span id="footText">`) ; **la même page sert aussi aux cartes fabriquées par `glb2html.py --map`**, qui reçoivent donc la mention ; (2) **`aide.html`** des deux paquets : un paragraphe en français et en anglais « Réalisé avec Web_3d (logiciel libre, licence MIT) », sous le commentaire où le créateur écrit sa présentation, donc retirable par lui ; (3) **procédure de mise à jour** : `docs/fr/PROCEDURES_SIMPLES.md` et `docs/en/SIMPLE_PROCEDURES.md` § 10, et un bloc dans le `README.txt` des deux paquets (français et anglais) : ne copier que `index.html` et `carte.html`, ne pas écraser la config, les zones, le modèle, `medias\`, `regions.json`, `vignette.jpg` ni un `aide.html` adapté ; `lib\` seulement si le dossier `three-…` change ; la clé `version` de la config donne le numéro affiché ; un paquet d'avant la 1.5.0 n'a pas `regions.json` ni `vignette.jpg`, dont la carte a besoin. **Essayé** (Chromium sous Linux) : l'`index.html` actuel ouvre sans erreur un paquet dont la config, les zones et `default.json` sont ceux de la 1.2.3 ; la carte sans `regions.json` affiche « Impossible de lire regions.json ». **Non essayé** : Windows, les autres navigateurs, une mise à jour depuis d'autres versions. `tests/paquets.py` vérifie la mention dans la carte et dans `aide.html` ; `INDEX.md` et `HISTORIQUE`/`HISTORY` mis à jour. **Build** : `dist/carte.html` et `VERSIONS.json` changent (les autres fichiers de `dist\` gardent leur numéro). Les zips ne changent qu'à la prochaine publication. `VERSION` passe de `1.6.9` à `1.6.10`.

### 07/11/2026 : `tests/paquets.py` : l'attente du point d'arrivée de `region-simple`, et de quoi comprendre l'échec du clic de la galerie

- **Constaté par Klaatou** (sa machine) : `tests/paquets.py` donne 2 échecs. **(1) `region-simple` : « le point d'arrivée en promenade est hors de la maison d'exemple », `[22.5, 16.7, 18.5]`** : échec **déjà présent sur `main`** (même résultat sur un clone de `main` avant ce lot). **Cause lue** : le test exigeait `|x| < 0,01` et `|z| < 0,01` (arrivée en (0, 0)), mais le paquet n'a aucune zone d'arrivée : la promenade commence au point cible de la config (`target` = `[22.5, 15.0, 18.5]` dans `region.config.json`, la maison ayant été déplacée), et les yeux sont à 1,7 m : `[22.5, 16.7, 18.5]` est donc le bon résultat, hors de la maison. **Corrigé** : le test lit `target` dans la config du paquet fabriqué et compare. **(2) `galerie-photos` : « un clic sur le panneau d'aide du comptoir ouvre aide.html », `[]`** : **non reproduit ici** (passe à chaque essai sous Linux et Chromium) ; aucun `window.open` n'a été déclenché par le clic. **Pas de correction** : cause inconnue (rendu, fenêtre ou timing de la machine de Klaatou ; Windows et carte graphique non testés ici). **Ajouté** : en cas d'échec, le test écrit la position du clic, la taille de la fenêtre, l'état du panneau « À propos » et le mode promenade, pour qu'une seule exécution suffise à comprendre. `VERSION` passe de `1.6.8` à `1.6.9`.

### 07/11/2026 : `README.txt` des paquets : la carte est publiée avec le site

- **Demande de Klaatou** (un créateur accueilli sur son serveur a retrouvé `carte.html` à l'adresse de son site Netlify) : dire dans les paquets que `/carte.html` est disponible une fois le site publié et qu'il suffit d'adapter la vignette. **Constat** : la mention existait pour l'adresse locale (`README.txt`) et au § 8 de `galerie.html` / § 10 de `readme.html`, pas pour le site publié. **Fait** : une phrase ajoutée sous la ligne `site/` de la rubrique « Dossiers » / « Folders » du `README.txt` de `galerie-photos` et de `region-simple` (français et anglais) : adresse `https://VOTRE-SITE/carte.html`, vignette `site/vignette.jpg` et nom dans `site/regions.json`. Les pages HTML des paquets n'ont pas changé. **Non modifié** : l'aide de la page (`aide.html`, touche H) ne cite pas la carte, et la touche M n'apparaît que si la config a une carte (`map` ou `mapUrl`) : décision de Klaatou, ne pas y toucher. Les zips ne changent qu'à la prochaine publication. `VERSION` passe de `1.6.7` à `1.6.8`.

### 07/11/2026 : index de la documentation et référence JSON séparée du manuel

- **Demande de Klaatou** : la documentation est éparpillée ; faire un index et sortir le chapitre 11 du manuel dans un document à part, comme `REFERENCE_OPTIONS.md`. **Fait** : `docs/fr/INDEX.md` et `docs/en/INDEX.md` (par intention, puis par référence, puis état du projet) ; `docs/fr/REFERENCE_JSON.md` et `docs/en/REFERENCE_JSON.md` (le chapitre 11 du manuel, texte identique, titres remontés d'un niveau ; **la numérotation 11.1 à 11.12 est conservée**, donc les renvois « § 11.x » restent valables) ; le chapitre 11 du manuel n'est plus qu'un renvoi ; dans le manuel, les 10 renvois « § 11.x » et la ligne du § 1.3 nomment le fichier ; renvois mis à jour dans `README.md`, `README.fr.md`, `PROCEDURES.md` (fr et en), `docs/samples/README*.md` (dont l'ancien renvoi « § 27 ») et `VUE_ENSEMBLE` / `OVERVIEW` § 4. `verif_trad.py` connaît les noms anglais de tous les documents. **Deux phrases abîmées du chapitre 11 d'origine sont corrigées** dans `REFERENCE_JSON.md` (§ 11.1, le nom de la région d'exemple, qui donnait `nomregionregion.config.json` en français et `region.config.sampleregion.json` en anglais : maintenant « Atoll », comme dans `docs/samples/`). `tests/samples.py` contrôle aussi les deux `REFERENCE_JSON.md` (le tableau 11.11 des anciens noms reste exclu). **Pas modifiés** : les pages des paquets (`paquets/`, « manuel § 11.6 ») et `CLOUD_RAPPORT.md` (historique) : leur renvoi reste juste grâce au chapitre 11 du manuel, qui renvoie au nouveau fichier ; les zips ne changent qu'à la prochaine publication. **À mettre à jour à la prochaine reprise** : `REPRISE.md` (la décision « Fichiers JSON (v43) : tout champ ajouté ou changé se reporte dans le manuel § 11 » devient : dans `REFERENCE_JSON.md` et dans `docs/samples/`). `VERSION` passe de `1.6.6` à `1.6.7`.

### 07/11/2026 : retour d'un testeur sous macOS (textes « non essayé » corrigés)

- **Retour reçu** (fil de discussion de la démo) : un testeur (NightshadeCeres, nommé depuis le 08/11/2026 avec son accord) a essayé les paquets sous **macOS Ventura 13.7.8 avec Firefox 159.0.1** : les zips s'ouvrent, le lanceur `.command` marche après « clic droit, Ouvrir » (avertissement de macOS, puis Ouvrir), la région s'affiche (le petit monde de `region-simple`). Il avait d'abord essayé de glisser `index.html` dans le navigateur, ce qui ne marche pas ; il a trouvé le README. Seul l'affichage est rapporté. **Corrigé** : la phrase « les lanceurs macOS n'ont pas encore été essayés sur un Mac » dans `paquets/region-simple/README.txt`, `paquets/region-simple/site/readme.html`, `paquets/galerie-photos/README.txt` et `paquets/galerie-photos/site/galerie.html` (français et anglais ; pour la galerie : même lanceur, **extrapolé, non essayé séparément**) ; « Non essayé : Firefox et Safari » dans `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` (Safari et Firefox sous Windows et Linux restent non essayés) ; une phrase dans `README.md` et `README.fr.md` ; `HISTORIQUE` et `HISTORY`. Le testeur n'est pas nommé (accord à demander avant). **Les zips de la page des versions ne changent qu'à la prochaine publication** (décision de Klaatou). La conversion OAR vers GLB sous macOS reste non prévue (`GUIDE` § 1.2). Aucun code ni fichier de `dist\` modifié. `VERSION` passe de `1.6.5` à `1.6.6`.

### 07/11/2026 : documents de `extraire_batiments.py` et `iar2oar.py`

- **Demande de Klaatou** : mettre à jour les documents après l'entrée des deux scripts dans le dépôt (lots 1.6.3 et 1.6.4). **Fait** : `docs/fr/PROCEDURES_SIMPLES.md` et `docs/en/SIMPLE_PROCEDURES.md` § 6 réécrit (scripts dans `web_3d\dist`, lancés depuis le dossier de travail, noms d'options en anglais, `--tools`, cache dans le dossier courant, plus de mention « hors dépôt ») ; manuel : lignes du tableau du § 2, nouveaux § 3.7 (`extraire_batiments.py`) et § 3.8 (`iar2oar.py`), § 7.50 (outils concernés par `--lang`), tableau des anciens noms du § 11.11 (noms français des deux outils) ; README français et anglais : deux lignes dans le tableau des outils ; `HISTORIQUE` et `HISTORY` : lignes des lots 1.6.1 à 1.6.5. **Le nom « bâtiment » est expliqué** (procédures § 6, manuel § 3.7) : il vient des bâtiments d'un gros OAR de maisons, mais l'outil extrait n'importe quel groupe d'objets. Aucun code ni fichier de `dist\` modifié. `VERSION` passe de `1.6.4` à `1.6.5`.

### 06/11/2026 : `iar2oar.py` entre dans le dépôt (`tools\`, `dist\`)

- **Demande de Klaatou** : faire entrer dans le dépôt le script qui transforme un IAR en OAR minimal (second lot après `extraire_batiments.py`), sans changer ce qu'il fait. **Fait** : `tools/iar2oar.py` (comportement inchangé) ; messages et aide dans `src/i18n` (clés `py.iar2oar.*`, français et anglais) ; options **`--lang`** et `--version` ; **options passées en anglais** (`--list`, `--filter`, `--no-nested`, `--margin`, `--output`) avec les anciens noms français toujours acceptés (`--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`, aussi sous la forme `--marge=4`) ; ils sont ajoutés à `ANCIENS` de `tests/samples.py`. Le script n'importe rien d'`oar2glb.py` ni de `glb2tiles.py`. **Build** : le fichier est dans `FICHIERS_VERSION` (version propre dans `VERSIONS.json`). **Tests** : `tests/iar2oar.py` (nouveau), `tests/tools_lang.py` et `tests/textes_outils.py` (le script est ajouté aux listes). `gen_reference.py` et `REFERENCE_OPTIONS.md` connaissent le nouvel outil. `VERSION` passe de `1.6.3` à `1.6.4`. **Documents** : `PROCEDURES_SIMPLES` § 6 (commandes en anglais, retirer « hors dépôt »), manuel (tableau des anciens noms § 27.11, section de l'outil), README, `HISTORIQUE`/`HISTORY` restent à mettre à jour à la validation de Klaatou (règle 16).

### 06/11/2026 : `extraire_batiments.py` entre dans le dépôt (`tools\`, `dist\`)

- **Demande de Klaatou** : faire entrer dans le dépôt le script d'extraction de groupes d'objets d'un OAR (jusque-là hors dépôt), sans changer ce qu'il fait. **Fait** : `tools/extraire_batiments.py` (comportement et options inchangés) ; tous ses messages et son aide passent par `src/i18n` (clés `py.extraire.*`, français et anglais) ; option **`--lang`** ; option **`--tools DOSSIER`** (et variable `WEB3D_TOOLS`) pour indiquer où sont `glb2tiles.py` et `oar2glb.py` (défaut : à côté du script ; l'ancienne recherche dans `web_3d\dist` et `dist` est retirée), comme `--convoar` pour `oar2glb.py` ; `--version` ; l'aide marche même sans les deux outils voisins. **Cache** : le dossier `extraire_batiments.cache` est créé dans le **dossier courant** (là où la commande est lancée), plus à côté du script (`dist\` est suivi par git) ; il se déplace avec la commande ; l'ancien cache n'est pas relu, le premier lancement le refait ; `.gitignore` ignore `extraire_batiments.cache/`. **Build** : le fichier est dans `FICHIERS_VERSION` (version propre dans `VERSIONS.json`). **Tests** : `tests/extraire_batiments.py` (nouveau), `tests/tools_lang.py` et `tests/textes_outils.py` (le script est ajouté aux listes). `gen_reference.py` et `REFERENCE_OPTIONS.md` connaissent le nouvel outil. Les noms d'options français du script (`--filtre`, `--groupe`, `--boite`...) sont gardés tels quels ; `VERSION` passe de `1.6.2` à `1.6.3`. **Documents** : `PROCEDURES_SIMPLES` § 6 et le manuel restent à mettre à jour à la validation de Klaatou (règle 16), avec l'explication du nom « bâtiment » (le nom vient des bâtiments d'un gros OAR, l'outil extrait n'importe quel groupe d'objets).

### 06/11/2026 : `iar2oar.py` (hors dépôt) et procédure pour extraire des objets d'un IAR

- **Demande de Klaatou** : gérer des IAR (archives d'inventaire OpenSim) et en extraire des objets en GLB comme les bâtiments d'un OAR. **Ajout hors dépôt** : `iar2oar.py` (à côté d'`oar2glb.py`, sans rien importer d'eux) transforme un IAR en OAR minimal : une case de grille par objet (ou par objet combiné), objets combinés séparés en groupes, contenu des boîtes (`TaskInventory`) ajouté sur 3 niveaux, octet nul final des XML retiré, seuls meshes, textures et matériaux copiés. Essai sur un IAR de 34 éléments (25 avec asset objet, 275 assets objet au total, 1 182 groupes, 10 562 parties) : l'OAR produit est relu sans erreur par `oar_scan` d'`oar2glb.py`, puis converti en GLB avec convoar et ouvert dans Blender par Klaatou. Non pris en charge : attachements et vêtements ; pas de terrain. Les erreurs de texture de convoar de cet essai viennent de l'IAR (textures de 3 octets, cartes de matériaux absentes). **Documents** : `docs/fr/PROCEDURES_SIMPLES.md` et `docs/en/SIMPLE_PROCEDURES.md` § 6 (sous-section IAR), `REPRISE.md`. `VERSION` passe de `1.6.1` à `1.6.2`.

### 05/11/2026 : plus de nom de région ni de pseudo personnels dans les exemples et les tests

- **Constat de Klaatou** : un ancien nom de région d'exemple et un pseudo personnel figuraient dans des documents, des tests et des exemples du dépôt public. Ils sont remplacés par des noms neutres (`Atoll`, `klaat`) : `docs/samples/README.md` et `README.fr.md`, `src/i18n` (exemple de l'option `-o`, donc `REFERENCE_OPTIONS.md` et `dist\`), `tests/modulaire.py`, `tests/v37_region.py`, `tests/samples.py`, `tests/v51.py`, `CHANGELOG.md`. `VERSION` passe de `1.6.0` à `1.6.1`.

## 1.6.0 (05/11/2026)

### 05/11/2026 : publication 1.6.0 : `yaw` dans l'état, panneau « Lien vers OpenSim » dans les paquets, documents à jour

- **Publication** : la 1.6.0 (05/11/2026) réunit les lots notés « Non publié » depuis la 1.5.1 (décrits plus bas : 1.5.2, 1.5.3, 1.5.4) et ajoute : **(1)** la ligne « Position avatar » de Informations / État se termine par le `yaw`, en radians, 2 décimales (`template.html`, `fr.json`, `en.json` : `page.state.pos.avatar`), même valeur que le `yaw` de « Copier ma position » et des zones ; en vue globale, la ligne « Position cible » n'a pas de `yaw` ; **(2)** les deux paquets ont la zone image `zhop` ajoutée par Klaatou (commit `b3b35b6`) ; le lot remplace la copie de `aide.jpg` par une vraie image `medias/hop.jpg` « Lien vers OpenSim » (1200 x 600) et ajoute une notice (README, `readme.html` § 8, `galerie.html` § 4) : relever la position à pied (« Copier ma position », format `xyz`), `y` = sol + hauteur du centre du tableau, `yaw` lu dans Informations / État, nom de l'image, adresse `hop://` ; **(3)** les documents en retard : manuel (§ 5.7.1, § 5.11, § 7.38, table des zones), `PROCEDURES` § 13 (enregistrer le protocole `hop://` sous Windows), `HISTORIQUE` / `HISTORY`. `VERSION` passe de `1.5.4` à `1.6.0` (le numéro mineur monte : des fonctions ont été ajoutées). Test nouveau : `tests/yaw_etat.py` ; `tests/paquets.py` contrôle la zone `zhop`, son image et les notices, et ferme le panneau « À propos de la région » (fichiers `galerie.about.fr.txt` et `galerie.about.en.txt` du paquet galerie, ouverts à l'entrée) avant de cliquer sur l'aide du comptoir : sans cela le clic tombait sur ce panneau.
- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py`) : **Release** 1.6.0. New: the "Position avatar" line of Information / Status now ends with the `yaw` (radians, 2 decimals), the value to copy into a zone; both packages ship an example "Lien vers OpenSim" panel (`hop://` link) with step-by-step instructions to change its image, position and address; zones accept `hop://` links, and signs, pictures and captions read correctly from both sides (1.5.2 to 1.5.4). Documents updated, including how a visitor registers the `hop://` protocol on Windows.

### 05/11/2026 : panneaux, tableaux et légendes lisibles des deux côtés ; libellé des liens `hop://`

- **Constat de Klaatou** : l'inscription d'un panneau est à l'envers quand on le regarde de derrière ; les tableaux (zones image) et leurs légendes se posent aussi en plein milieu d'un lieu ; le panneau d'un lien `hop://` portait le sous-titre « Lien web ». **Cause** : un panneau, un tableau et une légende étaient un seul plan `DoubleSide` (`core.js`), dont la texture se voit en miroir de l'autre côté ; le sous-titre venait de `core.kind.url`. **Correctif** : chacun est fait de deux plans dos à dos, chacun visible de son seul côté (`FrontSide`), le second tourné de 180 degrés (`backOf`), même image, même matière. Le plan arrière suit le plan avant : clic et survol (panneau, tableau avec lien), image absente, légende remplacée par un fichier texte, sélection dans l'éditeur. Pas d'option mono ou bi-face (le miroir n'est jamais voulu ; contre un mur le verso est caché). Une zone `url` dont la cible est `hop:` affiche le sous-titre « Monde virtuel » (`core.kind.hop`, français et anglais). `VERSION` : `1.5.4`. Changent en `dist\` : `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html` (les textes de l'interface sont dans les quatre).
- **Tests** : `tests/image_cache.py` et `tests/image_cache_vieux.py` ignorent les plans arrière (marque `userData.back`) quand ils cherchent l'image affichée ; `tests/double_face.py` (nouveau : deux plans dos à dos pour panneaux, tableau et légende ; clic devant et derrière ; sous-titre `hop://` ; sur la 1.5.3, 5 contrôles échouent). **Non testé ici** : le texte à l'endroit à l'œil (seules la structure, les normales et les clics sont mesurés), Windows, Edge.
- **Fixed**: panels, picture boards and their captions are readable from both sides: each is now two back-to-back planes, each visible from its own side only (`FrontSide`), so text and image are never mirrored from behind; the back plane follows the front one (click, hover, missing image, caption file, editor selection). No one-sided option (a mirror is never wanted). A url zone whose target is `hop:` shows the subtitle "Virtual world" instead of "Web link". New test `tests/double_face.py` (fails on 1.5.3). Not tested here: reading the text by eye, Windows, Edge.

### 05/11/2026 : zones url et image : liens `hop://` autorisés

- **Constat de Klaatou** : une zone lien dont la cible est `hop://grid.virtual-worlds.zone:8002` ne s'ouvrait pas (le viewer, qui ne fait que prévisualiser, affichait seulement « [aperçu] Lien … déclenché »). **Cause** : `okUrl` (`template.html`) n'acceptait que `http:` et `https:` ; la page répondait « Lien invalide ». **Correctif** : `okLink`, pour les zones **url** et **image** (clé `link`) seulement, accepte aussi `hop:` ; un lien `hop:` s'ouvre par navigation directe (`window.open(..., '_self')`), sans onglet vide, le navigateur proposant d'ouvrir le viewer OpenSim ou SL. Inchangé : les portails, les commandes Home Assistant et la carte restent en `http`/`https` ; `ftp:`, `javascript:` et le reste restent refusés. `VERSION` : `1.5.3`. Changent en `dist\` : `glb2html.py`, `index.html`, `glb-viewer.html`.
- **Tests** : `tests/lien_image.py` étendu (tableau et zone url avec lien `hop://` : ouverts, sans « Lien invalide » ; zone `ftp://` refusée ; portail vers `hop://` refusé ; sur la 1.5.2, 3 contrôles échouent). **Non testé ici** : l'ouverture réelle par un viewer OpenSim ou SL, Windows, Edge.
- **Fixed**: `hop://` links are now accepted in url and image zones (they were refused as "Lien invalide"; only http and https were allowed). They open by direct navigation so the browser offers to launch the viewer. Portals, Home Assistant commands and the map still accept http and https only. Test `tests/lien_image.py` extended (fails on 1.5.2). Not tested here: opening in a real viewer, Windows, Edge.

### 04/11/2026 : chat : une sélection de texte dans le journal n'est plus effacée

- **Constat de Klaatou** : impossible de copier un message du chat, la sélection se perdait. **Cause** : la page reconstruisait tout le journal chaque seconde (`setInterval(render, 1000)`, `template.html`), ce qui efface une sélection de texte. **Correctif** : le journal n'est touché que si la liste affichée change, et un message de plus s'ajoute au bout sans tout reconstruire ; dans le viewer, un message de plus s'ajoute au journal sans le réécrire. Rien ne change côté réseau : `render()` ne parle pas au serveur de présence. `VERSION` : `1.5.2`. Changent en `dist\` : `glb2html.py`, `index.html`, `glb-viewer.html`.
- **Tests** : `tests/chat_selection.py` (nouveau : triple clic sur un message, la sélection tient 3,5 s et quand un message arrive ; plus de 6 messages : reconstruction correcte ; sur la 1.5.1, 2 contrôles échouent). **Non testé ici** : Windows, Edge.
- **Fixed**: a text selection in the chat log is no longer erased. The page rebuilt the whole log every second (`setInterval(render, 1000)`), which cleared any selection; the log is now touched only when the displayed list changes, and a new message is appended without rebuilding. In the viewer, a new message is appended to the log without rewriting it. Nothing changes on the network side. New test `tests/chat_selection.py` (fails on 1.5.1). Not tested here: Windows, Edge.

## 1.5.1 (04/11/2026)

### 04/11/2026 : publication 1.5.1 : la version affichée par les paquets suit la release

- **Publication** : la 1.5.1 (04/11/2026) corrige un détail de la 1.5.0 : la fenêtre Aide d'une région des deux paquets affichait une version ancienne (1.1.0 ou 1.1.1), celle qui était écrite dans la config au moment où le paquet avait été préparé. `fabriquer_paquets.py` écrit maintenant la version de la release dans la clé `version` de la config de chaque paquet, à chaque fabrication : plus rien à mettre à jour à la main. Test : `tests/paquets.py` (134 contrôles). `VERSION` passe de `1.5.0` à `1.5.1`. Aucun fichier de `dist\` ne change ; le manuel (§ 11.3) le dit.
- **Notes de la release GitHub** : la puce ci-dessous, en anglais puis en français. À joindre : `galerie-photos.zip` et `region-simple.zip` (fabriqués par `python fabriquer_paquets.py`).

## 1.5.0 (04/11/2026)

### 04/11/2026 : publication 1.5.0 : tuiles compressées, « À propos de la région », cartes des paquets, nouvelle documentation

- **Publication** : la 1.5.0 (04/11/2026) réunit les lots notés « Non publié » depuis la 1.4.0 (décrits plus bas). `VERSION` passe de `1.4.13` à `1.5.0` (le numéro mineur monte : des fonctions ont été ajoutées).
- **Nouveautés de la 1.5.0** : régions en tuiles : le nom de la tuile sous l'avatar s'affiche dans la fenêtre d'état (un élément par ligne), avec le poids réellement reçu ; `glb2tiles.py --compress` compresse les tuiles avec `gltfpack` (environ deux fois moins lourdes) ; page : panneau « À propos de la région » (fichier `NOM.about.<langue>.txt`, liens cliquables, touche `?`, case dans les Réglages), lien « Aide des visiteurs » dans la fenêtre Aide, message « Chargement… » dans un cadre bien visible, titre d'onglet réglable (clé `title`, `--title`) ; carte des mondes : `--scan-sites --prune-missing` retire les fiches introuvables ; chaque paquet (`galerie-photos.zip`, `region-simple.zip`) a sa propre carte avec sa vignette ; chaque outil Python n'embarque plus que ses propres textes ; documentation refaite : manuel par thèmes en 13 chapitres, guide « Créer et gérer sa région », procédures de l'hôte, développement. La conversion OAR vers GLB reste réservée à Windows.
- **Notes de la release GitHub** : les deux puces ci-dessous, en anglais puis en français. À joindre : `galerie-photos.zip` et `region-simple.zip` (fabriqués par `python fabriquer_paquets.py`).

### 04/11/2026 : version 1.4.13 : une carte dans chaque paquet

- **Nouveau** (demande de Klaatou : une page de présentation du créateur) : `galerie-photos.zip` et `region-simple.zip` contiennent maintenant leur propre carte, même avec une seule région : `site/carte.html` (copiée de `dist\` à la fabrication par `fabriquer_paquets.py`), `site/regions.json` (la fiche de la région : nom affiché, place, adresse relative, vignette, présence éteinte) et `site/vignette.jpg` (JPEG 320 x 320, 8 Ko et 3 Ko, recadrée depuis les captures de Klaatou). Le nom de la vignette ne dépend pas de celui de la région : le renommage n'y touche pas.
- **Renommage** : `renommer-galerie` et `renommer-region` (`.sh` et `.ps1`, donc `.bat` et `.command`) mettent aussi à jour la fiche de `regions.json` (`id`, `room`, `region=` de l'adresse) ; retour au nom d'origine compris.
- **Documents** : `README.txt` des deux paquets (adresse de la carte, vignette), sections « Figurer sur une carte des mondes » et tableau du renommage de `readme.html` et `galerie.html` (FR et EN), guide § 1.1, manuel ch. 9. **Corrigé** : quatre renvois « manuel § 27.6 » restés sur l'ancien plan dans les documents des paquets (maintenant § 11.6).
- **Test** : `tests/paquets.py` (132 contrôles) : fichiers, fiche, vignette (JPEG 320 x 320, moins de 60 Ko), documents, `carte.html` dans Chromium (une tuile, adresse vers la région, vignette chargée), renommage de la fiche et retour. Sur la 1.4.12 il échoue 15 fois. **Non testé ici** : les scripts `.ps1` et `.bat` (pas de PowerShell), les lanceurs macOS.

### 04/11/2026 : version 1.4.12 : le panneau « À propos » ne grise plus la page

- **Corrigé** (demande de Klaatou : le fond très sombre faisait penser à une erreur) : le panneau « À propos de la région » n'assombrit plus la page ; son fond (80 % de noir) est supprimé et la page reste visible et utilisable derrière le cadre, comme le message « Chargement… ». Seul le cadre reçoit la souris (`pointer-events`), `aria-modal` passe à `false` (le panneau n'est plus bloquant), et le clic à côté ne le ferme plus : il se ferme par Échap, le bouton « Fermer », « Ne plus afficher » ou la touche `?`. Test : `tests/apropos_liens.py` étendu (fond transparent, page atteignable derrière, cadre cliquable) ; sur la 1.4.11 il échoue.

### 03/11/2026 : version 1.4.11 : manuel par thèmes ; aide des visiteurs dans la fenêtre Aide

- **Manuel refait** (session cloud, branche `claude/manuel`, relue et complétée) : `docs/fr/MANUEL.md` et `docs/en/MANUAL.md` suivent maintenant le projet de bout en bout en **13 chapitres** (pour commencer, les outils, convertir un OAR, mesurer et découper, poser les zones, fabriquer la page, la page côté visiteur, les régions en tuiles, la carte des mondes, le serveur de présence, la référence des fichiers JSON, le dépannage, l'annexe « ce que chaque version a apporté ») au lieu d'une pile de « Nouveautés de la vNN ». Aucun fait supprimé : 228 titres replacés, les seules suppressions sont les listes « Tests de la vNN » ; table de correspondance ancien plan vers nouveau plan dans `CLOUD_RAPPORT.md`. Renvois mis à jour dans `GUIDE`, `PROCEDURES`, `CREATEURS` / `CREATORS`, `README`, `docs/samples/README*`, `REPRISE.md` ; `HISTORIQUE` / `HISTORY` gardent leurs renvois d'époque, avec une note.
- **Nouveau** (demande de Klaatou) : le lien « Aide des visiteurs » (`aide.html` à côté de la coquille) est aussi dans la fenêtre Aide (touche H), **même sans fichier « À propos »** ; l'existence de `aide.html` est testée une seule fois (`AIDE` dans `template.html`) pour la fenêtre Aide et le panneau « À propos ».
- **Corrigé** : `tests/samples.py` cherchait l'ancien § 27.11 (désormais § 11.11) ; deux commentaires du code citaient l'ancien plan du manuel (`gen_tpl.py`, `oar2glb.py`) ; le § 2.1 du manuel disait que chaque outil embarque tous les textes (faux depuis la 1.4.10).
- **Test** : `tests/apropos_liens.py` étendu (trois sites : à propos et aide, à propos seul, aide seule) ; sur la 1.4.10 il échoue 3 fois.

### 03/11/2026 : version 1.4.10 : textes propres à chaque outil ; « Chargement… » visible

- **Nettoyage** (demande de Klaatou) : `build.py` copiait dans **chaque** outil Python la table de **tous** les textes des outils Python ; chaque outil n'embarque plus que les siens (`py.<outil>.*`), les textes communs (`py.common.*`) et `_name`. Effets : fichiers plus petits (`glb2html.py` 670 Ko -> 580 Ko), et un outil ne change plus de numéro quand on ajoute un texte à un autre. Les familles étaient déjà séparées (aucun outil n'utilise les textes d'un autre ; `glb2tiles.py` charge `glb-stats.py`, qui garde ses propres textes). Test `tests/textes_outils.py` (nouveau : aucun texte étranger, tous les textes cités présents en français et en anglais, `--help` dans les deux langues, `glb2tiles.py --analyse` ; sur la 1.4.9 il échoue).
- **Corrigé** (constat de Klaatou) : « Chargement… » était un texte seul, peu lisible sur la vue d'ensemble d'une grande région ; il est maintenant dans un cadre blanc bordé de noir, centré, en gras (`#msg`, `template.html`). Même cadre pour les messages d'erreur du chargement.

### 03/11/2026 : version 1.4.9 : à propos (liens, aide des visiteurs) ; documents réorganisés

- **Nouveau** (demandes de Klaatou) : dans le panneau « À propos de la région », les adresses `http(s)://` du texte deviennent des liens (soulignés, nouvel onglet, `rel="noopener noreferrer"`, ponctuation finale laissée au texte ; texte posé par nœuds, jamais de HTML interprété) ; bouton « Aide des visiteurs » quand `aide.html` est à côté de la coquille (essai `HEAD`, en http(s) seulement) ; le bouton de l'aide s'appelle « À propos de la région (touche ?) » (`page.about.btnkey`, `page.about.helpbtn`). Test `tests/apropos_liens.py` (nouveau ; sur la 1.4.8 il échoue).
- **Documents** : **nouveaux** `docs/fr/GUIDE.md` et `docs/en/GUIDE.md` (créer et gérer sa région, pour tous : paquets, OAR vers GLB sous Windows seulement, tuiles, viewer, page autonome ou avec coquille, options utiles, publier, présence, rôle des outils) et `docs/fr/DEVELOPPEMENT.md` / `docs/en/DEVELOPMENT.md` (livraisons, build, tests, publication d'une version) ; `PROCEDURES_SIMPLES.md` / `SIMPLE_PROCEDURES.md` deviennent les procédures de l'hôte (mise à niveau d'une région publiée, titre, renommage, carte, compression, extraction de bâtiments, démo, serveur sur la VM, accueil d'un créateur, sans conversion faite par l'hôte) ; renvois dans `PROCEDURES.md`, les `README` et le manuel § 38.2.

### 03/11/2026 : version 1.4.8 : documents (manuel, procédures simplifiées, note aux créateurs)

- **Documents** (français et anglais, `verif_trad.py` sans erreur) : manuel § 38 (ligne des tuiles, « À propos de la région », `--compress`, clé `title`, `--prune-missing`, essayé et non essayé) et ligne `title` du tableau § 27.3 ; **nouveau** `docs/fr/PROCEDURES_SIMPLES.md` et `docs/en/SIMPLE_PROCEDURES.md` (les tâches de tous les jours, une commande par bloc, dont l'accueil d'un créateur sur le serveur de présence : message à envoyer et gestes à faire) ; note aux créateurs (`title`, fichier `about`) ; `PROCEDURES.md` (renvoi vers la version courte) ; `HISTORIQUE` / `HISTORY` (lots 1.4.2 à 1.4.8). Aucun code ni `dist\` modifié.

### 03/11/2026 : version 1.4.7 : titre affiché distinct du salon ; `--prune-missing`

- **Nouveau** (demande de Klaatou : « Houses » dans l'onglet, `houses` dans les fichiers) : clé facultative **`title`** dans `NOM.config.json` (60 caractères au plus). Le titre de l'onglet devient `title`, sinon `room` comme avant (`gen_tpl.py`, coquille : `document.title = C.title || C.room`). `--title` de `glb2html.py`, jusqu'ici **ignoré** en mode coquille et en mode tuiles (avec un avertissement), l'écrit dans la config ; `--update` le garde s'il n'est pas redonné. Sans `--title`, aucune clé n'est ajoutée : les configs existantes ne changent pas. Le salon de présence (`room`) et les noms de fichiers ne changent pas.
- **Nouveau** : `--scan-sites` donne à une **nouvelle** fiche le nom `title` de la config (sinon le nom du fichier) ; les fiches existantes gardent leur nom.
- **Nouveau** : `--prune-missing` (avec `--scan-sites`) retire de `regions.json` les fiches **locales** dont la région est introuvable dans le dossier ; les fiches externes sont gardées ; `--dry-run` montre la liste sans rien écrire. Sans cette option, rien n'est supprimé, comme avant. Seul nouveau drapeau du lot.
- **Retiré** : l'avertissement « `--title` est ignoré » (texte `py.glb2html.avertissement_title_est_ignore_en_mode`, devenu inutile).
- **Test** : `tests/titre.py` (nouveau) ; documents en retard : manuel § 27 (clé `title`), manuel (`--prune-missing`), `PROCEDURES`, `HISTORIQUE`/`HISTORY`.

### 03/11/2026 : version 1.4.6 : `glb2tiles.py --compress`

- **Nouveau** (demande de Klaatou : la région « Houses » passe de 1 434 Mo à environ 650 Mo, ce qui permet de la publier sur GitHub Pages ; limite d'environ 1 Go par site, à revérifier) : l'option `--compress` de `glb2tiles.py` compresse, **après** l'écriture des tuiles et de la vue d'ensemble (y compris avec `--overview-only`), chaque `.glb` avec `gltfpack` et les options `-cc -kn -ke -km -vpf -vtf` (jamais `-tc` : KTX2 n'est pas lu par le visionneur ; sans `-vtf`, `gltfpack` signale des erreurs de coordonnées de texture). Mesures de Klaatou (03/11/2026) : tuile de 33,2 Mo → 15,9 Mo ; vue d'ensemble 23 Mo → 4,43 Mo.
- **Garde-fous** : `gltfpack` est cherché dans le `PATH`, sinon par `npx -y gltfpack` (Node requis) ; absent, l'outil s'arrête **avant toute écriture** avec un message clair et un code non nul. Un fichier déjà compressé (`COMPRESSIONS`) est **sauté avec un message**, jamais recompressé ; relancer l'outil sur un dossier déjà compressé ne change donc pas les tuiles. Écriture dans un fichier temporaire puis remplacement atomique ; une erreur sur un fichier n'abandonne pas les autres, laisse l'original intact et donne le code de sortie 3. Les avertissements de `gltfpack` sont comptés et affichés.
- **Inchangé** : `X.tiles.json` n'est pas modifié (ses `bytes` restent ceux d'avant la compression : le budget de chargement reste prudent, et le poids affiché suit les fichiers reçus depuis la 1.4.4) ; aucun champ ajouté. Nœuds nommés, `extras` et matériaux sont conservés (`-kn -ke -km`).
- **Test** : `tests/compress.py` (nouveau : gltfpack absent ; extension `EXT_meshopt_compression`, noms, extras, matériaux, triangles, index identique, relance sans effet, fichier en erreur, chargement de la région compressée par la page avec la ligne « Tuile(s) sous l'avatar »). Sans `gltfpack` disponible, la partie compression est ignorée avec un message.

### 03/11/2026 : version 1.4.5 : panneau « À propos de la région »

- **Nouveau** (idée de Klaatou) : un texte de présentation de la région, affiché à l'entrée. Fichiers à côté de `NOM.config.json` : `NOM.about.fr.txt`, `NOM.about.en.txt` (un par langue ; la page essaie la langue courante) puis `NOM.about.txt` (repli). Un site statique ne pouvant pas lister un dossier, la page essaie ces adresses par `fetch` (un 404 est silencieux ; une réponse HTML d'un serveur qui renvoie sa page d'accueil à la place d'un 404 est ignorée). **Aucun fichier : ni panneau, ni bouton, ni case.** Première ligne = titre, le reste = paragraphes ; texte brut seulement (`textContent`, `white-space: pre-wrap` : une balise écrite dans le texte reste visible telle quelle, adresses non cliquables) ; au-delà de 20 000 caractères le texte est tronqué avec « … » (estimation, à ajuster).
- **Panneau** : `role="dialog"`, `aria-modal`, ouvert à l'entrée une fois le chargement terminé (région sans tuiles ou en tuiles) ; se ferme par **Échap**, par « Fermer (Échap) » ou par le fond ; « Ne plus afficher » le ferme et mémorise le choix **par région** (`localStorage`, clé `web3d.about.hide.NOM`, tout dans des `try/catch` : sans stockage la page marche et le panneau s'affiche à chaque entrée). Case « Afficher l'à propos à l'entrée » dans les Réglages (cochée par défaut ; la décocher revient à « Ne plus afficher »).
- **Touche `?`** : reconnue par le caractère imprimé (`e.key === '?'` : Maj + virgule sur AZERTY, Maj + barre oblique sur QWERTY), bascule le panneau ; ni avec Ctrl, Méta ou Alt, ni répétée, ni dans un champ de saisie (`INPUT`, `TEXTAREA`, `SELECT` : le chat peut écrire « ? »). **F1 écartée** (Edge l'intercepte). La touche est dans l'aide (`page.help.about`), qui reçoit aussi un bouton « À propos de la région » (seulement s'il existe un à propos). `H` reste l'aide des touches.
- **Mécanisme** : `mk()` de la coquille (`gen_tpl.py`, donc `glb2html.py`) ajoute `name` et `about` à `BOOT` ; `template.html` : objet `ABOUT`, panneau `#aboutOverlay`, textes `page.about.*` et `page.help.about` dans `fr.json` et `en.json`. Une page autonome (sans coquille) n'a pas d'à propos.
- **Test** : `tests/apropos.py` (nouveau : aucun fichier, fichiers fr et en, repli, `?` AZERTY et QWERTY, champ de saisie, « Ne plus afficher » et rechargement, case des Réglages, balise littérale, tuiles, sans `localStorage`, aucune erreur JavaScript). Contre-épreuve : sur la 1.4.4 il échoue.

### 03/11/2026 : version 1.4.4 : poids affiché = poids reçu ; viewer : la ligne des tuiles dès le départ

- **Corrigé** (a) : le poids de la ligne « Tuiles : … » (page et viewer) additionnait les `bytes` de l'index ; après compression par `gltfpack`, l'index garde les tailles d'avant et l'affichage montrait presque le double du poids réellement reçu. `tilesStatus()` (`core.js`) ajoute un champ `got` (somme de `t.got`, la taille téléchargée, ou de `t.bytes` tant que la tuile n'est pas arrivée) ; l'affichage (`template.html`, `viewer_tpl.html`) l'utilise. **Le budget de chargement reste sur les `bytes` de l'index** (décision de Klaatou) ; `bytes` n'est ni retiré ni renommé ; `got` est dans la clé de `tilesInfo()`.
- **Corrigé** (b) : dans le viewer, la ligne des tuiles restait vide jusqu'au prochain changement, car le gestionnaire `onTiles` est branché après `loadTiles` ; le setter `onTiles` (`core.js`) rejoue maintenant l'état à son branchement.
- **Test** : `tests/tuile_ici.py` (index gonflé de 2 Mo par tuile : `bytes` suit l'index, `got` et la ligne affichée suivent les fichiers servis ; viewer : ligne présente dès le branchement). Contre-épreuve : sans le correctif, ces contrôles échouent.

### 03/11/2026 : version 1.4.3 : ligne des tuiles : un élément par ligne

- **Corrigé** (constat de Klaatou : la fenêtre Informations / État était illisible) : depuis la 1.4.2, la ligne des tuiles réunissait tout derrière des « · » : « Tuiles : … · Tuile(s) sous l'avatar : … · Vue d'ensemble (à part) : … ». Chaque élément a maintenant sa ligne : tuiles chargées (avec « en cours » et « en échec »), tuile(s) sous l'avatar, vue d'ensemble. Même correction dans le viewer (`#tilesLoad`) : la tuile sous l'avatar sur sa propre ligne.
- **Mécanisme** : `#tilesInfo` est un seul `div` dont le texte est assemblé dans `template.html` ; les éléments sont séparés par un saut de ligne, affiché grâce à `white-space: pre-line` (CSS de `#tilesInfo` et de `#tilesLoad`). Le texte copié par le diagnostic garde les sauts de ligne.
- **Test** : `tests/tuile_ici.py` vérifie l'affichage réel (`innerText` : trois lignes dans la page, deux dans le viewer) ; contre-épreuve : sur la 1.4.2 il échoue.

### 03/11/2026 : version 1.4.2 : le nom de la tuile sous l'avatar dans le panneau d'état

- **Nouveau** (demande de Klaatou) : en région découpée en tuiles, la ligne « Tuiles : N chargées / … » du panneau Informations / état (et la ligne du viewer) ajoute « Tuile(s) sous l'avatar : T_3_0_5.glb » : le ou les fichiers dont la boîte contient la position de l'avatar en promenade (tolérance 0,5 m ; deux noms quand les boîtes se chevauchent). Plus besoin de F12 pour savoir où l'on est. Hors promenade (vue globale), la mention disparaît. `tilesState().here` donne la même liste (diagnostic).
- **Mécanisme** : `tilesStatus()` (`core.js`) calcule `here` avec `inTile` ; la clé de `tilesInfo()` l'inclut, sinon la ligne ne se redessinerait pas en franchissant une frontière sans chargement. Textes : `page.tiles.here` (fr et en) ; `template.html` et `viewer_tpl.html` (les deux pages affichent la même mention).
- **Test** : `tests/tuile_ici.py` (nouveau : région synthétique, marche de 300 m par tronçons, téléportation, sortie de promenade ; comparaison avec un calcul indépendant des boîtes).

### 02/11/2026 : version 1.4.1 : `CLAUDE.md` retiré

- **Retiré** (demande de Klaatou, après relecture) : `CLAUDE.md` servait aux sessions Claude Code jusqu'à la v37 (23/10/2026) ; il le disait lui-même en tête. L'état courant est dans `REPRISE.md`, le détail dans `CHANGELOG.md` et les historiques, l'usage dans le manuel. Il contenait en outre des décisions renversées depuis (par exemple les flèches du chat passant par `viewer.holdKey`, changées en 1.2.1). Il reste dans l'historique git. `tests/samples.py` ne le contrôle plus ; le manuel (« Fichiers autonomes », FR et EN) ne le cite plus. Le fichier lui-même se retire avec `git rm CLAUDE.md` (ou en l'effaçant avant `git add -A`).

## 1.4.0 (02/11/2026)

### 02/11/2026 : publication 1.4.0 : pseudos de la carte, bip du chat, garde-fou des lanceurs

- **Publication** : la 1.4.0 (02/11/2026) réunit les lots notés « Non publié » depuis la 1.3.0 (décrits plus bas). `VERSION` passe de `1.3.5` à `1.4.0` (le numéro mineur monte : des fonctions ont été ajoutées). Fichiers fabriqués qui changent par rapport à la 1.3.0 : `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py` et `glb2tiles.py` ; les paquets (`paquets/`) changent aussi.
- **Nouveautés de la 1.4.0** : carte des mondes : pseudos des promeneurs et des visiteurs en vue globale, protégés par une clé (`--map-names-key` du serveur de présence, `carte.html#pseudos=CLE`), nombres sans doublon (« 1 promeneur », « 2 visiteurs, dont 1 en promenade »), plusieurs `#` acceptés dans l'adresse de la carte ; chat : un bip à chaque message quand la page n'a pas le focus (réglage dans les sons) ; paquets : garde-fou des lanceurs contre le dossier source du dépôt (« Download ZIP »), `paquets/README.txt`.
- **Notes de la release GitHub** : les deux puces ci-dessous, en anglais puis en français. À joindre : `galerie-photos.zip` et `region-simple.zip` (fabriqués par `python fabriquer_paquets.py`).

### 02/11/2026 : version 1.3.5 : chat : bip à chaque message quand la page n'a pas le focus

- **Nouveau** (demande de Klaatou) : un bip à chaque message d'un autre visiteur quand la page n'a pas le focus (onglet caché ou autre fenêtre au premier plan : `document.hidden` ou `!document.hasFocus()`). Une note (988 Hz), au plus un bip toutes les 2 s ; jamais pour ses propres messages ni pour l'historique rechargé à la connexion ; si le message cite le pseudo et que le bip « cite » est coché, seul celui-là sonne. Réglage « Bip à chaque message quand la page n'a pas le focus » dans les sons (`soundMsg`, coché par défaut, suit le réglage général « Sons » et le volume). Le son reste soumis à la règle du navigateur : une première action sur la page est nécessaire. `src/template.html` (système de sons `SND`, réglages, réception des messages), `page.opt.sound.msg` FR et EN, manuel § 21.6 FR et EN. **Fabriqué** : `glb2html.py`, `index.html`, `glb-viewer.html`, `oar2glb.py` et `glb2tiles.py` changent.
- **Test** : `tests/chat_bip.py` (nouveau : vrai serveur de présence, Chromium, faux contexte audio qui compte les notes) ; contre-épreuve : sur le code d'avant, le test échoue (aucun bip sans focus).

### 02/11/2026 : version 1.3.4 : carte autonome : plusieurs # dans l'adresse

- **Correction** (constat de Klaatou : adresse `carte.html?region=X#name=Klaatou#pseudos=SECRET`). La carte autonome lisait la partie `#` comme un seul paramètre (`name=Klaatou#pseudos=SECRET`) et ne voyait pas `pseudos=`, donc pas la clé des pseudos ; les pages de région acceptaient déjà `#` comme séparateur (`hashParams`, `src/i18n.js`). `src/gen_tpl.py` fait maintenant pareil. Le manuel le dit (FR et EN). Test : `tests/carte_pseudos.py`, étape 5b. **Fabriqué** : `carte.html` change.

### 02/11/2026 : version 1.3.3 : carte des mondes : les pseudos sont protégés par une clé

- **Changé** (la 1.3.1 donnait les pseudos à toute page qui interroge le serveur de présence ; demande de Klaatou : seulement à qui a la clé). L'option `--map-names` est remplacée par `--map-names-key SECRET` (8 caractères au moins) : la réponse `rooms` ne contient `names` (promeneurs, le plus récent d'abord) et `viewers` (visiteurs en vue globale) que si la demande présente la bonne clé. Les cartes la lisent dans la partie `#` de leur adresse : `carte.html#pseudos=SECRET`, et de même derrière l'adresse d'une région pour la carte ouverte par M. Sans clé ou avec une mauvaise clé : seulement les nombres, exactement la même réponse. Le serveur compare la clé à temps constant et n'écoute plus après 5 clés fausses par minute et par adresse (comme le journal des visites). Sur une adresse `ws://` la clé circule en clair : `wss://` pour un vrai secret (dit dans le manuel). L'ancienne option `--map-names` est conservée mais sans effet : elle ne donne aucun pseudo et le serveur l'écrit au démarrage.
- **Nouveau** : les visiteurs **en vue globale** ont leur pseudo sur la carte (ligne « en vue globale : … »), et un promeneur qui repasse en vue globale ne disparaît plus (le serveur effaçait son pseudo : `peer.name = ""`, règle des spectateurs anonymes de la v33). Le pseudo d'affichage n'est gardé que si `--map-names-key` est actif, en mémoire, sans registre ni fichier, et n'est donné qu'avec la clé.
- **Tests** : `tests/carte_pseudos.py` réécrit (sans clé, mauvaise clé, bonne clé, vue globale, promeneur repassé en vue globale, 5 essais par minute, clé trop courte, ancienne option, carte français et anglais, carte ouverte par M, pseudos pièges). **Fabriqué** : `presence_server.py`, `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `oar2glb.py` et `glb2tiles.py` changent (traductions embarquées). Manuel FR et EN.

### 02/11/2026 : version 1.3.2 : lanceurs : garde-fou contre le dossier source du dépôt

- **Correction** (constat de Klaatou : un utilisateur a téléchargé `web_3d.main.zip`, le « Download ZIP » du dépôt, et lancé le lanceur de `paquets/`). Ce dossier ne contient que les sources, sans `site/index.html` ni `site/lib/` (que `fabriquer_paquets.py` ajoute en fabriquant les zips) : le lanceur servait un dossier incomplet et la page était introuvable (404). Les quatre lanceurs (`lancer-region.ps1`, `lancer-galerie.ps1`, `lancer-region.sh`, `lancer-galerie.sh`) refusent maintenant ce dossier et affichent « Ce dossier est le CODE SOURCE du dépôt Web_3d… » avec l'adresse du paquet prêt à l'emploi (code de sortie 1 sous Windows, 3 sous Linux et macOS). `paquets/README.txt` (nouveau, FR et EN) dit la même chose ; les deux README du dépôt préviennent de ne pas prendre « Download ZIP ».
- **Tests** : `tests/paquets.py` lance le lanceur depuis le dossier source (message, code de sortie, pas de serveur), contrôle le texte du lanceur Windows et `paquets/README.txt`. **Non essayé sous PowerShell** : le texte du garde-fou Windows est contrôlé, pas exécuté.

### 02/11/2026 : version 1.3.1 : carte des mondes : pseudos des promeneurs (option) et nombres sans doublon

- **Nouveau** : option `--map-names` du serveur de présence (éteinte par défaut). La réponse `rooms` ajoute alors `names`, les pseudos des promeneurs de chaque salon, le plus récent d'abord (20 au plus). Les cartes (`carte.html` et la carte ouverte par M) affichent une ligne de pseudos sous le compte : cinq au plus, puis « et 2 autres ». Sans l'option, rien ne change : aucun pseudo dans la réponse. Le pseudo est une donnée personnelle et le serveur répond à toute page qui le demande : c'est dit dans le manuel (carte des mondes). Les pseudos passent par `textContent` (test avec un pseudo piégé).
- **Changé** (demande de Klaatou) : un nombre n'est plus compté deux fois. « 1 promeneur » quand tous les visiteurs marchent (avant : « 1 visiteur » puis « 1 promeneur »), « 2 visiteurs, dont 1 en promenade » quand il y a aussi des spectateurs, « 1 visiteur » quand personne ne marche ; une seule ligne, dans les tuiles et dans le total. La clé de langue `map.sep` disparaît (devenue inutile) ; nouvelles clés `map.mixed`, `map.and`, `map.other` et leurs équivalents `page.map.*`.
- **Tests** : `tests/carte_pseudos.py` (nouveau : vrais serveurs de présence avec et sans l'option, Chromium, français, anglais, carte ouverte par M, pseudo piégé) ; `tests/v47.py` et `tests/v52.py` : textes attendus mis à jour.
- **Fabriqué** : `presence_server.py`, `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `oar2glb.py` et `glb2tiles.py` changent (les textes de traduction y sont embarqués). Manuel FR et EN.

## 1.3.0 (02/11/2026)

### 02/11/2026 : publication 1.3.0 : lanceurs Linux et macOS pour les paquets

- **Publication** : la 1.3.0 (02/11/2026) réunit les lots 1.2.1 à 1.2.4 décrits plus bas ; la 1.2.3 avait déjà été publiée sur GitHub (les étiquettes 1.2.0 à 1.2.2 n'ont jamais existé). `VERSION` passe de `1.2.4` à `1.3.0` (le numéro mineur monte : des fonctions ont été ajoutées). Aucun fichier fabriqué ne change par rapport à la 1.2.3 : seuls les paquets, les tests et les documents changent.
- **Nouveautés de la 1.3.0** : lanceurs et renommage pour Linux et macOS dans les deux paquets (`.sh`, `.command`), qui s'ajoutent aux scripts Windows ; les zips marquent ces fichiers exécutables ; documentation des trois systèmes. **Non essayé sous macOS.**
- **Notes de la release GitHub** : les deux puces ci-dessous, en anglais puis en français. À joindre à la release : `galerie-photos.zip` et `region-simple.zip` (fabriqués par `python fabriquer_paquets.py`).

### 02/11/2026 : version 1.2.4 : lanceurs Linux et macOS pour les paquets

- **Paquets** : `lancer-galerie.sh` et `lancer-region.sh` (serveur local sur le premier port libre de 8000 à 8020, adresse `localhost`, navigateur ouvert par Python ; il faut `python3` 3.7 ou plus), `renommer-galerie.sh` et `renommer-region.sh` (les cinq mêmes changements que les scripts Windows) et leurs fichiers `.command` pour un double-clic sous macOS. Ils sont en ASCII et en LF, marqués exécutables (0755) dans les zips par `fabriquer_paquets.py` ; `.gitattributes` force le LF pour `*.sh` et `*.command`. `README.txt`, `galerie.html` et `readme.html` donnent les trois systèmes. **Non essayé sous macOS** (c'est dit dans les documents) ; les scripts Windows ne changent pas.
- **Tests** : `tests/paquets.py` contrôle les fichiers, les droits dans le zip, la syntaxe (`sh -n`), un vrai lancement (port, types MIME, rien en dehors de `site/`, port suivant quand le premier est pris, arrêt par Ctrl+C) et le renommage (refus, renommage complet, conflit, retour au nom d'origine). Contre-épreuve : sans le droit exécutable, huit contrôles échouent.
- **Documents** : `README` et vue d'ensemble, FR et EN.

### 01/11/2026 : version 1.2.3 : test du chat plus rigoureux

- **Test** `tests/chat_fleches.py` : il attend l'état réel de la présence (`en ligne`) au lieu d'un texte d'aide présent dès le départ, laisse 1,5 s à la page avant d'appuyer sur Entrée, et affiche l'état complet (présence, focus de la fenêtre, champ, élément actif, curseur) quand un contrôle échoue. Constat de Klaatou : le test échouait chez lui alors que la page marchait (diagnostic : Entrée ouvre le champ avec le focus, la flèche gauche déplace le curseur, Échap ferme). Aucun changement de la page.

### 01/11/2026 : version 1.2.2 : documentation des paquets (readme.html), pavé de déplacement

- **Paquets** : `lisezmoi.html` devient `readme.html` (même nom que `README.txt`) ; sa première section s'appelle « Où se trouve quoi » et les réglages, la vue de départ, les zones et le renommage passent à la fin de la page (sections 6 à 9) ; nouvelle section « Figurer sur une carte des mondes » (ce qu'il faut transmettre à une carte commune : nom, adresse complète, vignette, place sur la grille, présence), aussi dans `galerie.html` (section 8) ; le panneau d'aide de la maison d'exemple est signalé « à revoir avec votre GLB », avec la façon de le supprimer ou de le déplacer (viewer ou `region.zones.json`) et pourquoi les coordonnées sont celles de la page ; liens vers le dépôt (convoar, dossier `dist`, procédures) ; `README.txt` : même signalement du panneau ; `aide.html` : la touche K est décrite comme le pavé de déplacement.
- **Aide de la page** (touche H) : `page.help.k` dit « pavé de déplacement (flèches à l'écran) », en français et en anglais ; manuel (tableau des touches) ; `tests/v46.py`.
- **Test** `tests/chat_fleches.py` : il vérifie que `websockets` est installé et que le serveur de présence répond, et le dit clairement sinon (échec constaté chez Klaatou : sans serveur de présence, la touche Entrée n'ouvre pas le chat).
- **Dépôt** : `paquets-sources.zip` (archive de livraison, commitée par erreur à la racine) est retiré par ce patch ; `.gitignore` l'ignore désormais.

### 01/11/2026 : version 1.2.1 : chat, aide et README.txt des paquets, README

- **Correction** (chat) : pendant la saisie du chat, les flèches déplaçaient l'avatar au lieu du curseur dans le texte (décision de la v33 : on pouvait marcher en écrivant), ce qui empêchait de corriger son message (constat de Klaatou). Elles restent maintenant dans le texte tant que la saisie est ouverte ; Échap la ferme et rend les flèches à la promenade. `template.html` (gestionnaire de touches du chat), aide (`page.help.chat.arrows`), manuel FR/EN (§ 18.5, § 22.6 et tableau des touches). Tests : `tests/chat_fleches.py` (nouveau, avec un vrai serveur de présence) et `tests/v33.py` (deux vérifications inversées).
- **Paquets** : `LISEZMOI.txt` devient `README.txt` (nom international), donne les adresses de l'aide (`aide.html`) et de la documentation, et dit où trouver l'aide dans le monde 3D (le panneau « ? ») ; `aide.html` : la touche K est décrite exactement (affiche ou masque les boutons fléchés), le chat suit la nouvelle aide.
- **Documents** : le `README` (FR/EN) présente les deux paquets juste sous la démo ; `PROCEDURES` § 12, étape 4 : la création de la release GitHub pas à pas.

## 1.2.0 (01/11/2026)

### 01/11/2026 : publication 1.2.0 : zones image cliquables, numéros, `dist/` et paquets prêts à l'emploi

- **Publication** : la 1.2.0 (01/11/2026) réunit les lots 1.1.1 à 1.1.8 décrits plus bas. `VERSION` passe de `1.1.8` à `1.2.0` (le numéro mineur monte : des fonctions ont été ajoutées). Aucun fichier fabriqué ne change par rapport à la 1.1.8.
- **Nouveautés de la 1.2.0** : clé `link` d'une zone `image` (le clic ou E ouvre une page) ; numéros des zones image (case des Réglages, à plat) ; le clic de pose d'une zone marche aussi en promenade (viewer) ; `dist/` est suivi par git (test `tests/dist_a_jour.py`) ; `build.py` écrit du LF partout ; paquets prêts à l'emploi `galerie-photos.zip` et `region-simple.zip` (sources dans `paquets/`, script `fabriquer_paquets.py`).
- **Documents** : manuel (ligne `link` du § 27.3, § 37.1), `PROCEDURES` (§§ 6 et 12), README, exemple de zones et README des exemples, vue d'ensemble, historiques, FR et EN.
- **Notes de la release GitHub** : les trois puces anglaises ci-dessous. À joindre à la release : `galerie-photos.zip` et `region-simple.zip` (fabriqués par `python fabriquer_paquets.py`).

### 01/11/2026 : version 1.1.8 : paquets prêts à l'emploi dans le dépôt

- **Nouveau** : les sources de deux paquets sont dans `paquets/` : `galerie-photos` (galerie de 30 photos : zones, images génériques, enseigne, panneau d'aide, page `galerie.html`) et `region-simple` (une région à partir d'un GLB nommé `region.glb` : GLB d'exemple, config modèle, documentation `lisezmoi.html`, zone d'aide sur la maison d'exemple). Chacun a une aide des visiteurs (`aide.html`, ouverte par un panneau « ? »), sa documentation de créateur (`galerie.html`, `lisezmoi.html`), un script de renommage (`renommer-*.bat`), un lanceur Windows (`lancer-*.bat`, mini-serveur PowerShell sur `localhost`, ports 8000 à 8020) et un dossier `presence/`.
- **`fabriquer_paquets.py`** (racine) assemble les zips dans `paquets-zip/` : sources + `index.html`, `favicon.ico` et `presence_server.py` de `dist/`, `lib/three-X/` écrit par `glb2html.write_modular_lib`, `VERSION.txt`, version du serveur de présence dans les notices, `.bat` et `.ps1` en CRLF, dates des zips = date de la version : deux fabrications donnent des zips identiques.
- **Test** `tests/paquets.py` (nouveau) : fabrication, structure, JSON, zones et région cohérentes avec leurs fichiers, présence éteinte, aucun `file://` ni nom d'hôte réel dans les textes, lanceurs en ASCII et CRLF, copie fidèle de `presence_server.py`, ouverture dans Chromium (clic sur le panneau d'aide de la galerie, promenade sur la région).
- **Documents** : section « Paquets prêts à l'emploi » du `README` FR/EN, `PROCEDURES` § 12, vue d'ensemble, historiques (lots 1.1.6 à 1.1.8). `.gitignore` : exception `!paquets/**` et `paquets-zip/` ; `.gitattributes` : `.bat` et `.ps1` en CRLF.

### 01/11/2026 : version 1.1.7 : `build.py` écrit du LF partout

- **Correction** : `build.py` écrivait les `.py` de `dist/` et `glb-viewer.html` avec `write_text`, donc en CRLF sous Windows, alors que `.gitattributes` impose LF dans git : chaque `git add` affichait « CRLF will be replaced by LF » pour six fichiers de `dist/`. Tous les fichiers fabriqués (et `VERSIONS.json`, le fichier d'empreintes) sont maintenant écrits en octets, LF partout. Les octets de `dist/` ne changent pas sous Linux ; sous Windows, plus d'avertissement.

### 01/11/2026 : version 1.1.6 : `dist/` dans le dépôt

- **Change** : le dossier `dist/` (fichiers fabriqués : viewer, générateur, serveur de présence, outils) est maintenant suivi par git (retiré de `.gitignore`) : un créateur qui télécharge le dépôt a tout, sans `python build.py`. Décision de Klaatou : le serveur de présence n'était pas facile à repérer pour un novice (la source `src/presence_server.py` se lance bien, mais la doc renvoyait à `dist\`, qui n'existait pas sans fabrication).
- **Test** : `tests/dist_a_jour.py` (nouveau) fabrique dans un dossier temporaire et compare octet par octet avec `dist/` : échoue si `dist/` est périmé par rapport à `src/`. À lancer avant chaque commit ; après chaque lot, `python build.py` puis `git add -A dist`.
- **Documents** : `README` FR/EN (les fichiers prêts à l'emploi sont dans `dist/`), `PROCEDURES` § 6 étape 1 FR/EN (où trouver `presence_server.py`).

### 31/10/2026 : version 1.1.5 : historiques, procédures, vue d'ensemble, tests d'images

- **Documents** : `HISTORIQUE`/`HISTORY` (lots 1.1.1 à 1.1.5), `PROCEDURES` (étapes 5 et 6 : lien, numéros), `VUE_ENSEMBLE`/`OVERVIEW` (zones image : lien et numéros), FR et EN, `verif_trad.py` OK.
- **Tests** : `image_zone.py` et `image_dossier.py` : les images de test s'appelaient `reg-only.png`, `dossier-only.png`, `dossier-only2.png` ; depuis la légende tirée du nom de fichier, le texte après le tiret (« only ») crée une bande de légende (1024 px de large, `core.js` `W2`) que le test lisait à la place de l'image. Noms sans tiret : `image_dossier` passe en entier, `image_zone` ne garde que l'erreur de console connue en `file://` (requête `HEAD` refusée, sans effet visible).

### 31/10/2026 : version 1.1.4 : numéros des zones image à plat

- **Correction** : les numéros des zones image sont des plans « à plat » dans le plan de l'image (même sens que l'image), et non plus des étiquettes tournées vers la caméra : de biais, celles-ci s'enfonçaient dans l'image et le mur et les dizaines (19, 20, 21) étaient coupées (constat de Klaatou). `core.js` : `makeNumber`. Test `zones_numeros.py` : contrôle l'orientation.

### 31/10/2026 : version 1.1.3 : numéros des zones image, pose par clic en promenade

- **Nouveau** : case **« Numéros des zones image (repérage) »** dans les Réglages de la page exportée (décochée à chaque ouverture, jamais mémorisée ; absente si la région n'a aucune zone image) : un gros numéro devant chaque zone image, même si son image manque, pour repérer les emplacements 1, 2, 3... sans le viewer. Numéro = celui du nom de fichier visé, sinon le nom affiché, sinon l'`id`. Masqué par le décor (`depthTest`), non cliquable (`core.js` : `zoneNumText`, `makeNumber`, `setZoneNumbers` ; `template.html`).
- **Correction** (viewer) : le clic de pose d'une zone était ignoré en promenade alors que le bouton restait sur « Pose ACTIVE ». Il pose maintenant aussi en promenade (rayon au centre de l'écran quand la souris est capturée). `viewer_tpl.html`.
- **Tests** : `tests/zones_numeros.py`, `tests/pose_promenade.py` (nouveaux). **Non essayé** : Edge, Windows, vraie capture de souris (simulée), carte graphique.

### 31/10/2026 : version 1.1.2 : documents du lien d'un tableau

- **Documents** : manuel FR/EN (tableau des champs : ligne `link` ; § 37.1 : le lien, ses règles d'adresse, la pose en vue globale ou en promenade, le test `lien_image.py`) ; `docs/samples/region.zones.sample.json` (la zone `painting-1` porte un `link`) ; README des samples FR/EN. `HISTORIQUE`/`HISTORY` : encore à faire.
- **Constat documenté, non corrigé** : le clic de pose d'une zone est ignoré en promenade (`viewer_tpl.html`, `viewer.walking`) alors que le bouton reste sur « Pose ACTIVE » ; seule la touche P pose. Correction du bouton ou clic de pose en promenade : décision de Klaatou en attente.

### 31/10/2026 : version 1.1.1 : lien d'un tableau (zone `image`)

- **Nouveau** : une zone `image` accepte une clé facultative `link` (adresse `http(s)` ou page relative à la page, par exemple `galerie.html`). Le clic sur le tableau, ou la touche E devant lui, ouvre le lien dans un nouvel onglet, comme une zone `url` ; infobulle et curseur main au survol. Éditeur : champ « Lien (page ouverte au clic ou à E, facultatif) ». `link` n'est écrit dans les zones que lorsqu'il est rempli (`core.js` `cleanZone`, `gen_tpl.py` `clean_zones`) : les fichiers de zones existants ne changent pas. Une page plus ancienne ignore `link` (le tableau s'affiche sans action). **Attention** : un ancien éditeur (`glb-viewer.html`) qui enregistre des zones perd les `link` : garder le viewer et la page à la même version.
- **Correction** : un tableau sans lien n'est plus une « zone proche » : plus d'invite « clic ou E : Image 8 » devant lui (E n'avait aucune action, `zoneTick` dans `core.js`). Un tableau dont l'image est introuvable n'est pas cliquable.
- **Sécurité** : seules les adresses `http(s)` passent (`okUrl`) ; `javascript:` est refusé (message « Lien invalide »).
- **Test** : `tests/lien_image.py` (nouveau). **Non essayé** : Edge, Windows, carte graphique, mode tuiles.

## 1.1.0 (31/10/2026)

### 31/10/2026 : publication 1.1.0 : documents bilingues à jour

- **Publication** : la 1.1.0 (31/10/2026) réunit les lots 1.0.1 à 1.0.4 et ceux du 30/10/2026 décrits plus bas. `VERSION` passe de `1.0.4` à `1.1.0` (le numéro mineur monte : des fonctions ont été ajoutées). Aucun fichier fabriqué ne change : `VERSIONS.json` reste tel quel (`glb2html.py` et `glb-viewer.html` 1.0.4, `index.html` 1.0.3, `carte.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py` 1.0.1).
- **Nouveautés de la 1.1.0** : zone `image` (tableau sur un mur, posé par clic ; sous-dossier `medias` ; nom souple, mode « numéro seul » et `imageExts` ; légende dans le nom du fichier ou dans `12.txt` ; images, légendes et `.glb` toujours revalidés) ; éditeur : dossier de la région et aperçu des images ; `--solid-materials` (clé `solidMaterials`) ; pointeur : nom du bâtiment (objet racine) ; message clair quand WebGL est indisponible ; un numéro de version par fichier (`VERSIONS.json`) et marque de chaque fichier ; serveur de présence : console (séquences du terminal, commande `version`) et lignes « requête http » derrière un relais ; note pour les créateurs.
- **Documents** : manuel § 37 (nouveau) et §§ 3, 27.3, 27.4, 34.4, 36.5 ; `PROCEDURES` §§ 4, 5, 9, 11 (la commande `version` se compare à la liste de `build.py`, plus au fichier `REVISION`) ; historiques ; README ; `docs/samples/README` ; vue d'ensemble ; `CLAUDE.md` ; `REPRISE.md` ; tout en français et en anglais. `REFERENCE_OPTIONS.md` n'a pas changé (la ligne `--solid-materials` y est déjà).
- **Notes de la release GitHub** (à joindre : `galerie-photos.zip` et `region-simple.zip`, fabriqués par `python fabriquer_paquets.py`) : les trois puces anglaises (Release, What is new, Documents) ci-dessous.

### 31/10/2026 : version 1.0.4 : un numéro de version par fichier

- **Changement** : chaque fichier fabriqué qui porte un numéro (`glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py`) affiche **son propre** numéro, qui ne change que lorsque le contenu de CE fichier change. `VERSION` reste le compteur de lots. Avant, `build.py` écrivait le numéro du lot dans tous ces fichiers, même quand leur code n'avait pas bougé.
- **Mécanisme** : `build.py` fabrique tout avec un numéro neutre, calcule l'empreinte de chaque fichier et la compare à celle de `VERSIONS.json` (nouveau fichier du dépôt : dernière empreinte et numéro du lot qui a modifié le fichier). Seul un fichier dont l'empreinte a changé prend le numéro du lot courant ; puis tout est refabriqué avec les vrais numéros. `python build.py` affiche le numéro de chaque fichier et marque ceux modifiés dans le lot ; il met `VERSIONS.json` à jour (à commiter avec le lot, sauf avec `--out`). Option `--empreintes FICHIER` : écrit les empreintes neutres et s'arrête (sert à reconstituer l'historique).
- **Numéros reconstitués depuis l'historique** (chaque lot 1.0.0 à 1.0.3 fabriqué avec un numéro neutre) : `glb2html.py` 1.0.3, `glb-viewer.html` 1.0.3, `index.html` 1.0.3, `carte.html` 1.0.1, `presence_server.py` 1.0.1, `oar2glb.py` 1.0.1, `glb2tiles.py` 1.0.1. Dans ce lot, `glb2html.py` et `glb-viewer.html` passent à 1.0.4 (le code de fabrication a changé) ; `index.html` est identique octet pour octet à celui de la 1.0.3.
- **Détail** : le numéro affiché par une page (« Copier le diagnostic ») est celui de son fichier : page exportée = `glb2html.py`, coquille modulaire = `index.html`, viewer = `glb-viewer.html`. Le texte de `core.js` porte pour cela le marqueur `__CORE_VERSION__` (remplacé à la génération de la page ou de la coquille) ; `gen_tpl.py` reçoit les constantes `SHELL_VERSION` et `MAP_VERSION`.
- **Test** : `glb2tiles`, `oar2glb`, `v34`, `v36_viewer_lang`, `v37`, `v39` et `image_diag` lisent le numéro du bon fichier dans `VERSIONS.json` au lieu du fichier `VERSION`.

### 31/10/2026 : version 1.0.3 : images, légendes et `.glb` à jour aussi quand le fichier remplacé est plus vieux

- **Correction** : la 1.0.2 revalidait avec `cache: 'no-cache'`, ce qui ne détecte qu'un fichier **plus récent** : un serveur (`http.server`, mesuré) répond « inchangé » à un fichier plus vieux que la copie du navigateur, par exemple un dossier précédent remis en place avec ses anciennes dates. Maintenant, avant chaque image, légende ou `.glb`, la page envoie une requête `HEAD` sans cache, compose une empreinte (`ETag` ou `Last-Modified`, plus la taille) et lit le fichier à l'adresse `fichier?v=empreinte` : dans le cache si l'empreinte est connue (aucun retéléchargement d'un fichier inchangé), sur le réseau sinon. Un fichier remplacé, plus vieux ou plus récent, change d'empreinte donc d'adresse. Sans empreinte possible (ni `ETag` ni `Last-Modified`, `HEAD` refusé) : `cache: 'reload'`, toujours juste mais avec téléchargement complet à chaque ouverture. Un fichier absent (404) est détecté par le `HEAD`, sans téléchargement.
- **Inchangé** : les tuiles, `index.html`, `lib/` et `favicon.ico` gardent le cache normal du navigateur.
- **Test** : `tests/image_cache_vieux.py` (fichier plus vieux, fichier inchangé non retéléchargé, serveur sans `Last-Modified`) ; `tests/image_zone.py` attend aussi que la zone sans image soit masquée avant de la lire.

### 31/10/2026 : version 1.0.2 : images, légendes et `.glb` toujours revalidés (plus de cache périmé)

- **Correction** : une image remplacée sous le même nom (une copie garde l'ancienne date du fichier) restait affichée tant que le cache du navigateur n'était pas vidé, même après Ctrl+F5 : une balise `img` n'offre aucun réglage de cache. La page demande maintenant chaque image par `fetch` avec `cache: 'no-cache'` (le navigateur revalide auprès du serveur : fichier inchangé = réponse « inchangé », sans retéléchargement), puis la charge depuis une adresse `blob:`. Même réglage pour les fichiers texte des légendes et pour le `.glb` entier de la page modulaire. Une erreur HTTP reste un échec (candidat suivant) ; si `fetch` est impossible (autre site sans CORS, `file://`), le chargement direct d'avant sert de repli ; adresses `data:` et `blob:` inchangées.
- **Inchangé** : les tuiles (régions en tuiles), `index.html`, `lib/` et `favicon.ico` gardent le cache normal du navigateur.
- **Test** : `tests/image_cache.py` ; `tests/image_medias.py` et `tests/image_numero.py` lisent maintenant le fichier lu dans le diagnostic des images (`imageDiag`), l'adresse de l'image étant devenue `blob:` ; `tests/image_diag.py` lit le numéro dans `VERSION` au lieu de le coder en dur ; `tests/image_zone.py` attend toutes les images avant de les lire.

### 31/10/2026 : version 1.0.1 (numéro de lot) et diagnostic des images

- **Changement** : à partir de ce lot, `VERSION` prend un numéro de correctif à chaque patch livré (`1.0.1`, `1.0.2`…), pour voir d'un coup d'œil si le générateur, la page et le viewer sont à jour : la version s'affiche dans la ligne `[OK]` du générateur, dans l'aide de la page, dans le titre du viewer et dans « Copier le diagnostic » ; `config.json` la reçoit (`--update` signale le changement). Décision de Klaatou du 31/10/2026 (elle remplace la règle 15 « jamais de mon initiative » pour ces numéros de correctif). La publication (étiquette, `1.1.0` puisque des fonctions ont été ajoutées) reste à décider par lui.
- **Ajout** : « Copier le diagnostic » liste une ligne par zone image : zone, cible, fichier effectivement lu (dossier `medias` ou dossier de la région) et légende avec sa source (nom du fichier ou fichier texte), ou masquée.
- **Test** : `tests/image_diag.py`.

### 31/10/2026 : sous-dossier `medias` de la région

- **Ajout** : les images des zones `image` et leurs fichiers texte (`12.txt`) se rangent dans un sous-dossier **`medias`** de la région (à côté du `.glb`). La page, l'éditeur et le générateur cherchent d'abord dans `medias/`, puis dans le dossier de la région : les images déjà en place continuent de marcher. Le nom dans la zone reste le nom du fichier (`12`, `12-Titre.jpg`), sans `medias/`. Clé facultative `mediaDir` de la config (`"mediaDir": ""` : aucun sous-dossier ; un autre nom, par exemple `"medias2"`, pour la page et l'éditeur ; le générateur cherche toujours `medias`). Ordre de recherche d'un numéro seul : toutes les extensions dans `medias/`, puis toutes dans le dossier de la région.
- **Test** : `tests/image_medias.py`.

### 31/10/2026 : mode « numéro seul » : la page cherche elle-même l'image et son titre

- **Ajout** : une zone `image` dont le nom n'a pas d'extension (`12`) n'a plus besoin d'être complétée : la page essaie `12.jpg`, `12.jpeg`, `12.png`, `12.webp`, `12.gif`, `12.avif` dans cet ordre et garde le premier fichier trouvé (clé facultative `imageExts` de la config, par exemple `"imageExts": "png,jpg"` ; absente : l'ordre ci-dessus). Les extensions absentes donnent des réponses 404 dans la console du navigateur : c'est normal. Ne marche qu'en `http`, comme toutes les images.
- **Ajout** : titre dans un fichier texte voisin : la première ligne non vide de `12.txt` (UTF-8, 200 caractères au plus) devient la légende sous l'image ; sans `12.txt`, la légende vient du nom du fichier après le premier tiret (`12-Titre.jpg`). Le fichier texte se lit à chaque chargement de la page : modifier `12.txt` suffit, sans relancer le générateur. Dans l'éditeur, les deux se lisent dans le dossier de la région choisi.
- **Changement** : quand `12.jpg` (ou une autre extension) existe, l'éditeur et le générateur **laissent** le nom `12` (ils l'annoncent) ; ils ne complètent plus que les noms du type `12-Titre.jpg`, que la page ne peut pas deviner.
- **Test** : `tests/image_numero.py`.

### 30/10/2026 : le générateur complète les noms d'image sans extension

- **Ajout** : `glb2html.py` complète lui-même le nom d'une zone `image` écrit sans extension (`12`) d'après les fichiers du dossier de la page (celui du `-o`, à côté du `.glb`) : `12-Cezanne - Apples and Oranges.jpg`. Même règle que dans l'éditeur (jpg, jpeg, png, webp, gif, avif, bmp ; `12.ext` ou `12-…` ; `12` ne prend pas `120-…` ; premier par ordre alphabétique, signalé). Valable à la génération, avec `--update`, `--zones-only` et pour les zones modulaires ; une page hébergée ne peut pas lister un dossier, c'est donc le générateur qui écrit le vrai nom. Il affiche chaque nom complété, les doublons et les noms sans fichier (laissés tels quels). Un nom avec extension, un chemin ou une adresse ne sont jamais modifiés. Après avoir **ajouté** une image dans le dossier, il faut relancer le générateur.
- **Test** : `tests/image_noms_gen.py`.

### 30/10/2026 : image souple : les noms sans extension sont complétés après le choix du dossier

- **Correction** : avec `patch_image`, un nom tapé sans extension (`12`) restait tel quel quand le dossier de la région n'était pas encore autorisé dans la session de l'éditeur (cause lue : `regionDirQuiet`, `viewer_tpl.html`, ne rend le dossier que s'il est déjà autorisé), et rien ne réessayait ensuite. Maintenant : (1) après « Choisir le dossier de la région », tous les noms d'image sans extension sont complétés d'un coup ; (2) en ouvrant une zone dont le nom n'a pas d'extension, il est complété si le dossier est déjà autorisé ; (3) tant qu'il n'est pas complété, la ligne sous le champ « Image » le dit en clair.

### 30/10/2026 : champ image souple et légende (`1` → `1.jpg` ou `1-Titre.png`)

- **Ajout** : dans la zone `image` de l'éditeur, tu peux taper juste `1`. Avec le dossier de la région choisi, l'éditeur cherche `1.jpg`, `1.png`, `1.webp`… (jpg, jpeg, png, webp, gif, avif, bmp, casse ignorée) ou `1-Nom.jpg` (`1` ne prend pas `10-…`), et **écrit le vrai nom de fichier** dans la zone : la page exportée n'a aucune liste à lire. Plusieurs fichiers correspondent : le premier par ordre alphabétique est pris et l'éditeur le signale. Aucun fichier, ou aucun dossier choisi : l'éditeur le dit et laisse le texte tel quel. Un nom avec extension, un chemin ou une adresse ne sont jamais modifiés.
- **Ajout** : légende en petit sous l'image, dans l'éditeur et dans la page exportée : le texte entre le premier `-` du nom de fichier et l'extension (`1-Soleil_couchant.jpg` : « Soleil couchant », `_` devient espace). Pas de tiret : pas de légende. Image introuvable dans la page exportée : la légende disparaît avec elle.
- **Test** : `tests/image_legende.py`.

### 30/10/2026 : matériaux rendus opaques (`--solid-materials`) : fin du « voir à travers » les murs en BLEND

- **Correction** : un mur dont le matériau glTF est en `BLEND` laissait voir à travers lui le comptoir, le socle et l'éclairage (constaté et reproduit sur `Mesh_Store.glb`, matériau `pbrmat-229153941891471516`). Cause lue : `GLTFLoader.js:3514-3517` (three 0.160.0) met `depthWrite = false` sur tout matériau `BLEND`, et `core.js` ne le remettait à `true` que pour le feuillage : le mur ne remplit pas le tampon de profondeur et les objets transparents derrière lui sont dessinés par-dessus. Ce n'était ni l'alpha (essai `OPAQUE` du fichier), ni des faces à l'envers (`doubleSided: true` ne change rien au rendu).
- **Ajout** : option `--solid-materials TEXTES` (clé `solidMaterials` de la config, vide par défaut : rien ne change). Les matériaux dont le nom contient un des textes (séparés par des virgules, casse ignorée ; `=nom` : nom exact) passent en pleins : `transparent = false`, `depthWrite = true`, `alphaTest = 0.5` (les texels à moitié transparents ou plus sont retirés, le reste est plein ; sans ce seuil, les texels à alpha nul, noirs en dessous, formaient une plaque noire). S'applique à la page exportée, à l'éditeur et aux tuiles ; modifiable à chaud par `setCfg` (retour à l'état d'origine si le matériau sort de la liste). Le feuillage garde son traitement. `--update` conserve la clé. Dans l'éditeur, le champ « Matériaux rendus pleins » des réglages (section rendu, sous le seuil des feuillages) la règle à chaud ; elle est enregistrée avec les réglages et exportée en `--solid-materials`.
- **Test** : `tests/solid_materiaux.py`.

### 30/10/2026 : le pointeur donne le nom de l'objet racine ; guide du trou décoché par défaut

- **Ajout** : l'étiquette du pointeur (page exportée, option `--names`) et le panneau « Visé » de l'éditeur donnent en gras le nom de l'**objet racine** (le plus haut ancêtre nommé, c'est-à-dire le nom du bâtiment tel que `extraire_batiments.py --list` le donne), et le sous-élément en petit (« élément : prim0-mesh »). Avant : le sous-élément en gras et seulement le parent le plus proche. Les enveloppes techniques (modèle, tuiles) sont ignorées. Les noms utilisés par les zones (champ `mesh`) ne changent pas. Clé `page.pick.parent` remplacée par `page.pick.part`. Test : `tests/pointeur_objet.py`.
- **Modification** : la case « Afficher le guide du trou (non exporté) » du viewer est décochée par défaut (`guide: false`). Une valeur déjà enregistrée dans un fichier de réglages garde la priorité.

### 30/10/2026 : zone « image », aperçu depuis le dossier de la région (éditeur)

- **Ajout** : dans l'éditeur (`glb-viewer.html`), le bouton « Choisir le dossier de la région (aperçu des images) », sous le champ « Image » d'une zone `image`, fait lire les images dans le dossier de la région, à côté du `.glb` (sous-dossiers acceptés, `..` refusé), au lieu de les chercher à côté de la page. Le dossier est en lecture seule et mémorisé par région avec celui de l'enregistrement des zones (Edge et Chrome seulement) ; sans lui, ou si l'image n'y est pas, rien ne change. Les pages exportées ne changent pas. Test : `tests/image_dossier.py` (dossier de remplacement OPFS ; la vraie fenêtre de choix n'est pas essayée).

### 30/10/2026 : zone « image », étiquette de l'éditeur

- **Correctif** : dans l'éditeur, l'étiquette d'une zone `image` n'est plus coupée quand le mur a des reliefs devant elle (test de profondeur coupé pour cette étiquette). Test : `tests/image_zone.py`.

### 30/10/2026 : zone « image », dossier de la région

- **Correctif** : dans une page qui charge une région par la coquille (`index.html?region=dossier/NOM`), les images des zones `image` se cherchent dans le dossier de la région, à côté du `.glb`, et non à côté de la page ; une page du dossier de la région ou un fichier autonome ne changent pas. L'éditeur affiche sous le champ « Image » l'adresse exacte où l'image est cherchée. Test : `tests/image_zone.py` (région en sous-dossier, coquille à la racine).

### 30/10/2026 : marque (empreinte) de chaque fichier fabriqué

- **Ajout** : `build.py` calcule pour chaque fichier de `dist\` une marque, les 8 premiers caractères de son SHA-256, et la liste à la fin du build. `presence_server.py`, `oar2glb.py` et `glb2tiles.py` l'affichent (`--version`, « version » de la console, première ligne du journal, ligne de démarrage) : elle change si et seulement si le fichier change. Le fichier `REVISION` et sa règle disparaissent. Test : `tests/marque.py`.

### 30/10/2026 : message clair quand WebGL est indisponible

- **Correctif** : quand le navigateur refuse de créer le contexte WebGL (accélération matérielle coupée : les navigateurs Chromium récents ne se replient plus sur le rendu logiciel), la page de région et le viewer affichent un message avec les pistes (autre navigateur, option `--enable-unsafe-swiftshader`, accélération réactivée) au lieu de rester sur « Chargement… » ou de ne rien faire (`core.js`, `webglMissing`). Test : `tests/webgl_absent.py`.

### 30/10/2026 : zone « image »

- **Ajout** : type de zone `image`, un tableau plaqué contre un mur. Posé par clic sur un mur dans l'éditeur (orienté d'après la face touchée, 2 cm devant ; sol et plafond refusés), largeur et hauteur réglables (hauteur 0 = d'après l'image), fichier relatif à la page ou adresse http(s) ou `data:`. Image introuvable : rien dans la page exportée, un panneau dans l'éditeur. Ouverte du disque, la page ne peut pas charger l'image (le navigateur la refuse) : rien n'est affiché. Test : `tests/image_zone.py`. Documents pas encore mis à jour (voir `REPRISE.md`).

### 30/10/2026 : console de modération, version et révision

- **Correctif** : les séquences que le terminal envoie dans la console du serveur (réponses à tmux, flèches, molette, couleur du texte) sont retirées de la ligne avant l'exécution ; avant, elles faisaient répondre « commande inconnue » aux premières commandes (`presence_server.py`, `clean_console_line`).
- **Ajout** : commande `version` de la console, et première ligne de `aide` : la version suivie de la **révision**, tirée du nouveau fichier `REVISION` à la racine (date jj/mm/aaaa et lettre, `30/10/2026a`) et remplacée par `build.py` dans le fichier de `dist\`. La révision change à chaque patch qui modifie le code livré ; `VERSION` et l'étiquette ne changent toujours qu'à une publication. Elle s'affiche aussi sur la ligne de démarrage et avec `--version`. Test : `tests/console.py`.

### 30/10/2026 : adresse des lignes « requête http » derrière un relais

- **Correctif** : derrière un relais (`--proxy-header`, par exemple Tailscale Funnel), les lignes « requête http » donnaient l'adresse du relais (`127.0.0.1`) au lieu de celle du visiteur, et le compte « depuis la dernière ligne de cette adresse » mélangeait tous les visiteurs. Elles donnent maintenant la première adresse de l'en-tête, comme les connexions WebSocket (`presence_server.py`, `empty_conn_ip`). Les lignes « connexion vide » et « requête illisible » n'ont aucun en-tête lu : elles gardent l'adresse du relais. Visible seulement avec `websockets` 14 et 15. Test : `tests/http_proxy.py`. `VERSION` ne change pas.

### 30/10/2026 : VM, écran noir

- **Documents** : `PROCEDURES` § 11, point 8 : l'écran noir de la console de la VM est constaté deux fois, ce qui est écarté (extinction de l'écran, console texte), ce qui l'a ramené (Ctrl+Alt+Suppr depuis VMware) et les deux commandes à lancer avant de le faire. Cause toujours non établie. Aucun changement de code ni de numéro de version.

### 29/10/2026 : note pour les créateurs

- **Documents** : nouvelle note `docs/fr/CREATEURS.md` (et `docs/en/CREATORS.md`) à remettre à un créateur accueilli sur un serveur de présence : origine à donner, préfixe de salon et `room`, `--presence-url`, refus affichés par la page, journal des visites, ce que le serveur enregistre (valeurs par défaut du code, puis choix du serveur de démonstration de Klaatou), ce que le créateur ne contrôle pas, ce qui a été essayé. Renvoi depuis le manuel § 34.5. Aucun changement de code ni de numéro de version.

### 29/10/2026 : alignement du fichier de service

- **Documents** : `web3d-presence.service` (racine du dépôt) : `NOM_USER` devient `UTILISATEUR`, comme dans `PROCEDURES` § 11 et `REPRISE.md`. Aucun changement de code ni de numéro de version.

## 1.0.0 (29/10/2026)

### 29/10/2026 : numérotation 1.0.0, documents revus

- **Numérotation** : la v52 devient la **1.0.0** (les étiquettes `v14` à `v52` restent). Schéma `X.Y.Z` (majeur.mineur.correctif) : une publication qui ajoute une fonction donne `1.1.0`, `1.2.0`... ; une publication de correctifs seuls donne `1.0.1` ; un changement qui casse l'existant (renommage sans alias, format de fichier incompatible) donne `2.0.0`. `VERSION` s'écrit `1.0.0 (29/10/2026)`, l'étiquette `v1.0.0`. `VERSION` et l'étiquette ne changent que lorsque Klaatou décide une publication ; les lots intermédiaires restent des entrées « Non publié ». Les noms de `patch_vNNx.py` et de `tests/vNN.py` ne changent pas. Manuel § 36.5.
- **Documents** : `PROCEDURES` (FR et EN) revues : en-tête, commande d'étiquette, exemple de version, touches G / V / M / R, bannissement (IPv4 exacte, IPv6 par `/64`), nouveau paragraphe « VM Debian 13 : service permanent avec console de modération » (essayé le 29/10/2026 : `reboot`, `tmux kill-server`) ; vue d'ensemble, titres du manuel, `CLAUDE.md` mis à jour ; nouveaux `docs/samples/README.fr.md` et `docs/samples/README.md` (présentation des 13 fichiers d'exemple, `tests/samples.py` les vérifie).
- **Documents** : `PROCEDURES` § 11 (FR et EN) : textes de `lance_presence.sh` et de l'unité `web3d-presence.service` de la VM Debian 13 (utilisateur et dossier remplacés par `UTILISATEUR`), `tmux` ajouté aux paquets `apt`.

### 29/10/2026 : commande `pseudos`
- **Serveur de présence** : la commande de console `pseudos [filtre]` (alias `names`, `noms`) liste les pseudos réservés : pseudo tel qu'écrit, code `#XXXX` du propriétaire, dernière venue, date de libération automatique, « (connecté) » si le propriétaire est en ligne ; le filtre garde les pseudos qui contiennent un morceau de texte. Complète `oublier <pseudo>`. `tests/oublier.py` étendu. Manuel § 36.2. **Relancer le serveur de présence.** Demande de Klaatou.

### 29/10/2026 : IPv6 par `/64`, commande `oublier`, arrêt des essais de connexion
- **Serveur de présence, IPv6** : `--max-per-ip` et les bannissements (`bannir`) comptent maintenant l'IPv6 par préfixe `/64` (`ip_group`) : un abonné qui change la fin de son adresse ne les contourne plus. IPv4 inchangée ; une IPv4 écrite en IPv6 compte comme l'IPv4 ; un ancien bannissement garde son adresse exacte. La console et le journal gardent l'adresse complète. `tests/ipv6.py` (nouveau). Manuel § 36.3. **Relancer le serveur de présence.**
- **Serveur de présence, commande `oublier <pseudo>`** : libère un pseudo réservé sans arrêter le serveur ni toucher à `presence_identities.json` (écrit au journal ; signale un propriétaire connecté). `tests/oublier.py` (nouveau). Manuel § 36.2.
- **Page, essais de connexion** : après **5 essais** sans jamais s'être connectée (12 si la connexion avait été ouverte puis perdue), la page s'arrête au lieu de réessayer sans fin (`core.js`, constantes `PRES_TRIES_NEVER` et `PRES_TRIES_LOST`) ; la cartouche du pseudo dit « essais arrêtés : recharge la page pour réessayer ». `tests/essais_presence.py` (nouveau, une minute). Manuel § 36.4. Demandes de Klaatou.

### 29/10/2026 : `carte.html`, adresses sélectionnables
- **`carte.html`** : l'adresse affichée par la case « Afficher les adresses » se trouvait **dans le lien** de la vignette : dans un lien, un clic-glissé ne sélectionne pas le texte (ce n'était pas le zoom, essai sans zoom identique). Elle s'affiche maintenant **sous la vignette, hors du lien** : sélectionnable et copiable ; le zoom au survol reste sur la vignette. Chaque tuile est entourée d'une cellule (`.cell`). **Un redessin de la grille effaçait aussi la sélection** (à chaque relevé du serveur de présence) : la grille n'est plus redessinée que si les données ont changé (signature `lastSig`), et jamais tant qu'un texte de la grille est sélectionné (`drawLater`). Le zoom ne disparaît donc plus à chaque relevé. `tests/v52.py` (section 10), `tests/v47.py` adapté. Demande de Klaatou.

### 29/10/2026 : icône « 3D » des pages, remplaçable par un fichier `favicon.ico`
- **Toutes les pages** (coquille `index.html`, page autonome, `carte.html`, `glb-viewer.html`) : une icône « 3D » (texte blanc sur fond bleu foncé) est incorporée par défaut (petit SVG dans la balise `<link rel="icon">`) ; **si un fichier `favicon.ico` se trouve à côté de la page, elle l'adopte** : pour changer l'icône d'un site, il suffit de remplacer ce fichier, sans refaire aucune page. `python build.py` écrit un `favicon.ico` d'exemple dans `dist\` (16, 32, 48 et 64 px, à partir de `src/favicon.ico`) ; à copier avec `index.html`. Sans ce fichier, la page garde l'icône incorporée mais le serveur web voit une demande `favicon.ico` sans réponse (comme avant). Safari n'a pas été essayé. `tests/icone.py` (nouveau). Manuel § 36.1. **Pour la démo en ligne** : recopier `index.html`, `carte.html` et `favicon.ico` de `dist\`, relancer `ajout_og.py` (voir `REPRISE.md`, point 11).

### 28/10/2026 : la touche G devient une bascule
- **Page et viewer (`core.js`)** : en promenade, **G** capture la souris si elle est libre et la **libère** si elle est capturée (`toggleMouse`). Le bouton « Capturer la souris » ne fait que capturer : un pointeur capturé ne peut pas cliquer, donc l'étiquette ne change pas. Textes de l'état et de l'aide, manuel (touches, § 19.4, pavé de flèches), `CLAUDE.md` et `tests/v34.py` adaptés. Demande de Klaatou.

### 28/10/2026 : la souris ne se capture plus qu'à la demande
- **Page et viewer (`core.js`)** : un clic dans la vue, en promenade, ne capture plus la souris (le premier clic la capturait). La capture est volontaire : touche **G** ou bouton « Capturer la souris ». Sans capture, un clic, un double-clic (téléportation) et un clic sur une zone fonctionnent à l'endroit du curseur, et glisser avec le bouton enfoncé tourne la vue (comme après un Échap). Textes de l'aide, de l'état et de la barre du viewer, manuel (touches, § 19.4, § 29), `CLAUDE.md` et `tests/v34.py` adaptés. Demande de Klaatou.

### 28/10/2026 : serveur de présence, requêtes illisibles
- **Serveur de présence** : une requête qui n'est pas du HTTP (sondage du Bureau à distance Windows `mstshash`, début d'une connexion TLS, octets quelconques) écrivait une trace complète (`InvalidMessage`, « did not receive a valid HTTP request »). Une ligne « requête illisible » la remplace : sorte reconnue et début de la requête, au plus une par minute, par adresse et par sorte. Constaté sur le serveur de Klaatou (sondages d'Internet). `tests/v51_vides.py` et `tests/v52_http.py` adaptés. Manuel § 35.5. **Relancer le serveur de présence.**

### 28/10/2026 : `carte.html` sans serveur de présence
- **`carte.html`** : la case « Surveillance des arrivées (son et repère) » n'apparaît que si au moins une région a un serveur de présence (c'est le cas de la démo en ligne, qui n'en a pas). `tests/v52.py` (section 9) ; manuel § 35.2.

### 28/10/2026 : démo en ligne
- **Démo** : dépôt séparé `Klaatou/Web_3d_demo` publié avec GitHub Pages (`https://klaatou.github.io/Web_3d_demo/`) : régions PalmIsland et Hobbit reliées par des portails à cible relative, carte des mondes, sans serveur de présence. **README FR et EN** : lien « Essayer la démo en ligne », GIF cliquable.

### 27/10/2026 : lien vers la source du GIF
- **README FR et EN** : dans la légende du GIF, « Outworldz » renvoie à la page des OAR du site.

### 27/10/2026 : GIF de démonstration dans les README
- **README FR et EN** : GIF de la région PalmIsland (`docs/images/PalmIsland_demo.gif`) sous le titre, avec texte alternatif et légende (source : site Outworldz).

### 27/10/2026 : oar2glb, convoar introuvable
- **`oar2glb.py`** : le chemin par défaut de `convoar.exe` n'est plus écrit dans le code (c'était un chemin personnel) : variable `CONVOAR`, sinon `convoar` du PATH, sinon `convoar.exe` à côté de `oar2glb.py`. Quand il est introuvable, le message dit à quoi il sert, donne l'adresse de téléchargement et l'option `--convoar CHEMIN`. Aide, manuel et README à jour ; `tests/correctifs_v52.py`.

### 27/10/2026 : historique (tableau) et README
- **Documents** : dans `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md`, les lignes de la v49 à la v52 se trouvaient sous le titre « Commandes utiles », hors du tableau (qui s'arrêtait à la v48) : elles sont remises dans le tableau, avec les lignes « après v52 ». README FR et EN : `--convoar CHEMIN` dans la note du prérequis convoar.

### 27/10/2026 : historique à jour
- **Documents** : `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` : lignes « après v52 » (vue d'ensemble, crédits, prérequis convoar, fins de ligne, lot correctif).

### 27/10/2026 : lot correctif après l'audit
- **Serveur de présence** : plus aucun caractère de contrôle dans le journal (échappement de terminal, sonnerie) ; une requête HTTP pouvait les y faire entrer par son chemin depuis la ligne « requête http » de la v52. Créateurs : une origine `null` écrite sans guillemets est signalée et ignorée.
- **`.gitignore`** : ajoute `*.zones.json` (les fichiers de zones réels, avec d'éventuelles adresses Home Assistant ; `zones*.json` ne les couvrait pas) et `*.jsonl` (historique du chat, journal des visites), sauf `docs/samples/*.jsonl`.
- **Documents** : README FR et EN (Python 3.9 ou plus, fichiers à ne jamais committer, note convoar sur trois lignes) ; manuel § 20.8 (option inexistante retirée), § 34 (`null` entre guillemets), § 35.5 (journal sans caractère de contrôle).
- **Tests** : `tests/portail_interne.py` et `tests/v24.py` écartent la proposition de rendu léger, le pavé de commandes et la fenêtre Informations, qui couvraient leur cible (v41, v42, v46) ; `tests/v33.py` vérifie la reconstruction des grilles à vitesse normale et attend le texte d'aide de la v40 ; nouveau `tests/correctifs_v52.py`. Code : imports en double et variables inutilisées retirés (`gen_tpl.py`, `oar2glb.py`, `glb-stats.py`).

### 25/10/2026 : crédits dans les README

- **README** : section « Crédits » (français et anglais).

### 25/10/2026 : vue d'ensemble en une page

- **Documents** : `docs/fr/VUE_ENSEMBLE.md` et `docs/en/OVERVIEW.md` : ce qui marche, ce qui a été essayé ou non, ce qui reste à faire (essai depuis la VM, note pour les créateurs, souris, démo publique, numérotation, release), où lire quoi. Aucun changement de code ni de numéro de version.

## v52 (25/10/2026)

### 25/10/2026 : région en tuiles renommée, vue d'ensemble reliée aux tuiles

- **Page et viewer (`core.js`, `loadOverview`)** : le fichier `X.overview.glb` porte dans chaque nœud le chemin de sa tuile tel qu'il était au découpage (`extras.tile`, « X.tiles/T_3_0_0.glb »). Après un renommage des dossiers et des chemins de l'index (le binaire restant intact), plus aucune cellule n'était reliée à sa tuile : la vue d'ensemble restait visible sous les tuiles détaillées et les surfaces se recouvraient (moirures, plaques sombres, surtout sur le terrain et les rochers). La cellule est maintenant retrouvée par le nom du fichier de la tuile quand le chemin complet ne correspond pas (nom unique dans une région ; sinon la cellule reste visible, jamais de trou). On peut renommer une région à la main sans régénérer la vue d'ensemble. `tests/v52_renom.py`.
- **Page and viewer (`core.js`, `loadOverview`)**: the `X.overview.glb` file carries in each node the path of its tile as it was when the region was split (`extras.tile`, "X.tiles/T_3_0_0.glb"). After renaming the folders and the index paths (the binary being untouched), no cell was linked to its tile any more: the overview stayed visible under the detailed tiles and the surfaces overlapped (moire, dark patches, mostly on terrain and rocks). The cell is now found by the tile's file name when the full path does not match (unique in a region; otherwise the cell stays visible, never a hole). A region can be renamed by hand without regenerating the overview. `tests/v52_renom.py`.

### 25/10/2026 : serveur de présence, requêtes HTTP ordinaires sur le port

- **Serveur de présence** : avec `websockets` 14 et 15, une requête HTTP ordinaire sur le port du serveur (navigateur qui ouvre son adresse, robot, test) écrivait une trace complète (« opening handshake failed », `InvalidUpgrade`, « invalid Connection header: keep-alive ») alors que le client reçoit bien « 426 Upgrade Required ». Une ligne `requête http` la remplace : adresse, chemin, hôte, agent et raison, au plus une par minute et par adresse. Les requêtes mal formées et les autres erreurs restent affichées en entier. `tests/v52_http.py` (variables `WS_OLD`, `WS_OLD2`). **Relancer le serveur de présence.**
- **Presence server**: with `websockets` 14 and 15, an ordinary HTTP request on the server port (a browser opening its address, a robot, a test) wrote a full trace ("opening handshake failed", `InvalidUpgrade`, "invalid Connection header: keep-alive") although the client does get "426 Upgrade Required". An `http request` line replaces it: address, path, host, agent and reason, at most one per minute and per address. Malformed requests and other errors are still shown in full. `tests/v52_http.py` (variables `WS_OLD`, `WS_OLD2`). **Restart the presence server.**

### 25/10/2026 : repère visuel des arrivées, agrandissement des vignettes à 400 px

- **`carte.html`** : quand la surveillance est cochée, la tuile de la région où quelqu'un vient d'arriver est marquée : contour en pointillés qui clignote, fond jaune et le texte « ● arrivée hh:mm » (jamais la couleur seule ; sans clignotement si le système demande de réduire les animations). Le repère reste jusqu'au survol de la tuile ; décocher la case l'efface. La case devient « Surveillance des arrivées (son et repère) ». Agrandissement des vignettes porté de 320 à 400 px au plus (`carte.html` et carte ouverte par M). **Décompte des régions** (« 12 régions · Total : … ») au-dessus de la grille. **Français : visiteurs et promeneurs sur deux lignes** dans les tuiles (cle `map.sep` / `page.map.sep`, « \n » en français, « · » en anglais ; `white-space: pre-line`), le total reste sur une ligne.
- **`carte.html`**: when the alert is checked, the tile of the region where someone just arrived is marked: dashed outline that blinks, yellow background and the text "● arrival hh:mm" (never colour alone; no blinking if the system asks for reduced motion). The marker stays until the tile is hovered; unchecking the box clears it. The checkbox becomes "Arrival alert (sound and marker)". Thumbnail enlargement raised from 320 to 400 px at most (`carte.html` and the map opened with M). **Region count** ("12 regions · Total: …") above the grid. **French: visitors and walkers on two lines** in the tiles (key `map.sep` / `page.map.sep`, line break in French, " · " in English; `white-space: pre-line`), the total stays on one line.

### 25/10/2026 : carte.html (total, surveillance sonore, agrandissement), « promeneur », case « Afficher la mer »

- **`carte.html` et carte autonome `--map-page`** : ligne « Total : N visiteurs · N promeneurs » au-dessus de la grille (chaque salon compté une fois ; avec un ancien serveur sans `visitors`, promeneurs seulement) ; case « Surveillance sonore » (mémorisée, clé `glb2html_map_alert`) : une hausse du nombre de visiteurs d'un salon de la carte entre deux relevés joue les deux notes montantes de l'arrivée d'un promeneur et note « dernière arrivée : région, hh:mm » ; le premier relevé d'un serveur ne sonne jamais ; le son démarre au premier clic dans la page (règle du navigateur, dite en texte). Délais d'interrogation en tête du script de la page : `POLL_MS` (10 000 ms) et `POLL_ALERT_MS` (5 000 ms, surveillance cochée). Agrandissement de la vignette au survol (souris seulement, 320 px au plus), aussi dans la carte ouverte par M.
- **Texte** : « 1 promeneur », « N promeneurs » à la place de « en promenade » (français) ; « walker » / « walkers » à la place de « walking » (anglais) ; `tests/v47.py` adapté.
- **Réglages de la page** : case « Afficher la mer » avant « Mer animée » (seulement si la page a une mer) ; mer masquée : « Mer animée » et « Vagues » grisés ; choix retenu avec les autres réglages (`glb2html_opts_SALON`), « Valeurs d'origine » la remet. Une page faite avec `--no-sea` ignore un ancien choix retenu.
- **`carte.html` and `--map-page`**: a line "Total: N visitors · N walkers" above the grid (each room counted once; with an old server without `visitors`, walkers only); "Sound alert" checkbox (remembered, key `glb2html_map_alert`): a rise in a map room's visitor count between two polls plays the two rising notes of a walker arrival and notes "last arrival: region, hh:mm"; a server's first poll never sounds; sound starts at the first click on the page (browser rule, stated in text). Polling delays at the top of the page script: `POLL_MS` (10,000 ms) and `POLL_ALERT_MS` (5,000 ms, alert checked). Thumbnail enlarged on hover (mouse only, 320 px at most), also in the map opened with M.
- **Text**: "1 promeneur" / "N promeneurs" instead of "en promenade" (French); "walker" / "walkers" instead of "walking" (English); `tests/v47.py` adapted.
- **Page settings**: "Show the sea" checkbox before "Animated sea" (only if the page has a sea); sea hidden: "Animated sea" and "Waves" greyed out; choice kept with the other settings (`glb2html_opts_ROOM`), "Default values" restores it. A page made with `--no-sea` ignores an old remembered choice.

## v51 (25/10/2026)

### 25/10/2026 : adresse de présence « même nom que la page »

- **Page, fenêtre Carte, `carte.html`, journal des visites, viewer** : une adresse de présence peut s'écrire `ws://*:PORT` ; l'étoile est remplacée par le nom avec lequel la page a été ouverte (`presUrl` dans `core.js`, `template.html` et la page de carte de `gen_tpl.py` ; disque et viewer : `127.0.0.1` ; `ws://0.0.0.0` toujours corrigé). Corrige les connexions vides et les compteurs absents quand `carte.html` ouverte par un nom public visait une adresse du réseau local. Message d'erreur de présence avec l'adresse résolue. Aide de `--presence-url` et message de démarrage du serveur (`py.presence.star_hint`), `REFERENCE_OPTIONS.md`. Manuel § 34.10 (FR, EN), procédures § 6 point 4, historique, `tests/v51_etoile.py`.
- **Page, Map window, `carte.html`, visit log, viewer**: a presence address can be written `ws://*:PORT`; the star is replaced with the name the page was opened with (`presUrl` in `core.js`, `template.html` and the map page of `gen_tpl.py`; disk and viewer: `127.0.0.1`; `ws://0.0.0.0` still corrected). Fixes the empty connections and missing counters when `carte.html` opened through a public name targeted a local network address. Presence error message with the resolved address. `--presence-url` help and server start-up message (`py.presence.star_hint`), `REFERENCE_OPTIONS.md`. Manual § 34.10 (FR, EN), procedures § 6 item 4, history, `tests/v51_etoile.py`.

### 25/10/2026 : connexions vides du serveur de présence

- **Serveur de présence** : avec `websockets` 14 et 15, chaque connexion TCP fermée sans requête (préconnexion d'un navigateur, test de port, robot) écrivait une trace complète « opening handshake failed » (EOFError) dans la console. Un filtre sur le journal `websockets.server` la remplace par une ligne « vide » (console et `presence.log`) avec l'adresse de l'appelant, masquée selon `--log-ip`, au plus une par minute et par adresse ; les autres erreurs restent affichées. Livré d'abord en v52, rattaché à la v51 le 25/10/2026 (étiquette `v52` supprimée). Manuel § 34.9 (FR, EN), historique, README, `tests/v51_vides.py` (variable `WS_OLD` pour une ancienne version de `websockets`).
- **Presence server**: with `websockets` 14 and 15, each TCP connection closed without a request (browser preconnection, port test, robot) wrote a full "opening handshake failed" trace (EOFError) to the console. A filter on the `websockets.server` log replaces it with an "empty" line (console and `presence.log`) with the caller's address, masked according to `--log-ip`, at most one per minute and per address; other errors are still shown. First delivered as v52, attached to v51 on 25/10/2026 (`v52` tag removed). Manual § 34.9 (FR, EN), history, README, `tests/v51_vides.py` (`WS_OLD` variable for an old `websockets` version).

### 25/10/2026 : documents des créateurs

- **Manuel** (FR et EN) : § 34 (créateurs sur le serveur de présence : fichier, origine, préfixe, limites, ce que voit le visiteur, console, limites de la méthode), § 27.1 et § 27.10 (`presence_creators.json` champ par champ), titre et résumé (v51). **Procédures** § 6, point 7 : accueillir un créateur. **Historique** et **README** (FR et EN) : v51, commande `creators`, `presence_creators.json` à ne jamais committer.
- **Manual** (FR and EN): § 34 (creators on the presence server: file, origin, prefix, limits, what the visitor sees, console, limits of the method), § 27.1 and § 27.10 (`presence_creators.json` field by field), title and summary (v51). **Procedures** § 6, item 7: welcoming a creator. **History** and **README** (FR and EN): v51, `creators` command, `presence_creators.json` never to be committed.

### 25/10/2026 : créateurs sur le serveur de présence

- **Serveur de présence** : option `--creators FICHIER` (`presence_creators.json`, relu à chaud, sans relancer le serveur). Chaque créateur déclare les origines de ses pages, un préfixe de salon (`alice.` ; l'hôte n'en a pas et garde tous les autres salons), `maxWalkers`, `maxRooms`, `off`. Une page d'une origine non déclarée, d'un créateur suspendu, un salon hors du préfixe ou un salon de trop sont refusés (message `refused`, code 4003, ligne « refus » au journal) ; promeneurs au plus par créateur à l'arrivée et au passage en promenade. Commande de console `creators`. Sans `--creators`, rien ne change. Correction : un refus (bannissement, salon complet) ne laisse plus de salon vide. **Page et viewer** : le refus est affiché avec sa raison, sans nouvelle tentative. `.gitignore` : `presence_creators.json`. Exemple `docs/samples/presence_creators.sample.json`, `tests/v51.py`, `tests/samples.py`.
- **Presence server**: `--creators FILE` option (`presence_creators.json`, re-read on change, no server restart). Each creator declares the origins of his pages, a room prefix (`alice.`; the host has none and keeps all other rooms), `maxWalkers`, `maxRooms`, `off`. A page from an undeclared origin, from a suspended creator, a room outside the prefix or one room too many are refused (`refused` message, code 4003, "refusal" log line); walkers at most per creator on arrival and when switching to walking. Console command `creators`. Without `--creators`, nothing changes. Fix: a refusal (ban, full room) no longer leaves an empty room. **Page and viewer**: the refusal is shown with its reason, without retrying. `.gitignore`: `presence_creators.json`. Sample `docs/samples/presence_creators.sample.json`, `tests/v51.py`, `tests/samples.py`.

## v50 (25/10/2026)

### 25/10/2026 : textes et documents à jour

- **README** (FR et EN, même plan) : à jour jusqu'à la v50 (fichiers `index.html` et `carte.html`, organisation d'un site, `--scan-sites`, carte des mondes, résumé de la page, tableau des touches complet avec K, L, O, serveur de présence, tests) au lieu des nouveautés v33 à v37. **Manuel** (FR et EN) : titre et résumé (v50), touche K au § 2. **Procédures** (FR et EN) : § 4 (patch, copie de `index.html` et `carte.html` dans `Sites\`, `--update` avec la coquille de la racine, serveur relancé à chaque version), § 7 (carte par `--scan-sites` et `carte.html`), § 8. **Serveur de présence** : le message de démarrage cite `rooms` et `visits-key`. **`CLAUDE.md`** : renvoie à `REPRISE.md` et aux règles de travail, feuille de route et liste des tests périmées retirées (`git show v49:CLAUDE.md`). **`.gitignore`** : `presence_visits_keys.json` exclu.
- **README** (FR and EN, same outline): up to date to v50 (`index.html` and `carte.html` files, site layout, `--scan-sites`, world map, page summary, full key table with K, L, O, presence server, tests) instead of the v33 to v37 news. **Manual** (FR and EN): title and summary (v50), K key in § 2. **Procedures** (FR and EN): § 4 (patch, copy of `index.html` and `carte.html` into `Sites\`, `--update` with the root shell, server restarted at each version), § 7 (map through `--scan-sites` and `carte.html`), § 8. **Presence server**: the start-up message lists `rooms` and `visits-key`. **`CLAUDE.md`**: points to `REPRISE.md` and the working rules, outdated roadmap and test list removed (`git show v49:CLAUDE.md`). **`.gitignore`**: `presence_visits_keys.json` excluded.

### 25/10/2026 : carte des mondes du viewer (import, export, ajout)

- **Viewer, section Carte des mondes** : « Importer regions.json » accepte la forme objet avec en-tête (v47, celle que crée `--scan-sites`) au lieu de répondre « tableau attendu » ; « Exporter regions.json » rend la forme importée avec son en-tête (retenu par le navigateur) ; chaque fiche garde tous ses champs (`presence` était perdu) ; « Ajouter / mettre à jour cette région » met à jour sur place la fiche du même salon sans effacer un champ par un vide, comme `--register`. `tests/v50.py`, manuel § 27.6 et § 33.
- **Viewer, World map section**: "Import regions.json" accepts the object shape with a header (v47, the one `--scan-sites` creates) instead of answering "array expected"; "Export regions.json" gives back the imported shape with its header (remembered by the browser); every card keeps all its fields (`presence` was lost); "Add / update this region" updates the card of the same room in place without erasing a field with an empty one, like `--register`. `tests/v50.py`, manual § 27.6 and § 33.

## v49 (25/10/2026)

### 25/10/2026 : documents de la v49

- **Manuel § 32** (FR et EN) : `--scan-sites`, vignettes (320 x 320 conseillé), `REPRISE.md` (créateurs sur le serveur de Klaatou : conception notée, à faire).
- **Manual § 32** (FR and EN): `--scan-sites`, thumbnails (320 x 320 recommended), `REPRISE.md` (creators on Klaatou's server: design noted, to do).

### 25/10/2026 : mise à jour de regions.json depuis le dossier des sites

- **`glb2html.py --scan-sites DOSSIER`** (et `--dry-run`) : une fiche par `NOM.config.json` (adresse `index.html?region=dossier/NOM`, salon, serveur), vignette `NOM.jpg`, `.png` ou `.webp` à côté ; fiche reconnue par son salon puis son adresse ; nom, place, arrivée, en-tête et fiches externes gardés ; nouvelle région sur une case libre ; rien n'est supprimé (orphelines signalées). `tests/v49.py`, `REFERENCE_OPTIONS.md`.
- **`glb2html.py --scan-sites FOLDER`** (and `--dry-run`): one card per `NOM.config.json` (address `index.html?region=folder/NAME`, room, server), thumbnail `NAME.jpg`, `.png` or `.webp` next to it; card recognised by its room then its address; name, place, arrival, header and external cards kept; new region on a free cell; nothing is deleted (orphans reported). `tests/v49.py`, `REFERENCE_OPTIONS.md`.

## v48 (25/10/2026)

### 25/10/2026 : bouton « Journal des visites… »

- **Page** : bouton « Journal des visites… » dans la fenêtre Informations (I), à côté de « Copier le diagnostic », seulement si la page a un serveur de présence ; il ouvre la même fenêtre que `#visits` (fermée puis rouverte, le résumé reste). `tests/v48.py`, manuel § 31.3.
- **Page**: "Visit log…" button in the Information window (I), next to "Copy diagnostics", only when the page has a presence server; it opens the same window as `#visits` (closed then reopened, the summary stays). `tests/v48.py`, manual § 31.3.

### 25/10/2026 : commande rooms

- **Console du serveur de présence** : `rooms` (alias `salons`) liste les salons connus avec leur casse exacte : connectés (dont promeneurs), visites (reconnexions fusionnées) et date de la dernière, clé ou non. `tests/v48.py`, manuel § 31.2, procédures § 6.
- **Presence server console**: `rooms` (alias `salons`) lists the known rooms with their exact case: connected (walkers among them), visits (reconnections merged) and date of the last one, key or not. `tests/v48.py`, manual § 31.2, procedures § 6.

### 25/10/2026 : visits-key et la casse du salon

- **`visits-key ROOM`** : la casse du nom du salon compte partout dans le serveur ; si le nom tapé n'existe qu'avec une autre casse (salons connectés et fichier des visites), la console le signale (la clé est quand même créée). `tests/v48.py`, manuel § 31.2.
- **`visits-key ROOM`**: case matters in the room name throughout the server; if the typed name only exists with a different case (connected rooms and visit file), the console says so (the key is still created). `tests/v48.py`, manual § 31.2.

### 25/10/2026 : documents de la v48

- **Manuel § 31** (FR et EN) : journal des visites, côté hôte et côté créateur, ce qui est compté, données personnelles ; § 27.1 et § 27.10 (fichier des visites, `presence_visits_keys.json`) ; procédures § 6 ; exemples `docs/samples/visits.sample.jsonl` et `docs/samples/presence_visits_keys.sample.json` (lus par `tests/samples.py`) ; `REFERENCE_OPTIONS.md` régénéré ; historique (la ligne v47 était sous « Commandes utiles » : remise dans le tableau) ; `REPRISE.md`.
- **Manual § 31** (FR and EN): visit log, host side and creator side, what is counted, personal data; § 27.1 and § 27.10 (visit file, `presence_visits_keys.json`); procedures § 6; samples `docs/samples/visits.sample.jsonl` and `docs/samples/presence_visits_keys.sample.json` (read by `tests/samples.py`); `REFERENCE_OPTIONS.md` regenerated; history (the v47 line was under "Useful commands": moved back into the table); `REPRISE.md`.

### 25/10/2026 : journal des visites (code)

- **Serveur de présence** : `--visits FICHIER` note chaque visite à sa fin, une ligne JSON (`room`, `start`, `dur`, `walk`, `v` empreinte du navigateur ; `name` seulement avec `--visits-names`), jamais d'adresse IP ; `--visits-days N` (365, 0 = tout garder) purge au démarrage et toutes les 6 h ; arrêt propre : les visites en cours sont écrites. Commande de console `visits-key ROOM` (clé affichée une seule fois, seule son empreinte gardée dans `--visits-keys`, par défaut `presence_visits_keys.json`), `visits-key ROOM off`, `visits-key` seul. Message `visits` (avant `hello`) : résumé par jour et visites des 30 derniers jours, reconnexions de moins de 2 min fusionnées, 5 clés refusées par minute et par IP au plus. `presence.log` inchangé.
- **Page** : l'adresse suivie de `#visits` ouvre la fenêtre « Journal des visites » (clé, Afficher, Oublier la clé, Télécharger (CSV), Fermer (Échap)) ; clé acceptée retenue par le navigateur ; messages clé refusée, trop d'essais, serveur sans `--visits`, serveur trop ancien, serveur absent, page sans présence. Textes dans `src/i18n`. `tests/v48.py`.
- **Presence server**: `--visits FILE` records each visit when it ends, one JSON line (`room`, `start`, `dur`, `walk`, `v` browser fingerprint; `name` only with `--visits-names`), never an IP address; `--visits-days N` (365, 0 = keep everything) purges at startup and every 6 h; clean stop: visits in progress are written. Console command `visits-key ROOM` (key shown only once, only its fingerprint kept in `--visits-keys`, `presence_visits_keys.json` by default), `visits-key ROOM off`, `visits-key` alone. `visits` message (before `hello`): summary per day and visits of the last 30 days, reconnections within 2 min merged, at most 5 refused keys per minute and per IP. `presence.log` unchanged.
- **Page**: the address followed by `#visits` opens the "Visit log" window (key, Show, Forget the key, Download (CSV), Close (Esc)); accepted key kept by the browser; messages key refused, too many attempts, server without `--visits`, server too old, missing server, page without presence. Texts in `src/i18n`. `tests/v48.py`.

## v47 (25/10/2026)

### 25/10/2026 : documents de la v47

- **Manuel § 30** (FR et EN) : tuile de la carte, adresse facultative, `regions.json` avec en-tête (§ 27.6), deux façons de faire la carte, serveur de présence ; procédures § 4 ; exemple `docs/samples/regions.sample.json` en forme objet ; `REPRISE.md`.
- **Manual § 30** (FR and EN): map tile, optional address, `regions.json` with a header (§ 27.6), two ways to make the map, presence server; procedures § 4; sample `docs/samples/regions.sample.json` in object form; `REPRISE.md`.

### 25/10/2026 : carte des mondes (visiteurs, adresse facultative, carte.html universelle)

- **Tuile** (page carte et carte ouverte par M) : « N visiteurs · N en promenade » ou « aucun visiteur » à la place de « visiter → », bulle au survol. **Adresse** masquée par défaut : `showUrl` dans l'en-tête de `regions.json` et case « Afficher les adresses » (choix du visiteur mémorisé, prioritaire). **`regions.json`** en liste ou en objet `{"showUrl", "regions"}` ; `--register` garde l'en-tête et la forme (il effaçait un fichier qui n'était pas une liste). **Serveur** : `rooms` reçoit `visitors` par salon. **`build.py`** écrit `dist/carte.html`, la page de carte universelle (lit `regions.json` à côté d'elle ; messages distincts si le fichier manque ou si elle est ouverte depuis le disque). `tests/v47.py` ; `tests/v36_lang.py`, `tests/modulaire.py`, `tests/samples.py` adaptés.
- **Map tile** (map page and map opened with M): "N visitors · N walking" or "no visitors" instead of "visit →", tooltip on hover. **Address** hidden by default: `showUrl` in the `regions.json` header and an "Show addresses" checkbox (visitor's choice kept, takes priority). **`regions.json`** as a list or an object `{"showUrl", "regions"}`; `--register` keeps the header and the shape (it used to wipe a file that was not a list). **Server**: `rooms` gets `visitors` per room. **`build.py`** writes `dist/carte.html`, the universal map page (reads the `regions.json` next to it; distinct messages when the file is missing or when it is opened from disk). `tests/v47.py`; `tests/v36_lang.py`, `tests/modulaire.py`, `tests/samples.py` adapted.

## v46 (25/10/2026)

### 25/10/2026 : documents de la v46

- **Manuel § 29** (FR et EN) : ligne d'état, flèches (promenade et vue globale, déplacer et rapprocher), K, écran tactile, bulles, compteur du chat (remise à zéro à l'ouverture, comportement voulu), diagnostic, une coquille pour tout un site (`--update -o … --shared-shell CHEMIN_DE_LA_COQUILLE`). Tableau des touches (§ 20.2), procédures §§ 4 et 10, historique.
- **Manual § 29** (FR and EN): status line, arrows (walking and overview, move and zoom), K, touch screen, tooltips, chat counter (reset when opened, intended behaviour), diagnostics, one shell for a whole site (`--update -o … --shared-shell SHELL_PATH`). Key table (§ 20.2), procedures §§ 4 and 10, history.

### 25/10/2026 : pas de côté sur le pavé de promenade

- **Flèches de promenade** : pas de côté à gauche et à droite (Q et D en AZERTY, A et D en QWERTY) au milieu du pavé ; tourner passe aux coins du haut, monter et descendre (en vol) aux coins du bas, comme le pavé de la vue globale. `tests/v46.py` complété.
- **Walking arrows**: step left and right (Q and D on AZERTY, A and D on QWERTY) in the middle of the pad; turning moves to the top corners, up and down (while flying) to the bottom corners, like the overview pad. `tests/v46.py` extended.

### 25/10/2026 : commandes à l'écran (code)

- **Ligne d'état** toujours visible (en bas au centre ; en haut sous la boussole sur un écran étroit ou tactile) : mode en toutes lettres (Promenade, Vue globale), allure, vue, position ou cible.
- **Flèches à l'écran** (pavé 3 x 3) : en promenade avancer, reculer, tourner, Courir (un clic l'allume, un clic l'éteint), et en vol monter, descendre ; en vue globale déplacer, tourner, rapprocher, éloigner, et Recentrer au centre (le bouton « Recentrer la vue » ne revient que si les flèches sont cachées). Appui maintenu = touche tenue. Escamotables : touche K, bouton « Flèches (K) », case de Réglages (retenu par le navigateur).
- **Mode tactile** (écran tactile détecté, ou réglage « Commandes tactiles » Auto / Oui / Non) : colonne de boutons (Promenade ou Sortir, Sauter, Voler, Vue, Chat, Flèches, Menu), menu (Aide, Informations, Arrivées, Carte, Retour à l'arrivée, Recentrer, Plein écran si le navigateur le permet), fenêtres réduites à l'ouverture avec un ✕, glisser du doigt pour regarder en promenade, vrai champ de chat avec Envoyer et Fermer, bulle par appui long ; écran tourné à l'horizontale pris en charge. « Capturer la souris » caché.
- **Bulles** sur tous les boutons de la barre et les flèches ; aide : K ; diagnostic : ligne « Commandes tactiles ».
- **Correction** : la hauteur de l'aide se règle sur la hauteur mesurée du reste de la colonne de gauche (le titre sortait de l'écran quand la barre passait sur plus de rangées).
- `src/core.js` : `lookBy` (souris et doigt), `padKey`, `padJump`, `runLatch`, `globalMove`, `globalTurn`, `globalZoom`. `tests/v46.py` ; `tests/v34.py` et `tests/v40.py` adaptés.
- **Status line** always visible (bottom centre; top, under the compass, on a narrow or touch screen): mode spelled out (Walking, Overview), gait, view, position or target.
- **On-screen arrows** (3 x 3 pad): while walking forward, back, turn, Run (one click on, one click off), and while flying up, down; in the overview move, turn, zoom in, zoom out, and Recenter in the middle (the "Recenter the view" button only comes back when the arrows are hidden). Press and hold = key held. Can be hidden: K key, "Arrows (K)" button, Settings checkbox (remembered by the browser).
- **Touch mode** (touch screen detected, or "Touch controls" setting Auto / Yes / No): column of buttons (Walk or Exit, Jump, Fly, View, Chat, Arrows, Menu), menu (Help, Information, Arrivals, Map, Back to arrival, Recenter, Full screen when the browser allows it), windows folded on opening with a ✕, drag a finger to look around while walking, real chat field with Send and Close, tooltip on long press; landscape orientation supported. "Capture the mouse" hidden.
- **Tooltips** on all bar buttons and arrows; help: K; diagnostics: "Touch controls" line.
- **Fix**: the help height follows the measured height of the rest of the left column (its title went off screen when the bar wrapped onto more rows).
- `src/core.js`: `lookBy` (mouse and finger), `padKey`, `padJump`, `runLatch`, `globalMove`, `globalTurn`, `globalZoom`. `tests/v46.py`; `tests/v34.py` and `tests/v40.py` adapted.

## v45 (24/10/2026)

### 24/10/2026 : la page dit pourquoi la connexion de présence s'est fermée

- **Présence** : la ligne de présence (page et viewer) donne la cause au lieu de toujours « serveur injoignable » : connexion jamais établie, ouverte puis fermée (code et raison du serveur), ou refusée par le navigateur (`SecurityError`). Le navigateur ne donne jamais la cause d'une connexion qui ne s'ouvre pas (code 1006) : la page ne distingue donc pas un nom introuvable, un port fermé ou un blocage.
- **Diagnostic** : nouvelle ligne « Connexion de présence » (s'est ouverte, dernier code, dernière raison). `getPresence()` expose `opened`, `closeCode`, `closeReason`. `tests/v45.py`, manuel § 28.
- **Presence**: the presence line (page and viewer) gives the cause instead of always "server unreachable": connection never established, opened then closed (server code and reason), or refused by the browser (`SecurityError`). The browser never gives the cause of a connection that does not open (code 1006): the page cannot tell an unknown name, a closed port or a block apart.
- **Diagnostics**: new "Presence connection" line (was opened, last code, last reason). `getPresence()` exposes `opened`, `closeCode`, `closeReason`. `tests/v45.py`, manual § 28.

### 24/10/2026 : procédures § 11 complétées

- **Procédures § 11** (français et anglais) : Tailscale Funnel essayé le 24/10/2026 (WebSocket en 101, vraie IP avec `--proxy-header X-Forwarded-For`, visiteur extérieur connecté) ; règle « la présence au même endroit que la page » (blocage sur les appareils où Tailscale est actif quand la page vient d'une autre adresse) ; avertissement : `tailscale funnel` prend la racine du port et remplace ce que `tailscale serve` y publiait ; nouvelle voie D « VM Linux + Tailscale Funnel + Apache » (Apache sur `127.0.0.1` avec `mod_remoteip`, présence en service système, funnel `/` et `/presence`, essayée sauf Tailscale et le démarrage par systemd) ; cas « un autre service est déjà publié » (port 8443, commandes non essayées).
- **Procedures § 11** (French and English): Tailscale Funnel tried on 24/10/2026 (WebSocket 101, real IP with `--proxy-header X-Forwarded-For`, outside visitor connected); rule "the presence in the same place as the page" (blocked on devices where Tailscale is active when the page comes from another address); warning: `tailscale funnel` takes the root of the port and replaces what `tailscale serve` was publishing there; new way D "Linux VM + Tailscale Funnel + Apache" (Apache on `127.0.0.1` with `mod_remoteip`, presence as a system service, funnel `/` and `/presence`, tried except Tailscale and the start by systemd); case "another service is already published" (port 8443, commands not tried).
- **Documents** : `REPRISE.md` remis à jour (demandes du 24/10/2026 au § 6) ; lignes v45 de l'historique (français et anglais).
- **Documents**: `REPRISE.md` updated (requests of 24/10/2026 in § 6); v45 lines of the history (French and English).

### 24/10/2026 : le dossier `lib` de la coquille se règle par une seule ligne

- **Coquille** : elle commence par `const LIB = './lib';`, seule ligne à modifier pour mettre `lib` ailleurs ; la table d'import de three.js et le chemin Draco sont construits à partir de cette ligne par un script classique, avant tout module (`SHELL_IMPORTMAP_NEW` dans `src/gen_tpl.py`). La page autonome ne change pas.
- **`--update`** garde la ligne modifiée à la main : ordre `--lib-url` donné, ligne `const LIB` de la coquille si elle n'est pas `./lib`, `libUrl` de la config, `./lib` (`lib_from_shell`, `effective_lib_url`) ; `libUrl` est aligné, message `[update]` ; une nouvelle région créée dans un tel dossier garde le même `lib` ; les fins de ligne CRLF sont reconnues identiques (`same_shell`).
- **`build.py`** écrit `dist/index.html` : la coquille prête, identique octet pour octet à celle de `glb2html.py`, à copier à la place de `--update`.
- **Documents et tests** : manuel § 28 (et § 22.8, § 27), procédures § 4, `REFERENCE_OPTIONS.md` régénéré, `tests/v45_lib.py`, `tests/essai_importmap.html` (Firefox et Safari : non essayés ici), `tests/v37_region.py` suivi.
- **Shell**: it starts with `const LIB = './lib';`, the only line to edit to put `lib` elsewhere; the three.js import map and the Draco path are built from that line by a classic script, before any module (`SHELL_IMPORTMAP_NEW` in `src/gen_tpl.py`). The standalone page does not change.
- **`--update`** keeps the line edited by hand: order `--lib-url` given, `const LIB` line of the shell if it is not `./lib`, `libUrl` of the config, `./lib` (`lib_from_shell`, `effective_lib_url`); `libUrl` is aligned, `[update]` message; a new region created in such a folder keeps the same `lib`; CRLF line endings are recognised as identical (`same_shell`).
- **`build.py`** writes `dist/index.html`: the ready-made shell, byte for byte the same as `glb2html.py`'s, to copy instead of `--update`.
- **Documents and tests**: manual § 28 (and § 22.8, § 27), procedures § 4, `REFERENCE_OPTIONS.md` regenerated, `tests/v45_lib.py`, `tests/essai_importmap.html` (Firefox and Safari: not tried here), `tests/v37_region.py` followed.

## v44 (24/10/2026)

### 24/10/2026 : derniers noms en anglais, historique complété

- **Noms en anglais (suite de la v43)** : `gen_reference.py` `--tools`, `--output`, `--check` (anciens `--outils`, `--sortie`, `--verifier` acceptés) ; `verif_trad.py` `--glossary` (ancien `--glossaire` accepté) ; messages de `--update` en français commencent par `[update]` (et non plus `[maj]`) ; noms d'exemple des textes d'aide alignés sur l'aide (`FILE`, `FOLDER`, `SHELL.html`, `NAME`) ; menu du viewer « Point (dot) » et « Portée (range) » en français, « Dot » en anglais ; `CLAUDE.md`, `README.fr.md` et les procédures citaient encore `discret` / `portee` : corrigés. Manuel § 27.11 complété.
- **Contrôle** : `tests/samples.py` cherche les anciens noms dans les textes d'aide et les messages (`src/i18n`), `REFERENCE_OPTIONS.md`, les README, `CLAUDE.md`, le manuel et les procédures ; un ancien nom n'y est permis que présenté comme ancien.
- **Historique** : `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` complétés de la v38 à la v44.
- **English names (continuation of v43)**: `gen_reference.py` `--tools`, `--output`, `--check` (old `--outils`, `--sortie`, `--verifier` accepted); `verif_trad.py` `--glossary` (old `--glossaire` accepted); French `--update` messages start with `[update]` (no longer `[maj]`); example names in the help texts aligned with the help (`FILE`, `FOLDER`, `SHELL.html`, `NAME`); viewer menu "Point (dot)" and "Portée (range)" in French, "Dot" in English; `CLAUDE.md`, `README.fr.md` and the procedures still cited `discret` / `portee`: fixed. Manual § 27.11 completed.
- **Check**: `tests/samples.py` looks for the old names in the help texts and messages (`src/i18n`), `REFERENCE_OPTIONS.md`, the READMEs, `CLAUDE.md`, the manual and the procedures; an old name is only allowed there when presented as old.
- **History**: `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md` completed from v38 to v44.

## v43 (24/10/2026)

### 24/10/2026 : référence des fichiers JSON, fichiers d'exemple, noms en anglais

- **Fichiers JSON** : manuel § 27 « Référence des fichiers JSON » (français et anglais) : chaque fichier (`NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, `presence_identities.json`, `presence_bans.json`, historique du chat), chaque champ avec son type, sa valeur par défaut, son rôle et l'option qui le règle ; le § 16 y renvoie. Dossier `docs/samples/` : un exemple complet et valide de chaque fichier (zones : deux arrivées, portail dans la région, portail vers une autre région, lien, commande privée, zone liée à un objet, nom affiché). `tests/samples.py` vérifie que chaque exemple est accepté par le vrai code (outils, page, viewer, serveur de présence).
- **Noms en anglais** : options `--update` (`--maj`), `--tile-max-mb`, `--tile-max-triangles`, options de `glb2tiles.py` (`--threshold`, `--exclude`, `--no-overview`, `--overview-only`, `--output`...), de `oar2glb.py` (`--markers`, `--terrain-only`, `--terrain yes|no`) et de `glb-stats.py` (`--block`, `--output`) ; valeurs `zoneMarker` `dot`, `range`, `none` et profil `private` ; clés `tileMaxMB`, `tileMaxTriangles`, `budgetMB`, `wholeWeightMB`, `thresholdMB` ; adresses `?radius=` et `?tiles=` ; noms d'exemple de l'aide (`FILE`, `PATH`, `NAME`...). Les anciens noms restent acceptés (tableau au § 27.11). La valeur traduite « none » de `--zone-marker` en anglais n'était pas comprise par la page (repère discret affiché) : corrigé.
- **gen_reference.py** : `oar2glb.py` ne demande plus « Entrée pour fermer » (`--nopause`).
- **JSON files**: manual § 27 "JSON file reference" (French and English): each file (`NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, `presence_identities.json`, `presence_bans.json`, chat history), each field with its type, default value, role and the option that sets it; § 16 points to it. `docs/samples/` folder: a complete and valid sample of each file (zones: two arrivals, portal within the region, portal to another region, link, private command, zone linked to an object, name shown). `tests/samples.py` checks that each sample is accepted by the real code (tools, page, viewer, presence server).
- **English names**: options `--update` (`--maj`), `--tile-max-mb`, `--tile-max-triangles`, options of `glb2tiles.py` (`--threshold`, `--exclude`, `--no-overview`, `--overview-only`, `--output`...), of `oar2glb.py` (`--markers`, `--terrain-only`, `--terrain yes|no`) and of `glb-stats.py` (`--block`, `--output`); `zoneMarker` values `dot`, `range`, `none` and `private` profile; keys `tileMaxMB`, `tileMaxTriangles`, `budgetMB`, `wholeWeightMB`, `thresholdMB`; addresses `?radius=` and `?tiles=`; example names in the help (`FILE`, `PATH`, `NAME`...). The old names are still accepted (table in § 27.11). The translated value "none" of `--zone-marker` in English was not understood by the page (discreet marker shown): fixed.
- **gen_reference.py**: `oar2glb.py` no longer asks "Press Enter to close" (`--nopause`).

## v42 (24/10/2026)

### 24/10/2026 : rendu léger, fenêtre Réglages plus étroite

- **Rendu léger** : case « Rendu léger » dans Réglages (sous « Haute résolution ») et sous-fenêtre « Réglages fins… » à gauche de Réglages, réglages appliqués en direct et retenus par le navigateur : résolution du rendu (50 % préconisé), images par seconde au plus (15), vue d'ensemble seule en vue globale (aucune tuile détaillée hors promenade), rayon des tuiles détaillées (80 m), anticrénelage (non, au prochain chargement) ; bouton « Valeurs préconisées » ; « Valeurs d'origine » remet aussi le rendu léger. Rendu sans carte graphique détecté (Basic Render Driver, SwiftShader, llvmpipe) : la page propose le rendu léger une fois. Option `--light` / `--no-light` de `glb2html.py` (reprise par `--maj`), case et réglages dans le viewer. Diagnostic : réglages du rendu léger, images rendues par seconde sur 5 s et causes du rendu continu. Réglages : 420 px de large au plus, défilement au-delà de la hauteur de l'écran, note de couleur de l'avatar sur deux lignes, section « Disposition des fenêtres » mise en forme, note sur Échap tout en bas. Manuel § 26, `tests/v42.py`.
- **Light rendering**: "Light rendering" box in Settings (below "High resolution") and "Fine settings…" sub-window to the left of Settings, settings applied live and remembered by the browser: render resolution (50% recommended), frames per second at most (15), overview only in global view (no detailed tile outside walk mode), detailed tile radius (80 m), antialiasing (no, on next load); "Recommended values" button; "Default values" also resets light rendering. Rendering without a graphics card detected (Basic Render Driver, SwiftShader, llvmpipe): the page offers light rendering once. `--light` / `--no-light` option of `glb2html.py` (carried over by `--maj`), box and settings in the viewer. Diagnostics: light rendering settings, frames rendered per second over 5 s and causes of continuous rendering. Settings: at most 420 px wide, scrolls beyond the screen height, avatar color note on two lines, "Window layout" section laid out, Esc note at the very bottom. Manual § 26, `tests/v42.py`.

## v41 (24/10/2026)

### 24/10/2026 : bulles des fenêtres, fenêtres déplaçables, fichier de disposition

- **Fenêtres** : bulle sur les titres H, I, L et sur Réglages (rôle, touche, déplacement). Aide, Informations / État et Arrivées se glissent par le titre : pile de gauche (origine), pile de droite sous Réglages (poussée quand Réglages s'ouvre), ou libres ; double-clic sur le titre : retour à la dernière pile ; clic de souris sur le titre retardé de 250 ms (un double-clic ne replie pas) ; fenêtre libre gardée dans l'écran. Disposition retenue par le navigateur ; Réglages : enregistrer dans `disposition.json`, charger, disposition d'origine. Manuel § 25, `tests/v41.py` ; `tests/v35.py` et `tests/v36.py` attendent 300 ms après un clic de souris sur un titre.
- **Procédures** : § 11 « Rendre le serveur de présence public sans montrer son adresse IP » (Tailscale Funnel, Caddy, Cloudflare Tunnel ; `--host 127.0.0.1`, `--origins`, `--proxy-header`, contrôle en 4G), rédigé dans une session cloud, repris dans `docs/fr/PROCEDURES.md` et traduit dans `docs/en/PROCEDURES.md`. Non testé.
- **Windows**: tooltip on the H, I, L titles and on Settings (role, key, moving). Help, Information / Status and Arrivals are dragged by their title: left stack (original), right stack below Settings (pushed when Settings opens), or free; double-click on the title: back to the last stack; mouse click on the title delayed by 250 ms (a double-click does not collapse); free window kept on screen. Layout remembered by the browser; Settings: save to `disposition.json`, load, original layout. Manual § 25, `tests/v41.py`; `tests/v35.py` and `tests/v36.py` wait 300 ms after a mouse click on a title.
- **Procedures**: § 11 "Making the presence server public without showing your IP address" (Tailscale Funnel, Caddy, Cloudflare Tunnel; `--host 127.0.0.1`, `--origins`, `--proxy-header`, 4G check), written in a cloud session, brought into `docs/fr/PROCEDURES.md` and translated into `docs/en/PROCEDURES.md`. Not tested.

## v40 (24/10/2026)

### 24/10/2026 : fenêtre Arrivées, Recentrer la vue, lien Manuel, bulle du diagnostic

- **Arrivées** : fenêtre « Arrivées » (touche **L**, même cycle que H et I, bulle « Liste des points de téléportation disponibles (TP) ») sous la fenêtre Informations / État ; un clic sur un nom téléporte (promenade) ou entre en promenade (vue globale) ; absente sans arrivée. **Recentrer la vue** : bouton hors promenade, rend le cadrage d'ouverture. **Manuel** : lien « Manuel complet (en ligne) » vers GitHub dans l'aide de la page et dans le viewer, selon la langue. **Diagnostic** : bulle sur le bouton (page et viewer). Aide : L, bouton Recentrer, « R : centrer sur l'arrivée » en vue globale. Manuel § 24 et tableau des touches, `tests/v40.py`.
- **Arrivals**: "Arrivals" window (**L** key, same cycle as H and I, tooltip "List of available teleport points (TP)") below the Information / Status window; clicking a name teleports (walk mode) or enters walk mode (global view); absent without arrival points. **Recenter the view**: button outside walk mode, restores the opening framing. **Manual**: "Full manual (online)" link to GitHub in the page help and in the viewer, by language. **Diagnostics**: tooltip on the button (page and viewer). Help: L, Recenter button, "R: center on the arrival point" in global view. Manual § 24 and key table, `tests/v40.py`.

## v39 (23/10/2026)

### 23/10/2026 : bouton « Copier le diagnostic »

- **Diagnostic** : bouton « Copier le diagnostic » en bas de la fenêtre Informations / État de la page et en haut du panneau du viewer ; il copie la version, la date, la page (hôte masqué), la langue, le clavier, le navigateur, la fenêtre, la carte graphique, le rendu, la mémoire, les tuiles et leurs durées, les lignes d'état, la présence et les 10 dernières erreurs et avertissements (adresses remplacées par `ADRESSE`, partie `#` de l'adresse jamais copiée) ; copie refusée : texte affiché sélectionné. Code commun dans `src/core.js` (`DIAG`, `diagText`), textes `core.diag.*` en français et en anglais, manuel § 23, `tests/v39.py`.
- **Diagnostics**: "Copy diagnostics" button at the bottom of the page's Information / Status window and at the top of the viewer panel; it copies the version, date, page (host masked), language, keyboard, browser, window, graphics card, rendering, memory, tiles and their timings, status lines, presence and the last 10 errors and warnings (addresses replaced by `ADRESSE`, `#` part of the address never copied); copy refused: text shown selected. Shared code in `src/core.js` (`DIAG`, `diagText`), `core.diag.*` texts in French and English, manual § 23, `tests/v39.py`.

## v38 (23/10/2026)

### 23/10/2026 : traductions

- **Traductions** : `verif_trad.py` compare un document français et sa traduction (titres, tableaux, listes, code, liens, glossaire de l'interface) ; code de sortie 1 en cas d'erreur. `docs/en/PROCEDURES.md` et `docs/en/HISTORY.md` : traductions de `PROCEDURES.md` et `HISTORIQUE.md`, contrôlées par ce script.
- **Translations**: `verif_trad.py` compares a French document with its translation (headings, tables, lists, code, links, UI glossary); exit code 1 on error. `docs/en/PROCEDURES.md` and `docs/en/HISTORY.md`: translations of `PROCEDURES.md` and `HISTORIQUE.md`, checked by this script.
- **Manuel** : `docs/en/MANUAL.md`, traduction de `MODE_EMPLOI.md` (1 066 lignes), contrôlée par `verif_trad.py` ; détection du français dans le code affinée (mots propres au français, espace avant le deux-points, virgule décimale).
- **Manual**: `docs/en/MANUAL.md`, translation of `MODE_EMPLOI.md` (1,066 lines), checked by `verif_trad.py`; finer detection of French in code (French-only words, space before the colon, decimal comma).
- **Documents** : `MODE_EMPLOI.md` devient `docs/fr/MANUEL.md`, `PROCEDURES.md` et `HISTORIQUE.md` passent dans `docs/fr/` ; `README.md` est désormais en anglais (page d'accueil GitHub), `README.fr.md` en français, avec une ligne `English | Français` ; renvois mis à jour (documents, commentaires du code, `CLAUDE.md`) ; `verif_trad.py` tient `MANUAL.md` pour équivalent de `MANUEL.md`.
- **Documents**: `MODE_EMPLOI.md` becomes `docs/fr/MANUEL.md`, `PROCEDURES.md` and `HISTORIQUE.md` move to `docs/fr/`; `README.md` is now in English (GitHub home page), `README.fr.md` in French, with an `English | Français` line; references updated (documents, code comments, `CLAUDE.md`); `verif_trad.py` treats `MANUAL.md` as equivalent to `MANUEL.md`.

## v37 (23/10/2026)

### Lot 1 : corrections et ajouts de la page

- **Course** : la ligne « Mode » affiche « à pied · course » / « en vol · course » tant que la course est active.
- **Cône de portail** : taille apparente constante (échelle = distance / 12 entre 1 et 12, pointe immobile), visible jusqu'à `zoneInfoDist` (**150 m par défaut**, plage 5 à 500), infobulle avec la distance (« Portail → château · 120 m »).
- **Arrivée occupée** : le point libre le plus proche de l'occupant (anneaux 1,5 / 2,0 / 3,0 m autour de lui, 16 candidats), l'arrivant est tourné vers l'occupant, ligne console « arrivée occupée : décalé de X m (anneau R m) ».
- **Pseudo cité** : étiquette du nom de l'auteur, bulle et ligne du chat clignotent (0,5 s / 0,5 s) **sans limite de durée**, jusqu'à ma première action (touche, clic, mouvement, envoi). Remplace les 6 x 300 ms de la v33.
- **Hash** : `&` ou `#` séparent les paramètres (`hashParams`, une fonction pour la page, la coquille et la page carte).
- **Boussole** : cap en haut au centre (« NE 45° »), nord d'OpenSim = -Z, `rotate` pris en compte, case dans les Réglages visiteur ; `--compass` / `--no-compass`, `--north DEGRES` (config `compass`, `northDeg`).
- **`--help`** des quatre outils : première ligne « NOM vNN (jj/mm/aaaa) : fonction ».
- **Fenêtres Aide et Informations** : largeur réglable (bord droit, 260 px à 70 %), mémorisée, hauteur qui suit le contenu, empilées et collées.
- **Touche O** : ouvre / ferme la fenêtre Réglages (demande de Klaatou en cours de session ; R est déjà pris).

### Lot 2 : historique du chat
- Serveur : `--history` 200 par défaut, `--history-file`, `--history-days` (30 ; 0 = tout), message `history` (`before`, `n`, réponse `msgs`, `more`), numéros `n` et heures `t` sur les messages (anciens clients inchangés).
- Page : panneau défilable, réglage « Messages d'historique affichés » (200, 20 à 2000), bouton « Messages plus anciens », non lus dans le titre de l'onglet, « N messages vous citent ».

### Lot 3 : région par défaut, dossier lib, sous-dossiers
- Sans `?region=` : `X.config.json` de la page, puis `default.json`, puis `regions.json` (première adresse relative valide), sinon un message. `glb2html.py` écrit `default.json` la première fois ; `--default` ; `--maj` ne l'écrase pas sans `--default`.
- `--lib-url CHEMIN` (relatif ou `http(s)`), inscrit dans la table d'import de la coquille et retenu dans la config (`libUrl`) pour `--maj`.
- `?region=a/b/nom` (sous-dossiers) ; `--shared-shell DOSSIER/index.html` accepte un chemin ; les chemins de la config sont relatifs au dossier de la région.
- Tests : `tests/v37.py`, `tests/v37_chat.py`, `tests/v37_region.py`, `tests/h37.py` ; attentes adaptées dans `v33.py`, `v35.py`, `v36.py` (voir `CLAUDE.md`).

## v36 (23/10/2026)

### Lot A : touches, fenêtres, arrivées, repères, sons, copie de position

- **Touches (décisions de Klaatou).** **F** et **P** entrent en promenade et en sortent (en vue globale comme en promenade) ; dans le viewer, P pose une zone en promenade, **F**, **Maj+P** ou le bouton sortent. **F ne fait plus basculer le vol** : voler / atterrir = **Début** ou le bouton « Voler / Atterrir », ou **Page Haut** maintenu plus de 0,4 s au sol. Monter en vol : **Page Haut** ou **Espace** maintenu ; descendre : **Page Bas** ou **C** (atterrissage automatique au sol) ; sauter au sol : **Espace** ou **Page Haut** en appui bref. **E redevient la touche d'action des zones** (déclenchement « clic » ou « both »), invite « clic ou E : … » ; E ne saute plus, ne monte plus et ne fait rien d'autre.
- **Disposition du clavier (AZERTY / QWERTY).** La marche garde les codes physiques ; l'aide et la fenêtre Informations / État affichent les **lettres réelles** (Z Q S D ou W A S D, jamais les deux). Détection : `navigator.keyboard.getLayoutMap()` si présent (Chrome, Edge), sinon la langue du navigateur (fr, fr-FR, fr-BE : AZERTY ; le reste : QWERTY). Réglage visiteur « Disposition du clavier : Auto / AZERTY / QWERTY », mémorisé ; même règle dans le viewer. **M** est reconnue par la lettre imprimée (`e.key` = « m »), plus par le code physique : sur AZERTY c'était la touche « , ».
- **Aide et informations en trois temps.** La fenêtre « État » s'appelle **Informations / État**. **H** (aide) et **I** (informations) : masquée → déployée ; réduite → déployée ; déployée → masquée. Réduit / déployé et masqué sont mémorisés.
- **Arrivée occupée.** À chaque pose de l'avatar (ouverture, `#spawn=`, `#pos=`, arrivée par défaut, R, portail interne ou vers une autre région, « Aller à »), si un visiteur en promenade est à moins de 1 m (2 m en vertical), le nouvel arrivant passe au point libre le plus proche (anneaux de 1,2 / 2,4 / 3,6 m, sol à moins de 1 m d'écart, aucun mur, aucun visiteur à moins de 1 m). Présence pas encore connectée : contrôle refait à la réception de la liste (`welcome`), seulement si l'avatar n'a pas bougé de plus de 0,3 m. Sans place libre : pose à l'endroit demandé.
- **Repères de portail (cônes).** Petit cône pointé vers le bas (0,35 x 0,5 m, sommet à 2 m au-dessus du centre de la zone, teinte claire neutre, contour sombre) au-dessus de chaque portail et de chaque zone « enter » ou « both » ; arrivées seulement avec `--show-spawns`. Visible jusqu'à `zoneInfoDist` ; l'infobulle de la zone s'affiche au survol. **T** affiche / masque tous les cônes (mémorisé). `--zone-cone` / `--no-zone-cone` (défaut : affiché), config `zoneCone`, `MAJ_KEYS`, viewer (case + ligne de commande).
- **Sons.** Réglages visiteur : « Sons » (général) avec volume 0 à 100 (50), puis « Bip quand un message cite mon pseudo » (ne dit plus « sonore »), « Son à l'arrivée d'un visiteur » (deux notes montantes 660 puis 880 Hz) et « Son au départ d'un visiteur » (880 puis 660 Hz), toutes cochées par défaut. Web Audio sans fichier ; seulement pour les visiteurs en promenade du salon (jamais les spectateurs, jamais moi, jamais la liste initiale), au plus un son d'arrivée et un de départ toutes les 2 s ; le contexte audio démarre à la première action de l'utilisateur. Les anciens réglages du bip (`sound`) sont ignorés.
- **Copier ma position.** Bouton renommé « Copier ma position » avec une liste mémorisée **URL / xyz** (xyz = « 68.2, 39.0, -823.3 », point décimal, une décimale). Le champ « Aller à » accepte aussi une adresse complète contenant `#pos=x,y,z,yaw` (position et orientation).
- Tests : nouveau `tests/v36.py` ; attentes adaptées là où une règle de la v36 l'impose (voir `CLAUDE.md`, décisions de la v36).

### Lot B : langue de la page (français et anglais)

- **Un fichier de textes par langue** : `src/i18n/fr.json` et `src/i18n/en.json` (clés stables, texte pur, `{0}` `{1}` pour les valeurs, `.one` / `.other` pour les pluriels, `_name` = nom de la langue). `build.py` les intègre (`src/i18n.js` pour l'exécution) dans la coquille, la page autonome, la page « carte » et le viewer ; `build.py --i18n DOSSIER` choisit un autre dossier de langues. **Ajouter une langue = ajouter un fichier** (MODE_EMPLOI § 21.9). Texte absent : anglais, puis français, puis la clé.
- **Réglage « Langue / Language »** dans les Réglages visiteur : Auto (première langue de `navigator.languages` disponible, sinon l'anglais) puis chaque langue présente ; changer recharge la page. `#lang=en` (ou `fr`, `auto`) dans l'adresse est prioritaire et mémorisé. Tout texte visible est traduit : aide et groupes de touches, réglages, informations / état, invites de zones, chargement et erreurs (coquille comprise), chat, présence, carte des mondes, page `carte.html`. Les textes saisis par le propriétaire (noms de zones, panneaux) ne le sont pas.
- Tests : les autres tests fixent la locale française des contextes de navigateur (`new_context(locale="fr-FR", ...)`) ; nouveaux `tests/i18n.py` (mêmes clés, mêmes marqueurs, clés citées existantes et utilisées, aucun accent français en anglais) et `tests/v36_lang.py` (Auto, aucune lettre accentuée française dans l'interface en anglais, réglage, `#lang=`, repli, langue ajoutée par un fichier).

### Lot C : langue du viewer (`glb-viewer.html`)

- Même mécanisme que la page (lot B) : tous les textes du viewer (réglages, boutons, messages, aide, section « Clavier », commandes fabriquées) viennent de `src/i18n/*.json` (clés `viewer.*`), liste « **Langue / Language** » (Auto par défaut), `#lang=`, repli anglais, français, clé. Les noms de zones saisis ne sont jamais traduits. Le viewer ne reçoit pas les clés `py.*` (outils Python) ; les pages n'ont pas les clés `viewer.*`.
- Nouveau `tests/v36_viewer_lang.py` (Auto, aucune lettre accentuée française dans le viewer en anglais, réglage, `#lang=`, repli).

### Lot D : langue des outils Python, documentation

- **`--lang fr|en|auto`** (défaut `auto`) sur `glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `presence_server.py` : messages, avertissements, erreurs et `--help`. Sans `--lang` : variable d'environnement `WEB3D_LANG`, puis langue du système, puis anglais. Les textes (clés `py.*`) sont intégrés dans chaque outil de `dist\` à la fabrication (fichiers autonomes) ; depuis `tools\` et `src\`, `i18n_py.py` et `i18n\` sont lus à côté ou dans `src\`. Options et commandes de modération du serveur (`liste`, `ejecter`, `bannir`, `bans`, `debannir`, `aide`) inchangées.
- Aide ajoutée aux options qui n'en avaient pas : `--host`, `--port`, `--max-total` (serveur), `--convoar` (oar2glb), `--sea`, `--anim`, l'argument `oar`.
- **`REFERENCE_OPTIONS.md` bilingue** : `gen_reference.py` lit chaque outil en français puis en anglais, écrit les deux textes dans chaque case « Effet » séparés par `<br>`, et échoue si une description manque dans une langue ; le mécanisme des descriptions de secours (« * ») est supprimé.
- **README.md** présente le projet (OpenSim, OAR, glTF, three.js, page promenable) et renvoie vers le nouveau **README.en.md**. `MODE_EMPLOI.md` : résumé en tête, § 21.10 (langue du viewer), § 21.11 (langue des outils). `PROCEDURES.md` : section 10 (touches et langue), serveur de présence à relancer pour la v36.
- Tests : nouveaux `tests/tools_lang.py` (aide anglaise sans lettre accentuée française pour chaque outil, `WEB3D_LANG`, priorité de `--lang`, langue du système, messages d'erreur) et `tests/doc_options.py` (toutes les options dans la référence, description non vide dans les deux langues, fichier à jour). Les autres tests fixent `WEB3D_LANG=fr`, et ceux qui copient un outil des sources copient aussi `i18n_py.py` et `i18n\` (`tests/glb2tiles.py`, `tests/terrain.py`).

## v35 (22/10/2026)

- **Aide en groupes courts** (Déplacement, Vol, Vue, Souris, Chat, Zones, Page), sans phrases ; plus de « Ctrl+C copie » ni d'explication de la sélection (le texte reste sélectionnable). **L'aide et le bloc d'état ont une barre de titre cliquable** qui les replie / déplie (état mémorisé : `glb2html_helpFold`, `glb2html_stateFold`) ; H et I masquent toujours tout. Bouton « Quitter la promenade (F) » supprimé ; en vue globale « Promenade (P) ».
- **Commandes à la Firestorm.** **F** ou **Début** : bascule le vol (en vue globale, F entre encore en promenade) ; **P** entre et sort de la promenade ; **E** / **Page Haut** : appui bref au sol = saut, maintenu plus de 0,4 s au sol = décollage (puis montée), maintenu en vol = monter ; **C** / **Page Bas** : descendre (atterrissage automatique) ; **course** : Maj ou double appui (moins de 300 ms) sur W, S, ↑, ↓ ; **M** : bascule vue subjective / troisième personne en promenade (carte des mondes hors promenade), **Ctrl+M** : carte des mondes partout ; **Fin** et **Alt + clic** : caméra derrière l'avatar ; Alt + glisser : orbiter. **E ne déclenche plus les zones** (clic, ou entrée dans le rayon d'un portail « en marchant dedans »). Tableau « Touches Firestorm / touches de cette page » : `MODE_EMPLOI.md` § 20.2.
- **Troisième personne** : la souris fait orbiter la caméra (lacet et tangage propres) sans tourner l'avatar ; l'avatar se tourne, de façon lissée, vers sa direction de déplacement quand une touche de marche est pressée ; la marche avant suit la caméra ; à l'arrêt on voit le devant de l'avatar. La présence transmet l'orientation de l'avatar, pas celle de la caméra.
- **Infobulle, clic et noms des zones en promenade** : 40 m au lieu de 14 m, réglable (`--zone-info-dist M`, config `zoneInfoDist`, de 5 à 200 ; champ dans le viewer ; `MAJ_KEYS`). Un nom affiché (showName) plus loin que la distance est masqué en promenade.
- **Copie dans le presse-papiers en http** : `navigator.clipboard.writeText` en contexte sécurisé, sinon textarea hors écran + `document.execCommand('copy')` ; « Copié » affiché ; si tout échoue, champ sélectionné et « Copie impossible : le texte est sélectionné, fais Ctrl+C ». Concerne les liens (personnel, position), les coordonnées et la commande du viewer.
- **`glb2html.py --maj` et la carte des mondes** : accepte `--register`, `--region-name`, `--region-xy`, `--region-url`, `--region-spawn`, `--thumb`, `--map`, `--map-url`, `--map-page`. Avec `--maj`, les chemins relatifs de `--register`, `--map`, `--map-page` et `--thumb` sont relatifs au dossier de la page (`-o`), et le message de fin le dit. Sans `--maj`, comportement conservé, avec une ligne qui dit où `regions.json` est écrit quand ce n'est pas à côté de la page. Le salon et la présence de la fiche viennent de la config existante.
- **Caméra libre et molette** : molette en promenade (page sans défilement) ; troisième personne : distance de la caméra 1 à 30 m (4 m, mémorisée) ; caméra libre : la molette avance / recule la caméra (pas de 15 % de la distance, 0,5 à 20 m, jamais sous le sol), vitesse des touches `max(marche, 0,5 x distance)` plafonnée à 60 m/s (Maj x3), Alt + glisser orbite autour de l'avatar à distance constante ; Fin remet la caméra derrière l'avatar à la distance par défaut.
- Viewer : F bascule le vol / entre en promenade ; P entre en promenade (en promenade P y pose toujours une zone ; **Maj+P** quitte) ; libellés « au clic » (plus « au clic ou touche E »).
- Tests : nouveau `tests/v35.py` ; attentes adaptées là où une règle de la v35 l'impose (voir `CLAUDE.md`, décisions de la v35) ; `MODE_EMPLOI.md` § 2 et nouveau § 20 (dont « Créer la carte des mondes »).

## v34 (22/10/2026)

- **Panneau d'aide sélectionnable.** Il reçoit de nouveau la souris (en v33 il la laissait passer au canvas) : son texte se sélectionne et se copie avec Ctrl+C (Ctrl+C n'est plus intercepté par la promenade ; C seule descend toujours). Le survol des marqueurs marche partout **sauf sous le panneau** ; son encombrement est borné (440 px / 45 % de la largeur, 42 % de la hauteur avec défilement).
- **Bloc d'état** distinct de l'aide (texte sélectionnable) : `Vue : …`, `Mode : à pied` / `Mode : en vol`, `Souris : …`, position, lignes des tuiles et de la vue d'ensemble. L'aide ne garde que les touches et réglages. **H** masque l'aide seule, **I** masque / affiche l'état. L'étiquette « Vue : … · au sol » disparaît.
- **Marqueurs** : avec `--zone-marker portee`, la zone de survol et de clic prend le rayon de l'anneau visible (l'infobulle apparaît sur l'anneau et dedans) ; avec `discret`, entre 0,6 m (comme avant) et 1 m.
- **Vol** : Page Haut / Page Bas (en plus de E / C), sans défilement de la page ; descendre jusqu'au sol pose l'avatar (le vol s'arrête, jamais sous le sol) ; bouton « Voler / Atterrir » dans la barre du bas.
- **Souris libre après Échap** : à la libération du pointeur (événement `pointerlockchange`, hors sortie de promenade), un clic, un double-clic ou un clic sur une zone ne redemandent plus le verrouillage ; le glisser-déposer tourne la vue ; touche **G** et bouton « Capturer la souris » recapturent ; état affiché dans le bloc d'état, remis à zéro à l'entrée en promenade.
- **Couleur en direct** : message `{t:'color', color:N}` (envoi limité à 300 ms côté page, dernière valeur toujours envoyée) ; `presence_server.py` valide (entier de 0 à 0xFFFFFF, sinon ignoré), ignore deux changements à moins de 0,2 s, diffuse aux autres ; l'avatar du visiteur prend la couleur. Compatible anciens clients et serveurs. **Relancer `presence_server.py`.**
- **`glb2html.py --maj`** : met à jour une région déjà générée en n'appliquant que les options explicitement données (une valeur égale au défaut mais donnée est appliquée), garde le reste de `X.config.json` et `X.zones.json`, écrit la version courante, renouvelle la coquille si elle diffère (copie datée `index.avant-AAAAMMJJ-HHMMSS.html`, dit en clair que la coquille est partagée), écrit `lib/` s'il manque ; échoue sans `X.config.json` en proposant la commande sans `--maj`.
- **Pseudo et lien personnel** : `#name=PSEUDO` documenté ; Réglages → « Copier mon lien personnel » (`#name=PSEUDO&key=CLE`, CLE = clé d'identité du navigateur, lien secret) ; à l'ouverture une clé au bon format devient celle du navigateur (confirmation à l'écran si le navigateur en a une différente) puis disparaît de l'adresse visible ; aucune modification du serveur. Page carte (`--map-page`) : champ « Mon pseudo » mémorisé, liens avec `#name=`.
- Tests : nouveau `tests/v34.py` ; `tests/v33.py` et `tests/v24.py` : attentes adaptées là où une règle de la v34 l'impose (aide qui ne contient plus « Vue : … », atterrissage automatique en descendant, aide masquée pour survoler les marqueurs ; voir `CLAUDE.md`, décisions de la v34). Docs : `MODE_EMPLOI.md` § 2, § 16 et nouveau § 19, `README.md`, `CLAUDE.md`.

## v33 (22/10/2026)

- **Démarrage avec une arrivée (`#spawn=`), région en tuiles : cause mesurée et corrigée.** Sur une région synthétique de 16 tuiles dont deux de plus d'un million de triangles (23 Mo, `tests/glbfab.py region_lourde`), avec le processeur ralenti 10 fois : écran noir de **121,6 s** (promenade à 125,7 s). Cause : le chargeur ne prenait l'arrivée pour référence que 4 s, puis revenait à la cible de caméra ; la tuile de l'arrivée, hors du rayon de la cible, était **déchargée et son téléchargement abandonné** (`TL.forcedUntil`), puis `loadTiles` attendait 120 s. Ce n'était pas la grille de collision (142 ms de calcul pour 1 million de triangles à vitesse normale, 2 s à x10). v33 : promenade à **7,1 s** (x10), 1,6 s à vitesse normale (2,6 s avant).
  - L'arrivée demandée est la **référence du chargeur** (`TL.anchor`) jusqu'au début de la promenade ; ses tuiles démarrent **avant la vue d'ensemble** et **aucune autre tuile ne démarre** avant qu'elles soient prêtes. Leur grille passe en premier (budget 40 ms par image contre 6) ; en promenade, la grille de la tuile de l'avatar passe toujours avant les autres.
  - **Jamais d'écran noir sans texte** : « Chargement du sol… n/m tuiles prêtes · N s », texte blanc sur fond noir encadré. Après 15 s l'écran noir est retiré (vue d'ensemble visible) et la promenade démarre dès que la tuile est prête (`TL.pending`) ; le délai de 120 s a disparu (après 60 s : « attente longue »). Une erreur de chargement n'est plus cachée par le fondu.
  - **Une ligne de console par tuile** prête ou en échec (`[tuile] … prête : 23.0 Mo · 1002668 triangles · téléchargement … · analyse du GLB … · attente en file de grille … · construction de la grille …`) et `tilesState().log`.
- **Arrivée par défaut.** Sans lien, si une arrivée `default` existe, la page s'ouvre cadrée dessus et F démarre à son point avec son orientation ; `--target` explicite garde la priorité pour le cadrage (nouvelle clé de config `targetExplicit` ; une config sans cette clé garde l'ancien comportement). **Retour à l'arrivée** : bouton et touche **R** (téléportation avec attente de la tuile en promenade, recadrage en vue globale).
- **Marqueurs** : `--zone-marker discret|portee|aucun` (défaut = comportement d'avant) et `--show-spawns` (arrivées jamais dessinées sans cette option) ; réglage dans l'export du viewer et dans le récapitulatif de la ligne de commande.
- **Promenade** : **vol** (touche Début ; E monte, C descend ; murs solides ; jamais sous le sol ; `--fly` / `--no-fly`), **trois vues** (V : subjective, troisième personne, caméra libre ; la vue est écrite dans l'aide), champ **« Aller à x, y, z »** (virgule ou point décimal), **« Copier le lien de ma position »** (`#pos=x,y,z,yaw`, lu à l'ouverture comme une arrivée anonyme).
- **Chat** : saisie persistante (Entrée envoie et garde la saisie ouverte, Échap la ferme, les flèches déplacent l'avatar), **enregistrement** dans un fichier texte UTF-8 côté navigateur, **pseudo cité** (gras et « @ », bulle qui clignote 6 fois, bip Web Audio ; trois cases mémorisées), **complétion `@`** (5 pseudos au plus).
- **Couleur de l'avatar** : sélecteur mémorisé, envoyé dans `hello` ; `presence_server.py` accepte un entier de 0 à 0xFFFFFF et rejette sans bruit tout le reste. **Relancer `presence_server.py`.** `--log-ip raw` vérifié par un test (IP en clair dans la console et le journal) et documenté avec le rappel RGPD.
- **Zones enregistrées dans le dossier de la région** (viewer, Edge et Chrome, File System Access) : `X.zones.json` écrit directement, ancien gardé sous `X.zones.bak.json`, chemin et heure affichés ; sans l'API ou si refusé : téléchargement et phrase « enregistre ce fichier dans le dossier de la région… ». **F5 suffit** ensuite. `glb2html.py --tiles --zones` avec le fichier déjà en place : « zones déjà en place ».
- **Correctif (v32) découvert par les tests** : le script `glb2html.py` exporté par le viewer (bouton « Exporter le script Python ») plantait (`NameError: ZONES_LIVE`) : la constante manquait dans le bloc des défauts. Corrigé et testé (le script exporté génère une page).
- Le panneau d'aide laisse passer les clics (il s'agrandit : champ « Aller à », lien) ; `tests/tuiles.py` : le texte attendu **commence par** « Chargement du sol… » (le décompte et le temps sont ajoutés).
- Tests : nouveau `tests/v33.py` (159 contrôles ; navigateur : Chromium sans tête, vrai `presence_server.py`, région de tuiles lourdes) ; toutes les suites précédentes passent.
- Docs : `MODE_EMPLOI.md` § 2 et nouveau § 18, `README.md`, `CLAUDE.md` (décisions v33).

## v32 (22/10/2026)

- **Le viewer ouvre une région en tuiles.** Bouton « Ouvrir une région en tuiles (dossier) » (dossier qui contient `X.tiles.json`, choix ou glisser-déposer ; fichiers lus sur place, un par un, à la demande : jamais 1,3 Go en mémoire), ou `glb-viewer.html?tuiles=chemin/X.tiles.json` quand le viewer est servi en http (chemin relatif à la page, mêmes règles de sécurité que la coquille). Il utilise le chargeur de la coquille (`loadTiles` de `core.js`, source de fichiers abstraite : adresses http ou dossier choisi), donc mêmes rayon, marge, budgets et vue d'ensemble. **Repère du modèle d'origine, aucun recentrage** : zones, arrivées, cible et trou de la mer produits sont ceux de `glb2html.py --tiles`. Cible initiale = centre de l'étendue (même règle que `--tiles`). Toutes les fonctions d'édition de zones fonctionnent (créer, déplacer, rayon et hauteur, portails, arrivées, panneaux, Home Assistant, P en promenade). Le placement par clic se fait sur les tuiles détaillées chargées ; un clic hors tuile chargée dit en texte « Pas de tuile détaillée chargée à cet endroit… » et charge la tuile. Export `X.zones.json` (nom de la région), import d'un `X.zones.json` existant pour le compléter, récapitulatif de commande `glb2html.py --shared-shell -o X.html --tiles X.tiles.json --zones X.zones.json …` (hauteur de mer par défaut 20 m comme `--tiles`, cible écrite seulement si elle diffère). Export HTML autonome et `.zip` désactivés (pas de GLB unique), rotation non proposée, trou de la mer relatif au centre de la région. Ouvrir ensuite un `.glb` ferme le mode tuiles (tuiles et vue d'ensemble libérées, caméra, brouillard et distance maximale d'origine : `closeTiles`). Testé : dossier choisi, glisser-déposer (entrées de dossier simulées, sous-dossier), `?tuiles=`, refus de `..`.
- **Coordonnées.** Nouvelle section « Coordonnées (m) » du viewer : point visé (clic simple) et cible en texte (x, y, z, une décimale), boutons « Copier le point visé » et « Copier la cible ». La coquille affiche dans le panneau d'aide la position de la cible en vue globale ou de l'avatar en promenade (« Position cible (vue globale) : x 123.5 · y 15.0 · z -77.7 m »).
- **Zones liées à un objet en mode tuiles.** `glb2tiles.py` écrit dans les `extras` de chaque nœud copié `ref` (référence stable dans le GLB entier : le nom s'il est unique, sinon `nom#index`, rang dans l'ordre de parcours) et `box` (boîte monde de l'objet ENTIER, identique dans chaque morceau d'un objet réparti sur plusieurs tuiles) ; `X.tiles.json` porte `nodeRefs: 1`. Coût mesuré (GLB synthétique de 40 000 nœuds) : +0,5 s sur 8 s, +3 Mo sur 230 Mo. La coquille et le viewer indexent les nœuds des tuiles chargées par `ref` et résolvent les zones liées : la zone **apparaît quand la tuile de l'objet est chargée** (boîte de l'objet entier, même si un seul morceau est chargé) et disparaît au déchargement (absente de la scène, de la détection de proximité et des portails ; reconstruction des seules zones quand la résolution change). Le viewer lie une zone à l'objet cliqué (référence lue dans `extras.ref` en remontant les parents). Les références sont celles des noms du GLB, pas celles du chargeur de three.js (qui renomme les doublons) : une zone liée écrite en mode tuiles s'utilise en mode tuiles. **Anciennes tuiles** (sans `nodeRefs`) : zones liées ignorées avec « …redécouper avec glb2tiles v32 » en console ; `glb2html.py --tiles` avertit quand des zones sont liées ; `glb2tiles.py --analyse` et `--vue-ensemble-seule` signalent des tuiles existantes sans références. `--sans-references` écrit l'ancien format.
- **Coquille changée** (`core.js`, `template.html`) : une coquille `index.html` existante est différente et n'est jamais écrasée ; la supprimer avant de régénérer.
- Tests : nouveau `tests/v32.py` (53 contrôles : références d'objets dans les tuiles, objet réparti sur 4 tuiles, nom partagé, ancien format ; viewer en mode tuiles : dossier, glisser-déposer, `?tuiles=`, zone libre, portail, arrivée, zones liées à « Statue » et « Banc#1 », clic hors tuile, coordonnées et copie, export, commande, réimport, retour à un GLB ; coquille avec `glb2html.py --tiles --zones` : positions à 0,05 m, zone liée absente puis présente au chargement de la tuile, objet réparti, déchargement, arrivée par lien, positions affichées ; anciennes tuiles), `tests/glbfab.py` étendu (option `village`, terrain à face avant vers le haut pour le lancer de rayon). **`tests/tuiles.py` : la génération de ses tuiles reçoit `--sans-references`** (ses attentes ne changent pas : en format v31 les zones liées restent ignorées) ; toutes les autres suites passent sans modification.
- Docs : `MODE_EMPLOI.md` § 17, 17 bis et nouveau § 17 ter (pas à pas), `README.md`, `CLAUDE.md`.

## v31 (22/10/2026)

- **Images vides ou invalides (`glb2tiles.py`).** Sur la région « Free House Gallery 4X4 », 778 images sur 19 799 avaient un `bufferView` de 0 octet et faisaient échouer leur tuile (« THREE.GLTFLoader: Couldn't load texture »). Toute image embarquée de 0 octet, d'un autre format que PNG/JPEG/WebP ou **tronquée** (mesuré dans Chromium : un PNG, un JPEG ou un WebP coupé échoue comme une image vide, d'où la vérification de la fin du fichier) est remplacée à l'écriture par un PNG gris de 4 x 4 pixels (gris 128, celui de `oar2glb.py`), écrit une seule fois par tuile et partagé par toutes les références de la tuile. Matériaux, textures et coordonnées de texture inchangés. Vérification par en-tête, fin de fichier et en-têtes de blocs (l'image n'est pas lue en entier). `--analyse` et le rapport donnent le nombre d'images remplacées (distinctes et occurrences) ; `X.tiles.json` reçoit `replacedImages` (et un nombre par tuile).
- **Sortie de promenade (F).** `walkStop()` ne remet plus la caméra exactement où elle était : la cible de la vue globale (cercle d'atterrissage) est posée **au sol sous la dernière position de l'avatar** ; la caméra garde **le même décalage** (distance et direction) qu'avant l'entrée en promenade. En mode tuiles le chargeur suit cette cible : les tuiles autour de l'avatar restent chargées (avec l'ancien comportement elles partaient, testé). Valable aussi pour un GLB unique.
- **Vue d'ensemble légère `X.overview.glb`.** Produite par `glb2tiles.py` avec le découpage (`--sans-vue-ensemble` pour s'en passer) ou seule (`--vue-ensemble-seule`, mêmes options de découpage ; le découpage recalculé doit retrouver exactement les tuiles de `X.tiles.json`, sinon erreur claire). Un nœud par fichier de tuile (nom et `extras.tile` = clé de la tuile), un seul matériau, **aucune image**, couleurs de sommets : couleur moyenne de la texture de chaque matériau avec Pillow (facultatif), sinon couleur de base ; couleurs de sommets du terrain conservées. Chaque primitive **unique** est simplifiée une seule fois (regroupement de sommets sur une grille proportionnelle à sa boîte, Python standard) puis recopiée avec la matrice de chaque instance (testé : 25 simplifications pour 64 instances). Le terrain (pièces `extras.terrain`) est rééchantillonné à part sur un réseau régulier commun de 4 m : aucune fente entre patches (testé sur les arêtes ouvertes), hauteurs à moins de 5 cm. Omis : objets de plus grande dimension sous `--ov-seuil` (3 m), primitives translucides (BLEND), objets à squelette. Budgets `--ov-budget` 25 Mo et `--ov-budget-tri` 1 500 000 : le terrain prend au plus la moitié (son pas grossit sinon), puis les plus grands objets d'abord ; le seuil effectif monte, et la résolution baisse si le budget oblige à omettre des objets de plus de `--ov-seuil-max` (24 m). Rapport : poids, triangles, objets gardés et omis (par cause), couleurs, temps. `--analyse` imprime en plus la répartition des instances par étendue (1 à 64 m) pour choisir le seuil. Lecture du GLB par morceaux de 4 Mo au plus (testé), progression affichée.
- **Valeur par défaut du seuil (3 m).** Calcul de taille à l'écran, pas mesure sur la région : avec un champ de 38 degrés sur 1 080 pixels de haut, 3 m couvrent environ 22 pixels à 210 m (limite du rayon de chargement) et environ 8 pixels à 600 m. Le budget relève le seuil si besoin ; sur la vraie région, le tableau de `--analyse` donne les effectifs réels.
- **Coquille.** Si `X.tiles.json` mentionne `overview` (chemin relatif de même règle de sécurité que les tuiles), la vue d'ensemble est chargée **avant** les tuiles. Cellule masquée dès que la tuile détaillée est affichée (même bloc synchrone que l'ajout du groupe : jamais les deux, jamais aucun), réaffichée au déchargement ou en échec. Elle n'est utilisée ni pour les collisions, ni pour le sol, ni pour « Chargement du sol… », et n'entre pas dans `tileMaxMo` / `tileMaxTri` ; la ligne d'information (texte) la compte à part (« Vue d'ensemble (à part) : … Mo · … triangles »). La vue globale se cadre sur toute la région (distance maximale, brouillard et plan lointain suivent l'étendue) ; double-clic dessus : la cible se place au point lointain et les tuiles s'y chargent. Panne de la vue d'ensemble (404, fichier illisible) : avertissement, « Vue d'ensemble indisponible », comportement de la v30. Ancien `X.tiles.json` : comportement de la v30, cadrage sur le rayon. Le chargeur retire `/`, `.` et les espaces des noms de nœuds : la correspondance se fait par `extras.tile` (`userData.tile`).
- **`glb2html.py --tiles`** place aussi `X.overview.glb` à côté de la page (même règle que les tuiles : rien n'est copié si tout est déjà là) ; une entrée `overview` dangereuse (`..`, `:`…) est refusée avant toute écriture.
- **Tuiles d'une précédente exécution.** `glb2tiles.py` écrit les nouvelles tuiles, puis supprime les `T_*_*_*.glb` du dossier qui ne figurent plus dans le nouvel index (avant : tous supprimés d'abord) et en donne le nombre. Les autres fichiers ne sont pas touchés.
- **Durées mesurées** (GLB synthétiques de maillage régulier, Python 3.13 sans numpy) : 0,5 / 2 / 8 / 24 millions de triangles uniques en 0,3 / 1,2 / 4,5 / 13 s (environ 1,8 M triangles uniques par seconde, linéaire), mémoire 25 / 31 / 68 / 164 Mo ; 20 000 petits meshes et 40 000 instances : 15 s, 377 Mo ; terrain de 1 024 m (256 patches de 4 225 sommets) : 3,6 s, 57 Mo. Pillow (couleur moyenne d'une texture) : 2 ms (JPEG 512²), 5 ms (JPEG 1 024²), 19 ms (JPEG 2 048²), 21 ms (PNG 1 024²), 106 ms (PNG 2 048²).
- **Estimation pour « Free House Gallery 4X4 » (1,27 Go), à vérifier : aucune mesure sur le vrai fichier.** Vue d'ensemble seule, hors lecture et écriture des tuiles : terrain ≈ 4 s ; objets de 25 à 70 millions de triangles uniques (889 Mo de géométrie à 12 à 35 octets par triangle) : de 15 s (débit des maillages réguliers) à 4,5 min (débit des petits meshes : 0,26 M triangles par seconde) ; couleurs moyennes : 10 905 images distinctes à 2 à 20 ms, soit 20 s à 4 min. Total : de l'ordre de **1 à 9 minutes, probablement 3 à 5**, mémoire sous 1 Go. L'analyse et l'écriture des tuiles (déjà dans la v30) s'y ajoutent ; la vérification des 19 799 images ne lit que des en-têtes.
- Tests : nouveau `tests/v31.py` (65 contrôles : images invalides dont un témoin Chromium, vue d'ensemble, budgets, terrain sans fente, une simplification par primitive unique, tuiles obsolètes, sortie de promenade avec et sans tuiles, vue d'ensemble dans la coquille, panne, ancien index), `tests/glbfab.py` (GLB synthétiques), `tests/tuiles.py` ajusté (la géométrie de la vue d'ensemble fait partie de la base mémoire). Les autres tests passent sans modification.
- Docs : `MODE_EMPLOI.md` § 2, 17 et 17 bis, `README.md`, `CLAUDE.md`.

## v30 (22/10/2026)

- **La coquille charge une région découpée en tuiles par `glb2tiles.py`.** Champ `tiles` dans `X.config.json` (chemin relatif de `X.tiles.json`) ; sans lui, rien ne change (aucune clé de tuiles n'est écrite, les tests v23, v24, v27, portail_interne, modulaire et smoke passent sans modification). La page charge les tuiles dont la boîte est à moins de `tileRadius` m de l'avatar (en vue globale : de la cible), les plus proches d'abord, `tileConcurrency` téléchargements à la fois ; elle décharge au-delà de `tileRadius + tileMargin` (hystérésis), puis, si `tileMaxMo` ou `tileMaxTri` sont dépassés, les plus lointaines d'abord. Distance mesurée à la boîte réelle de la tuile (`min` / `max` de `X.tiles.json`), en plan X,Z. `?rayon=NNN` dans l'adresse remplace `tileRadius` (essais).
- Chargement par le chargeur existant (GLTFLoader, Draco, Meshopt) à partir d'un `ArrayBuffer`, analyse asynchrone, ajout à la scène seulement quand la tuile est prête, un groupe nommé `tile:<fichier>` par tuile. Déchargement complet : `disposeObject` (géométries, matériaux, textures) plus fermeture des images décodées ; `renderer.info.memory` revient au niveau de base (testé). Échec (404, GLB corrompu) : message dans la page, ligne d'information, nouvelle tentative plus tard (3 s, puis 6, 12… jusqu'à 30 s), sans bloquer les autres tuiles.
- **Promenade et collisions par tuile.** `buildCollisionGrid` devient un générateur (`collisionGridSteps`) : la promenade ordinaire l'exécute d'une traite (résultat identique) ; en mode tuiles, une grille par tuile est construite par tranches de 6 ms au plus par image, dès le chargement de la tuile, et supprimée au déchargement. Sol et murs viennent des seules tuiles prêtes (grille composite). L'avatar n'avance jamais vers un point dont une tuile n'est pas prête : déplacement bloqué, indicateur texte « Chargement du sol… », reprise dès que la tuile est prête ; ni chute ni saut. La touche F attend la tuile sous l'avatar (F de nouveau : annuler) ; une téléportation (portail interne) vers une zone non chargée attend de même. Les sols des patches de terrain, qui ont des bords communs, se prolongent d'une tuile à l'autre sans saut (testé sur 8 frontières).
- **Repère** : celui du modèle d'origine, sans recentrage (les tuiles gardent leurs coordonnées) ; `rotate` est appliqué à la racine des tuiles. La mer est centrée sur le centre de l'étendue des tuiles. La caméra se cadre sur le rayon de chargement. **Zones** : les zones libres fonctionnent comme avant ; les zones liées à un élément du modèle (champ `mesh`, référence `nom#index` calculée sur tout le modèle) sont ignorées avec un avertissement en console. Présence, chat, carte des mondes, portails : inchangés.
- **Ligne d'information** (texte seul, dans le panneau d'aide s'il existe) : tuiles chargées / total, Mo, triangles, tuiles en cours et en échec. En mode tuiles, la vue globale ne montre que les tuiles chargées (la vue d'ensemble légère viendra dans un autre lot).
- **`glb2html.py --tiles X.tiles.json`** (sans .glb ; `-o` désigne la région ; avec `--shared-shell` ou seul, implique `--modular`) : écrit `X.config.json` (champ `tiles` et `tileRadius` 150, `tileMargin` 60, `tileMaxMo` 200, `tileMaxTri` 8 000 000, `tileConcurrency` 4, réglables par `--tile-radius`, `--tile-margin`, `--tile-max-mo`, `--tile-max-tri`, `--tile-concurrency`), `X.zones.json`, la coquille et `lib/` comme d'habitude. `X.tiles.json` et ses tuiles ne sont copiés que s'ils ne sont pas déjà à côté de la page (sinon : « rien n'est copié » ; copie fichier par fichier de ce qui manque ou de taille différente) ; le message dit ce qui est fait. Cible de caméra par défaut : centre de l'étendue (hauteur 20 m) ; hauteur de la mer par défaut : 20 m. Chemins de tuiles refusés s'ils contiennent `..`, `:`, `?`, `#`, `\`, un segment vide ou commencent par `/` (règle identique dans la coquille, qui refuse aussi un champ `tiles` de ce genre sans aucune requête).
- La coquille change (chargement des tuiles) : une coquille existante différente n'est pas écrasée (avertissement habituel) ; la supprimer pour la renouveler.
- **`glb2tiles.py` : « octets gagnés » de `--exclure`.** Le calcul (géométrie et images qu'aucun objet conservé n'utilise) était correct : il vaut 0 quand tous les objets exclus partagent leurs primitives ou leurs images avec des objets conservés (cas d'un cube commun). Le rapport et `--analyse` le disent maintenant : ligne « octets des exclus qu'un objet conservé utilise aussi (non gagnés) » et phrase d'explication quand le gain est 0 ; clé `bytesShared` dans `excluded` de `X.tiles.json`. Test ajouté.
- Tests : nouveau `tests/tuiles.py` (région synthétique de 64 patches et 24 maisons découpée en 16 tuiles ; Chromium sans tête, réponses des tuiles retenues ou remplacées avec `page.route`) ; `tests/glb2tiles.py` étendu.
- Docs : `MODE_EMPLOI.md` § 17 bis, `README.md`, `CLAUDE.md` (décisions v30, limites, feuille de route).

## v29 (22/10/2026)

- **`tools/oar2glb.py` : terrain complet des régions de plus de 256 m.** convoar ne produit qu'un nœud « Terrain » plafonné (257 x 267 m sur une région de 1 024 m). La carte de hauteurs de l'OAR (`terrains/*.r32`) sert maintenant à construire des patches de `--terrain-patch` m (défaut 64), un mesh de (P+1)² sommets chacun, nommés « Terrain i,j », objets racine de la scène. Bords partagés identiques (hauteurs, normales, couleurs), dernier patch plus petit si n-1 n'est pas multiple de P, normales par différences centrées sur toute la carte, un seul matériau « terrain » simple face, indices 16 bits, pas de coordonnées de texture, couleur par sommet (`COLOR_0`) : sable humide sous l'eau, sable sec puis herbe en dégradé léger selon l'altitude, roche grise au-delà d'environ 35 degrés (palette dans `MODE_EMPLOI.md` § 15). Niveau d'eau : `WaterHeight` de `settings/*.xml`, sinon 20 m ; journalisé.
- `--terrain auto|oui|non` (défaut `auto`) : en `auto`, le nœud « Terrain » de convoar est remplacé seulement s'il couvre moins de 95 % de la carte ; région de 256 m ou terrain complet : GLB identique octet pour octet à celui de `--terrain non`. Le filtre des objets hors région épargne les patches.
- `--terrain-seul GLB OAR` (sans convoar, GLB de plusieurs Go) : le GLB n'est pas chargé en entier (JSON réécrit, chunk binaire recopié par morceaux de 8 Mo, nouveaux tampons ajoutés à la fin) ; sortie `X-terrain.glb` ou `--sortie`, l'original n'est jamais écrasé, aucune pause. OAR sans carte de hauteurs : message clair, code 0, rien d'écrit.
- Journal `[terrain]` : carte, niveau d'eau et son origine, patches, sommets, octets ajoutés, durée.
- **`tools/glb2tiles.py` : pause finale.** `input("Entrée pour fermer...")` ne lève plus `EOFError` sans console (script, tâche planifiée) : la pause est ignorée si stdin n'est pas interactif ; `--nopause` existait déjà. Même garde dans `oar2glb.py`.
- **`tools/glb2tiles.py --exclure REGEX`** (insensible à la casse, répétable) avec `--exclure-max-tri` (24) et `--exclure-max-meshes` (1) : retire du découpage les objets racine (et leurs descendants) dont le nom correspond ET qui respectent les deux garde-fous (par exemple les « boîtes de livraison » de 12 triangles d'un catalogue) ; jamais de décision sur l'étendue (boîte gonflée par les tampons partagés). Les exclus n'entrent pas dans les tuiles ni dans les calculs de poids, triangles et budget. `--analyse` et le rapport final : nombre d'exclus, triangles retirés, octets gagnés, objets conservés par les garde-fous, 20 noms les plus fréquents ; clé `excluded` dans `X.tiles.json` (seulement avec l'option). Expression invalide : message clair.
- Tests : nouveau `tests/terrain.py` ; `tests/glb2tiles.py` étendu (`--exclure`, pause sans console).
- Docs : `MODE_EMPLOI.md` § 15 et § 17, `README.md`, `CLAUDE.md` (décisions v29, feuille de route).

## v28 (21/10/2026)

- **Nouvel outil `tools/glb2tiles.py`** (fabriqué dans `dist/glb2tiles.py`) : découpe un GLB énorme en tuiles autonomes `X.tiles/T_<niveau>_<i>_<j>.glb` + `X.tiles.json`. Ni le viewer ni la coquille ne sont modifiés : le chargement des tuiles viendra dans un autre lot.
- **Lecture par morceaux** : le GLB n'est jamais chargé en entier (en-tête JSON, puis indices, positions et images par seek/read). Avancement dans le journal toutes les 5 % ou 10 s. GLB compressé (Draco, meshopt) et accessors `sparse` : refus avec message.
- **Découpage** : quadtree adaptatif sur X,Z, cellules non vides seulement, budget en Mo **et** en triangles (`--budget`, `--budget-tri`, `--min`). Objet racine gardé entier si poids autonome ≤ `--entier-poids` ET étendue ≤ `--entier-etendue`, sinon réparti instance par instance (parents recopiés avec leurs transformations). Objet avec skin : jamais réparti (joints hors de l'objet, `inverseBindMatrices` recopiés). Mesh unique plus lourd que le budget : avertissement. Meshes partagés dupliqués dans chaque tuile.
- **Compactage** : seuls les sommets indexés sont gardés (positions, normales, tangentes, UV, couleurs, joints, poids, cibles), renumérotés, indices en 16 bits si possible, min/max des positions recalculés, `byteStride` et `normalized` gérés (éléments de 3 octets complétés à 4).
- **`--analyse`** (lecture seule) : mesures de `glb-stats`, 10 meshes les plus lourds, 10 instances les plus éloignées, nombre de tuiles et duplication prévus, racines entières/réparties, recommandation en une phrase (« pas de découpage nécessaire » sous `--seuil` Mo et `--seuil-tri` triangles). Les positions ne sont lues que pour les primitives qui n'utilisent qu'une partie d'un tampon partagé (boîte exacte) ; le résumé le chiffre.
- `tools/glb-stats.py` : le calcul est découpé en fonctions communes `modele(g)` et `rapport(...)`, réutilisées par `glb2tiles.py` ; sortie inchangée (vérifié octet pour octet). `build.py` copie `glb-stats.py` dans `dist/` à côté de `glb2tiles.py`.
- `--version` (`glb2tiles vNN (jj/mm/aaaa)`, sans journal ni pause), version en première ligne de `glb2tiles.log`.
- Tests : nouveau `tests/glb2tiles.py` (GLB synthétiques : léger, accessor partagé, racine de 80 m, racine de 600 m à 1 000 enfants, mesh hors budget, mesh réutilisé, skin, instance à 3 km, Draco refusé, lecture par morceaux, version).
- Docs : `MODE_EMPLOI.md` § 17, `README.md`, `CLAUDE.md` (décisions v28, feuille de route).

## v27 (21/10/2026)

- **Repère des avatars visiteurs : la bulle de chat n'est plus recouverte.** Les repères sont empilés de bas en haut : nom, bulle (si elle existe), losange, avec une marge entre chacun, calculée sur les tailles réelles des sprites (`scale.y`). Le nom et la bulle suivent le même facteur d'éloignement k (la bulle grossit avec la distance comme le nom, donc le nom ne la recouvre plus de loin) ; le bas du losange est toujours au-dessus du haut de la bulle, de 1 à 4 lignes, de près comme de loin. Sans bulle, le losange est exactement à sa hauteur d'avant ; à l'apparition ou à la disparition d'une bulle il glisse (environ 0,2 s) au lieu de sauter. Ni couleur ni forme modifiées, protocole de présence inchangé.
- `getPresence()` expose en plus, par visiteur, `stack` (hauteurs bas / haut du nom, de la bulle et du losange, distance à la caméra), pour les tests.
- Tests : nouveau `tests/v27.py` (faux WebSocket injecté, sans serveur ni réseau) : nom < bulle < losange pour 1 et 4 lignes, à 8 m et à 120 m ; sans bulle, hauteur inchangée ; retour à la hauteur d'origine quand la bulle expire.

## v26 (21/10/2026)

- **Coquille unique en mode modulaire.** Une seule coquille (par défaut `index.html`) et un seul `lib/three-0.160.0/` servent plusieurs régions d'un même dossier ; chaque région n'ajoute que `NOM.glb`, `NOM.config.json` et `NOM.zones.json`. Adresse : `index.html?region=NOM` (`NOM.html` accepté : l'extension est retirée).
- La coquille reste identique, octet pour octet, pour toutes les régions (elle lit `?region=` à l'exécution). **Sans paramètre `region`, comportement inchangé** (fichiers déduits du nom de la page) : les pages déjà publiées et leurs coquilles continuent de marcher. Sans paramètre ni fichier correspondant : « Erreur : … introuvable (HTTP …) ».
- **Sécurité.** NOM doit être un seul nom de fichier : un nom vide, contenant `/` `\` `:` `?` `#` ou `..`, des caractères de contrôle, ou commençant par un point est refusé avec un message dans la page et **aucune requête réseau** (sinon `?region=https://autre-site/x` ferait charger config, zones et modèle depuis un site étranger). Contrôle fait avant toute requête ; le script `glb2html.py` applique la même règle à `-o`.
- `glb2html.py --shared-shell [COQUILLE.html]` (implique `--modular`) : `-o` désigne la région ; n'écrit que `X.glb`, `X.config.json`, `X.zones.json`, plus la coquille et `lib/` **s'ils sont absents** (une coquille existante et différente est conservée, avec avertissement). `--register` écrit l'adresse `COQUILLE.html?region=NOM` dans `regions.json` ; `--config-only` et `--zones-only` marchent avec cette structure. Vérifiés : `#spawn=` ajouté après la query string (carte, portails), « vous êtes ici » (reconnu par le salon puis par l'adresse complète), portail vers la même région (aucune navigation) ou vers une autre région de la même coquille.
- Viewer : « Exporter la structure modulaire (.zip) » donne `index.html`, `NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `lib/` (la région s'ouvre à `index.html?region=NOM`) ; le récapitulatif pour le script a une case « Coquille commune » (`--shared-shell` à la place de `--modular`). **Changement** : le `.zip` ne contient plus `NOM.html` mais `index.html`.
- `tools/oar2glb.py` : `--version` (affiche `oar2glb vNN (jj/mm/aaaa)` sans journal ni pause), version en première ligne du journal (`[oar2glb] …`), fabriqué dans `dist/oar2glb.py` par `build.py` (marqueur `__VERSION__`, comme `presence_server.py`).
- `tools/oar2glb.py --reencode` : les textures que Pillow ne sait pas lire sont remplacées par un gris neutre 4x4 au lieu d'être laissées à convoar (constat : convoar plante dans `OpenJPEG.DotNetDecode64` après environ 30 minutes sur une région 4x4 de 17 173 textures dont 762 illisibles) ; liste écrite dans `X-reenc-illisibles.txt` ; 8 cœurs au plus et lots de 512 pour borner la mémoire ; test ajouté dans `tests/oar2glb.py`.
- Tests : `tests/modulaire.py` étendu (deux régions avec la même coquille, région simple inchangée, absence de fichier, paramètres refusés `../x`, `https://…`, `a/b`, vide, point initial, encodés en pourcentage, sans aucune requête réseau ; carte, `#spawn=`, portails) ; `tests/oar2glb.py` (version source et `dist/`, première ligne du journal).
- Docs : `MODE_EMPLOI.md` § 16 (coquille unique), § 6 et § 15 ; `README.md` ; `CLAUDE.md` (décisions v26 ; feuille de route : régions énormes, notes seulement, rien d'implémenté).

## v25 (20/10/2026)

`tools/oar2glb.py` : correction des animaux riggés (animesh) et des prims invisibles, validée sur un vrai OAR (Jungle_Isle : 771 parties, 34 meshes riggés). Cette version regroupe les itérations de mise au point du 20/10/2026.

- **Meshes riggés reconstruits depuis l'OAR.** Pour tout mesh riggé, le `.llmesh` de l'OAR (`assets/*_mesh.llmesh`) est décodé (positions, normales, UV, triangles, domaine de position, bloc skin zlib + LLSD binaire) et `bind_shape_matrix` est appliquée ; l'échelle du prim est ignorée. Raison : la géométrie que convoar écrit pour ces meshes est inutilisable (étendues de sommets identiques pour des animaux différents, échelle cuite inconnue de l'OAR). Aucune règle propre à un animal. Matériaux et textures repris du nœud GLB (face i = primitive i), sens des UV détecté. Si le `.llmesh` est illisible, le mesh reste tel que convoar l'a produit.
- **Placement.** Les morceaux d'un même animal (un cheval = 6 meshes de même nom, chacun avec sa `bind_shape_matrix`) sont déplacés ensemble : centrés à l'horizontale sur la racine, rotation = racine x rotation du premier morceau, pieds sous la boîte racine (z moins la moitié de son échelle) ou à l'altitude de la racine si elle est elle-même riggée. Le terrain de l'OAR n'est pas utilisé. Garde-fou : une taille hors de 0,1 à 12 m laisse le mesh tel quel.
- **Prims invisibles retirés** (`--keep-invisible` pour les garder) : toutes les faces à alpha 0, ou texture invisible standard (`8dcd4a48-…`, `3a367d1c-…` ; `e97cf410-…` est le dégradé alpha, visible), nœuds dont tous les matériaux sont à alpha 0, et boîte racine d'animesh (prim simple, racine d'un objet dont toutes les autres parties sont des meshes riggés). Les enfants d'une racine retirée restent.
- **Correspondance nœud GLB ↔ partie de l'OAR** : UUID du prim, sinon UUID du mesh, sinon nom + position (2 m), ordre de l'OAR à distance égale. convoar ne conserve aucun UUID : sur Jungle_Isle tout passe par nom + position.
- **`--diag`** : ne modifie rien, ne lance pas convoar ; une ligne par partie de l'OAR (nom, UUID, riggé, échelle du prim, `bind_shape_matrix`, domaine de position, transparent, boîte racine d'animesh, nœud GLB trouvé et méthode, matériau GLB). Lit le `.gltf` de `<oar>-GLTF` (conservé par `--keep`), sinon le `.glb` voisin, ou `--glb`. Journal dans `oar2glb.diag.log` (la conversion écrit `oar2glb.log`).
- **`--reperes`** : un mât rouge de 15 m à chaque animal riggé posé, pour les retrouver dans le viewer.
- **Textures** : constat sur Jungle_Isle : `--reencode` faisait manquer environ 150 images sur 353 (textures grises) ; sans lui, aucune absente. Le script compare les images annoncées par le `.gltf` aux fichiers présents, relance convoar (2 essais de plus au maximum) en gardant les images déjà écrites, et résume les absentes en une ligne.
- Journal : « N mesh(es) riggé(s) remis à l'échelle, M prim(s) invisible(s) retiré(s) » et une ligne `[contrôle]` par animal (objets dont la boîte englobante contient son centre).
- Tests : `tests/oar2glb.py` (OAR synthétique, faux convoar, deux variantes de GLB : UUID dans les extras ou noms seuls ; cheval en 2 morceaux, mesh non normalisé, racine tournée, taille implausible, image manquante).
- `MODE_EMPLOI.md` : section 15 complète (commandes de `oar2glb.py`).

## v24 (19/10/2026)

- Page exportée (autonome et modulaire) : plus aucun cylindre pour les zones lien web, commande HA et portail. Zone liée à un élément : aucun objet ajouté ; au survol, curseur main, léger contour de l'élément et infobulle (nom + destination : adresse web, « Région : … », « Commande : … » ; jamais le webhook). Zone non liée : marqueur discret au sol (disque plat de 0,4 m + anneau fin, semi-transparent) avec le même survol ; la surface de visée est plus large que le marqueur et masquée par le relief. Clic = suivre le lien. Plus de panneau de texte permanent : le nom ne s'affiche qu'au survol ou à portée (« E : … »).
- Nouvelle option par zone « Toujours afficher le nom » (champ `showName`, décochée par défaut ; viewer, `clean_zones`, `.zones.json`, `.reglages.json`) : nom permanent au-dessus de l'élément ou du marqueur ; panneau complet pour une zone non liée de forme « panneau ».
- Viewer (édition) : cylindres conservés et toujours visibles pour toutes les zones non liées, panneaux compris (portée), contour pour les zones liées. Pas d'infobulle en édition.
- Changement de comportement : les zones non liées de forme « panneau » ne sont plus dessinées dans la page exportée sauf avec « Toujours afficher le nom ».
- La page exportée expose `window.__viewer` (comme le viewer) pour les tests.
- Tests : nouveau `tests/v24.py` (aucun mesh de cylindre, zone liée sans objet ajouté, marqueurs, infobulle avec destination exacte, webhook non affiché, marqueur masqué par le relief, clic, nom permanent, cylindres du viewer, case à cocher), en modulaire et en autonome.
- `MODE_EMPLOI.md` : nouvelle section 2 bis.

## v23 (19/10/2026)

- Viewer, clic : un clic simple sur le modèle n'a plus d'effet sur la cible caméra ni sur le cercle d'atterrissage, dans aucun mode. Il affiche le nom de l'élément ET les coordonnées du point touché (x, y, z, 2 décimales) dans « picked » et la barre d'état. Seul le double-clic choisit la cible / l'atterrissage, comme la page exportée.
- Viewer, zone : bouton « Placer ici (dernier point cliqué) » (copie x, y, z du dernier clic simple).
- Liaison à un élément : on lie le morceau réellement cliqué. Si son nom est partagé par plusieurs objets (OAR : prims répétés), la zone stocke `nom#index` (rang de l'objet parmi ceux de ce nom, ordre de parcours three.js). Nom unique : le nom seul, comme avant (zones existantes inchangées). Règle commune : `resolveMeshRef` (core.js) et `resolve_mesh_ref` (glb2html.py). glb2html.py n'ouvre pas le GLB : il ne fait que transporter la référence.
- `LINK_MAX` passe de 30 à 10 m. Refus : « Élément trop grand (L × l × h m) : probablement fusionné avec un bâtiment dans l'OAR. Délie-le dans OpenSim ou utilise une zone cercle. »
- Viewer : au chargement d'un GLB dont les réglages sont restaurés depuis le navigateur, la barre d'état dit « Réglages restaurés depuis la mémoire du navigateur (N zone(s)) ».
- Correctif : « Oublier les réglages de ce fichier » était annulé en 1,5 s par l'enregistrement automatique ; la mémoire reste maintenant vide jusqu'à la prochaine modification.
- Rotation de la région (0, 90, 180, 270°, axe vertical) : réglage `rotate` (liste dans le viewer, `--rotate` dans glb2html.py, `rotate` dans la config, `.reglages.json` et la commande générée ; relu par `--settings`). Appliquée à la racine du modèle au chargement, avant recentrage, boîte englobante, sol de promenade, trou et vignette. Changer la valeur dans le viewer fait tourner du même angle, autour du centre de la région : zones (position + orientation), arrivées, caméra, cible (donc atterrissage), dernier point cliqué, et le trou de la mer (non demandé, mais il resterait hors de l'île sinon). Zones liées : elles suivent leur élément. Les zones d'un fichier donné à `--rotate` sont déjà dans le repère tourné.
- `MODE_EMPLOI.md` mis à jour pour la v23 : clic et double-clic, « Placer ici », formats de lien web, limite de 10 m et linksets OpenSim, rotation et vignette, dépannage, nouvelle section 14 « Réglages mémorisés ».
- Tests : nouveau `tests/v23.py` (clic simple sans effet, double-clic, « Placer ici », deux meshes de même nom à 100 m, mesh de 30 m refusé, rotation 180 avec zone sur le mesh nord, mémorisation, page générée `--rotate 180` aux mêmes positions que le viewer, « Oublier »). Pour obtenir de vrais doublons de nom, le modèle de test instancie un mesh à deux primitives : three.js rend uniques les noms de nœuds (`_instance_N`), mais les enfants des clones gardent leur nom.

## v22 (19/10/2026)

- Portail interne : un portail dont la « Page de destination » est vide, ou désigne la page elle-même, pose le visiteur sur le point d'arrivée indiqué de la même région (fondu, sans rechargement : présence et chat conservés). Avant, la page restait sur un écran noir. Arrivée absente : message « Point d'arrivée … introuvable dans cette région ».
- Noyau : `teleportTo(pos, yaw)` (hors promenade : `walkStart`). Les portails « en marchant dedans » sous les pieds à l'arrivée ne se déclenchent pas tout de suite (pas de ping-pong).
- Viewer : libellé « Page de destination (adresse ou fichier .html ; vide = cette région) » ; l'aperçu applique le portail interne en promenade.
- `MODE_EMPLOI.md` : zones, arrivées, portails (même région et autre région), panneaux, liaison, zones privées, publication, dépannage.
- Tests : nouveau `tests/portail_interne.py` ; `tests/modulaire.py` attend le chargement réel des pages exportées au lieu d'un délai fixe (échouait sur une machine lente).

## v21 (19/10/2026)

- Correctif viewer, « Lier à un élément » sur un gros modèle (Atoll) : le contour affiché était un énorme cube noir ou un petit cube sous la région, et le cercle d'atterrissage pouvait se déplacer.
- Mode liaison exclusif : le noyau ignore clics, double-clics et survol pendant la liaison (le double-clic déclenchait l'atterrissage) ; il reste verrouillé 600 ms après une liaison réussie. Le mode se quitte en cliquant sur le bouton, en posant une zone ou en plaçant le trou.
- On lie le mesh nommé touché (éléments traversables ignorés), non un parent. Boîte englobante calculée en coordonnées monde après mise à jour des matrices depuis la racine (`boxOfMeshes`). Boîte vide ou non finie : élément refusé.
- Un élément de plus de 30 m est refusé avec un message ; le refus laisse le mode actif.
- Le viewer affiche le nom choisi, sa taille en mètres et un contour fil de fer. La sélection d'une zone liée contourne l'élément lui-même (la boîte du groupe de repère, non rendue, produisait le cube parasite).
- Test : modèle à racine décalée et mise à l'échelle ×2 avec voile traversable et sol géant (`tests/modulaire.py`, `test_liaison`).

## v20 (18/10/2026)

- Mode modulaire universel : la coquille `<page>.html` est la même, octet pour octet, pour toutes les régions (~85 Ko). Elle déduit ses fichiers de son propre nom (`X.html` charge `X.config.json`, `X.glb` et `X.zones.json` du même dossier) : aucun nom écrit en dur, elle se copie sous un autre nom avec ses trois fichiers frères renommés. Titre de l'onglet = champ `room` de la config, fond = `skyColor`. `lib/three-0.160.0/` contient toujours Draco et Meshopt (la coquille ne dépend plus du contenu du `.glb`).
- Zones relues à chaque rechargement : `X.zones.json`, sinon `zones.json` du même dossier, sinon aucune zone, sans erreur. Corrige la v19, où modifier `zones.json` dans le dossier du site n'avait aucun effet (les zones étaient figées dans la config). Le mode modulaire écrit les zones dans `X.zones.json`, jamais dans `config.json` (`zones: []`).
- `--config-only` ne touche pas `X.zones.json`, sauf si `--zones` est donné. `--zones-only` marche sur une page modulaire (`-o X.html --zones z.json`). Régénérer avec `--modular` sans source de zones n'écrase pas un `X.zones.json` existant.
- Viewer : bouton « Exporter la structure modulaire (.zip) » à côté de « Exporter HTML autonome » (inchangé) : `X.html`, `X.glb`, `X.config.json`, `X.zones.json`, `lib/three-0.160.0/` (`draco/` compris). Le `X.html` du zip est identique octet pour octet à celui de `glb2html.py --modular` : `build.py` prend le texte de la coquille dans `gen_tpl.py` (`build_shell`), sans le recopier.
- Zones liées à un élément du modèle (champ `mesh`, nom exact) : l'élément devient cliquable (curseur main, contour au survol), touche E à moins de `radius` mètres de l'élément, portail déclenché en s'approchant. Un élément traversable (`walkIgnore`) ne bloque pas le clic (valable pour toutes les zones). Si l'élément est introuvable dans le modèle, la zone reste à sa position.
- Viewer : boutons « Lier à un élément » (le clic ignore les éléments traversables : il lie la boîte, pas le voile transparent devant) et « Délier » dans chaque zone. `mesh` est validé dans `clean_zones`.
- `--title` et `--zones-live` sont ignorés (avec avertissement) en mode modulaire.
- Tests : nouveau `tests/modulaire.py` (coquille identique, copie renommée, rechargement des zones, secours `zones.json`, `--config-only` / `--zones-only`, zones liées, voile traversable, touche E, portail à l'approche, deux exports du viewer, zip) ; `tests/smoke.py` inchangé.

## v19 (18/10/2026)

- Mode modulaire : `--modular` écrit une coquille légère `<page>.html` (~80 Ko), `<page>.glb` (octets bruts, non encodés), `<page>.config.json` (le même `cfg` que la page autonome, zones et carte comprises) et `lib/three-0.160.0/` partagé par toutes les pages du dossier (modules à plat, décodeurs Draco/Meshopt ajoutés au besoin). La page se charge par `fetch` : elle exige http(s) (message explicatif si ouverte depuis le disque). Le mode autonome reste le défaut.
- `--config-only -o page.html` : réécrit seulement `<page>.config.json` (et `regions.json` / la page carte avec `--register` / `--map-page`), sans toucher au `.glb` ni à la coquille. Le salon (`room`) existant est conservé si `--room` n'est pas donné. Les visiteurs rechargent la page pour voir le changement.
- `build_html` est scindé : `build_cfg` fabrique le dictionnaire de réglages (commun aux deux modes) ; `build_html` accepte `modular=True`.
- Viewer : case « Mode modulaire » (ajoute `--modular` à la commande, courte ou non). L'export de page depuis le viewer reste autonome.
- `tests/smoke.py` : teste le mode modulaire sous `python -m http.server` (chargement des 3 GLB, cfg identique au mode autonome, modification de `config.json` puis rechargement, `--config-only`, config absente, ouverture depuis le disque).

## v18 (18/10/2026)

- `--settings [FICHIER]` : le script relit tous les réglages enregistrés par le viewer (trou, vagues, caméra, zones, fiche de région, vignette). La ligne de commande l'emporte sur le fichier.
- Viewer : case « Commande courte » (utilise `--settings`).
- `--register` sans `.glb` : ajoute ou met à jour une région dans `regions.json` sans rien régénérer (région d'un collègue, par exemple).
- Chaque région peut porter son propre serveur de présence (`presence`) ; la carte interroge chaque serveur.
- `--map-url` accepte plusieurs adresses séparées par des virgules (cartes de plusieurs propriétaires, fusionnées).
- `--thumb` accepte une adresse http(s) (vignette en lien).
- `--map-page` n'écrase plus la page carte par une page vide.

## v17 (18/10/2026)

- Carte : `--register`, `--region-name`, `--region-url`, `--region-xy`, `--region-spawn`, `--thumb`.
- Page web « carte des mondes » : `--map-page` (liens réels vers chaque région, compteurs de visiteurs).
- Viewer : bouton « Enregistrer la vignette (.jpg) », champ « page carte », ligne de commande avec `--register`.
- Placement compact de la carte : les grands vides entre régions sont compressés.

## v16 (18/10/2026)

- Mémorisation des réglages par fichier, carte des mondes (touche M), zones/portails, présence, chat, modération.

## v1 à v15

- Développement initial (viewer, export HTML autonome, promenade, présence). Les décisions sont dans CLAUDE.md.
