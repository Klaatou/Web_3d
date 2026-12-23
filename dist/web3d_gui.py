#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""web3d_gui.py : lanceur graphique des outils Web_3d (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte).

Une liste pour choisir l'outil, une liste d'exemples d'usages de base (elle remplit les champs), puis une ligne par option, l'aide de l'option sous le curseur, la ligne de commande qui en résulte, un bouton pour lancer l'outil et sa sortie.
Les options sont lues dans l'outil lui-même (rien ne peut manquer, l'outil n'est pas modifié). Nécessite tkinter (livré avec Python sous Windows).
Tous les messages et l'aide : --lang fr|en|auto (python web3d_gui.py --help).
"""
import argparse, contextlib, copy, io, os, queue, re, runpy, subprocess, sys, tempfile, threading
from pathlib import Path

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden","py.gui.desc":"web3d_gui.py {0}: grafischer Starter der Web_3d-Werkzeuge (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte, glb-stats). Eine Liste zur Auswahl des Werkzeugs, eine Liste von Beispielen für die grundlegende Verwendung, die die Felder ausfüllt, eine Zeile pro Option, die Hilfe jeder Option, der resultierende Befehl, eine Schaltfläche zum Starten des Werkzeugs und seine Ausgabe. Die Optionen werden aus dem Werkzeug gelesen: es wird nicht verändert.","py.gui.epilog":"Beispiele:\n  python web3d_gui.py\n  python web3d_gui.py --tool oar2glb\n  python web3d_gui.py --shortcuts --dry-run\n  python web3d_gui.py --shortcuts\n  python web3d_gui.py --lang en\nErfordert tkinter. Die Pfade werden mit den Schaltflächen Datei… und Ordner… gewählt; die Hilfe der Option unter dem Cursor wird unten angezeigt. Die Liste Beispiele füllt die Felder mit einer grundlegenden Verwendung des Werkzeugs: ersetzen Sie die Beispielnamen durch Ihre eigenen.","py.gui.no_tk":"FEHLER: tkinter nicht gefunden. Unter Windows wird es mit Python installiert (Python bei Bedarf neu installieren); unter Linux das Paket python3-tk installieren.","py.gui.no_tool":"FEHLER: {0} nicht gefunden (gesucht neben diesem Skript, dann im Ordner dist). 'python build.py' ausführen oder web3d_gui.py neben {0} kopieren.","py.gui.read_error":"FEHLER: Optionen von {0} können nicht gelesen werden.","py.gui.title":"Web_3d: Starter ({0})","py.gui.tool":"Werkzeug:","py.gui.search":"Option suchen:","py.gui.count":"{0} Option(en) von {1} angezeigt","py.gui.help_title":"Hilfe zur Option:","py.gui.help_none":"Bewegen Sie die Maus über eine Option oder klicken Sie in ihr Feld: ihre Hilfe wird hier angezeigt.","py.gui.examples":"Beispiele:","py.gui.function":"Funktion:","py.gui.examples_pick":"(einen grundlegenden Verwendungszweck wählen: er füllt die Felder unten aus)","py.gui.example_loaded":"Beispiel geladen.","py.gui.example_hint":"Ersetzen Sie die Beispielnamen (Dateien, Adresse, Schlüssel) durch Ihre eigenen und klicken Sie dann auf Starten. Sie können die Felder vorher ändern.","py.gui.example_invalid":"Dieses Beispiel passt nicht zum installierten Werkzeug (unbekannte Option: {0}): verwenden Sie aktuelle Versionen des Werkzeugs und des Starters.","py.gui.ex.glb2html.1":"Einfache Webseite aus einer GLB","py.gui.ex.glb2html.2":"Eingestellte Seite: Ausgabedatei, Radius des Lochs, Wellen, Bildausschnitt","py.gui.ex.glb2html.3":"Region mit Besuchern: gemeinsame Hülle und Anwesenheitsserver","py.gui.ex.glb2html.4":"Eine bereits erzeugte Region aktualisieren (behält ihre Konfiguration und ihre Zonen)","py.gui.ex.glb2html.5":"Seite ohne Meer","py.gui.ex.glb2tiles.1":"Die GLB analysieren, ohne etwas zu schreiben (Messungen und geplante Aufteilung)","py.gui.ex.glb2tiles.2":"In Kacheln mit den Standardeinstellungen aufteilen","py.gui.ex.glb2tiles.3":"Mit einem Budget pro Kachel aufteilen (MB und Dreiecke)","py.gui.ex.glb2tiles.4":"Nur die Gesamtansicht neu erstellen","py.gui.ex.oar2glb.1":"Eine Region konvertieren (OAR zu GLB)","py.gui.ex.oar2glb.2":"Konvertieren und die Zwischendateien behalten","py.gui.ex.oar2glb.3":"Nur Diagnose: ändert nichts, startet convoar nicht","py.gui.ex.oar2glb.4":"Das vollständige Gelände zu einer vorhandenen GLB hinzufügen (ohne convoar)","py.gui.ex.oar2glb.5":"Eine Region mit PBR-Materialien konvertieren, PBR-Texturen von 256 px (leichtere GLB)","py.gui.ex.extraire_batiments.1":"Die Gruppen des OAR auflisten","py.gui.ex.extraire_batiments.2":"Nach Name filtern und auflisten, Gruppen mit mindestens 5 Teilen","py.gui.ex.extraire_batiments.3":"Eine Gruppe anhand ihrer Nummer extrahieren","py.gui.ex.extraire_batiments.4":"Die Gruppen extrahieren, die einen Namen tragen","py.gui.ex.extraire_batiments.5":"Mehrere Gruppen in einer einzigen Datei zusammenfassen","py.gui.ex.extraire_batiments.6":"Die Extraktion von allem simulieren (ohne die Boxen und die Schienen), ohne etwas zu schreiben","py.gui.ex.iar2oar.1":"Den Inhalt eines IAR auflisten","py.gui.ex.iar2oar.2":"Nach Name filtern und auflisten","py.gui.ex.iar2oar.3":"Ein OAR aus einem IAR erzeugen","py.gui.ex.iar2oar.4":"Gefiltertes OAR, ohne die in anderen enthaltenen Objekte, Felder im Abstand von 4 m","py.gui.ex.diag_carte.1":"Einen Anwesenheitsserver abfragen (Adresse und Schlüssel der Pseudonyme)","py.gui.ex.diag_carte.2":"Server in wss:// mit der Herkunft der Seite","py.gui.ex.glb_stats.1":"Eine GLB messen (Größe, Dreiecke, Texturen, Blöcke)","py.gui.ex.glb_stats.2":"Mit Blöcken von 128 m messen und den Bericht in eine Datei schreiben","py.gui.default":"Standard: {0}","py.gui.default_none":"kein Standardwert","py.gui.choices":"mögliche Werte: {0}","py.gui.positional":"Argument ohne Optionsnamen.","py.gui.optional_value":"Der Wert ist optional: „nur Option“ ankreuzen, um die Option ohne Wert zu schreiben.","py.gui.flag_on":"Wenn angekreuzt, wird die Option dem Befehl hinzugefügt.","py.gui.tri_hint":"„ja“ oder „nein“ wählen, um die Option oder ihr Gegenteil zu schreiben; „(Standard)“ schreibt nichts.","py.gui.tri_default":"(Standard)","py.gui.tri_yes":"ja","py.gui.tri_no":"nein","py.gui.alone":"nur Option","py.gui.browse_file":"Datei…","py.gui.browse_dir":"Ordner…","py.gui.command":"Entsprechender Befehl (zur Information: die Schaltfläche Starten führt ihn für Sie aus):","py.gui.copy":"Befehl kopieren","py.gui.run":"Starten (Strg+Eingabe)","py.gui.stop":"Anhalten","py.gui.reset":"Alles löschen","py.gui.output":"Ausgabe des Werkzeugs:","py.gui.status_ready":"Bereit.","py.gui.status_running":"Läuft…","py.gui.status_done":"Beendet, Rückgabecode {0}.","py.gui.status_stopped":"Anhalten angefordert.","py.gui.status_copied":"Befehl kopiert.","py.gui.status_invalid":"Vor dem Starten zu korrigieren (mit „!“ markierte Zeilen): {0}","py.gui.problem_required":"{0}: Wert erforderlich","py.gui.problem_number":"{0}: Zahl nicht lesbar ({1})","py.gui.problem_choice":"{0}: Wert nicht in der Liste ({1})","py.gui.start_failed":"Das Werkzeug kann nicht gestartet werden: {0}","py.gui.multi_hint":"Wiederholbare Option: ein Wert pro Zeile, die Option wird einmal pro Zeile geschrieben.","py.gui.help.tool":"beim Öffnen angezeigtes Werkzeug (unter: {0})","py.gui.default_in_help":"Standard: siehe Hilfe","py.gui.default_above":"Standardwert: siehe Text oben.","py.gui.help.shortcuts":"erstellt Windows-Verknüpfungen (.lnk) auf dem Desktop: eine für das Fenster, eine pro Werkzeug; --dry-run zeigt, was getan würde","py.gui.help.remove_shortcuts":"löscht die mit --shortcuts erstellten Verknüpfungen (nur diese)","py.gui.help.shortcuts_folder":"Ordner der Verknüpfungen (Standard: der Windows-Desktop)","py.gui.help.dry_run":"mit --shortcuts oder --remove-shortcuts: sagt, was getan würde, ohne etwas zu schreiben oder zu löschen","py.gui.sc_name_all":"Web_3d - Starter","py.gui.sc_desc":"Grafischer Starter der Web_3d-Werkzeuge","py.gui.sc_windows_only":"Die Verknüpfungen (.lnk) werden nur unter Windows erstellt. Hier zeigt --dry-run, was getan würde.","py.gui.sc_console":"pythonw.exe wurde neben python.exe nicht gefunden: die Verknüpfungen öffnen auch ein schwarzes Konsolenfenster.","py.gui.sc_create":"zu erstellen: {0} -> {1}","py.gui.sc_would_create":"würde erstellt: {0} -> {1}","py.gui.sc_removed":"gelöscht: {0}","py.gui.sc_would_remove":"würde gelöscht: {0}","py.gui.sc_ps_fail":"PowerShell konnte die Verknüpfungen nicht erstellen: {0}","py.gui.sc_summary_done":"{0} Verknüpfung(en) in {1} erstellt. Wenn Python verschoben oder neu installiert wird, --shortcuts erneut ausführen.","py.gui.sc_summary_dry":"{0} Verknüpfung(en) würden in {1} erstellt (nichts wurde geschrieben).","py.gui.sc_summary_remove":"{0} betroffene Verknüpfung(en) in {1}.","py.gui.sc_icon":"Symbol der Verknüpfungen: {0}","py.gui.sc_no_icon":"favicon.ico wurde nicht gefunden: die Verknüpfungen behalten das Python-Symbol."},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.gui.desc":"web3d_gui.py {0}: graphical launcher for the Web_3d tools (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte, glb-stats). A list to choose the tool, a list of basic-use examples that fills the fields, one line per option, the help of each option, the resulting command, a button to run the tool and its output. The options are read from the tool itself: it is not modified.","py.gui.epilog":"Examples:\n  python web3d_gui.py\n  python web3d_gui.py --tool oar2glb\n  python web3d_gui.py --shortcuts --dry-run\n  python web3d_gui.py --shortcuts\n  python web3d_gui.py --lang fr\nNeeds tkinter. Paths are chosen with the File... and Folder... buttons; the help of the option under the pointer shows at the bottom. The Examples list fills the fields with a basic use of the tool: replace the example names with your own.","py.gui.no_tk":"ERROR: tkinter not found. On Windows it is installed with Python (reinstall Python if needed); on Linux, install the python3-tk package.","py.gui.no_tool":"ERROR: {0} not found (looked next to this script, then in the dist folder). Run 'python build.py' or copy web3d_gui.py next to {0}.","py.gui.read_error":"ERROR: cannot read the options of {0}.","py.gui.title":"Web_3d: launcher ({0})","py.gui.tool":"Tool:","py.gui.search":"Search an option:","py.gui.count":"{0} option(s) shown out of {1}","py.gui.help_title":"Help for the option:","py.gui.help_none":"Move the pointer over an option, or click in its field: its help shows here.","py.gui.examples":"Examples:","py.gui.function":"Function:","py.gui.examples_pick":"(pick a basic use: it fills the fields below)","py.gui.example_loaded":"Example loaded.","py.gui.example_hint":"Replace the example names (files, address, key) with your own, then click Run. You can edit the fields first.","py.gui.example_invalid":"This example does not match the installed tool (unknown option: {0}): use up-to-date versions of the tool and of the launcher.","py.gui.ex.glb2html.1":"Simple web page from a GLB","py.gui.ex.glb2html.2":"Tuned page: output file, hole radius, waves, framing","py.gui.ex.glb2html.3":"Region with visitors: shared shell and presence server","py.gui.ex.glb2html.4":"Update an existing region (keeps its configuration and zones)","py.gui.ex.glb2html.5":"Page without the sea","py.gui.ex.glb2tiles.1":"Analyse the GLB without writing anything (measures and planned split)","py.gui.ex.glb2tiles.2":"Split into tiles with the default settings","py.gui.ex.glb2tiles.3":"Split with a budget per tile (MB and triangles)","py.gui.ex.glb2tiles.4":"Redo only the overview","py.gui.ex.oar2glb.1":"Convert a region (OAR to GLB)","py.gui.ex.oar2glb.2":"Convert and keep the intermediate files","py.gui.ex.oar2glb.3":"Diagnostic only: changes nothing, does not run convoar","py.gui.ex.oar2glb.4":"Add the full terrain to an existing GLB (no convoar)","py.gui.ex.oar2glb.5":"Convert a region that has PBR materials, 256 px PBR textures (lighter GLB)","py.gui.ex.extraire_batiments.1":"List the groups of the OAR","py.gui.ex.extraire_batiments.2":"List filtered by name, groups of at least 5 parts","py.gui.ex.extraire_batiments.3":"Extract one group by its number","py.gui.ex.extraire_batiments.4":"Extract the groups that have a given name","py.gui.ex.extraire_batiments.5":"Merge several groups into one file","py.gui.ex.extraire_batiments.6":"Simulate extracting everything (without delivery boxes or rails), writes nothing","py.gui.ex.iar2oar.1":"List the contents of an IAR","py.gui.ex.iar2oar.2":"List filtered by name","py.gui.ex.iar2oar.3":"Make an OAR from an IAR","py.gui.ex.iar2oar.4":"Filtered OAR, without the objects contained in others, cells 4 m apart","py.gui.ex.diag_carte.1":"Query a presence server (address and names key)","py.gui.ex.diag_carte.2":"wss:// server with the page origin","py.gui.ex.glb_stats.1":"Measure a GLB (size, triangles, textures, blocks)","py.gui.ex.glb_stats.2":"Measure with 128 m blocks and write the report to a file","py.gui.default":"default: {0}","py.gui.default_none":"no default value","py.gui.choices":"possible values: {0}","py.gui.positional":"Argument without an option name.","py.gui.optional_value":"The value is optional: tick \"option alone\" to write the option without a value.","py.gui.flag_on":"When ticked, the option is added to the command.","py.gui.tri_hint":"Choose \"yes\" or \"no\" to write the option or its opposite; \"(default)\" writes nothing.","py.gui.tri_default":"(default)","py.gui.tri_yes":"yes","py.gui.tri_no":"no","py.gui.alone":"option alone","py.gui.browse_file":"File...","py.gui.browse_dir":"Folder...","py.gui.command":"Equivalent command (for information: the Run button runs it for you):","py.gui.copy":"Copy the command","py.gui.run":"Run (Ctrl+Enter)","py.gui.stop":"Stop","py.gui.reset":"Clear all","py.gui.output":"Tool output:","py.gui.status_ready":"Ready.","py.gui.status_running":"Running...","py.gui.status_done":"Finished, return code {0}.","py.gui.status_stopped":"Stop requested.","py.gui.status_copied":"Command copied.","py.gui.status_invalid":"To fix before running (lines marked \"!\"): {0}","py.gui.problem_required":"{0}: value required","py.gui.problem_number":"{0}: unreadable number ({1})","py.gui.problem_choice":"{0}: value not in the list ({1})","py.gui.start_failed":"Cannot start the tool: {0}","py.gui.multi_hint":"Repeatable option: one value per line, the option is written once per line.","py.gui.help.tool":"tool shown at start (one of: {0})","py.gui.default_in_help":"default: see the help","py.gui.default_above":"Default value: see the text above.","py.gui.help.shortcuts":"creates Windows shortcuts (.lnk) on the desktop: one for the window, one per tool; --dry-run shows what would be done","py.gui.help.remove_shortcuts":"removes the shortcuts created by --shortcuts (only those)","py.gui.help.shortcuts_folder":"folder of the shortcuts (default: the Windows desktop)","py.gui.help.dry_run":"with --shortcuts or --remove-shortcuts: says what would be done, without writing or deleting anything","py.gui.sc_name_all":"Web_3d - launcher","py.gui.sc_desc":"Graphical launcher for the Web_3d tools","py.gui.sc_windows_only":"Shortcuts (.lnk) can only be created on Windows. Here, --dry-run shows what would be done.","py.gui.sc_console":"pythonw.exe not found next to python.exe: the shortcuts will also open a black console window.","py.gui.sc_create":"to create: {0} -> {1}","py.gui.sc_would_create":"would be created: {0} -> {1}","py.gui.sc_removed":"removed: {0}","py.gui.sc_would_remove":"would be removed: {0}","py.gui.sc_ps_fail":"PowerShell could not create the shortcuts: {0}","py.gui.sc_summary_done":"{0} shortcut(s) created in {1}. If Python is moved or reinstalled, run --shortcuts again.","py.gui.sc_summary_dry":"{0} shortcut(s) would be created in {1} (nothing was written).","py.gui.sc_summary_remove":"{0} shortcut(s) concerned in {1}.","py.gui.sc_icon":"shortcut icon: {0}","py.gui.sc_no_icon":"favicon.ico not found: the shortcuts will keep Python's icon.","py.gui.ex.config_regions.1":"See the settings to change for all regions: presence server (preview)","py.gui.ex.config_regions.2":"Write the presence server, for some regions only","py.gui.ex.config_regions.3":"Hide \"Export\" from visitors in all regions","py.gui.ex.oars2site.1":"Turn a folder of region backups (OAR) into a site, one region after the other","py.gui.ex.oars2site.2":"See what would be done for a single region (nothing is written)","py.gui.ex.oars2site.3":"Redo a region already made, without the \"Export\" button","py.gui.ex.ou_est.1":"Where is an object? (position and address to land there)","py.gui.ex.ou_est.2":"Find the objects whose name contains a word","py.gui.ex.renommer_region.1":"See what renaming a region would do (nothing is written)","py.gui.ex.renommer_region.2":"Rename a region: folder, files and addresses","py.gui.ex.renommer_region.3":"Also rename the presence room and the map entry's identifier","py.gui.ex.verif_radios.1":"Check that the radios file holds the streams of a region","py.gui.ex.verif_radios.2":"Add the missing streams to the radios file (.bak copy)"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale","py.gui.desc":"web3d_gui.py {0}: lanzador gráfico de las herramientas Web_3d (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte, glb-stats). Una lista para elegir la herramienta, una lista de ejemplos de uso básico que rellena los campos, una línea por opción, la ayuda de cada opción, el comando resultante, un botón para lanzar la herramienta y su salida. Las opciones se leen de la herramienta: no se modifica.","py.gui.epilog":"Ejemplos:\n  python web3d_gui.py\n  python web3d_gui.py --tool oar2glb\n  python web3d_gui.py --shortcuts --dry-run\n  python web3d_gui.py --shortcuts\n  python web3d_gui.py --lang en\nRequiere tkinter. Las rutas se eligen con los botones Archivo… y Carpeta…; la ayuda de la opción bajo el cursor se muestra abajo. La lista Ejemplos rellena los campos con un uso básico de la herramienta: sustituye los nombres de ejemplo por los tuyos.","py.gui.no_tk":"ERROR: tkinter no encontrado. En Windows se instala con Python (reinstala Python si hace falta); en Linux, instala el paquete python3-tk.","py.gui.no_tool":"ERROR: {0} no encontrado (buscado junto a este script, luego en la carpeta dist). Lanza 'python build.py' o copia web3d_gui.py junto a {0}.","py.gui.read_error":"ERROR: imposible leer las opciones de {0}.","py.gui.title":"Web_3d: lanzador ({0})","py.gui.tool":"Herramienta:","py.gui.search":"Buscar una opción:","py.gui.count":"{0} opción(es) mostrada(s) de {1}","py.gui.help_title":"Ayuda de la opción:","py.gui.help_none":"Pasa el ratón sobre una opción, o haz clic en su campo: su ayuda se muestra aquí.","py.gui.examples":"Ejemplos:","py.gui.function":"Función:","py.gui.examples_pick":"(elige un uso básico: rellena los campos de abajo)","py.gui.example_loaded":"Ejemplo cargado.","py.gui.example_hint":"Sustituye los nombres de ejemplo (archivos, dirección, clave) por los tuyos y luego haz clic en Lanzar. Puedes modificar los campos antes.","py.gui.example_invalid":"Este ejemplo no corresponde a la herramienta instalada (opción desconocida: {0}): usa versiones actualizadas de la herramienta y del lanzador.","py.gui.ex.glb2html.1":"Página web sencilla a partir de un GLB","py.gui.ex.glb2html.2":"Página ajustada: archivo de salida, radio del agujero, olas, encuadre","py.gui.ex.glb2html.3":"Región con visitantes: carcasa común y servidor de presencia","py.gui.ex.glb2html.4":"Actualizar una región ya producida (conserva su configuración y sus zonas)","py.gui.ex.glb2html.5":"Página sin mar","py.gui.ex.glb2tiles.1":"Analizar el GLB sin escribir nada (medidas y división prevista)","py.gui.ex.glb2tiles.2":"Dividir en teselas con los ajustes por defecto","py.gui.ex.glb2tiles.3":"Dividir con un presupuesto por tesela (MB y triángulos)","py.gui.ex.glb2tiles.4":"Rehacer solo la vista de conjunto","py.gui.ex.oar2glb.1":"Convertir una región (de OAR a GLB)","py.gui.ex.oar2glb.2":"Convertir conservando los archivos intermedios","py.gui.ex.oar2glb.3":"Solo diagnóstico: no modifica nada, no lanza convoar","py.gui.ex.oar2glb.4":"Añadir el terreno completo a un GLB existente (sin convoar)","py.gui.ex.oar2glb.5":"Convertir una región con materiales PBR, texturas PBR de 256 px (GLB más ligero)","py.gui.ex.extraire_batiments.1":"Listar los grupos del OAR","py.gui.ex.extraire_batiments.2":"Listar filtrando por nombre, grupos de al menos 5 partes","py.gui.ex.extraire_batiments.3":"Extraer un grupo por su número","py.gui.ex.extraire_batiments.4":"Extraer los grupos que llevan un nombre","py.gui.ex.extraire_batiments.5":"Reunir varios grupos en un solo archivo","py.gui.ex.extraire_batiments.6":"Simular la extracción de todo (sin las cajas ni los raíles), sin escribir nada","py.gui.ex.iar2oar.1":"Listar el contenido de un IAR","py.gui.ex.iar2oar.2":"Listar filtrando por nombre","py.gui.ex.iar2oar.3":"Producir un OAR a partir de un IAR","py.gui.ex.iar2oar.4":"OAR filtrado, sin los objetos contenidos en otros, casillas espaciadas 4 m","py.gui.ex.diag_carte.1":"Interrogar a un servidor de presencia (dirección y clave de los seudónimos)","py.gui.ex.diag_carte.2":"Servidor en wss:// con el origen de la página","py.gui.ex.glb_stats.1":"Medir un GLB (tamaño, triángulos, texturas, bloques)","py.gui.ex.glb_stats.2":"Medir con bloques de 128 m y escribir el informe en un archivo","py.gui.default":"por defecto: {0}","py.gui.default_none":"sin valor por defecto","py.gui.choices":"valores posibles: {0}","py.gui.positional":"Argumento sin nombre de opción.","py.gui.optional_value":"El valor es opcional: marca «opción sola» para escribir la opción sin valor.","py.gui.flag_on":"Si está marcada, la opción se añade al comando.","py.gui.tri_hint":"Elige «sí» o «no» para escribir la opción o su contraria; «(por defecto)» no escribe nada.","py.gui.tri_default":"(por defecto)","py.gui.tri_yes":"sí","py.gui.tri_no":"no","py.gui.alone":"opción sola","py.gui.browse_file":"Archivo…","py.gui.browse_dir":"Carpeta…","py.gui.command":"Comando equivalente (a título informativo: el botón Lanzar lo ejecuta por ti):","py.gui.copy":"Copiar el comando","py.gui.run":"Lanzar (Ctrl+Intro)","py.gui.stop":"Detener","py.gui.reset":"Borrar todo","py.gui.output":"Salida de la herramienta:","py.gui.status_ready":"Listo.","py.gui.status_running":"En curso…","py.gui.status_done":"Terminado, código de retorno {0}.","py.gui.status_stopped":"Parada solicitada.","py.gui.status_copied":"Comando copiado.","py.gui.status_invalid":"Por corregir antes de lanzar (líneas marcadas «!»): {0}","py.gui.problem_required":"{0}: valor obligatorio","py.gui.problem_number":"{0}: número ilegible ({1})","py.gui.problem_choice":"{0}: valor fuera de la lista ({1})","py.gui.start_failed":"Imposible lanzar la herramienta: {0}","py.gui.multi_hint":"Opción repetible: un valor por línea, la opción se escribe una vez por línea.","py.gui.help.tool":"herramienta mostrada al abrir (entre: {0})","py.gui.default_in_help":"por defecto: ver la ayuda","py.gui.default_above":"Valor por defecto: ver el texto de arriba.","py.gui.help.shortcuts":"crea accesos directos de Windows (.lnk) en el escritorio: uno para la ventana, uno por herramienta; --dry-run muestra lo que se haría","py.gui.help.remove_shortcuts":"elimina los accesos directos creados por --shortcuts (solo esos)","py.gui.help.shortcuts_folder":"carpeta de los accesos directos (por defecto: el escritorio de Windows)","py.gui.help.dry_run":"con --shortcuts o --remove-shortcuts: dice lo que se haría, sin escribir ni eliminar nada","py.gui.sc_name_all":"Web_3d - lanzador","py.gui.sc_desc":"Lanzador gráfico de las herramientas Web_3d","py.gui.sc_windows_only":"Los accesos directos (.lnk) solo se crean en Windows. Aquí, --dry-run muestra lo que se haría.","py.gui.sc_console":"pythonw.exe no se encuentra junto a python.exe: los accesos directos abrirán también una ventana de consola negra.","py.gui.sc_create":"por crear: {0} -> {1}","py.gui.sc_would_create":"se crearía: {0} -> {1}","py.gui.sc_removed":"eliminado: {0}","py.gui.sc_would_remove":"se eliminaría: {0}","py.gui.sc_ps_fail":"PowerShell no pudo crear los accesos directos: {0}","py.gui.sc_summary_done":"{0} acceso(s) directo(s) creado(s) en {1}. Si Python se mueve o se reinstala, vuelve a lanzar --shortcuts.","py.gui.sc_summary_dry":"Se crearían {0} acceso(s) directo(s) en {1} (no se ha escrito nada).","py.gui.sc_summary_remove":"{0} acceso(s) directo(s) afectado(s) en {1}.","py.gui.sc_icon":"icono de los accesos directos: {0}","py.gui.sc_no_icon":"favicon.ico no se encuentra: los accesos directos conservarán el icono de Python."},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.gui.desc":"web3d_gui.py {0} : lanceur graphique des outils Web_3d (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte, glb-stats). Une liste pour choisir l'outil, une liste d'exemples d'usages de base qui remplit les champs, une ligne par option, l'aide de chaque option, la commande qui en résulte, un bouton pour lancer l'outil et sa sortie. Les options sont lues dans l'outil : il n'est pas modifié.","py.gui.epilog":"Exemples :\n  python web3d_gui.py\n  python web3d_gui.py --tool oar2glb\n  python web3d_gui.py --shortcuts --dry-run\n  python web3d_gui.py --shortcuts\n  python web3d_gui.py --lang en\nNécessite tkinter. Les chemins se choisissent avec les boutons Fichier… et Dossier… ; l'aide de l'option sous le curseur s'affiche en bas. La liste Exemples remplit les champs avec un usage de base de l'outil : remplace les noms d'exemple par les tiens.","py.gui.no_tk":"ERREUR : tkinter est introuvable. Sous Windows il est installé avec Python (réinstallez Python si besoin) ; sous Linux, installez le paquet python3-tk.","py.gui.no_tool":"ERREUR : {0} est introuvable (cherché à côté de ce script, puis dans le dossier dist). Lancez 'python build.py' ou copiez web3d_gui.py à côté de {0}.","py.gui.read_error":"ERREUR : impossible de lire les options de {0}.","py.gui.title":"Web_3d : lanceur ({0})","py.gui.tool":"Outil :","py.gui.search":"Chercher une option :","py.gui.count":"{0} option(s) affichée(s) sur {1}","py.gui.help_title":"Aide de l'option :","py.gui.help_none":"Passe la souris sur une option, ou clique dans son champ : son aide s'affiche ici.","py.gui.examples":"Exemples :","py.gui.function":"Fonction :","py.gui.examples_pick":"(choisis un usage de base : il remplit les champs ci-dessous)","py.gui.example_loaded":"Exemple chargé.","py.gui.example_hint":"Remplace les noms d'exemple (fichiers, adresse, clé) par les tiens, puis clique sur Lancer. Tu peux modifier les champs avant.","py.gui.example_invalid":"Cet exemple ne correspond pas à l'outil installé (option inconnue : {0}) : utilise des versions à jour de l'outil et du lanceur.","py.gui.ex.glb2html.1":"Page web simple à partir d'un GLB","py.gui.ex.glb2html.2":"Page réglée : fichier de sortie, rayon du trou, vagues, cadrage","py.gui.ex.glb2html.3":"Région avec visiteurs : coquille commune et serveur de présence","py.gui.ex.glb2html.4":"Mettre à jour une région déjà fabriquée (garde sa configuration et ses zones)","py.gui.ex.glb2html.5":"Page sans mer","py.gui.ex.glb2tiles.1":"Analyser le GLB sans rien écrire (mesures et découpage prévu)","py.gui.ex.glb2tiles.2":"Découper en tuiles avec les réglages par défaut","py.gui.ex.glb2tiles.3":"Découper avec un budget par tuile (Mo et triangles)","py.gui.ex.glb2tiles.4":"Refaire seulement la vue d'ensemble","py.gui.ex.oar2glb.1":"Convertir une région (OAR vers GLB)","py.gui.ex.oar2glb.2":"Convertir en gardant les fichiers intermédiaires","py.gui.ex.oar2glb.3":"Diagnostic seul : ne modifie rien, ne lance pas convoar","py.gui.ex.oar2glb.4":"Ajouter le terrain complet à un GLB existant (sans convoar)","py.gui.ex.oar2glb.5":"Convertir une région qui a des matériaux PBR, textures PBR de 256 px (GLB plus léger)","py.gui.ex.extraire_batiments.1":"Lister les groupes de l'OAR","py.gui.ex.extraire_batiments.2":"Lister en filtrant par nom, groupes de 5 parties au moins","py.gui.ex.extraire_batiments.3":"Extraire un groupe par son numéro","py.gui.ex.extraire_batiments.4":"Extraire les groupes qui portent un nom","py.gui.ex.extraire_batiments.5":"Réunir plusieurs groupes en un seul fichier","py.gui.ex.extraire_batiments.6":"Simuler l'extraction de tout (sans les boîtes ni les rails), sans rien écrire","py.gui.ex.iar2oar.1":"Lister le contenu d'un IAR","py.gui.ex.iar2oar.2":"Lister en filtrant par nom","py.gui.ex.iar2oar.3":"Fabriquer un OAR à partir d'un IAR","py.gui.ex.iar2oar.4":"OAR filtré, sans les objets contenus dans d'autres, cases espacées de 4 m","py.gui.ex.diag_carte.1":"Interroger un serveur de présence (adresse et clé des pseudos)","py.gui.ex.diag_carte.2":"Serveur en wss:// avec l'origine de la page","py.gui.ex.glb_stats.1":"Mesurer un GLB (taille, triangles, textures, blocs)","py.gui.ex.glb_stats.2":"Mesurer avec des blocs de 128 m et écrire le rapport dans un fichier","py.gui.default":"défaut : {0}","py.gui.default_none":"pas de valeur par défaut","py.gui.choices":"valeurs possibles : {0}","py.gui.positional":"Argument sans nom d'option.","py.gui.optional_value":"La valeur est facultative : coche « option seule » pour écrire l'option sans valeur.","py.gui.flag_on":"Cochée, l'option est ajoutée à la commande.","py.gui.tri_hint":"Choisis « oui » ou « non » pour écrire l'option ou son contraire ; « (défaut) » n'écrit rien.","py.gui.tri_default":"(défaut)","py.gui.tri_yes":"oui","py.gui.tri_no":"non","py.gui.alone":"option seule","py.gui.browse_file":"Fichier…","py.gui.browse_dir":"Dossier…","py.gui.command":"Commande équivalente (à titre d'information : le bouton Lancer l'exécute pour vous) :","py.gui.copy":"Copier la commande","py.gui.run":"Lancer (Ctrl+Entrée)","py.gui.stop":"Arrêter","py.gui.reset":"Tout effacer","py.gui.output":"Sortie de l'outil :","py.gui.status_ready":"Prêt.","py.gui.status_running":"En cours…","py.gui.status_done":"Terminé, code de retour {0}.","py.gui.status_stopped":"Arrêt demandé.","py.gui.status_copied":"Commande copiée.","py.gui.status_invalid":"À corriger avant de lancer (lignes marquées « ! ») : {0}","py.gui.problem_required":"{0} : valeur obligatoire","py.gui.problem_number":"{0} : nombre illisible ({1})","py.gui.problem_choice":"{0} : valeur hors de la liste ({1})","py.gui.start_failed":"Impossible de lancer l'outil : {0}","py.gui.multi_hint":"Option répétable : une valeur par ligne, l'option est écrite une fois par ligne.","py.gui.help.tool":"outil affiché à l'ouverture (parmi : {0})","py.gui.default_in_help":"défaut : voir l'aide","py.gui.default_above":"Valeur par défaut : voir le texte ci-dessus.","py.gui.help.shortcuts":"crée des raccourcis Windows (.lnk) sur le bureau : un pour la fenêtre, un par outil ; --dry-run montre ce qui serait fait","py.gui.help.remove_shortcuts":"supprime les raccourcis créés par --shortcuts (seulement ceux-là)","py.gui.help.shortcuts_folder":"dossier des raccourcis (défaut : le bureau de Windows)","py.gui.help.dry_run":"avec --shortcuts ou --remove-shortcuts : dit ce qui serait fait, sans rien écrire ni supprimer","py.gui.sc_name_all":"Web_3d - lanceur","py.gui.sc_desc":"Lanceur graphique des outils Web_3d","py.gui.sc_windows_only":"Les raccourcis (.lnk) ne se créent que sous Windows. Ici, --dry-run montre ce qui serait fait.","py.gui.sc_console":"pythonw.exe est introuvable à côté de python.exe : les raccourcis ouvriront aussi une fenêtre console noire.","py.gui.sc_create":"à créer : {0} -> {1}","py.gui.sc_would_create":"serait créé : {0} -> {1}","py.gui.sc_removed":"supprimé : {0}","py.gui.sc_would_remove":"serait supprimé : {0}","py.gui.sc_ps_fail":"PowerShell n'a pas pu créer les raccourcis : {0}","py.gui.sc_summary_done":"{0} raccourci(s) créé(s) dans {1}. Si Python est déplacé ou réinstallé, relancez --shortcuts.","py.gui.sc_summary_dry":"{0} raccourci(s) seraient créés dans {1} (rien n'a été écrit).","py.gui.sc_summary_remove":"{0} raccourci(s) concerné(s) dans {1}.","py.gui.sc_icon":"icône des raccourcis : {0}","py.gui.sc_no_icon":"favicon.ico est introuvable : les raccourcis garderont l'icône de Python.","py.gui.ex.config_regions.1":"Voir les réglages à changer pour toutes les régions : serveur de présence (aperçu)","py.gui.ex.config_regions.2":"Écrire le serveur de présence, seulement pour certaines régions","py.gui.ex.config_regions.3":"Cacher « Exporter » aux visiteurs dans toutes les régions","py.gui.ex.oars2site.1":"Transformer un dossier de sauvegardes (OAR) en site, une région après l'autre","py.gui.ex.oars2site.2":"Voir ce qui serait fait pour une seule région (rien n'est écrit)","py.gui.ex.oars2site.3":"Refaire une région déjà faite, sans le bouton « Exporter »","py.gui.ex.ou_est.1":"Où est un objet ? (position et adresse pour s'y poser)","py.gui.ex.ou_est.2":"Chercher les objets dont le nom contient un mot","py.gui.ex.renommer_region.1":"Voir ce que donnerait le renommage d'une région (rien n'est écrit)","py.gui.ex.renommer_region.2":"Renommer une région : dossier, fichiers et adresses","py.gui.ex.renommer_region.3":"Renommer aussi le salon de présence et l'identifiant de la fiche de la carte","py.gui.ex.verif_radios.1":"Vérifier que le fichier des radios contient les flux d'une région","py.gui.ex.verif_radios.2":"Ajouter au fichier des radios les flux qui manquent (copie .bak)"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce","py.gui.desc":"web3d_gui.py {0}: avviatore grafico degli strumenti Web_3d (glb2html, glb2tiles, oar2glb, extraire_batiments, iar2oar, diag_carte, glb-stats). Un elenco per scegliere lo strumento, un elenco di esempi di uso di base che riempie i campi, una riga per opzione, l'aiuto di ogni opzione, il comando che ne risulta, un pulsante per lanciare lo strumento e il suo output. Le opzioni vengono lette dallo strumento: esso non viene modificato.","py.gui.epilog":"Esempi:\n  python web3d_gui.py\n  python web3d_gui.py --tool oar2glb\n  python web3d_gui.py --shortcuts --dry-run\n  python web3d_gui.py --shortcuts\n  python web3d_gui.py --lang en\nRichiede tkinter. I percorsi si scelgono con i pulsanti File… e Cartella…; l'aiuto dell'opzione sotto il cursore viene mostrato in basso. L'elenco Esempi riempie i campi con un uso di base dello strumento: sostituisci i nomi d'esempio con i tuoi.","py.gui.no_tk":"ERRORE: tkinter non trovato. Su Windows è installato con Python (reinstalla Python se necessario); su Linux, installa il pacchetto python3-tk.","py.gui.no_tool":"ERRORE: {0} non trovato (cercato accanto a questo script, poi nella cartella dist). Lancia 'python build.py' o copia web3d_gui.py accanto a {0}.","py.gui.read_error":"ERRORE: impossibile leggere le opzioni di {0}.","py.gui.title":"Web_3d: avviatore ({0})","py.gui.tool":"Strumento:","py.gui.search":"Cerca un'opzione:","py.gui.count":"{0} opzione/i visualizzata/e su {1}","py.gui.help_title":"Aiuto dell'opzione:","py.gui.help_none":"Passa il mouse su un'opzione, o clicca nel suo campo: il suo aiuto viene mostrato qui.","py.gui.examples":"Esempi:","py.gui.function":"Funzione:","py.gui.examples_pick":"(scegli un uso di base: riempie i campi qui sotto)","py.gui.example_loaded":"Esempio caricato.","py.gui.example_hint":"Sostituisci i nomi d'esempio (file, indirizzo, chiave) con i tuoi, poi clicca su Avvia. Puoi modificare i campi prima.","py.gui.example_invalid":"Questo esempio non corrisponde allo strumento installato (opzione sconosciuta: {0}): usa versioni aggiornate dello strumento e dell'avviatore.","py.gui.ex.glb2html.1":"Pagina web semplice a partire da un GLB","py.gui.ex.glb2html.2":"Pagina configurata: file di uscita, raggio del buco, onde, inquadratura","py.gui.ex.glb2html.3":"Regione con visitatori: guscio comune e server di presenza","py.gui.ex.glb2html.4":"Aggiornare una regione già prodotta (mantiene la sua configurazione e le sue zone)","py.gui.ex.glb2html.5":"Pagina senza mare","py.gui.ex.glb2tiles.1":"Analizzare il GLB senza scrivere nulla (misure e suddivisione prevista)","py.gui.ex.glb2tiles.2":"Suddividere in tessere con le impostazioni predefinite","py.gui.ex.glb2tiles.3":"Suddividere con un budget per tessera (MB e triangoli)","py.gui.ex.glb2tiles.4":"Rifare solo la vista d'insieme","py.gui.ex.oar2glb.1":"Convertire una regione (da OAR a GLB)","py.gui.ex.oar2glb.2":"Convertire mantenendo i file intermedi","py.gui.ex.oar2glb.3":"Solo diagnostica: non modifica nulla, non lancia convoar","py.gui.ex.oar2glb.4":"Aggiungere il terreno completo a un GLB esistente (senza convoar)","py.gui.ex.oar2glb.5":"Convertire una regione con materiali PBR, texture PBR di 256 px (GLB più leggero)","py.gui.ex.extraire_batiments.1":"Elencare i gruppi dell'OAR","py.gui.ex.extraire_batiments.2":"Elencare filtrando per nome, gruppi di almeno 5 parti","py.gui.ex.extraire_batiments.3":"Estrarre un gruppo dal suo numero","py.gui.ex.extraire_batiments.4":"Estrarre i gruppi che portano un nome","py.gui.ex.extraire_batiments.5":"Riunire più gruppi in un solo file","py.gui.ex.extraire_batiments.6":"Simulare l'estrazione di tutto (senza le scatole né i binari), senza scrivere nulla","py.gui.ex.iar2oar.1":"Elencare il contenuto di un IAR","py.gui.ex.iar2oar.2":"Elencare filtrando per nome","py.gui.ex.iar2oar.3":"Produrre un OAR a partire da un IAR","py.gui.ex.iar2oar.4":"OAR filtrato, senza gli oggetti contenuti in altri, caselle distanziate di 4 m","py.gui.ex.diag_carte.1":"Interrogare un server di presenza (indirizzo e chiave degli pseudonimi)","py.gui.ex.diag_carte.2":"Server in wss:// con l'origine della pagina","py.gui.ex.glb_stats.1":"Misurare un GLB (dimensione, triangoli, texture, blocchi)","py.gui.ex.glb_stats.2":"Misurare con blocchi di 128 m e scrivere il rapporto in un file","py.gui.default":"predefinito: {0}","py.gui.default_none":"nessun valore predefinito","py.gui.choices":"valori possibili: {0}","py.gui.positional":"Argomento senza nome di opzione.","py.gui.optional_value":"Il valore è facoltativo: spunta «opzione sola» per scrivere l'opzione senza valore.","py.gui.flag_on":"Se spuntata, l'opzione viene aggiunta al comando.","py.gui.tri_hint":"Scegli «sì» o «no» per scrivere l'opzione o il suo contrario; «(predefinito)» non scrive nulla.","py.gui.tri_default":"(predefinito)","py.gui.tri_yes":"sì","py.gui.tri_no":"no","py.gui.alone":"opzione sola","py.gui.browse_file":"File…","py.gui.browse_dir":"Cartella…","py.gui.command":"Comando equivalente (a titolo informativo: il pulsante Avvia lo esegue per te):","py.gui.copy":"Copia il comando","py.gui.run":"Avvia (Ctrl+Invio)","py.gui.stop":"Ferma","py.gui.reset":"Cancella tutto","py.gui.output":"Output dello strumento:","py.gui.status_ready":"Pronto.","py.gui.status_running":"In corso…","py.gui.status_done":"Terminato, codice di ritorno {0}.","py.gui.status_stopped":"Arresto richiesto.","py.gui.status_copied":"Comando copiato.","py.gui.status_invalid":"Da correggere prima di avviare (righe segnate «!»): {0}","py.gui.problem_required":"{0}: valore obbligatorio","py.gui.problem_number":"{0}: numero illeggibile ({1})","py.gui.problem_choice":"{0}: valore fuori dall'elenco ({1})","py.gui.start_failed":"Impossibile avviare lo strumento: {0}","py.gui.multi_hint":"Opzione ripetibile: un valore per riga, l'opzione viene scritta una volta per riga.","py.gui.help.tool":"strumento mostrato all'apertura (tra: {0})","py.gui.default_in_help":"predefinito: vedi l'aiuto","py.gui.default_above":"Valore predefinito: vedi il testo qui sopra.","py.gui.help.shortcuts":"crea collegamenti Windows (.lnk) sul desktop: uno per la finestra, uno per strumento; --dry-run mostra cosa verrebbe fatto","py.gui.help.remove_shortcuts":"elimina i collegamenti creati da --shortcuts (solo quelli)","py.gui.help.shortcuts_folder":"cartella dei collegamenti (predefinito: il desktop di Windows)","py.gui.help.dry_run":"con --shortcuts o --remove-shortcuts: dice cosa verrebbe fatto, senza scrivere né eliminare nulla","py.gui.sc_name_all":"Web_3d - avviatore","py.gui.sc_desc":"Avviatore grafico degli strumenti Web_3d","py.gui.sc_windows_only":"I collegamenti (.lnk) si creano solo su Windows. Qui, --dry-run mostra cosa verrebbe fatto.","py.gui.sc_console":"pythonw.exe non si trova accanto a python.exe: i collegamenti apriranno anche una finestra console nera.","py.gui.sc_create":"da creare: {0} -> {1}","py.gui.sc_would_create":"verrebbe creato: {0} -> {1}","py.gui.sc_removed":"eliminato: {0}","py.gui.sc_would_remove":"verrebbe eliminato: {0}","py.gui.sc_ps_fail":"PowerShell non ha potuto creare i collegamenti: {0}","py.gui.sc_summary_done":"{0} collegamento/i creato/i in {1}. Se Python viene spostato o reinstallato, rilancia --shortcuts.","py.gui.sc_summary_dry":"{0} collegamento/i verrebbero creati in {1} (nulla è stato scritto).","py.gui.sc_summary_remove":"{0} collegamento/i interessato/i in {1}.","py.gui.sc_icon":"icona dei collegamenti: {0}","py.gui.sc_no_icon":"favicon.ico non si trova: i collegamenti manterranno l'icona di Python."}}''')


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


VERSION = "1.15.292 (23/12/2026)"      # remplacé par build.py (fichier VERSION) dans dist/web3d_gui.py
MARK = "e289f4d1"      # empreinte du fichier fabriqué, inscrite par build.py ; reste telle quelle depuis tools/

OUTILS = (("glb2html", "glb2html.py"), ("glb2tiles", "glb2tiles.py"), ("oar2glb", "oar2glb.py"), ("extraire_batiments", "extraire_batiments.py"),
          ("iar2oar", "iar2oar.py"), ("diag_carte", "diag_carte.py"), ("glb-stats", "glb-stats.py"),
          ("oars2site", "oars2site.py"), ("renommer_region", "renommer_region.py"), ("ou_est", "ou_est.py"), ("verif_radios", "verif_radios.py"), ("config_regions", "config_regions.py"))      # (nom, fichier) ; un outil de plus : une ligne ici
MOTS_CHEMIN = ("FILE", "FOLDER", "DIR")      # un métavar qui contient l'un de ces mots, ou qui finit par .html / .json : un fichier ou un dossier
DEST_CHEMIN = ("input", "o", "output", "sortie", "convoar", "register", "thumb", "oar", "glb", "iar")      # arguments sans métavar qui sont des chemins
MV_CHEMIN = ("OAR", "GLB", "IAR")      # 1.10.30 : métavars exacts qui désignent un fichier (--water-from OAR, --terrain-only GLB, --tex-only GLB) ; « PATH » reste un champ texte (--lib-url accepte aussi une adresse web)


def metavar_chemin(mv):
    """vrai si le métavar d'une option désigne un fichier ou un dossier (un seul endroit pour le genre du champ et pour les boutons Fichier / Dossier)"""
    mv = mv or ""
    return any(k in mv.upper() for k in MOTS_CHEMIN) or mv.upper() in MV_CHEMIN or mv.lower().endswith((".html", ".json"))


def a_boutons_fichier(c):
    """vrai si le champ c (dictionnaire de champs_depuis) reçoit les boutons Fichier et Dossier"""
    return c["genre"] in ("chemin", "facultatif") and (c["genre"] == "chemin" or c["ptype"] or metavar_chemin(c["metavar"]))


def fichier_seul(c):
    """vrai si le champ c désigne toujours UN fichier (métavar OAR, GLB, IAR) : le bouton Dossier n'a alors aucun sens (1.10.31)"""
    return (c["metavar"] or "").upper() in MV_CHEMIN

# exemples d'usages de base, par outil : (clé du titre dans src/i18n, arguments comme dans une console) ; les noms (Atoll.glb, ADRESSE, MA_CLE...) sont à remplacer par les siens ;
# tests/gui.py vérifie que le vrai parseur de chaque outil accepte chaque exemple et que la fenêtre le remet à l'identique
EXEMPLES = {
    "glb2html": (
        ("py.gui.ex.glb2html.1", ["Atoll.glb"]),
        ("py.gui.ex.glb2html.2", ["Atoll.glb", "-o", "Atoll.html", "--hole", "90", "--wave", "1.2", "--zoom", "1.3"]),
        ("py.gui.ex.glb2html.3", ["Atoll.glb", "-o", "Atoll.html", "--shared-shell", "--presence-url", "ws://ADRESSE:8765"]),
        ("py.gui.ex.glb2html.4", ["-o", "Atoll.html", "--update"]),
        ("py.gui.ex.glb2html.5", ["Atoll.glb", "--no-sea"]),
    ),
    "glb2tiles": (
        ("py.gui.ex.glb2tiles.1", ["Region.glb", "--analyse"]),
        ("py.gui.ex.glb2tiles.2", ["Region.glb"]),
        ("py.gui.ex.glb2tiles.3", ["Region.glb", "--budget", "32", "--budget-triangles", "1500000"]),
        ("py.gui.ex.glb2tiles.4", ["Region.glb", "--overview-only"]),
    ),
    "oar2glb": (
        ("py.gui.ex.oar2glb.1", ["Atoll.oar"]),
        ("py.gui.ex.oar2glb.2", ["Atoll.oar", "--keep"]),
        ("py.gui.ex.oar2glb.3", ["Atoll.oar", "--diag"]),
        ("py.gui.ex.oar2glb.4", ["Atoll.oar", "--terrain-only", "Atoll.glb"]),
        ("py.gui.ex.oar2glb.5", ["Atoll.oar", "--pbr-size", "256"]),
    ),
    "extraire_batiments": (
        ("py.gui.ex.extraire_batiments.1", ["Atoll.oar", "Atoll.glb", "--list"]),
        ("py.gui.ex.extraire_batiments.2", ["Atoll.oar", "Atoll.glb", "--list", "--filter", "House", "--min-parts", "5"]),
        ("py.gui.ex.extraire_batiments.3", ["Atoll.oar", "Atoll.glb", "--group", "12", "-o", "batiments"]),
        ("py.gui.ex.extraire_batiments.4", ["Atoll.oar", "Atoll.glb", "--name", "Jewel Box House", "-o", "batiments"]),
        ("py.gui.ex.extraire_batiments.5", ["Atoll.oar", "Atoll.glb", "--group", "12", "--group", "15", "--merge", "Maison et garage"]),
        ("py.gui.ex.extraire_batiments.6", ["Atoll.oar", "Atoll.glb", "--all", "--min-parts", "5", "--box", "RAKis", "--exclude", "Rail|Train", "--dry-run"]),
    ),
    "iar2oar": (
        ("py.gui.ex.iar2oar.1", ["Inventaire.iar", "--list"]),
        ("py.gui.ex.iar2oar.2", ["Inventaire.iar", "--list", "--filter", "House"]),
        ("py.gui.ex.iar2oar.3", ["Inventaire.iar", "-o", "inventaire.oar"]),
        ("py.gui.ex.iar2oar.4", ["Inventaire.iar", "-o", "inventaire.oar", "--filter", "House", "--no-nested", "--margin", "4"]),
    ),
    "diag_carte": (
        ("py.gui.ex.diag_carte.1", ["ws://ADRESSE:8765", "MA_CLE"]),
        ("py.gui.ex.diag_carte.2", ["wss://ADRESSE", "MA_CLE", "https://VOTRE-SITE"]),
    ),
    "glb-stats": (
        ("py.gui.ex.glb_stats.1", ["Region.glb"]),
        ("py.gui.ex.glb_stats.2", ["Region.glb", "--block", "128", "--output", "mesures.txt"]),
    ),
    "oars2site": (
        ("py.gui.ex.oars2site.1", ["OARs", "Sites"]),
        ("py.gui.ex.oars2site.2", ["OARs", "Sites", "--only", "Atoll", "--dry-run"]),
        ("py.gui.ex.oars2site.3", ["OARs", "Sites", "--only", "Atoll", "--force", "--no-export"]),
    ),
    "renommer_region": (
        ("py.gui.ex.renommer_region.1", ["Sites/Atoll", "Atoll_2"]),
        ("py.gui.ex.renommer_region.2", ["Sites/Atoll", "Atoll_2", "--apply"]),
        ("py.gui.ex.renommer_region.3", ["Sites/Atoll", "Atoll_2", "--apply", "--rename-room"]),
    ),
    "ou_est": (
        ("py.gui.ex.ou_est.1", ["Tuiles", "--nom", "fireplace flames"]),
        ("py.gui.ex.ou_est.2", ["Tuiles", "--nom", "lamp"]),
    ),
    "verif_radios": (
        ("py.gui.ex.verif_radios.1", ["presence_radios.json", "Atoll.zones.json"]),
        ("py.gui.ex.verif_radios.2", ["presence_radios.json", "Atoll.zones.json", "--ajouter"]),
    ),
    "config_regions": (
        ("py.gui.ex.config_regions.1", ["Sites", "--presence-url", "ws://ADRESSE:8765"]),
        ("py.gui.ex.config_regions.2", ["Sites", "--presence-url", "wss://ADRESSE", "--only", "^(Atoll|Palm)", "--apply"]),
        ("py.gui.ex.config_regions.3", ["Sites", "--no-export", "--apply"]),
    ),
}


def version_tag():
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)


# ---------------------------------------------------------------- lecture des options de l'outil

def trouver_outil(fichier):
    """à côté de ce script, sinon dans le dossier dist voisin (quand le script est lancé depuis tools/)"""
    ici = Path(__file__).resolve().parent
    for p in (ici / fichier, ici.parent / "dist" / fichier):
        if p.is_file():
            return p
    return None


def lire_parser(chemin, langue=None):
    """exécute l'outil jusqu'à son parse_args, récupère le parser, n'exécute rien d'autre ; une erreur de l'outil avant son parse_args
    ne remonte pas (la fenêtre resterait muette) : le parser vaut alors None et lire_parser.erreur dit pourquoi"""
    pris = {}
    lire_parser.erreur = ""

    def faux(self, *a, **k):
        pris["p"] = self
        raise SystemExit(0)

    orig_pa, orig_pka = argparse.ArgumentParser.parse_args, argparse.ArgumentParser.parse_known_args
    argparse.ArgumentParser.parse_args = faux
    argparse.ArgumentParser.parse_known_args = faux
    argv, path = sys.argv, list(sys.path)
    env_avant = os.environ.get("WEB3D_LANG")
    if langue:
        os.environ["WEB3D_LANG"] = langue
    sys.argv = [str(chemin), "--help", "--nopause"]
    sys.path.insert(0, str(chemin.parent))
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                runpy.run_path(str(chemin), run_name="__main__")
            except SystemExit:
                pass
            except Exception as e:
                lire_parser.erreur = f"{type(e).__name__} : {e}"
    finally:
        argparse.ArgumentParser.parse_args, argparse.ArgumentParser.parse_known_args = orig_pa, orig_pka
        sys.argv, sys.path[:] = argv, path
        if langue:
            if env_avant is None:
                os.environ.pop("WEB3D_LANG", None)
            else:
                os.environ["WEB3D_LANG"] = env_avant
    return pris.get("p")


def texte_defaut(a):
    d = a.default
    if d is None or d is argparse.SUPPRESS:
        return ""
    if isinstance(d, int) and not isinstance(d, bool) and "color" in a.dest:
        return f"{d:06x}"                                   # couleurs en hexadécimal, comme dans l'aide de l'outil
    if isinstance(d, (tuple, list)):
        return ", ".join(str(x) for x in d)
    return str(d)


def defaut_dans_aide(c):
    """vrai si l'option n'a pas de valeur par défaut chiffrée mais que son texte d'aide en parle (ex. --spectate : actif dès qu'une adresse de présence est donnée ; -o : « <nom> - Offline.html » à côté du .glb)"""
    return c["defaut"] == "" and bool(re.search(r"d[ée]faut|default|standard|por defecto|predeterminad|predefinit", c["aide"] or "", re.I))


def aide_lisible(parser, a):
    """1.15.102 : texte d'aide d'un argument tel que --help l'affiche (%(default)s, %(choices)s, %% remplaces par argparse lui-meme) ;
    sans le suffixe " (default: %(default)s)" que BooleanOptionalAction ajoute selon la version de Python (absent de 3.11.18, 3.12 et 3.13 essayees ici) : le texte ne depend plus de la version"""
    h = a.help if a.help and a.help is not argparse.SUPPRESS else ""
    if not h:
        return ""
    if isinstance(a, argparse.BooleanOptionalAction):
        h = h.replace(" (default: %(default)s)", "")
    b = copy.copy(a)
    b.help = h
    try:
        return parser._get_formatter()._expand_help(b)
    except (KeyError, TypeError, ValueError):
        return h


def champs_depuis(parser):
    """un champ (dictionnaire) par argument du parser, dans l'ordre de l'outil, sauf l'aide, la version et --lang"""
    res, vus, dests = [], set(), set()
    for a in parser._actions:
        if isinstance(a, (argparse._HelpAction, argparse._VersionAction)) or a.dest in ("help", "lang") or id(a) in vus:
            continue
        vus.add(id(a))
        mv = a.metavar if isinstance(a.metavar, str) else (" ".join(a.metavar) if a.metavar else "")
        opts = list(a.option_strings)
        if isinstance(a, argparse._AppendAction):
            genre = "multiple"
        elif isinstance(a, argparse.BooleanOptionalAction):
            genre = "tri"
        elif isinstance(a, argparse._StoreConstAction):   # 1.15.213 : store_true et store_false en sont des sous-classes ; --no-export / --allow-export de glb2html (store_const) etaient lus comme des champs texte
            genre = "flag"
        elif a.choices:
            genre = "choix"
        elif a.type is float or a.type is int:
            genre = "nombre"
        elif a.type is Path or metavar_chemin(mv) or a.dest in DEST_CHEMIN:
            genre = "chemin"
        else:
            genre = "texte"
        if genre in ("texte", "chemin", "nombre", "choix") and opts and a.nargs == "?":
            genre = "facultatif" if genre != "choix" else genre
        d = a.dest
        while d in dests:   # 1.15.213 : deux options peuvent poser la meme variable (--no-export / --allow-export) : chaque champ garde sa propre cle
            d += "#"
        dests.add(d)
        res.append({"dest": d, "options": opts, "genre": genre, "metavar": mv, "aide": aide_lisible(parser, a),
                    "defaut": texte_defaut(a), "choix": [str(c) for c in a.choices] if a.choices else [], "positionnel": not opts,
                    "obligatoire": bool(getattr(a, "required", False)) or (not opts and a.nargs is None),
                    "nombre": "int" if a.type is int else "float" if a.type is float else "", "ptype": a.type is Path})
    return res


def texte_aide(c):
    t = "  /  ".join(c["options"]) if c["options"] else c["dest"]
    if c["metavar"] and c["genre"] not in ("flag", "tri"):
        t += " " + c["metavar"]
    t += "\n" + (c["aide"] or "")
    if c["positionnel"]:
        t += "\n" + _tr("py.gui.positional")
    if c["genre"] == "flag":
        t += "\n" + _tr("py.gui.flag_on")
    elif c["genre"] == "tri":
        t += "\n" + _tr("py.gui.tri_hint")
    elif c["genre"] == "facultatif":
        t += "\n" + _tr("py.gui.optional_value")
    elif c["genre"] == "multiple":
        t += "\n" + _tr("py.gui.multi_hint")
    if c["choix"]:
        t += "\n" + _tr("py.gui.choices", ", ".join(c["choix"]))
    t += "\n" + (_tr("py.gui.default", c["defaut"]) if c["defaut"] != "" else _tr("py.gui.default_above") if defaut_dans_aide(c) else _tr("py.gui.default_none"))
    return t


# ---------------------------------------------------------------- valeurs, vérification, ligne de commande (sans fenêtre : testables)

def valeur_vide(c):
    """valeur d'un champ qu'on n'a pas touché"""
    return False if c["genre"] == "flag" else ("", False) if c["genre"] == "facultatif" else ""


def nom_champ(c):
    return c["options"][0] if c["options"] else c["dest"]


def verifier(champs, valeurs):
    """[(dest, texte)] : champ obligatoire vide, nombre illisible, valeur hors de la liste"""
    pb = []
    for c in champs:
        v = valeurs.get(c["dest"], valeur_vide(c))
        txt = (v[0] if isinstance(v, tuple) else v) if not isinstance(v, bool) else ""
        txt = txt.strip()
        if c["obligatoire"] and not txt and not (isinstance(v, tuple) and v[1]):
            pb.append((c["dest"], _tr("py.gui.problem_required", nom_champ(c))))
        elif txt and c["genre"] == "nombre":
            try:
                (int if c["nombre"] == "int" else float)(txt.replace(",", "."))
            except ValueError:
                pb.append((c["dest"], _tr("py.gui.problem_number", nom_champ(c), txt)))
        elif txt and c["genre"] == "choix" and txt not in c["choix"]:
            pb.append((c["dest"], _tr("py.gui.problem_choice", nom_champ(c), txt)))
    return pb


def construire(champs, valeurs):
    """liste d'arguments de l'outil : les arguments sans nom d'abord, puis les options ; un champ vide ou non touché n'écrit rien"""
    pos, opt = [], []
    for c in champs:
        v = valeurs.get(c["dest"], valeur_vide(c))
        o = c["options"][0] if c["options"] else None
        if c["genre"] == "flag":
            if v and o:
                opt.append(o)
            continue
        if c["genre"] == "tri":
            if v in ("yes", "no") and o:
                opt.append(o if v == "yes" else next((x for x in c["options"] if x.startswith("--no-")), "--no-" + o[2:]))
            continue
        if c["genre"] == "multiple":
            for ligne in (v or "").splitlines():
                ligne = ligne.strip()
                if ligne and o:
                    opt += [f"{o}={ligne}"] if ligne.startswith("-") else [o, ligne]
            continue
        seul = False
        if isinstance(v, tuple):
            v, seul = v
        v = (v or "").strip()
        if c["genre"] == "nombre":
            v = v.replace(",", ".")
        if not v and not seul:
            continue
        if not o:
            pos.append(v)
        elif not v:
            opt.append(o)
        elif v.startswith("-"):
            opt.append(f"{o}={v}")
        else:
            opt += [o, v]
    return pos + opt


def ligne_commande(fichier, args):
    q = subprocess.list2cmdline if os.name == "nt" else __import__("shlex").join
    return "python " + q([fichier] + list(args))


def lire_exemple(champs, args):
    """l'inverse de construire : les valeurs des champs pour une liste d'arguments de console ; ValueError si une option n'existe pas dans l'outil"""
    par_option = {o: c for c in champs for o in c["options"]}
    sans_nom = [c for c in champs if c["positionnel"]]
    vals, k, i = {}, 0, 0
    while i < len(args):
        a, v = args[i], None
        i += 1
        if a.startswith("--") and "=" in a:
            a, v = a.split("=", 1)
        c = par_option.get(a)
        if c is None:
            if a.startswith("-") or k >= len(sans_nom):
                raise ValueError(a)
            vals[sans_nom[k]["dest"]] = a
            k += 1
            continue
        d, genre = c["dest"], c["genre"]
        if genre == "flag":
            vals[d] = True
        elif genre == "tri":
            vals[d] = "no" if a.startswith("--no-") else "yes"
        else:
            if v is None:
                if genre == "facultatif" and (i >= len(args) or args[i].startswith("-")):
                    vals[d] = ("", True)
                    continue
                if i >= len(args):
                    raise ValueError(a)
                v = args[i]
                i += 1
            if genre == "multiple":
                vals[d] = (vals[d] + "\n" if d in vals else "") + v
            else:
                vals[d] = (v, False) if genre == "facultatif" else v
    return vals


# ---------------------------------------------------------------- la fenêtre

class _TexteVar:
    """un champ de texte à plusieurs lignes (option répétable) qui répond comme une variable tkinter : get, set, trace_add"""
    def __init__(self, w, rappel):
        self.w, self.rappel = w, rappel
        w.bind("<KeyRelease>", lambda e: rappel())

    def get(self):
        return self.w.get("1.0", "end").strip("\n")

    def set(self, v):
        self.w.delete("1.0", "end")
        self.w.insert("1.0", v)
        self.rappel()

    def trace_add(self, *a):
        pass


def fenetre(outils, tk, ttk, filedialog, depart=None):
    """crée la fenêtre ; outils = [(nom, chemin du fichier)] ; rend un objet : .root, .champs, .vars, .valeurs(), .changer(nom), .lancer() ..."""
    chemins = dict(outils)
    root = tk.Tk()
    appliquer_icone(root)
    root.title(_tr("py.gui.title", version_tag()))
    root.geometry("1000x760")
    root.minsize(760, 520)

    class F:
        pass
    f = F()
    f.root, f.vars, f.lignes, f.proc, f.file = root, {}, {}, None, queue.Queue()
    f.nom, f.chemin, f.champs, f.cache, f.desc = None, None, [], {}, {}

    # ---- haut : choix de l'outil, recherche et compteur
    haut = ttk.Frame(root, padding=(8, 6))
    haut.pack(fill="x")
    ttk.Label(haut, text=_tr("py.gui.tool")).pack(side="left")
    f.outil = tk.StringVar()
    f.choix_outil = ttk.Combobox(haut, textvariable=f.outil, state="readonly", width=26, values=[chemins[n].name for n, _c in outils])
    f.choix_outil.pack(side="left", padx=(4, 0))
    ttk.Label(haut, text="   " + _tr("py.gui.search")).pack(side="left")
    f.filtre = tk.StringVar()
    ttk.Entry(haut, textvariable=f.filtre, width=28).pack(side="left", padx=4)
    f.compteur = ttk.Label(haut, text="")
    f.compteur.pack(side="left", padx=10)
    f.fonction = ttk.Label(root, text="", justify="left", anchor="w", wraplength=960, padding=(8, 0, 8, 4))      # la fonction principale de l'outil choisi
    f.fonction.pack(fill="x")
    root.bind("<Configure>", lambda e: f.fonction.configure(wraplength=max(300, root.winfo_width() - 24)) if e.widget is root else None)
    ligne_ex = ttk.Frame(root, padding=(8, 0, 8, 4))
    ligne_ex.pack(fill="x")
    ttk.Label(ligne_ex, text=_tr("py.gui.examples")).pack(side="left")
    f.exemple = tk.StringVar()
    f.choix_exemple = ttk.Combobox(ligne_ex, textvariable=f.exemple, state="readonly", width=70)
    f.choix_exemple.pack(side="left", padx=(4, 0), fill="x", expand=True)
    f.liste_ex = []

    # ---- bas d'abord (pour qu'il garde sa place), puis le milieu qui s'étire
    bas = ttk.Frame(root, padding=(8, 4))
    bas.pack(side="bottom", fill="both")
    ttk.Label(bas, text=_tr("py.gui.help_title")).pack(anchor="w")
    f.aide = tk.Text(bas, height=4, wrap="word", state="disabled", relief="solid", borderwidth=1)
    f.aide.pack(fill="x", pady=(0, 4))
    ttk.Label(bas, text=_tr("py.gui.command")).pack(anchor="w")
    f.cmd = tk.Text(bas, height=3, wrap="word", state="disabled", relief="solid", borderwidth=1)
    f.cmd.pack(fill="x", pady=(0, 4))
    boutons = ttk.Frame(bas)
    boutons.pack(fill="x", pady=(0, 4))
    f.b_copier = ttk.Button(boutons, text=_tr("py.gui.copy"))
    f.b_lancer = ttk.Button(boutons, text=_tr("py.gui.run"))
    f.b_stop = ttk.Button(boutons, text=_tr("py.gui.stop"), state="disabled")
    f.b_reset = ttk.Button(boutons, text=_tr("py.gui.reset"))
    for b in (f.b_lancer, f.b_stop, f.b_copier, f.b_reset):
        b.pack(side="left", padx=(0, 6))
    f.etat = ttk.Label(boutons, text=_tr("py.gui.status_ready"))
    f.etat.pack(side="left", padx=10)
    ttk.Label(bas, text=_tr("py.gui.output")).pack(anchor="w")
    sortie = ttk.Frame(bas)
    sortie.pack(fill="both")
    f.sortie = tk.Text(sortie, height=7, wrap="word", state="disabled", relief="solid", borderwidth=1)
    ys = ttk.Scrollbar(sortie, orient="vertical", command=f.sortie.yview)
    f.sortie.configure(yscrollcommand=ys.set)
    f.sortie.pack(side="left", fill="both", expand=True)
    ys.pack(side="right", fill="y")

    # ---- milieu : les options, dans une zone qui défile
    milieu = ttk.Frame(root)
    milieu.pack(fill="both", expand=True, padx=8)
    cv = tk.Canvas(milieu, highlightthickness=0)
    sb = ttk.Scrollbar(milieu, orient="vertical", command=cv.yview)
    grille = ttk.Frame(cv)
    grille.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
    fen = cv.create_window((0, 0), window=grille, anchor="nw")
    cv.bind("<Configure>", lambda e: cv.itemconfigure(fen, width=e.width))
    cv.configure(yscrollcommand=sb.set)
    cv.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    def molette(e):
        cv.yview_scroll(-1 if (getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0) else 1, "units")
    root.bind_all("<MouseWheel>", molette)
    root.bind_all("<Button-4>", molette)
    root.bind_all("<Button-5>", molette)
    grille.columnconfigure(4, weight=1)

    def ecrire(widget, texte, ajout=False):
        widget.configure(state="normal")
        if not ajout:
            widget.delete("1.0", "end")
        widget.insert("end", texte)
        widget.configure(state="disabled")
        widget.see("end") if ajout else None

    def montrer_aide(c):
        ecrire(f.aide, texte_aide(c))

    def valeurs():
        v = {}
        for c in f.champs:
            x = f.vars[c["dest"]]
            if c["genre"] == "flag":
                v[c["dest"]] = bool(x.get())
            elif c["genre"] == "tri":
                v[c["dest"]] = {_tr("py.gui.tri_yes"): "yes", _tr("py.gui.tri_no"): "no"}.get(x.get(), "")
            elif c["genre"] == "facultatif":
                v[c["dest"]] = (x[0].get(), bool(x[1].get()))
            else:
                v[c["dest"]] = x.get()
        return v
    f.valeurs = valeurs

    def maj_commande(*_):
        if not f.champs:
            return
        pb = {d for d, _t in verifier(f.champs, valeurs())}
        for d, (marque, _c) in f.lignes.items():
            marque.configure(text="!" if d in pb else " ")      # le signe « ! » : l'état ne dépend pas de la couleur
        ecrire(f.cmd, ligne_commande(f.chemin.name, construire(f.champs, valeurs())))
    f.maj = maj_commande

    def choisir(var, dossier):
        p = filedialog.askdirectory() if dossier else filedialog.askopenfilename()
        if p:
            var.set(p)

    # ---- les lignes de l'outil choisi (refaites à chaque changement d'outil)
    def lignes_construire():
        for w in grille.winfo_children():
            w.destroy()
        f.vars, f.lignes = {}, {}
        for i, c in enumerate(f.champs):
            marque = ttk.Label(grille, text=" ", width=2, font=("TkDefaultFont", 10, "bold"))
            marque.grid(row=i, column=0, sticky="w")
            etiq = ttk.Label(grille, text="  /  ".join(c["options"]) if c["options"] else c["dest"], width=30, font="TkFixedFont", anchor="w")
            etiq.grid(row=i, column=1, sticky="w", padx=(0, 6))
            cases = [marque, etiq]
            extra = ttk.Frame(grille)
            extra.grid(row=i, column=3, sticky="w", padx=4)
            if c["genre"] == "flag":
                var = tk.BooleanVar(value=False)
                w = ttk.Checkbutton(grille, variable=var)
            elif c["genre"] == "tri":
                var = tk.StringVar(value=_tr("py.gui.tri_default"))
                w = ttk.Combobox(grille, textvariable=var, state="readonly", width=12, values=(_tr("py.gui.tri_default"), _tr("py.gui.tri_yes"), _tr("py.gui.tri_no")))
            elif c["genre"] == "choix":
                var = tk.StringVar(value="")
                w = ttk.Combobox(grille, textvariable=var, state="readonly", width=12, values=[""] + c["choix"])
            elif c["genre"] == "facultatif":
                t, seul = tk.StringVar(value=""), tk.BooleanVar(value=False)
                var = (t, seul)
                w = ttk.Entry(grille, textvariable=t)
                ttk.Checkbutton(extra, text=_tr("py.gui.alone"), variable=seul).pack(side="left")
            elif c["genre"] == "multiple":
                w = tk.Text(grille, height=3, width=40, relief="solid", borderwidth=1)
                var = _TexteVar(w, maj_commande)
            else:
                var = tk.StringVar(value="")
                w = ttk.Entry(grille, textvariable=var, width=14 if c["genre"] == "nombre" else 40)
            if a_boutons_fichier(c):
                vv = var[0] if isinstance(var, tuple) else var
                ttk.Button(extra, text=_tr("py.gui.browse_file"), command=lambda v=vv: choisir(v, False)).pack(side="left", padx=2)
                if not fichier_seul(c):
                    ttk.Button(extra, text=_tr("py.gui.browse_dir"), command=lambda v=vv: choisir(v, True)).pack(side="left", padx=2)
            w.grid(row=i, column=2, sticky="we" if c["genre"] in ("texte", "chemin", "facultatif", "multiple") else "w")
            cases += [w, extra]
            dfl = ttk.Label(grille, text=(_tr("py.gui.default", c["defaut"]) if c["defaut"] != "" else _tr("py.gui.default_in_help") if defaut_dans_aide(c) else ""), foreground="#555555", wraplength=180, justify="left")
            dfl.grid(row=i, column=4, sticky="w", padx=(6, 0))
            cases.append(dfl)
            for x in cases:
                x.bind("<Enter>", lambda e, c=c: montrer_aide(c), add="+")
            w.bind("<FocusIn>", lambda e, c=c: montrer_aide(c), add="+")
            f.vars[c["dest"]] = var
            f.lignes[c["dest"]] = (marque, cases)
            for v in (var if isinstance(var, tuple) else (var,)):
                v.trace_add("write", maj_commande)
        f.filtrer()

    def filtrer(*_):
        mot = f.filtre.get().strip().lower()
        n = 0
        for c in f.champs:
            if c["dest"] not in f.lignes:
                continue
            ok = (not mot) or mot in (" ".join(c["options"]) + " " + c["dest"] + " " + c["aide"]).lower()
            for x in f.lignes[c["dest"]][1]:
                x.grid() if ok else x.grid_remove()
            n += ok
        f.compteur.configure(text=_tr("py.gui.count", n, len(f.champs)))
    f.filtre.trace_add("write", filtrer)
    f.filtrer = filtrer

    def changer(nom):
        """affiche les options de l'outil `nom` (refusé pendant qu'un outil tourne) ; rend True si le changement a eu lieu"""
        if f.proc is not None or nom not in chemins:
            f.outil.set(f.chemin.name if f.chemin else "")
            return False
        chemin = chemins[nom]
        champs = f.cache.get(nom)
        if champs is None:
            parser = lire_parser(chemin, I18N_LANG)
            if parser is None:
                f.etat.configure(text=_tr("py.gui.read_error", chemin.name) + (" (" + lire_parser.erreur + ")" if getattr(lire_parser, "erreur", "") else ""))
                f.outil.set(f.chemin.name if f.chemin else "")
                return False
            champs = f.cache[nom] = champs_depuis(parser)
            f.desc[nom] = fonction_principale(parser.description)
        f.filtre.set("")      # avant le changement : le filtre se vide sur les lignes de l'outil précédent
        f.nom, f.chemin, f.champs = nom, chemin, champs
        f.outil.set(chemin.name)
        f.fonction.configure(text=(_tr("py.gui.function") + " " + f.desc[nom]) if f.desc.get(nom) else "")
        f.liste_ex = [(_tr(cle), args) for cle, args in EXEMPLES.get(nom, ())]
        f.choix_exemple.configure(values=[t for t, _a in f.liste_ex], state="readonly" if f.liste_ex else "disabled")
        f.exemple.set(_tr("py.gui.examples_pick") if f.liste_ex else "")
        lignes_construire()
        ecrire(f.aide, _tr("py.gui.help_none"))
        ecrire(f.sortie, "")
        f.etat.configure(text=_tr("py.gui.status_ready"))
        cv.yview_moveto(0)
        maj_commande()
        return True
    f.changer = changer
    f.choix_outil.bind("<<ComboboxSelected>>", lambda e: changer(next((n for n, c in outils if c.name == f.outil.get()), None)))

    # ---- boutons
    def copier():
        root.clipboard_clear()
        root.clipboard_append(ligne_commande(f.chemin.name, construire(f.champs, valeurs())))
        f.etat.configure(text=_tr("py.gui.status_copied"))
    f.b_copier.configure(command=copier)

    def effacer():
        for c in f.champs:
            x = f.vars[c["dest"]]
            if c["genre"] == "flag":
                x.set(False)
            elif c["genre"] == "tri":
                x.set(_tr("py.gui.tri_default"))
            elif c["genre"] == "facultatif":
                x[0].set("")
                x[1].set(False)
            else:
                x.set("")
    f.b_reset.configure(command=effacer)
    f.effacer = effacer

    def appliquer(vals):
        """remet dans les champs les valeurs rendues par lire_exemple"""
        for c in f.champs:
            if c["dest"] not in vals:
                continue
            v, x = vals[c["dest"]], f.vars[c["dest"]]
            if c["genre"] == "flag":
                x.set(bool(v))
            elif c["genre"] == "tri":
                x.set({"yes": _tr("py.gui.tri_yes"), "no": _tr("py.gui.tri_no")}.get(v, _tr("py.gui.tri_default")))
            elif c["genre"] == "facultatif":
                x[0].set(v[0])
                x[1].set(bool(v[1]))
            else:
                x.set(v)

    def choisir_exemple(_e=None):
        i = f.choix_exemple.current()
        if f.proc is not None or not 0 <= i < len(f.liste_ex):
            return
        titre, args = f.liste_ex[i]
        try:
            vals = lire_exemple(f.champs, args)
        except ValueError as e:
            f.etat.configure(text=_tr("py.gui.example_invalid", e))
            return
        effacer()
        f.filtre.set("")
        appliquer(vals)
        ecrire(f.aide, titre + "\n" + _tr("py.gui.example_hint"))
        f.etat.configure(text=_tr("py.gui.example_loaded"))
        maj_commande()
    f.choisir_exemple = choisir_exemple
    f.choix_exemple.bind("<<ComboboxSelected>>", choisir_exemple)

    def lire(proc):
        for ligne in iter(proc.stdout.readline, b""):
            f.file.put(("txt", ligne.decode("utf-8", "replace")))
        f.file.put(("fin", proc.wait()))

    def pomper():
        try:
            while True:
                genre, x = f.file.get_nowait()
                if genre == "txt":
                    ecrire(f.sortie, x, ajout=True)
                else:
                    f.proc = None
                    f.b_lancer.configure(state="normal")
                    f.b_stop.configure(state="disabled")
                    f.choix_outil.configure(state="readonly")
                    f.choix_exemple.configure(state="readonly" if f.liste_ex else "disabled")
                    f.etat.configure(text=_tr("py.gui.status_done", x))
                    return
        except queue.Empty:
            pass
        if f.proc is not None:
            root.after(80, pomper)

    def lancer(_e=None):
        if f.proc is not None:
            return
        pb = verifier(f.champs, valeurs())
        if pb:
            f.etat.configure(text=_tr("py.gui.status_invalid", " ; ".join(t for _d, t in pb)))
            maj_commande()
            return
        args = construire(f.champs, valeurs())
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", WEB3D_LANG=I18N_LANG)
        kw = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
        ecrire(f.sortie, "> " + ligne_commande(f.chemin.name, args) + "\n")
        try:
            f.proc = subprocess.Popen([sys.executable, str(f.chemin)] + args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, **kw)
        except OSError as e:
            f.proc = None
            ecrire(f.sortie, _tr("py.gui.start_failed", e), ajout=True)
            return
        f.b_lancer.configure(state="disabled")
        f.b_stop.configure(state="normal")
        f.choix_outil.configure(state="disabled")
        f.choix_exemple.configure(state="disabled")
        f.etat.configure(text=_tr("py.gui.status_running"))
        threading.Thread(target=lire, args=(f.proc,), daemon=True).start()
        root.after(80, pomper)
    f.lancer = lancer
    f.b_lancer.configure(command=lancer)
    root.bind("<Control-Return>", lancer)

    def arreter():
        if f.proc is not None:
            f.proc.terminate()
            f.etat.configure(text=_tr("py.gui.status_stopped"))
    f.b_stop.configure(command=arreter)

    def fermer():
        if f.proc is not None:
            f.proc.terminate()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", fermer)

    changer(depart if depart in chemins else outils[0][0])
    return f


# ---------------------------------------------------------------- raccourcis (Windows : fichiers .lnk sur le bureau)

def dossier_bureau(dossier=None):
    """le dossier demandé ; sinon le bureau de Windows (demandé à PowerShell : il suit une redirection OneDrive) ; à défaut ~/Desktop"""
    if dossier:
        return Path(dossier).expanduser()
    if os.name == "nt":
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Environment]::GetFolderPath('Desktop')"], capture_output=True, text=True, timeout=30)
            if r.returncode == 0 and r.stdout.strip():
                return Path(r.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    return Path.home() / "Desktop"


def fonction_principale(description):
    """la fonction de l'outil, d'après la description de son parseur, sans le début « nom 1.10.3 (jj/mm/aaaa), empreinte ab12cd34 : » ; '' si la description est vide"""
    t = " ".join((description or "").split())
    m = re.match(r"^[^:]{0,120}?\s*:\s+(.+)$", t)
    return (m.group(1) if m else t).strip()


def appliquer_icone(root):
    """donne l'icône du projet (favicon.ico) à la fenêtre ; rend True si elle est appliquée. Windows : iconbitmap (l'ICO est lu tel quel) ;
    ailleurs : Tk ne lit pas l'ICO, l'image est lue par Pillow s'il est là (sinon l'icône par défaut reste). Jamais d'erreur : une icône manquante n'arrête pas le lanceur"""
    ico = trouver_icone()
    if ico is None:
        return False
    try:
        if sys.platform.startswith("win"):
            root.iconbitmap(default=str(ico))
            return True
        from PIL import Image, ImageTk
        with Image.open(str(ico)) as im:
            im.load()
            photo = ImageTk.PhotoImage(im.convert("RGBA"), master=root)
        root.iconphoto(True, photo)
        root._icone_img = photo      # Tk ne garde pas l'image : sans cette référence elle disparaît
        return True
    except Exception:
        return False


def trouver_icone():
    """l'icône du projet (favicon.ico, la même image que « Réalisé avec Web_3d ») : à côté de ce script (dist), sinon dans src/ ; None si absente"""
    ici = Path(__file__).resolve().parent
    for p in (ici / "favicon.ico", ici.parent / "dist" / "favicon.ico", ici.parent / "src" / "favicon.ico"):
        if p.is_file():
            return p
    return None


def raccourcis_prevus(dossier):
    """[(fichier .lnk, arguments)] : un raccourci pour la fenêtre (premier outil), puis un par outil trouvé à côté de ce script"""
    ce_script = str(Path(__file__).resolve())
    prevus = [(Path(dossier) / (_tr("py.gui.sc_name_all") + ".lnk"), [ce_script])]
    for nom, fichier in OUTILS:
        if trouver_outil(fichier) is not None:
            prevus.append((Path(dossier) / ("Web_3d - " + nom + ".lnk"), [ce_script, "--tool", nom]))
    return prevus


def _ps(s):
    """chaîne PowerShell entre apostrophes : l'apostrophe se double"""
    return "'" + str(s).replace("'", "''") + "'"


def script_powershell(prevus, programme, depart, icone=None):
    """texte du script PowerShell qui crée les raccourcis ; le programme est pythonw.exe (pas de fenêtre console) ; icone : fichier .ico (sinon l'icône de Python)"""
    lignes = ["$ErrorActionPreference = 'Stop'", "$sh = New-Object -ComObject WScript.Shell"]
    for lnk, args in prevus:
        lignes += ["$s = $sh.CreateShortcut(" + _ps(lnk) + ")", "$s.TargetPath = " + _ps(programme),
                   "$s.Arguments = " + _ps(subprocess.list2cmdline(args)), "$s.WorkingDirectory = " + _ps(depart),
                   "$s.Description = " + _ps(_tr("py.gui.sc_desc"))] + (["$s.IconLocation = " + _ps(str(icone) + ",0")] if icone else []) + ["$s.Save()"]
    return "\r\n".join(lignes) + "\r\n"


def gerer_raccourcis(creer, dossier, simuler):
    """crée (ou, avec creer=False, supprime) les raccourcis ; rend le code de sortie : 0 bon, 1 échec, 2 pas sous Windows"""
    if creer and os.name != "nt" and not simuler:
        print(_tr("py.gui.sc_windows_only"))
        return 2
    dossier = dossier_bureau(dossier)
    prevus = raccourcis_prevus(dossier)
    if not creer:
        n = 0
        for lnk, _a in prevus:
            if lnk.is_file():
                n += 1
                print(_tr("py.gui.sc_would_remove" if simuler else "py.gui.sc_removed", lnk))
                if not simuler:
                    lnk.unlink()
        print(_tr("py.gui.sc_summary_remove", n, dossier))
        return 0
    programme = Path(sys.executable).with_name("pythonw.exe") if os.name == "nt" else Path(sys.executable)
    if os.name == "nt" and not programme.is_file():
        print(_tr("py.gui.sc_console"))
        programme = Path(sys.executable)
    icone = trouver_icone()
    print(_tr("py.gui.sc_icon", icone) if icone else _tr("py.gui.sc_no_icon"))
    for lnk, args in prevus:
        print(_tr("py.gui.sc_would_create" if simuler else "py.gui.sc_create", lnk, subprocess.list2cmdline([str(programme)] + args)))
    if simuler:
        print(_tr("py.gui.sc_summary_dry", len(prevus), dossier))
        return 0
    dossier.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        ps1 = Path(tmp) / "raccourcis.ps1"
        ps1.write_text(script_powershell(prevus, programme, Path(__file__).resolve().parent, icone), encoding="utf-8-sig")   # BOM : PowerShell 5 lit ainsi les accents des chemins
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)], capture_output=True, text=True)
    if r.returncode != 0:
        print(_tr("py.gui.sc_ps_fail", (r.stderr or r.stdout).strip()))
        return 1
    print(_tr("py.gui.sc_summary_done", len(prevus), dossier))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.gui.desc", version_tag()), epilog=_tr("py.gui.epilog"),
                                 formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"web3d_gui {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("--tool", choices=[n for n, _f in OUTILS], default=OUTILS[0][0], metavar="NAME", help=_tr("py.gui.help.tool", ", ".join(n for n, _f in OUTILS)))
    ap.add_argument("--shortcuts", action="store_true", help=_tr("py.gui.help.shortcuts"))
    ap.add_argument("--remove-shortcuts", action="store_true", help=_tr("py.gui.help.remove_shortcuts"))
    ap.add_argument("--shortcuts-folder", metavar="FOLDER", help=_tr("py.gui.help.shortcuts_folder"))
    ap.add_argument("--dry-run", action="store_true", help=_tr("py.gui.help.dry_run"))
    a = ap.parse_args(argv)
    if a.shortcuts or a.remove_shortcuts:
        return gerer_raccourcis(a.shortcuts and not a.remove_shortcuts, a.shortcuts_folder, a.dry_run)
    try:
        import tkinter as tk
        from tkinter import filedialog, ttk
    except ImportError:
        print(_tr("py.gui.no_tk"))
        return 2
    trouves = [(nom, p) for nom, fichier in OUTILS for p in [trouver_outil(fichier)] if p is not None]
    if not trouves:
        print(_tr("py.gui.no_tool", OUTILS[0][1]))
        return 1
    f = fenetre(trouves, tk, ttk, filedialog, depart=a.tool)
    f.root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
