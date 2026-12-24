# Composants tiers embarqués dans les pages générées

- **three.js** (r160) — licence MIT. Copyright © 2010-2024 three.js authors.
  Permission est accordée, gratuitement, à toute personne obtenant une copie de ce logiciel et des fichiers de documentation associés, d'utiliser, copier, modifier, fusionner, publier, distribuer, concéder en sous-licence et/ou vendre des copies du logiciel, sous réserve que la présente mention de droits d'auteur et la présente autorisation figurent dans toutes les copies ou parties substantielles du logiciel. LE LOGICIEL EST FOURNI « TEL QUEL », SANS GARANTIE D'AUCUNE SORTE. Texte officiel : https://github.com/mrdoob/three.js/blob/master/LICENSE
- **Décodeur Draco** (Google) — licence Apache 2.0 (embarqué seulement si le modèle est compressé en Draco).
- **Décodeur meshoptimizer** (Arseny Kapoulkine) — licence MIT. Embarqué dans toutes les pages (depuis la 1.15.283).
- **Encodeur meshoptimizer** 1.3.0 (`js/meshopt_encoder.js`, Arseny Kapoulkine) — licence MIT. Copyright © 2016-2026 Arseny Kapoulkine. Copie dans `src/meshopt_encoder.js.txt`, embarquée dans toutes les pages : compresse les objets exportés. Même texte de licence que three.js ci-dessus ; https://github.com/zeux/meshoptimizer/blob/master/LICENSE.md

Ces fichiers sont téléchargés depuis jsDelivr (paquet npm `three@0.160.0`) à la fabrication ; ils ne sont pas stockés dans ce dépôt.

**Bruit des portes** (1.16.7, `src/sons/`, embarqué dans toutes les pages) : `porte_ouvre.mp3` et `porte_ferme.mp3` viennent de « RPG Audio » de Kenney (https://kenney.nl/assets/rpg-audio, sons `doorOpen_2` et `doorClose_1`, volume égalisé, pris dans le paquet npm `game-sound-effects` 0.2.5) ; `porte_glisse.mp3` vient de « SFX Kit » de Wyzowl (https://github.com/wyzowl/sfx-kit, son `mechanical-slider-heavy`, pris dans le paquet npm `@fastmotion/sfx` 0.7.0, converti en MP3). Tous sont sous licence CC0 1.0 (domaine public).

## Outil externe fourni dans le dépôt (pas dans les pages générées)

- **convoar** (dépôt `Misterblue/convoar`, version 2.0.6, commit `be7abbedc0d7d295a76800b2fe2e1fc9a58a7934`) — licence Apache 2.0 : convertit un OAR OpenSim en glTF pour `oar2glb.py`. Copie du dossier `dist` de ce commit dans `dist/convoar/`, **sans** les fichiers de débogage (`*.pdb`) ni la documentation XML de NLog (`NLog.xml`) ; aucun fichier n'est modifié, `SHA256SUMS.txt` donne l'empreinte de chacun et `ORIGINE.txt` la provenance. Le texte de la licence (`LICENSE`) et les licences que convoar fournit pour ses composants (`THIRDPARTYLICENSES/` : OpenSimulator, libopenmetaverse, Radegast, LookingGlass et Intel, licences BSD à trois clauses ; InWorldz.PrimExporter, Apache 2.0) sont dans le même dossier, comme ces licences le demandent pour une redistribution en binaire. Les autres composants embarqués par convoar (par exemple NLog, Mono.Addins, Nini, log4net, SmartThreadPool, nunit, openjpeg, zlib.net et les assemblages `System.*`) n'ont pas de licence fournie par convoar : **leurs licences n'ont pas été vérifiées une à une**. Windows seulement (.NET Framework 4.8).

## Modèles 3D d'exemple dans les paquets (pas du code)

- **Théâtre du paquet `salle-concert`** (objet « ForrestTheater » de `concert.glb`) : extrait de l'OAR « Free House Gallery I » (2008), où l'objet s'appelle « TLG - ForrestTheater - RAKis Freebies 2019 ». L'auteur n'est pas identifié avec certitude et la **licence d'origine n'est pas connue** : le modèle est présenté avec le crédit « RAKi's Freebies » et sera **retiré sur simple demande** de l'auteur ou de l'ayant droit (issue GitHub ou Discord du projet). La licence MIT de Web_3d ne couvre pas ce modèle. Un message a été envoyé le 03/12/2026 à Fred (Outworldz) pour se renseigner ; sans réponse de l'auteur, rien n'est confirmé.
