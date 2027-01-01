SALLE DE CONCERT / CONCERT HALL
===============================

FRANCAIS
--------
Une salle de concert en 3D (un fichier GLB, une console DJ, un ecran geant, douze projecteurs, cinq grands tableaux) dans un navigateur, sans rien installer pour la visiter.
Produite avec Web_3d (https://github.com/Klaatou/Web_3d, licence MIT).

Pour commencer
  (Vous avez deja ce paquet ? Ne dezippez pas le nouveau zip par-dessus votre dossier : il ecraserait votre config, vos zones et vos images.
   Dezippez-le a part : voir "Mettre a jour un paquet deja publie" plus bas.)
  1. Windows : double-cliquez sur lancer-concert.bat : la salle de concert s'ouvre dans le
     navigateur. Laissez ouverte la fenetre noire qui affiche "Concert sur http://localhost:8000/ - fermez
     cette fenetre pour arreter." tant que vous regardez la region (le numero peut etre un autre que
     8000 si 8000 est deja pris).
     Linux et macOS : ouvrez un terminal dans ce dossier et tapez  sh lancer-concert.sh  (il faut Python 3.7
     ou plus ; arret : Ctrl+C). macOS : on peut aussi double-cliquer sur lancer-concert.command (la premiere
     fois : clic droit, Ouvrir). L'adresse http://localhost:8000/ s'affiche alors dans le terminal.
     (Lanceur macOS essaye par un testeur sous macOS Ventura 13.7.8, avec Firefox 159.0.1 :
     la region s'affiche.)
  2. Adresses utiles (avec le numero de la fenetre noire) :
       http://localhost:8000/                la salle de concert
       http://localhost:8000/aide.html       l'aide des visiteurs (a adapter a votre salle)
       http://localhost:8000/readme.html   la documentation du createur : tout y est detaille
       http://localhost:8000/carte.html    la carte de votre salle (page de presentation : nom, vignette)
       (la carte : remplacez site/vignette.jpg - carre, 320 x 320 pixels - et changez le nom affiche dans site/regions.json ; voir readme.html, section 10)
     LE SPECTACLE : touche P pour entrer, bouton DJ en bas de la page, puis Jouer a cote d'une scene (commencez par la scene 1).
     Il marche sans serveur de presence : chacun le joue alors pour lui seul. Le partager avec tous les visiteurs, le changer : readme.html, section 11.4.
  3. Dans la salle, cinq grands tableaux (images de site/medias/) et une console DJ (site/console_dj.glb) sont poses sur la scene.
     Aucun panneau n'ouvre l'aide (aide.html) : readme.html, section 8, explique comment en ajouter un ou deplacer un tableau ;
     la section 11 explique comment changer les images (noms), la console DJ et les radios (flux, pochettes dans site/radios/). Le fichier console_dj.glb doit rester dans site, a cote de concert.glb.
  4. Pour utiliser VOTRE region a la place : mettez VOTRE GLB dans le dossier site sous le nom concert.glb (il remplace la salle), puis F5.
     Les zones de concert.zones.json (tableaux, console) ne conviendront pas a votre GLB : videz-les (contenu : []) ou deplacez-les (readme.html, section 8).
  5. Un autre nom que "concert" ? Double-cliquez sur renommer-concert.bat (macOS : renommer-concert.command ; Linux : sh renommer-concert.sh NOUVEAU_NOM).

Dossiers
  site/       tout ce qui se publie : copiez le CONTENU de ce dossier sur un hebergement web
              La carte (carte.html) est publiee avec le reste : une fois en ligne, elle est a l'adresse https://VOTRE-SITE/carte.html ; il suffit d'adapter la vignette site/vignette.jpg et le nom dans site/regions.json.
  presence/   le serveur de presence (facultatif : voir les autres visiteurs, chat)
  lancer-concert.bat, renommer-concert.bat   lanceur et renommage (Windows)
  lancer-concert.sh, renommer-concert.sh et les .command   les memes, pour Linux et macOS
Double-cliquer sur site/index.html ne marche pas : un message demande un serveur web.

Origine des elements et licences
  Le logiciel Web_3d est sous licence MIT. Cette licence ne couvre PAS les modeles 3D ni les images de ce paquet.
  Le theatre de concert.glb (objet "ForrestTheater") vient d'un objet nomme "TLG - ForrestTheater - RAKis Freebies 2019", extrait de l'OAR
  "Free House Gallery I" (2008). L'auteur n'est pas identifie avec certitude et la licence d'origine n'est pas connue : il est presente ici
  avec le credit "RAKi's Freebies".
  Auteur ou ayant droit : pour un autre credit ou le retrait de ce modele, ouvrez une "issue" sur https://github.com/Klaatou/Web_3d ou ecrivez
  sur le Discord du projet (lien dans le README du depot) : il sera retire sans delai.
  Si vous republiez ce paquet, verifiez les droits de chaque modele et image avant de le redistribuer.

Mettre a jour un paquet deja publie (nouvelle version)
  Telechargez le nouveau zip, dezippez-le a part, puis copiez dans votre dossier site/ publie SEULEMENT index.html et carte.html. Publiez, puis Ctrl+F5 dans la page.
  Ne remplacez pas : la config (concert.config.json), les zones (concert.zones.json), le modele (concert.glb) et console_dj.glb, medias/, regions.json, vignette.jpg, ni aide.html si vous l'avez adaptee.
  Dossier lib/ : seulement si le nouveau zip a un autre dossier lib/three-... que le votre.
  favicon.ico : recopiez-le seulement si vous n'avez pas pose le votre (un favicon.ico deja a cote de la page est prefere a l'icone incorporee).
  Version affichee (touche I, ligne "Version") : "page" est celle de index.html ; "configuration" est la cle "version" de concert.config.json, a changer a la main si vous voulez (le numero est dans VERSION.txt du zip).
  Serveur de presence : remplacez presence/presence_server.py et relancez-le.
  Paquet d'avant la 1.5.0 : copiez aussi regions.json et vignette.jpg du nouveau zip et adaptez-les (la carte en a besoin).

ENGLISH
-------
A 3D concert hall (a GLB file, a DJ console, a giant screen, twelve spotlights, five large pictures) in a browser, with nothing to install to visit it.
Made with Web_3d (https://github.com/Klaatou/Web_3d, MIT licence).

To start
  (Already have this package? Do not unzip the new zip over your folder: it would overwrite your config, your zones and your images.
   Unzip it somewhere else: see "Updating a package that is already published" below.)
  1. Windows: double-click lancer-concert.bat: the concert hall opens in the browser. Keep open
     the black window that shows "Concert sur http://localhost:8000/ - fermez cette fenetre pour
     arreter." while you look at the region (the number may differ from 8000 if 8000 is already taken).
     Linux and macOS: open a terminal in this folder and type  sh lancer-concert.sh  (Python 3.7 or later
     is needed; stop with Ctrl+C). macOS: you can also double-click lancer-concert.command (the first time:
     right-click, Open). The address http://localhost:8000/ is then shown in the terminal.
     (macOS launcher tried by a tester on macOS Ventura 13.7.8, with Firefox 159.0.1:
     the region is displayed.)
  2. Useful addresses (with the number from the black window):
       http://localhost:8000/                the concert hall
       http://localhost:8000/aide.html       the visitors' help (to adapt to your hall)
       http://localhost:8000/readme.html   the creator's documentation: everything is detailed there
       http://localhost:8000/carte.html    the map of your hall (a presentation page: name, thumbnail)
       (map: replace site/vignette.jpg - square, 320 x 320 pixels - and change the displayed name in site/regions.json; see readme.html, section 10)
     THE SHOW: P key to walk in, DJ button at the bottom of the page, then Play next to a scene (start with scene 1).
     It works without a presence server: each one then plays it for themselves only. Sharing it with all the visitors, changing it: readme.html, section 11.4.
  3. In the hall, five large pictures (images from site/medias/) and a DJ console (site/console_dj.glb) are placed on the stage.
     No panel opens the help (aide.html): readme.html, section 8, explains how to add one or move a picture;
     section 11 explains how to change the pictures (names), the DJ console and the radios (streams, covers in site/radios/).
     The console_dj.glb file must stay in site, next to concert.glb.
  4. To use YOUR region instead: put YOUR GLB in the site folder under the name concert.glb (it replaces the hall), then F5.
     The zones of concert.zones.json (pictures, console) will not fit your GLB: empty them (contents: []) or move them (readme.html, section 8).
  5. A name other than "concert"? Double-click renommer-concert.bat (macOS: renommer-concert.command; Linux: sh renommer-concert.sh NEW_NAME).

Folders
  site/       everything that gets published: copy the CONTENTS of this folder to a web host
              The map (carte.html) is published with the rest: once online, it is at https://YOUR-SITE/carte.html; you only need to adapt the thumbnail site/vignette.jpg and the name in site/regions.json.
  presence/   the presence server (optional: see other visitors, chat)
  lancer-concert.bat, renommer-concert.bat   launcher and renaming (Windows)
  lancer-concert.sh, renommer-concert.sh and the .command files   the same, for Linux and macOS
Double-clicking site/index.html does not work: a message asks for a web server.

Origin of the elements and licences
  The Web_3d software is under the MIT licence. That licence does NOT cover the 3D models or the pictures of this package.
  The theatre in concert.glb (object "ForrestTheater") comes from an object named "TLG - ForrestTheater - RAKis Freebies 2019", extracted from
  the OAR "Free House Gallery I" (2008). The author is not identified with certainty and the original licence is not known: it is shown here
  with the credit "RAKi's Freebies".
  Author or rights holder: for another credit or to have this model removed, open an "issue" on https://github.com/Klaatou/Web_3d or write
  on the project's Discord (link in the repository README): it will be removed without delay.
  If you republish this package, check the rights of each model and picture before you redistribute it.

Updating a package that is already published (new version)
  Download the new zip, unzip it somewhere else, then copy into your published site/ folder ONLY index.html and carte.html. Publish, then Ctrl+F5 in the page.
  Do not replace: the config (concert.config.json), the zones (concert.zones.json), the model (concert.glb) and console_dj.glb, medias/, regions.json, vignette.jpg, nor aide.html if you adapted it.
  lib/ folder: only if the new zip has a different lib/three-... folder from yours.
  favicon.ico: copy it only if you have not placed your own (a favicon.ico already next to the page is preferred to the embedded icon).
  Displayed version (I key, "Version" line): "page" is that of index.html; "configuration" is the "version" key of concert.config.json, to change by hand if you wish (the number is in VERSION.txt of the zip).
  Presence server: replace presence/presence_server.py and restart it.
  Package from before 1.5.0: also copy regions.json and vignette.jpg from the new zip and adapt them (the map needs them).
