#!/usr/bin/env python3
"""
oar2glb.py - OAR OpenSim -> GLB unique (convoar + réparation + empaquetage)

Usage :  python oar2glb.py --version
         python oar2glb.py "P:\\chemin\\MaRegion.oar" [--reencode] [--max 10000] [--convoar chemin\\convoar.exe] [--keep] [--keep-invisible] [--markers]
         python oar2glb.py "P:\\chemin\\MaRegion.oar" --diag [--glb MaRegion.glb]     (ne modifie rien, ne lance pas convoar ; liste aussi les lumières)

Étapes :
 1. (option --reencode) textures J2K de l'OAR décodées puis réencodées proprement avec Pillow
    dans un OAR temporaire -> supprime les "unhandled number of components: 0" de convoar.
 2. convoar lancé via un petit lanceur convoar_inv.exe (compilé une fois avec le csc.exe de Windows)
    qui force la culture invariante : nombres en 0.5 et pas 0,5, sans toucher aux réglages Windows.
 3. Réparation du .gltf (backslashes orphelins) + contrôle de cohérence (tailles des vecteurs).
 4. Retrait des objets hors région : plus haut que --max mètres (10 000), ou à plus de 1 100 m du bord.
 5. Meshes riggés (animesh) : bloc skin lu dans assets/*_mesh.llmesh ; échelle du prim ignorée, bind_shape_matrix
    appliquée aux sommets, modèle posé au sol (terrain de l'OAR) à la position de la racine de l'objet.
    Prims entièrement transparents (faces alpha 0 ou texture invisible standard) retirés (--keep-invisible pour les garder).
 6. Empaquetage en un seul .glb (buffers + textures intégrés), pur Python.
Sortie : MaRegion.glb à côté de l'OAR.
"""
import argparse, base64, copy, io, json, math, os, re, shutil, struct, subprocess, sys, tarfile, tempfile, time, traceback, uuid, zlib
from pathlib import Path

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden","py.oar2glb.0_5d_1_2_3_rigge":"{0:5d} | {1} | {2} | {3} | gerigged: {4} | Skalierung der Prim {5} | Skalierung bind_shape {6} | transparent: {7} | Wurzelbox des Animesh: {8} | GLB: {9}","py.oar2glb.0_face_s_a_part":" (+{0} Fläche(n) separat)","py.oar2glb.accesseur_0_non_gere":"Accessor {0} nicht unterstützt","py.oar2glb.accesseur_0_non_gere_float_vec3":"Accessor {0} nicht unterstützt (einfacher float VEC3 erwartet)","py.oar2glb.accesseur_position_0_bufferview_1_buffer":"      Accessor POSITION {0}; bufferView {1}; Puffer {2} {3} B; erste 3 Vertices {4}","py.oar2glb.ajouter_un_mat_rouge_de_15":"an jedes platzierte gerigged Tier einen roten Mast von 15 m anfügen (um es im Viewer wiederzufinden)","py.oar2glb.altitude_de_la_racine":"Höhe der Wurzel","py.oar2glb.args":"[args]","py.oar2glb.aucune":"keine","py.oar2glb.aucune_geometrie":"keine Geometrie","py.oar2glb.avec_diag_glb_ou_gltf_a":"mit --diag: zu vergleichende GLB oder .gltf; Standard: die .gltf des Ordners <oar>-GLTF (von --keep behalten), sonst die benachbarte .glb","py.oar2glb.avec_terrain_seul_fichier_glb_de":"mit --terrain-only oder --tex-only: Ausgabe-GLB-Datei (Standard: X-terrain.glb oder X-tex512.glb / X-q60.glb / X-tex512-q60.glb, neben dem Original); mit --lights-only: Lichterdatei (Standard: NOM.lights.json neben dem OAR)","py.oar2glb.bind_shape_matrix_0":"      bind_shape_matrix: {0}","py.oar2glb.bind_shape_matrix_non_inversible":"bind_shape_matrix nicht invertierbar","py.oar2glb.bloc_skin_present_mais_illisible":"Skin-Block vorhanden, aber nicht lesbar","py.oar2glb.boite_racine_d_animesh":"Wurzelbox des Animesh","py.oar2glb.cle_llsd_attendue":"LLSD-Schlüssel erwartet","py.oar2glb.controle_0_pieds_a_1_2f":"[Prüfung] '{0}' Füße bei {1:.2f} m, Mitte {2:.2f} m: ","py.oar2glb.convoar":"[convoar]","py.oar2glb.convoar_0_image_s_annoncee_s":"[convoar] {0} vom .gltf angekündigte(s) Bild(er) fehlt/fehlen im Ordner (Beispiele: {1}): neuer Versuch {2}/{3}, bereits geschriebene Bilder bleiben erhalten","py.oar2glb.convoar_0_image_s_recuperee_s":"[convoar] {0} Bild(er) aus dem vorherigen Versuch übernommen","py.oar2glb.convoar_code_retour_0":"[convoar] Rückgabecode {0}","py.oar2glb.correctif_0_mesh_es_rigge_s":"[Korrektur] {0} gerigged(e) Mesh(es) neu skaliert, {1} unsichtbare Prim(s) entfernt","py.oar2glb.mesh_vide":"[leeres Mesh] {0} leere(s) convoar-Mesh(es) entfernt (sonst ist das GLB nicht lesbar): {1}","py.oar2glb.cote_d_un_patch_de_terrain":"Seitenlänge eines Geländeabschnitts (Patch) in Metern, 2 bis 255 (Standard {0})","py.oar2glb.dans_la_boite_de_0_objet":"in der Box von {0} Objekt(en): {1}","py.oar2glb.defaut_d_opensim_aucun_waterheight_dans":"OpenSim-Standard, kein WaterHeight in settings/","py.oar2glb.desc":"oar2glb.py {0}: wandelt eine OpenSim-Regionssicherung (.oar) in eine einzige GLB um (convoar, Reparatur, vollständiges Gelände, Verpackung).","py.oar2glb.dessous_de_la_boite_racine":"unterhalb der Wurzelbox","py.oar2glb.diag_0_objet_s_1_partie":"[Diag] {0} Objekt(e), {1} Teil(e); Gelände {2}; {3}","py.oar2glb.diag_nuds_glb_dont_tous_les":"[Diag] GLB-Knoten, deren Materialien alle transparent sind: {0}","py.oar2glb.diag_pos":"      Position {0}; Gelände {1}; {2}","py.oar2glb.diag_rigges_0_transparents_1_boites":"[Diag] gerigged: {0}; transparent: {1}; Wurzelboxen von Animesh: {2}; gefundene GLB-Knoten: {3}/{4}","py.oar2glb.diag_uuid_lisibles_dans_les_nuds":"[Diag] lesbare UUIDs in den GLB-Knoten: {0}; Beispiele für Knoten:","py.oar2glb.domaine_de_position_du_mesh_0":"      Positionsbereich des Meshes ({0} Teil-Mesh(es)): ","py.oar2glb.eau_attention_defaut":"[Wasser] ACHTUNG: das OAR hat kein WaterHeight, standardmäßig 20 m; wenn das Meer einer Seite zu hoch oder zu niedrig erscheint, mit --sea-m von glb2html.py einstellen","py.oar2glb.eau_inscrite":"[Wasser] Wasserstand der Region: {0:g} m ({1}); in die GLB geschrieben, die Seiten verwenden ihn, um das Meer zu platzieren","py.oar2glb.echelle_du_prim_appliquee_0":" ; angewandte Skalierung der Prim: {0}","py.oar2glb.en_tete_du_mesh_illisible_0":"Mesh-Kopf nicht lesbar ({0})","py.oar2glb.entree_pour_fermer":"Eingabetaste zum Schließen...","py.oar2glb.epilog":"Beispiele:\n  python oar2glb.py \"P:\\Pfad\\MeineRegion.oar\"\n  python oar2glb.py \"P:\\Pfad\\MeineRegion.oar\" --keep --markers\n  python oar2glb.py \"P:\\Pfad\\MeineRegion.oar\" --diag        (ändert nichts, startet convoar nicht)\n  python oar2glb.py --terrain-only MeineRegion.glb \"P:\\Pfad\\MeineRegion.oar\"\n  python oar2glb.py --tex-only MeineRegion.glb --tex-size 1024        (Texturen einer fertigen GLB verkleinern: schreibt MeineRegion-tex1024.glb)","py.oar2glb.erreur_0_introuvable":"[FEHLER] {0} nicht gefunden","py.oar2glb.erreur_0_introuvable_annonce_par_le":"[FEHLER] {0} nicht gefunden (vom .gltf angekündigt).\n  {1} enthält {2} Datei(en), davon {3} .buf: ","py.oar2glb.erreur_0_le_premier_chunk_n":"[FEHLER] {0}: der erste Chunk ist kein JSON","py.oar2glb.erreur_0_le_tampon_0_n":"[FEHLER] {0}: Puffer 0 ist nicht der des BIN-Chunks","py.oar2glb.erreur_0_n_est_pas_un":"[FEHLER] {0} ist keine GLB","py.oar2glb.erreur_0_n_est_pas_un_2":"[FEHLER] {0} ist keine GLB der Version 2","py.oar2glb.erreur_0_tronque":"[FEHLER] {0} abgeschnitten","py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille":"[FEHLER] {0} Vektoren mit falscher Größe: Zahlen mit Dezimalkomma geschrieben.\n  ","py.oar2glb.erreur_aucun_gltf_produit_dans_0":"[FEHLER] keine .gltf in {0} erzeugt","py.oar2glb.erreur_compilation_du_lanceur_0_1":"[FEHLER] Kompilierung des Starters:\n{0}{1}","py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar":"[FEHLER] convoar nicht gefunden: {0}\n  convoar.exe ist der externe Konverter, den oar2glb.py benötigt. Quelle (im Ordner dist/convoar des Repositorys enthalten): {1}\n  Seinen Speicherort mit --convoar PFAD angeben (oder die Variable CONVOAR, oder ihn in den PATH legen, oder in einen Ordner convoar neben oar2glb.py).","py.oar2glb.erreur_csc_exe_net_framework_4":"[FEHLER] csc.exe (.NET Framework 4) nicht gefunden","py.oar2glb.erreur_gltf_invalide_0_ligne_1":"[FEHLER] ungültige .gltf: {0}\n  Zeile {1}: {2}","py.oar2glb.erreur_oar_abime":"[FEHLER] das OAR ist beschädigt: {0}\n  {1}\n  Die Datei ist unvollständig oder defekt (abgebrochener Download, Datenträger): erneut herunterladen oder exportieren.","py.oar2glb.gltf_barres_reparees":"[Protokoll] .gltf: abschließender Backslash in Namen nicht verdoppelt (Fehler von convoar): repariert.","py.oar2glb.erreur_la_sortie_ne_peut_pas":"[FEHLER] die Ausgabe darf nicht die ursprüngliche GLB sein (wird nie überschrieben)","py.oar2glb.erreur_mono_introuvable_0":"[FEHLER] Mono nicht gefunden: unter Linux wird convoar.exe ({0}) mit Mono gestartet.\n  Debian oder Ubuntu: apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil\n  Auf Debian 13 mit der in dist/convoar mitgelieferten convoar.exe ausprobiert; macOS: nicht ausprobiert.","py.oar2glb.erreur_oar_obligatoire":"[FEHLER] die OAR-Datei ist erforderlich (außer bei --tex-only)","py.oar2glb.erreur_reencode_demande_pillow_absent_de":"[FEHLER] --reencode erfordert Pillow, das in diesem Python fehlt ({0}).\n  In genau diesem Python installieren: & \"{1}\" -m pip install pillow","py.oar2glb.erreur_terrain_patch_doit_etre_compris":"[FEHLER] --terrain-patch muss zwischen 2 und 255 liegen (16-Bit-Indizes: (Seite + 1)² Vertices höchstens 65 536)","py.oar2glb.erreur_tex_only_et_terrain_only":"[FEHLER] --tex-only und --terrain-only lassen sich nicht kombinieren: nur eines auf einmal","py.oar2glb.erreur_lights_only_seul":"[FEHLER] --lights-only lässt sich nicht mit --tex-only, --terrain-only oder --diag kombinieren: nur eines davon","py.oar2glb.erreur_tex_only_sans_option":"[FEHLER] --tex-only erfordert --tex-size und/oder --tex-quality","py.oar2glb.erreur_tex_pillow":"[FEHLER] --tex-size und --tex-quality erfordern Pillow: pip install pillow","py.oar2glb.erreur_tex_quality":"[FEHLER] --tex-quality muss zwischen 1 und 95 liegen","py.oar2glb.erreur_tex_size":"[FEHLER] --tex-size muss 0 (keine Verkleinerung) sein oder zwischen 16 und 8192 liegen","py.oar2glb.espace_libre_sur_0_1_1f":"\n  Freier Speicherplatz auf {0}: {1:.1f} GB","py.oar2glb.etendue_0_objets_de_1_a":"[Ausdehnung] {0} Objekte von {1} bis {2}  (glTF: X, Höhe, -Y)","py.oar2glb.fin_de_table_llsd_attendue":"Ende der LLSD-Tabelle erwartet","py.oar2glb.fin_de_tableau_llsd_attendue":"Ende des LLSD-Arrays erwartet","py.oar2glb.force_terrain_oui":"erzwungen (--terrain yes)","py.oar2glb.garder_les_fichiers_intermediaires":"Zwischendateien behalten","py.oar2glb.garder_les_prims_entierement_transparents_re":"vollständig transparente Prims behalten (standardmäßig entfernt)","py.oar2glb.geometrie_du_llmesh_illisible":"Geometrie des .llmesh nicht lesbar","py.oar2glb.glb_0_1":"[GLB] {0} -> {1}","py.oar2glb.glb_0_contient_1_fichier_s":"[GLB] {0} enthält {1} Datei(en): ","py.oar2glb.glb_0_texture_s_absente_s":"[GLB] {0} Textur(en) von {1} fehlen, durch Grau ersetzt. Beispiele: ","py.oar2glb.glb_fichiers_images_presents_exemples":"[GLB] vorhandene Bilddateien, Beispiele: ","py.oar2glb.hauteur_max_m_d_un_objet":"maximale Höhe (m) eines Objekts, darüber wird es entfernt; Standard 10000","py.oar2glb.gardes_loin":"[fern] behalten: {0} Objekt(e) neben der Region, {1} in der Höhe (über 600 m)","py.oar2glb.help.convoar":"Pfad von convoar.exe (Standard: Variable CONVOAR, sonst convoar im PATH, sonst convoar\\convoar.exe aus dem Ordner dist des Repositorys, oder convoar.exe neben oar2glb.py). Quelle: https://github.com/Misterblue/convoar/tree/master/dist","py.oar2glb.help.check_convoar":"angeben, welches convoar.exe verwendet würde (--convoar, Variable CONVOAR, PATH oder Ordner convoar neben dem Skript) und ob es existiert, ohne etwas umzuwandeln oder ein Protokoll zu schreiben; Rückgabecode 0, wenn es existiert, sonst 1","py.oar2glb.convoar_trouve_0":"[convoar] {0}","py.oar2glb.help.no_pbr":"die PBR-Materialien von OpenSim 0.9.3 nicht anwenden (convoar ignoriert sie: die Prims behalten dann ein gewöhnliches Material)","py.oar2glb.help.oar":".oar-Datei (oder .tgz) der zu konvertierenden Region","py.oar2glb.help.pbr_size":"maximale Seitenlänge in Pixeln der dem GLB hinzugefügten PBR-Texturen (Standard {0}; 0 = Originalgröße). Erfordert Pillow (pip install pillow)","py.oar2glb.help.tex_only":"statt ein OAR zu konvertieren: wendet --tex-size und/oder --tex-quality auf die gewöhnlichen Texturen einer fertigen GLB an (kein OAR nötig, um mehrere Werte auszuprobieren, ohne die Konvertierung zu wiederholen) und schreibt eine neue GLB, das Original wird nie verändert: NAME-tex512.glb, NAME-q60.glb oder NAME-tex512-q60.glb neben dem Original oder die mit --output angegebene Datei. Die Bilder der PBR-Materialien werden nicht angetastet. Erfordert Pillow (pip install pillow)","py.oar2glb.help.lights_only":"statt das OAR umzuwandeln: liest nur seine Lichter neu (wenige Sekunden, ohne convoar) und schreibt NOM.lights.json neben das OAR (oder in die Datei von --output); die GLB bleibt unberührt","py.oar2glb.help.tex_quality":"komprimiert die gewöhnlichen Texturen der GLB als JPEG der Qualität Q, von 1 (stark verschlechtert, sehr leicht) bis 95 (nah am Original, schwerer), ohne ihre Abmessungen zu ändern; allein recodiert es alle undurchsichtigen Texturen; mit --tex-size legt es auch die Qualität der verkleinerten Texturen fest ({0}, wenn --tex-quality fehlt). Eine Textur, deren komprimierte Fassung nicht leichter ist, behält ihre ursprünglichen Bytes; eine transparente Textur wird nie so komprimiert. Erfordert Pillow (pip install pillow)","py.oar2glb.help.tex_size":"verringert die Pixelzahl der gewöhnlichen Texturen der GLB: jede Textur, deren größte Seite N Pixel überschreitet, wird auf N Pixel zurückgeführt. N: 0 (Standard) = keine Verkleinerung, sonst 16 bis 8192 (Beispiele: 1024, 512, 256). Je kleiner N, desto leichter die GLB und desto unschärfer die Region aus der Nähe; bereits kleinere Texturen ändern sich nicht. Ergebnis als JPEG (Qualität: --tex-quality, standardmäßig {0}) oder als PNG, wenn die Textur transparent ist. Berührt die PBR-Texturen nicht (--pbr-size). Erfordert Pillow (pip install pillow)","py.oar2glb.hors_region_node_0_1_a":"[außerhalb der Region] node {0} '{1}' bei {2} entfernt","py.oar2glb.invisible_node_0_1_retire_2":"[unsichtbar] node {0} '{1}' entfernt: {2}","py.oar2glb.lanceur_0_compile_1":"[Starter] {0} kompiliert ({1})","py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources":"[Starter] {0} aktualisiert (loadFromRemoteSources)","py.oar2glb.le_nud_n_a_pas_de":"der Knoten hat kein Mesh","py.oar2glb.les_patches_de_terrain_sont_deja":"die Geländeabschnitte sind bereits in dieser GLB: unverändert","py.oar2glb.libre_aucune_boite_d_objet_ne":"frei (keine Objektbox enthält es)","py.oar2glb.list_paren":" (Liste: {0})","py.oar2glb.log_0":"[Protokoll] {0}","py.oar2glb.lu_dans":"gelesen in ","py.oar2glb.materiau_glb_0_r_couleur_1":"      GLB-Material: {0!r} Farbe {1} Modus {2} Bild {3}","py.oar2glb.materiaux_transparents_glb":"transparente Materialien (GLB)","py.oar2glb.ne_pas_attendre_entree_a_la":"am Ende nicht auf die Eingabetaste warten","py.oar2glb.ne_pas_lancer_convoar_ajouter_le":"convoar nicht starten: das vollständige Gelände zu dieser GLB hinzufügen (schreibt X-terrain.glb, das Original wird nie verändert)","py.oar2glb.lum_aucune":"[Lichter] keine Prim leuchtet in diesem OAR: nichts geschrieben ({0} entfernt, falls vorhanden)","py.oar2glb.lum_invisible":" | unsichtbare Prim (aus der GLB entfernt, außer mit --keep-invisible)","py.oar2glb.lum_ligne":"{0:5d} | {1} | {2} | Position {3} | Farbe {4} | Intensität {5:.2f} | Radius {6:.1f} m | Abfall {7:.2f}","py.oar2glb.lum_proj":"      Projektor: Winkel {0:.2f} rad ({1:.0f}°), Fokus {2:.2f}, Umgebung {3:.2f}, Textur {4}, -Z-Achse der Prim {5} (Strahlrichtung zu prüfen)","py.oar2glb.lum_titre":"[Lichter] {0} leuchtende Prim(s), davon {1} Projektor(en); nur Auflistung, nichts wird umgewandelt (Position: X, Y, Z von OpenSim, Z = Höhe)","py.oar2glb.lum_ecrites":"[Lichter] {0} Licht(er), davon {1} Projektor(en), in {2} geschrieben (Bezugssystem der GLB)","py.oar2glb.lum_eclat":"[Lichter] {0} Fullbright-Objekt(e) ohne Licht (Leuchten) in {1} geschrieben","py.oar2glb.lum_flammes":"[Lichter] {0} Flamme(n): ihr Licht flackert auf der Seite","py.oar2glb.lum_nuit":"[Lichter] {0} Lampe(n), in der OAR von der Sonne gesteuert: die Seite schaltet sie nur nachts ein","py.oar2glb.lum_clic":"[Lichter] {0} Lampe(n) per Klick ein- oder ausschaltbar","py.oar2glb.portes_avance":"[Türen] {0} %: {1}","py.oar2glb.portes_limite":"[Türen] {0} Objekt(e) mit zu lang laufendem Skript, an der Rechengrenze angehalten: {1}","py.oar2glb.portes_ecrites":"[Türen] {0} Tür(en) in {1} geschrieben; {2} Objekt(e), deren Skript keine einfache Bewegung ergibt, {3} unlesbare(s) Skript(e)","py.oar2glb.portes_glb":"[Türen] {0} von {1} Tür(en) auch in das GLB geschrieben","py.oar2glb.sieges":"[Sitze] {0} Sitzplatz/-plätze in das GLB geschrieben, davon {1} von unsichtbaren Teilen; {2} ausgelassen (Objekt ganz unsichtbar)","py.oar2glb.partages":"[Teile] {0} Teil(e), die convoar zwei Objekten zugleich gab: jedes hat nun sein eigenes","py.oar2glb.portes_bruits":"[Türen] {0} Tür(en) mit Geräusch; {1} Klang/Klänge des OAR in derselben Datei ({2} KB); {3} Tür(en), deren Klang im OAR fehlt: gewöhnliches Geräusch","py.oar2glb.portes_aucune":"[Türen] {0} Türskript(e), keine einfache Bewegung: nichts geschrieben","py.oar2glb.erreur_doors_only_seul":"[FEHLER] --doors-only lässt sich nicht mit --tex-only, --terrain-only, --diag, --lights-only oder --particles-only kombinieren: nur eines davon","py.oar2glb.help.doors_only":"statt das OAR umzuwandeln: liest nur seine Türen neu (Öffnungsskripte trocken abgespielt, ohne convoar) und schreibt NOM.doors.json neben das OAR (oder in die Datei von --output); das GLB bleibt unberührt","py.oar2glb.tp_ailleurs":"[Teleporter] {0} Objekt(e) in eine andere Region oder ein anderes Grid: ausgelassen","py.oar2glb.tp_vide":"[Teleporter] {0} Tafel(n) ins Leere oder ohne Ziel: ausgelassen","py.oar2glb.tp_restes":"[Teleporter] {0} alte Sitzposition(en) auf Tafeln, die woandershin führen: ausgelassen","py.oar2glb.tp_ecrits":"[Teleporter] {0} Ziel(e), geschrieben in {1}: {2} Sitzteleporter, {3} Klickskript(e); {4} ohne Namen","py.oar2glb.erreur_teleports_only_seul":"[FEHLER] --teleports-only wird allein verwendet","py.oar2glb.help.teleports_only":"statt das OAR umzuwandeln: liest nur seine Teleporttafeln neu (Skripte trocken abgespielt, ohne convoar) und schreibt NAME.teleports.json neben das OAR (oder in die Datei von --output); das GLB bleibt unberührt","py.oar2glb.veh_ecrits":"[Fahrzeuge] {0} Fahrzeug(e), geschrieben in {1}: Geschwindigkeiten gelesen für {2}, Fahrersitz für {3}, Motorgeräusch für {4} ({5} KB Klänge)","py.oar2glb.veh_illisibles":"[Fahrzeuge] {0} Skript(e) nicht verstanden: diese Fahrzeuge fahren mit den Geschwindigkeiten der Seite","py.oar2glb.veh_avance":"[Fahrzeuge] Skripte werden gelesen: {0}","py.oar2glb.erreur_vehicles_only_seul":"[FEHLER] --vehicles-only wird allein verwendet","py.oar2glb.help.vehicles_only":"statt das OAR umzuwandeln: liest nur seine Fahrzeuge neu (Skripte trocken abgespielt, ohne convoar) und schreibt NAME.vehicles.json neben das OAR (oder in die Datei von --output); das GLB bleibt unberührt","py.oar2glb.img_ecrits":"[Bilder] {0} Objekt(e) mit wechselndem Bild, geschrieben in {1}: {2} von selbst, {3} per Klick; {4} Bild(er), {5} MB","py.oar2glb.img_illisibles":"[Bilder] {0} Objekt(e), deren Skript nicht verstanden wurde oder kein Bild wechselt: sie behalten ihres ({1})","py.oar2glb.img_avance":"[Bilder] Skripte werden gelesen: {0}","py.oar2glb.img_pillow":"[Bilder] Pillow fehlt: die wechselnden Bilder werden nicht übernommen (pip install pillow)","py.oar2glb.erreur_slides_only_seul":"[FEHLER] --slides-only wird allein verwendet","py.oar2glb.help.slides_only":"statt das OAR umzuwandeln: liest nur seine Objekte mit wechselndem Bild neu (Skripte trocken abgespielt, ohne convoar) und schreibt NAME.slides.json und den Ordner NAME.slides neben das OAR (oder neben die Datei von --output); das GLB bleibt unberührt","py.oar2glb.fx_avance":"[Feuer] Skripte werden gelesen: {0}","py.oar2glb.fx_ecrits":"[Feuer] {0} Objekt(e) zum Ein- und Ausschalten per Klick, geschrieben in {1}: {2} Partikelquelle(n), {3} Geräusch(e); {4} am Anfang aus","py.oar2glb.erreur_effects_only_seul":"[FEHLER] --effects-only wird allein verwendet","py.oar2glb.help.effects_only":"statt das OAR umzuwandeln: liest nur seine Feuer, Rauchquellen und Brunnen neu, die ein Klick ein- und ausschaltet (Skripte trocken abgespielt, ohne convoar), und schreibt NAME.effects.json und den Ordner NAME.effects neben das OAR (oder neben die Datei von --output) neu; das GLB bleibt unberührt","py.oar2glb.erreur_sounds_only_seul":"[FEHLER] --sounds-only wird allein verwendet","py.oar2glb.help.sounds_only":"statt das OAR umzuwandeln: liest nur seine Umgebungsgeräusche neu (ohne convoar) und schreibt NOM.sounds.json und den Ordner NOM.sounds neben dem OAR (oder der Datei von --output) neu; das GLB bleibt unberührt","py.oar2glb.help.no_doors":"die Türen des OAR nicht schreiben (Datei X.doors.json neben dem GLB)","py.oar2glb.rot_ecrites":"[Drehungen] {0} Teil(e) drehen sich auf der Seite (AngularVelocity); {1} ausgelassen (physisch oder in Bewegung), {2} ohne Knoten im GLB","py.oar2glb.anim_cont":"[Animationen] {0} Teil(e) mit fortlaufender Texturanimation (Scrollen, Drehung, Zoom: {1} Fläche(n)) von der Seite abgespielt; {2} ohne Knoten im GLB; {3} Fläche(n) mit eigener Texturtransformation (Versatz angenähert)","py.oar2glb.fantomes":"[Phantome] {0} Phantomteil(e) in der Seite durchschreitbar; {1} ohne Knoten im GLB","py.oar2glb.souples":"[flexibel] {0} flexible(s) Teil(e): Parameter an ihrem Knoten gespeichert (durchschreitbar); {1} ohne Knoten im GLB","py.oar2glb.textes":"[Texte] {0} schwebende(r) Text(e) in der Seite, davon {1} auf einem unsichtbaren Prim; {2} transparente ausgelassen","py.oar2glb.kfm_ecrits":"[Bewegungen] {0} Objekt(e) mit programmierter Bewegung, von der Seite abgespielt (llSetKeyframedMotion); {1} unbewegt gelassen (in der OAR angehalten oder ohne Rückkehr zum Start), {2} unlesbar, {3} ohne Knoten im GLB","py.oar2glb.ps_ecrites":"[Partikel] {0} Quelle(n), {1} Textur(en) als PNG, {2} Textur(en) fehlend oder unlesbar (Standardtextur): {3}","py.oar2glb.ps_illisibles":"[Partikel] {0} unlesbare(s) System(e) ignoriert (der Viewer zeigt sie auch nicht)","py.oar2glb.ps_aucune":"[Partikel] kein Partikelsystem in diesem OAR","py.oar2glb.erreur_particles_only_seul":"[FEHLER] --particles-only lässt sich nicht mit --tex-only, --terrain-only oder --diag kombinieren (nur mit --lights-only)","py.oar2glb.erreur_ps_lights_output":"[FEHLER] --output gilt nur mit einer der beiden Optionen: --lights-only oder --particles-only","py.oar2glb.help.particles_only":"statt das OAR umzuwandeln: liest nur seine Partikelsysteme neu (ohne convoar) und schreibt NOM.particles.json und den Ordner NOM.particles (Texturen) neben das OAR (oder unter dem Namen von --output); das GLB bleibt unverändert; mit --lights-only kombinierbar","py.oar2glb.help.no_particles":"die Partikelsysteme des OAR nicht schreiben (Datei X.particles.json und Ordner X.particles neben dem GLB)","py.oar2glb.ne_rien_modifier_lister_les_objets":"nichts ändern: die Objekte des OAR, ihren Skin und den entsprechenden GLB-Knoten auflisten, dann die leuchtenden Prims (Lichter und Projektoren)","py.oar2glb.node_0_nom_1_r_extras":"       node {0}: Name={1!r} extras={2} Schlüssel={3}","py.oar2glb.non_pas_un_mesh":"nein (kein Mesh)","py.oar2glb.nud":"Knoten","py.oar2glb.nud_0_1_2_echelle_du":"Knoten {0} '{1}' [{2}]; Skalierung des Knotens {3}","py.oar2glb.nud_introuvable":"Knoten nicht gefunden","py.oar2glb.nud_terrain_sans_min_max_d":"Knoten „Terrain“ ohne min/max des Accessors: Abdeckung unbekannt, unverändert (--terrain yes zum Erzwingen)","py.oar2glb.oar2glb_0":"[oar2glb] {0}","py.oar2glb.oar2glb_0_2":"oar2glb {0}","py.oar2glb.oar_0_illisible_1":"[OAR] {0} nicht lesbar ({1})","py.oar2glb.car_xml_retires":"[OAR] {0} Objekt(e): in XML unzulässige Zeichen (wie &#x1;) vor dem Lesen entfernt","py.oar2glb.oar_0_objets_de_1_a":"[OAR] {0} Objekte von {1} bis {2}  (X, Y, Z OpenSim, Z = Höhe)","py.oar2glb.oar_region_0_g_x_1":"[OAR] Region {0:g} x {1:g} m","py.oar2glb.ok_0_1_1f_mo_2":"[OK] {0}  ({1:.1f} MB, {2} Meshes, {3} Texturen, {4} Objekt(e) außerhalb der Region entfernt)","py.oar2glb.pas_de_glb_correspondance_non_evaluee":"keine GLB: Zuordnung nicht ausgewertet (--glb)","py.oar2glb.pas_de_nud_terrain_de_convoar":"kein Knoten „Terrain“ von convoar: unverändert (--terrain yes, um die Patches trotzdem hinzuzufügen)","py.oar2glb.pbr_materiau_absent_0":"[PBR] {0} von Prims genannte(s) Material(ien) fehlt/fehlen im OAR: Flächen so belassen, wie convoar sie erzeugt hat","py.oar2glb.pbr_pillow_absent":"[PBR] Pillow fehlt: die PBR-Materialien werden ohne ihre Texturen angewendet (pip install pillow, um sie zu erhalten).","py.oar2glb.pbr_resume_0_1_2_3":"[PBR] {0} Prim(s) mit PBR-Material, {1} Material(ien), {2} Textur(en), {3} Bytes hinzugefügt","py.oar2glb.pbr_sans_noeud_0":"[PBR] {0} PBR-Prim(s) ohne Knoten in der GLB: ignoriert","py.oar2glb.pbr_textures_absentes_0":"[PBR] {0} Textur(en) der Materialien fehlt/fehlen im OAR oder nicht lesbar: Flächen ohne diese Textur","py.oar2glb.reencoder_les_textures_j2k_avant_convoar":"J2K-Texturen vor convoar neu kodieren","py.oar2glb.reperes_0_mat_s_rouge_s":"[Markierungen] {0} roter Mast/rote Masten von 15 m hinzugefügt, einer pro platziertem Tier","py.oar2glb.rigge_0_1_ignore":"[gerigged] '{0}': {1}, ignoriert","py.oar2glb.rigge_0_1_morceau_x_echelle":"[gerigged] '{0}': {1} Teil(e), Skalierung der Prim {2}, {3:.2f} x {4:.2f} x {5:.2f} m (L x B x H), zentriert bei ({6:.1f}, {7:.1f}), Füße bei {8:.2f} m ({9})","py.oar2glb.rigge_0_1_non_corrige":"[gerigged] '{0}': {1}, nicht korrigiert","py.oar2glb.rigge_0_1_nud_glb_introuvable":"[gerigged] '{0}' ({1}): GLB-Knoten nicht gefunden, nicht korrigiert (siehe --diag)","py.oar2glb.rigge_0_reconstruit_depuis_l_oar":"[gerigged] '{0}' aus dem OAR neu aufgebaut: {1} Fläche(n), {2} Vertices, {3} Dreiecke (convoar: {4} Primitive(n), {5} Vertices), Skalierung der Prim ignoriert {6}, Skalierung von bind_shape {7}","py.oar2glb.rigge_0_taille_obtenue_1_2f":"[gerigged] '{0}': erhaltene Größe {1:.2f} x {2:.2f} x {3:.2f} m unplausibel (außerhalb von {4:g} bis {5:g} m), so belassen, wie convoar es erzeugt hat","py.oar2glb.sans_bind_shape_matrix":"ohne bind_shape_matrix","py.oar2glb.sans_extension":"(ohne Endung)","py.oar2glb.sans_textureentry":"ohne TextureEntry","py.oar2glb.sommets_du_glb_axes_opensim_x":"      Vertices der GLB (OpenSim-Achsen x, y, z): von {0} bis {1}, also {2} m, {3} Vertices","py.oar2glb.sommets_du_glb_illisibles_0":"      Vertices der GLB nicht lesbar ({0})","py.oar2glb.terrain_0":"[Gelände] {0}","py.oar2glb.terrain_0_doublon_maillage":"[Gelände] {0} Knoten „Terrain“ von convoar hatte(n) noch sein Mesh über den Patches (gestreifter Boden): Mesh entfernt","py.oar2glb.terrain_0_nud_s_terrain_de":"[Gelände] {0} Knoten „Terrain“ von convoar aus der Szene entfernt","py.oar2glb.terrain_0_nud_s_terrain_retire":"[Gelände] {0} Knoten „Terrain“ aus der Szene entfernt (ihre Daten bleiben ungenutzt in der GLB); {1:.1f} MB gelesen, in Stücken von höchstens {2} KB","py.oar2glb.terrain_attention_carte_de_0_x":"[Gelände] Achtung: Karte mit {0} x {1} Stichproben für eine Region von {2:g} x {3:g} m","py.oar2glb.terrain_aucun_fichier_ecrit":"[Gelände] keine Datei geschrieben","py.oar2glb.terrain_carte_0_x_1_echantillons":"[Gelände] Karte {0} x {1} Stichproben (1 m); Wasserstand {2:g} m ({3}); {4} Patch(es) von {5} m; {6} Vertices; {7:.1f} MB hinzugefügt; {8:.1f} s","py.oar2glb.terrain_cet_oar_n_a_pas":"[Gelände] dieses OAR hat keine Höhenkarte (terrains/*.r32): Gelände nicht erzeugt, nichts wird geändert","py.oar2glb.terrain_complet_depuis_la_carte_de":"vollständiges Gelände aus der Höhenkarte: auto = ersetzt das Gelände von convoar, wenn es weniger als die Karte abdeckt (Standard), yes = immer, no = nie","py.oar2glb.terrain_de_convoar_complet_couvre_0":"vollständiges Gelände von convoar (deckt {0:.1f} % der Karte ab): unverändert","py.oar2glb.terrain_de_convoar_incomplet_couvre_0":"unvollständiges Gelände von convoar (deckt {0:.1f} % der Karte ab)","py.oar2glb.terrain_desactive_terrain_non":"[Gelände] deaktiviert (--terrain no)","py.oar2glb.tex_recompressees":"[Texturen] {0} von {1} als JPEG der Qualität {2} neu komprimiert: {3:.1f} MB -> {4:.1f} MB","py.oar2glb.tex_reduites":"[Texturen] {0} von {1} auf eine Seitenlänge von höchstens {2} Pixeln verkleinert: {3:.1f} MB -> {4:.1f} MB (JPEG Qualität {5})","py.oar2glb.tex_reduites_recompressees":"[Texturen] {0} von {1} geändert (Seitenlänge höchstens {2} Pixel, JPEG Qualität {3}): {4:.1f} MB -> {5:.1f} MB","py.oar2glb.tex_seul_bilan":"[Texturen] {0} von {1} geändert: {2:.1f} MB -> {3:.1f} MB; GLB: {4:.1f} MB -> {5:.1f} MB ({6:.0f} s)","py.oar2glb.tex_seul_progres":"[Texturen] {0} / {1} Bilder untersucht","py.oar2glb.tex_seul_rien":"[Texturen] mit diesen Werten nichts zu ändern (keine gewöhnliche Textur größer als die Grenze, keine, die leichter wird): keine Datei geschrieben","py.oar2glb.tex_tableau":"[Texturen] {0} gewöhnliche Texturen, {1:.1f} MB (größte Seite: {2} px), Originalgrößen:","py.oar2glb.tex_tranche_derniere":"mehr als {0} px","py.oar2glb.tex_tranche_inconnue":"Größe nicht gelesen","py.oar2glb.tex_tranche_ligne":"    {0}: {1} Texturen, {2:.1f} MB","py.oar2glb.tex_tranche_milieu":"{0} bis {1} px","py.oar2glb.tex_tranche_premiere":"bis zu {0} px","py.oar2glb.texture_0_alpha_1_2f":"Textur {0} Alpha {1:.2f}","py.oar2glb.textures_0_1_2_3_0f":"[Texturen] {0}/{1} ({2} %) - {3:.0f} s","py.oar2glb.textures_0_reencodees_1_illisibles_remplacee":"[Texturen] {0} neu kodiert, {1} nicht lesbare durch ein neutrales Grau ersetzt","py.oar2glb.textures_0_sculpt_maps_laissees_intactes":"[Texturen] {0} Sculpt-Maps unangetastet gelassen","py.oar2glb.textures_0_textures_a_reencoder_sur":"[Texturen] {0} Texturen auf {1} Kernen neu zu kodieren ({2:.0f} s)","py.oar2glb.textures_ecriture_de_0":"[Texturen] schreibe {0}...","py.oar2glb.textures_lecture_de_0":"[Texturen] lese {0}...","py.oar2glb.translation_bind_shape_0":" ; Verschiebung bind_shape {0}","py.oar2glb.type_llsd_inconnu_0_r":"unbekannter LLSD-Typ {0!r}","py.oar2glb.unknown":"unbekannt","py.oar2glb.unreadable":"nicht lesbar","py.oar2glb.uuid_du_mesh":"UUID des Meshes","py.oar2glb.uuid_du_prim":"UUID der Prim","py.oar2glb.var_region_0_objet_s_replace":"[Var-Region] {0} Objekt(e) an ihre tatsächliche Position zurückgesetzt, {1} erkannt, {2} nicht erkannt","py.oar2glb.help.copyright":"Rechtehinweis, der in die GLB geschrieben wird (Feld asset.copyright von glTF, für den Besucher unsichtbar); er folgt der Datei, wenn sie kopiert wird, und dient als Herkunftsnachweis, ohne etwas zu verhindern. Beispiel: --copyright \"© Name des Urhebers 2026, alle Rechte vorbehalten\". Wird von glb2tiles.py automatisch in jede Kachel übernommen","py.oar2glb.sculpt_v_0_mesh_es":"[Sculpts] {0} Sculpt-Mesh(es): v-Koordinate im Bezugssystem ihrer Textur gespiegelt (convoar schreibt sie verkehrt herum; Bäume, Palmwedel und Gras stehen jetzt richtig)","py.oar2glb.sculpt_v_ignore_0_1":"[Sculpts] Mesh {0} unverändert gelassen: {1}","py.oar2glb.sculpt_refaits_0":"[Sculpts] {0} Sculpt-Mesh(es) wie im Viewer neu aufgebaut (Form und Textur aus ihrer Karte gelesen)","py.oar2glb.sculpt_forme_0":"[Sculpts] Mesh {0}: die aus der Karte gelesene Form passt nicht in die Box von convoar, Form von convoar behalten","py.oar2glb.sculpt_v_partage_0":"[Sculpts] Mesh {0} mit einem Nicht-Sculpt-Prim geteilt: unverändert gelassen","py.oar2glb.sculpt_v_mixte_0":"[Sculpts] Mesh {0} unverändert gelassen: Texturtransformation nicht lesbar oder zwischen den Prims, die es teilen, verschieden"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.oar2glb.0_5d_1_2_3_rigge":"{0:5d} | {1} | {2} | {3} | rigged: {4} | prim scale {5} | bind_shape scale {6} | transparent: {7} | animesh root box: {8} | GLB: {9}","py.oar2glb.0_face_s_a_part":" (+{0} separate face(s))","py.oar2glb.accesseur_0_non_gere":"accessor {0} not supported","py.oar2glb.accesseur_0_non_gere_float_vec3":"accessor {0} not supported (plain float VEC3 expected)","py.oar2glb.accesseur_position_0_bufferview_1_buffer":"      POSITION accessor {0}; bufferView {1}; buffer {2} {3} B; first 3 vertices {4}","py.oar2glb.ajouter_un_mat_rouge_de_15":"add a red 15 m pole to each placed rigged animal (to find it in the viewer)","py.oar2glb.altitude_de_la_racine":"altitude of the root","py.oar2glb.args":"[args]","py.oar2glb.aucune":"none","py.oar2glb.aucune_geometrie":"no geometry","py.oar2glb.avec_diag_glb_ou_gltf_a":"with --diag: GLB or .gltf to compare; default: the .gltf of the <oar>-GLTF folder (kept by --keep), otherwise the neighbouring .glb","py.oar2glb.avec_terrain_seul_fichier_glb_de":"with --terrain-only or --tex-only: output GLB file (default: X-terrain.glb, or X-tex512.glb / X-q60.glb / X-tex512-q60.glb, beside the original); with --lights-only: lights file (default: NOM.lights.json next to the OAR)","py.oar2glb.bind_shape_matrix_0":"      bind_shape_matrix: {0}","py.oar2glb.bind_shape_matrix_non_inversible":"non-invertible bind_shape_matrix","py.oar2glb.bloc_skin_present_mais_illisible":"skin block present but unreadable","py.oar2glb.boite_racine_d_animesh":"animesh root box","py.oar2glb.cle_llsd_attendue":"LLSD key expected","py.oar2glb.controle_0_pieds_a_1_2f":"[check] '{0}' feet at {1:.2f} m, center {2:.2f} m: ","py.oar2glb.convoar":"[convoar]","py.oar2glb.convoar_0_image_s_annoncee_s":"[convoar] {0} image(s) announced by the .gltf but missing from the folder (examples: {1}): new attempt {2}/{3}, images already written are kept","py.oar2glb.convoar_0_image_s_recuperee_s":"[convoar] {0} image(s) recovered from the previous attempt","py.oar2glb.convoar_code_retour_0":"[convoar] return code {0}","py.oar2glb.correctif_0_mesh_es_rigge_s":"[fix] {0} rigged mesh(es) rescaled, {1} invisible prim(s) removed","py.oar2glb.mesh_vide":"[empty mesh] {0} empty convoar mesh(es) removed (otherwise the GLB cannot be read): {1}","py.oar2glb.cote_d_un_patch_de_terrain":"side of a terrain patch in meters, 2 to 255 (default {0})","py.oar2glb.dans_la_boite_de_0_objet":"inside the box of {0} object(s): {1}","py.oar2glb.defaut_d_opensim_aucun_waterheight_dans":"OpenSim default, no WaterHeight in settings/","py.oar2glb.desc":"oar2glb.py {0}: converts an OpenSim region backup (.oar) into a single GLB (convoar, repair, full terrain, packing).","py.oar2glb.dessous_de_la_boite_racine":"underside of the root box","py.oar2glb.diag_0_objet_s_1_partie":"[diag] {0} object(s), {1} part(s); terrain {2}; {3}","py.oar2glb.diag_nuds_glb_dont_tous_les":"[diag] GLB nodes whose materials are all transparent: {0}","py.oar2glb.diag_pos":"      position {0} ; terrain {1} ; {2}","py.oar2glb.diag_rigges_0_transparents_1_boites":"[diag] rigged: {0}; transparent: {1}; animesh root boxes: {2}; GLB nodes found: {3}/{4}","py.oar2glb.diag_uuid_lisibles_dans_les_nuds":"[diag] readable UUIDs in GLB nodes: {0}; example nodes:","py.oar2glb.domaine_de_position_du_mesh_0":"      mesh position domain ({0} submesh(es)): ","py.oar2glb.eau_attention_defaut":"[water] WARNING: the OAR has no WaterHeight, 20 m by default; if the sea of a page looks too high or too low, set it with --sea-m of glb2html.py","py.oar2glb.eau_inscrite":"[water] region water level: {0:g} m ({1}); written into the GLB, the pages use it to place the sea","py.oar2glb.echelle_du_prim_appliquee_0":" ; prim scale applied: {0}","py.oar2glb.en_tete_du_mesh_illisible_0":"unreadable mesh header ({0})","py.oar2glb.entree_pour_fermer":"Press Enter to close...","py.oar2glb.epilog":"Examples:\n  python oar2glb.py \"P:\\path\\MyRegion.oar\"\n  python oar2glb.py \"P:\\path\\MyRegion.oar\" --keep --markers\n  python oar2glb.py \"P:\\path\\MyRegion.oar\" --diag        (changes nothing, does not run convoar)\n  python oar2glb.py --terrain-only MyRegion.glb \"P:\\path\\MyRegion.oar\"\n  python oar2glb.py --tex-only MyRegion.glb --tex-size 1024        (lighten the textures of an existing GLB: writes MyRegion-tex1024.glb)","py.oar2glb.erreur_0_introuvable":"[ERROR] {0} not found","py.oar2glb.erreur_0_introuvable_annonce_par_le":"[ERROR] {0} not found (announced by the .gltf).\n  {1} contains {2} file(s), of which {3} .buf: ","py.oar2glb.erreur_0_le_premier_chunk_n":"[ERROR] {0}: the first chunk is not JSON","py.oar2glb.erreur_0_le_tampon_0_n":"[ERROR] {0}: buffer 0 is not the BIN chunk's","py.oar2glb.erreur_0_n_est_pas_un":"[ERROR] {0} is not a GLB","py.oar2glb.erreur_0_n_est_pas_un_2":"[ERROR] {0} is not a version 2 GLB","py.oar2glb.erreur_0_tronque":"[ERROR] {0} truncated","py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille":"[ERROR] {0} vectors of the wrong size: numbers written with a decimal comma.\n  ","py.oar2glb.erreur_aucun_gltf_produit_dans_0":"[ERROR] no .gltf produced in {0}","py.oar2glb.erreur_compilation_du_lanceur_0_1":"[ERROR] launcher compilation:\n{0}{1}","py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar":"[ERROR] convoar not found: {0}\n  convoar.exe is the external converter oar2glb.py needs. Source (supplied in the repository's dist/convoar folder): {1}\n  Give its location with --convoar PATH (or the CONVOAR variable, or put it in the PATH, or in a convoar folder next to oar2glb.py).","py.oar2glb.erreur_csc_exe_net_framework_4":"[ERROR] csc.exe (.NET Framework 4) not found","py.oar2glb.erreur_gltf_invalide_0_ligne_1":"[ERROR] invalid .gltf: {0}\n  line {1}: {2}","py.oar2glb.erreur_oar_abime":"[ERROR] the OAR is damaged: {0}\n  {1}\n  The file is incomplete or corrupt (interrupted download, disk): download or export it again.","py.oar2glb.gltf_barres_reparees":"[log] .gltf: unescaped trailing backslash in names (a convoar defect): repaired.","py.oar2glb.erreur_la_sortie_ne_peut_pas":"[ERROR] the output cannot be the original GLB (never overwritten)","py.oar2glb.erreur_mono_introuvable_0":"[ERROR] Mono not found: on Linux, convoar.exe ({0}) is run with Mono.\n  Debian or Ubuntu: apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil\n  Tried on Debian 13 with the convoar.exe supplied in dist/convoar; macOS: not tried.","py.oar2glb.erreur_oar_obligatoire":"[ERROR] the OAR file is required (except with --tex-only)","py.oar2glb.erreur_reencode_demande_pillow_absent_de":"[ERROR] --reencode needs Pillow, missing from this Python ({0}).\n  Install it in this exact Python: & \"{1}\" -m pip install pillow","py.oar2glb.erreur_terrain_patch_doit_etre_compris":"[ERROR] --terrain-patch must be between 2 and 255 (16-bit indices: (side + 1)² vertices at most 65,536)","py.oar2glb.erreur_tex_only_et_terrain_only":"[ERROR] --tex-only and --terrain-only cannot be combined: one at a time","py.oar2glb.erreur_lights_only_seul":"[ERROR] --lights-only cannot be combined with --tex-only, --terrain-only or --diag: one at a time","py.oar2glb.erreur_tex_only_sans_option":"[ERROR] --tex-only needs --tex-size and/or --tex-quality","py.oar2glb.erreur_tex_pillow":"[ERROR] --tex-size and --tex-quality need Pillow: pip install pillow","py.oar2glb.erreur_tex_quality":"[ERROR] --tex-quality must be between 1 and 95","py.oar2glb.erreur_tex_size":"[ERROR] --tex-size must be 0 (no reduction) or between 16 and 8192","py.oar2glb.espace_libre_sur_0_1_1f":"\n  Free space on {0}: {1:.1f} GB","py.oar2glb.etendue_0_objets_de_1_a":"[extent] {0} objects from {1} to {2}  (glTF: X, height, -Y)","py.oar2glb.fin_de_table_llsd_attendue":"end of LLSD map expected","py.oar2glb.fin_de_tableau_llsd_attendue":"end of LLSD array expected","py.oar2glb.force_terrain_oui":"forced (--terrain yes)","py.oar2glb.garder_les_fichiers_intermediaires":"keep the intermediate files","py.oar2glb.garder_les_prims_entierement_transparents_re":"keep fully transparent prims (removed by default)","py.oar2glb.geometrie_du_llmesh_illisible":"unreadable .llmesh geometry","py.oar2glb.glb_0_1":"[GLB] {0} -> {1}","py.oar2glb.glb_0_contient_1_fichier_s":"[GLB] {0} contains {1} file(s): ","py.oar2glb.glb_0_texture_s_absente_s":"[GLB] {0} texture(s) missing out of {1}, replaced by gray. Examples: ","py.oar2glb.glb_fichiers_images_presents_exemples":"[GLB] image files present, examples: ","py.oar2glb.hauteur_max_m_d_un_objet":"maximum height (m) of an object, removed above it; default 10000","py.oar2glb.gardes_loin":"[far] kept: {0} object(s) beside the region, {1} at altitude (above 600 m)","py.oar2glb.help.convoar":"path of convoar.exe (default: the CONVOAR variable, otherwise convoar from the PATH, otherwise convoar\\convoar.exe supplied in the repository's dist folder, or convoar.exe next to oar2glb.py). Source: https://github.com/Misterblue/convoar/tree/master/dist","py.oar2glb.help.check_convoar":"say which convoar.exe would be used (--convoar, CONVOAR variable, PATH, or convoar folder next to the script) and whether it exists, converting nothing and writing no log; exit code 0 if it exists, 1 otherwise","py.oar2glb.convoar_trouve_0":"[convoar] {0}","py.oar2glb.help.no_pbr":"do not apply the OpenSim 0.9.3 PBR materials (convoar ignores them: the prims then keep an ordinary material)","py.oar2glb.help.oar":"the .oar (or .tgz) file of the region to convert","py.oar2glb.help.pbr_size":"maximum side, in pixels, of the PBR textures added to the GLB (default {0}; 0 = original size). Needs Pillow (pip install pillow)","py.oar2glb.help.tex_only":"instead of converting an OAR: applies --tex-size and/or --tex-quality to the ordinary textures of an existing GLB (no OAR needed, to try several values without redoing the conversion) and writes a new GLB, the original is never modified: NAME-tex512.glb, NAME-q60.glb or NAME-tex512-q60.glb beside the original, or the file given by --output. The images of PBR materials are not touched. Needs Pillow (pip install pillow)","py.oar2glb.help.lights_only":"instead of converting the OAR: only reads its lights again (a few seconds, without convoar) and rewrites NOM.lights.json next to the OAR (or into the --output file); the GLB is not touched","py.oar2glb.help.tex_quality":"compresses the GLB's ordinary textures as JPEG of quality Q, from 1 (heavily degraded, very light) to 95 (close to the original, heavier), without changing their dimensions; alone, it recompresses every opaque texture; with --tex-size, it also sets the quality of the reduced textures ({0} if --tex-quality is absent). A texture whose compressed version is not lighter keeps its original bytes; a transparent texture is never compressed this way. Needs Pillow (pip install pillow)","py.oar2glb.help.tex_size":"reduces the number of pixels of the GLB's ordinary textures: any texture whose longest side exceeds N pixels is scaled down to N pixels. N: 0 (default) = no reduction, otherwise 16 to 8192 (examples: 1024, 512, 256). The smaller N is, the lighter the GLB and the blurrier the region looks up close; textures that are already smaller do not change. Output is JPEG (quality: --tex-quality, {0} by default) or PNG if the texture is transparent. Does not touch the PBR textures (--pbr-size). Needs Pillow (pip install pillow)","py.oar2glb.hors_region_node_0_1_a":"[outside region] node {0} '{1}' at {2} removed","py.oar2glb.invisible_node_0_1_retire_2":"[invisible] node {0} '{1}' removed: {2}","py.oar2glb.lanceur_0_compile_1":"[launcher] {0} compiled ({1})","py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources":"[launcher] {0} updated (loadFromRemoteSources)","py.oar2glb.le_nud_n_a_pas_de":"the node has no mesh","py.oar2glb.les_patches_de_terrain_sont_deja":"the terrain patches are already in this GLB: unchanged","py.oar2glb.libre_aucune_boite_d_objet_ne":"free (no object box contains it)","py.oar2glb.list_paren":" (list: {0})","py.oar2glb.log_0":"[log] {0}","py.oar2glb.lu_dans":"read in ","py.oar2glb.materiau_glb_0_r_couleur_1":"      GLB material: {0!r} color {1} mode {2} image {3}","py.oar2glb.materiaux_transparents_glb":"transparent materials (GLB)","py.oar2glb.ne_pas_attendre_entree_a_la":"do not wait for Enter at the end","py.oar2glb.ne_pas_lancer_convoar_ajouter_le":"do not run convoar: add the full terrain to this GLB (writes X-terrain.glb, the original is never modified)","py.oar2glb.lum_aucune":"[lights] no prim gives light in this OAR: nothing written ({0} removed if it existed)","py.oar2glb.lum_invisible":" | invisible prim (removed from the GLB, unless --keep-invisible)","py.oar2glb.lum_ligne":"{0:5d} | {1} | {2} | position {3} | color {4} | intensity {5:.2f} | radius {6:.1f} m | falloff {7:.2f}","py.oar2glb.lum_proj":"      projector: angle {0:.2f} rad ({1:.0f}°), focus {2:.2f}, ambiance {3:.2f}, texture {4}, prim -Z axis {5} (beam direction to be checked)","py.oar2glb.lum_titre":"[lights] {0} prim(s) giving light, {1} of them projector(s); listing only, nothing is converted (position: OpenSim X, Y, Z, Z = height)","py.oar2glb.lum_ecrites":"[lights] {0} light(s), {1} of them projector(s), written to {2} (GLB frame)","py.oar2glb.sons_ecrits":"[sounds] {0} music zone(s) ({1} looped, {2} random, {3} of them with an estimated silence), {4} sound file(s), written to {5}","py.oar2glb.sons_rejets":"[sounds] {0} sound script(s) not converted (on touch, sensor, movement, poses...): {1}","py.oar2glb.son_boite_retiree":"[sounds] sound box removed from the GLB (replaced by music zones): node {0} ({1})","py.oar2glb.lum_eclat":"[lights] {0} fullbright object(s) without light (glow) written to {1}","py.oar2glb.lum_flammes":"[lights] {0} flame(s): their light flickers in the page","py.oar2glb.lum_nuit":"[lights] {0} lamp(s) driven by the sun in the OAR: the page only lights them at night","py.oar2glb.lum_clic":"[lights] {0} lamp(s) to switch on or off with a click","py.oar2glb.portes_avance":"[doors] {0} %: {1}","py.oar2glb.portes_limite":"[doors] {0} object(s) with a script that runs too long, stopped at the computing limit: {1}","py.oar2glb.portes_ecrites":"[doors] {0} door(s), written to {1}; {2} object(s) whose script gives no simple movement, {3} unreadable script(s)","py.oar2glb.portes_glb":"[doors] {0} door(s) out of {1} also written in the GLB","py.oar2glb.sieges":"[seats] {0} seat(s) written in the GLB, {1} of them from invisible parts; {2} left out (object entirely invisible)","py.oar2glb.partages":"[parts] {0} part(s) that convoar gave to two objects at once: each one has its own","py.oar2glb.portes_bruits":"[doors] {0} door(s) with a noise; {1} sound(s) of the OAR written in the same file ({2} KB); {3} door(s) whose sound is missing from the OAR: ordinary noise","py.oar2glb.portes_aucune":"[doors] {0} door script(s), no simple movement: nothing is written","py.oar2glb.erreur_doors_only_seul":"[ERROR] --doors-only cannot be combined with --tex-only, --terrain-only, --diag, --lights-only or --particles-only: one at a time","py.oar2glb.help.doors_only":"instead of converting the OAR: only reads its doors again (opening scripts played dry, without convoar) and rewrites NOM.doors.json next to the OAR (or into the --output file); the GLB is not touched","py.oar2glb.tp_ailleurs":"[teleporters] {0} object(s) to another region or another grid: left out","py.oar2glb.tp_vide":"[teleporters] {0} panel(s) leading into the void, or without a destination: left out","py.oar2glb.tp_restes":"[teleporters] {0} old seat(s) on panels that lead elsewhere: left out","py.oar2glb.tp_ecrits":"[teleporters] {0} destination(s), written in {1}: {2} seat teleporter(s), {3} click script(s); {4} without a name","py.oar2glb.erreur_teleports_only_seul":"[ERROR] --teleports-only is used alone","py.oar2glb.help.teleports_only":"instead of converting the OAR: only reads its teleport panels again (scripts run dry, without convoar) and rewrites NOM.teleports.json next to the OAR (or in the --output file); the GLB is not touched","py.oar2glb.veh_ecrits":"[vehicles] {0} vehicle(s), written in {1}: speeds read for {2}, driver's seat for {3}, engine sound for {4} ({5} KB of sounds)","py.oar2glb.veh_illisibles":"[vehicles] {0} script(s) not understood: these vehicles are driven at the speeds of the page","py.oar2glb.veh_avance":"[vehicles] reading the scripts: {0}","py.oar2glb.erreur_vehicles_only_seul":"[ERROR] --vehicles-only is used alone","py.oar2glb.help.vehicles_only":"instead of converting the OAR: only reads its vehicles again (scripts run dry, without convoar) and rewrites NOM.vehicles.json next to the OAR (or in the --output file); the GLB is not touched","py.oar2glb.img_ecrits":"[pictures] {0} object(s) that change picture, written in {1}: {2} by themselves, {3} on click; {4} picture(s), {5} MB","py.oar2glb.img_illisibles":"[pictures] {0} object(s) whose script is not understood, or does not change picture: they keep theirs ({1})","py.oar2glb.img_avance":"[pictures] reading the scripts: {0}","py.oar2glb.img_pillow":"[pictures] Pillow missing: the changing pictures are left out (pip install pillow)","py.oar2glb.erreur_slides_only_seul":"[ERROR] --slides-only is used alone","py.oar2glb.help.slides_only":"instead of converting the OAR: only reads its objects that change picture again (scripts run dry, without convoar) and rewrites NOM.slides.json and the NOM.slides folder next to the OAR (or to the --output file); the GLB is not touched","py.oar2glb.fx_avance":"[fires] reading the scripts: {0}","py.oar2glb.fx_ecrits":"[fires] {0} object(s) to turn on and off with a click, written to {1}: {2} particle source(s), {3} sound(s); {4} off at the start","py.oar2glb.erreur_effects_only_seul":"[ERROR] --effects-only is used alone","py.oar2glb.help.effects_only":"instead of converting the OAR: only reads its fires, smokes and fountains turned on and off by a click again (scripts run dry, without convoar) and rewrites NOM.effects.json and the NOM.effects folder next to the OAR (or to the --output file); the GLB is not touched","py.oar2glb.erreur_sounds_only_seul":"[ERROR] --sounds-only is used alone","py.oar2glb.help.sounds_only":"instead of converting the OAR: only reads its ambient sounds again (without convoar) and rewrites NOM.sounds.json and the NOM.sounds folder next to the OAR (or to the --output file); the GLB is not touched","py.oar2glb.help.no_doors":"do not write the OAR's doors (X.doors.json file next to the GLB)","py.oar2glb.rot_ecrites":"[rotations] {0} part(s) spin in the page (AngularVelocity); {1} left out (physical or moving), {2} without a node in the GLB","py.oar2glb.anim_cont":"[animations] {0} part(s) with a continuous texture animation (scroll, rotation, zoom: {1} face(s)) played by the page; {2} without a node in the GLB; {3} face(s) with their own texture transform (approximate offset)","py.oar2glb.fantomes":"[phantoms] {0} phantom part(s) can be walked through in the page; {1} without a node in the GLB","py.oar2glb.souples":"[flexible] {0} flexible part(s): parameters written on their node (can be walked through); {1} without a node in the GLB","py.oar2glb.textes":"[texts] {0} floating text(s) shown by the page, {1} of them on an invisible prim; {2} transparent one(s) left out","py.oar2glb.kfm_ecrits":"[movements] {0} object(s) with a programmed movement replayed by the page (llSetKeyframedMotion); {1} left still (stopped in the OAR, or not coming back to their start), {2} unreadable, {3} without a node in the GLB","py.oar2glb.ps_ecrites":"[particles] {0} source(s), {1} texture(s) as PNG, {2} texture(s) missing or unreadable (default texture): {3}","py.oar2glb.ps_illisibles":"[particles] {0} unreadable system(s) ignored (the viewer does not show them either)","py.oar2glb.ps_aucune":"[particles] no particle system in this OAR","py.oar2glb.erreur_particles_only_seul":"[ERROR] --particles-only cannot be combined with --tex-only, --terrain-only or --diag (only with --lights-only)","py.oar2glb.erreur_ps_lights_output":"[ERROR] --output only works with one of the two: --lights-only or --particles-only","py.oar2glb.help.particles_only":"instead of converting the OAR: only reads its particle systems again (without convoar) and rewrites NOM.particles.json and the NOM.particles folder (textures) next to the OAR (or under the --output name); the GLB is not touched; can be combined with --lights-only","py.oar2glb.help.no_particles":"do not write the OAR's particle systems (X.particles.json file and X.particles folder next to the GLB)","py.oar2glb.ne_rien_modifier_lister_les_objets":"modify nothing: list the objects of the OAR, their skin and the matching GLB node, then the prims that give light (lights and projectors)","py.oar2glb.node_0_nom_1_r_extras":"       node {0}: name={1!r} extras={2} keys={3}","py.oar2glb.non_pas_un_mesh":"no (not a mesh)","py.oar2glb.nud":"node","py.oar2glb.nud_0_1_2_echelle_du":"node {0} '{1}' [{2}]; node scale {3}","py.oar2glb.nud_introuvable":"node not found","py.oar2glb.nud_terrain_sans_min_max_d":"\"Terrain\" node without accessor min/max: coverage unknown, unchanged (--terrain yes to force)","py.oar2glb.oar2glb_0":"[oar2glb] {0}","py.oar2glb.oar2glb_0_2":"oar2glb {0}","py.oar2glb.oar_0_illisible_1":"[OAR] {0} unreadable ({1})","py.oar2glb.car_xml_retires":"[OAR] {0} object(s): characters not allowed in XML (such as &#x1;) removed before reading","py.oar2glb.oar_0_objets_de_1_a":"[OAR] {0} objects from {1} to {2}  (OpenSim X, Y, Z, Z = height)","py.oar2glb.oar_region_0_g_x_1":"[OAR] region {0:g} x {1:g} m","py.oar2glb.ok_0_1_1f_mo_2":"[OK] {0}  ({1:.1f} MB, {2} meshes, {3} textures, {4} object(s) outside the region removed)","py.oar2glb.pas_de_glb_correspondance_non_evaluee":"no GLB: match not evaluated (--glb)","py.oar2glb.pas_de_nud_terrain_de_convoar":"no convoar \"Terrain\" node: unchanged (--terrain yes to add the patches anyway)","py.oar2glb.pbr_materiau_absent_0":"[PBR] {0} material(s) cited by prims but missing from the OAR: faces left as convoar made them","py.oar2glb.pbr_pillow_absent":"[PBR] Pillow is missing: the PBR materials are applied without their textures (pip install pillow to get them).","py.oar2glb.pbr_resume_0_1_2_3":"[PBR] {0} prim(s) with a PBR material, {1} material(s), {2} texture(s), {3} bytes added","py.oar2glb.pbr_sans_noeud_0":"[PBR] {0} PBR prim(s) without a node in the GLB: ignored","py.oar2glb.pbr_textures_absentes_0":"[PBR] {0} material texture(s) missing from the OAR or unreadable: surfaces without that texture","py.oar2glb.reencoder_les_textures_j2k_avant_convoar":"re-encode J2K textures before convoar","py.oar2glb.reperes_0_mat_s_rouge_s":"[markers] {0} red 15 m pole(s) added, one per placed animal","py.oar2glb.rigge_0_1_ignore":"[rigged] '{0}': {1}, ignored","py.oar2glb.rigge_0_1_morceau_x_echelle":"[rigged] '{0}': {1} piece(s), prim scale {2}, {3:.2f} x {4:.2f} x {5:.2f} m (L x W x H), centered at ({6:.1f}, {7:.1f}), feet at {8:.2f} m ({9})","py.oar2glb.rigge_0_1_non_corrige":"[rigged] '{0}': {1}, not corrected","py.oar2glb.rigge_0_1_nud_glb_introuvable":"[rigged] '{0}' ({1}): GLB node not found, not corrected (see --diag)","py.oar2glb.sculpt_plantes_0":"[sculpts] {0} plant mesh(es): first row of each plant snapped onto the texture (the bottom of flowers is no longer cut off)","py.oar2glb.help.no_plant_snap":"do not snap the plants of tuft sculpts onto their texture (by default, a single-subject texture with transparent margins is snapped)","py.oar2glb.help.anim_play":"keep the sheet of frame-animated textures (flames) and describe the animation in the GLB: the page plays it like OpenSim (default: one single still frame, readable by any GLB viewer)","py.oar2glb.help.no_sounds":"do not convert the OAR's ambient sounds (sound boxes, looped sounds) into music zones (X.sounds.json file and X.sounds folder next to the GLB)","py.oar2glb.help.no_spin":"do not make the OAR's continuously spinning parts spin in the page (llTargetOmega: AngularVelocity, extras.spin key on the GLB's nodes)","py.oar2glb.help.no_anim_frame":"do not replace the frame sheets of animated textures (flames, smoke); by default, one single frame is cut from the OAR's original texture and put on the face","py.oar2glb.anim_pillow_absent":"[animations] Pillow is missing: frame sheets (flames) are not replaced","py.oar2glb.anim_resume_0_1_2":"[animations] {0} face(s) of {1} prim(s): frame sheet replaced by one single frame ({2} texture(s) cut from the OAR's original)","py.oar2glb.anim_secours_0":"[animations] {0} animated prim(s) found by a similar name and the position","py.oar2glb.anim_sans_noeud_liste_0":"[animations] without a node in the GLB: {0}","py.oar2glb.anim_voisins_0":"[animations] no node: {0} ({1}), size {2}; neighbouring nodes: {3}","py.oar2glb.anim_sans_noeud_0":"[animations] {0} animated prim(s) not found in the GLB: sheet left as it is","py.oar2glb.anim_mesh_partage_0":"[animations] {0} animated prim(s) share their mesh with a prim that has a different texture transform: left as they are","py.oar2glb.anim_face_ignoree_0":"[animations] {0} face(s) whose UVs cannot be read: left as they are","py.oar2glb.anim_texture_absente_0":"[animations] {0} sheet texture(s) missing from the OAR or unreadable: left as they are","py.oar2glb.sculpt_v_0_mesh_es":"[sculpts] {0} sculpted mesh(es): v coordinate flipped in the frame of their texture (convoar writes it upside down; trees, palms and grass now upright)","py.oar2glb.sculpt_v_ignore_0_1":"[sculpts] mesh {0} left as is: {1}","py.oar2glb.sculpt_refaits_0":"[sculpts] {0} sculpted mesh(es) rebuilt like the viewer (shape and texture read in their map)","py.oar2glb.sculpt_forme_0":"[sculpts] mesh {0}: the shape read in the map does not fit in convoar's box, convoar's shape kept","py.oar2glb.sculpt_v_partage_0":"[sculpts] mesh {0} shared with a non-sculpted prim: left as is","py.oar2glb.sculpt_v_mixte_0":"[sculpts] mesh {0} left as is: texture transformation unreadable, or different between the prims sharing it","py.oar2glb.rigge_0_reconstruit_depuis_l_oar":"[rigged] '{0}' rebuilt from the OAR: {1} face(s), {2} vertices, {3} triangles (convoar: {4} primitive(s), {5} vertices), prim scale ignored {6}, bind_shape scale {7}","py.oar2glb.rigge_0_taille_obtenue_1_2f":"[rigged] '{0}': obtained size {1:.2f} x {2:.2f} x {3:.2f} m implausible (outside {4:g} to {5:g} m), left as convoar produced it","py.oar2glb.sans_bind_shape_matrix":"without bind_shape_matrix","py.oar2glb.sans_extension":"(no extension)","py.oar2glb.sans_textureentry":"without TextureEntry","py.oar2glb.sommets_du_glb_axes_opensim_x":"      GLB vertices (OpenSim axes x, y, z): from {0} to {1}, i.e. {2} m, {3} vertices","py.oar2glb.sommets_du_glb_illisibles_0":"      unreadable GLB vertices ({0})","py.oar2glb.terrain_0":"[terrain] {0}","py.oar2glb.terrain_0_doublon_maillage":"[terrain] {0} convoar \"Terrain\" node(s) still had their mesh on top of the patches (striped ground): mesh removed","py.oar2glb.terrain_0_nud_s_terrain_de":"[terrain] {0} convoar \"Terrain\" node(s) removed from the scene","py.oar2glb.terrain_0_nud_s_terrain_retire":"[terrain] {0} \"Terrain\" node(s) removed from the scene (their data stay in the GLB, unused); {1:.1f} MB read, in chunks of at most {2} KB","py.oar2glb.terrain_attention_carte_de_0_x":"[terrain] warning: map of {0} x {1} samples for a region of {2:g} x {3:g} m","py.oar2glb.terrain_aucun_fichier_ecrit":"[terrain] no file written","py.oar2glb.terrain_carte_0_x_1_echantillons":"[terrain] map {0} x {1} samples (1 m); water level {2:g} m ({3}); {4} patch(es) of {5} m; {6} vertices; {7:.1f} MB added; {8:.1f} s","py.oar2glb.terrain_cet_oar_n_a_pas":"[terrain] this OAR has no height map (terrains/*.r32): terrain not generated, nothing is modified","py.oar2glb.terrain_complet_depuis_la_carte_de":"full terrain from the height map: auto = replaces the convoar terrain if it covers less than the map (default), oui = always, non = never","py.oar2glb.terrain_de_convoar_complet_couvre_0":"complete convoar terrain (covers {0:.1f} % of the map): unchanged","py.oar2glb.terrain_de_convoar_incomplet_couvre_0":"incomplete convoar terrain (covers {0:.1f} % of the map)","py.oar2glb.terrain_desactive_terrain_non":"[terrain] disabled (--terrain no)","py.oar2glb.tex_recompressees":"[textures] {0} of {1} recompressed as JPEG quality {2}: {3:.1f} MB -> {4:.1f} MB","py.oar2glb.tex_reduites":"[textures] {0} of {1} reduced to {2} pixels on a side at most: {3:.1f} MB -> {4:.1f} MB (JPEG quality {5})","py.oar2glb.tex_reduites_recompressees":"[textures] {0} of {1} changed (side of {2} pixels at most, JPEG quality {3}): {4:.1f} MB -> {5:.1f} MB","py.oar2glb.tex_seul_bilan":"[textures] {0} of {1} changed: {2:.1f} MB -> {3:.1f} MB; GLB: {4:.1f} MB -> {5:.1f} MB ({6:.0f} s)","py.oar2glb.tex_seul_progres":"[textures] {0} / {1} images examined","py.oar2glb.tex_seul_rien":"[textures] nothing to change with these values (no ordinary texture larger than the limit, none that gets lighter): no file written","py.oar2glb.tex_tableau":"[textures] {0} ordinary textures, {1:.1f} MB (largest side: {2} px), original sizes:","py.oar2glb.tex_tranche_derniere":"over {0} px","py.oar2glb.tex_tranche_inconnue":"size not read","py.oar2glb.tex_tranche_ligne":"    {0}: {1} textures, {2:.1f} MB","py.oar2glb.tex_tranche_milieu":"{0} to {1} px","py.oar2glb.tex_tranche_premiere":"up to {0} px","py.oar2glb.texture_0_alpha_1_2f":"texture {0} alpha {1:.2f}","py.oar2glb.textures_0_1_2_3_0f":"[textures] {0}/{1} ({2} %) - {3:.0f} s","py.oar2glb.textures_0_reencodees_1_illisibles_remplacee":"[textures] {0} re-encoded, {1} unreadable ones replaced by a neutral gray","py.oar2glb.textures_0_sculpt_maps_laissees_intactes":"[textures] {0} sculpt maps left untouched","py.oar2glb.textures_0_textures_a_reencoder_sur":"[textures] {0} textures to re-encode on {1} cores ({2:.0f} s)","py.oar2glb.textures_ecriture_de_0":"[textures] writing {0}...","py.oar2glb.textures_lecture_de_0":"[textures] reading {0}...","py.oar2glb.translation_bind_shape_0":" ; bind_shape translation {0}","py.oar2glb.type_llsd_inconnu_0_r":"unknown LLSD type {0!r}","py.oar2glb.unknown":"unknown","py.oar2glb.unreadable":"unreadable","py.oar2glb.uuid_du_mesh":"mesh UUID","py.oar2glb.uuid_du_prim":"prim UUID","py.oar2glb.var_region_0_objet_s_replace":"[var-region] {0} object(s) moved back to their real position, {1} recognized, {2} not recognized","py.oar2glb.help.copyright":"rights notice written in the GLB (glTF asset.copyright field, invisible to the visitor); it follows the file if it is copied and serves as proof of origin, without preventing anything. Example: --copyright \"© Creator name 2026, all rights reserved\". Taken over automatically by glb2tiles.py in every tile"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale","py.oar2glb.0_5d_1_2_3_rigge":"{0:5d} | {1} | {2} | {3} | con rig: {4} | escala de la prim {5} | escala bind_shape {6} | transparente: {7} | caja raíz del animesh: {8} | GLB: {9}","py.oar2glb.0_face_s_a_part":" (+{0} cara(s) aparte)","py.oar2glb.accesseur_0_non_gere":"accessor {0} no admitido","py.oar2glb.accesseur_0_non_gere_float_vec3":"accessor {0} no admitido (se espera un float VEC3 simple)","py.oar2glb.accesseur_position_0_bufferview_1_buffer":"      accessor POSITION {0}; bufferView {1}; búfer {2} {3} B; primeros 3 vértices {4}","py.oar2glb.ajouter_un_mat_rouge_de_15":"añadir un mástil rojo de 15 m a cada animal con rig colocado (para encontrarlo en el visor)","py.oar2glb.altitude_de_la_racine":"altitud de la raíz","py.oar2glb.args":"[args]","py.oar2glb.aucune":"ninguna","py.oar2glb.aucune_geometrie":"ninguna geometría","py.oar2glb.avec_diag_glb_ou_gltf_a":"con --diag: GLB o .gltf que comparar; por defecto: el .gltf de la carpeta <oar>-GLTF (conservada por --keep), si no el .glb vecino","py.oar2glb.avec_terrain_seul_fichier_glb_de":"con --terrain-only o --tex-only: archivo GLB de salida (por defecto: X-terrain.glb, o X-tex512.glb / X-q60.glb / X-tex512-q60.glb, junto al original); con --lights-only: archivo de luces (por defecto: NOM.lights.json junto al OAR)","py.oar2glb.bind_shape_matrix_0":"      bind_shape_matrix: {0}","py.oar2glb.bind_shape_matrix_non_inversible":"bind_shape_matrix no invertible","py.oar2glb.bloc_skin_present_mais_illisible":"bloque skin presente pero ilegible","py.oar2glb.boite_racine_d_animesh":"caja raíz del animesh","py.oar2glb.cle_llsd_attendue":"clave LLSD esperada","py.oar2glb.controle_0_pieds_a_1_2f":"[control] '{0}' pies a {1:.2f} m, centro {2:.2f} m: ","py.oar2glb.convoar":"[convoar]","py.oar2glb.convoar_0_image_s_annoncee_s":"[convoar] {0} imagen(es) anunciada(s) por el .gltf pero ausente(s) de la carpeta (ejemplos: {1}): nuevo intento {2}/{3}, las imágenes ya escritas se conservan","py.oar2glb.convoar_0_image_s_recuperee_s":"[convoar] {0} imagen(es) recuperada(s) del intento anterior","py.oar2glb.convoar_code_retour_0":"[convoar] código de retorno {0}","py.oar2glb.correctif_0_mesh_es_rigge_s":"[corrección] {0} malla(s) con rig reescalada(s), {1} prim(s) invisible(s) retirada(s)","py.oar2glb.mesh_vide":"[malla vacía] {0} malla(s) vacía(s) de convoar retirada(s) (si no, el GLB es ilegible): {1}","py.oar2glb.cote_d_un_patch_de_terrain":"lado de un parche de terreno en metros, de 2 a 255 (por defecto {0})","py.oar2glb.dans_la_boite_de_0_objet":"en la caja de {0} objeto(s): {1}","py.oar2glb.defaut_d_opensim_aucun_waterheight_dans":"valor por defecto de OpenSim, ningún WaterHeight en settings/","py.oar2glb.desc":"oar2glb.py {0}: convierte una copia de seguridad de región OpenSim (.oar) en un único GLB (convoar, reparación, terreno completo, empaquetado).","py.oar2glb.dessous_de_la_boite_racine":"debajo de la caja raíz","py.oar2glb.diag_0_objet_s_1_partie":"[diag] {0} objeto(s), {1} parte(s); terreno {2}; {3}","py.oar2glb.diag_nuds_glb_dont_tous_les":"[diag] nodos GLB cuyos materiales son todos transparentes: {0}","py.oar2glb.diag_pos":"      posición {0}; terreno {1}; {2}","py.oar2glb.diag_rigges_0_transparents_1_boites":"[diag] con rig: {0}; transparentes: {1}; cajas raíz de animesh: {2}; nodos GLB encontrados: {3}/{4}","py.oar2glb.diag_uuid_lisibles_dans_les_nuds":"[diag] UUID legibles en los nodos GLB: {0}; ejemplos de nodos:","py.oar2glb.domaine_de_position_du_mesh_0":"      dominio de posición de la malla ({0} submalla(s)): ","py.oar2glb.eau_attention_defaut":"[agua] ATENCIÓN: el OAR no tiene WaterHeight, 20 m por defecto; si el mar de una página parece demasiado alto o demasiado bajo, ajústalo con --sea-m de glb2html.py","py.oar2glb.eau_inscrite":"[agua] nivel del agua de la región: {0:g} m ({1}); escrito en el GLB, las páginas lo usan para colocar el mar","py.oar2glb.echelle_du_prim_appliquee_0":" ; escala de la prim aplicada: {0}","py.oar2glb.en_tete_du_mesh_illisible_0":"cabecera de la malla ilegible ({0})","py.oar2glb.entree_pour_fermer":"Intro para cerrar...","py.oar2glb.epilog":"Ejemplos:\n  python oar2glb.py \"P:\\ruta\\MiRegion.oar\"\n  python oar2glb.py \"P:\\ruta\\MiRegion.oar\" --keep --markers\n  python oar2glb.py \"P:\\ruta\\MiRegion.oar\" --diag        (no modifica nada, no lanza convoar)\n  python oar2glb.py --terrain-only MiRegion.glb \"P:\\ruta\\MiRegion.oar\"\n  python oar2glb.py --tex-only MiRegion.glb --tex-size 1024        (aligerar las texturas de un GLB ya hecho: escribe MiRegion-tex1024.glb)","py.oar2glb.erreur_0_introuvable":"[ERROR] {0} no encontrado","py.oar2glb.erreur_0_introuvable_annonce_par_le":"[ERROR] {0} no encontrado (anunciado por el .gltf).\n  {1} contiene {2} archivo(s), de ellos {3} .buf: ","py.oar2glb.erreur_0_le_premier_chunk_n":"[ERROR] {0}: el primer chunk no es JSON","py.oar2glb.erreur_0_le_tampon_0_n":"[ERROR] {0}: el búfer 0 no es el del chunk BIN","py.oar2glb.erreur_0_n_est_pas_un":"[ERROR] {0} no es un GLB","py.oar2glb.erreur_0_n_est_pas_un_2":"[ERROR] {0} no es un GLB versión 2","py.oar2glb.erreur_0_tronque":"[ERROR] {0} truncado","py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille":"[ERROR] {0} vectores de tamaño incorrecto: números escritos con coma decimal.\n  ","py.oar2glb.erreur_aucun_gltf_produit_dans_0":"[ERROR] ningún .gltf producido en {0}","py.oar2glb.erreur_compilation_du_lanceur_0_1":"[ERROR] compilación del lanzador:\n{0}{1}","py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar":"[ERROR] convoar no encontrado: {0}\n  convoar.exe es el conversor externo que necesita oar2glb.py. Fuente (suministrado en la carpeta dist/convoar del repositorio): {1}\n  Indica su ubicación con --convoar RUTA (o la variable CONVOAR, o ponlo en el PATH, o en una carpeta convoar junto a oar2glb.py).","py.oar2glb.erreur_csc_exe_net_framework_4":"[ERROR] csc.exe (.NET Framework 4) no encontrado","py.oar2glb.erreur_gltf_invalide_0_ligne_1":"[ERROR] .gltf no válido: {0}\n  línea {1}: {2}","py.oar2glb.erreur_oar_abime":"[ERROR] el OAR está dañado: {0}\n  {1}\n  El archivo está incompleto o corrupto (descarga interrumpida, disco): descárgalo o expórtalo de nuevo.","py.oar2glb.gltf_barres_reparees":"[registro] .gltf: barra invertida final no duplicada en los nombres (defecto de convoar): reparada.","py.oar2glb.erreur_la_sortie_ne_peut_pas":"[ERROR] la salida no puede ser el GLB de origen (nunca se sobrescribe)","py.oar2glb.erreur_mono_introuvable_0":"[ERROR] Mono no encontrado: en Linux, convoar.exe ({0}) se lanza con Mono.\n  Debian o Ubuntu: apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil\n  Probado en Debian 13 con el convoar.exe suministrado en dist/convoar; macOS: no probado.","py.oar2glb.erreur_oar_obligatoire":"[ERROR] el archivo OAR es obligatorio (salvo con --tex-only)","py.oar2glb.erreur_reencode_demande_pillow_absent_de":"[ERROR] --reencode requiere Pillow, ausente de este Python ({0}).\n  Instálalo en este Python concreto: & \"{1}\" -m pip install pillow","py.oar2glb.erreur_terrain_patch_doit_etre_compris":"[ERROR] --terrain-patch debe estar entre 2 y 255 (índices de 16 bits: (lado + 1)² vértices como máximo 65 536)","py.oar2glb.erreur_tex_only_et_terrain_only":"[ERROR] --tex-only y --terrain-only no se combinan: solo uno a la vez","py.oar2glb.erreur_lights_only_seul":"[ERROR] --lights-only no se combina con --tex-only, --terrain-only ni --diag: uno cada vez","py.oar2glb.erreur_tex_only_sans_option":"[ERROR] --tex-only requiere --tex-size y/o --tex-quality","py.oar2glb.erreur_tex_pillow":"[ERROR] --tex-size y --tex-quality requieren Pillow: pip install pillow","py.oar2glb.erreur_tex_quality":"[ERROR] --tex-quality debe estar entre 1 y 95","py.oar2glb.erreur_tex_size":"[ERROR] --tex-size debe valer 0 (sin reducción) o estar entre 16 y 8192","py.oar2glb.espace_libre_sur_0_1_1f":"\n  Espacio libre en {0}: {1:.1f} GB","py.oar2glb.etendue_0_objets_de_1_a":"[extensión] {0} objetos de {1} a {2}  (glTF: X, altura, -Y)","py.oar2glb.fin_de_table_llsd_attendue":"fin de la tabla LLSD esperado","py.oar2glb.fin_de_tableau_llsd_attendue":"fin del array LLSD esperado","py.oar2glb.force_terrain_oui":"forzado (--terrain yes)","py.oar2glb.garder_les_fichiers_intermediaires":"conservar los archivos intermedios","py.oar2glb.garder_les_prims_entierement_transparents_re":"conservar las prims totalmente transparentes (retiradas por defecto)","py.oar2glb.geometrie_du_llmesh_illisible":"geometría del .llmesh ilegible","py.oar2glb.glb_0_1":"[GLB] {0} -> {1}","py.oar2glb.glb_0_contient_1_fichier_s":"[GLB] {0} contiene {1} archivo(s): ","py.oar2glb.glb_0_texture_s_absente_s":"[GLB] {0} textura(s) ausente(s) de {1}, sustituida(s) por gris. Ejemplos: ","py.oar2glb.glb_fichiers_images_presents_exemples":"[GLB] archivos de imagen presentes, ejemplos: ","py.oar2glb.hauteur_max_m_d_un_objet":"altura máxima (m) de un objeto, más allá se retira; por defecto 10000","py.oar2glb.gardes_loin":"[lejos] conservados: {0} objeto(s) al lado de la región, {1} en altura (más de 600 m)","py.oar2glb.help.convoar":"ruta de convoar.exe (por defecto: variable CONVOAR, si no convoar del PATH, si no convoar\\convoar.exe suministrado en la carpeta dist del repositorio, o convoar.exe junto a oar2glb.py). Fuente: https://github.com/Misterblue/convoar/tree/master/dist","py.oar2glb.help.check_convoar":"decir qué convoar.exe se usaría (--convoar, variable CONVOAR, PATH o carpeta convoar junto al script) y si existe, sin convertir nada ni escribir registro; código de salida 0 si existe, 1 si no","py.oar2glb.convoar_trouve_0":"[convoar] {0}","py.oar2glb.help.no_pbr":"no aplicar los materiales PBR de OpenSim 0.9.3 (convoar los ignora: las prims conservan entonces un material ordinario)","py.oar2glb.help.oar":"archivo .oar (o .tgz) de la región que convertir","py.oar2glb.help.pbr_size":"lado máximo, en píxeles, de las texturas PBR añadidas al GLB (por defecto {0}; 0 = tamaño original). Requiere Pillow (pip install pillow)","py.oar2glb.help.tex_only":"en lugar de convertir un OAR: aplica --tex-size y/o --tex-quality a las texturas ordinarias de un GLB ya hecho (no hace falta ningún OAR, para probar varios valores sin rehacer la conversión) y escribe un GLB nuevo, el original nunca se modifica: NOMBRE-tex512.glb, NOMBRE-q60.glb o NOMBRE-tex512-q60.glb junto al original, o el archivo dado por --output. Las imágenes de los materiales PBR no se tocan. Requiere Pillow (pip install pillow)","py.oar2glb.help.lights_only":"en lugar de convertir el OAR: solo vuelve a leer sus luces (unos segundos, sin convoar) y reescribe NOM.lights.json junto al OAR (o en el archivo de --output); el GLB no se toca","py.oar2glb.help.tex_quality":"comprime las texturas ordinarias del GLB en JPEG de calidad Q, de 1 (muy degradado, muy ligero) a 95 (cercano al original, más pesado), sin cambiar sus dimensiones; solo, recomprime todas las texturas opacas; con --tex-size, fija también la calidad de las texturas reducidas ({0} si falta --tex-quality). Una textura cuya versión comprimida no es más ligera conserva sus bytes originales; una textura transparente nunca se comprime así. Requiere Pillow (pip install pillow)","py.oar2glb.help.tex_size":"reduce el número de píxeles de las texturas ordinarias del GLB: toda textura cuyo lado mayor supere N píxeles se lleva a N píxeles. N: 0 (por defecto) = sin reducción, si no de 16 a 8192 (ejemplos: 1024, 512, 256). Cuanto menor es N, más ligero es el GLB y más borrosa se ve la región de cerca; las texturas ya más pequeñas no cambian. Resultado en JPEG (calidad: --tex-quality, {0} por defecto) o en PNG si la textura es transparente. No toca las texturas PBR (--pbr-size). Requiere Pillow (pip install pillow)","py.oar2glb.hors_region_node_0_1_a":"[fuera de la región] node {0} '{1}' a {2} retirado","py.oar2glb.invisible_node_0_1_retire_2":"[invisible] node {0} '{1}' retirado: {2}","py.oar2glb.lanceur_0_compile_1":"[lanzador] {0} compilado ({1})","py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources":"[lanzador] {0} actualizado (loadFromRemoteSources)","py.oar2glb.le_nud_n_a_pas_de":"el nodo no tiene malla","py.oar2glb.les_patches_de_terrain_sont_deja":"los parches de terreno ya están en este GLB: sin cambios","py.oar2glb.libre_aucune_boite_d_objet_ne":"libre (ninguna caja de objeto lo contiene)","py.oar2glb.list_paren":" (lista: {0})","py.oar2glb.log_0":"[registro] {0}","py.oar2glb.lu_dans":"leído en ","py.oar2glb.materiau_glb_0_r_couleur_1":"      material GLB: {0!r} color {1} modo {2} imagen {3}","py.oar2glb.materiaux_transparents_glb":"materiales transparentes (GLB)","py.oar2glb.ne_pas_attendre_entree_a_la":"no esperar Intro al final","py.oar2glb.ne_pas_lancer_convoar_ajouter_le":"no lanzar convoar: añadir el terreno completo a este GLB (escribe X-terrain.glb, el original nunca se modifica)","py.oar2glb.lum_aucune":"[luces] ninguna prim ilumina en este OAR: no se escribe nada ({0} eliminado si existía)","py.oar2glb.lum_invisible":" | prim invisible (quitada del GLB, salvo --keep-invisible)","py.oar2glb.lum_ligne":"{0:5d} | {1} | {2} | posición {3} | color {4} | intensidad {5:.2f} | radio {6:.1f} m | atenuación {7:.2f}","py.oar2glb.lum_proj":"      proyector: ángulo {0:.2f} rad ({1:.0f}°), foco {2:.2f}, ambiente {3:.2f}, textura {4}, eje -Z de la prim {5} (sentido del haz por verificar)","py.oar2glb.lum_titre":"[luces] {0} prim(s) que iluminan, de ellas {1} proyector(es); solo listado, no se convierte nada (posición: X, Y, Z de OpenSim, Z = altura)","py.oar2glb.lum_ecrites":"[luces] {0} luz/luces, de ellas {1} proyector(es), escritas en {2} (sistema del GLB)","py.oar2glb.lum_eclat":"[luces] {0} objeto(s) fullbright sin luz (brillo) escrito(s) en {1}","py.oar2glb.lum_flammes":"[luces] {0} llama(s): su luz parpadea en la página","py.oar2glb.lum_nuit":"[luces] {0} lámpara(s) controlada(s) por el sol en el OAR: la página solo las enciende de noche","py.oar2glb.lum_clic":"[luces] {0} lámpara(s) que se encienden o apagan con un clic","py.oar2glb.portes_avance":"[puertas] {0} %: {1}","py.oar2glb.portes_limite":"[puertas] {0} objeto(s) con un script demasiado largo, detenido(s) en el límite de cálculo: {1}","py.oar2glb.portes_ecrites":"[puertas] {0} puerta(s), escrita(s) en {1}; {2} objeto(s) cuyo script no da un movimiento simple, {3} script(s) ilegible(s)","py.oar2glb.portes_glb":"[puertas] {0} puerta(s) de {1} escrita(s) también en el GLB","py.oar2glb.sieges":"[asientos] {0} asiento(s) escrito(s) en el GLB, {1} de ellos de partes invisibles; {2} omitido(s) (objeto totalmente invisible)","py.oar2glb.partages":"[piezas] {0} pieza(s) que convoar daba a dos objetos a la vez: cada uno tiene la suya","py.oar2glb.portes_bruits":"[puertas] {0} puerta(s) con ruido; {1} sonido(s) del OAR escrito(s) en el mismo archivo ({2} KB); {3} puerta(s) cuyo sonido falta en el OAR: ruido corriente","py.oar2glb.portes_aucune":"[puertas] {0} script(s) de puerta, ningún movimiento simple: no se escribe nada","py.oar2glb.erreur_doors_only_seul":"[ERROR] --doors-only no se combina con --tex-only, --terrain-only, --diag, --lights-only ni --particles-only: uno cada vez","py.oar2glb.help.doors_only":"en lugar de convertir el OAR: solo vuelve a leer sus puertas (scripts de apertura ejecutados en seco, sin convoar) y reescribe NOM.doors.json junto al OAR (o en el archivo de --output); el GLB no se toca","py.oar2glb.tp_ailleurs":"[teletransportadores] {0} objeto(s) hacia otra región u otro grid: omitido(s)","py.oar2glb.tp_vide":"[teletransportadores] {0} panel(es) hacia el vacío, o sin destino: omitido(s)","py.oar2glb.tp_restes":"[teletransportadores] {0} asiento(s) antiguo(s) en paneles que llevan a otro lugar: omitido(s)","py.oar2glb.tp_ecrits":"[teletransportadores] {0} destino(s), escrito(s) en {1}: {2} asiento(s) teletransportador(es), {3} script(s) de clic; {4} sin nombre","py.oar2glb.erreur_teleports_only_seul":"[ERROR] --teleports-only se usa solo","py.oar2glb.help.teleports_only":"en lugar de convertir el OAR: solo vuelve a leer sus paneles de teletransporte (scripts ejecutados en vacío, sin convoar) y reescribe NOMBRE.teleports.json junto al OAR (o en el archivo de --output); el GLB no se toca","py.oar2glb.veh_ecrits":"[vehículos] {0} vehículo(s), escrito(s) en {1}: velocidades leídas para {2}, asiento del conductor para {3}, sonido de motor para {4} ({5} KB de sonidos)","py.oar2glb.veh_illisibles":"[vehículos] {0} script(s) no entendido(s): estos vehículos se conducen a las velocidades de la página","py.oar2glb.veh_avance":"[vehículos] lectura de los scripts: {0}","py.oar2glb.erreur_vehicles_only_seul":"[ERROR] --vehicles-only se usa solo","py.oar2glb.help.vehicles_only":"en lugar de convertir el OAR: solo vuelve a leer sus vehículos (scripts ejecutados en vacío, sin convoar) y reescribe NOMBRE.vehicles.json junto al OAR (o en el archivo de --output); el GLB no se toca","py.oar2glb.img_ecrits":"[imágenes] {0} objeto(s) que cambian de imagen, escrito(s) en {1}: {2} solo(s), {3} con un clic; {4} imagen(es), {5} MB","py.oar2glb.img_illisibles":"[imágenes] {0} objeto(s) con script no entendido, o que no cambia de imagen: conservan la suya ({1})","py.oar2glb.img_avance":"[imágenes] lectura de los scripts: {0}","py.oar2glb.img_pillow":"[imágenes] falta Pillow: las imágenes que cambian no se recogen (pip install pillow)","py.oar2glb.erreur_slides_only_seul":"[ERROR] --slides-only se usa solo","py.oar2glb.help.slides_only":"en lugar de convertir el OAR: solo vuelve a leer sus objetos que cambian de imagen (scripts ejecutados en vacío, sin convoar) y reescribe NOMBRE.slides.json y la carpeta NOMBRE.slides junto al OAR (o al archivo de --output); el GLB no se toca","py.oar2glb.fx_avance":"[fuegos] lectura de los scripts: {0}","py.oar2glb.fx_ecrits":"[fuegos] {0} objeto(s) que se encienden y apagan con un clic, escrito(s) en {1}: {2} fuente(s) de partículas, {3} sonido(s); {4} apagada(s) al principio","py.oar2glb.erreur_effects_only_seul":"[ERROR] --effects-only se usa solo","py.oar2glb.help.effects_only":"en lugar de convertir el OAR: vuelve a leer solo sus fuegos, humos y fuentes que un clic enciende y apaga (scripts ejecutados en seco, sin convoar) y reescribe NOMBRE.effects.json y la carpeta NOMBRE.effects junto al OAR (o junto al archivo de --output); el GLB no se toca","py.oar2glb.erreur_sounds_only_seul":"[ERROR] --sounds-only se usa solo","py.oar2glb.help.sounds_only":"en lugar de convertir el OAR: solo relee sus sonidos de ambiente (sin convoar) y reescribe NOM.sounds.json y la carpeta NOM.sounds junto al OAR (o al archivo de --output); el GLB no se toca","py.oar2glb.help.no_doors":"no escribir las puertas del OAR (archivo X.doors.json junto al GLB)","py.oar2glb.rot_ecrites":"[rotaciones] {0} parte(s) giran en la página (AngularVelocity); {1} descartada(s) (física o en movimiento), {2} sin nodo en el GLB","py.oar2glb.anim_cont":"[animaciones] {0} parte(s) con animación de textura continua (desplazamiento, rotación, zoom: {1} cara(s)) reproducidas por la página; {2} sin nodo en el GLB; {3} cara(s) con su propia transformación de textura (desplazamiento aproximado)","py.oar2glb.fantomes":"[fantasmas] {0} parte(s) fantasma que se pueden atravesar en la página; {1} sin nodo en el GLB","py.oar2glb.souples":"[flexibles] {0} parte(s) flexible(s): parámetros escritos en su nodo (se pueden atravesar); {1} sin nodo en el GLB","py.oar2glb.textes":"[textos] {0} texto(s) flotante(s) mostrados por la página, {1} de ellos en un prim invisible; {2} transparente(s) omitido(s)","py.oar2glb.kfm_ecrits":"[movimientos] {0} objeto(s) con movimiento programado reproducidos por la página (llSetKeyframedMotion); {1} dejado(s) inmóvil(es) (parados en el OAR, o que no vuelven a su punto de partida), {2} ilegible(s), {3} sin nodo en el GLB","py.oar2glb.ps_ecrites":"[partículas] {0} fuente(s), {1} textura(s) en PNG, {2} textura(s) ausente(s) o ilegible(s) (textura por defecto): {3}","py.oar2glb.ps_illisibles":"[partículas] {0} sistema(s) ilegible(s) ignorado(s) (el visor tampoco los muestra)","py.oar2glb.ps_aucune":"[partículas] ningún sistema de partículas en este OAR","py.oar2glb.erreur_particles_only_seul":"[ERROR] --particles-only no se combina con --tex-only, --terrain-only ni --diag (solo con --lights-only)","py.oar2glb.erreur_ps_lights_output":"[ERROR] --output solo vale con una de las dos: --lights-only o --particles-only","py.oar2glb.help.particles_only":"en lugar de convertir el OAR: solo vuelve a leer sus sistemas de partículas (sin convoar) y reescribe NOM.particles.json y la carpeta NOM.particles (texturas) junto al OAR (o con el nombre de --output); el GLB no se toca; se combina con --lights-only","py.oar2glb.help.no_particles":"no escribir los sistemas de partículas del OAR (archivo X.particles.json y carpeta X.particles junto al GLB)","py.oar2glb.ne_rien_modifier_lister_les_objets":"no modificar nada: listar los objetos del OAR, su skin y el nodo GLB correspondiente, luego las prims que iluminan (luces y proyectores)","py.oar2glb.node_0_nom_1_r_extras":"       node {0}: nombre={1!r} extras={2} claves={3}","py.oar2glb.non_pas_un_mesh":"no (no es una malla)","py.oar2glb.nud":"nodo","py.oar2glb.nud_0_1_2_echelle_du":"nodo {0} '{1}' [{2}]; escala del nodo {3}","py.oar2glb.nud_introuvable":"nodo no encontrado","py.oar2glb.nud_terrain_sans_min_max_d":"nodo «Terrain» sin min/max del accessor: cobertura desconocida, sin cambios (--terrain yes para forzar)","py.oar2glb.oar2glb_0":"[oar2glb] {0}","py.oar2glb.oar2glb_0_2":"oar2glb {0}","py.oar2glb.oar_0_illisible_1":"[OAR] {0} ilegible ({1})","py.oar2glb.car_xml_retires":"[OAR] {0} objeto(s): caracteres no permitidos en XML (como &#x1;) eliminados antes de la lectura","py.oar2glb.oar_0_objets_de_1_a":"[OAR] {0} objetos de {1} a {2}  (X, Y, Z OpenSim, Z = altura)","py.oar2glb.oar_region_0_g_x_1":"[OAR] región {0:g} x {1:g} m","py.oar2glb.ok_0_1_1f_mo_2":"[OK] {0}  ({1:.1f} MB, {2} mallas, {3} texturas, {4} objeto(s) fuera de la región retirado(s))","py.oar2glb.pas_de_glb_correspondance_non_evaluee":"ningún GLB: correspondencia no evaluada (--glb)","py.oar2glb.pas_de_nud_terrain_de_convoar":"ningún nodo «Terrain» de convoar: sin cambios (--terrain yes para añadir los parches de todos modos)","py.oar2glb.pbr_materiau_absent_0":"[PBR] {0} material(es) citado(s) por prims pero ausente(s) del OAR: caras dejadas como las hizo convoar","py.oar2glb.pbr_pillow_absent":"[PBR] Pillow está ausente: los materiales PBR se aplican sin sus texturas (pip install pillow para tenerlas).","py.oar2glb.pbr_resume_0_1_2_3":"[PBR] {0} prim(s) con material PBR, {1} material(es), {2} textura(s), {3} bytes añadidos","py.oar2glb.pbr_sans_noeud_0":"[PBR] {0} prim(s) PBR sin nodo en el GLB: ignorada(s)","py.oar2glb.pbr_textures_absentes_0":"[PBR] {0} textura(s) de los materiales ausente(s) del OAR o ilegible(s): superficies sin esta textura","py.oar2glb.reencoder_les_textures_j2k_avant_convoar":"recodificar las texturas J2K antes de convoar","py.oar2glb.reperes_0_mat_s_rouge_s":"[marcadores] {0} mástil(es) rojo(s) de 15 m añadido(s), uno por animal colocado","py.oar2glb.rigge_0_1_ignore":"[con rig] '{0}': {1}, ignorado","py.oar2glb.rigge_0_1_morceau_x_echelle":"[con rig] '{0}': {1} pieza(s), escala de la prim {2}, {3:.2f} x {4:.2f} x {5:.2f} m (largo x ancho x alto), centrado en ({6:.1f}, {7:.1f}), pies a {8:.2f} m ({9})","py.oar2glb.rigge_0_1_non_corrige":"[con rig] '{0}': {1}, no corregido","py.oar2glb.rigge_0_1_nud_glb_introuvable":"[con rig] '{0}' ({1}): nodo GLB no encontrado, no corregido (véase --diag)","py.oar2glb.rigge_0_reconstruit_depuis_l_oar":"[con rig] '{0}' reconstruido desde el OAR: {1} cara(s), {2} vértices, {3} triángulos (convoar: {4} primitiva(s), {5} vértices), escala de la prim ignorada {6}, escala de bind_shape {7}","py.oar2glb.rigge_0_taille_obtenue_1_2f":"[con rig] '{0}': tamaño obtenido {1:.2f} x {2:.2f} x {3:.2f} m inverosímil (fuera de {4:g} a {5:g} m), dejado como lo produjo convoar","py.oar2glb.sans_bind_shape_matrix":"sin bind_shape_matrix","py.oar2glb.sans_extension":"(sin extensión)","py.oar2glb.sans_textureentry":"sin TextureEntry","py.oar2glb.sommets_du_glb_axes_opensim_x":"      vértices del GLB (ejes OpenSim x, y, z): de {0} a {1}, es decir {2} m, {3} vértices","py.oar2glb.sommets_du_glb_illisibles_0":"      vértices del GLB ilegibles ({0})","py.oar2glb.terrain_0":"[terreno] {0}","py.oar2glb.terrain_0_doublon_maillage":"[terreno] {0} nodo(s) «Terrain» de convoar aún tenía(n) su malla sobre los parches (suelo rayado): malla retirada","py.oar2glb.terrain_0_nud_s_terrain_de":"[terreno] {0} nodo(s) «Terrain» de convoar retirado(s) de la escena","py.oar2glb.terrain_0_nud_s_terrain_retire":"[terreno] {0} nodo(s) «Terrain» retirado(s) de la escena (sus datos permanecen en el GLB, sin usar); {1:.1f} MB leídos, por bloques de {2} KB como máximo","py.oar2glb.terrain_attention_carte_de_0_x":"[terreno] atención: mapa de {0} x {1} muestras para una región de {2:g} x {3:g} m","py.oar2glb.terrain_aucun_fichier_ecrit":"[terreno] ningún archivo escrito","py.oar2glb.terrain_carte_0_x_1_echantillons":"[terreno] mapa {0} x {1} muestras (1 m); nivel del agua {2:g} m ({3}); {4} parche(s) de {5} m; {6} vértices; {7:.1f} MB añadidos; {8:.1f} s","py.oar2glb.terrain_cet_oar_n_a_pas":"[terreno] este OAR no tiene mapa de alturas (terrains/*.r32): terreno no generado, no se modifica nada","py.oar2glb.terrain_complet_depuis_la_carte_de":"terreno completo a partir del mapa de alturas: auto = sustituye el terreno de convoar si cubre menos que el mapa (por defecto), yes = siempre, no = nunca","py.oar2glb.terrain_de_convoar_complet_couvre_0":"terreno de convoar completo (cubre el {0:.1f} % del mapa): sin cambios","py.oar2glb.terrain_de_convoar_incomplet_couvre_0":"terreno de convoar incompleto (cubre el {0:.1f} % del mapa)","py.oar2glb.terrain_desactive_terrain_non":"[terreno] desactivado (--terrain no)","py.oar2glb.tex_recompressees":"[texturas] {0} de {1} recomprimida(s) en JPEG calidad {2}: {3:.1f} MB -> {4:.1f} MB","py.oar2glb.tex_reduites":"[texturas] {0} de {1} reducida(s) a un lado de {2} píxeles como máximo: {3:.1f} MB -> {4:.1f} MB (JPEG calidad {5})","py.oar2glb.tex_reduites_recompressees":"[texturas] {0} de {1} modificada(s) (lado de {2} píxeles como máximo, JPEG calidad {3}): {4:.1f} MB -> {5:.1f} MB","py.oar2glb.tex_seul_bilan":"[texturas] {0} de {1} modificada(s): {2:.1f} MB -> {3:.1f} MB; GLB: {4:.1f} MB -> {5:.1f} MB ({6:.0f} s)","py.oar2glb.tex_seul_progres":"[texturas] {0} / {1} imágenes examinadas","py.oar2glb.tex_seul_rien":"[texturas] nada que modificar con estos valores (ninguna textura ordinaria mayor que el límite, ninguna que se aligere): ningún archivo escrito","py.oar2glb.tex_tableau":"[texturas] {0} texturas ordinarias, {1:.1f} MB (lado mayor: {2} px), tamaños de origen:","py.oar2glb.tex_tranche_derniere":"más de {0} px","py.oar2glb.tex_tranche_inconnue":"tamaño no leído","py.oar2glb.tex_tranche_ligne":"    {0}: {1} texturas, {2:.1f} MB","py.oar2glb.tex_tranche_milieu":"de {0} a {1} px","py.oar2glb.tex_tranche_premiere":"hasta {0} px","py.oar2glb.texture_0_alpha_1_2f":"textura {0} alfa {1:.2f}","py.oar2glb.textures_0_1_2_3_0f":"[texturas] {0}/{1} ({2} %) - {3:.0f} s","py.oar2glb.textures_0_reencodees_1_illisibles_remplacee":"[texturas] {0} recodificadas, {1} ilegibles sustituidas por un gris neutro","py.oar2glb.textures_0_sculpt_maps_laissees_intactes":"[texturas] {0} sculpt maps dejados intactos","py.oar2glb.textures_0_textures_a_reencoder_sur":"[texturas] {0} texturas por recodificar en {1} núcleos ({2:.0f} s)","py.oar2glb.textures_ecriture_de_0":"[texturas] escribiendo {0}...","py.oar2glb.textures_lecture_de_0":"[texturas] leyendo {0}...","py.oar2glb.translation_bind_shape_0":" ; traslación bind_shape {0}","py.oar2glb.type_llsd_inconnu_0_r":"tipo LLSD desconocido {0!r}","py.oar2glb.unknown":"desconocido","py.oar2glb.unreadable":"ilegible","py.oar2glb.uuid_du_mesh":"UUID de la malla","py.oar2glb.uuid_du_prim":"UUID de la prim","py.oar2glb.var_region_0_objet_s_replace":"[var-región] {0} objeto(s) recolocado(s) en su posición real, {1} reconocido(s), {2} no reconocido(s)","py.oar2glb.help.copyright":"aviso de derechos escrito en el GLB (campo asset.copyright de glTF, invisible para el visitante); acompaña al archivo si se copia y sirve como prueba de origen, sin impedir nada. Ejemplo: --copyright \"© Nombre del creador 2026, todos los derechos reservados\". glb2tiles.py lo retoma automáticamente en cada tesela","py.oar2glb.sculpt_v_0_mesh_es":"[sculpts] {0} malla(s) sculpt: coordenada v invertida en el sistema de su textura (convoar la escribe al revés; árboles, palmas y hierbas ahora derechos)","py.oar2glb.sculpt_v_ignore_0_1":"[sculpts] malla {0} dejada tal cual: {1}","py.oar2glb.sculpt_refaits_0":"[sculpts] {0} malla(s) esculpida(s) rehecha(s) como el visor (forma y textura leídas en su mapa)","py.oar2glb.sculpt_forme_0":"[sculpts] malla {0}: la forma leída en el mapa no cabe en la caja de convoar, se conserva la forma de convoar","py.oar2glb.sculpt_v_partage_0":"[sculpts] malla {0} compartida con un prim no sculpt: dejada tal cual","py.oar2glb.sculpt_v_mixte_0":"[sculpts] malla {0} dejada tal cual: transformación de textura ilegible, o distinta entre los prims que la comparten"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.oar2glb.0_5d_1_2_3_rigge":"{0:5d} | {1} | {2} | {3} | riggé : {4} | échelle du prim {5} | échelle bind_shape {6} | transparent : {7} | boîte racine d'animesh : {8} | GLB : {9}","py.oar2glb.0_face_s_a_part":" (+{0} face(s) à part)","py.oar2glb.accesseur_0_non_gere":"accesseur {0} non géré","py.oar2glb.accesseur_0_non_gere_float_vec3":"accesseur {0} non géré (float VEC3 simple attendu)","py.oar2glb.accesseur_position_0_bufferview_1_buffer":"      accesseur POSITION {0} ; bufferView {1} ; buffer {2} {3} o ; 3 premiers sommets {4}","py.oar2glb.ajouter_un_mat_rouge_de_15":"ajouter un mât rouge de 15 m à chaque animal riggé posé (pour le retrouver dans le viewer)","py.oar2glb.altitude_de_la_racine":"altitude de la racine","py.oar2glb.args":"[args]","py.oar2glb.aucune":"aucune","py.oar2glb.aucune_geometrie":"aucune géométrie","py.oar2glb.avec_diag_glb_ou_gltf_a":"avec --diag : GLB ou .gltf à comparer ; défaut : le .gltf du dossier <oar>-GLTF (conservé par --keep), sinon le .glb voisin","py.oar2glb.avec_terrain_seul_fichier_glb_de":"avec --terrain-only ou --tex-only : fichier GLB de sortie (défaut : X-terrain.glb, ou X-tex512.glb / X-q60.glb / X-tex512-q60.glb, à côté de l'original) ; avec --lights-only : fichier des lumières (défaut : NOM.lights.json à côté de l'OAR)","py.oar2glb.bind_shape_matrix_0":"      bind_shape_matrix : {0}","py.oar2glb.bind_shape_matrix_non_inversible":"bind_shape_matrix non inversible","py.oar2glb.bloc_skin_present_mais_illisible":"bloc skin présent mais illisible","py.oar2glb.boite_racine_d_animesh":"boîte racine d'animesh","py.oar2glb.cle_llsd_attendue":"clé LLSD attendue","py.oar2glb.controle_0_pieds_a_1_2f":"[contrôle] '{0}' pieds à {1:.2f} m, centre {2:.2f} m : ","py.oar2glb.convoar":"[convoar]","py.oar2glb.convoar_0_image_s_annoncee_s":"[convoar] {0} image(s) annoncée(s) par le .gltf mais absente(s) du dossier (exemples : {1}) : nouvel essai {2}/{3}, les images déjà écrites sont conservées","py.oar2glb.convoar_0_image_s_recuperee_s":"[convoar] {0} image(s) récupérée(s) de l'essai précédent","py.oar2glb.convoar_code_retour_0":"[convoar] code retour {0}","py.oar2glb.correctif_0_mesh_es_rigge_s":"[correctif] {0} mesh(es) riggé(s) remis à l'échelle, {1} prim(s) invisible(s) retiré(s)","py.oar2glb.mesh_vide":"[mesh vide] {0} mesh(es) vide(s) de convoar retiré(s) (sinon le GLB est illisible) : {1}","py.oar2glb.cote_d_un_patch_de_terrain":"côté d'un patch de terrain en mètres, 2 à 255 (défaut {0})","py.oar2glb.dans_la_boite_de_0_objet":"dans la boîte de {0} objet(s) : {1}","py.oar2glb.defaut_d_opensim_aucun_waterheight_dans":"défaut d'OpenSim, aucun WaterHeight dans settings/","py.oar2glb.desc":"oar2glb.py {0} : convertit une sauvegarde de région OpenSim (.oar) en un seul GLB (convoar, réparation, terrain complet, empaquetage).","py.oar2glb.dessous_de_la_boite_racine":"dessous de la boîte racine","py.oar2glb.diag_0_objet_s_1_partie":"[diag] {0} objet(s), {1} partie(s) ; terrain {2} ; {3}","py.oar2glb.diag_nuds_glb_dont_tous_les":"[diag] nœuds GLB dont tous les matériaux sont transparents : {0}","py.oar2glb.diag_pos":"      position {0} ; terrain {1} ; {2}","py.oar2glb.diag_rigges_0_transparents_1_boites":"[diag] riggés : {0} ; transparents : {1} ; boîtes racines d'animesh : {2} ; nœuds GLB trouvés : {3}/{4}","py.oar2glb.diag_uuid_lisibles_dans_les_nuds":"[diag] UUID lisibles dans les nœuds GLB : {0} ; exemples de nœuds :","py.oar2glb.domaine_de_position_du_mesh_0":"      domaine de position du mesh ({0} sous-maillage(s)) : ","py.oar2glb.eau_attention_defaut":"[eau] ATTENTION : l'OAR n'a pas de WaterHeight, 20 m par défaut ; si la mer d'une page paraît trop haute ou trop basse, règle-la avec --sea-m de glb2html.py","py.oar2glb.eau_inscrite":"[eau] niveau d'eau de la région : {0:g} m ({1}) ; inscrit dans le GLB, les pages s'en servent pour placer la mer","py.oar2glb.echelle_du_prim_appliquee_0":" ; échelle du prim appliquée : {0}","py.oar2glb.en_tete_du_mesh_illisible_0":"en-tête du mesh illisible ({0})","py.oar2glb.entree_pour_fermer":"Entrée pour fermer...","py.oar2glb.epilog":"Exemples :\n  python oar2glb.py \"P:\\chemin\\MaRegion.oar\"\n  python oar2glb.py \"P:\\chemin\\MaRegion.oar\" --keep --markers\n  python oar2glb.py \"P:\\chemin\\MaRegion.oar\" --diag        (ne modifie rien, ne lance pas convoar)\n  python oar2glb.py --terrain-only MaRegion.glb \"P:\\chemin\\MaRegion.oar\"\n  python oar2glb.py --tex-only MaRegion.glb --tex-size 1024        (alléger les textures d'un GLB déjà fait : écrit MaRegion-tex1024.glb)","py.oar2glb.erreur_0_introuvable":"[ERREUR] {0} introuvable","py.oar2glb.erreur_0_introuvable_annonce_par_le":"[ERREUR] {0} introuvable (annoncé par le .gltf).\n  {1} contient {2} fichier(s), dont {3} .buf : ","py.oar2glb.erreur_0_le_premier_chunk_n":"[ERREUR] {0} : le premier chunk n'est pas JSON","py.oar2glb.erreur_0_le_tampon_0_n":"[ERREUR] {0} : le tampon 0 n'est pas celui du chunk BIN","py.oar2glb.erreur_0_n_est_pas_un":"[ERREUR] {0} n'est pas un GLB","py.oar2glb.erreur_0_n_est_pas_un_2":"[ERREUR] {0} n'est pas un GLB version 2","py.oar2glb.erreur_0_tronque":"[ERREUR] {0} tronqué","py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille":"[ERREUR] {0} vecteurs de mauvaise taille : nombres écrits avec virgule décimale.\n  ","py.oar2glb.erreur_aucun_gltf_produit_dans_0":"[ERREUR] aucun .gltf produit dans {0}","py.oar2glb.erreur_compilation_du_lanceur_0_1":"[ERREUR] compilation du lanceur :\n{0}{1}","py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar":"[ERREUR] convoar introuvable : {0}\n  convoar.exe est le convertisseur externe dont oar2glb.py a besoin. Source (fourni dans le dossier dist/convoar du dépôt) : {1}\n  Indiquer son emplacement avec --convoar CHEMIN (ou la variable CONVOAR, ou le mettre dans le PATH, ou dans un dossier convoar à côté de oar2glb.py).","py.oar2glb.erreur_csc_exe_net_framework_4":"[ERREUR] csc.exe (.NET Framework 4) introuvable","py.oar2glb.erreur_gltf_invalide_0_ligne_1":"[ERREUR] .gltf invalide : {0}\n  ligne {1} : {2}","py.oar2glb.erreur_oar_abime":"[ERREUR] l'OAR est abîmé : {0}\n  {1}\n  Le fichier est incomplet ou corrompu (téléchargement interrompu, disque) : le télécharger ou l'exporter de nouveau.","py.oar2glb.gltf_barres_reparees":"[log] .gltf : barre oblique inverse finale non doublée dans des noms (défaut de convoar) : réparée.","py.oar2glb.erreur_la_sortie_ne_peut_pas":"[ERREUR] la sortie ne peut pas être le GLB d'origine (jamais écrasé)","py.oar2glb.erreur_mono_introuvable_0":"[ERREUR] Mono introuvable : sous Linux, convoar.exe ({0}) se lance avec Mono.\n  Debian ou Ubuntu : apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil\n  Essayé sur Debian 13 avec le convoar.exe fourni dans dist/convoar ; macOS : non essayé.","py.oar2glb.erreur_oar_obligatoire":"[ERREUR] le fichier OAR est obligatoire (sauf avec --tex-only)","py.oar2glb.erreur_reencode_demande_pillow_absent_de":"[ERREUR] --reencode demande Pillow, absent de ce Python ({0}).\n  Installe-le dans ce Python précis : & \"{1}\" -m pip install pillow","py.oar2glb.erreur_terrain_patch_doit_etre_compris":"[ERREUR] --terrain-patch doit être compris entre 2 et 255 (indices 16 bits : (côté + 1)² sommets au plus 65 536)","py.oar2glb.erreur_tex_only_et_terrain_only":"[ERREUR] --tex-only et --terrain-only ne se combinent pas : un seul à la fois","py.oar2glb.erreur_lights_only_seul":"[ERREUR] --lights-only ne se combine pas avec --tex-only, --terrain-only ni --diag : un seul à la fois","py.oar2glb.erreur_tex_only_sans_option":"[ERREUR] --tex-only demande --tex-size et/ou --tex-quality","py.oar2glb.erreur_tex_pillow":"[ERREUR] --tex-size et --tex-quality demandent Pillow : pip install pillow","py.oar2glb.erreur_tex_quality":"[ERREUR] --tex-quality doit être compris entre 1 et 95","py.oar2glb.erreur_tex_size":"[ERREUR] --tex-size doit valoir 0 (pas de réduction) ou être compris entre 16 et 8192","py.oar2glb.espace_libre_sur_0_1_1f":"\n  Espace libre sur {0} : {1:.1f} Go","py.oar2glb.etendue_0_objets_de_1_a":"[étendue] {0} objets de {1} à {2}  (glTF : X, hauteur, -Y)","py.oar2glb.fin_de_table_llsd_attendue":"fin de table LLSD attendue","py.oar2glb.fin_de_tableau_llsd_attendue":"fin de tableau LLSD attendue","py.oar2glb.force_terrain_oui":"forcé (--terrain yes)","py.oar2glb.garder_les_fichiers_intermediaires":"garder les fichiers intermédiaires","py.oar2glb.garder_les_prims_entierement_transparents_re":"garder les prims entièrement transparents (retirés par défaut)","py.oar2glb.geometrie_du_llmesh_illisible":"géométrie du .llmesh illisible","py.oar2glb.glb_0_1":"[GLB] {0} -> {1}","py.oar2glb.glb_0_contient_1_fichier_s":"[GLB] {0} contient {1} fichier(s) : ","py.oar2glb.glb_0_texture_s_absente_s":"[GLB] {0} texture(s) absente(s) sur {1}, remplacée(s) par du gris. Exemples : ","py.oar2glb.glb_fichiers_images_presents_exemples":"[GLB] fichiers images présents, exemples : ","py.oar2glb.hauteur_max_m_d_un_objet":"hauteur max (m) d'un objet, au-delà il est retiré ; défaut 10000","py.oar2glb.gardes_loin":"[loin] gardés : {0} objet(s) à côté de la région, {1} en altitude (plus de 600 m)","py.oar2glb.help.convoar":"chemin de convoar.exe (défaut : variable CONVOAR, sinon convoar du PATH, sinon convoar\\convoar.exe fourni dans le dossier dist du dépôt, ou convoar.exe à côté de oar2glb.py). Source : https://github.com/Misterblue/convoar/tree/master/dist","py.oar2glb.help.check_convoar":"dire quel convoar.exe serait utilisé (--convoar, variable CONVOAR, PATH, ou dossier convoar à côté du script) et s'il existe, sans rien convertir ni écrire de journal ; code de retour 0 s'il existe, 1 sinon","py.oar2glb.convoar_trouve_0":"[convoar] {0}","py.oar2glb.help.no_pbr":"ne pas appliquer les matériaux PBR d'OpenSim 0.9.3 (convoar les ignore : les prims gardent alors un matériau ordinaire)","py.oar2glb.help.oar":"fichier .oar (ou .tgz) de la région à convertir","py.oar2glb.help.pbr_size":"côté maximal, en pixels, des textures PBR ajoutées au GLB (défaut {0} ; 0 = taille d'origine). Demande Pillow (pip install pillow)","py.oar2glb.help.tex_only":"au lieu de convertir un OAR : applique --tex-size et/ou --tex-quality aux textures ordinaires d'un GLB déjà fait (aucun OAR nécessaire, pour essayer plusieurs valeurs sans refaire la conversion) et écrit un nouveau GLB, l'original n'est jamais modifié : NOM-tex512.glb, NOM-q60.glb ou NOM-tex512-q60.glb à côté de l'original, ou le fichier donné par --output. Les images des matériaux PBR ne sont pas touchées. Demande Pillow (pip install pillow)","py.oar2glb.help.lights_only":"au lieu de convertir l'OAR : relit seulement ses lumières (quelques secondes, sans convoar) et réécrit NOM.lights.json à côté de l'OAR (ou dans le fichier de --output) ; le GLB n'est pas touché","py.oar2glb.help.tex_quality":"compresse les textures ordinaires du GLB en JPEG de qualité Q, de 1 (très dégradé, très léger) à 95 (proche de l'original, plus lourd), sans changer leurs dimensions ; seul, il recompresse toutes les textures opaques ; avec --tex-size, il règle aussi la qualité des textures réduites ({0} si --tex-quality est absent). Une texture dont la version compressée n'est pas plus légère garde ses octets d'origine ; une texture transparente n'est jamais compressée ainsi. Demande Pillow (pip install pillow)","py.oar2glb.help.tex_size":"réduit le nombre de pixels des textures ordinaires du GLB : toute texture dont le plus grand côté dépasse N pixels est ramenée à N pixels. N : 0 (défaut) = pas de réduction, sinon de 16 à 8192 (exemples : 1024, 512, 256). Plus N est petit, plus le GLB est léger et plus la région est floue de près ; les textures déjà plus petites ne changent pas. Résultat en JPEG (qualité : --tex-quality, {0} par défaut) ou en PNG si la texture est transparente. Ne touche pas aux textures PBR (--pbr-size). Demande Pillow (pip install pillow)","py.oar2glb.hors_region_node_0_1_a":"[hors région] node {0} '{1}' à {2} retiré","py.oar2glb.invisible_node_0_1_retire_2":"[invisible] node {0} '{1}' retiré : {2}","py.oar2glb.lanceur_0_compile_1":"[lanceur] {0} compilé ({1})","py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources":"[lanceur] {0} mis à jour (loadFromRemoteSources)","py.oar2glb.le_nud_n_a_pas_de":"le nœud n'a pas de mesh","py.oar2glb.les_patches_de_terrain_sont_deja":"les patches de terrain sont déjà dans ce GLB : inchangé","py.oar2glb.libre_aucune_boite_d_objet_ne":"libre (aucune boîte d'objet ne le contient)","py.oar2glb.list_paren":" (liste : {0})","py.oar2glb.log_0":"[log] {0}","py.oar2glb.lu_dans":"lu dans ","py.oar2glb.materiau_glb_0_r_couleur_1":"      matériau GLB : {0!r} couleur {1} mode {2} image {3}","py.oar2glb.materiaux_transparents_glb":"matériaux transparents (GLB)","py.oar2glb.ne_pas_attendre_entree_a_la":"ne pas attendre Entrée à la fin","py.oar2glb.ne_pas_lancer_convoar_ajouter_le":"ne pas lancer convoar : ajouter le terrain complet à ce GLB (écrit X-terrain.glb, l'original n'est jamais modifié)","py.oar2glb.lum_aucune":"[lumières] aucune prim n'éclaire dans cet OAR : rien n'est écrit ({0} retiré s'il existait)","py.oar2glb.lum_invisible":" | prim invisible (retirée du GLB, sauf --keep-invisible)","py.oar2glb.lum_ligne":"{0:5d} | {1} | {2} | position {3} | couleur {4} | intensité {5:.2f} | rayon {6:.1f} m | atténuation {7:.2f}","py.oar2glb.lum_proj":"      projecteur : angle {0:.2f} rad ({1:.0f}°), focus {2:.2f}, ambiance {3:.2f}, texture {4}, axe -Z de la prim {5} (sens du faisceau à vérifier)","py.oar2glb.lum_titre":"[lumières] {0} prim(s) qui éclairent, dont {1} projecteur(s) ; relevé seulement, rien n'est converti (position : X, Y, Z d'OpenSim, Z = hauteur)","py.oar2glb.lum_ecrites":"[lumières] {0} lumière(s), dont {1} projecteur(s), écrite(s) dans {2} (repère du GLB )","py.oar2glb.sons_ecrits":"[sons] {0} zone(s) musique ({1} en boucle, {2} au hasard, dont {3} au silence estimé), {4} fichier(s) son, écrites dans {5}","py.oar2glb.sons_rejets":"[sons] {0} script(s) de son non converti(s) (au toucher, capteur, déplacement, poses...) : {1}","py.oar2glb.son_boite_retiree":"[sons] boîte à sons retirée du GLB (remplacée par des zones musique) : nœud {0} ({1})","py.oar2glb.lum_eclat":"[lumières] {0} objet(s) fullbright sans lumière (éclat) écrit(s) dans {1}","py.oar2glb.lum_flammes":"[lumières] {0} flamme(s) : leur lumière vacille dans la page","py.oar2glb.lum_nuit":"[lumières] {0} lampe(s) commandée(s) par le soleil dans l'OAR : la page ne les allume que la nuit","py.oar2glb.lum_clic":"[lumières] {0} lampe(s) à allumer ou éteindre d'un clic","py.oar2glb.portes_avance":"[portes] {0} % : {1}","py.oar2glb.portes_limite":"[portes] {0} objet(s) au script trop long, arrêté(s) à la limite de calcul : {1}","py.oar2glb.portes_ecrites":"[portes] {0} porte(s), écrite(s) dans {1} ; {2} objet(s) dont le script ne donne pas de mouvement simple, {3} script(s) illisible(s)","py.oar2glb.portes_glb":"[portes] {0} porte(s) sur {1} écrite(s) aussi dans le GLB","py.oar2glb.sieges":"[sièges] {0} place(s) assise(s) écrite(s) dans le GLB, dont {1} venant de parties invisibles ; {2} laissée(s) (objet entièrement invisible)","py.oar2glb.partages":"[pièces] {0} pièce(s) que convoar donnait à deux objets à la fois : chacun a la sienne","py.oar2glb.portes_bruits":"[portes] {0} porte(s) avec bruit ; {1} son(s) de l’OAR écrit(s) dans le même fichier ({2} Ko) ; {3} porte(s) dont le son manque dans l’OAR : bruit ordinaire","py.oar2glb.portes_aucune":"[portes] {0} script(s) de porte, aucun mouvement simple : rien n'est écrit","py.oar2glb.erreur_doors_only_seul":"[ERREUR] --doors-only ne se combine pas avec --tex-only, --terrain-only, --diag, --lights-only ni --particles-only : un seul à la fois","py.oar2glb.help.doors_only":"au lieu de convertir l'OAR : relit seulement ses portes (scripts d'ouverture joués à blanc, sans convoar) et réécrit NOM.doors.json à côté de l'OAR (ou dans le fichier de --output) ; le GLB n'est pas touché","py.oar2glb.tp_ailleurs":"[téléporteurs] {0} objet(s) vers une autre région ou une autre grille : laissé(s)","py.oar2glb.tp_vide":"[téléporteurs] {0} panneau(x) menant dans le vide, ou sans destination : laissé(s)","py.oar2glb.tp_restes":"[téléporteurs] {0} vieille(s) place(s) assise(s) sur des panneaux qui mènent ailleurs : laissée(s)","py.oar2glb.tp_ecrits":"[téléporteurs] {0} destination(s), écrite(s) dans {1} : {2} siège(s)-téléporteur(s), {3} script(s) au clic ; {4} sans nom","py.oar2glb.erreur_teleports_only_seul":"[ERREUR] --teleports-only s'emploie seul","py.oar2glb.help.teleports_only":"au lieu de convertir l'OAR : relit seulement ses panneaux de téléportation (scripts joués à blanc, sans convoar) et réécrit NOM.teleports.json à côté de l'OAR (ou dans le fichier de --output) ; le GLB n'est pas touché","py.oar2glb.veh_ecrits":"[véhicules] {0} véhicule(s), écrit(s) dans {1} : vitesses lues pour {2}, place du conducteur pour {3}, moteur sonore pour {4} ({5} Ko de sons)","py.oar2glb.veh_illisibles":"[véhicules] {0} script(s) non compris : ces véhicules se conduisent aux vitesses de la page","py.oar2glb.veh_avance":"[véhicules] lecture des scripts : {0}","py.oar2glb.erreur_vehicles_only_seul":"[ERREUR] --vehicles-only s'emploie seul","py.oar2glb.help.vehicles_only":"au lieu de convertir l'OAR : relit seulement ses véhicules (scripts joués à blanc, sans convoar) et réécrit NOM.vehicles.json à côté de l'OAR (ou dans le fichier de --output) ; le GLB n'est pas touché","py.oar2glb.img_ecrits":"[images] {0} objet(s) qui changent d'image, écrit(s) dans {1} : {2} seul(s), {3} au clic ; {4} image(s), {5} Mo","py.oar2glb.img_illisibles":"[images] {0} objet(s) au script non compris, ou qui ne change pas d'image : ils gardent la leur ({1})","py.oar2glb.img_avance":"[images] lecture des scripts : {0}","py.oar2glb.img_pillow":"[images] Pillow absent : les images qui changent ne sont pas reprises (pip install pillow)","py.oar2glb.erreur_slides_only_seul":"[ERREUR] --slides-only s'emploie seul","py.oar2glb.help.slides_only":"au lieu de convertir l'OAR : relit seulement ses objets qui changent d'image (scripts joués à blanc, sans convoar) et réécrit NOM.slides.json et le dossier NOM.slides à côté de l'OAR (ou du fichier de --output) ; le GLB n'est pas touché","py.oar2glb.fx_avance":"[feux] lecture des scripts : {0}","py.oar2glb.fx_ecrits":"[feux] {0} objet(s) à allumer et éteindre au clic, écrit(s) dans {1} : {2} source(s) de particules, {3} bruit(s) ; {4} éteinte(s) au départ","py.oar2glb.erreur_effects_only_seul":"[ERREUR] --effects-only s'emploie seul","py.oar2glb.help.effects_only":"au lieu de convertir l'OAR : relit seulement ses feux, fumées et fontaines qu'un clic allume et éteint (scripts joués à blanc, sans convoar) et réécrit NOM.effects.json et le dossier NOM.effects à côté de l'OAR (ou du fichier de --output) ; le GLB n'est pas touché","py.oar2glb.erreur_sounds_only_seul":"[ERREUR] --sounds-only s'emploie seul","py.oar2glb.help.sounds_only":"au lieu de convertir l'OAR : relit seulement ses sons d'ambiance (sans convoar) et réécrit NOM.sounds.json et le dossier NOM.sounds à côté de l'OAR (ou du fichier de --output) ; le GLB n'est pas touché","py.oar2glb.help.no_doors":"ne pas écrire les portes de l'OAR (fichier X.doors.json à côté du GLB)","py.oar2glb.rot_ecrites":"[rotations] {0} partie(s) tournent dans la page (AngularVelocity) ; {1} écartée(s) (physique ou en mouvement), {2} sans nœud dans le GLB","py.oar2glb.anim_cont":"[animations] {0} partie(s) à texture continue (défilement, rotation, zoom : {1} face(s)) jouées par la page ; {2} sans nœud dans le GLB ; {3} face(s) avec leur propre transformation de texture (décalage approché)","py.oar2glb.fantomes":"[fantômes] {0} partie(s) fantôme(s) traversables dans la page ; {1} sans nœud dans le GLB","py.oar2glb.souples":"[souples] {0} partie(s) souple(s) : paramètres écrits sur leur nœud (traversables) ; {1} sans nœud dans le GLB","py.oar2glb.textes":"[textes] {0} texte(s) flottant(s) affiché(s) par la page, dont {1} sur une prim invisible ; {2} transparent(s) laissé(s) de côté","py.oar2glb.kfm_ecrits":"[mouvements] {0} objet(s) à mouvement programmé rejoués par la page (llSetKeyframedMotion) ; {1} laissé(s) immobile(s) (arrêtés dans l'OAR, ou qui ne reviennent pas à leur départ), {2} illisible(s), {3} sans nœud dans le GLB","py.oar2glb.ps_ecrites":"[particules] {0} source(s), {1} texture(s) en PNG, {2} texture(s) absente(s) ou illisible(s) (texture par défaut) : {3}","py.oar2glb.ps_illisibles":"[particules] {0} système(s) illisible(s) ignoré(s) (la visionneuse ne les affiche pas non plus)","py.oar2glb.ps_aucune":"[particules] aucun système de particules dans cet OAR","py.oar2glb.erreur_particles_only_seul":"[ERREUR] --particles-only ne se combine pas avec --tex-only, --terrain-only ni --diag (seulement avec --lights-only)","py.oar2glb.erreur_ps_lights_output":"[ERREUR] --output ne vaut qu'avec l'un des deux : --lights-only ou --particles-only","py.oar2glb.help.particles_only":"au lieu de convertir l'OAR : relit seulement ses systèmes de particules (sans convoar) et réécrit NOM.particles.json et le dossier NOM.particles (textures) à côté de l'OAR (ou au nom de --output) ; le GLB n'est pas touché ; se combine avec --lights-only","py.oar2glb.help.no_particles":"ne pas écrire les systèmes de particules de l'OAR (fichier X.particles.json et dossier X.particles à côté du GLB)","py.oar2glb.ne_rien_modifier_lister_les_objets":"ne rien modifier : lister les objets de l'OAR, leur skin et le nœud GLB correspondant, puis les prims qui éclairent (lumières et projecteurs)","py.oar2glb.node_0_nom_1_r_extras":"       node {0} : nom={1!r} extras={2} clés={3}","py.oar2glb.non_pas_un_mesh":"non (pas un mesh)","py.oar2glb.nud":"nœud","py.oar2glb.nud_0_1_2_echelle_du":"nœud {0} '{1}' [{2}] ; échelle du nœud {3}","py.oar2glb.nud_introuvable":"nœud introuvable","py.oar2glb.nud_terrain_sans_min_max_d":"nœud « Terrain » sans min/max d'accesseur : couverture inconnue, inchangé (--terrain yes pour forcer)","py.oar2glb.oar2glb_0":"[oar2glb] {0}","py.oar2glb.oar2glb_0_2":"oar2glb {0}","py.oar2glb.oar_0_illisible_1":"[OAR] {0} illisible ({1})","py.oar2glb.car_xml_retires":"[OAR] {0} objet(s) : caractères interdits en XML (du type &#x1;) retirés avant lecture","py.oar2glb.oar_0_objets_de_1_a":"[OAR] {0} objets de {1} à {2}  (X, Y, Z OpenSim, Z = hauteur)","py.oar2glb.oar_region_0_g_x_1":"[OAR] région {0:g} x {1:g} m","py.oar2glb.ok_0_1_1f_mo_2":"[OK] {0}  ({1:.1f} Mo, {2} meshes, {3} textures, {4} objet(s) hors région retiré(s))","py.oar2glb.pas_de_glb_correspondance_non_evaluee":"pas de GLB : correspondance non évaluée (--glb)","py.oar2glb.pas_de_nud_terrain_de_convoar":"pas de nœud « Terrain » de convoar : inchangé (--terrain yes pour ajouter les patches quand même)","py.oar2glb.pbr_materiau_absent_0":"[PBR] {0} matériau(x) cité(s) par des prims mais absent(s) de l'OAR : faces laissées telles que convoar les a faites","py.oar2glb.pbr_pillow_absent":"[PBR] Pillow est absent : les matériaux PBR sont appliqués sans leurs textures (pip install pillow pour les avoir).","py.oar2glb.pbr_resume_0_1_2_3":"[PBR] {0} prim(s) avec matériau PBR, {1} matériau(x), {2} texture(s), {3} octets ajoutés","py.oar2glb.pbr_sans_noeud_0":"[PBR] {0} prim(s) PBR sans nœud dans le GLB : ignorée(s)","py.oar2glb.pbr_textures_absentes_0":"[PBR] {0} texture(s) des matériaux absente(s) de l'OAR ou illisible(s) : surfaces sans cette texture","py.oar2glb.reencoder_les_textures_j2k_avant_convoar":"réencoder les textures J2K avant convoar","py.oar2glb.reperes_0_mat_s_rouge_s":"[repères] {0} mât(s) rouge(s) de 15 m ajouté(s), un par animal posé","py.oar2glb.rigge_0_1_ignore":"[riggé] '{0}' : {1}, ignoré","py.oar2glb.rigge_0_1_morceau_x_echelle":"[riggé] '{0}' : {1} morceau(x), échelle du prim {2}, {3:.2f} x {4:.2f} x {5:.2f} m (L x l x h), centré en ({6:.1f}, {7:.1f}), pieds à {8:.2f} m ({9})","py.oar2glb.rigge_0_1_non_corrige":"[riggé] '{0}' : {1}, non corrigé","py.oar2glb.rigge_0_1_nud_glb_introuvable":"[riggé] '{0}' ({1}) : nœud GLB introuvable, non corrigé (voir --diag)","py.oar2glb.sculpt_plantes_0":"[sculpts] {0} mesh(es) de plantes : première rangée de chaque plante recalée sur la texture (le bas des fleurs n'est plus coupé)","py.oar2glb.help.no_plant_snap":"ne pas recaler les plantes des sculpts en touffes sur leur texture (par défaut, une texture à sujet unique et marges transparentes est recalée)","py.oar2glb.help.anim_play":"garder la planche des textures animées par vignettes (flammes) et décrire l'animation dans le GLB : la page la joue comme OpenSim (défaut : une seule vignette fixe, lisible par tout lecteur de GLB)","py.oar2glb.help.no_sounds":"ne pas convertir les sons d'ambiance de l'OAR (boîtes à sons, sons en boucle) en zones musique (fichier X.sounds.json et dossier X.sounds à côté du GLB)","py.oar2glb.help.no_spin":"ne pas faire tourner dans la page les parties en rotation continue de l'OAR (llTargetOmega : vitesse angulaire AngularVelocity, clé extras.spin des nœuds du GLB)","py.oar2glb.help.no_anim_frame":"ne pas remplacer les planches de vignettes des textures animées (flammes, fumée) ; par défaut, une seule vignette est découpée dans la texture d'origine de l'OAR et posée sur la face","py.oar2glb.anim_pillow_absent":"[animations] Pillow est absent : les planches de vignettes (flammes) ne sont pas remplacées","py.oar2glb.anim_resume_0_1_2":"[animations] {0} face(s) de {1} prim(s) : planche de vignettes remplacée par une seule vignette ({2} texture(s) découpée(s) dans l'original de l'OAR)","py.oar2glb.anim_secours_0":"[animations] {0} prim(s) animée(s) retrouvée(s) par un nom proche et la position","py.oar2glb.anim_sans_noeud_liste_0":"[animations] sans nœud dans le GLB : {0}","py.oar2glb.anim_voisins_0":"[animations] sans nœud : {0} ({1}), dimensions {2} ; nœuds voisins : {3}","py.oar2glb.anim_sans_noeud_0":"[animations] {0} prim(s) animée(s) introuvable(s) dans le GLB : planche laissée telle quelle","py.oar2glb.anim_mesh_partage_0":"[animations] {0} prim(s) animée(s) partagent leur maillage avec une prim dont la transformation de texture diffère : laissées telles quelles","py.oar2glb.anim_face_ignoree_0":"[animations] {0} face(s) dont les UV ne se lisent pas : laissées telles quelles","py.oar2glb.anim_texture_absente_0":"[animations] {0} texture(s) de planche absente(s) de l'OAR ou illisible(s) : laissées telles quelles","py.oar2glb.sculpt_v_0_mesh_es":"[sculpts] {0} mesh(es) sculpté(s) : coordonnée v retournée dans le repère de leur texture (convoar l'écrit à l'envers ; arbres, palmes et herbes à l'endroit)","py.oar2glb.sculpt_v_ignore_0_1":"[sculpts] mesh {0} laissé tel quel : {1}","py.oar2glb.sculpt_refaits_0":"[sculpts] {0} mesh(es) sculpté(s) refait(s) comme la visionneuse (forme et texture lues dans leur carte)","py.oar2glb.sculpt_forme_0":"[sculpts] mesh {0} : la forme lue dans la carte ne tient pas dans la boîte de convoar, forme de convoar gardée","py.oar2glb.sculpt_v_partage_0":"[sculpts] mesh {0} partagé avec une prim non sculptée : laissé tel quel","py.oar2glb.sculpt_v_mixte_0":"[sculpts] mesh {0} laissé tel quel : transformation de texture illisible, ou différente entre les prims qui le partagent","py.oar2glb.rigge_0_reconstruit_depuis_l_oar":"[riggé] '{0}' reconstruit depuis l'OAR : {1} face(s), {2} sommets, {3} triangles (convoar : {4} primitive(s), {5} sommets), échelle du prim ignorée {6}, échelle de bind_shape {7}","py.oar2glb.rigge_0_taille_obtenue_1_2f":"[riggé] '{0}' : taille obtenue {1:.2f} x {2:.2f} x {3:.2f} m implausible (hors de {4:g} à {5:g} m), laissé tel que convoar l'a produit","py.oar2glb.sans_bind_shape_matrix":"sans bind_shape_matrix","py.oar2glb.sans_extension":"(sans extension)","py.oar2glb.sans_textureentry":"sans TextureEntry","py.oar2glb.sommets_du_glb_axes_opensim_x":"      sommets du GLB (axes OpenSim x, y, z) : de {0} à {1} soit {2} m, {3} sommets","py.oar2glb.sommets_du_glb_illisibles_0":"      sommets du GLB illisibles ({0})","py.oar2glb.terrain_0":"[terrain] {0}","py.oar2glb.terrain_0_doublon_maillage":"[terrain] {0} nœud(s) « Terrain » de convoar avait encore son maillage au-dessus des patches (sol rayé) : maillage retiré","py.oar2glb.terrain_0_nud_s_terrain_de":"[terrain] {0} nœud(s) « Terrain » de convoar retiré(s) de la scène","py.oar2glb.terrain_0_nud_s_terrain_retire":"[terrain] {0} nœud(s) « Terrain » retiré(s) de la scène (leurs données restent dans le GLB, inutilisées) ; {1:.1f} Mo lus, par morceaux de {2} Ko au plus","py.oar2glb.terrain_attention_carte_de_0_x":"[terrain] attention : carte de {0} x {1} échantillons pour une région de {2:g} x {3:g} m","py.oar2glb.terrain_aucun_fichier_ecrit":"[terrain] aucun fichier écrit","py.oar2glb.terrain_carte_0_x_1_echantillons":"[terrain] carte {0} x {1} échantillons (1 m) ; niveau d'eau {2:g} m ({3}) ; {4} patch(es) de {5} m ; {6} sommets ; {7:.1f} Mo ajoutés ; {8:.1f} s","py.oar2glb.terrain_cet_oar_n_a_pas":"[terrain] cet OAR n'a pas de carte de hauteurs (terrains/*.r32) : terrain non généré, rien n'est modifié","py.oar2glb.terrain_complet_depuis_la_carte_de":"terrain complet depuis la carte de hauteurs : auto = remplace le terrain de convoar s'il couvre moins que la carte (défaut), oui = toujours, non = jamais","py.oar2glb.terrain_de_convoar_complet_couvre_0":"terrain de convoar complet (couvre {0:.1f} % de la carte) : inchangé","py.oar2glb.terrain_de_convoar_incomplet_couvre_0":"terrain de convoar incomplet (couvre {0:.1f} % de la carte)","py.oar2glb.terrain_desactive_terrain_non":"[terrain] désactivé (--terrain no)","py.oar2glb.tex_recompressees":"[textures] {0} sur {1} recompressée(s) en JPEG qualité {2} : {3:.1f} Mo -> {4:.1f} Mo","py.oar2glb.tex_reduites":"[textures] {0} sur {1} réduite(s) à {2} pixels de côté au plus : {3:.1f} Mo -> {4:.1f} Mo (JPEG qualité {5})","py.oar2glb.tex_reduites_recompressees":"[textures] {0} sur {1} modifiée(s) (côté de {2} pixels au plus, JPEG qualité {3}) : {4:.1f} Mo -> {5:.1f} Mo","py.oar2glb.tex_seul_bilan":"[textures] {0} sur {1} modifiée(s) : {2:.1f} Mo -> {3:.1f} Mo ; GLB : {4:.1f} Mo -> {5:.1f} Mo ({6:.0f} s)","py.oar2glb.tex_seul_progres":"[textures] {0} / {1} images examinées","py.oar2glb.tex_seul_rien":"[textures] rien à modifier avec ces valeurs (aucune texture ordinaire plus grande que la limite, aucune qui s'allège) : aucun fichier écrit","py.oar2glb.tex_tableau":"[textures] {0} textures ordinaires, {1:.1f} Mo (plus grand côté : {2} px), tailles d'origine :","py.oar2glb.tex_tranche_derniere":"plus de {0} px","py.oar2glb.tex_tranche_inconnue":"taille non lue","py.oar2glb.tex_tranche_ligne":"    {0} : {1} textures, {2:.1f} Mo","py.oar2glb.tex_tranche_milieu":"{0} à {1} px","py.oar2glb.tex_tranche_premiere":"jusqu'à {0} px","py.oar2glb.texture_0_alpha_1_2f":"texture {0} alpha {1:.2f}","py.oar2glb.textures_0_1_2_3_0f":"[textures] {0}/{1} ({2} %) - {3:.0f} s","py.oar2glb.textures_0_reencodees_1_illisibles_remplacee":"[textures] {0} réencodées, {1} illisibles remplacées par un gris neutre","py.oar2glb.textures_0_sculpt_maps_laissees_intactes":"[textures] {0} sculpt maps laissées intactes","py.oar2glb.textures_0_textures_a_reencoder_sur":"[textures] {0} textures à réencoder sur {1} cœurs ({2:.0f} s)","py.oar2glb.textures_ecriture_de_0":"[textures] écriture de {0}...","py.oar2glb.textures_lecture_de_0":"[textures] lecture de {0}...","py.oar2glb.translation_bind_shape_0":" ; translation bind_shape {0}","py.oar2glb.type_llsd_inconnu_0_r":"type LLSD inconnu {0!r}","py.oar2glb.unknown":"inconnu","py.oar2glb.unreadable":"illisible","py.oar2glb.uuid_du_mesh":"UUID du mesh","py.oar2glb.uuid_du_prim":"UUID du prim","py.oar2glb.var_region_0_objet_s_replace":"[var-region] {0} objet(s) replacé(s) à leur vraie position, {1} reconnu(s), {2} non reconnu(s)","py.oar2glb.help.copyright":"mention de droits écrite dans le GLB (champ asset.copyright de glTF, invisible pour le visiteur) ; elle suit le fichier s'il est copié et sert de preuve d'origine, sans rien empêcher. Exemple : --copyright \"© Nom du créateur 2026, tous droits réservés\". Reprise automatiquement par glb2tiles.py dans chaque tuile"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce","py.oar2glb.0_5d_1_2_3_rigge":"{0:5d} | {1} | {2} | {3} | con rig: {4} | scala della prim {5} | scala bind_shape {6} | trasparente: {7} | riquadro radice di animesh: {8} | GLB: {9}","py.oar2glb.0_face_s_a_part":" (+{0} facce a parte)","py.oar2glb.accesseur_0_non_gere":"accessor {0} non gestito","py.oar2glb.accesseur_0_non_gere_float_vec3":"accessor {0} non gestito (atteso un semplice float VEC3)","py.oar2glb.accesseur_position_0_bufferview_1_buffer":"      accessor POSITION {0}; bufferView {1}; buffer {2} {3} B; primi 3 vertici {4}","py.oar2glb.ajouter_un_mat_rouge_de_15":"aggiungere un palo rosso di 15 m a ogni animale con rig posato (per ritrovarlo nel viewer)","py.oar2glb.altitude_de_la_racine":"altitudine della radice","py.oar2glb.args":"[args]","py.oar2glb.aucune":"nessuna","py.oar2glb.aucune_geometrie":"nessuna geometria","py.oar2glb.avec_diag_glb_ou_gltf_a":"con --diag: GLB o .gltf da confrontare; predefinito: il .gltf della cartella <oar>-GLTF (conservata da --keep), altrimenti il .glb vicino","py.oar2glb.avec_terrain_seul_fichier_glb_de":"con --terrain-only o --tex-only: file GLB di uscita (predefinito: X-terrain.glb, oppure X-tex512.glb / X-q60.glb / X-tex512-q60.glb, accanto all'originale); con --lights-only: file delle luci (predefinito: NOM.lights.json accanto all'OAR)","py.oar2glb.bind_shape_matrix_0":"      bind_shape_matrix: {0}","py.oar2glb.bind_shape_matrix_non_inversible":"bind_shape_matrix non invertibile","py.oar2glb.bloc_skin_present_mais_illisible":"blocco skin presente ma illeggibile","py.oar2glb.boite_racine_d_animesh":"riquadro radice di animesh","py.oar2glb.cle_llsd_attendue":"chiave LLSD attesa","py.oar2glb.controle_0_pieds_a_1_2f":"[controllo] '{0}' piedi a {1:.2f} m, centro {2:.2f} m: ","py.oar2glb.convoar":"[convoar]","py.oar2glb.convoar_0_image_s_annoncee_s":"[convoar] {0} immagine/i annunciata/e dal .gltf ma assente/i dalla cartella (esempi: {1}): nuovo tentativo {2}/{3}, le immagini già scritte vengono mantenute","py.oar2glb.convoar_0_image_s_recuperee_s":"[convoar] {0} immagine/i recuperata/e dal tentativo precedente","py.oar2glb.convoar_code_retour_0":"[convoar] codice di ritorno {0}","py.oar2glb.correctif_0_mesh_es_rigge_s":"[correzione] {0} mesh con rig rimessa/e in scala, {1} prim invisibile/i rimossa/e","py.oar2glb.mesh_vide":"[mesh vuota] {0} mesh vuota/e di convoar rimossa/e (altrimenti il GLB è illeggibile): {1}","py.oar2glb.cote_d_un_patch_de_terrain":"lato di una patch di terreno in metri, da 2 a 255 (predefinito {0})","py.oar2glb.dans_la_boite_de_0_objet":"nel riquadro di {0} oggetto/i: {1}","py.oar2glb.defaut_d_opensim_aucun_waterheight_dans":"predefinito di OpenSim, nessun WaterHeight in settings/","py.oar2glb.desc":"oar2glb.py {0}: converte un backup di regione OpenSim (.oar) in un unico GLB (convoar, riparazione, terreno completo, impacchettamento).","py.oar2glb.dessous_de_la_boite_racine":"sotto il riquadro radice","py.oar2glb.diag_0_objet_s_1_partie":"[diag] {0} oggetto/i, {1} parte/i; terreno {2}; {3}","py.oar2glb.diag_nuds_glb_dont_tous_les":"[diag] nodi GLB i cui materiali sono tutti trasparenti: {0}","py.oar2glb.diag_pos":"      posizione {0}; terreno {1}; {2}","py.oar2glb.diag_rigges_0_transparents_1_boites":"[diag] con rig: {0}; trasparenti: {1}; riquadri radice di animesh: {2}; nodi GLB trovati: {3}/{4}","py.oar2glb.diag_uuid_lisibles_dans_les_nuds":"[diag] UUID leggibili nei nodi GLB: {0}; esempi di nodi:","py.oar2glb.domaine_de_position_du_mesh_0":"      intervallo di posizione della mesh ({0} sotto-mesh): ","py.oar2glb.eau_attention_defaut":"[acqua] ATTENZIONE: l'OAR non ha WaterHeight, 20 m per impostazione predefinita; se il mare di una pagina sembra troppo alto o troppo basso, regolalo con --sea-m di glb2html.py","py.oar2glb.eau_inscrite":"[acqua] livello dell'acqua della regione: {0:g} m ({1}); scritto nel GLB, le pagine lo usano per collocare il mare","py.oar2glb.echelle_du_prim_appliquee_0":" ; scala della prim applicata: {0}","py.oar2glb.en_tete_du_mesh_illisible_0":"intestazione della mesh illeggibile ({0})","py.oar2glb.entree_pour_fermer":"Invio per chiudere...","py.oar2glb.epilog":"Esempi:\n  python oar2glb.py \"P:\\percorso\\MiaRegione.oar\"\n  python oar2glb.py \"P:\\percorso\\MiaRegione.oar\" --keep --markers\n  python oar2glb.py \"P:\\percorso\\MiaRegione.oar\" --diag        (non modifica nulla, non lancia convoar)\n  python oar2glb.py --terrain-only MiaRegione.glb \"P:\\percorso\\MiaRegione.oar\"\n  python oar2glb.py --tex-only MiaRegione.glb --tex-size 1024        (alleggerire le texture di un GLB già fatto: scrive MiaRegione-tex1024.glb)","py.oar2glb.erreur_0_introuvable":"[ERRORE] {0} non trovato","py.oar2glb.erreur_0_introuvable_annonce_par_le":"[ERRORE] {0} non trovato (annunciato dal .gltf).\n  {1} contiene {2} file, di cui {3} .buf: ","py.oar2glb.erreur_0_le_premier_chunk_n":"[ERRORE] {0}: il primo chunk non è JSON","py.oar2glb.erreur_0_le_tampon_0_n":"[ERRORE] {0}: il buffer 0 non è quello del chunk BIN","py.oar2glb.erreur_0_n_est_pas_un":"[ERRORE] {0} non è un GLB","py.oar2glb.erreur_0_n_est_pas_un_2":"[ERRORE] {0} non è un GLB versione 2","py.oar2glb.erreur_0_tronque":"[ERRORE] {0} troncato","py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille":"[ERRORE] {0} vettori di dimensione errata: numeri scritti con la virgola decimale.\n  ","py.oar2glb.erreur_aucun_gltf_produit_dans_0":"[ERRORE] nessun .gltf prodotto in {0}","py.oar2glb.erreur_compilation_du_lanceur_0_1":"[ERRORE] compilazione dell'avviatore:\n{0}{1}","py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar":"[ERRORE] convoar non trovato: {0}\n  convoar.exe è il convertitore esterno di cui oar2glb.py ha bisogno. Sorgente (fornito nella cartella dist/convoar del repository): {1}\n  Indicarne la posizione con --convoar PERCORSO (o la variabile CONVOAR, o metterlo nel PATH, o in una cartella convoar accanto a oar2glb.py).","py.oar2glb.erreur_csc_exe_net_framework_4":"[ERRORE] csc.exe (.NET Framework 4) non trovato","py.oar2glb.erreur_gltf_invalide_0_ligne_1":"[ERRORE] .gltf non valido: {0}\n  riga {1}: {2}","py.oar2glb.erreur_oar_abime":"[ERRORE] l'OAR è danneggiato: {0}\n  {1}\n  Il file è incompleto o corrotto (download interrotto, disco): scaricarlo o esportarlo di nuovo.","py.oar2glb.gltf_barres_reparees":"[registro] .gltf: barra rovesciata finale non raddoppiata nei nomi (difetto di convoar): riparata.","py.oar2glb.erreur_la_sortie_ne_peut_pas":"[ERRORE] l'uscita non può essere il GLB d'origine (mai sovrascritto)","py.oar2glb.erreur_mono_introuvable_0":"[ERRORE] Mono non trovato: su Linux, convoar.exe ({0}) si lancia con Mono.\n  Debian o Ubuntu: apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil\n  Provato su Debian 13 con il convoar.exe fornito in dist/convoar; macOS: non provato.","py.oar2glb.erreur_oar_obligatoire":"[ERRORE] il file OAR è obbligatorio (tranne con --tex-only)","py.oar2glb.erreur_reencode_demande_pillow_absent_de":"[ERRORE] --reencode richiede Pillow, assente da questo Python ({0}).\n  Installalo in questo preciso Python: & \"{1}\" -m pip install pillow","py.oar2glb.erreur_terrain_patch_doit_etre_compris":"[ERRORE] --terrain-patch deve essere compreso tra 2 e 255 (indici a 16 bit: (lato + 1)² vertici al massimo 65 536)","py.oar2glb.erreur_tex_only_et_terrain_only":"[ERRORE] --tex-only e --terrain-only non si combinano: uno solo alla volta","py.oar2glb.erreur_lights_only_seul":"[ERRORE] --lights-only non si combina con --tex-only, --terrain-only né --diag: uno alla volta","py.oar2glb.erreur_tex_only_sans_option":"[ERRORE] --tex-only richiede --tex-size e/o --tex-quality","py.oar2glb.erreur_tex_pillow":"[ERRORE] --tex-size e --tex-quality richiedono Pillow: pip install pillow","py.oar2glb.erreur_tex_quality":"[ERRORE] --tex-quality deve essere compreso tra 1 e 95","py.oar2glb.erreur_tex_size":"[ERRORE] --tex-size deve valere 0 (nessuna riduzione) o essere compreso tra 16 e 8192","py.oar2glb.espace_libre_sur_0_1_1f":"\n  Spazio libero su {0}: {1:.1f} GB","py.oar2glb.etendue_0_objets_de_1_a":"[estensione] {0} oggetti da {1} a {2}  (glTF: X, altezza, -Y)","py.oar2glb.fin_de_table_llsd_attendue":"fine della tabella LLSD attesa","py.oar2glb.fin_de_tableau_llsd_attendue":"fine dell'array LLSD attesa","py.oar2glb.force_terrain_oui":"forzato (--terrain yes)","py.oar2glb.garder_les_fichiers_intermediaires":"mantenere i file intermedi","py.oar2glb.garder_les_prims_entierement_transparents_re":"mantenere le prim interamente trasparenti (rimosse per impostazione predefinita)","py.oar2glb.geometrie_du_llmesh_illisible":"geometria del .llmesh illeggibile","py.oar2glb.glb_0_1":"[GLB] {0} -> {1}","py.oar2glb.glb_0_contient_1_fichier_s":"[GLB] {0} contiene {1} file: ","py.oar2glb.glb_0_texture_s_absente_s":"[GLB] {0} texture assente/i su {1}, sostituita/e da grigio. Esempi: ","py.oar2glb.glb_fichiers_images_presents_exemples":"[GLB] file immagine presenti, esempi: ","py.oar2glb.hauteur_max_m_d_un_objet":"altezza massima (m) di un oggetto, oltre viene rimosso; predefinito 10000","py.oar2glb.gardes_loin":"[lontano] conservati: {0} oggetto/i accanto alla regione, {1} in quota (oltre 600 m)","py.oar2glb.help.convoar":"percorso di convoar.exe (predefinito: variabile CONVOAR, altrimenti convoar del PATH, altrimenti convoar\\convoar.exe fornito nella cartella dist del repository, o convoar.exe accanto a oar2glb.py). Sorgente: https://github.com/Misterblue/convoar/tree/master/dist","py.oar2glb.help.check_convoar":"dire quale convoar.exe verrebbe usato (--convoar, variabile CONVOAR, PATH o cartella convoar accanto allo script) e se esiste, senza convertire nulla né scrivere il registro; codice di uscita 0 se esiste, 1 altrimenti","py.oar2glb.convoar_trouve_0":"[convoar] {0}","py.oar2glb.help.no_pbr":"non applicare i materiali PBR di OpenSim 0.9.3 (convoar li ignora: le prim mantengono allora un materiale ordinario)","py.oar2glb.help.oar":"file .oar (o .tgz) della regione da convertire","py.oar2glb.help.pbr_size":"lato massimo, in pixel, delle texture PBR aggiunte al GLB (predefinito {0}; 0 = dimensione originale). Richiede Pillow (pip install pillow)","py.oar2glb.help.tex_only":"invece di convertire un OAR: applica --tex-size e/o --tex-quality alle texture ordinarie di un GLB già fatto (nessun OAR necessario, per provare più valori senza rifare la conversione) e scrive un nuovo GLB, l'originale non viene mai modificato: NOME-tex512.glb, NOME-q60.glb o NOME-tex512-q60.glb accanto all'originale, o il file indicato da --output. Le immagini dei materiali PBR non vengono toccate. Richiede Pillow (pip install pillow)","py.oar2glb.help.lights_only":"invece di convertire l'OAR: rilegge solo le sue luci (pochi secondi, senza convoar) e riscrive NOM.lights.json accanto all'OAR (o nel file di --output); il GLB non viene toccato","py.oar2glb.help.tex_quality":"comprime le texture ordinarie del GLB in JPEG di qualità Q, da 1 (molto degradato, molto leggero) a 95 (vicino all'originale, più pesante), senza cambiarne le dimensioni; da solo, ricomprime tutte le texture opache; con --tex-size, regola anche la qualità delle texture ridotte ({0} se --tex-quality è assente). Una texture la cui versione compressa non è più leggera mantiene i suoi byte originali; una texture trasparente non viene mai compressa così. Richiede Pillow (pip install pillow)","py.oar2glb.help.tex_size":"riduce il numero di pixel delle texture ordinarie del GLB: ogni texture il cui lato maggiore supera N pixel viene riportata a N pixel. N: 0 (predefinito) = nessuna riduzione, altrimenti da 16 a 8192 (esempi: 1024, 512, 256). Più N è piccolo, più il GLB è leggero e più la regione è sfocata da vicino; le texture già più piccole non cambiano. Risultato in JPEG (qualità: --tex-quality, {0} per impostazione predefinita) o in PNG se la texture è trasparente. Non tocca le texture PBR (--pbr-size). Richiede Pillow (pip install pillow)","py.oar2glb.hors_region_node_0_1_a":"[fuori regione] node {0} '{1}' a {2} rimosso","py.oar2glb.invisible_node_0_1_retire_2":"[invisibile] node {0} '{1}' rimosso: {2}","py.oar2glb.lanceur_0_compile_1":"[avviatore] {0} compilato ({1})","py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources":"[avviatore] {0} aggiornato (loadFromRemoteSources)","py.oar2glb.le_nud_n_a_pas_de":"il nodo non ha mesh","py.oar2glb.les_patches_de_terrain_sont_deja":"le patch di terreno sono già in questo GLB: invariato","py.oar2glb.libre_aucune_boite_d_objet_ne":"libero (nessun riquadro di oggetto lo contiene)","py.oar2glb.list_paren":" (elenco: {0})","py.oar2glb.log_0":"[registro] {0}","py.oar2glb.lu_dans":"letto in ","py.oar2glb.materiau_glb_0_r_couleur_1":"      materiale GLB: {0!r} colore {1} modo {2} immagine {3}","py.oar2glb.materiaux_transparents_glb":"materiali trasparenti (GLB)","py.oar2glb.ne_pas_attendre_entree_a_la":"non attendere Invio alla fine","py.oar2glb.ne_pas_lancer_convoar_ajouter_le":"non lanciare convoar: aggiungere il terreno completo a questo GLB (scrive X-terrain.glb, l'originale non viene mai modificato)","py.oar2glb.lum_aucune":"[luci] nessuna prim illumina in questo OAR: niente scritto ({0} rimosso se esisteva)","py.oar2glb.lum_invisible":" | prim invisibile (tolta dal GLB, salvo --keep-invisible)","py.oar2glb.lum_ligne":"{0:5d} | {1} | {2} | posizione {3} | colore {4} | intensità {5:.2f} | raggio {6:.1f} m | attenuazione {7:.2f}","py.oar2glb.lum_proj":"      proiettore: angolo {0:.2f} rad ({1:.0f}°), fuoco {2:.2f}, ambiente {3:.2f}, texture {4}, asse -Z della prim {5} (direzione del fascio da verificare)","py.oar2glb.lum_titre":"[luci] {0} prim che illuminano, di cui {1} proiettore/i; solo elenco, nulla viene convertito (posizione: X, Y, Z di OpenSim, Z = altezza)","py.oar2glb.lum_ecrites":"[luci] {0} luce/i, di cui {1} proiettore/i, scritte in {2} (riferimento del GLB)","py.oar2glb.lum_eclat":"[luci] {0} oggetto/i fullbright senza luce (bagliore) scritto/i in {1}","py.oar2glb.lum_flammes":"[luci] {0} fiamma/e: la loro luce tremola nella pagina","py.oar2glb.lum_nuit":"[luci] {0} lampada/e comandate dal sole nell'OAR: la pagina le accende solo di notte","py.oar2glb.lum_clic":"[luci] {0} lampada/e da accendere o spegnere con un clic","py.oar2glb.portes_avance":"[porte] {0} %: {1}","py.oar2glb.portes_limite":"[porte] {0} oggetto/i con uno script troppo lungo, fermato/i al limite di calcolo: {1}","py.oar2glb.portes_ecrites":"[porte] {0} porta/e scritte in {1}; {2} oggetto/i il cui script non dà un movimento semplice, {3} script illeggibile/i","py.oar2glb.portes_glb":"[porte] {0} porta/e su {1} scritte anche nel GLB","py.oar2glb.sieges":"[sedute] {0} posto/i a sedere scritti nel GLB, di cui {1} da parti invisibili; {2} tralasciati (oggetto interamente invisibile)","py.oar2glb.partages":"[parti] {0} parte/i che convoar dava a due oggetti insieme: ognuno ha la sua","py.oar2glb.portes_bruits":"[porte] {0} porta/e con rumore; {1} suono/i dell’OAR scritti nello stesso file ({2} KB); {3} porta/e il cui suono manca nell’OAR: rumore ordinario","py.oar2glb.portes_aucune":"[porte] {0} script di porta, nessun movimento semplice: non si scrive nulla","py.oar2glb.erreur_doors_only_seul":"[ERRORE] --doors-only non si combina con --tex-only, --terrain-only, --diag, --lights-only né --particles-only: uno alla volta","py.oar2glb.help.doors_only":"invece di convertire l'OAR: rilegge solo le sue porte (script di apertura eseguiti a vuoto, senza convoar) e riscrive NOM.doors.json accanto all'OAR (o nel file di --output); il GLB non viene toccato","py.oar2glb.tp_ailleurs":"[teletrasporti] {0} oggetto/i verso un'altra regione o un'altra griglia: tralasciato/i","py.oar2glb.tp_vide":"[teletrasporti] {0} pannello/i verso il vuoto, o senza destinazione: tralasciato/i","py.oar2glb.tp_restes":"[teletrasporti] {0} vecchio/i posto/i a sedere su pannelli che portano altrove: tralasciato/i","py.oar2glb.tp_ecrits":"[teletrasporti] {0} destinazione/i, scritta/e in {1}: {2} sedile/i teletrasporto, {3} script al clic; {4} senza nome","py.oar2glb.erreur_teleports_only_seul":"[ERRORE] --teleports-only si usa da solo","py.oar2glb.help.teleports_only":"invece di convertire l'OAR: rilegge solo i suoi pannelli di teletrasporto (script eseguiti a vuoto, senza convoar) e riscrive NOME.teleports.json accanto all'OAR (o nel file di --output); il GLB non viene toccato","py.oar2glb.veh_ecrits":"[veicoli] {0} veicolo/i, scritto/i in {1}: velocità lette per {2}, posto del conducente per {3}, suono del motore per {4} ({5} KB di suoni)","py.oar2glb.veh_illisibles":"[veicoli] {0} script non compreso/i: questi veicoli si guidano alle velocità della pagina","py.oar2glb.veh_avance":"[veicoli] lettura degli script: {0}","py.oar2glb.erreur_vehicles_only_seul":"[ERRORE] --vehicles-only si usa da solo","py.oar2glb.help.vehicles_only":"invece di convertire l'OAR: rilegge solo i suoi veicoli (script eseguiti a vuoto, senza convoar) e riscrive NOME.vehicles.json accanto all'OAR (o nel file di --output); il GLB non viene toccato","py.oar2glb.img_ecrits":"[immagini] {0} oggetto/i che cambiano immagine, scritto/i in {1}: {2} da soli, {3} con un clic; {4} immagine/i, {5} MB","py.oar2glb.img_illisibles":"[immagini] {0} oggetto/i con script non compreso, o che non cambia immagine: tengono la loro ({1})","py.oar2glb.img_avance":"[immagini] lettura degli script: {0}","py.oar2glb.img_pillow":"[immagini] Pillow assente: le immagini che cambiano non sono riprese (pip install pillow)","py.oar2glb.erreur_slides_only_seul":"[ERRORE] --slides-only si usa da solo","py.oar2glb.help.slides_only":"invece di convertire l'OAR: rilegge solo i suoi oggetti che cambiano immagine (script eseguiti a vuoto, senza convoar) e riscrive NOME.slides.json e la cartella NOME.slides accanto all'OAR (o al file di --output); il GLB non viene toccato","py.oar2glb.fx_avance":"[fuochi] lettura degli script: {0}","py.oar2glb.fx_ecrits":"[fuochi] {0} oggetto/i da accendere e spegnere con un clic, scritto/i in {1}: {2} sorgente/i di particelle, {3} suono/i; {4} spenta/e all'inizio","py.oar2glb.erreur_effects_only_seul":"[ERRORE] --effects-only si usa da solo","py.oar2glb.help.effects_only":"invece di convertire l'OAR: rilegge solo i suoi fuochi, fumi e fontane che un clic accende e spegne (script eseguiti a vuoto, senza convoar) e riscrive NOME.effects.json e la cartella NOME.effects accanto all'OAR (o al file di --output); il GLB non viene toccato","py.oar2glb.erreur_sounds_only_seul":"[ERRORE] --sounds-only si usa da solo","py.oar2glb.help.sounds_only":"invece di convertire l'OAR: rilegge solo i suoi suoni d'ambiente (senza convoar) e riscrive NOM.sounds.json e la cartella NOM.sounds accanto all'OAR (o al file di --output); il GLB non viene toccato","py.oar2glb.help.no_doors":"non scrivere le porte dell'OAR (file X.doors.json accanto al GLB)","py.oar2glb.rot_ecrites":"[rotazioni] {0} parte/i ruotano nella pagina (AngularVelocity); {1} escluse (fisiche o in movimento), {2} senza nodo nel GLB","py.oar2glb.anim_cont":"[animazioni] {0} parte/i con animazione di texture continua (scorrimento, rotazione, zoom: {1} faccia/e) riprodotte dalla pagina; {2} senza nodo nel GLB; {3} faccia/e con trasformazione di texture propria (scostamento approssimato)","py.oar2glb.fantomes":"[fantasma] {0} parte/i fantasma attraversabili nella pagina; {1} senza nodo nel GLB","py.oar2glb.souples":"[flessibili] {0} parte/i flessibile/i: parametri scritti sul loro nodo (attraversabili); {1} senza nodo nel GLB","py.oar2glb.textes":"[testi] {0} testo/i fluttuante/i mostrati dalla pagina, di cui {1} su un prim invisibile; {2} trasparente/i tralasciato/i","py.oar2glb.kfm_ecrits":"[movimenti] {0} oggetto/i con movimento programmato riprodotti dalla pagina (llSetKeyframedMotion); {1} lasciato/i fermo/i (arrestati nell'OAR, o che non tornano al punto di partenza), {2} illeggibile/i, {3} senza nodo nel GLB","py.oar2glb.ps_ecrites":"[particelle] {0} sorgente/i, {1} texture in PNG, {2} texture assenti o illeggibili (texture predefinita): {3}","py.oar2glb.ps_illisibles":"[particelle] {0} sistema/i illeggibile/i ignorato/i (nemmeno il viewer li mostra)","py.oar2glb.ps_aucune":"[particelle] nessun sistema di particelle in questo OAR","py.oar2glb.erreur_particles_only_seul":"[ERRORE] --particles-only non si combina con --tex-only, --terrain-only né --diag (solo con --lights-only)","py.oar2glb.erreur_ps_lights_output":"[ERRORE] --output vale solo con una delle due: --lights-only o --particles-only","py.oar2glb.help.particles_only":"invece di convertire l'OAR: rilegge solo i suoi sistemi di particelle (senza convoar) e riscrive NOM.particles.json e la cartella NOM.particles (texture) accanto all'OAR (o con il nome di --output); il GLB non viene toccato; si combina con --lights-only","py.oar2glb.help.no_particles":"non scrivere i sistemi di particelle dell'OAR (file X.particles.json e cartella X.particles accanto al GLB)","py.oar2glb.ne_rien_modifier_lister_les_objets":"non modificare nulla: elencare gli oggetti dell'OAR, il loro skin e il nodo GLB corrispondente, poi le prim che illuminano (luci e proiettori)","py.oar2glb.node_0_nom_1_r_extras":"       node {0}: nome={1!r} extras={2} chiavi={3}","py.oar2glb.non_pas_un_mesh":"no (non è una mesh)","py.oar2glb.nud":"nodo","py.oar2glb.nud_0_1_2_echelle_du":"nodo {0} '{1}' [{2}]; scala del nodo {3}","py.oar2glb.nud_introuvable":"nodo non trovato","py.oar2glb.nud_terrain_sans_min_max_d":"nodo «Terrain» senza min/max dell'accessor: copertura sconosciuta, invariato (--terrain yes per forzare)","py.oar2glb.oar2glb_0":"[oar2glb] {0}","py.oar2glb.oar2glb_0_2":"oar2glb {0}","py.oar2glb.oar_0_illisible_1":"[OAR] {0} illeggibile ({1})","py.oar2glb.car_xml_retires":"[OAR] {0} oggetto/i: caratteri non ammessi in XML (come &#x1;) rimossi prima della lettura","py.oar2glb.oar_0_objets_de_1_a":"[OAR] {0} oggetti da {1} a {2}  (X, Y, Z OpenSim, Z = altezza)","py.oar2glb.oar_region_0_g_x_1":"[OAR] regione {0:g} x {1:g} m","py.oar2glb.ok_0_1_1f_mo_2":"[OK] {0}  ({1:.1f} MB, {2} mesh, {3} texture, {4} oggetto/i fuori regione rimosso/i)","py.oar2glb.pas_de_glb_correspondance_non_evaluee":"nessun GLB: corrispondenza non valutata (--glb)","py.oar2glb.pas_de_nud_terrain_de_convoar":"nessun nodo «Terrain» di convoar: invariato (--terrain yes per aggiungere comunque le patch)","py.oar2glb.pbr_materiau_absent_0":"[PBR] {0} materiale/i citato/i da prim ma assente/i dall'OAR: facce lasciate come le ha fatte convoar","py.oar2glb.pbr_pillow_absent":"[PBR] Pillow è assente: i materiali PBR vengono applicati senza le loro texture (pip install pillow per averle).","py.oar2glb.pbr_resume_0_1_2_3":"[PBR] {0} prim con materiale PBR, {1} materiale/i, {2} texture, {3} byte aggiunti","py.oar2glb.pbr_sans_noeud_0":"[PBR] {0} prim PBR senza nodo nel GLB: ignorata/e","py.oar2glb.pbr_textures_absentes_0":"[PBR] {0} texture dei materiali assente/i dall'OAR o illeggibile/i: superfici senza questa texture","py.oar2glb.reencoder_les_textures_j2k_avant_convoar":"ricodificare le texture J2K prima di convoar","py.oar2glb.reperes_0_mat_s_rouge_s":"[segnalini] {0} palo/i rosso/i da 15 m aggiunto/i, uno per animale posato","py.oar2glb.rigge_0_1_ignore":"[con rig] '{0}': {1}, ignorato","py.oar2glb.rigge_0_1_morceau_x_echelle":"[con rig] '{0}': {1} pezzo/i, scala della prim {2}, {3:.2f} x {4:.2f} x {5:.2f} m (lung. x larg. x alt.), centrato in ({6:.1f}, {7:.1f}), piedi a {8:.2f} m ({9})","py.oar2glb.rigge_0_1_non_corrige":"[con rig] '{0}': {1}, non corretto","py.oar2glb.rigge_0_1_nud_glb_introuvable":"[con rig] '{0}' ({1}): nodo GLB non trovato, non corretto (vedi --diag)","py.oar2glb.rigge_0_reconstruit_depuis_l_oar":"[con rig] '{0}' ricostruito dall'OAR: {1} faccia/e, {2} vertici, {3} triangoli (convoar: {4} primitiva/e, {5} vertici), scala della prim ignorata {6}, scala di bind_shape {7}","py.oar2glb.rigge_0_taille_obtenue_1_2f":"[con rig] '{0}': dimensione ottenuta {1:.2f} x {2:.2f} x {3:.2f} m inverosimile (fuori da {4:g} a {5:g} m), lasciato come l'ha prodotto convoar","py.oar2glb.sans_bind_shape_matrix":"senza bind_shape_matrix","py.oar2glb.sans_extension":"(senza estensione)","py.oar2glb.sans_textureentry":"senza TextureEntry","py.oar2glb.sommets_du_glb_axes_opensim_x":"      vertici del GLB (assi OpenSim x, y, z): da {0} a {1} ovvero {2} m, {3} vertici","py.oar2glb.sommets_du_glb_illisibles_0":"      vertici del GLB illeggibili ({0})","py.oar2glb.terrain_0":"[terreno] {0}","py.oar2glb.terrain_0_doublon_maillage":"[terreno] {0} nodo/i «Terrain» di convoar avevano ancora la loro mesh sopra le patch (suolo rigato): mesh rimossa","py.oar2glb.terrain_0_nud_s_terrain_de":"[terreno] {0} nodo/i «Terrain» di convoar rimosso/i dalla scena","py.oar2glb.terrain_0_nud_s_terrain_retire":"[terreno] {0} nodo/i «Terrain» rimosso/i dalla scena (i loro dati restano nel GLB, inutilizzati); {1:.1f} MB letti, a blocchi di al massimo {2} KB","py.oar2glb.terrain_attention_carte_de_0_x":"[terreno] attenzione: mappa di {0} x {1} campioni per una regione di {2:g} x {3:g} m","py.oar2glb.terrain_aucun_fichier_ecrit":"[terreno] nessun file scritto","py.oar2glb.terrain_carte_0_x_1_echantillons":"[terreno] mappa {0} x {1} campioni (1 m); livello dell'acqua {2:g} m ({3}); {4} patch da {5} m; {6} vertici; {7:.1f} MB aggiunti; {8:.1f} s","py.oar2glb.terrain_cet_oar_n_a_pas":"[terreno] questo OAR non ha mappa delle altezze (terrains/*.r32): terreno non generato, nulla viene modificato","py.oar2glb.terrain_complet_depuis_la_carte_de":"terreno completo dalla mappa delle altezze: auto = sostituisce il terreno di convoar se copre meno della mappa (predefinito), yes = sempre, no = mai","py.oar2glb.terrain_de_convoar_complet_couvre_0":"terreno di convoar completo (copre il {0:.1f} % della mappa): invariato","py.oar2glb.terrain_de_convoar_incomplet_couvre_0":"terreno di convoar incompleto (copre il {0:.1f} % della mappa)","py.oar2glb.terrain_desactive_terrain_non":"[terreno] disattivato (--terrain no)","py.oar2glb.tex_recompressees":"[texture] {0} su {1} ricompressa/e in JPEG qualità {2}: {3:.1f} MB -> {4:.1f} MB","py.oar2glb.tex_reduites":"[texture] {0} su {1} ridotta/e a un lato di al massimo {2} pixel: {3:.1f} MB -> {4:.1f} MB (JPEG qualità {5})","py.oar2glb.tex_reduites_recompressees":"[texture] {0} su {1} modificata/e (lato di al massimo {2} pixel, JPEG qualità {3}): {4:.1f} MB -> {5:.1f} MB","py.oar2glb.tex_seul_bilan":"[texture] {0} su {1} modificata/e: {2:.1f} MB -> {3:.1f} MB; GLB: {4:.1f} MB -> {5:.1f} MB ({6:.0f} s)","py.oar2glb.tex_seul_progres":"[texture] {0} / {1} immagini esaminate","py.oar2glb.tex_seul_rien":"[texture] niente da modificare con questi valori (nessuna texture ordinaria più grande del limite, nessuna che si alleggerisca): nessun file scritto","py.oar2glb.tex_tableau":"[texture] {0} texture ordinarie, {1:.1f} MB (lato maggiore: {2} px), dimensioni originali:","py.oar2glb.tex_tranche_derniere":"più di {0} px","py.oar2glb.tex_tranche_inconnue":"dimensione non letta","py.oar2glb.tex_tranche_ligne":"    {0}: {1} texture, {2:.1f} MB","py.oar2glb.tex_tranche_milieu":"da {0} a {1} px","py.oar2glb.tex_tranche_premiere":"fino a {0} px","py.oar2glb.texture_0_alpha_1_2f":"texture {0} alfa {1:.2f}","py.oar2glb.textures_0_1_2_3_0f":"[texture] {0}/{1} ({2} %) - {3:.0f} s","py.oar2glb.textures_0_reencodees_1_illisibles_remplacee":"[texture] {0} ricodificate, {1} illeggibili sostituite da un grigio neutro","py.oar2glb.textures_0_sculpt_maps_laissees_intactes":"[texture] {0} sculpt map lasciate intatte","py.oar2glb.textures_0_textures_a_reencoder_sur":"[texture] {0} texture da ricodificare su {1} core ({2:.0f} s)","py.oar2glb.textures_ecriture_de_0":"[texture] scrittura di {0}...","py.oar2glb.textures_lecture_de_0":"[texture] lettura di {0}...","py.oar2glb.translation_bind_shape_0":" ; traslazione bind_shape {0}","py.oar2glb.type_llsd_inconnu_0_r":"tipo LLSD sconosciuto {0!r}","py.oar2glb.unknown":"sconosciuto","py.oar2glb.unreadable":"illeggibile","py.oar2glb.uuid_du_mesh":"UUID della mesh","py.oar2glb.uuid_du_prim":"UUID della prim","py.oar2glb.var_region_0_objet_s_replace":"[var-region] {0} oggetto/i riposizionato/i nella loro vera posizione, {1} riconosciuto/i, {2} non riconosciuto/i","py.oar2glb.help.copyright":"avviso di diritti scritto nel GLB (campo asset.copyright di glTF, invisibile al visitatore); segue il file se viene copiato e serve come prova d'origine, senza impedire nulla. Esempio: --copyright \"© Nome del creatore 2026, tutti i diritti riservati\". Ripreso automaticamente da glb2tiles.py in ogni tessera","py.oar2glb.sculpt_v_0_mesh_es":"[sculpt] {0} mesh sculpt: coordinata v invertita nel riferimento della loro texture (convoar la scrive al contrario; alberi, palme ed erba ora dritti)","py.oar2glb.sculpt_v_ignore_0_1":"[sculpt] mesh {0} lasciata invariata: {1}","py.oar2glb.sculpt_refaits_0":"[sculpt] {0} mesh scolpita/e rifatta/e come il viewer (forma e texture lette nella loro mappa)","py.oar2glb.sculpt_forme_0":"[sculpt] mesh {0}: la forma letta nella mappa non sta nel riquadro di convoar, forma di convoar mantenuta","py.oar2glb.sculpt_v_partage_0":"[sculpt] mesh {0} condivisa con un prim non sculpt: lasciata invariata","py.oar2glb.sculpt_v_mixte_0":"[sculpt] mesh {0} lasciata invariata: trasformazione della texture illeggibile, o diversa tra i prim che la condividono"}}''')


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


VERSION = "1.17.40 (02/01/2027)"      # remplacé par build.py (fichier VERSION) dans dist/oar2glb.py
MARK = "253050ab"      # empreinte du fichier fabriqué, inscrite par build.py ; reste telle quelle depuis tools/


def version_tag():
    """version, suivie de l'empreinte du fichier quand build.py l'a inscrite"""
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)
CONVOAR_URL = "https://github.com/Misterblue/convoar/tree/master/dist"


def verifier_convoar(argv):
    """1.15.82 : --check-convoar : le convoar.exe qui serait utilisé (--convoar CHEMIN ou --convoar=CHEMIN, sinon default_convoar) et s'il existe ;
    rien n'est converti ni écrit (pas de journal : une conversion en cours dans le même dossier garde le sien). Code 0 s'il existe, 1 sinon."""
    chemin = None
    for k, x in enumerate(argv):
        if x == "--convoar" and k + 1 < len(argv):
            chemin = argv[k + 1]
        elif x.startswith("--convoar="):
            chemin = x.split("=", 1)[1]
    chemin = chemin or default_convoar()
    if Path(chemin).exists():
        print(_tr("py.oar2glb.convoar_trouve_0", chemin))
        return 0
    print(_tr("py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar", chemin, CONVOAR_URL))
    return 1


def default_convoar():
    """convoar.exe quand --convoar n'est pas donné : variable CONVOAR, sinon convoar du PATH, sinon convoar\\convoar.exe (copie fournie dans dist\\ du dépôt)
    ou convoar.exe à côté de oar2glb.py ; si aucun n'existe, c'est convoar\\convoar.exe qui est cité dans le message d'erreur"""
    if os.environ.get("CONVOAR"):
        return os.environ["CONVOAR"]
    trouve = shutil.which("convoar")
    if trouve:
        return trouve
    ici = Path(__file__).resolve().parent
    for p in (ici / "convoar" / "convoar.exe", ici / "convoar.exe"):
        if p.exists():
            return str(p)
    return str(ici / "convoar" / "convoar.exe")

LAUNCHER_CS = r"""
using System; using System.Globalization; using System.IO; using System.Threading;
class ConvoarInvariant {
  static int Main(string[] a) {
    CultureInfo c = CultureInfo.InvariantCulture;
    CultureInfo.DefaultThreadCurrentCulture = c; CultureInfo.DefaultThreadCurrentUICulture = c;
    Thread.CurrentThread.CurrentCulture = c; Thread.CurrentThread.CurrentUICulture = c;
    return AppDomain.CurrentDomain.ExecuteAssembly(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "convoar.exe"), a);
  }
}
"""


# ---------- 1. réencodage des textures ----------
def reencode_one(data):
    # décode une texture J2K et la réencode proprement ; None si illisible (laissée telle quelle)
    from PIL import Image
    try:
        im = Image.open(io.BytesIO(data)); im.load()
        if im.mode not in ("L", "LA", "RGB", "RGBA"):
            im = im.convert("RGBA")
        n = max(1, min(6, int(math.log2(max(1, min(im.size)))) + 1))
        buf = io.BytesIO()
        im.save(buf, "JPEG2000", num_resolutions=n, no_jp2=True)   # codestream J2C brut, comme les assets OpenSim
        return buf.getvalue()
    except Exception:
        return None


def neutral_texture():
    # petit J2K gris, même format que reencode_one : remplace une texture que Pillow ne sait pas lire
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (4, 4), (128, 128, 128)).save(buf, "JPEG2000", num_resolutions=3, no_jp2=True)
    return buf.getvalue()


REENC_BATCH = 512      # textures envoyées aux workers par lot : borne la mémoire (ex.map sur tout enverrait tout d'un coup)


def reencode_oar(src, dst):
    try:
        import PIL  # noqa: F401
    except ImportError:
        sys.exit(_tr("py.oar2glb.erreur_reencode_demande_pillow_absent_de", sys.executable, sys.executable))
    import time
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time()
    print(_tr("py.oar2glb.textures_lecture_de_0", src.name))
    members = []
    with tarfile.open(src, "r:*") as tin:
        for m in tin:
            f = tin.extractfile(m) if m.isfile() else None
            members.append((m, f.read() if f else None))
    sculpts = set()
    for m, d in members:
        if d is not None and m.name.startswith("objects/") and m.name.endswith(".xml"):
            sculpts.update(re.findall(r"<SculptTexture>\s*(?:<(?:UUID|Guid)>)?\s*([0-9a-fA-F-]{36})", d.decode("utf-8", "replace")))
    sculpts = {u.lower() for u in sculpts}
    idx = [i for i, (m, d) in enumerate(members)
           if d is not None and m.name.startswith("assets/") and m.name.endswith("_texture.jp2")
           and m.name[7:43].lower() not in sculpts]
    print(_tr("py.oar2glb.textures_0_sculpt_maps_laissees_intactes", len(sculpts)))
    workers = max(1, min(8, (os.cpu_count() or 2) - 1))   # 8 au plus : chaque worker garde ses textures décodées en mémoire
    print(_tr("py.oar2glb.textures_0_textures_a_reencoder_sur", len(idx), workers, time.time() - t0))
    ok = bad = k = 0
    grey, illisibles = neutral_texture(), []
    step = max(1, len(idx) // 20)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for b in range(0, len(idx), REENC_BATCH):
            sub = idx[b:b + REENC_BATCH]
            for i, res in zip(sub, ex.map(reencode_one, [members[i][1] for i in sub], chunksize=8)):
                k += 1
                m, _ = members[i]
                if res is None:      # illisible pour Pillow : le décodeur de convoar peut planter dessus, on met un gris neutre
                    bad += 1
                    illisibles.append(m.name)
                    res = grey
                else:
                    ok += 1
                m.size = len(res)
                members[i] = (m, res)
                if k % step == 0 or k == len(idx):
                    print(_tr("py.oar2glb.textures_0_1_2_3_0f", k, len(idx), 100 * k // len(idx), time.time() - t0), flush=True)
    print(_tr("py.oar2glb.textures_ecriture_de_0", dst.name))
    with tarfile.open(dst, "w:gz", compresslevel=1) as tout:
        for m, d in members:
            tout.addfile(m, io.BytesIO(d) if d is not None else None)
    liste = dst.with_name(dst.stem + "-illisibles.txt")
    if illisibles:
        liste.write_text("\n".join(illisibles) + "\n", encoding="utf-8")
    print(_tr("py.oar2glb.textures_0_reencodees_1_illisibles_remplacee", ok, bad)
          + (_tr("py.oar2glb.list_paren", liste.name) if illisibles else "") + f" - {time.time() - t0:.0f} s")


# ---------- lecture de l'OAR : objets, blocs skin des meshes, terrain ----------
# Textures « invisibles » standard (SL/OpenSim) : « Transparent » du sélecteur et IMG_INVISIBLE (invisiprim)
INVISIBLE_TEX = {"8dcd4a48-2d37-4909-9f78-f7a9eb4ef903", "3a367d1c-bef1-6d43-7595-e88c1e3aadb3"}
UUID_RX = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def llsd_bin(d, p=0):
    # LLSD binaire (en-têtes et blocs des .llmesh) -> (valeur, position suivante)
    t = d[p:p + 1]
    p += 1
    if t == b"{":
        n = struct.unpack_from(">I", d, p)[0]
        p += 4
        out = {}
        for _ in range(n):
            if d[p:p + 1] != b"k":
                raise ValueError(_tr("py.oar2glb.cle_llsd_attendue"))
            ln = struct.unpack_from(">I", d, p + 1)[0]
            key = d[p + 5:p + 5 + ln].decode("utf-8", "replace")
            out[key], p = llsd_bin(d, p + 5 + ln)
        if d[p:p + 1] != b"}":
            raise ValueError(_tr("py.oar2glb.fin_de_table_llsd_attendue"))
        return out, p + 1
    if t == b"[":
        n = struct.unpack_from(">I", d, p)[0]
        p += 4
        out = []
        for _ in range(n):
            v, p = llsd_bin(d, p)
            out.append(v)
        if d[p:p + 1] != b"]":
            raise ValueError(_tr("py.oar2glb.fin_de_tableau_llsd_attendue"))
        return out, p + 1
    if t == b"!":
        return None, p
    if t == b"1":
        return True, p
    if t == b"0":
        return False, p
    if t == b"i":
        return struct.unpack_from(">i", d, p)[0], p + 4
    if t == b"r":
        return struct.unpack_from(">d", d, p)[0], p + 8
    if t == b"d":
        return struct.unpack_from(">d", d, p)[0], p + 8
    if t == b"u":
        return d[p:p + 16], p + 16
    if t in (b"s", b"l", b"b"):
        ln = struct.unpack_from(">I", d, p)[0]
        v = d[p + 4:p + 4 + ln]
        return (v if t == b"b" else v.decode("utf-8", "replace")), p + 4 + ln
    raise ValueError(_tr("py.oar2glb.type_llsd_inconnu_0_r", t))


def llmesh_skin(data):
    # (skin, erreur) : skin = dict du bloc skin (zlib + LLSD), None si le mesh n'en a pas
    try:
        start = data.find(b"\n") + 1 if data[:2] == b"<?" else 0
        hdr, end = llsd_bin(data, start)
        sk = hdr.get("skin")
        if not isinstance(sk, dict) or not sk.get("size"):
            return None, None
        off, size = int(sk.get("offset", 0)), int(sk["size"])
        for base in (end, end + 1):     # les décalages partent de la fin de l'en-tête (un \n éventuel)
            try:
                skin, _ = llsd_bin(zlib.decompress(data[base + off:base + off + size]), 0)
                if isinstance(skin, dict):
                    return skin, None
            except Exception:
                continue
        return None, _tr("py.oar2glb.bloc_skin_present_mais_illisible")
    except Exception as e:
        return None, _tr("py.oar2glb.en_tete_du_mesh_illisible_0", e)


def llmesh_domains(data, n=256):
    # domaines de position (min, max) des premiers sous-maillages du plus haut niveau de détail ; [] si illisible
    try:
        start = data.find(b"\n") + 1 if data[:2] == b"<?" else 0
        hdr, end = llsd_bin(data, start)
        hl = hdr.get("high_lod")
        if not isinstance(hl, dict) or not hl.get("size"):
            return []
        for base in (end, end + 1):
            try:
                subs, _ = llsd_bin(zlib.decompress(data[base + int(hl.get("offset", 0)):base + int(hl.get("offset", 0)) + int(hl["size"])]), 0)
                out = []
                for sm in subs[:n]:
                    d = sm.get("PositionDomain") or {}
                    if "Min" in d and "Max" in d:
                        out.append((d["Min"], d["Max"]))
                return out
            except Exception:
                continue
    except Exception:
        pass
    return []


def llmesh_geometry(data, lod="high_lod"):
    # géométrie du plus haut niveau de détail d'un .llmesh : liste (une entrée par face, None si vide) de
    # {"pos": [(x, y, z)], "nor": [...] ou None, "uv": [(u, v)] ou None, "tri": [indices]} ; None si illisible
    import array
    try:
        start = data.find(b"\n") + 1 if data[:2] == b"<?" else 0
        hdr, end = llsd_bin(data, start)
        blk = hdr.get(lod)
        if not isinstance(blk, dict) or not blk.get("size"):
            return None
        off, size = int(blk.get("offset", 0)), int(blk["size"])
        subs = None
        for base in (end, end + 1):
            try:
                subs, _ = llsd_bin(zlib.decompress(data[base + off:base + off + size]), 0)
                break
            except Exception:
                continue
        if not isinstance(subs, list):
            return None

        def u16(b):
            a = array.array("H")
            a.frombytes(bytes(b[:len(b) // 2 * 2]))
            if sys.byteorder == "big":
                a.byteswap()
            return a
        out = []
        for sm in subs:
            if not isinstance(sm, dict) or sm.get("NoGeometry") or not sm.get("Position") or not sm.get("TriangleList"):
                out.append(None)
                continue
            d = sm.get("PositionDomain") or {}
            mn, mx = d.get("Min", [-0.5] * 3), d.get("Max", [0.5] * 3)
            a = u16(sm["Position"])
            n = len(a) // 3
            pos = [tuple(mn[k] + a[3 * i + k] / 65535.0 * (mx[k] - mn[k]) for k in range(3)) for i in range(n)]
            nor = None
            if sm.get("Normal"):
                b = u16(sm["Normal"])
                if len(b) >= 3 * n:
                    nor = [tuple(b[3 * i + k] / 65535.0 * 2.0 - 1.0 for k in range(3)) for i in range(n)]
            uv = None
            if sm.get("TexCoord0"):
                t = u16(sm["TexCoord0"])
                td = sm.get("TexCoord0Domain") or {}
                tmn, tmx = td.get("Min", [0.0, 0.0]), td.get("Max", [1.0, 1.0])
                if len(t) >= 2 * n:
                    uv = [tuple(tmn[k] + t[2 * i + k] / 65535.0 * (tmx[k] - tmn[k]) for k in range(2)) for i in range(n)]
            tri = list(u16(sm["TriangleList"]))
            tri = tri[:len(tri) // 3 * 3]
            out.append({"pos": pos, "nor": nor, "uv": uv, "tri": tri})
        return out
    except Exception:
        return None


def bind_shape(skin):
    m = skin.get("bind_shape_matrix") if skin else None
    if isinstance(m, list) and len(m) == 16 and all(isinstance(v, (int, float)) for v in m):
        return [float(v) for v in m]
    return None


def parse_texture_entry(b64):
    # TextureEntry OpenSim -> ({face: texture UUID}, {face: alpha 0..255}), clé None = face par défaut
    try:
        d = base64.b64decode(b64)
    except Exception:
        return None
    p = 0

    def faces():
        nonlocal p
        if p >= len(d):
            return None
        bits = 0
        while True:
            b = d[p]
            bits = (bits << 7) | (b & 0x7F)
            p += 1
            if not b & 0x80 or p >= len(d):
                break
        return [f for f in range(32) if bits >> f & 1] if bits else None

    def section(size, conv):
        nonlocal p
        out = {}
        if p + size > len(d):
            raise ValueError
        out[None] = conv(d[p:p + size])
        p += size
        while True:
            fs = faces()
            if fs is None:
                break
            if p + size > len(d):
                raise ValueError
            v = conv(d[p:p + size])
            p += size
            for f in fs:
                out[f] = v
        return out
    try:
        tex = section(16, lambda s: str(uuid.UUID(bytes=bytes(s))))
        col = section(4, lambda s: 255 - s[3])      # couleur stockée inversée : alpha = 255 - octet
        return tex, col
    except Exception:
        return None


UVT_NEUTRE = (1.0, 1.0, 0.0, 0.0, 0.0)     # 1.15.77 : prim sans TextureEntry : aucune transformation de texture


def te_uv_face0(b64):
    return te_uv_face(b64, 0)


def te_uv_face(b64, face=0):
    # 1.15.77 : transformation de texture de la face 0 (une prim sculptee n'a qu'une face) : (repeatU, repeatV, offsetU, offsetV, rotation en radians),
    # 1.15.221 : face au choix (animations de texture : toutes les faces d'une prim),
    # ou None si le TextureEntry ne se lit pas. Sections et formats de libopenmetaverse (TextureEntry.FromBytes, Helpers.TEOffsetFloat et TERotationFloat) :
    # texture (16 octets), couleur (4), repeatU (float), repeatV (float), offsetU et offsetV (int16 / 32767), rotation (uint16 / 32768 x 2 pi) ;
    # chaque section : valeur par defaut puis surcharges par groupe de faces (champ de bits de 7 bits par octet).
    try:
        d = base64.b64decode(b64)
    except Exception:
        return None
    p = 0

    def faces():
        nonlocal p
        if p >= len(d):
            return None
        bits = 0
        while True:
            b = d[p]
            bits = (bits << 7) | (b & 0x7F)
            p += 1
            if not b & 0x80 or p >= len(d):
                break
        return bits or None

    def section(size, conv):
        nonlocal p
        if p + size > len(d):
            raise ValueError
        v = conv(d[p:p + size])
        p += size
        while True:
            fs = faces()
            if fs is None:
                break
            if p + size > len(d):
                raise ValueError
            if fs >> face & 1:
                v = conv(d[p:p + size])
            p += size
        return v
    try:
        section(16, bytes)
        section(4, bytes)
        ru = section(4, lambda s: struct.unpack("<f", s)[0])
        rv = section(4, lambda s: struct.unpack("<f", s)[0])
        ou = section(2, lambda s: struct.unpack("<h", s)[0] / 32767.0)
        ov = section(2, lambda s: struct.unpack("<h", s)[0] / 32767.0)
        rot = section(2, lambda s: (s[0] | s[1] << 8) / 32768.0 * 2 * math.pi)
    except Exception:
        return None
    if not all(math.isfinite(x) for x in (ru, rv)):
        return None
    return (ru, rv, ou, ov, rot)


def te_faces_lumineuses(b64, fullbright_seul=False):
    # 1.15.88 : faces (0 a 8) marquees fullbright (bit 0x20 de l'octet de materiau) ou glow (octet non nul) dans le TextureEntry : [] si aucune, None s'il ne se lit pas.
    # 1.15.100 : fullbright_seul : faces fullbright seulement (un glow sans fullbright reste eclaire par la scene dans OpenSim)
    # Sections (libopenmetaverse, TextureEntry.FromBytes) : texture (16 octets), couleur (4), repeatU (4), repeatV (4), offsetU (2), offsetV (2), rotation (2),
    # materiau (1 : bump, shiny, fullbright 0x20), media (1), glow (1) ; chacune : valeur par defaut puis surcharges par groupe de faces (champ de bits de 7 bits par octet).
    try:
        d = base64.b64decode(b64)
    except Exception:
        return None
    p = 0

    def faces():
        nonlocal p
        if p >= len(d):
            return None
        bits = 0
        while True:
            b = d[p]
            bits = (bits << 7) | (b & 0x7F)
            p += 1
            if not b & 0x80 or p >= len(d):
                break
        return bits or None

    def section(size):
        nonlocal p
        if p + size > len(d):
            raise ValueError
        v = [d[p:p + size]] * 9
        p += size
        while True:
            fs = faces()
            if fs is None:
                break
            if p + size > len(d):
                raise ValueError
            for f in range(9):
                if fs >> f & 1:
                    v[f] = d[p:p + size]
            p += size
        return v
    try:
        for taille in (16, 4, 4, 4, 2, 2, 2):
            section(taille)
        mat = section(1)
        section(1)
        glow = section(1)
    except Exception:
        return None
    return [f for f in range(9) if mat[f][0] & 0x20 or (glow[f][0] and not fullbright_seul)]


def part_invisible(tex_entry):
    # vrai si CHAQUE face (0..31) est entièrement transparente ou porte une texture invisible standard
    if not tex_entry:
        return False
    tex, col = tex_entry
    for f in range(32):
        t = tex.get(f, tex[None])
        a = col.get(f, col[None])
        if not (a == 0 or t.lower() in INVISIBLE_TEX):
            return False
    return True


def tex_summary(tex_entry):
    if not tex_entry:
        return _tr("py.oar2glb.sans_textureentry")
    tex, col = tex_entry
    n = len({f for f in list(tex) + list(col) if f is not None})
    return _tr("py.oar2glb.texture_0_alpha_1_2f", tex[None][:8], col[None] / 255) + (_tr("py.oar2glb.0_face_s_a_part", n) if n else "")


def _txt(el, path):
    e = el.find(path)
    return (e.text or "").strip() if e is not None and e.text else ""


def _vec(el, path, keys="XYZ"):
    e = el.find(path)
    if e is None:
        return None
    try:
        return [float(_txt(e, k)) for k in keys]
    except ValueError:
        return None


# ---------- PBR (matériaux glTF d'OpenSim 0.9.3) ----------
# Formats lus dans le code d'OpenSim (PrimitiveBaseShape.cs, SceneObjectSerializer.cs, ArchiveConstants.cs) et vérifiés sur un OAR réel :
#  - paramètre supplémentaire 0x80 de la prim (<ExtraParams>) : un matériau PBR (UUID) par face ;
#  - assets/UUID_prmat.dat : le matériau (en-tête LLSD binaire autour d'un glTF 2.0 en texte) ;
#  - <MatOvrd> : surcharges par face (LLSD « notation »).
PBR_TEX_MAX = 512        # côté maximal des textures PBR, en pixels (--pbr-size) ; 0 = taille d'origine
TEX_QUALITE = 85         # qualité JPEG des textures ordinaires réduites (--tex-quality)
PBR_AM = {0: "OPAQUE", 1: "BLEND", 2: "MASK"}
PBR_NUL = "00000000-0000-0000-0000-000000000000"
PBR_EFFACE = "ffffffff-ffff-ffff-ffff-ffffffffffff"
# matériau par défaut d'OpenSim (Constants.DefaultMaterial) : jamais écrit dans l'OAR ; les prims qui le citent n'ont que leurs surcharges
# (<MatOvrd>). Valeurs du viewer Second Life (LLGLTFMaterial) : blanc, métal 1, rugosité 1, comme le glTF sans aucun champ.
PBR_DEFAUT = "968cbad0-4dad-d64e-71b5-72bf13ad051a"
PBR_VIERGE = {"asset": {"version": "2.0"}, "materials": [{}]}


def pbr_extra_params(d):
    # 1 octet = nombre de paramètres ; par paramètre : type (2 octets), taille (4 octets), données ;
    # données du type 0x80 : 1 octet = nombre d'entrées, puis par entrée 1 octet de face et 16 octets d'UUID -> [(face, UUID)]
    out = []
    try:
        i = 1
        for _ in range(d[0]):
            typ, taille = struct.unpack_from("<Hi", d, i)
            debut = i + 6
            if taille < 0 or debut + taille > len(d):
                break
            if typ == 0x80 and taille > 17:
                n = d[debut]
                if taille >= 1 + 17 * n:
                    for k in range(n):
                        q = debut + 1 + 17 * k
                        out.append((d[q], str(uuid.UUID(bytes=bytes(d[q + 1:q + 17])))))
            i = debut + taille
    except Exception:
        pass
    return out


# ---------- lumières (relevé de --diag, 1.15.75) ----------
# Formats lus dans le code d'OpenSim (SceneObjectSerializer.cs ; PrimitiveBaseShape.cs, ReadLightData et ReadProjectionData) :
#  - lumière : <Shape><LightEntry>true</LightEntry> avec LightColorR/G/B, LightIntensity, LightRadius, LightFalloff, LightCutoff (texte) ;
#    sans <LightEntry> : paramètre supplémentaire 0x20 (16 octets : rouge, vert, bleu, intensité en octets, puis rayon, cutoff, falloff en float) ;
#  - projecteur : seulement le paramètre supplémentaire 0x40 (28 octets : UUID de la texture, puis FOV en radians, focus, ambiance en float).
def extra_param(d, typ):
    # données brutes du paramètre supplémentaire typ du bloc <ExtraParams> décodé, ou None
    try:
        i = 1
        for _ in range(d[0]):
            t, taille = struct.unpack_from("<Hi", d, i)
            debut = i + 6
            if taille < 0 or debut + taille > len(d):
                return None
            if t == typ:
                return bytes(d[debut:debut + taille])
            i = debut + taille
    except Exception:
        pass
    return None


def _flottant(sh, nom):
    try:
        return float(_txt(sh, nom).replace(",", "."))
    except ValueError:
        return None


def lumiere_partie(sh):
    # élément <Shape> -> {"color": [r, g, b] de 0 à 1, "intensity", "radius", "falloff", "cutoff", "proj": None ou {"tex", "fov", "focus", "amb"}} ;
    # None si la prim n'éclaire pas (un projecteur sans lumière allumée n'éclaire pas non plus)
    blob = None
    ep = _txt(sh, "ExtraParams")
    if ep:
        try:
            blob = base64.b64decode(ep)
        except Exception:
            blob = None
    le = _txt(sh, "LightEntry").lower()
    if le:
        if le != "true":
            return None
        v = [_flottant(sh, k) for k in ("LightColorR", "LightColorG", "LightColorB", "LightIntensity", "LightRadius", "LightFalloff", "LightCutoff")]
        if None in v:
            return None
        li = {"color": v[0:3], "intensity": v[3], "radius": v[4], "falloff": v[5], "cutoff": v[6]}
    else:
        r = extra_param(blob, 0x20) if blob else None
        if not r or len(r) < 16:
            return None
        rayon, cutoff, falloff = struct.unpack_from("<fff", r, 4)
        li = {"color": [r[0] / 255, r[1] / 255, r[2] / 255], "intensity": r[3] / 255, "radius": rayon, "falloff": falloff, "cutoff": cutoff}
    li["proj"] = None
    p = extra_param(blob, 0x40) if blob else None
    if p and len(p) >= 28:
        fov, focus, amb = struct.unpack_from("<fff", p, 16)
        li["proj"] = {"tex": str(uuid.UUID(bytes=p[:16])), "fov": fov, "focus": focus, "amb": amb}
    return li


def llsd_notation(s):
    # LLSD « notation » : {'rf':r0.2,'tex':[!,u<uuid>],'ti':[{'o':[r0,r0]}]} -> dict, liste, nombre, texte, UUID (texte), None
    n, p = len(s), [0]

    def blancs():
        while p[0] < n and s[p[0]] in " \t\r\n":
            p[0] += 1

    def texte(q):
        p[0] += 1
        out = []
        while p[0] < n and s[p[0]] != q:
            if s[p[0]] == "\\" and p[0] + 1 < n:
                p[0] += 1
            out.append(s[p[0]])
            p[0] += 1
        p[0] += 1
        return "".join(out)

    def nombre():
        m = re.compile(r"[-+0-9.eE]+").match(s, p[0])
        if not m:
            raise ValueError(s[p[0]:p[0] + 10])
        p[0] = m.end()
        return m.group(0)

    def valeur():
        blancs()
        c = s[p[0]]
        if c in "{[":
            fin = "}" if c == "{" else "]"
            p[0] += 1
            tab, out = c == "[", ([] if c == "[" else {})
            while True:
                blancs()
                if s[p[0]] == fin:
                    p[0] += 1
                    return out
                if s[p[0]] == ",":
                    p[0] += 1
                    continue
                v = valeur()
                if tab:
                    out.append(v)
                else:
                    blancs()
                    if s[p[0]] != ":":
                        raise ValueError(s[p[0]:p[0] + 10])
                    p[0] += 1
                    out[v] = valeur()
        if c in "'\"":
            return texte(c)
        if c == "!":
            p[0] += 1
            return None
        if c == "u":
            v = s[p[0] + 1:p[0] + 37].lower()
            p[0] += 37
            return v
        if c in "rRdD":
            p[0] += 1
            return float(nombre())
        if c in "iI":
            p[0] += 1
            return int(float(nombre()))
        m = re.compile(r"[A-Za-z]+").match(s, p[0])
        if m:
            p[0] = m.end()
            return m.group(0).lower() in ("t", "true", "1")
        return float(nombre())
    return valeur()


def pbr_matovrd(b64):
    # <MatOvrd> : base64 ; 1 octet = nombre d'entrées, puis par entrée : face (1 octet), longueur du texte (2 octets, poids faible
    # d'abord), texte LLSD notation -> {face: dict}
    out = {}
    try:
        d = base64.b64decode(b64)
        i = 1
        for _ in range(d[0]):
            ln = d[i + 1] | (d[i + 2] << 8)
            v = llsd_notation(d[i + 3:i + 3 + ln].decode("utf-8", "replace"))
            if isinstance(v, dict):
                out[d[i]] = v
            i += 3 + ln
    except Exception:
        pass
    return out


def pbr_nb_faces(sh):
    # nombre de faces d'OpenSim (SceneObjectPart.GetNumberOfSides) quand il est sûr : une sphère entière (profil demi-cercle, chemin
    # 32 ou 48, ni coupe, ni creux, ni biais, ni torsion) n'a qu'UNE face ; ailleurs None (pas de règle). libomv, lui, découpe une
    # petite calotte en seconde face : sans cette règle elle recevrait le matériau de la face 1 et ferait un disque à part.
    try:
        def num(k):
            return int(float(_txt(sh, k) or 0))
        if _txt(sh, "SculptEntry").lower() == "true" or (num("ProfileCurve") & 7) != 5 or num("PathCurve") not in (32, 48):
            return None
        if (num("PathBegin") > 0 or num("PathEnd") > 0 or num("PathSkew") != 0 or num("PathTwistBegin") != num("PathTwist")
                or num("ProfileBegin") > 0 or num("ProfileEnd") > 0 or num("ProfileHollow") > 0):
            return None
        return 1
    except ValueError:
        return None


def pbr_partie(sh):
    # élément <Shape> d'une partie -> {"faces": {face: UUID du matériau}, "ovr": {face: surcharges}, "nfaces": nombre de faces sûr ou None}
    # ou None
    ep = _txt(sh, "ExtraParams")
    if not ep:
        return None
    try:
        faces = dict(pbr_extra_params(base64.b64decode(ep)))
    except Exception:
        return None
    if not faces:
        return None
    mo = _txt(sh, "MatOvrd")
    return {"faces": faces, "ovr": pbr_matovrd(mo) if mo else {}, "nfaces": pbr_nb_faces(sh)}


def pbr_materiau(raw):
    # assets/*_prmat.dat : « <? LLSD/Binary ?> » puis une table LLSD dont la clé « data » est un glTF 2.0 (texte JSON)
    try:
        if raw[:2] == b"<?":
            raw = raw[raw.index(b"\n") + 1:]
        v, _ = llsd_bin(raw)
        x = v["data"]
        g = json.loads(x.decode("utf-8", "replace") if isinstance(x, bytes) else x)
        return g if g.get("materials") else None
    except Exception:
        return None


# 1.15.94 : caracteres interdits en XML 1.0 (controles hors tabulation, LF, CR ; demi-codets ; FFFE, FFFF), en reference (&#x1;) ou bruts.
# OpenSim les ecrit (souvent dans un texte de script ou une description) et les relit sans controle ; le lecteur XML de Python refuse le fichier entier.
_RE_CAR_XML = re.compile(rb"&#(?:[xX]([0-9a-fA-F]{1,8})|([0-9]{1,10}));|[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _car_xml_ok(c):
    return c in (9, 10, 13) or 0x20 <= c <= 0xD7FF or 0xE000 <= c <= 0xFFFD or 0x10000 <= c <= 0x10FFFF


def xml_caracteres_valides(octets):
    # octets XML sans ces caracteres (retires) ; rend l'objet d'origine s'il n'y en a aucun
    def f(m):
        if m.group(0)[:1] != b"&":
            return b""
        c = int(m.group(1), 16) if m.group(1) else int(m.group(2))
        return m.group(0) if _car_xml_ok(c) else b""
    r, n = _RE_CAR_XML.subn(f, octets)
    return octets if r == octets else r


# ---------- 1.15.231 : sons d'ambiance de l'OAR -> zones musique (X.sounds.json + dossier X.sounds) ----------
# Trois sources, par partie : (1) boites de Grey (script « Environmental Effects ») : une zone de jour et une de nuit, la boite est retiree du GLB ;
# (2) son en boucle inscrit dans la partie (SoundID, SoundFlags & 1) ; (3) script sans toucher ni capteur ni deplacement : llLoopSound au demarrage
# (boucle), ou llPlaySound / llTriggerSound sur minuterie (au hasard si le script tire au sort, silence estime d'apres llSetTimerEvent).
# Le reste (sons au toucher, portes, vehicules, poses) n'est pas converti : compte par nom de script dans le journal.
SONS_FORMAT = 1
SON_PORTEE_DEF = 20.0         # portee d'un son sans rayon inscrit (0 dans l'OAR)
SON_PORTEE_MAX = 30.0         # plafond : une seule zone musique joue a la fois, la plus proche ; au-dela, un feu couperait la musique d'une salle voisine
GREY_JOUR = {"americanoriole", "cardinal", "redtailedhawk", "robin", "songsparrow", "treeswallow", "locust"}
GREY_NUIT = {"greathornedowl", "wolfhowl", "cowcalf", "wildcat", "cricket"}
SON_INTERACTIF = re.compile(r"\b(?:touch_start|touch_end|touch|collision_start|collision|collision_end|land_collision_start|land_collision|sensor|no_sensor|money|control|run_time_permissions)\s*\(")
SON_MOUVEMENT = re.compile(r"\b(?:llSetPos|llSetRegionPos|llMoveToTarget|llApplyImpulse|llSetForce|llSetVehicleType|llSetKeyframedMotion|llSetStatus|llSitTarget|llLinkSitTarget|llStartAnimation|llRequestPermissions|llRezObject|llRezAtRoot|llSensorRepeat|llSensor|llVolumeDetect|osNpcCreate)\s*\(")
SON_BOUCLE = re.compile(r"\b(?:llLoopSound|llLoopSoundMaster|osLoopSound)\s*\(\s*(\"(?:[^\"\\\n]|\\.)*\"|[^,)]*)")
SON_JOUE = re.compile(r"\b(?:llPlaySound|llTriggerSound|llTriggerSoundLimited|osPlaySound|osTriggerSound)\s*\(")
SON_MINUTERIE = re.compile(r"\bllSetTimerEvent\s*\(\s*([0-9]+(?:\.[0-9]*)?)")
SON_PAUSE = re.compile(r"\bllSleep\s*\(\s*([^;]*)\)\s*;")
SON_SANS_FIN = re.compile(r"@\s*(\w+)\s*;.*\bjump\s+\1\s*;|\b(?:while|for)\s*\(\s*(?:TRUE|1|;\s*(?:TRUE|1)?\s*;)\s*\)", re.S)      # 1.17.40
SON_DUREE = 10.0              # un son de Second Life dure 10 s au plus : une pause plus courte est couverte par le son
SON_CHAINE = re.compile(r"\"((?:[^\"\\\n]|\\.){1,120})\"")
SON_COMMENTAIRE = re.compile(r"//[^\n]*|/\*.*?\*/", re.S)


def son_inscrit(el):
    # son en boucle inscrit dans la partie par un script (llLoopSound) : {"asset", "gain", "radius", "flags"} ou None
    u = (_txt(el, "SoundID/UUID") or _txt(el, "SoundID/Guid") or _txt(el, "SoundID")).lower()
    if not u or u == "00000000-0000-0000-0000-000000000000":
        return None
    def f(k):
        try:
            return float(_txt(el, k).replace(",", ".") or 0)
        except ValueError:
            return 0.0
    return {"asset": u, "gain": f("SoundGain"), "radius": f("SoundRadius"), "flags": int(f("SoundFlags"))}


def inventaire_partie(el):
    # inventaire de la partie : [(nom, asset, type)] (type OpenSim : 1 son, 10 script)
    out = []
    for it in el.iter("TaskInventoryItem"):
        a = (_txt(it, "AssetID/UUID") or _txt(it, "AssetID/Guid") or _txt(it, "AssetID")).lower()
        try:
            ty = int(float(_txt(it, "Type") or -1))
        except ValueError:
            ty = -1
        out.append((_txt(it, "Name"), a, ty))
    return out


def _son_cle(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def son_fichier(nom):
    # nom de fichier sur : lettres, chiffres, espaces, - et _ (le reste devient _), 60 caracteres au plus
    n = re.sub(r"[^\w \-]+", "_", nom or "", flags=re.UNICODE).strip(" ._")[:60]
    return n or "son"


COTE = 1100.0          # 1.16.15 : un objet pose jusqu'a cette distance (m) du bord de la region est garde (decor d'horizon, ancienne mega-region dont l'OAR annonce 256 m)
BORD, HAUT = 10.0, 600.0      # au-dela : objet garde, mais marque (extras.far) : 1 a cote de la region, 2 en altitude ; la page ne le compte ni dans le centre ni dans le cadrage


def dans_region(x, y, z, size, vmax, cote=COTE):
    """place OpenSim (x, y, z) gardee par la conversion ? size : taille de la region ; vmax : hauteur au plus. Valeur non finie : non"""
    return -cote <= x <= size[0] + cote and -cote <= y <= size[1] + cote and abs(z) <= vmax


def sons_sources(scan, size, vmax):
    """sources sonores de l'OAR -> (sources, rejets) ; une source : {"pos" (OpenSim), "label", "radius", "tracks" [(nom, asset)], "mode" ("loop" | "random"),
    "gap", "when", "estimate"} ; rejets : {nom du script: nombre}. Marque les boites de Grey a retirer du GLB (partie["son_retirer"])."""
    sons, scripts = scan.get("sons", {}), scan.get("scripts", {})
    out, rejets = [], {}
    def portee(p):
        r = (p.get("snd") or {}).get("radius") or 0
        return round(min(SON_PORTEE_MAX, max(2.0, r if r > 0 else SON_PORTEE_DEF)), 1)
    for grp in scan["groups"]:
        racine = grp["parts"][0]
        gp = racine.get("gpos") or [0, 0, 0]
        if not dans_region(gp[0], gp[1], gp[2], size, vmax):
            continue
        for p in grp["parts"]:
            inv = p.get("inv") or []
            inv_sons = [(n, a) for n, a, ty in inv if ty == 1 and a in sons]
            par_nom = {n: a for n, a in inv_sons}
            scr = [(n, scripts.get(a)) for n, a, ty in inv if ty == 10]
            base = {"pos": p.get("wpos") or gp, "label": (p.get("name") or racine.get("name") or "").strip()[:60], "radius": portee(p)}
            # (1) boite de Grey
            grey = [t for n, t in scr if _son_cle(n) == "environmentaleffects" and t and "llGetSunDirection" in t]
            if grey and inv_sons:
                jour = [(n, a) for n, a in inv_sons if _son_cle(n) in GREY_JOUR]
                nuit = [(n, a) for n, a in inv_sons if _son_cle(n) in GREY_NUIT]
                if jour:
                    out.append(dict(base, tracks=jour, mode="random", gap=40.0, when="day", estimate=False, radius=20.0))
                if nuit:
                    out.append(dict(base, tracks=nuit, mode="random", gap=20.0, when="night", estimate=True, radius=20.0))
                if jour or nuit:
                    p["son_retirer"] = True
                    continue
            # (2) son en boucle inscrit
            s = p.get("snd")
            if s and s["flags"] & 1 and s["asset"] in sons:
                nom = next((n for n, a in inv_sons if a == s["asset"]), "") or base["label"] or "son"
                out.append(dict(base, tracks=[(nom, s["asset"])], mode="loop", gap=0, when="", estimate=False))
                continue
            # (3) scripts
            for nom_s, texte in scr:
                if texte is None:
                    continue
                code = SON_COMMENTAIRE.sub(" ", texte)
                boucle, joue = SON_BOUCLE.findall(code), SON_JOUE.search(code)
                if not boucle and not joue:
                    continue
                if SON_INTERACTIF.search(code) or SON_MOUVEMENT.search(code):
                    rejets[nom_s or "?"] = rejets.get(nom_s or "?", 0) + 1
                    continue
                pistes = []
                for c in SON_CHAINE.findall(code):
                    if c in par_nom and (c, par_nom[c]) not in pistes:
                        pistes.append((c, par_nom[c]))
                    elif c.lower() in sons and (c, c.lower()) not in pistes and re.fullmatch(r"[0-9a-f-]{36}", c.lower()):
                        pistes.append((c, c.lower()))
                if boucle:
                    arg = boucle[0].strip()
                    t = []
                    if arg.startswith('"'):
                        v = arg[1:-1]
                        t = [(v, par_nom[v])] if v in par_nom else ([(v, v.lower())] if v.lower() in sons else [])
                    elif len(inv_sons) == 1:
                        t = [inv_sons[0]]
                    if t:
                        out.append(dict(base, tracks=t, mode="loop", gap=0, when="", estimate=False))
                        break
                if joue and re.search(r"\btimer\s*\(\s*\)", code):
                    t = pistes or list(inv_sons)
                    if not t:
                        rejets[nom_s or "?"] = rejets.get(nom_s or "?", 0) + 1
                        continue
                    ns = [float(x) for x in SON_MINUTERIE.findall(code) if float(x) > 0]
                    hasard = "llFrand" in code
                    n = max(ns) if ns else 10.0
                    gap = round(min(3600.0, max(2.0, 2 * (max(n, 10.0) if hasard else n))), 1)
                    out.append(dict(base, tracks=t, mode="random" if hasard or len(t) > 1 else "loop", gap=gap, when="", estimate=hasard or not ns))
                    break
                # 1.17.40 : lecteur sans minuterie : des sons joues l'un apres l'autre, separes par llSleep, dans une boucle sans fin (.SoundPlayer CyberGlo) : memes sons, dans l'ordre du script
                if joue and SON_PAUSE.search(code) and SON_SANS_FIN.search(code):
                    t = pistes or list(inv_sons)
                    if not t:
                        rejets[nom_s or "?"] = rejets.get(nom_s or "?", 0) + 1
                        continue
                    ns = []
                    for x in SON_PAUSE.findall(code):
                        x = x.strip()
                        v = re.search(r"\b(?:float|integer)\s+%s\s*=\s*([0-9]+(?:\.[0-9]*)?)" % re.escape(x), code) if re.fullmatch(r"[A-Za-z_]\w*", x) else re.match(r"([0-9]+(?:\.[0-9]*)?)", x)
                        if v:
                            ns.append(float(v.group(1)))
                    hasard = "llFrand" in code or "llListRandomize" in code
                    n = sorted(ns)[len(ns) // 2] if ns else SON_DUREE
                    gap = round(min(3600.0, 2 * (n - SON_DUREE)), 1) if n > SON_DUREE + 1 else 0      # la page attend de 0 a gap secondes : la pause du script en moyenne
                    out.append(dict(base, tracks=t, mode="random" if hasard and len(t) > 1 else "loop", gap=gap, when="", estimate=not ns))
                    break
                rejets[nom_s or "?"] = rejets.get(nom_s or "?", 0) + 1
    return out, rejets


def sons_zones(sources):
    """sources -> (zones au format unifie, {dossier: [(fichier, asset)]}) ; identifiant stable d'apres la position OpenSim (son-X-Y-Z, -jour / -nuit) ;
    dossier partage par les sources qui ont exactement les memes sons (sons/NOM-empreinte) ; repere oar : GLB brut (X, Z, -Y), comme X.lights.json"""
    import hashlib
    zones, dossiers, vus = [], {}, set()
    for s in sources:
        cle = sorted(a for _, a in s["tracks"])
        t0 = min(s["tracks"], key=lambda t: (t[1], t[0]))   # 1.15.232 : nom du dossier d'apres le premier son par asset (pas l'ordre de l'inventaire) : memes sons = meme dossier
        d = "sons/" + (son_fichier(t0[0]).replace(" ", "_").lower()[:30] or "son") + "-" + hashlib.sha1("|".join(cle).encode()).hexdigest()[:6]
        if d not in dossiers:
            fichiers, pris = [], set()
            for n, a in s["tracks"]:
                f = son_fichier(n)
                k = 2
                while f.lower() in pris:
                    f, k = son_fichier(n) + "-" + str(k), k + 1
                pris.add(f.lower())
                fichiers.append((f, a))
            dossiers[d] = fichiers
        p = s["pos"]
        zid = "son-%03d-%03d-%03d" % (round(p[0]), round(p[1]), round(p[2])) + {"day": "-jour", "night": "-nuit"}.get(s["when"], "")
        i, base_id = 2, zid
        while zid in vus:
            zid, i = base_id + "-" + str(i), i + 1
        vus.add(zid)
        g = [round(p[0], 3) + 0.0, round(p[2], 3) + 0.0, round(-p[1], 3) + 0.0]
        z = {"id": zid, "label": s["label"] or zid, "x": g[0], "y": g[1], "z": g[2], "oar": g, "music": d, "radius": s["radius"], "ambient": True}   # 1.15.234 : ambiance (se melange, ne coupe rien)
        if s["mode"] == "random":
            z["shuffle"] = True
        if s["gap"]:
            z["gap"] = s["gap"]
        if s["when"]:
            z["when"] = s["when"]
        zones.append(z)
    return zones, dossiers


def sons_ecrire(oar, scan, sources, rejets, out_json, out_dir):
    # X.sounds.json (zones) et X.sounds/sons/<dossier>/ (fichiers + playlist.json) ; les fichiers sont relus dans l'OAR (second passage, sons seulement)
    if rejets:
        print(_tr("py.oar2glb.sons_rejets", sum(rejets.values()), ", ".join("%s x%d" % kv for kv in sorted(rejets.items(), key=lambda kv: -kv[1])[:12])))
    if not sources:
        return
    zones, dossiers = sons_zones(sources)
    voulus = {}
    for d, fs in dossiers.items():
        for f, a in fs:
            voulus.setdefault(a, []).append((d, f))
    membres = {scan["sons"][a][0]: a for a in voulus}
    n = 0
    with tarfile.open(oar, "r:*") as t:
        for m in t:
            a = membres.get(m.name)
            if a is None or not m.isfile():
                continue
            data = t.extractfile(m).read()
            ext = ".wav" if m.name.endswith(".wav") else ".ogg"
            for d, f in voulus[a]:
                (out_dir / d).mkdir(parents=True, exist_ok=True)
                (out_dir / d / (f + ext)).write_bytes(data)
                n += 1
    for d, fs in dossiers.items():
        if (out_dir / d).is_dir():
            noms = [f + (".wav" if scan["sons"][a][0].endswith(".wav") else ".ogg") for f, a in fs]
            with open(out_dir / d / "playlist.json", "w", encoding="utf-8", newline="\n") as fh:
                json.dump({"tracks": noms}, fh, ensure_ascii=False, indent=1)
                fh.write("\n")
    j = {"version": SONS_FORMAT, "generator": "oar2glb " + VERSION, "frame": "gltf", "zones": zones}
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(j, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(_tr("py.oar2glb.sons_ecrits", len(zones), sum(1 for z in zones if not z.get("shuffle")), sum(1 for z in zones if z.get("shuffle")),
              sum(1 for s in sources if s["estimate"]), n, out_json.name))


# ---------- particules (1.15.240) ----------
# Bloc <ParticleSystem> (base64) decode comme la visionneuse Second Life : indra/llmessage/llpartdata.cpp (unpackBlock, unpack, unpackSystem, unpackLegacy),
# lldatapacker.cpp (unpackFixed : entier non signe / 2^frac, moins 2^int s'il est signe ; petit-boutiste). Ancien format : 86 octets (68 + 18) ;
# nouveau : taille du systeme (68), systeme, taille des particules, 18 octets + eclat (2) et melange (2) selon les drapeaux. crc 0 : systeme nul.
PS_LEGACY = 68 + 18
PS_MAXI = 4 + 68 + 4 + 18 + 2 + 2 + 8
PS_MOTIFS = {1: "drop", 2: "explode", 4: "angle", 8: "cone", 16: "cone_empty"}
PS_DRAPEAUX = [(0x01, "interpColor"), (0x02, "interpScale"), (0x04, "bounce"), (0x08, "wind"), (0x10, "followSrc"), (0x20, "followVelocity"),
               (0x40, "targetPos"), (0x80, "targetLinear"), (0x100, "emissive"), (0x200, "beam"), (0x400, "ribbon")]
PARTICULES_FORMAT = 1       # version du format de X.particles.json
PS_TEX_MAX = 256            # cote maximal des textures de particules (PNG), en pixels


class _PsLecteur:
    def __init__(self, b):
        self.b, self.i = b, 0

    def n(self, f):
        v = struct.unpack_from(f, self.b, self.i)[0]
        self.i += struct.calcsize(f)
        return v

    def fixe(self, signe, ib, fb):
        tot = ib + fb + (1 if signe else 0)
        v = float(self.n("<B" if tot <= 8 else "<H" if tot <= 16 else "<I")) / (1 << fb)
        return v - (1 << ib) if signe else v

    def uuid(self):
        h = self.b[self.i:self.i + 16].hex()
        self.i += 16
        return "%s-%s-%s-%s-%s" % (h[:8], h[8:12], h[12:16], h[16:20], h[20:])


def particules_decoder(b):
    """1.15.240 : bloc PSBlock -> dict (valeurs de la visionneuse, repere d'OpenSim), {} si systeme nul, None si illisible."""
    if not b:
        return {}
    if len(b) > PS_MAXI:
        return None
    r = _PsLecteur(b)
    d = {}
    try:
        if len(b) != PS_LEGACY and r.n("<i") != 68:
            return None
        d["crc"], d["sflags"], d["pattern"] = r.n("<I"), r.n("<I"), r.n("<B")
        d["srcMaxAge"], d["startAge"] = r.fixe(False, 8, 8), r.fixe(False, 8, 8)
        d["innerAngle"], d["outerAngle"] = r.fixe(False, 3, 5), r.fixe(False, 3, 5)
        d["burstRate"] = max(0.01, r.fixe(False, 8, 8))
        d["burstRadius"], d["speedMin"], d["speedMax"] = r.fixe(False, 8, 8), r.fixe(False, 8, 8), r.fixe(False, 8, 8)
        d["burstCount"] = r.n("<B")
        d["omega"] = [r.fixe(True, 8, 7) for _ in range(3)]
        d["accel"] = [r.fixe(True, 8, 7) for _ in range(3)]
        d["texture"], d["target"] = r.uuid(), r.uuid()
        reste = r.n("<i") - 18 if len(b) != PS_LEGACY else 0
        d["pflags"], d["maxAge"] = r.n("<I"), r.fixe(False, 8, 8)
        d["startColor"] = [r.n("<B") for _ in range(4)]
        d["endColor"] = [r.n("<B") for _ in range(4)]
        d["startScale"] = [r.fixe(False, 3, 5), r.fixe(False, 3, 5)]
        d["endScale"] = [r.fixe(False, 3, 5), r.fixe(False, 3, 5)]
        if len(b) != PS_LEGACY:
            if d["pflags"] & 0x10000:
                if reste < 2:
                    return None
                d["glow"] = [r.n("<B") / 255.0, r.n("<B") / 255.0]
                reste -= 2
            if d["pflags"] & 0x20000:
                if reste < 2:
                    return None
                d["blend"] = [r.n("<B"), r.n("<B")]
                reste -= 2
            if reste > 0:
                return None   # octets inconnus : la visionneuse n'affiche rien (LLPartData::unpack)
    except (struct.error, IndexError):
        return None
    return {} if d["crc"] == 0 else d


def particules_partie(el):
    t = _txt(el, "ParticleSystem")
    if not t:
        return None
    try:
        d = particules_decoder(base64.b64decode(t))
    except (ValueError, TypeError):
        return {"illisible": True}
    if d is None:
        return {"illisible": True}
    return d or None


def _q_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def _gltf(v, n=4):
    return [round(v[0], n) + 0.0, round(v[2], n) + 0.0, round(-v[1], n) + 0.0]


def particules_fiche(d, p, grp, i, pos):
    """1.16.41 : source de particules d'une partie (d : bloc decode), comme X.particles.json l'ecrit"""
    racine = grp["parts"][0]
    qr = racine.get("rot") or [0, 0, 0, 1]
    w = p.get("wpos") or racine.get("gpos") or [0, 0, 0]
    q = qr if i == 0 else _q_mul(qr, p.get("rot") or [0, 0, 0, 1])
    e = {"name": p["name"] or "", "uuid": p["uuid"], "position": _gltf(w, 3), "rotation": [round(q[0], 5) + 0.0, round(q[2], 5) + 0.0, round(-q[1], 5) + 0.0, round(q[3], 5) + 0.0],
         "pattern": PS_MOTIFS.get(d["pattern"], "none"), "burstRate": round(d["burstRate"], 4), "burstCount": d["burstCount"], "burstRadius": round(d["burstRadius"], 4),
         "speed": [round(d["speedMin"], 4), round(d["speedMax"], 4)], "angle": [round(d["innerAngle"], 4), round(d["outerAngle"], 4)],
         "newAngle": bool(d["sflags"] & 2), "objectRelative": bool(d["sflags"] & 1), "srcMaxAge": round(d["srcMaxAge"], 4), "startAge": round(d["startAge"], 4),
         "omega": _gltf(d["omega"]), "accel": _gltf(d["accel"]), "maxAge": round(d["maxAge"], 4),
         "startColor": [round(c / 255.0, 4) for c in d["startColor"]], "endColor": [round(c / 255.0, 4) for c in d["endColor"]],
         "startScale": [round(c, 4) for c in d["startScale"]], "endScale": [round(c, 4) for c in d["endScale"]],
         "flags": [n for b, n in PS_DRAPEAUX if d["pflags"] & b], "texture": None}
    if "glow" in d:
        e["glow"] = [round(c, 4) for c in d["glow"]]
    if "blend" in d:
        e["blend"] = d["blend"]
    if d["texture"] != PBR_NUL:
        e["texture"] = d["texture"] + ".png"
    t = d["target"]
    if t != PBR_NUL and t != p["uuid"] and pos.get(t):
        e["target"] = _gltf(pos[t], 3)
    return e


def particules_json(scan, size, vmax):
    """1.15.240 : contenu de X.particles.json : (dict ou None, {uuid de texture}, illisibles). Repere du GLB (glTF : X, Z, -Y d'OpenSim) ; rotation de la prim
    dans le monde (racine x locale pour une partie liee) en quaternion glTF ; omega et accel en glTF ; target : position de l'objet cible si c'est un autre
    objet de l'OAR (la visionneuse prend la source elle-meme quand la cible est absente ou est la prim). Directions des motifs angle / cone : axe Z local
    d'OpenSim (glTF : Y local), comme LLViewerPartSourceScript::update. Objets hors region : ignores (regle de lumieres_json)."""
    pos = {p["uuid"]: (p.get("wpos") or grp["parts"][0].get("gpos")) for grp in scan["groups"] for p in grp["parts"]}
    out, tex, illisibles = [], set(), 0
    for grp in scan["groups"]:
        racine = grp["parts"][0]
        gp = racine.get("gpos") or [0, 0, 0]
        if not dans_region(gp[0], gp[1], gp[2], size, vmax):
            continue
        for i, p in enumerate(grp["parts"]):
            d = p.get("ps")
            if not d:
                continue
            if d.get("illisible"):
                illisibles += 1
                continue
            e = particules_fiche(d, p, grp, i, pos)
            if e["texture"]:
                tex.add(d["texture"])
            out.append(e)
    if not out:
        return None, set(), illisibles
    return {"version": PARTICULES_FORMAT, "generator": "oar2glb " + VERSION, "frame": "gltf", "sources": out}, tex, illisibles


def particules_textures(oar, voulues, out_dir):
    """textures de particules en PNG dans out_dir (cote PS_TEX_MAX au plus, transparence gardee) ; rend les identifiants ecrits"""
    ecrites = set()
    pil = pbr_pillow()
    if voulues and pil is not None:
        try:
            with tarfile.open(str(oar), "r:*") as t:
                for m in t:
                    u = m.name[7:43].lower()
                    if m.isfile() and m.name.startswith("assets/") and u in voulues and u not in ecrites and m.size <= 4194304:
                        try:
                            im = pil.open(io.BytesIO(t.extractfile(m).read()))
                            im.load()
                            im = im.convert("RGBA")
                            if max(im.size) > PS_TEX_MAX:
                                k = PS_TEX_MAX / float(max(im.size))
                                im = im.resize((max(1, int(round(im.size[0] * k))), max(1, int(round(im.size[1] * k)))), getattr(pil, "LANCZOS", 1))
                            out_dir.mkdir(parents=True, exist_ok=True)
                            im.save(str(out_dir / (u + ".png")))
                            ecrites.add(u)
                        except Exception:
                            pass
        except (OSError, tarfile.TarError, zlib.error, EOFError):
            pass
    return ecrites


def particules_ecrire(scan, oar, size, vmax, out_json):
    """1.15.240 : ecrit X.particles.json et le dossier X.particles (textures en PNG, cote PS_TEX_MAX au plus, transparence gardee), ou retire les anciens.
    Texture absente de l'OAR ou illisible (ou Pillow absent) : la cle texture de la source passe a null (la page prend sa texture par defaut, comme la
    visionneuse). Rend (sources, textures ecrites, textures manquantes, illisibles)."""
    out_dir = out_json.with_name(out_json.name[:-5]) if out_json.name.endswith(".json") else out_json.with_name(out_json.name + ".d")
    if out_json.exists():
        out_json.unlink()
    shutil.rmtree(out_dir, ignore_errors=True)
    j, voulues, illisibles = particules_json(scan, size, vmax)
    if not j:
        return 0, 0, 0, illisibles
    ecrites = particules_textures(oar, voulues, out_dir)
    for e in j["sources"]:
        if e["texture"] and e["texture"][:-4] not in ecrites:
            e["texture"] = None
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8", newline="\n") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return len(j["sources"]), len(ecrites), len(voulues - ecrites), illisibles


def particules_message(res, nom):
    n, t, m, ill = res
    if n:
        print(_tr("py.oar2glb.ps_ecrites", n, t, m, nom))
    if ill:
        print(_tr("py.oar2glb.ps_illisibles", ill))
    if not n and not ill:
        print(_tr("py.oar2glb.ps_aucune"))


SPIN_MIN = 0.00316          # 1.15.238 : vitesse angulaire (rad/s) en dessous de laquelle la visionneuse ne tourne pas (omega^2 > 0,00001, llviewerobject.cpp, applyAngularVelocity)
SPIN_VMAX = 0.01           # 1.15.238 : vitesse (m/s) au-dela de laquelle la partie est un objet en mouvement (chute, projectile) : sa rotation est un instantane, pas une rotation continue


def rotation_partie(el):
    """1.15.238 : rotation continue d'une partie : sa vitesse angulaire (AngularVelocity, rad/s, repere du parent : la region pour une racine, la racine
    pour une partie liee), ou None. C'est la valeur qu'OpenSim envoie a la visionneuse (llTargetOmega deja calcule, axe deja tourne par llGetRot).
    Ecartees : partie physique (drapeau Physics : instantane du moteur physique) ou en mouvement (Velocity non nulle), vitesse trop faible pour la visionneuse."""
    w = _vec(el, "AngularVelocity")
    if not w or math.sqrt(sum(c * c for c in w)) <= SPIN_MIN:
        return None
    v = _vec(el, "Velocity")
    phys = bool(re.search(r"\bPhysics\b", _txt(el, "Flags")))
    if phys or (v and math.sqrt(sum(c * c for c in v)) > SPIN_VMAX):
        return {"w": w, "rejet": True}
    return {"w": w}


class _Nrbf:
    """1.15.269 : lecteur minimal du format binaire .NET (MS-NRBF, BinaryFormatter) des KeyframeMotion d'OpenSim : ne rend que des valeurs simples (dict, list,
    nombres, textes), aucun type nomme dans les donnees n'est jamais cree. Donnees fausses ou tronquees : exception (l'appelant laisse l'objet immobile)."""
    PRIM = {1: "?", 2: "B", 6: "d", 7: "h", 8: "i", 9: "q", 10: "b", 11: "f", 12: "q", 13: "q", 14: "H", 15: "I", 16: "Q"}

    def __init__(self, b):
        self.b, self.p, self.cls, self.obj, self.prof = b, 0, {}, {}, 0

    def u(self, f):
        v = struct.unpack_from("<" + f, self.b, self.p)[0]
        self.p += struct.calcsize("<" + f)
        return v

    def texte(self):
        n = k = 0
        while True:
            c = self.u("B")
            n |= (c & 127) << k
            k += 7
            if c < 128:
                break
            if k > 28:
                raise ValueError("NRBF")
        if self.p + n > len(self.b):
            raise ValueError("NRBF")
        self.p += n
        return self.b[self.p - n:self.p].decode("utf-8", "replace")

    def prim(self, t):
        return self.texte() if t in (5, 18) else self.u(self.PRIM[t])

    def types(self, n):
        out = []
        for b in [self.u("B") for _ in range(n)]:
            if b in (0, 7):
                out.append((b, self.u("B")))
            elif b == 3:
                out.append((b, self.texte()))
            elif b == 4:
                out.append((b, (self.texte(), self.u("i"))))
            else:
                out.append((b, None))
        return out

    def nombre(self):
        n = self.u("i")
        if not 0 <= n <= len(self.b):
            raise ValueError("NRBF")
        return n

    def objet(self, c, oid):
        o = self.obj[oid] = {}
        for nom, (b, x) in zip(*c):
            o[nom] = self.prim(x) if b == 0 else self.lit()
        return o

    def tableau(self, oid, n):
        v = self.obj[oid] = []
        while len(v) < n:
            x = self.lit()
            if isinstance(x, tuple) and x[0] == "nuls":
                v.extend([None] * min(x[1], n - len(v)) or [None])
            else:
                v.append(x)
        return v

    def lit(self):
        self.prof += 1
        if self.prof > 60:
            raise ValueError("NRBF")
        try:
            return self._lit()
        finally:
            self.prof -= 1

    def _lit(self):
        t = self.u("B")
        while t in (0, 12):                       # entete, bibliotheque : sans interet ici
            if t == 0:
                self.p += 16
            else:
                self.u("i")
                self.texte()
            t = self.u("B")
        if t in (4, 5):
            i = self.u("i")
            self.texte()
            n = self.nombre()
            noms = [self.texte() for _ in range(n)]
            ty = self.types(n)
            if t == 5:
                self.u("i")
            self.cls[i] = (noms, ty)
            return self.objet(self.cls[i], i)
        if t == 1:
            i, m = self.u("i"), self.u("i")
            self.cls[i] = self.cls[m]
            return self.objet(self.cls[m], i)
        if t == 6:
            i = self.u("i")
            self.obj[i] = self.texte()
            return self.obj[i]
        if t == 8:
            return self.prim(self.u("B"))
        if t == 9:
            return ("ref", self.u("i"))
        if t == 10:
            return None
        if t == 13:
            return ("nuls", self.u("B"))
        if t == 14:
            return ("nuls", self.nombre())
        if t == 15:
            i, n, ty = self.u("i"), self.nombre(), self.u("B")
            self.obj[i] = [self.prim(ty) for _ in range(n)]
            return self.obj[i]
        if t in (16, 17):
            i, n = self.u("i"), self.nombre()
            return self.tableau(i, n)
        if t == 7:                                # tableau de structures : une seule dimension
            i, forme, rang = self.u("i"), self.u("B"), self.u("i")
            if rang != 1 or forme not in (0, 3):
                raise ValueError("NRBF")
            n = self.nombre()
            if forme == 3:
                self.u("i")
            b, x = self.types(1)[0]
            if b == 0:
                self.obj[i] = [self.prim(x) for _ in range(n)]
                return self.obj[i]
            return self.tableau(i, n)
        if t == 11:
            return ("fin", 0)
        raise ValueError("NRBF")

    def racine(self):
        o = self.lit()
        while self.p < len(self.b):
            if self.lit() == ("fin", 0):
                break
        return o

    def val(self, v):
        k = 0
        while isinstance(v, tuple) and v[0] == "ref" and k < 9:
            v, k = self.obj.get(v[1]), k + 1
        return v


KFM_CLES = 2048            # 1.15.269 : etapes au plus pour un cycle (OpenSim n'en limite pas le nombre, un script en ecrit rarement plus de 50)


def kfm_decode(b):
    """1.15.269 : bloc KeyframeMotion d'un objet (llSetKeyframedMotion) : {"serpos", "pos", "rot", "cles": [(deplacement ou None, rotation ou None, ms)], "mode" (0 aller, 1 retour,
    2 boucle, 3 aller-retour), "run", "it"}. Deux ecritures : « KFM » + version 1 (OpenSim recent, KeyframeMotion.cs, WriteFormat1), sinon .NET (avant)."""
    if b[:3] == b"KFM":
        if b[3] != 1:
            raise ValueError("KFM")
        p = [4]

        def u(f):
            v = struct.unpack_from("<" + f, b, p[0])
            p[0] += struct.calcsize("<" + f)
            return list(v) if len(v) > 1 else v[0]

        def cle():
            fl = u("B")
            if fl & ~3:
                raise ValueError("KFM")
            dp = u("3f") if fl & 1 else None
            dq = u("4f") if fl & 2 else None
            u("4f")
            ms = u("i")
            u("i")
            u("3f")
            u("3f")
            return dp, dq, ms

        def suite():
            n = u("i")
            if n > len(b):
                raise ValueError("KFM")
            return [cle() for _ in range(max(0, n))]
        o = {"serpos": u("3f"), "pos": u("3f"), "rot": u("4f")}
        cle()
        suite()
        o["cles"] = suite()
        o["mode"], _, o["run"], o["it"] = u("i"), u("i"), u("?"), u("i")
        return o
    r = _Nrbf(b)
    d = r.racine()

    def vec(v, axes):
        v = r.val(v)
        return [float(v[a]) for a in axes] if isinstance(v, dict) else None
    mode = r.val(d["m_mode"])
    cles = []
    for k in r.val(d.get("m_keyframes")) or []:
        k = r.val(k)
        cles.append((vec(k.get("Position"), "XYZ"), vec(k.get("Rotation"), "XYZW"), int(k["TimeMS"])))
    return {"serpos": vec(d["m_serializedPosition"], "XYZ"), "pos": vec(d["m_basePosition"], "XYZ"), "rot": vec(d["m_baseRotation"], "XYZW"), "cles": cles,
            "mode": int(mode["value__"]), "run": bool(d["m_running"]), "it": int(d.get("m_iterations") or 0)}


def mouvement_objet(racine):
    """1.15.269 : mouvement programme d'un objet (element KeyframeMotion de son XML) : kfm_decode, {"illisible": True}, ou None s'il n'en a pas."""
    t = next((e.text for e in racine.iter("KeyframeMotion") if (e.text or "").strip()), None)
    if not t:
        return None
    try:
        o = kfm_decode(base64.b64decode(t))
        nb = [v for k in ("serpos", "pos", "rot") for v in o[k]] + [v for dp, dq, _ in o["cles"] for v in (dp or []) + (dq or [])]
        if not all(math.isfinite(v) for v in nb):
            raise ValueError("KFM")
        return o
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, struct.error):
        return {"illisible": True}


def _qnorm(q):
    n = math.sqrt(sum(v * v for v in q))
    return [v / n for v in q] if n > 1e-9 else [0.0, 0.0, 0.0, 1.0]


def _qmul(a, b):
    return [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
            a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]]


def _qconj(q):
    return [-q[0], -q[1], -q[2], q[3]]


def _qangle(q):
    return 2 * math.atan2(math.sqrt(sum(v * v for v in q[:3])), abs(q[3]))


def kfm_trajet(o):
    """1.15.269 : un cycle du mouvement, repere d'OpenSim : [(ms depuis le debut, position, rotation)], premiere etape a 0 ms ; None si la page ne le rejoue pas :
    objet arrete dans l'OAR, aller simple (modes 0 et 1 : joue une seule fois), duree nulle, ou boucle qui ne revient pas a son depart (l'objet s'en irait).
    Regles de KeyframeMotion.cs (GetNextList) : chaque etape s'ajoute a la precedente, position + deplacement, rotation x rotation ; aller-retour : les memes
    etapes a l'envers. Boucle qui ne fait que tourner d'une fraction de tour : repetee jusqu'a revenir a son orientation (36 fois au plus). Demi-tour en une
    etape : coupe en deux quarts de tour (entre deux orientations opposees, le sens de rotation ne serait pas defini)."""
    cles = [([float(v) for v in dp] if dp else [0.0] * 3, _qnorm(dq) if dq else [0.0, 0.0, 0.0, 1.0], ms) for dp, dq, ms in o["cles"] if ms > 0]
    if not o["run"] or o["mode"] not in (2, 3) or not cles or len(cles) > KFM_CLES:
        return None
    net = [sum(c[0][k] for c in cles) for k in range(3)]
    pos, rot = list(o["pos"]), _qnorm(o["rot"])
    if o["mode"] == 3:
        if o["it"] % 2:                           # OpenSim garde la place de FIN de la passe en cours : passe aller (compteur impair), le depart est un trajet plus tot
            pos = [a - b for a, b in zip(pos, net)]
            for c in reversed(cles):
                rot = _qmul(rot, _qconj(c[1]))
        cles = cles + [([-v for v in dp], _qconj(dq), ms) for dp, dq, ms in reversed(cles)]
    elif math.sqrt(sum(v * v for v in net)) > 0.05:
        return None
    tour = [0.0, 0.0, 0.0, 1.0]
    for c in cles:
        tour = _qmul(tour, c[1])
    rep, q = 1, tour
    while _qangle(q) > 0.03 and rep < 36 and (rep + 1) * len(cles) <= KFM_CLES:
        q, rep = _qmul(q, tour), rep + 1
    if _qangle(q) > 0.03:
        return None
    out, t = [(0, pos, rot)], 0
    for dp, dq, ms in cles * rep:
        if _qangle(dq) > 3.1:
            if dq[3] < 0:
                dq = [-v for v in dq]
            m = _qnorm([dq[0], dq[1], dq[2], dq[3] + 1.0])
            out.append((t + ms / 2, [a + b / 2 for a, b in zip(pos, dp)], _qnorm(_qmul(rot, m))))
        t, pos, rot = t + ms, [a + b for a, b in zip(pos, dp)], _qnorm(_qmul(rot, dq))
        out.append((t, pos, rot))
    return out


def texte_partie(el):
    """1.15.263 : texte flottant de la partie (Text, Color ; llSetText) : {"t", "c": [r, g, b, a]}, ou None. a = 0 : OpenSim ne le montre pas (marque cache)."""
    t = el.find("Text")
    t = re.sub(r"[\x00-\x09\x0b-\x1f]", "", ((t.text if t is not None else "") or "").replace("\r\n", "\n"))
    if not t.strip():
        return None

    def comp(k, defaut):
        try:
            return int(min(255, max(0, float(_txt(el, "Color/" + k) or defaut))))
        except (ValueError, OverflowError):
            return defaut
    return {"t": t[:1024], "c": [comp("R", 0), comp("G", 0), comp("B", 0), comp("A", 255)]}


def siege_partie(el):
    """1.16.10 : place assise de la partie (llSitTarget, enregistree dans l'OAR) : {"p": place, "q": rotation} dans le repere de la prim, ou None. OpenSim tient pour absente une place
    nulle (ZERO_VECTOR et ZERO_ROTATION, SceneObjectPart.IsSitTargetSet)."""
    def lit(tag, comps):
        try:
            v = [float((_txt(el, tag + "/" + c) or "0").replace(",", ".")) for c in comps]
        except ValueError:
            return None
        return v if all(math.isfinite(x) for x in v) else None
    p, q = lit("SitTargetPosition", "XYZ") or [0.0] * 3, lit("SitTargetOrientation", "XYZW") or [0.0, 0.0, 0.0, 1.0]
    if not any(p):
        p = lit("SitTargetPositionLL", "XYZ") or p
        q = lit("SitTargetOrientationLL", "XYZW") or q
    n = math.sqrt(sum(x * x for x in q))
    q = [x / n for x in q] if n > 1e-6 else [0.0, 0.0, 0.0, 1.0]
    if not any(p) and abs(q[3]) > 0.99999 or math.sqrt(sum(x * x for x in p)) > 12000:      # 1.16.17 : 300 avant : un siege-teleporteur vers une plate-forme en altitude, ou qui en vient, etait perdu
        return None
    return {"p": p, "q": q}


def phantom_partie(el):
    """1.15.241 : vrai si la partie est fantome (drapeau Phantom de ses Flags, ecrits en noms : « Phantom », « Scripted Phantom »). OpenSim ne la fait
    pas collisionner : on la traverse. Seuls les Flags propres de la partie comptent (ceux de l'inventaire sont dans TaskInventory, plus bas).
    1.15.259 : une partie souple (PathCurve 128) aussi : OpenSim ne la met jamais dans la physique (SceneObjectPart.cs, Extrusion.Flexible)."""
    return bool(re.search(r"\bPhantom\b", _txt(el, "Flags"))) or _txt(el, "Shape/PathCurve") == "128"


def souple_partie(el):
    """1.15.259 : parametres d'une partie souple (PathCurve 128), ou None. La visionneuse la plie des que PathCurve vaut 128 ; sans FlexiEntry, elle prend
    les valeurs par defaut (llprimitive.cpp : sections 2, tension 1, frottement 2, gravite 0,3, vent 0). Bornes de la visionneuse : sections 0 a 3,
    tension, frottement et vent 0 a 10, gravite -10 a 10. s : sections (2^s troncons), t : tension, d : frottement (FlexiDrag), g : gravite (vers le bas du
    monde, negative vers le haut), w : sensibilite au vent, f : force propre, repere glTF (X, Z, -Y d'OpenSim). La page s'en servira pour plier la partie."""
    if _txt(el, "Shape/PathCurve") != "128":
        return None
    if _txt(el, "Shape/FlexiEntry").lower() != "true":
        return {"s": 2, "t": 1.0, "d": 2.0, "g": 0.3, "w": 0.0, "f": [0.0, 0.0, 0.0]}

    def lit(tag, defaut, bas, haut):
        try:
            v = float(_txt(el, "Shape/" + tag) or defaut)
        except ValueError:
            v = defaut
        if v != v:      # NaN
            v = defaut
        return round(float(min(haut, max(bas, v))), 3)
    fx, fy, fz = (lit("FlexiForce" + a, 0.0, -1e4, 1e4) for a in "XYZ")
    return {"s": int(lit("FlexiSoftness", 2, 0, 3)), "t": lit("FlexiTension", 1.0, 0, 10), "d": lit("FlexiDrag", 2.0, 0, 10),
            "g": lit("FlexiGravity", 0.3, -10, 10), "w": lit("FlexiWind", 0.0, 0, 10), "f": [fx + 0.0, fz + 0.0, 0.0 - fy]}


def parse_object(xml_bytes):
    # un fichier objects/*.xml -> liste de parties (la première est la racine)
    import xml.etree.ElementTree as ET
    root = ET.fromstring(xml_caracteres_valides(xml_bytes.lstrip(b"\xef\xbb\xbf")))
    els = list(root.iter("SceneObjectPart"))
    parts = []
    for el in els:
        sh = el.find("Shape")
        mesh = None
        if sh is not None and (int(float(_txt(sh, "SculptType") or 0)) & 7) == 5:
            mesh = (_txt(sh, "SculptTexture/Guid") or _txt(sh, "SculptTexture/UUID") or _txt(sh, "SculptTexture")).lower() or None
        # sculpt (types 1 a 4 : sphere, tore, plan, cylindre) : convoar ecrit leurs UV avec v a l'envers (flip_sculpt_v)
        sculpt = sh is not None and _txt(sh, "SculptEntry").lower() == "true" and (int(float(_txt(sh, "SculptType") or 0)) & 7) in (1, 2, 3, 4)
        te = _txt(sh, "TextureEntry") if sh is not None else ""
        tex_e = parse_texture_entry(te) if te else None
        parts.append({
            "uuid": (_txt(el, "UUID/Guid") or _txt(el, "UUID/UUID") or _txt(el, "UUID")).lower(),
            "name": _txt(el, "Name"), "desc": _txt(el, "Description"),
            "gpos": _vec(el, "GroupPosition"), "off": _vec(el, "OffsetPosition"),
            "rot": _vec(el, "RotationOffset", "XYZW"), "scale": _vec(el, "Scale"),
            "mesh": mesh, "sculpt": sculpt, "uvt": (te_uv_face0(te) if te else UVT_NEUTRE) if sculpt else None, "invisible": part_invisible(tex_e), "tex": tex_summary(tex_e),
            "sitname": _txt(el, "SitName"),   # 1.16.25 : mot du menu a la place de « S'asseoir » (llSetSitText) : souvent le nom de la destination
            "smap": (_txt(sh, "SculptTexture/UUID") or _txt(sh, "SculptTexture/Guid") or _txt(sh, "SculptTexture")).lower() or None if sculpt else None,   # 1.15.236 : carte du sculpt (1.15.237 : forme refaite, sculpt_refaire)
            "stype": int(float(_txt(sh, "SculptType") or 0)) & 0xFF if sculpt else 0,   # 1.15.237 : type complet (couture et drapeaux), forme refaite
            "pbr": pbr_partie(sh) if sh is not None else None,
            "light": lumiere_partie(sh) if sh is not None else None,
            "glowfaces": te_faces_lumineuses(te) if te else None,   # 1.15.88 : faces fullbright ou glow (X.lights.json, cle faces)
            "fbfaces": te_faces_lumineuses(te, True) if te else None,   # 1.15.100 : faces fullbright (X.lights.json, cle bright, objets sans lumiere)
            "snd": son_inscrit(el), "inv": inventaire_partie(el),   # 1.15.231 : son en boucle inscrit, inventaire (sons et scripts)
            "texanim": texanim_partie(el),   # 1.15.221 : animation de texture par vignettes (flammes, fumee) ou None
            "spin": rotation_partie(el), "phantom": phantom_partie(el) or bool(parts) and _txt(el, "PhysicsShapeType").lower() in ("1", "none"), "flexi": souple_partie(el), "text": texte_partie(el), "sit": siege_partie(el),   # 1.16.34 : physique « aucune » (PhysicsShapeType 1), jamais sur la racine : traversable aussi (eau, arbres, decors) ; 1.15.241 : partie fantome (traversable) ; 1.15.259 : partie souple (PathCurve 128)
            "ps": particules_partie(el),   # 1.15.240 : systeme de particules (bloc PSBlock decode) ou None   # 1.15.238 : rotation continue (AngularVelocity, repere du parent) ou None
            "texfaces": tex_e[0] if tex_e else None, "te64": te or "", "nfaces": pbr_nb_faces(sh) if sh is not None else None,
        })
    if parts:
        parts[0]["kfm"] = mouvement_objet(root)      # 1.15.269 : mouvement programme de l'objet entier (llSetKeyframedMotion), porte par sa racine
    return parts


def oar_scan(oar, terrain_seul=False):
    # 1.12.27 : une archive abîmée (flux gzip invalide, fichier tronqué) donne un message clair, pas une trace
    try:
        return oar_scan_lire(oar, terrain_seul)
    except (zlib.error, EOFError, tarfile.ReadError) as e:
        sys.exit(_tr("py.oar2glb.erreur_oar_abime", oar, e))


def oar_scan_lire(oar, terrain_seul=False):
    # terrain_seul : ne lit que archive.xml, settings/ et terrains/ (ni objets ni meshes)
    size, groups, skins, terrain, water = (256.0, 256.0), [], {}, None, None
    pbr_mats, nettoyes = {}, 0
    parcelles = []      # 1.16.15 : fiches des parcelles (scripts_oar.py)
    poses = {}
    sons, scripts, notes = {}, {}, {}   # 1.15.231 : assets son (uuid -> (membre, taille)) et textes des scripts (uuid -> texte)
    with tarfile.open(oar, "r:*") as t:
        for m in t:
            if not m.isfile():
                continue
            if m.name == "archive.xml":
                x = t.extractfile(m).read().decode("utf-8", "replace")
                ms = re.search(r"<size_in_meters>\s*([\d.]+)\s*,\s*([\d.]+)", x)
                if ms:
                    size = (float(ms.group(1)), float(ms.group(2)))
            elif m.name.startswith("settings/") and m.name.endswith(".xml") and water is None:
                mw = re.search(r"<WaterHeight>\s*([-+0-9.eE]+)\s*</WaterHeight>", t.extractfile(m).read().decode("utf-8", "replace"))
                if mw:
                    try:
                        water = (float(mw.group(1)), m.name)
                    except ValueError:
                        pass
            elif terrain_seul and not m.name.startswith("terrains/"):
                continue
            elif m.name.startswith("objects/") and m.name.endswith(".xml"):
                try:
                    raw = t.extractfile(m).read()
                    propre = xml_caracteres_valides(raw)
                    nettoyes += propre is not raw
                    parts = parse_object(propre)
                except Exception as e:
                    print(_tr("py.oar2glb.oar_0_illisible_1", m.name, e))
                    continue
                if parts and parts[0]["gpos"]:
                    groups.append({"file": m.name, "parts": parts})
            elif m.name.startswith("assets/") and m.name.endswith("_prmat.dat") and m.size <= 4194304:
                mat = pbr_materiau(t.extractfile(m).read())
                if mat:
                    pbr_mats[m.name[7:43].lower()] = mat
            elif m.name.startswith("assets/") and (m.name.endswith("_sound.ogg") or m.name.endswith("_sound.wav")):
                sons[m.name[7:43].lower()] = (m.name, m.size)          # 1.15.231 : lus seulement s'ils servent (sons_ecrire, second passage)
            elif m.name.startswith("assets/") and "_animation." in m.name and m.size <= 1048576:      # 1.16.31 : ou une pose met le bassin
                v = pose_bassin(t.extractfile(m).read())
                if v:
                    poses[m.name[7:43].lower()] = v
            elif m.name.startswith("assets/") and m.name.endswith("_script.lsl") and m.size <= 524288:
                scripts[m.name[7:43].lower()] = t.extractfile(m).read().decode("utf-8", "replace")
            elif m.name.startswith("assets/") and m.name.endswith("_notecard.txt") and m.size <= 65536:      # 1.15.272 : reglages d'une porte ecrits dans une carte
                carte = re.search(r"Text length \d+\r?\n(.*)\}\s*\0?$", t.extractfile(m).read().decode("utf-8", "replace"), re.S)
                if carte:
                    notes[m.name[7:43].lower()] = carte.group(1)
            elif m.name.startswith("assets/") and m.name.endswith("_mesh.llmesh"):
                raw = t.extractfile(m).read()
                skin, err = llmesh_skin(raw)
                if skin is not None or err:
                    skins[m.name[7:43].lower()] = {"skin": skin, "err": err, "bsm": bind_shape(skin),
                                                   "dom": llmesh_domains(raw) if skin is not None else [],
                                                   "raw": raw if skin is not None else None}
            elif m.name.startswith("landdata/") and m.name.endswith(".xml"):
                parcelles.append(t.extractfile(m).read())
            elif m.name.startswith("terrains/") and m.name.endswith(".r32") and terrain is None:
                raw = t.extractfile(m).read()
                n = int(math.isqrt(len(raw) // 4))
                if n * n * 4 == len(raw):
                    terrain = (n, struct.unpack(f"<{n * n}f", raw))
    if nettoyes:
        print(_tr("py.oar2glb.car_xml_retires", nettoyes))
    # position monde des parties (la racine : GroupPosition ; les autres : racine + décalage tourné)
    for g in groups:
        r = g["parts"][0]
        for i, p in enumerate(g["parts"]):
            gp = p["gpos"] or r["gpos"]
            if i == 0 or not p["off"]:
                p["wpos"] = list(gp)
            else:
                q = r["rot"] or [0, 0, 0, 1]
                o = p["off"]
                tq = [2 * (q[1] * o[2] - q[2] * o[1]), 2 * (q[2] * o[0] - q[0] * o[2]), 2 * (q[0] * o[1] - q[1] * o[0])]
                rv = [o[0] + q[3] * tq[0] + (q[1] * tq[2] - q[2] * tq[1]),
                      o[1] + q[3] * tq[1] + (q[2] * tq[0] - q[0] * tq[2]),
                      o[2] + q[3] * tq[2] + (q[0] * tq[1] - q[1] * tq[0])]
                p["wpos"] = [gp[k] + rv[k] for k in range(3)]
            p["gpos"] = gp
    return {"size": size, "groups": groups, "skins": skins, "terrain": terrain, "water": water, "pbr_mats": pbr_mats, "sons": sons, "scripts": scripts, "notes": notes, "poses": poses, "parcelles": parcelles, "oar": str(oar)}


def oar_info(scan):
    # objets racines au format utilisé par fix_positions : pos, rot, nom
    objs = [{"pos": g["parts"][0]["gpos"], "rot": g["parts"][0]["rot"], "name": g["parts"][0]["name"]}
            for g in scan["groups"]]
    size = scan["size"]
    print(_tr("py.oar2glb.oar_region_0_g_x_1", size[0], size[1]))
    if objs:
        pts = [o["pos"] for o in objs]
        lo = [round(min(p[k] for p in pts), 1) for k in range(3)]
        hi = [round(max(p[k] for p in pts), 1) for k in range(3)]
        print(_tr("py.oar2glb.oar_0_objets_de_1_a", len(objs), lo, hi))
    return size, objs


def terrain_height(terrain, x, y):
    # hauteur du sol (interpolation bilinéaire, 1 échantillon par mètre) ; None sans terrain
    if not terrain:
        return None
    n, h = terrain
    x = min(max(x, 0.0), n - 1.001)
    y = min(max(y, 0.0), n - 1.001)
    i, j = int(x), int(y)
    fx, fy = x - i, y - j
    a, b = h[j * n + i], h[j * n + i + 1]
    c, d = h[(j + 1) * n + i], h[(j + 1) * n + i + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


# ---------- var-region : convoar ramène tout dans 256 m, on remet les vraies positions ----------
def fix_positions(g, objs):
    # glTF = (X, Z, -Y) OpenSim ; la hauteur n'est jamais tronquée, X/Y le sont aux bords 0..256
    def ok(n, o):
        if 0.0 <= o <= 256.0:
            return abs(n - o) < 0.05
        return n > 254.0 if o > 256.0 else n < 2.0
    def qdot(a, b):
        return abs(sum(x * y for x, y in zip(a, b)))
    roots = [i for sc in g.get("scenes", []) for i in sc.get("nodes", [])]
    cand = {}
    for i in roots:
        n = g["nodes"][i]
        tx, ty, tz = node_pos(n)
        cs = [j for j, o in enumerate(objs)
              if abs(ty - o["pos"][2]) < 0.05 and ok(tx, o["pos"][0]) and ok(-tz, o["pos"][1])]
        nm = n.get("name", "")
        same = [j for j in cs if objs[j]["name"] and objs[j]["name"] == nm]
        if same:
            cs = same
        q = n.get("rotation")
        if q and len(cs) > 1:
            cs.sort(key=lambda j: -qdot(q, [objs[j]["rot"][0], objs[j]["rot"][2], -objs[j]["rot"][1], objs[j]["rot"][3]])
                    if objs[j]["rot"] else 0)
        cand[i] = cs
    used, moved, lost = set(), 0, 0
    for i in sorted(roots, key=lambda i: len(cand[i])):
        j = next((j for j in cand[i] if j not in used), None)
        if j is None:
            lost += 1
            continue
        used.add(j)
        x, y, z = objs[j]["pos"]
        new = [x, z, -y]
        n = g["nodes"][i]
        old = node_pos(n)
        if any(abs(a - b) > 0.01 for a, b in zip(old, new)):
            if "matrix" in n:
                n["matrix"][12:15] = new
            else:
                n["translation"] = new
            moved += 1
    print(_tr("py.oar2glb.var_region_0_objet_s_replace", moved, len(used), lost))


# ---------- 2. lanceur culture invariante ----------
def pe_platform(exe):
    d = Path(exe).read_bytes()
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    machine, nsec = struct.unpack_from("<HH", d, pe + 4)
    optsz = struct.unpack_from("<H", d, pe + 20)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    rva, size = struct.unpack_from("<II", d, opt + (96 if magic == 0x10B else 112) + 14 * 8)
    if machine == 0x8664:
        return "x64"
    if not rva:
        return "x86"
    sec = opt + optsz
    for i in range(nsec):
        vsz, va, rsz, raw = struct.unpack_from("<IIII", d, sec + i * 40 + 8)
        if va <= rva < va + max(vsz, rsz):
            flags = struct.unpack_from("<I", d, rva - va + raw + 16)[0]
            return "x86" if flags & 0x20002 else "anycpu"
    return "anycpu"


def ensure_config(convoar, launcher):
    # config du lanceur = config de convoar + loadFromRemoteSources (dist issu d'un ZIP téléchargé = "zone internet")
    src = convoar.with_name("convoar.exe.config")
    txt = src.read_text(encoding="utf-8-sig") if src.exists() else "<?xml version=\"1.0\"?>\n<configuration>\n</configuration>\n"
    tag = '<loadFromRemoteSources enabled="true"/>'
    if "loadFromRemoteSources" not in txt:
        if re.search(r"<runtime\s*>", txt):
            txt = re.sub(r"<runtime\s*>", "<runtime>\n    " + tag, txt, count=1)
        else:
            txt = txt.replace("</configuration>", "  <runtime>\n    " + tag + "\n  </runtime>\n</configuration>")
    dst = launcher.with_name("convoar_inv.exe.config")
    if not dst.exists() or dst.read_text(encoding="utf-8-sig") != txt:
        dst.write_text(txt, encoding="utf-8")
        print(_tr("py.oar2glb.lanceur_0_mis_a_jour_loadfromremotesources", dst.name))


def ensure_launcher(convoar):
    convoar = Path(convoar)
    launcher = convoar.with_name("convoar_inv.exe")
    if launcher.exists():
        ensure_config(convoar, launcher)
        return launcher
    win = os.environ.get("WINDIR", r"C:\Windows")
    csc = next((p for p in (Path(win, r"Microsoft.NET\Framework64\v4.0.30319\csc.exe"),
                            Path(win, r"Microsoft.NET\Framework\v4.0.30319\csc.exe")) if p.exists()), None)
    if not csc:
        sys.exit(_tr("py.oar2glb.erreur_csc_exe_net_framework_4"))
    plat = pe_platform(convoar)
    src = convoar.with_name("convoar_inv.cs")
    src.write_text(LAUNCHER_CS, encoding="utf-8")
    r = subprocess.run([str(csc), "/nologo", "/target:exe", f"/platform:{plat}", f"/out:{launcher}", str(src)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(_tr("py.oar2glb.erreur_compilation_du_lanceur_0_1", r.stdout, r.stderr))
    ensure_config(convoar, launcher)
    print(_tr("py.oar2glb.lanceur_0_compile_1", launcher, plat))
    return launcher


def commande_convoar(convoar, windows=None):
    """(debut de la commande, environnement ou None) : Windows : un convoar.exe passe par le lanceur convoar_inv.exe (il demande un vrai .exe),
    un script .py par python, tout autre programme tel quel ; ailleurs, un convoar.exe passe par Mono
    (LC_ALL=C : nombres en 0.5 ; LD_LIBRARY_PATH : bibliotheque openjpeg a cote de convoar.exe) ; un autre programme (script, convoar du PATH) est lance tel quel.
    windows=None : le systeme courant (le parametre sert aux tests)"""
    if (os.name == "nt") if windows is None else windows:
        suffixe = Path(convoar).suffix.lower()
        if suffixe == ".exe":
            return [str(ensure_launcher(convoar))], None
        return ([sys.executable, str(Path(convoar))] if suffixe == ".py" else [str(Path(convoar))]), None
    if str(convoar).lower().endswith(".exe"):
        mono = shutil.which("mono")
        if not mono:
            sys.exit(_tr("py.oar2glb.erreur_mono_introuvable_0", convoar))
        exe = Path(convoar).resolve()
        env = dict(os.environ, LC_ALL="C")
        env["LD_LIBRARY_PATH"] = str(exe.parent) + (os.pathsep + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
        return [mono, str(exe)], env
    return [str(Path(convoar))], None


def run_convoar(convoar, oar, outdir):
    tete, env = commande_convoar(convoar)
    args = tete + ["--outputdir", outdir.name, oar.name]   # options AVANT le fichier
    print(_tr("py.oar2glb.convoar"), " ".join(f'"{a}"' if " " in a else a for a in args))
    enc = "oem" if os.name == "nt" else "utf-8"
    p = subprocess.Popen(args, cwd=oar.parent, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding=enc, errors="replace")
    for line in p.stdout:
        print(line.rstrip())
    p.wait()
    print(_tr("py.oar2glb.convoar_code_retour_0", p.returncode))


# ---------- 3. lecture + contrôle ----------
MAX_RETRY = 2


def missing_images(outdir):
    gl = sorted(Path(outdir).glob("*.gltf"), key=lambda q: q.stat().st_mtime)
    if not gl:
        return []
    from urllib.parse import unquote
    g = load_gltf(gl[-1])
    return sorted({unquote(i["uri"]) for i in g.get("images", []) if "uri" in i and not i["uri"].startswith("data:")
                   and find_file(Path(outdir), unquote(i["uri"])) is None})


RX_VALEUR_TEXTE = re.compile(r'^(\s*(?:"(?:[^"\\]|\\.)*"\s*:\s*)?")(.*)("\s*,?\s*)$')


def reparer_barre_finale(txt):
    # 1.12.27 : convoar n'écrit pas doublée la barre oblique inverse qui termine un nom ("name": "banc\", au lieu de "banc\\",) : elle échappe le guillemet
    # fermant, la valeur avale la fin de la ligne et le JSON est invalide. Une valeur texte (une par ligne) qui finit par un nombre IMPAIR de barres est cassée : on
    # en ajoute une. Un fichier valide n'a jamais ce cas, il n'est donc pas touché (et la réparation n'est essayée que si la lecture normale échoue).
    sortie = []
    for ligne in txt.split("\n"):
        m = RX_VALEUR_TEXTE.match(ligne)
        if m:
            milieu = m.group(2)
            if (len(milieu) - len(milieu.rstrip("\\"))) % 2:
                ligne = m.group(1) + milieu + "\\" + m.group(3)
        sortie.append(ligne)
    return "\n".join(sortie)


def load_gltf(path):
    txt = path.read_text(encoding="utf-8", errors="replace")
    # les séquences valides (y compris la paire de deux barres) sont consommées d'un bloc : une barre isolée est doublée (1.12.27 : l'ancien motif cassait un nom comme C:\\x)
    txt = re.sub(r'\\(["\\/bfnrt]|u[0-9a-fA-F]{4})|\\', lambda m: m.group(0) if m.group(1) else "\\\\", txt)
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        txt2 = reparer_barre_finale(txt)
        try:
            g = json.loads(txt2)
            print(_tr("py.oar2glb.gltf_barres_reparees"))
            return g
        except json.JSONDecodeError as e:
            txt = txt2
            line = txt.splitlines()[e.lineno - 1] if e.lineno <= len(txt.splitlines()) else ""
            sys.exit(_tr("py.oar2glb.erreur_gltf_invalide_0_ligne_1", e, e.lineno, line.strip()[:120]))


def drop_empty_meshes(g):
    # 1.15.116 : convoar ecrit parfois un mesh sans « primitives » (mesh vide de l'OAR, uniqueHash = SHA-256 du vide). glTF exige au moins
    # une primitive : three.js (« reading 'length' ») et Blender (« couldn't parse ») refusent alors TOUT le fichier. On retire ces meshes,
    # on enleve le mesh (et skin / weights) des noeuds qui s'en servaient (leurs enfants restent, aucun noeud n'est retire) et on renumerote.
    meshes = g.get("meshes") or []
    vides = {i for i, m in enumerate(meshes) if not m.get("primitives")}
    if not vides:
        return 0
    neuf, k = {}, 0
    for i in range(len(meshes)):
        if i not in vides:
            neuf[i] = k
            k += 1
    noms = set()
    for n in g.get("nodes", []):
        if "mesh" not in n:
            continue
        if n["mesh"] in vides:
            noms.add(n.get("name") or "?")
            for c in ("mesh", "skin", "weights"):
                n.pop(c, None)
        elif n["mesh"] in neuf:
            n["mesh"] = neuf[n["mesh"]]
    g["meshes"] = [m for i, m in enumerate(meshes) if i not in vides]
    liste = sorted(noms)
    print(_tr("py.oar2glb.mesh_vide", len(vides), ", ".join(liste[:8]) + (" ..." if len(liste) > 8 else "") if liste else "-"))
    return len(vides)


def drop_empty_children(g):
    # 1.15.116 : glTF interdit une liste « children » vide ; remove_node (prims invisibles) et drop_far en laissaient une quand ils
    # retiraient le dernier enfant d'un noeud (erreur EMPTY_ENTITY du validateur de Khronos). Passe finale, avant l'ecriture du GLB.
    n = 0
    for nd in g.get("nodes", []):
        if "children" in nd and not nd["children"]:
            del nd["children"]
            n += 1
    return n


def check(g):
    tl = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
    errs = []
    for i, n in enumerate(g.get("nodes", [])):
        for k, l in (("translation", 3), ("rotation", 4), ("scale", 3), ("matrix", 16)):
            if k in n and len(n[k]) != l:
                errs.append(f"node {i} {k} = {n[k]}")
    for i, a in enumerate(g.get("accessors", [])):
        for k in ("min", "max"):
            if k in a and len(a[k]) != tl.get(a["type"], len(a[k])):
                errs.append(f"accessor {i} {k} = {a[k]}")
    if errs:
        sys.exit(_tr("py.oar2glb.erreur_0_vecteurs_de_mauvaise_taille", len(errs))
                 + "\n  ".join(errs[:5]))


def node_pos(n):
    if "translation" in n:
        return n["translation"]
    if "matrix" in n:
        return n["matrix"][12:15]
    return [0, 0, 0]


# ---------- matrices glTF (colonnes d'abord : indice = colonne * 4 + ligne) ----------
def quat_mat(q, s=(1, 1, 1), t=(0, 0, 0)):
    x, y, z, w = q
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m = [0.0] * 16
    for c in range(3):
        for k in range(3):
            m[c * 4 + k] = r[k][c] * s[c]
    m[12:15] = t
    m[15] = 1.0
    return m


def node_local(n):
    if "matrix" in n:
        return list(n["matrix"])
    return quat_mat(n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1]), n.get("translation", [0, 0, 0]))


def mat_mul(a, b):
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


def mat_inv(m):
    a = [[m[c * 4 + r] for c in range(4)] + [1.0 if r == i else 0.0 for i in range(4)] for r in range(4)]
    for i in range(4):
        piv = max(range(i, 4), key=lambda r: abs(a[r][i]))
        if abs(a[piv][i]) < 1e-12:
            return None
        a[i], a[piv] = a[piv], a[i]
        d = a[i][i]
        a[i] = [v / d for v in a[i]]
        for r in range(4):
            if r != i:
                f = a[r][i]
                a[r] = [v - f * w for v, w in zip(a[r], a[i])]
    return [a[r][4 + c] for c in range(4) for r in range(4)]


def mat_trs(m):
    # matrice -> (translation, rotation quaternion, échelle), sans cisaillement
    s = [math.sqrt(sum(m[c * 4 + r] ** 2 for r in range(3))) or 1.0 for c in range(3)]
    r = [[m[c * 4 + k] / s[c] for c in range(3)] for k in range(3)]
    tr = r[0][0] + r[1][1] + r[2][2]
    if tr > 0:
        k = math.sqrt(tr + 1) * 2
        q = [(r[2][1] - r[1][2]) / k, (r[0][2] - r[2][0]) / k, (r[1][0] - r[0][1]) / k, k / 4]
    elif r[0][0] > r[1][1] and r[0][0] > r[2][2]:
        k = math.sqrt(1 + r[0][0] - r[1][1] - r[2][2]) * 2
        q = [k / 4, (r[0][1] + r[1][0]) / k, (r[0][2] + r[2][0]) / k, (r[2][1] - r[1][2]) / k]
    elif r[1][1] > r[2][2]:
        k = math.sqrt(1 + r[1][1] - r[0][0] - r[2][2]) * 2
        q = [(r[0][1] + r[1][0]) / k, k / 4, (r[1][2] + r[2][1]) / k, (r[0][2] - r[2][0]) / k]
    else:
        k = math.sqrt(1 + r[2][2] - r[0][0] - r[1][1]) * 2
        q = [(r[0][2] + r[2][0]) / k, (r[1][2] + r[2][1]) / k, k / 4, (r[1][0] - r[0][1]) / k]
    return list(m[12:15]), q, s


def rot_vec(q, v):
    m = quat_mat(q)
    return [sum(m[c * 4 + r] * v[c] for c in range(3)) for r in range(3)]


def separer_partages(g):
    """1.16.14 : convoar donne parfois une meme piece a deux objets (un noeud enfant de deux parents : glTF invalide, gltfpack le refuse et la page ne montre la piece que dans un des deux) :
    chacun recoit la sienne. Rend le nombre de pieces recopiees."""
    noeuds, vus, n = g.get("nodes", []), set(), 0

    def copie(k, haut=()):
        if k in haut:
            raise ValueError("glTF : boucle")
        x = copy.deepcopy(noeuds[k])
        if x.get("children"):
            x["children"] = [copie(c, haut + (k,)) for c in x["children"]]
        noeuds.append(x)
        return len(noeuds) - 1
    pile = [s["nodes"] for s in g.get("scenes", [])[:1] if s.get("nodes")]
    while pile:
        fils = pile.pop()
        for i, c in enumerate(fils):
            if c in vus:
                fils[i] = copie(c)
                n += 1
            else:
                vus.add(c)
                if noeuds[c].get("children"):
                    pile.append(noeuds[c]["children"])
    return n


class Tree:
    # parents et matrices monde des nœuds d'un glTF
    def __init__(self, g):
        self.g, self.parent, self._w = g, {}, {}
        for i, n in enumerate(g.get("nodes", [])):
            for c in n.get("children", []):
                self.parent[c] = i

    def world(self, i):
        if i not in self._w:
            m = node_local(self.g["nodes"][i])
            self._w[i] = mat_mul(self.world(self.parent[i]), m) if i in self.parent else m
        return self._w[i]

    def pos_os(self, i):
        w = self.world(i)
        return [w[12], -w[14], w[13]]       # glTF (X, Y, Z) -> OpenSim (x, y, z) = (X, -Z, Y)


# ---------- correspondance nœud GLB <-> objets de l'OAR ----------
def node_uuids(g):
    # UUID lisibles dans chaque nœud : nom, extras, nom/extras du mesh, matériaux, images
    out = {}
    for i, n in enumerate(g.get("nodes", [])):
        s = [n.get("name", ""), json.dumps(n.get("extras", ""))]
        if "mesh" in n:
            me = g["meshes"][n["mesh"]]
            s += [me.get("name", ""), json.dumps(me.get("extras", ""))]
            for pr in me.get("primitives", []):
                if "material" in pr:
                    s.append(json.dumps(g["materials"][pr["material"]]))
        for u in UUID_RX.findall(" ".join(map(str, s))):
            out.setdefault(u.lower(), []).append(i)
    return out


def nom_cle(s):
    # 1.15.227 : nom de prim comparable : sans espace aux bouts (convoar garde celle de « Fire Prim »), espaces multiples réduits, sans casse
    return " ".join(str(s or "").split()).casefold()


def match_nodes(g, scan):
    # {uuid de la partie: (nœud, méthode)} ; méthodes : « UUID du prim », « UUID du mesh », « nom + position »
    tree, uu = Tree(g), node_uuids(g)
    names = {}
    for i, n in enumerate(g.get("nodes", [])):
        if n.get("name"):
            names.setdefault(nom_cle(n["name"]), []).append(i)
    # 1.15.264 : noeuds de meme nom ranges par cases de 2,1 m : seuls ceux qui sont a portee (2 m) de la partie sont compares. Avant, chaque partie etait
    # comparee a tous les noeuds de son nom : 40 s par appel dans une region de 12 000 parties souvent nommees « Primitive », une dizaine d'appels par conversion
    cases, pas, posn = {}, 2.1, {}

    def proches(cand, p, gp):
        k = id(cand)
        if k not in cases:
            c = cases[k] = {}
            for i in cand:
                q = posn.get(i)
                if q is None:
                    q = posn[i] = tree.pos_os(i)
                if all(math.isfinite(v) for v in q):
                    c.setdefault(tuple(int(v // pas) for v in q), []).append(i)
        out = set()
        for s in (p, gp):
            if not all(math.isfinite(v) for v in s):
                continue
            x, y, z = (int(v // pas) for v in s)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        out.update(cases[k].get((x + dx, y + dy, z + dz), ()))
        return out
    res, used = {}, set()
    for grp in scan["groups"]:
        for p in grp["parts"]:
            cand, how, par_prim = [], None, False
            if p["uuid"] in uu:
                cand, how, par_prim = uu[p["uuid"]], _tr("py.oar2glb.uuid_du_prim"), True
            elif p["mesh"] and p["mesh"] in uu:
                cand, how = uu[p["mesh"]], _tr("py.oar2glb.uuid_du_mesh")
            elif nom_cle(p["name"]) in names:
                cand, how = names[nom_cle(p["name"])], "nom + position"
            if not cand:
                continue
            if par_prim and len(cand) == 1:      # 1.15.222 : ne plus comparer au texte traduit (en anglais, le raccourci ne partait jamais)
                res[p["uuid"]] = (cand[0], how)
                used.add(cand[0])
                continue
            def dist(i):
                q = posn[i]
                return min(math.dist(q, p["wpos"]), math.dist(q, grp["parts"][0]["gpos"]))
            pr = proches(cand, p["wpos"], grp["parts"][0]["gpos"])
            free = [i for i in pr if i not in used]
            if not free and all(i in used for i in cand):      # tous deja pris : on accepte un noeud deja pris (comme avant)
                free = list(pr)
            if not free:
                continue
            best = min(free, key=lambda i: (round(dist(i), 2), i))      # à égalité : ordre des nœuds = ordre de l'OAR
            if dist(best) <= 2.0:
                res[p["uuid"]] = (best, how)
                used.add(best)
    return res


def match_secours(g, scan, parts, match):
    # 1.15.224 / 1.15.227 : prims animees que match_nodes n'a pas retrouvees. Rattrapage : parmi les nœuds a maillage pas encore pris, a moins de 0,6 m,
    # celui dont le nom ressemble (l'un commence par l'autre, apres nom_cle), le plus proche. Complete match (en place). Rend les prims toujours sans nœud.
    # Pas de test de dimensions : convoar ecrit dans les accesseurs le min / max du tampon de sommets commun, pas celui du maillage.
    manque = [p for p in parts if p["uuid"] not in match]
    if not manque:
        return []
    tree, nodes = Tree(g), g.get("nodes", [])
    pris = {v[0] for v in match.values()}
    reste = []
    for p in manque:
        voulu, meilleur = nom_cle(p["name"]), None
        for i in range(len(nodes)):
            if i in pris or "mesh" not in nodes[i]:
                continue
            nm = nom_cle(nodes[i].get("name"))
            if not voulu or not nm or not (nm.startswith(voulu) or voulu.startswith(nm)):
                continue
            d = math.dist(tree.pos_os(i), p["wpos"])
            if d <= 0.6 and (meilleur is None or d < meilleur[0]):
                meilleur = (d, i)
        if meilleur is None:
            reste.append(p)
        else:
            match[p["uuid"]] = (meilleur[1], "nom proche + position")
            pris.add(meilleur[1])
    return reste


def voisins_texte(g, scan, match, p, n=4):
    # 1.15.225 : diagnostic d'une prim sans nœud : les n nœuds a maillage les plus proches (nom, distance, dimensions, partie qui l'a deja pris)
    tree, nodes = Tree(g), g.get("nodes", [])
    pris = {v[0]: q["name"] for grp in scan["groups"] for q in grp["parts"] for v in [match.get(q["uuid"])] if v}
    liste = sorted((math.dist(tree.pos_os(i), p["wpos"]), i) for i in range(len(nodes)) if "mesh" in nodes[i])[:n]
    out = []
    for d, i in liste:
        out.append("#%d '%s' d=%.2f%s" % (i, nodes[i].get("name", ""), d, " pris par '%s'" % pris[i] if i in pris else " libre"))
    return " | ".join(out)


# ---------- matériaux invisibles ----------
def material_invisible(g, mi, cache):
    if mi not in cache:
        m = g["materials"][mi]
        a = (m.get("pbrMetallicRoughness") or {}).get("baseColorFactor")
        inv = bool(a and len(a) == 4 and a[3] <= 0.004)
        if not inv:
            s = [json.dumps(m)]
            ti = ((m.get("pbrMetallicRoughness") or {}).get("baseColorTexture") or {}).get("index")
            if ti is not None and ti < len(g.get("textures", [])):
                src = g["textures"][ti].get("source")
                if src is not None and src < len(g.get("images", [])):
                    s.append(json.dumps({k: v for k, v in g["images"][src].items() if k != "uri" or not str(v).startswith("data:")}))
            inv = any(u in " ".join(s).lower() for u in INVISIBLE_TEX)
        cache[mi] = inv
    return cache[mi]


def node_all_invisible(g, n, cache):
    if "mesh" not in n:
        return False
    prims = g["meshes"][n["mesh"]].get("primitives", [])
    return bool(prims) and all("material" in p and material_invisible(g, p["material"], cache) for p in prims)


def remove_node(g, i):
    n = g["nodes"][i]
    if n.get("children"):
        n.pop("mesh", None)         # les enfants restent
        return
    for sc in g.get("scenes", []):
        sc["nodes"] = [k for k in sc.get("nodes", []) if k != i]
    for o in g["nodes"]:
        if i in o.get("children", []):
            o["children"] = [k for k in o["children"] if k != i]
    n.pop("mesh", None)


def rig_box_roots(scan):
    # boîtes racines d'animesh : prim simple (pas un mesh) racine d'un objet dont TOUTES les autres parties sont des meshes
    # riggés. Invisible en jeu (cadre de l'animal), mais pas forcément alpha 0 dans l'OAR : convoar la sort en boîte laiteuse.
    out = set()
    for grp in scan["groups"]:
        ps = grp["parts"]
        sk = lambda q: bool(q["mesh"] and (scan["skins"].get(q["mesh"]) or {}).get("bsm"))
        if len(ps) > 1 and ps[0]["mesh"] is None and all(sk(q) for q in ps[1:]):
            out.add(ps[0]["uuid"])
    return out


def remove_invisible(g, scan, match):
    # prims entièrement transparents : par l'OAR (faces alpha 0 / texture invisible), par les matériaux du GLB,
    # et boîtes racines d'animesh. convoar sort un nœud par partie : on retire le nœud de la partie.
    cache, victims = {}, {}
    boxes = rig_box_roots(scan)
    for grp in scan["groups"]:
        for p in grp["parts"]:
            if p["uuid"] in match and (p["invisible"] or p["uuid"] in boxes):
                victims.setdefault(match[p["uuid"]][0], _tr("py.oar2glb.boite_racine_d_animesh") if p["uuid"] in boxes and not p["invisible"] else "transparent (OAR)")
    for i, n in enumerate(g.get("nodes", [])):
        if i not in victims and node_all_invisible(g, n, cache):
            victims[i] = _tr("py.oar2glb.materiaux_transparents_glb")
    for i in sorted(victims):
        print(_tr("py.oar2glb.invisible_node_0_1_retire_2", i, g['nodes'][i].get('name', '?'), victims[i]))
        remove_node(g, i)
    return len(victims)


# ---------- meshes riggés ----------
class ExtraBuffer:
    # données ajoutées en mémoire (accesseurs recalculés), placées dans un buffer final en data: URI
    def __init__(self, g):
        self.g, self.data, self.idx = g, bytearray(), len(g.get("buffers", []))

    def add_vec3(self, pts):
        g = self.g
        g.setdefault("bufferViews", []).append({"buffer": self.idx, "byteOffset": len(self.data), "byteLength": len(pts) * 12, "target": 34962})
        for p in pts:
            self.data += struct.pack("<3f", *p)
        acc = {"bufferView": len(g["bufferViews"]) - 1, "componentType": 5126, "count": len(pts), "type": "VEC3"}
        if pts:
            acc["min"] = [min(p[k] for p in pts) for k in range(3)]
            acc["max"] = [max(p[k] for p in pts) for k in range(3)]
        g.setdefault("accessors", []).append(acc)
        return len(g["accessors"]) - 1

    def add_vec2(self, pts):
        g = self.g
        g.setdefault("bufferViews", []).append({"buffer": self.idx, "byteOffset": len(self.data), "byteLength": len(pts) * 8, "target": 34962})
        for p in pts:
            self.data += struct.pack("<2f", *p)
        g.setdefault("accessors", []).append({"bufferView": len(g["bufferViews"]) - 1, "componentType": 5126, "count": len(pts), "type": "VEC2"})
        return len(g["accessors"]) - 1

    def add_indices(self, idx):
        g = self.g
        big = bool(idx) and max(idx) > 65535
        fmt, size, ct = ("I", 4, 5125) if big else ("H", 2, 5123)
        g.setdefault("bufferViews", []).append({"buffer": self.idx, "byteOffset": len(self.data), "byteLength": len(idx) * size, "target": 34963})
        self.data += struct.pack(f"<{len(idx)}{fmt}", *idx)
        self.data += b"\x00" * ((4 - len(self.data) % 4) % 4)
        g.setdefault("accessors", []).append({"bufferView": len(g["bufferViews"]) - 1, "componentType": ct, "count": len(idx), "type": "SCALAR"})
        return len(g["accessors"]) - 1

    def add_blob(self, blob):
        # octets quelconques (une image) : renvoie l'indice du bufferView
        g = self.g
        self.data += b"\x00" * ((4 - len(self.data) % 4) % 4)
        g.setdefault("bufferViews", []).append({"buffer": self.idx, "byteOffset": len(self.data), "byteLength": len(blob)})
        self.data += blob
        return len(g["bufferViews"]) - 1

    def finish(self):
        if self.data:
            self.g.setdefault("buffers", []).append({"byteLength": len(self.data),
                                                     "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(self.data)).decode()})


def read_vec3(g, base, cache, ai):
    a = g["accessors"][ai]
    if a.get("componentType") != 5126 or a.get("type") != "VEC3" or "sparse" in a or "bufferView" not in a:
        raise ValueError(_tr("py.oar2glb.accesseur_0_non_gere_float_vec3", ai))
    bv = g["bufferViews"][a["bufferView"]]
    bi = bv.get("buffer", 0)
    if bi not in cache:
        cache[bi] = read_uri(g["buffers"][bi]["uri"], base)
    data, stride = cache[bi], bv.get("byteStride") or 12
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from("<3f", data, off + k * stride) for k in range(a["count"])]


def inv3(a):
    c = [[a[1][1] * a[2][2] - a[1][2] * a[2][1], a[0][2] * a[2][1] - a[0][1] * a[2][2], a[0][1] * a[1][2] - a[0][2] * a[1][1]],
         [a[1][2] * a[2][0] - a[1][0] * a[2][2], a[0][0] * a[2][2] - a[0][2] * a[2][0], a[0][2] * a[1][0] - a[0][0] * a[1][2]],
         [a[1][0] * a[2][1] - a[1][1] * a[2][0], a[0][1] * a[2][0] - a[0][0] * a[2][1], a[0][0] * a[1][1] - a[0][1] * a[1][0]]]
    det = a[0][0] * c[0][0] + a[0][1] * c[1][0] + a[0][2] * c[2][0]
    return None if abs(det) < 1e-12 else [[v / det for v in row] for row in c]


def rigged_scale_mode(node, scale):
    # comment convoar a appliqué l'échelle du prim : « nœud » (scale du nœud GLB), « cuite » (dans les sommets) ou « aucune »
    exp = (scale[0], scale[2], scale[1])        # axes glTF
    s = node.get("scale")
    if "matrix" in node:
        s = mat_trs(node["matrix"])[2]
    if s and any(abs(v - 1) > 1e-4 for v in s):
        return _tr("py.oar2glb.nud")
    return "cuite" if any(abs(v - 1) > 1e-4 for v in exp) else _tr("py.oar2glb.aucune")


def union_domain(dom):
    # (min, max) englobant les domaines de position des sous-maillages, ou None
    if not dom:
        return None
    lo = [min(d[0][k] for d in dom) for k in range(3)]
    hi = [max(d[1][k] for d in dom) for k in range(3)]
    return lo, hi


def read_acc(g, base, cache, ai, n):
    a = g["accessors"][ai]
    if a.get("componentType") != 5126 or a.get("type") != f"VEC{n}" or "sparse" in a or "bufferView" not in a:
        raise ValueError(_tr("py.oar2glb.accesseur_0_non_gere", ai))
    bv = g["bufferViews"][a["bufferView"]]
    bi = bv.get("buffer", 0)
    if bi not in cache:
        cache[bi] = read_uri(g["buffers"][bi]["uri"], base)
    stride = bv.get("byteStride") or 4 * n
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    return [struct.unpack_from(f"<{n}f", cache[bi], off + k * stride) for k in range(a["count"])]


def rig_mesh(g, base, cache, part, bsm, ni, raw):
    # Un mesh riggé est reconstruit depuis son .llmesh dans l'OAR (positions, normales, UV, triangles, domaine de position) :
    # la géométrie que convoar écrit pour ces meshes est inutilisable (mêmes étendues et mêmes nombres de sommets pour des
    # animaux différents, échelle cuite inconnue de l'OAR). L'échelle du prim est ignorée ; bind_shape_matrix s'applique.
    # Les matériaux viennent du nœud GLB (face i du mesh = primitive i). -> (mesh, points, "asset") ou message d'erreur
    node = g["nodes"][ni]
    if "mesh" not in node:
        return _tr("py.oar2glb.le_nud_n_a_pas_de")
    geo = llmesh_geometry(raw) if raw else None
    if not geo or not any(geo):
        return _tr("py.oar2glb.geometrie_du_llmesh_illisible")
    lin = [[bsm[0], bsm[4], bsm[8]], [bsm[1], bsm[5], bsm[9]], [bsm[2], bsm[6], bsm[10]]]
    t = bsm[12:15]
    li = inv3(lin)
    if li is None:
        return _tr("py.oar2glb.bind_shape_matrix_non_inversible")
    old = g["meshes"][node["mesh"]]
    oprims = old.get("primitives", [])
    prims, allp, nv = [], [], 0
    for i, sm in enumerate(geo):
        if not sm:
            continue
        pts = []
        for x, y, z in sm["pos"]:
            pts.append([lin[0][0] * x + lin[0][1] * y + lin[0][2] * z + t[0],
                        lin[2][0] * x + lin[2][1] * y + lin[2][2] * z + t[2],
                        -(lin[1][0] * x + lin[1][1] * y + lin[1][2] * z + t[1])])
        pr = {"attributes": {}, "_pts": pts, "_idx": [k for k in sm["tri"] if k < len(pts)]}
        if sm["nor"]:
            ns = []
            for v in sm["nor"]:
                nx, ny, nz = (sum(li[j][k] * v[j] for j in range(3)) for k in range(3))
                ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                ns.append([nx / ln, nz / ln, -ny / ln])
            pr["_nrm"] = ns
        if sm["uv"]:
            flip = True                      # UV de Second Life : v vers le haut ; glTF : v vers le bas
            if i < len(oprims) and "TEXCOORD_0" in oprims[i].get("attributes", {}):
                try:
                    cu = read_acc(g, base, cache, oprims[i]["attributes"]["TEXCOORD_0"], 2)
                    if len(cu) == len(sm["uv"]):
                        m = min(len(cu), 16)
                        e_raw = sum(abs(cu[k][1] - sm["uv"][k][1]) for k in range(m))
                        e_flip = sum(abs(cu[k][1] - (1 - sm["uv"][k][1])) for k in range(m))
                        flip = e_flip <= e_raw
                except Exception:
                    pass
            pr["_uv"] = [(u, 1.0 - v if flip else v) for u, v in sm["uv"]]
        mat = oprims[i] if i < len(oprims) else (oprims[-1] if oprims else None)
        if mat is not None and "material" in mat:
            pr["material"] = mat["material"]
        prims.append(pr)
        allp += pts
        nv += len(pts)
    if not allp:
        return _tr("py.oar2glb.aucune_geometrie")
    mesh = {k: v for k, v in old.items() if k != "primitives"}
    mesh["primitives"] = prims
    oldn = sum(g["accessors"][pr["attributes"]["POSITION"]]["count"] for pr in oprims if "POSITION" in pr.get("attributes", {}))
    print(_tr("py.oar2glb.rigge_0_reconstruit_depuis_l_oar", part['name'], len(prims), nv, sum(len(p['_idx']) for p in prims) // 3, len(oprims), oldn, fmt3(part['scale'] or [1, 1, 1]), fmt3([math.sqrt(sum(bsm[c * 4 + r] ** 2 for r in range(3))) for c in range(3)])))
    return mesh, allp, "asset"


PLACED = []
PLACED_NODES = set()


def node_aabb(g, tree, i):
    # boîte englobante monde (glTF) d'un nœud d'après les min/max de ses accesseurs POSITION, sans lire les sommets
    n = g["nodes"][i]
    if "mesh" not in n:
        return None
    lo, hi = [1e30] * 3, [-1e30] * 3
    for pr in g["meshes"][n["mesh"]].get("primitives", []):
        a = g["accessors"][pr["attributes"]["POSITION"]] if "POSITION" in pr.get("attributes", {}) else None
        if not a or "min" not in a or "max" not in a:
            continue
        lo = [min(lo[k], a["min"][k]) for k in range(3)]
        hi = [max(hi[k], a["max"][k]) for k in range(3)]
    if lo[0] > hi[0]:
        return None
    w = tree.world(i)
    pts = [[w[r] * x + w[4 + r] * y + w[8 + r] * z + w[12 + r] for r in range(3)] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]


def report_buried(g):
    # pour chaque animal posé : objets du GLB dont la boîte englobante contient le centre de l'animal (animal enfoui ?)
    tree = Tree(g)
    boxes = {}
    for i, n in enumerate(g["nodes"]):
        if n.get("name", "").startswith("REPERE") or i in PLACED_NODES:
            continue
        b = node_aabb(g, tree, i)
        if b:
            boxes[i] = b
    for name, gx, gy, ground, ext in PLACED:
        c = [gx, ground + ext[2] / 2, -gy]
        inside = sorted(((math.prod(b[1][k] - b[0][k] for k in range(3)), i) for i, b in boxes.items()
                         if all(b[0][k] <= c[k] <= b[1][k] for k in range(3))))
        txt = ", ".join(f"'{g['nodes'][i].get('name', '?')[:30]}' (sommet {boxes[i][1][1]:.1f} m)" for _, i in inside[:3])
        print(_tr("py.oar2glb.controle_0_pieds_a_1_2f", name, ground, c[1]) + (_tr("py.oar2glb.dans_la_boite_de_0_objet", len(inside), txt) if inside else _tr("py.oar2glb.libre_aucune_boite_d_objet_ne")))


def add_beacons(g, ebuf):
    # option --markers : un mât rouge de 15 m à chaque animal posé, pour le retrouver dans le viewer
    g.setdefault("materials", []).append({"name": "repere", "pbrMetallicRoughness": {"baseColorFactor": [1, 0, 0, 1], "metallicFactor": 0},
                                          "emissiveFactor": [1, 0, 0], "doubleSided": True})
    mat = len(g["materials"]) - 1
    h, w = 15.0, 0.15
    pts = [(x, y, z) for x in (-w, w) for y in (0, h) for z in (-w, w)]
    idx = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    pa = ebuf.add_vec3(pts)
    g["bufferViews"].append({"buffer": ebuf.idx, "byteOffset": len(ebuf.data), "byteLength": len(idx) * 2, "target": 34963})
    ebuf.data += struct.pack(f"<{len(idx)}H", *idx)
    ebuf.data += b"\x00\x00" * (len(idx) % 2)
    g["accessors"].append({"bufferView": len(g["bufferViews"]) - 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"})
    g["meshes"].append({"name": "repere", "primitives": [{"attributes": {"POSITION": pa}, "indices": len(g["accessors"]) - 1, "material": mat}]})
    mi = len(g["meshes"]) - 1
    for name, gx, gy, ground, ext in PLACED:
        g["nodes"].append({"name": f"REPERE {name} ({ext[0]:.1f} x {ext[2]:.1f} x {ext[1]:.1f} m)", "mesh": mi, "translation": [gx, ground, -gy]})
        g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    print(_tr("py.oar2glb.reperes_0_mat_s_rouge_s", len(PLACED)))


MAX_ANIMAL, MIN_ANIMAL = 12.0, 0.1       # garde-fou : un animal fait entre 10 cm et 12 m dans sa plus grande dimension


def place_rigged_group(g, base, cache, extra, tree, grp, items):
    # items : [(partie riggée, bind_shape, nœud GLB)] d'UN objet. Les morceaux d'un même animal (chacun avec sa
    # bind_shape_matrix) partagent le même repère : on les déplace ENSEMBLE (même décalage, même rotation), sans
    # jamais les poser séparément. Retourne le nombre de morceaux corrigés.
    built = []
    for part, bsm, ni, raw in items:
        r = rig_mesh(g, base, cache, part, bsm, ni, raw)
        if isinstance(r, str):
            print(_tr("py.oar2glb.rigge_0_1_non_corrige", part['name'], r))
        else:
            built.append((part, ni) + r)
    if not built:
        return 0
    allp = [p for b in built for p in b[3]]
    lo = [min(p[k] for p in allp) for k in range(3)]
    hi = [max(p[k] for p in allp) for k in range(3)]
    root = grp["parts"][0]
    ext = [hi[k] - lo[k] for k in range(3)]
    if max(ext) > MAX_ANIMAL or max(ext) < MIN_ANIMAL:
        print(_tr("py.oar2glb.rigge_0_taille_obtenue_1_2f", root['name'], ext[0], ext[2], ext[1], MIN_ANIMAL, MAX_ANIMAL))
        return 0
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2          # centré à l'horizontale sur la racine
    gx, gy, gz = root["gpos"]
    q = root["rot"] or [0, 0, 0, 1]
    pq = built[0][0]["rot"] if built[0][0] is not root and built[0][0]["rot"] else [0, 0, 0, 1]
    a, b = q, pq                                                 # rotation monde du 1er morceau = racine x enfant
    q = [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
         a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]]
    rot = [q[0], q[2], -q[1], q[3]]                              # repère glTF, appliquée à tous les morceaux
    corners = [rot_vec(rot, [x, y, z]) for x in (lo[0] - cx, hi[0] - cx) for y in (lo[1], hi[1]) for z in (lo[2] - cz, hi[2] - cz)]
    yoff = min(c[1] for c in corners)
    # sol : le dessous de la boîte racine (prim simple posé au sol) ; racine elle-même riggée : sa position
    if root["mesh"] is None and root["scale"]:
        ground, src = gz - root["scale"][2] / 2, _tr("py.oar2glb.dessous_de_la_boite_racine")
    else:
        ground, src = gz, _tr("py.oar2glb.altitude_de_la_racine")
    for part, ni, mesh, pts, mode in built:
        for pr in mesh["primitives"]:
            if "_pts" in pr:
                pr["attributes"]["POSITION"] = extra.add_vec3([[p[0] - cx, p[1], p[2] - cz] for p in pr.pop("_pts")])
            if "_nrm" in pr:
                pr["attributes"]["NORMAL"] = extra.add_vec3(pr.pop("_nrm"))
            if "_uv" in pr:
                pr["attributes"]["TEXCOORD_0"] = extra.add_vec2(pr.pop("_uv"))
            if "_idx" in pr:
                pr["indices"] = extra.add_indices(pr.pop("_idx"))
        g["meshes"].append(mesh)
        node = g["nodes"][ni]
        PLACED_NODES.add(ni)
        node["mesh"] = len(g["meshes"]) - 1
        w = quat_mat(rot, t=[gx, ground - yoff, -gy])
        if ni in tree.parent:
            inv = mat_inv(tree.world(tree.parent[ni]))
            if inv:
                w = mat_mul(inv, w)
        tr, qq, _ = mat_trs(w)
        node.pop("matrix", None)
        node.pop("scale", None)
        node["translation"], node["rotation"] = tr, qq
        tree._w.clear()
    ext = [hi[k] - lo[k] for k in range(3)]
    PLACED.append((root["name"], gx, gy, ground, ext))
    print(_tr("py.oar2glb.rigge_0_1_morceau_x_echelle", root['name'], len(built), built[0][4], ext[0], ext[2], ext[1], gx, gy, ground, src))
    return len(built)


def repair(g, base, scan, keep_invisible, reperes=False):
    match = match_nodes(g, scan)
    extra, cache, tree = ExtraBuffer(g), {}, Tree(g)
    n_rig = n_inv = 0
    for grp in scan["groups"]:
        items = []
        for p in grp["parts"]:
            sk = scan["skins"].get(p["mesh"]) if p["mesh"] else None
            if not sk or not sk["bsm"]:
                if sk and sk["err"]:
                    print(_tr("py.oar2glb.rigge_0_1_ignore", p['name'], sk['err']))
                continue
            if p["uuid"] not in match:
                print(_tr("py.oar2glb.rigge_0_1_nud_glb_introuvable", p['name'], p['uuid']))
                continue
            items.append((p, sk["bsm"], match[p["uuid"]][0], sk.get("raw")))
        if items:
            n_rig += place_rigged_group(g, base, cache, extra, tree, grp, items)
    if reperes and PLACED:
        add_beacons(g, extra)
    extra.finish()
    if not keep_invisible:
        n_inv = remove_invisible(g, scan, match)
    for grp in scan["groups"]:        # 1.15.231 : boites a sons (Grey) remplacees par des zones musique (sons_sources)
        for p in grp["parts"]:
            if p.get("son_retirer") and p["uuid"] in match:
                print(_tr("py.oar2glb.son_boite_retiree", match[p["uuid"]][0], p["name"]))
                remove_node(g, match[p["uuid"]][0])
    if PLACED:
        report_buried(g)
    print(_tr("py.oar2glb.correctif_0_mesh_es_rigge_s", n_rig, n_inv))
    return n_rig, n_inv


# ---------- sculpts : coordonnee v retournee ----------
class _Tampons:
    # tampons du glTF lus a la demande : un fichier .bin est projete en memoire (jamais lu en entier), un data: URI est decode une fois
    def __init__(self, g, base):
        self.g, self.base, self.cache, self.ouverts = g, base, {}, []

    def get(self, bi):
        if bi not in self.cache:
            uri = self.g["buffers"][bi]["uri"]
            if uri.startswith("data:"):
                self.cache[bi] = read_uri(uri, self.base)
            else:
                import mmap
                from urllib.parse import unquote
                hit = find_file(self.base, unquote(uri))
                if not hit:
                    raise ValueError(uri)
                f = open(str(hit), "rb")
                self.ouverts.append(f)
                self.cache[bi] = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
            if len(self.cache[bi]) == 0:
                raise ValueError(uri)
        return self.cache[bi]

    def fermer(self):
        for b in list(self.cache.values()):
            if hasattr(b, "close"):
                b.close()
        for f in self.ouverts:
            f.close()
        self.cache, self.ouverts = {}, []

    def lire(self, ai, fmt, ids=None):
        # elements de l'accesseur ai (format struct fmt, par exemple "<3f"), tous ou ceux des indices ids
        g = self.g
        a = g["accessors"][ai]
        if "sparse" in a or "bufferView" not in a:
            raise ValueError(_tr("py.oar2glb.accesseur_0_non_gere", ai))
        bv = g["bufferViews"][a["bufferView"]]
        data = self.get(bv.get("buffer", 0))
        taille = struct.calcsize(fmt)
        stride = bv.get("byteStride") or taille
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        res = []
        for k in (range(a["count"]) if ids is None else ids):
            if k < 0 or k >= a["count"]:
                raise ValueError(_tr("py.oar2glb.accesseur_0_non_gere", ai))
            res.append(struct.unpack_from(fmt, data, off + k * stride))
        return res


def sculpt_uv_matrice(t):
    # 1.15.77 : (A, c) tels que UV corrige = A (UV - c) + c ; t = (repeatU, repeatV, offsetU, offsetV, rotation) de la face.
    # TransformTexCoords (libopenmetaverse) : U = (x cos + y sin) repeatU + offsetU + 0,5 ; V = (-x sin + y cos) repeatV + offsetV + 0,5, avec x, y = uv - 0,5 ;
    # soit UV = M (uv - 0,5) + c ; retourner v avant la transformation donne A = M F M^-1, F = diag(1, -1). Repetition nulle : ValueError.
    ru, rv, ou, ov, rot = t
    co, si = math.cos(rot), math.sin(rot)
    m = [[co * ru, si * ru], [-si * rv, co * rv]]
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    if abs(det) < 1e-12:
        raise ValueError("repeat 0")
    inv = [[m[1][1] / det, -m[0][1] / det], [-m[1][0] / det, m[0][0] / det]]
    a = [[m[i][0] * inv[0][j] - m[i][1] * inv[1][j] for j in range(2)] for i in range(2)]
    return a, (0.5 + ou, 0.5 + ov)


# ---------- 1.15.193 : plantes de sculpt recalees sur la texture ----------
PLANTES_SEUIL_BORD_RECALE = 0.03     # part de pixels opaques sur la ligne de bord de carte quand la premiere rangee tombe sur un entier : texture a marges transparentes
PLANTES_SEUIL_BORD_ACTUEL = 0.10     # idem a la phase actuelle : au-dessous, le defaut serait invisible, on ne touche a rien


def plantes_analyse(uv, pos):
    # Grille reguliere (nu x nv sommets) dont certaines rangees sont ecrasees en un point (separateurs de touffes) : une plante = suite de rangees
    # non ecrasees. Rend {"dec": decalage de v par sommet, "ph": phase de la premiere plante, "tex": periodes couvertes par sa premiere plante,
    # "nb": nombre de plantes} ou None. Le decalage d'une plante ramene sa premiere rangee sur l'entier le plus proche ; les rangees ecrasees
    # suivent la plante voisine (premiere moitie de la suite : la precedente, seconde moitie : la suivante).
    n = len(uv)
    rangs = {}
    for k, p in enumerate(uv):
        rangs.setdefault(round(p[1], 4), []).append(k)
    vs = sorted(rangs)
    us = {round(p[0], 4) for p in uv}
    if n < 20 or len(vs) < 3 or len(us) * len(vs) != n:
        return None
    pas = (vs[-1] - vs[0]) / (len(vs) - 1)
    if pas <= 0 or any(abs((vs[k + 1] - vs[k]) - pas) > 0.02 * pas + 2e-4 for k in range(len(vs) - 1)):
        return None
    ecrasee = []
    for v in vs:
        ids = rangs[v]
        ecrasee.append(max(max(pos[i][a] for i in ids) - min(pos[i][a] for i in ids) for a in range(3)) < 1e-4)
    segs, k = [], 0
    while k < len(vs):
        if ecrasee[k]:
            k += 1
            continue
        j = k
        while j + 1 < len(vs) and not ecrasee[j + 1]:
            j += 1
        segs.append((k, j))
        k = j + 1
    if not segs:
        return None
    delta = [round(vs[s[0]]) - vs[s[0]] for s in segs]
    dec = [0.0] * len(vs)
    for si, (k0, k1) in enumerate(segs):
        for r in range(k0, k1 + 1):
            dec[r] = delta[si]
    for si in range(len(segs) + 1):
        a = segs[si - 1][1] + 1 if si > 0 else 0
        z = segs[si][0] - 1 if si < len(segs) else len(vs) - 1
        m = z - a + 1
        if m <= 0:
            continue
        moitie = 0 if si == 0 else (m if si == len(segs) else (m + 1) // 2)
        for r in range(a, z + 1):
            dec[r] = delta[si - 1] if r - a < moitie else delta[si]
    par_v = {v: dec[i] for i, v in enumerate(vs)}
    k0, k1 = segs[0]
    return {"dec": [par_v[round(p[1], 4)] for p in uv], "ph": vs[k0] - round(vs[k0]), "tex": (k1 - k0) * pas, "nb": len(segs)}


def plantes_bord(im, y):
    # part de pixels opaques (alpha > 40) dans la bande de 3 lignes qui finit a la ligne y (modulo la hauteur) : 0 = marge transparente, 1 = pleine
    al = im.getchannel("A")
    w, h = im.size
    tot = 0
    for k in (-2, -1, 0):
        ligne = al.crop((0, (y + k) % h, w, (y + k) % h + 1)).tobytes()
        tot += sum(1 for p in ligne if p > 40)
    return tot / float(3 * w)


def plantes_image(g, base, pr, cache):
    # texture de couleur de la primitive, ouverte par Pillow en RGBA ; None si absente, illisible ou sans Pillow
    pil = pbr_pillow()
    if pil is None:
        return None
    try:
        m = g["materials"][pr["material"]]
        bc = (m.get("pbrMetallicRoughness") or {}).get("baseColorTexture")
        uri = g["images"][g["textures"][bc["index"]]["source"]]["uri"]
        if uri not in cache:
            cache[uri] = None
            if uri.startswith("data:"):
                data = base64.b64decode(uri.split(",", 1)[1])
            else:
                from urllib.parse import unquote
                hit = find_file(Path(base), unquote(uri))
                data = hit.read_bytes() if hit else None
            if data:
                im = pil.open(io.BytesIO(data))
                im.load()
                cache[uri] = im.convert("RGBA")
        return cache[uri]
    except Exception:
        return None


def plantes_recaler(uv, pos, g, base, pr, uvt, cache):
    # Touffes de plantes (sculpts en grille a rangees ecrasees) : la carte de chaque plante couvre un nombre entier de periodes de texture, mais sa
    # premiere rangee tombe a une phase quelconque ; une texture a sujet unique et marges transparentes est alors coupee au bord de la carte
    # (le morceau manquant reapparait a l'autre bout). On ramene la premiere rangee de chaque plante sur un entier (derive de phase d'une plante
    # a l'autre comprise : champs de fleurs). Seulement si : texture non tournee, plante = nombre entier de periodes, et la
    # texture a des marges transparentes (bord opaque < 3 % une fois recalee, >= 10 % a la phase actuelle) ; sinon (herbe, ecorce, texture
    # sans marges, Pillow absent) rien ne change. Rend (uv, nombre de plantes recalees ou 0).
    try:
        if abs(uvt[4]) > 1e-6:
            return uv, 0
        r = plantes_analyse(uv, pos)
        if r is None or round(r["tex"]) < 1 or abs(r["tex"] - round(r["tex"])) > 0.02 or abs(r["ph"]) <= 0.02:
            return uv, 0
        im = plantes_image(g, base, pr, cache)
        if im is None or im.size[1] < 4:
            return uv, 0
        h = im.size[1]
        if plantes_bord(im, 0) >= PLANTES_SEUIL_BORD_RECALE or plantes_bord(im, int(round((r["ph"] % 1.0) * h)) % h) < PLANTES_SEUIL_BORD_ACTUEL:
            return uv, 0
        return [(u, v + d) for (u, v), d in zip(uv, r["dec"])], r["nb"]
    except Exception:
        return uv, 0


# ---------- 1.15.236 : UV des sculpts comme la visionneuse ----------
# convoar ecrit, pour un sommet de coordonnees de sculpt (u, v) : U = M (u - 0,5, v - 0,5) + (0,5 + decalageU), puis V = 1 - (meme chose en v) (glTF ; meme
# constat que uv_te_inverse, 1.15.228) ; M = repetitions x rotation (TransformTexCoords). sculpt_brut retrouve (u, v), sculpt_uv refait l'UV.
# 1.15.237 : un sculpt dont la carte se lit dans l'OAR est REFAIT comme la visionneuse Second Life (indra/llmath/llvolume.cpp : sculpt_calc_mesh_resolution,
# sculptGenerateMapVertices, LLVolumeFace::createSide ; indra/llimagej2coj : image decodee de bas en haut) au lieu de garder la forme de convoar, qui
# n'a pas la meme grille pour une carte non carree (512 x 8 : 6 x 257 sommets contre 5 x 257) ni les memes lignes (lecture de haut en bas).
def sculpt_te(t):
    ru, rv, ou, ov, rot = t
    co, si = math.cos(rot), math.sin(rot)
    m = [[co * ru, si * ru], [-si * rv, co * rv]]
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    if abs(det) < 1e-12:
        raise ValueError("repeat 0")
    return m, [[m[1][1] / det, -m[0][1] / det], [-m[1][0] / det, m[0][0] / det]], (0.5 + ou, 0.5 + ov)


def sculpt_brut(te, U, V):
    m, mi, c = te
    x, y = U - c[0], (1.0 - V) - c[1]
    return mi[0][0] * x + mi[0][1] * y + 0.5, mi[1][0] * x + mi[1][1] * y + 0.5


def sculpt_uv(te, u, v):
    m, mi, c = te
    x, y = u - 0.5, v - 0.5
    return m[0][0] * x + m[0][1] * y + c[0], 1.0 - (m[1][0] * x + m[1][1] * y + c[1])


def _f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def sculpt_resolution(w, h):
    # sculpt_calc_mesh_resolution de la visionneuse au niveau de detail le plus fin (sculpt_sides = 32) : (s, t) = segments en rangees et en colonnes
    sommets = min(32 * 32, w * h // 4) if w * h // 4 > 0 else 32 * 32
    ratio = _f32(w / float(h)) if w and h else 1.0
    s = max(int(_f32(math.sqrt(_f32(sommets / ratio)))), 4)
    t = max(sommets // s, 4)
    return sommets // t, t


def sculpt_refaire(im, stype, echelle, te):
    # 1.15.237 : forme d'un sculpt comme la visionneuse ; im : carte (Pillow RGB, lignes de haut en bas), stype : SculptType (1 sphere, 2 tore, 3 plan,
    # 4 cylindre ; 64 invert, 128 mirror), echelle : taille de la prim, te : sculpt_te de la face. Rend (positions, normales, uv glTF, indices) dans le repere
    # de la prim (convoar : meme repere, echelle appliquee aux sommets). Normales : somme des normales des triangles, coutures (bords colles) moyennees.
    w, h = im.size
    px = im.load()
    S, T = sculpt_resolution(w, h)
    nS, nT = S + 1, T + 1
    couture = stype & 7
    inv, mir = bool(stype & 64), bool(stype & 128)
    rev = inv != mir
    pos, uv = [], []
    for s in range(nS):
        for t in range(nT):
            rt = nT - t - 1 if rev else t
            x = int(_f32(_f32(rt / float(T)) * w))
            y = int(_f32(_f32(s / float(S)) * h))
            if y == 0 and couture == 1:
                x = w // 2
            if y == h:
                y = 0 if couture == 2 else h - 1
                if couture == 1:
                    x = w // 2
            if x == w:
                x = 0 if couture in (1, 2, 4) else w - 1
            c = px[x, h - 1 - y]          # la visionneuse decode l'image de bas en haut : sa ligne y est la ligne h - 1 - y de Pillow
            p = [c[0] / 255.0 - 0.5, c[1] / 255.0 - 0.5, c[2] / 255.0 - 0.5]
            if mir:
                p[0] = -p[0]
            pos.append((p[0] * echelle[0], p[1] * echelle[1], p[2] * echelle[2]))
            ss = t / float(T)
            uv.append(sculpt_uv(te, 1.0 - ss if rev else ss, s / float(S)))
    idx = []
    for r in range(S):
        for c in range(T):
            bg, bd, hg, hd = c + nT * r, c + 1 + nT * r, c + nT * (r + 1), c + 1 + nT * (r + 1)
            idx += [bg, hd, hg, bg, bd, hd]
    nor = [[0.0, 0.0, 0.0] for _ in pos]
    for k in range(0, len(idx), 3):
        a, b, c = pos[idx[k]], pos[idx[k + 1]], pos[idx[k + 2]]
        u_ = [b[i] - a[i] for i in range(3)]
        v_ = [c[i] - a[i] for i in range(3)]
        n_ = (u_[1] * v_[2] - u_[2] * v_[1], u_[2] * v_[0] - u_[0] * v_[2], u_[0] * v_[1] - u_[1] * v_[0])
        for q in idx[k:k + 3]:
            for i in range(3):
                nor[q][i] += n_[i]
    groupes = []
    if couture in (1, 2, 4):
        groupes += [(nT * r, nT * r + T) for r in range(nS)]
    if couture == 2:
        groupes += [(c, c + nT * S) for c in range(nT)]
    if couture == 1:
        groupes += [tuple(range(nT)), tuple(range(nT * S, nT * nS))]
    for gr in groupes:
        som = [sum(nor[q][i] for q in gr) for i in range(3)]
        for q in gr:
            nor[q] = list(som)
    out = []
    for n_ in nor:
        l = math.sqrt(n_[0] ** 2 + n_[1] ** 2 + n_[2] ** 2)
        out.append((n_[0] / l, n_[1] / l, n_[2] / l) if l > 1e-12 else (0.0, 0.0, 1.0))
    return pos, out, uv, idx


def sculpt_meme_forme(p2, pos, ech):
    # 1.16.3 : la forme refaite (p2) est-elle celle de convoar (pos), aux sommets aberrants pres ? convoar lit parfois des pixels que la visionneuse ne lit pas (dernieres rangees
    # abimees d'une carte 8 x 512 : palissade herissee de pointes) : sa boite est alors plus grande, et la comparer faisait garder les pointes. Meme repere et meme taille : la boite de
    # convoar tient dans la prim, et 85 % au moins des sommets refaits ont un sommet de convoar tout pres (8 % de la taille de la prim)
    if not p2 or not pos or any(max(abs(q[k]) for q in pos) > 0.51 * ech[k] + 0.005 for k in range(3)):
        return False
    pas = [max(0.08 * abs(e), 0.005) for e in ech]
    cases = {tuple(int(math.floor(q[k] / pas[k])) for k in range(3)) for q in pos}
    voisins = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)]
    pres = 0
    for q in p2:
        i, j, l = (int(math.floor(q[k] / pas[k])) for k in range(3))
        pres += any((i + a, j + b, l + c) in cases for a, b, c in voisins)
    return pres >= 0.85 * len(p2)


def sculpt_cartes(scan, uuids):
    # cartes des sculpts (uuid -> image RGB, ou None : absente, illisible, plus de 1024 pixels de cote, Pillow sans JPEG 2000) ; lues une fois dans l'OAR
    cache = scan.setdefault("_cartes", {})
    manque = {u for u in uuids if u and u not in cache}
    if manque and scan.get("oar"):
        for u in manque:
            cache[u] = None
        pil = pbr_pillow()
        if pil is not None:
            try:
                with tarfile.open(scan["oar"], "r:*") as t:
                    for mb in t:
                        if mb.isfile() and mb.name.startswith("assets/") and mb.name[7:43].lower() in manque and mb.size <= 1048576:
                            try:
                                im = pil.open(io.BytesIO(t.extractfile(mb).read()))
                                im.load()
                                if 1 <= im.size[0] <= 1024 and 1 <= im.size[1] <= 1024:
                                    cache[mb.name[7:43].lower()] = im.convert("RGB")
                            except Exception:
                                pass
            except (OSError, tarfile.TarError, zlib.error, EOFError):
                pass
    for u in manque:
        cache.setdefault(u, None)
    return {u: cache.get(u) for u in uuids}


def flip_sculpt_v(g, base, scan, recaler=True):
    # convoar ecrit les UV des prims sculptees avec v a l'envers (arbres, palmes, herbes et fleurs a l'envers : constate sur plusieurs OAR ;
    # les prims ordinaires et les meshes sont corrects). Chaque mesh sculpte recoit ses propres sommets : le tampon de sommets de convoar
    # est partage entre tous les meshes, on ne le modifie pas. Un mesh partage avec une prim non sculptee n'est pas touche.
    # 1.15.77 : l'erreur porte sur v AVANT la transformation de texture de la face, que convoar applique ensuite aux UV (PrimToMesh.cs,
    # appel de TransformTexCoords de libopenmetaverse : repetitions, decalage, rotation). Retourner v apres coup (1.15.15) se trompait d'axe
    # quand la texture est tournee (palmes tournees de 90 degres : mises a l'envers) : le retournement se fait maintenant dans le repere de
    # la texture, UV' = M F M^-1 (UV - c) + c. Un mesh partage par des prims dont la transformation differe (ou illisible) n'est pas touche.
    ex = (g.get("asset") or {}).get("extras") or {}
    if "sculptV" in ex or "sculptUV" in ex:  # deja fait (un GLB retraite ne repart pas dans l'autre sens)
        return 0
    match = match_nodes(g, scan)
    sculpt, autre = set(), set()
    nodes = g.get("nodes", [])
    uvt, carte = {}, {}
    for grp in scan["groups"]:
        for p in grp["parts"]:
            if p["uuid"] in match:
                ni = match[p["uuid"]][0]
                (sculpt if p.get("sculpt") else autre).add(ni)
                if p.get("sculpt") and "mesh" in nodes[ni]:
                    uvt.setdefault(nodes[ni]["mesh"], set()).add(p.get("uvt", UVT_NEUTRE))
                    carte.setdefault(nodes[ni]["mesh"], set()).add((p.get("smap"), p.get("stype", 0), tuple(round(x, 5) for x in (p.get("scale") or [])))
                                                                   if p.get("smap") and p.get("scale") else None)   # 1.15.237 : carte, type et taille : forme refaite
    meshes = {nodes[i]["mesh"] for i in sculpt if "mesh" in nodes[i]}
    for i in autre:
        if "mesh" in nodes[i] and nodes[i]["mesh"] in meshes:
            print(_tr("py.oar2glb.sculpt_v_partage_0", nodes[i]["mesh"]))
            meshes.discard(nodes[i]["mesh"])
    for mi in sorted(meshes):
        if len(uvt.get(mi, ())) != 1 or None in uvt[mi]:
            print(_tr("py.oar2glb.sculpt_v_mixte_0", mi))
            meshes.discard(mi)
    if not meshes:
        return 0
    tampons, extra, n = _Tampons(g, base), ExtraBuffer(g), 0
    images, recales, r0 = {}, 0, 0      # 1.15.193 : textures deja ouvertes ; meshes dont les plantes ont ete recalees ; 1.15.198 : r0 = meshes repeat 0 recales sans retournement
    cartes = sculpt_cartes(scan, {next(iter(carte[mi]))[0] for mi in meshes if len(carte.get(mi, ())) == 1 and None not in carte[mi]})   # 1.15.236
    refaits = 0
    try:
        for mi in sorted(meshes):
            nouveaux = []
            rec_mi = 0
            rep0 = False
            try:
                for pr in g["meshes"][mi].get("primitives", []):
                    at = pr.get("attributes", {})
                    if pr.get("mode", 4) != 4 or "indices" not in pr or "POSITION" not in at or "TEXCOORD_0" not in at or set(at) - {"POSITION", "NORMAL", "TEXCOORD_0"}:
                        raise ValueError("primitive")
                    ia = g["accessors"][pr["indices"]]
                    fmt = {5121: "<B", 5123: "<H", 5125: "<I"}.get(ia.get("componentType"))
                    if fmt is None or ia.get("type") != "SCALAR":
                        raise ValueError("indices")
                    idx = [v[0] for v in tampons.lire(pr["indices"], fmt)]
                    used = sorted(set(idx))
                    rang = {o: k for k, o in enumerate(used)}
                    pos = tampons.lire(at["POSITION"], "<3f", used)
                    idx = [rang[o] for o in idx]
                    np_ = 0
                    nor = None
                    try:
                        te_ = sculpt_te(next(iter(uvt[mi])))
                    except ValueError as e0:
                        if str(e0) != "repeat 0":
                            raise
                        te_ = None      # 1.15.198 : repetition nulle : pas de retournement de v, mais les plantes peuvent etre recalees
                        rep0 = True
                    forme = next(iter(carte[mi])) if len(carte.get(mi, ())) == 1 else None
                    im = cartes.get(forme[0]) if forme else None
                    if te_ is not None and im is not None and len(g["meshes"][mi]["primitives"]) == 1:
                        # 1.15.237 : forme refaite comme la visionneuse, si elle tient dans la meme boite que celle de convoar (meme repere, meme taille)
                        p2, n2, uv2, i2 = sculpt_refaire(im, forme[1], forme[2], te_)
                        boite = all(abs(min(q[k] for q in p2) - min(q[k] for q in pos)) <= 0.02 * max(forme[2][k], 0.01) + 0.005 and
                                    abs(max(q[k] for q in p2) - max(q[k] for q in pos)) <= 0.02 * max(forme[2][k], 0.01) + 0.005 for k in range(3))
                        if boite or sculpt_meme_forme(p2, pos, forme[2]):
                            pos, nor, uv, idx = p2, n2, uv2, i2
                            refaits += 1
                        else:
                            print(_tr("py.oar2glb.sculpt_forme_0", mi))
                            im = None
                    else:
                        im = None
                    if te_ is None:
                        uv = [(u, v) for u, v in tampons.lire(at["TEXCOORD_0"], "<2f", used)]
                    elif im is None:
                        # 1.15.236 : coordonnees de sculpt retrouvees (decalage V dans le bon sens), puis 1 - v et meme transformation de texture
                        uv = [sculpt_uv(te_, u, 1.0 - v) for u, v in (sculpt_brut(te_, u, v) for u, v in tampons.lire(at["TEXCOORD_0"], "<2f", used))]
                    if recaler:      # 1.15.193 : plantes recalees sur leur texture (uv est dans le repere final : v deja transforme)
                        uv, np_ = plantes_recaler(uv, pos, g, base, pr, next(iter(uvt[mi])), images)
                        rec_mi += bool(np_)
                    if te_ is None and not np_:
                        raise ValueError("repeat 0")      # rien a recaler : le mesh reste tel quel (message comme avant)
                    if nor is None:
                        nor = tampons.lire(at["NORMAL"], "<3f", used) if "NORMAL" in at else None
                    nouveaux.append((pr, pos, nor, uv, idx))
            except (ValueError, struct.error, KeyError, IndexError, OSError) as e:
                print(_tr("py.oar2glb.sculpt_v_ignore_0_1", mi, e))
                continue
            for pr, pos, nor, uv, idx in nouveaux:      # rien n'est change avant que toutes les primitives du mesh aient ete lues
                pr["attributes"]["POSITION"] = extra.add_vec3(pos)
                if nor is not None:
                    pr["attributes"]["NORMAL"] = extra.add_vec3(nor)
                pr["attributes"]["TEXCOORD_0"] = extra.add_vec2(uv)
                pr["indices"] = extra.add_indices(idx)
            if rep0:
                r0 += 1
            else:
                n += 1
            recales += 1 if rec_mi else 0
    finally:
        tampons.fermer()
    extra.finish()
    if n or r0:
        g.setdefault("asset", {}).setdefault("extras", {})["sculptUV"] = n + r0      # 1.15.77 : nouvelle marque (sculptV = retournement de la 1.15.15) ; 1.15.198 : + meshes repeat 0 recales
        if n:
            print(_tr("py.oar2glb.sculpt_v_0_mesh_es", n))
        if recales:
            print(_tr("py.oar2glb.sculpt_plantes_0", recales))
        if refaits:
            print(_tr("py.oar2glb.sculpt_refaits_0", refaits))   # 1.15.237
    return n


# ---------- PBR : application au GLB ----------
def pbr_slots(base, ovr):
    # UUID des 4 textures d'un matériau (0 couleur de base, 1 normale, 2 métal/rugosité, 3 émissive) après surcharges ;
    # l'occlusion partage la texture métal/rugosité (comme dans OpenSim et Second Life)
    m0 = base["materials"][0]
    p0 = m0.get("pbrMetallicRoughness") or {}
    imgs, texs = base.get("images", []), base.get("textures", [])

    def uid(ti):
        try:
            return str(imgs[texs[ti["index"]]["source"]]["uri"]).lower() if ti else None
        except (KeyError, IndexError, TypeError):
            return None
    slots = [uid(p0.get("baseColorTexture")), uid(m0.get("normalTexture")), uid(p0.get("metallicRoughnessTexture")), uid(m0.get("emissiveTexture"))]
    tex = (ovr or {}).get("tex")
    for i in range(4):
        if isinstance(tex, list) and i < len(tex) and isinstance(tex[i], str) and tex[i] != PBR_NUL:
            slots[i] = None if tex[i] == PBR_EFFACE else tex[i]
    return slots


def pbr_pillow():
    try:
        import PIL.Image
        return PIL.Image
    except ImportError:
        return None


def pbr_image(data, taille_max):
    # JPEG 2000 -> (octets JPEG ou PNG si transparence, type MIME), réduit à taille_max pixels de côté ; None si illisible
    Image = pbr_pillow()
    if Image is None:
        return None
    try:
        im = Image.open(io.BytesIO(data))
        if taille_max and im.format == "JPEG2000":
            k = 0
            while k < 5 and max(im.size) >> (k + 1) >= taille_max:
                k += 1
            if k:
                im.reduce = k          # le décodeur JPEG 2000 sort directement l'image réduite
        im.load()
        if taille_max and max(im.size) > taille_max:
            im.thumbnail((taille_max, taille_max), getattr(Image, "Resampling", Image).LANCZOS)
        out = io.BytesIO()
        rgba = im.convert("RGBA") if im.mode in ("RGBA", "LA", "PA") else None
        if rgba is not None and rgba.getchannel("A").getextrema()[0] < 255:
            rgba.save(out, "PNG")
            return out.getvalue(), "image/png"
        im.convert("RGB").save(out, "JPEG", quality=88)
        return out.getvalue(), "image/jpeg"
    except Exception:
        return None


TEX_STATS = {"total": 0, "reduites": 0, "avant": 0, "apres": 0}


def tex_reduire(data, taille_max, qualite):
    # textures ordinaires (--tex-size, --tex-quality). taille_max : côté maximal en pixels, 0 = pas de réduction des pixels ;
    # qualite : qualité JPEG, None = pas de recompression (une texture réduite est alors rangée en JPEG de qualité TEX_QUALITE).
    # Une texture plus grande que taille_max est ramenée à taille_max ; avec une qualité, toute texture opaque est aussi recompressée en JPEG
    # (l'original est gardé si le résultat n'est pas plus léger). Une texture transparente reste en PNG : réduite si elle est trop grande,
    # jamais recompressée. Rend (octets, True) si l'image a changé ; (les octets d'origine, False) sinon, ou si elle est illisible.
    Image = pbr_pillow()
    if Image is None:
        return data, False
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
        grande = bool(taille_max) and max(im.size) > taille_max
        if not grande and qualite is None:
            return data, False
        if im.mode == "P":                 # la palette ne se rééchantillonne pas : on passe en couleurs d'abord
            im = im.convert("RGBA" if "transparency" in im.info else "RGB")
        elif im.mode == "PA":
            im = im.convert("RGBA")
        if grande:
            im.thumbnail((taille_max, taille_max), getattr(Image, "Resampling", Image).LANCZOS)
        out = io.BytesIO()
        rgba = im.convert("RGBA") if im.mode in ("RGBA", "LA") else None
        if rgba is not None and rgba.getchannel("A").getextrema()[0] < 255:
            if not grande:
                return data, False         # transparente et pas trop grande : jamais recompressée (le JPEG n'a pas de transparence)
            rgba.save(out, "PNG", optimize=True)          # transparence gardée : le feuillage et les grilles restent découpés
            return out.getvalue(), True
        im.convert("RGB").save(out, "JPEG", quality=TEX_QUALITE if qualite is None else qualite)
        if not grande and len(out.getvalue()) >= len(data):
            return data, False             # la recompression n'allège pas cette texture : l'original est gardé
        return out.getvalue(), True
    except Exception:
        return data, False


TEX_BORNES = (256, 512, 1024, 2048)      # tranches du tableau des tailles de textures (plus grand côté, en pixels)


def taille_image(lire, longueur):
    # (largeur, hauteur) lue dans l'en-tête d'une image PNG, JPEG, GIF ou BMP, sans la décoder ; None si le format n'est pas reconnu.
    # lire(position, nombre) rend les octets demandés ; longueur : taille de l'image. À garder identique dans oar2glb.py et glb-stats.py.
    t = lire(0, 32)
    if t[:8] == b"\x89PNG\r\n\x1a\n" and len(t) >= 24:
        return struct.unpack(">II", t[16:24])
    if t[:6] in (b"GIF87a", b"GIF89a") and len(t) >= 10:
        return struct.unpack("<HH", t[6:10])
    if t[:2] == b"BM" and len(t) >= 26:
        w, h = struct.unpack("<ii", t[18:26])
        return abs(w), abs(h)
    if t[:2] == b"\xff\xd8":
        pos = 2
        while pos + 4 <= longueur:
            e = lire(pos, 4)
            if len(e) < 4 or e[0] != 0xFF:
                return None
            marq = e[1]
            if marq == 0xFF:                                            # octet de remplissage
                pos += 1
            elif marq in (0x01, 0xD8) or 0xD0 <= marq <= 0xD7:          # marqueurs sans longueur
                pos += 2
            elif marq == 0xD9:                                          # fin d'image avant toute taille
                return None
            elif 0xC0 <= marq <= 0xCF and marq not in (0xC4, 0xC8, 0xCC):
                s = lire(pos + 5, 4)
                if len(s) < 4:
                    return None
                h, w = struct.unpack(">HH", s)
                return w, h
            else:
                pos += 2 + struct.unpack(">H", e[2:4])[0]
    return None


def tex_tranches(tailles):
    # tailles : [(plus grand côté en pixels ou None, octets)] -> [(bas, haut, nombre, octets)] des tranches non vides (haut None : au-delà de la
    # dernière borne), puis (None, None, nombre, octets) pour les images dont la taille n'a pas pu être lue
    res = []
    bornes = (0,) + TEX_BORNES + (None,)
    for bas, haut in zip(bornes[:-1], bornes[1:]):
        lot = [o for c, o in tailles if c is not None and c > bas and (haut is None or c <= haut)]
        if bas == 0:
            lot = [o for c, o in tailles if c is not None and c <= haut]
        if lot:
            res.append((bas, haut, len(lot), sum(lot)))
    inconnues = [o for c, o in tailles if c is None]
    if inconnues:
        res.append((None, None, len(inconnues), sum(inconnues)))
    return res


TEX_TAILLES = []         # (plus grand côté en pixels ou None, octets) de chaque texture ordinaire emballée, avant toute réduction


def tex_tableau(tailles):
    # lignes du tableau des tailles des textures ordinaires (celles de convoar), avant toute réduction par --tex-size ou --tex-quality
    if not tailles:
        return []
    connues = [c for c, _ in tailles if c]
    lignes = [_tr("py.oar2glb.tex_tableau", len(tailles), sum(o for _, o in tailles) / 1048576, max(connues) if connues else "?")]
    for bas, haut, n, octets in tex_tranches(tailles):
        if bas is None:
            lib = _tr("py.oar2glb.tex_tranche_inconnue")
        elif bas == 0:
            lib = _tr("py.oar2glb.tex_tranche_premiere", haut)
        elif haut is None:
            lib = _tr("py.oar2glb.tex_tranche_derniere", bas)
        else:
            lib = _tr("py.oar2glb.tex_tranche_milieu", bas + 1, haut)
        lignes.append(_tr("py.oar2glb.tex_tranche_ligne", lib, n, octets / 1048576))
    return lignes


def pbr_lire_textures(oar, voulus):
    # {UUID: octets JPEG 2000} : seconde lecture de l'OAR, seulement les textures voulues
    res = {}
    with tarfile.open(oar, "r:*") as t:
        for m in t:
            if m.isfile() and m.name.startswith("assets/") and m.name.endswith("_texture.jp2") and m.name[7:43].lower() in voulus:
                res[m.name[7:43].lower()] = t.extractfile(m).read()
                if len(res) == len(voulus):
                    break
    return res


def pbr_transform(t):
    # {'o': décalage, 'r': rotation, 's': échelle} -> KHR_texture_transform ; None si identité
    try:
        o, r, s = t.get("o") or [0.0, 0.0], float(t.get("r") or 0.0), t.get("s") or [1.0, 1.0]
        if list(map(float, o)) == [0.0, 0.0] and r == 0.0 and list(map(float, s)) == [1.0, 1.0]:
            return None
        return {"offset": [float(o[0]), float(o[1])], "rotation": r, "scale": [float(s[0]), float(s[1])]}
    except (TypeError, ValueError, IndexError):
        return None


class Pbr:
    # matériaux, textures et images PBR ajoutés à un GLB
    def __init__(self, g, extra, mats, textures, taille_max):
        self.g, self.extra, self.mats, self.textures, self.taille_max = g, extra, mats, textures, taille_max
        self.tex_idx, self.mat_idx, self.absentes, self.transform = {}, {}, set(), False

    def texture(self, u):
        # indice glTF de la texture u (UUID), None si elle manque dans l'OAR ou ne se lit pas
        if u not in self.tex_idx:
            res, r = None, (pbr_image(self.textures[u], self.taille_max) if u in self.textures else None)
            if r:
                g = self.g
                g.setdefault("images", []).append({"bufferView": self.extra.add_blob(r[0]), "mimeType": r[1]})
                g.setdefault("textures", []).append({"source": len(g["images"]) - 1})
                res = len(g["textures"]) - 1
            else:
                self.absentes.add(u)
            self.tex_idx[u] = res
        return self.tex_idx[u]

    def materiau(self, u, ovr):
        # indice du matériau glTF pour le matériau OpenSim u et les surcharges ovr (dict ou None)
        cle = (u, json.dumps(ovr, sort_keys=True) if ovr else "")
        if cle in self.mat_idx:
            return self.mat_idx[cle]
        base = self.mats[u]
        m0 = base["materials"][0]
        p0 = m0.get("pbrMetallicRoughness") or {}
        ovr = ovr or {}
        p1 = {k: p0[k] for k in ("baseColorFactor", "metallicFactor", "roughnessFactor") if k in p0}
        m1 = {"name": "pbr-" + u[:8] + ("*" if ovr else "")}
        for k in ("emissiveFactor", "alphaMode", "alphaCutoff", "doubleSided"):
            if k in m0:
                m1[k] = m0[k]
        try:
            if isinstance(ovr.get("bc"), list) and len(ovr["bc"]) == 4:
                p1["baseColorFactor"] = [float(x) for x in ovr["bc"]]
            if isinstance(ovr.get("ec"), list) and len(ovr["ec"]) == 3:
                m1["emissiveFactor"] = [float(x) for x in ovr["ec"]]
            for cle_o, cle_g in (("mf", "metallicFactor"), ("rf", "roughnessFactor")):
                if isinstance(ovr.get(cle_o), (int, float)):
                    p1[cle_g] = float(ovr[cle_o])
            if isinstance(ovr.get("am"), int) and ovr["am"] in PBR_AM:
                m1["alphaMode"] = PBR_AM[ovr["am"]]
            if isinstance(ovr.get("ac"), (int, float)):
                m1["alphaCutoff"] = float(ovr["ac"])
            if isinstance(ovr.get("ds"), bool):
                m1["doubleSided"] = ovr["ds"]
        except (TypeError, ValueError):
            pass
        slots, ti = pbr_slots(base, ovr), ovr.get("ti")

        def info(i):
            ix = self.texture(slots[i]) if slots[i] else None
            if ix is None:
                return None
            d = {"index": ix}
            tr = pbr_transform(ti[i]) if isinstance(ti, list) and i < len(ti) and isinstance(ti[i], dict) else None
            if tr:
                d["extensions"] = {"KHR_texture_transform": tr}
                self.transform = True
            return d
        bc, nm, mr, em = info(0), info(1), info(2), info(3)
        if bc:
            p1["baseColorTexture"] = bc
        if mr:
            p1["metallicRoughnessTexture"] = mr
            if m0.get("occlusionTexture") is not None:
                m1["occlusionTexture"] = dict(mr, **({"strength": m0["occlusionTexture"]["strength"]} if "strength" in m0["occlusionTexture"] else {}))
        if nm:
            m1["normalTexture"] = dict(nm, **({"scale": m0["normalTexture"]["scale"]} if "scale" in (m0.get("normalTexture") or {}) else {}))
        if em:
            m1["emissiveTexture"] = em
        m1["pbrMetallicRoughness"] = p1
        self.g.setdefault("materials", []).append(m1)
        self.mat_idx[cle] = len(self.g["materials"]) - 1
        return self.mat_idx[cle]


# ---------- 1.15.221 : animations de texture par vignettes (flammes, fumee, etincelles) ----------
# Un script OpenSim (llSetTextureAnim) fait defiler les vignettes d'une planche de textures sur une face ; le GLB n'a pas d'animation : la planche
# entiere s'affichait d'un coup (16 flammes sur un plan). On garde UNE vignette, decoupee dans la texture d'ORIGINE de l'OAR (convoar ramene toute
# texture a 256 pixels : une vignette de 64 pixels, floue), et on la pose sur la face avec des UV de 0 a 1.
# Formats lus dans le code d'OpenSim (SceneObjectPart.AddTextureAnimation : 16 octets = drapeaux, face, tailleX, tailleY, debut, longueur, cadence ;
# SceneObjectSerializer : element <TextureAnimation>, base64) et du viewer Second Life (llviewertextureanim.cpp, llvovolume.cpp) : en mode vignettes (ni SMOOTH
# ni ROTATE ni SCALE), la repetition et le decalage de la face sont REMPLACES par ceux de la vignette ; colonne = vignette modulo tailleX, rangee =
# vignette div tailleX, rangee 0 en haut ; longueur 0 = toutes les vignettes. Les defilements (SMOOTH), rotations et zooms (eau, papillons) ne sont pas
# touches : la texture entiere est deja le bon rendu fixe, SAUF quand leur texture est une planche de vignettes (meme texture qu'une animation par
# vignettes de la region : un plan de flamme qui defile sur la planche) : il recoit alors la meme vignette.
ANIM_CELLULE_MAX = 512        # cote maximal (pixels) de la vignette gardee ; une vignette d'une planche de 1024 pixels (4 x 4) fait 256 pixels
ANIM_CELLULE_MIN = 16         # plus petite vignette retenue : au-dessous, la planche n'est pas une vraie planche (texture invisible de 32 pixels...)


def texanim_partie(el):
    # <TextureAnimation> d'une partie -> {"mode": "frames", "face": 255 (toutes) ou numero, "sx", "sy", "frames": vignettes jouees} pour une animation par vignettes ;
    # {"mode": "scroll", "face"} pour un defilement, une rotation ou un zoom (SMOOTH, ROTATE, SCALE : utile seulement si la texture est une planche, voir anim_frames) ; None sinon
    s = _txt(el, "TextureAnimation")
    if not s:
        return None
    try:
        d = base64.b64decode(s)
        if len(d) < 16:
            return None
        flags, face, sx, sy = d[0], d[1], d[2], d[3]
        debut, longueur, cadence = struct.unpack("<3f", d[4:16])
    except Exception:
        return None
    if not flags & 1:
        return None
    if flags & (16 | 32 | 64):
        # 1.15.241 : les parametres complets (anim_continue les ecrit dans le materiau : la page rejoue la formule de la visionneuse)
        ok = all(math.isfinite(x) for x in (debut, longueur, cadence))
        return {"mode": "scroll", "face": face, "flags": flags, "sx": sx, "sy": sy, "debut": debut if ok else 0.0, "longueur": longueur if ok else 0.0,
                "cadence": cadence if ok else 0.0}
    if sx < 1 or sy < 1 or sx * sy < 2 or not all(math.isfinite(x) for x in (debut, longueur, cadence)):
        return None
    n = sx * sy
    nb = 1 if cadence == 0 else (int(longueur) if longueur >= 1 else n)
    premiere = int(round(debut))
    seq = [(premiere + k) % n for k in range(min(max(nb, 1), n))]
    return {"mode": "frames", "face": face, "sx": sx, "sy": sy, "frames": sorted(set(seq)), "seq": seq, "rate": abs(cadence), "flags": flags}


def anim_te_neutre(t):
    return all(abs(a - b) < 1e-4 for a, b in zip(t, UVT_NEUTRE))


def uv_te_inverse(t):
    # (A, c) tels que uv de la face avant sa transformation de texture = A (UV - c) + 0,5 ; t = (repeatU, repeatV, offsetU, offsetV, rotation).
    # Formule de sculpt_uv_matrice (TransformTexCoords de libopenmetaverse : UV = M (uv - 0,5) + c) dans le repere OpenSim ; voir 1.15.228 ci-dessous. Repetition nulle : ValueError.
    ru, rv, ou, ov, rot = t
    # 1.15.228 : convoar ecrit V = 1 - v (glTF) APRES la transformation : dans le repere glTF, le decalage vertical et la rotation changent de sens
    # (F M F, F = diag(1, -1)). Releve sur les UV d'une region reelle (bougie : decalage 0,125 donnait un centre V de -0,194 = 0,5 - 2 x 0,125 / 0,36).
    ov, rot = -ov, -rot
    co, si = math.cos(rot), math.sin(rot)
    m = [[co * ru, si * ru], [-si * rv, co * rv]]
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    if abs(det) < 1e-12:
        raise ValueError("repeat 0")
    return [[m[1][1] / det, -m[0][1] / det], [-m[1][0] / det, m[0][0] / det]], (0.5 + ou, 0.5 + ov)


def anim_ouvrir(data, sx, sy):
    # planche JPEG 2000 -> image Pillow ; une planche tres grande est decodee reduite (le decodeur sort directement l'image reduite), jamais sous ANIM_CELLULE_MAX par vignette
    Image = pbr_pillow()
    im = Image.open(io.BytesIO(data))
    if im.format == "JPEG2000":
        k = 0
        while k < 5 and max(im.size) >> (k + 1) >= ANIM_CELLULE_MAX * max(sx, sy):
            k += 1
        if k:
            im.reduce = k
    im.load()
    return im


def anim_choisir(im, sx, sy, frames):
    # (image de la vignette retenue, son numero) : la plus remplie quand la planche a de la transparence (une flamme pleine), sinon la plus proche de la moyenne des vignettes
    W, H = im.size

    def cadre(f):
        return (f % sx * W // sx, f // sx * H // sy, (f % sx + 1) * W // sx, (f // sx + 1) * H // sy)
    rgba = im.convert("RGBA")
    alpha = rgba.getchannel("A")
    if alpha.getextrema()[0] < 255:
        best = max(frames, key=lambda f: (alpha.crop(cadre(f)).point(lambda a: 255 if a > 24 else 0).histogram()[255], -f))
    else:
        mini = {f: rgba.crop(cadre(f)).convert("L").resize((16, 16)).tobytes() for f in frames}
        moy = [sum(m[k] for m in mini.values()) / len(mini) for k in range(256)]
        best = min(frames, key=lambda f: (sum(abs(mini[f][k] - moy[k]) for k in range(256)), f))
    return rgba.crop(cadre(best)), best


def anim_encoder(img):
    out = io.BytesIO()
    if img.getchannel("A").getextrema()[0] < 255:
        img.save(out, "PNG")
        return out.getvalue(), "image/png"
    img.convert("RGB").save(out, "JPEG", quality=90)
    return out.getvalue(), "image/jpeg"


def anim_frames(g, base, scan, oar, textures=None, jouer=False):
    # remplace, face par face, la planche de vignettes d'une prim animee par une seule vignette de la texture d'origine ; la primitive glTF j est la face j
    # (comme pbr_appliquer). La transformation de texture de la face (repetition, decalage, rotation), ignoree par le jeu quand l'animation tourne, est
    # annulee dans les UV : la vignette couvre toute la face. Un maillage partage est copie. Rend le nombre de prims traitees.
    # jouer (1.15.223, --anim-play) : la face garde la planche entiere (cote de vignette 256 au plus) et le materiau porte extras.texAnim (grille, suite de
    # vignettes, cadence, boucle, vignette de repos) : la page joue l'animation comme OpenSim ; un autre lecteur de GLB voit la planche en entier.
    if "animFrame" in ((g.get("asset") or {}).get("extras") or {}):
        return 0
    parts = [p for grp in scan["groups"] for p in grp["parts"] if p.get("texanim") and p.get("texfaces")]
    feuilles = {}          # {UUID de texture: animation par vignettes qui la joue} : les planches de la region
    for p in parts:
        an = p["texanim"]
        if an["mode"] == "frames":
            for f, u in p["texfaces"].items():
                if (an["face"] == 255 or f is None or f == an["face"]) and not u.startswith("00000000") and u.lower() not in INVISIBLE_TEX:
                    feuilles.setdefault(u, an)         # les textures invisibles (face sans image) ne sont pas des planches
    parts = [p for p in parts if p["texanim"]["mode"] == "frames" or any(u in feuilles for u in p["texfaces"].values())]
    if not parts:
        return 0
    if pbr_pillow() is None:
        print(_tr("py.oar2glb.anim_pillow_absent"))
        return 0
    match = match_nodes(g, scan)
    n_avant = len(match)
    manquent = match_secours(g, scan, parts, match)
    if len(match) > n_avant:
        print(_tr("py.oar2glb.anim_secours_0", len(match) - n_avant))
    if manquent:
        print(_tr("py.oar2glb.anim_sans_noeud_liste_0", "; ".join("%s (%.1f, %.1f, %.1f)" % ((p["name"],) + tuple(p["wpos"])) for p in manquent[:8])))
        for p in manquent[:3]:
            print(_tr("py.oar2glb.anim_voisins_0", p["name"], "%.1f, %.1f, %.1f" % tuple(p["wpos"]), "%.3f x %.3f x %.3f" % tuple(p.get("scale") or (0, 0, 0)), voisins_texte(g, scan, match, p)))
    if textures is None:
        textures = pbr_lire_textures(oar, set(feuilles))
    nodes = g.get("nodes", [])
    extra, tampons = ExtraBuffer(g), _Tampons(g, base)
    vignettes, mats, clones, par_mesh, sampler, repos = {}, {}, {}, {}, [], {}
    sans_noeud, absentes, partages, ignorees, traitees, n_faces = 0, set(), 0, 0, 0, 0

    def vignette(u, an, planche=False):
        # indice glTF de la texture de la vignette retenue de la planche u (planche entiere si planche), None si elle manque dans l'OAR ou ne se lit pas
        cle = (u, an["sx"], an["sy"], tuple(an["frames"]), planche)
        if cle not in vignettes:
            res, data = None, textures.get(u)
            if data is None:
                absentes.add(u)
            else:
                try:
                    im = anim_ouvrir(data, an["sx"], an["sy"])
                    if min(im.size[0] // an["sx"], im.size[1] // an["sy"]) >= ANIM_CELLULE_MIN:
                        img, repos[cle] = anim_choisir(im, an["sx"], an["sy"], an["frames"])
                        if planche:
                            img = im
                            cmax = min(ANIM_CELLULE_MAX, 256)
                            if max(im.size[0] // an["sx"], im.size[1] // an["sy"]) > cmax:
                                img = im.resize((cmax * an["sx"], cmax * an["sy"]), getattr(pbr_pillow(), "Resampling", pbr_pillow()).LANCZOS)
                        elif max(img.size) > ANIM_CELLULE_MAX:
                            img.thumbnail((ANIM_CELLULE_MAX, ANIM_CELLULE_MAX), getattr(pbr_pillow(), "Resampling", pbr_pillow()).LANCZOS)
                        blob, mime = anim_encoder(img)
                        if not sampler:
                            g.setdefault("samplers", []).append({"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071})
                            sampler.append(len(g["samplers"]) - 1)
                        g.setdefault("images", []).append({"bufferView": extra.add_blob(blob), "mimeType": mime})
                        g.setdefault("textures", []).append({"sampler": sampler[0], "source": len(g["images"]) - 1})
                        res = len(g["textures"]) - 1
                except Exception:
                    res = None
            vignettes[cle] = res
        return vignettes[cle]

    def materiau(mi, tex, ta=None):
        # copie du materiau mi dont la texture de couleur (et la texture d'emission si c'est la meme) devient tex ; None sans texture de couleur ;
        # ta : texte JSON de extras.texAnim a poser sur la copie (mode jouer)
        if (mi, tex, ta) not in mats:
            m = json.loads(json.dumps(g["materials"][mi]))
            bc = (m.get("pbrMetallicRoughness") or {}).get("baseColorTexture")
            if bc is None:
                mats[(mi, tex, ta)] = None
            else:
                ancienne = bc.get("index")
                bc["index"] = tex
                if (m.get("emissiveTexture") or {}).get("index") == ancienne:
                    m["emissiveTexture"]["index"] = tex
                if ta:
                    m["extras"] = dict(m.get("extras") or {}, texAnim=json.loads(ta))
                g["materials"].append(m)
                mats[(mi, tex, ta)] = len(g["materials"]) - 1
        return mats[(mi, tex, ta)]

    def reecrire(pr, t):
        # (positions, normales, UV, indices) compacts de la primitive, UV remis dans le repere de la face ; ValueError si la primitive ne se lit pas
        a, c = uv_te_inverse(t)
        at = pr.get("attributes", {})
        if pr.get("mode", 4) != 4 or "indices" not in pr or "POSITION" not in at or "TEXCOORD_0" not in at or set(at) - {"POSITION", "NORMAL", "TEXCOORD_0"}:
            raise ValueError("primitive")
        ia = g["accessors"][pr["indices"]]
        fmt = {5121: "<B", 5123: "<H", 5125: "<I"}.get(ia.get("componentType"))
        if fmt is None or ia.get("type") != "SCALAR":
            raise ValueError("indices")
        idx = [v[0] for v in tampons.lire(pr["indices"], fmt)]
        used = sorted(set(idx))
        rang = {o: k for k, o in enumerate(used)}
        pos = tampons.lire(at["POSITION"], "<3f", used)
        uv = [(a[0][0] * (u - c[0]) + a[0][1] * (v - c[1]) + 0.5, a[1][0] * (u - c[0]) + a[1][1] * (v - c[1]) + 0.5)
              for u, v in tampons.lire(at["TEXCOORD_0"], "<2f", used)]
        nor = tampons.lire(at["NORMAL"], "<3f", used) if "NORMAL" in at else None
        return pos, nor, uv, [rang[o] for o in idx]
    try:
        for p in parts:
            mt = match.get(p["uuid"])
            if mt is None:
                sans_noeud += 1
                continue
            node = nodes[mt[0]]
            if "mesh" not in node:
                continue
            mi = node["mesh"]
            prs = g["meshes"][mi].get("primitives", [])
            an, nf, tf = p["texanim"], p.get("nfaces"), p["texfaces"]
            plan = []
            for j, pr in enumerate(prs):
                f = j if nf is None or j < nf else 0           # primitive en plus des faces d'OpenSim (calotte de sphere) : face 0
                it = None
                u = tf.get(f, tf.get(None))
                fa = (an if u in feuilles else None) if an["mode"] == "frames" else feuilles.get(u)         # un defilement sur une planche : la vignette de la planche
                if fa and an["face"] in (255, f) and "material" in pr and u:
                    jou = bool(jouer and len(fa["seq"]) > 1 and fa["rate"] > 0)          # une suite de vignettes qui avance : la page la joue
                    tex = vignette(u, fa, jou)
                    t = (te_uv_face(p["te64"], f) if p["te64"] else UVT_NEUTRE) if tex is not None else None
                    if t is not None:
                        ta = None
                        if jou:
                            ta = json.dumps({"sx": fa["sx"], "sy": fa["sy"], "seq": fa["seq"], "rate": round(fa["rate"], 3), "loop": bool(fa["flags"] & 2),
                                             "pingpong": bool(fa["flags"] & 8), "reverse": bool(fa["flags"] & 4),
                                             "rest": repos[(u, fa["sx"], fa["sy"], tuple(fa["frames"]), True)]}, sort_keys=True)
                        it = (tex, None if anim_te_neutre(t) else tuple(t), ta)
                plan.append(it)
            if not any(plan):
                continue
            if par_mesh.setdefault(mi, tuple(plan)) != tuple(plan):
                partages += 1                  # meme maillage, transformations de texture differentes : les UV de l'un ne sont pas ceux de l'autre
                continue
            sig = (mi, tuple(plan), tuple(pr.get("material") for pr in prs))
            if sig not in clones:
                neuves, faits = [], 0
                for pr, it in zip(prs, plan):
                    m = materiau(pr["material"], it[0], it[2]) if it else None
                    if m is None:
                        neuves.append(pr)
                        continue
                    npr = dict(pr, material=m)
                    if it[1] is not None:
                        try:
                            pos, nor, uv, idx = reecrire(pr, it[1])
                        except (ValueError, struct.error, KeyError, IndexError, OSError):
                            ignorees += 1
                            neuves.append(pr)
                            continue
                        npr["attributes"] = dict(pr["attributes"], POSITION=extra.add_vec3(pos), TEXCOORD_0=extra.add_vec2(uv))
                        if nor is not None:
                            npr["attributes"]["NORMAL"] = extra.add_vec3(nor)
                        npr["indices"] = extra.add_indices(idx)
                    neuves.append(npr)
                    faits += 1
                me = dict(g["meshes"][mi])
                me["primitives"] = neuves
                g["meshes"].append(me)
                clones[sig] = (len(g["meshes"]) - 1, faits)
            node["mesh"] = clones[sig][0]
            traitees += 1
            n_faces += clones[sig][1]
            scan.setdefault("anim_faites", set()).add(p["uuid"])      # 1.15.241 : anim_continue ne la retraite pas
    finally:
        tampons.fermer()
    extra.finish()
    if traitees:
        g.setdefault("asset", {}).setdefault("extras", {})["animFrame"] = traitees
        if jouer and any(k[4] for k in vignettes):
            g["asset"]["extras"]["animPlay"] = 1
        print(_tr("py.oar2glb.anim_resume_0_1_2", n_faces, traitees, sum(1 for v in vignettes.values() if v is not None)))
    if sans_noeud:
        print(_tr("py.oar2glb.anim_sans_noeud_0", sans_noeud))
    if partages:
        print(_tr("py.oar2glb.anim_mesh_partage_0", partages))
    if ignorees:
        print(_tr("py.oar2glb.anim_face_ignoree_0", ignorees))
    if absentes:
        print(_tr("py.oar2glb.anim_texture_absente_0", len(absentes)))
    return traitees


def anim_continue(g, scan):
    """1.15.241 : animations de texture CONTINUES (defilement, rotation, zoom, aller-retour : drapeaux SMOOTH, ROTATE, SCALE de llSetTextureAnim) : le
    materiau de chaque face animee est copie (un materiau est partage par toutes les prims de meme texture) et porte extras.texAnim = {cont: 1, flags, sx, sy,
    start, length, rate}, les valeurs du <TextureAnimation> ; la page rejoue la formule de la visionneuse (llviewertextureanim.cpp, animateTextures). Les UV du
    GLB gardent la transformation de texture de la face (decalage de la face approche : celui de la visionneuse est remplace par l'animation). Les prims
    deja traitees par anim_frames (defilement sur une planche de vignettes) sont laissees. Rend (parties ecrites, faces, sans noeud, faces a transformation propre)."""
    faites = scan.get("anim_faites") or ()
    parts = [p for grp in scan["groups"] for p in grp["parts"]
             if (p.get("texanim") or {}).get("mode") == "scroll" and "flags" in p["texanim"] and p["uuid"] not in faites]
    if not parts:
        return 0, 0, 0, 0
    match = match_nodes(g, scan)
    match_secours(g, scan, parts, match)
    nodes, mats, clones = g.get("nodes", []), {}, {}
    n = faces = sans = propres = 0
    for p in parts:
        mt = match.get(p["uuid"])
        if mt is None:
            sans += 1
            continue
        node = nodes[mt[0]]
        if "mesh" not in node:
            continue
        mi = node["mesh"]
        prs = g["meshes"][mi].get("primitives", [])
        an, nf = p["texanim"], p.get("nfaces")
        ta = json.dumps({"cont": 1, "flags": an["flags"], "sx": an["sx"], "sy": an["sy"], "start": round(an["debut"], 6),
                         "length": round(an["longueur"], 6), "rate": round(an["cadence"], 6)}, sort_keys=True)
        plan = []
        for j, pr in enumerate(prs):
            f = j if nf is None or j < nf else 0           # primitive en plus des faces d'OpenSim (calotte de sphere) : face 0
            m = None
            if an["face"] in (255, f) and "material" in pr:
                if (g["materials"][pr["material"]].get("pbrMetallicRoughness") or {}).get("baseColorTexture") is not None:
                    m = pr["material"]
                    if p.get("te64") and not anim_te_neutre(te_uv_face(p["te64"], f)):
                        propres += 1
            plan.append(m)
        if all(m is None for m in plan):
            continue
        sig = (mi, tuple(plan), ta)
        if sig not in clones:
            neuves = []
            for pr, m in zip(prs, plan):
                if m is None:
                    neuves.append(pr)
                    continue
                if (m, ta) not in mats:
                    c = json.loads(json.dumps(g["materials"][m]))
                    c["extras"] = dict(c.get("extras") or {}, texAnim=json.loads(ta))
                    g["materials"].append(c)
                    mats[(m, ta)] = len(g["materials"]) - 1
                neuves.append(dict(pr, material=mats[(m, ta)]))
            me = dict(g["meshes"][mi])
            me["primitives"] = neuves
            g["meshes"].append(me)
            clones[sig] = len(g["meshes"]) - 1
        node["mesh"] = clones[sig]
        n += 1
        faces += sum(1 for m in plan if m is not None)
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["texCont"] = n
    return n, faces, sans, propres


def fantomes_ecrire(g, scan):
    """1.15.241 : parties fantomes (drapeau Phantom) : extras.phantom = true sur le noeud de chaque partie fantome, false sur celui des autres parties du
    meme objet (le noeud d'une partie liee est imbrique sous celui de la racine : la page lit la valeur du noeud le plus proche, une partie solide sous une
    racine fantome reste solide). La page ne les met pas dans la grille de collision : on les traverse, on les voit toujours. Rend (ecrites, sans noeud)."""
    groupes = [grp for grp in scan["groups"] if any(p.get("phantom") for p in grp["parts"])]
    if not groupes:
        return 0, 0
    match, nodes = match_nodes(g, scan), g.get("nodes", [])
    n = sans = 0
    for grp in groupes:
        for p in grp["parts"]:
            m = match.get(p["uuid"])
            if not m:
                sans += 1 if p.get("phantom") else 0
                continue
            nd = nodes[m[0]]
            ex = nd.get("extras") if isinstance(nd.get("extras"), dict) else {}
            ex["phantom"] = bool(p.get("phantom"))
            nd["extras"] = ex
            n += 1 if p.get("phantom") else 0
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["phantom"] = n
    return n, sans


def sieges_ecrire(g, scan):
    """1.16.10 : places assises (llSitTarget) : extras.sits = [{"p": place, "f": direction du regard}] sur le noeud de la partie, dans son repere (translation et rotation, sans echelle) ;
    partie sans noeud (boule de pose invisible) : sur une autre partie du meme objet. Rend (places ecrites, dont parties invisibles, objets entierement invisibles laisses)."""
    groupes = [grp for grp in scan["groups"] if any(p.get("sit") for p in grp["parts"])]
    if not groupes:
        return 0, 0, 0
    match, tree, nodes = match_nodes(g, scan), Tree(g), g.get("nodes", [])
    n = inv = sans = 0

    def tourne(q, v):
        r = _qmul(_qmul(q, [v[0], v[1], v[2], 0.0]), _qconj(q))
        return r[:3]
    for grp in groupes:
        rac = grp["parts"][0]
        q0, g0 = _qnorm(rac["rot"] or [0, 0, 0, 1]), rac["gpos"] or [0, 0, 0]
        relais = next((match[p["uuid"]][0] for p in grp["parts"] if p["uuid"] in match), None)
        for i, p in enumerate(grp["parts"]):
            s = p.get("sit")
            if not s:
                continue
            m = match.get(p["uuid"])
            k = m[0] if m else relais
            if k is None:
                sans += 1
                continue
            qw = q0 if i == 0 else _qmul(q0, _qnorm(p["rot"] or [0, 0, 0, 1]))
            pw = g0 if i == 0 else [a + b for a, b in zip(g0, tourne(q0, p["off"] or [0, 0, 0]))]
            place = [a + b for a, b in zip(pw, tourne(qw, s["p"]))]
            vers = tourne(_qmul(qw, s["q"]), [1.0, 0.0, 0.0])
            mw = tree.world(k)
            cols = [[x / (math.sqrt(sum(y * y for y in mw[c * 4:c * 4 + 3])) or 1.0) for x in mw[c * 4:c * 4 + 3]] for c in range(3)]
            dans = lambda v: [round(sum(cols[c][x] * v[x] for x in range(3)), 4) + 0.0 for c in range(3)]
            gl = lambda v: [v[0], v[2], -v[1]]
            ex = nodes[k].get("extras") if isinstance(nodes[k].get("extras"), dict) else {}
            l = ex.setdefault("sits", [])
            if len(l) < 32:
                l.append({"p": dans([a - b for a, b in zip(gl(place), mw[12:15])]), "f": dans(gl(vers))})
                n += 1
                inv += 0 if m else 1
            nodes[k]["extras"] = ex
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["sits"] = n
    return n, inv, sans


def textes_places(g, scan):
    """1.15.263 : {uuid de la partie: (noeud ou None, place dans le repere du GLB)} des parties a texte flottant. A appeler AVANT repair : il retire les prims
    invisibles, qui portent souvent un texte."""
    parts = [p for grp in scan["groups"] for p in grp["parts"] if p.get("text")]
    if not parts:
        return {}
    match, tree, out = match_nodes(g, scan), Tree(g), {}
    for p in parts:
        m = match.get(p["uuid"])
        w = tree.world(m[0]) if m else None
        out[p["uuid"]] = (m[0], [w[12], w[13], w[14]]) if m else (None, [p["wpos"][0], p["wpos"][2], -p["wpos"][1]])
    return out


def textes_ecrire(g, scan, places, size, vmax):
    """1.15.263 : textes flottants : extras.texts = [{t, c, h, r, p}] sur le noeud de la partie s'il a une forme (lui ou ses enfants) ; prim invisible : sur une
    autre partie du meme objet, avec p = decalage dans le repere de ce noeud ; objet entierement invisible : asset.extras.texts, p dans le repere du GLB (aucun
    noeud ajoute : le centre de la region, donc la place des zones, ne change pas). h = 0,6 x la hauteur de la prim, r = son rayon (visionneuse).
    Rend (ecrits, dont prims invisibles, textes transparents laisses)."""
    if not places:
        return 0, 0, 0
    nodes, tree, forme, pile = g.get("nodes", []), Tree(g), {}, [i for sc in g.get("scenes", []) for i in sc.get("nodes", [])]
    ordre = []
    while pile:
        i = pile.pop()
        if i in forme:
            continue
        forme[i] = "mesh" in nodes[i]
        ordre.append(i)
        pile.extend(nodes[i].get("children", []))
    for i in reversed(ordre):      # un noeud sans maillage garde sa place s'il a un enfant visible
        forme[i] = forme[i] or any(forme.get(c) for c in nodes[i].get("children", []))
    match, libres = match_nodes(g, scan), []
    n = caches = transp = 0
    for grp in scan["groups"]:
        for p in grp["parts"]:
            tx = p.get("text")
            if not tx:
                continue
            if tx["c"][3] == 0:
                transp += 1
                continue
            sc = p["scale"] or [0.5, 0.5, 0.5]
            e = {"t": tx["t"], "c": tx["c"], "h": round(0.6 * sc[2], 3), "r": round(math.sqrt(sum(v * v for v in sc)) / 2, 3)}
            i, pos = places[p["uuid"]]
            if i is None or not forme.get(i):
                caches += 1
                i = next((match[q["uuid"]][0] for q in grp["parts"] if q["uuid"] in match and forme.get(match[q["uuid"]][0])), None)
                if i is not None:
                    m = mat_inv(tree.world(i))
                    pos = [sum(m[c * 4 + r] * v for c, v in enumerate(pos + [1.0])) for r in range(3)]
                elif not dans_region(pos[0], -pos[2], pos[1], size, vmax):
                    continue
                e["p"] = [round(v, 3) for v in pos]
            n += 1
            if i is None:
                libres.append(e)
                continue
            ex = nodes[i].get("extras") if isinstance(nodes[i].get("extras"), dict) else {}
            ex.setdefault("texts", []).append(e)
            nodes[i]["extras"] = ex
    if libres:
        g.setdefault("asset", {}).setdefault("extras", {})["texts"] = libres
    return n, caches, transp


def souples_ecrire(g, scan):
    """1.15.259 : parties souples (PathCurve 128) : extras.flexi = {s, t, d, g, w, f} (souple_partie) sur le noeud de chaque partie souple ; marque
    asset.extras.flexi (nombre). Le noeud d'une partie souple a l'axe Z de la prim comme axe Z local (convoar) : la page la pliera le long de cet axe.
    Rend (ecrites, sans noeud)."""
    parts = [p for grp in scan["groups"] for p in grp["parts"] if p.get("flexi")]
    if not parts:
        return 0, 0
    match, nodes = match_nodes(g, scan), g.get("nodes", [])
    n = sans = 0
    for p in parts:
        m = match.get(p["uuid"])
        if not m:
            sans += 1
            continue
        nd = nodes[m[0]]
        ex = nd.get("extras") if isinstance(nd.get("extras"), dict) else {}
        ex["flexi"] = dict(p["flexi"])
        nd["extras"] = ex
        n += 1
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["flexi"] = n
    return n, sans


def rotations_ecrire(g, scan):
    """1.15.238 : rotations continues : extras.spin = [x, y, z] (rad/s) sur le noeud de chaque partie qui tourne, axe exprime dans le repere du PARENT du
    noeud (la page fait q <- dQ(angle) . q, comme la visionneuse : setRotation(getRotation() * dQ)). L'axe d'OpenSim (repere du parent de la partie :
    region pour une racine, racine pour une partie liee) est mis dans le repere monde d'OpenSim, puis glTF (X, Z, -Y), puis ramene dans le repere monde
    du parent du noeud : la structure du GLB de convoar (racine tournee vers Y en haut, parties imbriquees) n'importe pas.
    Rend (ecrites, ecartees : physiques ou en mouvement, sans noeud)."""
    parts = [(grp, i, p) for grp in scan["groups"] for i, p in enumerate(grp["parts"]) if p.get("spin")]
    rejets = sum(1 for _, _, p in parts if p["spin"].get("rejet"))
    parts = [x for x in parts if not x[2]["spin"].get("rejet")]
    if not parts:
        return 0, rejets, 0
    match, tree, nodes = match_nodes(g, scan), Tree(g), g.get("nodes", [])
    n = sans = 0
    for grp, i, p in parts:
        m = match.get(p["uuid"])
        if not m:
            sans += 1
            continue
        w = p["spin"]["w"]
        a = w if i == 0 else rot_vec(grp["parts"][0]["rot"] or [0, 0, 0, 1], w)      # repere monde d'OpenSim
        a = [a[0], a[2], -a[1]]                                                    # glTF
        par = tree.parent.get(m[0])
        if par is not None:
            mw = tree.world(par)
            cols = []
            for c in range(3):
                col = mw[c * 4:c * 4 + 3]
                l = math.sqrt(sum(x * x for x in col)) or 1.0
                cols.append([x / l for x in col])
            a = [sum(cols[c][k] * a[k] for k in range(3)) for c in range(3)]      # transposee de la rotation du parent
        l = math.sqrt(sum(x * x for x in a))
        if l <= 0:
            continue
        k = math.sqrt(sum(x * x for x in w)) / l
        nd = nodes[m[0]]
        ex = nd.get("extras") if isinstance(nd.get("extras"), dict) else {}
        ex["spin"] = [round(x * k, 6) for x in a]
        nd["extras"] = ex
        n += 1
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["spin"] = n
    return n, rejets, sans


def mouvements_ecrire(g, scan):
    """1.15.269 : mouvements programmes (llSetKeyframedMotion, enregistres dans l'OAR) : extras.kfm = {"d": duree d'un cycle (s), "k": [[t, x, y, z, qx, qy, qz, qw]...],
    "c": pivot} sur le noeud le plus haut de l'objet (sur chacun des plus hauts, si sa racine invisible a ete retiree). Tout est dans le repere du noeud tel
    qu'il est dans le fichier (translation et rotation, sans echelle) : etape = deplacement du pivot et rotation autour de lui a partir de cette pose ; un objet deplace
    ensuite (page, export) garde donc son mouvement. c : place de la racine de l'objet dans ce repere, absente quand c'est le noeud lui-meme.
    Rend (objets ecrits, laisses immobiles : arretes, aller simple ou sans retour, illisibles, sans noeud)."""
    objs = [grp for grp in scan["groups"] if grp["parts"] and grp["parts"][0].get("kfm")]
    if not objs:
        return 0, 0, 0, 0
    illis = sum(1 for grp in objs if grp["parts"][0]["kfm"].get("illisible"))
    objs = [(grp, kfm_trajet(grp["parts"][0]["kfm"])) for grp in objs if not grp["parts"][0]["kfm"].get("illisible")]
    fixes = sum(1 for _, t in objs if not t)
    objs = [x for x in objs if x[1]]
    if not objs:
        return 0, fixes, illis, 0
    match, tree, nodes = match_nodes(g, scan), Tree(g), g.get("nodes", [])
    n = sans = 0

    def gl(v):
        return [v[0], v[2], -v[1]]

    def cadre(mw):                                # colonnes de rotation (sans echelle) d'une matrice
        cols = []
        for c in range(3):
            col = mw[c * 4:c * 4 + 3]
            l = math.sqrt(sum(x * x for x in col)) or 1.0
            cols.append([x / l for x in col])
        return cols

    def dans(cols, v):
        return [sum(cols[c][k] * v[k] for k in range(3)) for c in range(3)]
    for grp, trajet in objs:
        rac = grp["parts"][0]
        ids = {match[p["uuid"]][0] for p in grp["parts"] if p["uuid"] in match}
        hauts = []
        for i in sorted(ids):
            p = tree.parent.get(i)
            while p is not None and p not in ids:
                p = tree.parent.get(p)
            if p is None:
                hauts.append(i)
        if not hauts:
            sans += 1
            continue
        gpos, q0 = rac["gpos"] or [0, 0, 0], _qnorm(rac["rot"] or [0, 0, 0, 1])
        dec = [a - b for a, b in zip(gpos, rac["kfm"]["serpos"])]      # objet deplace depuis l'enregistrement du mouvement (UpdateSceneObject)
        m0 = match.get(rac["uuid"])
        for i in hauts:
            par = tree.parent.get(i)
            ech = 1.0                             # unite du parent du noeud (la page ajoute le deplacement a sa translation)
            if par is not None:
                mp = tree.world(par)
                ech = math.sqrt(sum(x * x for x in mp[0:3])) or 1.0
            mw = tree.world(i)
            cols = cadre(mw)
            c = [0.0] * 3
            if not m0 or m0[0] != i:
                c = [v / ech for v in dans(cols, [a - b for a, b in zip(gl(gpos), mw[12:15])])]
            cles, prec = [], None
            for ms, pos, rot in trajet:
                d = [v / ech for v in dans(cols, gl([a + b - e for a, b, e in zip(pos, dec, gpos)]))]
                r = _qmul(rot, _qconj(q0))        # rotation du monde depuis la pose du fichier
                r = _qnorm(dans(cols, gl(r[:3])) + [r[3]])
                if prec and sum(a * b for a, b in zip(prec, r)) < 0:
                    r = [-v for v in r]
                prec = r
                cles.append([round(ms / 1000, 4)] + [round(v, 4) + 0.0 for v in d] + [round(v, 6) + 0.0 for v in r])
            e = {"d": cles[-1][0], "k": cles}
            if any(abs(v) > 0.001 for v in c):
                e["c"] = [round(v, 4) + 0.0 for v in c]
            ex = nodes[i].get("extras") if isinstance(nodes[i].get("extras"), dict) else {}
            ex["kfm"] = e
            nodes[i]["extras"] = ex
        n += 1
    if n:
        g.setdefault("asset", {}).setdefault("extras", {})["kfm"] = n
    return n, fixes, illis, sans


def pbr_appliquer(g, scan, oar, taille_max, textures=None):
    # remplace, face par face, le matériau convoar des prims PBR : la primitive glTF j reçoit le matériau de la face j (convoar sort
    # une primitive par face qui a de la géométrie, dans l'ordre des faces ; une primitive au-delà du nombre de faces d'OpenSim reçoit
    # celui de la face 0). Un maillage partagé entre prims de matériaux différents est copié. textures : {UUID: octets JPEG 2000} (sinon relues dans l'OAR).
    mats = dict(scan.get("pbr_mats") or {})
    mats.setdefault(PBR_DEFAUT, PBR_VIERGE)
    parts = [p for grp in scan["groups"] for p in grp["parts"] if p.get("pbr")]
    if not parts:
        return None
    match = match_nodes(g, scan)
    voulus = set()
    for p in parts:
        for f, u in p["pbr"]["faces"].items():
            if u in mats:
                voulus |= {s for s in pbr_slots(mats[u], p["pbr"]["ovr"].get(f)) if s}
    if textures is None:
        textures = pbr_lire_textures(oar, voulus) if voulus and pbr_pillow() else {}
    if voulus and pbr_pillow() is None:
        print(_tr("py.oar2glb.pbr_pillow_absent"))
    extra = ExtraBuffer(g)
    st, clones, sans_noeud, sans_mat, n_prims = Pbr(g, extra, mats, textures, taille_max), {}, 0, set(), 0
    for p in parts:
        mt = match.get(p["uuid"])
        if mt is None:
            sans_noeud += 1
            continue
        node = g["nodes"][mt[0]]
        if "mesh" not in node:
            continue
        mi = node["mesh"]
        prs = g["meshes"][mi]["primitives"]
        neuf = []
        nf = p["pbr"].get("nfaces")
        for j, pr in enumerate(prs):
            f = j if nf is None or j < nf else 0           # primitive en plus des faces d'OpenSim (calotte de sphère) : face 0
            u = p["pbr"]["faces"].get(f)
            if u in mats:
                neuf.append(st.materiau(u, p["pbr"]["ovr"].get(f)))
            else:
                if u and u != PBR_NUL:
                    sans_mat.add(u)
                neuf.append(pr.get("material"))
        if all(neuf[j] == prs[j].get("material") for j in range(len(prs))):
            continue
        cle = (mi, tuple(neuf))
        if cle not in clones:
            me = dict(g["meshes"][mi])
            me["primitives"] = [dict(pr, material=nm) if nm is not None else dict(pr) for pr, nm in zip(prs, neuf)]
            g["meshes"].append(me)
            clones[cle] = len(g["meshes"]) - 1
        node["mesh"] = clones[cle]
        n_prims += 1
    extra.finish()
    if st.transform:
        g.setdefault("extensionsUsed", [])
        if "KHR_texture_transform" not in g["extensionsUsed"]:
            g["extensionsUsed"].append("KHR_texture_transform")
    print(_tr("py.oar2glb.pbr_resume_0_1_2_3", n_prims, len(st.mat_idx), sum(1 for v in st.tex_idx.values() if v is not None), len(extra.data)))
    if sans_noeud:
        print(_tr("py.oar2glb.pbr_sans_noeud_0", sans_noeud))
    if sans_mat:
        print(_tr("py.oar2glb.pbr_materiau_absent_0", len(sans_mat)))
    if st.absentes and pbr_pillow():
        print(_tr("py.oar2glb.pbr_textures_absentes_0", len(st.absentes)))
    return n_prims


# ---------- --diag ----------
def read_glb_json(path):
    path = Path(path)
    if path.suffix.lower() == ".gltf":
        return load_gltf(path)
    d = path.read_bytes()
    if d[:4] != b"glTF":
        sys.exit(_tr("py.oar2glb.erreur_0_n_est_pas_un", path))
    ln, kind = struct.unpack_from("<I4s", d, 12)
    return json.loads(d[20:20 + ln].decode("utf-8"))


def fmt3(v):
    return "(" + ", ".join(f"{x:.3g}" for x in v) + ")" if v else "?"


def diag(scan, g, glb_label, base=None):
    match = match_nodes(g, scan) if g else {}
    parts = [(grp, p) for grp in scan["groups"] for p in grp["parts"]]
    print(_tr("py.oar2glb.diag_0_objet_s_1_partie", len(scan['groups']), len(parts), 'oui' if scan['terrain'] else 'non', 'GLB ' + glb_label if g else _tr('py.oar2glb.pas_de_glb_correspondance_non_evaluee')))
    nr = ni = nm = 0
    boxes = rig_box_roots(scan)
    for k, (grp, p) in enumerate(parts, 1):
        sk = scan["skins"].get(p["mesh"]) if p["mesh"] else None
        if sk and sk["bsm"]:
            rig, nr = "oui", nr + 1
        elif sk:
            rig = "oui (" + (sk["err"] or _tr("py.oar2glb.sans_bind_shape_matrix")) + ")"
        else:
            rig = "non" if p["mesh"] else _tr("py.oar2glb.non_pas_un_mesh")
        bsm = sk["bsm"] if sk and sk["bsm"] else None
        bs = fmt3([math.sqrt(sum(bsm[c * 4 + r] ** 2 for r in range(3))) for c in range(3)]) if bsm else "-"
        ni += p["invisible"]
        if g:
            if p["uuid"] in match:
                n, how = match[p["uuid"]]
                nm += 1
                node = g["nodes"][n]
                sc = node.get("scale") or (mat_trs(node["matrix"])[2] if "matrix" in node else None)
                gl = _tr("py.oar2glb.nud_0_1_2_echelle_du", n, node.get('name', ''), how, fmt3(sc) if sc else 'aucune') + (_tr("py.oar2glb.echelle_du_prim_appliquee_0", rigged_scale_mode(node, p['scale'] or [1, 1, 1])) if bsm else "")
            else:
                gl = _tr("py.oar2glb.nud_introuvable")
        else:
            gl = "-"
        racine = "racine" if p is grp["parts"][0] else "enfant"
        print(_tr("py.oar2glb.0_5d_1_2_3_rigge", k, p['name'] or '(sans nom)', p['uuid'], racine, rig, fmt3(p['scale']), bs, 'oui' if p['invisible'] else 'non', 'oui' if p['uuid'] in boxes else 'non', gl))
        if bsm or p["uuid"] in boxes or p["invisible"]:
            gz = terrain_height(scan["terrain"], p["gpos"][0], p["gpos"][1])
            print(_tr("py.oar2glb.diag_pos", fmt3(p['gpos']), ('%.2f m' % gz) if gz is not None else _tr("py.oar2glb.unknown"), p['tex']) + (_tr("py.oar2glb.translation_bind_shape_0", fmt3(bsm[12:15])) if bsm else ""))
            if bsm:
                sk = scan["skins"][p["mesh"]]
                print(_tr("py.oar2glb.bind_shape_matrix_0", [round(v, 4) for v in bsm]))
                ud = union_domain(sk["dom"])
                print(_tr("py.oar2glb.domaine_de_position_du_mesh_0", len(sk['dom'])) + (f"{fmt3(ud[0])} .. {fmt3(ud[1])}" if ud else _tr("py.oar2glb.unreadable")))
                if g and base is not None and p["uuid"] in match and "mesh" in g["nodes"][match[p["uuid"]][0]]:
                    try:
                        pts, cc = [], {}
                        for pr in g["meshes"][g["nodes"][match[p["uuid"]][0]]["mesh"]].get("primitives", []):
                            pts += read_vec3(g, base, cc, pr["attributes"]["POSITION"])
                        lo_ = [min(q[k] for q in pts) for k in range(3)]
                        hi_ = [max(q[k] for q in pts) for k in range(3)]
                        pa = g["meshes"][g["nodes"][match[p["uuid"]][0]]["mesh"]]["primitives"][0]["attributes"]["POSITION"]
                        ac = g["accessors"][pa]
                        bv = g["bufferViews"][ac["bufferView"]]
                        bf = g["buffers"][bv.get("buffer", 0)]
                        print(_tr("py.oar2glb.accesseur_position_0_bufferview_1_buffer", ac, bv, str(bf.get('uri'))[:60], bf.get('byteLength'), pts[:3]))
                        print(_tr("py.oar2glb.sommets_du_glb_axes_opensim_x", fmt3([lo_[0], -hi_[2], lo_[1]]), fmt3([hi_[0], -lo_[2], hi_[1]]), fmt3([hi_[0] - lo_[0], hi_[2] - lo_[2], hi_[1] - lo_[1]]), len(pts)))
                    except Exception as e:
                        print(_tr("py.oar2glb.sommets_du_glb_illisibles_0", e))
            if g and p["uuid"] in match:
                node = g["nodes"][match[p["uuid"]][0]]
                if "mesh" in node:
                    for pr in g["meshes"][node["mesh"]].get("primitives", [])[:3]:
                        m = g["materials"][pr["material"]] if "material" in pr else {}
                        ti = ((m.get("pbrMetallicRoughness") or {}).get("baseColorTexture") or {}).get("index")
                        im = ""
                        if ti is not None and ti < len(g.get("textures", [])):
                            src = g["textures"][ti].get("source")
                            if src is not None and src < len(g.get("images", [])):
                                im = str(g["images"][src].get("uri") or g["images"][src].get("name") or "")[:60]
                        print(_tr("py.oar2glb.materiau_glb_0_r_couleur_1", m.get('name'), (m.get('pbrMetallicRoughness') or {}).get('baseColorFactor'), m.get('alphaMode', 'OPAQUE'), im or '-'))
    print(_tr("py.oar2glb.diag_rigges_0_transparents_1_boites", nr, ni, len(boxes), nm, len(parts)))
    if g:
        cache, nv = {}, 0
        for n in g.get("nodes", []):
            nv += node_all_invisible(g, n, cache)
        print(_tr("py.oar2glb.diag_nuds_glb_dont_tous_les", nv))
        print(_tr("py.oar2glb.diag_uuid_lisibles_dans_les_nuds", len(node_uuids(g))))
        for i, n in enumerate(g.get("nodes", [])[:6]):
            print(_tr("py.oar2glb.node_0_nom_1_r_extras", i, n.get('name'), json.dumps(n.get('extras'))[:100], sorted(k for k in n if k not in ('name', 'extras'))))


def axe_projecteur(p, racine, i):
    # axe -Z local de la prim, dans le repère de la région (enfant : sa rotation puis celle de la racine) ; sens réel du faisceau à vérifier
    axe = rot_vec(p["rot"] or [0, 0, 0, 1], [0, 0, -1]) if i else [0, 0, -1]
    return rot_vec(racine["rot"] or [0, 0, 0, 1], axe)


LUMIERES_FORMAT = 1         # 1.15.81 : version du format de X.lights.json (figé : les pages le liront sans nouvelle conversion)
FLAMME_DIST = 1.5           # 1.15.235 : distance (m) au plus entre une lumiere et une partie animee par vignettes du meme objet lie pour la dire flamme (cle flicker, facultative : format 1 inchange)


def lumieres_json(scan, size, vmax):
    """1.15.81 : contenu de X.lights.json, ou None si aucune prim n'éclaire. Repère du GLB (glTF : X, Z, -Y d'OpenSim, en mètres).
    Objets hors région (même règle que drop_far, sur la position de la racine) : ignorés. Arrondis : 3 décimales (4 pour les grandeurs sans unité)."""
    out, bright, nuit, clic = [], [], lampes_nuit(scan), lampes_clic(scan)
    for grp in scan["groups"]:
        racine = grp["parts"][0]
        gp = racine.get("gpos") or [0, 0, 0]
        if not dans_region(gp[0], gp[1], gp[2], size, vmax):
            continue
        flammes = [q.get("wpos") or gp for q in grp["parts"] if (q.get("texanim") or {}).get("mode") == "frames"]   # 1.15.235 : parties qui jouent une planche de vignettes (flammes)
        for i, p in enumerate(grp["parts"]):
            li, ln = p.get("light"), nuit.get(p["uuid"])
            eteinte = not li and ln and ln["li"]      # 1.15.271 : lampe de nuit eteinte dans l'OAR (sauvegarde de jour) : la lumiere que son script allume
            if eteinte:
                li = ln["li"]
            cl = None if ln else clic.get(p["uuid"])      # 1.16.16 : un clic l'allume et l'eteint
            allumee = bool(li)
            if cl and not li:
                li = cl["li"]
            w = p.get("wpos") or gp
            if not li:
                if p.get("fbfaces") and not p["invisible"]:   # 1.15.100 : objet fullbright sans lumiere : la page dessine ces faces sans eclairage (cle bright)
                    bright.append({"name": p["name"] or "", "uuid": p["uuid"], "position": [round(w[0], 3) + 0.0, round(w[2], 3) + 0.0, round(-w[1], 3) + 0.0], "faces": p["fbfaces"]})
                continue
            e = {"name": p["name"] or "", "uuid": p["uuid"], "position": [round(w[0], 3) + 0.0, round(w[2], 3) + 0.0, round(-w[1], 3) + 0.0],
                 "color": [round(min(1.0, max(0.0, c)), 4) for c in li["color"]], "intensity": round(li["intensity"], 4), "radius": round(li["radius"], 3),
                 "falloff": round(li["falloff"], 4), "cutoff": round(li["cutoff"], 4), "invisible": bool(p["invisible"])}
            if any(math.dist(w, f) <= FLAMME_DIST for f in flammes):   # 1.15.235 : lumiere d'une flamme (vignettes animees a FLAMME_DIST au plus, meme objet lie) : la page la fait vaciller
                e["flicker"] = True
            if p.get("glowfaces") is not None:   # 1.15.88 : faces fullbright ou glow de la prim (0 a 8 ; la page n'allume que celles-la) ; absente : TextureEntry illisible
                e["faces"] = p["glowfaces"]
            if ln:                                    # 1.15.271 : allumee la nuit seulement ; couleurs de la lampe allumee et eteinte ecrites dans son script
                e["night"] = True
                if eteinte and ln["plein"]:
                    e["faces"] = list(range(9))
                for cle, c in (("nightColor", ln["nuit"]), ("dayColor", ln["jour"])):
                    if c:
                        e[cle] = [round(min(1.0, max(0.0, x)), 4) for x in c]
            if cl:
                e["click"] = allumee      # allumee ou eteinte dans l'OAR
                if cl["plein"]:
                    e["faces"] = list(range(9))
                vis = clic_visible(cl["tap"], grp["parts"], w, gp)
                e["tap"] = [{"n": q["name"] or "", "p": [round(z[0], 3) + 0.0, round(z[2], 3) + 0.0, round(-z[1], 3) + 0.0]} for q in vis[:200] if q for z in [q.get("wpos") or q.get("gpos") or gp]]
            pr = li["proj"]
            if pr:
                a = axe_projecteur(p, racine, i)
                e["projector"] = {"fov": round(pr["fov"], 4), "focus": round(pr["focus"], 4), "ambiance": round(pr["amb"], 4), "texture": pr["tex"],
                                  "direction": [round(a[0], 4) + 0.0, round(a[2], 4) + 0.0, round(-a[1], 4) + 0.0]}
            out.append(e)
    if not out and not bright:
        return None
    j = {"version": LUMIERES_FORMAT, "generator": "oar2glb " + VERSION, "frame": "gltf", "lights": out}
    if bright:
        j["bright"] = bright      # 1.15.100 : cle facultative (format 1 inchange : une page plus ancienne l'ignore)
    return j


# ---------- 1.15.271 : lampes qu'un script allume la nuit ----------
NUIT_SOLEIL = re.compile(r"\b(?:llGetSunDirection|llGetRegionSunDirection|osGetCurrentSunHour|osGetApparentTime|osGetApparentRegionTime)\s*\(")
NUIT_APPEL = re.compile(r"\b(llSet(?:Link)?PrimitiveParams(?:Fast)?)\s*\(")
NUIT_CONST = re.compile(r"^\s*(?:vector|float|integer)\s+(\w+)\s*=\s*([^;]+);", re.M)


def _lsl_args(s, i):
    # s[i] = '(' ou '[' ou '<' : (elements separes par des virgules au premier niveau, index apres la fermeture), ou (None, i) si rien ne ferme
    out, n, d, k = [], 0, i + 1, i
    ferme = {"(": ")", "[": "]", "<": ">"}[s[i]]
    while k < len(s):
        c = s[k]
        if c == '"':
            k += 1
            while k < len(s) and s[k] != '"':
                k += 2 if s[k] == "\\" else 1
        elif c in "([" or (c == "<" and re.match(r"<[^<>;=]*,[^<>;=]*,[^<>;=]*>", s[k:k + 200])):
            n += 1
        elif c in ")]" or (c == ">" and n and (ferme == ">" or "<" in s[d:k])):
            n -= 1
            if n == 0:
                out.append(s[d:k].strip())
                return out, k + 1
        elif c == "," and n == 1:
            out.append(s[d:k].strip())
            d = k + 1
        k += 1
    return None, i


def _lsl_val(v, cst, prof=0):
    # nombre, vrai / faux ou vecteur d'une expression simple (constantes globales comprises), sinon None
    v = v.strip()
    if prof > 5:
        return None
    if v in ("TRUE", "FALSE"):
        return 1.0 if v == "TRUE" else 0.0
    if v in cst:
        return _lsl_val(cst[v], cst, prof + 1)
    m = re.fullmatch(r"<([^,<>]+),([^,<>]+),([^,<>]+)>", v)
    if m:
        c = [_lsl_val(x, cst, prof + 1) for x in m.groups()]
        return c if all(isinstance(x, float) for x in c) else None
    try:
        return float(v.rstrip("fF")) if re.fullmatch(r"[-+]?[\d.]+(?:[eE][-+]?\d+)?[fF]?", v) else None
    except ValueError:
        return None


def script_nuit(txt):
    """1.15.271 : script qui allume une lampe selon le soleil d'OpenSim : {"lien": il agit sur d'autres parties de l'objet, "li": lumiere allumee (comme lumiere_partie) ou None,
    "nuit", "jour": couleurs [r, g, b] de la lampe allumee et eteinte, ou None, "plein": il allume toutes ses faces en fullbright} ; None pour tout autre script.
    Reconnu : il lit le soleil (llGetSunDirection ou l'heure du soleil) ET allume puis eteint une lumiere (PRIM_POINT_LIGHT). Les valeurs ecrites en clair ou en constantes
    globales sont lues ; ce qui est calcule est laisse de cote."""
    if not txt:
        return None
    s = SON_COMMENTAIRE.sub(" ", txt)
    if not NUIT_SOLEIL.search(s) or "PRIM_POINT_LIGHT" not in s:
        return None
    cst = {m.group(1): m.group(2).strip() for m in NUIT_CONST.finditer(s.split("default", 1)[0])}
    r = {"lien": False, "li": None, "nuit": None, "jour": None, "plein": False}
    etat = None
    for m in NUIT_APPEL.finditer(s):
        args, _ = _lsl_args(s, m.end() - 1)
        lien = "Link" in m.group(1)
        k = 1 if lien else 0
        if not args or len(args) <= k or not args[k].startswith("["):
            continue
        el, _ = _lsl_args(args[k], 0)
        el, i, coul, plein = el or [], 0, None, None
        while i < len(el):
            e = el[i]
            if e == "PRIM_POINT_LIGHT" and i + 5 < len(el):
                on = _lsl_val(el[i + 1], cst)
                etat = None if on is None else on > 0
                r["lien"] = r["lien"] or lien
                v = [_lsl_val(x, cst) for x in el[i + 2:i + 6]]
                if etat and isinstance(v[0], list) and all(isinstance(x, float) for x in v[1:]) and not r["li"]:
                    r["li"] = {"color": v[0], "intensity": v[1], "radius": v[2], "falloff": v[3], "cutoff": 0.0, "proj": None}
                i += 6
            elif e == "PRIM_COLOR" and i + 3 < len(el):
                c = _lsl_val(el[i + 2], cst)
                if el[i + 1] == "ALL_SIDES" and isinstance(c, list):
                    coul = c
                i += 4
            elif e == "PRIM_FULLBRIGHT" and i + 2 < len(el):
                f = _lsl_val(el[i + 2], cst)
                if el[i + 1] == "ALL_SIDES" and f is not None:
                    plein = f > 0
                i += 3
            else:
                i += 1
        on = plein if plein is not None else etat
        if on:
            r["plein"] = r["plein"] or bool(plein)
        if coul and on is not None and not r["nuit" if on else "jour"]:
            r["nuit" if on else "jour"] = coul
    return r if etat is not None or r["li"] else None


def lampes_nuit(scan):
    """1.15.271 : {uuid de partie: script_nuit} des parties qu'un script allume la nuit : celle qui porte le script, et toutes les parties qui eclairent de son objet quand le
    script agit sur les autres parties (llSetLinkPrimitiveParams)."""
    scripts, lus, out = scan.get("scripts") or {}, {}, {}
    for grp in scan["groups"]:
        for p in grp["parts"]:
            for _, a, ty in p.get("inv") or []:
                if ty != 10:
                    continue
                if a not in lus:
                    lus[a] = script_nuit(scripts.get(a))
                r = lus[a]
                if not r:
                    continue
                if r["lien"]:
                    for q in grp["parts"]:
                        if q.get("light"):
                            out.setdefault(q["uuid"], dict(r, li=None, nuit=None, jour=None, plein=False))
                else:
                    out[p["uuid"]] = r
    return out


# ---------- 1.16.16 : lampes qu'un clic allume ou eteint : le script est joue pendant la conversion, comme celui des portes ----------
CLIC_DECL = re.compile(r"\b(?:touch_start|touch_end|touch)\s*\(")
CLIC_DIT = re.compile(r"\b(?:llRegionSay|llSay|llShout|llWhisper)\s*\(\s*(?!(?:0|PUBLIC_CHANNEL|DEBUG_CHANNEL)\s*,)")      # 1.16.40 : parle sur un canal qui n'est pas celui du tchat
CLIC_ECOUTE = re.compile(r"\bllListen\s*\(")
CLIC_MAX, CLIC_TOURS = 40, 8      # parties touchees au plus par objet ; clics joues au plus sur chacune


CLIC_MENU = 0.08             # m : une partie plus petite dans toutes ses dimensions ne se vise pas (coeur de flamme)


def clic_visible(tap, parts, w, g0):
    """1.16.42 : parties a cliquer que l'on peut viser : les visibles de tap ; s'il n'y en a pas, ou qu'elles sont toutes minuscules, la partie visible la plus proche de w en plus"""
    menu = lambda q: bool(q.get("scale")) and max(q["scale"]) < CLIC_MENU
    vis = [q for q in tap if not q["invisible"]]
    if not vis or all(menu(q) for q in vis):
        l = [q for q in parts if not q["invisible"] and q not in vis]
        q = min([q for q in l if not menu(q)] or ([] if vis else l), key=lambda q: math.dist(q.get("wpos") or g0, w), default=None)
        if q:
            vis = vis + [q]
    return vis


def lampes_clic(scan):
    """{uuid de la partie qui eclaire: {"li": lumiere allumee (comme lumiere_partie), "plein": toutes ses faces en fullbright, "tap": [parties a cliquer]}}. Une lampe est retenue si des clics
    de suite l'allument ET l'eteignent ; a plusieurs intensites, la plus forte est gardee. Script illisible, menu (llDialog) : rien. 1.16.40 : l'ordre peut venir d'un autre objet (lampes_canal)"""
    scripts, arbres, dits, out = scan.get("scripts") or {}, {}, {}, {}

    def monde(parts, l):                               # l'objet et ses scripts, demarres
        m, o = LslMonde(scan.get("notes") or {}), LslObjet()
        m.objets.append(o)
        for i, p in enumerate(parts):
            q = LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0),
                        p["scale"] or (0.5, 0.5, 0.5), p.get("inv") or [], 0 if len(parts) == 1 else i + 1, o)
            li = p.get("light")
            q.lum = (True, tuple(li["color"]), li["intensity"], li["radius"], li["falloff"]) if li else None
            o.prims.append(q)
        o.scripts = [LslMarche(m, o.prims[x[0]], x[2], x[1]) for x in l]
        for s in o.scripts:
            s.demarrer()
        m.jouer(3.0, 200)
        return m, o

    def gestes(o, parts):                                    # [(partie touchee, scripts prevenus, parties ou cliquer)]
        par, r = {}, []
        for s in o.scripts:
            if not s.mort and any(s.a_ev(e) for e in ("touch_start", "touch", "touch_end")):
                par.setdefault(s.prim, []).append(s)
        for p, ss in par.items():
            sourdes = [q for q, x in zip(o.prims[1:], parts[1:]) if q not in par and not any(ty == 10 and dit(u)[1] for _, u, ty in x.get("inv") or [])] if p is o.prims[0] else []      # leur clic remonte a la racine ; 1.16.40 : pas celui d'une porte
            if any("llDetectedLinkNumber" in s.a.noms for s in ss):
                r += [(q, ss, [q]) for q in [p] + sourdes]
            else:
                r.append((p, ss, [p] + sourdes))
        return r[:CLIC_MAX]

    def touche(m, touchee, ss):
        for s in ss:
            for dt, e in ((0.0, "touch_start"), (0.0, "touch"), (0.1, "touch_end")):
                if s.a_ev(e):
                    m.ev(dt, s, e, [1], touchee)
        m.jouer(m.t + 1.5, 200)

    def retenir(parts, vus, tap):
        for p, v in zip(parts, vus):
            feu = [x for x in v[1:] if x[0] and x[0][0] and x[0][2] > 0 and x[0][3] > 0]
            if not feu or len(feu) == len(v) - 1:
                continue
            f, plein = max(feu, key=lambda x: (x[0][2], x[0][3]))
            r = out.setdefault(p["uuid"], {"li": {"color": list(f[1]), "intensity": min(1.0, f[2]), "radius": min(20.0, f[3]), "falloff": min(2.0, max(0.0, f[4])), "cutoff": 0.0, "proj": None}, "plein": plein, "tap": []})
            r["tap"] += [q for q in tap if q not in r["tap"]]

    def arbre(u):
        if u not in arbres:
            try:
                arbres[u] = LslScript(scripts[u])
            except (LslErreur, RecursionError, IndexError, ValueError):
                arbres[u] = None
        return arbres[u]

    def dit(u):                                        # (eclaire, se clique, passe des messages dans l'objet, parle sur un canal, ecoute), d'apres le texte
        if u not in dits:
            t = SON_COMMENTAIRE.sub(" ", scripts.get(u) or "")
            dits[u] = ("PRIM_POINT_LIGHT" in t, bool(CLIC_DECL.search(t)), "llMessageLinked" in t, bool(CLIC_DIT.search(t)), bool(CLIC_ECOUTE.search(t)))
        return dits[u]

    def lus(parts, garde):                             # [(partie, nom, script lu, eclaire, se clique, ...)]
        return [(i, n, arbre(u)) + dit(u) for i, p in enumerate(parts) for n, u, ty in p.get("inv") or [] if ty == 10 and garde(*dit(u)) and arbre(u)]
    for grp in scan["groups"]:
        parts = grp["parts"]
        l = lus(parts, lambda lum, clic, lien, *_: lum or clic and lien)
        if not any(x[3] for x in l) or not any(x[4] for x in l):
            continue
        m, o = monde(parts, l)
        depart = [(p.lum, p.plein) for p in o.prims]
        photo = m.photo()
        for touchee, ss, tap in gestes(o, parts):
            m.remettre(photo)
            for p, (a, b) in zip(o.prims, depart):
                p.lum, p.plein = a, b
            vus = [[(p.lum, p.plein)] for p in o.prims]
            for _ in range(CLIC_TOURS):
                touche(m, touchee, ss)
                for v, p in zip(vus, o.prims):
                    v.append((p.lum, p.plein))
            retenir(parts, vus, [parts[q.lien - 1 if q.lien else 0] for q in tap])
    # 1.16.40 : ordre donne a un autre objet par un canal (llRegionSay, llSay...) : chaque interrupteur est joue seul et ses messages notes ; puis chaque lampe qui ecoute les entend
    def genres(grp):                                   # (un clic y fait parler sur un canal, une lampe y ecoute)
        k = [dit(u) for p in grp["parts"] for _, u, ty in p.get("inv") or [] if ty == 10]
        return any(x[1] for x in k) and any(x[3] for x in k), any(x[0] for x in k) and any(x[4] for x in k)
    vu = [(grp,) + genres(grp) for grp in scan["groups"]]
    ordres = []                                        # (parties a cliquer, [messages de chaque clic])
    for grp in [x[0] for x in vu if x[1]] if any(x[2] for x in vu) else []:
        parts = grp["parts"]
        l = lus(parts, lambda lum, clic, lien, parle, ecoute: parle or clic and lien)
        if not any(x[4] for x in l):
            continue
        m, o = monde(parts, l)
        photo = m.photo()
        for touchee, ss, tap in gestes(o, parts):
            m.remettre(photo)
            suite = []
            for _ in range(CLIC_TOURS):
                m.dits = []
                touche(m, touchee, ss)
                suite.append(list(m.dits))
            if any(suite):
                tap = [parts[q.lien - 1 if q.lien else 0] for q in tap]
                w = tap[0].get("wpos") or parts[0]["gpos"]
                vis = clic_visible(tap, parts, w, parts[0]["gpos"])
                ordres.append(([q for q in vis if q], suite))
    ordres.sort(key=lambda x: len(x[0]))               # la page garde 200 parties par lampe : les vrais boutons avant les maisons entieres
    for grp in [x[0] for x in vu if x[2]] if ordres else []:
        m, o = monde(grp["parts"], lus(grp["parts"], lambda lum, clic, lien, parle, ecoute: lum or ecoute))
        canaux = {e[1] for x in m.ecoute.values() for e in x}
        depart = [(p.lum, p.plein) for p in o.prims]
        photo = m.photo()
        for tap, suite in ordres:
            if not tap or not any(d[1] in canaux for x in suite for d in x):
                continue
            m.remettre(photo)
            for p, (a, b) in zip(o.prims, depart):
                p.lum, p.plein = a, b
            vus = [[(p.lum, p.plein)] for p in o.prims]
            for x in suite:
                for _, ch, txt, a, portee, nom, uuid in x:
                    m.entendre(ch, txt, a, portee, nom, uuid)
                m.jouer(m.t + 1.5, 200)
                for v, p in zip(vus, o.prims):
                    v.append((p.lum, p.plein))
            retenir(grp["parts"], vus, tap)
    return out


def diag_lumieres(scan):
    # 1.15.75 : relevé des prims qui éclairent (lumière ponctuelle et projecteur d'OpenSim) ; rien n'est converti
    ls = []
    for grp in scan["groups"]:
        racine = grp["parts"][0]
        for i, p in enumerate(grp["parts"]):
            if p.get("light"):
                ls.append((p, racine, i))
    if not ls:
        print(_tr("py.oar2glb.lum_aucune"))
        return
    print(_tr("py.oar2glb.lum_titre", len(ls), sum(1 for p, _, _ in ls if p["light"]["proj"])))
    for k, (p, racine, i) in enumerate(ls, 1):
        li = p["light"]
        couleur = "#" + "".join("%02x" % int(round(max(0.0, min(1.0, c)) * 255)) for c in li["color"])
        print(_tr("py.oar2glb.lum_ligne", k, p["name"] or "?", p["uuid"], fmt3(p.get("wpos")), couleur, li["intensity"], li["radius"], li["falloff"])
              + (_tr("py.oar2glb.lum_invisible") if p["invisible"] else ""))
        pr = li["proj"]
        if pr:
            axe = axe_projecteur(p, racine, i)
            print(_tr("py.oar2glb.lum_proj", pr["fov"], math.degrees(pr["fov"]), pr["focus"], pr["amb"], pr["tex"], fmt3([round(c, 3) + 0.0 for c in axe])))


# ---------- 1.15.272 : portes et tiroirs des OAR : le script LSL est joue pendant la conversion ----------
# Un petit interprete LSL (types, etats, evenements, minuteries, messages) joue le script d'une porte dans un monde reduit : ses prims, leurs positions, une horloge simulee.
# On simule le clic, le contact ou l'approche d'un avatar et on note ou vont les prims ; la page rejoue ce mouvement. Rien d'autre du script n'est repris.
LSL_JETON = re.compile(r'\s+|//[^\n]*|/\*.*?(?:\*/|\Z)|(?P<s>"(?:[^"\\]|\\.)*")|(?P<f>(?:\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?[fF]?|\d+[eE][-+]?\d+[fF]?|\d+[fF])|(?P<h>0[xX][0-9a-fA-F]+)|(?P<i>\d+)|(?P<n>[A-Za-z_]\w*)'
                       r'|(?P<o><<=|>>=|\+\+|--|\+=|-=|\*=|/=|%=|==|!=|<=|>=|&&|\|\||<<|>>|[-+*/%=<>!&|^~(){}\[\],;.@])', re.S)
LSL_TYPES = {"integer", "float", "string", "key", "vector", "rotation", "quaternion", "list"}
LSL_NUL = "00000000-0000-0000-0000-000000000000"
LSL_AVATAR = "a0a0a0a0-0000-4000-8000-000000000001"      # avatar simule, proprietaire de tout : les portes a acces reserve s'ouvrent pour lui
LSL_PAS = 60000                  # operations au plus par evenement
LSL_PAS_TOTAL = 20000000         # et par objet (1.15.273 : appliquee ; une dizaine de secondes)
LSL_CHANGE = {"llGetTime", "llGetAndResetTime", "llGetUnixTime", "llGetTimestamp", "llGetWallclock", "llGetDate", "llGetGMTclock", "llGetTimeOfDay", "llGetSunDirection", "llFrand", "llGenerateKey",
              "llGetRegionTimeDilation", "llGetRegionFPS", "llGetFreeMemory", "llGetUsedMemory"}      # leur resultat change sans que rien ne bouge : la minuterie d'un tel script ne dort jamais


class LslErreur(Exception):
    pass


class _Etat(Exception):
    pass


class _Saut(Exception):
    pass


class _Retour(Exception):
    pass


class _Vec(tuple):
    pass


class _Rot(tuple):
    pass


def _rm(a, b):      # produit de Hamilton a x b
    return _Rot((a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
                 a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]))


def _rc(a):
    return _Rot((-a[0], -a[1], -a[2], a[3]))


def _rn(a):
    n = math.sqrt(sum(v * v for v in a))
    return _Rot(v / n for v in a) if n > 1e-9 else _Rot((0.0, 0.0, 0.0, 1.0))


def _rv(q, v):      # vecteur v tourne par q
    t = _rm(_rm(q, (v[0], v[1], v[2], 0.0)), _rc(q))
    return _Vec(t[:3])


def _euler_rot(v):
    s1, c1, s2, c2, s3, c3 = math.sin(v[0] / 2), math.cos(v[0] / 2), math.sin(v[1] / 2), math.cos(v[1] / 2), math.sin(v[2] / 2), math.cos(v[2] / 2)
    return _Rot((s1 * c2 * c3 + c1 * s2 * s3, c1 * s2 * c3 - s1 * c2 * s3, s1 * s2 * c3 + c1 * c2 * s3, c1 * c2 * c3 - s1 * s2 * s3))


def _rot_euler(q):      # llRot2Euler d'OpenSim (LSL_Api.cs)
    x, y, z, s = q
    n = x * x + y * y + z * z + s * s
    t = x * z + y * s
    if t > 0.49999 * n:
        return _Vec((0.0, math.pi / 2, 2 * math.atan2(x, s)))
    if t < -0.49999 * n:
        return _Vec((0.0, -math.pi / 2, -2 * math.atan2(x, s)))
    return _Vec((math.atan2(2 * x * s - 2 * z * y, -x * x + z * z - y * y + s * s), math.asin(max(-1.0, min(1.0, 2 * t / (n or 1)))), math.atan2(2 * z * s - 2 * x * y, x * x - z * z - y * y + s * s)))


class LslScript:
    """arbre d'un script : globales, fonctions, etats {nom: {evenement: (parametres, corps)}}. Leve LslErreur si le texte n'est pas du LSL lisible."""

    def __init__(self, texte):
        self.j, p, texte = [], 0, texte.replace("\0", "")
        while p < len(texte):
            m = LSL_JETON.match(texte, p)
            if not m:
                raise LslErreur("caractere %r" % texte[p])
            p = m.end()
            if m.lastgroup:
                self.j.append((m.lastgroup, m.group(m.lastgroup)))
        self.j.append(("o", ""))
        self.p, self.glob, self.fonc, self.etats = 0, [], {}, {}
        while self.v() != "":
            if self.v() in ("default", "state"):
                if self.pr() == "state":
                    nom = self.pr()
                else:
                    nom = "default"
                self.att("{")
                ev = self.etats[nom] = {}
                while not self.si("}"):
                    e = self.pr()
                    ev[e] = (self.params(), self.bloc())
            else:
                ty = self.pr() if self.v() in LSL_TYPES else None
                nom = self.pr()
                if self.v() == "(":
                    self.fonc[nom] = (self.params(), self.bloc(), ty)
                else:
                    self.glob.append((ty, nom, self.expr() if self.si("=") else None))
                    self.att(";")
        self.noms = {x for k, x in self.j if k == "n"}
        if "default" not in self.etats:
            raise LslErreur("pas d'etat default")

    def v(self):
        return self.j[self.p][1] if self.j[self.p][0] != "s" else "\0"

    def pr(self):
        t = self.j[self.p]
        if t[1] == "" and t[0] == "o":
            raise LslErreur("fin inattendue")
        self.p += 1
        return t[1]

    def si(self, s):
        if self.v() == s:
            self.p += 1
            return True
        return False

    def att(self, s):
        if not self.si(s):
            raise LslErreur("%s attendu, %s lu" % (s, self.v()))

    def params(self):
        self.att("(")
        out = []
        while not self.si(")"):
            ty = self.pr()
            out.append((ty, self.pr()))
            self.si(",")
        return out

    def bloc(self):
        self.att("{")
        out = []
        while not self.si("}"):
            out.append(self.instr())
        return ("bloc", out)

    def instr(self):
        t = self.v()
        if t == "{":
            return self.bloc()
        if self.si(";"):
            return ("rien",)
        if t == "if":
            self.pr()
            self.att("(")
            c = self.expr()
            self.att(")")
            a = self.instr()
            return ("if", c, a, self.instr() if self.si("else") else None)
        if t == "while":
            self.pr()
            self.att("(")
            c = self.expr()
            self.att(")")
            return ("for", [], c, [], self.instr())
        if t == "do":
            self.pr()
            a = self.instr()
            self.att("while")
            self.att("(")
            c = self.expr()
            self.att(")")
            self.att(";")
            return ("do", c, a)
        if t == "for":
            self.pr()
            self.att("(")
            a = self.liste(";")
            c = None if self.v() == ";" else self.expr()
            self.att(";")
            b = self.liste(")")
            return ("for", a, c, b, self.instr())
        if t == "return":
            self.pr()
            e = None if self.v() == ";" else self.expr()
            self.att(";")
            return ("return", e)
        if t == "state":
            self.pr()
            n = self.pr()
            self.att(";")
            return ("state", n)
        if t == "jump":
            self.pr()
            n = self.pr()
            self.att(";")
            return ("jump", n)
        if t == "@":
            self.pr()
            n = self.pr()
            self.att(";")
            return ("label", n)
        if t in LSL_TYPES and self.j[self.p + 1][0] == "n":
            ty, nom = self.pr(), self.pr()
            e = self.expr() if self.si("=") else None
            self.att(";")
            return ("decl", ty, nom, e)
        e = self.expr()
        self.att(";")
        return ("expr", e)

    def liste(self, fin):
        out = []
        while not self.si(fin):
            out.append(self.expr())
            self.si(",")
        return out

    PRI = [("||", "&&"), ("|",), ("^",), ("&",), ("==", "!="), ("<", ">", "<=", ">="), ("<<", ">>"), ("+", "-"), ("*", "/", "%")]

    def expr(self, n=-1):
        if n == -1:
            g = self.expr(0)
            if self.v() in ("=", "+=", "-=", "*=", "/=", "%="):
                o = self.pr()
                if g[0] not in ("var", "comp"):
                    raise LslErreur("affectation")
                d = self.expr()
                return ("aff", g, d if o == "=" else ("bin", o[0], g, d))
            return g
        if n == len(self.PRI):
            return self.unaire()
        g = self.expr(n + 1)
        while self.v() in self.PRI[n] and self.j[self.p][0] == "o":
            if self.v() == ">" and self.vecp and n == 5:      # fin d'un vecteur
                break
            o = self.pr()
            g = ("bin", o, g, self.expr(n + 1))
        return g

    vecp = 0

    def unaire(self):
        t = self.v()
        if t in ("-", "!", "~"):
            self.pr()
            return ("un", t, self.unaire())
        if t in ("++", "--"):
            self.pr()
            g = self.unaire()
            return ("aff", g, ("bin", t[0], g, ("cst", 1)))
        if t == "(" and self.j[self.p + 1][1] in LSL_TYPES and self.j[self.p + 2][1] == ")":
            self.pr()
            ty = self.pr()
            self.pr()
            return ("cast", ty, self.unaire())
        return self.postfixe()

    def postfixe(self):
        k, t = self.j[self.p]
        if k == "o" and t == "":
            raise LslErreur("fin inattendue")
        self.p += 1
        if k == "s":
            return ("cst", re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "    "}.get(m.group(1), m.group(1)), t[1:-1], flags=re.S))
        if k == "f":
            return ("cst", float(t.rstrip("fF")))
        if k in "ih":
            return ("cst", int(t, 16 if k == "h" else 10))
        if t == "(":
            w, self.vecp = self.vecp, 0
            e = self.expr()
            self.vecp = w
            self.att(")")
        elif t == "[":
            w, self.vecp = self.vecp, 0
            e = ("list", self.liste("]"))
            self.vecp = w
        elif t == "<":
            w, self.vecp = self.vecp, 1
            c = [self.expr(0)]
            while self.si(","):
                c.append(self.expr(0))
            self.vecp = w
            self.att(">")
            if len(c) not in (3, 4):
                raise LslErreur("vecteur")
            return ("vec", c)
        elif k == "n":
            if self.si("("):
                w, self.vecp = self.vecp, 0
                e = ("appel", t, self.liste(")"))
                self.vecp = w
            else:
                e = ("var", t)
                if self.v() == "." and self.j[self.p + 1][1] in ("x", "y", "z", "s"):
                    self.pr()
                    e = ("comp", t, "xyzs".index(self.pr()))
        else:
            raise LslErreur("%s inattendu" % t)
        if self.v() in ("++", "--"):
            if e[0] not in ("var", "comp"):
                raise LslErreur("++")
            o = self.pr()
            return ("post", e, ("bin", o[0], e, ("cst", 1)))
        return e


def _lsl_f(x):
    return "%.6f" % (x + 0.0)


def lsl_texte(v):
    if isinstance(v, float):
        return _lsl_f(v)
    if isinstance(v, (_Vec, _Rot)):
        return "<" + ", ".join("%.5f" % (x + 0.0) for x in v) + ">"
    if isinstance(v, list):
        return "".join(lsl_texte(x) for x in v)
    return str(v)


def lsl_cast(ty, v):
    if ty == "integer":
        if isinstance(v, str):
            m = re.match(r"\s*(0[xX][0-9a-fA-F]+|[-+]?\d+)", v)
            return int(m.group(1), 0 if "x" in m.group(1).lower() else 10) if m else 0
        return int(v) if isinstance(v, (int, float)) and math.isfinite(v) else 0
    if ty == "float":
        if isinstance(v, str):
            m = re.match(r"\s*[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", v)
            return float(m.group(0)) if m else 0.0
        return float(v) if isinstance(v, (int, float)) else 0.0
    if ty in ("string", "key"):
        return lsl_texte(v)
    if ty in ("vector", "rotation", "quaternion"):
        n = 3 if ty == "vector" else 4
        if isinstance(v, tuple):
            return v
        c = re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", v) if isinstance(v, str) and v.strip().startswith("<") else []
        if len(c) != n:
            c = [0.0] * 3 + [1.0] * (n - 3)
        return (_Vec if n == 3 else _Rot)(float(x) for x in c)
    if ty == "list":
        return v if isinstance(v, list) else [v]
    return v


LSL_DEFAUT = {"integer": 0, "float": 0.0, "string": "", "key": "", "vector": _Vec((0.0, 0.0, 0.0)), "rotation": _Rot((0.0, 0.0, 0.0, 1.0)), "quaternion": _Rot((0.0, 0.0, 0.0, 1.0)), "list": []}
LSL_CONST = {"TRUE": 1, "FALSE": 0, "PI": math.pi, "TWO_PI": 2 * math.pi, "PI_BY_TWO": math.pi / 2, "DEG_TO_RAD": math.pi / 180, "RAD_TO_DEG": 180 / math.pi, "SQRT2": math.sqrt(2),
             "NULL_KEY": LSL_NUL, "EOF": "\n\n\n", "ZERO_VECTOR": _Vec((0.0, 0.0, 0.0)), "ZERO_ROTATION": _Rot((0.0, 0.0, 0.0, 1.0)), "ALL_SIDES": -1, "LINK_SET": -1, "LINK_ALL_OTHERS": -2,
             "LINK_ALL_CHILDREN": -3, "LINK_THIS": -4, "LINK_ROOT": 1, "AGENT": 1, "AGENT_BY_LEGACY_NAME": 1, "AGENT_BY_USERNAME": 16, "ACTIVE": 2, "PASSIVE": 4, "SCRIPTED": 8, "STATUS_PHYSICS": 1,
             "STATUS_PHANTOM": 16, "INVENTORY_ALL": -1, "INVENTORY_NONE": -1, "INVENTORY_TEXTURE": 0, "INVENTORY_SOUND": 1, "INVENTORY_LANDMARK": 3, "INVENTORY_CLOTHING": 5, "INVENTORY_OBJECT": 6,
             "INVENTORY_NOTECARD": 7, "INVENTORY_SCRIPT": 10, "INVENTORY_BODYPART": 13, "INVENTORY_ANIMATION": 20, "INVENTORY_GESTURE": 21, "TYPE_INTEGER": 1, "TYPE_FLOAT": 2, "TYPE_STRING": 3,
             "TYPE_KEY": 4, "TYPE_VECTOR": 5, "TYPE_ROTATION": 6, "TYPE_INVALID": 0, "STRING_TRIM": 3, "STRING_TRIM_HEAD": 1, "STRING_TRIM_TAIL": 2, "CHANGED_INVENTORY": 1, "CHANGED_COLOR": 2,
             "CHANGED_SHAPE": 4, "CHANGED_SCALE": 8, "CHANGED_TEXTURE": 16, "CHANGED_LINK": 32, "CHANGED_ALLOWED_DROP": 64, "CHANGED_OWNER": 128, "CHANGED_REGION": 256, "CHANGED_TELEPORT": 512,
             "CHANGED_REGION_START": 1024, "CHANGED_REGION_RESTART": 1024, "PRIM_TYPE": 9, "PRIM_TYPE_BOX": 0, "PRIM_TYPE_CYLINDER": 1, "PRIM_TYPE_PRISM": 2, "PRIM_TYPE_SPHERE": 3, "PRIM_TYPE_TORUS": 4, "PRIM_TYPE_TUBE": 5, "PRIM_TYPE_RING": 6, "PRIM_TYPE_SCULPT": 7, "PRIM_MATERIAL": 2, "PRIM_PHYSICS": 3, "PRIM_TEMP_ON_REZ": 4, "PRIM_PHANTOM": 5, "PRIM_POSITION": 6,
             "PRIM_SIZE": 7, "PRIM_ROTATION": 8, "PRIM_TEXTURE": 17, "PRIM_COLOR": 18, "PRIM_BUMP_SHINY": 19, "PRIM_FULLBRIGHT": 20, "PRIM_FLEXIBLE": 21, "PRIM_TEXGEN": 22, "PRIM_POINT_LIGHT": 23,
             "PRIM_GLOW": 25, "PRIM_TEXT": 26, "PRIM_NAME": 27, "PRIM_DESC": 28, "PRIM_ROT_LOCAL": 29, "PRIM_PHYSICS_SHAPE_TYPE": 30, "PRIM_OMEGA": 32, "PRIM_POS_LOCAL": 33, "PRIM_LINK_TARGET": 34,
             "PRIM_SLICE": 35, "PRIM_SPECULAR": 36, "PRIM_NORMAL": 37, "PRIM_ALPHA_MODE": 38, "PRIM_PHYSICS_SHAPE_PRIM": 0, "PRIM_PHYSICS_SHAPE_NONE": 1, "PRIM_PHYSICS_SHAPE_CONVEX": 2,
             "KFM_COMMAND": 0, "KFM_MODE": 1, "KFM_DATA": 2, "KFM_FORWARD": 0, "KFM_LOOP": 1, "KFM_PING_PONG": 2, "KFM_REVERSE": 3, "KFM_ROTATION": 1, "KFM_TRANSLATION": 2, "KFM_CMD_PLAY": 0,
             "KFM_CMD_STOP": 1, "KFM_CMD_PAUSE": 2, "PASS_IF_NOT_HANDLED": 0, "PASS_ALWAYS": 1, "PASS_NEVER": 2, "DEBUG_CHANNEL": 2147483647, "PUBLIC_CHANNEL": 0, "TOUCH_INVALID_FACE": -1}
# nombre d'arguments apres chaque regle de llSetPrimitiveParams (PRIM_TYPE : selon la forme)
LSL_PRIM_N = {2: 1, 3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 17: 5, 18: 3, 19: 3, 20: 2, 21: 7, 22: 2, 23: 5, 25: 2, 26: 3, 27: 1, 28: 1, 29: 1, 30: 1, 32: 3, 33: 1, 34: 1, 35: 1, 36: 7, 37: 5, 38: 3}
LSL_FORME_N = {0: 6, 1: 6, 2: 6, 3: 5, 4: 11, 5: 11, 6: 11, 7: 2}


class LslPrim:
    __slots__ = ("uuid", "nom", "desc", "pos", "rot", "ech", "inv", "lien", "obj", "alpha", "vd", "lum", "plein")

    def __init__(self, uuid, nom, desc, pos, rot, ech, inv, lien, obj):
        self.uuid, self.nom, self.desc, self.pos, self.rot, self.ech, self.inv, self.lien, self.obj = uuid, nom, desc, _Vec(pos), _rn(rot), _Vec(ech), inv, lien, obj
        self.alpha, self.vd = 1.0, False
        self.lum, self.plein = None, False              # 1.16.16 : (allumee, couleur, intensite, portee, decroissance) et fullbright de toutes les faces, donnes par un script

    def monde(self):
        r = self.obj.prims[0]
        if self is r:
            return self.pos, self.rot
        d = _rv(r.rot, self.pos)
        return _Vec(a + b for a, b in zip(r.pos, d)), _rm(r.rot, self.rot)


class LslObjet:
    def __init__(self):
        self.prims, self.scripts, self.pas = [], [], 0


class LslMonde:
    """horloge, file d'evenements, objets ; notes : [(temps, prim)] a chaque changement de place"""

    def __init__(self, notes_cartes=None):
        self.t, self.file, self.n, self.objets, self.notes, self.ecoute = 0.0, [], 0, [], None, {}
        self.cartes, self.det, self.dits, self.total = notes_cartes or {}, None, [], 0
        self.tps = []                                  # 1.16.25 : (region ou None, arrivee, regard ou None) de chaque teleportation demandee par un script
        self.bruits = []                               # 1.16.6 : (temps, prim, son, volume) de chaque llPlaySound ou llTriggerSound

    def ev(self, dt, script, nom, args, det=None):
        self.n += 1
        self.file.append((self.t + dt, self.n, script, nom, args, det))

    def entendre(self, ch, txt, a, portee, nom, uuid):
        """un message dit au point a par la prim uuid (de ce monde ou d'un autre, 1.16.40), pour les scripts qui ecoutent ce canal ; une prim ne s'entend pas"""
        for l in list(self.ecoute.values()):
            for s, c, n, k, t in l:
                if c == ch and s.prim.uuid != uuid and (not t or t == txt) and (not n or n == nom) and k in ("", LSL_NUL, uuid) and math.dist(a, s.prim.monde()[0]) <= portee:
                    self.ev(0.0, s, "listen", [ch, nom, uuid, txt])

    def jouer(self, fin, maxi=3000):
        """joue les evenements jusqu'a l'instant fin ; la minuterie d'un script est un evenement comme un autre.
        1.15.273 : une minuterie (ou un capteur) dont le passage n'a rien change dort jusqu'a ce que quelque chose change : la rejouer donnerait la meme chose"""
        dort = {}                                      # (script, "mt" ou "sr") -> sa minuterie
        ns = 10 + sum(len(o.scripts) for o in self.objets)

        def reveille(s=None):
            for c in [c for c in dort if s is None or c[0] is s]:
                q = dort.pop(c)
                p = max(q[0], 0.05)
                if q[1] <= self.t:
                    q[1] += p * (int((self.t - q[1]) / p) + 1)
        while maxi and self.total < LSL_PAS_TOTAL:
            maxi -= 1
            self.total += ns
            c = min(((max(e[0], e[2].libre), e[1], e) for e in self.file), key=lambda e: e[:2], default=None)      # libre : fin du llSleep en cours de ce script
            m = None
            for o in self.objets:
                for s in o.scripts:
                    for k in ("mt", "sr"):
                        q = getattr(s, k)
                        if q and not s.mort and dort.get((s, k)) is not q and (m is None or max(q[1], s.libre) < m[0]):
                            m = (max(q[1], s.libre), s, k)
            if c and (not m or c[0] <= m[0]):
                if c[0] > fin:
                    break
                e = c[2]
                self.file.remove(e)
                self.t = max(self.t, c[0])
                self.det = e[5]
                g = self.empreinte()
                e[2].joue(e[3], e[4])
                reveille(e[2] if self.empreinte() == g else None)
            elif m:
                if m[0] > fin:
                    break
                self.t = max(self.t, m[0])
                q = getattr(m[1], m[2])
                q[1] = self.t + max(q[0], 0.05)
                g, h = self.empreinte(), m[1].empreinte()
                if m[2] == "mt":
                    m[1].joue("timer", [])
                elif m[1].proche:
                    self.det = m[1].prim
                    m[1].joue("sensor", [1])
                else:
                    m[1].joue("no_sensor", [])
                if self.empreinte() != g:
                    reveille()
                elif m[1].empreinte() != h:
                    reveille(m[1])
                elif getattr(m[1], m[2]) and not LSL_CHANGE & set(m[1].a.noms):
                    dort[(m[1], m[2])] = getattr(m[1], m[2])
            else:
                break
        self.t = max(self.t, fin)
        reveille()

    def empreinte(self):
        """ce que les scripts voient les uns des autres"""
        return self.n, len(self.file), len(self.dits), {k: tuple(v) for k, v in self.ecoute.items()}, [(p.pos, p.rot, p.ech, p.nom, p.desc, p.alpha, p.vd) for o in self.objets for p in o.prims]

    def photo(self):
        return (self.t, list(self.file), {k: list(v) for k, v in self.ecoute.items()},
                [(p, p.pos, p.rot, p.ech, p.nom, p.desc, p.alpha) for o in self.objets for p in o.prims],
                [(s, dict(s.g), s.etat, s.mt and list(s.mt), s.sr and list(s.sr), s.mort, s.libre) for o in self.objets for s in o.scripts])

    def remettre(self, f):
        self.t, self.file, self.ecoute = f[0], list(f[1]), {k: list(v) for k, v in f[2].items()}
        for p, a, b, c, d, e, g in f[3]:
            p.pos, p.rot, p.ech, p.nom, p.desc, p.alpha = a, b, c, d, e, g
        for s, g, e, mt, sr, mort, libre in f[4]:
            s.g, s.etat, s.mt, s.sr, s.mort, s.proche, s.libre = dict(g), e, mt and list(mt), sr and list(sr), mort, False, libre


class LslMarche:
    """un script dans une prim"""

    def __init__(self, monde, prim, arbre, nom):
        self.m, self.prim, self.a, self.nom, self.mort, self.proche = monde, prim, arbre, nom, False, False
        self.g, self.etat, self.mt, self.sr = {}, "default", None, None
        self.pas, self.libre = 0, 0.0

    def demarrer(self):
        self.mt = self.sr = None
        self.g, self.etat = {}, "default"
        self.m.ecoute.pop(id(self), None)
        try:
            for ty, n, e in self.a.glob:
                self.g[n] = LSL_DEFAUT.get(ty, 0) if e is None else self.conv(ty, self.e(e, self.g))
        except (LslErreur, ArithmeticError, ValueError, TypeError, IndexError, RecursionError):
            self.mort = True
            return
        self.m.ev(0.0, self, "state_entry", [])

    @staticmethod
    def conv(ty, v):
        if ty == "float" and isinstance(v, int):
            return float(v)
        if ty == "list" and not isinstance(v, list):
            return [v]
        return v

    def empreinte(self):
        return dict(self.g), self.etat, self.mt and self.mt[0], self.sr and (self.sr[0], self.sr[2:]), self.mort

    def a_ev(self, nom):
        return nom in self.a.etats.get(self.etat, {})

    def joue(self, nom, args):
        """un evenement a l'heure du monde ; les scripts tournent en meme temps : llSleep n'arrete que celui-ci"""
        t = self.m.t
        self.evenement(nom, args)
        self.libre, self.m.t = self.m.t, t

    def evenement(self, nom, args):
        if self.mort:
            return
        for _ in range(12):
            h = self.a.etats.get(self.etat, {}).get(nom)
            if not h:
                return
            self.m.total += self.pas
            self.pas = 0
            loc = {n: a for (_, n), a in zip(h[0], args)}
            try:
                self.x(h[1], loc)
                return
            except _Retour:
                return
            except _Etat as e:
                if e.args[0] is None:                    # llResetScript
                    self.m.file = [q for q in self.m.file if q[2] is not self]
                    self.demarrer()
                    return
                if e.args[0] not in self.a.etats:
                    self.mort = True
                    return
                self.etat, self.sr = e.args[0], None      # la minuterie survit au changement d'etat, l'ecoute et le capteur non
                self.m.ecoute.pop(id(self), None)
                self.m.file = [q for q in self.m.file if q[2] is not self]
                nom, args = "state_entry", []
            except (LslErreur, _Saut, ArithmeticError, ValueError, TypeError, IndexError, KeyError, AttributeError, RecursionError):
                self.mort = True
                return
        self.mort = True

    # ---- instructions
    def x(self, i, loc):
        self.pas += 1
        if self.pas > LSL_PAS:
            raise LslErreur("boucle")
        k = i[0]
        if k == "expr":
            self.e(i[1], loc)
        elif k == "bloc":
            loc2, n, l = _Portee(loc), 0, i[1]
            while n < len(l):
                try:
                    self.x(l[n], loc2)
                    n += 1
                except _Saut as s:
                    n = next((q for q, z in enumerate(l) if z[0] == "label" and z[1] == s.args[0]), -1)
                    if n < 0:
                        raise
        elif k == "if":
            if self.vrai(self.e(i[1], loc)):
                self.x(i[2], loc)
            elif i[3]:
                self.x(i[3], loc)
        elif k == "for":
            for e in i[1]:
                self.e(e, loc)
            while i[2] is None or self.vrai(self.e(i[2], loc)):
                self.x(i[4], loc)
                for e in i[3]:
                    self.e(e, loc)
        elif k == "do":
            while True:
                self.x(i[2], loc)
                if not self.vrai(self.e(i[1], loc)):
                    break
        elif k == "decl":
            v = LSL_DEFAUT.get(i[1], 0) if i[3] is None else self.conv(i[1], self.e(i[3], loc))
            if isinstance(loc, _Portee):
                loc.ici[i[2]] = v
            else:
                loc[i[2]] = v
        elif k == "return":
            raise _Retour(None if i[1] is None else self.e(i[1], loc))
        elif k == "state":
            raise _Etat(i[1])
        elif k == "jump":
            raise _Saut(i[1])

    @staticmethod
    def vrai(v):
        if isinstance(v, str):
            return v not in ("", LSL_NUL)
        if isinstance(v, _Vec):
            return any(v)
        if isinstance(v, _Rot):
            return tuple(v) != (0, 0, 0, 1)
        return bool(v)

    # ---- expressions
    def e(self, n, loc):
        self.pas += 1
        if self.pas > LSL_PAS:
            raise LslErreur("boucle")
        k = n[0]
        if k == "cst":
            return n[1]
        if k == "var":
            return self.lire(n[1], loc)
        if k == "appel":
            return self.appel(n[1], n[2], loc)
        if k == "bin":
            d = self.e(n[3], loc)                         # LSL evalue l'operande de droite d'abord
            return self.bin(n[1], self.e(n[2], loc), d)
        if k == "aff":
            v = self.e(n[2], loc)
            self.ecrire(n[1], v, loc)
            return v
        if k == "post":
            v = self.e(n[1], loc)
            self.ecrire(n[1], self.e(n[2], loc), loc)
            return v
        if k == "vec":
            c = [float(self.e(x, loc)) for x in n[1]]
            return _Vec(c) if len(c) == 3 else _Rot(c)
        if k == "comp":
            return self.lire(n[1], loc)[n[2]]
        if k == "un":
            v = self.e(n[2], loc)
            if n[1] == "!":
                return int(not self.vrai(v))
            if n[1] == "~":
                return ~v
            return type(v)(-c for c in v) if isinstance(v, tuple) else -v
        if k == "cast":
            return lsl_cast(n[1], self.e(n[2], loc))
        if k == "list":
            out = []
            for q in n[1]:
                v = self.e(q, loc)
                out.extend(v if isinstance(v, list) else [v])
            return out
        raise LslErreur(k)

    def lire(self, nom, loc):
        if nom in loc:
            return loc[nom]
        if nom in self.g:
            return self.g[nom]
        if nom in LSL_CONST:
            return LSL_CONST[nom]
        if nom.isupper() or re.fullmatch(r"[A-Z][A-Z0-9_]+", nom):
            return 0                                      # constante d'une fonction que la page ne reprend pas
        raise LslErreur("inconnu : " + nom)

    def ecrire(self, c, v, loc):
        nom = c[1]
        d = loc if nom in loc else self.g
        if nom not in d:
            raise LslErreur("inconnu : " + nom)
        a = d[nom]
        if c[0] == "comp":
            q = list(a)
            q[c[2]] = float(v)
            v = type(a)(q)
        elif isinstance(a, float) and isinstance(v, int):
            v = float(v)
        elif isinstance(a, list) and not isinstance(v, list):
            v = [v]
        d[nom] = v

    def bin(self, o, a, b):
        if isinstance(a, list) or isinstance(b, list):
            if o == "+":
                return (a if isinstance(a, list) else [a]) + (b if isinstance(b, list) else [b])
            if o in ("==", "!="):
                return int(len(a) == len(b)) if o == "==" else len(a) - len(b)
            raise LslErreur("liste")
        if o == "&&":
            return int(self.vrai(a) and self.vrai(b))
        if o == "||":
            return int(self.vrai(a) or self.vrai(b))
        if o in ("==", "!="):
            return int((a == b) == (o == "=="))
        if isinstance(a, str) or isinstance(b, str):
            if o == "+":
                return lsl_texte(a) + lsl_texte(b)
            raise LslErreur("texte")
        ta, tb = isinstance(a, tuple), isinstance(b, tuple)
        if ta or tb:
            if isinstance(a, _Rot) and isinstance(b, _Rot):
                if o == "*":
                    return _rm(b, a)                      # ordre de LSL : a puis b
                if o == "/":
                    return _rm(_rc(b), a)
                if o in "+-":
                    return _Rot(x + y if o == "+" else x - y for x, y in zip(a, b))
            elif isinstance(a, _Vec) and isinstance(b, _Rot):
                if o in "*/":
                    return _rv(b if o == "*" else _rc(b), a)
            elif isinstance(a, _Vec) and isinstance(b, _Vec):
                if o in "+-":
                    return _Vec(x + y if o == "+" else x - y for x, y in zip(a, b))
                if o == "*":
                    return sum(x * y for x, y in zip(a, b))
                if o == "%":
                    return _Vec((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))
            elif isinstance(a, _Vec) and not tb and o in "*/":
                return _Vec(x * b if o == "*" else x / b for x in a)
            elif isinstance(b, _Vec) and not ta and o == "*":
                return _Vec(x * a for x in b)
            raise LslErreur("types")
        ent = isinstance(a, int) and isinstance(b, int)
        if o == "+":
            r = a + b
        elif o == "-":
            r = a - b
        elif o == "*":
            r = a * b
        elif o == "/":
            r = int(a / b) if ent else a / b
        elif o == "%":
            r = int(math.fmod(a, b)) if ent else math.fmod(a, b)
        elif o == "<":
            r = int(a < b)
        elif o == ">":
            r = int(a > b)
        elif o == "<=":
            r = int(a <= b)
        elif o == ">=":
            r = int(a >= b)
        elif o == "&":
            r = a & b
        elif o == "|":
            r = a | b
        elif o == "^":
            r = a ^ b
        elif o == "<<":
            r = a << (b & 31)
        else:
            r = a >> (b & 31)
        return ((r + 2147483648) & 0xFFFFFFFF) - 2147483648 if ent and isinstance(r, int) else r

    def appel(self, nom, args, loc):
        f = self.a.fonc.get(nom)
        v = [self.e(x, loc) for x in args]
        if f:
            if len(v) != len(f[0]):
                raise LslErreur("arguments")
            try:
                self.x(f[1], {n: self.conv(ty, a) for (ty, n), a in zip(f[0], v)})
            except _Retour as r:
                return self.conv(f[2], r.args[0]) if f[2] else 0
            return LSL_DEFAUT.get(f[2], 0)
        h = getattr(self, "f_" + nom, None)
        if h:
            return h(*v)
        if re.match(r"(?:ll|os)[A-Z]", nom):
            return "" if re.search(r"Name|String|Key|Texture$|Escape|Desc|Date", nom) else _Vec((0.0, 0.0, 0.0)) if re.search(r"Pos$|Vel$|Color$|Wind$|Scale$", nom) else 0
        raise LslErreur("fonction " + nom)

    # ---- prims
    def cible(self, n):
        o = self.prim.obj.prims
        if n == -4:
            return [self.prim]
        if n == -1:
            return list(o)
        if n == -2:
            return [p for p in o if p is not self.prim]
        if n == -3:
            return o[1:]
        if n in (0, 1):
            return o[:1]
        return [o[n - 1]] if 0 < n <= len(o) else []

    def bouge(self, p, pos=None, rot=None, ech=None):
        avant = (p.pos, p.rot, p.ech)
        if pos is not None:
            if not all(math.isfinite(v) for v in pos):
                raise LslErreur("position")
            p.pos = _Vec(float(v) for v in pos)
        if rot is not None:
            p.rot = _rn(rot)
        if ech is not None:
            p.ech = _Vec(float(v) for v in ech)
        if self.m.notes is not None and any(abs(a - b) > 1e-5 for x, y in zip(avant, (p.pos, p.rot, p.ech)) for a, b in zip(x, y)):
            self.m.notes.append((self.m.t, p, p.pos, p.rot, p.ech))

    def rot_params(self, p, q):      # PRIM_ROTATION et llSetRot : dans une partie liee, OpenSim multiplie par la rotation de la racine
        r = p.obj.prims[0]
        return q if p is r else _rm(r.rot, q)

    def params(self, ps, l):
        i = 0
        while i < len(l):
            r = l[i]
            if not isinstance(r, int):
                raise LslErreur("regle")
            n = LSL_FORME_N.get(l[i + 1], 6) + 1 if r == 9 and i + 1 < len(l) else LSL_PRIM_N.get(r)
            if n is None or i + n >= len(l) + 0 and i + n > len(l) - 1:
                return
            a = l[i + 1:i + 1 + n]
            if r == 34:
                ps = self.cible(a[0])
            for p in ps:
                if r in (6, 33):
                    self.bouge(p, pos=a[0])
                elif r == 8:
                    self.bouge(p, rot=self.rot_params(p, a[0]))
                elif r == 29:
                    self.bouge(p, rot=a[0])
                elif r == 7:
                    self.bouge(p, ech=a[0])
                elif r == 27:
                    p.nom = lsl_texte(a[0])
                elif r == 28:
                    p.desc = lsl_texte(a[0])[:127]
                elif r == 23:
                    p.lum = (bool(self.vrai(a[0])), tuple(float(v) for v in a[1]), float(a[2]), float(a[3]), float(a[4]))
                elif r == 20 and a[0] == -1:
                    p.plein = bool(self.vrai(a[1]))
            i += n + 1

    def lire_params(self, p, l):
        out, i = [], 0
        while i < len(l):
            r = l[i]
            i += 1
            if r in (17, 18, 19, 20, 22, 25, 36, 37, 38):
                f = l[i] if i < len(l) else 0
                i += 1
                out += {18: [_Vec((1.0, 1.0, 1.0)), p.alpha], 20: [0], 25: [0.0], 22: [0], 19: [0, 0]}.get(r, ["", _Vec((1.0, 1.0, 0.0)), _Vec((0.0, 0.0, 0.0)), 0.0])
            else:
                w = p.monde()
                lu = p.lum or (False, (1.0, 1.0, 1.0), 1.0, 10.0, 0.75)
                out += {23: [int(lu[0]), _Vec(lu[1])] + list(lu[2:]), 6: [w[0]], 33: [p.pos], 8: [w[1]], 29: [p.rot], 7: [p.ech], 27: [p.nom], 28: [p.desc], 5: [0], 3: [0], 30: [0], 35: [_Vec((0.0, 1.0, 0.0))],
                        9: [0, 0, _Vec((0.0, 1.0, 0.0)), 0.0, _Vec((0.0, 0.0, 0.0)), _Vec((1.0, 1.0, 0.0)), _Vec((0.0, 0.0, 0.0))]}.get(r, [0])
        return out

    def f_llSetPos(self, v):
        self.bouge(self.prim, pos=v)

    f_llSetRegionPos = f_llSetPos

    def f_llSetRot(self, q):
        self.bouge(self.prim, rot=self.rot_params(self.prim, q))

    def f_llSetLocalRot(self, q):
        self.bouge(self.prim, rot=q)

    def f_llSetScale(self, v):
        self.bouge(self.prim, ech=v)

    def f_llSetPrimitiveParams(self, l):
        self.params([self.prim], l)

    f_llSetPrimitiveParamsFast = f_osSetPrimitiveParams = f_llSetPrimitiveParams

    def f_llSetLinkPrimitiveParams(self, n, l):
        self.params(self.cible(n), l)

    f_llSetLinkPrimitiveParamsFast = f_llSetLinkPrimitiveParams

    def f_llGetPrimitiveParams(self, l):
        return self.lire_params(self.prim, l)

    def f_llGetLinkPrimitiveParams(self, n, l):
        return [v for p in self.cible(n) for v in self.lire_params(p, l)]

    def f_llSetKeyframedMotion(self, l, opt):
        if not l:
            return
        dat = opt[opt.index(2, 0) + 1] if 2 in opt[::2] else 3
        mode = opt[opt[::2].index(1) * 2 + 1] if 1 in opt[::2] else 0
        dat = opt[opt[::2].index(2) * 2 + 1] if 2 in opt[::2] else 3
        if mode in (1, 2):
            raise LslErreur("mouvement en boucle")
        r, t0, i = self.prim.obj.prims[0], self.m.t, 0
        while i < len(l):
            p = q = None
            if dat & 2:
                p = _Vec(a + b for a, b in zip(r.pos, l[i]))
                i += 1
            if dat & 1:
                q = _rm(r.rot, l[i])
                i += 1
            self.m.t += float(l[i])
            i += 1
            self.bouge(r, p, q)
        self.m.t = t0

    def f_llGetPos(self):
        return self.prim.monde()[0]

    def f_llGetRot(self):
        return self.prim.monde()[1]

    def f_llGetLocalPos(self):
        return self.prim.pos

    def f_llGetLocalRot(self):
        return self.prim.rot

    def f_llGetRootPosition(self):
        return self.prim.obj.prims[0].pos

    def f_llGetRootRotation(self):
        return self.prim.obj.prims[0].rot

    def f_llGetScale(self):
        return self.prim.ech

    def f_llGetLinkNumber(self):
        return self.prim.lien

    def f_llGetNumberOfPrims(self):
        return len(self.prim.obj.prims)

    def f_llGetLinkName(self, n):
        c = self.cible(n)
        return c[0].nom if c else LSL_NUL

    def f_llGetLinkKey(self, n):
        c = self.cible(n)
        return c[0].uuid if c else LSL_NUL

    def f_llGetKey(self):
        return self.prim.uuid

    def f_llGetObjectName(self):
        return self.prim.nom

    def f_llSetObjectName(self, s):
        self.prim.nom = s

    def f_llGetObjectDesc(self):
        return self.prim.desc

    def f_llSetObjectDesc(self, s):
        self.prim.desc = s[:127]

    def f_llSetAlpha(self, a, f):
        self.prim.alpha = float(a)

    def f_llGetAlpha(self, f):
        return self.prim.alpha

    def f_llVolumeDetect(self, v):
        self.prim.vd = bool(v)

    # ---- temps, messages, evenements
    def f_llSetTimerEvent(self, s):
        self.mt = [float(s), self.m.t + float(s)] if s > 0 else None

    def f_llSleep(self, s):
        self.m.t += max(0.0, min(60.0, float(s)))

    def f_llResetScript(self):
        raise _Etat(None)

    def f_llGetTime(self):
        return self.m.t

    def f_llGetUnixTime(self):
        return 1700000000 + int(self.m.t)

    def f_llSensorRepeat(self, n, k, ty, d, arc, freq):
        self.sr = [max(0.2, float(freq)), self.m.t + max(0.2, float(freq)), min(96.0, float(d)), n, k, ty]

    def f_llSensorRemove(self):
        self.sr = None

    def f_llMessageLinked(self, n, num, txt, k):
        c = self.cible(n)
        for s in self.prim.obj.scripts:
            if s.prim in c and s.a_ev("link_message"):
                self.m.ev(0.0, s, "link_message", [self.prim.lien, num, lsl_texte(txt), lsl_texte(k)])

    def f_llListen(self, ch, n, k, t):
        self.m.ecoute.setdefault(id(self), []).append((self, ch, n, k, t))
        return len(self.m.ecoute[id(self)])

    def f_llListenRemove(self, h):
        pass

    def dire(self, ch, txt, portee):
        if ch in (0, 2147483647):
            return
        a = self.prim.monde()[0]
        if len(self.m.dits) < 200:
            self.m.dits.append((self.m.t, ch, txt, a, portee, self.prim.nom, self.prim.uuid))
        self.m.entendre(ch, txt, a, portee, self.prim.nom, self.prim.uuid)

    def bruit(self, son, vol):                         # 1.16.6 : bruit des portes
        if len(self.m.bruits) < 200:
            self.m.bruits.append((self.m.t, self.prim, lsl_texte(son), min(1.0, max(0.0, float(vol)))))

    def f_llPlaySound(self, son, vol):
        self.bruit(son, vol)

    def f_llTriggerSound(self, son, vol):
        self.bruit(son, vol)

    def f_llTriggerSoundLimited(self, son, vol, haut, bas):
        self.bruit(son, vol)

    def f_llLinkPlaySound(self, n, son, vol, *_):
        self.bruit(son, vol)

    def f_osPlaySound(self, n, son, vol):
        self.bruit(son, vol)

    def f_osTriggerSound(self, n, son, vol):
        self.bruit(son, vol)

    def f_llSay(self, ch, t):
        self.dire(ch, lsl_texte(t), 20)

    def f_llWhisper(self, ch, t):
        self.dire(ch, lsl_texte(t), 10)

    def f_llShout(self, ch, t):
        self.dire(ch, lsl_texte(t), 100)

    def f_llRegionSay(self, ch, t):
        self.dire(ch, lsl_texte(t), 1e9)

    # ---- 1.16.25 : teleportation : region "" : celle-ci ; None : ailleurs, sans la dire
    def tp(self, region, pos, vers=None, autre=None):
        if isinstance(pos, _Vec) and all(math.isfinite(v) for v in pos) and len(self.m.tps) < 200:
            self.m.tps.append((region.strip() if isinstance(region, str) else region, tuple(float(v) for v in pos), tuple(float(v) for v in vers) if isinstance(vers, _Vec) else None, autre))

    def f_osTeleportAgent(self, *a):
        if len(a) == 3:
            self.tp("", a[1], a[2])
        elif len(a) == 4:
            self.tp(a[1], a[2], a[3])
        elif len(a) == 5:
            self.tp(None, a[3])

    def f_osTeleportOwner(self, *a):
        self.f_osTeleportAgent(LSL_AVATAR, *a)

    def f_llTeleportAgent(self, k, repere, pos, vers):
        self.tp(repere and None, pos)

    def f_llMapDestination(self, region, pos, vers):
        self.tp(region, pos)

    def f_llSitTarget(self, pos, rot):
        if isinstance(pos, _Vec) and math.hypot(*pos) > TP_LOIN:
            a, q = self.prim.monde()
            r = _rm(q, _rn(rot))
            self.tp("", _Vec(x + y for x, y in zip(a, _rv(q, pos))), _rv(r, _Vec((1.0, 0.0, 0.0))), ([x + y for x, y in zip(a, pos)], _rv(_rn(rot), (1.0, 0.0, 0.0))))

    # ---- avatar simule : le proprietaire, seul, pres de la prim
    def f_llGetOwner(self):
        return LSL_AVATAR

    def f_llGetCreator(self):
        return LSL_AVATAR

    def f_llDetectedKey(self, n):
        return LSL_AVATAR

    f_llDetectedOwner = f_llDetectedKey

    def f_llGetOwnerKey(self, k):
        return LSL_AVATAR

    def f_llDetectedName(self, n):
        return "Avatar Simule"

    def f_llKey2Name(self, k):
        return "Avatar Simule"

    def f_llDetectedGroup(self, n):
        return 1

    def f_llSameGroup(self, k):
        return 1

    def f_llOverMyLand(self, k):
        return 1

    def f_llDetectedType(self, n):
        return 1

    def f_llDetectedLinkNumber(self, n):
        return self.m.det.lien if self.m.det else self.prim.lien

    def f_llDetectedPos(self, n):
        p, q = (self.m.det or self.prim).monde()
        d = _rv(q, (1.0, 0.0, 0.0) if self.prim.ech[0] < self.prim.ech[1] else (0.0, 1.0, 0.0))      # devant la porte, du cote de sa face
        return _Vec(a + b for a, b in zip(p, d))

    def f_llDetectedVel(self, n):
        return _Vec((0.0, 0.0, 0.0))

    def f_llDetectedRot(self, n):
        return _Rot((0.0, 0.0, 0.0, 1.0))

    def f_llDetectedTouchFace(self, n):
        return 0

    # ---- contenu de la prim
    def contenu(self, ty):
        return [e for e in self.prim.inv if ty == -1 or e[2] == ty]

    def f_llGetInventoryNumber(self, ty):
        return len(self.contenu(ty))

    def f_llGetInventoryName(self, ty, n):
        c = sorted(e[0] for e in self.contenu(ty))
        return c[n] if 0 <= n < len(c) else ""

    def f_llGetInventoryType(self, nom):
        return next((e[2] for e in self.prim.inv if e[0] == nom), -1)

    def f_llGetInventoryKey(self, nom):
        return next((e[1] for e in self.prim.inv if e[0] == nom), LSL_NUL)

    def f_llGetScriptName(self):
        return self.nom

    def f_llGetNotecardLine(self, nom, n):
        a = next((e[1] for e in self.prim.inv if e[0] == nom and e[2] == 7), None)
        l = (self.m.cartes.get(a) or "").split("\n") if a else []
        k = "q%d" % self.m.n
        self.m.ev(0.1, self, "dataserver", [k, l[n] if n < len(l) else "\n\n\n"])
        return k

    def f_llGetNumberOfNotecardLines(self, nom):
        a = next((e[1] for e in self.prim.inv if e[0] == nom and e[2] == 7), None)
        k = "q%d" % self.m.n
        self.m.ev(0.1, self, "dataserver", [k, str(len((self.m.cartes.get(a) or "").split("\n")))])
        return k

    def f_llGenerateKey(self):
        self.m.n += 1
        return "00000000-0000-4000-8000-%012d" % self.m.n

    # ---- calcul
    def f_llEuler2Rot(self, v):
        return _euler_rot(v)

    def f_llRot2Euler(self, q):
        return _rot_euler(q)

    def f_llAxisAngle2Rot(self, v, a):
        n = math.sqrt(sum(x * x for x in v))
        return _Rot([x / n * math.sin(a / 2) for x in v] + [math.cos(a / 2)]) if n > 1e-9 else _Rot((0.0, 0.0, 0.0, 1.0))

    def f_llRot2Axis(self, q):
        q = _rn(q)
        if q[3] < 0:
            q = _Rot(-x for x in q)
        n = math.sqrt(sum(x * x for x in q[:3]))
        return _Vec(x / n for x in q[:3]) if n > 1e-6 else _Vec((1.0, 0.0, 0.0))

    def f_llRot2Angle(self, q):
        q = _rn(q)
        return 2 * math.atan2(math.sqrt(sum(x * x for x in q[:3])), abs(q[3]))

    def f_llAngleBetween(self, a, b):
        return self.f_llRot2Angle(_rm(_rc(a), b))

    def f_llRot2Fwd(self, q):
        return _rv(_rn(q), (1.0, 0.0, 0.0))

    def f_llRot2Left(self, q):
        return _rv(_rn(q), (0.0, 1.0, 0.0))

    def f_llRot2Up(self, q):
        return _rv(_rn(q), (0.0, 0.0, 1.0))

    def f_llRotBetween(self, a, b):
        c, d = _Vec((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])), sum(x * y for x, y in zip(a, b))
        return _rn((c[0], c[1], c[2], math.sqrt(sum(x * x for x in a) * sum(x * x for x in b)) + d))

    def f_llVecMag(self, v):
        return math.sqrt(sum(x * x for x in v))

    def f_llVecNorm(self, v):
        n = self.f_llVecMag(v)
        return _Vec(x / n for x in v) if n else v

    def f_llVecDist(self, a, b):
        return math.dist(a, b)

    f_llSin, f_llCos, f_llTan = (staticmethod(lambda x, f=f: f(x)) for f in (math.sin, math.cos, math.tan))
    f_llAsin, f_llAcos, f_llAtan2 = staticmethod(lambda x: math.asin(x)), staticmethod(lambda x: math.acos(x)), staticmethod(lambda y, x: math.atan2(y, x))
    f_llSqrt, f_llPow, f_llFabs = staticmethod(lambda x: math.sqrt(x)), staticmethod(lambda x, y: float(x) ** y), staticmethod(lambda x: abs(float(x)))
    f_llAbs, f_llRound = staticmethod(lambda x: abs(int(x))), staticmethod(lambda x: math.floor(x + 0.5))
    f_llFloor, f_llCeil = staticmethod(lambda x: math.floor(x)), staticmethod(lambda x: math.ceil(x))
    f_llFrand = staticmethod(lambda x: float(x) / 2)

    # ---- textes et listes
    def f_llListSort(self, l, pas, croit):
        pas = max(1, pas)
        if len(l) % pas:
            return l
        g = [l[i:i + pas] for i in range(0, len(l), pas)]
        g.sort(key=lambda x: (self.f_llGetListEntryType(x, 0), x[0]), reverse=not croit)
        return [v for x in g for v in x]

    def f_llList2ListStrided(self, l, a, b, pas):
        return [l[i] for i in self.borne(l, a, b) if i % max(1, pas) == 0]

    @staticmethod
    def borne(l, a, b):
        """indices gardes par une plage de LSL (fin comprise, negatifs depuis la fin ; a > b : tout sauf la plage)"""
        n = len(l)
        a, b = (x + n if x < 0 else x for x in (a, b))
        return [i for i in range(n) if (a <= i <= b if a <= b else i <= b or i >= a)]

    def f_llStringLength(self, s):
        return len(s)

    def f_llGetSubString(self, s, a, b):
        return "".join(s[i] for i in self.borne(s, a, b))

    def f_llDeleteSubString(self, s, a, b):
        k = set(self.borne(s, a, b))
        return "".join(c for i, c in enumerate(s) if i not in k)

    def f_llInsertString(self, s, n, t):
        return s[:n] + t + s[n:]

    f_llSubStringIndex, f_llToLower, f_llToUpper = staticmethod(lambda s, t: s.find(t)), staticmethod(lambda s: s.lower()), staticmethod(lambda s: s.upper())

    def f_llStringTrim(self, s, t):
        return s.strip() if t == 3 else s.lstrip() if t == 1 else s.rstrip()

    def f_llParseString2List(self, s, sep, garde, vides=False):
        sep, garde = [x for x in map(lsl_texte, sep) if x], [x for x in map(lsl_texte, garde) if x]
        if not sep and not garde:
            return [s]
        r = re.split("(" + "|".join(re.escape(x) for x in sorted(garde + sep, key=len, reverse=True)) + ")", s)
        return [x for i, x in enumerate(r) if (i % 2 == 0 and (x or vides)) or (i % 2 and x in garde)]

    def f_llParseStringKeepNulls(self, s, sep, garde):
        return self.f_llParseString2List(s, sep, garde, True)

    def f_llCSV2List(self, s):                         # 1.16.40 : les virgules d'un vecteur ne separent pas : "Salon, 1, <1, 0.9, 0.8>, 0.5"
        r, creux = [""], 0
        for c in lsl_texte(s):
            creux = max(0, creux + (c == "<") - (c == ">"))
            if c == "," and not creux:
                r.append("")
            else:
                r[-1] += c
        return [x.strip() for x in r]

    def f_llList2CSV(self, l):
        return ", ".join(lsl_texte(x) for x in l)

    def f_llDumpList2String(self, l, s):
        return s.join(lsl_texte(x) for x in l)

    def f_llGetListLength(self, l):
        return len(l)

    @staticmethod
    def elt(l, i):
        i = i + len(l) if i < 0 else i
        return l[i] if 0 <= i < len(l) else None

    def f_llList2String(self, l, i):
        v = self.elt(l, i)
        return "" if v is None else lsl_texte(v)

    f_llList2Key = f_llList2String

    def f_llList2Integer(self, l, i):
        v = self.elt(l, i)
        return lsl_cast("integer", v) if v is not None else 0

    def f_llList2Float(self, l, i):
        v = self.elt(l, i)
        return lsl_cast("float", v) if v is not None else 0.0

    def f_llList2Vector(self, l, i):
        v = self.elt(l, i)
        return v if isinstance(v, _Vec) else _Vec((0.0, 0.0, 0.0))

    def f_llList2Rot(self, l, i):
        v = self.elt(l, i)
        return v if isinstance(v, _Rot) else _Rot((0.0, 0.0, 0.0, 1.0))

    def f_llList2List(self, l, a, b):
        return [l[i] for i in self.borne(l, a, b)]

    def f_llDeleteSubList(self, l, a, b):
        k = set(self.borne(l, a, b))
        return [v for i, v in enumerate(l) if i not in k]

    def f_llListReplaceList(self, l, n, a, b):
        a, b = (x + len(l) if x < 0 else x for x in (a, b))
        return l[:a] + n + l[b + 1:]

    def f_llListInsertList(self, l, n, a):
        return l[:a] + n + l[a:]

    def f_llListFindList(self, l, c):
        return next((i for i in range(len(l) - len(c) + 1) if all(type(x) is type(y) and x == y for x, y in zip(l[i:i + len(c)], c))), -1)

    def f_llGetListEntryType(self, l, i):
        v = self.elt(l, i)
        return 0 if v is None else 5 if isinstance(v, _Vec) else 6 if isinstance(v, _Rot) else 1 if isinstance(v, int) else 2 if isinstance(v, float) else 3


class _Portee(dict):
    """variables locales d'un bloc : lues et ecrites aussi dans les blocs qui le contiennent"""

    def __init__(self, dehors):
        super().__init__()
        self.ici, self.dehors = {}, dehors

    def __contains__(self, k):
        return k in self.ici or k in self.dehors

    def __getitem__(self, k):
        return self.ici[k] if k in self.ici else self.dehors[k]

    def __setitem__(self, k, v):
        if k in self.ici:
            self.ici[k] = v
        else:
            self.dehors[k] = v


PORTES_FORMAT = 1
PORTE_DECL = re.compile(r"\b(?:touch_start|touch_end|touch|collision_start|collision|sensor|listen|link_message)\s*\(")
PORTE_BOUGE = re.compile(r"\b(?:llSetRot|llSetLocalRot|llSetPos|llSetRegionPos|llSetKeyframedMotion|PRIM_ROTATION|PRIM_ROT_LOCAL|PRIM_POSITION|PRIM_POS_LOCAL)\b")
PORTE_DIT = re.compile(r"\b(?:llSay|llWhisper|llShout|llRegionSay|llMessageLinked)\s*\(")
PORTE_MOT = re.compile(r"door|gate|hinge|porte|portail|shutter|curtain|drawer|hood|trunk|\blid\b|hatch|window|tiroir|puerta|\bt(?:ue|u)r\b|open|close", re.I)
PORTE_EXCLU = re.compile(r"\b(?:llSitTarget|llLinkSitTarget|osSitTarget|llSetVehicleType|llAttachToAvatar|llStartAnimation|llTeleportAgent\w*|osTeleportAgent|llApplyImpulse|llSetForce|osNpc\w+|llTakeControls|llMoveToTarget)\b")
PORTE_ATTENTE = 120.0            # secondes simulees apres un geste (fermeture automatique comprise)
PORTE_LOIN = 20.0                # deplacement au plus (m) : au-dela, un ascenseur ou un vehicule, pas une porte
PORTE_CLES = 40
PORTE_SONS = {"llPlaySound", "llTriggerSound", "llTriggerSoundLimited", "llLinkPlaySound", "osPlaySound", "osTriggerSound"}
PORTE_SON_MAX, PORTE_SONS_MAX = 300 * 1024, 1536 * 1024      # octets : un son, tous les sons d'une region (ils sont ecrits dans X.doors.json)


def _porte_genre(texte, nom, objet, cache, u):
    """(arbre ou None, bouge) d'un script : garde s'il reagit a un geste ou a un message ; bouge : il deplace ou tourne des prims et parle de porte"""
    if u not in cache:
        t = SON_COMMENTAIRE.sub(" ", texte or "")
        r = None
        if t and PORTE_DECL.search(t) and not PORTE_EXCLU.search(t) and (PORTE_BOUGE.search(t) or PORTE_DIT.search(t)):
            try:
                r = LslScript(texte)
            except (LslErreur, RecursionError, IndexError, ValueError):
                r = False
        cache[u] = (r, bool(PORTE_BOUGE.search(t)), bool(PORTE_MOT.search(texte or "")))
    r, b, mot = cache[u]
    return r, b and (mot or bool(PORTE_MOT.search(nom + " " + objet)))


def _ecart(a, b):      # (position, rotation) -> metres + radians
    d = abs(sum(x * y for x, y in zip(a[1], b[1])))
    return math.dist(a[0], b[0]) + 2 * math.acos(min(1.0, d))


def _ensemble(c, base):
    """1.16.20 : une place et une rotation donnees l'une apres l'autre (deux regles d'un meme appel, ou llSetPos puis llSetRot) ne font qu'une etape : jouees tour a tour, le battant quittait son gond avant de tourner"""
    out, sorte, avant = [], "", base
    for t, a in c:
        k = "p" * (math.dist(a[0], avant[0]) > 1e-4) + "r" * (1 - abs(sum(x * y for x, y in zip(a[1], avant[1]))) > 1e-9)
        if out and len(k) == len(sorte) == 1 and k != sorte and t - out[-1][0] < 0.5:
            out[-1], sorte = (t, a), "pr"
        else:
            out.append((t, a))
            sorte = k
        avant = a
    return out


def _gond(q, v, portee):
    """1.16.20 : point autour duquel la rotation q suivie du deplacement v est une simple rotation (le gond, compte depuis le pivot de la partie), ou None : trop peu de rotation, glissement le long de l'axe,
    gond plus loin que portee"""
    s = math.sqrt(sum(x * x for x in q[:3]))
    if s < 0.08 or math.hypot(*v) < 0.005:
        return None
    n, dem = [x / s for x in q[:3]], math.atan2(s, q[3])
    if abs(sum(a * b for a, b in zip(n, v))) > 0.02:
        return None
    x = (n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0])
    g = [a / 2 + b / (2 * math.tan(dem)) for a, b in zip(v, x)]
    return g if math.hypot(*g) <= portee else None


class _PorteObjet:
    """un objet de l'OAR et ses scripts de porte, dans son monde a lui"""

    def __init__(self, grp, scripts, cartes):
        self.grp, self.m = grp, LslMonde(cartes)
        o = self.o = LslObjet()
        self.m.objets.append(o)
        for i, p in enumerate(grp["parts"]):
            o.prims.append(LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0),
                                   p["scale"] or (0.5, 0.5, 0.5), p.get("inv") or [], 0 if len(grp["parts"]) == 1 else i + 1, o))
        o.scripts = [LslMarche(self.m, o.prims[i], a, n) for i, a, n in scripts]
        self.sonore = any(PORTE_SONS & set(s.a.noms) for s in o.scripts)
        self.oar = {p: (p.pos, p.rot) for p in o.prims}
        for s in o.scripts:
            s.demarrer()
        self.m.dits = []
        self.m.jouer(45.0, 400)
        self.m.notes = []
        self.m.jouer(100.0, 400)
        self.seul = bool(self.m.notes)                 # bouge sans qu'on y touche : ni porte ni tiroir
        self.m.notes = None
        self.init = {p: (p.pos, p.rot) for p in o.prims}
        self.decale = any(_ecart(self.init[p], self.oar[p]) > 0.01 for p in o.prims)
        self.f_init = self.m.photo()
        for p in o.prims:
            p.pos, p.rot = self.oar[p]
        self.f_oar = self.m.photo()

    def essai(self, geste, decale):
        """joue geste(monde) depuis le repos : [(t, prim, pose)] ; decale : depuis la pose que le script s'est donnee a son demarrage"""
        self.m.remettre(self.f_init if decale else self.f_oar)
        for s in self.o.scripts:
            s.proche = False
        self.m.notes, self.m.dits, self.m.bruits, t0 = [], [], [], self.m.t
        self.t0 = t0
        geste(self.m)
        self.m.jouer(self.m.t + PORTE_ATTENTE, 1200)
        n, self.m.notes = sorted(self.m.notes, key=lambda x: x[0]), None
        return [(t - t0, p, (a, r)) for t, p, a, r, _ in n], [(d[0] - t0,) + d[1:] for d in self.m.dits]

    def bruits(self, geste, notes, r):
        """1.16.6 : (bruit a l'aller, bruit au retour) d'un mouvement que essai vient de jouer ; un bruit : (prim, son, volume) ou None. Sans retour automatique, le meme geste est refait :
        c'est lui qui referme"""
        b = self.m.bruits
        if not self.sonore or not r:
            return None, None
        un = lambda l: next(((p, s, v) for _, p, s, v in l if s and v > 0), None)
        if r[2] is not None:                           # elle revient seule : ce qui sonne a partir du premier pas du retour est le bruit de la fermeture
            haut = max(c[-1][0] for c in r[0].values())
            pas = [t for t, _, _ in notes]
            fin = min((t for t in pas if t > pas[0] + haut * 0.5 + r[2] * 0.5), default=None)
            t0 = self.t0
            return un([x for x in b if fin is None or x[0] - t0 < fin - 0.5]), None if fin is None else un([x for x in b if x[0] - t0 >= fin - 0.5])
        aller, self.m.bruits = un(b), []
        for s in self.o.scripts:
            s.proche = False
        geste(self.m)
        self.m.jouer(self.m.t + 20.0, 400)
        return aller, un(self.m.bruits)

    def mouvement(self, geste):
        """({prim: [(t, pose)]}, duree, delai de fermeture ou None) d'un geste, depuis la pose de l'OAR ; ou None ; et ce que l'objet a dit"""
        dits = None
        for decale in ((True, False) if self.decale else (False,)):
            n, d = self.essai(geste, decale)
            dits = dits or d
            base = self.init if decale else self.oar
            r = self.lire(n, base)
            if not r:
                continue
            aller, retour = self.bruits(geste, n, r)
            if decale:                                 # le script s'est ouvert en demarrant : la porte de l'OAR est l'autre position
                fin = {p: (c[-1][1] if (c := r[0].get(p)) else base[p]) for p in self.o.prims}
                if any(_ecart(fin[p], self.oar[p]) > 0.02 for p in self.o.prims):
                    continue
                return ({p: [(0.0, self.oar[p])] + [(r[1] - t, a) for t, a in reversed(c[:-1])] for p, c in r[0].items()}, r[1], None, retour, aller), dits
            return r + (aller, retour), dits
        return None, dits

    def lire(self, notes, base):
        if not notes:
            return None
        pose, suite = dict(base), []                   # suite : (t, ecart total) apres chaque note
        for t, p, a in notes:
            pose[p] = a
            suite.append((t, sum(_ecart(pose[q], base[q]) for q in {x[1] for x in notes})))
        haut = max(e for _, e in suite)
        if haut < 0.03:
            return None
        k = next(i for i, (_, e) in enumerate(suite) if e >= 0.97 * haut)
        apres = next((t for t, e in suite[k + 1:] if e < 0.9 * haut), None)
        if apres is not None and min(e for t, e in suite[k + 1:]) > 0.1 * haut + 0.02:
            return None                                # ne revient pas a sa place : autre chose qu'une porte
        cles = {}
        for (t, p, a) in notes[:k + 1]:
            cles.setdefault(p, []).append((t, a))
        cles = {p: _ensemble(c, base[p]) for p, c in cles.items()}
        cles = {p: c for p, c in cles.items() if max(_ecart(a, base[p]) for _, a in c) > 0.01}
        if not cles or any(math.dist(a[0], base[p][0]) > PORTE_LOIN for p, c in cles.items() for _, a in c):
            return None
        t1, t2 = min(c[0][0] for c in cles.values()), max(c[-1][0] for c in cles.values())
        n = max(len(c) for c in cles.values())
        out, d = {}, max(0.6, min(8.0, (t2 - t1) * n / max(1, n - 1)))
        for p, c in cles.items():                      # pas espaces regulierement si le script les fait d'un coup, sinon a leur heure
            m = len(c)
            f = [(i + 1) / m for i in range(m)] if t2 - t1 < 0.4 else [(t - t1 + (d - (t2 - t1))) / d for t, _ in c]
            l = [(0.0, base[p])]
            for x, (_, a) in zip(f, c):
                x = min(1.0, max(0.0, x)) * d
                if x <= l[-1][0] + 1e-6 and len(l) > 1:
                    l[-1] = (l[-1][0], a)
                else:
                    l.append((max(x, 1e-3), a))
            if len(l) > PORTE_CLES:
                l = [l[round(i * (len(l) - 1) / (PORTE_CLES - 1))] for i in range(PORTE_CLES)]
            out[p] = l
        return out, d, None if apres is None else max(0.5, apres - suite[k][0])

    def gestes(self):
        """[(sorte, prim touchee, geste, details)] que l'objet comprend au repos"""
        out, o = [], self.o
        par = {}
        for s in o.scripts:
            if not s.mort:
                par.setdefault(s.prim, []).append(s)

        def envoie(ss, evs, prim):
            def g(m):
                for s in ss:
                    for dt, e in evs:
                        if s.a_ev(e):
                            m.ev(dt, s, e, [1], prim)
            return g
        T = [(0.0, "touch_start"), (0.0, "touch"), (0.1, "touch_end")]
        touche = lambda p: any(s.a_ev(e) for s in par.get(p, []) for _, e in T)
        self.sourdes = [p for p in o.prims[1:] if not touche(p)]      # leur clic remonte a la racine
        for p, ss in par.items():
            if touche(p):
                if p is o.prims[0] and any("llDetectedLinkNumber" in s.a.noms for s in ss):
                    out += [("clic", q, envoie(ss, T, q), None) for q in [p] + self.sourdes[:80]]
                else:
                    out.append(("clic", p, envoie(ss, T, p), "tout" if p is o.prims[0] else None))
            if any(s.a_ev(e) for s in ss for e in ("collision_start", "collision")):
                out.append(("zone" if p.vd else "contact", p, envoie(ss, [(0.0, "collision_start"), (0.0, "collision")], p), None))
            for s in ss:
                if s.sr and s.a_ev("sensor") and not s.sr[3] and s.sr[4] in ("", LSL_NUL) and int(s.sr[5]) & 17:
                    def pres(m, s=s):
                        m.det = s.prim
                        s.proche = True
                        m.jouer(m.t + s.sr[0] * 2 + 0.1, 200)
                        s.proche = False
                    out.append(("pres", p, pres, s.sr[2]))
        return out


def portes_json(scan, size, vmax):
    """1.15.272 : contenu de X.doors.json, ou None. Repere du GLB brut (glTF : X, Z, -Y d'OpenSim), comme X.lights.json. Rend (dict ou None, bilan).
    doors : [{"d": duree (s), "close": delai de fermeture automatique (s, absent : reste ouverte), "moves": [{"parts": [{"n", "p"}], "c": pivot, "k": [[t, x, y, z, qx, qy, qz, qw]...]}],
    "touch": [{"n", "p"}], "bump": true (s'ouvre au contact), "near": [{"p", "r"}] (a l'approche), "zones": [{"p", "q", "h"}] (boites invisibles que l'avatar traverse)}]
    k : du repos (t = 0) a la position ouverte (t = d) ; deplacement du pivot et rotation autour de lui, axes du monde. Une partie se retrouve par son nom et sa place."""
    scripts, cache, objs, bilan = scan.get("scripts") or {}, {}, [], {"scripts": 0, "illisibles": 0, "sans": 0, "limite": []}
    cands, vu = [], [time.time()]

    def avance(i, n, nom):                             # 1.15.273 : un signe de vie toutes les 5 s
        if time.time() - vu[0] >= 5:
            vu[0] = time.time()
            print(_tr("py.oar2glb.portes_avance", int(100 * i / max(1, n)), nom), flush=True)

    def gl(v):
        return [round(v[0], 3) + 0.0, round(v[2], 3) + 0.0, round(-v[1], 3) + 0.0]

    def glq(q):
        return [round(q[0], 6) + 0.0, round(q[2], 6) + 0.0, round(-q[1], 6) + 0.0, round(q[3], 6) + 0.0]
    for grp in scan["groups"]:
        gp = grp["parts"][0].get("gpos") or [0, 0, 0]
        if not dans_region(gp[0], gp[1], gp[2], size, vmax):
            continue
        l, bouge, rac = [], False, grp["parts"][0]["name"] or ""
        for i, p in enumerate(grp["parts"]):
            for n, a, ty in p.get("inv") or []:
                if ty != 10 or not scripts.get(a):
                    continue
                r, b = _porte_genre(scripts[a], n, rac + " " + (p["name"] or ""), cache, a)
                if r is False:
                    bilan["illisibles"] += bool(b)
                elif r:
                    l.append((i, r, n))
                    bouge = bouge or b
                    bilan["scripts"] += bool(b)
        if l and (bouge or any("llSay" in r.noms or "llWhisper" in r.noms or "llShout" in r.noms or "llRegionSay" in r.noms for _, r, _ in l)):
            cands.append((grp, l, bouge, rac))
    for i, (grp, l, bouge, rac) in enumerate(cands):
        avance(i, 2 * len(cands), rac)
        objs.append((_PorteObjet(grp, l, scan.get("notes")), bouge))
    portes, ecoutent = {}, [q for q, b in objs if b and any(c for l in q.m.ecoute.values() for _, c, _, _, _ in l)]

    def ajoute(q, r):
        cles, d, ferme, s1, s2 = r
        prims, mv = q.o.prims, []
        rac = prims[0]
        for p in prims:
            c = cles.get(p)
            if not c:
                continue
            m0 = _monde_de(p, q.oar[p], q.oar[rac])
            ks = []
            for t, a in c:
                w = _monde_de(p, a, q.oar[rac])
                dq = _rn(_rm(w[1], _rc(m0[1])))
                if ks and sum(x * y for x, y in zip(ks[-1][1], dq)) < 0:
                    dq = _Rot(-x for x in dq)
                ks.append((t, dq, [x - y for x, y in zip(w[0], m0[0])]))
            vus = [x for x, z in zip(q.grp["parts"], prims) if (z is p or p is rac) and not x["invisible"]]
            if p is rac and vus and vus[0] is q.grp["parts"][0]:
                vus = vus[:1]                          # la racine se voit : ses parties la suivent dans le GLB
            g = _gond(ks[-1][1], ks[-1][2], 1.0 + max(p.ech)) if len(ks) == 2 else None      # un seul grand pas : le battant tourne autour de son gond, au lieu d'aller tout droit
            if g:
                m0, ks = ([x + y for x, y in zip(m0[0], g)], m0[1]), [(t, dq, [0.0, 0.0, 0.0]) for t, dq, _ in ks]
            if vus:
                mv.append({"parts": [_repere(x) for x in vus[:400]], "c": gl(m0[0]), "k": [[round(t, 3)] + gl(v) + glq(dq) for t, dq, v in ks]})
        if not mv:
            return None
        cle = (id(q), tuple((m["parts"][0]["n"], tuple(m["parts"][0]["p"]), tuple(round(v, 1) for v in m["k"][-1][1:4]), tuple(round(abs(v), 1) for v in m["k"][-1][4:])) for m in mv))
        e = portes.setdefault(cle, {"d": round(d, 3), "moves": mv})
        if ferme and "close" not in e:
            e["close"] = round(ferme, 2)
        if "snd" not in e:                             # 1.16.6 : bruit a l'ouverture, a la fermeture : [identifiant, volume]
            snd = {k: x for k, x in (("open", _son(q, s1)), ("close", _son(q, s2))) if x}
            if snd:
                e["snd"] = snd
        return e

    def _son(q, s):                                    # son nomme (inventaire de la prim qui parle) ou donne par son identifiant, s'il est dans l'OAR
        if not s:
            return None
        sons, nom = scan.get("sons") or {}, s[1]
        a = next((a for n, a, ty in s[0].inv if ty == 1 and n == nom and a in sons), nom.lower() if nom.lower() in sons else None)
        if not a or sons[a][1] > PORTE_SON_MAX:
            a = ""                                     # 1.16.20 : jamais le son d'un autre objet (le chant de l'eglise d'Arcadia Slum allait a 52 portes) : "" : l'enregistrement de porte de la page
        return [a, round(s[2], 2)]
    def _repere(x):
        return {"n": x["name"] or "", "p": gl(x.get("wpos") or gp0(x))}

    def gp0(x):
        return x.get("gpos") or [0, 0, 0]

    def declencheur(e, q, sorte, p, det):
        i = q.o.prims.index(p)
        x = q.grp["parts"][i]
        w = p.monde() if sorte in ("zone", "pres") else None
        if sorte == "clic":
            ps = [x] if not x["invisible"] else []
            if det == "tout" and not ps:
                ps = [q.grp["parts"][q.o.prims.index(z)] for z in q.sourdes if not q.grp["parts"][q.o.prims.index(z)]["invisible"]][:200]
            t = e.setdefault("touch", [])
            t += [r for r in map(_repere, ps) if r not in t]
        elif sorte == "contact":
            e["bump"] = True
        elif sorte == "zone":
            e.setdefault("zones", []).append({"p": gl(w[0]), "q": glq(w[1]), "h": [round(p.ech[0] / 2, 3), round(p.ech[2] / 2, 3), round(p.ech[1] / 2, 3)]})
        else:
            e.setdefault("near", []).append({"p": gl(w[0]), "r": round(det, 2)})
    for i, (q, b) in enumerate(objs):
        avance(len(objs) + i, 2 * len(objs), cands[i][3])
        if q.seul:
            continue
        trouve = False
        for sorte, p, g, det in q.gestes():
            r, dits = q.mouvement(g)
            if r:
                e = ajoute(q, r)
                if e:
                    trouve = True
                    q.m.remettre(q.f_oar)
                    declencheur(e, q, sorte, p, det)
            for t, ch, txt, pos, portee, nom, u in {d[1:3]: d for d in dits or []}.values():      # il parle a une porte d'un autre objet
                for y in ecoutent:
                    ls = [(s) for l in y.m.ecoute.values() for s, c, n, k, z in l if c == ch and (not z or z == txt) and (not n or n == nom) and k in ("", LSL_NUL, u)]
                    ls = [s for s in ls if y is not q and math.dist(pos, s.prim.monde()[0]) <= portee]
                    if not ls:
                        continue

                    def ecoute(m, ls=ls):
                        for s in ls:
                            m.ev(0.0, s, "listen", [ch, nom, u, txt])
                    r2, _ = y.mouvement(ecoute)
                    e = ajoute(y, r2) if r2 else None
                    if e:
                        q.m.remettre(q.f_oar)
                        declencheur(e, q, sorte, p, det)
        if b and not trouve:
            bilan["sans"] += 1
        if q.m.total >= LSL_PAS_TOTAL:
            bilan["limite"].append(cands[i][3])
    out = [e for e in portes.values() if any(k in e for k in ("touch", "bump", "zones", "near"))]
    if not out:
        return None, bilan
    return {"version": PORTES_FORMAT, "generator": "oar2glb " + VERSION, "frame": "gltf", "doors": out}, bilan


def _monde_de(p, a, r):      # pose dans la region d'une prim a la pose a, sa racine etant a la pose r
    if p is p.obj.prims[0]:
        return a
    d = _rv(r[1], a[0])
    return _Vec(x + y for x, y in zip(r[0], d)), _rm(r[1], a[1])

def portes_sons(oar, scan, doors):
    """1.16.6 : sons cites par les portes : {identifiant: base64}, lus dans l'OAR (second passage) ; les identifiants sont ramenes a 8 caracteres ; au-dela de PORTE_SONS_MAX, les moins cites sont laisses"""
    nb = {}
    for d in doors:
        for x in (d.get("snd") or {}).values():
            if x[0]:
                nb[x[0]] = nb.get(x[0], 0) + 1
    pris, tot = set(), 0
    for a in sorted(nb, key=lambda a: (-nb[a], a)):
        if tot + scan["sons"][a][1] <= PORTE_SONS_MAX:
            pris.add(a)
            tot += scan["sons"][a][1]
    membres, out = {scan["sons"][a][0]: a for a in pris}, {}
    if membres:
        with tarfile.open(oar, "r:*") as t:
            for m in t:
                a = membres.get(m.name)
                if a and m.isfile():
                    out[a[:8]] = base64.b64encode(t.extractfile(m).read()).decode("ascii")
    for d in doors:
        if "snd" in d:
            d["snd"] = {k: [x[0][:8] if x[0][:8] in out else "", x[1]] for k, x in d["snd"].items()}
    return out


def _porte_quat(cols, q):
    """rotation du monde q vue du repere dont les axes sont cols (quaternion x, y, z, w)"""
    m = [[cols[c][l] for c in range(3)] for l in range(3)]      # colonnes -> matrice
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2
        p = [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, s / 4]
    else:
        i = max(range(3), key=lambda x: m[x][x])
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + m[i][i] - m[j][j] - m[k][k])) * 2
        p = [0.0] * 4
        p[i], p[j], p[k], p[3] = s / 4, (m[j][i] + m[i][j]) / s, (m[k][i] + m[i][k]) / s, (m[k][j] - m[j][k]) / s
    return [round(v, 6) + 0.0 for v in _qnorm(_qmul(_qconj(p), q))]


def portes_glb(g, portes, sons=None):
    """1.16.8 : portes de X.doors.json ecrites aussi dans le GLB, sur les noeuds : extras.oarDoor = {"k": porte, "d": duree, "m": {"c", "s"} (mouvement de ce noeud, dans son repere,
    sans echelle : pivot et etapes, comme extras.kfm), "t": 1 (partie a cliquer)} ; le premier noeud qui bouge porte aussi close, snd, bump, near et zones (dans son repere). Un objet
    deplace garde ainsi sa porte. asset.extras.doorSounds : les sons cites. Un noeud se retrouve comme dans la page : nom, et place a 1 cm pres. Rend le nombre de portes ecrites."""
    tree, nodes, noms, vues, n = Tree(g), g.get("nodes", []), {}, set(), 0
    for i, x in enumerate(nodes):
        if x.get("name"):
            noms.setdefault(x["name"], []).append(i)

    def cherche(p):
        b, bd = None, 0.01
        for i in noms.get(p["n"], []):
            d = math.dist(tree.world(i)[12:15], p["p"])
            if d <= bd:
                b, bd = i, d
        return b

    def note(i):
        ex = nodes[i].get("extras")
        if not isinstance(ex, dict):
            ex = nodes[i]["extras"] = {}
        return ex.setdefault("oarDoor", {})
    prises = {i for i, x in enumerate(nodes) if isinstance(x.get("extras"), dict) and "kfm" in x["extras"]}
    for rang, d in enumerate(portes):
        p0 = d["moves"][0]["parts"][0]
        cle = p0["n"][:60] + "@" + ",".join("%.2f" % v for v in p0["p"])      # comme la page (core.js, doorsSet)
        if cle in vues:
            cle += "#%d" % rang
        vues.add(cle)
        premier = None
        for m in d["moves"]:
            os_ = [i for i in map(cherche, m["parts"]) if i is not None and i not in prises]
            for i in os_:
                q = tree.parent.get(i)
                while q is not None and q not in os_:
                    q = tree.parent.get(q)
                if q is not None or i in prises:
                    continue                           # deja emmenee par un ancetre
                prises.add(i)
                mw, par, ech = tree.world(i), tree.parent.get(i), 1.0
                if par is not None:
                    ech = math.sqrt(sum(x * x for x in tree.world(par)[0:3])) or 1.0
                cols = [[x / (math.sqrt(sum(y * y for y in mw[c * 4:c * 4 + 3])) or 1.0) for x in mw[c * 4:c * 4 + 3]] for c in range(3)]
                dans = lambda v, k=1.0: [round(sum(cols[c][x] * v[x] for x in range(3)) / k, 5) + 0.0 for c in range(3)]
                e = note(i)
                e.update(k=cle, d=d["d"], m={"c": dans([a - b for a, b in zip(m["c"], mw[12:15])], ech), "s": [[r[0]] + dans(r[1:4], ech) + dans(r[4:7]) + [r[7]] for r in m["k"]]})
                if premier is None:
                    premier = i
                    e.update({k: d[k] for k in ("close", "snd", "bump") if k in d})
                    loc = lambda v: dans([a - b for a, b in zip(v, mw[12:15])])
                    if d.get("near"):
                        e["near"] = [{"p": loc(z["p"]), "r": z["r"]} for z in d["near"]]
                    if d.get("zones"):
                        e["zones"] = [{"p": loc(z["p"]), "q": _porte_quat(cols, z["q"]), "h": z["h"]} for z in d["zones"]]
        if premier is None:
            continue
        n += 1
        for p in d.get("touch") or []:
            i = cherche(p)
            if i is not None and note(i).get("k", cle) == cle:
                note(i).update(k=cle, t=1)
    if n and sons:
        g.setdefault("asset", {}).setdefault("extras", {})["doorSounds"] = dict(sons)
    return n


def portes_ecrire(scan, size, vmax, out, oar=None, g=None):
    """1.15.272 : ecrit X.doors.json, ou retire l'ancien s'il n'y a plus de porte ; affiche le bilan ; 1.16.8 : g : le glTF en cours, ou les portes sont ecrites aussi"""
    j, b = portes_json(scan, size, vmax)
    sons = portes_sons(oar, scan, j["doors"]) if j and oar else {}
    if b["limite"]:
        print(_tr("py.oar2glb.portes_limite", len(b["limite"]), ", ".join(sorted(set(b["limite"]))[:5])))
    if j:
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write('{"version": %d, "generator": %s, "frame": "gltf", "doors": [\n' % (j["version"], json.dumps(j["generator"])))
            f.write(",\n".join(json.dumps(d, ensure_ascii=False, separators=(",", ":")) for d in j["doors"]) + "\n]" + (', "sounds": ' + json.dumps(sons, sort_keys=True) if sons else "") + "}\n")
        print(_tr("py.oar2glb.portes_ecrites", len(j["doors"]), out.name, b["sans"], b["illisibles"]))
        if g is not None:
            print(_tr("py.oar2glb.portes_glb", portes_glb(g, j["doors"], sons), len(j["doors"])))
        if any("snd" in d for d in j["doors"]):
            print(_tr("py.oar2glb.portes_bruits", sum(1 for d in j["doors"] if "snd" in d), len(sons), round(sum(len(x) for x in sons.values()) / 1024), sum(1 for d in j["doors"] if any(not x[0] for x in d.get("snd", {}).values()))))
    else:
        if out.exists():
            out.unlink()
        if b["scripts"]:
            print(_tr("py.oar2glb.portes_aucune", b["scripts"]))


# ---------- 1.16.25 : panneaux de teleportation (X.teleports.json) ----------
TP_LOIN = 12.0              # m : une place assise plus loin que cela emmene ailleurs (SIT_TP de la page)
TP_APPEL = re.compile(r"\b(?:osTeleportAgent|osTeleportOwner|llTeleportAgent|llMapDestination|llSitTarget)\s*\(")
TP_PLACE = re.compile(r"\bll(?:Link)?SitTarget\s*\(")
TP_AILLEURS = re.compile(r"\b(?:osTeleportAgent|osTeleportOwner|llTeleportAgent\w*|llMapDestination)\s*\(")
TP_ENTRE = re.compile(r"\bcollision(?:_start)?\s*\(")      # on y entre au lieu de cliquer ; dans la page, un clic
TP_VIDE = 12.0              # 1.16.26 : m : une arrivee sans sol ni objet plus pres que cela est dans le vide
TP_BANAL = re.compile(r"(?:object|objet|primitive|prim0?[-_ ]?mesh|new script|\W*none\W*|okc tele?port\b.*|(?:tele?port(?:er|ation|euse?)?|tp|sit|warp|go|click|touch|use|enter)(?: ?(?:me|here|now|tp|to|sign|pad|panel|board|script))*|(?:[\w-]+ ){0,3}(?:button|switch|bouton|interrupteur)s?|[\W\d_]*)", re.I)
TP_NUM = re.compile(r"\W*0*(\d{1,3})\W*")               # bouton qui ne porte qu'un numero : la page dit « nom du panneau n° 7 »
TP_TETE = re.compile(r"^(?:tele?port(?:er)?\s*[-:>]+\s*|(?:(?:right[- ]?)?(?:click|touch|sit)\b[^\n]{0,30}?\bto\s+)?(?:tele?port(?:er|s)?|tp|warp|go)\s+(?:to|vers|a|à|nach|zu)\b[\s:\-]*)", re.I)


def tp_nom(*candidats):
    """le premier nom qui dit quelque chose ; « Teleport to X » donne X ; "" si aucun"""
    for t in candidats:
        t = re.sub(r"\s+", " ", (t or "").strip())
        x = TP_TETE.sub("", t).strip(" .:!-<>*=~`'\"") or t
        if x and not TP_BANAL.fullmatch(x.strip(" .:!-<>*=~`'\"")):
            return x[:60]
    return ""


def teleports_json(scan, size, vmax):
    """1.16.25 : contenu de X.teleports.json, ou None. Repere du GLB brut (glTF : X, Z, -Y d'OpenSim), comme X.lights.json. Rend (dict ou None, bilan).
    teleports : [{"n": nom ou absent, "at": place du panneau, "to": arrivee, "f": regard a l'arrivee (absent : inconnu), "tap": [{"n", "p"}] parties a cliquer (absent : siege-teleporteur,
    que la page reconnait dans le GLB), "in": vrai si l'on y entre au lieu de cliquer (jeux, passages : cliquable, hors de la liste de la page)}]. Les scripts sont joues, comme ceux des lampes : un clic sur chaque partie, et la teleportation demandee est retenue si elle reste dans la region."""
    gl = lambda v: [round(v[0], 3) + 0.0, round(v[2], 3) + 0.0, round(-v[1], 3) + 0.0]
    scripts, arbres, out, bilan = scan.get("scripts") or {}, {}, [], {"sieges": 0, "scripts": 0, "ailleurs": 0, "vide": 0, "restes": 0, "objets": set()}
    non = []
    dedans = lambda p: dans_region(p[0], p[1], p[2], size, vmax)
    boites, sol = [], scan.get("terrain")
    bas = max([terrain_eau(scan)[0]] + (list(sol[1]) if sol else [60.0])) + TP_VIDE      # au-dessus : aucun sol de la region, meme la ou sa carte manque

    vus = {}

    def vide(v):
        k = tuple(round(x, 1) for x in v)
        if k not in vus:
            vus[k] = sans_sol(v)
        return vus[k]

    def sans_sol(v):
        """1.16.26 : arrivee en 0, 0, 0 (bouton sans destination), ou, 1.16.27, sans sol ni plancher DESSOUS, a TP_VIDE metres au plus : un objet a cote ou au-dessus n'arrete pas la chute
        (panneau copie d'une autre region, qui a garde ses coordonnees)"""
        if math.hypot(*v) < 1:
            return True
        if 0 <= v[0] <= size[0] and 0 <= v[1] <= size[1]:
            connu = sol and v[0] <= sol[0] and v[1] <= sol[0]
            if v[2] <= (max(terrain_height(sol, v[0], v[1]), terrain_eau(scan)[0]) + TP_VIDE if connu else bas):
                return False
        if not boites:
            for grp in scan["groups"]:
                q0 = _rn(grp["parts"][0]["rot"] or (0.0, 0.0, 0.0, 1.0))
                for i, p in enumerate(grp["parts"]):
                    c, e = p.get("wpos") or p["gpos"], p["scale"] or (0.5, 0.5, 0.5)
                    if c and not p.get("phantom"):
                        boites.append((c, [abs(x) / 2 + 0.75 for x in e], math.hypot(*e) / 2 + TP_VIDE + 2, q0 if i == 0 else _rm(q0, _rn(p["rot"] or (0.0, 0.0, 0.0, 1.0)))))
        for c, e, r, q in boites:
            if math.dist(v, c) > r:
                continue
            a, d = _rv(_rc(q), (v[0] - c[0], v[1] - c[1], v[2] + 1.5 - c[2])), _rv(_rc(q), (0.0, 0.0, -TP_VIDE - 1.5))      # de la tete jusqu'a TP_VIDE sous les pieds, dans le repere de la boite
            t0, t1 = 0.0, 1.0
            for x, y, h in zip(a, d, e):
                if abs(y) < 1e-9:
                    if abs(x) > h:
                        t1 = -1.0
                    continue
                u, w = sorted(((-h - x) / y, (h - x) / y))
                t0, t1 = max(t0, u), min(t1, w)
            if t0 <= t1:
                return False
        return True

    def droit(vers, f, autre):
        """1.16.27 : le script vise un lieu sans tenir compte de l'inclinaison du panneau (dest - llGetPos()) : quand elle envoie dans le vide, le lieu ecrit dans le script"""
        if autre and (not dedans(vers) or vide(vers)) and dedans(autre[0]) and not vide(autre[0]):
            return autre[0], autre[1], True
        return vers, f, False

    def refuse(p):      # 1.16.27 : place assise lointaine qui n'est pas un teleporteur : la page, qui la lit aussi dans le GLB, n'y emmene plus
        non.append({"n": p["name"] or "", "p": gl(p.get("wpos") or p["gpos"])})

    def regard(v):
        n = math.hypot(v[0], v[1]) if v else 0
        return [round(v[0] / n, 4) + 0.0, 0.0, round(-v[1] / n, 4) + 0.0] if n > 1e-3 else None

    def ajoute(p, vers, f, noms, tap=None, panneau=()):
        if vide(vers):
            bilan["vide"] += 1
            return False
        no = TP_NUM.fullmatch(p["name"] or "") if tap is not None else None
        e = {"n": tp_nom(*noms) or (tp_nom(*panneau) if no else ""), "at": gl(p.get("wpos") or p["gpos"]), "to": gl(vers)}
        if not e["n"]:
            del e["n"]
        if no and not tp_nom(*noms):
            e["no"] = int(no.group(1))
        f = regard(f)
        if f:
            e["f"] = f
        if tap is not None:
            e["tap"] = tap
        out.append(e)
        return True

    def arbre(u):
        if u not in arbres:
            t = SON_COMMENTAIRE.sub(" ", scripts.get(u) or "")
            a = None
            if len(t) < 60000 and (TP_APPEL.search(t) or CLIC_DECL.search(t) or TP_ENTRE.search(t) and "llMessageLinked" in t):
                try:
                    a = LslScript(scripts[u])
                except (LslErreur, RecursionError, IndexError, ValueError):
                    pass
            arbres[u] = (a, bool(TP_APPEL.search(t)), bool(CLIC_DECL.search(t)), bool(TP_AILLEURS.search(t)), bool(TP_ENTRE.search(t)), bool(TP_PLACE.search(t)), "llUnSit" in t)
        return arbres[u]
    texte = lambda p: (p.get("text") or {}).get("t") if ((p.get("text") or {}).get("c") or [0])[-1] else ""
    for grp in scan["groups"]:
        parts = grp["parts"]
        rac = parts[0]
        if not dedans(rac["gpos"]):
            continue
        # --- sieges-teleporteurs, enregistres dans l'OAR
        q0, sieges = _rn(rac["rot"] or (0.0, 0.0, 0.0, 1.0)), []
        tx = [arbre(u) for p in parts for _, u, ty in p.get("inv") or [] if ty == 10]
        reste = any(x[3] for x in tx) and not any(x[5] for x in tx)      # 1.16.27 : un script mene ailleurs, aucun ne pose de place assise : celle de l'OAR est un reste, copie avec l'objet
        for i, p in enumerate(parts):
            s = p.get("sit")
            if not s or math.hypot(*s["p"]) <= TP_LOIN:
                continue
            q = q0 if i == 0 else _rm(q0, _rn(p["rot"] or (0.0, 0.0, 0.0, 1.0)))
            to = [a + b for a, b in zip(p.get("wpos") or p["gpos"], _rv(q, s["p"]))]
            to, f, redresse = droit(to, _rv(_rm(q, _rn(s["q"])), (1.0, 0.0, 0.0)), ([a + b for a, b in zip(p.get("wpos") or p["gpos"], s["p"])], _rv(_rn(s["q"]), (1.0, 0.0, 0.0))))
            if reste:
                bilan["restes"] += 1
                refuse(p)
            elif dedans(to):
                sieges.append((p, to, f, redresse))
        # --- scripts au clic
        l = [(i, n) + arbre(u) for i, p in enumerate(parts) for n, u, ty in p.get("inv") or [] if ty == 10 and arbre(u)[0]]
        clics, vu_ailleurs = [], False
        if any(x[3] for x in l) and any(x[4] or x[6] for x in l) and len(parts) <= 300:
            m, o = LslMonde(scan.get("notes") or {}), LslObjet()
            m.objets.append(o)
            for i, p in enumerate(parts):
                o.prims.append(LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0),
                                       p["scale"] or (0.5, 0.5, 0.5), p.get("inv") or [], 0 if len(parts) == 1 else i + 1, o))
            o.scripts = [LslMarche(m, o.prims[i], a, n) for i, n, a, *_ in l]
            for s in o.scripts:
                s.demarrer()
            m.jouer(3.0, 200)
            photo, par = m.photo(), {}
            for s in o.scripts:
                if not s.mort and any(s.a_ev(e) for e in ("touch_start", "touch", "touch_end")):
                    par.setdefault(s.prim, []).append(s)
            geste, gestes = ("touch_start", "touch", "touch_end"), []
            if not par:
                geste = ("collision_start", "collision", "collision_end")
                for s in o.scripts:
                    if not s.mort and any(s.a_ev(e) for e in geste):
                        par.setdefault(s.prim, []).append(s)
            for p, ss in par.items():
                sourdes = [q for q in o.prims[1:] if q not in par] if p is o.prims[0] else []      # leur clic remonte a la racine
                gestes += [(q, ss, [q]) for q in [p] + sourdes] if any("llDetectedLinkNumber" in s.a.noms for s in ss) else [(p, ss, [p] + sourdes)]
            for touchee, ss, tap in gestes[:CLIC_MAX]:
                m.remettre(photo)
                m.tps = []
                for s in ss:
                    for dt, e in zip((0.0, 0.0, 0.1), geste):
                        if s.a_ev(e):
                            m.ev(dt, s, e, [1], touchee)
                m.jouer(m.t + 3.0, 200)
                # 1.16.27 : un seul bouton, llSitTarget au clic sans rien qui releve l'avatar : une place assise (mal reglee, souvent), pas un teleporteur
                m.tps = [(x[0],) + droit(x[1], x[2], x[3])[:2] for x in m.tps if not x[3] or len(gestes) > 1 or any(y[8] for y in l)]
                ici = [x for x in m.tps if x[0] == "" and dedans(x[1])]
                vu_ailleurs = vu_ailleurs or any(x[0] != "" for x in m.tps)
                if ici and not any(x[0] != "" for x in m.tps):
                    clics.append((parts[touchee.lien - 1 if touchee.lien else 0], [parts[q.lien - 1 if q.lien else 0] for q in tap], ici[-1], geste[0] != "touch_start"))
        # un clic qui mene la ou mene deja la place assise de l'objet : c'est le meme panneau
        clics = [c for c in clics if len(clics) > 1 or not any(math.dist(c[2][1], s[1]) < 2 for s in sieges)]
        if len(clics) > 1:                           # un bouton par destination : la place assise n'en garde qu'une
            sieges = [s for s in sieges if not any(math.dist(c[2][1], s[1]) < 2 for c in clics)]
        for p, to, f, redresse in sieges:
            if ajoute(p, to, f, (texte(p), p.get("sitname"), p["name"], texte(rac), rac.get("sitname"), rac["name"], p.get("desc")), [{"n": p["name"] or "", "p": gl(p.get("wpos") or p["gpos"])}] if redresse else None):
                bilan["sieges"] += 1
            else:
                refuse(p)
        for p, tap, (_, to, f), entre in clics:
            vis = [q for q in tap if not q["invisible"]] or [min((q for q in parts if not q["invisible"]), key=lambda q: math.dist(q.get("wpos") or rac["gpos"], p.get("wpos") or rac["gpos"]), default=None)]
            seul = len(clics) == 1
            if not ajoute(p, to, f, (texte(p), p["name"], p.get("desc")) + ((texte(rac), rac["name"], rac.get("desc")) if seul else ()), [{"n": q["name"] or "", "p": gl(q.get("wpos") or rac["gpos"])} for q in vis[:200] if q], (texte(rac), rac["name"], rac.get("desc"))):
                continue
            if entre:
                out[-1]["in"] = True
            bilan["scripts"] += 1
            bilan["objets"].add(rac["uuid"])
        if vu_ailleurs or (not clics and any(x[5] for x in l)):
            bilan["ailleurs"] += 1
    return ({"version": 1, "generator": "oar2glb " + VERSION, "frame": "gltf", "teleports": out, **({"not": non} if non else {})} if out or non else None), bilan


def teleports_ecrire(scan, size, vmax, out):
    """1.16.25 : ecrit X.teleports.json, ou retire l'ancien ; affiche le bilan"""
    j, b = teleports_json(scan, size, vmax)
    if j:
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write('{"version": 1, "generator": %s, "frame": "gltf", "teleports": [\n' % json.dumps(j["generator"]) + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in j["teleports"]) + "\n]" + (', "not": ' + json.dumps(j["not"], ensure_ascii=False, separators=(",", ":")) if j.get("not") else "") + "}\n")
        print(_tr("py.oar2glb.tp_ecrits", len(j["teleports"]), out.name, b["sieges"], b["scripts"], sum(1 for e in j["teleports"] if "n" not in e)))
    elif out.exists():
        out.unlink()
    if b["ailleurs"]:
        print(_tr("py.oar2glb.tp_ailleurs", b["ailleurs"]))
    if b["vide"]:
        print(_tr("py.oar2glb.tp_vide", b["vide"]))
    if b["restes"]:
        print(_tr("py.oar2glb.tp_restes", b["restes"]))


# ---------- 1.16.30 : vehicules (X.vehicles.json) ----------
def pose_bassin(b):
    """1.16.31 : deplacement du bassin (m, repere de l'avatar : avant, gauche, haut) au milieu de la boucle d'une animation au format de Second Life, ou None. Un script place l'avatar en
    comptant dessus : « drive » recule le corps de 92 cm et le baisse de 83 ; sans lui, le conducteur est assis sur le tableau de bord"""
    try:
        o = [0]

        def lit(f):
            v = struct.unpack_from("<" + f, b, o[0])
            o[0] += struct.calcsize("<" + f)
            return v if len(v) > 1 else v[0]

        def texte():
            i = b.index(b"\0", o[0])
            t, o[0] = b[o[0]:i].decode("latin-1"), i + 1
            return t
        if lit("HH") != (1, 0):
            return None
        lit("i")
        duree = lit("f")
        texte()
        a, z = lit("ff")
        boucle = lit("iffI")[0]
        milieu = (a + z) / 2 if boucle and 0 < z <= duree + 0.01 and a <= z else duree / 2      # debut et fin de boucle au meme instant : la pose tenue apres un mouvement d'entree
        for _ in range(min(lit("I"), 256)):
            nom = texte()
            lit("i")
            n = lit("i")
            o[0] += 8 * max(0, n)
            cles = [lit("4H") for _ in range(min(max(0, lit("i")), 20000))]
            if nom == "mPelvis":
                if not cles:
                    return None
                t = [c[0] / 65535 * duree for c in cles]
                k = next((i for i, x in enumerate(t) if x >= milieu), len(t) - 1)
                p, q = cles[max(0, k - 1)], cles[k]
                r = min(1.0, max(0.0, (milieu - t[max(0, k - 1)]) / (t[k] - t[max(0, k - 1)]))) if k and t[k] > t[k - 1] else 1.0
                v = tuple(round((x + (y - x) * r) / 65535 * 10 - 5, 4) for x, y in zip(p[1:], q[1:]))
                return v if math.hypot(*v) < 4 else None
    except (struct.error, ValueError, IndexError):
        pass
    return None


POSES_CONNUES = {"motorcycle_sit": (-0.65, 0.0, -0.75)}      # animation fournie par la visionneuse, absente des OAR ; valeur de ses copies trouvees dans l'OAR Auto Salone
VEH_ASSISE = 0.2            # m : le dessus du siege est a peu pres la au-dessus de « place du script + bassin » (mesure sur une voiture : coussin a 0,47 m, place 1,10 m, bassin -0,83 m)
VEH_APPEL = re.compile(r"\bllSetVehicleType\s*\(")
VEH_CONST = {"CONTROL_FWD": 1, "CONTROL_BACK": 2, "CONTROL_LEFT": 4, "CONTROL_RIGHT": 8, "CONTROL_UP": 16, "CONTROL_DOWN": 32, "CONTROL_ROT_LEFT": 256, "CONTROL_ROT_RIGHT": 512, "CONTROL_LBUTTON": 268435456,
             "CONTROL_ML_LBUTTON": 1073741824, "PERMISSION_TAKE_CONTROLS": 4, "PERMISSION_TRIGGER_ANIMATION": 16, "PERMISSION_TRACK_CAMERA": 1024, "PERMISSION_CONTROL_CAMERA": 2048,
             "VEHICLE_TYPE_NONE": 0, "VEHICLE_TYPE_SLED": 1, "VEHICLE_TYPE_CAR": 2, "VEHICLE_TYPE_BOAT": 3, "VEHICLE_TYPE_AIRPLANE": 4, "VEHICLE_TYPE_BALLOON": 5,
             "VEHICLE_LINEAR_FRICTION_TIMESCALE": 16, "VEHICLE_ANGULAR_FRICTION_TIMESCALE": 17, "VEHICLE_LINEAR_MOTOR_DIRECTION": 18, "VEHICLE_ANGULAR_MOTOR_DIRECTION": 19, "VEHICLE_LINEAR_MOTOR_OFFSET": 20,
             "VEHICLE_HOVER_HEIGHT": 24, "VEHICLE_HOVER_EFFICIENCY": 25, "VEHICLE_HOVER_TIMESCALE": 26, "VEHICLE_BUOYANCY": 27, "VEHICLE_LINEAR_DEFLECTION_EFFICIENCY": 28, "VEHICLE_LINEAR_DEFLECTION_TIMESCALE": 29,
             "VEHICLE_LINEAR_MOTOR_TIMESCALE": 30, "VEHICLE_LINEAR_MOTOR_DECAY_TIMESCALE": 31, "VEHICLE_ANGULAR_DEFLECTION_EFFICIENCY": 32, "VEHICLE_ANGULAR_DEFLECTION_TIMESCALE": 33,
             "VEHICLE_ANGULAR_MOTOR_TIMESCALE": 34, "VEHICLE_ANGULAR_MOTOR_DECAY_TIMESCALE": 35, "VEHICLE_VERTICAL_ATTRACTION_EFFICIENCY": 36, "VEHICLE_VERTICAL_ATTRACTION_TIMESCALE": 37,
             "VEHICLE_BANKING_EFFICIENCY": 38, "VEHICLE_BANKING_MIX": 39, "VEHICLE_BANKING_TIMESCALE": 40, "VEHICLE_REFERENCE_FRAME": 44}
VEH_VITESSES = 16           # rapports lus au plus
VEH_PAS = 1500000           # operations au plus par vehicule
VEH_SON_MAX, VEH_SONS_MAX = 600 * 1024, 4 * 1024 * 1024      # octets : un son de moteur, tous ceux d'une region


class LslVolant(LslMarche):
    """un script de vehicule : l'avatar s'assoit, prend les commandes ; on note ce que le script demande au moteur et au haut-parleur"""

    def lire(self, nom, loc):
        if nom in VEH_CONST and nom not in loc and nom not in self.g:
            return VEH_CONST[nom]
        return LslMarche.lire(self, nom, loc)

    # ---- moteur
    def f_llSetVehicleType(self, t):
        self.m.veh["type"] = t or self.m.veh.get("type", 0)

    def f_llSetVehicleVectorParam(self, k, v):
        if k == 18 and isinstance(v, _Vec) and all(math.isfinite(x) for x in v):
            self.m.veh["lin"] = v
            if math.hypot(*v) > math.hypot(*self.m.veh.get("haut", (0, 0, 0))):
                self.m.veh["haut"] = v

    def f_llSetVehicleFloatParam(self, k, v):
        if k == 30 and isinstance(v, (int, float)) and math.isfinite(v):
            self.m.veh["tau"] = float(v)

    def f_llSetVehicleRotationParam(self, k, q):
        if k == 44:
            self.m.veh["repere"] = _rn(q) if isinstance(q, tuple) and len(q) == 4 and math.hypot(*q[:3]) > 1e-6 and abs(math.hypot(*q) - 1) < 0.05 else None      # <0,0,0,0> et valeurs fausses : pas de repere a part

    # ---- place du conducteur
    def f_llSitTarget(self, pos, rot):
        if isinstance(pos, _Vec):
            self.m.places.pop(self.prim, None)
            if any(pos) or self.vrai(rot):
                self.m.places[self.prim] = (pos, _rn(rot) if any(rot) else _Rot((0.0, 0.0, 0.0, 1.0)))

    def f_llLinkSitTarget(self, n, pos, rot):
        for p in self.cible(n)[:1]:
            if isinstance(pos, _Vec) and any(pos):
                self.m.places[p] = (pos, _rn(rot) if any(rot) else _Rot((0.0, 0.0, 0.0, 1.0)))

    def f_llAvatarOnSitTarget(self):
        return LSL_AVATAR if self.m.assis is self.prim else LSL_NUL

    def f_llAvatarOnLinkSitTarget(self, n):
        return LSL_AVATAR if self.m.assis in self.cible(n) else LSL_NUL

    def f_llGetLinkKey(self, n):
        return LSL_AVATAR if self.m.assis and n == len(self.prim.obj.prims) + 1 else LslMarche.f_llGetLinkKey(self, n)

    def f_llGetNumberOfPrims(self):
        return len(self.prim.obj.prims) + (1 if self.m.assis else 0)

    def f_llGetObjectPrimCount(self, *_):
        return len(self.prim.obj.prims)

    # ---- commandes
    def f_llRequestPermissions(self, qui, p):
        self.m.perm[id(self)] = p
        self.m.ev(0.0, self, "run_time_permissions", [p])

    def f_llGetPermissions(self):
        return self.m.perm.get(id(self), 0)

    def f_llGetPermissionsKey(self):
        return LSL_AVATAR if id(self) in self.m.perm else LSL_NUL

    def f_llTakeControls(self, c, *_):
        self.m.volant[id(self)] = (self, c)

    def f_llReleaseControls(self, *_):
        self.m.volant.pop(id(self), None)

    def f_llStartAnimation(self, a):                   # 1.16.31 : les poses en cours, la derniere demandee a la fin
        a = lsl_texte(a)
        self.m.poses[:] = [x for x in self.m.poses if x[1] != a] + [(self.prim, a)]

    def f_llStopAnimation(self, a):
        a = lsl_texte(a)
        self.m.poses[:] = [x for x in self.m.poses if x[1] != a]

    def f_llUnSit(self, *_):
        self.m.debout = True

    # ---- ce que le script regarde de lui-meme
    def f_llGetVel(self):
        return _rv(self.prim.obj.prims[0].rot, _Vec((self.m.vit, 0.0, 0.0)))

    def f_llGetStatus(self, *_):
        return 1

    def f_llGetAgentSize(self, *_):
        return _Vec((0.45, 0.6, 1.9))

    def f_llGetMass(self):
        return 50.0

    f_llGetObjectMass = lambda self, *_: 50.0

    def f_llGetRegionFPS(self):
        return 45.0

    def f_llGetEnergy(self):
        return 1.0

    # ---- moteur au haut-parleur : la boucle en cours, et le bruit de demarrage
    def f_llLoopSound(self, son, vol):
        self.m.boucle = (self.prim, lsl_texte(son), min(1.0, max(0.0, float(vol))))

    f_llLoopSoundMaster = f_llLoopSoundSlave = f_llLoopSound

    def f_llLinkPlaySound(self, n, son, vol, *f):
        if f and f[0] == 1:
            self.f_llLoopSound(son, vol)
        else:
            self.bruit(son, vol)

    def f_llStopSound(self, *_):
        self.m.boucle = None

    f_llLinkStopSound = f_llStopSound

    def f_llAdjustSoundVolume(self, v):
        if self.m.boucle:
            self.m.boucle = self.m.boucle[:2] + (min(1.0, max(0.0, float(v))),)


def vehicule_essai(grp, l, notes):
    """1.16.30 : essai au banc d'un vehicule : l'avatar s'assoit, avance, passe tous les rapports, recule. l : [(rang de la partie, arbre, nom)]. Rend un dict (type, avant dans le repere de la racine,
    rapports, marche arriere, temps de reponse, place, bruits), ou None si le script ne repond pas"""
    m, o = LslMonde(notes), LslObjet()
    m.objets.append(o)
    m.veh, m.places, m.assis, m.perm, m.volant, m.vit, m.boucle, m.debout, m.poses = {}, {}, None, {}, {}, 0.0, None, False, []
    for i, p in enumerate(grp["parts"]):
        o.prims.append(LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0), p["scale"] or (0.5, 0.5, 0.5),
                               p.get("inv") or [], 0 if len(grp["parts"]) == 1 else i + 1, o))
        s = p.get("sit")
        if s and math.hypot(*s["p"]) <= TP_LOIN:
            m.places[o.prims[-1]] = (_Vec(s["p"]), _rn(s["q"]))
    o.scripts = [LslVolant(m, o.prims[i], a, n) for i, a, n in l]
    for s in o.scripts:
        s.demarrer()

    def joue(dt):
        if m.total < VEH_PAS:
            m.jouer(m.t + dt, 60)

    def touche(tenu, front):
        for s, c in list(m.volant.values()):
            if (tenu | front) & c and not s.mort:
                m.ev(0.0, s, "control", [LSL_AVATAR, tenu & c, front & c])
        joue(0.3)
    joue(2.0)
    conduits = [s.prim for s in o.scripts if s.a.source]
    m.assis = next((p for p in conduits + o.prims if p in m.places), conduits[0] if conduits else o.prims[0])      # la place de la partie qui conduit, sinon la premiere de l'objet
    m.bruits, avant = [], m.boucle
    for s in o.scripts:
        if s.a_ev("changed"):
            m.ev(0.0, s, "changed", [32])
    joue(4.0)
    if not m.volant:                                 # certains demarrent au clic, une fois assis
        for s in o.scripts:
            if s.a_ev("touch_start"):
                m.ev(0.0, s, "touch_start", [1], s.prim)
        joue(3.0)
    d = {"type": m.veh.get("type", 0), "depart": m.bruits[0][1:] if m.bruits else None}
    if m.assis in m.places:
        d["place"] = (o.prims.index(m.assis), m.places[m.assis])
    d["poses"] = list(m.poses)
    repos, boucles = m.boucle or avant, []
    if not m.volant:
        if not d["type"]:
            return None
        d.update(rapports=[], arriere=0.0, tau=m.veh.get("tau"), avant=None, boucles=[(0.0, repos)] if repos else [])
        return d

    def pousse(quoi):                                # une touche tenue : ce que le script demande de plus fort
        m.veh.pop("haut", None)
        touche(quoi, quoi)
        for _ in range(4):
            touche(quoi, 0)
        v = m.veh.pop("haut", None)
        touche(0, quoi)
        return v or _Vec((0.0, 0.0, 0.0))

    def tout_droit(v):
        return math.hypot(v[0], v[1]) >= 0.3 or abs(v[2]) >= 0.3
    v0 = pousse(1)
    d["poses"] = d["poses"] or list(m.poses)         # certains ne prennent la pose qu'en roulant
    rapports = [v0] if tout_droit(v0) else []
    change, debut = None, m.photo()
    for plus in (16, 8):                             # rapport superieur : Page Haut, ou Maj et fleche droite
        f = m.photo()
        touche(plus, plus)
        touche(0, plus)
        v = pousse(1)
        if tout_droit(v) and (not rapports or math.hypot(*v) > math.hypot(*rapports[-1]) * 1.02) and abs(v[2]) <= max(abs(v[0]), abs(v[1])):
            change = plus
            rapports.append(v)
            break
        m.remettre(f)
        joue(0.5)
    while change and len(rapports) < VEH_VITESSES and m.total < VEH_PAS:
        touche(change, change)
        touche(0, change)
        v = pousse(1)
        if math.hypot(*v) <= math.hypot(*rapports[-1]) * 1.02:
            break
        rapports.append(v)
    if change and rapports:                          # rapports plus petits que celui du depart
        m.remettre(debut)
        while len(rapports) < VEH_VITESSES and m.total < VEH_PAS:
            touche({16: 32, 8: 4}[change], {16: 32, 8: 4}[change])
            touche(0, {16: 32, 8: 4}[change])
            v = pousse(1)
            if not tout_droit(v) or math.hypot(*v) >= math.hypot(*rapports[0]) * 0.98:
                break
            rapports.insert(0, v)
        m.remettre(debut)
    ar = pousse(2)
    d["arriere"] = math.hypot(*ar)
    d["avant"], d["repere"], d["tau"] = (rapports[-1] if rapports else None), m.veh.get("repere"), m.veh.get("tau")
    d["rapports"] = [math.hypot(*v) for v in rapports]
    # bruits : la boucle en cours a l'arret, puis en roulant de plus en plus vite
    boucles = [(0.0, repos)] if repos else []
    for vit in (5.0, 15.0, 25.0, 45.0, 60.0):
        m.vit = vit
        touche(1, 1)
        for _ in range(5):
            touche(1, 0)
        joue(1.0)
        if m.boucle and (not boucles or m.boucle[1:] != boucles[-1][1][1:]):
            boucles.append((vit, m.boucle))
    d["boucles"] = boucles
    return d


def vehicules_json(scan, size, vmax):
    """1.16.30 : contenu de X.vehicles.json, ou None. Repere du GLB brut (glTF : X, Z, -Y d'OpenSim), comme X.doors.json. Rend (dict ou None, bilan).
    vehicles : [{"n", "p" : partie qui le designe (nom et place), "t" : "car", "boat" ou "fly", "f" : avant (direction du monde, a plat), "v" : vitesses des rapports (m/s), "r" : marche arriere (m/s),
    "a" : temps de reponse du moteur (s), "s" : place du conducteur dans le script, "seat" : le dessus du siege, une fois l'animation comptee (1.16.31), "d" : son regard, "snd" : {"start": [son, volume], "loops": [[vitesse, son, volume]...]}}]. Les scripts sont joues, comme ceux des portes."""
    scripts, arbres, out = scan.get("scripts") or {}, {}, []
    bilan = {"vehicules": 0, "illisibles": 0, "sans_vitesse": 0, "sans_place": 0, "sons_absents": 0, "poses": 0, "lus": set()}
    gl = lambda v: [round(v[0], 3) + 0.0, round(v[2], 3) + 0.0, round(-v[1], 3) + 0.0]
    vu = [time.time()]

    def arbre(u):
        if u not in arbres:
            t = SON_COMMENTAIRE.sub(" ", scripts.get(u) or "")
            a = None
            if t and len(t) < 80000:
                try:
                    a = LslScript(scripts[u])
                except (LslErreur, RecursionError, IndexError, ValueError):
                    pass
            arbres[u] = (a, bool(VEH_APPEL.search(t)))
        return arbres[u]

    def bassin(l):                                   # la derniere pose demandee qu'on sait lire
        for prim, nom in reversed(l):
            u = next((a for n, a, ty in prim.inv if ty == 20 and n == nom), None)
            v = (scan.get("poses") or {}).get(u) if u else POSES_CONNUES.get(nom)
            if v:
                return v
        return None

    def son(b):                                      # (partie, son, volume) -> [identifiant, volume], ou None s'il n'est pas dans l'OAR
        if not b or not b[1] or b[2] <= 0:
            return None
        sons, nom = scan.get("sons") or {}, b[1]
        a = next((a for n, a, ty in b[0].inv if ty == 1 and n == nom and a in sons), nom.lower() if nom.lower() in sons else None)
        if not a or sons[a][1] > VEH_SON_MAX:
            bilan["sons_absents"] += 1
            return None
        return [a, round(b[2], 2)]
    for grp in scan["groups"]:
        parts, rac = grp["parts"], grp["parts"][0]
        g0 = rac.get("gpos") or [0, 0, 0]
        l = [(i, u, n) for i, p in enumerate(parts) for n, u, ty in p.get("inv") or [] if ty == 10]
        if not any(arbre(u)[1] for _, u, _ in l) or not dans_region(g0[0], g0[1], g0[2], size, vmax):
            continue
        if time.time() - vu[0] >= 5:
            vu[0] = time.time()
            print(_tr("py.oar2glb.veh_avance", rac["name"] or ""), flush=True)
        bilan["vehicules"] += 1
        lus = []
        for i, u, n in l:
            if arbre(u)[0]:
                lus.append((i, arbre(u)[0], n))
        for i, u, n in l:
            if arbre(u)[0]:
                arbre(u)[0].source = SON_COMMENTAIRE.sub(" ", scripts[u]) if arbre(u)[1] else ""
        d = None
        if len(parts) <= 400 and any(arbre(u)[1] and arbre(u)[0] for _, u, _ in l):
            d = vehicule_essai(grp, lus[:60], scan.get("notes") or {})
        if d is None:
            bilan["illisibles"] += 1
            code = " ".join(SON_COMMENTAIRE.sub(" ", scripts[u]) for _, u, _ in l if arbre(u)[1])      # script qu'on ne sait pas jouer : au moins son genre
            t = re.findall(r"VEHICLE_TYPE_(SLED|CAR|BOAT|AIRPLANE|BALLOON)", code)
            d = {"type": {"SLED": 1, "CAR": 2, "BOAT": 3}.get(t[0], 4) if t else 2, "rapports": [], "arriere": 0.0, "avant": None, "boucles": [], "depart": None}
        q0 = _rn(rac["rot"] or (0.0, 0.0, 0.0, 1.0))
        av = d.get("avant")
        if av is None or math.hypot(av[0], av[1]) < 0.3:
            av = (1.0, 0.0, 0.0)
        f = _rv(q0, _rv(d["repere"], av) if d.get("repere") else av)
        n = math.hypot(f[0], f[1])
        vis = rac if not rac["invisible"] else next((p for p in parts if not p["invisible"]), None)
        if not vis:
            continue
        e = {"n": vis["name"] or "", "p": gl(vis.get("wpos") or g0), "t": {3: "boat", 4: "fly", 5: "fly"}.get(d["type"], "car")}
        if n > 0.2 * (math.hypot(*f) or 1):
            e["f"] = [round(f[0] / n, 4) + 0.0, 0.0, round(-f[1] / n, 4) + 0.0]
        v = [round(min(x, 400.0), 2) for x in d["rapports"] if x >= 0.3]
        if v:
            e["v"] = v
            bilan["lus"].add(rac["uuid"])
        else:
            bilan["sans_vitesse"] += 1
        if d["arriere"] >= 0.3:
            e["r"] = round(min(d["arriere"], 100.0), 2)
        if d.get("tau") and d["tau"] > 0:
            e["a"] = round(min(10.0, d["tau"]), 2)
        if d.get("place"):
            i, (sp, sq) = d["place"]                  # la partie a sa place de l'OAR : certains scripts deplacent l'objet au demarrage
            p = parts[i]
            w = (p.get("wpos") or g0), (q0 if i == 0 else _rm(q0, _rn(p["rot"] or (0.0, 0.0, 0.0, 1.0))))
            e["s"] = gl([a + b for a, b in zip(w[0], _rv(w[1], sp))])
            ba = bassin(d.get("poses") or [])
            if ba:                                    # 1.16.31 : ou l'animation pose vraiment le corps : le dessus du siege
                c = [x + y + z for x, y, z in zip(w[0], _rv(w[1], sp), _rv(_rm(w[1], sq), ba))]
                e["seat"] = gl([c[0], c[1], c[2] + VEH_ASSISE])
                bilan["poses"] += 1
            h = _rv(_rm(w[1], sq), (1.0, 0.0, 0.0))
            k = math.hypot(h[0], h[1])
            if k > 0.2:
                e["d"] = [round(h[0] / k, 4) + 0.0, 0.0, round(-h[1] / k, 4) + 0.0]
        else:
            bilan["sans_place"] += 1
        snd, bo = {}, []
        if son(d.get("depart")):
            snd["start"] = son(d["depart"])
        for vit, b in d["boucles"]:
            x = son(b)
            if x and (not bo or bo[-1][1:] != x):
                bo.append([vit] + x)
        if bo:
            snd["loops"] = bo
        if snd:
            e["snd"] = snd
        out.append(e)
    return ({"version": 1, "generator": "oar2glb " + VERSION, "frame": "gltf", "vehicles": out} if out else None), bilan


def vehicules_sons(oar, scan, vehs):
    """sons cites par les vehicules : {8 premiers caracteres de l'identifiant: base64}, lus dans l'OAR ; au-dela de VEH_SONS_MAX, les moins cites sont laisses (vehicule muet)"""
    from collections import Counter
    nb = Counter(x[-2] for v in vehs for x in [v.get("snd", {}).get("start")] + v.get("snd", {}).get("loops", []) if x)
    pris, tot = set(), 0
    for a in sorted(nb, key=lambda a: (-nb[a], a)):
        if tot + scan["sons"][a][1] <= VEH_SONS_MAX:
            pris.add(a)
            tot += scan["sons"][a][1]
    membres, out = {scan["sons"][a][0]: a for a in pris}, {}
    if membres:
        with tarfile.open(oar, "r:*") as t:
            for m in t:
                a = membres.get(m.name)
                if a and m.isfile():
                    out[a[:8]] = base64.b64encode(t.extractfile(m).read()).decode("ascii")
    for v in vehs:
        s = v.pop("snd", None)
        if not s:
            continue
        c = lambda x: x[:-2] + [x[-2][:8], x[-1]]
        r = {}
        if s.get("start") and s["start"][-2][:8] in out:
            r["start"] = c(s["start"])
        bo = [c(x) for x in s.get("loops", []) if x[-2][:8] in out]
        if bo:
            r["loops"] = bo
        if r:
            v["snd"] = r
    return out


def vehicules_ecrire(scan, size, vmax, out, oar=None):
    """1.16.30 : ecrit X.vehicles.json, ou retire l'ancien ; affiche le bilan"""
    j, b = vehicules_json(scan, size, vmax)
    if j:
        sons = vehicules_sons(oar, scan, j["vehicles"]) if oar else {}
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write('{"version": 1, "generator": %s, "frame": "gltf", "vehicles": [\n' % json.dumps(j["generator"]) + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in j["vehicles"]) + "\n]"
                    + (', "sounds": ' + json.dumps(sons, sort_keys=True) if sons else "") + "}\n")
        print(_tr("py.oar2glb.veh_ecrits", len(j["vehicles"]), out.name, sum(1 for e in j["vehicles"] if "v" in e), sum(1 for e in j["vehicles"] if "s" in e), sum(1 for e in j["vehicles"] if "snd" in e),
                  round(sum(len(x) for x in sons.values()) * 3 / 4 / 1024)))
        if b["illisibles"]:
            print(_tr("py.oar2glb.veh_illisibles", b["illisibles"]))
    elif out.exists():
        out.unlink()


# ---------- 1.16.36 : objets dont un script change l'image (X.slides.json et X.slides/) ----------
# Le script est joue pendant la conversion, comme celui des portes et des vehicules : seul (minuterie), puis sous des clics. On note quelle image il pose sur quelle face, dans quel ordre, a quel
# rythme ; la page rejoue la suite. Rien d'autre du script n'est repris. Laisses : distributeurs, rangements de textures et jeux (ils donnent des objets ou ne se comprennent pas), sols a menu
IMG_APPEL = re.compile(r"\bllSet(?:Link)?Texture\s*\(|\bPRIM_TEXTURE\b|\[\s*17\s*,")
IMG_AUTRE = re.compile(r"\b(?:llGiveInventory|llGiveInventoryList|llGiveMoney|llSetPayPrice|llRezObject|llRezAtRoot|osSetDynamicTexture\w*|llAttachToAvatar|llDetectedTouchUV|llDetectedTouchST)\s*\(|\bmoney\s*\(\s*key")
IMG_MAX, IMG_GESTES, IMG_MENU, IMG_COTE = 128, 40, 48, 1024      # images au plus dans une suite ; parties touchees et boutons de menu essayes par objet ; cote d'une image, en pixels
IMG_UUID = re.compile(r"^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$", re.I)


class LslImages(LslMarche):
    """un script qui pose des images : m.vues : [(temps, script, prim, face, image)] ; m.menus : [(script, canal, boutons)]"""

    def pose(self, p, face, nom):
        nom = lsl_texte(nom)
        u = next((a for n, a, ty in p.inv if ty == 0 and n == nom), None) or next((a for n, a, ty in self.prim.inv if ty == 0 and n == nom), None) or (nom if IMG_UUID.match(nom) else None)
        if u and isinstance(face, int) and len(self.m.vues) < 20000:
            self.m.vues.append((self.m.t, self, p, None if face < 0 else face, u.lower()))

    def f_llSetTexture(self, nom, face):
        self.pose(self.prim, face, nom)

    def f_llSetLinkTexture(self, n, nom, face):
        for p in self.cible(n):
            self.pose(p, face, nom)

    def images(self, prims, l):
        i = 0
        while i < len(l) - 2:
            if isinstance(l[i], int) and l[i] == 34:                 # PRIM_LINK_TARGET
                prims, i = self.cible(l[i + 1]), i + 2
            elif isinstance(l[i], int) and l[i] == 17 and isinstance(l[i + 1], int) and isinstance(l[i + 2], str):
                for p in prims:
                    self.pose(p, l[i + 1], l[i + 2])
                i += 6
            else:
                i += 1

    def f_llSetPrimitiveParams(self, l):
        self.images([self.prim], l)
        LslMarche.f_llSetPrimitiveParams(self, l)

    f_llSetPrimitiveParamsFast = f_osSetPrimitiveParams = f_llSetPrimitiveParams

    def f_llSetLinkPrimitiveParams(self, n, l):
        self.images(self.cible(n), l)
        LslMarche.f_llSetLinkPrimitiveParams(self, n, l)

    f_llSetLinkPrimitiveParamsFast = f_llSetLinkPrimitiveParams

    def f_llDialog(self, k, txt, boutons, canal):
        self.m.menus.append((self, canal, [lsl_texte(b) for b in boutons]))

    def bruit(self, *_):
        pass


class LslMondeImages(LslMonde):
    def __init__(self, notes):
        LslMonde.__init__(self, notes)
        self.vues, self.menus = [], []

    def empreinte(self):                               # une image posee est un changement : la minuterie d'un diaporama ne s'endort pas
        return LslMonde.empreinte(self), len(self.vues), len(self.menus)


def _img_suite(etats):
    """etats successifs -> la suite sans repetition immediate, arretee des qu'un etat revient"""
    out = []
    for e in etats:
        if out and e == out[-1]:
            continue
        if e in out:
            break
        out.append(e)
    return out[:IMG_MAX]


def images_essai(grp, l, notes):
    """1.16.36 : l : [(rang de la partie, arbre, nom)]. Rend [{"etats": [{(rang, face ou None): image}], "every": secondes ou None, "alea": bool, "tap": {rangs}, "back": {rangs}, "menu": bool}] ; le premier
    etat d'une suite au clic est {} : l'image de l'OAR"""
    parts, m, o = grp["parts"], LslMondeImages(notes), LslObjet()
    m.objets.append(o)
    for i, p in enumerate(parts):
        o.prims.append(LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0),
                               p["scale"] or (0.5, 0.5, 0.5), p.get("inv") or [], 0 if len(parts) == 1 else i + 1, o))
    rang = {p: i for i, p in enumerate(o.prims)}
    o.scripts = [LslImages(m, o.prims[i], a, n) for i, a, n in l]
    for s in o.scripts:
        s.demarrer()

    def etat(e, vues):                                 # etat apres ces images ; une image posee sur toutes les faces efface celles posees face par face
        e = dict(e)
        for _, _, p, f, u in vues:
            if f is None:
                for k in [k for k in e if k[0] == rang[p]]:
                    del e[k]
            e[(rang[p], f)] = u
        return e

    def hasard(s, vues):                               # tirage au sort : toutes les images de la prim, sur les memes faces
        noms = sorted((n, a.lower()) for n, a, ty in s.prim.inv if ty == 0)[:IMG_MAX]
        cles = {(rang[p], f) for _, _, p, f, _ in vues}
        return [{k: u for k in cles} for _, u in noms]
    m.jouer(3.0, 200)
    photo = m.photo()
    m.jouer(7200.0, 900)
    out, pris = [], set()
    for s in o.scripts:                                # --- seul
        vues = [v for v in m.vues if v[1] is s]
        t = sorted({round(v[0], 2) for v in vues})
        if not s.mt or len(t) < 4:
            continue
        lots, e = [], {}
        for v in vues:
            if not lots or v[0] - lots[-1][0] > 0.05:
                lots.append((v[0], []))
            lots[-1][1].append(v)
        et = []
        for _, q in lots:
            e = etat(e, q)
            et.append(e)
        ec = sorted(b[0] - a[0] for a, b in zip(lots[1:], lots[2:]))
        d = {"every": round(max(0.1, ec[len(ec) // 2]), 2), "alea": False, "tap": set(), "back": set(), "menu": False}
        et = et[1:] if len(et) > 4 else et
        if len({tuple(sorted(x.items(), key=str)) for x in et}) < 2:
            if "llFrand" not in s.a.noms:
                continue
            d["etats"], d["alea"] = hasard(s, vues), True
        else:
            per = next((p for p in range(2, len(et) // 2 + 1) if all(et[i] == et[i - p] for i in range(p, len(et)))), None)
            d["etats"] = et[:per] if per and per <= IMG_MAX else _img_suite(et)
        if len(d["etats"]) > 1:
            out.append(d)
            pris |= {k for x in d["etats"] for k in x}
    # --- au clic : comme les lampes : la partie qui porte le script, et ses parties sourdes si c'est la racine
    par, gestes = {}, []
    m.remettre(photo)
    for s in o.scripts:
        if not s.mort and any(s.a_ev(e) for e in ("touch_start", "touch", "touch_end")):
            par.setdefault(s.prim, []).append(s)
    for p, ss in par.items():
        sourdes = [q for q in o.prims[1:] if q not in par] if p is o.prims[0] else []
        if any({"llDetectedLinkNumber", "llDetectedLinkName"} & set(s.a.noms) for s in ss):
            gestes += [(q, ss, [q]) for q in [p] + sourdes]
        else:
            gestes.append((p, ss, [p] + sourdes))

    def geste(touchee, ss, voie=()):                   # un clic, puis les boutons de menu de voie ; rend les images posees
        n = len(m.vues)
        del m.menus[:]
        for s in ss:
            for dt, e in ((0.0, "touch_start"), (0.0, "touch"), (0.1, "touch_end")):
                if s.a_ev(e):
                    m.ev(dt, s, e, [1], touchee)
        m.jouer(m.t + 1.0, 200)
        for b in voie:
            if not m.menus:
                break
            s, canal, _ = m.menus[-1]
            for q in o.scripts:
                if any(x[1] == canal for x in m.ecoute.get(id(q), [])) and q.a_ev("listen"):
                    m.ev(0.0, q, "listen", [canal, "Avatar Simule", LSL_AVATAR, b])
            del m.menus[:]
            m.jouer(m.t + 1.0, 200)
        return m.vues[n:]

    def tours(touchee, ss, voie=()):                   # le meme geste, encore et encore : les etats successifs, a partir de l'image de l'OAR
        e, out_, vides, tout = {}, [{}], 0, []
        for _ in range(IMG_MAX + 2):
            v = geste(touchee, ss, voie)
            tout += v
            vides = 0 if v else vides + 1
            if vides > 2:
                break
            e = etat(e, v)
            if len(out_) > 2 and e in out_[1:] and e != out_[-1]:
                break
            if len(tout) >= 6 and all(x == out_[1] for x in out_[2:]) and len(out_) > 5:
                break
            out_.append(e)
        s_ = _img_suite(out_)
        if len(s_) == 2 and len(tout) >= 3 and "llFrand" in {n for s in ss for n in s.a.noms} and not voie:
            h = [q for q in ss if any(v[1] is q for v in tout)]
            if h and "llFrand" in h[0].a.noms:
                return [{}] + hasard(h[0], tout)
        return s_
    trouves, muets = [], []
    for touchee, ss, tap in gestes[:IMG_GESTES]:
        suivant = None
        m.remettre(photo)
        v = geste(touchee, ss)
        menu = bool(m.menus) and not v
        if not menu:
            if not v:                                  # rien au premier clic : au suivant peut-etre (compteur a remettre a zero)
                v = geste(touchee, ss)
            if not v:
                muets.append((touchee, ss, tap))
                continue
            m.remettre(photo)
            e = tours(touchee, ss)
        else:
            e, voies, vus, n = [{}], [()], set(), 0
            while voies and n < IMG_MENU:
                voie = voies.pop(0)
                m.remettre(photo)
                geste(touchee, ss, voie)
                if not m.menus:
                    continue
                boutons = m.menus[-1][2]
                if tuple(boutons) in vus:
                    continue
                vus.add(tuple(boutons))
                for b in boutons:
                    n += 1
                    if n > IMG_MENU:
                        break
                    m.remettre(photo)
                    x = geste(touchee, ss, voie + (b,))
                    if not x:
                        if m.menus and len(voie) < 2:
                            voies.append(voie + (b,))
                        continue
                    a = etat({}, x)
                    y = geste(touchee, ss, voie + (b,))
                    if y and etat(a, y) != a:          # un bouton « suivant »
                        suivant = voie + (b,)
                        break
                    if a not in e:
                        e.append(a)
                if suivant:
                    m.remettre(photo)
                    e = tours(touchee, ss, suivant)
                    break
        cles = frozenset(k for x in e for k in x)
        if len(e) < 2 or cles & pris:
            continue
        trouves.append((cles, e, {rang[q] for q in tap}, menu, (touchee, ss, suivant or ())))
    for cles, e, tap, menu, g in sorted(trouves, key=lambda x: (-len(x[1]), min(x[2]))):
        d = next((d for d in out if not d["every"] and cles & d["cles"]), None)
        if d is None:
            out.append({"etats": e, "every": None, "alea": False, "tap": set(tap), "back": set(), "menu": menu, "cles": cles, "geste": g})
        elif e[1] == d["etats"][1]:
            d["tap"] |= tap
        elif e[1] == d["etats"][-1] or len(e) == 2:    # l'autre bouton : image precedente
            d["back"] |= tap - d["tap"]
    for touchee, ss, tap in muets if len(muets) <= 12 else ():      # « precedente » ne fait rien sur la premiere image : essaye apres deux « suivante »
        for d in out:
            if d["every"] or len(d["etats"]) < 3 or d["menu"]:
                continue
            m.remettre(photo)
            a = etat({}, geste(*d["geste"]))
            b = etat(a, geste(*d["geste"]))
            if b != a and etat(b, geste(touchee, ss)) == a:
                d["back"] |= {rang[q] for q in tap} - d["tap"]
                break
    return out


def _te_groupes(b64, nf):
    """faces d'un meme aspect (texture, couleur, eclat) : numero de groupe de chaque face, dans l'ordre d'apparition ; la compression des tuiles les reunit en un seul morceau"""
    try:
        d, p, sec = base64.b64decode(b64), 0, []
        for size in (16, 4, 4, 4, 2, 2, 2, 1, 1, 1):
            s = {None: d[p:p + size]}
            p += size
            while p < len(d):
                bits = 0
                while True:
                    b = d[p]
                    bits, p = (bits << 7) | (b & 0x7F), p + 1
                    if not b & 0x80 or p >= len(d):
                        break
                if not bits:
                    break
                v = d[p:p + size]
                p += size
                s.update({f: v for f in range(32) if bits >> f & 1})
            sec.append(s)
        sig = [tuple(s.get(f, s[None]) for k, s in enumerate(sec) if k in (0, 1, 7, 9)) for f in range(nf)]
    except (ValueError, IndexError, TypeError):
        return None
    vus = []
    for s in sig:
        if s not in vus:
            vus.append(s)
    return [vus.index(s) for s in sig]


def _img_tapis(grp, i):
    """1.16.37 : la partie i est posee a plat (son axe mince est vertical, a 15 degres pres), mince et d'au moins 1 m de cote : un tapis, pas un ecran ni une feuille"""
    p, q0 = grp["parts"][i], _rn(grp["parts"][0]["rot"] or (0.0, 0.0, 0.0, 1.0))
    e = p["scale"] or (0.0, 0.0, 0.0)
    k = min(range(3), key=lambda c: e[c])
    if e[k] > 0.3 or sorted(e)[1] < 1.0:
        return False
    q = q0 if i == 0 else _rm(q0, _rn(p["rot"] or (0.0, 0.0, 0.0, 1.0)))
    return abs(_rv(q, tuple(float(c == k) for c in range(3)))[2]) > 0.966


def img_marge(blob):
    """1.16.37 : photo de tapis sur fond blanc (octets JPEG ou PNG) : le blanc qui part du bord de l'image devient transparent. Rend (octets, extension), ou None si rien n'est a retirer : image deja
    transparente, moins de 2,5 % de marge, ou un tapis clair dont il ne resterait que des morceaux. Le blanc est suivi en ligne droite depuis chaque bord : un motif blanc a l'interieur reste"""
    from PIL import ImageChops, ImageFilter
    Image = pbr_pillow()
    im = Image.open(io.BytesIO(blob))
    if im.mode != "RGB":
        return None
    r, v, b = im.split()
    clair = ImageChops.darker(ImageChops.darker(r, v), b).point(lambda c: 255 if c >= 225 else 0).filter(ImageFilter.MedianFilter(5))      # le grain de la compression n'arrete pas la marge

    def lignes(m):
        w, d, out = m.size[0], m.tobytes(), bytearray()
        for y in range(m.size[1]):
            l = d[y * w:(y + 1) * w]
            g = w - len(l.lstrip(b"\xff"))
            k = 0 if g == w else w - len(l.rstrip(b"\xff"))
            out += b"\xff" * g + b"\0" * (w - g - k) + b"\xff" * k
        return Image.frombytes("L", m.size, bytes(out))
    T = getattr(Image, "Transpose", Image).TRANSPOSE
    w, h = im.size
    f = max(2, min(w, h) // 100)                       # un filet au bord de la photo n'arrete pas la marge : on part de juste derriere, puis le bord suit son voisin
    if min(w, h) < 32:
        return None
    tout, clair = clair, clair.crop((f, f, w - f, h - f))
    q = ImageChops.lighter(lignes(clair), lignes(clair.transpose(T)).transpose(T))
    marge = Image.new("L", (w, h))
    a, b_ = w - 2 * f, h - 2 * f
    for x in (0, w - f):
        marge.paste(q.crop((0 if x == 0 else a - 1, 0, 1 if x == 0 else a, b_)).resize((f, b_), 0), (x, f))
    marge.paste(q, (f, f))
    for y in (0, h - f):
        marge.paste(marge.crop((0, f if y == 0 else h - f - 1, w, f + 1 if y == 0 else h - f)).resize((w, f), 0), (0, y))
    bande = tout.copy()                                # marge plus mince que le filet : le blanc de cette bande part aussi
    bande.paste(0, (f, f, w - f, h - f))
    marge = ImageChops.lighter(marge, ImageChops.lighter(bande, ImageChops.lighter(lignes(tout), lignes(tout.transpose(T)).transpose(T))))
    part = marge.histogram()[255] / float(im.size[0] * im.size[1])
    if part < 0.025:
        return None
    if part > 0.7:                                     # 1.16.38 : tapis de couloir : beaucoup de blanc, mais ce qui reste est d'un seul tenant (il remplit son cadre) et presque aussi long que l'image
        c = ImageChops.invert(marge).getbbox()
        if not c or max((c[2] - c[0]) / float(w), (c[3] - c[1]) / float(h)) < 0.6 or (1 - part) * w * h < 0.75 * (c[2] - c[0]) * (c[3] - c[1]):
            return None
    marge = marge.filter(ImageFilter.MaxFilter(3))      # un pixel de plus : le lisere clair du bord
    garde = ImageChops.invert(marge)
    n = max(1, garde.histogram()[255])
    moy = tuple(int(sum(c * k for c, k in enumerate(x.histogram(garde))) / n) for x in (r, v, b))      # sous le transparent, la couleur moyenne du tapis : pas de halo blanc de loin
    im.paste(moy, (0, 0), marge)
    im.putalpha(garde)
    out = io.BytesIO()
    try:
        im.save(out, "WEBP", quality=88)
        return out.getvalue(), ".webp"
    except Exception:
        out = io.BytesIO()
        im.save(out, "PNG")
        return out.getvalue(), ".png"


def images_json(scan, size, vmax):
    """1.16.36 : fiches de X.slides.json, avec l'identifiant des images. Rend (fiches, bilan). Repere du GLB brut, comme X.doors.json.
    slides : [{"every" : secondes par image (absent : au clic), "random" : true si le script tire au sort, "tap", "back" : [{"n", "p"}] parties a cliquer (image suivante, precedente),
    "on" : [{"n", "p" : partie, "f" : [faces] (absent : toutes), "nf" : nombre de faces, "g" : [nombre de groupes, groupes vises], "img" : [images, "" : celle du GLB]}]}]"""
    scripts, arbres, out = scan.get("scripts") or {}, {}, []
    bilan = {"objets": 0, "illisibles": 0, "sols": 0, "noms": [], "lus": set(), "rates": set(), "carres": set()}      # lus, rates, carres : racines (scripts_oar.py)
    gl = lambda v: [round(v[0], 3) + 0.0, round(v[2], 3) + 0.0, round(-v[1], 3) + 0.0]
    vu = [time.time()]

    def arbre(u):
        if u not in arbres:
            t, a = SON_COMMENTAIRE.sub(" ", scripts.get(u) or ""), None
            im = bool(IMG_APPEL.search(t))
            if t and len(t) < 80000:
                try:
                    a = LslScript(scripts[u])
                except (LslErreur, RecursionError, IndexError, ValueError):
                    pass
            arbres[u] = (a, im, bool(IMG_AUTRE.search(t)))
        return arbres[u]
    for grp in scan["groups"]:
        parts, rac = grp["parts"], grp["parts"][0]
        g0 = rac.get("gpos") or [0, 0, 0]
        l = [(i, u, n) for i, p in enumerate(parts) for n, u, ty in p.get("inv") or [] if ty == 10]
        im = [(i, u) for i, u, _ in l if IMG_APPEL.search(scripts.get(u) or "") and arbre(u)[1]]
        if not im or not any(sum(1 for x in parts[i].get("inv") or [] if x[2] == 0) > 1 or len(re.findall(r'"[0-9a-fA-F]{8}-[0-9a-fA-F-]{27}"', scripts[u])) > 1 for i, u in im):
            continue
        if any(arbre(u)[2] for _, u in im) or len(parts) > 400 or not dans_region(g0[0], g0[1], g0[2], size, vmax):
            continue
        if time.time() - vu[0] >= 5:
            vu[0] = time.time()
            print(_tr("py.oar2glb.img_avance", rac["name"] or ""), flush=True)
        lus = [(i, arbre(u)[0], n) for i, u, n in l if arbre(u)[0]]
        essai = images_essai(grp, lus[:60], scan.get("notes") or {}) if any(arbre(u)[0] for _, u in im) else []
        n0 = len(out)
        for d in essai:
            cles = sorted({k for e in d["etats"] for k in e}, key=lambda k: (k[0], -1 if k[1] is None else k[1]))
            cles = [k for k in cles if not parts[k[0]]["invisible"]]
            if not cles:
                continue
            ech = sorted(parts[cles[0][0]]["scale"] or (0, 0, 0))
            if d["menu"] and ech[0] <= 1.5 and ech[1] >= 8:      # carre d'herbe ou sol a menu : un choix de createur, pas un objet a cliquer
                bilan["sols"] += 1
                bilan["carres"].add(rac["uuid"])
                continue

            def repos(k):
                tf = parts[k[0]].get("texfaces") or {}
                x = {tf.get(f, tf.get(None)) for f in range(parts[k[0]].get("nfaces") or 1)} if k[1] is None else {tf.get(k[1], tf.get(None))}
                x = x.pop() if len(x) == 1 else None
                return x.lower() if x else None
            lignes = []
            for e in d["etats"]:
                lignes.append(tuple("" if u is None or u == repos(k) else u for k in cles for u in [e.get(k, e.get((k[0], None)))]))
            vide = ("",) * len(cles)
            if not d["every"]:
                suite = [x for i, x in enumerate(lignes[1:]) if x not in lignes[1:][:i]]
                if vide in suite:                      # l'image de l'OAR fait partie de la suite : elle passe en tete, sans changer l'ordre
                    i = suite.index(vide)
                    suite = suite[i:] + suite[:i]
                else:
                    suite = [vide] + suite
            else:
                suite = lignes
            if len(set(suite)) < 2:
                continue
            fiche = {}
            if d["every"]:
                fiche["every"] = d["every"]
            if d["alea"]:
                fiche["random"] = True
            for c in ("tap", "back"):
                t = [parts[i] for i in sorted(d[c]) if not parts[i]["invisible"]]
                if t:
                    fiche[c] = [{"n": p["name"] or "", "p": gl(p.get("wpos") or g0)} for p in t[:200]]
            if not d["every"] and "tap" not in fiche:
                fiche["tap"] = [{"n": parts[i]["name"] or "", "p": gl(parts[i].get("wpos") or g0)} for i in sorted({k[0] for k in cles})]
            fiche["on"] = []
            for j, k in enumerate(cles):
                p = parts[k[0]]
                x = {"n": p["name"] or "", "p": gl(p.get("wpos") or g0)}
                if k[1] is not None:
                    x["f"] = [k[1]]
                    if p.get("nfaces"):
                        x["nf"] = p["nfaces"]
                        g = _te_groupes(p.get("te64") or "", p["nfaces"])
                        if g and k[1] < len(g) and g.count(g[k[1]]) == 1:
                            x["g"] = [max(g) + 1, [g[k[1]]]]
                x["img"] = [s[j] for s in suite]
                if _img_tapis(grp, k[0]):
                    x["tapis"] = repos(k) or ""        # interne, retire a l'ecriture : l'image de l'OAR a peut-etre aussi une marge
                fiche["on"].append(x)
            out.append(fiche)
        if len(out) > n0:
            bilan["objets"] += 1
            bilan["lus"].add(rac["uuid"])
        elif not essai:
            bilan["illisibles"] += 1
            bilan["rates"].add(rac["uuid"])
            if len(bilan["noms"]) < 12 and (rac["name"] or "") not in bilan["noms"]:
                bilan["noms"].append(rac["name"] or "")
    return out, bilan


def images_ecrire(scan, size, vmax, out, oar):
    """1.16.36 : ecrit X.slides.json et le dossier X.slides (images de 1 024 pixels de cote au plus), ou retire les anciens ; une image absente de l'OAR ou illisible sort de la suite"""
    fiches, b = images_json(scan, size, vmax)
    dos = out.with_name(out.name[:-5] if out.name.endswith(".json") else out.name + ".d")
    if out.exists():
        out.unlink()
    shutil.rmtree(str(dos), ignore_errors=True)
    voulus, noms, poids = {u for f in fiches for x in f["on"] for u in x["img"] + [x.get("tapis")] if u}, {}, 0
    plats, coupes = {u for f in fiches for x in f["on"] if "tapis" in x for u in x["img"] + [x["tapis"]] if u}, {}
    if voulus and pbr_pillow() is None:
        print(_tr("py.oar2glb.img_pillow"))
        return
    if voulus:
        with tarfile.open(str(oar), "r:*") as t:
            for m in t:
                u = m.name[7:43].lower()
                if u in voulus and u not in noms and m.isfile() and m.name.startswith("assets/") and m.name.endswith("_texture.jp2") and m.size <= 16777216:
                    r = pbr_image(t.extractfile(m).read(), IMG_COTE)
                    if r:
                        dos.mkdir(parents=True, exist_ok=True)
                        noms[u] = u + (".png" if r[1] == "image/png" else ".jpg")
                        (dos / noms[u]).write_bytes(r[0])
                        poids += len(r[0])
                        c = img_marge(r[0]) if u in plats and r[1] == "image/jpeg" else None      # 1.16.37 : tapis photographie sur fond blanc
                        if c:
                            coupes[u] = u + "-t" + c[1]
                            (dos / coupes[u]).write_bytes(c[0])
                            poids += len(c[0])
    bons, sers = [], set()
    for f in fiches:
        n = len(f["on"][0]["img"])
        ok = [i for i in range(n) if all(not x["img"][i] or x["img"][i] in noms for x in f["on"])]
        for x in f["on"]:
            t = x.pop("tapis", None)
            x["img"] = [noms.get(u, "") if t is None else coupes.get(u or t, noms.get(u, "")) for u in (x["img"][i] for i in ok)]
        if len({tuple(x["img"][i] for x in f["on"]) for i in range(len(ok))}) > 1:
            bons.append(f)
            sers |= {i for x in f["on"] for i in x["img"] if i}
    for n in (set(noms.values()) | set(coupes.values())) - sers:
        poids -= (dos / n).stat().st_size
        (dos / n).unlink()
    if bons:
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write('{"version": 1, "generator": %s, "frame": "gltf", "slides": [\n' % json.dumps("oar2glb " + VERSION) + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in bons) + "\n]}\n")
        print(_tr("py.oar2glb.img_ecrits", len(bons), out.name, sum(1 for e in bons if "every" in e), sum(1 for e in bons if "every" not in e), len(sers), "%.1f" % (poids / 1048576)))
    elif dos.is_dir():
        shutil.rmtree(str(dos), ignore_errors=True)
    if b["illisibles"]:
        print(_tr("py.oar2glb.img_illisibles", b["illisibles"], ", ".join(b["noms"])))


# ---------- 1.16.41 : feux, fumees, fontaines : flammes, son et lumiere qu'un clic (ou un menu) allume et eteint (X.effects.json et X.effects) ----------
FX_PART = re.compile(r"\bll(?:Link)?(?:Make)?ParticleSystem\s*\(")
FX_VEH = re.compile(r"\bllSetVehicleType\s*\(")
FX_ATTENTE = 60.0            # secondes jouees apres un clic : un effet qui s'arrete seul avant est « bref »
FX_TEMPS = 8.0               # secondes de calcul au plus par objet
FX_MENU = 60                 # boutons essayes au plus par menu, sous-menus compris
FX_PLAN = 1.5                # m : une flamme dessinee plus loin que cela du feu n'est pas la sienne
FX_FORMAT = 1
LSL_CONST.update({"PSYS_PART_FLAGS": 0, "PSYS_PART_START_COLOR": 1, "PSYS_PART_START_ALPHA": 2, "PSYS_PART_END_COLOR": 3, "PSYS_PART_END_ALPHA": 4, "PSYS_PART_START_SCALE": 5, "PSYS_PART_END_SCALE": 6,
                  "PSYS_PART_MAX_AGE": 7, "PSYS_SRC_ACCEL": 8, "PSYS_SRC_PATTERN": 9, "PSYS_SRC_INNERANGLE": 10, "PSYS_SRC_OUTERANGLE": 11, "PSYS_SRC_TEXTURE": 12, "PSYS_SRC_BURST_RATE": 13,
                  "PSYS_SRC_BURST_PART_COUNT": 15, "PSYS_SRC_BURST_RADIUS": 16, "PSYS_SRC_BURST_SPEED_MIN": 17, "PSYS_SRC_BURST_SPEED_MAX": 18, "PSYS_SRC_MAX_AGE": 19, "PSYS_SRC_TARGET_KEY": 20,
                  "PSYS_SRC_OMEGA": 21, "PSYS_SRC_ANGLE_BEGIN": 22, "PSYS_SRC_ANGLE_END": 23, "PSYS_PART_BLEND_FUNC_SOURCE": 24, "PSYS_PART_BLEND_FUNC_DEST": 25, "PSYS_PART_START_GLOW": 26,
                  "PSYS_PART_END_GLOW": 27, "PSYS_PART_INTERP_COLOR_MASK": 1, "PSYS_PART_INTERP_SCALE_MASK": 2, "PSYS_PART_BOUNCE_MASK": 4, "PSYS_PART_WIND_MASK": 8, "PSYS_PART_FOLLOW_SRC_MASK": 16,
                  "PSYS_PART_FOLLOW_VELOCITY_MASK": 32, "PSYS_PART_TARGET_POS_MASK": 64, "PSYS_PART_TARGET_LINEAR_MASK": 128, "PSYS_PART_EMISSIVE_MASK": 256, "PSYS_PART_RIBBON_MASK": 1024,
                  "PSYS_SRC_PATTERN_DROP": 1, "PSYS_SRC_PATTERN_EXPLODE": 2, "PSYS_SRC_PATTERN_ANGLE": 4, "PSYS_SRC_PATTERN_ANGLE_CONE": 8, "PSYS_SRC_PATTERN_ANGLE_CONE_EMPTY": 16,
                  "PSYS_PART_BF_ONE": 0, "PSYS_PART_BF_ZERO": 1, "PSYS_PART_BF_DEST_COLOR": 2, "PSYS_PART_BF_SOURCE_COLOR": 3, "PSYS_PART_BF_ONE_MINUS_DEST_COLOR": 4,
                  "PSYS_PART_BF_ONE_MINUS_SOURCE_COLOR": 5, "PSYS_PART_BF_SOURCE_ALPHA": 7, "PSYS_PART_BF_ONE_MINUS_SOURCE_ALPHA": 9})


class LslMondeEffets(LslMonde):
    """ps : {partie: regles du systeme de particules} ; son : {partie: (son en boucle, volume)} ; menus : [(script, canal, boutons)] ; fins : {partie: heure de l'arret des particules}"""

    def __init__(self, notes):
        LslMonde.__init__(self, notes)
        self.ps, self.son, self.menus, self.fins, self.coups, self.vifs = {}, {}, [], {}, 0, set()      # vifs : parties a qui un script vient de donner des particules

    def empreinte(self):                               # allumer ou eteindre est un changement : la minuterie d'un tel script ne s'endort pas
        return LslMonde.empreinte(self), len(self.menus), self.coups


class LslEffets(LslMarche):
    def souffle(self, prims, l):
        l = l if isinstance(l, list) else []
        for p in prims:
            if (self.m.ps.get(p) or []) != l:
                self.m.coups += 1
            if l:
                self.m.ps[p] = list(l)
                self.m.vifs.add(p)
                self.m.fins.pop(p, None)
            elif self.m.ps.pop(p, None):
                self.m.fins[p] = self.m.t

    def f_llParticleSystem(self, l):
        self.souffle([self.prim], l)

    f_llMakeParticleSystem = f_llParticleSystem

    def f_llLinkParticleSystem(self, n, l):
        self.souffle(self.cible(n), l)

    def boucle(self, prims, son, vol):
        for p in prims:
            if p not in self.m.son:
                self.m.coups += 1
            self.m.son[p] = (lsl_texte(son), min(1.0, max(0.0, float(vol))))

    def silence(self, prims):
        for p in prims:
            if self.m.son.pop(p, None):
                self.m.coups += 1

    def f_llLoopSound(self, son, vol):
        self.boucle([self.prim], son, vol)

    f_llLoopSoundMaster = f_llLoopSoundSlave = f_osLoopSound = f_llLoopSound

    def f_llLinkPlaySound(self, n, son, vol, drapeaux=0):
        if isinstance(drapeaux, int) and drapeaux & 1:      # SOUND_LOOP
            self.boucle(self.cible(n), son, vol)

    def f_llStopSound(self, *_):
        self.silence([self.prim])

    def f_llLinkStopSound(self, n):
        self.silence(self.cible(n))

    def f_llDialog(self, k, txt, boutons, canal):
        self.m.menus.append((self, canal, [lsl_texte(b) for b in boutons]))

    def bruit(self, *_):
        pass


def fx_regles(l, p, scan):
    """regles de llParticleSystem -> bloc comme particules_decoder ; valeurs par defaut et bornes d'OpenSim (LSL_Api.cs, Primitive.ParticleSystem) ; None si rien de lisible"""
    d = {"crc": 1, "sflags": 0, "pattern": 0, "srcMaxAge": 0.0, "startAge": 0.0, "innerAngle": 0.0, "outerAngle": 0.0, "burstRate": 0.1, "burstRadius": 0.0, "speedMin": 1.0, "speedMax": 1.0, "burstCount": 1,
         "omega": [0.0] * 3, "accel": [0.0] * 3, "texture": PBR_NUL, "target": PBR_NUL, "pflags": 0, "maxAge": 10.0, "startColor": [255] * 4, "endColor": [255] * 4, "startScale": [1.0, 1.0], "endScale": [1.0, 1.0]}
    borne = lambda v, a, b: min(b, max(a, float(v)))
    octet = lambda v: int(round(borne(v, 0.0, 1.0) * 255))
    simples = {7: ("maxAge", 0.0, 30.0), 13: ("burstRate", 0.01, 255.0), 16: ("burstRadius", 0.0, 255.0), 17: ("speedMin", 0.0, 255.0), 18: ("speedMax", 0.0, 255.0), 19: ("srcMaxAge", 0.0, 255.0)}
    for k, v in zip(l[::2], l[1::2]):
        try:
            if k == 0:
                d["pflags"] = int(v) & 0xfff
            elif k in (1, 3):
                d["startColor" if k == 1 else "endColor"][:3] = [octet(x) for x in v]
            elif k in (2, 4):
                d["startColor" if k == 2 else "endColor"][3] = octet(v)
            elif k in (5, 6):
                d["startScale" if k == 5 else "endScale"] = [borne(x, 0.03125, 4.0) for x in v[:2]]
            elif k in simples:
                n, a, b = simples[k]
                d[n] = borne(v, a, b)
            elif k in (8, 21):
                d["accel" if k == 8 else "omega"] = [borne(x, -100.0, 100.0) for x in v]
            elif k == 9:
                d["pattern"] = int(v)
            elif k in (10, 11, 22, 23):
                d["innerAngle" if k in (10, 22) else "outerAngle"] = borne(v, 0.0, math.pi)
                d["sflags"] = d["sflags"] | 2 if k > 20 else d["sflags"] & ~2
            elif k == 12:
                v = lsl_texte(v)
                u = next((a for n, a, ty in p.get("inv") or [] if ty == 0 and n == v), v).lower()
                d["texture"] = u if re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", u) else PBR_NUL
            elif k == 15:
                d["burstCount"] = int(borne(v, 0, 255))
            elif k == 20:
                d["target"] = lsl_texte(v).lower() or PBR_NUL
            elif k in (24, 25):
                d.setdefault("blend", [7, 9])[k - 24] = int(v)
        except (TypeError, ValueError):
            continue
    return d if d["maxAge"] > 0 and d["burstCount"] > 0 else None


def effets_objet(scan, grp, l):
    """1.16.41 : l : [(rang de la partie, script lu, nom)]. Les clics de suite sont joues (ou les boutons du menu) ; rend {rang: {"tap": [rangs], "ps", "son", "lum": valeurs allumees, "bref": secondes}}"""
    parts, m, o, debut = grp["parts"], LslMondeEffets(scan.get("notes") or {}), LslObjet(), time.time()
    m.objets.append(o)
    for i, p in enumerate(parts):
        q = LslPrim(p["uuid"], p["name"] or "", p.get("desc") or "", (p["gpos"] if i == 0 else p["off"]) or (0.0, 0.0, 0.0), p["rot"] or (0.0, 0.0, 0.0, 1.0), p["scale"] or (0.5, 0.5, 0.5),
                    p.get("inv") or [], 0 if len(parts) == 1 else i + 1, o)
        li = p.get("light")
        q.lum = (True, tuple(li["color"]), li["intensity"], li["radius"], li["falloff"]) if li else None
        o.prims.append(q)
    rang = {q: i for i, q in enumerate(o.prims)}
    o.scripts = [LslEffets(m, o.prims[i], a, n) for i, a, n in l]
    for s in o.scripts:
        s.demarrer()
    m.jouer(3.0, 200)

    def garder():
        return m.photo(), dict(m.ps), dict(m.son), dict(m.fins), [(q.lum, q.plein) for q in o.prims]

    def rendre(x):
        m.remettre(x[0])
        m.ps, m.son, m.fins, m.menus = dict(x[1]), dict(x[2]), dict(x[3]), []
        for q, (a, b) in zip(o.prims, x[4]):
            q.lum, q.plein = a, b

    def etat():                                        # {(sorte, rang): valeurs} de ce qui marche
        e = {("ps", rang[q]): v for q, v in m.ps.items()}
        e.update({("son", rang[q]): v for q, v in m.son.items()})
        e.update({("lum", i): (q.lum, q.plein) for i, q in enumerate(o.prims) if q.lum and q.lum[0] and q.lum[2] > 0 and q.lum[3] > 0})
        return e

    def touche(touchee, ss):
        m.menus = []
        for s in ss:
            for dt, e in ((0.0, "touch_start"), (0.0, "touch"), (0.1, "touch_end")):
                if s.a_ev(e):
                    m.ev(dt, s, e, [1], touchee)
        m.jouer(m.t + 1.5, 200)
    oar = {("ps", i) for i, p in enumerate(parts) if p.get("ps") and not p["ps"].get("illisible")}
    oar |= {("son", i) for i, p in enumerate(parts) if p.get("snd") and p["snd"]["flags"] & 1}
    photo, out = garder(), {}
    porte = lambda i: any(ty == 10 and PORTE_DECL.search(scan["scripts"].get(u) or "") and PORTE_BOUGE.search(scan["scripts"].get(u) or "") for _, u, ty in parts[i].get("inv") or [])
    par = {}
    for s in o.scripts:
        if not s.mort and any(s.a_ev(e) for e in ("touch_start", "touch", "touch_end")):
            par.setdefault(s.prim, []).append(s)
    gestes = []
    for q, ss in par.items():
        sourdes = [x for x in o.prims[1:] if x not in par and not porte(rang[x])] if q is o.prims[0] else []      # leur clic remonte a la racine
        if any("llDetectedLinkNumber" in s.a.noms for s in ss):
            gestes += [(x, ss, [x]) for x in [q] + sourdes]
        else:
            gestes.append((q, ss, [q] + sourdes))
    for touchee, ss, tap in gestes[:CLIC_MAX]:
        if time.time() - debut > FX_TEMPS:
            break
        rendre(photo)
        m.vifs.clear()
        touche(touchee, ss)
        marche, brefs = {}, {}                             # ce que ce geste allume ET eteint : valeurs allumees ; duree d'un effet bref
        if m.menus:                                    # menu : l'etat le plus allume et le plus eteint que ses boutons donnent
            essais, reste = [etat()], [FX_MENU]

            def boutons(prof):
                s, canal, bt = m.menus[-1]
                q = garder()
                for b in dict.fromkeys(bt):
                    if reste[0] <= 0 or time.time() - debut > FX_TEMPS:
                        return
                    reste[0] -= 1
                    rendre(q)
                    m.entendre(canal, b, s.prim.monde()[0], 10.0, "avatar", LSL_AVATAR)
                    m.jouer(m.t + 1.5, 200)
                    essais.append(etat())
                    if m.menus and not prof:
                        boutons(1)
            boutons(0)
            haut, bas = max(essais, key=len), min(essais, key=len)
            marche = {k: v for k, v in haut.items() if k not in bas}
        else:
            suite, vifs = [], set()
            for _ in range(4):
                if suite:
                    m.vifs.clear()
                    touche(touchee, ss)
                e, t = etat(), m.t
                vifs |= {("ps", rang[q]) for q in m.vifs}
                for k, v in e.items():
                    if k[0] == "ps" and k not in brefs:
                        d = dict(zip(v[::2], v[1::2])).get(19)
                        if isinstance(d, (int, float)) and d > 0:      # PSYS_SRC_MAX_AGE : la source s'eteint d'elle-meme
                            brefs[k] = float(d)
                m.fins.clear()
                m.jouer(m.t + FX_ATTENTE, 400)
                f = etat()
                for q, fin in m.fins.items():
                    k = ("ps", rang[q])
                    if k in e and k not in f:
                        brefs[k] = round(fin - t + 1.5, 1)
                suite.append(e)
            for k in {k for e in suite for k in e}:
                vus = [k in e for e in suite]
                if k in brefs or not all(vus) or (k in vifs and k not in oar):      # toujours allumee par le clic, mais eteinte dans l'OAR : le clic l'allume
                    marche[k] = next(e[k] for e in suite if k in e)
            for k in [k for k in marche if k not in brefs and k[0] == "lum"]:
                del marche[k]                              # une lampe au clic simple est deja dans X.lights.json (lampes_clic)
            tete = next((k for k in sorted(marche, key=lambda k: (k[0] != "ps", k[1])) if k not in brefs), None)
            if tete:                                       # une partie qui s'allume quand les autres s'eteignent : laissee
                vus = [tete in e for e in suite]
                for k in [k for k in marche if k not in brefs and [k in e for e in suite] == [not v for v in vus]]:
                    del marche[k]
        for (sorte, i), v in marche.items():
            r = out.setdefault(i, {"tap": []})
            r.setdefault(sorte, v)
            if (sorte, i) in brefs and sorte == "ps":
                r["bref"] = min(600.0, max(0.5, brefs[(sorte, i)]))
            r["tap"] += [rang[q] for q in tap if rang[q] not in r["tap"]]
    return out


def effets_json(scan, size, vmax):
    """1.16.41 : fiches de X.effects.json : [{"n", "p" : partie qui souffle, sonne ou eclaire, "on" : allumee dans l'OAR, "for" : secondes (effet bref), "tap" : [{"n", "p"}] parties a cliquer,
    "particles" : true (source deja dans X.particles.json) ou la source, "sound" : {"file", "gain", "radius"}, "light" : lampe de X.lights.json (menu), "hide" : [{"n", "p"}] flammes dessinees, cachees avec le feu}]. Rend (fiches, {textures}, {sons}, racines)"""
    scripts, sons, arbres, dits, out, tex, sers, racines, vu = scan.get("scripts") or {}, scan.get("sons") or {}, {}, {}, [], set(), set(), set(), time.time()
    pos = {p["uuid"]: (p.get("wpos") or grp["parts"][0].get("gpos")) for grp in scan["groups"] for p in grp["parts"]}
    lieu = lambda p, g: {"n": p["name"] or "", "p": _gltf(p.get("wpos") or g, 3)}

    def dit(u):                                        # (souffle, se clique, passe des messages, les entend, vehicule)
        if u not in dits:
            t = SON_COMMENTAIRE.sub(" ", scripts.get(u) or "")
            dits[u] = (bool(FX_PART.search(t)), bool(CLIC_DECL.search(t)), "llMessageLinked" in t, "link_message" in t, bool(FX_VEH.search(t)))
        return dits[u]

    def arbre(u):
        if u not in arbres:
            arbres[u] = None
            if len(scripts.get(u) or "") < 80000:
                try:
                    arbres[u] = LslScript(scripts[u])
                except (LslErreur, RecursionError, IndexError, ValueError, KeyError):
                    pass
        return arbres[u]
    nuit = lampes_nuit(scan)
    for grp in scan["groups"]:
        parts, rac = grp["parts"], grp["parts"][0]
        g0 = rac.get("gpos") or [0, 0, 0]
        l = [(i, u, n) for i, p in enumerate(parts) for n, u, ty in p.get("inv") or [] if ty == 10 and u in scripts]
        d = [dit(u) for _, u, _ in l]
        if not any(x[0] for x in d) or not any(x[1] and (x[0] or x[2]) for x in d) or any(x[4] for x in d) or len(parts) > 400 or not dans_region(g0[0], g0[1], g0[2], size, vmax):
            continue
        lien = any(x[1] and x[2] for x in d)
        lus = [(i, arbre(u), n) for (i, u, n), x in zip(l, d) if (x[1] and (x[0] or x[2]) or lien and x[3]) and arbre(u)]
        if not lus or len(lus) > 60:
            continue
        if time.time() - vu >= 5:
            vu = time.time()
            print(_tr("py.oar2glb.fx_avance", rac["name"] or ""), flush=True)
        for i, r in sorted(effets_objet(scan, grp, lus).items()):
            p, f, inv = parts[i], None, {n: a for n, a, ty in parts[i].get("inv") or [] if ty == 1}
            for a, b, ty in rac.get("inv") or []:
                if ty == 1:
                    inv.setdefault(a, b)
            f = dict(lieu(p, g0), on=False)
            ps = p.get("ps") if p.get("ps") and not p["ps"].get("illisible") else None
            if "ps" in r:
                if ps:
                    f["particles"], f["on"] = True, "bref" not in r
                else:
                    e = fx_regles(r["ps"], p, scan)
                    if e:
                        f["particles"] = particules_fiche(e, p, grp, i, pos)
                        if e["texture"] != PBR_NUL:
                            tex.add(e["texture"])
                if "bref" in r:
                    f["for"] = round(r["bref"], 1)
            if "son" in r:
                a = (inv.get(r["son"][0]) or r["son"][0]).lower()
                s = p.get("snd") or {}
                a = a if a in sons else s.get("asset")          # nom introuvable : le son inscrit dans la partie
                if a in sons:
                    f["sound"] = {"file": a, "gain": round(r["son"][1], 3), "radius": round(min(SON_PORTEE_MAX, max(2.0, s.get("radius") or SON_PORTEE_DEF)), 1)}
                    sers.add(a)
                    if "particles" not in f:
                        f["on"] = bool(s.get("flags", 0) & 1)
            if "lum" in r and p["uuid"] not in nuit:
                v, plein = r["lum"]
                w = _gltf(p.get("wpos") or g0, 3)
                f["light"] = {"name": p["name"] or "", "position": w, "color": [round(min(1.0, max(0.0, c)), 4) for c in v[1]], "intensity": round(min(1.0, v[2]), 4), "radius": round(min(20.0, v[3]), 3),
                              "falloff": round(min(2.0, max(0.0, v[4])), 4)}
                if plein:
                    f["light"]["faces"] = list(range(9))
                if "particles" not in f and "sound" not in f:
                    f["on"] = bool(p.get("light"))
            if not {"particles", "sound", "light"} & set(f):
                continue
            vis = clic_visible([parts[k] for k in r["tap"]], parts, p.get("wpos") or g0, g0)
            if not vis:
                continue
            f["tap"] = [lieu(q, g0) for q in vis[:200]]
            if "particles" in f and "for" not in f:        # 1.16.42 : flammes dessinees (vignettes) tout pres, dans le meme objet : cachees avec le feu, meme si le script les laisse
                plans = [q for q in parts[1:] if (q.get("texanim") or {}).get("mode") == "frames" and not q["invisible"] and math.dist(q.get("wpos") or g0, p.get("wpos") or g0) <= FX_PLAN]
                if plans and any(q not in plans for q in vis):       # il reste une partie visible a cliquer
                    f["hide"] = [lieu(q, g0) for q in plans[:40]]
            out.append(f)
            racines.add(rac["uuid"])
    return out, tex, sers, racines


def effets_ecrire(scan, size, vmax, out, oar):
    """1.16.41 : ecrit X.effects.json et le dossier X.effects (textures PNG, sons), ou retire les anciens"""
    fiches, tex, sers, racines = effets_json(scan, size, vmax)
    dos = out.with_name(out.name[:-5] if out.name.endswith(".json") else out.name + ".d")
    if out.exists():
        out.unlink()
    shutil.rmtree(str(dos), ignore_errors=True)
    if not fiches:
        return
    ok, noms, membres = particules_textures(oar, tex, dos), {}, {scan["sons"][a][0]: a for a in sers}
    if membres:
        with tarfile.open(str(oar), "r:*") as t:
            for m in t:
                a = membres.get(m.name)
                if a and m.isfile():
                    dos.mkdir(parents=True, exist_ok=True)
                    noms[a] = a + (".wav" if m.name.endswith(".wav") else ".ogg")
                    (dos / noms[a]).write_bytes(t.extractfile(m).read())
    for f in fiches:
        e = f.get("particles")
        if isinstance(e, dict) and e["texture"] and e["texture"][:-4] not in ok:
            e["texture"] = None
        if "sound" in f:
            f["sound"]["file"] = noms.get(f["sound"]["file"], "")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"version": %d, "generator": %s, "frame": "gltf", "effects": [\n' % (FX_FORMAT, json.dumps("oar2glb " + VERSION)) + ",\n".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in fiches) + "\n]}\n")
    print(_tr("py.oar2glb.fx_ecrits", len(racines), out.name, sum("particles" in f for f in fiches), sum("sound" in f for f in fiches), sum(not f["on"] for f in fiches)))


# ---------- 4. hors région ----------
def drop_far(g, vmax, size):
    # hors région : à plus de COTE mètres du bord en horizontal, ou de --max en hauteur. 1.16.15 : avant, 10 m et 600 m : plates-formes en altitude, décors d'horizon et
    # une grande partie des anciennes méga-régions manquaient. Rend (retirés, gardés à côté, gardés en altitude)
    n, loins = 0, {1: [], 2: []}

    def juge(i, p):
        nonlocal n
        if not dans_region(p[0], -p[2], p[1], size, vmax):
            print(_tr("py.oar2glb.hors_region_node_0_1_a", i, g['nodes'][i].get('name', '?'), [round(c, 1) for c in p]))
            n += 1
            return False
        if not dans_region(p[0], -p[2], p[1], size, HAUT, BORD):
            loins[2 if abs(p[1]) > HAUT else 1].append(i)
        return True

    for sc in g.get("scenes", []):
        sc["nodes"] = [i for i in sc.get("nodes", []) if g["nodes"][i].get("extras", {}).get("terrain") or juge(i, node_pos(g["nodes"][i]))]      # patches de terrain : jamais retirés
    # 1.15.117 : une partie de lien (noeud enfant) peut avoir une position aberrante dans l'OAR (9.8e31 m, Green Valley) : seules les
    # racines etaient controlees, l'emprise de la region devenait immense et la page ne montrait rien. Meme regle, en position monde ;
    # la partie part avec ses propres enfants (sous-arbre), le reste de l'objet reste ; les patches de terrain ne sont jamais retires.
    tree, vus = Tree(g), set()
    pile = [i for sc in g.get("scenes", []) for i in sc["nodes"]]
    while pile:
        i = pile.pop()
        if i in vus:
            continue
        vus.add(i)
        nd = g["nodes"][i]
        if not nd.get("children"):
            continue
        garde = []
        for c in nd["children"]:
            w = tree.world(c)
            if g["nodes"][c].get("extras", {}).get("terrain") or juge(c, (w[12], w[13], w[14])):
                garde.append(c)
                pile.append(c)
        nd["children"] = garde
    # une ancienne méga-région : une bonne part des objets est loin du bord annoncé. Rien n'est marqué à côté, ces objets comptent dans le centre et le cadrage
    racines = {i for sc in g.get("scenes", []) for i in sc["nodes"]}
    vrai = [i for i in loins[1] if i in racines and not dans_region(node_pos(g["nodes"][i])[0], -node_pos(g["nodes"][i])[2], 0, size, vmax, 100.0)]
    grande = len(vrai) * 10 > len(racines)
    for k in (1, 2):
        for i in loins[k]:
            if k == 2 or not grande:
                g["nodes"][i].setdefault("extras", {})["far"] = k
    if loins[1] or loins[2]:
        print(_tr("py.oar2glb.gardes_loin", len(loins[1]), len(loins[2])))
    pts = [node_pos(g["nodes"][i]) for sc in g.get("scenes", []) for i in sc["nodes"]]
    if pts:
        lo = [round(min(p[k] for p in pts), 1) for k in range(3)]
        hi = [round(max(p[k] for p in pts), 1) for k in range(3)]
        print(_tr("py.oar2glb.etendue_0_objets_de_1_a", len(pts), lo, hi))
    return n


# ---------- 5. GLB ----------
GREY_PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNoAAAAggCBd81ytgAAAABJRU5ErkJggg==")


def find_file(base, name):
    names = [name]
    # convoar écrit parfois le hash en signé et l'annonce en non signé 64 bits (18446744071783355852 = -1926195764)
    m = re.match(r"^(\d{19,20})(_.*)$", name)
    if m and int(m.group(1)) >= 2**63:
        v = int(m.group(1)) - 2**64
        names += [f"{v}{m.group(2)}", f"{v % 2**32}{m.group(2)}"]
    for n in names:
        if (base / n).exists():
            return base / n
    for n in names:
        for root in (base, base.parent):
            hit = next(root.rglob(n), None)
            if hit:
                return hit
    return None


def read_uri(uri, base, image=False):
    if uri.startswith("data:"):
        return base64.b64decode(uri.split(",", 1)[1])
    from urllib.parse import unquote
    name = unquote(uri)
    hit = find_file(base, name)
    if hit:
        if hit.name != Path(name).name or hit.parent != (base / name).parent:
            print(_tr("py.oar2glb.glb_0_1", name, hit.name))
        return hit.read_bytes()
    if image:
        MISSING.append(name)
        return GREY_PNG
    files = sorted(base.rglob("*"))
    bufs = [x for x in files if x.suffix.lower() == ".buf"]
    sys.exit(_tr("py.oar2glb.erreur_0_introuvable_annonce_par_le", name, base, len(files), len(bufs))
             + ", ".join(f"{x.name} ({x.stat().st_size} o)" for x in bufs[:10])
             + _tr("py.oar2glb.espace_libre_sur_0_1_1f", base.anchor, shutil.disk_usage(base).free / 2**30))


MISSING = []


def report_missing(base, total):
    if not MISSING:
        return
    from collections import Counter
    files = [f for f in Path(base).rglob("*") if f.is_file()]
    ext = Counter(f.suffix.lower() for f in files)
    print(_tr("py.oar2glb.glb_0_texture_s_absente_s", len(MISSING), total) + ", ".join(MISSING[:3]))
    print(_tr("py.oar2glb.glb_0_contient_1_fichier_s", base, len(files)) + ", ".join(f"{k or _tr('py.oar2glb.sans_extension')} {v}" for k, v in ext.most_common(8)))
    print(_tr("py.oar2glb.glb_fichiers_images_presents_exemples") + ", ".join(f.name for f in files if f.suffix.lower() in (".jpg", ".png"))[:300])


def pad4(b, fill=b"\x00"):
    return b + fill * ((4 - len(b) % 4) % 4)


def pack_glb(g, base, out, tex=None):
    # tex : (côté maximal en pixels ou 0, qualité JPEG ou None) pour réduire et/ou recompresser les textures ordinaires (--tex-size, --tex-quality), ou None
    blob, offs = bytearray(), []
    for b in g.get("buffers", []):
        offs.append(len(blob))
        blob += pad4(read_uri(b["uri"], base))
    for bv in g.get("bufferViews", []):
        bv["byteOffset"] = bv.get("byteOffset", 0) + offs[bv.get("buffer", 0)]
        bv["buffer"] = 0
    g.setdefault("bufferViews", [])
    for img in g.get("images", []):
        if "uri" not in img:
            continue
        data = read_uri(img["uri"], base, image=True)
        TEX_STATS["total"] += 1
        cote = taille_image(lambda p, k, d=data: d[p:p + k], len(data))
        TEX_TAILLES.append((max(cote) if cote else None, len(data)))
        if tex:
            avant = len(data)
            data, reduite = tex_reduire(data, tex[0], tex[1])
            if reduite:
                TEX_STATS["reduites"] += 1
                TEX_STATS["avant"] += avant
                TEX_STATS["apres"] += len(data)
        img["mimeType"] = "image/png" if data[:4] == b"\x89PNG" else "image/jpeg"
        g["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
        img["bufferView"] = len(g["bufferViews"]) - 1
        del img["uri"]
        blob += pad4(data)
    g["buffers"] = [{"byteLength": len(blob)}]
    js = pad4(json.dumps(g, separators=(",", ":")).encode("utf-8"), b" ")
    total = 12 + 8 + len(js) + 8 + len(blob)
    with open(out, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js)
        f.write(struct.pack("<I4s", len(blob), b"BIN\x00") + blob)
    return total


# ---------- 6. terrain complet (régions de plus de 256 m) ----------
# convoar ne produit qu'un morceau de terrain sur les grandes régions : on le remplace par des carrés (patches)
# construits depuis la carte de hauteurs de l'OAR (terrains/*.r32, 1 échantillon par mètre).
TERRAIN_PATCH = 64            # côté d'un patch en mètres (--terrain-patch)
TERRAIN_COUVERT_MIN = 0.95    # le terrain de convoar est gardé s'il couvre au moins cette part de la carte
EAU_DEFAUT = 20.0             # WaterHeight par défaut d'OpenSim
LECTURE = 8 * 1024 * 1024     # taille des lectures du GLB en mode --terrain-only
PENTE_ROCHE = (32.0, 38.0)    # degrés : la roche apparaît à 32, pleine à 38 (environ 35)
# palette (rouge, vert, bleu) : documentée dans docs/fr/MANUEL.md § 3.3
SABLE_SEC, SABLE_HUMIDE = (214, 196, 142), (166, 150, 104)
HERBE_BASSE, HERBE_HAUTE, ROCHE = (98, 146, 66), (132, 140, 78), (122, 120, 116)


def mix(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return [a[k] + (b[k] - a[k]) * t for k in range(3)]


def couleur_terrain(h, pente, eau):
    # h : altitude (m), pente : degrés, eau : niveau d'eau (m) -> (r, v, b) entiers
    alt = h - eau
    if alt <= 0:
        c = list(SABLE_HUMIDE)                                           # sous l'eau : sable humide
    else:
        herbe = mix(HERBE_BASSE, HERBE_HAUTE, (alt - 4.0) / 76.0)        # dégradé léger de 4 m à 80 m au-dessus de l'eau
        c = mix(SABLE_SEC, herbe, (alt - 1.0) / 3.0)                     # sable jusqu'à 1 m, herbe à partir de 4 m
    c = mix(c, ROCHE, (pente - PENTE_ROCHE[0]) / (PENTE_ROCHE[1] - PENTE_ROCHE[0]))
    return int(c[0] + 0.5), int(c[1] + 0.5), int(c[2] + 0.5)


def terrain_patch_data(h, n, x0, y0, x1, y1, eau):
    # patch couvrant les échantillons x0..x1, y0..y1 (bornes comprises) ; repère glTF : X = x, hauteur = h, Z = -y.
    # Normales et pente par différences centrées sur TOUTE la carte : les bords partagés sont identiques des deux côtés.
    nx, ny = x1 - x0 + 1, y1 - y0 + 1
    pos, nor, col = [], [], bytearray()
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    for y in range(y0, y1 + 1):
        yl, yh = max(y - 1, 0), min(y + 1, n - 1)
        r0, rl, rh = y * n, yl * n, yh * n
        for x in range(x0, x1 + 1):
            xl, xh = max(x - 1, 0), min(x + 1, n - 1)
            v = h[r0 + x]
            hx = (h[r0 + xh] - h[r0 + xl]) / (xh - xl)
            hy = (h[rh + x] - h[rl + x]) / (yh - yl)
            g = math.sqrt(hx * hx + hy * hy)
            ln = math.sqrt(g * g + 1.0)
            pos += (x, v, -y)
            nor += (-hx / ln, 1.0 / ln, hy / ln)
            col += bytes(couleur_terrain(v, math.degrees(math.atan(g)), eau)) + b"\xff"
            if v < lo[1]:
                lo[1] = v
            if v > hi[1]:
                hi[1] = v
    lo[0], hi[0], lo[2], hi[2] = x0, x1, -y1, -y0
    idx = []
    for cy in range(ny - 1):
        for cx in range(nx - 1):
            a = cy * nx + cx
            b, c = a + 1, a + nx
            idx += (a, b, c, b, c + 1, c)            # triangles tournés vers le haut (+Y)
    return {"nv": nx * ny, "pos": struct.pack(f"<{len(pos)}f", *pos), "nor": struct.pack(f"<{len(nor)}f", *nor),
            "col": bytes(col), "idx": struct.pack(f"<{len(idx)}H", *idx), "ni": len(idx), "min": lo, "max": hi}


def terrain_donnees(terrain, eau, P):
    # tous les patches : tampon binaire + vues + accesseurs + meshes + nœuds, indices RELATIFS (voir terrain_ajouter)
    n, h = terrain
    blob, views, accs, meshes, nodes = bytearray(), [], [], [], []
    def vue(data, target):
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
        blob.extend(data)
        blob.extend(b"\x00" * ((4 - len(blob) % 4) % 4))
        return len(views) - 1
    nv = 0
    for j, y0 in enumerate(range(0, n - 1, P)):
        for i, x0 in enumerate(range(0, n - 1, P)):
            d = terrain_patch_data(h, n, x0, y0, min(x0 + P, n - 1), min(y0 + P, n - 1), eau)
            nv += d["nv"]
            a0 = len(accs)
            accs.append({"bufferView": vue(d["pos"], 34962), "componentType": 5126, "count": d["nv"], "type": "VEC3", "min": d["min"], "max": d["max"]})
            accs.append({"bufferView": vue(d["nor"], 34962), "componentType": 5126, "count": d["nv"], "type": "VEC3"})
            accs.append({"bufferView": vue(d["col"], 34962), "componentType": 5121, "normalized": True, "count": d["nv"], "type": "VEC4"})
            accs.append({"bufferView": vue(d["idx"], 34963), "componentType": 5123, "count": d["ni"], "type": "SCALAR"})
            nom = f"Terrain {i},{j}"
            meshes.append({"name": nom, "primitives": [{"attributes": {"POSITION": a0, "NORMAL": a0 + 1, "COLOR_0": a0 + 2},
                                                        "indices": a0 + 3, "material": 0, "mode": 4}]})
            nodes.append({"name": nom, "mesh": len(meshes) - 1, "extras": {"terrain": True}})
    return {"blob": blob, "views": views, "accessors": accs, "meshes": meshes, "nodes": nodes, "vertices": nv}


def terrain_ajouter(g, td, buffer_index, base):
    # ajoute les patches au glTF : tampon n° buffer_index, données placées à partir de l'octet base ; retourne les nœuds ajoutés
    g.setdefault("materials", []).append({"name": "terrain", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1},
                                          "doubleSided": False})
    mat = len(g["materials"]) - 1
    vo, ao, mo = len(g.setdefault("bufferViews", [])), len(g.setdefault("accessors", [])), len(g.setdefault("meshes", []))
    for v in td["views"]:
        g["bufferViews"].append({**v, "buffer": buffer_index, "byteOffset": v["byteOffset"] + base})
    for a in td["accessors"]:
        g["accessors"].append({**a, "bufferView": a["bufferView"] + vo})
    for m in td["meshes"]:
        pr = m["primitives"][0]
        g["meshes"].append({"name": m["name"], "primitives": [{**pr, "attributes": {k: v + ao for k, v in pr["attributes"].items()},
                                                               "indices": pr["indices"] + ao, "material": mat}]})
    first = len(g.setdefault("nodes", []))
    for nd in td["nodes"]:
        g["nodes"].append({**nd, "mesh": nd["mesh"] + mo})
    if not g.get("scenes"):
        g["scenes"] = [{"nodes": []}]
    g["scenes"][g.get("scene", 0)].setdefault("nodes", []).extend(range(first, len(g["nodes"])))
    return list(range(first, len(g["nodes"])))


def terrain_boite(g, tree, i):
    # boîte monde (glTF) du mesh du nœud i d'après les min/max de ses accesseurs POSITION ; None si inconnue
    pts = []
    for pr in g["meshes"][g["nodes"][i]["mesh"]].get("primitives", []):
        a = g["accessors"][pr["attributes"]["POSITION"]]
        if "min" not in a or "max" not in a:
            return None
        pts += [(x, y, z) for x in (a["min"][0], a["max"][0]) for y in (a["min"][1], a["max"][1]) for z in (a["min"][2], a["max"][2])]
    if not pts:
        return None
    w = tree.world(i)
    pw = [[w[r] * p[0] + w[4 + r] * p[1] + w[8 + r] * p[2] + w[12 + r] for r in range(3)] for p in pts]
    return [min(q[k] for q in pw) for k in range(3)], [max(q[k] for q in pw) for k in range(3)]


def terrain_decision(g, terrain, mode):
    # (action, nœuds convoar à retirer, message) ; action : "ajouter" ou "rien", mots fixes comparés par l'appelant, jamais traduits (1.15.292)
    n = terrain[0]
    if any(x.get("name", "").startswith("Terrain ") and x.get("extras", {}).get("terrain") for x in g.get("nodes", [])):
        return "rien", [], _tr("py.oar2glb.les_patches_de_terrain_sont_deja")
    tree = Tree(g)
    anciens = [i for i, x in enumerate(g.get("nodes", [])) if x.get("name") == "Terrain" and "mesh" in x]
    if mode == "yes":
        return "ajouter", anciens, _tr("py.oar2glb.force_terrain_oui")
    if not anciens:
        return "rien", [], _tr("py.oar2glb.pas_de_nud_terrain_de_convoar")
    surf, couvert = (n - 1.0) ** 2, 0.0
    for i in anciens:
        b = terrain_boite(g, tree, i)
        if b is None:
            return "rien", [], _tr("py.oar2glb.nud_terrain_sans_min_max_d")
        (x0, _, z0), (x1, _, z1) = b
        couvert += max(0.0, min(x1, n - 1.0) - max(x0, 0.0)) * max(0.0, min(z1, 0.0) - max(z0, -(n - 1.0)))
    part = couvert / surf
    if part >= TERRAIN_COUVERT_MIN:
        return "rien", [], _tr("py.oar2glb.terrain_de_convoar_complet_couvre_0", part * 100)
    return "ajouter", anciens, _tr("py.oar2glb.terrain_de_convoar_incomplet_couvre_0", part * 100)


def terrain_eau(scan):
    w = scan.get("water")
    return (w[0], _tr("py.oar2glb.lu_dans") + w[1]) if w else (EAU_DEFAUT, _tr("py.oar2glb.defaut_d_opensim_aucun_waterheight_dans"))


def terrain_resume(terrain, scan, P, td, t0):
    n = terrain[0]
    eau = terrain_eau(scan)
    print(_tr("py.oar2glb.terrain_carte_0_x_1_echantillons", n, n, eau[0], eau[1], len(td['nodes']), P, td['vertices'], len(td['blob']) / 1048576, time.time() - t0))


def terrain_prepare(scan, mode):
    # contrôles communs ; retourne la carte ou None (message déjà écrit)
    if mode == "no":
        print(_tr("py.oar2glb.terrain_desactive_terrain_non"))
        return None
    t = scan.get("terrain")
    if not t or t[0] < 2:
        print(_tr("py.oar2glb.terrain_cet_oar_n_a_pas"))
        return None
    if t[0] != scan["size"][0] or t[0] != scan["size"][1]:
        print(_tr("py.oar2glb.terrain_attention_carte_de_0_x", t[0], t[0], scan['size'][0], scan['size'][1]))
    return t


def terrain_pipeline(g, scan, mode, P):
    # chaîne convoar : remplace le terrain incomplet ; les données vont dans un nouveau tampon (data: URI, lu par pack_glb)
    t0 = time.time()
    terrain = terrain_prepare(scan, mode)
    if not terrain:
        return
    action, anciens, msg = terrain_decision(g, terrain, mode)
    print(_tr("py.oar2glb.terrain_0", msg))
    if action == "rien":
        return
    td = terrain_donnees(terrain, terrain_eau(scan)[0], P)
    for i in anciens:
        remove_node(g, i)
    bi = len(g.setdefault("buffers", []))
    terrain_ajouter(g, td, bi, 0)
    g["buffers"].append({"byteLength": len(td["blob"]), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(td["blob"])).decode()})
    terrain_resume(terrain, scan, P, td, t0)
    if anciens:
        print(_tr("py.oar2glb.terrain_0_nud_s_terrain_de", len(anciens)))


def terrain_doublon(g):
    # 1.11.11 : quand les patches "Terrain i,j" sont la, un noeud "Terrain" de convoar qui a encore son maillage se superpose a eux
    # au meme niveau (sol raye : sable et herbe se disputent l'ecran) ; on retire ce maillage, comme terrain_pipeline le fait d'habitude
    if not any(str(x.get("name", "")).startswith("Terrain ") and x.get("extras", {}).get("terrain") for x in g.get("nodes", [])):
        return
    restes = [i for i, x in enumerate(g.get("nodes", [])) if x.get("name") == "Terrain" and "mesh" in x]
    for i in restes:
        remove_node(g, i)
    if restes:
        print(_tr("py.oar2glb.terrain_0_doublon_maillage", len(restes)))


def terrain_seul(glb, scan, out, mode, P, chunk=LECTURE):
    """Ajoute les patches à un GLB existant sans le charger : en-tête JSON réécrit, chunk binaire recopié par morceaux,
    nouveaux tampons ajoutés à la fin. Retourne un dict de mesures, ou None si rien n'est écrit."""
    t0 = time.time()
    terrain = terrain_prepare(scan, mode)
    if not terrain:
        return None
    mesures = {"lu": 0, "lecture_max": 0}
    with open(glb, "rb") as f:
        def lire(k):
            d = f.read(k)
            mesures["lu"] += len(d)
            mesures["lecture_max"] = max(mesures["lecture_max"], len(d))
            return d
        taille = os.fstat(f.fileno()).st_size
        mag, ver, _ = struct.unpack("<4sII", lire(12))
        if mag != b"glTF" or ver != 2:
            sys.exit(_tr("py.oar2glb.erreur_0_n_est_pas_un_2", glb))
        chunks, pos = [], 12
        while pos + 8 <= taille:
            f.seek(pos)
            ln, kind = struct.unpack("<I4s", lire(8))
            chunks.append((kind, pos + 8, ln))
            pos += 8 + ln + (-ln % 4)
        if not chunks or chunks[0][0] != b"JSON":
            sys.exit(_tr("py.oar2glb.erreur_0_le_premier_chunk_n", glb))
        f.seek(chunks[0][1])
        g = json.loads(lire(chunks[0][2]).decode("utf-8"))
        binc = next((c for c in chunks if c[0] == b"BIN\x00"), None)
        autres = [c for c in chunks[1:] if c is not binc]
        action, anciens, msg = terrain_decision(g, terrain, mode)
        print(_tr("py.oar2glb.terrain_0", msg))
        if action == "rien":
            return None
        td = terrain_donnees(terrain, terrain_eau(scan)[0], P)
        for i in anciens:
            remove_node(g, i)
        bin_len = binc[2] if binc else 0
        base = bin_len + (-bin_len % 4)
        if binc and (not g.get("buffers") or "uri" in g["buffers"][0]):
            sys.exit(_tr("py.oar2glb.erreur_0_le_tampon_0_n", glb))
        if not g.get("buffers"):
            g["buffers"] = [{"byteLength": 0}]
        terrain_ajouter(g, td, 0, base)
        bin_total = base + len(td["blob"])
        g["buffers"][0]["byteLength"] = bin_total
        js = pad4(json.dumps(g, separators=(",", ":")).encode("utf-8"), b" ")
        total = 12 + 8 + len(js) + 8 + bin_total + sum(8 + c[2] + (-c[2] % 4) for c in autres)
        part = Path(str(out) + ".part")
        try:
            with open(part, "wb") as o:
                o.write(struct.pack("<4sII", b"glTF", 2, total))
                o.write(struct.pack("<I4s", len(js), b"JSON") + js)
                o.write(struct.pack("<I4s", bin_total, b"BIN\x00"))
                def copier(debut, longueur):
                    f.seek(debut)
                    while longueur > 0:
                        d = lire(min(chunk, longueur))
                        if not d:
                            sys.exit(_tr("py.oar2glb.erreur_0_tronque", glb))
                        o.write(d)
                        longueur -= len(d)
                if binc:
                    copier(binc[1], bin_len)
                o.write(b"\x00" * (base - bin_len))
                o.write(bytes(td["blob"]))
                for kind, debut, ln in autres:
                    o.write(struct.pack("<I4s", ln, kind))
                    copier(debut, ln)
                    o.write(b"\x00" * (-ln % 4))
            os.replace(part, out)
        finally:
            part.unlink(missing_ok=True)
    terrain_resume(terrain, scan, P, td, t0)
    print(_tr("py.oar2glb.terrain_0_nud_s_terrain_retire", len(anciens), mesures['lu'] / 1048576, chunk // 1024))
    mesures.update(patches=len(td["nodes"]), sommets=td["vertices"], ajoutes=len(td["blob"]), retires=len(anciens))
    return mesures


def images_pbr(g):
    # indices des images des matériaux PBR (pbr-...) : --pbr-size les règle ; --tex-size, --tex-quality et --tex-only n'y touchent pas.
    # À garder identique à la lecture de tableau_textures() dans glb-stats.py.
    texs = g.get("textures", [])
    res = set()
    for m in g.get("materials", []):
        if str(m.get("name", "")).startswith("pbr-"):
            pm = m.get("pbrMetallicRoughness") or {}
            for r in (pm.get("baseColorTexture"), pm.get("metallicRoughnessTexture"), m.get("normalTexture"), m.get("occlusionTexture"), m.get("emissiveTexture")):
                ti = r.get("index") if isinstance(r, dict) else None
                if isinstance(ti, int) and 0 <= ti < len(texs) and isinstance(texs[ti].get("source"), int):
                    res.add(texs[ti]["source"])
    return res


def tex_seul(glb, out, taille, qualite, chunk=LECTURE):
    """Applique --tex-size (taille) et/ou --tex-quality (qualite) aux textures ordinaires d'un GLB déjà fait, sans le charger en entier :
    chaque image est lue puis réduite, le JSON est réécrit, les autres données binaires sont recopiées par morceaux. Le GLB d'origine n'est jamais
    modifié. Rend un dict de mesures, ou None si rien n'est écrit."""
    t0 = time.time()
    with open(glb, "rb") as f:
        total_fichier = os.fstat(f.fileno()).st_size
        mag, ver, _ = struct.unpack("<4sII", f.read(12))
        if mag != b"glTF" or ver != 2:
            sys.exit(_tr("py.oar2glb.erreur_0_n_est_pas_un_2", glb))
        chunks, pos = [], 12
        while pos + 8 <= total_fichier:
            f.seek(pos)
            ln, kind = struct.unpack("<I4s", f.read(8))
            chunks.append((kind, pos + 8, ln))
            pos += 8 + ln + (-ln % 4)
        if not chunks or chunks[0][0] != b"JSON":
            sys.exit(_tr("py.oar2glb.erreur_0_le_premier_chunk_n", glb))
        f.seek(chunks[0][1])
        g = json.loads(f.read(chunks[0][2]).decode("utf-8"))
        binc = next((c for c in chunks if c[0] == b"BIN\x00"), None)
        autres = [c for c in chunks[1:] if c is not binc]
        if binc is None or not g.get("buffers") or "uri" in g["buffers"][0]:
            sys.exit(_tr("py.oar2glb.erreur_0_le_tampon_0_n", glb))
        vues = g.get("bufferViews", [])
        pbr = images_pbr(g)
        par_vue = {}                                   # vue -> indices des images qui l'utilisent (seules les vues du tampon 0)
        for i, im in enumerate(g.get("images", [])):
            bv = im.get("bufferView")
            if isinstance(bv, int) and 0 <= bv < len(vues) and vues[bv].get("buffer", 0) == 0:
                par_vue.setdefault(bv, []).append(i)
        spool = tempfile.SpooledTemporaryFile(max_size=256 * 1048576)      # octets des images modifiées (en mémoire jusqu'à 256 Mo, puis sur disque)
        nouveaux = {}                                  # vue -> (position dans spool, longueur, type MIME)
        tailles = []                                   # (plus grand côté ou None, octets) d'origine des textures ordinaires
        avant = apres = 0
        pas = max(1, len(par_vue) // 10)
        for k, (bv, idxs) in enumerate(sorted(par_vue.items()), 1):
            if any(i in pbr for i in idxs):
                continue
            v = vues[bv]
            ln = v.get("byteLength", 0)
            f.seek(binc[1] + v.get("byteOffset", 0))
            data = f.read(ln)
            if len(data) < ln:
                sys.exit(_tr("py.oar2glb.erreur_0_tronque", glb))
            cote = taille_image(lambda p, n, d=data: d[p:p + n], len(data))
            tailles.append((max(cote) if cote else None, ln))
            nd, change = tex_reduire(data, taille, qualite)
            if change:
                nouveaux[bv] = (spool.tell(), len(nd), "image/png" if nd[:4] == b"\x89PNG" else "image/jpeg")
                spool.write(nd)
                avant += ln
                apres += len(nd)
            if len(par_vue) > 200 and k % pas == 0:
                print(_tr("py.oar2glb.tex_seul_progres", k, len(par_vue)), flush=True)
        for ligne_tex in tex_tableau(tailles):
            print(ligne_tex)
        if not nouveaux:
            spool.close()
            return None
        # nouvelle disposition des données binaires : chaque vue du tampon 0 (et chaque zone EXT_meshopt_compression du tampon 0), alignée sur 4 octets
        zones = []                                     # (dict portant byteOffset/byteLength, vue d'origine ou None, ancien décalage, ancienne longueur)
        for i, v in enumerate(vues):
            if v.get("buffer", 0) == 0:
                zones.append((v, i, v.get("byteOffset", 0), v.get("byteLength", 0)))
            ext = (v.get("extensions") or {}).get("EXT_meshopt_compression")
            if isinstance(ext, dict) and ext.get("buffer", 0) == 0:
                zones.append((ext, None, ext.get("byteOffset", 0), ext.get("byteLength", 0)))
        plan, base = [], 0
        for d, i, ancien, ln in zones:
            base += -base % 4
            nl = nouveaux[i][1] if i in nouveaux else ln
            plan.append((d, i, ancien, ln, base, nl))
            base += nl
        bin_total = base + (-base % 4)
        for d, i, ancien, ln, nouveau, nl in plan:
            d["byteOffset"], d["byteLength"] = nouveau, nl
        for bv, (_, _, mime) in nouveaux.items():
            for i in par_vue[bv]:
                g["images"][i]["mimeType"] = mime
        g["buffers"][0]["byteLength"] = bin_total
        js = pad4(json.dumps(g, separators=(",", ":")).encode("utf-8"), b" ")
        total = 12 + 8 + len(js) + 8 + bin_total + sum(8 + c[2] + (-c[2] % 4) for c in autres)
        part = Path(str(out) + ".part")
        try:
            with open(part, "wb") as o:
                o.write(struct.pack("<4sII", b"glTF", 2, total))
                o.write(struct.pack("<I4s", len(js), b"JSON") + js)
                o.write(struct.pack("<I4s", bin_total, b"BIN\x00"))
                ecrit = 0

                def copier(src, debut, longueur):
                    src.seek(debut)
                    while longueur > 0:
                        d = src.read(min(chunk, longueur))
                        if not d:
                            sys.exit(_tr("py.oar2glb.erreur_0_tronque", glb))
                        o.write(d)
                        longueur -= len(d)
                for d, i, ancien, ln, nouveau, nl in plan:
                    o.write(b"\x00" * (nouveau - ecrit))
                    if i is not None and i in nouveaux:
                        copier(spool, nouveaux[i][0], nl)
                    else:
                        copier(f, binc[1] + ancien, ln)
                    ecrit = nouveau + nl
                o.write(b"\x00" * (bin_total - ecrit))
                for kind, debut, ln in autres:
                    o.write(struct.pack("<I4s", ln, kind))
                    copier(f, debut, ln)
                    o.write(b"\x00" * (-ln % 4))
            os.replace(part, out)
        finally:
            part.unlink(missing_ok=True)
            spool.close()
    mesures = {"images": len(tailles), "modifiees": len(nouveaux), "avant": avant, "apres": apres, "glb_avant": total_fichier, "glb_apres": os.path.getsize(out), "secondes": time.time() - t0}
    print(_tr("py.oar2glb.tex_seul_bilan", len(nouveaux), len(tailles), avant / 1048576, apres / 1048576, total_fichier / 1048576, mesures["glb_apres"] / 1048576, mesures["secondes"]))
    return mesures


def main():
    ap = argparse.ArgumentParser(description=_tr("py.oar2glb.desc", VERSION), epilog=_tr("py.oar2glb.epilog"), formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"oar2glb {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("oar", nargs="?", help=_tr("py.oar2glb.help.oar"))
    ap.add_argument("--reencode", action="store_true", help=_tr("py.oar2glb.reencoder_les_textures_j2k_avant_convoar"))
    ap.add_argument("--max", type=float, default=10000.0, help=_tr("py.oar2glb.hauteur_max_m_d_un_objet"))
    ap.add_argument("--convoar", help=_tr("py.oar2glb.help.convoar"))
    ap.add_argument("--check-convoar", action="store_true", help=_tr("py.oar2glb.help.check_convoar"))   # traité avant le journal (bas du fichier)
    ap.add_argument("--keep", action="store_true", help=_tr("py.oar2glb.garder_les_fichiers_intermediaires"))
    ap.add_argument("--keep-invisible", action="store_true", help=_tr("py.oar2glb.garder_les_prims_entierement_transparents_re"))
    ap.add_argument("--markers", dest="reperes", action="store_true", help=_tr("py.oar2glb.ajouter_un_mat_rouge_de_15"))
    ap.add_argument("--no-pbr", dest="sans_pbr", action="store_true", help=_tr("py.oar2glb.help.no_pbr"))
    ap.add_argument("--no-plant-snap", dest="sans_plantes", action="store_true", help=_tr("py.oar2glb.help.no_plant_snap"))
    ap.add_argument("--no-anim-frame", dest="sans_anim", action="store_true", help=_tr("py.oar2glb.help.no_anim_frame"))
    ap.add_argument("--anim-play", dest="anim_jouer", action="store_true", help=_tr("py.oar2glb.help.anim_play"))
    ap.add_argument("--no-sounds", dest="sans_sons", action="store_true", help=_tr("py.oar2glb.help.no_sounds"))   # 1.15.231
    ap.add_argument("--no-particles", dest="sans_particules", action="store_true", help=_tr("py.oar2glb.help.no_particles"))   # 1.15.240
    ap.add_argument("--no-spin", dest="sans_rotation", action="store_true", help=_tr("py.oar2glb.help.no_spin"))   # 1.15.238
    ap.add_argument("--pbr-size", type=int, default=PBR_TEX_MAX, metavar="N", help=_tr("py.oar2glb.help.pbr_size", PBR_TEX_MAX))
    ap.add_argument("--tex-size", type=int, default=0, metavar="N", help=_tr("py.oar2glb.help.tex_size"))
    ap.add_argument("--copyright", metavar="TEXT", default="", help=_tr("py.oar2glb.help.copyright"))   # 1.14.8 : asset.copyright
    ap.add_argument("--tex-quality", type=int, default=None, metavar="Q", help=_tr("py.oar2glb.help.tex_quality", TEX_QUALITE))
    ap.add_argument("--diag", action="store_true", help=_tr("py.oar2glb.ne_rien_modifier_lister_les_objets"))
    ap.add_argument("--glb", help=_tr("py.oar2glb.avec_diag_glb_ou_gltf_a"))
    ap.add_argument("--nopause", action="store_true", help=_tr("py.oar2glb.ne_pas_attendre_entree_a_la"))
    ap.add_argument("--terrain", type=lambda v: {"oui": "yes", "non": "no"}.get(v, v), choices=("auto", "yes", "no"), default="auto",
                    help=_tr("py.oar2glb.terrain_complet_depuis_la_carte_de"))
    ap.add_argument("--terrain-patch", type=int, default=TERRAIN_PATCH, help=_tr("py.oar2glb.cote_d_un_patch_de_terrain", TERRAIN_PATCH))
    ap.add_argument("--terrain-only", dest="terrain_seul", metavar="GLB", help=_tr("py.oar2glb.ne_pas_lancer_convoar_ajouter_le"))
    ap.add_argument("--output", metavar="OUTPUT", dest="sortie", help=_tr("py.oar2glb.avec_terrain_seul_fichier_glb_de"))
    ap.add_argument("--tex-only", dest="tex_seul", metavar="GLB", help=_tr("py.oar2glb.help.tex_only"))
    ap.add_argument("--lights-only", dest="lum_seul", action="store_true", help=_tr("py.oar2glb.help.lights_only"))   # 1.15.90
    ap.add_argument("--doors-only", dest="portes_seul", action="store_true", help=_tr("py.oar2glb.help.doors_only"))   # 1.15.272
    ap.add_argument("--teleports-only", dest="tp_seul", action="store_true", help=_tr("py.oar2glb.help.teleports_only"))   # 1.16.25
    ap.add_argument("--vehicles-only", dest="veh_seul", action="store_true", help=_tr("py.oar2glb.help.vehicles_only"))   # 1.16.30
    ap.add_argument("--slides-only", dest="img_seul", action="store_true", help=_tr("py.oar2glb.help.slides_only"))   # 1.16.36
    ap.add_argument("--effects-only", dest="fx_seul", action="store_true", help=_tr("py.oar2glb.help.effects_only"))   # 1.16.41
    ap.add_argument("--sounds-only", dest="sons_seul", action="store_true", help=_tr("py.oar2glb.help.sounds_only"))   # 1.17.40
    ap.add_argument("--no-doors", dest="sans_portes", action="store_true", help=_tr("py.oar2glb.help.no_doors"))   # 1.15.272
    ap.add_argument("--particles-only", dest="ps_seul", action="store_true", help=_tr("py.oar2glb.help.particles_only"))   # 1.15.240
    a = ap.parse_args()
    a.convoar = a.convoar or default_convoar()
    if not 2 <= a.terrain_patch <= 255:
        sys.exit(_tr("py.oar2glb.erreur_terrain_patch_doit_etre_compris"))
    if a.tex_size and not 16 <= a.tex_size <= 8192:
        sys.exit(_tr("py.oar2glb.erreur_tex_size"))
    if a.tex_quality is not None and not 1 <= a.tex_quality <= 95:
        sys.exit(_tr("py.oar2glb.erreur_tex_quality"))

    if a.lum_seul and (a.tex_seul or a.terrain_seul or a.diag):   # 1.15.90
        sys.exit(_tr("py.oar2glb.erreur_lights_only_seul"))
    if a.ps_seul and (a.tex_seul or a.terrain_seul or a.diag):   # 1.15.240 : --particles-only, seul ou avec --lights-only
        sys.exit(_tr("py.oar2glb.erreur_particles_only_seul"))
    if a.portes_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul):   # 1.15.272
        sys.exit(_tr("py.oar2glb.erreur_doors_only_seul"))
    if a.tp_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul or a.portes_seul):   # 1.16.25
        sys.exit(_tr("py.oar2glb.erreur_teleports_only_seul"))
    if a.veh_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul or a.portes_seul or a.tp_seul):   # 1.16.30
        sys.exit(_tr("py.oar2glb.erreur_vehicles_only_seul"))
    if a.img_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul or a.portes_seul or a.tp_seul or a.veh_seul):   # 1.16.36
        sys.exit(_tr("py.oar2glb.erreur_slides_only_seul"))
    if a.fx_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul or a.portes_seul or a.tp_seul or a.veh_seul or a.img_seul):   # 1.16.41
        sys.exit(_tr("py.oar2glb.erreur_effects_only_seul"))
    if a.sons_seul and (a.tex_seul or a.terrain_seul or a.diag or a.lum_seul or a.ps_seul or a.portes_seul or a.tp_seul or a.veh_seul or a.img_seul or a.fx_seul or a.sans_sons):   # 1.17.40
        sys.exit(_tr("py.oar2glb.erreur_sounds_only_seul"))
    if a.lum_seul and a.ps_seul and a.sortie:
        sys.exit(_tr("py.oar2glb.erreur_ps_lights_output"))
    if a.tex_seul:
        if a.terrain_seul:
            sys.exit(_tr("py.oar2glb.erreur_tex_only_et_terrain_only"))
        if not (a.tex_size or a.tex_quality is not None):
            sys.exit(_tr("py.oar2glb.erreur_tex_only_sans_option"))
        if pbr_pillow() is None:
            sys.exit(_tr("py.oar2glb.erreur_tex_pillow"))
        glb = Path(a.tex_seul).resolve()
        if not glb.is_file():
            sys.exit(_tr("py.oar2glb.erreur_0_introuvable", glb))
        suffixe = ("-tex%d" % a.tex_size if a.tex_size else "") + ("-q%d" % a.tex_quality if a.tex_quality is not None else "")
        out = Path(a.sortie).resolve() if a.sortie else glb.with_name(glb.stem + suffixe + ".glb")
        if out == glb:
            sys.exit(_tr("py.oar2glb.erreur_la_sortie_ne_peut_pas"))
        r = tex_seul(glb, out, a.tex_size, a.tex_quality)
        print(f"[OK] {out}" if r else _tr("py.oar2glb.tex_seul_rien"))
        return
    if not a.oar:
        sys.exit(_tr("py.oar2glb.erreur_oar_obligatoire"))
    oar = Path(a.oar).resolve()
    if not oar.exists():
        sys.exit(_tr("py.oar2glb.erreur_0_introuvable", oar))
    if a.terrain_seul:
        glb = Path(a.terrain_seul).resolve()
        if not glb.is_file():
            sys.exit(_tr("py.oar2glb.erreur_0_introuvable", glb))
        out = Path(a.sortie).resolve() if a.sortie else glb.with_name(glb.stem + "-terrain.glb")
        if out == glb:
            sys.exit(_tr("py.oar2glb.erreur_la_sortie_ne_peut_pas"))
        r = terrain_seul(glb, oar_scan(oar, terrain_seul=True), out, a.terrain, a.terrain_patch)
        print(f"[OK] {out}" if r else _tr("py.oar2glb.terrain_aucun_fichier_ecrit"))
        return
    if a.portes_seul:      # 1.15.272 : seulement les portes (relecture de l'OAR, sans convoar ; le GLB n'est pas touche)
        scan = oar_scan(oar)
        portes_ecrire(scan, oar_info(scan)[0], a.max, Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".doors.json"), oar)
        return
    if a.tp_seul:      # 1.16.25 : seulement les panneaux de teleportation (relecture de l'OAR, sans convoar)
        scan = oar_scan(oar)
        teleports_ecrire(scan, oar_info(scan)[0], a.max, Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".teleports.json"))
        return
    if a.veh_seul:      # 1.16.30 : seulement les vehicules (relecture de l'OAR, sans convoar)
        scan = oar_scan(oar)
        vehicules_ecrire(scan, oar_info(scan)[0], a.max, Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".vehicles.json"), oar)
        return
    if a.img_seul:      # 1.16.36 : seulement les objets qui changent d'image (relecture de l'OAR, sans convoar)
        scan = oar_scan(oar)
        images_ecrire(scan, oar_info(scan)[0], a.max, Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".slides.json"), oar)
        return
    if a.fx_seul:      # 1.16.41 : seulement les feux, fumees et fontaines au clic (relecture de l'OAR, sans convoar)
        scan = oar_scan(oar)
        effets_ecrire(scan, oar_info(scan)[0], a.max, Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".effects.json"), oar)
        return
    if a.sons_seul:      # 1.17.40 : seulement les sons d'ambiance (relecture de l'OAR, sans convoar) ; les anciens fichiers sont retires d'abord
        scan = oar_scan(oar)
        f = Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".sounds.json")
        if f.exists():
            f.unlink()
        if f.suffix and f.with_suffix("").is_dir():
            shutil.rmtree(f.with_suffix(""))
        f.parent.mkdir(parents=True, exist_ok=True)
        sons_ecrire(oar, scan, *sons_sources(scan, oar_info(scan)[0], a.max), f, f.with_suffix(""))
        return
    if a.ps_seul and not a.lum_seul:
        # 1.15.240 : seulement les particules (relecture de l'OAR, sans convoar ; le GLB n'est pas touche) : X.particles.json et X.particles a cote de l'OAR
        scan = oar_scan(oar)
        ps_out = Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".particles.json")
        particules_message(particules_ecrire(scan, oar, oar_info(scan)[0], a.max, ps_out), ps_out)
        return
    if a.lum_seul:
        # 1.15.90 : seulement les lumieres (relecture de l'OAR, sans convoar ; le GLB n'est pas touche) : meme contenu que la conversion complete
        # (positions lues dans l'OAR, pas dans le GLB) ; aucune lumiere : l'ancien fichier est retire, comme a la conversion
        scan = oar_scan(oar)
        lum_out = Path(a.sortie).resolve() if a.sortie else oar.with_name(oar.stem + ".lights.json")
        lum = lumieres_json(scan, oar_info(scan)[0], a.max)
        if lum:
            lum_out.parent.mkdir(parents=True, exist_ok=True)
            with open(lum_out, "w", encoding="utf-8", newline="\n") as f:
                json.dump(lum, f, ensure_ascii=False, indent=1)
                f.write("\n")
            if lum["lights"]:
                print(_tr("py.oar2glb.lum_ecrites", len(lum["lights"]), sum(1 for e in lum["lights"] if "projector" in e), lum_out))
                if any(e.get("flicker") for e in lum["lights"]):
                    print(_tr("py.oar2glb.lum_flammes", sum(1 for e in lum["lights"] if e.get("flicker"))))   # 1.15.235
                if any(e.get("night") for e in lum["lights"]):
                    print(_tr("py.oar2glb.lum_nuit", sum(1 for e in lum["lights"] if e.get("night"))))   # 1.15.271
                if any("click" in e for e in lum["lights"]):
                    print(_tr("py.oar2glb.lum_clic", sum(1 for e in lum["lights"] if "click" in e)))   # 1.16.16
            if lum.get("bright"):
                print(_tr("py.oar2glb.lum_eclat", len(lum["bright"]), lum_out))   # 1.15.100
        else:
            if lum_out.exists():
                lum_out.unlink()
            print(_tr("py.oar2glb.lum_aucune", lum_out.name))
        if a.ps_seul:   # 1.15.240 : --lights-only --particles-only : les deux, a cote de l'OAR
            ps_out = oar.with_name(oar.stem + ".particles.json")
            particules_message(particules_ecrire(scan, oar, oar_info(scan)[0], a.max, ps_out), ps_out)
        return
    if a.diag:
        scan = oar_scan(oar)
        auto = sorted((oar.parent / (oar.stem + "-GLTF")).glob("*.gltf"), key=lambda q: q.stat().st_mtime)
        glb = Path(a.glb) if a.glb else (auto[-1] if auto else oar.with_suffix(".glb"))
        diag(scan, read_glb_json(glb) if glb.exists() else None, glb.name, glb.parent if glb.suffix.lower() == ".gltf" else None)
        diag_lumieres(scan)
        return
    if (a.tex_size or a.tex_quality is not None) and pbr_pillow() is None:
        sys.exit(_tr("py.oar2glb.erreur_tex_pillow"))
    if not Path(a.convoar).exists():
        sys.exit(_tr("py.oar2glb.erreur_convoar_introuvable_0_utilise_convoar", a.convoar, CONVOAR_URL))
    scan = oar_scan(oar)
    size, objs = oar_info(scan)
    size_region = size          # 1.15.81 : size est réutilisé plus bas pour la taille du GLB écrit
    snd_out, snd_dir = oar.with_name(oar.stem + ".sounds.json"), oar.with_name(oar.stem + ".sounds")   # 1.15.231 : sons d'ambiance, a cote du GLB
    if snd_out.exists():
        snd_out.unlink()   # pas d'anciens sons d'une conversion precedente
    shutil.rmtree(snd_dir, ignore_errors=True)
    sons = None if a.sans_sons else sons_sources(scan, size_region, a.max)   # avant repair : les boites de Grey y sont retirees du GLB
    src, tmp_oar = oar, None
    if a.reencode:
        tmp_oar = oar.with_name(oar.stem + "-reenc.oar")
        reencode_oar(oar, tmp_oar)
        src = tmp_oar
    out = oar.with_suffix(".glb")
    if out.exists():
        out.unlink()   # pas d'ancien GLB qui ferait croire à un succès si la suite échoue
    lum_out = oar.with_name(oar.stem + ".lights.json")      # 1.15.81 : lumières de l'OAR, à côté du GLB
    if lum_out.exists():
        lum_out.unlink()   # pas d'anciennes lumières d'une conversion précédente
    outdir = oar.parent / (oar.stem + "-GLTF")
    if outdir.exists():
        shutil.rmtree(outdir)

    run_convoar(a.convoar, src, outdir)
    for essai in range(1, MAX_RETRY + 1):
        time.sleep(3)                      # laisse finir les écritures de fichiers
        miss = missing_images(outdir)
        if not miss:
            break
        print(_tr("py.oar2glb.convoar_0_image_s_annoncee_s", len(miss), ', '.join(miss[:2]), essai, MAX_RETRY))
        old = outdir.with_name(outdir.name + f"-essai{essai}")
        shutil.rmtree(old, ignore_errors=True)
        outdir.rename(old)
        run_convoar(a.convoar, src, outdir)
        n_rec = 0
        for f in old.rglob("*"):
            if f.is_file() and f.suffix.lower() in (".jpg", ".png", ".gif", ".bmp"):
                dst = outdir / f.relative_to(old)
                if not dst.exists():
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, dst)
                    n_rec += 1
        print(_tr("py.oar2glb.convoar_0_image_s_recuperee_s", n_rec))
        if not a.keep:
            shutil.rmtree(old, ignore_errors=True)

    gltfs = sorted(outdir.glob("*.gltf"), key=lambda p: p.stat().st_mtime)
    if not gltfs:
        sys.exit(_tr("py.oar2glb.erreur_aucun_gltf_produit_dans_0", outdir))
    g = load_gltf(gltfs[-1])
    n = separer_partages(g)                  # 1.16.14 : avant toute correspondance avec les objets de l'OAR
    if n:
        print(_tr("py.oar2glb.partages", n))
    check(g)
    drop_empty_meshes(g)                     # 1.15.116 : meshes vides de convoar (glTF invalide sinon)
    if objs and any(not (0 <= o["pos"][0] <= 256 and 0 <= o["pos"][1] <= 256) for o in objs):
        fix_positions(g, objs)
    places = textes_places(g, scan)          # 1.15.263 : avant repair, qui retire les prims invisibles
    repair(g, outdir, scan, a.keep_invisible, a.reperes)
    flip_sculpt_v(g, outdir, scan, not a.sans_plantes)
    if not a.sans_anim:
        anim_frames(g, outdir, scan, oar, jouer=a.anim_jouer)      # 1.15.221 : planches de vignettes (flammes) : une seule vignette, a la taille d'origine
    if a.anim_jouer and not a.sans_anim:
        ac = anim_continue(g, scan)      # 1.15.241 : defilements, rotations, zooms de texture : extras.texAnim continu, la page les joue (comme les vignettes : --anim-play)
        if ac[0] or ac[2]:
            print(_tr("py.oar2glb.anim_cont", *ac))
    fan = fantomes_ecrire(g, scan)      # 1.15.241 : parties fantomes : extras.phantom, la page les traverse
    if any(fan):
        print(_tr("py.oar2glb.fantomes", *fan))
    si = sieges_ecrire(g, scan)      # 1.16.10 : places assises (llSitTarget) : extras.sits, la page y assoit l'avatar
    if any(si):
        print(_tr("py.oar2glb.sieges", *si))
    sou = souples_ecrire(g, scan)      # 1.15.259 : parties souples : extras.flexi (parametres de la visionneuse), la page les pliera
    if any(sou):
        print(_tr("py.oar2glb.souples", *sou))
    tx = textes_ecrire(g, scan, places, size, a.max)      # 1.15.263 : textes flottants (llSetText) : extras.texts, la page les affiche
    if any(tx):
        print(_tr("py.oar2glb.textes", *tx))
    kf = mouvements_ecrire(g, scan)      # 1.15.269 : mouvements programmes (llSetKeyframedMotion) : extras.kfm, la page les rejoue
    if any(kf):
        print(_tr("py.oar2glb.kfm_ecrits", *kf))
    if not a.sans_rotation:
        rot = rotations_ecrire(g, scan)      # 1.15.238 : rotations continues (AngularVelocity) : extras.spin des noeuds, la page les fait tourner
        if any(rot):
            print(_tr("py.oar2glb.rot_ecrites", *rot))
    if not a.sans_pbr:
        pbr_appliquer(g, scan, oar, a.pbr_size)
    n = drop_far(g, a.max, size)
    terrain_pipeline(g, scan, a.terrain, a.terrain_patch)      # après drop_far : les patches ne sont jamais retirés
    terrain_doublon(g)                       # 1.11.11 : jamais deux terrains superposes dans le GLB
    eau, origine = terrain_eau(scan)         # 1.10.26 : le niveau d'eau de l'OAR est inscrit dans le GLB (asset.extras) : les pages l'utilisent pour placer la mer
    g.setdefault("asset", {}).setdefault("extras", {}).update({"waterHeight": float(eau), "waterSource": "oar" if scan.get("water") else "default"})
    print(_tr("py.oar2glb.eau_inscrite", eau, origine))
    if not scan.get("water"):
        print(_tr("py.oar2glb.eau_attention_defaut"))
    if a.copyright.strip():      # 1.14.8 : mention de droits dans le GLB (champ asset.copyright de glTF)
        g.setdefault("asset", {})["copyright"] = a.copyright.strip()
    portes_out = oar.with_name(oar.stem + ".doors.json")      # 1.15.272 : portes, a cote du GLB
    if a.sans_portes:
        if portes_out.exists():
            portes_out.unlink()
    else:
        portes_ecrire(scan, size_region, a.max, portes_out, oar, g)      # 1.16.8 : avant l'ecriture du GLB, ou elles vont aussi
    teleports_ecrire(scan, size_region, a.max, oar.with_name(oar.stem + ".teleports.json"))      # 1.16.25 : panneaux de teleportation, a cote du GLB
    vehicules_ecrire(scan, size_region, a.max, oar.with_name(oar.stem + ".vehicles.json"), oar)      # 1.16.30 : vehicules, a cote du GLB
    images_ecrire(scan, size_region, a.max, oar.with_name(oar.stem + ".slides.json"), oar)      # 1.16.36 : objets qui changent d'image, a cote du GLB
    effets_ecrire(scan, size_region, a.max, oar.with_name(oar.stem + ".effects.json"), oar)      # 1.16.41 : feux, fumees et fontaines au clic, a cote du GLB
    tex = (a.tex_size, a.tex_quality) if (a.tex_size or a.tex_quality is not None) else None
    drop_empty_meshes(g)
    drop_empty_children(g)                   # 1.15.116 : jamais de liste children vide (glTF invalide)
    size = pack_glb(g, outdir, out, tex)
    for ligne_tex in tex_tableau(TEX_TAILLES):
        print(ligne_tex)
    if tex:
        n, tot, av, ap_ = TEX_STATS["reduites"], TEX_STATS["total"], TEX_STATS["avant"] / 1048576, TEX_STATS["apres"] / 1048576
        if a.tex_quality is None:
            print(_tr("py.oar2glb.tex_reduites", n, tot, a.tex_size, av, ap_, TEX_QUALITE))
        elif not a.tex_size:
            print(_tr("py.oar2glb.tex_recompressees", n, tot, a.tex_quality, av, ap_))
        else:
            print(_tr("py.oar2glb.tex_reduites_recompressees", n, tot, a.tex_size, a.tex_quality, av, ap_))
    report_missing(outdir, len(g.get("images", [])))
    lum = lumieres_json(scan, size_region, a.max)      # 1.15.81
    if lum:
        with open(lum_out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(lum, f, ensure_ascii=False, indent=1)
            f.write("\n")
        if lum["lights"]:
            print(_tr("py.oar2glb.lum_ecrites", len(lum["lights"]), sum(1 for e in lum["lights"] if "projector" in e), lum_out.name))
            if any(e.get("flicker") for e in lum["lights"]):
                print(_tr("py.oar2glb.lum_flammes", sum(1 for e in lum["lights"] if e.get("flicker"))))   # 1.15.235
            if any(e.get("night") for e in lum["lights"]):
                print(_tr("py.oar2glb.lum_nuit", sum(1 for e in lum["lights"] if e.get("night"))))   # 1.15.271
            if any("click" in e for e in lum["lights"]):
                print(_tr("py.oar2glb.lum_clic", sum(1 for e in lum["lights"] if "click" in e)))   # 1.16.16
        if lum.get("bright"):
            print(_tr("py.oar2glb.lum_eclat", len(lum["bright"]), lum_out.name))   # 1.15.100
    if sons is not None:
        sons_ecrire(oar, scan, sons[0], sons[1], snd_out, snd_dir)   # 1.15.231
    ps_out = oar.with_name(oar.stem + ".particles.json")      # 1.15.240 : particules, a cote du GLB
    if a.sans_particules:
        if ps_out.exists():
            ps_out.unlink()
        shutil.rmtree(oar.with_name(oar.stem + ".particles"), ignore_errors=True)
    else:
        particules_message(particules_ecrire(scan, oar, size_region, a.max, ps_out), ps_out.name)
    print(_tr("py.oar2glb.ok_0_1_1f_mo_2", out, size/1048576, len(g.get('meshes', [])), len(g.get('images', [])), n))
    if not a.keep:
        shutil.rmtree(outdir, ignore_errors=True)
        if tmp_oar:
            tmp_oar.unlink(missing_ok=True)


class Tee:
    # un flux absent (None) est ignoré : sous pythonw.exe (raccourcis du lanceur graphique) il n'y a pas de console, sys.__stdout__ vaut None
    def __init__(self, *s): self.s = [t for t in s if t is not None]
    def write(self, x):
        for t in self.s:
            t.write(x); t.flush()
    def flush(self):
        for t in self.s:
            t.flush()


# v43 : anciens noms d'options (avant la v43), toujours acceptés : remplacés avant la lecture de la ligne de commande
OLD_OPTIONS = {"--reperes": "--markers", "--terrain-seul": "--terrain-only", "--sortie": "--output"}


def old_options(argv):
    """Remplace les anciens noms d'options par les nouveaux (« --nom=valeur » compris)."""
    out = []
    for x in argv:
        k, eq, v = str(x).partition("=")
        out.append(OLD_OPTIONS.get(k, k) + eq + v if k.startswith("--") else x)
    return out


if __name__ == "__main__":
    sys.argv = old_options(sys.argv)
    if "--version" in sys.argv[1:]:      # ni journal ni pause « Entrée »
        print(_tr("py.oar2glb.oar2glb_0_2", version_tag()))
        sys.exit(0)
    if "--check-convoar" in sys.argv[1:] and not ({"-h", "--help"} & set(sys.argv[1:])):      # 1.15.82 : ni journal ni pause
        sys.exit(verifier_convoar(sys.argv[1:]))
    for _s in (sys.__stdout__, sys.__stderr__):      # sortie dans un tube ou un fichier (Windows, cp1252) : un caractere hors de la page de code est remplace, il n'arrete pas l'outil
        try:
            _s.reconfigure(errors="replace")
        except Exception:
            pass
    log = Path(__file__).resolve().with_name("oar2glb.diag.log" if "--diag" in sys.argv else "oar2glb.log")
    lf = open(log, "w", encoding="utf-8")
    sys.stdout, sys.stderr = Tee(sys.__stdout__, lf), Tee(sys.__stderr__, lf)
    print(_tr("py.oar2glb.oar2glb_0", version_tag()))
    print(_tr("py.oar2glb.args"), sys.argv[1:])
    code = 0
    try:
        main()
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code)
        code = e.code if isinstance(e.code, int) else 1
    except Exception:
        traceback.print_exc()
        code = 1
    print(_tr("py.oar2glb.log_0", log))
    if "--nopause" not in sys.argv and "--terrain-only" not in sys.argv and "--tex-only" not in sys.argv and "--help" not in sys.argv and "-h" not in sys.argv and sys.stdin and sys.stdin.isatty():      # pas de pause non plus après l'aide (--help)
        try:
            input(_tr("py.oar2glb.entree_pour_fermer"))
        except EOFError:        # sous Windows, NUL (entree vide d'un script ou d'un test) se dit « console » : pas de trace d'erreur (comme glb2tiles.py)
            pass
    sys.exit(code)
