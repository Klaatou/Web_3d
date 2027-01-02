# Index de la documentation

Cette page dit **quel document lire pour quoi**. Les documents anglais portent le même contenu sous d'autres noms : `OVERVIEW.md`, `MANUAL.md`, `SIMPLE_PROCEDURES.md`, `CREATORS.md`, `DEVELOPMENT.md`, `CONVERT_OARS.md`, `HISTORY.md` et `DJ_TUTORIAL.md` ; `GUIDE.md`, `PROCEDURES.md`, `REFERENCE_JSON.md` et `INDEX.md` gardent le même nom. Les numéros « § » sont ceux des titres du document cité.

## 1. Par où commencer

1. `README.md` (à la racine) : ce qu'est le projet et le démarrage rapide.
2. `VUE_ENSEMBLE.md` : ce qui marche, ce qui a été essayé ou non, ce qui reste à faire.
3. `GUIDE.md` : la prise en main, de la région à la page publiée.

## 2. Par tâche

| Je veux… | Où lire |
| --- | --- |
| obtenir une région en 3D sans rien installer | `GUIDE.md` § 1.1 ; `PROCEDURES.md` § 12 |
| mettre ma région OpenSim en ligne, du début à la fin : l'ajouter, la mettre sur un site web | `GUIDE.md` § 1.2, § 3 et § 4 |
| convertir mon OAR en GLB | `GUIDE.md` § 1.2 ; `MANUEL.md` § 3 ; `PROCEDURES.md` § 1 |
| traiter une région lourde (tuiles) | `GUIDE.md` § 1.3 ; `MANUEL.md` § 4 et § 8 ; `PROCEDURES.md` § 2 |
| compresser les régions déjà converties, en tuiles ou en un seul GLB | `MANUEL.md` § 4.2 ; `PROCEDURES_SIMPLES.md` § 5 |
| extraire des objets (bâtiments, meubles...) d'une région | `MANUEL.md` § 3.7 ; `PROCEDURES_SIMPLES.md` § 6 |
| extraire des objets d'un inventaire (IAR) | `MANUEL.md` § 3.8 ; `PROCEDURES_SIMPLES.md` § 6 |
| convertir un dossier d'OAR en site web, une région après l'autre | `CONVERTIR_OARS.md` |
| corriger la mer d'une région déjà publiée | `PROCEDURES_SIMPLES.md` § 12 ; `MANUEL.md` § 3.13 |
| alléger les textures d'une région | `PROCEDURES_SIMPLES.md` § 13 ; `MANUEL.md` § 3.12 |
| refaire l'aperçu, la vue de loin, des régions en tuiles sans les reconvertir (`--overview-site`) | `PROCEDURES_SIMPLES.md` § 5 ; `MANUEL.md` § 4.1.6 |
| connaître la liste des types de zones, les sortes de zones qu'on peut poser pour faire ou créer ma région | `MANUEL.md` § 5 |
| poser des zones (arrivées, portails, panneaux, images) | `GUIDE.md` § 2 ; `MANUEL.md` § 5 ; `PROCEDURES.md` § 5 |
| mettre, poser ou ajouter une radio, une webradio dans une région (clé `radio`, titre du morceau) | `PROCEDURES_SIMPLES.md` § 14 (pas à pas) ; `MANUEL.md` § 5.19 et § 10.25 |
| mettre, poser ou ajouter ma propre musique (mp3...) dans une région (clé `music`, playlist) | `PROCEDURES_SIMPLES.md` § 15 ; `MANUEL.md` § 5.20 |
| faire un live de DJ (liste d'attente commune, live lancé depuis la page, pause) | `PROCEDURES_SIMPLES.md` § 15 (« un live en trois étapes ») ; `MANUEL.md` § 5.20 |
| piloter les lumières, les sons et les morceaux depuis une fenêtre du PC (régie) | `TUTO_DJ.md` § 7.3 |
| animer une région en DJ (démarrage rapide, commandes, scènes, syntaxes de zones, listes avec les scripts, régie) : tutoriel pour le DJ et aide-mémoire du créateur | `TUTO_DJ.md` |
| changer en direct la couleur, la force ou le mouvement d'un projecteur, pour tout le monde | `TUTO_DJ.md` § 3.1 ; `MANUEL.md` § 5.25 |
| préparer un spectacle de lumières : grouper les projecteurs, garder couleur, force et balayage dans une scène du DJ | `PROCEDURES_SIMPLES.md` § 19 ; `TUTO_DJ.md` § 5.6 |
| créer depuis la fenêtre DJ un projecteur, une liste de morceaux, une radio ou un écran vidéo | `TUTO_DJ.md` § 3 ; `MANUEL.md` § 7.77 |
| allumer plus de huit projecteurs à la fois, ou moins si la page est lente (clé `maxSpots`, « Projecteurs ensemble ») | `MANUEL.md` § 5.25 ; `REFERENCE_JSON.md` § 11.3 |
| voir les faisceaux des projecteurs dans l'air, comme avec de la fumée, les doser ou les couper (clé `beams`) | `MANUEL.md` § 5.25 ; `TUTO_DJ.md` § 5.5 |
| régler la nuit, l'éclairage et les faisceaux de la région dans la page (« Lumières… ») | `MANUEL.md` § 7.77 |
| laisser les visiteurs essayer la fenêtre DJ, un à la fois, devant tout le monde (clé `djDemo`, option `--dj-demo`) | `MANUEL.md` § 5.20 ; `TUTO_DJ.md` § 3.7 |
| un projecteur n'éclaire plus derrière un mur, ou pas du tout | `MANUEL.md` § 5.25 |
| mettre, poser ou ajouter un écran vidéo, une vidéo sur un mur (clé `video`, liste de vidéos) | `PROCEDURES_SIMPLES.md` § 17 ; `MANUEL.md` § 5.21 |
| faire défiler les images d'un dossier sur un tableau, pour tous en même temps (clés `imageFolder`, `every`, `fade`, `shuffle`) | `MANUEL.md` § 5.24 |
| poser un petit modèle `.glb` à part (clé `model`, solide, `--model-lazy`) | `PROCEDURES_SIMPLES.md` § 18 ; `MANUEL.md` § 5.23 |
| poser un projecteur (zone `light`, `--ambient`, balayage du point visé) | `MANUEL.md` § 5.25 ; `REFERENCE_JSON.md` § 11.4 |
| allumer les lumières de l'OAR dans la page (aussi en tuiles), les doser, en allumer plus à la fois, élargir leur portée, choisir leur force de départ (`--oar-light`), faire briller les objets fullbright, les relire sans convoar (`--lights-only`) | `MANUEL.md` § 5.26 et § 3.4 ; `REFERENCE_JSON.md` § 11.3 et § 11.13 ; `CONVERTIR_OARS.md` § 9 |
| voir une région de nuit, imposer la nuit à tous (`--night`, `night on`) | `MANUEL.md` § 5.27 ; `REFERENCE_JSON.md` § 11.3 |
| ouvrir les portes et les tiroirs d'un OAR (clic, clic long, `--doors-only`) | `MANUEL.md` § 5.28 et § 3.4 ; `CONVERTIR_OARS.md` § 11 ; `REFERENCE_JSON.md` § 11.15 |
| faire bouger les pompes, drones et navettes d'un OAR (mouvements programmés) | `MANUEL.md` § 3.4 ; `REFERENCE_JSON.md` § 11.16 |
| mettre une région dans un seul `.html`, à ouvrir d'un double clic ou à envoyer (page autonome) ; ce qu'elle contient ou non | `GUIDE.md`, première partie ; `PROCEDURES_SIMPLES.md` § 33 ; `MANUEL.md` § 6.18 et § 6.19 |
| ouvrir un lien dans une fenêtre flottante, YouTube compris (clé `frame`) | `MANUEL.md` § 5.7.1 |
| comprendre quelle source sonore parle, couper le son (fenêtre Son, touche N) | `MANUEL.md` § 5.22 et § 7.66 |
| écrire ou éditer une zone à la main dans `NOM.zones.json` (bloc JSON d'une radio, musique, lien, portail, image, vidéo), sans le viewer | `PROCEDURES_SIMPLES.md` § 29 ; `REFERENCE_JSON.md` § 11.4 |
| mettre à jour les zones d'une région déjà en ligne (exporter, remplacer `NOM.zones.json`, publier) | `PROCEDURES_SIMPLES.md` § 16 ; `MANUEL.md` § 5.15 |
| fabriquer ou mettre à jour la page | `GUIDE.md` § 3 ; `MANUEL.md` § 6 ; `PROCEDURES.md` § 3, § 4 et § 8 ; `PROCEDURES_SIMPLES.md` § 1 |
| fixer le titre de l'onglet, renommer une région en tuiles | `PROCEDURES_SIMPLES.md` § 2 et § 3 |
| publier, mettre à jour la démo en ligne | `GUIDE.md` § 4 ; `PROCEDURES_SIMPLES.md` § 7 |
| savoir ce que le visiteur peut faire (touches, vol, chat) | `MANUEL.md` § 7 ; `PROCEDURES.md` § 10 |
| prendre / conduire un objet (clic sur l'objet, U, J, pavé de déplacement, Y, vol, tuiles) | `MANUEL.md` § 7.70 ; `PROCEDURES.md` § 10 |
| choisir une ou plusieurs parties d'un objet (Élément, Maj + clic, Élargir) | `MANUEL.md` § 7.72 ; `PROCEDURES.md` § 10 |
| ajouter, créer, déplacer, régler, copier ou supprimer un portail, un tableau, un écran, un son, une lumière ou un point d'arrivée dans sa région, depuis la page ; y glisser une image de son PC ; faire bouger un projecteur (balayage) ; régler la mer, retirer l'eau d'une cave | `PROCEDURES_SIMPLES.md` § 36 ; `MANUEL.md` § 7.77 |
| rendre une région privée, avec un mot de passe à l'entrée, et le changer | `PROCEDURES_SIMPLES.md` § 37 ; `MANUEL.md` § 7.78 |
| poser, mettre, ajouter ou importer un objet, un meuble, un GLB dans une région (tout visiteur, sauf interdiction) | `PROCEDURES_SIMPLES.md` § 35 ; `MANUEL.md` § 7.72 |
| effacer, rendre fantôme, restaurer un objet | `MANUEL.md` § 7.72 ; `PROCEDURES.md` § 14 |
| retrouver un objet modifié, déplacé ou effacé, aller le voir (liste **Modifiés**, bouton **Voir**) | `MANUEL.md` § 7.74 |
| exporter un objet, une tuile ou la région corrigée, et remplacer le GLB | `MANUEL.md` § 7.73 ; `PROCEDURES.md` § 14 |
| être reconnu créateur (`Creator`, clé du salon), retirer le bouton Exporter (`noExport`) | `MANUEL.md` § 7.72 ; `REFERENCE_JSON.md` § 11.3 |
| voir un objet déplacé, déjà pris | `MANUEL.md` § 10.31 |
| conduire une voiture, une moto, un bateau, un avion, un sous-marin ; changer de rapport | `PROCEDURES_SIMPLES.md` § 20 ; `MANUEL.md` § 5.30 |
| rendre un objet pilotable, régler un véhicule et la place du conducteur (créateur) | `PROCEDURES_SIMPLES.md` § 20 ; `MANUEL.md` § 5.30 ; `REFERENCE_JSON.md` § 11.22 |
| rendre ouvrable une porte sans script, une portière de voiture ; régler sa charnière (créateur) | `PROCEDURES_SIMPLES.md` § 21 ; `MANUEL.md` § 7.72 |
| m'asseoir, m'allonger, régler la place de mon avatar | `PROCEDURES_SIMPLES.md` § 22 ; `MANUEL.md` § 7.70 |
| changer d'avatar, apporter mon propre avatar (GLB, VRM), régler sa taille ou sa démarche | `PROCEDURES_SIMPLES.md` § 30 ; `MANUEL.md` § 7.69 |
| trouver, obtenir ou télécharger des objets GLB, des modèles 3D pour faire ma région : sites, licences | `RESSOURCES_GLB.md` § 2 |
| trouver, télécharger ou fabriquer un avatar gratuit : sites, licences | `RESSOURCES_GLB.md` § 3 |
| fabriquer mes propres objets | `RESSOURCES_GLB.md` § 4 |
| trouver, télécharger des OAR, des régions OpenSim toutes faites | `RESSOURCES_GLB.md` § 5 |
| danser, poser une orbe de danse, choisir la danse | `PROCEDURES_SIMPLES.md` § 31 ; `TUTO_DJ.md` § 3.8 ; `MANUEL.md` § 7.69 |
| passer à travers un mur (Passe-muraille) | `PROCEDURES_SIMPLES.md` § 32 ; `MANUEL.md` § 7.69 |
| retrouver un bouton (Menu) | `PROCEDURES.md` § 10 ; `MANUEL.md` § 7.69 |
| éteindre ou allumer un feu, une bougie, une lampe, tous les feux ; couper un son d'ambiance | `PROCEDURES_SIMPLES.md` § 23 ; `MANUEL.md` § 5.32 et § 7.45 |
| effacer ou supprimer un son de ma région pour de bon, exporter les sons (créateur) | `PROCEDURES_SIMPLES.md` § 23 ; `MANUEL.md` § 7.72 et § 7.73 |
| repérer les portes, véhicules, sièges, sons à travers les murs (Affichage) ; cacher les boutons pour une photo (Écran propre) | `PROCEDURES_SIMPLES.md` § 24 ; `MANUEL.md` § 7.45 |
| prendre un téléporteur de l'OAR (Panneaux de la région, touche L) | `PROCEDURES_SIMPLES.md` § 24 ; `MANUEL.md` § 5.29 et § 7.24 |
| voir le décor plus loin dans une région en tuiles (Décor détaillé) | `MANUEL.md` § 7.45 |
| retoucher un objet dans Blender et le remettre ; un GLB refusé car trop lourd (50 Mo, Compresser les GLB) | `PROCEDURES_SIMPLES.md` § 25 ; `MANUEL.md` § 7.72 et § 7.73 |
| ajouter portes, lumières, téléporteurs, véhicules, images, feux, sons aux régions déjà converties (`--doors-only`, `--lights-only`, `--teleports-only`, `--vehicles-only`, `--slides-only`, `--effects-only`, `--sounds-only`) | `PROCEDURES_SIMPLES.md` § 26 ; `CONVERTIR_OARS.md` § 11 |
| retrouver les objets en altitude ou autour d'une région déjà convertie (`--missing-objects`) | `PROCEDURES_SIMPLES.md` § 26 ; `CONVERTIR_OARS.md` § 11 |
| lister les scripts de mes OAR, repris ou non (`scripts_oar.py`) | `PROCEDURES_SIMPLES.md` § 27 ; `CONVERTIR_OARS.md` § 12 |
| relier plusieurs régions par une carte des mondes | `MANUEL.md` § 9 ; `PROCEDURES.md` § 7 ; `PROCEDURES_SIMPLES.md` § 4 |
| classer les régions de la carte par catégories, avec leur description (`categories_carte.py`) | `MANUEL.md` § 9.23 ; `REFERENCE_JSON.md` § 11.17 |
| comprendre pourquoi la carte n'affiche pas les pseudos | `MANUEL.md` § 9.22 ; `PROCEDURES.md` § 7 ; `PROCEDURES_SIMPLES.md` § 4 |
| ouvrir les outils dans une fenêtre, créer des raccourcis sur le bureau | `MANUEL.md` § 3.9 ; `PROCEDURES_SIMPLES.md` § 11 |
| convertir un OAR qui contient du PBR (OpenSim 0.9.3) | `MANUEL.md` § 3.10 |
| convertir un OAR sous Linux (Mono) | `MANUEL.md` § 3.11 |
| régler les reflets des métaux (PBR) dans la page | `MANUEL.md` § 7.65 |
| retirer l'icône « Réalisé avec Web_3d » | `MANUEL.md` § 7.62 |
| saisir la clé des pseudos de la carte | `MANUEL.md` § 9.16 |
| régler la hauteur de la mer dans la page | `MANUEL.md` § 9.19 |
| installer l'assistant IA sur ma page d'accueil, régler ses IA et ses clés, le relancer (`assistant_server.py`) | `PROCEDURES_SIMPLES.md` § 28 ; `MANUEL.md` § 10.32 ; `REFERENCE_JSON.md` § 11.23 |
| faire connaître mes régions, leurs créateurs et leurs visiteurs à l'assistant IA (clé `map`) | `MANUEL.md` § 10.32 ; `REFERENCE_JSON.md` § 11.23 |
| faire venir une IA dans ma région, Orbia, pour répondre dans le chat ; la refuser (`orbia.py`, `noGuide`) | `PROCEDURES_SIMPLES.md` § 34 ; `MANUEL.md` § 10.33 ; `REFERENCE_JSON.md` § 11.23 |
| poser une question, demander de l'aide | le serveur Discord : https://discord.gg/BDG9r5gXwr |
| voir les autres visiteurs, chatter, modérer | `GUIDE.md` § 5 ; `MANUEL.md` § 10 ; `PROCEDURES.md` § 6 |
| écrire en privé à un visiteur, ignorer quelqu'un ou ne plus l'ignorer ; refuser les messages privés (`--no-dm`) | `MANUEL.md` § 7.25 et § 10.27 |
| repérer un autre visiteur, le rejoindre (fenêtre « Visiteurs ») | `MANUEL.md` § 7.71 |
| revenir à l'endroit d'avant un saut, retrouver un lieu visité, garder le même historique sur plusieurs sites | `MANUEL.md` § 7.75 |
| enregistrer sur son disque ce qu'on a modifié dans une région, le restaurer, emporter ses objets importés dans une autre région | `MANUEL.md` § 7.76 |
| installer le serveur de présence sur une VM | `PROCEDURES_SIMPLES.md` § 8 ; `PROCEDURES.md` § 11 |
| rendre le serveur de présence public sans montrer mon adresse IP | `PROCEDURES.md` § 11 |
| accueillir un créateur sur mon serveur | `PROCEDURES_SIMPLES.md` § 9 ; `MANUEL.md` § 10.10 |
| utiliser le serveur de présence de quelqu'un d'autre | `CREATEURS.md` |
| ouvrir un lien `hop://` | `PROCEDURES.md` § 13 |
| fabriquer les paquets prêts à l'emploi (zips) | `PROCEDURES.md` § 12 |
| mettre à jour un paquet déjà publié | `PROCEDURES_SIMPLES.md` § 10 |
| comprendre une panne | `PROCEDURES.md` § 9 ; `MANUEL.md` § 12 |

## 3. Références

| Je cherche… | Où |
| --- | --- |
| toutes les options de chaque outil, en français et en anglais | `docs/REFERENCE_OPTIONS.md` ; `--help` de l'outil |
| le sens de chaque champ d'un fichier JSON | `REFERENCE_JSON.md` |
| un exemple complet de chaque fichier JSON | dossier `docs/samples/` |
| les noms d'options français d'avant la v43 | `REFERENCE_JSON.md` § 11.11 |

## 4. L'état du projet et le travail sur le code

| Je veux savoir… | Où |
| --- | --- |
| ce qui a été essayé, et ce qui ne l'a pas été | `VUE_ENSEMBLE.md` § 2 |
| ce qui a changé, et quand | `CHANGELOG.fr.md` (à la racine) ; `HISTORIQUE.md` ; `MANUEL.md` § 13 |
| comment appliquer une livraison, fabriquer, tester, publier une version | `DEVELOPPEMENT.md` § 1 à § 5 |
| comment modifier les schémas du README | `DEVELOPPEMENT.md` § 6 |
| ce que le projet protège, de quoi, et les règles de sécurité à ne pas casser | `MODELE_DE_MENACE.md` |
| l'état technique pour reprendre le travail | `REPRISE.md` (à la racine) |
