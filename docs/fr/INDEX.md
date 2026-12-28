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
| poser des zones (arrivées, portails, panneaux, images) | `GUIDE.md` § 2 ; `MANUEL.md` § 5 ; `PROCEDURES.md` § 5 |
| mettre une radio dans une région (clé `radio`, titre du morceau) | `PROCEDURES_SIMPLES.md` § 14 (pas à pas) ; `MANUEL.md` § 5.19 et § 10.25 |
| mettre ma propre musique (mp3...) dans une région (clé `music`, playlist) | `PROCEDURES_SIMPLES.md` § 15 ; `MANUEL.md` § 5.20 |
| faire un live de DJ (liste d'attente commune, live lancé depuis la page, pause) | `PROCEDURES_SIMPLES.md` § 15 (« un live en trois étapes ») ; `MANUEL.md` § 5.20 |
| animer une région en DJ (démarrage rapide, commandes, scènes, syntaxes de zones, listes avec les scripts, régie) : tutoriel pour le DJ et aide-mémoire du créateur | `TUTO_DJ.md` |
| mettre un écran vidéo sur un mur (clé `video`, liste de vidéos) | `PROCEDURES_SIMPLES.md` § 17 ; `MANUEL.md` § 5.21 |
| faire défiler les images d'un dossier sur un tableau, pour tous en même temps (clés `imageFolder`, `every`, `fade`, `shuffle`) | `MANUEL.md` § 5.24 |
| poser un petit modèle `.glb` à part (clé `model`, solide, `--model-lazy`) | `PROCEDURES_SIMPLES.md` § 18 ; `MANUEL.md` § 5.23 |
| poser un projecteur (zone `light`, `--ambient`, balayage du point visé) | `MANUEL.md` § 5.25 ; `REFERENCE_JSON.md` § 11.4 |
| allumer les lumières de l'OAR dans la page (aussi en tuiles), les doser, en allumer plus à la fois, élargir leur portée, choisir leur force de départ (`--oar-light`), faire briller les objets fullbright, les relire sans convoar (`--lights-only`) | `MANUEL.md` § 5.26 et § 3.4 ; `REFERENCE_JSON.md` § 11.3 et § 11.13 ; `CONVERTIR_OARS.md` § 9 |
| voir une région de nuit, imposer la nuit à tous (`--night`, `night on`) | `MANUEL.md` § 5.27 ; `REFERENCE_JSON.md` § 11.3 |
| ouvrir les portes et les tiroirs d'un OAR (clic, clic long, `--doors-only`) | `MANUEL.md` § 5.28 et § 3.4 ; `CONVERTIR_OARS.md` § 11 ; `REFERENCE_JSON.md` § 11.15 |
| faire bouger les pompes, drones et navettes d'un OAR (mouvements programmés) | `MANUEL.md` § 3.4 ; `REFERENCE_JSON.md` § 11.16 |
| faire un seul `.html` avec les portes, les lumières et les particules de l'OAR | `MANUEL.md` § 6.18 |
| ouvrir un lien dans une fenêtre flottante, YouTube compris (clé `frame`) | `MANUEL.md` § 5.7.1 |
| comprendre quelle source sonore parle, couper le son (fenêtre Son, touche N) | `MANUEL.md` § 5.22 et § 7.66 |
| mettre à jour les zones d'une région déjà en ligne (exporter, remplacer `NOM.zones.json`, publier) | `PROCEDURES_SIMPLES.md` § 16 ; `MANUEL.md` § 5.15 |
| fabriquer ou mettre à jour la page | `GUIDE.md` § 3 ; `MANUEL.md` § 6 ; `PROCEDURES.md` § 3, § 4 et § 8 ; `PROCEDURES_SIMPLES.md` § 1 |
| fixer le titre de l'onglet, renommer une région en tuiles | `PROCEDURES_SIMPLES.md` § 2 et § 3 |
| publier, mettre à jour la démo en ligne | `GUIDE.md` § 4 ; `PROCEDURES_SIMPLES.md` § 7 |
| savoir ce que le visiteur peut faire (touches, vol, chat) | `MANUEL.md` § 7 ; `PROCEDURES.md` § 10 |
| prendre / conduire un objet (clic sur l'objet, U, J, pavé de déplacement, Y, vol, tuiles) | `MANUEL.md` § 7.70 ; `PROCEDURES.md` § 10 |
| choisir une ou plusieurs parties d'un objet (Élément, Maj + clic, Élargir) | `MANUEL.md` § 7.72 ; `PROCEDURES.md` § 10 |
| effacer, rendre fantôme, restaurer un objet ; importer un GLB (créateur) | `MANUEL.md` § 7.72 ; `PROCEDURES.md` § 14 |
| exporter un objet, une tuile ou la région corrigée, et remplacer le GLB | `MANUEL.md` § 7.73 ; `PROCEDURES.md` § 14 |
| être reconnu créateur (`Creator`, clé du salon), retirer le bouton Exporter (`noExport`) | `MANUEL.md` § 7.72 ; `REFERENCE_JSON.md` § 11.3 |
| voir un objet deplace, deja pris | `MANUEL.md` § 10.31 |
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
| poser une question, demander de l'aide | le serveur Discord : https://discord.gg/BDG9r5gXwr |
| voir les autres visiteurs, chatter, modérer | `GUIDE.md` § 5 ; `MANUEL.md` § 10 ; `PROCEDURES.md` § 6 |
| écrire en privé à un visiteur, ignorer quelqu'un ou ne plus l'ignorer ; refuser les messages privés (`--no-dm`) | `MANUEL.md` § 7.25 et § 10.27 |
| repérer un autre visiteur, le rejoindre (fenêtre « Visiteurs ») | `MANUEL.md` § 7.71 |
| revenir à l'endroit d'avant un saut, retrouver un lieu visité, garder le même historique sur plusieurs sites | `MANUEL.md` § 7.75 |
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
