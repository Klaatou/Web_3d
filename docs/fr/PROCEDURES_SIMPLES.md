# Mes procédures : sites et serveur de présence

*03/11/2026. Pour l'hôte (Klaatou) : ses sites publiés et son serveur de présence. Créer une région : `GUIDE.md`. Livraisons et versions : `DEVELOPPEMENT.md` (en anglais : `DEVELOPMENT.md`). Dans les commandes, `NOM` est le nom de la région, `ANCIEN` et `NOUVEAU` l'ancien et le nouveau nom, `CHEMIN` un chemin, `UTILISATEUR` et `ADRESSE_VM` le compte et l'adresse de la VM.*

## 1. Mettre une région publiée au niveau d'une nouvelle version

À faire après une nouvelle version des outils : la page reçoit la nouvelle coquille `index.html` (l'ancienne est gardée sous un nom daté) et sa configuration est mise à jour, sans rien ressaisir ; les zones ne bougent pas. Ensuite Ctrl+F5 dans la page.

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --update -o "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\houses.html" --shared-shell "P:\_OpenSim\SL&OS\Web_3d\Sites\index.html"
```

## 2. Fixer le titre affiché dans l'onglet

La même commande avec `--title "Houses"`, ou à la main la ligne `"title": "Houses",` dans `NOM.config.json`. Les fichiers et le salon restent en minuscules.

## 3. Renommer une région en tuiles

L'outil du dépôt `tools\renommer_region.py` (copie autonome : `dist\renommer_region.py` ; aussi dans la fenêtre des outils, § 11) renomme le dossier d'une région et tout ce qui en dépend : les fichiers `ANCIEN.*` deviennent `NOUVEAU.*`, les noms écrits à l'intérieur (index des tuiles, configuration), `default.json`, les adresses `?region=ANCIEN/ANCIEN` des autres régions et la fiche de `regions.json`. Détail : guide de conversion des OAR, § 10.

**Le plus simple : la fenêtre.** Lancer l'outil sans argument, parcourir jusqu'au dossier de la région, taper le nouveau nom, cliquer **Aperçu** (rien n'est écrit), puis **Renommer** :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d"; python .\tools\renommer_region.py
```

**En ligne de commande**, d'abord l'aperçu (rien n'est écrit) :

```powershell
python .\tools\renommer_region.py "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\ANCIEN" NOUVEAU
```

Puis le renommage (`--apply`) ; ajouter `--rename-room` pour renommer aussi le salon de présence (sinon il garde l'ancien nom : sa clé, côté serveur de présence et dans les navigateurs, y est liée) :

```powershell
python .\tools\renommer_region.py "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\ANCIEN" NOUVEAU --apply
```

L'outil refuse si le nouveau nom existe déjà (rien n'est modifié) ; chaque fichier JSON modifié garde son ancienne version en `.bak` ; pour revenir en arrière, renommer dans l'autre sens. Finir par la mise à jour de la carte (§ 4). Pour un paquet d'exemple : l'outil accepte aussi son dossier `site` (choisir ce dossier lui-même) ; sinon, le script du paquet (`renommer-region`, `renommer-galerie`, `renommer-concert`) se lance par double-clic, sans Python sous Windows.

## 4. Mettre à jour la carte des mondes

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

Pour retirer aussi les fiches dont la région n'existe plus (les fiches externes sont gardées), ajouter `--prune-missing`, de préférence avec `--dry-run` la première fois :

```powershell
python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites" --prune-missing --dry-run
```

Si le scan écrit un avertissement « salon … partagé par … », deux régions ont le même `room` dans leur `NOM.config.json` (souvent une config copiée) : leurs fiches sont laissées de côté tant que chacune n'a pas son propre salon (`MANUEL.md` § 9.10).

La clé des pseudos se saisit dans le bloc replié « Clé des pseudos », en bas de `carte.html` : le navigateur la garde (`MANUEL.md` § 9.16). Si la carte n'affiche pas les pseudos, `diag_carte.py` interroge le serveur de présence avec et sans la clé et dit ce qui manque (il demande `pip install websockets` ; l'adresse du site, à la fin, n'est utile que si le serveur n'accepte que certains sites) :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\diag_carte.py wss://ADRESSE CLE https://VOTRE-SITE
```

Codes de sortie : 0 serveur bon, 1 injoignable, 2 ancien serveur, 3 aucun pseudo avec la clé, 4 origine refusée (`MANUEL.md` § 9.22).

## 5. Compresser les régions déjà converties

Pour une région neuve, `oars2site.py` le fait de lui-même. Pour les régions déjà converties d'un site, en tuiles ou en un seul GLB (Node requis ; une région déjà compressée ne change pas) :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2tiles.py --compress-site "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

Ajouter `--dry-run` pour voir sans rien changer, `--only "^NOM$"` pour une seule région. Les originaux non compressés ne sont pas gardés. Détails : `CONVERTIR_OARS.md` § 11.

### Refaire l'aperçu des régions en tuiles

L'aperçu est ce qu'on voit au loin et en vue globale. Pour une région convertie avant le 30/12/2026, le refaire lui donne les feuillages, les bonnes couleurs et les images des façades, sans reconvertir (`gltfpack` et Pillow requis). Copier d'abord la nouvelle `index.html` sur le site, puis :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2tiles.py --overview-site "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

`--dry-run` et `--only "^NOM$"` marchent comme ci-dessus. La commande peut être arrêtée et relancée : un aperçu déjà refait est sauté. Détails : `MANUEL.md` § 4.1.6.

## 6. Extraire des objets d'une région (bâtiments, meubles...)

Le script `extraire_batiments.py` (dans `web_3d\dist`) sort de l'OAR un GLB par groupe d'objets, recentré, avec un `.json` qui garde sa position d'origine. Son nom vient des bâtiments d'un gros OAR de maisons pour lequel il a été écrit, mais **c'est une extraction d'objets** : un groupe peut être une maison, un meuble, un arbre, un véhicule. Dans ses messages et ses fichiers, « bâtiment » se lit « objet ». Il lit l'OAR et le GLB fabriqué par `oar2glb.py` ; la première lecture est longue, la suite vient d'un cache.

Lancer le script **depuis le dossier de travail** `P:\_OpenSim\SL&OS\Web_3d`, pas depuis `dist\` : le dossier de sortie `batiments` et le dossier de cache `extraire_batiments.cache` sont créés là où la commande est lancée. Lister les groupes d'au moins 5 parties :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d"; python ".\web_3d\dist\extraire_batiments.py" "CHEMIN\NOM.oar" "CHEMIN\NOM.glb" --list --min-parts 5
```

Extraire par nom (ou `--group 12`, `--group 15,18,100-150`) ; `--ground 5` ajoute un sol d'essai de 5 m autour :

```powershell
python ".\web_3d\dist\extraire_batiments.py" "CHEMIN\NOM.oar" "CHEMIN\NOM.glb" --name "Jewel Box House" -o "CHEMIN\batiments"
```

Les autres options (boîtes de livraison, voisins, fusion, tout extraire) : `--help` ou `docs/REFERENCE_OPTIONS.md`. Les anciens noms français des options (`--groupe`, `--nom`, `--sol`...) restent acceptés. Le cache se déplace avec la commande ; il n'est relu que si l'OAR, le GLB, `glb2tiles.py` et `oar2glb.py` n'ont pas changé (chemin, taille, date). Si le script est copié seul ailleurs, `--tools DOSSIER` (ou la variable `WEB3D_TOOLS`) indique où sont `glb2tiles.py` et `oar2glb.py`.

### Extraire des objets d'un IAR (inventaire)

Le script `iar2oar.py` (dans `web_3d\dist`, à côté d'`oar2glb.py`) transforme une archive d'inventaire (IAR) en OAR minimal, que la suite traite comme une région : chaque objet de l'inventaire reçoit une case sur une grille (la région grandit par pas de 256 m si besoin), les objets combinés sont séparés en groupes, le contenu des boîtes est ajouté. Voir ce que contient l'IAR (n'écrit rien ; `--filter REGEX` et `--no-nested` limitent la liste) :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d"; python ".\web_3d\dist\iar2oar.py" "CHEMIN\NOM.iar" --list
```

Fabriquer l'OAR :

```powershell
python ".\web_3d\dist\iar2oar.py" "CHEMIN\NOM.iar" -o "CHEMIN\NOM.oar"
```

Fabriquer le GLB (`oar2glb.py` l'écrit à côté de l'OAR, sous le nom `NOM.glb` ; `--keep-invisible` garde les prims transparents ; convoar est fourni dans `dist/convoar/`, inutile de le préciser) :

```powershell
python ".\web_3d\dist\oar2glb.py" "CHEMIN\NOM.oar"
```

Puis lister et extraire comme ci-dessus, avec `NOM.oar` et `NOM.glb`. Les anciens noms français des options (`--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`) restent acceptés. Les erreurs de texture de convoar (« could not fetch texture asset », « unhandled number of components ») peuvent venir de l'IAR lui-même (assets absents ou vides, constaté sur le premier IAR essayé) : les faces concernées sont grises. Les attachements et les vêtements ne sont pas pris en charge.

Sous Linux, la commande est la même avec `python3` et `mono` installé (manuel, § 3.11). Si l'OAR contient du PBR (OpenSim 0.9.3), `oar2glb.py` l'applique ; il faut Pillow (`pip install pillow`) pour les textures, et `--pbr-size 256` allège le GLB (manuel, § 3.10).

## 7. Mettre à jour la démo en ligne

À faire quand `index.html`, `carte.html` ou l'icône changent. `ajout_og.py` (hors dépôt) remet dans `index.html` les balises d'aperçu de partage (image et titre affichés quand on partage le lien) ; le chemin indiqué est à confirmer :

```powershell
Copy-Item "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\index.html", "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\carte.html", "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\favicon.ico", "P:\_OpenSim\SL&OS\Web_3d\web_3d\VERSION" "P:\_OpenSim\SL&OS\Web_3d\Web_3d_demo"; cd "P:\_OpenSim\SL&OS\Web_3d\Web_3d_demo"; python "P:\_OpenSim\SL&OS\Web_3d\ajout_og.py"; python .\patch_demo_configs.py; git add index.html carte.html favicon.ico VERSION *.config.json; git commit -m "mise a jour"; git push
```

`patch_demo_configs.py` (hors dépôt) écrit la version dans la config de chaque région.

**Remplacer une région de la démo** par sa nouvelle conversion : garder le nom de son dossier et sa config (`room`, liens et carte en dépendent), reprendre le GLB ou les tuiles, `NOM.lights.json`, `NOM.doors.json`, `NOM.particles.json` et le dossier `sons`. Les zones posées à la main se décalent quand le nombre de morceaux change (`MANUEL.md` § 12) : les vérifier avant de publier. GitHub Pages limite un site à 1 Go environ.

## 8. Le serveur de présence sur la VM

Ouvrir la console de modération depuis le PC ; pour en sortir sans arrêter le serveur : Ctrl+B puis D.

```powershell
ssh -t UTILISATEUR@ADRESSE_VM "tmux attach -t presence"
```

Dans la console : `version` donne la version et l'empreinte du serveur ; `liste`, `ejecter`, `bannir`, `creators`, `aide`. Les créateurs modèrent eux-mêmes depuis leur page : tape `visits-key SALON` (la clé s'affiche une seule fois), donne-leur la clé et l'adresse de leur page suivie de `#mod` (ou `&mod` si l'adresse a déjà un `#`) ; aucune option à ajouter au lancement du serveur. Mettre le serveur à jour **seulement** si l'empreinte affichée par `version` diffère de celle que `python build.py` liste pour `presence_server.py` : envoyer le fichier, puis, sur la VM en root, `systemctl restart web3d-presence`.

```powershell
scp "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\presence_server.py" UTILISATEUR@ADRESSE_VM:/home/UTILISATEUR/presence/
```

Installation complète de la VM : `PROCEDURES.md` § 11.

## 9. Accueillir un créateur sur mon serveur de présence

Ce que je lui envoie (message à copier) :

```text
Pour brancher ta région sur mon serveur de présence (positions, chat), envoie-moi :
1. l'origine de ta page : le début de son adresse, sans chemin (par exemple https://alice.example ; donne aussi la version avec www si elle marche) ;
2. un identifiant court (par exemple alice).
Je te réponds avec l'adresse du serveur (wss://...) et ton préfixe de salon (alice.NOM).
Chez toi, dans NOM.config.json, mets presenceUrl = l'adresse reçue et room = alice.NOM, puis recharge la page.
Si la présence est refusée, la page dit pourquoi (note aux créateurs, § 5).
```

Ce que je fais ensuite :

- Sur la VM, ouvrir ma copie de `presence_creators.json` et ajouter l'entrée du créateur (modèle : `docs/samples/presence_creators.sample.json`), par exemple `{"id": "alice", "origins": ["https://alice.example"]}`. Pas de redémarrage : le fichier est relu en 2 secondes au plus.
- Dans la console (§ 8), taper `creators` : il liste le créateur, ses origines et son état.
- Lui envoyer l'adresse `wss://` de mon serveur, son préfixe (`alice.`) et la note aux créateurs (`CREATEURS.md`, en anglais `CREATORS.md`).
- Facultatif : `visits-key alice.NOM` donne la clé de son journal des visites, à lui envoyer avec l'adresse de sa page suivie de `#visits`.

S'il n'a pas encore sa région en page web : lui envoyer `GUIDE.md`.

## 10. Mettre à jour un paquet déjà publié

**Ne dézippez pas le nouveau zip par-dessus votre dossier** : le zip contient la configuration, les zones et les images d'exemple, qui écraseraient les vôtres.

Pour un paquet (`galerie-photos.zip`, `region-simple.zip`, `salle-concert.zip`) mis en ligne depuis un zip plus ancien : télécharger le nouveau zip, le dézipper à part, puis copier dans le dossier `site` publié **seulement les pages HTML qui dépendent de la version** : `index.html` et `carte.html`. Publier, puis Ctrl+F5 dans la page.

- **Ne pas écraser** : `NOM.config.json`, `NOM.zones.json`, `NOM.glb`, `medias\`, `regions.json`, `vignette.jpg`, `NOM.about.*.txt`, et `aide.html` si on l'a adaptée.
- **`aide.html`** : à recopier depuis le nouveau zip seulement si vous ne l'avez pas modifiée (c'est elle qui porte les nouveaux textes d'aide) ; sinon, gardez la vôtre.
- **`favicon.ico`** : le nouveau zip en contient un (le logo depuis la 1.6.14). Recopiez-le seulement si vous n'avez pas posé le vôtre : un `favicon.ico` déjà à côté de la page reste préféré à l'icône incorporée, donc l'onglet garderait l'ancienne icône.
- **Paquet d'avant la 1.5.0** : la carte (`carte.html`) lit `regions.json` et `vignette.jpg`, qu'il n'avait pas ; sans eux elle dit « Impossible de lire regions.json ». Les copier aussi depuis le nouveau zip, puis les adapter.
- **Dossier `lib\`** : seulement si le dossier `lib\three-…` du nouveau zip a un autre nom que le tien.
- **Numéro affiché** (fenêtre État, touche I, ligne « Version ») : la « page » est la version d'`index.html` (elle suit votre copie) ; la « configuration » est la clé `version` de `NOM.config.json`, que vous pouvez changer à la main (le numéro est dans `VERSION.txt` du zip).
- **Serveur de présence** : si tu l'héberges, remplacer `presence\presence_server.py` par celui du nouveau zip et le relancer.

Essayé (07/11/2026, Chromium sous Linux) : l'`index.html` actuel ouvre sans erreur un paquet dont la config, les zones et `default.json` datent de la 1.2.3 ; sans `regions.json`, la carte affiche le message ci-dessus. Non essayé : Windows, les autres navigateurs, un départ d'une autre version que la 1.2.3.

## 11. Ouvrir les outils dans une fenêtre, avec des raccourcis sur le bureau

Pour ne pas taper de commande : une fenêtre propose les douze outils, avec l'aide de chaque option (`MANUEL.md` § 3.9). Depuis la racine du dépôt :

```powershell
python .\dist\web3d_gui.py
```

Sous la liste des outils, la liste « Exemples » propose des usages de base de chaque outil : en choisir un remplit les champs ; il reste à remplacer les noms d'exemple par les tiens, puis à cliquer sur Lancer.

Pour des raccourcis sur le bureau (un pour la fenêtre, un par outil), d'abord ce qui serait créé, sans rien écrire :

```powershell
python .\dist\web3d_gui.py --shortcuts --dry-run
```

puis, si les chemins conviennent :

```powershell
python .\dist\web3d_gui.py --shortcuts
```

![Les huit raccourcis](../images/raccourcis.png)

Relancer la même commande remplace les raccourcis. Pour les retirer : `python .\dist\web3d_gui.py --remove-shortcuts`. Essayé par Klaatou sous Windows (08/11/2026).

## 12. Corriger la mer d'une région déjà publiée

Depuis la 1.10.26, une conversion place la mer d'après le niveau d'eau de l'OAR. Pour une région publiée avant, ou dont la mer paraît trop haute ou trop basse, sans la reconvertir (la commande lit le niveau d'eau dans l'OAR et l'écrit dans la config de la région ; ses zones ne bougent pas) :

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --update -o "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\houses.html" --shared-shell "P:\_OpenSim\SL&OS\Web_3d\Sites\index.html" --water-from "J:\...\houses.oar"
```

Ensuite Ctrl+F5 dans la page. Sans l'OAR sous la main, donne la hauteur toi-même avec `--sea-m 9` à la place de `--water-from ...` : le nombre est celui que le curseur « Hauteur de la mer » de Réglages indique quand la mer paraît juste (même repère). Le choix fait avec ce curseur reste propre à chaque visiteur (dans son navigateur) : seule la config corrige la page pour tout le monde.

Pour tout un dossier d'OAR dont chacun a une région du même nom dans le site (non essayé) :

```powershell
Get-ChildItem "J:\...\OAR" -Filter *.oar | ForEach-Object { $n = $_.BaseName; python .\glb2html.py --update -o "P:\...\Sites\$n\$n.html" --shared-shell "P:\...\Sites\index.html" --water-from $_.FullName }
```

Un OAR sans `WaterHeight` est refusé avec un message : la boucle continue, et ces régions-là se règlent avec `--sea-m`. Essayé (14/11/2026, Chromium sous Linux, `tests/mer_auto.py`) : la commande unique.

## 13. Alléger les textures d'une région déjà convertie

Pour choisir la valeur sans deviner, lis le tableau des tailles : `oar2glb.py` l'affiche à la fin de chaque conversion, et `glb-stats.py` le donne pour un GLB déjà fait :

```powershell
python .\glb-stats.py "J:\...\NOM.glb"
```

Puis essaie des valeurs sans refaire la conversion : chaque essai écrit un nouveau fichier à côté, l'original n'est jamais modifié :

```powershell
python .\oar2glb.py --tex-only "J:\...\NOM.glb" --tex-size 1024
```

Regarde le résultat (`NOM-tex1024.glb`), puis copie le fichier retenu à la place du GLB de la région dans le site. `--tex-quality 60` ajoute une compression JPEG plus forte sans changer les pixels ; les textures transparentes ne sont réduites que par `--tex-size`. Détails : manuel § 3.12. Essayé (13/11/2026, faux convoar et GLB faits à la main) : non essayé sur un vrai GLB de plusieurs centaines de Mo.

## 14. Mettre une radio dans une région

**Je veux que les visiteurs entendent une webradio quand ils passent à un endroit de ma région.** Une zone « Radio » fait jouer un flux Icecast ou SHOUTcast (le même qu'une « music URL » de parcelle OpenSim) à ceux qui passent à portée en promenade (`MANUEL.md` § 5.19).

Il te faut : l'adresse d'un flux radio, ta région déjà en ligne (ou prête à l'être), Edge ou Chrome pour le viewer.

1. **Choisir le flux.** L'adresse doit commencer par `https://` (une page en `https` refuse un flux `http`). Colle-la dans un onglet : si le son démarre, le flux est lisible. Certaines radios refusent d'être jouées depuis un autre site (réponse 403 : la page dira « flux refusé ou illisible ») : prends une radio dont le propriétaire accepte la diffusion sur un site, et vérifie que tu as le droit de la diffuser.
2. **Ouvrir le viewer** (`glb-viewer.html`), ouvrir le `.glb` de la région, puis **importer ses zones actuelles** (« Importer zones (.json) », fichier `NOM.zones.json` de la région), sinon l'export de l'étape 5 ne contiendrait que la nouvelle zone (`PROCEDURES_SIMPLES.md` § 16, étapes 1 et 2).
3. **Poser la zone.** Dans le menu des types, choisir « Radio (flux Icecast / SHOUTcast à portée) », puis cliquer au sol à l'endroit voulu (ou, en promenade, touche P). Le repère (cône) montre qu'une radio est là.
4. **Remplir ses champs** : « Adresse du flux » (coller l'adresse), puis le bouton **« Essayer le flux (5 s) »** : il doit dire « Flux : lecture (5 s) » ; sinon « Flux illisible (cause) ». Un nom (`label`) et la portée en mètres (20 par défaut, jusqu'à 200 ; le son baisse avec la distance).
5. **Exporter, remplacer le fichier de zones de la région, publier** : c'est la procédure du **§ 16** (exporter, renommer en `NOM.zones.json`, copier dans le dossier de la région, essayer chez soi, publier). Rien d'autre à copier pour une radio : le son vient du flux.
6. **Essayer en ligne** : ouvrir la page (F5 ou Ctrl+F5), passer en promenade (touche F), marcher dans la portée. Un premier clic ou une touche est nécessaire (règle du navigateur). La ligne « ♪ Radio : NOM » du bloc État (touche I) dit ce qui se passe. Le volume est celui de la case « Sons » de Réglages.
7. **Le titre du morceau (facultatif).** Sur le serveur de présence, un fichier `presence_radios.json` (liste JSON des adresses de flux) et l'option `--radios presence_radios.json` (`MANUEL.md` § 10.25). Radio qui n'écrit pas ses titres dans le flux : pas de titre, le nom de la zone seul.

Plusieurs flux dans la même zone (`radio`), distance affichée, bulle d'info : `MANUEL.md` § 5.19 et § 7.66.

Pochette et lien (facultatifs, 1.12.26) : les champs « Pochette » et « Lien de la pochette » de la zone, montrés dans la fenêtre Son quand cette radio parle : `MANUEL.md` § 5.19.

Un flux qui ne joue pas : `MANUEL.md` § 5.19, « La radio ne joue pas ? ».

## 15. Mettre une playlist de mes propres sons (mp3...) dans une région

**Je veux que les visiteurs entendent ma musique (des fichiers mp3, ogg, wav...) quand ils passent à un endroit.** Une zone « Musique » joue les fichiers d'un dossier, dans l'ordre alphabétique, en boucle (`MANUEL.md` § 5.20).

Il te faut : tes fichiers son (dont tu as les droits), le dossier de ta région (celui où est le `.glb`), Edge ou Chrome pour le viewer.

1. **Préparer le dossier des sons.** Dans le dossier de la région, créer un sous-dossier `audio` (ou `medias\audio`, si la région a un dossier `medias`) et y mettre les fichiers. **Numéroter les noms pour fixer l'ordre** : `01-intro.mp3`, `02-vagues.mp3`, `03-finale.mp3`. Sans numéros, l'ordre est alphabétique ; les nombres comptent comme des nombres (`2` avant `10`).
2. **Faire la liste de lecture** (`playlist.json`), avec la ligne de commande, depuis le dossier `dist` des outils : `python .\glb2html.py --audio-list "CHEMIN\NOM\audio"`, où `CHEMIN\NOM` est le dossier de la région. Elle écrit `playlist.json` dans le dossier `audio` : c'est la liste que la page lit. Ajouter `--dry-run` pour voir sans écrire. *Variante sans ligne de commande* : le bouton « Mettre à jour la liste (playlist.json) » de la fiche de la zone (étape 3) fait exactement la même chose ; inutile de faire les deux.
3. **Poser la zone dans le viewer.** Ouvrir `glb-viewer.html`, ouvrir le `.glb` de la région, **importer ses zones actuelles** (« Importer zones (.json) », `NOM.zones.json`). Type « Musique (fichiers son d'un dossier, joués en boucle à portée) », clic au sol (ou touche P en promenade). Dans « Dossier des pistes », écrire seulement le nom du sous-dossier : `audio`. Régler la portée (20 m par défaut, jusqu'à 200). Facultatif : « Essayer la première piste (5 s) » vérifie qu'un son se lit (le viewer demande d'abord le dossier de la région, une fois).
4. **Exporter, remplacer le fichier de zones de la région** : procédure du **§ 16**. La zone ne contient que `"folder": "audio"`, pas les sons.
5. **Mettre en ligne les sons** : copier le dossier `audio` **entier** (les sons **et** `playlist.json`) dans le dossier de la région sur l'hébergement, à côté de `NOM.glb`, avec le même fichier `NOM.zones.json` que celui du § 16. Sans le dossier `audio` en ligne, la ligne « ♪ Musique » dira « liste de lecture introuvable ».
6. **Essayer en ligne** : ouvrir la page (F5 ou Ctrl+F5), passer en promenade (touche F), entrer dans la portée : la ligne « ♪ Musique : NOM — piste » du bloc État (touche I) donne la piste en cours. Un clic ou une touche est nécessaire la première fois. Le volume baisse quand on s'éloigne, la lecture s'arrête hors portée et reprend à la piste quittée.
7. **Plus tard** : si tu ajoutes, retires ou renommes un son, **refaire la liste** (étape 2) et recopier le dossier `audio` en ligne ; la page relit la liste à chaque entrée dans la zone, sans refaire la page ni le fichier de zones.

Radio, musique et vidéo ne parlent jamais ensemble : dans Réglages, les cases « Radio des zones », « Musique des zones » et « Vidéos des zones » s'excluent, et la source la plus proche en mètres parle (`MANUEL.md` § 5.22). Pochette et lien facultatifs (1.12.26) : `MANUEL.md` § 5.20. Rien ne joue ? `MANUEL.md` § 5.20, « Ça ne joue pas ? ».

**Faire un live en trois étapes (DJ).** Une zone « Musique » peut avoir une liste d'attente qui tourne pour tous au même endroit, et une liste « live » que tu lances toi-même : elle coupe, dans la zone, tout le reste (`MANUEL.md` § 5.20). Il te faut le serveur de présence, la **clé du salon** (celle du mode orateur : `visits-key SALON` dans la console du serveur, à garder pour toi) et des durées dans les listes.

1. **Préparer.** Deux dossiers à côté du `.glb`, par exemple `audio` (l'attente) et `dj` (le live) ; refaire la liste de **chacun** : `python .\glb2html.py --audio-list "CHEMIN\NOM\audio"` puis la même ligne avec `dj` (la liste contient maintenant les durées). Dans `NOM.zones.json`, la zone dit `"music": "audio", "live": "dj"` (dans le viewer : champs « Liste commune » et « Live du DJ » de la zone Musique ; ou à la main). Variante « à la demande » : `"live": "https://MON-SITE/live/dj.mp3"`, un fichier à adresse fixe : pour changer de morceau tu le remplaces sous le même nom, puis tu cliques **Lancer** sans rien retaper (`"live": true` si tu préfères donner l'adresse à chaque lancement). Mettre le tout en ligne (§ 16).
2. **Lancer.** Ouvrir la page. Créateur : saisir une fois la clé du salon dans la fenêtre **Voix** (le navigateur la retient) : le bouton **DJ** de la barre apparaît. Ouvrir la fenêtre **DJ**, section **« Playlist live (DJ) »** : éventuellement l'adresse du fichier distant, puis **Lancer** (un autre visiteur que tu as **désigné DJ** dans cette fenêtre lance sans clé). Tous les visiteurs de la zone passent sur ton live, même position pour tous ; **Pause** te laisse parler (ou **Reprendre**) ; quand tu parles en mode orateur, la musique descend à 30 %.
3. **Arrêter.** **Arrêter**, ou le live s'éteint tout seul à la fin de la liste : la liste d'attente reprend là où elle en est, comme si de rien n'était.

**Enchaîner des morceaux sans cliquer (régie).** Pour un live fait de plusieurs fichiers d'un dossier de ton PC : mets la zone en `"live": true`, ouvre une console, et lance `python regie.py --server ws://ADRESSE --room SALON --zone ID --dir "DOSSIER_DES_MORCEAUX" --publish "DOSSIER_DU_SITE\live" --url-base https://MON-SITE/region/live` (la clé du salon est demandée). Elle copie chaque morceau dans le dossier du site, lance le live et passe au suivant toute seule ; **Ctrl+C** arrête. Si le DJ avait déjà lancé sa liste, elle reprend à la fin **en pause** à l'endroit où elle était (il clique Reprendre). Essai à blanc : ajouter `--dry-run`. Détail : `MANUEL.md` § 5.20, « Régie ». **Sans morceaux** (1.15.45) : la même régie envoie les ordres de la fenêtre DJ (projecteurs, radios, listes, live, micros) : `python regie.py --server ws://ADRESSE --room SALON --cmd "light projo1 off"` (ou `--scenario FICHIER`, `--interactif`).

Rien ne joue ou « durée de fichier illisible » ? `MANUEL.md` § 5.20, « Ça ne joue pas ? » et « Live par fichier distant ».

## 16. Mettre à jour les zones d'une région déjà en ligne

**Je veux ajouter, déplacer ou retirer une zone (arrivée, portail, panneau, image, radio, musique) dans une région déjà publiée.** Les zones d'une région sont dans un seul fichier, `NOM.zones.json` (NOM = nom du `.glb` sans extension, en minuscules). On le **modifie dans le viewer**, on l'**exporte**, on **remplace** celui de la région, on **republie**. La page n'est pas à refaire (cas A ci-dessous).

**Quel est ton cas ?** Regarde le dossier de la région :

- **A. Coquille commune** (le cas des paquets et de la démo) : la région s'ouvre par `index.html?region=NOM` et son dossier contient `NOM.glb`, `NOM.config.json` et `NOM.zones.json`. **C'est le cas décrit ci-dessous.**
- **B. Région en tuiles** : un `NOM.tiles.json` et des tuiles à la place du `.glb`. Le viewer a un bouton **« Enregistrer les zones dans le dossier de la région »** (Edge ou Chrome) qui écrit `NOM.zones.json` à ta place et garde l'ancien sous `NOM.zones.bak.json` (`MANUEL.md` § 5.15) : fais les étapes 1 à 3, puis ce bouton au lieu des étapes 4 et 5, et continue à l'étape 6.
- **C. Page autonome** (un seul fichier `NOM.html`, sans `NOM.zones.json` à côté) : les zones sont dans la page. Refabrique la page avec la même commande qu'à l'origine, en donnant les zones exportées : `--zones zones.json` (`MANUEL.md` § 6).

**Les étapes (cas A)**

1. **Ouvrir le viewer** : le fichier `glb-viewer.html` (dossier `dist` des outils) s'ouvre dans Edge ou Chrome par double-clic. Ouvrir le `.glb` de la région.
2. **Reprendre les zones déjà posées** : bouton **« Importer zones (.json) »**, puis le `NOM.zones.json` **actuel** de la région. **Ne pas sauter cette étape** : le fichier exporté à l'étape 4 contient seulement ce qui est dans le viewer à ce moment ; sans l'import, les zones existantes disparaîtraient de la région.
3. **Modifier** : ajouter une zone (type, clic au sol ou touche P en promenade), ouvrir sa fiche pour la régler, ou la supprimer (`MANUEL.md` § 5.2). Pour une image : les fichiers se mettent dans le sous-dossier `medias` de la région (`MANUEL.md` § 5.11) ; pour une musique : le dossier `audio` (§ 15) ; pour un écran vidéo : les vidéos (§ 17) ; une radio : rien à copier.
4. **Exporter** : bouton **« Exporter zones (.json) »**. Le navigateur télécharge un fichier nommé `zones.json` dans son dossier de téléchargements.
5. **Remplacer le fichier de la région** : d'abord **garder une copie** de l'ancien `NOM.zones.json` (par exemple le renommer `NOM.zones.avant.json`). Puis renommer le fichier téléchargé en **`NOM.zones.json`** (exactement le nom de l'ancien) et le copier dans le dossier de la région, à la place de l'ancien. Garder le nom exact : la page ne cherche que celui-là.
6. **Essayer chez soi avant de publier** : depuis le dossier du site, `python -m http.server 8000`, puis ouvrir `http://localhost:8000/index.html?region=NOM`. La page relit `NOM.zones.json` à chaque ouverture : **F5 suffit**, sans refaire la page (sauf si tu changes aussi les options de la page, qui sont dans `NOM.config.json`).
7. **Publier** : copier sur l'hébergement, en remplaçant, **seulement ce qui a changé** : `NOM.zones.json`, et selon ce que tu as ajouté le dossier `audio`, les images de `medias`. Avec GitHub Pages, depuis le dossier du site : `git add -A`, `git commit -m "zones"`, `git push` (une commande par ligne), puis attendre une à deux minutes.
8. **Vérifier en ligne** : ouvrir l'adresse publique, **Ctrl+F5** (le navigateur garde parfois l'ancien fichier), passer en promenade (touche F) et aller à la zone.

Une erreur ? Remettre l'ancien fichier (la copie de l'étape 5) à la place de `NOM.zones.json` et republier.


## 17. Mettre un écran vidéo dans une région

**Je veux qu'un écran sur un mur montre une vidéo (ou une suite de vidéos) quand les visiteurs s'approchent.** Une zone « Vidéo » est un écran qui joue à portée, en boucle, muet ou avec du son (`MANUEL.md` § 5.21).

Il te faut : tes fichiers vidéo (mp4 en H.264 : le plus compatible ; webm aussi ; dont tu as les droits), le dossier de ta région (celui où est le `.glb`), Edge ou Chrome pour le viewer.

1. **Ranger les vidéos.** Dans le dossier de la région, créer un sous-dossier `videos` (ou `medias\videos` si la région a un dossier `medias`) et y mettre les fichiers. Pour **une seule vidéo**, la mettre dans `medias` (ou à côté du `.glb`). **Numéroter les noms pour fixer l'ordre** d'une liste : `01-accueil.mp4`, `02-visite.mp4`.
2. **Pour une liste : faire `playlist.json`**, depuis le dossier `dist` des outils : `python .\glb2html.py --video-list "CHEMIN\NOM\videos"` (avec `--dry-run` : montre sans écrire). *Variante sans ligne de commande* : le bouton « Mettre à jour la liste (playlist.json) » de la fiche de la zone (étape 3). Une seule vidéo : pas de liste.
3. **Poser l'écran dans le viewer.** Ouvrir `glb-viewer.html`, ouvrir le `.glb`, **importer ses zones actuelles** (« Importer zones (.json) », `NOM.zones.json`). Type « Vidéo (écran sur un mur) », clic sur le mur. **Une seule vidéo** : écrire son nom dans « Fichier ou adresse de la vidéo » (`clip` ou `clip.mp4`). **Une liste** : laisser ce champ vide et écrire `videos` dans « Dossier de vidéos ». Régler la largeur (la hauteur à 0 suit la vidéo), la portée et, si tu veux du son, « Son de l'écran » (« avec son » : seul l'écran le plus proche parle).
4. **Exporter, remplacer le fichier de zones, mettre en ligne** : procédure du **§ 16** (étapes 4 à 8). Copier aussi le dossier `videos` **entier** (les vidéos **et** `playlist.json`) dans le dossier de la région sur l'hébergement.
5. **Essayer** : ouvrir la page (F5 ou Ctrl+F5), s'approcher de l'écran : il se charge puis joue. **Cliquer sur l'écran** : pause, puis lecture. Avec une liste, la **barre de pistes** (précédente, pause / lecture, suivante) apparaît sous l'écran quand on le survole. Le son demande un premier clic ou une première touche dans la page.
6. **Plus tard** : ajouter, retirer ou renommer une vidéo d'une liste : **refaire `playlist.json`** (étape 2) et recopier le dossier en ligne.

Rien ne joue ? La ligne **Vidéo** du diagnostic (bloc État, touche I, « Copier le diagnostic ») dit pourquoi : fichier introuvable, pas encore chargé, son demandé mais muet. `MANUEL.md` § 5.21, « Ça ne joue pas ? ».

**Variante : l'écran ouvre une page, un portail ou une commande** (1.12.42). Dans la fiche de l'écran, le menu **« Action de l'écran »** : « lien » met le titre de la vidéo en lien dans la barre sous l'écran (un clic sur le titre ouvre la page) ; « portail » et « commande » se déclenchent quand on s'approche, à la « Distance de déclenchement ». La vidéo sert à montrer ce que l'action ouvre. `MANUEL.md` § 5.21, « Action de l'écran ».

**Variante : un écran commun, que le DJ lance** (1.15.44). Dans la fiche de l'écran, le champ **« Écran commun (même image pour tous) »** : « oui, dès le premier visiteur » (tous voient la même image au même endroit, en boucle) ou « oui, quand le DJ la lance » (l'écran attend le bouton **Lancer la vidéo** de la fenêtre DJ). Il faut le serveur de présence et les **durées** : refaire `playlist.json` avec `--video-list` (une vidéo seule : rien à faire). Sur un écran commun, le clic ne met pas en pause. `MANUEL.md` § 5.21, « Écran commun ».

## 18. Poser un modèle 3D à part (un petit `.glb`)

**Je veux poser un objet (une statue, un poste de radio, un meuble) dans ma région sans refaire son modèle.** Une zone « Modèle 3D » charge un fichier `.glb` à l'endroit voulu, avec sa taille et son inclinaison (`MANUEL.md` § 5.23).

Il te faut : ton fichier `.glb` de l'objet, le dossier de ta région (celui où est le `.glb` de la région), Edge ou Chrome pour le viewer.

1. **Ranger le fichier.** Le mettre dans le dossier de la région (par exemple `statue.glb`).
2. **Poser le modèle dans le viewer.** Ouvrir `glb-viewer.html`, ouvrir le `.glb` de la région, **importer ses zones actuelles** (« Importer zones (.json) », `NOM.zones.json`). Type « Modèle 3D (fichier .glb posé à part) », clic à l'endroit voulu, nom du fichier dans « Fichier du modèle (.glb) ». **Pour voir le modèle dans le viewer**, clique sur « Choisir le dossier de la région (aperçu du modèle) » (Edge ou Chrome) et choisis le dossier qui contient le `.glb` de la région : le viewer y lit le modèle, comme les images. Sans ce choix, la zone est posée quand même et exportée correctement, mais le modèle n'apparaît pas dans le viewer.
3. **Régler** : « Taille (1 = telle quelle) », les deux inclinaisons (en degrés) et l'orientation ; cocher « Solide (on ne le traverse pas) » si les visiteurs ne doivent pas passer à travers.
4. **Pour qu'il fasse quelque chose** (par exemple un poste de radio posé sur une zone radio), ne crée pas de zone « Modèle 3D » : renseigne le champ « Fichier du modèle » de la fiche lien, portail, commande, radio ou musique. Un clic sur le modèle d'une radio ou d'une musique ouvre la fenêtre Son.
5. **Exporter, remplacer le fichier de zones, mettre en ligne** : procédure du **§ 16** (étapes 4 à 8). Copier aussi le fichier `.glb` du modèle dans le dossier de la région sur l'hébergement.
6. **Essayer** : ouvrir la page (F5 ou Ctrl+F5) et s'approcher : le modèle se charge à moins de 150 m de sa zone. Avec beaucoup de modèles, réduire cette distance sans refaire la page : `python .\glb2html.py --update --model-lazy 60` (voir `MANUEL.md` § 9.3).

Rien n'apparaît ? La console du navigateur (F12) dit « le modèle … n'a pas pu être lu » : nom de fichier faux, fichier absent en ligne, ou page ouverte depuis le disque (`file://`). `MANUEL.md` § 5.23.

### Variante : poser le modèle sans le viewer, en modifiant le fichier à la main

Même résultat en écrivant la zone à la main dans `NOM.zones.json`, le fichier de zones de la région. La page relit ce fichier à chaque ouverture : `glb2html.py` n'est pas nécessaire, il sert seulement à contrôler ce que tu as écrit.

1. **Garder une copie** : copier `NOM.zones.json` sous un autre nom dans le même dossier (par exemple `NOM.zones.avant.json`).
2. **Ajouter l'entrée du modèle** dans la liste de `NOM.zones.json` lui-même (dans le dossier de la région), avec un éditeur de texte :

```json
{"id": "poste", "label": "Poste", "model": "poste.glb", "x": 3, "y": 0, "z": -4, "yaw": 0, "scale": 1.5, "solid": true}
```

   `x`, `y`, `z` sont l'origine du `.glb` ; `yaw` est en radians. Pour un poste de radio, ajouter `"model": "poste.glb"` à la zone radio existante au lieu de créer une zone.
3. **Contrôler (facultatif)** : `python .\glb2html.py -o "CHEMIN\DOSSIER\NOM.html" --zones-only --zones "CHEMIN\DOSSIER\NOM.zones.json"`. Ici `-o` sert seulement à dire de quelle région il s'agit : `NOM.html` n'a pas besoin d'exister et n'est pas écrit, la coquille `index.html` commune n'est pas touchée. Comme tu lui donnes le fichier même de la région, le script le **lit sans le réécrire** : il annonce « zones déjà en place » et signale les clés refusées (par exemple `radius`, inutile sur un modèle seul). Rien n'est changé dans tes fichiers, les zones `private` y restent.
4. **Copier le `.glb` du modèle** dans le dossier de la région, puis essayer et publier comme au § 16 (étapes 6 à 8).

Si tu donnes à `--zones-only` un **autre** fichier de zones (une liste complète que tu gardes ailleurs), le script écrit le `NOM.zones.json` de la région en **version publique** (zones `private` retirées) et garde l'ancien sous `NOM.zones.json.bak`. De même, `--config-only`, `--update` et la régénération gardent l'ancien `NOM.config.json` sous `NOM.config.json.bak` quand ils le modifient. Un seul `.bak` est gardé : le plus récent.

## 19. Faire un spectacle avec des boutons (scènes du DJ)

Pour changer toutes les lumières d'un clic (allumées, éteintes, couleur, force, mouvement), ou enchaîner musique et lumières, sans rien taper pendant le spectacle.

1. **Pose les projecteurs**, si la région n'en a pas : fenêtre **DJ**, **Ajouter pour le DJ**, **+ Projecteur**. Ajuste avec les flèches, puis **Enregistrer** (§ 36).
2. **Groupe-les** : dans la fiche de ceux qui vont ensemble (**Réglages…**), le même mot dans **Groupe**, par exemple `plateau`.
3. **Règle les lumières** : fenêtre **DJ**, bouton **Régler** d'un projecteur ou d'un groupe. Couleur (un nom ou la palette), force, balayage.
4. **Fais-en une scène** : **Menu**, **Zones**, **Scènes du DJ…**. Coche ce qui doit être allumé, laisse cochée la case **Avec couleur, force et balayage**, donne un nom, **Enregistrer comme scène**. Recommence 3 et 4 pour chaque ambiance, puis **Enregistrer**.
5. **Pour la musique et les attentes**, écris les scènes à la main dans `NOM.scenes.json`, à côté de `NOM.zones.json` : une scène a un `name` et une liste `do` de commandes, par exemple `"light @plateau off"` ou `"light @plateau color red strength 200"`.
6. Copie les deux fichiers sur ton site, recharge la page et ouvre la fenêtre **DJ** : chaque scène a son bouton **▶ Jouer**.

**Une scène n'allume pas tout ?** Chaque visiteur voit huit projecteurs à la fois, les plus proches de lui. Pour une salle qui en a plus : **Menu**, **Objets**, **Zones**, **Lumières…**, **Projecteurs allumés ensemble** (16 au plus), puis **Enregistrer**.

**Les autres ne voient pas mes couleurs ?** Le serveur de présence doit être en 1.17.23 ou plus. Pour allumer et éteindre, la 1.15.70 suffit.

Un exemple complet à copier : `TUTO_DJ.md`, « Démarrage rapide ». Les mêmes commandes depuis une fenêtre du PC : `TUTO_DJ.md` § 7.3.

## 20. Conduire un véhicule, ou rendre un objet pilotable

**Je veux conduire une voiture, une moto, un bateau, un avion, un hélicoptère ou un sous-marin.** Tout visiteur peut le faire, en promenade (touche P ou F).

1. **Monter** : s'approcher à moins de 6 m, cliquer sur le véhicule, puis **Conduire (J)**, ou appuyer sur **J**.
2. **Rouler** : flèches, ou **Z / Q / S / D**. Changer de rapport : **Maj + flèche droite** (plus vite), **Maj + flèche gauche** (moins vite).
3. **Voler** : **Page Haut** monte, **Page Bas** descend et pose. Dans un sous-marin, **Page Bas** plonge et **Page Haut** remonte.
4. **Descendre** : **J**.

Il roule de travers ? **Y**, au volant, tourne son avant de 90° par appui.

**Je veux qu'un objet sans script se conduise.** Il faut être le créateur de la région : `"Creator": true` dans `NOM.config.json`, ou la clé du salon retenue par le navigateur.

1. Cliquer sur l'objet, puis **Rendre pilotable**.
2. Choisir le genre : **Voiture**, **Moto**, **Bateau**, **Engin volant**, **Hélicoptère** ou **Sous-marin**. Une flèche montre l'avant ; le corriger si besoin.
3. Régler la vitesse (**Moins vite**, **Plus vite**) et le bruit du moteur, puis **Essayer**.
4. **Place du conducteur** : au volant, clic long sur l'avatar, le déplacer, puis **Garder cette place pour tous**.
5. **Garder le réglage dans le fichier** : **Exporter région** ou **Exporter tuile** (dans **Menu**, groupe Objets), et remplacer le fichier du site. Une nouvelle conversion de l'OAR refait le GLB : le réglage n'y est plus.

**Régler le véhicule** corrige de même un véhicule de l'OAR. **Ne plus piloter** retire le réglage. Détails : `MANUEL.md` § 5.30.

## 21. Rendre une porte ouvrable

**Je veux qu'une porte sans script s'ouvre au clic** (porte de maison, portière de voiture). Il faut être le créateur de la région (§ 20). Une porte à script de l'OAR s'ouvre déjà : un clic l'ouvre, un clic long montre son menu.

1. En promenade, cliquer sur la porte. Si elle fait partie d'une maison ou d'une voiture, activer d'abord **Élément** dans la bulle, puis cliquer sur le battant.
2. Si la poignée ou la vitre doit suivre : **Ajouter une partie**, puis cliquer dessus.
3. **Rendre ouvrable**, puis **Gonds à gauche**, **Gonds à droite** ou **Coulissante**. La porte bouge aussitôt, pour montrer le résultat.
4. **Régler la porte** : **Inverser**, **Reste ouverte** ou fermeture après quelques secondes, avec ou sans bruit, **Position fermée**, **Ouverture** et **Charnière**.
5. **Porte double** : régler un battant, puis l'autre, puis **Relier à la porte précédente**.
6. **Garder la porte dans le fichier** : **Exporter région** ou **Exporter tuile** (dans **Menu**, groupe Objets), et remplacer le fichier du site. Un objet exporté seul garde aussi ses portes.

Une porte faite d'un seul morceau avec son mur ne peut pas s'ouvrir. Détails : `MANUEL.md` § 7.72.

## 22. S'asseoir, s'allonger, régler la place de son avatar

**Je veux m'asseoir sur un siège, un banc ou un lit.** Tout visiteur peut le faire, en promenade.

1. Cliquer sur l'objet, à 15 m au plus, puis **S'asseoir**. Presque tous les objets ont ce bouton ; sur un mur ou un tapis, il vient en dernier.
2. **Régler la place** : passer en troisième personne, puis **clic long sur son avatar**. Un pavé s'ouvre : tourner, avancer, reculer, **Monter**, **Descendre**, incliner, **Précis** pour les petits pas.
3. **S'allonger** : bouton du même pavé.
4. **Terminé** ferme le pavé. Le navigateur retient la place pour ce siège.
5. **Se lever** : avancer, ou **Espace**.

Les danses et les poses de l'OAR ne sont pas reprises ; pour danser : § 31. Détails : `MANUEL.md` § 7.70.

## 23. Éteindre un feu, une lampe ou un son

**Je veux éteindre un feu ou couper un bruit.** Tout visiteur peut le faire, et cela vaut pour tous ; tout revient quand le salon se vide.

- **Un feu, une bougie, une fumée, une fontaine** : un clic dessus, à 15 m au plus ; un autre clic rallume. Le son et la lumière suivent.
- **Une lampe à script** : un clic sur la lampe, ou sur son interrupteur.
- **Tous les feux** : bouton **Affichage**, en haut à droite, puis **Éteindre tous les feux**.
- **Un son d'ambiance** : **Affichage**, cocher **Sons**, puis cliquer sur le repère du son.
- **Tous les sons, pour soi seulement** : touche **N**.

**Je veux supprimer un son de ma région pour de bon** (créateur de la région, § 20).

1. Cocher **Sons** dans le cartouche Affichage, puis clic long sur le repère ou le rond du son, et **Effacer**. Une erreur se rattrape dans **Menu**, **Effacés**, avec **Restaurer**.
2. **Menu**, **Exporter les zones** : la page télécharge `NOM.zones.json`.
3. Copier ce fichier dans le dossier de la région, à la place de l'ancien, et publier. Le son ne revient pas à la conversion suivante de l'OAR.

Détails : `MANUEL.md` § 5.32, § 7.45 et § 7.72.

## 24. Trouver les portes, véhicules, sièges et téléporteurs d'une région

**Je veux savoir ce qu'il y a à faire dans une région.** Bouton **Affichage**, en haut à droite.

1. Cocher un ou plusieurs genres : portails et téléporteurs, portes, lampes, véhicules, sièges, sons, zones cliquables, ou **Tous**. Les 30 repères les plus proches se voient à travers les murs, avec leur nom et leur distance.
2. **Distance** : ne garder que les plus proches.
3. **Y aller** : clic long sur un repère, puis **S'approcher**.
4. **Téléporteurs de l'OAR** : touche **L**, groupe **Panneaux de la région** ; un clic sur une ligne emmène.
5. **Prendre une photo** : **Écran propre** cache tous les boutons ; **Échap** les ramène.

Une région en tuiles paraît vide au loin ? **Décor détaillé**, dans le cartouche **Qualité** : **Loin** ou **Très loin** (demande plus de mémoire graphique). Les fenêtres se déplacent par leur titre et s'agrandissent par leur coin en bas à droite. Détails : `MANUEL.md` § 7.45.

## 25. Exporter un objet, le retoucher dans Blender, le remettre

**Je veux modifier un objet dans Blender sans perdre ses portes ni son moteur.**

1. Dans la page, **Réglages**, décocher **Compresser les GLB** : Blender ne lit pas tous les fichiers compressés.
2. Cliquer sur l'objet, à 6 m au plus, puis **Exporter**. Pour laisser une partie de côté (le socle d'une voiture) : **Élément**, clic sur la partie, **Effacer**, puis décocher **Élément**, cliquer sur l'objet et **Exporter**.
3. Dans Blender, importer le `.glb` et le retoucher. Ne pas joindre une porte au reste (Ctrl+J) ni appliquer ses transformations (Ctrl+A) : elle ne s'ouvrirait plus.
4. À l'export glTF de Blender, cocher **Include > Data > Custom Properties**.
5. Dans la page, recocher **Compresser les GLB**, puis **Menu**, **Importer GLB**, et poser l'objet avec le pavé.

**Le fichier est refusé, trop lourd ?** La limite est de 50 Mo, comptée après compression quand **Compresser les GLB** est coché. S'il est refusé quand même, réduire la taille de ses images. Détails : `MANUEL.md` § 7.72 et § 7.73.

## 26. Ajouter les portes, véhicules, feux ou lumières à des régions déjà converties

**Je veux que mes anciennes régions profitent des nouveautés, sans tout reconvertir.** `oars2site.py` relit les OAR et refait un seul fichier par région ; ni le GLB ni les réglages ne changent. À lancer depuis le dossier `dist`, une commande par genre :

```powershell
python .\oars2site.py "CHEMIN\OARs" "CHEMIN\Sites" --vehicles-only
```

| Option | Ce qu'elle refait |
| --- | --- |
| `--doors-only` | portes et tiroirs, avec leurs bruits |
| `--lights-only` | lumières, lampes au clic et interrupteurs |
| `--teleports-only` | panneaux de téléportation |
| `--vehicles-only` | véhicules |
| `--slides-only` | objets qui changent d'image |
| `--effects-only` | feux, fumées et fontaines au clic |
| `--sounds-only` | sons d'ambiance : ajoute ceux qui manquent |

Une région déjà faite est sautée ; `--force` la refait.

**Il manque des objets en altitude ou autour de la région** (convertie avant la 1.16.15) : `--missing-objects` reconvertit seulement les régions touchées, en gardant leurs réglages et leurs zones. C'est plus long. Avec `--dry-run`, il les liste sans rien faire.

Détails : `CONVERTIR_OARS.md` § 11.

## 27. Lister les scripts de mes OAR

**Je veux savoir quels scripts contiennent mes OAR, et ce qui marche dans la page.** `scripts_oar.py` lit les OAR sans rien modifier, depuis la racine du dépôt :

```powershell
python .\tools\scripts_oar.py "CHEMIN\OARs" --site "CHEMIN\Sites" --sortie "CHEMIN\scripts_oar.html"
```

1. Ouvrir la page obtenue : chaque script y est **Repris**, **En partie**, **Non repris** ou **Sans objet**, avec des filtres par région et par effet.
2. Cliquer sur une place ouvre la région devant l'objet, si le site est servi.
3. Les fois suivantes, `python .\tools\scripts_oar.py` suffit : il ne relit que les OAR nouveaux ou changés.

L'assistant IA de la page d'accueil lit cette page : la refaire après l'ajout d'une région. Détails : `CONVERTIR_OARS.md` § 12.

## 28. Installer l'assistant IA sur ma page d'accueil

**Je veux qu'une IA réponde aux questions de mes visiteurs.** `assistant_server.py` reçoit la question, cherche dans la documentation de Web_3d et fait répondre une IA, avec les liens. Il connaît Web_3d et la carte de ton site : régions, créateurs, catégories, descriptions, et où il y a du monde.

Il te faut : un ordinateur ou un VPS allumé en permanence, Python 3.8 ou plus, et une IA : la tienne (`llama-server`, ou un autre programme qui parle comme OpenAI), ou un compte gratuit chez Groq ou OpenRouter, qui donne une clé.

1. **Copier deux fichiers** dans un même dossier : `dist/assistant_server.py`, et `docs/samples/assistant.sample.json` renommé en `assistant.json`.
2. **Remplir `assistant.json`** : dans `origins`, l'adresse de ton site (`https://...`, sans barre à la fin) ; dans `services`, tes IA, dans l'ordre où les essayer, chacune avec sa clé dans `key`. Effacer celles que tu n'as pas. Ce fichier contient tes clés : ne jamais le publier.
3. **Vérifier les IA** : chaque IA doit afficher `[OK]`.

```powershell
python .\assistant_server.py --check
```

4. **Poser une question d'essai** :

```powershell
python .\assistant_server.py --question "Comment voler dans une région ?"
```

5. **Le rendre joignable en `https`**, par un relais : un tunnel Cloudflare ou Tailscale Funnel vers `http://localhost:8766`. Puis le lancer avec l'en-tête du relais : `CF-Connecting-IP` pour Cloudflare, `X-Forwarded-For` pour Tailscale. Sans lui, tous les visiteurs comptent pour un seul.

```powershell
python .\assistant_server.py --proxy-header CF-Connecting-IP
```

6. **Ajouter la question à ta page**, avec l'adresse du relais à la place de `ADRESSE_ASSISTANT` :

```html
<form id="q"><input id="t" maxlength="300" size="50"><button>Demander</button></form><div id="r"></div>
<script>
const A = 'https://ADRESSE_ASSISTANT', r = document.getElementById('r');
document.getElementById('q').onsubmit = async e => {
  e.preventDefault(); r.textContent = '...';
  try {
    const x = await fetch(A + '/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: document.getElementById('t').value, lang: 'fr' }) });
    const d = await x.json(); r.textContent = x.ok ? d.answer : 'Pas de réponse pour le moment.';
    for (const s of d.sources || []) {
      const a = document.createElement('a'); a.href = s.url; a.textContent = s.title; r.append(document.createElement('br'), a);
    }
  } catch (_) { r.textContent = 'Assistant injoignable.'; }
};
</script>
```

**Plus tard** : il se relance seul quand `assistant.json` ou le programme change ; **r** puis **Entrée**, dans sa fenêtre, le relance aussi. Il relit la documentation sur GitHub une fois par jour.

**Il ne connaît pas mes régions ?** Au démarrage, sa fenêtre doit dire « Carte : N régions ». Sinon, écrire dans `map`, dans `assistant.json`, le dossier de ton site sur le disque, celui qui contient `regions.json` (`\\` à la place de chaque `\`). Les créateurs et les descriptions viennent de `categories.json` (`MANUEL.md` § 9.23).

**Pas de réponse ?** Sa fenêtre dit pourquoi, IA par IA. « Jetons tous pris par la réflexion » : mettre un `max_tokens` plus grand dans `extra`. Refus 403 : l'adresse du site manque dans `origins`. Détails : `MANUEL.md` § 10.32.

## 29. Écrire une zone à la main dans `NOM.zones.json`

**Je veux ajouter une radio, une musique, un lien, un portail, une image ou une vidéo en éditant le fichier JSON, sans le viewer.** La page lit `NOM.zones.json` à chaque ouverture : rien n'est à refabriquer (sauf une page autonome, § 16, cas C).

1. **Garder une copie** de `NOM.zones.json`, dans le dossier de la région. S'il n'existe pas, le créer avec `[` et `]`.
2. **Prendre la position** : dans la page, en promenade, aller à l'endroit voulu, ouvrir l'aide (touche **H**), choisir **[x, y, z]** à côté de **Copier ma position**, puis cliquer sur ce bouton.
3. **Coller un des blocs ci-dessous** entre les crochets `[` et `]` du fichier, avec une virgule entre deux zones et pas après la dernière. Remplacer `pos` par la position copiée. L'`id` est unique : minuscules, chiffres, `-` et `_`.
4. **Pour une image ou une vidéo**, ajouter environ 1,6 au deuxième nombre de `pos` : c'est le centre du tableau, pas le sol. `yaw` l'oriente, en radians (1.57 : un quart de tour).
5. **Enregistrer, puis F5** dans la page. Publier le fichier, et ceux qu'il cite.

**Une radio (`radio` : le nom, puis l'adresse du flux)**

```json
{
 "id": "ma-radio",
 "label": "Radio",
 "pos": [68.2, 39.0, -823.3],
 "radius": 20,
 "radio": [["Radio", "https://ADRESSE/flux"]]
}
```

**Une musique (`music` : le dossier des fichiers son, avec son `playlist.json`)**

```json
{
 "id": "ma-musique",
 "label": "Music",
 "pos": [68.2, 39.0, -823.3],
 "radius": 20,
 "music": "audio"
}
```

**Un lien vers un site (`link`), sur un panneau**

```json
{
 "id": "mon-site",
 "label": "Web",
 "pos": [68.2, 39.0, -823.3],
 "shape": "board",
 "link": "https://ADRESSE/"
}
```

**Un portail vers une autre région (`portal`)**

```json
{
 "id": "vers-atoll",
 "label": "Atoll",
 "pos": [68.2, 39.0, -823.3],
 "trigger": "both",
 "cone": true,
 "portal": "https://ADRESSE/index.html?region=Atoll/Atoll"
}
```

**Une image sur un mur (`image`)**

```json
{
 "id": "tableau-1",
 "label": "Atoll",
 "pos": [68.2, 40.6, -823.3],
 "yaw": 0,
 "image": "medias/1.jpg",
 "w": 1.5
}
```

**Un écran vidéo (`video`)**

```json
{
 "id": "ecran-1",
 "label": "Clip",
 "pos": [68.2, 40.6, -823.3],
 "yaw": 0,
 "video": "medias/clip.mp4",
 "sound": true,
 "w": 3
}
```

Plus aucune zone dans la page ? Une virgule ou un guillemet manque : remettre la copie. Toutes les clés : `REFERENCE_JSON.md` § 11.4. Pour un modèle 3D : § 18.

## 30. Choisir son avatar, ou apporter le sien

**Je veux changer d'avatar.** Tout visiteur peut le faire.

1. **Réglages** (touche **O**), partie Avatar.
2. Choisir masculin, féminin ou autre, puis cliquer sur une vignette : femme, homme, renard ou forme simple.
3. **Taille** : de 0,20 à 5 m. **Démarche** : celle de l'avatar, ou souple (sur féminin, la marche féminine s'applique d'office).

**Je veux venir avec mon propre avatar.** Il faut un fichier **GLB** ou **VRM** avec un squelette, par exemple un personnage de Grab3D.

1. Réglages, **Mon avatar (GLB)…**, puis **Choisir un fichier…**.
2. La page le contrôle et le montre au repos, en marche, en course et assis. S'il marche de travers : **Corriger le sens**.
3. **Utiliser cet avatar**.

- **Où va le fichier** : il reste dans le navigateur. Pendant la visite, une copie allégée passe par le serveur de présence pour que les autres le voient ; elle est oubliée au départ. Sur un autre site, il faut le choisir de nouveau.
- **Poids** : au-delà de 15 Mo ou de 100 000 triangles, la page prévient que l'affichage peut ralentir.
- **Une autre tenue** : c'est un autre fichier. Les vêtements font partie de l'avatar.

**Les avatars des autres ralentissent ma page.** Réglages, Rendu léger, **Avatars personnels des autres** : proches (20 m) ou aucun.

**Il manque la femme, l'homme et le renard sur mon site ?** Copier le dossier `avatars` de `dist` à côté de `index.html`. Détails : `MANUEL.md` § 7.69.

## 31. Danser, poser une orbe de danse

**Je veux danser.** Cliquer sur une orbe de danse. Un pas, ou un autre clic, arrête. Sans orbe : en 3e personne, clic long sur son propre avatar, puis choisir la danse.

**Je veux poser une orbe.** Il faut être le créateur de la région (§ 20) ou le DJ désigné.

1. En promenade, cliquer **Orbe de danse** : dans la fenêtre **DJ**, ou dans **Menu**, groupe Objets, s'il n'y a pas de fenêtre DJ.
2. La placer avec les flèches, puis **U** pour la poser.
3. **Choisir la danse** : clic long sur l'orbe. Il y a dix danses, la même pour tous ses danseurs.
4. **La garder** quand tout le monde est parti : **Menu**, **Modifiés**, case **Garder** (créateur).
5. **La retirer** : le même bouton, devenu **Retirer l'orbe de danse**.

**Un objet radio ou son peut aussi faire danser** (un poste avec une zone radio ou musique) : cliquer dessus, puis **Faire danser** (créateur).

Dans une page autonome sans serveur de présence, le visiteur est seul : il peut poser l'orbe lui-même. Détails : `MANUEL.md` § 7.69.

## 32. Passer à travers un mur

**Je suis coincé, ou une porte ne s'ouvre pas.** Tout visiteur peut le faire, et cela ne vaut que pour lui.

1. En promenade : **Menu**, groupe Se déplacer, **Passe-muraille**.
2. Avancer : les murs et les objets n'arrêtent plus. Les sols, les étages, les marches et les rampes portent toujours.
3. **Revenir à la normale** : cliquer sur l'étiquette « Passe-muraille ✕ », en haut de l'écran. Quitter la promenade le coupe aussi.

Détails : `MANUEL.md` § 7.69.

## 33. Mettre une région dans un seul fichier

**Je veux donner ma région à quelqu'un, sans site web.** Il reçoit un fichier `.html`, double-clique dessus et se promène.

1. Ouvrir `glb-viewer.html`, du dossier `dist`, dans le navigateur.
2. **Ouvrir dossier glTF**, et choisir le dossier de la région : ses portes, ses lumières et ses véhicules seront dans la page. Avec le `.glb` seul, ils n'y seraient pas.
3. Cliquer **Exporter HTML autonome**.
4. **Vérifier** : double-cliquer sur le fichier obtenu.

La même chose en ligne de commande, depuis le dossier `dist` :

```powershell
python .\glb2html.py "CHEMIN\NOM\NOM.glb" -o "CHEMIN\NOM.html"
```

- **Plus léger** : décocher « Avatars proposés, danses et orbe dans le HTML autonome », ou ajouter `--no-avatars` à la commande (2,7 Mo de moins).
- **Ce qui n'y est pas** : les images des zones image, les modèles posés à part, les listes de musique et les sons d'ambiance. Choisir une région qui n'en dépend pas.
- **Région en tuiles** : pas possible, il faut un seul GLB.
- **Après un changement** : refaire le fichier.

Tableau des différences avec une page de site : `MANUEL.md` § 6.19.

## 34. Faire venir Orbia, le guide IA, dans mes régions

**Je veux une IA dans ma région, qui réponde dans le chat.** Il te faut l'assistant du § 28, qui tourne déjà, et ton serveur de présence en 1.16.98.

1. **Choisir une clé** : un mot de passe de 8 caractères au moins, sans espace ni accent, qui ne sert à rien d'autre. Il est à la place de `CLE` plus bas.
2. **Sur la machine du serveur de présence** : remplacer `presence_server.py`, ajouter `--guide-key CLE` à sa commande de lancement (`lance_presence.sh`, par exemple), puis le relancer.
3. **Sur la machine de l'assistant** : copier `dist/orbia.py` et `dist/assistant_server.py` dans le dossier de l'assistant.
4. **Dans `assistant.json`**, ajouter une virgule après la dernière ligne, puis, avec le nom de la région tel qu'il est sur la carte :

```json
"guide": { "key": "CLE", "regions": ["Nom de la région"] }
```

5. **Vérifier** : chaque ligne doit commencer par `[OK]`.

```powershell
python .\orbia.py --check
```

6. **Lancer**, dans une deuxième fenêtre, celle de l'assistant restant ouverte :

```powershell
python .\orbia.py
```

7. **Entrer dans la région** et attendre 15 à 25 secondes, puis écrire dans le chat : « Orbia, qui a créé cette région ? ».

**Toutes les régions** : `"regions": ["*"]`. **Pas dans celle-ci** : `"noGuide": true` dans son `config.json`. **L'arrêter** : **Ctrl + C** dans sa fenêtre. **La relancer** : **r** puis **Entrée**.

**Lui donner plus de mémoire** : elle se souvient des visiteurs. Dans `assistant.json`, pour une IA locale au grand contexte, ajouter par exemple `"memory": 24000` (des caractères ; 1 500 sans ce réglage). Avec « Orbia, oublie-moi », elle ne s'en sert plus pour ce visiteur ; le journal reste entier.

**Elle ne vient pas ?** Sa fenêtre dit pourquoi. Détails : `MANUEL.md` § 10.33.

## 35. Poser un objet dans une région (importer un GLB)

**Je veux poser, mettre ou ajouter un objet dans la région que je visite** : un meuble, une chaise, une voiture, une statue. Tout visiteur en promenade peut le faire, sauf si le créateur l'a interdit.

1. **Avoir l'objet dans un fichier `.glb`**, de 50 Mo au plus. Des sites en donnent gratuitement : `RESSOURCES_GLB.md`.
2. En promenade, se placer devant l'endroit voulu.
3. **Menu**, en bas à gauche, puis **Importer GLB**, et choisir le fichier. L'objet arrive devant l'avatar.
4. **Le placer** avec le pavé qui s'ouvre : avancer, monter, tourner, changer la taille.
5. **Le reprendre plus tard** : clic sur l'objet, puis **Prendre**. **L'enlever** : clic, puis **Effacer**.

Les autres visiteurs le voient tout de suite. Il disparaît quand la région se vide, sauf si le créateur le garde. Pour retrouver ses objets à la visite suivante : **Menu**, **Versions**, enregistrer sur son disque.

**Le bouton Importer GLB manque ?** Soit la région l'interdit, soit un DJ est actif : les visiteurs ne modifient rien pendant ce temps. **Fichier refusé, trop lourd ?** § 25.

Détails : `MANUEL.md` § 7.72 et § 7.74.

## 36. Ajouter, déplacer ou régler un portail, un tableau ou une lumière dans ma région

Pour le créateur, sans passer par le viewer. Avec Edge ou Chrome, la page ouverte par l'adresse du site.

1. Ouvrir sa région, se promener jusqu'à l'endroit.
2. **Menu**, **Zones** : une étiquette apparaît sur chaque zone.
3. **Cliquer sur l'étiquette** de la zone à déplacer. Son nom s'affiche en haut du pavé.
4. **La déplacer** avec les flèches ; **Précis** pour aller au centimètre. **Annuler les changements de cette zone** la remet comme avant.
5. **Enregistrer** : la première fois, choisir le dossier de la région, celui où est `NOM.zones.json`, et accepter la modification.
6. **Fermer**. Les visiteurs voient le changement en rechargeant la page.

**Pour en ajouter une** :

1. Pour un écran ou un modèle, copier d'abord le fichier dans le dossier de la région.
2. Se placer devant l'endroit. Pour un tableau, regarder le mur.
3. **Menu**, **Zones**, puis choisir le genre dans **Ajouter une zone**.
4. Remplir la fiche : nom, fichier ou adresse. Le résultat se voit aussitôt.
5. Ajuster la place avec les flèches, puis **Enregistrer**.

**Pour poser une image de son PC** :

1. Se placer devant le mur, puis **glisser l'image** depuis son dossier jusqu'au mur, dans la page. Ou **Menu**, **Zones**, **Poser des images…**.
2. Ajuster la place avec les flèches.
3. **Enregistrer** : l'image est copiée dans le dossier `medias` de la région.

Plusieurs images glissées ensemble font un diaporama.

**Pour faire bouger la lumière d'un projecteur** : le choisir, regarder le sol ou le mur, **Ajouter un point au balayage**, regarder ailleurs, recommencer. Vitesse : dans **Réglages**.

**Pour régler la mer** : **Menu**, **Zones**, **Mer…** : niveau, couleur, vagues. Une cave est noyée ? Viser son sol, **Ajouter un trou ici**, régler le rayon ; plusieurs trous pour une cave en longueur. Puis **Enregistrer**.

**Pour voir les faisceaux des projecteurs** : **Menu**, **Objets**, **Zones**, **Lumières…** : cocher **La région s'ouvre de nuit**, régler les faisceaux. Puis **Enregistrer**.

**Pour en changer une** : la choisir, puis **Réglages**. **Copier** en fait une deuxième à côté, **Supprimer** l'enlève.

**Le bouton Zones manque ?** Il faut `"Creator": true` dans `NOM.config.json`, ou la clé du salon. **Une erreur ?** L'ancien fichier est à côté, sous le nom `NOM.zones.bak.json`.

Détails : `MANUEL.md` § 7.77.

## 37. Rendre une région privée, avec un mot de passe

**Je veux que seules les personnes qui ont le mot de passe entrent dans ma région.** À faire sur le PC qui a le dossier du site, avec Edge ou Chrome.

1. Entrer dans la région en créateur (`"Creator": true` dans `NOM.config.json`, ou clé du salon).
2. **Menu**, **Région privée**.
3. Taper le mot de passe, puis **Enregistrer**. La première fois, choisir le dossier de la région.
4. Donner l'adresse et le mot de passe à l'invité.

**Reprendre l'accès après la visite** : même fenêtre, un nouveau mot de passe. L'ancien ne marche plus.

**La rouvrir** : même fenêtre, **Ouvrir à tous**.

**Elle est encore sur la carte ?** Lancer `python glb2html.py --scan-sites DOSSIER_SITES`.

Cela écarte les curieux ; les fichiers de la région ne sont pas chiffrés. Détails : `MANUEL.md` § 7.78.
