# web_3d

[English](README.md) | Français

[![Promenade sur la plage de PalmIsland, dans une page web](docs/images/PalmIsland_demo.gif)](https://klaatou.github.io/Web_3d_demo/)

*Région de démonstration PalmIsland (source : [Outworldz](https://www.outworldz.com/cgi/freesculpts.plx?q=OAR-)) : promenade dans une page web, sans installation.*

**[Essayer la démo en ligne](https://klaatou.github.io/Web_3d_demo/)** : six régions reliées par des portails, et la carte des mondes (Avec serveur de présence). Dernière venue : **[Salle de concert](https://klaatou.github.io/Web_3d_demo/index.html?region=concert/concert#spawn=default)**, la salle du paquet `salle-concert.zip` : une scène, une console DJ qui joue 53 radios (chacune avec sa pochette, son lien et sa description) et six grands tableaux. Avant elle : **[Sandbox_BMoG](https://klaatou.github.io/Web_3d_demo/index.html?region=Sandbox_BMoG/Sandbox_BMoG#spawn=default)**, une région de la grille OpenSim BloodMoon Pack (merci à Vlad, son propriétaire), pour montrer les matériaux PBR d'OpenSim 0.9.3 et leur nouvel éclairage ; un cercle au centre ouvre un lien `hop://` vers la même région dans la grille.

**À voir en grandeur réelle : [web3dgrid.com](https://web3dgrid.com/)**, le site de l'auteur : ses régions OpenSim issues des OAR disponibles sur le Web, à visiter depuis une seule [carte des mondes](https://web3dgrid.com/carte.html).

**Une région entière dans un seul fichier** : web_3d peut mettre toute une région OpenSim dans un fichier `.html`. Un double clic, et vous vous promenez dedans : rien à installer, ni site, ni réseau. Pour en faire un : « Par où commencer ? », point 2.

**Questions, aide, nouvelles : [rejoindre le serveur Discord](https://discord.gg/BDG9r5gXwr).**

**web_3d** transforme une région d'un monde virtuel **OpenSim** (sauvegarde **OAR**) en une page web que l'on parcourt à pied, sans installation côté visiteur : l'OAR devient un modèle **glTF** (`.glb`), que la page web_3d (`index.html`) affiche avec **three.js** dans un navigateur ordinaire. L'interface de la page, du viewer et des outils existe en **français**, en **anglais**, en **italien**, en **allemand** et en **espagnol** (voir « Langue » plus bas).

**Trois mots** : une **OAR** est le fichier de sauvegarde d'une région OpenSim ; un **GLB** est un modèle 3D en un seul fichier `.glb`, que la page web_3d affiche dans un navigateur ordinaire ; les **tuiles** sont les morceaux dans lesquels on découpe une région énorme, chargés et déchargés autour de l'avatar pendant la marche.

## Ce que l'on peut faire

- **Marcher, courir, sauter et voler** dans la région : vue à la première personne, à la troisième ou caméra libre, avec collisions ; commandes à l'écran et mode tactile pour téléphones et tablettes (voir « Touches principales »).
- **Visiter une région énorme** : elle est découpée en tuiles qui se chargent autour de l'avatar (voir « Régions en tuiles »).
- **Retrouver la vie d'OpenSim** : lumières (de nuit aussi), flammes et textures animées, particules, objets qui tournent ou se déplacent, sons d'ambiance, portes et tiroirs qui s'ouvrent, textes flottants, prims souples ; d'un clic, pour tous, lampes et feux s'éteignent et se rallument, les panneaux de téléportation vous emmènent ; écrans et tableaux changent d'image, les véhicules se conduisent ; chaque animation lourde se coupe dans les Réglages.
- **Choisir son avatar** : une femme, un homme, un renard ou des formes simples, à la taille voulue ; ou **son propre avatar**, un fichier GLB ou VRM, vu aussi par les autres visiteurs (manuel § 7.69).
- **S'asseoir, conduire, danser** : sur les sièges et dans les véhicules de la région ; un clic sur une orbe de danse lance l'une des dix danses. Un mur gêne ? **Passe-muraille** laisse passer à travers.
- **Revenir en arrière** : Retour arrière ramène à l'endroit d'avant le dernier saut, même dans une autre région ou sur un autre site ; la fenêtre **Lieux** garde tous les endroits visités.
- **Déplacer, effacer, importer des objets, régler une lampe** depuis la page, sous les yeux des autres visiteurs ; le créateur choisit ce qui est gardé et peut l'interdire. La fenêtre **Versions** enregistre vos changements sur votre disque et les restaure (manuel § 7.76).
- **Placer des zones** dans le modèle : points d'arrivée, portails vers une autre région, panneaux, liens web, commandes Home Assistant, **images sur les murs** (JPEG, PNG, GIF animé, ou **diaporama** d'un dossier d'images ; une image peut aussi servir de portail, de radio, de musique ou de commande) **radio** (un ou plusieurs flux Icecast / SHOUTcast joués à portée en promenade, chacun avec sa pochette, son lien, sa description et son volume), **musique** (les fichiers son d'un dossier, joués en boucle à portée), **écrans vidéo** sur un mur (un fichier ou un dossier, son à portée) **liens en fenêtre flottante** (le mini lecteur : une page web ou YouTube, sans quitter la région) et **modèles 3D** posés à part (un fichier `.glb`, par exemple un poste de radio sur une zone radio).
- **Être plusieurs** : voir les autres visiteurs, discuter par écrit ou **à la voix** (la touche X pour parler ; mode orateur, voix privée), avec le serveur de présence facultatif ; les créateurs d'une région peuvent éjecter ou bannir depuis la page (voir « Serveur de présence »).
- **Relier plusieurs régions** par une carte des mondes (`carte.html`) : une fiche par région, qui y mène (voir « Carte des mondes »).
- **Tout régler** dans le viewer (`glb-viewer.html` : mer, caméra, promenade, zones, fiche de région), ou directement dans les fichiers JSON (`NOM.config.json`, `NOM.zones.json`), qu'une page avec coquille relit à chaque F5.

## Par où commencer ? (30 secondes)

**1. Juste essayer** (rien à installer côté visiteur)  
→ [Démo en ligne](https://klaatou.github.io/Web_3d_demo/)

**2. Mettre ma région dans un seul fichier, à garder ou à envoyer**  
→ Ouvre `dist/glb-viewer.html` de ce dépôt dans ton navigateur  
→ Charge ton fichier `.glb`, puis clique **Exporter HTML autonome**  
→ Double-clique sur le `.html` obtenu : tu te promènes dans ta région

**3. Mettre ma propre région en ligne le plus simplement possible**  
→ Télécharge le paquet **region-simple.zip** sur la [page des versions](https://github.com/Klaatou/Web_3d/releases/latest)  
→ Mets ton fichier `.glb` à la place de `site/region.glb`  
→ Lance `lancer-region.bat` (Windows) / `.command` (macOS) / `.sh` (Linux)

**4. Convertir mon OAR OpenSim en GLB**  
→ Voir `docs/fr/GUIDE.md` § 1.2 (nécessite convoar : sous Windows, ou sous Linux avec Mono)

**5. Aller plus loin** (plusieurs régions, carte, présence, tuiles, zones…)  
→ Commencer par `docs/fr/GUIDE.md`  
→ Puis `docs/fr/INDEX.md` pour trouver exactement ce dont tu as besoin

## Deux sortes de page

- **Page autonome** : un seul fichier `.html` qui contient tout, modèle compris. On peut l'envoyer ou la donner à n'importe qui : elle s'ouvre d'un double clic, dans un navigateur, sans serveur web ni autre fichier, avec les avatars, les danses, les portes, les lumières et les véhicules. Limites, quand elle est ouverte depuis le disque : pas de zones image, de modèles posés à part ni de listes de musique (ils demandent un hébergement web) ; et une région en tuiles n'a pas d'export autonome. Tableau complet des différences : manuel § 6.19.
- **Page avec coquille** : une page commune `index.html` (la coquille) affiche toutes les régions du site ; chaque région garde ses fichiers à côté (`NOM.glb`, `NOM.config.json`, `NOM.zones.json`). Elle doit être servie en http/https : c'est la forme à publier, et celle à choisir pour plusieurs régions, la carte et le serveur de présence (voir « Un site : une coquille, un dossier par région » et « Mode modulaire et coquille commune » plus bas).

**Ce qui demande un serveur** : seul le serveur de présence demande autre chose qu'un hébergement web de base (c'est un programme Python, avec le paquet `websockets`, qui doit tourner sur un serveur). La page, la carte, les images et les zones sont de simples fichiers que n'importe quel hébergement web de base peut servir (la démo est sur GitHub Pages) ; seule une zone Home Assistant appelle votre propre Home Assistant.

## Comment ça marche

![Comment ça marche : une OAR devient un GLB, éventuellement découpé en tuiles ; le viewer ou glb2html.py fabrique la page web ; le serveur de présence est facultatif et à part](docs/images/fonctionnement.fr.svg)

`oar2glb.py` demande le convertisseur externe `convoar.exe` (voir plus bas). convoar ne reprend pas les matériaux PBR : `oar2glb.py` les lit lui-même dans l'OAR et les applique au GLB (manuel, § 3.10). Le viewer règle les réglages et les zones et exporte la page (région en tuiles : seulement les zones, avec la ligne de commande à lancer) ; `glb2html.py` fait le même travail en ligne de commande et est indispensable pour les régions en tuiles. Le serveur de présence ne fait pas partie de la page : c'est la page qui s'y connecte.

![Matériaux PBR d'OpenSim 0.9.3 dans la page : sphères avec reliefs, métal et reflets](docs/images/pbr.jpg)

*Matériaux PBR d'OpenSim 0.9.3 (reliefs, métal, reflets) dans la page, après conversion par `oar2glb.py`. Région de test : la sandbox de la grille [BloodMoon Pack](https://bloodmoonpack.com/grid/). Merci à son propriétaire, Vlad.*

## Paquets prêts à l'emploi

Sans lire toute la documentation, trois paquets sont à télécharger sur la [page des versions](https://github.com/Klaatou/Web_3d/releases/latest) :

- **`region-simple.zip`** : votre région OpenSim (un fichier GLB) dans un navigateur. On met son GLB sous `site/region.glb` ; `renommer-region.bat` change le nom ; `site/readme.html` explique les réglages et comment obtenir un GLB depuis un OAR.
- **`galerie-photos.zip`** : une galerie de 30 photos en 3D. On remplace les images de `site/medias/` (`1.jpg` à `30.jpg`) ; `site/galerie.html` documente tout, `renommer-galerie.bat` change le nom.
- **`salle-concert.zip`** : une salle de concert en 3D : une scène, un écran géant, douze projecteurs, dix scènes de spectacle à jouer d'un clic, une console DJ et 53 radios. On remplace les images de `site/medias/` ; `site/readme.html` documente tout, `renommer-concert.bat` change le nom.

![La salle de concert du paquet salle-concert.zip : une scène avec sa console DJ, de grands tableaux et des gradins](docs/images/salle_concert.jpg)

*La salle de concert de `salle-concert.zip`, vue en promenade : la scène, la console DJ et les grands tableaux.*

**Ce que contient un paquet** :

- `site/` : tout ce qui se publie. Pour mettre la région en ligne, copiez le **contenu** de ce dossier sur un hébergement web.
- `presence/` : le serveur de présence, facultatif : un programme à faire tourner sur un serveur, **pas** une page. Ne le téléversez pas sur un hébergement web.
- les lanceurs `lancer-region.*` (`lancer-galerie.*` pour la galerie) et les scripts de renommage `renommer-*` : des outils pour votre propre ordinateur, jamais publiés. **`.bat` sous Windows, `.sh` sous Linux, `.command` sous macOS.**

**Deux choses séparées** :

1. *L'essayer sur votre ordinateur* : sous Windows, double-cliquez sur le `.bat` ; sous macOS, double-cliquez sur le `.command` (la première fois : clic droit, Ouvrir) ; sous Linux, tapez `sh lancer-region.sh` dans un terminal (Linux et macOS demandent Python 3.7 ou plus). Le lanceur démarre un petit serveur web local : gardez sa fenêtre ouverte pendant que vous regardez. Double-cliquer sur `site/index.html` ne marche pas : un message demande un serveur web.
2. *Publier* : copiez le contenu de `site/` sur un hébergement web. C'est une autre façon de montrer votre région, pas une étape suivante : le lanceur sert seulement à l'essayer chez soi.

**Vous avez déjà l'un de ces paquets ?** Ne dézippez pas le nouveau zip par-dessus votre dossier : il écraserait votre configuration, vos zones et vos images. Dézippez-le à part, puis copiez `index.html` et `carte.html` (toujours), et `aide.html` (l'aide des visiteurs, avec la ligne de crédit et les nouveaux textes d'aide) seulement si vous ne l'avez pas adapté ; si vous l'avez adapté, gardez le vôtre (`PROCEDURES_SIMPLES.md` § 10).

Un testeur, [NightshadeCeres](https://opensimworld.com/user/NightshadeCeres), a essayé le lanceur macOS (macOS Ventura 13.7.8, Firefox 159.0.1) avec `region-simple.zip` : la région s'affiche. Les sources sont dans `paquets/` ; `python fabriquer_paquets.py` refait les zips (`docs/fr/PROCEDURES.md` § 12, ou `docs/en/PROCEDURES.md` en anglais). **Ne prenez pas « Download ZIP » sur la page du dépôt** : c'est le code source, sans `index.html` ni `lib/` ; les lanceurs le disent.

Les manuels sont en français dans `docs/fr/` (`INDEX.md` pour s'y retrouver, `GUIDE.md` pour commencer, `MANUEL.md`, `PROCEDURES.md`, `REFERENCE_JSON.md`, `HISTORIQUE.md`) et en anglais dans `docs/en/`. Toutes les options de chaque outil, en français et en anglais : [`docs/REFERENCE_OPTIONS.md`](docs/REFERENCE_OPTIONS.md) ; `python glb2html.py --help` (et de même pour les autres outils) les affiche.

## Fichiers fabriqués

| Fichier fabriqué                         | Rôle                                                                                                                                                                                                                                                                      |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `glb-viewer.html`                        | Page de réglages et d'export : on charge un `.glb` (ou le dossier d'une région en tuiles), on règle la mer, le trou, la caméra, la promenade, les zones et la fiche de région, puis on exporte (région en tuiles : seulement les zones : le viewer exporte `NOM.zones.json` et écrit la ligne de commande `glb2html.py` à lancer). |
| `glb2html.py`                            | Le même travail en ligne de commande (hors ligne, sans navigateur) : page unique, page modulaire ou coquille commune, régions en tuiles, `--update` pour mettre à jour une région publiée, `--scan-sites` pour la carte d'un site entier.                                 |
| `index.html`                             | La coquille commune, prête à copier à la racine d'un site.                                                                                                                                                                                                          |
| `carte.html`                             | La page de la carte des mondes, identique pour tous les sites : elle lit `regions.json` à côté d'elle.                                                                                                                                                              |
| `presence_server.py`                     | Serveur WebSocket de présence, chat, modération, compteurs de visiteurs et journal des visites.                                                                                                                                                                           |
| `oar2glb.py` ¹                           | Convertit une sauvegarde OpenSim (`.oar`) en `.glb` (convoar + réparation) ; `--terrain-only` ajoute le terrain complet des régions de plus de 256 m à un GLB existant ; applique les matériaux PBR de l'OAR (OpenSim 0.9.3).                                                                                                   |
| `glb2tiles.py` (+ `glb-stats.py` à côté) | Découpe un GLB énorme en tuiles autonomes (`X.tiles/*.glb` + `X.tiles.json`) et fabrique une vue d'ensemble légère `X.overview.glb` ; `--analyse` mesure et recommande sans rien écrire ; `--exclude` écarte les « boîtes de livraison » d'un catalogue.                  |
| `extraire_batiments.py`                  | Sort d'un OAR et de son GLB un GLB par groupe d'objets (maison, meuble, arbre...), recentré ; `--list` montre les groupes.                                                                                                                                                |
| `iar2oar.py`                             | Transforme une archive d'inventaire (IAR) en OAR minimal, pour la suite `oar2glb.py` puis `extraire_batiments.py`.                                                                                                                                                        |
| `oars2site.py`                           | Transforme un dossier d'OAR en site web complet, une région après l'autre (`oar2glb.py`, `glb2tiles.py`, `glb2html.py`, carte des mondes) ; voir `docs/fr/CONVERTIR_OARS.md`. |
| `diag_carte.py`                          | Diagnostique pourquoi la carte n'affiche pas les pseudos : interroge le serveur de présence avec et sans la clé et dit ce qui manque.                                                                                                                                     |
| `web3d_gui.py`                           | Ouvre les outils dans une fenêtre : liste des outils, aide de chaque option, commande, bouton de lancement ; `--shortcuts` crée des raccourcis Windows avec l'icône du projet. |
| `assistant_server.py`                    | Assistant IA facultatif de la page d'accueil : répond aux questions des visiteurs d'après la documentation, avec une IA locale ou en ligne ; voir `docs/fr/PROCEDURES_SIMPLES.md` § 28. |
| `orbia.py`                               | Orbia, le guide IA facultatif dans les régions : une boule dans un anneau doré, qui vient quand il y a quelqu'un et répond dans le chat, avec l'assistant ; voir `docs/fr/PROCEDURES_SIMPLES.md` § 34. |

¹ **Prérequis** :  **oar2glb.py** s'appuie sur le convertisseur externe **convoar.exe** \
  Déjà fourni dans ce dépôt, dans `dist/convoar/` (copie de https://github.com/Misterblue/convoar/tree/master/dist, Apache-2.0, voir `THIRD-PARTY.md`) \
  Sans convoar.exe, oar2glb.py ne peut pas effectuer la conversion OAR → GLB. Son emplacement s'indique avec `--convoar CHEMIN` (par défaut : la variable `CONVOAR`, sinon `convoar` du PATH, sinon `convoar/convoar.exe` ou `convoar.exe` à côté de `oar2glb.py`). Sous Linux, `oar2glb.py` lance convoar avec Mono (manuel, § 3.11).

## Fabriquer

**Les fichiers prêts à l'emploi sont déjà dans `dist/`** (viewer, générateur, serveur de présence, outils) : inutile de fabriquer pour les utiliser. `python build.py` ne sert que si tu modifies `src/` ou `tools/`.

Il faut Python 3.9 ou plus.

```
python build.py
```

Le résultat est dans `dist/`. Au premier lancement, three.js r160 est téléchargé dans `.cache/` (ou `python build.py --vendor DOSSIER` avec un paquet npm `three` déjà décompressé). Les fichiers de `dist/` sont versionnés et refaits par `python build.py`. La fabrication intègre les fichiers de langue (`src/i18n/*.json`) dans les pages et dans chaque outil Python : chaque outil de `dist/` est un fichier autonome.

## Utiliser

1. Ouvrir `dist/glb-viewer.html`, charger le `.glb`, régler, puis « Enregistrer dans un fichier » (section Réglages mémorisés) : on obtient `<nom>.reglages.json`.
2. Générer la page avec les mêmes réglages (une seule ligne) :

```
python glb2html.py "Region-final.glb" --settings --shared-shell --register regions.json -o "Region.html"
```

3. Lancer le serveur de présence : `python presence_server.py --log presence.log`.

Les étapes complètes (de l'OAR à la page, région en tuiles, mise à jour, zones, serveur de présence public, carte) sont dans `PROCEDURES.md`.

## Un site : une coquille, un dossier par région

Organisation conseillée (manuel § 6.2) : à la racine du site, une seule coquille `index.html` (copie de `dist/index.html`), le dossier `lib/`, `regions.json` et `carte.html` (copie de `dist/carte.html`) ; puis un dossier par région avec ses `NOM.glb` (ou ses tuiles), `NOM.config.json` et `NOM.zones.json`. Une région s'ouvre à `index.html?region=dossier/NOM`. Il faut servir le site en http/https (essai local : `python -m http.server`).

La même disposition, comme dans un explorateur de fichiers :

![Disposition d'un site présentée comme un explorateur de fichiers : la coquille, la carte, l'aide et les réglages à la racine, puis un dossier par région avec son modèle, ses réglages, ses zones et ses images](docs/images/site.fr.svg)

Une région s'ouvre à `index.html?region=dossier/NOM`.

- Mettre à jour une région après une nouvelle version : `python glb2html.py --update -o "SITE/dossier/NOM.html" --shared-shell "SITE/index.html"` (le chemin de la coquille de la racine évite d'écrire une coquille inutile dans le dossier de la région).
- Mettre à jour la carte de tout le site : `python glb2html.py --scan-sites SITE --dry-run`, puis sans `--dry-run` (manuel § 9.9).

## Mode modulaire et coquille commune

`--modular` écrit `Region.html` (coquille, identique pour toutes les régions : elle déduit ses fichiers de son propre nom), `Region.glb`, `Region.config.json` (réglages, relus à chaque F5), `Region.zones.json` (zones, relues à chaque F5) et `lib/three-0.160.0/`. Avec `--shared-shell`, une seule coquille et un seul `lib/` servent plusieurs régions : `-o` désigne la région, la coquille et `lib/` ne sont écrits que s'ils sont absents. NOM doit être un nom de fichier ou un chemin de sous-dossiers (`a/b/nom`) : adresses, `..`, nom vide ou commençant par un point sont refusés sans aucune requête réseau.

`--config-only` ne réécrit que la config, `--zones-only` que les zones. Le viewer exporte la même structure en `.zip`, à côté de « Exporter HTML autonome » (page unique qui s'ouvre depuis le disque). Détail : `REFERENCE_JSON.md` § 11.12.

## Régions en tuiles

Pour un modèle énorme, `glb2tiles.py` écrit les tuiles, et `glb2html.py --tiles X.tiles.json -o X.html --shared-shell` fabrique la page : les tuiles proches de l'avatar sont chargées et déchargées pendant la marche, une vue d'ensemble légère reste affichée, et les zones peuvent être liées à des objets des tuiles. Détail : manuel § 4.1.

## Carte des mondes

`regions.json` est la carte : une liste de fiches (nom, adresse, X, Y, arrivée, salon, serveur de présence, vignette), ou un objet `{"showUrl": ..., "regions": [...]}` avec un en-tête. Elle s'alimente de trois façons, qui gardent toutes l'en-tête et la forme du fichier : `--register` (la région en cours de génération), `--scan-sites` (toutes les régions d'un site, avec leurs vignettes) et les boutons « Importer / Exporter regions.json » du viewer. `carte.html` la relit à chaque ouverture ; `--map-page` écrit à la place une page autonome qui contient la liste ; `--map-url a.json,b.json` fusionne les cartes de plusieurs propriétaires. Chaque tuile affiche le nombre de visiteurs. Détail : `REFERENCE_JSON.md` § 11.6, manuel § 9, § 9.9 et § 9.13.

## La page

- **Promenade** : avatar, collisions, course, saut, vol, trois vues (subjective, troisième personne, caméra libre), boussole, arrivées et portails, téléportation par la fenêtre Arrivées (L) ou par double-clic, retour en arrière et lieux visités (manuel § 7.75).
- **Zones** : arrivées, portails, liens web (y compris dans le **mini lecteur** flottant, page web ou YouTube, manuel § 5.7.1), commandes Home Assistant, **images sur les murs** (fichiers déposés dans le sous-dossier `medias` de la région, légende dans le nom du fichier ou dans un fichier `.txt` ; mode hébergé seulement ; une image peut aussi être un portail, une radio, une musique ou une commande, manuel § 5.11), **radio** (§ 5.19), **musique** (§ 5.20) , **écrans vidéo** (§ 5.21) et **modèles 3D** posés à part, décor ou porteurs d'une action (§ 5.23), **projecteurs** (lumière dirigée, avec balayage ; § 5.25) ; une seule source sonore parle à la fois, bouton muet et touche N (§ 5.22).
- **Fenêtres** : Aide (H), Informations (I), Arrivées (L), Réglages (O) et Son (radio, musique, vidéo ; manuel § 7.66), déplaçables et retenues par le navigateur ; bouton « Copier le diagnostic » ; « Journal des visites… » quand la page a un serveur de présence.
- **Commandes à l'écran** : ligne d'état, flèches 3 x 3 (touche K), mode tactile pour téléphone et tablette.
- **Rendu léger** : résolution, images par seconde, vue d'ensemble seule, rayon des tuiles, anticrénelage (`--light`).
- **Présence et chat** : visiteurs en temps réel, couleur et forme d'avatar (femme, homme, renard, quatre formes simples, ou avatar personnel en GLB ; manuel § 7.69), chat avec historique, pseudo cité, **messages privés** (une fenêtre flottante par correspondant, « Ignorer », enregistrement local ; manuel § 7.25 et § 10.27), fenêtre **Visiteurs** pour repérer et rejoindre un autre promeneur (manuel § 7.71) ; la page dit pourquoi la connexion s'est fermée.
- **Animer un spectacle en direct (DJ)** : une personne désignée par le créateur, le « DJ », pilote **pour tous les visiteurs en même temps** : la musique et les vidéos, les projecteurs (un par un ou par groupe), les radios et les micros du public. Des **scènes** (des boutons qui jouent une suite d'actions, par exemple « éteindre les lumières, lancer la vidéo, attendre 3 secondes ») évitent de tout faire à la main ; `tools/regie.py` fait la même chose depuis un fichier texte. Pour commencer : le « Démarrage rapide » de `docs/fr/TUTO_DJ.md` (10 minutes, à copier-coller).

## Touches principales

| Touche                                                        | Effet                                                                                                                         |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| **F** ou **P**                                                | entrer en promenade / en sortir                                                                                               |
| **ZQSD** ou **WASD**, flèches                                 | se déplacer ; **Maj** ou double appui : courir                                                                                |
| **Espace**                                                    | sauter ; maintenu en vol : monter                                                                                             |
| **Début**, le bouton de vol, ou **Page Haut** maintenu au sol | décoller / atterrir (retiré par `--no-fly`) ; **Page Bas** ou **C** : descendre                                                                       |
| **E** ou clic                                                 | déclencher la zone proche (panneaux et portails)                                                                              |
| **V** / **M**                                                 | changer de vue / subjective ou troisième personne (hors promenade : carte des mondes) ; **Ctrl+M** : carte des mondes partout |
| **R**                                                         | retour à l'arrivée (vue globale : centrer sur l'arrivée)                                                                      |
| **Retour arrière**                                            | revenir à l'endroit d'avant le dernier saut (manuel § 7.75)                                                                   |
| **H**, **I**, **L**, **O**                                    | fenêtres Aide, Informations, Arrivées, Réglages                                                                               |
| **K**                                                         | flèches à l'écran                                                                                                             |
| **T**                                                         | repères de portail (cônes)                                                                                                    |
| **G**                                                         | reprendre la souris après **Échap**                                                                                           |
| **Entrée**                                                    | écrire dans le chat                                                                                                           |
| **B**                                                         | replier / déplier le bloc de chat                                                                                             |
| **N**                                                         | couper / rétablir d'un coup la radio, la musique et le son des vidéos                                                         |
| **U**, **J**, **Y** | prendre / poser l'objet visé, le conduire ; **Y** au volant : cap + 90° (manuel § 7.70) |

Le réglage « Clavier » (Auto, AZERTY ou QWERTY) ne change que les lettres affichées dans l'aide ; les touches physiques restent les mêmes. Tableau complet : manuel § 7.1 et § 7.2.

## Serveur de présence

Positions, chat (historique `--history-file`), messages privés (`--no-dm` les refuse, manuel § 10.27), voix entre visiteurs en WebRTC (`--no-voice`, `--ice`, mode orateur par la clé du salon, avec micros du public coupables, `--live` pour les couper pendant un DJ en direct ; manuel § 10.28, § 10.29 et § 7.67 : se parler expose l'adresse IP), modération depuis sa console (`liste`, `ejecter`, `bannir`, `bans`, `debannir`, `rooms`, `visits-key`, `creators`, `orateurs`, `orateur`, `muet`, `aide` ; alias anglais `list`, `kick`, `ban`, `unban`, `help`) ou, pour les créateurs, depuis la page (fenêtre « Modération » : adresse de la page suivie de `#mod` et clé du salon donnée par `visits-key` ; `--no-mod` la coupe ; bans limités au salon ; manuel § 7.68 et § 10.30), compteurs de visiteurs pour la carte, journal des visites sans adresse IP (`--visits`) que le créateur consulte avec `#visits` et sa clé, accueil d'autres créateurs (`--creators` : pages déclarées, salons réservés par un préfixe, manuel § 10.10). Le rendre public sans montrer son adresse IP : procédures § 11. Détail : manuel § 10.

## Langue

- **Page et viewer** : réglage « Langue / Language » (Auto = la première langue du navigateur qui existe, sinon l'anglais) ; `#lang=en`, `#lang=fr`, `#lang=it`, `#lang=de` ou `#lang=es` dans l'adresse l'emporte. L'italien, l'allemand et l'espagnol sont des traductions non relues par des locuteurs natifs , y compris pour les messages des outils Python. Les textes saisis (noms de zones, panneaux, pseudos) ne sont jamais traduits.
- **Outils Python** : `--lang fr|en|auto` (défaut `auto`), sinon la variable `WEB3D_LANG`, sinon la langue du système, sinon l'anglais. `--lang` l'emporte sur `WEB3D_LANG`. Les noms d'options et les commandes de console du serveur de présence ne sont pas traduits.
- **Ajouter une langue** : copier `src/i18n/en.json` en `src/i18n/<code>.json`, traduire les valeurs (jamais les clés), lancer `python build.py`. Une clé absente retombe sur l'anglais, puis le français, puis la clé elle-même. Une langue peut être partielle. `python tests/i18n.py` vérifie les fichiers.

## Développer

`REPRISE.md` (à la racine) donne l'état du dépôt, les décisions et ce qui reste à faire (principalement à l'usage de l'IA Claude); `CHANGELOG.fr.md` et `HISTORIQUE.md` le détail de chaque version. Tests : `python build.py`, puis les scripts de `tests/` : `smoke.py`, `i18n.py`, `samples.py`, `doc_options.py`, `tools_lang.py`, `modulaire.py`, `tuiles.py`, `glb2tiles.py`, `oar2glb.py`, `terrain.py` et un fichier par version (`v23.py` à `v52.py`) ; `python tests/tout.py` les lance tous. Les tests dans le navigateur demandent Playwright et Chromium ; variables `THREE_DIR` (paquet npm `three`, hors ligne) et `CHROMIUM` (exécutable).

## Sécurité

Ne jamais committer : adresses Home Assistant (`*.zones.json`, `zones*.json`), `*.reglages.json`, `regions.json`, `presence_identities.json`, `presence_bans.json`, les journaux, le journal des visites, `presence_visits_keys.json` et `presence_creators.json`. Le `.gitignore` exclut les plus courants. Le profil `--profile public` retire les zones privées des pages publiées. ; ni l'historique du chat et le journal des visites (`*.jsonl`)

## Licence

Licence MIT (fichier `LICENSE`). three.js (MIT) et les décodeurs embarqués : voir `THIRD-PARTY.md`.

## Crédits

Conçu, dirigé et testé par Klaatou ; le code et les documents ont été écrits en grande partie avec Claude (Anthropic), un assistant d'IA.

Les essais des matériaux PBR (image ci-dessus, manuel § 3.10) ont été faits sur la sandbox de la grille [BloodMoon Pack](https://bloodmoonpack.com/grid/), dont les données de test sont publiées ici. Merci à son propriétaire, Vlad.
