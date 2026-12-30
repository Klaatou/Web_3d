# Web 3d : vue d'ensemble en une page

*État au 30/12/2026, version 1.17.0 (dernière publication : 1.17.0, le 30/12/2026).*

Une région OpenSim (sauvegarde `.oar`) devient une **page web 3D** où l'on se promène, sans rien installer. Dépôt : `github.com/Klaatou/Web_3d` (licence MIT). Cette page dit où on en est ; le détail est dans le manuel, l'état technique dans `REPRISE.md`.

**Questions, aide, nouvelles** : [serveur Discord](https://discord.gg/BDG9r5gXwr).

## 1. Ce qui marche aujourd'hui

- **Fabriquer** : `tools/oar2glb.py` (OAR vers GLB), `tools/glb2tiles.py` (découpe les régions énormes en tuiles et vue d'ensemble), `glb2html.py` (la page) ; `extraire_batiments.py` et `iar2oar.py` (sortent d'un OAR ou d'un IAR un GLB par groupe d'objets) ; `oars2site.py` (un dossier d'OAR devient un site web) ; `web3d_gui.py` (ouvre tous ces outils dans une fenêtre, avec l'aide des options et des raccourcis Windows) ; `python build.py` assemble tout dans `dist\`.
- **Se promener** : marche, course, saut, vol ; vue subjective, troisième personne, caméra libre ; collisions ; arrivées nommées, zones, portails vers une autre région ; commandes à l'écran et mode tactile ; prendre / déplacer / conduire un objet (clic sur l'objet ou **U** / **J**, pavé de déplacement, **Y**, vol, aussi en tuiles).
- **Avatars** (1.16.69 à 1.16.80) : femme, homme, renard ou formes simples, taille libre, démarche au choix ; ou un **avatar personnel** (GLB ou VRM), gardé dans le navigateur du visiteur et vu par les autres (manuel § 7.69).
- **S'asseoir et danser** : s'asseoir ou s'allonger sur les objets ; orbe de danse posée par le créateur ou le DJ, dix danses, la même pour tous ses danseurs (manuel § 7.69 et § 7.70).
- **Passe-muraille** (1.16.82) : passer à travers les murs et les objets, pour soi seul. Depuis la 1.16.84, ce bouton et la plupart des autres sont dans **Menu**.
- **Une région dans un seul fichier** : la page autonome s'ouvre d'un double clic, avec les avatars et les danses depuis la 1.16.85 (manuel § 6.19).
- **Assistant IA** (1.16.60) : facultatif, sur la page d'accueil ; il répond aux questions des visiteurs d'après la documentation (manuel § 10.32).
- **Orbia** (1.16.98) : facultative, une IA dans les régions, avec les réponses de cet assistant (manuel § 10.33).
- **Lampes et sauvegarde perso** (1.16.88 à 1.16.94) : régler une lampe ou faire éclairer un objet depuis la page ; la fenêtre **Versions** enregistre sur le disque du visiteur ce qu'il a modifié, et le restaure (manuel § 7.76).
- **Revenir en arrière** (1.15.295) : Retour arrière remonte les sauts un par un, même vers une autre région ou un autre site ; la fenêtre **Lieux** garde les endroits visités, dans le navigateur ou dans un fichier du PC commun à plusieurs sites (manuel § 7.75).
- **La vie des OAR** (1.15.221 à 1.15.294) : lumières et lampes de nuit, arrêtées par les murs ; flammes et textures animées ; particules ; objets qui tournent ou se déplacent ; sons d'ambiance ; portes et tiroirs au clic ; textes flottants ; prims souples. Les scripts eux-mêmes ne tournent pas : la page reprend leurs effets les plus courants. Réglages pour couper ce qui est lourd (manuel § 3.4, § 5.26 à § 5.28, § 6.18).
- **Alléger** (1.15.281 à 1.15.285) : tuiles, régions en un seul GLB et exports compressés (manuel § 4.2).
- **Modifier une région depuis la page** (1.15.119 à 1.15.289) : effacer, restaurer, rendre fantôme (traversable), importer un GLB, déplacer et tourner un objet au degré et au centimètre ; **Exporter** un objet, **Exporter tuile** ou **Exporter région** donnent le fichier d'origine **corrigé** (même taille, noms et hiérarchie gardés, état fantôme écrit dans le fichier) à remettre à la place de l'ancien (manuel § 7.72 et § 7.73, procédures § 14). Les autres visiteurs voient les modifications ; celles du créateur, et celles qu'il coche **Garder**, sont gardées par le serveur de présence ; `--no-edit-objects` les interdit aux visiteurs (§ 7.74).
- **Être plusieurs** : le serveur de présence (`presence_server.py`) : avatars, chat, **messages privés** entre promeneurs (`--no-dm` les refuse), journal des visites, créateurs accueillis (`--creators`), modération en console ; objets déplacés, un porteur à la fois (« déjà pris »).
- **Relier les mondes** : la carte des mondes (`regions.json`), la page `carte.html` avec les visiteurs en direct et la surveillance des arrivées (son et repère), recherche, catégories et régions occupées (manuel § 9.23), `--scan-sites` pour construire la liste depuis le dossier des sites ; `diag_carte.py` dit pourquoi la carte n'affiche pas les pseudos.
- **Régler** : la fenêtre Réglages (haute résolution, rendu léger, mer, sons, disposition des fenêtres) ; français, anglais, italien, allemand et espagnol.
- **Images d'exposition** : une zone avec `image` plaque une image sur un mur ; on dépose les fichiers dans le sous-dossier `medias` de la région, sans refaire la conversion ni passer par OpenSim ; légende dans le nom du fichier ou dans un fichier `.txt` ; une zone image peut ouvrir une page au clic (`link`), et une case des Réglages affiche les numéros des zones pour repérer les emplacements.
- **Radio** : une zone avec `radio` fait jouer un flux Icecast ou SHOUTcast (le même qu'une « music URL » de parcelle) aux visiteurs à portée en promenade, volume selon la distance ; le serveur de présence peut lire le titre du morceau dans le flux (`--radios`). Une zone peut proposer plusieurs flux (`streams`), au choix du visiteur ; une petite fenêtre **Son** suit la radio et la musique, avec leur propre volume.
- **Musique** : une zone avec `music` fait jouer en boucle les fichiers son (mp3, ogg, wav...) d'un dossier de la région, dans l'ordre alphabétique, aux visiteurs à portée en promenade ; la liste de lecture (`playlist.json`) se fait par `glb2html.py --audio-list` ou par un bouton du viewer. Radio, musique et son des écrans vidéo ne parlent jamais ensemble (voir « Une seule source sonore »).
- **Écrans vidéo** : une zone avec `video` plaque une vidéo sur un mur (un fichier, ou une liste faite par `--video-list` / `playlist.json`) ; 8 écrans jouent au plus, les plus proches ; un clic = pause / lecture ; une barre de pistes escamotable sous l'écran ; le son (`sound`) vient du seul écran le plus proche.
- **Lien en fenêtre flottante** : un lien (`link`) avec la clé `frame` (aussi sur un tableau) ouvre une page web ou une vidéo YouTube (listes comprises) dans une fenêtre déplaçable de la page.
- **Une seule source sonore à la fois** : radio, musique, son des écrans vidéo et fenêtre YouTube ; celle qui est la plus proche en mètres parle ; bouton muet de la fenêtre Son et touche **N** ; la fenêtre Son montre aussi la pochette (`poster`) et le lien (`link`) d'une zone radio ou musique.
- **Messages privés** : un promeneur écrit à un autre dans une fenêtre flottante par correspondant (clic sur son pseudo, son avatar ou `/mp pseudo message`) ; « Ignorer » masque une personne (MP, chat, bulles ; on la rétablit d'un clic sur elle ou dans la fenêtre « Visiteurs ») et l'enregistrement est local ; le serveur ne garde ni ne journalise le texte.
- **Visiteurs** (1.15.92) : un clic sur le nombre de visiteurs ouvre la liste des promeneurs de la région (direction, distance) ; Repérer (colonne vue de loin et à travers les murs), Rejoindre (téléportation devant lui, face à face), Message.
- **Animations, liens, à propos** : un GIF animé s'anime dans la page ; les liens et les tableaux ouvrent aussi un lien `hop://` (monde virtuel) ; un panneau « À propos de la région » s'ouvre à l'entrée (touche `?`).
- **Paquets prêts à l'emploi** : `galerie-photos.zip` (galerie de 30 photos en 3D) `region-simple.zip` (une région à partir d'un GLB) et `salle-concert.zip` (une salle de concert avec console DJ et radios), à télécharger sur la page des versions ; chacun s'ouvre d'un double-clic (Windows, macOS) ou d'une commande (Linux), avec un serveur de présence facultatif ; sources dans `paquets/`.
- **Démo en ligne** : `https://klaatou.github.io/Web_3d_demo/` (plusieurs régions reliées par des portails, carte des mondes, présence), dont **Sandbox_BMoG**, une région de la grille OpenSim BloodMoon Pack (merci à Vlad, son propriétaire) qui montre les matériaux PBR d'OpenSim 0.9.3 et leur nouvel éclairage, avec un cercle de saut `hop://` vers la même région de la grille.

## 2. Ce qui a été essayé, et ce qui ne l'a pas été

- **Essayé** : Chromium (tests automatiques), Edge et le téléphone de Klaatou (« un peu encombré sur un petit écran, mais ça marche »), la région de référence de 1 024 x 1 024 m en 106 tuiles, les derniers lots (icône, souris, touche G, carte, présence) sur la démo en ligne, le serveur de présence public sur une VM Debian 13 (Tailscale Funnel, page sur GitHub Pages, visiteur extérieur, redémarrages de la VM et du service), la zone `image` (tests automatiques ; par Klaatou sur une vraie région : les images s'affichent, le choix du dossier de la région marche) ; par Klaatou, `extraire_batiments.py` sur une vraie région, `iar2oar.py` sur un vrai IAR (puis convoar et Blender), `diag_carte.py` contre un vrai serveur de présence, les GIF animés sous Windows et sous Firefox, et `web3d_gui.py` sous Windows (la fenêtre, la liste des outils, les raccourcis avec l'icône du projet).
- **Essayé par Klaatou** : les messages privés entre promeneurs (21/11/2026 : « ça marche ») ; **non essayé** : le clic sur un pseudo du chat après la 1.12.31, les fenêtres de MP au toucher, plus de 8 fenêtres ouvertes, Enregistrer sous Edge.
- **Essayé par Klaatou dans Firefox** : l'affichage des régions et des cartes (12/11/2026 ; sur son PC, version non notée).
- **Essayé par un tiers (NightshadeCeres)** : Firefox 159.0.1 sous macOS Ventura 13.7.8, avec le lanceur `.command` du paquet `region-simple` : la région s'affiche (seul résultat rapporté). Le paquet `galerie-photos`, même lanceur, n'a pas été essayé séparément.
- **Non essayé** : Safari, Firefox sous Linux ; Caddy et Cloudflare Tunnel (voies B et C) ; la voie D avec Apache ; `wss://` hors de Funnel ; un domaine à soi ; le son réel (les tests le simulent) ; un onglet de `carte.html` gardé longtemps en arrière-plan ; la zone `image` dans une région en tuiles ; le vrai sélecteur de dossier de l'éditeur sous Windows et Edge ; l'animation des GIF sous Safari (essayée sous Chromium, Windows et Firefox) ; l'icône « Réalisé avec Web_3d » sous Windows, Firefox, Safari et sur un vrai écran tactile.

## 3. Ce qui reste à faire

1. **Nom stable du serveur de présence** : le site a son nom de domaine, pas encore le serveur.
2. **Page de présentation** : en ligne (français et anglais) ; à compléter : contact, procédure de retrait, mentions légales.
3. **Idées** : zones média restantes (page en iframe de la page, hors fenêtre flottante ; faits : la musique, zones radio et audio, la vidéo sur un écran, zone `video`, et le lien en fenêtre flottante, clé `frame`), images en région en tuiles, livre d'or (facultatif, peut être externe) ; extraire chaque bâtiment d'un grand OAR en GLB séparé pour recomposer des régions (fait : `extraire_batiments.py`, la composition se fait dans Blender) ; méga-région (étude dans `docs/fr/ETUDE_MEGAREGION.md`, rien n'est codé) ; PNG et WebP animés.

## 4. Où lire quoi

- `README.md` : présentation et démarrage.
- `INDEX.md` : quel document lire pour quoi.
- Le manuel : tout le détail (zones, options, serveur, nouveautés par version).
- `REFERENCE_JSON.md` : le sens de chaque champ des fichiers JSON.
- Les procédures : pas à pas (publier, serveur, réseau).
- `docs/REFERENCE_OPTIONS.md` : toutes les options des outils.
- `deploy/` : les modèles pour la VM du serveur de présence (`lance_presence.sh`, `web3d-presence.service`).
- `dist/convoar/` : convoar, le convertisseur d'OAR de `oar2glb.py`, fourni (Windows seulement).
- `CHANGELOG.fr.md` et l'historique : ce qui a changé et quand.
- `REPRISE.md` : l'état technique pour reprendre le travail.
