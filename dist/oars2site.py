#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""oars2site.py : transforme un dossier de sauvegardes de région OpenSim (.oar, .tgz) en un site web fait avec Web_3d, une région après l'autre.

Pour chaque OAR, il lance les outils existants : oar2glb.py (OAR vers GLB), glb2tiles.py (qui décide seul s'il faut des tuiles), glb2html.py avec
--shared-shell (le dossier de la région), puis, à la fin, glb2html.py --scan-sites (la carte des mondes). Il ne modifie ni les OAR ni les outils.
Une région déjà convertie (son NOM.config.json est plus récent que l'OAR) est sautée ; une région qui échoue est notée dans son journal et la suivante
continue. Journaux et fichiers de travail sont écrits hors du dossier du site. Tous les messages et l'aide : --lang fr|en|auto (python oars2site.py --help).
Mode d'emploi : docs/fr/CONVERTIR_OARS.md (anglais : docs/en/CONVERT_OARS.md).
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden","py.oars2site.banniere":"Werkzeuge: {0} | Website: {1} | Arbeit und Protokolle: {2} | {3} OAR","py.oars2site.bilan":"fertig: {0} konvertiert, {1} übersprungen, {2} fehlgeschlagen. Bericht und Protokolle: {3}","py.oars2site.carte_absente":"ACHTUNG: carte.html in {0} nicht gefunden: die Seite der Weltenkarte wird der Website nicht hinzugefügt","py.oars2site.carte_copiee":"carte.html in die Website kopiert (die Seite der Weltenkarte)","py.oars2site.avatars_copies":"Avatare in die Website kopiert (Auswahl in den Einstellungen)","py.oars2site.desc":"oars2site.py {0}: verwandelt einen Ordner mit OpenSim-Regionssicherungen (.oar, .tgz) in eine Web_3d-Website, eine Region nach der anderen (oar2glb.py, glb2tiles.py, glb2html.py, dann die Weltenkarte).","py.oars2site.dry_carte":"  zu kopieren: carte.html (die Seite der Weltenkarte) -> {0}/","py.oars2site.dry_convertir":"  zu konvertieren: {0} -> {1}/{2}/","py.oars2site.dry_saute":"  übersprungen (bereits konvertiert): {0} -> {1}/{2}/","py.oars2site.epilog":"Beispiele:\n  python oars2site.py \"P:\\Pfad\\OAR\" \"P:\\Pfad\\Website\"\n  python oars2site.py \"P:\\Pfad\\OAR\" \"P:\\Pfad\\Website\" --dry-run        (listet auf, was getan würde, ohne etwas zu schreiben)\n  python oars2site.py \"P:\\Pfad\\OAR\" \"P:\\Pfad\\Website\" --only \"Plage|Chateau\" --tex-size 1024\n\nJede Region liegt danach unter der Adresse  website/index.html?region=NAME/NAME  (jeder statische Webserver). Die veröffentlichte GLB kann von jedem Besucher heruntergeladen werden: siehe docs/fr/CONVERTIR_OARS.md.","py.oars2site.erreur_aucun_oar":"[FEHLER] keine .oar- oder .tgz-Datei zum Konvertieren in {0}.","py.oars2site.erreur_noms_en_double":"[FEHLER] mehrere OAR ergeben denselben Regionsnamen: {0}","py.oars2site.erreur_oar2glb_ancien":"[FEHLER] dieses oar2glb.py ({0}) ist zu alt für {1}: Web_3d aktualisieren ({2} oder neuer).","py.oars2site.erreur_convoar":"[FEHLER] {0} findet convoar nicht: keine Region wird umgewandelt.\n{1}","py.oars2site.erreur_outils_introuvables":"[FEHLER] oar2glb.py, glb2tiles.py und glb2html.py nicht gefunden (gesucht in: {0}). --tools ORDNER verwenden.","py.oars2site.erreur_pas_un_dossier":"[FEHLER] kein Ordner: {0}","py.oars2site.erreur_tex_quality":"[FEHLER] --tex-quality muss zwischen 1 und 95 liegen","py.oars2site.erreur_tex_size":"[FEHLER] --tex-size muss 0 (keine Verkleinerung) sein oder zwischen 16 und 8192 liegen","py.oars2site.help.doors_only":"erstellt nur die Türen (NAME.doors.json) der Regionen neu, die schon in der Website sind: weder GLB noch Konfiguration werden berührt; eine Region, deren Datei neuer als die OAR ist, wird übersprungen, außer mit --force","py.oars2site.help.lights_only":"erstellt nur die Lichter (NAME.lights.json, mit den anklickbaren Lampen) der Regionen neu, die schon in der Site sind: weder GLB noch Konfiguration werden geändert; eine Region, deren Datei neuer als der OAR ist, wird übersprungen, außer mit --force","py.oars2site.lum_nb":"{0} Licht(er), davon {1} anklickbar ({2} s)","py.oars2site.lum_zero":"kein Licht ({0} s)","py.oars2site.lum_bilan":"fertig: {0} Licht(er), davon {1} anklickbar; {2} Region(en) neu erstellt, {3} schon fertig, {4} fehlgeschlagen","py.oars2site.help.dry_run":"listet nur auf, was getan würde, ohne etwas zu schreiben","py.oars2site.help.missing_objects":"erstellt nur die Regionen der Site neu, deren Protokoll entfernte Objekte zeigt, die oar2glb.py seit 1.16.15 behält (in der Höhe oder neben der Region); Einstellungen und Zonen bleiben; nach einer Unterbrechung geht es dort weiter","py.oars2site.objets_a_reprendre":"{0} Region(en) neu zu erstellen, {1} Objekt(e) wiederzugewinnen","py.oars2site.help.force":"erstellt bereits konvertierte Regionen neu (überschreibt die Konfiguration und die Zonen dieser Region)","py.oars2site.help.html_arg":"zusätzliches Argument für glb2html.py (wiederholbar), zum Beispiel --html-arg=--no-credit","py.oars2site.help.keep_work":"behält die Arbeitsdateien jeder Region (GLB, Kacheln)","py.oars2site.help.oar2glb_arg":"zusätzliches Argument für oar2glb.py (wiederholbar), zum Beispiel --oar2glb-arg=--no-pbr","py.oars2site.help.oars":"Ordner mit den zu konvertierenden .oar- oder .tgz-Dateien","py.oars2site.help.only":"regulärer Ausdruck: nur die OAR, deren Name passt (Groß-/Kleinschreibung egal)","py.oars2site.help.pbr_size":"maximale Seitenlänge in Pixeln der PBR-Texturen (Standard 512, wie oar2glb.py; 0 = Originalgröße)","py.oars2site.help.reuse_glb":"wenn NAME.glb bereits neben NAME.oar existiert, wird sie verwendet, statt oar2glb.py zu starten","py.oars2site.help.site":"Ordner der Website (bei Bedarf angelegt); die Shell index.html, lib/, default.json und regions.json liegen in seinem Stammordner","py.oars2site.help.split":"auto: eine Region, die in der Website schon eine einzige GLB ist, bleibt es, sonst entscheidet glb2tiles.py (Standard); never: eine einzige GLB; always: in jedem Fall Kacheln","py.oars2site.help.tex_quality":"komprimiert die gewöhnlichen Texturen als JPEG der Qualität Q, von 1 (stark verschlechtert, sehr leicht) bis 95 (nah am Original), ohne ihre Pixel zu ändern; allein recodiert es alle undurchsichtigen Texturen; mit --tex-size legt es auch die Qualität der verkleinerten Texturen fest (85, wenn nicht angegeben); erfordert oar2glb.py 1.10.21 oder neuer","py.oars2site.help.tex_size":"verkleinert die gewöhnlichen Texturen auf eine Seitenlänge von höchstens N Pixeln (0 = keine Verkleinerung, sonst 16 bis 8192, zum Beispiel 1024, 512, 256); erfordert oar2glb.py 1.10.20 oder neuer","py.oars2site.help.thumbs":"Ordner mit Vorschaubildern NAME.jpg, NAME.png oder NAME.webp (je höchstens 140 KB), neben die Region für die Weltenkarte kopiert","py.oars2site.help.timeout":"bricht einen Schritt nach dieser Anzahl Minuten ab (Standard 0: keine Begrenzung)","py.oars2site.help.tools":"Ordner von oar2glb.py, glb2tiles.py und glb2html.py (Standard: neben diesem Skript, dann dist, web_3d/dist, der aktuelle Ordner)","py.oars2site.help.vendor":"lokaler Ordner von three.js, der an glb2html.py übergeben wird (Offline-Arbeit); Standard: das Verhalten von glb2html.py","py.oars2site.help.work":"Ordner der Arbeitsdateien und Protokolle (Standard: ORDNER_DER_WEBSITE_work, neben dem Ordner der Website, also nie vom Webserver ausgeliefert)","py.oars2site.journal_code_garde":"[Hinweis] oar2glb gab den Code {0} zurück, hat aber eine GLB geschrieben: behalten","py.oars2site.journal_delai":"[ZEITLIMIT überschritten: {0} Min.]","py.oars2site.journal_reutilise":"[Wiederverwendung] {0} unverändert verwendet (oar2glb nicht gestartet)","py.oars2site.msg_deja_fait":"bereits konvertiert (--force zum Neuerstellen)","py.oars2site.msg_glb2html_echec":"glb2html ist fehlgeschlagen (Code {0}): siehe Protokoll","py.oars2site.help.no_compress":"weder die Kacheln noch die GLB der Region komprimieren (standardmäßig geschieht es, mit gltfpack oder über npx mit Node)","py.oars2site.msg_compression":"die Region oder ein Teil ihrer Kacheln konnte nicht komprimiert werden (siehe Protokoll)","py.oars2site.msg_garde_glb":"die Region war eine einzige GLB: sie bleibt es (--split always für Kacheln)","py.oars2site.sans_gltfpack":"ACHTUNG: weder gltfpack noch npx (Node): die Kacheln werden nicht komprimiert, große Regionen wiegen etwa das Doppelte","py.oars2site.msg_glb2tiles_echec":"glb2tiles ist fehlgeschlagen (Code {0}): siehe Protokoll","py.oars2site.msg_glb_voisin":"{0} existiert bereits neben dem OAR: oar2glb würde es überschreiben (verschiebe es, oder verwende --reuse-glb, um es unverändert zu nutzen)","py.oars2site.msg_inattendue":"unerwarteter Fehler: {0}","py.oars2site.msg_oar2glb_echec":"oar2glb ist fehlgeschlagen (Code {0}), keine GLB geschrieben: siehe Protokoll","py.oars2site.portes_hors_site":"{0} OAR ohne Region in der Website: ausgelassen","py.oars2site.portes_deja":"schon erledigt","py.oars2site.portes_a_faire":"zu erledigen","py.oars2site.portes_echec":"FEHLGESCHLAGEN (Code {0}), Protokoll: {1}","py.oars2site.portes_nb":"{0} Tür(en) ({1} s)","py.oars2site.portes_zero":"keine Tür ({0} s)","py.oars2site.portes_bilan":"fertig: {0} Tür(en) in {1} Region(en), {2} Region(en) ohne Tür, {3} schon erledigt, {4} fehlgeschlagen","py.oars2site.tp_bilan":"fertig: {0} Ziel(e) in {1} Region(en), {2} Region(en) ohne Teleporter, {3} schon erledigt, {4} fehlgeschlagen","py.oars2site.tp_zero":"kein Teleporter ({0} s)","py.oars2site.tp_nb":"{0} Ziel(e) ({1} s)","py.oars2site.help.teleports_only":"erstellt nur die Teleporttafeln (NAME.teleports.json) der Regionen neu, die schon in der Website sind: weder GLB noch Konfiguration geändert; eine schon erledigte Region wird übersprungen, außer mit --force","py.oars2site.veh_bilan":"fertig: {0} Fahrzeug(e) in {1} Region(en), {2} Region(en) ohne Fahrzeug, {3} schon erledigt, {4} fehlgeschlagen","py.oars2site.veh_zero":"kein Fahrzeug ({0} s)","py.oars2site.veh_nb":"{0} Fahrzeug(e) ({1} s)","py.oars2site.help.vehicles_only":"erstellt nur die Fahrzeuge (NAME.vehicles.json) der Regionen neu, die schon in der Website sind: weder GLB noch Konfiguration geändert; eine schon erledigte Region wird übersprungen, außer mit --force","py.oars2site.img_bilan":"fertig: {0} Objekt(e) mit wechselndem Bild in {1} Region(en), {2} Region(en) ohne, {3} schon erledigt, {4} fehlgeschlagen","py.oars2site.img_zero":"kein Objekt mit wechselndem Bild ({0} s)","py.oars2site.img_nb":"{0} Objekt(e) mit wechselndem Bild ({1} s)","py.oars2site.help.slides_only":"erstellt nur die Objekte mit wechselndem Bild (NAME.slides.json und NAME.slides/) der Regionen neu, die schon in der Website sind: weder GLB noch Konfiguration geändert; eine schon erledigte Region wird übersprungen, außer mit --force","py.oars2site.help.effects_only":"erneuert nur die Feuer, Rauchquellen und Brunnen per Klick (NAME.effects.json und NAME.effects/) der Regionen, die schon in der Website sind: weder GLB noch config werden berührt; eine schon erledigte Region wird übersprungen, außer mit --force","py.oars2site.fx_nb":"{0} Effekt(e) per Klick ({1} s)","py.oars2site.fx_zero":"kein Effekt per Klick ({0} s)","py.oars2site.fx_bilan":"fertig: {0} Effekt(e) per Klick in {1} Region(en), {2} Region(en) ohne, {3} schon erledigt, {4} fehlgeschlagen","py.oars2site.help.sounds_only":"liest nur die Umgebungsgeräusche der Regionen neu, die schon in der Website sind, und ergänzt die fehlenden in NOM.zones.json: nichts wird entfernt oder ersetzt, weder GLB noch Konfiguration werden berührt; eine schon bearbeitete Region wird übersprungen, außer mit --force","py.oars2site.son_nb":"{0} Geräusch(e) ergänzt, {1} schon vorhanden ({2} s)","py.oars2site.son_bilan":"fertig: {0} Geräusch(e) in {1} Region(en) ergänzt, {2} Region(en) ohne neues Geräusch, {3} schon bearbeitet, {4} fehlgeschlagen","py.oars2site.progres":"[{0}/{1}] {2} ...","py.oars2site.recale":"von Hand gesetzte Zonen: {0} an das neue Modell angepasst, mit Ansicht und Meer (x {1}, y {2}, z {3} m)","py.oars2site.recale_non":"ACHTUNG: Das neue Modell weicht zu stark vom alten ab: von Hand gesetzte Zonen nicht angepasst, bitte prüfen","py.oars2site.scan_echec":"ACHTUNG: --scan-sites ist fehlgeschlagen (Code {0}): siehe {1}","py.oars2site.scan_ok":"regions.json aktualisiert","py.oars2site.statut_echec":"FEHLGESCHLAGEN","py.oars2site.statut_ok":"OK","py.oars2site.statut_saute":"ÜBERSPRUNGEN","py.oars2site.version_inconnue":"unbekannte Version"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.oars2site.banniere":"tools: {0} | site: {1} | work and logs: {2} | {3} OAR(s)","py.oars2site.bilan":"done: {0} converted, {1} skipped, {2} failed. Report and logs: {3}","py.oars2site.carte_absente":"WARNING: carte.html not found in {0}: the world map page is not added to the site","py.oars2site.carte_copiee":"carte.html copied into the site (the world map page)","py.oars2site.avatars_copies":"avatars copied into the site (choice offered in Settings)","py.oars2site.desc":"oars2site.py {0}: turns a folder of OpenSim region backups (.oar, .tgz) into a Web_3d web site, one region after the other (oar2glb.py, glb2tiles.py, glb2html.py, then the world map).","py.oars2site.dry_carte":"  to copy: carte.html (the world map page) -> {0}/","py.oars2site.dry_convertir":"  to convert: {0} -> {1}/{2}/","py.oars2site.dry_saute":"  skipped (already converted): {0} -> {1}/{2}/","py.oars2site.epilog":"Examples:\n  python oars2site.py \"P:\\path\\OARS\" \"P:\\path\\site\"\n  python oars2site.py \"P:\\path\\OARS\" \"P:\\path\\site\" --dry-run        (lists what would be done, writes nothing)\n  python oars2site.py \"P:\\path\\OARS\" \"P:\\path\\site\" --only \"Beach|Castle\" --tex-size 1024\n\nEach region is then at  site/index.html?region=NAME/NAME  (any static web server). The published GLB can be downloaded by any visitor: see docs/en/CONVERT_OARS.md.","py.oars2site.erreur_aucun_oar":"[ERROR] no .oar or .tgz file to convert in {0}.","py.oars2site.erreur_noms_en_double":"[ERROR] several OARs give the same region name: {0}","py.oars2site.erreur_oar2glb_ancien":"[ERROR] this oar2glb.py ({0}) is too old for {1}: update Web_3d ({2} or later).","py.oars2site.erreur_convoar":"[ERROR] {0} cannot find convoar: no region is converted.\n{1}","py.oars2site.erreur_outils_introuvables":"[ERROR] oar2glb.py, glb2tiles.py and glb2html.py not found (looked in: {0}). Use --tools FOLDER.","py.oars2site.erreur_pas_un_dossier":"[ERROR] not a folder: {0}","py.oars2site.erreur_tex_quality":"[ERROR] --tex-quality must be between 1 and 95","py.oars2site.erreur_tex_size":"[ERROR] --tex-size must be 0 (no reduction) or between 16 and 8192","py.oars2site.help.doors_only":"redoes only the doors (NAME.doors.json) of the regions already in the site: neither GLB nor config touched; a region whose file is newer than the OAR is skipped, unless --force","py.oars2site.help.lights_only":"redoes only the lights (NAME.lights.json, with the clickable lamps) of the regions already in the site: neither GLB nor config touched; a region whose file is newer than the OAR is skipped, unless --force","py.oars2site.lum_nb":"{0} light(s), {1} of them clickable ({2} s)","py.oars2site.lum_zero":"no light ({0} s)","py.oars2site.lum_bilan":"done: {0} light(s), {1} of them clickable; {2} region(s) redone, {3} already done, {4} failed","py.oars2site.help.dry_run":"only lists what would be done, writes nothing","py.oars2site.help.missing_objects":"redoes, settings and zones kept, only the regions of the site whose log shows removed objects that oar2glb.py keeps since 1.16.15 (at altitude, or beside the region); if interrupted, resumes where it was","py.oars2site.objets_a_reprendre":"{0} region(s) to redo, {1} object(s) to recover","py.oars2site.help.force":"redoes the regions already converted (overwrites that region's config and zones)","py.oars2site.help.html_arg":"extra argument for glb2html.py (repeatable), for example --html-arg=--no-credit","py.oars2site.help.keep_work":"keeps the work files of each region (GLB, tiles)","py.oars2site.help.oar2glb_arg":"extra argument for oar2glb.py (repeatable), for example --oar2glb-arg=--no-pbr","py.oars2site.help.tiles_arg":"extra argument for glb2tiles.py (repeatable), for example --tiles-arg=--exclude --tiles-arg=\"Freebies 20\"","py.oars2site.help.no_export":"new region: the Export button is hidden from visitors (noExport: true in NOM.config.json); this is the default, except with --html-arg=--update (the existing configuration is kept); when given explicitly, the option also applies to an update","py.oars2site.help.allow_export":"leaves the Export button to visitors (no noExport in NOM.config.json)","py.oars2site.help.oars":"folder holding the .oar or .tgz files to convert","py.oars2site.help.only":"regular expression: only the OARs whose name matches (case ignored)","py.oars2site.help.pbr_size":"maximum side, in pixels, of the PBR textures (default 512, as in oar2glb.py; 0 = original size)","py.oars2site.help.reuse_glb":"if NAME.glb already sits beside NAME.oar, uses it instead of running oar2glb.py","py.oars2site.help.site":"site folder (created if needed); the shell index.html, lib/, default.json and regions.json are at its root","py.oars2site.help.split":"auto: a region that is already a single GLB in the site stays so, otherwise glb2tiles.py decides (default); never: a single GLB; always: tiles in every case","py.oars2site.help.tex_quality":"compresses the ordinary textures as JPEG of quality Q, from 1 (heavily degraded, very light) to 95 (close to the original), without changing their pixels; alone, recompresses every opaque texture; with --tex-size, also sets the quality of the reduced textures (85 if absent); needs oar2glb.py 1.10.21 or later","py.oars2site.help.tex_size":"reduces the ordinary textures to N pixels on a side at most (0 = no reduction, otherwise 16 to 8192, for example 1024, 512, 256); needs oar2glb.py 1.10.20 or later","py.oars2site.help.thumbs":"folder of thumbnails NAME.jpg, NAME.png or NAME.webp (140 KB at most each), copied beside the region for the world map","py.oars2site.help.timeout":"stops one step after this many minutes (default 0: no limit)","py.oars2site.help.tools":"folder of oar2glb.py, glb2tiles.py and glb2html.py (default: beside this script, then dist, web_3d/dist, the current folder)","py.oars2site.help.vendor":"local three.js folder passed to glb2html.py (offline work); default: glb2html.py's own behaviour","py.oars2site.help.work":"folder for work files and logs (default: SITE_FOLDER_work, beside the site folder, so it is never served by the web server)","py.oars2site.journal_code_garde":"[note] oar2glb returned code {0} but wrote a GLB: kept","py.oars2site.journal_delai":"[TIMEOUT after {0} min]","py.oars2site.journal_reutilise":"[reuse] {0} used as is (oar2glb not run)","py.oars2site.msg_deja_fait":"already converted (--force to redo)","py.oars2site.msg_glb2html_echec":"glb2html failed (code {0}): see the log","py.oars2site.help.no_compress":"do not compress the tiles nor the GLB of the region (by default they are, with gltfpack or, through npx, with Node)","py.oars2site.msg_compression":"the region, or some of its tiles, could not be compressed (see the log)","py.oars2site.msg_garde_glb":"the region was a single GLB: it stays so (--split always for tiles)","py.oars2site.sans_gltfpack":"WARNING: neither gltfpack nor npx (Node): the tiles will not be compressed, big regions will weigh about twice as much","py.oars2site.msg_glb2tiles_echec":"glb2tiles failed (code {0}): see the log","py.oars2site.msg_glb_voisin":"{0} already exists beside the OAR: oar2glb would overwrite it (move it, or use --reuse-glb to use it as is)","py.oars2site.msg_inattendue":"unexpected error: {0}","py.oars2site.msg_oar2glb_echec":"oar2glb failed (code {0}), no GLB written: see the log","py.oars2site.portes_hors_site":"{0} OAR(s) without a region in the site: left aside","py.oars2site.portes_deja":"already done","py.oars2site.portes_a_faire":"to do","py.oars2site.portes_echec":"FAILED (code {0}), log: {1}","py.oars2site.portes_nb":"{0} door(s) ({1} s)","py.oars2site.portes_zero":"no door ({0} s)","py.oars2site.portes_bilan":"done: {0} door(s) in {1} region(s), {2} region(s) without doors, {3} already done, {4} failed","py.oars2site.tp_bilan":"done: {0} destination(s) in {1} region(s), {2} region(s) without teleporters, {3} already done, {4} failed","py.oars2site.tp_zero":"no teleporter ({0} s)","py.oars2site.tp_nb":"{0} destination(s) ({1} s)","py.oars2site.help.teleports_only":"only redoes the teleport panels (NOM.teleports.json) of the regions already in the site: neither GLB nor config touched; a region already done is skipped, unless --force","py.oars2site.veh_bilan":"done: {0} vehicle(s) in {1} region(s), {2} region(s) without vehicles, {3} already done, {4} failed","py.oars2site.veh_zero":"no vehicle ({0} s)","py.oars2site.veh_nb":"{0} vehicle(s) ({1} s)","py.oars2site.help.vehicles_only":"only redoes the vehicles (NOM.vehicles.json) of the regions already in the site: neither GLB nor config touched; a region already done is skipped, unless --force","py.oars2site.img_bilan":"done: {0} object(s) that change picture in {1} region(s), {2} region(s) without, {3} already done, {4} failed","py.oars2site.img_zero":"no object that changes picture ({0} s)","py.oars2site.img_nb":"{0} object(s) that change picture ({1} s)","py.oars2site.help.slides_only":"only redoes the objects that change picture (NOM.slides.json and NOM.slides/) of the regions already in the site: neither GLB nor config touched; a region already done is skipped, unless --force","py.oars2site.help.effects_only":"only redoes the fires, smokes and fountains on click (NOM.effects.json and NOM.effects/) of the regions already in the site: neither GLB nor config touched; a region already done is skipped, unless --force","py.oars2site.fx_nb":"{0} effect(s) on click ({1} s)","py.oars2site.fx_zero":"no effect on click ({0} s)","py.oars2site.fx_bilan":"done: {0} effect(s) on click in {1} region(s), {2} region(s) without, {3} already done, {4} failed","py.oars2site.help.sounds_only":"only reads the ambient sounds of the regions already in the site again and adds the missing ones to NOM.zones.json: nothing is removed or replaced, neither GLB nor config touched; a region already done is skipped, unless --force","py.oars2site.son_nb":"{0} sound(s) added, {1} already there ({2} s)","py.oars2site.son_bilan":"done: {0} sound(s) added in {1} region(s), {2} region(s) without a new sound, {3} already done, {4} failed","py.oars2site.progres":"[{0}/{1}] {2} ...","py.oars2site.recale":"zones placed by hand: {0} moved to match the new model, with the view and the sea (x {1}, y {2}, z {3} m)","py.oars2site.recale_non":"WARNING: the new model is too different from the old one: zones placed by hand not moved, to be checked","py.oars2site.scan_echec":"WARNING: --scan-sites failed (code {0}): see {1}","py.oars2site.scan_ok":"regions.json updated","py.oars2site.sons_zones":"sounds: {0} zone(s) added to {2}, {1} already present (kept as they are)","py.oars2site.statut_echec":"FAILED","py.oars2site.statut_ok":"OK","py.oars2site.statut_saute":"SKIPPED","py.oars2site.version_inconnue":"unknown version"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale","py.oars2site.banniere":"herramientas: {0} | sitio: {1} | trabajo y registros: {2} | {3} OAR","py.oars2site.bilan":"terminado: {0} convertida(s), {1} saltada(s), {2} fallida(s). Informe y registros: {3}","py.oars2site.carte_absente":"ATENCIÓN: carte.html no encontrado en {0}: la página del mapa de los mundos no se añade al sitio","py.oars2site.carte_copiee":"carte.html copiado en el sitio (la página del mapa de los mundos)","py.oars2site.avatars_copies":"avatares copiados en el sitio (elección ofrecida en Ajustes)","py.oars2site.desc":"oars2site.py {0}: transforma una carpeta de copias de seguridad de regiones OpenSim (.oar, .tgz) en un sitio web Web_3d, una región tras otra (oar2glb.py, glb2tiles.py, glb2html.py, luego el mapa de los mundos).","py.oars2site.dry_carte":"  por copiar: carte.html (la página del mapa de los mundos) -> {0}/","py.oars2site.dry_convertir":"  por convertir: {0} -> {1}/{2}/","py.oars2site.dry_saute":"  saltado (ya convertido): {0} -> {1}/{2}/","py.oars2site.epilog":"Ejemplos:\n  python oars2site.py \"P:\\ruta\\OAR\" \"P:\\ruta\\sitio\"\n  python oars2site.py \"P:\\ruta\\OAR\" \"P:\\ruta\\sitio\" --dry-run        (lista lo que se haría, sin escribir nada)\n  python oars2site.py \"P:\\ruta\\OAR\" \"P:\\ruta\\sitio\" --only \"Plage|Chateau\" --tex-size 1024\n\nCada región queda luego en la dirección  sitio/index.html?region=NOMBRE/NOMBRE  (cualquier servidor web estático). El GLB publicado puede ser descargado por cualquier visitante: véase docs/fr/CONVERTIR_OARS.md.","py.oars2site.erreur_aucun_oar":"[ERROR] ningún archivo .oar o .tgz que convertir en {0}.","py.oars2site.erreur_noms_en_double":"[ERROR] varios OAR dan el mismo nombre de región: {0}","py.oars2site.erreur_oar2glb_ancien":"[ERROR] este oar2glb.py ({0}) es demasiado antiguo para {1}: actualiza Web_3d ({2} o más reciente).","py.oars2site.erreur_convoar":"[ERROR] {0} no encuentra convoar: no se convierte ninguna región.\n{1}","py.oars2site.erreur_outils_introuvables":"[ERROR] oar2glb.py, glb2tiles.py y glb2html.py no encontrados (buscados en: {0}). Usa --tools CARPETA.","py.oars2site.erreur_pas_un_dossier":"[ERROR] no es una carpeta: {0}","py.oars2site.erreur_tex_quality":"[ERROR] --tex-quality debe estar entre 1 y 95","py.oars2site.erreur_tex_size":"[ERROR] --tex-size debe valer 0 (sin reducción) o estar entre 16 y 8192","py.oars2site.help.doors_only":"rehace solo las puertas (NOMBRE.doors.json) de las regiones que ya están en el sitio: no se tocan ni el GLB ni la configuración; una región cuyo archivo es más reciente que el OAR se salta, salvo con --force","py.oars2site.help.lights_only":"rehace solo las luces (NOMBRE.lights.json, con las lámparas de clic) de las regiones ya presentes en el sitio: ni GLB ni configuración modificados; una región cuyo archivo es más reciente que el OAR se omite, salvo --force","py.oars2site.lum_nb":"{0} luz(ces), {1} de ellas con clic ({2} s)","py.oars2site.lum_zero":"ninguna luz ({0} s)","py.oars2site.lum_bilan":"terminado: {0} luz(ces), {1} de ellas con clic; {2} región(es) rehecha(s), {3} ya hecha(s), {4} con error","py.oars2site.help.dry_run":"lista solo lo que se haría, sin escribir nada","py.oars2site.help.missing_objects":"rehace, conservando ajustes y zonas, solo las regiones del sitio cuyo registro muestra objetos retirados que oar2glb.py conserva desde la 1.16.15 (en altura o al lado de la región); si se interrumpe, continúa donde estaba","py.oars2site.objets_a_reprendre":"{0} región(es) por rehacer, {1} objeto(s) por recuperar","py.oars2site.help.force":"rehace las regiones ya convertidas (sobrescribe la configuración y las zonas de esta región)","py.oars2site.help.html_arg":"argumento adicional para glb2html.py (repetible), por ejemplo --html-arg=--no-credit","py.oars2site.help.keep_work":"conserva los archivos de trabajo de cada región (GLB, teselas)","py.oars2site.help.oar2glb_arg":"argumento adicional para oar2glb.py (repetible), por ejemplo --oar2glb-arg=--no-pbr","py.oars2site.help.oars":"carpeta que contiene los archivos .oar o .tgz que convertir","py.oars2site.help.only":"expresión regular: solo los OAR cuyo nombre coincide (sin distinguir mayúsculas de minúsculas)","py.oars2site.help.pbr_size":"lado máximo, en píxeles, de las texturas PBR (por defecto 512, como oar2glb.py; 0 = tamaño original)","py.oars2site.help.reuse_glb":"si NOMBRE.glb ya existe junto a NOMBRE.oar, lo usa en lugar de lanzar oar2glb.py","py.oars2site.help.site":"carpeta del sitio (creada si hace falta); la carcasa index.html, lib/, default.json y regions.json están en su raíz","py.oars2site.help.split":"auto: una región que ya es un solo GLB en el sitio lo sigue siendo; si no, decide glb2tiles.py (por defecto); never: un solo GLB; always: teselas en todos los casos","py.oars2site.help.tex_quality":"comprime las texturas ordinarias en JPEG de calidad Q, de 1 (muy degradado, muy ligero) a 95 (cercano al original), sin cambiar sus píxeles; solo, recomprime todas las texturas opacas; con --tex-size, fija también la calidad de las texturas reducidas (85 si falta); requiere oar2glb.py 1.10.21 o más reciente","py.oars2site.help.tex_size":"reduce las texturas ordinarias a un lado de N píxeles como máximo (0 = sin reducción, si no de 16 a 8192, por ejemplo 1024, 512, 256); requiere oar2glb.py 1.10.20 o más reciente","py.oars2site.help.thumbs":"carpeta de miniaturas NOMBRE.jpg, NOMBRE.png o NOMBRE.webp (140 KB como máximo cada una), copiadas junto a la región para el mapa de los mundos","py.oars2site.help.timeout":"detiene una etapa tras este número de minutos (por defecto 0: sin límite)","py.oars2site.help.tools":"carpeta de oar2glb.py, glb2tiles.py y glb2html.py (por defecto: junto a este script, luego dist, web_3d/dist, la carpeta actual)","py.oars2site.help.vendor":"carpeta local de three.js pasada a glb2html.py (trabajo sin conexión); por defecto: el comportamiento de glb2html.py","py.oars2site.help.work":"carpeta de los archivos de trabajo y de los registros (por defecto: CARPETA_SITIO_work, junto a la carpeta del sitio, por tanto nunca servida por el servidor web)","py.oars2site.journal_code_garde":"[nota] oar2glb devolvió el código {0} pero escribió un GLB: conservado","py.oars2site.journal_delai":"[PLAZO superado: {0} min]","py.oars2site.journal_reutilise":"[reutilización] {0} usado tal cual (oar2glb no lanzado)","py.oars2site.msg_deja_fait":"ya convertido (--force para rehacer)","py.oars2site.msg_glb2html_echec":"glb2html ha fallado (código {0}): véase el registro","py.oars2site.help.no_compress":"no comprimir las teselas ni el GLB de la región (por defecto se comprimen, con gltfpack o, mediante npx, con Node)","py.oars2site.msg_compression":"la región, o parte de sus teselas, no se pudo comprimir (ver el registro)","py.oars2site.msg_garde_glb":"la región era un solo GLB: lo sigue siendo (--split always para teselas)","py.oars2site.sans_gltfpack":"ATENCIÓN: ni gltfpack ni npx (Node): las teselas no se comprimirán, las regiones grandes pesarán más o menos el doble","py.oars2site.msg_glb2tiles_echec":"glb2tiles ha fallado (código {0}): véase el registro","py.oars2site.msg_glb_voisin":"{0} ya existe junto al OAR: oar2glb lo sobrescribiría (muévelo, o usa --reuse-glb para usarlo tal cual)","py.oars2site.msg_inattendue":"error inesperado: {0}","py.oars2site.msg_oar2glb_echec":"oar2glb ha fallado (código {0}), ningún GLB escrito: véase el registro","py.oars2site.portes_hors_site":"{0} OAR sin región en el sitio: dejado(s) de lado","py.oars2site.portes_deja":"ya hecho","py.oars2site.portes_a_faire":"por hacer","py.oars2site.portes_echec":"FALLO (código {0}), registro: {1}","py.oars2site.portes_nb":"{0} puerta(s) ({1} s)","py.oars2site.portes_zero":"ninguna puerta ({0} s)","py.oars2site.portes_bilan":"terminado: {0} puerta(s) en {1} región(es), {2} región(es) sin puertas, {3} ya hecha(s), {4} fallida(s)","py.oars2site.tp_bilan":"terminado: {0} destino(s) en {1} región(es), {2} región(es) sin teletransportador, {3} ya hecha(s), {4} con error","py.oars2site.tp_zero":"ningún teletransportador ({0} s)","py.oars2site.tp_nb":"{0} destino(s) ({1} s)","py.oars2site.help.teleports_only":"rehace solo los paneles de teletransporte (NOMBRE.teleports.json) de las regiones que ya están en el sitio: ni GLB ni configuración modificados; una región ya hecha se salta, salvo con --force","py.oars2site.veh_bilan":"terminado: {0} vehículo(s) en {1} región(es), {2} región(es) sin vehículo, {3} ya hecha(s), {4} con error","py.oars2site.veh_zero":"ningún vehículo ({0} s)","py.oars2site.veh_nb":"{0} vehículo(s) ({1} s)","py.oars2site.help.vehicles_only":"rehace solo los vehículos (NOMBRE.vehicles.json) de las regiones que ya están en el sitio: ni GLB ni configuración modificados; una región ya hecha se salta, salvo con --force","py.oars2site.img_bilan":"terminado: {0} objeto(s) que cambian de imagen en {1} región(es), {2} región(es) sin ellos, {3} ya hecha(s), {4} con error","py.oars2site.img_zero":"ningún objeto que cambie de imagen ({0} s)","py.oars2site.img_nb":"{0} objeto(s) que cambian de imagen ({1} s)","py.oars2site.help.slides_only":"rehace solo los objetos que cambian de imagen (NOMBRE.slides.json y NOMBRE.slides/) de las regiones que ya están en el sitio: ni GLB ni configuración modificados; una región ya hecha se salta, salvo con --force","py.oars2site.help.effects_only":"rehace solo los fuegos, humos y fuentes con un clic (NOMBRE.effects.json y NOMBRE.effects/) de las regiones que ya están en el sitio: ni el GLB ni el config se tocan; una región ya hecha se salta, salvo con --force","py.oars2site.fx_nb":"{0} efecto(s) con un clic ({1} s)","py.oars2site.fx_zero":"ningún efecto con un clic ({0} s)","py.oars2site.fx_bilan":"terminado: {0} efecto(s) con un clic en {1} región(es), {2} región(es) sin, {3} ya hecha(s), {4} con error","py.oars2site.help.sounds_only":"solo relee los sonidos de ambiente de las regiones que ya están en el sitio y añade a NOM.zones.json los que faltan: no se quita ni se reemplaza nada, no se tocan ni el GLB ni la configuración; una región ya hecha se omite, salvo con --force","py.oars2site.son_nb":"{0} sonido(s) añadido(s), {1} ya presente(s) ({2} s)","py.oars2site.son_bilan":"terminado: {0} sonido(s) añadido(s) en {1} región(es), {2} región(es) sin sonido nuevo, {3} ya hecha(s), {4} con error","py.oars2site.progres":"[{0}/{1}] {2} ...","py.oars2site.recale":"zonas puestas a mano: {0} ajustadas al nuevo modelo, con la vista y el mar (x {1}, y {2}, z {3} m)","py.oars2site.recale_non":"ATENCIÓN: el nuevo modelo es demasiado distinto del antiguo: zonas puestas a mano no ajustadas, hay que comprobarlas","py.oars2site.scan_echec":"ATENCIÓN: --scan-sites ha fallado (código {0}): véase {1}","py.oars2site.scan_ok":"regions.json actualizado","py.oars2site.statut_echec":"FALLO","py.oars2site.statut_ok":"OK","py.oars2site.statut_saute":"SALTADO","py.oars2site.version_inconnue":"versión desconocida"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.oars2site.banniere":"outils : {0} | site : {1} | travail et journaux : {2} | {3} OAR","py.oars2site.bilan":"terminé : {0} convertie(s), {1} sautée(s), {2} en échec. Rapport et journaux : {3}","py.oars2site.carte_absente":"ATTENTION : carte.html introuvable dans {0} : la page de la carte des mondes n'est pas ajoutée au site","py.oars2site.carte_copiee":"carte.html copiée dans le site (la page de la carte des mondes)","py.oars2site.avatars_copies":"avatars copiés dans le site (choix proposé dans Réglages)","py.oars2site.desc":"oars2site.py {0} : transforme un dossier de sauvegardes de région OpenSim (.oar, .tgz) en un site web Web_3d, une région après l'autre (oar2glb.py, glb2tiles.py, glb2html.py, puis la carte des mondes).","py.oars2site.dry_carte":"  à copier : carte.html (la page de la carte des mondes) -> {0}/","py.oars2site.dry_convertir":"  à convertir : {0} -> {1}/{2}/","py.oars2site.dry_saute":"  sauté (déjà converti) : {0} -> {1}/{2}/","py.oars2site.epilog":"Exemples :\n  python oars2site.py \"P:\\chemin\\OAR\" \"P:\\chemin\\site\"\n  python oars2site.py \"P:\\chemin\\OAR\" \"P:\\chemin\\site\" --dry-run        (liste ce qui serait fait, sans rien écrire)\n  python oars2site.py \"P:\\chemin\\OAR\" \"P:\\chemin\\site\" --only \"Plage|Chateau\" --tex-size 1024\n\nChaque région est ensuite à l'adresse  site/index.html?region=NOM/NOM  (n'importe quel serveur web statique). Le GLB publié peut être téléchargé par tout visiteur : voir docs/fr/CONVERTIR_OARS.md.","py.oars2site.erreur_aucun_oar":"[ERREUR] aucun fichier .oar ou .tgz à convertir dans {0}.","py.oars2site.erreur_noms_en_double":"[ERREUR] plusieurs OAR donnent le même nom de région : {0}","py.oars2site.erreur_oar2glb_ancien":"[ERREUR] cet oar2glb.py ({0}) est trop ancien pour {1} : mets Web_3d à jour ({2} ou plus récent).","py.oars2site.erreur_convoar":"[ERREUR] {0} ne trouve pas convoar : aucune région n'est convertie.\n{1}","py.oars2site.erreur_outils_introuvables":"[ERREUR] oar2glb.py, glb2tiles.py et glb2html.py introuvables (cherchés dans : {0}). Utilise --tools DOSSIER.","py.oars2site.erreur_pas_un_dossier":"[ERREUR] ce n'est pas un dossier : {0}","py.oars2site.erreur_tex_quality":"[ERREUR] --tex-quality doit être compris entre 1 et 95","py.oars2site.erreur_tex_size":"[ERREUR] --tex-size doit valoir 0 (pas de réduction) ou être compris entre 16 et 8192","py.oars2site.help.doors_only":"refait seulement les portes (NOM.doors.json) des régions déjà dans le site : ni GLB ni config touchés ; une région dont le fichier est plus récent que l'OAR est sautée, sauf --force","py.oars2site.help.lights_only":"refait seulement les lumières (NOM.lights.json, avec les lampes au clic) des régions déjà dans le site : ni GLB ni config touchés ; une région dont le fichier est plus récent que l'OAR est sautée, sauf --force","py.oars2site.lum_nb":"{0} lumière(s), dont {1} au clic ({2} s)","py.oars2site.lum_zero":"aucune lumière ({0} s)","py.oars2site.lum_bilan":"terminé : {0} lumière(s), dont {1} au clic ; {2} région(s) refaite(s), {3} déjà faite(s), {4} en échec","py.oars2site.help.dry_run":"liste seulement ce qui serait fait, sans rien écrire","py.oars2site.help.missing_objects":"refait, réglages et zones gardés, seulement les régions du site dont le journal montre des objets retirés que oar2glb.py garde depuis la 1.16.15 (en altitude, ou à côté de la région) ; interrompu, reprend où il en était","py.oars2site.objets_a_reprendre":"{0} région(s) à refaire, {1} objet(s) à reprendre","py.oars2site.help.force":"refait les régions déjà converties (écrase la config et les zones de cette région)","py.oars2site.help.html_arg":"argument supplémentaire pour glb2html.py (répétable), par exemple --html-arg=--no-credit","py.oars2site.help.keep_work":"garde les fichiers de travail de chaque région (GLB, tuiles)","py.oars2site.help.oar2glb_arg":"argument supplémentaire pour oar2glb.py (répétable), par exemple --oar2glb-arg=--no-pbr","py.oars2site.help.tiles_arg":"argument supplémentaire pour glb2tiles.py (répétable), par exemple --tiles-arg=--exclude --tiles-arg=\"Freebies 20\"","py.oars2site.help.no_export":"région neuve : le bouton Exporter est caché aux visiteurs (noExport: true dans NOM.config.json) ; c'est le défaut, sauf avec --html-arg=--update (la configuration existante est gardée) ; donnée explicitement, l'option s'applique aussi à une mise à jour","py.oars2site.help.allow_export":"laisse le bouton Exporter aux visiteurs (noExport absent de NOM.config.json)","py.oars2site.help.oars":"dossier qui contient les fichiers .oar ou .tgz à convertir","py.oars2site.help.only":"expression régulière : seulement les OAR dont le nom correspond (casse ignorée)","py.oars2site.help.pbr_size":"côté maximal, en pixels, des textures PBR (défaut 512, comme oar2glb.py ; 0 = taille d'origine)","py.oars2site.help.reuse_glb":"si NOM.glb existe déjà à côté de NOM.oar, l'utilise au lieu de lancer oar2glb.py","py.oars2site.help.site":"dossier du site (créé si besoin) ; la coquille index.html, lib/, default.json et regions.json sont à sa racine","py.oars2site.help.split":"auto : une région déjà en un seul GLB dans le site le reste, sinon glb2tiles.py décide (défaut) ; never : un seul GLB ; always : des tuiles dans tous les cas","py.oars2site.help.tex_quality":"compresse les textures ordinaires en JPEG de qualité Q, de 1 (très dégradé, très léger) à 95 (proche de l'original), sans changer leurs pixels ; seul, recompresse toutes les textures opaques ; avec --tex-size, règle aussi la qualité des textures réduites (85 si absent) ; demande oar2glb.py 1.10.21 ou plus récent","py.oars2site.help.tex_size":"réduit les textures ordinaires à N pixels de côté au plus (0 = pas de réduction, sinon de 16 à 8192, par exemple 1024, 512, 256) ; demande oar2glb.py 1.10.20 ou plus récent","py.oars2site.help.thumbs":"dossier de vignettes NOM.jpg, NOM.png ou NOM.webp (140 Ko au plus chacune), copiées à côté de la région pour la carte des mondes","py.oars2site.help.timeout":"arrête une étape après ce nombre de minutes (défaut 0 : pas de limite)","py.oars2site.help.tools":"dossier de oar2glb.py, glb2tiles.py et glb2html.py (défaut : à côté de ce script, puis dist, web_3d/dist, le dossier courant)","py.oars2site.help.vendor":"dossier local de three.js transmis à glb2html.py (travail hors ligne) ; défaut : le comportement de glb2html.py","py.oars2site.help.work":"dossier des fichiers de travail et des journaux (défaut : DOSSIER_SITE_work, à côté du dossier du site, donc jamais servi par le serveur web)","py.oars2site.journal_code_garde":"[note] oar2glb a rendu le code {0} mais a écrit un GLB : gardé","py.oars2site.journal_delai":"[DÉLAI dépassé : {0} min]","py.oars2site.journal_reutilise":"[réutilisation] {0} utilisé tel quel (oar2glb non lancé)","py.oars2site.msg_deja_fait":"déjà converti (--force pour refaire)","py.oars2site.msg_glb2html_echec":"glb2html a échoué (code {0}) : voir le journal","py.oars2site.help.no_compress":"ne pas compresser les tuiles ni le GLB de la région (par défaut ils le sont, avec gltfpack ou, par npx, avec Node)","py.oars2site.msg_compression":"la région, ou une partie de ses tuiles, n'a pas pu être compressée (voir le journal)","py.oars2site.msg_garde_glb":"la région était en un seul GLB : elle le reste (--split always pour des tuiles)","py.oars2site.sans_gltfpack":"ATTENTION : ni gltfpack ni npx (Node) : les tuiles ne seront pas compressées, les grosses régions pèseront environ le double","py.oars2site.msg_glb2tiles_echec":"glb2tiles a échoué (code {0}) : voir le journal","py.oars2site.msg_glb_voisin":"{0} existe déjà à côté de l'OAR : oar2glb l'écraserait (déplace-le, ou utilise --reuse-glb pour l'utiliser tel quel)","py.oars2site.msg_inattendue":"erreur inattendue : {0}","py.oars2site.msg_oar2glb_echec":"oar2glb a échoué (code {0}), aucun GLB écrit : voir le journal","py.oars2site.portes_hors_site":"{0} OAR sans région dans le site : laissé(s) de côté","py.oars2site.portes_deja":"déjà fait","py.oars2site.portes_a_faire":"à faire","py.oars2site.portes_echec":"ÉCHEC (code {0}), journal : {1}","py.oars2site.portes_nb":"{0} porte(s) ({1} s)","py.oars2site.portes_zero":"aucune porte ({0} s)","py.oars2site.portes_bilan":"terminé : {0} porte(s) dans {1} région(s), {2} région(s) sans porte, {3} déjà faite(s), {4} en échec","py.oars2site.tp_bilan":"terminé : {0} destination(s) dans {1} région(s), {2} région(s) sans téléporteur, {3} déjà faite(s), {4} en échec","py.oars2site.tp_zero":"aucun téléporteur ({0} s)","py.oars2site.tp_nb":"{0} destination(s) ({1} s)","py.oars2site.help.teleports_only":"refait seulement les panneaux de téléportation (NOM.teleports.json) des régions déjà dans le site : ni GLB ni config touchés ; une région déjà faite est sautée, sauf --force","py.oars2site.veh_bilan":"terminé : {0} véhicule(s) dans {1} région(s), {2} région(s) sans véhicule, {3} déjà faite(s), {4} en échec","py.oars2site.veh_zero":"aucun véhicule ({0} s)","py.oars2site.veh_nb":"{0} véhicule(s) ({1} s)","py.oars2site.help.vehicles_only":"refait seulement les véhicules (NOM.vehicles.json) des régions déjà dans le site : ni GLB ni config touchés ; une région déjà faite est sautée, sauf --force","py.oars2site.img_bilan":"terminé : {0} objet(s) qui changent d'image dans {1} région(s), {2} région(s) sans, {3} déjà faite(s), {4} en échec","py.oars2site.img_zero":"aucun objet qui change d'image ({0} s)","py.oars2site.img_nb":"{0} objet(s) qui changent d'image ({1} s)","py.oars2site.help.slides_only":"refait seulement les objets qui changent d'image (NOM.slides.json et NOM.slides/) des régions déjà dans le site : ni GLB ni config touchés ; une région déjà faite est sautée, sauf --force","py.oars2site.help.effects_only":"refait seulement les feux, fumées et fontaines au clic (NOM.effects.json et NOM.effects/) des régions déjà dans le site : ni GLB ni config touchés ; une région déjà faite est sautée, sauf --force","py.oars2site.fx_nb":"{0} effet(s) au clic ({1} s)","py.oars2site.fx_zero":"aucun effet au clic ({0} s)","py.oars2site.fx_bilan":"terminé : {0} effet(s) au clic dans {1} région(s), {2} région(s) sans, {3} déjà faite(s), {4} en échec","py.oars2site.help.sounds_only":"relit seulement les sons d'ambiance des régions déjà dans le site et ajoute à NOM.zones.json ceux qui n'y sont pas : rien n'est retiré ni remplacé, ni GLB ni config touchés ; une région déjà faite est sautée, sauf --force","py.oars2site.son_nb":"{0} son(s) ajouté(s), {1} déjà là ({2} s)","py.oars2site.son_bilan":"terminé : {0} son(s) ajouté(s) dans {1} région(s), {2} région(s) sans nouveau son, {3} déjà faite(s), {4} en échec","py.oars2site.progres":"[{0}/{1}] {2} ...","py.oars2site.recale":"zones posées à la main : {0} recalée(s) sur le nouveau modèle, avec la vue et la mer (x {1}, y {2}, z {3} m)","py.oars2site.recale_non":"ATTENTION : le nouveau modèle ressemble trop peu à l'ancien : zones posées à la main non recalées, à vérifier","py.oars2site.scan_echec":"ATTENTION : --scan-sites a échoué (code {0}) : voir {1}","py.oars2site.scan_ok":"regions.json mis à jour","py.oars2site.sons_zones":"sons : {0} zone(s) ajoutée(s) à {2}, {1} déjà présente(s) (gardée(s) telle(s) quelle(s))","py.oars2site.statut_echec":"ÉCHEC","py.oars2site.statut_ok":"OK","py.oars2site.statut_saute":"SAUTÉ","py.oars2site.version_inconnue":"version inconnue"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce","py.oars2site.banniere":"strumenti: {0} | sito: {1} | lavoro e registri: {2} | {3} OAR","py.oars2site.bilan":"terminato: {0} convertita/e, {1} saltata/e, {2} fallita/e. Rapporto e registri: {3}","py.oars2site.carte_absente":"ATTENZIONE: carte.html non trovato in {0}: la pagina della mappa dei mondi non viene aggiunta al sito","py.oars2site.carte_copiee":"carte.html copiato nel sito (la pagina della mappa dei mondi)","py.oars2site.avatars_copies":"avatar copiati nel sito (scelta proposta nelle Impostazioni)","py.oars2site.desc":"oars2site.py {0}: trasforma una cartella di backup di regioni OpenSim (.oar, .tgz) in un sito web Web_3d, una regione dopo l'altra (oar2glb.py, glb2tiles.py, glb2html.py, poi la mappa dei mondi).","py.oars2site.dry_carte":"  da copiare: carte.html (la pagina della mappa dei mondi) -> {0}/","py.oars2site.dry_convertir":"  da convertire: {0} -> {1}/{2}/","py.oars2site.dry_saute":"  saltato (già convertito): {0} -> {1}/{2}/","py.oars2site.epilog":"Esempi:\n  python oars2site.py \"P:\\percorso\\OAR\" \"P:\\percorso\\sito\"\n  python oars2site.py \"P:\\percorso\\OAR\" \"P:\\percorso\\sito\" --dry-run        (elenca ciò che verrebbe fatto, senza scrivere nulla)\n  python oars2site.py \"P:\\percorso\\OAR\" \"P:\\percorso\\sito\" --only \"Plage|Chateau\" --tex-size 1024\n\nOgni regione si trova poi all'indirizzo  sito/index.html?region=NOME/NOME  (qualsiasi server web statico). Il GLB pubblicato può essere scaricato da qualsiasi visitatore: vedi docs/fr/CONVERTIR_OARS.md.","py.oars2site.erreur_aucun_oar":"[ERRORE] nessun file .oar o .tgz da convertire in {0}.","py.oars2site.erreur_noms_en_double":"[ERRORE] più OAR danno lo stesso nome di regione: {0}","py.oars2site.erreur_oar2glb_ancien":"[ERRORE] questo oar2glb.py ({0}) è troppo vecchio per {1}: aggiorna Web_3d ({2} o più recente).","py.oars2site.erreur_convoar":"[ERRORE] {0} non trova convoar: nessuna regione viene convertita.\n{1}","py.oars2site.erreur_outils_introuvables":"[ERRORE] oar2glb.py, glb2tiles.py e glb2html.py non trovati (cercati in: {0}). Usa --tools CARTELLA.","py.oars2site.erreur_pas_un_dossier":"[ERRORE] non è una cartella: {0}","py.oars2site.erreur_tex_quality":"[ERRORE] --tex-quality deve essere compreso tra 1 e 95","py.oars2site.erreur_tex_size":"[ERRORE] --tex-size deve valere 0 (nessuna riduzione) o essere compreso tra 16 e 8192","py.oars2site.help.doors_only":"rifà solo le porte (NOME.doors.json) delle regioni già nel sito: né GLB né configurazione toccati; una regione il cui file è più recente dell'OAR viene saltata, salvo --force","py.oars2site.help.lights_only":"rifà solo le luci (NOME.lights.json, con le lampade cliccabili) delle regioni già nel sito: né GLB né configurazione modificati; una regione il cui file è più recente dell'OAR viene saltata, salvo --force","py.oars2site.lum_nb":"{0} luce/i, di cui {1} con clic ({2} s)","py.oars2site.lum_zero":"nessuna luce ({0} s)","py.oars2site.lum_bilan":"terminato: {0} luce/i, di cui {1} con clic; {2} regione/i rifatta/e, {3} già fatta/e, {4} con errore","py.oars2site.help.dry_run":"elenca solo ciò che verrebbe fatto, senza scrivere nulla","py.oars2site.help.missing_objects":"rifà, mantenendo impostazioni e zone, solo le regioni del sito il cui registro mostra oggetti rimossi che oar2glb.py conserva dalla 1.16.15 (in quota o accanto alla regione); se interrotto, riprende da dove era","py.oars2site.objets_a_reprendre":"{0} regione/i da rifare, {1} oggetto/i da recuperare","py.oars2site.help.force":"rifà le regioni già convertite (sovrascrive la configurazione e le zone di questa regione)","py.oars2site.help.html_arg":"argomento aggiuntivo per glb2html.py (ripetibile), ad esempio --html-arg=--no-credit","py.oars2site.help.keep_work":"mantiene i file di lavoro di ogni regione (GLB, tessere)","py.oars2site.help.oar2glb_arg":"argomento aggiuntivo per oar2glb.py (ripetibile), ad esempio --oar2glb-arg=--no-pbr","py.oars2site.help.oars":"cartella che contiene i file .oar o .tgz da convertire","py.oars2site.help.only":"espressione regolare: solo gli OAR il cui nome corrisponde (senza distinzione tra maiuscole e minuscole)","py.oars2site.help.pbr_size":"lato massimo, in pixel, delle texture PBR (predefinito 512, come oar2glb.py; 0 = dimensione originale)","py.oars2site.help.reuse_glb":"se NOME.glb esiste già accanto a NOME.oar, lo usa invece di lanciare oar2glb.py","py.oars2site.help.site":"cartella del sito (creata se necessario); il guscio index.html, lib/, default.json e regions.json si trovano alla sua radice","py.oars2site.help.split":"auto: una regione già in un solo GLB nel sito resta così, altrimenti decide glb2tiles.py (predefinito); never: un solo GLB; always: tessere in ogni caso","py.oars2site.help.tex_quality":"comprime le texture ordinarie in JPEG di qualità Q, da 1 (molto degradato, molto leggero) a 95 (vicino all'originale), senza cambiarne i pixel; da solo, ricomprime tutte le texture opache; con --tex-size, regola anche la qualità delle texture ridotte (85 se assente); richiede oar2glb.py 1.10.21 o più recente","py.oars2site.help.tex_size":"riduce le texture ordinarie a un lato di al massimo N pixel (0 = nessuna riduzione, altrimenti da 16 a 8192, ad esempio 1024, 512, 256); richiede oar2glb.py 1.10.20 o più recente","py.oars2site.help.thumbs":"cartella di miniature NOME.jpg, NOME.png o NOME.webp (140 KB al massimo ciascuna), copiate accanto alla regione per la mappa dei mondi","py.oars2site.help.timeout":"interrompe una fase dopo questo numero di minuti (predefinito 0: nessun limite)","py.oars2site.help.tools":"cartella di oar2glb.py, glb2tiles.py e glb2html.py (predefinito: accanto a questo script, poi dist, web_3d/dist, la cartella corrente)","py.oars2site.help.vendor":"cartella locale di three.js passata a glb2html.py (lavoro offline); predefinito: il comportamento di glb2html.py","py.oars2site.help.work":"cartella dei file di lavoro e dei registri (predefinito: CARTELLA_SITO_work, accanto alla cartella del sito, quindi mai servita dal server web)","py.oars2site.journal_code_garde":"[nota] oar2glb ha restituito il codice {0} ma ha scritto un GLB: mantenuto","py.oars2site.journal_delai":"[TEMPO superato: {0} min]","py.oars2site.journal_reutilise":"[riutilizzo] {0} usato così com'è (oar2glb non lanciato)","py.oars2site.msg_deja_fait":"già convertito (--force per rifare)","py.oars2site.msg_glb2html_echec":"glb2html è fallito (codice {0}): vedi il registro","py.oars2site.help.no_compress":"non comprimere le tessere né il GLB della regione (per impostazione predefinita lo sono, con gltfpack o, tramite npx, con Node)","py.oars2site.msg_compression":"la regione, o una parte delle sue tessere, non è stata compressa (vedi il registro)","py.oars2site.msg_garde_glb":"la regione era in un solo GLB: resta così (--split always per le tessere)","py.oars2site.sans_gltfpack":"ATTENZIONE: né gltfpack né npx (Node): le tessere non saranno compresse, le regioni grandi peseranno circa il doppio","py.oars2site.msg_glb2tiles_echec":"glb2tiles è fallito (codice {0}): vedi il registro","py.oars2site.msg_glb_voisin":"{0} esiste già accanto all'OAR: oar2glb lo sovrascriverebbe (spostalo, oppure usa --reuse-glb per usarlo così com'è)","py.oars2site.msg_inattendue":"errore imprevisto: {0}","py.oars2site.msg_oar2glb_echec":"oar2glb è fallito (codice {0}), nessun GLB scritto: vedi il registro","py.oars2site.portes_hors_site":"{0} OAR senza regione nel sito: lasciato/i da parte","py.oars2site.portes_deja":"già fatto","py.oars2site.portes_a_faire":"da fare","py.oars2site.portes_echec":"FALLITO (codice {0}), registro: {1}","py.oars2site.portes_nb":"{0} porta/e ({1} s)","py.oars2site.portes_zero":"nessuna porta ({0} s)","py.oars2site.portes_bilan":"terminato: {0} porta/e in {1} regione/i, {2} regione/i senza porte, {3} già fatta/e, {4} fallita/e","py.oars2site.tp_bilan":"terminato: {0} destinazione/i in {1} regione/i, {2} regione/i senza teletrasporto, {3} già fatta/e, {4} con errore","py.oars2site.tp_zero":"nessun teletrasporto ({0} s)","py.oars2site.tp_nb":"{0} destinazione/i ({1} s)","py.oars2site.help.teleports_only":"rifà solo i pannelli di teletrasporto (NOME.teleports.json) delle regioni già nel sito: né GLB né configurazione modificati; una regione già fatta viene saltata, salvo con --force","py.oars2site.veh_bilan":"terminato: {0} veicolo/i in {1} regione/i, {2} regione/i senza veicoli, {3} già fatta/e, {4} con errore","py.oars2site.veh_zero":"nessun veicolo ({0} s)","py.oars2site.veh_nb":"{0} veicolo/i ({1} s)","py.oars2site.help.vehicles_only":"rifà solo i veicoli (NOME.vehicles.json) delle regioni già nel sito: né GLB né configurazione modificati; una regione già fatta viene saltata, salvo con --force","py.oars2site.img_bilan":"terminato: {0} oggetto/i che cambiano immagine in {1} regione/i, {2} regione/i senza, {3} già fatta/e, {4} con errore","py.oars2site.img_zero":"nessun oggetto che cambia immagine ({0} s)","py.oars2site.img_nb":"{0} oggetto/i che cambiano immagine ({1} s)","py.oars2site.help.slides_only":"rifà solo gli oggetti che cambiano immagine (NOME.slides.json e NOME.slides/) delle regioni già nel sito: né GLB né configurazione modificati; una regione già fatta viene saltata, salvo con --force","py.oars2site.help.effects_only":"rifà solo i fuochi, fumi e fontane al clic (NOME.effects.json e NOME.effects/) delle regioni già nel sito: né GLB né config toccati; una regione già fatta viene saltata, salvo con --force","py.oars2site.fx_nb":"{0} effetto/i al clic ({1} s)","py.oars2site.fx_zero":"nessun effetto al clic ({0} s)","py.oars2site.fx_bilan":"finito: {0} effetto/i al clic in {1} regione/i, {2} regione/i senza, {3} già fatta/e, {4} con errore","py.oars2site.help.sounds_only":"rilegge solo i suoni d'ambiente delle regioni già nel sito e aggiunge a NOM.zones.json quelli mancanti: niente viene tolto o sostituito, né il GLB né la configurazione vengono toccati; una regione già fatta viene saltata, salvo con --force","py.oars2site.son_nb":"{0} suono/i aggiunto/i, {1} già presente/i ({2} s)","py.oars2site.son_bilan":"finito: {0} suono/i aggiunto/i in {1} regione/i, {2} regione/i senza suoni nuovi, {3} già fatta/e, {4} non riuscita/e","py.oars2site.progres":"[{0}/{1}] {2} ...","py.oars2site.recale":"zone posate a mano: {0} riallineate al nuovo modello, con la vista e il mare (x {1}, y {2}, z {3} m)","py.oars2site.recale_non":"ATTENZIONE: il nuovo modello è troppo diverso dal vecchio: zone posate a mano non riallineate, da controllare","py.oars2site.scan_echec":"ATTENZIONE: --scan-sites è fallito (codice {0}): vedi {1}","py.oars2site.scan_ok":"regions.json aggiornato","py.oars2site.statut_echec":"FALLITO","py.oars2site.statut_ok":"OK","py.oars2site.statut_saute":"SALTATO","py.oars2site.version_inconnue":"versione sconosciuta"}}''')


def _load():
    if I18N_DATA is not None:
        return I18N_DATA
    here = _pl.Path(__file__).resolve().parent
    for d in (here / "i18n", here.parent / "src" / "i18n"):
        if d.is_dir():
            return {p.stem: _json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob("*.json"))}
    return {}


_DATA = _load()
I18N_CODES = sorted(_DATA)


def _match(tag):
    c = str(tag or "").lower().replace("-", "_").split("_")[0]
    return c if c in _DATA else None


def i18n_system_lang():
    """langue du système (variables d'environnement, locale Python, langue d'interface de Windows) ; None si inconnue"""
    for v in ("LC_ALL", "LC_MESSAGES", "LANGUAGE", "LANG"):
        c = _match(_os.environ.get(v, "").split(":")[0])
        if c:
            return c
    try:
        c = _match((_locale.getlocale()[0] or ""))
        if c:
            return c
    except Exception:
        pass
    try:
        import ctypes
        lid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        c = _match(_locale.windows_locale.get(lid, ""))
        if c:
            return c
    except Exception:
        pass
    return None


def i18n_detect_lang(argv=None):
    """--lang CODE ou --lang=CODE dans argv, sinon WEB3D_LANG, sinon la langue du système, sinon l'anglais ('auto' = laisser le système décider)"""
    argv = list(_sys.argv[1:] if argv is None else argv)
    want = None
    for i, a in enumerate(argv):
        if a == "--lang" and i + 1 < len(argv):
            want = argv[i + 1]
        elif a.startswith("--lang="):
            want = a.split("=", 1)[1]
    for cand in (want, _os.environ.get("WEB3D_LANG")):
        if cand and cand.lower() != "auto" and _match(cand):
            return _match(cand)
    return i18n_system_lang() or ("en" if "en" in _DATA else (I18N_CODES[0] if I18N_CODES else "en"))


I18N_LANG = i18n_detect_lang()


def i18n_set_lang(code):
    global I18N_LANG
    I18N_LANG = _match(code) or I18N_LANG


def _tr(key, *a):
    """texte de la clé dans la langue courante (anglais, français, clé en repli) ; avec des arguments : str.format"""
    s = None
    for lg in (I18N_LANG, "en", "fr"):
        v = _DATA.get(lg, {}).get(key)
        if isinstance(v, str):
            s = v
            break
    if s is None:
        s = key
    return s.format(*a) if a else s


def i18n_lang_help():
    """texte d'aide de l'option --lang (codes disponibles)"""
    return _tr("py.common.lang_help", ", ".join(I18N_CODES))


def i18n_add_common(ap):
    """ajoute -h/--help traduit et --lang à un parseur créé avec add_help=False ; titres des groupes traduits"""
    ap.add_argument("-h", "--help", action="help", help=_tr("py.common.help"))
    ap.add_argument("--lang", default="auto", metavar="CODE", help=i18n_lang_help())
    try:
        ap._positionals.title = _tr("py.common.positionals")
        ap._optionals.title = _tr("py.common.optionals")
    except Exception:
        pass


VERSION = "1.17.40 (02/01/2027)"      # remplacé par build.py (fichier VERSION) dans dist/oars2site.py
MARK = "7c2eec3e"      # empreinte du fichier fabriqué, inscrite par build.py ; reste telle quelle depuis tools/

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

ICI = Path(__file__).resolve().parent
OUTILS = ("oar2glb.py", "glb2tiles.py", "glb2html.py")
VERSION_TEX_SIZE = (1, 10, 20)      # première version de oar2glb.py qui connaît --tex-size
VERSION_TEX_QUALITY = (1, 10, 21)   # première version qui connaît --tex-quality seul
VERSION_CHECK_CONVOAR = (1, 15, 82)  # première version qui connaît --check-convoar


def version_tag():
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)


def trouver_outils(arg):
    cands = [Path(arg)] if arg else [ICI, ICI / "dist", ICI / "web_3d" / "dist", Path.cwd(), Path.cwd() / "dist"]
    for d in cands:
        if all((d / o).exists() for o in OUTILS):
            return d.resolve()
    sys.exit(_tr("py.oars2site.erreur_outils_introuvables", ", ".join(str(c) for c in cands)))


def nom_region(oar):
    """nom de fichier -> nom de région : lettres, chiffres, _ et - seulement (c'est un nom de dossier et une partie de l'adresse web)"""
    n = re.sub(r"[^A-Za-z0-9_-]+", "_", oar.name.split(".")[0]).strip("_")
    return n or "region"


def nom_affiche(oar):
    """1.15.230 : nom montre dans la carte des mondes et l'onglet (titre de la config) : le nom de l'OAR sans son extension, les _ lus comme des espaces,
    60 caractères au plus (Anawigi's Garden.oar -> Anawigi's Garden, Green_Valley.oar -> Green Valley) ; le dossier et l'adresse gardent nom_region"""
    return " ".join(Path(oar.name).stem.replace("_", " ").split())[:60]


def sons_site(fj, fd, dest, nom):
    """1.15.231 : zones de son ecrites par oar2glb (X.sounds.json) ajoutees a NOM.zones.json (seulement les identifiants absents : rien n'est retire ni remplace,
    une zone que tu as changee reste telle quelle), fichiers copies dans le dossier de la region (sons/...) ; rend (ajoutees, deja la, fichier des zones) ou None"""
    if not fj.exists():
        return None
    try:
        nouv = json.loads(fj.read_text(encoding="utf-8")).get("zones") or []
    except (OSError, ValueError, AttributeError):
        return None
    if fd.is_dir():
        shutil.copytree(str(fd), str(dest), dirs_exist_ok=True)
    zf = dest / (nom + ".zones.json")
    try:
        brut = zf.read_bytes() if zf.exists() else b""
        cur = json.loads(brut.decode("utf-8-sig")) if brut.strip() else []
    except (OSError, ValueError):
        return 0, len(nouv), zf      # fichier des zones illisible : on n'y touche pas
    if not isinstance(cur, list):
        return 0, len(nouv), zf
    ids = {str(z.get("id")) for z in cur if isinstance(z, dict)}
    plus = [z for z in nouv if isinstance(z, dict) and str(z.get("id")) not in ids]
    if plus:
        if brut:
            (dest / (nom + ".zones.json.bak")).write_bytes(brut)
        txt = json.dumps(cur + plus, ensure_ascii=False, indent=1).encode("utf-8")
        zf.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
    return len(plus), len(nouv) - len(plus), zf


def lister_oars(dossier, only):
    rx = re.compile(only, re.IGNORECASE) if only else None
    out = []
    for p in sorted(Path(dossier).iterdir()):
        if p.is_file() and p.suffix.lower() in (".oar", ".tgz") and (not rx or rx.search(p.stem)):
            out.append(p)
    return out


class Journal:
    def __init__(self, chemin):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(chemin, "a", encoding="utf-8", errors="replace")

    def ecrire(self, texte):
        self.f.write(texte)
        self.f.flush()

    def fermer(self):
        self.f.close()


LIGNE_RETIRE = re.compile(r"^\[[^\]]+\] node \d+ '.*' \D*\[([^\[\],]+), ([^\[\],]+), ([^\[\],]+)\]")      # py.oar2glb.hors_region_node_0_1_a, dans les 5 langues
FIN_OK = "[end] ok"


def objets_a_reprendre(journal, cote=1300.0, haut=10000.0):
    """1.16.15 : d'apres le journal d'une region, objets retires par oar2glb.py avant la 1.16.15 (plus de 600 m de haut, plus de 10 m du bord) et qu'il garde maintenant.
    0 si une conversion reussie a suivi. cote : large, la taille de la region n'est pas dans le journal ; au pire, une region est refaite pour rien, une seule fois"""
    trouves = set()
    try:
        with open(journal, encoding="utf-8", errors="replace") as f:
            for ligne in f:
                if ligne.startswith(FIN_OK):
                    trouves.clear()
                    continue
                m = LIGNE_RETIRE.match(ligne)
                if m:
                    try:
                        x, y, z = (float(v) for v in m.groups())
                    except ValueError:
                        continue
                    if -cote <= x <= 4096 + cote and -cote <= -z <= 4096 + cote and abs(y) <= haut:
                        trouves.add(ligne)
    except OSError:
        pass
    return len(trouves)


def langue_courante():
    """code de la langue des messages (--lang) : dans dist\\ le texte de i18n_py.py est intégré à ce fichier (I18N_LANG est une de ses variables) ;
    depuis les sources, c'est celle du module chargé (_I18N)"""
    try:
        return I18N_LANG
    except NameError:
        return _I18N.I18N_LANG


def env_outils():
    """environnement des outils lancés : sans console, en UTF-8, dans la langue de ce script"""
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", WEB3D_LANG=langue_courante())


def lancer(cmd, journal, timeout_min, cwd=None):
    """lance un outil : pas de saisie (entrée fermée), UTF-8, même langue ; la sortie est ajoutée au journal ; rend (code, secondes)"""
    journal.ecrire("\n$ " + " ".join('"%s"' % c if " " in c else c for c in cmd) + "\n")
    t0 = time.time()
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils(), cwd=cwd,
                           timeout=(timeout_min * 60 if timeout_min else None))
        journal.ecrire(r.stdout.decode("utf-8", "replace"))
        code = r.returncode
    except subprocess.TimeoutExpired as e:
        journal.ecrire((e.stdout or b"").decode("utf-8", "replace") + "\n" + _tr("py.oars2site.journal_delai", timeout_min) + "\n")
        code = 124
    return code, time.time() - t0


def _mul(a, b):              # matrices 4 x 4 en colonnes, comme glTF
    return [sum(a[k * 4 + l] * b[c * 4 + k] for k in range(4)) for c in range(4) for l in range(4)]


def _locale(n):
    if "matrix" in n:
        return n["matrix"]
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    sx, sy, sz = n.get("scale", [1, 1, 1])
    t = n.get("translation", [0, 0, 0])
    return [(1 - 2 * (y * y + z * z)) * sx, 2 * (x * y + z * w) * sx, 2 * (x * z - y * w) * sx, 0,
            2 * (x * y - z * w) * sy, (1 - 2 * (x * x + z * z)) * sy, 2 * (y * z + x * w) * sy, 0,
            2 * (x * z + y * w) * sz, 2 * (y * z - x * w) * sz, (1 - 2 * (x * x + y * y)) * sz, 0, t[0], t[1], t[2], 1]


def mesurer_glb(p):
    """1.15.300 : (centre, {nom: [positions]}) d'un GLB, lu dans son en-tete. centre = moyenne des origines des morceaux, un par primitive, comme setModel de la page
    (core.js) : la page y met le milieu d'une region en un seul GLB, a 15 m de haut. Fichier illisible : None"""
    try:
        with open(p, "rb") as f:
            t = f.read(20)
            j = json.loads(f.read(int.from_bytes(t[12:16], "little")).decode("utf-8"))
        ns, ms = j["nodes"], j.get("meshes", [])
        pile = [(i, _locale(ns[i])) for i in j["scenes"][j.get("scene", 0)]["nodes"]]
        som, nb, noms = [0.0, 0.0, 0.0], 0, {}
        while pile:
            i, m = pile.pop()
            if (ns[i].get("extras") or {}).get("far"):      # 1.16.15 : objet garde loin de la region (oar2glb.py) : la page ne le compte pas dans le centre
                continue
            if ns[i].get("name"):
                noms.setdefault(ns[i]["name"], []).append(m[12:15])
            if "mesh" in ns[i]:
                k = len(ms[ns[i]["mesh"]]["primitives"])
                nb += k
                som = [som[a] + m[12 + a] * k for a in range(3)]
            pile += [(c, _mul(m, _locale(ns[c]))) for c in ns[i].get("children", [])]
        return ([v / nb for v in som], noms) if nb else None
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None


def meme_repere(a, b):
    """les objets de l'ancien modele se retrouvent-ils aux memes places dans le nouveau ? (au moins 3, et 40 % d'entre eux, a 20 cm pres) : sinon l'OAR a trop change"""
    vus = {(n, round(q[0] * 5) + i, round(q[1] * 5) + j, round(q[2] * 5) + k) for n in b for q in b[n] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)}
    tous = [(n, p) for n in a for p in a[n]]
    pareils = sum((n, round(p[0] * 5), round(p[1] * 5), round(p[2] * 5)) in vus for n, p in tous)
    return pareils >= 3 and pareils / len(tous) >= 0.4


def ecart_repere(dest, nom, glb, mode):
    """1.15.300 : de combien les positions de la region (repere de la page) doivent bouger quand son modele est remplace : [dx, dy, dz], None si rien a faire,
    False si l'ancien et le nouveau modele ne se ressemblent pas assez. Avant la copie du nouveau modele dans le site. Tuiles : repere d'origine, sans centrage"""
    try:
        cfg = json.loads((dest / (nom + ".config.json")).read_text(encoding="utf-8-sig"))
        tourne = round(float(cfg.get("rotate") or 0) / 90) % 4
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    sans = [0.0, 15.0, 0.0]
    ancien, nouveau = dest / (nom + ".glb"), None
    if cfg.get("tiles") and (dest / str(cfg["tiles"])).is_file():
        if mode == "tiles":
            return None
        ca = sans
    else:
        va, nouveau = mesurer_glb(ancien), mesurer_glb(glb)
        if not va or not nouveau:
            return None
        if not meme_repere(va[1], nouveau[1]):
            return False
        ca = va[0]
    if mode == "tiles":
        cn = sans
    else:
        nouveau = nouveau or mesurer_glb(glb)
        if not nouveau:
            return None
        cn = nouveau[0]
    dx, dy, dz = (ca[k] - cn[k] for k in range(3))
    for _ in range(tourne):          # region tournee : l'ecart tourne avec elle (quart de tour de three.js autour de la verticale)
        dx, dz = dz, -dx
    return [dx, dy, dz] if max(abs(dx), abs(dy), abs(dz)) >= 0.005 else None


def recaler(dest, nom, d):
    """1.15.300 : ajoute l'ecart d aux zones posees a la main (NOM.zones.json et zones de la config), a la vue de depart et a la mer ; les zones de la conversion
    (cle oar) se placent seules. Anciens fichiers en .bak. Rend le nombre de zones deplacees"""
    r = lambda v, k: round(v + d[k], 3)
    nombre = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    point = lambda p: [r(p[k], k) for k in range(3)] + list(p[3:]) if isinstance(p, list) and len(p) >= 3 and all(nombre(v) for v in p[:3]) else p

    def zones(liste):
        nb = 0
        for z in liste if isinstance(liste, list) else []:
            if not isinstance(z, dict) or z.get("oar"):
                continue
            for k, c in enumerate("xyz"):
                if nombre(z.get(c)):
                    z[c] = r(z[c], k)
            for c in ("pos", "aim", "laim"):
                if c in z:
                    z[c] = point(z[c])
            for c in ("sweep", "lswp"):
                if isinstance(z.get(c), list):
                    z[c] = [point(p) for p in z[c]]
            nb += 1
        return nb

    total = 0
    for f in (dest / (nom + ".zones.json"), dest / (nom + ".config.json")):
        try:
            brut = f.read_bytes()
            o = json.loads(brut.decode("utf-8-sig"))
        except (OSError, ValueError):
            continue
        if isinstance(o, dict):
            total += zones(o.get("zones"))
            if "target" in o:
                o["target"] = point(o["target"])
            for c, k in (("holeX", 0), ("seaY", 1), ("holeZ", 2)):
                if nombre(o.get(c)):
                    o[c] = r(o[c], k)
        else:
            total += zones(o)
        txt = json.dumps(o, ensure_ascii=False, indent=1).encode("utf-8")
        f.with_name(f.name + ".bak").write_bytes(brut)
        f.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
    return total


def convertir(oar, a, outils, site, travail, journal):
    """une région ; rend un dict pour le rapport"""
    nom = nom_region(oar)
    rep = {"oar": oar.name, "region": nom, "status": "failed", "address": "index.html?region=%s/%s" % (nom, nom), "seconds": 0, "mode": None, "message": ""}
    t0 = time.time()
    config = site / nom / (nom + ".config.json")
    if config.exists() and not a.force and config.stat().st_mtime >= oar.stat().st_mtime:
        rep.update(status="skipped", message=_tr("py.oars2site.msg_deja_fait"))
        return rep
    py = sys.executable
    tr = a.timeout_min
    glb_voisin = oar.with_suffix(".glb")
    lum_voisin = oar.with_name(oar.stem + ".lights.json")         # 1.15.81 : lumières écrites par oar2glb à côté de l'OAR (seulement si l'OAR en a)
    snd_voisin, snd_voisin_d = oar.with_name(oar.stem + ".sounds.json"), oar.with_name(oar.stem + ".sounds")   # 1.15.231 : sons d'ambiance (oar2glb)
    portes_voisin = oar.with_name(oar.stem + ".doors.json")      # 1.15.272 : portes (oar2glb)
    tp_voisin = oar.with_name(oar.stem + ".teleports.json")      # 1.16.25 : panneaux de téléportation (oar2glb)
    veh_voisin = oar.with_name(oar.stem + ".vehicles.json")      # 1.16.30 : véhicules (oar2glb)
    img_voisin, img_voisin_d = oar.with_name(oar.stem + ".slides.json"), oar.with_name(oar.stem + ".slides")   # 1.16.36 : objets qui changent d'image (oar2glb)
    fx_voisin, fx_voisin_d = oar.with_name(oar.stem + ".effects.json"), oar.with_name(oar.stem + ".effects")   # 1.16.41 : feux, fumees et fontaines au clic (oar2glb)
    ps_voisin, ps_voisin_d = oar.with_name(oar.stem + ".particles.json"), oar.with_name(oar.stem + ".particles")   # 1.15.240 : particules (oar2glb)
    if glb_voisin.exists() and not a.reuse_glb:
        rep["message"] = _tr("py.oars2site.msg_glb_voisin", glb_voisin.name)
        return rep
    w = travail / nom
    if w.exists():
        shutil.rmtree(w)
    w.mkdir(parents=True)
    glb = w / (nom + ".glb")
    lum = w / (nom + ".lights.json")
    snd, snd_d = w / (nom + ".sounds.json"), w / (nom + ".sounds")
    portes = w / (nom + ".doors.json")
    tp = w / (nom + ".teleports.json")
    veh = w / (nom + ".vehicles.json")
    img, img_d = w / (nom + ".slides.json"), w / (nom + ".slides")
    fx, fx_d = w / (nom + ".effects.json"), w / (nom + ".effects")
    ps, ps_d = w / (nom + ".particles.json"), w / (nom + ".particles")
    if a.reuse_glb and glb_voisin.exists():
        shutil.copy2(glb_voisin, glb)
        if lum_voisin.exists():
            shutil.copy2(lum_voisin, lum)
        if portes_voisin.exists():
            shutil.copy2(portes_voisin, portes)
        if tp_voisin.exists():
            shutil.copy2(tp_voisin, tp)
        if veh_voisin.exists():
            shutil.copy2(veh_voisin, veh)
        if img_voisin.exists():
            shutil.copy2(img_voisin, img)
            if img_voisin_d.is_dir():
                shutil.copytree(str(img_voisin_d), str(img_d))
        if fx_voisin.exists():
            shutil.copy2(fx_voisin, fx)
            if fx_voisin_d.is_dir():
                shutil.copytree(str(fx_voisin_d), str(fx_d))
        if snd_voisin.exists():
            shutil.copy2(snd_voisin, snd)
            if snd_voisin_d.is_dir():
                shutil.copytree(str(snd_voisin_d), str(snd_d))
        if ps_voisin.exists():
            shutil.copy2(ps_voisin, ps)
            if ps_voisin_d.is_dir():
                shutil.copytree(str(ps_voisin_d), str(ps_d))
        journal.ecrire("\n" + _tr("py.oars2site.journal_reutilise", glb_voisin) + "\n")
    else:
        cmd = [py, str(outils / "oar2glb.py"), str(oar), "--nopause", "--pbr-size", str(a.pbr_size)]
        cmd += (["--tex-size", str(a.tex_size)] if a.tex_size else []) + (["--tex-quality", str(a.tex_quality)] if a.tex_quality is not None else []) + a.oar2glb_arg
        code, _ = lancer(cmd, journal, tr)
        if not glb_voisin.exists() or glb_voisin.stat().st_size == 0:
            rep["message"] = _tr("py.oars2site.msg_oar2glb_echec", code)
            return rep
        shutil.move(str(glb_voisin), str(glb))                      # oar2glb écrit son GLB à côté de l'OAR : on le déplace dans le dossier de travail
        if lum_voisin.exists():
            shutil.move(str(lum_voisin), str(lum))                  # 1.15.81 : ses lumières aussi
        if portes_voisin.exists():
            shutil.move(str(portes_voisin), str(portes))            # 1.15.272 : ses portes aussi
        if tp_voisin.exists():
            shutil.move(str(tp_voisin), str(tp))                    # 1.16.29 : ses panneaux de téléportation aussi (oublié en 1.16.25 : la conversion retirait ceux du site)
        if veh_voisin.exists():
            shutil.move(str(veh_voisin), str(veh))
        if img_voisin.exists():
            shutil.move(str(img_voisin), str(img))                  # 1.16.36
        if img_voisin_d.is_dir():
            shutil.move(str(img_voisin_d), str(img_d))
        if fx_voisin.exists():
            shutil.move(str(fx_voisin), str(fx))                    # 1.16.41
        if fx_voisin_d.is_dir():
            shutil.move(str(fx_voisin_d), str(fx_d))
        if snd_voisin.exists():
            shutil.move(str(snd_voisin), str(snd))                  # 1.15.231 : ses sons aussi
        if snd_voisin_d.is_dir():
            shutil.move(str(snd_voisin_d), str(snd_d))
        if ps_voisin.exists():
            shutil.move(str(ps_voisin), str(ps))                    # 1.15.240 : ses particules aussi
        if ps_voisin_d.is_dir():
            shutil.move(str(ps_voisin_d), str(ps_d))
        if code:
            journal.ecrire("\n" + _tr("py.oars2site.journal_code_garde", code) + "\n")
    mode = "glb"
    entree = [str(glb)]
    note = ""
    # 1.16.2 : « auto » : une région déjà en un seul GLB dans le site le reste (avant, une reconversion pouvait la passer en tuiles) ; --split always, ou --tiles-arg=--force, la découpe
    garde = a.split == "auto" and (site / nom / (nom + ".glb")).exists() and not (site / nom / (nom + ".tiles.json")).exists() and not {"--force", "--forcer"} & set(a.tiles_arg)
    if garde:
        note = _tr("py.oars2site.msg_garde_glb")
        journal.ecrire("\n" + note + "\n")
    if a.split != "never" and not garde:
        cmd = [py, str(outils / "glb2tiles.py"), str(glb), "--nopause"] + (["--force"] if a.split == "always" else []) + a.tiles_arg   # 1.15.197 : --tiles-arg
        if a.compresser and "--compress" not in a.tiles_arg:
            cmd.append("--compress")                              # 1.15.281 : tuiles compressees d'office
        code, _ = lancer(cmd, journal, tr)
        tuiles = w / (nom + ".tiles.json")
        if code == 3 and tuiles.exists():                         # tuiles ecrites, une partie non compressee : la region est bonne, seulement plus lourde
            code, note = 0, _tr("py.oars2site.msg_compression")
        if code:
            rep["message"] = _tr("py.oars2site.msg_glb2tiles_echec", code)
            return rep
        if tuiles.exists():
            mode, entree = "tiles", ["--tiles", str(tuiles)]
    rep["mode"] = mode
    dest = site / nom
    existait = dest.exists()
    ecart = ecart_repere(dest, nom, glb, mode) if existait and {"--update", "--maj"} & set(a.html_arg) else None      # 1.15.300 : avant que l'ancien modele soit remplace
    cmd = [py, str(outils / "glb2html.py")] + entree + ["--shared-shell", str(site / "index.html"), "-o", str(site / nom / (nom + ".html"))]
    if a.vendor:
        cmd += ["--vendor", a.vendor]
    cmd += a.html_arg
    titre = nom_affiche(oar)
    if titre and titre != nom and not ({"--update", "--maj"} & set(a.html_arg)) and not any(x == "--title" or x.startswith("--title=") for x in a.html_arg):
        cmd += ["--title", titre]         # 1.15.230 : vrai nom de l'OAR pour la carte et l'onglet ; une mise a jour (--html-arg=--update) garde le titre de la config
    if a.no_export is True:               # 1.15.200 : --no-export / --allow-export de oars2site (aussi pour une mise a jour)
        cmd.append("--no-export")
    elif a.no_export is False:
        cmd.append("--allow-export")
    elif not ({"--update", "--maj", "--no-export", "--allow-export"} & set(a.html_arg)):
        cmd.append("--no-export")         # defaut d'une region neuve ; une mise a jour (--html-arg=--update) garde la config existante
    code, _ = lancer(cmd, journal, tr)
    if code or not config.exists():
        if not existait:                 # région nouvelle : pas de dossier à moitié fait dans le site (une région déjà là reste telle quelle)
            shutil.rmtree(dest, ignore_errors=True)
        rep["message"] = _tr("py.oars2site.msg_glb2html_echec", code)
        return rep
    if ecart is not None:                # 1.15.300 : config et zones gardees, modele change : les zones posees a la main suivent le nouveau repere
        m = _tr("py.oars2site.recale_non") if ecart is False else _tr("py.oars2site.recale", recaler(dest, nom, ecart), *("%+.2f" % v for v in ecart))
        print("  " + m)
        journal.ecrire("\n" + m + "\n")
    if mode == "glb":                    # un passage précédent a pu utiliser l'autre mode : jamais d'ancien GLB complet (ni d'anciennes tuiles) dans le site
        for v in (dest / (nom + ".overview.glb"), dest / (nom + ".tiles.json")):
            if v.exists():
                v.unlink()
        shutil.rmtree(dest / (nom + ".tiles"), ignore_errors=True)
        try:                             # 1.15.300 : config gardee (--update) d'une region qui etait en tuiles : sans cette cle en moins, la page cherchait encore ses tuiles
            brut = config.read_bytes()
            c = json.loads(brut.decode("utf-8-sig"))
            if c.pop("tiles", None):
                txt = json.dumps(c, ensure_ascii=False, indent=1).encode("utf-8")
                config.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
        except (OSError, ValueError, AttributeError):
            pass
    elif (dest / (nom + ".glb")).exists():
        (dest / (nom + ".glb")).unlink()
    lum_site = dest / (nom + ".lights.json")                       # 1.15.81 : NOM.lights.json suit la région ; plus de lumières : l'ancien fichier est retiré
    if lum.exists():
        shutil.copy2(lum, lum_site)
    elif lum_site.exists():
        lum_site.unlink()
    portes_site = dest / (nom + ".doors.json")                     # 1.15.272 : NOM.doors.json suit la région, comme les lumières
    if portes.exists():
        shutil.copy2(portes, portes_site)
    elif portes_site.exists():
        portes_site.unlink()
    tp_site = dest / (nom + ".teleports.json")                     # 1.16.25 : NOM.teleports.json suit la région, comme les portes
    if tp.exists():
        shutil.copy2(tp, tp_site)
    elif tp_site.exists():
        tp_site.unlink()
    veh_site = dest / (nom + ".vehicles.json")                     # 1.16.30 : NOM.vehicles.json de même
    if veh.exists():
        shutil.copy2(veh, veh_site)
    elif veh_site.exists():
        veh_site.unlink()
    img_site, img_site_d = dest / (nom + ".slides.json"), dest / (nom + ".slides")   # 1.16.36 : NOM.slides.json et NOM.slides/ de même
    shutil.rmtree(img_site_d, ignore_errors=True)
    if img.exists():
        shutil.copy2(img, img_site)
        if img_d.is_dir():
            shutil.copytree(str(img_d), str(img_site_d))
    elif img_site.exists():
        img_site.unlink()
    fx_site, fx_site_d = dest / (nom + ".effects.json"), dest / (nom + ".effects")   # 1.16.41 : NOM.effects.json et NOM.effects/ de même
    shutil.rmtree(fx_site_d, ignore_errors=True)
    if fx.exists():
        shutil.copy2(fx, fx_site)
        if fx_d.is_dir():
            shutil.copytree(str(fx_d), str(fx_site_d))
    elif fx_site.exists():
        fx_site.unlink()
    ps_site, ps_site_d = dest / (nom + ".particles.json"), dest / (nom + ".particles")   # 1.15.240 : NOM.particles.json et NOM.particles/ suivent la region ; plus de particules : retires
    shutil.rmtree(ps_site_d, ignore_errors=True)
    if ps.exists():
        shutil.copy2(ps, ps_site)
        if ps_d.is_dir():
            shutil.copytree(str(ps_d), str(ps_site_d))
    elif ps_site.exists():
        ps_site.unlink()
    rs = sons_site(snd, snd_d, dest, nom)                         # 1.15.231 : zones de son ajoutees a NOM.zones.json, fichiers dans NOM/sons/
    if rs:
        m = _tr("py.oars2site.sons_zones", rs[0], rs[1], rs[2].name)
        print("  " + m)
        journal.ecrire("\n" + m + "\n")
    if a.thumbs:
        for ext in (".jpg", ".png", ".webp"):
            v = Path(a.thumbs) / (nom + ext)
            if v.exists():
                shutil.copy2(v, site / nom / (nom + ext))
                break
    if mode == "glb" and a.compresser and (dest / (nom + ".glb")).exists():      # 1.15.285 : region en un seul GLB : compressee d'office, comme les tuiles ; un echec laisse l'original
        code, _ = lancer([py, str(outils / "glb2tiles.py"), "--compress-site", str(site), "--only", "^" + re.escape(nom) + "$", "--nopause"], journal, tr)
        if code:
            note = _tr("py.oars2site.msg_compression")
    rep.update(status="ok", message=note)
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


def portes_seules(oars, a, outils, site, travail):
    """1.15.273 : --doors-only : refait seulement NOM.doors.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    avec = total = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f = site / nom / (nom + ".doors.json")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        if f.exists() and not a.force and f.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(travail / "logs" / (nom + ".doors.log"))
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--doors-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        journal.fermer()
        n = 0
        if not code and f.exists():
            try:
                n = len(json.loads(f.read_text(encoding="utf-8"))["doors"])
            except (ValueError, KeyError, TypeError):
                code = 1
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, travail / "logs" / (nom + ".doors.log")), flush=True)
        elif n:
            avec, total = avec + 1, total + n
            print(_tr("py.oars2site.portes_nb", n, "%.0f" % s), flush=True)
        else:
            sans += 1
            print(_tr("py.oars2site.portes_zero", "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.portes_bilan", total, avec, sans, saute, ko))
    return 1 if ko else 0


def lumieres_seules(oars, a, outils, site, travail):
    """1.16.16 : --lights-only : refait seulement NOM.lights.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = clics = refaites = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, log = site / nom / (nom + ".lights.json"), travail / "logs" / (nom + ".lights.log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)      # une region sans lumiere n'a pas de fichier : son journal dit qu'elle est faite
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--lights-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        l = []
        if not code and f.exists():
            try:
                l = json.loads(f.read_text(encoding="utf-8"))["lights"]
            except (ValueError, KeyError, TypeError):
                code = 1
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        c = sum("click" in e for e in l)
        total, clics, refaites = total + len(l), clics + c, refaites + 1
        print(_tr("py.oars2site.lum_nb", len(l), c, "%.0f" % s) if l else _tr("py.oars2site.lum_zero", "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.lum_bilan", total, clics, refaites, saute, ko))
    return 1 if ko else 0


def lieux_tp(fiches):
    """1.16.26 : nombre de lieux ou menent les panneaux : deux arrivees a 3 m au plus ne font qu'une ligne dans la page"""
    l = []
    for e in fiches:
        if not any(sum((a - b) ** 2 for a, b in zip(e["to"], q)) <= 9 for q in l):
            l.append(e["to"])
    return len(l)


def teleports_seuls(oars, a, outils, site, travail, sorte="teleports", mots=("py.oars2site.tp_nb", "py.oars2site.tp_zero", "py.oars2site.tp_bilan"), compte=lambda l: lieux_tp(l)):
    """1.16.25 : --teleports-only : refait seulement NOM.teleports.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region.
    1.16.30 : --vehicles-only : de meme pour NOM.vehicles.json (sorte) ; 1.16.36 : --slides-only : NOM.slides.json et NOM.slides/ ; 1.16.41 : --effects-only : de meme"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = avec = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, log = site / nom / (nom + "." + sorte + ".json"), travail / "logs" / (nom + "." + sorte + ".log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--%s-only" % sorte, "--nopause", "--output", str(f)], journal, a.timeout_min)
        n = 0
        if not code and f.exists():
            try:
                n = compte(json.loads(f.read_text(encoding="utf-8"))[sorte])
            except (ValueError, KeyError, TypeError):
                code = 1
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        total, avec, sans = total + n, avec + (n > 0), sans + (n == 0)
        print(_tr(mots[0], n, "%.0f" % s) if n else _tr(mots[1], "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr(mots[2], total, avec, sans, saute, ko))
    return 1 if ko else 0


def sons_seuls(oars, a, outils, site, travail):
    """1.17.40 : --sounds-only : relit seulement les sons des OAR des regions deja dans le site (ni convoar, ni GLB, ni config) et ajoute a NOM.zones.json ceux qui n'y sont pas ;
    rien n'est retire ni remplace (sons_site)"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = avec = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, d, log = travail / (nom + ".sounds.json"), travail / (nom + ".sounds"), travail / "logs" / (nom + ".sounds.log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--sounds-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        r = None if code else sons_site(f, d, site / nom, nom)
        if r and not r[0] and not zones_lisibles(r[2]):
            code = 1                          # fichier des zones abime : laisse tel quel, et dit
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if f.exists():
            f.unlink()
        shutil.rmtree(d, ignore_errors=True)
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        n, deja = (r[0], r[1]) if r else (0, 0)
        total, avec, sans = total + n, avec + (n > 0), sans + (n == 0)
        print(_tr("py.oars2site.son_nb", n, deja, "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.son_bilan", total, avec, sans, saute, ko))
    return 1 if ko else 0


def zones_lisibles(zf):
    try:
        return not zf.exists() or not zf.read_bytes().strip() or isinstance(json.loads(zf.read_text(encoding="utf-8-sig")), list)
    except (OSError, ValueError):
        return False


def version_outil(outils, nom):
    """(majeur, mineur, correctif) lu avec --version de l'outil, ou None"""
    r = subprocess.run([sys.executable, str(outils / nom), "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils())
    m = re.search(rb"(\d+)\.(\d+)\.(\d+)", r.stdout)
    return tuple(int(x) for x in m.groups()) if m else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.oars2site.desc", version_tag()), epilog=_tr("py.oars2site.epilog"),
                                 formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"oars2site {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("oars", help=_tr("py.oars2site.help.oars"))
    ap.add_argument("site", help=_tr("py.oars2site.help.site"))
    ap.add_argument("--tools", help=_tr("py.oars2site.help.tools"))
    ap.add_argument("--only", help=_tr("py.oars2site.help.only"))
    ap.add_argument("--pbr-size", type=int, default=512, metavar="N", help=_tr("py.oars2site.help.pbr_size"))
    ap.add_argument("--tex-size", type=int, default=0, metavar="N", help=_tr("py.oars2site.help.tex_size"))
    ap.add_argument("--tex-quality", type=int, default=None, metavar="Q", help=_tr("py.oars2site.help.tex_quality"))
    ap.add_argument("--split", choices=("auto", "never", "always"), default="auto", help=_tr("py.oars2site.help.split"))
    ap.add_argument("--thumbs", help=_tr("py.oars2site.help.thumbs"))
    ap.add_argument("--vendor", help=_tr("py.oars2site.help.vendor"))
    ap.add_argument("--work", help=_tr("py.oars2site.help.work"))
    ap.add_argument("--timeout-min", type=float, default=0, metavar="MIN", help=_tr("py.oars2site.help.timeout"))
    ap.add_argument("--force", action="store_true", help=_tr("py.oars2site.help.force"))
    ap.add_argument("--reuse-glb", action="store_true", help=_tr("py.oars2site.help.reuse_glb"))
    ap.add_argument("--keep-work", action="store_true", help=_tr("py.oars2site.help.keep_work"))
    ap.add_argument("--oar2glb-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.oar2glb_arg"))
    ap.add_argument("--html-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.html_arg"))
    ap.add_argument("--tiles-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.tiles_arg"))   # 1.15.197
    ap.add_argument("--no-compress", dest="compresser", action="store_false", help=_tr("py.oars2site.help.no_compress"))   # 1.15.281
    ap.add_argument("--no-export", dest="no_export", action="store_const", const=True, default=None, help=_tr("py.oars2site.help.no_export"))   # 1.15.200
    ap.add_argument("--allow-export", dest="no_export", action="store_const", const=False, default=None, help=_tr("py.oars2site.help.allow_export"))
    ap.add_argument("--doors-only", action="store_true", help=_tr("py.oars2site.help.doors_only"))   # 1.15.273
    ap.add_argument("--lights-only", action="store_true", help=_tr("py.oars2site.help.lights_only"))   # 1.16.16
    ap.add_argument("--teleports-only", action="store_true", help=_tr("py.oars2site.help.teleports_only"))   # 1.16.25
    ap.add_argument("--vehicles-only", action="store_true", help=_tr("py.oars2site.help.vehicles_only"))   # 1.16.30
    ap.add_argument("--slides-only", action="store_true", help=_tr("py.oars2site.help.slides_only"))   # 1.16.36
    ap.add_argument("--effects-only", action="store_true", help=_tr("py.oars2site.help.effects_only"))   # 1.16.41
    ap.add_argument("--sounds-only", action="store_true", help=_tr("py.oars2site.help.sounds_only"))   # 1.17.40
    ap.add_argument("--missing-objects", action="store_true", help=_tr("py.oars2site.help.missing_objects"))   # 1.16.15
    ap.add_argument("--dry-run", action="store_true", help=_tr("py.oars2site.help.dry_run"))
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)

    outils = trouver_outils(a.tools)
    if a.tex_size or a.tex_quality is not None:
        if a.tex_size and not 16 <= a.tex_size <= 8192:
            sys.exit(_tr("py.oars2site.erreur_tex_size"))
        if a.tex_quality is not None and not 1 <= a.tex_quality <= 95:
            sys.exit(_tr("py.oars2site.erreur_tex_quality"))
        besoin = VERSION_TEX_QUALITY if a.tex_quality is not None else VERSION_TEX_SIZE
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < besoin:
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"),
                         "--tex-quality" if a.tex_quality is not None else "--tex-size", ".".join(str(x) for x in besoin)))
    if a.sounds_only:                     # 1.17.40
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 17, 40):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--sounds-only", "1.17.40"))
    elif a.effects_only:                  # 1.16.41
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 41):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--effects-only", "1.16.41"))
    elif a.slides_only:                  # 1.16.36
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 36):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--slides-only", "1.16.36"))
    elif a.vehicles_only:                # 1.16.30
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 30):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--vehicles-only", "1.16.30"))
    elif a.teleports_only:               # 1.16.25
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 25):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--teleports-only", "1.16.25"))
    elif a.lights_only:                  # 1.16.16
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 16):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--lights-only", "1.16.16"))
    elif a.doors_only:                   # 1.15.273
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 15, 272):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--doors-only", "1.15.272"))
    elif not a.reuse_glb:                # 1.15.82 : convoar introuvable : arrêt avant le premier OAR (au lieu d'un échec par région)
        version = version_outil(outils, "oar2glb.py")
        if version and version >= VERSION_CHECK_CONVOAR:
            r = subprocess.run([sys.executable, str(outils / "oar2glb.py"), "--check-convoar"] + a.oar2glb_arg, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils())
            if r.returncode:
                sys.exit(_tr("py.oars2site.erreur_convoar", outils / "oar2glb.py", r.stdout.decode("utf-8", "replace").strip()))
    oars_dir = Path(a.oars)
    if not oars_dir.is_dir():
        sys.exit(_tr("py.oars2site.erreur_pas_un_dossier", oars_dir))
    site = Path(a.site).resolve()
    travail = Path(a.work).resolve() if a.work else site.with_name(site.name + "_work")
    oars = lister_oars(oars_dir, a.only)
    if not oars:
        sys.exit(_tr("py.oars2site.erreur_aucun_oar", oars_dir))
    if a.missing_objects:                # 1.16.15 : seules les regions du site dont le journal montre des objets retires que oar2glb.py garde maintenant ; reglages et zones gardes
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 15):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--missing-objects", "1.16.15"))
        n = {o: objets_a_reprendre(travail / "logs" / (nom_region(o) + ".log")) for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()}
        oars = [o for o in oars if n.get(o)]
        print(_tr("py.oars2site.objets_a_reprendre", len(oars), sum(n.values())))
        if not oars:
            return 0
        a.force = True
        if "--update" not in a.html_arg:
            a.html_arg.append("--update")
    noms = {}
    for o in oars:
        noms.setdefault(nom_region(o), []).append(o.name)
    dup = {n: f for n, f in noms.items() if len(f) > 1}
    if dup:
        sys.exit(_tr("py.oars2site.erreur_noms_en_double", "; ".join("%s <- %s" % (n, ", ".join(f)) for n, f in dup.items())))
    print(_tr("py.oars2site.banniere", outils, site, travail, len(oars)))
    if a.sounds_only:
        return sons_seuls(oars, a, outils, site, travail)
    if a.effects_only:
        return teleports_seuls(oars, a, outils, site, travail, "effects", ("py.oars2site.fx_nb", "py.oars2site.fx_zero", "py.oars2site.fx_bilan"), len)
    if a.slides_only:
        return teleports_seuls(oars, a, outils, site, travail, "slides", ("py.oars2site.img_nb", "py.oars2site.img_zero", "py.oars2site.img_bilan"), len)
    if a.vehicles_only:
        return teleports_seuls(oars, a, outils, site, travail, "vehicles", ("py.oars2site.veh_nb", "py.oars2site.veh_zero", "py.oars2site.veh_bilan"), len)
    if a.teleports_only:
        return teleports_seuls(oars, a, outils, site, travail)
    if a.lights_only:
        return lumieres_seules(oars, a, outils, site, travail)
    if a.doors_only:
        return portes_seules(oars, a, outils, site, travail)
    if a.dry_run:
        for o in oars:
            fait = (site / nom_region(o) / (nom_region(o) + ".config.json")).exists() and not a.force
            print(_tr("py.oars2site.dry_saute", o.name, site, nom_region(o)) if fait else _tr("py.oars2site.dry_convertir", o.name, site, nom_region(o)))
        if not (site / "carte.html").exists():
            print(_tr("py.oars2site.dry_carte", site))
        return 0
    if a.compresser and a.split != "never" and not (shutil.which("gltfpack") or shutil.which("npx")):   # 1.15.281
        a.compresser = False
        print(_tr("py.oars2site.sans_gltfpack"))
    site.mkdir(parents=True, exist_ok=True)
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    carte = site / "carte.html"
    if not carte.exists():               # la page de la carte des mondes : copiée au début si elle manque, jamais écrasée
        if (outils / "carte.html").is_file():
            shutil.copy2(outils / "carte.html", carte)
            print(_tr("py.oars2site.carte_copiee"))
        else:
            print(_tr("py.oars2site.carte_absente", outils))
    if not (site / "avatars").exists() and (outils / "avatars").is_dir():      # 1.16.72 : avatars proposes dans Reglages, jamais ecrases
        shutil.copytree(outils / "avatars", site / "avatars")
        print(_tr("py.oars2site.avatars_copies"))
    rapport = []
    for k, o in enumerate(oars, 1):
        journal = Journal(travail / "logs" / (nom_region(o) + ".log"))
        journal.ecrire("=== %s : %s ===\n" % (datetime.datetime.now().isoformat(timespec="seconds"), o))
        print(_tr("py.oars2site.progres", k, len(oars), o.name), flush=True)
        try:
            r = convertir(o, a, outils, site, travail, journal)
        except Exception as e:                       # une région ne doit jamais arrêter les autres
            r = {"oar": o.name, "region": nom_region(o), "status": "failed", "message": _tr("py.oars2site.msg_inattendue", e), "seconds": 0, "mode": None, "address": ""}
        journal.ecrire("\n" + (FIN_OK if r["status"] == "ok" else "[end] " + r["status"]) + "\n")
        journal.fermer()
        if not a.keep_work:
            shutil.rmtree(travail / nom_region(o), ignore_errors=True)      # aussi après un échec (le journal suffit à comprendre, un GLB peut être énorme)
        rapport.append(r)
        mot = {"ok": _tr("py.oars2site.statut_ok"), "skipped": _tr("py.oars2site.statut_saute"), "failed": _tr("py.oars2site.statut_echec")}[r["status"]]
        detail = " (%s, %.0f s)" % (r["mode"], r["seconds"]) if r["status"] == "ok" else ""
        print("        " + mot + detail + (" : " + r["message"] if r["message"] else ""), flush=True)
    if any(r["status"] == "ok" for r in rapport):
        journal = Journal(travail / "logs" / "_scan-sites.log")
        code, _ = lancer([sys.executable, str(outils / "glb2html.py"), "--scan-sites", str(site)], journal, a.timeout_min)
        journal.fermer()
        print(_tr("py.oars2site.scan_ok") if code == 0 else _tr("py.oars2site.scan_echec", code, travail / "logs" / "_scan-sites.log"))
    (travail / "conversion_report.json").write_text(json.dumps(
        {"date": datetime.datetime.now().isoformat(timespec="seconds"), "site": str(site), "regions": rapport}, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(r["status"] == "ok" for r in rapport)
    sk = sum(r["status"] == "skipped" for r in rapport)
    ko = sum(r["status"] == "failed" for r in rapport)
    print(_tr("py.oars2site.bilan", ok, sk, ko, travail))
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(main())
