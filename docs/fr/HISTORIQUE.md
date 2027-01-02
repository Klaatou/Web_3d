# Retrouver chaque version


> **Numérotation du manuel.** Les renvois « manuel § N » de ce fichier datent d'avant la refonte du manuel (03/11/2026) et suivent l'ancien plan ; la table de correspondance est dans `CLOUD_RAPPORT.md` (et le chapitre 13 du manuel résume ce que chaque version a apporté).
Les premières versions ont toutes été faites le 18/10/2026. Cet historique a été **reconstitué après coup** à partir des sauvegardes de sources faites pendant la journée ; il est fidèle sur ce qui existe, mais incomplet.

## Ce qu'il faut savoir

- Chaque ligne ci-dessous est un état des sources (dossier `src/`) à la fin d'une série de modifications. La date est au format jj/mm/aaaa. L'heure (heure de Paris) n'est renseignée que pour les entrées reconstituées ; à partir de v19, une ligne est ajoutée à chaque livraison (voir « Livraison d'une version » dans `CLAUDE.md`).
- **Avant 12:05, rien n'a été conservé** : le travail avait commencé vers 09:28 (première demande), avec l'export de base, le trou de mer et la haute résolution.
- Les numéros de version ne s'affichent dans les pages qu'à partir de v5 (vers 16:13). Les étiquettes **v14 à v18** sont posées ; v19 (commit `5632bd5`) et les suivantes sont à poser avec la commande donnée à chaque livraison. v14 a été vérifié octet pour octet contre les fichiers v14 fournis au projet ; v15 à v17 sont les états relevés au début de chaque version suivante ; v18 est le dernier état.
- Les messages de chaque entrée ont été écrits après coup, d'après les différences entre états et l'ordre des demandes.
- Les fichiers fabriqués (`dist/`) ne sont pas dans le dépôt. Seul le dernier état contient `build.py` : pour refabriquer une ancienne version, récupérer ses `src/` et les fabriquer avec le `build.py` du dernier état.
- L'auteur des entrées est `Klaatou` par commodité ; les prochaines entrées prendront l'identité configurée sur ton poste.

## Historique

| Date       | Heure | Étiquette | Contenu                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ---------- | ----- | --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 18/10/2026 | 12:05 |           | Promenade à la première personne (touche F) : première ébauche du noyau                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 18/10/2026 | 12:44 |           | Collisions par grille et éléments traversables                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 18/10/2026 | 13:23 |           | Nom de l'élément au clic ; visiteurs en temps réel                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 18/10/2026 | 13:50 |           | Viewer : premier état conservé                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 18/10/2026 | 14:28 |           | Chat : bulles et durée réglable ; premiers états du script et du gabarit de page                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 18/10/2026 | 14:54 |           | Serveur : limites de débit du chat, historique, proxy                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 18/10/2026 | 14:55 |           | Zones : portails, panneaux lien web et Home Assistant, points d'arrivée                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 18/10/2026 | 15:42 |           | Viewer : éditeur de zones et profils public/perso                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 18/10/2026 | 16:32 |           | Vue globale : visiteurs en promenade visibles (spectateur)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 18/10/2026 | 16:39 |           | Repère d'atterrissage au sol et choix du point d'arrivée                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 18/10/2026 | 16:55 |           | Export : zones, profils et ligne de commande PowerShell                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 18/10/2026 | 17:17 |           | Téléportation au double-clic fiable malgré le lag                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 18/10/2026 | 17:55 |           | Losange des visiteurs masqué derrière les murs ; noms mémorisés                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 18/10/2026 | 18:02 |           | Panneau de réglages pour les visiteurs                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 18/10/2026 | 19:25 | v14       | v14 : zones rechargeables, éjection et bannissement                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 18/10/2026 | 20:14 | v15       | v15 : carte des mondes (touche M)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 18/10/2026 | 20:52 | v16       | v16 : réglages mémorisés par fichier ; carte orientée X est / Y nord                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 18/10/2026 | 21:04 | v17       | v17 : --register, page carte, vignette enregistrable, placement compact                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 18/10/2026 | 21:20 |           | v18 : --settings, enregistrement sans .glb, cartes multi-sources                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 18/10/2026 |       | v19       | v19 : mode modulaire (`--modular`, `--config-only`, case « Mode modulaire » du viewer), commit `5632bd5`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 18/10/2026 |       | v20       | v20 : mode modulaire universel (coquille identique pour toutes les régions, zones relues dans `<page>.zones.json` ou `zones.json`, export `.zip` du viewer, zones liées à un élément du modèle)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 19/10/2026 |       | v21       | v21 : correctif « Lier à un élément » (mode exclusif, boîte en coordonnées monde, mesh nommé touché, refus au-delà de 30 m, contour fil de fer)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 19/10/2026 |       | v22       | v22 : portail vers un point d'arrivée de la même région, mode d'emploi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 19/10/2026 |       | v23       | v23 : clic simple sans effet sur la cible, liaison au morceau cliqué (nom#index, limite 10 m), rotation de la région, mode d'emploi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 19/10/2026 |       | v24       | v24 : les liens se comportent comme sur le web (plus de cylindres dans la page exportée, marqueur au sol, infobulle au survol, option « Toujours afficher le nom »), mode d'emploi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 20/10/2026 |       | v25       | v25 : oar2glb.py, meshes riggés reconstruits depuis le .llmesh de l'OAR, prims invisibles et boîtes d'animesh retirés, --diag, --reperes, --keep-invisible, relance de convoar si des images manquent, mode d'emploi                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 21/10/2026 |       | v26       | v26 : coquille unique en mode modulaire (`--shared-shell`, `index.html?region=NOM`, nom refusé sans requête réseau), export `.zip` du viewer en `index.html`, `oar2glb.py --version` fabriqué dans `dist/`, notes « régions énormes »                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 21/10/2026 |       | v27       | v27 : repères des avatars empilés (nom, bulle de chat, losange) : la bulle n'est plus recouverte, `tests/v27.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| 21/10/2026 |       | v28       | v28 : `tools/glb2tiles.py` (découpage d'un GLB énorme en tuiles autonomes, `--analyse`), `glb-stats.py` en fonctions communes, `tests/glb2tiles.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 22/10/2026 |       | v29       | v29 : oar2glb.py terrain complet des régions de plus de 256 m (patches depuis la carte de hauteurs, `--terrain`, `--terrain-patch`, `--terrain-seul`), glb2tiles.py `--exclure` et pause sans console, `tests/terrain.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| 22/10/2026 |       | v30       | v30 : la coquille charge une région en tuiles (`tiles` dans `X.config.json`, rayon, hystérésis, budget Mo / triangles, grille de collision par tuile, sol bloqué tant que la tuile n'est pas prête, `?rayon=`), `glb2html.py --tiles`, `glb2tiles.py` explique les « octets gagnés » à 0, `tests/tuiles.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 22/10/2026 |       | v31       | v31 : `glb2tiles.py` remplace les images vides, invalides ou tronquées par un PNG gris (une par tuile) et écrit une vue d'ensemble légère `X.overview.glb` (`--vue-ensemble-seule`, `--ov-*`) ; la coquille la charge avant les tuiles, masque chaque cellule quand sa tuile est affichée, cadre toute la région ; sortie de promenade : cible sous l'avatar, même décalage de caméra ; anciennes tuiles supprimées ; `tests/v31.py`, `tests/glbfab.py`                                                                                                                                                                                                                                                                                                                                                          |
| 22/10/2026 |       | v32       | v32 : le viewer ouvre une région en tuiles (dossier choisi ou glissé, `?tuiles=`, repère d'origine, vue d'ensemble, placement de zones sur les tuiles chargées, export `X.zones.json` et commande `--tiles`), coordonnées du point visé et de la cible avec copie, position affichée dans le panneau d'aide de la coquille, zones liées à un objet en mode tuiles (`extras.ref` / `extras.box` écrits par `glb2tiles.py`, `--sans-references`), `tests/v32.py`                                                                                                                                                                                                                                                                                                                                                   |
| 22/10/2026 |       | v33       | v33 : démarrage avec une arrivée corrigé (référence du chargeur = arrivée, tuiles de l'arrivée d'abord, texte « Chargement du sol… » et plus d'écran noir muet, journal par tuile), arrivée `default` et retour (R), `#pos=` et « Aller à », vol et trois vues, chat persistant / enregistré / pseudo cité / complétion, couleur d'avatar, `--zone-marker`, `--show-spawns`, `--fly`, zones enregistrées dans le dossier de la région, `tests/v33.py`                                                                                                                                                                                                                                                                                                                                                            |
| 22/10/2026 |       | v34       | v34 : aide sélectionnable et bloc d'état séparé (vue, mode, souris, position), zone de survol des marqueurs au rayon de l'anneau, vol (Page Haut / Page Bas, atterrissage automatique, bouton), souris libre après Échap (G, bouton), couleur en direct, `glb2html.py --maj`, lien personnel `#name=…&key=…`, pseudo de la page carte, `tests/v34.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 22/10/2026 |       | v35       | v35 : aide en groupes et panneaux repliables, commandes à la Firestorm (F / P / E / Page Haut / course / M / Ctrl+M / Fin / Alt), vol par appui long, troisième personne (caméra qui orbite, avatar qui se tourne vers sa marche), infobulles de zones à 40 m (`--zone-info-dist`), copie sans contexte sécurisé, molette et orbite de la caméra libre, `--maj` avec la carte des mondes                                                                                                                                                                                                                                                                                                                                                                                                                         |
| 23/10/2026 |       | v36       | v36 (lot A) : F et P entrent et sortent de la promenade, E redevient la touche des zones, vol par Début / Page Haut maintenu / Espace, disposition AZERTY / QWERTY (lettres réelles dans l'aide, M par la lettre imprimée), aide et informations en trois temps, arrivée occupée (décalage du nouvel arrivant), repères de portail en cône (`--zone-cone`, T), sons d'arrivée / départ / citation avec volume, « Copier ma position » (URL / xyz) et « Aller à » avec `#pos=`, `tests/v36.py` ; lots B à D : interface de la page, du viewer et des outils Python en français et en anglais (`src/i18n/*.json`, réglage « Langue / Language », `--lang`, `WEB3D_LANG`), `REFERENCE_OPTIONS.md` bilingue, `README.en.md`, `tests/i18n.py`, `v36_lang.py`, `v36_viewer_lang.py`, `tools_lang.py`, `doc_options.py` |
| 23/10/2026 |       | v37       | v37 : indicateur de course, boussole (`--compass`, `--north`), cône de taille constante avec distance (`--zone-info-dist` 150 m, jusqu'à 500), arrivée occupée autour de l'occupant et tournée vers lui, pseudo cité clignotant jusqu'à la première action, hash séparé par & ou #, fenêtres Aide / Informations redimensionnables, touche O (Réglages) ; historique du chat (`--history` 200, `--history-file`, `--history-days`, message `history`, bouton « Messages plus anciens », non lus, citations) ; région par défaut (`default.json`, `--default`), `--lib-url`, sous-dossiers (`?region=a/b/nom`) ; `--help` des outils avec nom et version                                                                                                                                                          |
| 23/10/2026 |       | v38       | v38 : manuel, procédures et historique traduits en anglais (`docs/en/`), documents français dans `docs/fr/` (`MODE_EMPLOI.md` devient `MANUEL.md`), `README.md` en anglais et `README.fr.md`, `verif_trad.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 23/10/2026 |       | v39       | v39 : bouton « Copier le diagnostic » (page et viewer : version, carte graphique, rendu, tuiles, état, présence, dernières erreurs ; adresses masquées), `tests/v39.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| 24/10/2026 |       | v40       | v40 : fenêtre Arrivées (touche L, téléportation), bouton « Recentrer la vue », lien « Manuel complet », bulle du diagnostic, `tests/v40.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 24/10/2026 |       | v41       | v41 : bulles des fenêtres H, I, L et Réglages, fenêtres déplaçables par le titre (piles de gauche et de droite, libres), disposition retenue et fichier `disposition.json`, `tests/v41.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| 24/10/2026 |       | v42       | v42 : rendu léger (case et « Réglages fins… » : résolution, images par seconde, vue d'ensemble seule, rayon des tuiles, anticrénelage ; `--light`), Réglages plus étroite, `tests/v42.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| 24/10/2026 |       | v43       | v43 : manuel § 27 « Référence des fichiers JSON », exemples dans `docs/samples/`, `tests/samples.py`, noms en anglais (options, valeurs, clés, adresses ; anciens noms acceptés), `gen_reference.py` sans pause                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| 24/10/2026 |       | v44       | v44 : derniers noms en anglais (`gen_reference.py`, `verif_trad.py`, messages `[update]`, noms d'exemple de l'aide, menu « Marqueur des portails et zones libres » du viewer), contrôle automatique des anciens noms dans `tests/samples.py`, historique complété (v38 à v44)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 24/10/2026 |       | v45       | v45 : la page dit pourquoi la connexion de présence s'est fermée (`tests/v45.py`, manuel § 28), diagnostic « Connexion de présence » ; procédures § 11 complétées (Tailscale Funnel essayé, voie D VM Linux + Funnel + Apache, cas d'un autre service déjà publié) ; dossier `lib` de la coquille réglé par une seule ligne (`const LIB`), `--update` la garde, `dist/index.html` fabriqué par `build.py`, page d'essai `tests/essai_importmap.html` (`tests/v45_lib.py`)                                                                                                                                                                                                                                                                                                                                        |
| 25/10/2026 |       | v46       | v46 : commandes à l'écran (manuel § 29) : ligne d'état toujours visible, flèches 3 x 3 en promenade (avancer, reculer, tourner, pas de côté, Courir, monter et descendre en vol) et en vue globale (déplacer, tourner, rapprocher, recentrer), touche K et bouton « Flèches (K) » ; mode tactile (colonne de boutons, menu, plein écran, fenêtres réduites avec ✕, glisser du doigt pour regarder, chat tactile, écran à l'horizontale, bulle par appui long) ; bulles sur tous les boutons ; une coquille pour tout un site (§ 29.8) ; `tests/v46.py`                                                                                                                                                                                                                                                           |
| 25/10/2026 |       | v47       | v47 : carte des mondes (manuel § 30) : tuile « N visiteurs · N en promenade » et bulle au survol, adresse facultative (`showUrl`, case « Afficher les adresses »), `regions.json` avec en-tête conservé par `--register`, `visitors` dans la réponse du serveur de présence, `dist/carte.html` universelle ; `tests/v47.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 25/10/2026 |       | v48       | v48 : journal des visites (manuel § 31) : le serveur de présence note chaque visite dans un fichier à part (`--visits`, sans IP ; `--visits-days`, `--visits-names`), commande `visits-key ROOM` ; le créateur ouvre sa page avec `#visits` et la clé : résumé par jour, visites des 30 derniers jours, CSV ; `tests/v48.py`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| 25/10/2026 |  | v49 | v49 : `glb2html.py --scan-sites` met à jour `regions.json` depuis le dossier des sites (fiches, vignettes `NOM.jpg`, rien supprimé), manuel § 32 ; `tests/v49.py` |
| 25/10/2026 |  | v50 | v50 : viewer, carte des mondes : import et export de `regions.json` avec en-tête, champs des fiches gardés, « Ajouter » sur place (manuel § 33) ; `tests/v50.py` ; README, procédures § 4 et § 7, `CLAUDE.md` mis à jour |
| 25/10/2026 |  | v51 | v51 : créateurs sur le serveur de présence (manuel § 34) : `--creators` (`presence_creators.json` relu à chaud : origines, préfixe de salon, limites, suspension), refus affiché par la page et le viewer, commande `creators` ; `tests/v51.py` |
| 25/10/2026 |  | v51 | v51 (suite, livrée d'abord en v52) : serveur de présence, une connexion fermée sans requête donne une ligne « vide » avec l'adresse au lieu d'une trace (manuel § 34.9) ; `tests/v51_vides.py` |
| 25/10/2026 |  | v51 | v51 (suite) : adresse de présence `ws://*:PORT` (l'étoile prend le nom de la page) pour la page, la fenêtre Carte, `carte.html`, le journal des visites et le viewer (manuel § 34.10) ; `tests/v51_etoile.py` |
| 25/10/2026 |  | v52 | v52 : `carte.html` (décompte des régions, total, surveillance des arrivées avec son et repère, vignette agrandie à 400 px, visiteurs et promeneurs sur deux lignes en français), « promeneur », case « Afficher la mer » (manuel § 35.1 à 35.4) ; `tests/v52.py` |
| 25/10/2026 |  | v52 | v52 (suite) : serveur de présence, une requête HTTP ordinaire donne une ligne « requête http » au lieu d'une trace (manuel § 35.5) ; `tests/v52_http.py` |
| 25/10/2026 |  | v52 | v52 (suite) : région en tuiles renommée, la vue d'ensemble reste reliée aux tuiles par le nom de fichier (manuel § 35.6) ; `tests/v52_renom.py` |
| 25/10/2026 |  | après v52 | Documents : vue d'ensemble en une page (`docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`) ; section « Crédits » des README |
| 26/10/2026 |  | après v52 | README : prérequis du convertisseur externe `convoar.exe` pour `oar2glb.py` ; `.gitattributes` (fins de ligne LF dans le dépôt) |
| 27/10/2026 |  | après v52 | Lot correctif après audit : journal du serveur de présence sans caractère de contrôle, `.gitignore` (`*.zones.json`, `*.jsonl`), origine `null` sans guillemets signalée, README, manuel § 20.8, § 34 et § 35.5, tests réparés, hygiène du code ; `tests/correctifs_v52.py` |
| 27/10/2026 |  | après v52 | `oar2glb.py` : plus de chemin personnel par défaut pour `convoar.exe` (variable `CONVOAR`, PATH, à côté de l'outil), message d'aide avec l'adresse de téléchargement ; `tests/correctifs_v52.py` |
| 27/10/2026 |  | après v52 | README : GIF de démonstration (`docs/images/PalmIsland_demo.gif`, région PalmIsland) |
| 28/10/2026 |  | après v52 | Démo en ligne : dépôt `Web_3d_demo` publié avec GitHub Pages (régions PalmIsland et Hobbit, portails relatifs, sans présence) ; README : lien vers la démo, GIF cliquable |
| 28/10/2026 |  | après v52 | Démo : README bilingue du dépôt `Web_3d_demo`, aperçu de partage (`ajout_og.py` et `preview.jpg`, hors dépôt), description, mots-clés et image de partage des dépôts GitHub |
| 28/10/2026 |  | après v52 | `carte.html` : case de surveillance cachée sans serveur de présence ; serveur de présence : requêtes illisibles (sondages RDP, TLS) en une ligne ; `tests/v52.py`, `tests/v52_http.py` |
| 28/10/2026 |  | après v52 | Souris : un clic dans la vue ne la capture plus, seulement **G** ou le bouton « Capturer la souris » ; textes d'aide, manuel, `tests/v34.py` |
| 28/10/2026 |  | après v52 | Souris : la touche **G** devient une bascule (capture / libère) ; le bouton ne fait que capturer ; textes d'aide, manuel, `tests/v34.py` |
| 29/10/2026 |  | après v52 | Icône « 3D » des pages, remplaçable par un `favicon.ico` à côté de la page (`src/favicon.ico`, `build.py`, manuel § 36.1) ; `tests/icone.py` |
| 29/10/2026 |  | après v52 | `carte.html` : l'adresse affichée sort du lien de la vignette (sélectionnable et copiable), zoom conservé ; `tests/v52.py`, `tests/v47.py` |
| 29/10/2026 |  | après v52 | Serveur de présence : IPv6 par préfixe `/64` (limite et bannissements), commande `oublier <pseudo>` ; page : arrêt des essais de connexion à la présence ; `tests/ipv6.py`, `tests/oublier.py`, `tests/essais_presence.py` ; manuel § 36.2 à 36.4 |
| 29/10/2026 |  | après v52 | Serveur de présence : commande de console `pseudos [filtre]` (liste des pseudos réservés) ; `tests/oublier.py` |
| 29/10/2026 |  | 1.0.0 | Numérotation `1.0.0` (v52 = 1.0.0, schéma `X.Y.Z`, manuel § 36.5) ; `PROCEDURES` revues (VM Debian 13 : service et console `tmux`, textes de `lance_presence.sh` et de l'unité) ; vue d'ensemble, manuel, `CLAUDE.md` ; `docs/samples/README.fr.md` et `README.md` ; `tests/samples.py` |
| 29/10/2026 |  | après 1.0.0 | `web3d-presence.service` : `NOM_USER` devient `UTILISATEUR` (comme `PROCEDURES` § 11) |
| 29/10/2026 |  | après 1.0.0 | Note pour les créateurs accueillis sur un serveur de présence : `docs/fr/CREATEURS.md` et `docs/en/CREATORS.md` (manuel § 34.5) |
| 30/10/2026 |  | après 1.0.0 | `PROCEDURES` § 11 : écran noir de la console de la VM, deux constats et marche à suivre |
| 30/10/2026 |  | après 1.0.0 | `presence_server.py` : les lignes « requête http » donnent l'adresse de l'en-tête `--proxy-header` ; test `tests/http_proxy.py` |
| 30/10/2026 |  | après 1.0.0 | Console de modération : séquences du terminal retirées, commande `version`, fichier `REVISION` ; test `tests/console.py` |
| 30/10/2026 |  | après 1.0.0 | Zone `image` : tableau plaqué sur un mur, posé par clic dans l'éditeur ; images cherchées dans le dossier de la région ; étiquette de l'éditeur jamais coupée ; `tests/image_zone.py` |
| 30/10/2026 |  | après 1.0.0 | Marque (empreinte) de chaque fichier fabriqué, listée par `build.py` et affichée par les outils ; fin du fichier `REVISION` ; `tests/marque.py` |
| 30/10/2026 |  | après 1.0.0 | Message clair quand WebGL est indisponible (page de région et viewer) ; `tests/webgl_absent.py` |
| 30/10/2026 |  | après 1.0.0 | Éditeur : bouton « Choisir le dossier de la région (aperçu des images) » (lecture seule, poignée partagée avec l'enregistrement des zones) ; `tests/image_dossier.py` |
| 30/10/2026 |  | après 1.0.0 | Pointeur : nom de l'objet racine (étiquette `--names`, panneau « Visé ») ; guide du trou décoché par défaut ; `tests/pointeur_objet.py` |
| 30/10/2026 |  | après 1.0.0 | Option `--solid-materials` (clé `solidMaterials`, champ « Matériaux rendus pleins ») : fin du « voir à travers » les murs en `BLEND` ; `tests/solid_materiaux.py` |
| 30/10/2026 |  | après 1.0.0 | Zone `image` : nom souple (`1` donne `1.jpg` ou `1-Titre.png`), légende sous l'image, noms complétés après le choix du dossier ; `tests/image_legende.py` |
| 31/10/2026 |  | après 1.0.0 | Générateur : noms d'image sans extension complétés d'après le dossier de la page ; mode « numéro seul » (`imageExts`, fichier `12.txt`) ; `tests/image_noms_gen.py`, `tests/image_numero.py` |
| 31/10/2026 |  | après 1.0.0 | Lot 1.0.1 : `VERSION` prend un numéro de correctif à chaque patch ; sous-dossier `medias` (`mediaDir`) ; « Copier le diagnostic » liste les zones image ; `tests/image_medias.py`, `tests/image_diag.py` |
| 31/10/2026 |  | après 1.0.0 | Lot 1.0.2 : images, légendes et `.glb` entier de la page modulaire toujours revalidés (plus de cache périmé) ; `tests/image_cache.py` |
| 31/10/2026 |  | après 1.0.0 | Lot 1.0.3 : même chose quand le fichier remplacé est plus vieux (requête `HEAD`, empreinte `ETag` ou `Last-Modified`) ; `tests/image_cache_vieux.py` |
| 31/10/2026 |  | après 1.0.0 | Lot 1.0.4 : un numéro de version par fichier fabriqué (`VERSIONS.json` écrit par `build.py`) |
| 31/10/2026 |  | 1.1.0 | Publication 1.1.0 : `VERSION` 1.1.0 ; manuel (§ 37 et §§ 3, 27.3, 27.4, 34.4, 36.5), `PROCEDURES` (§§ 4, 5, 9, 11), historiques, README, exemples, vue d'ensemble, `CLAUDE.md`, `CHANGELOG.md`, FR et EN |
| 31/10/2026 |  | après 1.1.0 | Lot 1.1.1 : clé `link` d'une zone `image` (le clic ou E ouvre la page) ; fin de l'invite « clic ou E » sur une zone image sans lien ; `tests/lien_image.py` |
| 31/10/2026 |  | après 1.1.0 | Lot 1.1.2 : documents du lien d'une zone image (manuel, exemple de zones, README des exemples) |
| 31/10/2026 |  | après 1.1.0 | Lot 1.1.3 : case « Numéros des zones image (repérage) » des Réglages ; le clic de pose d'une zone marche aussi en promenade ; `tests/zones_numeros.py`, `tests/pose_promenade.py` |
| 31/10/2026 |  | après 1.1.0 | Lot 1.1.4 : numéros des zones image à plat, dans le plan de l'image |
| 31/10/2026 |  | après 1.1.0 | Lot 1.1.5 : historiques, `PROCEDURES` et vue d'ensemble ; tests `image_zone` et `image_dossier` : noms de fichiers sans tiret (la légende était lue à la place de l'image) |
| 01/11/2026 |  | après 1.1.0 | Lot 1.1.6 : `dist/` suivi par git (`.gitignore`), test `tests/dist_a_jour.py`, `README` et `PROCEDURES` § 6 : où trouver `presence_server.py` |
| 01/11/2026 |  | après 1.1.0 | Lot 1.1.7 : `build.py` écrit du LF partout (plus d'avertissement CRLF de git) |
| 01/11/2026 |  | après 1.1.0 | Lot 1.1.8 : paquets prêts à l'emploi : sources dans `paquets/`, `fabriquer_paquets.py`, `tests/paquets.py`, section du `README`, `PROCEDURES` § 12, vue d'ensemble |
| 01/11/2026 |  | 1.2.0 | Publication 1.2.0 : `VERSION` 1.2.0 ; `CHANGELOG.md` (lots 1.1.1 à 1.1.8 réunis), historiques ; zips `galerie-photos.zip` et `region-simple.zip` joints à la release GitHub |
| 01/11/2026 |  | après 1.2.0 | Lot 1.2.1 : chat : les flèches restent dans le texte pendant la saisie ; paquets : `README.txt` et aide ; `README` : paquets sous la démo ; `tests/chat_fleches.py` |
| 01/11/2026 |  | après 1.2.0 | Lot 1.2.2 : paquets : `readme.html` (sections réordonnées, carte des mondes, panneau d'aide à revoir) ; pavé de déplacement (touche K) dans l'aide ; `tests/chat_fleches.py` plus explicite |
| 01/11/2026 |  | après 1.2.0 | Lot 1.2.3 : `tests/chat_fleches.py` attend l'état réel de la présence et affiche l'état complet en cas d'échec |
| 02/11/2026 |  | après 1.2.0 | Lot 1.2.4 : paquets : lanceurs et renommage pour Linux et macOS (`.sh`, `.command`) ; `fabriquer_paquets.py` marque les lanceurs exécutables ; `tests/paquets.py` les essaie en direct |
| 02/11/2026 |  | 1.3.0 | Publication 1.3.0 : `VERSION` 1.3.0 ; `CHANGELOG.md` ; réunit les lots 1.2.1 à 1.2.4 (lanceurs Linux et macOS pour les paquets) ; aucun fichier fabriqué ne change |
| 02/11/2026 |  | après 1.3.0 | Lot 1.3.1 : carte des mondes : option `--map-names` (pseudos des promeneurs) ; un nombre n'est plus compté deux fois ; `tests/carte_pseudos.py` |
| 02/11/2026 |  | après 1.3.0 | Lot 1.3.2 : lanceurs : garde-fou contre le dossier source du dépôt (« Download ZIP ») ; `paquets/README.txt` ; test dans `tests/paquets.py` |
| 02/11/2026 |  | après 1.3.0 | Lot 1.3.3 : carte des mondes : pseudos protégés par une clé (`--map-names-key`, `#pseudos=`) ; visiteurs en vue globale ; `tests/carte_pseudos.py` réécrit |
| 02/11/2026 |  | après 1.3.0 | Lot 1.3.4 : carte autonome : plusieurs `#` dans l'adresse (`#name=...#pseudos=...`) ; test 5b dans `tests/carte_pseudos.py` |
| 02/11/2026 |  | après 1.3.0 | Lot 1.3.5 : chat : bip à chaque message quand la page n'a pas le focus (réglage `soundMsg`) ; `tests/chat_bip.py` |
| 02/11/2026 |  | 1.4.0 | Publication 1.4.0 : `VERSION` 1.4.0 ; `CHANGELOG.md` ; réunit les lots depuis la 1.3.0 (pseudos de la carte protégés par une clé, bip du chat, garde-fou des lanceurs) |
| 02/11/2026 |  | après 1.4.0 | Lot 1.4.1 : `CLAUDE.md` retiré (périmé depuis la v37) ; `tests/samples.py` et le manuel ne le citent plus |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.2 : le nom de la tuile sous l'avatar dans le panneau d'état (`tilesState().here`) ; `tests/tuile_ici.py` |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.3 : ligne des tuiles : un élément par ligne (page et viewer) |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.4 : poids affiché = poids reçu (`got`) ; viewer : la ligne des tuiles dès le branchement |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.5 : panneau « À propos de la région » (`NOM.about.<langue>.txt`, touche `?`) ; `tests/apropos.py` |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.6 : `glb2tiles.py --compress` (`gltfpack`) ; `tests/compress.py` |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.7 : clé `title` et `--title` actif en mode coquille ; `--scan-sites --prune-missing` ; `tests/titre.py` |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.8 : documents : manuel § 38, `PROCEDURES_SIMPLES.md`, note aux créateurs |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.9 : à propos : liens cliquables, bouton « Aide des visiteurs », touche `?` dans le bouton de l'aide ; documents : `GUIDE.md`, `DEVELOPPEMENT.md`, procédures de l'hôte |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.10 : chaque outil Python n'embarque que ses propres textes (`build.py`) ; « Chargement… » dans un cadre bien visible ; `tests/textes_outils.py` |
| 03/11/2026 |  | après 1.4.0 | Lot 1.4.11 : manuel refait par thèmes en 13 chapitres (session cloud) ; lien « Aide des visiteurs » dans la fenêtre Aide ; `tests/samples.py` et commentaires du code suivent le nouveau plan |
| 04/11/2026 |  | après 1.4.0 | Lot 1.4.12 : le panneau « À propos » ne grise plus la page |
| 04/11/2026 |  | après 1.4.0 | Lot 1.4.13 : chaque paquet a sa carte (`carte.html`, `regions.json`, `vignette.jpg` 320 x 320) ; le script de renommage tient la fiche à jour |
| 04/11/2026 |  | 1.5.0 | Publication 1.5.0 : `VERSION` 1.5.0 ; `CHANGELOG.md` ; réunit les lots depuis la 1.4.0 (tuiles compressées, « À propos de la région », cartes des paquets, nouvelle documentation) |
| 04/11/2026 |  | 1.5.1 | Publication 1.5.1 : `VERSION` 1.5.1 ; `CHANGELOG.md` ; la version affichée par les paquets est celle de la release (`fabriquer_paquets.py`) |
| 04/11/2026 |  | après 1.5.1 | Lot 1.5.2 : chat : une sélection de texte dans le journal n'est plus effacée |
| 05/11/2026 |  | après 1.5.1 | Lot 1.5.3 : les zones url et image acceptent les liens `hop://` |
| 05/11/2026 |  | après 1.5.1 | Lot 1.5.4 : panneaux, tableaux et légendes lisibles des deux côtés ; sous-titre « Monde virtuel » |
| 05/11/2026 |  | 1.6.0 | Publication 1.6.0 : `VERSION` 1.6.0 ; `CHANGELOG.md` ; le `yaw` dans « Position avatar », panneau d'exemple « Lien vers OpenSim » dans les deux paquets, documents à jour (manuel, procédures § 13) |
| 05/11/2026 |  | après 1.6.0 | Lot 1.6.1 : noms neutres dans les exemples et les tests du dépôt public |
| 06/11/2026 |  | après 1.6.0 | Lot 1.6.2 : procédure pour extraire des objets d'un IAR (documents) |
| 06/11/2026 |  | après 1.6.0 | Lot 1.6.3 : `extraire_batiments.py` entre dans le dépôt (messages français et anglais, `--lang`, `--tools`, cache dans le dossier courant, options en anglais) |
| 06/11/2026 |  | après 1.6.0 | Lot 1.6.4 : `iar2oar.py` entre dans le dépôt (messages français et anglais, `--lang`, options en anglais) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.5 : documents des deux scripts (procédures § 6, manuel § 3.7 et § 3.8, README, anciens noms § 11.11) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.6 : retour d'un testeur sous macOS (lanceur, Firefox 159.0.1) : les textes « non essayé » des paquets et des documents sont corrigés |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.7 : `INDEX.md` (quel document lire pour quoi) ; le chapitre 11 du manuel devient `REFERENCE_JSON.md` (numérotation 11.x conservée) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.8 : `README.txt` des paquets : la carte `carte.html` est publiée avec le site, il suffit d'adapter la vignette |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.10 : mention « Réalisé avec Web_3d » (lien vers le dépôt) au pied de `carte.html` et dans `aide.html` des paquets ; procédure de mise à jour d'un paquet déjà publié (procédures § 10) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.12 : avertissement « ne pas dézipper par-dessus un paquet déjà en place » (README, `README.txt` des paquets, procédures, notes de release) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.13 : icône « Réalisé avec Web_3d » (carrée, bas à droite, bulle et lien vers le dépôt) sur la page et la carte |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.14 : le logo devient l'icône par défaut des pages et le `favicon.ico` d'exemple |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.15 : les GIF animés s'animent sur les zones image (décodeur GIF dans la page) |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.16 : « Copier le diagnostic » donne une ligne « Animations GIF » |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.17 : la fenêtre État affiche la version de la page (`index.html`) et celle de la configuration |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.18 : documents : icône « Réalisé avec Web_3d » (§ 7.62), GIF dans le GUIDE et les paquets, `favicon.ico` dans la mise à jour d'un paquet, annexe du manuel complétée jusqu'à la 1.6.17, renvoi mort de `CREATEURS.md` |
| 07/11/2026 |  | après 1.6.0 | Lot 1.6.19 : l'ancienne option `--map-names` a une description (fr et en) ; `REFERENCE_OPTIONS.md` régénéré |
| 07/11/2026 |  | 1.7.0 | Publication 1.7.0 : `VERSION` 1.7.0 ; `CHANGELOG.md` ; réunit les lots 1.6.1 à 1.6.19 (scripts d'extraction dans le dépôt, icône et logo, GIF animés, documentation réorganisée, version de la page dans l'état) |
| 07/11/2026 |  | après 1.7.0 | Lot 1.7.1 : notes de la release 1.7.0 du `CHANGELOG.md` alignées sur la description publiée |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.2 : `tests/marque.py` : `--version` demandé en français ; cinq fichiers à marque (`extraire_batiments.py` et `iar2oar.py` ajoutés) |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.3 : `tests/image_zone.py` : le message `file://` que Chromium écrit lui-même est ignoré |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.4 : nouveau `tests/readme_liens.py` : images et liens relatifs des README et des documents |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.5 : README fr et en : présentation en tête, glossaire, étiquettes de version retirées |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.6 : README fr et en : fonctions, deux sortes de page, contenu des paquets, mise à jour |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.7 : `diag_carte.py` entre dans `tools` et `dist` (messages fr et en, `--lang`, `--version`, test, README) |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.8 : README fr et en : schéma de la chaîne d'outils et arbre d'un site |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.9 : README fr et en : schéma « Comment ça marche » en SVG |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.10 : README fr et en : arbre du site en explorateur de fichiers, schéma corrigé |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.11 : `REPRISE.md` : état au 08/11/2026 |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.12 : documents à jour : `diag_carte.py` (manuel § 9.22, procédures), schémas du README (`DEVELOPPEMENT.md` § 6), essais réels des scripts d'extraction, GIF vérifiés sous Windows et Firefox, vue d'ensemble au 08/11/2026 |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.13 : tests `v37` et `v32` : attendre la condition, pas une durée |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.14 : lanceur graphique `web3d_gui.py` pour `glb2html.py` |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.15 : nom du testeur macOS dans les documents, avec son accord |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.16 : `tools_lang` : contrôle « langue du système inconnue » ignoré sous Windows |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.17 : `web3d_gui.py` : tous les outils, option répétable, défaut décrit dans l'aide, `--tool` |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.18 : `web3d_gui.py` : raccourcis Windows (`--shortcuts`) |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.19 : raccourcis avec l'icône du projet ; `textes_outils` ne bloque plus dans une console |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.20 : lien vers le serveur Discord dans les README |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.21 : documents : lanceur graphique (manuel § 3.9, procédures § 11, README, vue d'ensemble), image des raccourcis, nouveau lien Discord |
| 08/11/2026 |  | après 1.7.0 | Lot 1.7.22 : `web3d_gui.py` : boutons Fichier et Dossier sur les champs de sortie et `--convoar` |
| 08/11/2026 |  | 1.8.0 | Publication 1.8.0 : `VERSION` 1.8.0 ; `CHANGELOG.md` ; réunit les lots 1.7.1 à 1.7.22 (lanceur graphique `web3d_gui.py` et raccourcis Windows, `diag_carte.py`, README et documents refaits, lien Discord) |
| 08/11/2026 |  | après 1.8.0 | Lot 1.8.1 : `tests/gui.py` : une seule fenêtre Tk (plus de message Tcl sous Windows) |
| 08/11/2026 |  | après 1.8.0 | Lot 1.8.2 : lanceur graphique : libellé « Commande équivalente (à titre d'information) » |
| 08/11/2026 |  | après 1.8.0 | Lot 1.8.3 : `REPRISE.md` allégé (annexe `REPRISE_ARCHIVE.md`) |
| 08/11/2026 |  | après 1.8.0 | Lot 1.8.4 : `REPRISE.md` : la règle 25 est déjà à jour |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.5 : bouton « Promenade (P) » qui clignote en vue globale ; lien Discord dans la fenêtre d'aide (manuel § 7.63, § 7.64) |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.6 : lien `#spawn=` sur une région en tuiles : plus de fond noir au chargement (manuel § 8.6) |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.7 : ménage de la racine : `deploy/`, étude de la méga-région dans `docs/fr/` |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.8 : `REFERENCE_OPTIONS.md` dans `docs/` |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.9 : `build.py` refait `docs/REFERENCE_OPTIONS.md` ; test `build_reference.py` |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.10 : `build.py` et son test lisent la sortie des processus en UTF-8 sous Windows |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.11 : convoar fourni dans `dist/convoar/` ; adresse de convoar corrigée (`dist`, pas `bin`) ; test `convoar_dist.py` |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.12 : trois tests lisent la sortie des processus en UTF-8 sous Windows |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.13 : `correctifs_v52` ne reste plus bloqué sous Windows ; `console.py` montre sa sortie en cas d'échec |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.14 : `console.py` lit la sortie du serveur pendant le test (tube de 4 Ko sous Windows) |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.15 : `compress.py` montre l'erreur de gltfpack en cas d'échec |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.16 : documents : § 7.63 et § 7.64 du manuel, `dist/convoar/`, `deploy/`, tests sous Windows (`DEVELOPPEMENT.md`), historique |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.17 : lanceur graphique : liste d'exemples d'usages de base pour chaque outil (`EXEMPLES`, `lire_exemple`), test `gui.py` |
| 10/11/2026 |  | après 1.8.0 | Lot 1.8.18 : documents : manuel § 3.9, procédures simples § 11, historique |
| 10/11/2026 |  | 1.9.0 | Publication 1.9.0 : `VERSION` 1.9.0 ; `CHANGELOG.md` ; réunit les lots 1.8.1 à 1.8.18 (bouton Promenade qui clignote, lien Discord dans l'Aide, plus d'écran noir sur une région en tuiles, convoar fourni, liste d'exemples du lanceur) |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.1 : `CHANGELOG.fr.md` créé (le journal en français) ; `CHANGELOG.md` devient la version anglaise ; renvois des documents français mis à jour |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.2 : `CHANGELOG.md` traduit en anglais (en-tête, rubrique 1.9.0) ; « décidée par Klaatou » retiré de l'entrée de publication 1.9.0 |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.3 : `CHANGELOG.md` : rubrique 1.8.0 traduite en anglais ; « décidée par Klaatou » retiré de l'entrée de publication 1.8.0 |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.4 : documents : limite PBR de convoar (manuel § 3, README) |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.5 : `CHANGELOG.md` : rubrique 1.7.0 traduite en anglais ; « décidée par Klaatou » retiré de l'entrée de publication 1.7.0 |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.6 : `CHANGELOG.md` : rubrique 1.6.0 traduite en anglais ; « décidée par Klaatou » retiré de l'entrée de publication 1.6.0 |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.7 : `CHANGELOG.md` : rubriques 1.5.1 et 1.5.0 traduites en anglais ; « décidée par Klaatou » retiré des deux entrées de publication |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.8 : `CHANGELOG.md` : rubriques 1.4.0 et 1.3.0 traduites en anglais ; « décidée par Klaatou » retiré des deux entrées de publication |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.9 : `CHANGELOG.md` : rubriques 1.2.0 et 1.1.0 traduites en anglais ; « décidée par Klaatou » retiré des deux entrées de publication |
| 10/11/2026 |  | après 1.9.0 | Lot 1.9.10 : `CHANGELOG.md` : rubrique 1.0.0 traduite en anglais ; fin de la traduction (les entrées d'avant la 1.0.0 restent en français) |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.11 : `oar2glb.py` lance `convoar.exe` avec Mono sous Linux (`commande_convoar`), `tests/mono_linux.py` |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.12 : `oar2glb.py` applique les matériaux PBR d'OpenSim 0.9.3 au GLB (`pbr_appliquer`, `--no-pbr`, `--pbr-size`), `tests/pbr_oar.py` |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.13 : PBR : une sphère entière a une seule face (`pbr_nb_faces`) |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.14 : PBR : matériau par défaut d'OpenSim (`PBR_DEFAUT`), UUID nul ignoré |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.15 : viewer : curseur « Hauteur de la mer » dans Réglages (`cfg.seaM`, `seaShift`), `tests/mer_hauteur.py` |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.16 : documents : manuel § 3.10, § 3.11 et § 9.19, guide, README, procédures simples, index, historique |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.17 : le lanceur graphique ouvre `oar2glb` sans console (`Tee`, `lire_parser`), exemple PBR |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.18 : image PBR du README (`docs/images/pbr.jpg`) et crédit de la grille du bac à sable ; deux scripts autonomes hors du dépôt |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.19 : crédit « Merci à son propriétaire, Vlad » (README, manuel), `tests/tout.py` (toute la suite en une commande) |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.20 : `tests/tout.py` lance chaque test dans le même environnement qu'un lancement direct |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.21 : Windows : `oar2glb.py` accepte un convoar `.py` et ne trace plus d'erreur à sa pause ; tests `marque`, `v48`, `mono_linux` |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.22 : tests : `oar2glb` réencode dans un interpréteur fils (Windows) ; `tout.py` montre la dernière trace d'erreur |
| 11/11/2026 |  | après 1.9.0 | Lot 1.9.23 : tests : `tout.py` rétablit l'environnement UTF-8 (correction du lot 1.9.20) ; les serveurs de présence des tests ne se bloquent plus sur un tube plein (`tests/vider_tube.py`) |
| 12/11/2026 |  | 1.10.0 | Publication 1.10.0 : `VERSION` 1.10.0 ; `CHANGELOG.md` ; réunit les lots 1.9.1 à 1.9.23 (matériaux PBR d'OpenSim 0.9.3, conversion sous Linux avec Mono, curseur « Hauteur de la mer », lanceur graphique corrigé, `tests/tout.py`) |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.1 : documents : Firefox essayé par Klaatou avec les régions et les cartes (vue d'ensemble, manuel) |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.2 : outils : `errors="replace"` sur les flux de sortie de `glb2html`, `oar2glb`, `diag_carte` et du serveur de présence (sortie redirigée en cp1252) ; `tests/sortie_cp1252.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.3 : lanceur : icône de la fenêtre, `glb-stats` dans la liste ; `glb2tiles` et `oar2glb` : plus de pause après `--help` ; `tests/aide_sans_pause.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.4 : Python 3.14 : `glb2html` s'ouvre de nouveau (`metavar` retiré de `--sea` et `--anim`) ; le lanceur affiche la fonction de l'outil ; `tests/python_recent.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.5 : carte : champ « Clé des pseudos » mémorisé et ligne d'état de la clé (une clé refusée n'est plus renvoyée) ; `tests/carte_pseudos.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.6 : carte : la clé des pseudos devient discrète (bloc replié en bas de page) ; `tests/carte_pseudos.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.7 : viewer : reflets métalliques (environnement des seuls métaux, 60 % avec carte graphique, 0 % en rendu logiciel) et curseur « Reflets métalliques » ; `tests/reflets_metal.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.8 : diagnostic : ligne « Reflets métalliques » (réglage, matériaux métalliques chargés, avec reflets) ; `tests/reflets_metal.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.9 : diagnostic affiché dans une fenêtre en plus d'être copié (page et viewer) ; correction d'une conclusion du lot 1.10.8 ; `tests/v39.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.10 : fenêtre du diagnostic de la taille du texte et redimensionnable ; la page propose les reflets quand elle voit des métaux PBR (défaut des reflets : 0 %) ; `tests/reflets_metal.py`, `tests/v39.py` |
| 12/11/2026 |  | après 1.10.0 | Lot 1.10.11 : « Valeurs d'origine » remet aussi la proposition des reflets ; `tests/reflets_metal.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.12 : documents : manuel § 3.9, § 7.46, § 7.53, § 7.65 (nouveau), § 9.16 et § 13, procédures et index pour les lots 1.10.3 à 1.10.11 |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.13 : journal des visites : pseudos des visiteurs restés en vue globale (`--visits-names`) ; `glb2html.py --no-credit` (`credit: false`, carte comprise) ; `tests/v48.py`, `tests/credit.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.14 : reflets : la mer n'est plus comptée comme matériau métallique (`metalInfo`) ; `tests/reflets_metal.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.15 : documents des lots 1.10.13 et 1.10.14 : manuel § 3.9, § 7.62, § 7.65, § 10.3 et § 13, `REFERENCE_JSON.md`, `CREATEURS.md`, procédures, index ; image des huit raccourcis |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.16 : zones lien web déclenchées en marchant dedans (`trigger` `enter` / `both`), clé `cone` par zone, listes de l'éditeur ; `REFERENCE_JSON.md` ; `tests/zones_url_cone.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.17 : documents du lot 1.10.16 : manuel § 5.7.1, § 5.8, § 7.17, touches E et T, procédures § 13, vue d'ensemble, README ; démo Sandbox_BMoG (PBR, zone de saut vers BloodMoon) |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.18 : tests v35 et v36 : attendre l'état au lieu d'une pause de 300 ms |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.19 : menus « Déclenchement » et « Repère (cône) » de l'éditeur de zones testés ; `tests/editeur_cone.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.20 : `oar2glb.py --tex-size` (réduire les textures ordinaires) ; `tests/tex_size.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.21 : `--tex-size` et `--tex-quality` indépendants, aide réécrite ; `tests/tex_size.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.22 : tableau des tailles de textures (`oar2glb.py`, `glb-stats.py`) ; `tests/tex_tableau.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.23 : `oar2glb.py --tex-only` (alléger les textures d'un GLB déjà fait) ; `tests/tex_seul.py` |
| 13/11/2026 |  | après 1.10.0 | Lot 1.10.24 : nouvel outil `oars2site.py` (un dossier d'OAR devient un site web), CONVERTIR_OARS.md ; `tests/oars2site.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.25 : `oars2site.py` copie `carte.html` et ne laisse pas de dossier à moitié fait ; `tests/oars2site.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.26 : mer automatique : niveau d'eau de l'OAR dans le GLB, clé `seaM`, `--sea-m`, `--water-from` ; `tests/mer_auto.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.27 : documents des lots 1.10.18 à 1.10.26 : manuel § 3.1, § 3.2, § 3.12 et § 3.13 (nouveaux), § 9.19, § 13, `REFERENCE_JSON.md`, procédures § 12 et § 13, index, vue d'ensemble |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.28 : serveur de présence : registre des pseudos borné (`--max-names`), un changement de pseudo toutes les 2 s au plus, dernière adresse de l'en-tête du relais (`--proxy-header`) ; `tests/presence_noms.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.29 : documents du lot 1.10.28 : manuel § 10.19, § 10.24 et § 13, `PROCEDURES.md` (Funnel), historiques |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.30 : lanceur : boutons Fichier et Dossier pour les paramètres `OAR` et `GLB` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.31 : lanceur : pas de bouton Dossier pour un seul fichier ; tests de `websockets` 16 |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.32 : zones radio (`cast`) : flux Icecast / SHOUTcast joué en promenade à portée, volume par distance, case « Radio des zones » ; `tests/zone_cast.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.33 : zone radio : la cause d'un flux illisible dans la ligne « Radio », réessai au retour dans la zone |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.34 : titre du morceau lu dans le flux par le serveur de présence (`--radios`, `--radios-every`) ; `tests/radio_titre.py` |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.35 : serveur : `KeyError` à deux déconnexions simultanées ; journal des titres de radio ; cône par défaut sur une zone radio |
| 14/11/2026 |  | après 1.10.0 | Lot 1.10.36 : documents des lots 1.10.30 à 1.10.35 : manuel § 5.19, § 7.66, § 10.25 et § 13 (nouveaux), `REFERENCE_JSON.md`, procédures § 11, procédures simples § 14, exemples, index, vue d'ensemble, README ; textes « flux refusé ou illisible » et « titre vide dans le flux » |
| 15/11/2026 |  | après 1.10.0 | Lot 1.10.37 : serveur : promeneur muet (aucune position depuis `--idle-walk` minutes) ni compté ni montré, de retour à sa première position ; `tests/promeneur_muet.py` |
| 15/11/2026 |  | après 1.10.0 | Lot 1.10.38 : documents du lot 1.10.37 : manuel § 10.26 (nouveau) et § 13, procédures § 11 (`--idle-walk 0` sur la VM), historiques |
| 15/11/2026 |  | 1.11.0 | Publication 1.11.0 : `VERSION` 1.11.0 ; `CHANGELOG.fr.md` et `CHANGELOG.md` ; réunit les lots 1.10.1 à 1.10.38 (zones radio avec titres, reflets métalliques, textures allégées, mer automatique, `oars2site.py`, lanceur, carte, serveur de présence : pseudos bornés, promeneur muet) |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.1 : bloc de chat repliable (touche B), aide : touches et titres en gras, titre de la radio demandé seulement si on l'écoute ; `tests/chat_replie.py` |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.2 : nouvelle icône du projet (globe « Web 3D ») : `src/favicon.ico` et `src/credit.png` |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.3 : documents des lots 1.11.1 et 1.11.2 : manuel § 5.19, § 7.1, § 7.2, § 7.25, § 7.39, § 10.25 et § 13, README, historiques |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.4 : zones audio locales (type `audio`) : fichiers son d'un dossier joués en boucle à portée, ordre alphabétique, `playlist.json` (`glb2html.py --audio-list`, bouton du viewer), cases « Radio des zones » / « Musique des zones » exclusives ; `tests/zone_audio.py` |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.5 : documents de la 1.11.4 : manuel § 5.20, § 7.66, annexe ; `REFERENCE_JSON.md` (`folder`, `tracks`) ; tutoriels `PROCEDURES_SIMPLES.md` § 14 (radio) et § 15 (playlist) ; index, vue d'ensemble, README |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.6 : tutoriels corrigés (liste de lecture faite une seule fois) et nouveau `PROCEDURES_SIMPLES.md` § 16 : mettre à jour les zones d'une région déjà en ligne (importer, exporter, remplacer `NOM.zones.json`, publier) |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.7 : message des reflets : « matériaux brillants ou métalliques » (au lieu de « métalliques (PBR) ») |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.8 : icône des onglets sans l'anneau jaune (`favicon.ico` seul) |
| 15/11/2026 |  | après 1.11.0 | Lot 1.11.9 : documents : zones audio (formats selon le navigateur, son distant en `https`, `tracks` saisi à la main) |
| 16/11/2026 |  | après 1.11.0 | Lots 1.11.13 à 1.11.16 : radio à plusieurs flux (`urls`, `labels`), case de la ligne dans la fenêtre État, boutons ⏮ ⏭ et compteur des pistes |
| 17/11/2026 |  | après 1.11.0 | Lots 1.11.17 à 1.11.19 : distance à la source, ligne conservée hors de portée avec la distance qui clignote, bulles d'info des lignes Radio et Musique |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.20 : corrections de la relecture (`--zones` perdait `urls` et `labels`, erreur par flux, liste des flux, éditeur, case de Réglages) ; `tests/radio_flux.py` |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.21 : documents des lots 1.11.13 à 1.11.20 |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.22 : numéros de version des lots 1.11.13 à 1.11.16 corrigés (commentaires du code et changelogs) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.23 : `REPRISE.md` allégé de 601 à 150 lignes ; l'ancien est dans `REPRISE_ARCHIVE.md` |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.24 : pavé de flèches déplaçable ; fenêtre Son (radio et musique des zones) dans la disposition des fenêtres, ouverte par la flèche ▲ ou le clic sur le cône ; `tests/fenetre_son.py` |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.25 : le titre de la fenêtre Son indique le type de la zone active (Radio, PL Audio) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.26 : flux de la radio dans un seul tableau `streams` (paires nom, adresse), anciennes clés `urls`, `labels`, `target` converties ; bulle de la ligne Radio |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.27 : documents des lots 1.11.24 à 1.11.26 : manuel § 5.19, § 7.66, pavé, § 7.44, § 10.25, annexe, procédures simples |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.28 : volume de la radio et de la musique dans la fenêtre Son (curseur sous une icône haut-parleur) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.29 : volume radio / musique indépendant du volume des Sons (50 par défaut), icône en dessin noir, bulle réécrite ; manuel § 5.19, § 5.20, § 7.66 |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.30 : initiales retirées de l'entrée du lot 1.11.27 (règle 25) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.31 : mécanique de livraison déplacée de `REGLES.md` vers `REPRISE.md` § 8 ; `cd` sur la première commande d'une série seulement |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.32 : `verif_trad` : code en ligne de `streams` identique en français et en anglais (manuel, `REFERENCE_JSON`) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.33 : vue d'ensemble à jour (fenêtre Son, `streams`, volume) ; `MODE_EMPLOI` = le manuel (correction du changelog 1.11.27) |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.34 : fenêtre Son : le curseur de volume prend la couleur des autres curseurs |
| 17/11/2026 |  | après 1.11.0 | Lot 1.11.35 : `CREATEURS.md` : flux radio et liste `--radios`, état du serveur de démonstration |
| 17/11/2026 |  | 1.12.0 | Publication 1.12.0 : `VERSION` 1.12.0 ; `CHANGELOG.fr.md` et `CHANGELOG.md` ; réunit les lots 1.11.1 à 1.11.35 (zones audio, radio à plusieurs flux, fenêtre Son, volume radio / musique, pavé déplaçable, chat repliable) ; titre du manuel, vue d'ensemble |
| 17/11/2026 |  | après 1.12.0 | Lot 1.12.1 : `REPRISE.md` à jour (publication 1.12.0) |
| 17/11/2026 |  | après 1.12.0 | Lot 1.12.2 : annexe du manuel (§ 13) complétée, terrain en double au § 3.3, CHANGELOG et historiques corrigés (lot 1.11.30 rétabli), `REPRISE.md` à jour |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.3 : zones lien en **fenêtre flottante** (clé `frame` : page ou vidéo YouTube dans une fenêtre déplaçable de la page ; `tests/zone_frame.py`) |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.4 : fenêtre flottante : listes YouTube (`&list=`, `playlist?list=`) ; masquage du cadre pendant le glissement (retiré en 1.12.5) |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.5 : fenêtre flottante : retrait du masquage pendant le glissement ; limite connue : Edge sans accélération matérielle peut laisser un rectangle fantôme |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.6 : fenêtre flottante : ouverte à gauche et centrée en hauteur ; le bouton ↗ ferme la fenêtre |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.7 : **zones `video`**, étape 1 : écran sur un mur (`target`, `w`, `h`, `radius`), lecture muette en boucle à portée, 8 écrans au plus ; `tests/zone_video.py` |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.8 : écrans vidéo : la portée est mesurée depuis le visiteur, pas la caméra |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.9 : écrans vidéo : le son (`sound: true`), un seul écran parle, le plus proche ; volume par distance |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.10 : écrans vidéo : un clic sur l'écran = pause / lecture |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.11 : radio et musique des zones aussi en vue d'ensemble (portée depuis la caméra) |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.12 : écrans vidéo : listes de vidéos (`folder`, `tracks`, `playlist.json`), précédente / suivante, `glb2html.py --video-list`, champ et bouton du viewer ; `tests/zone_video_liste.py` |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.13 : écrans vidéo : barre de pistes escamotable à icônes sous l'écran ; son réglé avant le démarrage |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.14 : écrans vidéo : le son ne retombe plus en muet au changement de piste (seul un vrai `NotAllowedError` coupe le son) |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.15 : documents des lots 1.12.3 à 1.12.14 : `REFERENCE_JSON` (zone `video`, `sound`, `frame`, `folder`, `tracks`), manuel § 5.7.1 et § 5.21, `PROCEDURES_SIMPLES.md` § 17, vue d'ensemble, annexe, historiques |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.16 : exemples JSON des zones multimédias dans `REFERENCE_JSON.md` ; `region.zones.sample.json` remis à jour (14 zones, `streams`, `audio`, `video`, `frame`) ; `tests/samples.py` |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.17 : listes plus lisibles : zones de l'exemple en liste dans `docs/samples/README`, annexe du manuel (§ 13) en listes par version au lieu d'un tableau |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.18 : manuel § 5.19 à 5.21 : puces denses découpées en sous-listes ; essai de la radio à plusieurs flux sur un téléphone |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.19 : README (FR et EN) : zones radio, musique, vidéo et lien en fenêtre flottante ajoutées à la liste des fonctions et à la section Zones |
| 18/11/2026 |  | après 1.12.0 | Lot 1.12.20 : correctif : la touche B (et Entrée, Échap) n'agissait plus quand la saisie du chat était restée ouverte sans le focus (message envoyé, puis clic sur la scène) |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.21 : une seule source sonore à la fois (radio, musique, son des écrans vidéo, fenêtre flottante), ligne Vidéo et bouton muet dans la fenêtre Son, touche N |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.22 : correctifs du 1.12.21 : un écran à son passe devant la radio et la musique ; la ligne et le choix du flux restent affichés ; bouton muet visible ; seule une fenêtre YouTube coupe le son, y compris la radio |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.23 : correctif : le lecteur YouTube de la fenêtre démarre seul et gère sa playlist comme avant (`enablejsapi` retiré) ; bouton muet distinct du volume |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.24 : correctif : le lecteur YouTube de la fenêtre flottante ne garde plus le clavier (E et la marche répondent) |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.25 : la source la plus proche en mètres parle ; s'approcher d'un écran à son efface la priorité restée à la radio après un geste (case, flux) |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.26 : pochette (`poster`) et lien (`link`) des zones radio et musique, montrés dans la fenêtre Son |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.27 : `oar2glb.py` : noms de convoar à barre oblique inverse finale réparés (le `.gltf` était invalide), OAR abîmé (archive tronquée ou corrompue) signalé par un message clair, sans trace |
| 19/11/2026 |  | après 1.12.0 | Lot 1.12.28 : propositions d'effets (rendu léger, reflets) : icône clignotante à la place de la bulle, choix « Propositions d'effets » dans Réglages |
| 20/11/2026 |  | après 1.12.0 | Lot 1.12.29 : messages privés, serveur : message `dm` (écho `self`, erreurs `dmerr`), clé `k`, option `--no-dm`, promeneurs seulement, texte jamais gardé ni journalisé |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.30 : messages privés, page : une fenêtre flottante par correspondant, Ignorer, Enregistrer, `/mp`, `/ignore`, `/unignore` ; clé `k` dans les données publiques du serveur |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.31 : messages privés : clic sur l'avatar ou son nom avec question de confirmation ; clic sur un pseudo d'une ligne rejouée de l'historique, retrouvé par son pseudo |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.32 : documents : historiques remis dans l'ordre des lots, annexe du manuel (§ 13) et § 10.27 (messages privés côté serveur), README, vue d'ensemble, index, guide, procédures et CONVERTIR_OARS.md à jour pour les lots 1.12.16 à 1.12.31, deux affirmations périmées corrigées (manuel § 5.20 et § 7.25) |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.33 : documents : contrôle complet des documents contre le code (zones, options, renvois, clés de configuration, libellés, touches, valeurs par défaut du serveur) ; corrigés : fichier de disposition (fenêtre Son, clés `glb2html_sound*` et `glb2html_padPos`, `REFERENCE_JSON.md` § 11.9) et liste des clés mémorisées dans le navigateur (manuel § 7.66) |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.34 : une zone `image` avec `link` accepte `frame: true` : le tableau ouvre son lien (par exemple une vidéo YouTube) dans la fenêtre flottante au lieu d'un nouvel onglet, et garde son `trigger` (`"enter"` : en marchant devant) ; cases dans l'éditeur, `lien_image.py` et `zone_frame.py` adaptés |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.35 : format unifié des zones (plus de `type` ni de `target` : ce qu'on voit et ce qui se passe, `arrival`, `posterLink`), écrit partout (viewer, `glb2html.py`), ancien format encore lu, messages pour les clés ignorées et les combinaisons pas encore possibles, `glb2html.py --convert-zones` ; tableau accroché haut atteignable (hauteur comptée depuis ses bords) ; exemples, paquets et documents au nouveau format ; nouveau test `zones_unifiees.py` |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.36 : fin des zones unifiées : un tableau (`image`) se combine avec `portal`, `ha`, `radio` ou `music` (déclenchement à l'approche avec `radius` et `trigger`), l'image du tableau sert de pochette par défaut ; `--convert-zones` documenté pour les créateurs ; `zones_unifiees.py` étendu |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.38 : clé `pos` `[x, y, z]` pour la position d'une zone (comme `target` de `config.json`), format « [x, y, z] » dans « Copier ma position », messages pour `pos` en double ou invalide ; test `zones_unifiees.py` et `v36.py` étendus |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.39 : zone `model` : un fichier `.glb` posé à part (`model`, `scale`, `pitch`, `roll`, `solid`), seul (décor) ou porteur d'une action, chargement à la demande (`--model-lazy`, `modelLazy`, 150 m par défaut, 16 modèles au plus), type « Modèle 3D » du viewer ; `zone_model.py` |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.40 : le modèle d'une radio ou d'une musique est cliquable (il n'ouvrait rien) ; `zone_model.py` étendu |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.41 : cône à `false` par défaut dans le format unifié (`"cone": true` l'allume), l'ancien format garde son comportement ; `zones_unifiees.py` étendu, exemple de zones : `cone: true` sur les portails et la radio |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.42 : actions sur les écrans `video` : `link` (titre cliquable dans la barre sous l'écran), `portal` et `ha` (à l'approche, clé `actionRadius`) ; `radio` et `music` restent refusés ; menu « Action de l'écran » du viewer ; `zones_unifiees.py`, `zone_video_liste.py` étendus, `editeur_video_action.py` nouveau |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.43 : les tests vidéo trouvent ffmpeg (PATH, sinon `tests/ffmpeg.chemin.txt`), aide `ffmpeg_chemin.py` |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.44 : documents des lots 1.12.39 à 1.12.43 : `REFERENCE_JSON.md` § 11.4 (clés `model`, `scale`, `pitch`, `roll`, `solid`, `actionRadius`, `modelLazy`, cône), manuel § 5.21, § 5.23 (nouveau), § 7.17 et annexe, `PROCEDURES.md`, `PROCEDURES_SIMPLES.md` § 17 et § 18, `DEVELOPPEMENT.md`, index ; exemple de zones à 17 zones (`screen-link`, `screen-portal`) et README des exemples ; `samples.py` |
| 21/11/2026 |  | après 1.12.0 | Lot 1.12.45 : `verif_trad` à 0 erreur : commandes `/mp`, `/ignore`, `/unignore` du manuel anglais écrites comme le français, `NOM.zones.json` dans `SIMPLE_PROCEDURES.md` ; documents seulement |
| 21/11/2026 |  | 1.13.0 | Publication 1.13.0 : `VERSION` 1.13.0 ; `CHANGELOG.fr.md` et `CHANGELOG.md` ; réunit les lots 1.12.1 à 1.12.45 (zones lien en fenêtre flottante, écrans vidéo, un seul son à la fois, messages privés, zones unifiées, zone `model`) ; titre du manuel, vue d'ensemble |
| 22/11/2026 |  | après 1.13.0 | Lot 1.13.2 : la bulle d'une radio donne le nom du flux (celui qui joue, sinon le premier) au lieu de l'adresse : `core.js` (`castTipSub`, crochet `castTipIdx`), `template.html` (`RADIO.idxOf`), test `bulle_radio` |
| 22/11/2026 |  | après 1.13.0 | Lot 1.13.3 : le flux choisi sur une radio est retenu par zone (retour dans la zone, rechargement, visite suivante) : `template.html` (`pickIdx`, `pickSave`), clé `glb2html_radio_`, test `radio_memoire` |
| 22/11/2026 |  | après 1.13.0 | Lot 1.13.4 : documents des lots 1.13.2 et 1.13.3 (manuel § 5.19, § 7.13, § 7.66 et annexe § 13, historiques) |
| 22/11/2026 |  | après 1.13.0 | Lot 1.13.5 : nom de zone selon la langue (`labels`) et titre de la vidéo dans la bulle d'un lien YouTube (`linkTitle`, option `--link-titles`) ; lot 1.13.6 : leurs documents (`REFERENCE_JSON.md` § 11.4, manuel, annexe § 13, historiques) |
| 23/11/2026 |  | après 1.13.0 | Lot 1.13.7 : première image des écrans vidéo vus (en pause, aux bonnes proportions) et clic hors de portée pour les lancer, sans son ; lot 1.13.8 : leurs documents (manuel § 5.21, `REFERENCE_JSON.md` § 11.4, annexe § 13, historiques) |
| 24/11/2026 |  | après 1.13.0 | Lot 1.13.9 : README : modèles 3D posés à part, image combinable avec portail, radio, musique ou commande, mini lecteur ; documents seulement |
| 24/11/2026 |  | après 1.13.0 | Lot 1.13.10 : README : la démo compte cinq régions ; manuel § 5.21 : mkv essayé sous Firefox ; documents seulement |
| 24/11/2026 |  | après 1.13.0 | Lot 1.13.11 : éditeur du viewer : champs « nom affiché » par langue (`labels`) et « titre du lien » (`linkTitle`) |
| 24/11/2026 |  | après 1.13.0 | Lot 1.13.13 : `glb2html.py` : ancien `NOM.zones.json` / `NOM.config.json` gardé en `.bak` ; le fichier de zones de la région donné comme source n'est jamais réécrit ; variante de la procédure § 18 réécrite |
| 24/11/2026 |  | après 1.13.0 | Lot 1.13.12 : viewer : le modèle d'une zone `model` se lit dans le dossier de la région choisi (comme les images) ; procédure `glb2html.py` pour poser un modèle |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.14 : serveur de présence : voix, première partie (message `rtc`, mode orateur par la clé du salon, `--no-voice`, `--ice`) |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.15 : page : bouton et fenêtre « Voix », liens WebRTC, son spatial, touche X, mode orateur, « Donner la parole » |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.16 : documents : voix (manuel § 7.67 et § 10.28, procédure 6.11, README ; l'IP est vue des visiteurs reliés) ; documents seulement |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.17 : documents : `visits-key ROOM` identique dans les deux langues ; documents seulement |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.18 : voix : dans chaque paire de visiteurs, le dernier arrivé est maintenant entendu du premier (sa voix n'était pas envoyée) |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.19 : voix : muet du public en mode orateur (serveur : `mute` ; page : case, micro fermé, voix de l'orateur seule) |
| 27/11/2026 |  | après 1.13.0 | Lot 1.13.20 : documents : muet du public, explication du lot 1.13.18 ; documents seulement |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.21 : voix : micros coupés pendant un DJ en direct à portée de la zone radio (serveur : `--live`, `--live-every`, message `live` ; page : micro fermé) ; console : `orateurs`, `orateur`, `muet` |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.22 : documents : micros coupés pendant un DJ en direct et commandes de console orateur et muet (manuel § 7.67, § 10.28 et § 10.29, procédures 5 et 11, README) ; documents seulement |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.23 : aide (H) : groupe « Voix » (bouton Voix, touche X, micro coupé) ; test dans `tests/voix_page.py` |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.24 : modération depuis la page : fenêtre « Modération » (éjecter, bannir, débannir avec la clé du salon), serveur : message `mod`, `--no-mod`, bannissements par salon ; tests `tests/presence_mod.py` et `tests/mod_page.py` ; manuel § 7.68 et § 10.30, procédures 5, créateurs |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.25 : documents : mise en route de la modération par la page (manuel § 10.30), champ `room` de `presence_bans.json` (référence et exemple), README, procédures simples ; documents seulement |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.26 : fenêtre Voix : bouton « Parler » noirci avec « Micro ouvert en continu », bulles explicatives, désignation de l'orateur dite dans la fenêtre |
| 28/11/2026 |  | après 1.13.0 | Lot 1.13.27 : fenêtre Voix : la touche X décoche le micro continu, champ de clé créé une fois et masqué par CSS, fenêtres Voix et Modération sans recouvrement |
| 30/11/2026 |  | après 1.13.0 | Lot 1.13.28 : intégration continue GitHub Actions (`.github/workflows/ci.yml` : job rapide bloquant, job navigateur non bloquant) |
| 30/11/2026 |  | après 1.13.0 | Lot 1.13.29 : viewer : `modelLazy` (`--model-lazy`) oublié depuis la 1.12.39, le script exporté plantait sur `MODEL_LAZY` |
| 30/11/2026 |  | après 1.13.0 | Lot 1.13.30 : tests seulement : trois tests périmés remis d'équerre (`samples`, `v36_lang`, `v37`) |
| 30/11/2026 |  | après 1.13.0 | Lot 1.13.31 : `--scan-sites` : deux configs de même salon signalées et laissées de côté (texte `py.glb2html.scan.dup`) |
| 30/11/2026 |  | après 1.13.0 | Lot 1.13.32 : CI : `v33` lit `waiting` dans le même appel que la marche, délai du job navigateur porté à 600 s |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.33 : `tests/i18n.py` : une langue autre que le français et l'anglais peut être incomplète |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.34 : interface en italien (`src/i18n/it.json`, 1164 clés, traduction non relue) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.35 : documents de l'italien (manuel § 7.49 à 7.51, README, vue d'ensemble) ; documents seulement |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.36 : interface en allemand (`src/i18n/de.json`, 1164 clés, traduction non relue) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.37 : interface en espagnol (`src/i18n/es.json`, 1164 clés, traduction non relue) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.38 : documents : manuel § 7.67 (touche X, bulles), § 9.10 (salons partagés), § 5.23 (curseur du viewer), `DEVELOPPEMENT.md` § 7 (CI), historiques ; documents seulement |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.39 : renvois du manuel : la section « Voix » passe au § 7.67 et « Modération » au § 7.68 (deux sections étaient numérotées 7.60), trois renvois morts corrigés, titre en double de l'étude, nouveau test `tests/renvois.py` ; documents et un test |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.40 : tests seulement : `v41` attend le repli de l'aide jusqu'à 3 s au lieu d'une attente fixe de 350 ms (échec sur le runner du CI, passage #10) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.41 : PNG transparent : la couleur cachée des pixels d'alpha 0 est remplacée par celle des pixels opaques voisins (plus de liseré coloré au bord d'une découpe) ; test `image_png_alpha` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.42 : diaporama d'une zone `image` (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`) calé sur l'horloge UTC : même image pour tous les visiteurs ; `--image-list` ; test `image_diaporama` ; `chat_replie` attend le chat au lieu d'une pause fixe |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.43 : documents seulement : `MANUEL.md` § 5.24 (diaporama) et § 5.11 (PNG transparent), `REFERENCE_JSON.md` (`imageFolder`, `every`, `fade`, `shuffle`), `INDEX.md` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.44 : CI : bloc `concurrency` dans `ci.yml` (un nouveau push annule le passage en cours de la même branche) ; `DEVELOPPEMENT.md` § 7 |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.45 : tests seulement : la bulle de `bulle_radio`, `radio_memoire` et `zone_labels` attend de s'afficher (5 s au plus) au lieu de deux survols à 150 ms (échec de `bulle_radio` sur le runner du CI, passage #18) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.46 : une pochette et un lien par flux d'une radio (3e élément du flux `{ poster, link, frame }`), clé de zone `posterFrame` : le lien de la pochette s'ouvre dans la fenêtre flottante ; test `radio_pochette` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.47 : adresse du lien affichée sur l'infobulle de la pochette ; tests du passage 20 fiabilisés (`bulle()` vérifie la zone, message externe « Permissions policy » ignoré) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.48 : le groupe Voix de l'aide est refait quand la voix devient disponible (échec de `voix_page` au passage nº 21) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.49 : un volume par flux d'une radio (`gain` dans le 3e élément du flux) ; test `radio_gain` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.50 : bouton qui replie la pochette de la fenêtre Son (retenu d'une session à l'autre) ; test `radio_pochette` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.51 : `tools/verif_radios.py` (contrôle du fichier `--radios` contre les zones radio, lignes à ajouter, `--ajouter`) ; bouton de repli à droite de la pochette ; ligne « Niveau de la radio » du diagnostic ; test `verif_radios` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.52 : le bouton de repli de la pochette passe à gauche du choix du flux une fois replié ; test `radio_pochette` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.53 : `verif_radios.py` liste les adresses du fichier `--radios` qu'aucune zone n'utilise (`[EN TROP]`) ; test `verif_radios` |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.54 : codes en ligne identiques en FR et EN dans le manuel et `REFERENCE_JSON` (`verif_trad.py` à 0 erreur) |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.55 : CI : le job navigateur devient bloquant (`continue-on-error` retiré de `ci.yml`) ; `DEVELOPPEMENT.md` § 7 |
| 01/12/2026 |  | après 1.13.0 | Lot 1.13.56 : description d'un flux de radio (`desc`, 3e élément du flux) à droite de la pochette dans la fenêtre Son ; test `radio_desc` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.57 : numéro du flux écouté dans le titre de la fenêtre Son (« Radio (2/4) ») et numéros « 01- » dans les listes des flux ; test `radio_compte` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.58 : la question du message privé garde « Oui » et « Non » sur la même ligne (largeur de `#mpAsk`, boutons groupés) ; test `mp_question` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.59 : bulle de la ligne Radio aussi sur les listes de flux ; adresse du flux écouté (dernière ligne à droite de la pochette) ouverte dans la fenêtre flottante, la radio de la page se tait pendant ce temps ; test `radio_flux_lien` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.60 : un clic de modération juste après le rafraîchissement automatique n'est plus perdu (demandes espacées de 0,4 s, rafraîchissement qui saute son tour) ; test `mod_rate` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.61 : `arbitrage_son` attend le focus rendu à la page au lieu d'un délai fixe de 1,5 s (tests seulement) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.62 : la liste « Visiteurs proches » de la fenêtre Voix montre les visiteurs réellement à 30 m ou moins (« voix inactive » sans lien) au lieu de dire « Personne à portée » à côté d'un avatar ; test `voix_proches` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.63 : les lignes Radio et Musique donnent le volume envoyé après la distance et la portée (`7 m / 20 m 80%`), avec une info-bulle sur cette partie ; test `zone_distance` complété |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.64 : le pourcentage des lignes Radio et Musique est l'atténuation due à la distance (100% sur la source) ; le niveau envoyé et sa décomposition passent dans une bulle de 3 lignes ; test `zone_distance` adapté |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.65 : voix privée entre deux visiteurs, à n'importe quelle distance (invitation, acceptation, fin) ; les autres liens de voix sont fermés pendant ce temps ; test `voix_privee` (trois navigateurs) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.66 : test `zone_apercu` adapté au nouveau texte des lignes Radio et Musique (rouge au job 36 depuis la 1.13.63) ; rien d'autre ne change (tests seulement) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.67 : un DJ en direct impose son flux à la zone radio (liste des flux verrouillée, choix du visiteur rétabli à la fin) ; le message `live` du serveur porte les flux en direct (`urls`) ; tests `live_page` et `presence_live` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.68 : petites parenthèses qui palpitent au-dessus d'un avatar qui parle et d'une zone dont on entend la source ; option `--pulse` / `--no-pulse` ; test `pulse` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.69 : cinq chaînes de la page (pochette repliée / dépliée, flux dans une fenêtre, niveau de la radio) traduites en italien, allemand et espagnol |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.70 : les parenthèses qui palpitent (et les étiquettes de l'éditeur) se voient devant un mur transparent : seconde passe de rendu ; test `pulse_mur` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.71 : la paire des deux CHANGELOG passe de 497 erreurs à 0 dans `verif_trad` ; trois règles du contrôleur (notes de release, entrées `vNN`, `docs/en/`) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.72 : `verif_trad` : le README ne donne plus d'erreur (document `CONVERT_OARS.md` ajouté aux équivalences) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.73 : panneaux d'image et de vidéo jusqu'à 100 m de large et de haut (10 m et 6 m avant) ; test `zone_grand_panneau` |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.74 : trois tests rouges remis au vert (`zone_video` : bornes 100 m ; `samples` : clé `pulse` ; `compress` : durée `seconds` de l'index ignorée) |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.75 : paquet nº 3 `salle-concert` (salle de concert, console DJ, 54 radios) ; `tests/paquets.py` pour trois paquets |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.76 : salle de concert : section 11 du `readme.html` (noms des images, modèle, flux et pochettes des radios), paragraphe visiteurs dans `aide.html` ; documents seulement |
| 02/12/2026 |  | après 1.13.0 | Lot 1.13.77 : salle de concert : « Country Radio » retirée (identifiant demandé), 53 radios ; documents seulement |
| 02/12/2026 |  | 1.14.0 | Publication 1.14.0 : `VERSION` 1.14.0 ; `CHANGELOG.fr.md` et `CHANGELOG.md` ; réunit les lots 1.13.1 à 1.13.77 (voix entre visiteurs, modération depuis la page, pochette, lien, description et volume par flux de radio, diaporama, italien, allemand et espagnol, paquet `salle-concert`) ; titre du manuel, vue d'ensemble |
| 02/12/2026 |  | après 1.14.0 | Lot 1.14.1 : README : six régions en démo, la salle de concert, voix, diaporama, radio par flux ; documents seulement |
| 02/12/2026 |  | après 1.14.0 | Lot 1.14.2 : `DEVELOPPEMENT.md` § 7, ligne « Lire un passage » corrigée (annulation automatique par `concurrency`) ; documents seulement |
| 02/12/2026 |  | après 1.14.0 | Lot 1.14.3 : les 1052 messages `py.*` des outils traduits en italien, allemand, espagnol (`it.json`, `de.json`, `es.json`) ; traductions non relues |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.4 : une adresse `#pos=` collée dans la barre d'adresse d'une page ouverte déplace l'avatar (écouteur `hashchange`) ; test `pos_hash.py` |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.5 : bulle du curseur de volume Radio / Musique / Vidéos (`page.sound.vol`) réécrite, traductions en, it, de, es |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.6 : modèle de menace (`MODELE_DE_MENACE.md`, `THREAT_MODEL.md`) ; documents et table de `verif_trad.py` |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.7 : contenu affiché copiable par nature (modèle de menace § 5, manuel § 3.12) ; documents seulement |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.8 : option `--copyright` (`oar2glb.py`, `glb2tiles.py`) : mention de droits dans le champ `asset.copyright` des GLB ; test `copyright_glb.py` |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.9 : freins à la copie du contenu documentés (modèle de menace § 8, exemples nginx et Caddy non testés) ; documents seulement |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.10 : `--copyright` dans le manuel (tableaux d'options de `oar2glb.py` et `glb2tiles.py`, commandes) ; documents seulement |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.11 : modèle de menace § 7, canal de signalement (signalement privé GitHub, Discord) ; documents seulement |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.12 : durées des pistes dans `playlist.json` (`--audio-list`, `--no-durations`), lues par la page ; manuel à venir |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.13 : serveur de présence, playlist commune (message `sync`, heure de départ par salon et par zone, clé du salon) ; la page ne s'en sert pas encore |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.14 : la page joue la playlist commune (zones audio `sync` et `live`, position sur l'horloge du serveur, le live coupe les autres sources de sa zone, test `audio_sync_page`) ; le DJ ne la lance pas encore depuis la page |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.15 : le DJ lance son live depuis la fenêtre Voix (Lancer / Pause / Arrêter), fichier distant `live: true`, atténuation de la musique quand l'orateur parle (ordres `pause` / `resume` et `url` du message `sync`, tests `presence_sync_dj` et `audio_dj_page`) |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.16 : documents de la playlist commune et du live du DJ (manuel § 5.20 et § 10.28, `REFERENCE_JSON`, procédure « un live en trois étapes », index) ; aucun changement de code |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.17 : live du DJ avec l'adresse fixe d'un fichier distant (`live: "https://…"`), champs « Liste commune » et « Live du DJ » dans le viewer, test `live_url_page` |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.18 : régie du DJ `tools/regie.py` (enchaîne les morceaux d'un dossier local comme live d'une zone, copie alternée dj-a / dj-b, test `regie`) |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.19 : la régie met le live du DJ de côté (`over`) et le remet en pause (`restore`), option `--remplacer` |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.20 : origine du théâtre de la salle de concert (README du paquet, `THIRD-PARTY.md`), essai sur iPad au manuel § 7.37 |
| 03/12/2026 |  | après 1.14.0 | Lot 1.14.21 : 45 clés (playlist commune, live du DJ, `py.*`) traduites en it, de, es |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.22 : fusion des éléments opaques (`--merge-static`, clé `mergeStatic`) et cartouche « Qualité » du visiteur (haute résolution, rendu léger, fusion), test `fusion` |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.23 : heure des messages du chat (bouton « Heures », bulle au survol) et poignée d'agrandissement du bloc de chat, test `chat_heures` |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.24 : décocher « Rendu léger » ne décoche plus la fusion |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.25 : les bulles du cartouche « Qualité » ne restent plus ouvertes après un clic |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.26 : fenêtre Voix : explications de la voix privée et du mode orateur en bulle |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.27 : cartouche « Qualité » : les images par seconde passent à la ligne |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.28 : fenêtre Voix : « Donner la parole » désactivé pour un visiteur sans voix |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.29 : bouton Voix rouge, précédé d'un point, quand le micro est ouvert |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.30 : Réglages ne dépasse plus de l'écran avec le cartouche « Qualité » (test `v42` remis au vert) |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.31 : fenêtre Voix : la liste de la parole ne propose plus que les visiteurs possibles |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.32 : clé du salon retenue par salon (`glb2html_visits_`), « voix inconnue », Modération sans rafraîchissement permanent, option `--visits-keys-note` |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.33 : documents du lot 1.14.32 (manuel § 7.67, § 7.68, § 10.3 et § 10.4) |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.34 : choix du type d'avatar (quille, humanoïde, robot, animal doux ; masculin ou féminin), champ `av` du serveur de présence, tests `avatars_serveur` et `avatars_page` |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.35 : vignette de l'avatar choisi, animal sans « bouche » |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.36 : rangée de quatre vignettes, type choisi repéré par un cadre épais et une étoile |
| 04/12/2026 |  | après 1.14.0 | Lot 1.14.37 : documents des lots 1.14.34 à 1.14.36 (manuel § 7.69, `PROCEDURES.md`, README) |
| 05/12/2026 |  | après 1.14.0 | Lot 1.14.38 : documents en retard : historiques, manuel § 7.45 et § 7.67 (lots 1.14.24 à 1.14.30) |
| 05/12/2026 |  | 1.15.0 | Publication 1.15.0 : `VERSION` 1.15.0 ; `CHANGELOG.fr.md` et `CHANGELOG.md` ; réunit les lots 1.14.1 à 1.14.38 (formes d'avatar, playlist commune et live du DJ, cartouche « Qualité » et fusion des éléments, heures du chat, voix affinée, `--copyright`, modèle de menace) ; titre du manuel, vue d'ensemble |
| 05/12/2026 |  | 1.15.1 | Lot 1.15.1 : test `voix_proches` remis au vert (texte « voix inconnue » du lot 1.14.32), tests seulement |
| 05/12/2026 |  | 1.15.2 | Lot 1.15.2 : tests `chat_heures` (attente du calque `#fade`) et `fusion` (liste des objets dessinés en cas d'échec), tests seulement |
| 05/12/2026 |  | 1.15.3 | Lot 1.15.3 : test `fusion`, relevé de chaque appel de dessin dans le même rendu que le compteur (diagnostic), tests seulement |
| 05/12/2026 |  | 1.15.4 | Lot 1.15.4 : test `v33`, serveur de la complétion lancé avec `--idle-walk 0` (les clients qui n'envoient que `hello` devenaient muets après 3 minutes), tests seulement |
| 05/12/2026 |  | 1.15.5 | Lot 1.15.5 : test `fusion`, chaque appel relevé porte repère de zone, position à l'écran et caméra (diagnostic), tests seulement |
| 05/12/2026 |  | 1.15.6 | Lot 1.15.6 : test `fusion`, deux images de la page avant de compter les appels (le cercle d'atterrissage n'apparaît qu'à l'image suivant `walkStop`), tests seulement |
| 05/12/2026 |  | 1.15.7 | Lot 1.15.7 : tests `chat_heures` (attente de `#fade`, fichier oublié au commit 1.15.2), `mod_page` et `mod_rate` (attente du bouton Modération), tests seulement |
| 05/12/2026 |  | 1.15.8 | Lot 1.15.8 : zone `light` (projecteur : couleur, intensité, portée, angle, point visé ; quatre au plus, les plus proches du visiteur ; coupés par Rendu léger) et réglage `ambient` (`--ambient`), test `zone_light` |
| 06/12/2026 |  | 1.15.9 | Lot 1.15.9 : case « Projecteurs » du cartouche Qualité (présente seulement avec des zones `light`, éteinte par défaut en rendu léger), test `zone_light` |
| 06/12/2026 |  | 1.15.10 | Lot 1.15.10 : pose et réglage des projecteurs dans le viewer (type de zone, touche P, clic, fiche, cône de portée), test `zone_light` |
| 06/12/2026 |  | 1.15.11 | Lot 1.15.11 : corps visible des projecteurs (cylindre, taille selon l'intensité, bascule T avec les repères de portail), test `zone_light` |
| 06/12/2026 |  | 1.15.12 | Lot 1.15.12 : corps des projecteurs gris foncé, case « Corps des projecteurs » dans Réglages (la touche T ne les concerne plus), test `zone_light` |
| 06/12/2026 |  | 1.15.13 | Lot 1.15.13 : balayage des projecteurs (`sweep`, `speed`, `loop` : le point visé parcourt des points `[x, y, z]`, la source reste fixe ; horloge commune), test `zone_light` |
| 06/12/2026 |  | 1.15.14 | Lot 1.15.14 : documents des projecteurs (manuel § 5.25, référence JSON, index, exemples) ; `tests/samples.py` corrigé (échouait depuis la 1.15.8) |
| 06/12/2026 |            | 1.15.15 | Lot 1.15.15 : prims sculptées dessinées à l'envers. |
| 06/12/2026 |            | 1.15.16 | Lot 1.15.16 : touche `U`, prendre et déplacer un objet de la région. |
| 06/12/2026 |            | 1.15.17 | Lot 1.15.17 : rotation de l'objet porté à la molette. |
| 06/12/2026 |            | 1.15.18 | Lot 1.15.18 : l'objet pris ne saute plus, molette inversée. |
| 06/12/2026 |            | 1.15.19 | Lot 1.15.19 : conduire un objet avec `J`. |
| 06/12/2026 |            | 1.15.20 | Lot 1.15.20 : conduite, cap et caméra corrigés. |
| 06/12/2026 |            | 1.15.21 | Lot 1.15.21 : conduite, caméra libre à la souris et visée tolérante. |
| 06/12/2026 |            | 1.15.22 | Lot 1.15.22 : conduite revue avec le gabarit réel de l'objet, `Y` et vue avant. |
| 06/12/2026 |            | 1.15.23 | Lot 1.15.23 : objets dont les pièces partagent leurs sommets. |
| 06/12/2026 |            | 1.15.24 | Lot 1.15.24 : la fusion ne recopie plus les tableaux de sommets partagés. |
| 07/12/2026 |            | 1.15.25 | Lot 1.15.25 : Vol des objets en `U` : l'objet porté pique dans la direction, nez en bas en descente, nez en haut en montée, se pose au sol nez droit. |
| 07/12/2026 |            | 1.15.26 | Lot 1.15.26 : Vol des objets en `J` : même tangage au volant, `PageUp` maintenu pour décoller et monter, `PageDown` pour descendre et se poser. |
| 07/12/2026 |            | 1.15.27 | Lot 1.15.27 : Aide `H` : lignes `U`, `J`, `Y` pour le vol des objets, textes `fr` / `en`. |
| 07/12/2026 |            | 1.15.28 | Lot 1.15.28 : Tests vol `U` / `J`, `Y` par pas de 90°. |
| 07/12/2026 |            | 1.15.29 | Lot 1.15.29 : Avatar sans serveur : choix couleur et forme dans Réglages dès que `C.walk` est vrai, même sans `C.presenceUrl` ; correctifs tests. |
| 07/12/2026 |            | 1.15.30 | Lot 1.15.30 : Présence objets, serveur : relais `obj` comme `pos`, throttle 0,04 s, `obj_t` séparé de `pos`. |
| 07/12/2026 |            | 1.15.31 | Lot 1.15.31 : Présence objets, page : envoi de l'objet porté (90 ms, si bouge), réception et pose du noeud distant. |
| 07/12/2026 |            | 1.15.32 | Lot 1.15.32 : Verrou objets : `objtake` / `objdrop`, « déjà pris », libération si muet / déconnexion. |
| 07/12/2026 |            | 1.15.33 | Lot 1.15.33 : Balayage projecteurs synchro : meme point vise pour tous, horloge commune. |
| 07/12/2026 |            | 1.15.34 | Lot 1.15.34 : Presence projecteurs : relais `light`, allume / eteint partage par projecteur. |
| 07/12/2026 |            | 1.15.35 | Lot 1.15.35 : DJ Voix en http : section DJ sans voix, bulle mauvaise cle. |
| 07/12/2026 |            | 1.15.36 | Lot 1.15.36 : Radio DJ sans stream : couper / remettre la radio par zone `cast`. |
| 07/12/2026 |            | 1.15.37 | Lot 1.15.37 : DJ coupe micros du public + bascule par projecteur. |
| 07/12/2026 |            | 1.15.38 | Lot 1.15.38 : DJ coupe micros sans orateur, sans cle si DJ designe. |
| 07/12/2026 |            | 1.15.39 | Lot 1.15.39 : Designation DJ comme orateur + fenetre DJ, DJ visible seulement si DJ ou createur. |
| 08/12/2026 |            | 1.15.40 | Lot 1.15.40 : relecture des lots 1.15.25 à 1.15.39o. |
| 08/12/2026 |            | 1.15.41 | Lot 1.15.41 : `--no-fly` interdit tout vol sauf au créateur ; textes des lots 1.15.25 à 1.15.39o. |
| 08/12/2026 |            | 1.15.42 | Lot 1.15.42 : fenêtre DJ : lignes en double, hauteur qui suit le contenu, radio en un bouton. |
| 08/12/2026 |            | 1.15.43 | Lot 1.15.43 : fenêtre DJ : boutons en fin de ligne, la clé reste au créateur. |
| 08/12/2026 |            | 1.15.44 | Lot 1.15.44 : écrans vidéo communs, lancés et arrêtés par le DJ. |
| 08/12/2026 |            | 1.15.45 | Lot 1.15.45 : régie : les commandes de la fenêtre DJ (projecteurs, radios, listes communes, live, micros). |
| 08/12/2026 |            | 1.15.46 | Lot 1.15.46 : tutoriel du DJ. |
| 08/12/2026 |            | 1.15.47 | Lot 1.15.47 : tutoriel du DJ en anglais. |
| 08/12/2026 |            | 1.15.48 | Lot 1.15.48 : relecture des textes du tutoriel du DJ contre le code. |
| 08/12/2026 |            | 1.15.49 | Lot 1.15.49 : le viewer prévient quand une durée n'a pas pu être mesurée ; textes des options de listes. |
| 08/12/2026 |            | 1.15.50 | Lot 1.15.50 : documents du DJ, des écrans communs et de la régie relus contre le code (manuel, référence JSON, procédures, historiques). |
| 08/12/2026 |            | 1.15.51 | Lot 1.15.51 : règle 30 : « he », jamais « they », pour une personne dans les textes anglais |
| 08/12/2026 |            | 1.15.52 | Lot 1.15.52 : fenêtre Voix sans voix : un champ pour saisir la clé du salon |
| 08/12/2026 |            | 1.15.53 | Lot 1.15.53 : règle 30 : « he », jamais « they », pour une personne (pages des paquets) |
| 08/12/2026 |            | 1.15.54 | Lot 1.15.54 : traductions des textes du DJ (it, de, es) et corrections |
| 08/12/2026 |            | 1.15.55 | Lot 1.15.55 : tutoriel du DJ : le code anglais redevient celui du français |
| 08/12/2026 |            | 1.15.56 | Lot 1.15.56 : relecture : `docs/fr/INDEX.md` et les entrées anglaises du CHANGELOG des lots du DJ |
| 08/12/2026 |            | 1.15.57 | Lot 1.15.57 : relecture : `README.fr.md` et `README.md` contre le code |
| 08/12/2026 |            | 1.15.58 | Lot 1.15.58 : relecture : manuel § 5.25 et § 7.70 contre le code |
| 08/12/2026 |            | 1.15.59 | Lot 1.15.59 : relecture : `readme.html` des paquets contre le code |
| 08/12/2026 |            | 1.15.60 | Lot 1.15.60 : relecture : la haute résolution est « au moins » quatre fois plus lourde |
| 08/12/2026 |            | 1.15.61 | Lot 1.15.61 : relecture : durée d'un ban depuis la page |
| 08/12/2026 |            | 1.15.62 | Lot 1.15.62 : relecture : le message « zone vide » cite aussi `light` |
| 08/12/2026 |            | 1.15.63 | Lot 1.15.63 : relecture : le muet du public demande un orateur ou un DJ |
| 08/12/2026 |            | 1.15.64 | Lot 1.15.64 : relecture : `REFERENCE_JSON.md`, un projecteur n'a ni rayon, ni nom, ni cône |
| 08/12/2026 |            | 1.15.65 | Lot 1.15.65 : le seuil de transparence des feuillages est limité à 0..0,5 |
| 08/12/2026 |            | 1.15.66 | Lot 1.15.66 : relecture : limites de `regions.json`, nombre de tests, trois zips, vue d'ensemble, numéros de lignes périmés |
| 08/12/2026 |            | 1.15.67 | Lot 1.15.67 : relecture : renvois erronés vers les procédures |
| 08/12/2026 |            | 1.15.68 | Lot 1.15.68 : relecture : l'historique est complété des lots 1.15.51 à 1.15.67 |
| 09/12/2026 |            | 1.15.69 | Lot 1.15.69 : règle 30 : dernier « their » pour une personne |
| 09/12/2026 |            | 1.15.70 | Lot 1.15.70 : groupes de projecteurs (clé `group`), allumés et éteints d'un coup par le DJ |
| 09/12/2026 |            | 1.15.71 | Lot 1.15.71 : régie : projecteurs par groupe (`light @GROUPE`) ou par liste (`light Z1,Z2`), option `--zones` |
| 09/12/2026 |            | 1.15.72 | Lot 1.15.72 : scènes du DJ : un bouton joue une suite de commandes (`NOM.scenes.json`) |
| 09/12/2026 |            | 1.15.73 | Lot 1.15.73 : documents : démarrage rapide du tutoriel du DJ, groupes, scènes, régie, référence, exemple de scènes |
| 09/12/2026 |            | 1.15.74 | Lot 1.15.74 : README et vue d'ensemble : DJ, groupes, scènes |
| 09/12/2026 |            | 1.15.75 | Lot 1.15.75 : `oar2glb.py --diag` relève les lumières et les projecteurs de l'OAR |
| 09/12/2026 |            | 1.15.76 | Lot 1.15.76 : `regions_a_refaire.py --lumieres` : régions dont l'OAR a des lumières |
| 09/12/2026 |            | 1.15.77 | Lot 1.15.77 : sculpts retournés dans le repère de leur texture (palmes à texture tournée), marque `sculptUV` |
| 09/12/2026 |            | 1.15.78 | Lot 1.15.78 : `glb2tiles.py` recopie la marque des sculpts ; `regions_a_refaire.py` la lit dans `NOM.tiles.json`, la vue d'ensemble ou le GLB |
| 09/12/2026 |            | 1.15.79 | Lot 1.15.79 : `regions_a_refaire.py` avec le seul dossier des OAR : rapport sans GLB ni site |
| 09/12/2026 |            | 1.15.80 | Lot 1.15.80 : `regions_a_refaire.py` : commandes avec le dossier des outils (`--outils`) |
| 09/12/2026 |            | 1.15.81 | Lot 1.15.81 : `oar2glb.py` écrit `X.lights.json` ; `oars2site.py` le porte dans le site |
| 09/12/2026 |            | 1.15.82 | Lot 1.15.82 : garde-fous convoar (`oar2glb.py --check-convoar`, arrêt de `oars2site.py`) ; `regions_a_refaire.py --lancer` |
| 09/12/2026 |            | 1.15.83 | Lot 1.15.83 : documents : sculpts, lumières, `NOM.lights.json`, `regions_a_refaire.py` |
| 09/12/2026 |            | 1.15.84 | Lot 1.15.84 : `glb-stats.py --metal` : matériaux comptés pour les reflets métalliques |
| 09/12/2026 |            | 1.15.85 | Lot 1.15.85 : lumières de l'OAR dans la page (`NOM.lights.json`), interrupteur `@os` du créateur et du DJ |
| 10/12/2026 |            | 1.15.86 | Lot 1.15.86 : lumières de l'OAR : décroissance d'OpenSim (`falloff`) |
| 10/12/2026 |            | 1.15.87 | Lot 1.15.87 : nuit : case Nuit, `--night`, nuit imposée par le créateur ou le DJ |
| 10/12/2026 |            | 1.15.88 | Lot 1.15.88 : lumières de l'OAR : la face lumineuse brille tant que la lumière est allumée |
| 10/12/2026 |            | 1.15.89 | Lot 1.15.89 : tests : Chromium en rendu logiciel (`--use-angle=swiftshader`), contexte WebGL perdu signalé |
| 10/12/2026 |            | 1.15.90 | Lot 1.15.90 : `oar2glb.py --lights-only` ; `regions_a_refaire.py --lumieres` |
| 10/12/2026 |            | 1.15.91 | Lot 1.15.91 : `regions_a_refaire.py` : OAR abîmé noté ILLISIBLE au lieu d'arrêter l'outil |
| 10/12/2026 |            | 1.15.92 | Lot 1.15.92 : fenêtre « Visiteurs » : repérer et rejoindre un autre visiteur |
| 10/12/2026 |            | 1.15.93 | Lot 1.15.93 : arrivée sur une place occupée : devant l'occupant, face à face |
| 10/12/2026 |            | 1.15.94 | Lot 1.15.94 : objets d'OAR aux caractères interdits en XML relus au lieu d'être sautés |
| 10/12/2026 |            | 1.15.95 | Lot 1.15.95 : fenêtre « Visiteurs » en vue globale : distance depuis le centre de la vue, colonne visible de loin |
| 10/12/2026 |            | 1.15.96 | Lot 1.15.96 : documents : fenêtre « Visiteurs » (manuel § 7.71), arrivée de face (§ 7.20), historiques 1.15.84 à 1.15.96 |
| 10/12/2026 |            | 1.15.97 | Lot 1.15.97 : tests `v34` et `zone_light` rendus fiables |
| 10/12/2026 |            | 1.15.98 | Lot 1.15.98 : documents : lumières de l'OAR dans la page (manuel § 5.26), nuit (§ 5.27), `--lights-only`, `regions_a_refaire.py --lumieres`, caractères XML interdits |
| 10/12/2026 |            | 1.15.99 | Lot 1.15.99 : curseur « Lumières OpenSim » dans Réglages (dosage des lumières de l'OAR) |
| 10/12/2026 |            | 1.15.100 | Lot 1.15.100 : objets fullbright sans lumière dessinés sans éclairage (clé `bright` de `NOM.lights.json`) |
| 10/12/2026 |            | 1.15.101 | Lot 1.15.101 : case « Lumières » (ex-« Projecteurs ») ; elle et `@os` éteignent aussi les objets fullbright |
| 10/12/2026 |            | 1.15.102 | Lot 1.15.102 : aide des options lisible (`REFERENCE_OPTIONS.md`, lanceur graphique) |
| 10/12/2026 |            | 1.15.103 | Lot 1.15.103 : documents : dosage des lumières de l'OAR, objets fullbright (manuel § 5.26), case Lumières (§ 5.25, § 7.45), clé `bright` |
| 10/12/2026 |            | 1.15.104 | Lot 1.15.104 : clé `oarLight` de `NOM.config.json` (`--oar-light`) : force de départ des lumières de l'OAR |
| 10/12/2026 |            | 1.15.105 | Lot 1.15.105 : région en tuiles : éclat des objets qui portent une lumière de l'OAR et objets fullbright |
| 10/12/2026 |            | 1.15.106 | Lot 1.15.106 : documents : force de départ `--oar-light` et lumières de l'OAR en tuiles (manuel § 5.26, `REFERENCE_JSON.md` § 11.3 et § 11.13) |
| 10/12/2026 |            | 1.15.107 | Lot 1.15.107 : vue d'ensemble des tuiles : un point lumineux par lumière de l'OAR et par objet fullbright |
| 10/12/2026 |            | 1.15.108 | Lot 1.15.108 : ne plus ignorer un visiteur (clic sur lui, bouton Rétablir de la fenêtre « Visiteurs »), commandes du chat dans l'aide (H) |
| 10/12/2026 |            | 1.15.109 | Lot 1.15.109 : réponses de `/ignore`, `/unignore` et `/mp` aussi dans le chat, message en haut affiché 6 s, ligne « Chat indisponible : hors ligne » réparée |
| 10/12/2026 |            | 1.15.110 | Lot 1.15.110 : documents des lots 1.15.108 et 1.15.109 (manuel § 7.25, § 7.71 et annexe, `INDEX.md`, vue d'ensemble) |
| 10/12/2026 |            | 1.15.111 | Lot 1.15.111 : test `modulaire` rouge, un commentaire de `core.js` contenait le nom de la région d'essai |
| 10/12/2026 |            | 1.15.112 | Lot 1.15.112 : menu du clic sur un objet (Prendre, Conduire, S'approcher, Poser, Descendre, taille de l'objet) |
| 11/12/2026 |            | 1.15.113 | Lot 1.15.113 : région en tuiles : prendre, poser et conduire un objet (U, J et menu du clic), objets répartis compris |
| 11/12/2026 |            | 1.15.114 | Lot 1.15.114 : objet porté (U) stable à la troisième personne |
| 11/12/2026 |            | 1.15.115 | Lot 1.15.115 : documents des lots 1.15.111 à 1.15.114 (manuel § 7.70 et annexe, procédures § 10, `INDEX.md`, vue d'ensemble) |
| 11/12/2026 |            | 1.15.116 | Lot 1.15.116 : `oar2glb.py` retire les meshes vides de convoar (GLB refusé par la page et par Blender) |
| 11/12/2026 |            | 1.15.117 | Lot 1.15.117 : `oar2glb.py` retire une partie d'objet à une position aberrante (région invisible dans la page) |
| 11/12/2026 |            | 1.15.118 | Lot 1.15.118 : tests `prendre_objet` et `conduire_objet`, tangage mesuré touche encore enfoncée |
| 12/12/2026 |            | 1.15.119 | Lots 1.15.119 à 1.15.125 : bouton Exporter de la bulle du clic (objet seul) : sans `GLTFExporter.js`, orientation, textures PNG, `alphaMode`, meshes invisibles sautés, sommets partagés, boîte recentrée |
| 13/12/2026 |            | 1.15.126 | Lots 1.15.126 à 1.15.129 : déplacement précis d'un objet pris (pas de 1 cm, **Ctrl**), effacement de visite, mode **Élément** |
| 13/12/2026 |            | 1.15.130 | Lots 1.15.130 à 1.15.138 : Exporter région avec les modifications, `Creator` dans `NOM.config.json` (point rouge), indicateur de tuile modifiée et Exporter tuile, export sans doublons ni textures perdues (multi-matériaux, `emissiveMap`) |
| 14/12/2026 |            | 1.15.139 | Lots 1.15.139 à 1.15.163 : Importer GLB (un objet unique, pivot, orientation), Retourner / Basculer ; plusieurs essais ont été défaits (1.15.157) |
| 14/12/2026 |            | 1.15.164 | Lots 1.15.164 à 1.15.178 : essais de pavé et de menu (plusieurs ratés, annulés par 1.15.166 et 1.15.171), menu Effacer puis Restaurer (1.15.172 et 1.15.173) |
| 15/12/2026 |            | 1.15.179 | Lots 1.15.179 et 1.15.180 : `carryName` rétablie (plus de « carryName is not defined »), Ctrl+C copie de nouveau l'aide |
| 15/12/2026 |            | 1.15.181 | Lot 1.15.181 : **U** = déplacement libre par pavé, **Ctrl** : 1 cm et 1°, pavé ouvert à l'import |
| 15/12/2026 |            | 1.15.182 | Lot 1.15.182 : pavé basculer ; la molette reste à la caméra ; caméra libre : **Alt** + glisser autour de l'objet |
| 15/12/2026 |            | 1.15.183 | Lot 1.15.183 : pavé roulis (15° ou 1°), le troisième axe |
| 15/12/2026 |            | 1.15.184 | Lot 1.15.184 : Rendre fantôme / Rendre solide ; en tuiles, un GLB importé n'est plus perdu avec sa tuile |
| 15/12/2026 |            | 1.15.185 | Lot 1.15.185 : Exporter (objet seul) garde orientation et échelle, centré, normales de longueur 1 |
| 15/12/2026 |            | 1.15.186 | Lot 1.15.186 : en tuiles, un GLB importé est solide là où on le pose |
| 15/12/2026 |            | 1.15.187 | Lot 1.15.187 : Exporter tuile remarche (clone circulaire de `importedRoot`) ; Exporter tout masqué en tuiles |
| 15/12/2026 |            | 1.15.188 | Lot 1.15.188 : Exporter tuile corrige le GLB d'origine (21,4 Mo au lieu de 36 Mo, hiérarchie et images gardées) |
| 15/12/2026 |            | 1.15.189 | Lot 1.15.189 : Exporter région corrige le GLB d'origine (12 Mo au lieu de 31,7 Mo), état fantôme conservé à l'export, bouton « Exporter région » affiché après une modification, « Export en cours... » |
| 15/12/2026 |            | 1.15.190 | Lot 1.15.190 : documents des lots 1.15.116 à 1.15.189 (manuel § 3.4, § 7.70, § 7.72, § 7.73 et annexe, procédures § 10 et § 14, `INDEX.md`, vue d'ensemble, `REFERENCE_JSON.md`) |
| 15/12/2026 |            | 1.15.191 | Lot 1.15.191 : documents, noms de fichiers d'exemple identiques en FR et EN |
| 15/12/2026 |            | 1.15.192 | Lot 1.15.192 : tuiles : une tuile remplacée n'est plus servie depuis l'ancienne copie du navigateur |
| 15/12/2026 |            | 1.15.193 | Lot 1.15.193 : oar2glb : plantes de sculpts recalées sur leur texture |
| 16/12/2026 |            | 1.15.194 | Lot 1.15.194 : une tuile reconvertie de même taille est recopiée dans le site |
| 16/12/2026 |            | 1.15.195 | Lot 1.15.195 : objets effacés : le clic traverse, plus d'Exporter, liste « Effacés (n) » |
| 16/12/2026 |            | 1.15.196 | Lot 1.15.196 : liste « Effacés (n) » : S'approcher par ligne |
| 16/12/2026 |            | 1.15.197 | Lot 1.15.197 : oars2site : option `--tiles-arg` (par exemple `--exclude` pour écarter les boîtes de livraison) |
| 16/12/2026 |            | 1.15.198 | Lot 1.15.198 : oar2glb : plantes des sculpts « repeat 0 » recalées aussi |
| 16/12/2026 |            | 1.15.199 | Lot 1.15.199 : documents : plantes des sculpts, S'approcher des effacés, entrée 1.15.198 corrigée |
| 16/12/2026 |            | 1.15.200 | Lot 1.15.200 : `--no-export` / `--allow-export` : bouton Exporter caché aux visiteurs |
| 16/12/2026 |            | 1.15.201 | Lot 1.15.201 : `tools/renommer_region.py` : renommer une région ou un groupe de régions d'un arbre Sites |
| 16/12/2026 |            | 1.15.202 | Lot 1.15.202 : textes en dur en français passés par les fichiers de langue ; couple CHANGELOG remis d'équerre |
| 16/12/2026 |            | 1.15.203 | Lot 1.15.203 : historiques à jour : lots 1.15.191 à 1.15.202 |
| 16/12/2026 |            | 1.15.204 | Lot 1.15.204 : code mort : conditions gardées par `typeof` sur des noms qui n'existent pas |
| 16/12/2026 |            | 1.15.205 | Lot 1.15.205 : `carryMoveBy` retirée |
| 16/12/2026 |            | 1.15.206 | Lot 1.15.206 : pavé de déplacement : Agrandir / Réduire, titre « Placer » |
| 16/12/2026 |            | 1.15.207 | Lot 1.15.207 : correctif : les boutons de la page ne suivaient plus l'entrée en promenade (depuis la 1.15.195) |
| 16/12/2026 |            | 1.15.208 | Lot 1.15.208 : la fenêtre « Placer » se déplace |
| 16/12/2026 |            | 1.15.209 | Lot 1.15.209 : correctif : créateur reconnu par la clé du salon, limite de 100 m levée |
| 16/12/2026 |            | 1.15.210 | Lot 1.15.210 : correctif : la bulle du point rouge « Creator » s'affiche |
| 16/12/2026 |            | 1.15.211 | Lot 1.15.211 : fenêtre « Placer » : bouton « Remettre à l'origine » |
| 16/12/2026 |            | 1.15.212 | Lot 1.15.212 : `renommer_region.py` en français et en anglais |
| 16/12/2026 |            | 1.15.213 | Lot 1.15.213 : correctif : le lanceur graphique traite `--no-export` et `--allow-export` comme des cases à cocher |
| 16/12/2026 |            | 1.15.214 | Lot 1.15.214 : correctif : lanceur graphique, une ligne par option même quand deux options posent la même variable |
| 16/12/2026 |            | 1.15.215 | Lot 1.15.215 : `ou_est`, `verif_radios` et `config_regions` en français et en anglais |
| 16/12/2026 |            | 1.15.216 | Lot 1.15.216 : correctif des tests : sortie des outils lue en UTF-8 sous Windows |
| 16/12/2026 |            | 1.15.217 | Lot 1.15.217 : le lanceur graphique propose cinq outils de plus |
| 16/12/2026 |            | 1.15.218 | Lot 1.15.218 : `PROCEDURES_SIMPLES` § 3 réécrit pour l'outil du dépôt ; historiques et `REPRISE.md` à jour |
| 16/12/2026 |            | 1.15.219 | Lot 1.15.219 : `renommer_region` renomme aussi le dossier `site` d'un paquet d'exemple (site à plat) ; `tests/renommer_plat.py` |
| 16/12/2026 |            | 1.15.220 | Lot 1.15.220 : correctif : les scripts de renommage des paquets d'exemple renomment aussi le texte « À propos » (NOM.about.*.txt) |
| 17/12/2026 |            | 1.15.221 | Lot 1.15.221 : flammes et autres animations par vignettes : une seule vignette, à la taille native de la texture |
| 17/12/2026 |            | 1.15.222 | Lot 1.15.222 : correctif : le raccourci « UUID du prim » d'`oar2glb` ne dépend plus de la langue |
| 17/12/2026 |            | 1.15.223 | Lot 1.15.223 : flammes jouées par la page : `--anim-play` garde la planche et la page l'anime comme OpenSim |
| 17/12/2026 |            | 1.15.224 | Lot 1.15.224 : flammes : prims animées retrouvées par position, une animation par matériau partagé |
| 17/12/2026 |            | 1.15.225 | Lot 1.15.225 : correctif de la 1.15.224 : la région ne s'affichait plus |
| 17/12/2026 |            | 1.15.226 | Lot 1.15.226 : diagnostic : le journal montre les nœuds voisins d'une prim animée sans nœud |
| 17/12/2026 |            | 1.15.227 | Lot 1.15.227 : correctif : les « Fire Prim » des torches sont retrouvées (espace finale du nom) |
| 17/12/2026 |            | 1.15.228 | Lot 1.15.228 : correctif : flammes à décalage de texture vertical (foyer, bougie) |
| 17/12/2026 |            | 1.15.229 | Lot 1.15.229 : zones musique au hasard, avec silences, de jour ou de nuit (`shuffle`, `gap`, `when`) |
| 17/12/2026 |            | 1.15.230 | Lot 1.15.230 : vrai nom des régions dans la carte des mondes ; outil `noms_regions.py` |
| 17/12/2026 |            | 1.15.231 | Lot 1.15.231 : sons d'ambiance des OAR convertis en zones musique |
| 17/12/2026 |            | 1.15.232 | Lot 1.15.232 : choix radio / musique / vidéo par région, reflets métalliques pour tout le site |
| 17/12/2026 |            | 1.15.233 | Lot 1.15.233 : rendu léger : réponse et réglages pour tout le site |
| 17/12/2026 |            | 1.15.234 | Lot 1.15.234 : sons d'ambiance : jusqu'à 3 à la fois, sous la musique sans la couper |
| 17/12/2026 |            | 1.15.235 | Lot 1.15.235 : lumières des flammes qui vacillent |
| 17/12/2026 |            | 1.15.236 | Lot 1.15.236 : sculpts : texture placée comme la visionneuse |
| 17/12/2026 |            | 1.15.237 | Lot 1.15.237 : sculpts refaits comme la visionneuse (forme et texture) |
| 17/12/2026 |            | 1.15.238 | Lot 1.15.238 : objets qui tournent (`AngularVelocity`, clé `extras.spin`) |
| 17/12/2026 |            | 1.15.239 | Lot 1.15.239 : cases « Animations OpenSim » dans Réglages |
| 17/12/2026 |            | 1.15.240 | Lot 1.15.240 : particules des OAR : conversion (`NOM.particles.json`) |
| 17/12/2026 |            | 1.15.241 | Lot 1.15.241 : parties fantômes et animations de texture continues des OAR |
| 17/12/2026 |            | 1.15.242 | Lot 1.15.242 : `Creator` vaut la clé du salon, avec ou sans serveur de présence |
| 17/12/2026 |            | 1.15.243 | Lot 1.15.243 : particules des OAR affichées dans la page |
| 18/12/2026 |            | 1.15.244 | Lot 1.15.244 : particules : sources proches hors champ, salves jusqu'à 256 |
| 18/12/2026 |            | 1.15.245 | Lot 1.15.245 : lumières de l'OAR : nombre réglable (`oarMaxLights`) |
| 18/12/2026 |            | 1.15.246 | Lot 1.15.246 : objets partagés entre visiteurs, `--no-edit-objects` |
| 18/12/2026 |            | 1.15.247 | Lot 1.15.247 : conduire a son drapeau (`noDrive`), limites d'import relevées |
| 18/12/2026 |            | 1.15.248 | Lot 1.15.248 : documents : historiques, `CONVERTIR_OARS` § 3 et § 11, manuel § 3.4, § 7.70 et annexe à jour |
| 18/12/2026 |            | 1.15.249 | Lot 1.15.249 : bouton « Effacés (n) » dans le menu du téléphone |
| 18/12/2026 |            | 1.15.250 | Lot 1.15.250 : la liste « Effacés » voit les objets effacés avant l'arrivée |
| 18/12/2026 |            | 1.15.251 | Lot 1.15.251 : collisions des objets posés ou importés chez les autres visiteurs, nom d'origine des imports |
| 18/12/2026 |            | 1.15.252 | Lot 1.15.252 : un arrivant reçoit les GLB importés |
| 18/12/2026 |            | 1.15.253 | Lot 1.15.253 : imports reçus solides en mode tuiles, ligne « Objets effacés » du diagnostic |
| 18/12/2026 |            | 1.15.254 | Lot 1.15.254 : export de tuile : imports reçus sans tuile mémorisée rangés par position |
| 18/12/2026 |            | 1.15.255 | Lot 1.15.255 : case « Garder » et bouton « Modifiés (n) », fantômes partagés |
| 18/12/2026 |            | 1.15.256 | Lot 1.15.256 : « Exporter les tuiles modifiées » (un zip), décompte dans le message d'export de tuile |
| 18/12/2026 |            | 1.15.257 | Lot 1.15.257 : documents : manuel § 7.35, § 7.72 à § 7.74, § 10.31 et annexe, procédures § 10 et § 14, historiques |
| 18/12/2026 |            | 1.15.258 | Lot 1.15.258 : bouton « Effacer » (sans « (visite) »), aide de `--objects-dir` à jour |
| 22/12/2026 |            | 1.15.259 | Lot 1.15.259 : prims souples : traversables, réglages dans le GLB (`extras.flexi`) |
| 22/12/2026 |            | 1.15.260 | Lot 1.15.260 : Restaurer ne fige plus la page dans une grande région |
| 22/12/2026 |            | 1.15.261 | Lot 1.15.261 : prims souples pliées par la page (cheveux, feuilles, drapeaux), case dans Réglages |
| 22/12/2026 |            | 1.15.262 | Lot 1.15.262 : Rendre solide, même un objet traversable d'origine ; choix partagé, gardé et écrit dans les exports (`extras.solid`) ; export de région : bon objet effacé ou déplacé |
| 22/12/2026 |            | 1.15.263 | Lot 1.15.263 : textes flottants des OAR (`llSetText`, clé `extras.texts`), case dans Réglages |
| 22/12/2026 |            | 1.15.264 | Lot 1.15.264 : conversion d'un OAR plus rapide (recherche des nœuds) |
| 22/12/2026 |            | 1.15.265 | Lot 1.15.265 : clé du salon saisie après l'arrivée : le serveur est prévenu, modifications gardées |
| 22/12/2026 |            | 1.15.266 | Lot 1.15.266 : liste « Modifiés » : Tout garder / Ne rien garder, déplaçable et redimensionnable |
| 22/12/2026 |            | 1.15.267 | Lot 1.15.267 : une face lumineuse garde sa texture (lampadaires noirs devenus blancs) |
| 22/12/2026 |            | 1.15.268 | Lot 1.15.268 : globes et ampoules allumés ; dix lumières OpenSim par défaut, curseur dans Réglages (1 à 20) |
| 22/12/2026 |            | 1.15.269 | Lot 1.15.269 : mouvements programmés des OAR (`llSetKeyframedMotion`, clé `extras.kfm`) : pompes, drones, navettes |
| 22/12/2026 |            | 1.15.270 | Lot 1.15.270 : objets à mouvement programmé : le solide suit le mouvement |
| 22/12/2026 |            | 1.15.271 | Lot 1.15.271 : lampes de nuit des OAR (clé `night` de `NOM.lights.json`) ; tête des pompes solide de côté |
| 22/12/2026 |            | 1.15.272 | Lot 1.15.272 : portes et tiroirs des OAR qui s'ouvrent (`NOM.doors.json`), vus de tous les visiteurs |
| 22/12/2026 |            | 1.15.273 | Lot 1.15.273 : `oars2site.py --doors-only`, une ligne par région ; scripts de porte joués plus vite |
| 22/12/2026 |            | 1.15.274 | Lot 1.15.274 : documents des lots 1.15.264 à 1.15.273 |
| 22/12/2026 |            | 1.15.275 | Lot 1.15.275 : page autonome avec les portes, les lumières et les particules des OAR |
| 22/12/2026 |            | 1.15.276 | Lot 1.15.276 : carte des mondes : recherche, catégories, régions occupées, descriptions ; outil `categories_carte.py` |
| 23/12/2026 |            | 1.15.277 | Lot 1.15.277 : carte : les descriptions non validées sont nommées ; test modulaire |
| 23/12/2026 |            | 1.15.278 | Lot 1.15.278 : les murs arrêtent les lumières de l'OAR |
| 23/12/2026 |            | 1.15.279 | Lot 1.15.279 : murs et lumières : cas réels de la région This_n_That |
| 23/12/2026 |            | 1.15.280 | Lot 1.15.280 : importer un GLB permis à tous par défaut ; fenêtre Réglages déplaçable ; un objet exporté reste vivant |
| 23/12/2026 |            | 1.15.281 | Lot 1.15.281 : tuiles compressées d'office à la conversion |
| 23/12/2026 |            | 1.15.282 | Lot 1.15.282 : compression : Node qui plante en se fermant sous Windows |
| 23/12/2026 |            | 1.15.283 | Lot 1.15.283 : objets exportés en GLB compressé ; prims souples des régions compressées |
| 23/12/2026 |            | 1.15.284 | Lot 1.15.284 : la case « Exporter en GLB compressé » vaut aussi pour les tuiles et la région |
| 23/12/2026 |            | 1.15.285 | Lot 1.15.285 : compression des régions en un seul GLB |
| 23/12/2026 |            | 1.15.286 | Lot 1.15.286 : fenêtre Réglages en zones, avec bulles et taille réglable |
| 23/12/2026 |            | 1.15.287 | Lot 1.15.287 : documents des lots 1.15.277 à 1.15.286 |
| 23/12/2026 |            | 1.15.288 | Lot 1.15.288 : bouton « Élément » : une seule partie, en tuiles aussi, partie principale comprise |
| 23/12/2026 |            | 1.15.289 | Lot 1.15.289 : « Élément » : plusieurs parties à la fois (Maj + clic, Ajouter une partie, Élargir) |
| 23/12/2026 |            | 1.15.290 | Lot 1.15.290 : documents des lots 1.15.288 et 1.15.289 |
| 23/12/2026 |            | 1.15.291 | Lot 1.15.291 : aide de la page sur « Élément » ; allemand, espagnol et italien relus et complétés |
| 23/12/2026 |            | 1.15.292 | Lot 1.15.292 : terrain en double de `oar2glb.py` hors français ; contrôle automatique de ce type d'erreur |
| 23/12/2026 |            | 1.15.293 | Lot 1.15.293 : icône d'onglet des pages : le globe seul, incorporé |
| 24/12/2026 |            | 1.15.294 | Lot 1.15.294 : lumières OpenSim : plus de plafond à 20 ensemble (jusqu'à 200), curseur « Portée » |
| 24/12/2026 |            | 1.15.295 | Lot 1.15.295 : « Revenir » (Retour arrière) et lieux visités, dans un fichier du PC commun à plusieurs sites |
| 24/12/2026 |            | 1.15.296 | Lot 1.15.296 : documents : README, vue d'ensemble, index et touches à jour des lots 1.15.191 à 1.15.295 |
| 24/12/2026 |            | 1.15.297 | Lot 1.15.297 : croix de fermeture sur les fenêtres Aide, Informations, Arrivées, À propos, Carte et Journal des visites |
| 24/12/2026 |            | 1.15.298 | Lot 1.15.298 : plus de rayures bleues sur le sol vu de loin, mer à sa vraie hauteur |
| 24/12/2026 |            | 1.15.299 | Lot 1.15.299 : documents : mise à jour de la démo, zones décalées après une reconversion |
| 24/12/2026 |            | 1.15.300 | Lot 1.15.300 : `oars2site.py --html-arg=--update` recale les zones posées à la main sur le nouveau modèle |
| 24/12/2026 |            | 1.15.301 | Lot 1.15.301 : carte des mondes : en-tête réduit, catégories et lettres repliées, rien d'écrit sur une région vide |
| 24/12/2026 |            | 1.15.302 | Lot 1.15.302 : carte des mondes : heure de la dernière arrivée dans la bulle des régions occupées |
| 24/12/2026 |            | 1.15.303 | Lot 1.15.303 : carte des mondes : la catégorie « Boutique (boîtes fermées) » est expliquée |
| 24/12/2026 |            | 1.15.304 | Lot 1.15.304 : régions en tuiles : plus de tuiles déchargées et rechargées en boucle (feuillages lointains qui clignotaient) |
| 24/12/2026 |            | 1.16.0 | Publication 1.16.0 : réunit les lots 1.15.1 à 1.15.304 (vie des régions OpenSim, objets partagés, Retour et Lieux, spectacles, compression, carte) |
| 24/12/2026 |            | 1.16.1 | Lot 1.16.1 : transparences : murs pleins et feuillages marqués transparents rendus comme il faut, vitres triées de la plus loin à la plus proche |
| 24/12/2026 |            | 1.16.2 | Lot 1.16.2 : découpage automatique : une région en un seul GLB le reste, seuils relevés |
| 24/12/2026 |            | 1.16.3 | Lot 1.16.3 : plus de pointes sur les palissades et autres sculptures à la carte abîmée |
| 24/12/2026 |            | 1.16.4 | Lot 1.16.4 : vue d'ensemble des régions en tuiles : arbres, sol en couleurs, plus d'objets |
| 24/12/2026 |            | 1.16.5 | Lot 1.16.5 : Rendre ouvrable : une porte sans script s'ouvre au clic et arrête l'avatar |
| 24/12/2026 |            | 1.16.6 | Lot 1.16.6 : bruit des portes : sons des scripts de l'OAR, bruit ordinaire quand le son manque |
| 24/12/2026 |            | 1.16.7 | Lot 1.16.7 : bruit de porte ordinaire : de vrais enregistrements |
| 24/12/2026 |            | 1.16.8 | Lot 1.16.8 : portes des OAR écrites dans le GLB |
| 25/12/2026 |            | 1.16.9 | Lot 1.16.9 : bruit de porte ordinaire choisi à l'oreille |
| 25/12/2026 |            | 1.16.10 | Lot 1.16.10 : s'asseoir, places assises des OAR |
| 25/12/2026 |            | 1.16.11 | Lot 1.16.11 : liste de ce que la conversion laisse de côté |
| 25/12/2026 |            | 1.16.12 | Lot 1.16.12 : liste de ce qui est laissé : menus et objets qui réagissent au clic |
| 25/12/2026 |            | 1.16.13 | Lot 1.16.13 : liste de tous les scripts et de ce que la page reprend ; régions refusées par la compression |
| 25/12/2026 |            | 1.16.14 | Lot 1.16.14 : sièges à la bonne hauteur ; liens qui montrent un objet ; pièces partagées |
| 25/12/2026 |            | 1.16.15 | Lot 1.16.15 : objets en altitude et autour de la région gardés ; `--missing-objects` ; liste des scripts sans paramètre |
| 25/12/2026 |            | 1.16.16 | Lot 1.16.16 : lampes et sièges-téléporteurs au clic ; `--lights-only` |
| 25/12/2026 |            | 1.16.17 | Lot 1.16.17 : téléporteurs vers les plates-formes en altitude |
| 25/12/2026 |            | 1.16.18 | Lot 1.16.18 : la tuile devant l'avatar se charge même si le budget est plein |
| 25/12/2026 |            | 1.16.19 | Lot 1.16.19 : `tools/portes_ouvertes.py`, liste des portes enregistrées ouvertes |
| 25/12/2026 |            | 1.16.20 | Lot 1.16.20 : bruit et gond des portes, tuiles chargées d'avance, porte au contact ; `tools/portes_ouvertes.py` retiré |
| 25/12/2026 |            | 1.16.21 | Lot 1.16.21 : réglage « Décor détaillé », premier plan détaillé en vue globale |
| 25/12/2026 |            | 1.16.22 | Lot 1.16.22 : vue d'ensemble : fleurs et feuillages non étirés |
| 25/12/2026 |            | 1.16.23 | Lot 1.16.23 : vue d'ensemble : chaque forme écrite une seule fois, couleurs des feuillages de loin |
| 25/12/2026 |            | 1.16.24 | Lot 1.16.24 : vue d'ensemble : l'eau animée n'est plus en écailles |
| 25/12/2026 |            | 1.16.25 | Lot 1.16.25 : panneaux de téléportation des OAR dans la fenêtre Arrivées, téléporteurs à script |
| 25/12/2026 |            | 1.16.26 | Lot 1.16.26 : arrivées : noms des boutons numérotés, destinations dans le vide écartées, fenêtres réglables en hauteur |
| 25/12/2026 |            | 1.16.27 | Lot 1.16.27 : téléporteurs : plancher exigé sous l'arrivée, vieilles places assises et sièges écartés, panneaux inclinés |
| 25/12/2026 |            | 1.16.28 | Lot 1.16.28 : arrivées des panneaux vérifiées par la page, avec le vrai décor |
| 26/12/2026 |            | 1.16.29 | Lot 1.16.29 : panneaux de téléportation gardés à la conversion, images aux coordonnées invalides |
| 26/12/2026 |            | 1.16.30 | Lot 1.16.30 : véhicules de l'OAR (vitesses, place, moteur), conducteur assis et visible |
| 26/12/2026 |            | 1.16.31 | Lot 1.16.31 : conducteur sur l'assise du véhicule, moteurs entendus par tous |
| 26/12/2026 |            | 1.16.32 | Lot 1.16.32 : un véhicule exporté garde ses réglages et ses bruits |
| 26/12/2026 |            | 1.16.33 | Lot 1.16.33 : sous-marins, teinte des objets gardée à l'export |
| 26/12/2026 |            | 1.16.34 | Lot 1.16.34 : lacs posés en objets comptés comme de l'eau |
| 26/12/2026 |            | 1.16.35 | Lot 1.16.35 : véhicule bloqué remis au rapport 1, attente visible pendant un export |
| 26/12/2026 |            | 1.16.36 | Lot 1.16.36 : objets dont un script change l'image (écrans, tapis, tableaux) |
| 26/12/2026 |            | 1.16.37 | Lot 1.16.37 : fond blanc des photos de tapis rendu transparent |
| 26/12/2026 |            | 1.16.38 | Lot 1.16.38 : fond blanc retiré aussi autour des tapis de couloir |
| 26/12/2026 |            | 1.16.39 | Lot 1.16.39 : cartouche « Affichage » (repères à travers les murs, cases d'affichage, écran propre) ; Qualité et Affichage déplaçables et redimensionnables |
| 26/12/2026 |            | 1.16.40 | Lot 1.16.40 : lampes commandées par un interrupteur dans un autre objet ; libellé « Retour automatique » de l'écran propre |
| 27/12/2026 |            | 1.16.41 | Lot 1.16.41 : feux, fumées et fontaines qu'un clic allume et éteint (flammes, son, lumière) |
| 27/12/2026 |            | 1.16.42 | Lot 1.16.42 : flammes dessinées éteintes avec le feu, clic sur le pied des chandeliers, lumières OpenSim à 20 % par défaut, reflets métalliques dans Affichage |
| 27/12/2026 |            | 1.16.43 | Lot 1.16.43 : GLB importés compressés selon la case de Réglages, limite de 50 Mo comptée après compression |
| 27/12/2026 |            | 1.16.44 | Lot 1.16.44 : son lié au feu, sons d'ambiance coupés au clic, repères Sons et Zones cliquables, bouton « tous les feux » |
| 27/12/2026 |            | 1.16.45 | Lot 1.16.45 : tous les feux s'éteignent d'un clic, même sans script ; zones cliquables : feux, fontaines, images |
| 27/12/2026 |            | 1.16.46 | Lot 1.16.46 : clic long sur son avatar assis ou au volant : tourner, déplacer, monter, s'allonger ; réglage retenu |
| 27/12/2026 |            | 1.16.47 | Lot 1.16.47 : clic long sur un repère : S'approcher ; case Tous et distance ; sons effacés par le créateur et exportés ; hauteur des vagues |
| 27/12/2026 |            | 1.16.48 | Lot 1.16.48 : s'asseoir sur tous les objets |
| 27/12/2026 |            | 1.16.49 | Lot 1.16.49 : objets rendus pilotables par le créateur, bruits de moteur ; serveur de présence à remplacer |
| 27/12/2026 |            | 1.16.50 | Lot 1.16.50 : bruits de moteur audibles |
| 27/12/2026 |            | 1.16.51 | Lot 1.16.51 : bruit pour les véhicules muets, avatar incliné ; serveur de présence à remplacer |
| 27/12/2026 |            | 1.16.52 | Lot 1.16.52 : particules et lampes suivent leur objet |
| 27/12/2026 |            | 1.16.53 | Lot 1.16.53 : vrais enregistrements de moteurs, genres moto et hélicoptère ; serveur de présence à remplacer |
| 27/12/2026 |            | 1.16.54 | Lot 1.16.54 : portières de voiture, portes au degré, orbite autour du point cliqué ; serveur de présence à remplacer |
| 27/12/2026 |            | 1.16.55 | Lot 1.16.55 : les portes réglées survivent à tous les exports et à l'import |
| 27/12/2026 |            | 1.16.56 | Lot 1.16.56 : partie effacée absente des exports, avant du véhicule au degré, retour de Blender |
| 27/12/2026 |            | 1.16.57 | Lot 1.16.57 : bouton « tous les feux » pour tout visiteur |
| 27/12/2026 |            | 1.16.58 | Lot 1.16.58 : avant d'un véhicule d'après la symétrie de l'objet |
| 28/12/2026 |            | 1.16.59 | Lot 1.16.59 : import conduisible en tuiles, J sur l'objet choisi, fenêtre des réglages |
| 28/12/2026 |            | 1.16.60 | Lot 1.16.60 : assistant IA de la page d'accueil, le programme |
| 28/12/2026 |            | 1.16.61 | Lot 1.16.61 : assistant IA : réponses complètes, régions du site seulement |
| 28/12/2026 |            | 1.16.62 | Lot 1.16.62 : assistant IA : documents dans la langue de la question |
| 28/12/2026 |            | 1.16.63 | Lot 1.16.63 : assistant IA : adresses de la démo et du téléchargement |
| 28/12/2026 |            | 1.16.64 | Lot 1.16.64 : assistant IA : quatre documents de plus |
| 28/12/2026 |            | 1.16.65 | Lot 1.16.65 : assistant IA : OpenRouter gratuit, raisons des échecs |
| 28/12/2026 |            | 1.16.66 | Lot 1.16.66 : huit procédures simples de plus, index |
| 28/12/2026 |            | 1.16.67 | Lot 1.16.67 : assistant IA : relance dans la même fenêtre, mode d'emploi |
| 28/12/2026 |            | 1.16.68 | Lot 1.16.68 : assistant IA : exemples JSON et commandes lus, zone écrite à la main |
| 28/12/2026 |            | 1.16.69 | Lot 1.16.69 : avatar personnel, un GLB gardé par le visiteur, vu de lui seul |
| 28/12/2026 |            | 1.16.70 | Lot 1.16.70 : avatar personnel : sens de l'avatar, pose de vol |
| 28/12/2026 |            | 1.16.71 | Lot 1.16.71 : avatar personnel vu par les autres visiteurs (serveur de présence à remplacer) |
| 28/12/2026 |            | 1.16.72 | Lot 1.16.72 : une femme et un homme dans le choix des avatars (dossier avatars) |
| 28/12/2026 |            | 1.16.73 | Lot 1.16.73 : démarches féminine et catwalk, avatars triés masculin / féminin |
| 28/12/2026 |            | 1.16.74 | Lot 1.16.74 : marche captée pour la femme, taille libre des avatars, avatars « autre » (renard) |
| 28/12/2026 |            | 1.16.75 | Lot 1.16.75 : le choix féminin donne marche, course et repos captés à tout avatar à squelette humain |
| 29/12/2026 |            | 1.16.76 | Lot 1.16.76 : nouvelle marche féminine, symétrique et plus ample |
| 29/12/2026 |            | 1.16.77 | Lot 1.16.77 : orbe de danse et objets qui font danser, dix danses ; marche féminine plus lente |
| 29/12/2026 |            | 1.16.78 | Lot 1.16.78 : marche féminine, bras dégagés du corps |
| 29/12/2026 |            | 1.16.79 | Lot 1.16.79 : marche souple au choix pour l'homme ; orbe de danse posable par le DJ |
| 29/12/2026 |            | 1.16.80 | Lot 1.16.80 : bras dégagés selon la carrure et les vêtements de chaque avatar |
| 29/12/2026 |            | 1.16.81 | Lot 1.16.81 : assise au milieu du siège ; Alt + clic centre la vue sur un point ; pseudos cachés au choix ; orbe dans la fenêtre DJ |
| 29/12/2026 |            | 1.16.82 | Lot 1.16.82 : mode passe-muraille ; orbe de danse à bascule, plus gardée d'office |
| 29/12/2026 |            | 1.16.83 | Lot 1.16.83 : passe-muraille sans changement d'image, étiquette du mode |
| 29/12/2026 |            | 1.16.84 | Lot 1.16.84 : boutons rangés dans un menu |
| 29/12/2026 |            | 1.16.85 | Lot 1.16.85 : avatars proposés, danses et orbe dans la page autonome |
| 29/12/2026 |            | 1.16.86 | Lot 1.16.86 : documents : région en un seul fichier, avatars, danse, passe-muraille, Menu |
| 29/12/2026 |            | 1.16.87 | Lot 1.16.87 : assistant IA : carte des mondes, créateurs, descriptions, visiteurs du moment |
| 29/12/2026 |            | 1.16.88 | Lot 1.16.88 : régler une lampe depuis la page (allumée, couleur, force, portée), partagé, exporté |
| 29/12/2026 |            | 1.16.89 | Lot 1.16.89 : faire éclairer un objet ; un DJ actif bloque les modifications des visiteurs |
| 30/12/2026 |            | 1.16.90 | Lot 1.16.90 : sauvegarde perso, enregistrer ses modifications sur son disque, les restaurer dans une page sans serveur |
| 30/12/2026 |            | 1.16.91 | Lot 1.16.91 : assistant IA : noms mal écrits, régions en ligne, suite de conversation |
| 30/12/2026 |            | 1.16.92 | Lot 1.16.92 : assistant IA : questions générales, réponse signalée |
| 30/12/2026 |            | 1.16.93 | Lot 1.16.93 : assistant IA : fiche du visiteur : Web_3d, OpenSim, hypergrid |
| 30/12/2026 |            | 1.16.94 | Lot 1.16.94 : sauvegarde perso, versions partagées : restaurer dans une région en ligne, chacun choisit ce qu'il affiche |
| 30/12/2026 |            | 1.16.95 | Lot 1.16.95 : `RESSOURCES_GLB.md`, sites de ressources 3D ; assistant IA : mention « réponse générale » corrigée |
| 30/12/2026 |            | 1.16.96 | Lot 1.16.96 : Orbia, le guide IA, première partie : la sphère, sa clé, ses comptes |
| 30/12/2026 |            | 1.16.97 | Lot 1.16.97 : assistant IA : un document court est lu en entier |
| 30/12/2026 |            | 1.16.98 | Lot 1.16.98 : Orbia parle : `orbia.py` |
| 30/12/2026 |            | 1.16.99 | Lot 1.16.99 : Orbia : à hauteur de tête, et elle palpite |
| 30/12/2026 |            | 1.16.100 | Lot 1.16.100 : messages de 500 caractères, bulles entières ; Orbia comprend qu'on la congédie |
| 30/12/2026 |            | 1.16.101 | Lot 1.16.101 : ronds des sons cachés, Orbia se relance seule |
| 30/12/2026 |            | 1.16.102 | Lot 1.16.102 : Orbia : poser un objet, et ce que chaque région permet |
| 30/12/2026 |            | 1.16.103 | Lot 1.16.103 : documents : annexe du manuel, chat, `REPRISE.md` |
| 30/12/2026 |            | 1.16.104 | Lot 1.16.104 : aperçu des tuiles : couleurs justes |
| 30/12/2026 |            | 1.17.0 | Publication 1.17.0 : réunit les lots 1.16.1 à 1.16.104 (avatars, danse, véhicules, lampes et feux au clic, Versions, guide IA) |
| 30/12/2026 |            | 1.17.1 | Lot 1.17.1 : README : lampes, feux, véhicules, Versions |
| 30/12/2026 |            | 1.17.2 | Lot 1.17.2 : refaire l'aperçu des régions en tuiles sans les reconvertir |
| 30/12/2026 |            | 1.17.3 | Lot 1.17.3 : vraies images dans l'aperçu des régions en tuiles |
| 30/12/2026 |            | 1.17.4 | Lot 1.17.4 : objets PBR, matière gardée à l'export, reflets à l'import |
| 30/12/2026 |            | 1.17.5 | Lot 1.17.5 : Orbia, une boule propre au site, qui tourne sur elle-même |
| 30/12/2026 |            | 1.17.6 | Lot 1.17.6 : Orbia, plus haute, et réponses sur les zones |
| 31/12/2026 |            | 1.17.7 | Lot 1.17.7 : pseudo déjà pris : une fenêtre pour en choisir un autre |
| 31/12/2026 |            | 1.17.8 | Lot 1.17.8 : Orbia se souvient, de face, touche r |
| 31/12/2026 |            | 1.17.9 | Lot 1.17.9 : Orbia donne sa version ; test des empreintes réparé |
| 31/12/2026 |            | 1.17.10 | Lot 1.17.10 : régie du DJ dans une fenêtre, `tools/regie_gui.py` |
| 31/12/2026 |            | 1.17.11 | Lot 1.17.11 : déplacer les zones dans la page et les enregistrer |
| 31/12/2026 |            | 1.17.12 | Lot 1.17.12 : ajouter, régler, copier et supprimer les zones dans la page ; « Amener tout devant moi » |
| 31/12/2026 |            | 1.17.13 | Lot 1.17.13 : poser une sauvegarde dans la région, vue de tous ; plusieurs petits imports arrivent tous |
| 31/12/2026 |            | 1.17.14 | Lot 1.17.14 : « Orbia, oublie-moi » : elle ne s'approche plus ; le journal reste entier |
| 31/12/2026 |            | 1.17.15 | Lot 1.17.15 : Orbia répond dans la langue et l'alphabet de la question, et sait dire quelles régions elle connaît |
| 31/12/2026 |            | 1.17.16 | Lot 1.17.16 : région privée : un mot de passe à l'entrée, changé depuis la page |
| 31/12/2026 |            | 1.17.17 | Lot 1.17.17 : Orbia répond aussi hors de Web_3d, et sait toujours ce que contient la carte |
| 31/12/2026 |            | 1.17.18 | Lot 1.17.18 : poser des images du PC dans la région, copiées dans `medias` |
| 01/01/2027 |            | 1.17.19 | Lot 1.17.19 : balayage des projecteurs et scènes du DJ réglés dans la page |
| 01/01/2027 |            | 1.17.20 | Lot 1.17.20 : la mer réglée dans la page, et un vrai trou dans l'eau |
| 01/01/2027 |            | 1.17.21 | Lot 1.17.21 : plusieurs trous dans l'eau, plusieurs zones calmes |
| 01/01/2027 |            | 1.17.22 | Lot 1.17.22 : tutoriel du DJ à jour (projecteurs, balayages et scènes dans la page) |
| 01/01/2027 |            | 1.17.23 | Lot 1.17.23 : projecteurs réglés en direct par le DJ : couleur, force, balayage |
| 01/01/2027 |            | 1.17.24 | Lot 1.17.24 : Orbia donne le lien d'une région, adresses cliquables dans le chat, carte des mondes partout |
| 01/01/2027 |            | 1.17.25 | Lot 1.17.25 : poser depuis la fenêtre DJ ce que le DJ commande, « Voir » un objet modifié |
| 01/01/2027 |            | 1.17.26 | Lot 1.17.26 : couleur, force et balayage dans les scènes du DJ et dans la régie |
| 01/01/2027 |            | 1.17.27 | Lot 1.17.27 : huit projecteurs à la fois, curseur et rendu léger |
| 01/01/2027 |            | 1.17.28 | Lot 1.17.28 : l'assistant de la page d'accueil suit la conversation et donne le lien, comme Orbia |
| 01/01/2027 |            | 1.17.29 | Lot 1.17.29 : documents à jour (lots 1.17.2 à 1.17.28) |
| 01/01/2027 |            | 1.17.30 | Lot 1.17.30 : faisceaux visibles des projecteurs |
| 01/01/2027 |            | 1.17.31 | Lot 1.17.31 : les murs arrêtent projecteurs et faisceaux, face éclairée, fenêtre « Lumières… » |
| 01/01/2027 |            | 1.17.32 | Lot 1.17.32 : halo d'un projecteur qui vise la caméra, écran du DJ éteint à l'arrêt |
| 01/01/2027 |            | 1.17.33 | Lot 1.17.33 : spectacle dans la salle de concert, essai du DJ pour soi seul (`djSolo`), radio coupée qui ne fait plus taire la musique |
| 01/01/2027 |            | 1.17.34 | Lot 1.17.34 : jour imposé à tous, fenêtre touchée devant les autres, radio lente annoncée |
| 01/01/2027 |            | 1.17.35 | Lot 1.17.35 : mode démonstration du DJ, radio qui part sans attendre l'image, un bouton par musique et par écran, trois morceaux dans la salle de concert |
| 01/01/2027 |            | 1.17.36 | Lot 1.17.36 : le live s'entend chez tous ceux de la zone, fenêtre DJ plus claire, rayon des zones calmes là où l'eau est plate |
| 02/01/2027 |            | 1.17.37 | Lot 1.17.37 : « he » dans les textes anglais, essai de la mer, actions GitHub |
| 02/01/2027 |            | 1.17.38 | Lot 1.17.38 : réponse de l'assistant sur la musique, suite de tests GitHub en quatre parts |
| 02/01/2027 |            | 1.17.39 | Lot 1.17.39 : boules de pose, danser sans orbe, carte de l'assistant affichée, lien vers les ressources 3D |
| 02/01/2027 |            | 1.17.40 | Lot 1.17.40 : sons des lecteurs sans minuterie, `--sounds-only` |
| 02/01/2027 |            | 1.17.41 | Lot 1.17.41 : bulle des objets devant les fenêtres, tests remis à niveau |

## Commandes utiles

- Voir l'historique : `git log --oneline --decorate`
- Voir ce qui a changé dans une version : `git show v16 --stat`
- Retrouver les sources d'une version : `git switch --detach v14` (puis `git switch main` pour revenir)
- Comparer deux versions : `git diff v16 v17 --stat`
