#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
presence_server - serveur de présence pour les pages générées par glb2html.

Modération : tape des commandes dans cette console (liste, ejecter, bannir, bans, debannir ; « aide » pour le détail).
Relaie les positions des visiteurs en promenade, leurs messages de chat, et les "spectateurs"
(visiteurs en vue globale qui voient les autres sans apparaître).
Noms réservés : chaque navigateur a une clé aléatoire ; le premier à prendre un nom le garde,
les suivants reçoivent "Nom#CODE" (code court dérivé de leur clé). Pas de compte, pas de mot de passe.

Installation :  pip install websockets
Lancement    :  python presence_server.py
                python presence_server.py --log presence.log --log-days 30
                python presence_server.py --cert fullchain.pem --key privkey.pem      (wss:// directement)
                python presence_server.py --proxy-header X-Forwarded-For              (derrière nginx / caddy / Cloudflare)

Journal (--log) : une ligne par évènement, dates JJ/MM/AAAA, fichier tourné chaque nuit (--log-days jours conservés).
Les adresses IP y sont masquées par défaut (--log-ip hash) ; chat et pseudos y figurent : informe tes visiteurs
et limite la durée de conservation (données personnelles).

Journal des visites (--visits, v48) : une ligne JSON par visite (salon, arrivée, durée, temps de promenade, empreinte du
navigateur ; pseudo seulement avec --visits-names ; jamais d'IP). Le créateur d'une région le consulte depuis sa page
(adresse suivie de #visits) avec la clé donnée par la commande de console « visits-key ROOM ».

Créateurs (--creators, v51) : fichier JSON relu à chaud ; chaque créateur déclare les origines de ses pages (adresses
https://nom.exemple) et un préfixe de salon (« alice. ») ; une page d'une autre origine, ou un salon hors du préfixe,
est refusée avec une raison que la page affiche. Sans --creators, tout le monde est accepté comme avant.
"""
from __future__ import annotations

VERSION = "1.17.35 (01/01/2027)"
MARK = "9be52063"      # empreinte du fichier fabrique, calculee et inscrite par build.py ; reste telle quelle si on lance src/

import argparse
import asyncio
import base64
import collections
import colorsys
import hashlib
import hmac
import ipaddress
import json
import logging
import logging.handlers
import math
import os
import random
import re
import secrets
import signal
import ssl
import sys
import tempfile
import threading
import time
import unicodedata

import websockets

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden","py.presence.0_1_20_jusqu_au_2":"  {0}. {1:<20} bis zum {2:<17} {3}","py.presence.0_1_2_autres_appareils_du":" · {0}://{1}:{2} (andere Geräte im Netzwerk)","py.presence.0_ejecte":"{0} hinausgeworfen","py.presence.0_id_1_cle_2_ip":"{0} [ID {1}, Schlüssel {2}, IP {3}]","py.presence.adresses_ip_dans_le_journal_masquees":"IP-Adressen im Protokoll: maskiert (Standard), im Klartext oder nicht vorhanden","py.presence.aucun_bannissement":"(keine Sperren)","py.presence.ban_ip":"gesperrt (IP)","py.presence.banned":"gesperrt","py.presence.banned_line":"{0} gesperrt ({1})","py.presence.bannissement_de_0_leve":"Sperre von {0} aufgehoben","py.presence.certificat_tls_wss":"TLS-Zertifikat (wss://)","py.presence.chat":"Chat","py.presence.cle_0_ip_1":"Schlüssel {0} IP {1}","py.presence.cle_privee_tls":"privater TLS-Schlüssel","py.presence.commande_inconnue_0_tape_aide":"unbekannter Befehl: {0} (gib „aide“ ein)","py.presence.commandes_tape_les_ici_puis_entree":"Befehle (hier eingeben, dann Eingabetaste):\n  liste                           verbundene Besucher (Nr., Name, Rolle, Raum, Dauer, IP)\n  ejecter <Nr|Name> [Grund]       trennt den Besucher (er kann zurückkehren)\n  bannir <Nr|Name> [Minuten] [Grund]   wirft hinaus und sperrt seinen Schlüssel und seine IP (IPv6: sein /64-Präfix; Standard 60 Min.; 0 = dauerhaft)\n  bans                            laufende Sperren\n  debannir <Nr aus bans>          hebt eine Sperre auf\n  rooms                           bekannte Räume: verbunden, Besuche, Schlüssel (genaue Groß-/Kleinschreibung)\n  visits-key <Raum> [off]         Schlüssel des Besuchsprotokolls eines Raums (neuer Schlüssel, oder off zum Entfernen; allein: Liste)\n  creators                        Ersteller (Datei --creators neu gelesen): Präfix, Status, offene Räume, Spaziergänger, Herkunft\n  oublier <Pseudonym>             gibt ein reserviertes Pseudonym frei (sein Besitzer verliert es; wer es zuerst verlangt, erhält es)\n  pseudos [Filter]                listet die reservierten Pseudonyme auf (Code #XXXX des Besitzers, letzter Besuch, Ablauf)\n  orateurs                        je Raum: Redner, Mikrofone des Publikums, von einem DJ stummgeschaltete Mikrofone\n  orateur <Nr|Name>               erteilt diesem Besucher das Wort (in seinem Raum)\n  orateur off <Raum>              entfernt den Redner aus dem Raum\n  muet <Raum> on|off              schaltet die Mikrofone des Publikums aus oder wieder ein (ein Redner oder ein DJ ist nötig)\n  version                         Versionsnummer und Revision dieser Datei\n  aide                            diese Meldung\n  (ein Name mit Leerzeichen: die Nr. aus „liste“ verwenden)","py.presence.comportement_inapproprie":"unangemessenes Verhalten","py.presence.connexions_simultanees_par_adresse_ip":"gleichzeitige Verbindungen pro IP-Adresse (IPv6: pro /64-Präfix)","py.presence.debut":"Beginn","py.presence.deconnexion":"Trennung","py.presence.definitif":"dauerhaft","py.presence.delai_mini_entre_deux_messages_d":"Mindestabstand zwischen zwei Nachrichten eines Besuchers (s)","py.presence.derniers_messages_rejoues_aux_nouveaux_arriv":"letzte Nachrichten, die Neuankömmlingen erneut gezeigt werden (Standard 200; 0 = keine); die ältesten werden in Paketen von 50 angefordert (Nachricht history)","py.presence.derriere_un_reverse_proxy_en_tete":"hinter einem Reverse-Proxy: Header mit der echten IP des Besuchers (z. B. X-Forwarded-For, CF-Connecting-IP); nur aktivieren, wenn der Server ausschließlich über diesen Proxy erreichbar ist","py.presence.duree_0_min_1_02d_s":"Dauer {0} Min. {1:02d} s","py.presence.ejecte_par_l_hote":"vom Host hinausgeworfen","py.presence.erreur_de_commande_0":"[Befehlsfehler] {0}","py.presence.ev.ban":"Sperre","py.presence.ev.connect":"Verbindung","py.presence.ev.end":"Ende","py.presence.ev.kick":"Hinauswurf","py.presence.ev.name":"Name","py.presence.ev.refuse":"Ablehnung","py.presence.ev.empty":"leer","py.presence.ev.http":"HTTP-Anfrage","py.presence.empty":"Verbindung geöffnet und ohne Anfrage wieder geschlossen ({0} seit der letzten Zeile dieser Adresse; Vorverbindung eines Browsers, Portprüfung oder Roboter: harmlos)","py.presence.http":"GET {1}, Host {2}, Agent {3}: das ist keine WebSocket-Öffnung ({4}) ({0} seit der letzten Zeile dieser Adresse; Browser, der die Serveradresse öffnet, Roboter oder Test: harmlos)","py.presence.ev.raw":"unlesbare Anfrage","py.presence.raw":"{1}, Anfang „{2}“ ({0} seit der letzten Zeile dieser Adresse; Roboter, der den Port abtastet: harmlos)","py.presence.rawkind.misc":"keine HTTP-Anfrage","py.presence.rawkind.rdp":"Abtastung des Windows-Remotedesktops (RDP)","py.presence.rawkind.tls":"verschlüsselte Verbindung (https) an einem Port ohne Verschlüsselung","py.presence.ev.walk":"Spaziergang","py.presence.fichier_de_bannissements_illisible_0_ignore":"[!] Sperrdatei nicht lesbar ({0}): ignoriert","py.presence.fichier_de_journal_tourne_chaque_nuit":"Protokolldatei (jede Nacht rotiert); relativer Pfad = Ordner des Skripts","py.presence.fichier_des_bannissements_chemin_relatif_dos":"Datei der Sperren; relativer Pfad = Ordner des Skripts","py.presence.help.host":"Lauschadresse (0.0.0.0 = alle Schnittstellen; 127.0.0.1 = nur dieser Rechner)","py.presence.help.maxtotal":"gleichzeitige Verbindungen insgesamt, alle Räume zusammen","py.presence.help.port":"Lauschport der Besucher","py.presence.history_days":"Tage an Nachrichten, die beim Start aus --history-file neu gelesen und behalten werden (Standard 30; 0 = alles behalten)","py.presence.history_file":"Verlaufsdatei des Chats (eine JSON-Zeile pro Nachricht: Uhrzeit, Pseudonym, Text, Raum; nie die IP-Adresse): beim Start neu gelesen, um den Verlauf zwischen zwei Neustarts zu behalten; standardmäßig deaktiviert. Es handelt sich um personenbezogene Daten","py.presence.history_loaded":"Verlauf: {0} Nachricht(en) neu gelesen, {1} ignoriert oder zu alt ({2})","py.presence.history_write_error":"Verlauf: Schreiben nicht möglich ({0})","py.presence.jours_de_journal_conserves":"aufbewahrte Protokolltage","py.presence.leve":"aufgehoben","py.presence.limite_de_connexions_par_ip":"Verbindungsgrenze pro IP","py.presence.list_line":"  Nr.{0:<4} {1:<26} {2:<10} Raum={3:<16} {4} Min. {5:02d} s   IP {6}","py.presence.log_line":"{0:<11} | Raum={1} | {2}","py.presence.longueur_max_d_un_message_de":"maximale Länge einer Chat-Nachricht","py.presence.messages_max_par_fenetre_de_10":"maximale Nachrichten pro 10-s-Fenster und Besucher","py.presence.moderation_tape_aide_pour_la_liste":"Moderation: „aide“ eingeben für die Liste der Befehle (liste, ejecter, bannir, bans, debannir, oublier, pseudos, rooms, visits-key, creators, orateurs, orateur, muet, version)","py.presence.nobody":"(niemand)","py.presence.noms_interdits_a_la_reservation_separes":"für die Reservierung verbotene Namen, durch Kommas getrennt (z. B. admin,moderator)","py.presence.old_name":"früher: {0}","py.presence.origines_autorisees_separees_par_des_virgule":"erlaubte Herkunftsadressen, durch Kommas getrennt (Standard: alle)","py.presence.personne_ne_correspond_a_0_tape":"niemand entspricht „{0}“ (gib „liste“ ein)","py.presence.plusieurs_visiteurs_correspondent_utilise_le":"mehrere Besucher passen, die Nr. verwenden:","py.presence.promeneur_0_dans_le_salon":"Spaziergänger ({0} im Raum)","py.presence.promeneurs_max_par_salon":"maximale Spaziergänger pro Raum","py.presence.registre_des_noms_reserves_vide_en":"Register der reservierten Namen (leer = nur im Speicher); relativer Pfad = Ordner des Skripts","py.presence.registre_illisible_0_demarrage_a_vide":"[!] Register nicht lesbar ({0}): Start mit leerem Register","py.presence.role.spectator":"Zuschauer","py.presence.role.walker":"Spaziergänger","py.presence.salon_plein":"Raum voll","py.presence.serveur_adresse_a_donner_a_presence":"Server | an --presence-url zu übergebende Adresse: {0}://{1}:{2}","py.presence.serveur_adresses_a_donner_a_presence":"Server | an --presence-url zu übergebende Adressen: {0}://127.0.0.1:{1} (dieser Rechner)","py.presence.serveur_de_presence_glb2html_websocket":"presence_server.py {0}: Anwesenheitsserver von glb2html (WebSocket): Besucher, Chat, Moderation.","py.presence.serveur_journal_0_registre_des_noms":"Server | Protokoll: {0} | Namensregister: {1}","py.presence.serveur_n_utilise_jamais_0_0":"Server | niemals 0.0.0.0 in --presence-url verwenden: das ist eine Lauschadresse, kein Ziel","py.presence.star_hint":"Server | oder {0}://*:{1}: derselbe Name wie die Seite, die sich verbindet (empfohlen, wenn deine Seiten über mehrere Adressen geöffnet werden: localhost, Netzwerk, öffentlicher Name)","py.presence.serveur_presence_server_0_ecoute_sur":"Server | presence_server {0} | lauscht auf {1}:{2}  (Strg+C zum Beenden)","py.presence.spectateurs_vue_globale_max_tous_salons":"maximale Zuschauer (Gesamtansicht), alle Räume","py.presence.spectator_paren":"(Zuschauer)","py.presence.trop_de_messages_patiente_quelques_secondes":"Zu viele Nachrichten, warte einige Sekunden.","py.presence.trop_de_spectateurs":"zu viele Zuschauer","py.presence.un_nom_non_utilise_depuis_ce":"ein seit dieser Anzahl Tage nicht benutzter Name wird freigegeben","py.presence.until_date":"bis zum {0}","py.presence.usage_ban":"Verwendung: bannir <Nr|Name> [Minuten] [Grund]","py.presence.usage_kick":"Verwendung: ejecter <Nr|Name> [Grund]","py.presence.usage_unban":"Verwendung: debannir <Nr aus „bans“>","py.presence.ev.forget":"Pseudonym freigegeben","py.presence.forget_done":"Pseudonym „{0}“ freigegeben: der erste Browser, der es verlangt, erhält es","py.presence.forget_logged":"früherer Besitzer #{0}","py.presence.forget_none":"kein reserviertes Pseudonym entspricht „{0}“","py.presence.forget_online":"(sein früherer Besitzer ist verbunden: sein angezeigter Name ändert sich erst bei seiner nächsten Verbindung)","py.presence.usage_forget":"Verwendung: oublier <Pseudonym>   (das Pseudonym beliebig: Groß-/Kleinschreibung, Akzente und Leerzeichen spielen keine Rolle)","py.presence.names_head":"reservierte Pseudonyme ({0}):","py.presence.names_line":"  {0} #{1}  letzter Besuch {2}, frei am {3}, wenn ungenutzt{4}","py.presence.names_none":"(kein reserviertes Pseudonym)","py.presence.names_online":"(verbunden)","py.presence.zone":"Zone","py.presence.radio":"Radio","py.presence.radio.ask":"Titel für {0} angefordert","py.presence.radio.notlisted":"Adresse nicht in --radios, kein Titel: {0}","py.presence.radio.title":"Titel „{0}“","py.presence.radio.none":"kein Titel: {0}","py.presence.radio.nometa":"der Stream sendet keine ICY-Metadaten (icy-metaint: {0})","py.presence.radio.short":"Stream vor dem Metadatenblock abgebrochen ({0} Bytes von {1} gelesen)","py.presence.radio.notitle":"Metadatenblock ohne StreamTitle: {0}","py.presence.radio.empty":"leerer Titel im Stream (das Radio schreibt seine Titel dort nicht hinein)","py.presence.help.visits":"Datei des Besuchsprotokolls (eine JSON-Zeile pro Besuch, ohne IP; leer = kein Protokoll; Pfad relativ zum Ordner des Skripts)","py.presence.help.visits_days":"in diesem Protokoll aufbewahrte Besuchstage (0 = alle)","py.presence.help.visits_names":"vermerkt im Besuchsprotokoll auch das Pseudonym der Besucher (Spaziergänger und Besucher in der Gesamtansicht, wenn ihre Seite eines sendet)","py.presence.help.visits_keys":"Datei der Zugriffsschlüssel zum Besuchsprotokoll (nur Fingerabdrücke, Pfad relativ zum Ordner des Skripts)","py.presence.help.visits_keys_note":"Datei, in die jeder mit „visits-key“ erzeugte Schlüssel zusätzlich IM KLARTEXT geschrieben wird (Datum, Raum, Schlüssel), um ihn wiederzufinden; leer (Standard): nichts wird geschrieben; auf dem Server-Rechner aufbewahren, nur für dich lesbar","py.presence.ev.visits":"Besuche","py.presence.visits.rate":"zu viele Schlüsselversuche","py.presence.visits.badkey":"Schlüssel abgelehnt","py.presence.visits.granted":"Zusammenfassung gesendet","py.presence.visits.yes":"ja","py.presence.visits.no":"nein","py.presence.visits_on":"Server: Besuchsprotokoll {0} (aufbewahrt {1} Tage, 0 = alle; Pseudonyme: {2})","py.presence.radios_on":"Server: Titel der Radios für {0} Adresse(n) von {1}, alle {2} s","py.presence.radios_off":"Server: keine Radiotitel (Option --radios DATEI)","py.presence.radios.missing":"Radiodatei fehlt: {0} (keine Titel)","py.presence.radios.bad":"Radiodatei nicht lesbar: {0} ({1}); die vorherige Liste bleibt erhalten","py.presence.map_names_on":"Server: die Pseudonyme werden den Karten gegeben, die den Schlüssel --map-names-key vorweisen (höchstens 5 abgelehnte Schlüssel pro Minute und Adresse)","py.presence.help.map_names_key":"gibt das Pseudonym der Spaziergänger und der Besucher in der Gesamtansicht an Karten, die mit diesem Schlüssel geöffnet wurden (carte.html#pseudos=SCHLÜSSEL; mindestens 8 Zeichen)","py.presence.help.guide_key":"Schlüssel des KI-Führers (orbia.py): Nur er kommt damit herein; er zählt weder zu den Besuchern noch zu den Grenzen, und niemand kann seinen Namen nehmen (mindestens 8 Zeichen)","py.presence.help.guide_name":"Name des KI-Führers (Standard: Orbia)","py.presence.guide_key_short":"--guide-key: mindestens {0} Zeichen","py.presence.guide_on":"KI-Führer: {0}, erwartet mit seinem Schlüssel","py.presence.ev.guide":"KI-Führer","py.presence.help.max_names":"höchstens so viele reservierte Pseudonyme im Register (Standard 10000): darüber behält ein Neuankömmling einen Namen mit Suffix (#Code), nicht reserviert","py.presence.help.map_names":"alte Option (1.3.1), ohne Wirkung (eine Warnung sagt es): --map-names-key SECRET verwenden","py.presence.map_key_short":"--map-names-key: der Schlüssel muss mindestens {0} Zeichen haben","py.presence.map_names_old":"--map-names gibt es nicht mehr: die Pseudonyme der Karte sind durch einen Schlüssel geschützt (--map-names-key SECRET); es wird kein Pseudonym vergeben","py.presence.ev.mapnames":"Pseudonyme der Karte","py.presence.visits_write_err":"Besuchsprotokoll {0}: Schreiben nicht möglich ({1})","py.presence.vkey.unreadable":"Datei der Besuchsschlüssel nicht lesbar: {0} (Start ohne Schlüssel)","py.presence.help.no_trust_creator":"verlangt den Raumschlüssel auch für eine Seite, deren config.json \"Creator\" angibt (standardmäßig steuert eine solche Seite DJ, Lichter, Nacht, Moderation und Besuchsprotokoll ihres Raums, als hätte sie den Schlüssel)","py.presence.objs.write":"Objekte des Raums {0}: Schreiben nicht möglich ({1})","py.presence.help.objects_dir":"Ordner, in den der Server pro Raum die geänderten Objekte schreibt, die der Ersteller behält (verschoben, gelöscht, Phantom, importiert; Neuankömmlinge erhalten sie); Änderungen von Besuchern bleiben im Speicher und werden vergessen, wenn der Raum leer ist; leer: nur im Speicher (beim Beenden verloren); Standard: presence_objets neben dem Skript","py.presence.help.avatar_max_mb":"maximale Größe in MB des persönlichen Avatars eines Besuchers, der den anderen gezeigt wird (Standard 20, höchstens 100; 0: keine persönlichen Avatare); während seines Besuchs im Speicher, nie auf der Festplatte","py.presence.ev.avatar":"Avatar","py.presence.avatar.size":"{0} MB","py.presence.help.import_max_mb":"maximale Größe in MB einer von einem Ersteller importierten und mit den anderen Besuchern geteilten GLB (Standard 50, höchstens 50)","py.presence.help.import_room_mb":"maximale Gesamtgröße der gespeicherten importierten GLB pro Raum in MB (Standard 2048)","py.presence.help.import_max_count":"maximale Anzahl gespeicherter importierter GLB pro Raum (Standard 500)","py.presence.help.creators":"Datei der zugelassenen Ersteller (Herkunft ihrer Seiten, Raumpräfix, Grenzen; im laufenden Betrieb neu gelesen, Pfad relativ zum Ordner des Skripts); fehlt sie: alle werden akzeptiert","py.presence.help.radios":"JSON-Datei: Liste der Radio-Stream-Adressen, deren Titel der Server für die Seiten liest (Radiozonen); ohne die Option kein Titel","py.presence.help.radios_every":"mit --radios: Sekunden zwischen zwei Lesevorgängen des Titels eines gehörten Streams (Standard 30, mindestens 5)","py.presence.cr.bad":"Ersteller: Eintrag {0} ignoriert (ID fehlt oder ist ungültig: Buchstaben, Ziffern, - und _, höchstens 32)","py.presence.cr.badprefix":"Ersteller: Eintrag {0} ignoriert (Präfix {1} ungültig: Buchstaben, Ziffern, Leerzeichen, - und _, ohne Punkt)","py.presence.cr.dup":"Ersteller: Eintrag {0} ignoriert ({1} bereits von einem früheren Eintrag verwendet)","py.presence.cr.nulljson":"Ersteller: {0}: Herkunft null ohne Anführungszeichen geschrieben, ignoriert (\"null\" in Anführungszeichen schreiben für eine von der Festplatte geöffnete Seite)","py.presence.cr.origindup":"Ersteller: die Herkunft {0} gehört bereits {1}, für {2} ignoriert","py.presence.cr.missing":"Erstellerdatei fehlt: {0}; jede Verbindung wird abgelehnt, solange sie nicht existiert","py.presence.cr.unreadable":"Erstellerdatei nicht lesbar: {0} ({1}); vorherige Liste beibehalten","py.presence.cr.loaded":"Ersteller: {0} aus {1} gelesen","py.presence.cr.on":"Server: Ersteller {0} ({1}); eine Seite anderer Herkunft wird abgelehnt","py.presence.cr.off":"keine Erstellerdatei (den Server mit --creators DATEI starten): alle Seiten werden akzeptiert","py.presence.cr.none":"kein gültiger Ersteller in {0}: jede Verbindung wird abgelehnt","py.presence.cr.line":"  {0:<16} Präfix: {1}   {2}   offene Räume: {3}{4}   Spaziergänger: {5}{6}","py.presence.cr.noprefix":"(keine: alle anderen Räume)","py.presence.cr.active":"aktiv","py.presence.cr.suspended":"gesperrt","py.presence.cr.max":" / höchstens {0}","py.presence.cr.origins":"      Herkunft: {0}","py.presence.cr.noorigin":"(keine)","py.presence.cr.refuse.origin":"nicht deklarierte Herkunft: {0}","py.presence.cr.refuse.off":"Ersteller {0} gesperrt","py.presence.cr.refuse.room":"Raum {0} außerhalb der Räume von {1}","py.presence.cr.refuse.rooms":"{0}: bereits {1} Räume geöffnet","py.presence.vkey.none":"kein Schlüssel für das Besuchsprotokoll","py.presence.vkey.line":"  Raum „{0}“: Schlüssel erstellt am {1}","py.presence.vkey.unknown":"kein Schlüssel für den Raum „{0}“","py.presence.vkey.off":"Schlüssel des Raums „{0}“ entfernt","py.presence.vkey.note":"Schlüssel zusätzlich im Klartext in {0} geschrieben","py.presence.vkey.note.err":"Schlüssel kann nicht in {0} geschrieben werden: {1}","py.presence.vkey.note.off":"Schlüssel entfernt","py.presence.vkey.new":"Schlüssel des Besuchsprotokolls des Raums „{0}“: {1}\n  (nur einmal angezeigt; dem Ersteller zusammen mit der Adresse seiner Seite gefolgt von #visits geben; der alte Schlüssel funktioniert nicht mehr)","py.presence.vkey.inactive":"Achtung: das Besuchsprotokoll ist inaktiv (den Server mit --visits DATEI starten)","py.presence.vkey.case":"Achtung: keine Besuche und kein Besucher für den Raum „{0}“; Raum mit anderer Schreibweise bekannt: {1}. Die Groß-/Kleinschreibung zählt: visits-key mit dem genauen Namen erneut ausführen (dieser Schlüssel bleibt für „{0}“ gültig).","py.presence.rooms.none":"kein bekannter Raum (weder verbundener Besucher noch aufgezeichneter Besuch noch Schlüssel)","py.presence.rooms.line":"  {0:<24} verbunden: {1} ({2} beim Spaziergang)   Besuche: {3}{4}   Schlüssel: {5}","py.presence.rooms.last":", letzter am {0}","py.presence.rooms.novisits":"  (Besuchsprotokoll inaktiv: den Server mit --visits DATEI starten, um die Besuche zu zählen)","py.presence.rooms.note":"  (genaue Groß-/Kleinschreibung; ein nie besuchter Raum ohne Schlüssel erscheint nicht: sein Name ist der Wert room von NOM.config.json, standardmäßig der Name der Seite)","py.presence.help.idle_walk":"Minuten ohne Position, nach denen ein Spaziergänger stumm wird: weder gezählt noch den anderen angezeigt, zurück an seiner ersten Position (Standard 3; 0 = nie)","py.presence.idle_since":"stumm (keine Position seit {0} Min.): aus der Anzeige und den Zählungen entfernt","py.presence.idle_back":"zurück (Position empfangen)","py.presence.idle_on":"Spaziergänger stumm nach {0:g} Min. ohne Position (--idle-walk)","py.presence.idle_off":"stumme Spaziergänger: nie (--idle-walk 0)","py.presence.role.idle":"stumm","py.presence.dm":"PN","py.presence.help.no_dm":"deaktiviert die privaten Nachrichten zwischen Spaziergängern (Nachricht „dm“)","py.presence.help.no_voice":"deaktiviert die Sprache: Nachrichten „rtc“ (Signalisierung) und Rednermodus","py.presence.help.ice":"Adresse eines STUN-Servers, die für die Sprache an die Seiten gesendet wird, in der Form stun:ADRESSE:PORT (oder stuns:); wiederholbare Option, höchstens 4; standardmäßig keine","py.presence.ice_bad":"--ice: eine Adresse der Form stun:ADRESSE:PORT (oder stuns:ADRESSE:PORT), höchstens 4","py.presence.ev.speaker":"Redner","py.presence.ev.mod":"Moderation","py.presence.mod.badkey":"Schlüssel des Raums abgelehnt (Moderation)","py.presence.mod.rate":"zu viele Schlüsselversuche (Moderation)","py.presence.mod.unban":"Sperre von {0} aufgehoben","py.presence.mod.by":"(von der Seite, durch {0})","py.presence.ban_room":"[Raum {0}]","py.presence.help.no_mod":"deaktiviert die Moderation über die Seite (Nachrichten „mod“); die Konsole des Servers bleibt verfügbar","py.presence.speaker.on":"Wort erteilt an {0}","py.presence.speaker.off":"Ende des Redners","py.presence.speaker.rate":"zu viele Schlüsselversuche","py.presence.speaker.badkey":"Schlüssel abgelehnt","py.presence.speaker.mute":"Mikrofone des Publikums stummgeschaltet","py.presence.speaker.unmute":"Mikrofone des Publikums wieder freigegeben","py.presence.ev.sync":"Playlist","py.presence.sync.start":"Start der Liste „{1}“ der Zone „{0}“","py.presence.sync.pause":"Pause der Liste „{1}“ der Zone „{0}“","py.presence.sync.resume":"Fortsetzung der Liste „{1}“ der Zone „{0}“","py.presence.sync.restore":"Liste „{1}“ der Zone „{0}“ wieder eingesetzt (pausiert)","py.presence.sync.stop":"Stopp der Liste „{1}“ der Zone „{0}“","py.presence.help.live":"JSON-Datei: Liste der „Direkt“-Streams (Adresse des Streams wie in der Radiozone oder Objekt {\"url\", \"status\"}); solange ein DJ angeschlossen ist (Icecast-Mountpoint mit einer Quelle, gelesen in status-json.xsl), ist das Mikrofon der Besucher der Radiozone stummgeschaltet; ohne die Option keine DJ-Stummschaltung","py.presence.help.live_every":"mit --live: Sekunden zwischen zwei Abfragen des Icecast-Status (Standard 10, mindestens 5)","py.presence.live":"Direkt","py.presence.live.on":"DJ live: Mikrofone in der Zone stummgeschaltet","py.presence.live.off":"Ende der Live-Sendung: Mikrofone wieder freigegeben","py.presence.live.err":"Icecast-Status nicht lesbar ({0})","py.presence.live.missing":"Datei der Live-Streams fehlt: {0} (keine DJ-Stummschaltung)","py.presence.live.bad":"Datei der Live-Streams nicht lesbar: {0} ({1}); die vorherige Liste wird beibehalten","py.presence.live_on":"Server: {0} Live-Stream(s) (Mikrofone während eines DJs stummgeschaltet) von {1}, Status alle {2} s abgefragt","py.presence.live_off":"Server: keine DJ-Stummschaltung (Option --live DATEI)","py.presence.spk.none":"(kein Raum verbunden)","py.presence.spk.who":"{0} (Nr. {1})","py.presence.spk.line":"  {0:<24} Redner: {1:<30} Mikrofone des Publikums: {2:<7} von einem DJ stummgeschaltet: {3}","py.presence.spk.cut":"stummgeschaltet","py.presence.spk.free":"frei","py.presence.spk.room_none":"kein Raum „{0}“ (geben Sie „orateurs“ ein für die verbundenen Räume)","py.presence.spk.room_many":"mehrere Räume „{0}“ unterscheiden sich nur durch die Groß-/Kleinschreibung: den genauen Namen schreiben","py.presence.spk.spectator":"„{0}“ ist Zuschauer: kann nicht Redner sein","py.presence.spk.usage":"Verwendung: orateur [<Nr.|Name> | off <Raum>]   (allein: Liste der Räume)","py.presence.spk.usage_mute":"Verwendung: muet <Raum> on|off","py.presence.spk.nospeaker":"Raum „{0}“: kein Redner und kein DJ (zuerst das Wort erteilen: orateur <Nr.|Name>)"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.presence.0_1_20_jusqu_au_2":"  {0}. {1:<20} until {2:<17} {3}","py.presence.0_1_2_autres_appareils_du":" · {0}://{1}:{2} (other devices on the network)","py.presence.0_ejecte":"{0} ejected","py.presence.0_id_1_cle_2_ip":"{0} [id {1}, key {2}, ip {3}]","py.presence.adresses_ip_dans_le_journal_masquees":"IP addresses in the log: masked (default), in clear, or absent","py.presence.aucun_bannissement":"(no ban)","py.presence.ban_ip":"banned (IP)","py.presence.banned":"banned","py.presence.banned_line":"{0} banned ({1})","py.presence.bannissement_de_0_leve":"ban on {0} lifted","py.presence.certificat_tls_wss":"TLS certificate (wss://)","py.presence.chat":"chat","py.presence.cle_0_ip_1":"key {0} ip {1}","py.presence.cle_privee_tls":"TLS private key","py.presence.commande_inconnue_0_tape_aide":"unknown command: {0} (type \"aide\")","py.presence.commandes_tape_les_ici_puis_entree":"commands (type them here, then Enter):\n  liste                           connected visitors (no., name, role, room, duration, IP)\n  ejecter <no.|name> [reason]       disconnects the visitor (he can come back)\n  bannir <no.|name> [minutes] [reason]   ejects and bans his key and IP (IPv6: its /64 prefix; default 60 min; 0 = permanent)\n  bans                            current bans\n  debannir <ban no.>           lifts a ban\n  rooms                           known rooms: connected, visits, key (exact case)\n  visits-key <room> [off]         visit log key of a room (new key, or off to remove it; alone: list)\n  creators                        creators (--creators file re-read): prefix, state, open rooms, walkers, origins\n  oublier <name>                  releases a reserved name (its owner loses it; the first to ask for it gets it)\n  pseudos [filtre]                lists the reserved names (owner's #XXXX code, last seen, expiry)\n  orateurs                        per room: speaker, audience microphones, microphones muted by a DJ\n  orateur <no.|name>              gives the floor to this visitor (in his room)\n  orateur off <room>              removes the room's speaker\n  muet <room> on|off              mutes or restores the audience microphones (a speaker or a DJ is needed)\n  version                         version number and revision of this file\n  aide                            this message\n  (a name containing spaces: use the no. from \"liste\")","py.presence.comportement_inapproprie":"inappropriate behavior","py.presence.connexions_simultanees_par_adresse_ip":"simultaneous connections per IP address (IPv6: per /64 prefix)","py.presence.debut":"start","py.presence.deconnexion":"disconnection","py.presence.definitif":"permanent","py.presence.delai_mini_entre_deux_messages_d":"minimum delay between two messages from a visitor (s)","py.presence.derniers_messages_rejoues_aux_nouveaux_arriv":"last messages replayed to newcomers (default 200; 0 = none); older ones are requested in batches of 50 (history message)","py.presence.derriere_un_reverse_proxy_en_tete":"behind a reverse proxy: header carrying the visitor's real IP (e.g. X-Forwarded-For, CF-Connecting-IP); enable only if the server is reachable only through that proxy","py.presence.duree_0_min_1_02d_s":"duration {0} min {1:02d} s","py.presence.ejecte_par_l_hote":"ejected by the host","py.presence.erreur_de_commande_0":"[command error] {0}","py.presence.ev.ban":"ban","py.presence.ev.connect":"connection","py.presence.ev.end":"end","py.presence.ev.kick":"kick","py.presence.ev.name":"name","py.presence.ev.refuse":"refusal","py.presence.ev.empty":"empty","py.presence.ev.http":"http request","py.presence.empty":"connection opened then closed without a request ({0} since the last line for this address; browser preconnection, port test or robot: harmless)","py.presence.http":"GET {1}, host {2}, agent {3}: not a WebSocket opening ({4}) ({0} since the last line for this address; a browser opening the server address, a robot or a test: harmless)","py.presence.ev.raw":"unreadable request","py.presence.raw":"{1}, start '{2}' ({0} since the last line for this address; a robot probing the port: harmless)","py.presence.rawkind.misc":"not an HTTP request","py.presence.rawkind.rdp":"probe of Windows Remote Desktop (RDP)","py.presence.rawkind.tls":"encrypted (https) connection on a port without encryption","py.presence.ev.walk":"walk","py.presence.ev.version":"version","py.presence.fichier_de_bannissements_illisible_0_ignore":"[!] ban file unreadable ({0}): ignored","py.presence.fichier_de_journal_tourne_chaque_nuit":"log file (rotated every night); relative path = script folder","py.presence.fichier_des_bannissements_chemin_relatif_dos":"ban file; relative path = script folder","py.presence.help.host":"listening address (0.0.0.0 = all interfaces; 127.0.0.1 = this machine only)","py.presence.help.maxtotal":"simultaneous connections in total, all rooms together","py.presence.help.port":"port the visitors connect to","py.presence.history_days":"days of messages read back and kept in --history-file at startup (default 30; 0 = keep everything)","py.presence.history_file":"chat history file (one JSON line per message: time, name, text, room; never the IP address): read back at startup to keep the history across restarts; off by default. These are personal data","py.presence.history_loaded":"history: {0} message(s) read back, {1} ignored or too old ({2})","py.presence.history_write_error":"history: cannot write ({0})","py.presence.jours_de_journal_conserves":"days of log kept","py.presence.leve":"lifted","py.presence.limite_de_connexions_par_ip":"connection limit per IP","py.presence.list_line":"  #{0:<4} {1:<26} {2:<10} room={3:<16} {4} min {5:02d} s   ip {6}","py.presence.log_line":"{0:<11} | room={1} | {2}","py.presence.longueur_max_d_un_message_de":"maximum length of a message, in the chat and in private; the page shows 500 characters at most (200 before 1.16.100)","py.presence.messages_max_par_fenetre_de_10":"maximum messages per 10 s window and per visitor","py.presence.moderation_tape_aide_pour_la_liste":"moderation: type \"aide\" for the list of commands (liste, ejecter, bannir, bans, debannir, oublier, pseudos, rooms, visits-key, creators, orateurs, orateur, muet, version)","py.presence.nobody":"(nobody)","py.presence.noms_interdits_a_la_reservation_separes":"names forbidden for reservation, comma-separated (e.g. admin,moderator)","py.presence.old_name":"previous: {0}","py.presence.origines_autorisees_separees_par_des_virgule":"allowed origins, comma-separated (default: all)","py.presence.personne_ne_correspond_a_0_tape":"nobody matches \"{0}\" (type \"liste\")","py.presence.plusieurs_visiteurs_correspondent_utilise_le":"several visitors match, use the number:","py.presence.promeneur_0_dans_le_salon":"walker ({0} in the room)","py.presence.promeneurs_max_par_salon":"maximum walkers per room","py.presence.registre_des_noms_reserves_vide_en":"registry of reserved names (empty = in memory only); relative path = script folder","py.presence.registre_illisible_0_demarrage_a_vide":"[!] registry unreadable ({0}): starting empty","py.presence.role.spectator":"spectator","py.presence.role.walker":"walker","py.presence.salon_plein":"room full","py.presence.serveur_adresse_a_donner_a_presence":"server | address to give to --presence-url: {0}://{1}:{2}","py.presence.serveur_adresses_a_donner_a_presence":"server | addresses to give to --presence-url: {0}://127.0.0.1:{1} (this machine)","py.presence.serveur_de_presence_glb2html_websocket":"presence_server.py {0}: glb2html presence server (WebSocket): visitors, chat, moderation.","py.presence.serveur_journal_0_registre_des_noms":"server | log: {0} | name registry: {1}","py.presence.serveur_n_utilise_jamais_0_0":"server | never use 0.0.0.0 in --presence-url: it is a listening address, not a destination","py.presence.star_hint":"server | or {0}://*:{1}: the same name as the page that connects (advised if your pages are opened through several addresses: localhost, network, public name)","py.presence.serveur_presence_server_0_ecoute_sur":"server | presence_server {0} | listening on {1}:{2}  (Ctrl+C to stop)","py.presence.spectateurs_vue_globale_max_tous_salons":"maximum spectators (global view), all rooms","py.presence.spectator_paren":"(spectator)","py.presence.trop_de_messages_patiente_quelques_secondes":"Too many messages, please wait a few seconds.","py.presence.trop_de_spectateurs":"too many spectators","py.presence.un_nom_non_utilise_depuis_ce":"a name unused for this many days is released","py.presence.until_date":"until {0}","py.presence.usage_ban":"usage: ban <#|name> [minutes] [reason]","py.presence.usage_kick":"usage: kick <#|name> [reason]","py.presence.usage_unban":"usage: unban <number from “bans”>","py.presence.ev.forget":"name released","py.presence.forget_done":"name “{0}” released: the first browser to ask for it will get it","py.presence.forget_logged":"former owner #{0}","py.presence.forget_none":"no reserved name matches “{0}”","py.presence.forget_online":"(its former owner is connected: the displayed name does not change before his next connection)","py.presence.usage_forget":"usage: oublier <name>   (the name as you like: case, accents and spaces do not matter)","py.presence.names_head":"reserved names ({0}):","py.presence.names_line":"  {0} #{1}  last seen {2}, released on {3} if unused{4}","py.presence.names_none":"(no reserved name)","py.presence.names_online":"(connected)","py.presence.zone":"zone","py.presence.radio":"radio","py.presence.radio.ask":"title asked for {0}","py.presence.radio.notlisted":"address not in --radios, no title: {0}","py.presence.radio.title":"title “{0}”","py.presence.radio.none":"no title: {0}","py.presence.radio.nometa":"the stream sends no ICY metadata (icy-metaint: {0})","py.presence.radio.short":"stream cut before the metadata block ({0} bytes read out of {1})","py.presence.radio.notitle":"metadata block without StreamTitle: {0}","py.presence.radio.empty":"empty title in the stream (the radio does not write its titles in it)","py.presence.help.visits":"visit log file (one JSON line per visit, no IP; empty = no log; path relative to the script's folder)","py.presence.help.visits_days":"days of visits kept in this log (0 = all)","py.presence.help.visits_names":"also record visitors' nicknames in the visit log (walkers, and global-view visitors when their page sends one)","py.presence.help.visits_keys":"file of the visit log access keys (fingerprints only, path relative to the script's folder)","py.presence.help.visits_keys_note":"file where each key created by \"visits-key\" is also written IN CLEAR (date, room, key) so it can be found again; empty (default): nothing is written; keep it on the server machine, readable by you only","py.presence.ev.visits":"visits","py.presence.visits.rate":"too many key attempts","py.presence.visits.badkey":"key refused","py.presence.visits.granted":"summary sent","py.presence.visits.yes":"yes","py.presence.visits.no":"no","py.presence.visits_on":"server: visit log {0} (kept {1} days, 0 = all; nicknames: {2})","py.presence.radios_on":"server: radio titles for {0} address(es) from {1}, every {2} s","py.presence.radios_off":"server: no radio titles (option --radios FILE)","py.presence.radios.missing":"radios file missing: {0} (no title)","py.presence.radios.bad":"radios file unreadable: {0} ({1}); the previous list is kept","py.presence.map_names_on":"server: nicknames are given to maps that present the --map-names-key key (5 refused keys per minute and per address at most)","py.presence.help.map_names_key":"gives the nicknames of walkers and of visitors in the global view to maps opened with this key (carte.html#pseudos=KEY; at least 8 characters)","py.presence.help.guide_key":"key of the AI guide (orbia.py): only it can enter with it; it counts neither among the visitors nor in the limits, and nobody can take its name (at least 8 characters)","py.presence.help.guide_name":"name of the AI guide (default: Orbia)","py.presence.guide_key_short":"--guide-key: at least {0} characters","py.presence.guide_on":"AI guide: {0}, expected with its key","py.presence.ev.guide":"AI guide","py.presence.help.max_names":"reserved nicknames at most in the registry (default 10000): beyond that, a newcomer keeps a suffixed name (#code), not reserved","py.presence.help.map_names":"old option (1.3.1), no effect (a warning says so): use --map-names-key SECRET","py.presence.map_key_short":"--map-names-key: the key must be at least {0} characters long","py.presence.map_names_old":"--map-names no longer exists: the map's nicknames are protected by a key (--map-names-key SECRET); no nickname is given","py.presence.ev.mapnames":"map nicknames","py.presence.visits_write_err":"visit log {0}: cannot write ({1})","py.presence.vkey.unreadable":"unreadable visit keys file: {0} (starting without keys)","py.presence.help.no_trust_creator":"require the room key even for a page whose config.json declares \"Creator\" (by default such a page controls its room's DJ, lights, night, moderation and visit log as if it had the key)","py.presence.demo.on":"takes control of the demonstration","py.presence.demo_on":"demonstration DJ, first come first served: {0} (--dj-demo)","py.presence.help.dj_demo":"demonstration rooms, separated by commas: one visitor at a time, without a key, drives lights, screens, music and radios there, and everyone sees it; no moderation, no microphones, no objects (the page must have \"djDemo\" in its config.json)","py.presence.objs.write":"room {0} objects: cannot write ({1})","py.presence.help.objects_dir":"folder where the server writes, per room, the modified objects the creator keeps (moved, deleted, ghost, imported; newcomers get them); visitors' changes stay in memory and are forgotten when the room empties; empty: memory only (lost at shutdown); default: presence_objets, next to the script","py.presence.help.avatar_max_mb":"maximum size, in MB, of a visitor's personal avatar shown to the others (default 20, at most 100; 0: no personal avatar); kept in memory during his visit, never on disk","py.presence.ev.avatar":"avatar","py.presence.avatar.size":"{0} MB","py.presence.help.import_max_mb":"maximum size, in MB, of a GLB imported by a creator and shared with the other visitors (default 50, at most 50)","py.presence.help.import_room_mb":"maximum total of imported GLBs kept per room, in MB (default 2048)","py.presence.help.import_max_count":"maximum number of imported GLBs kept per room (default 500)","py.presence.help.creators":"file of allowed creators (origins of their pages, room prefix, limits; re-read on change, path relative to the script's folder); absent: everyone is accepted","py.presence.help.radios":"JSON file: list of radio stream addresses whose track title the server reads for the pages (radio zones); without the option, no title","py.presence.help.radios_every":"with --radios: seconds between two readings of a listened stream's title (default 30, 5 at least)","py.presence.cr.bad":"creators: entry {0} ignored (missing or invalid id: letters, digits, - and _, 32 at most)","py.presence.cr.badprefix":"creators: entry {0} ignored (invalid prefix {1}: letters, digits, space, - and _, no dot)","py.presence.cr.dup":"creators: entry {0} ignored ({1} already used by a previous entry)","py.presence.cr.nulljson":"creators: {0}: origin null written without quotes, ignored (write \"null\" in quotes for a page opened from the disk)","py.presence.cr.origindup":"creators: origin {0} already belongs to {1}, ignored for {2}","py.presence.cr.missing":"creators file missing: {0}; every connection is refused until it exists","py.presence.cr.unreadable":"unreadable creators file: {0} ({1}); previous list kept","py.presence.cr.loaded":"creators: {0} read from {1}","py.presence.cr.on":"server: creators {0} ({1}); a page from another origin is refused","py.presence.cr.off":"no creators file (start the server with --creators FILE): every page is accepted","py.presence.cr.none":"no valid creator in {0}: every connection is refused","py.presence.cr.line":"  {0:<16} prefix: {1}   {2}   open rooms: {3}{4}   walkers: {5}{6}","py.presence.cr.noprefix":"(none: all other rooms)","py.presence.cr.active":"active","py.presence.cr.suspended":"suspended","py.presence.cr.max":" / {0} at most","py.presence.cr.origins":"      origins: {0}","py.presence.cr.noorigin":"(none)","py.presence.cr.refuse.origin":"undeclared origin: {0}","py.presence.cr.refuse.off":"creator {0} suspended","py.presence.cr.refuse.room":"room {0} outside the rooms of {1}","py.presence.cr.refuse.rooms":"{0}: already {1} open rooms","py.presence.vkey.none":"no visit log key","py.presence.vkey.line":"  room \"{0}\": key created on {1}","py.presence.vkey.unknown":"no key for room \"{0}\"","py.presence.vkey.off":"key of room \"{0}\" removed","py.presence.vkey.note":"key also written in clear in {0}","py.presence.vkey.note.err":"cannot write the key to {0}: {1}","py.presence.vkey.note.off":"key removed","py.presence.vkey.new":"visit log key of room \"{0}\": {1}\n  (shown only once; give it to the creator with his page address followed by #visits; the old key no longer works)","py.presence.vkey.inactive":"warning: the visit log is off (start the server with --visits FILE)","py.presence.vkey.case":"warning: no visit and no visitor for room \"{0}\"; room known with a different case: {1}. Case matters: run visits-key again with the exact name (this key stays valid for \"{0}\").","py.presence.rooms.none":"no known room (no connected visitor, no recorded visit, no key)","py.presence.rooms.line":"  {0:<24} connected: {1} ({2} walking)   visits: {3}{4}   key: {5}","py.presence.rooms.last":", last on {0}","py.presence.rooms.novisits":"  (visit log off: start the server with --visits FILE to count visits)","py.presence.rooms.note":"  (exact case; a room never visited and without a key is not shown: its name is the room value of NAME.config.json, the page name by default)","py.presence.help.idle_walk":"minutes without a position after which a walker goes silent: neither counted nor shown to others, back at the first position (default 3; 0 = never)","py.presence.idle_since":"silent (no position for {0} min): removed from display and counts","py.presence.idle_back":"back (position received)","py.presence.idle_on":"walker silent after {0:g} min without a position (--idle-walk)","py.presence.idle_off":"silent walkers: never (--idle-walk 0)","py.presence.role.idle":"silent","py.presence.dm":"DM","py.presence.help.no_dm":"disables private messages between walkers (\"dm\" message)","py.presence.help.no_voice":"disables voice: \"rtc\" messages (signalling) and speaker mode","py.presence.help.ice":"address of a STUN server sent to the pages for voice, of the form stun:ADDRESS:PORT (or stuns:); repeatable, 4 at most; none by default","py.presence.ice_bad":"--ice: an address of the form stun:ADDRESS:PORT (or stuns:ADDRESS:PORT), 4 at most","py.presence.ev.speaker":"speaker","py.presence.ev.mod":"moderation","py.presence.mod.badkey":"room key refused (moderation)","py.presence.mod.rate":"too many key attempts (moderation)","py.presence.mod.unban":"ban of {0} lifted","py.presence.mod.by":"(from the page, by {0})","py.presence.ban_room":"[room {0}]","py.presence.help.no_mod":"disables moderation from the page (\"mod\" messages); the server console stays available","py.presence.speaker.on":"floor given to {0}","py.presence.speaker.off":"speaker ended","py.presence.speaker.rate":"too many key attempts","py.presence.speaker.badkey":"key refused","py.presence.speaker.mute":"audience microphones muted","py.presence.speaker.unmute":"audience microphones restored","py.presence.ev.sync":"playlist","py.presence.sync.start":"list \"{1}\" of zone \"{0}\" started","py.presence.sync.pause":"list \"{1}\" of zone \"{0}\" paused","py.presence.sync.resume":"list \"{1}\" of zone \"{0}\" resumed","py.presence.sync.restore":"list \"{1}\" of zone \"{0}\" put back (paused)","py.presence.sync.stop":"list \"{1}\" of zone \"{0}\" stopped","py.presence.help.live":"JSON file: list of \"live\" streams (stream address as written in the radio zone, or an object {\"url\", \"status\"}); while a DJ is connected to one (an Icecast mount point with a source, read in status-json.xsl), the microphones of the visitors in the radio zone are muted; without the option, no DJ mute","py.presence.help.live_every":"with --live: seconds between two readings of the Icecast status (default 10, 5 at least)","py.presence.live":"live","py.presence.live.on":"live DJ: microphones muted in the zone","py.presence.live.off":"live ended: microphones restored","py.presence.live.err":"unreadable Icecast status ({0})","py.presence.live.missing":"live streams file missing: {0} (no DJ mute)","py.presence.live.bad":"live streams file unreadable: {0} ({1}); the previous list is kept","py.presence.live_on":"server: {0} live stream(s) (microphones muted during a DJ) from {1}, status read every {2} s","py.presence.live_off":"server: no DJ mute (option --live FILE)","py.presence.spk.none":"(no connected room)","py.presence.spk.who":"{0} (no.{1})","py.presence.spk.line":"  {0:<24} speaker: {1:<30} audience microphones: {2:<7} muted by a DJ: {3}","py.presence.spk.cut":"muted","py.presence.spk.free":"free","py.presence.spk.room_none":"no room \"{0}\" (type \"orateurs\" for the connected rooms)","py.presence.spk.room_many":"several rooms \"{0}\" differ only by case: write the exact name","py.presence.spk.spectator":"\"{0}\" is a spectator: he cannot be the speaker","py.presence.spk.usage":"usage: orateur [<no.|name> | off <room>]   (alone: list of rooms)","py.presence.spk.usage_mute":"usage: muet <room> on|off","py.presence.spk.nospeaker":"room \"{0}\": no speaker or DJ (give the floor first: orateur <no.|name>)"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale","py.presence.0_1_20_jusqu_au_2":"  {0}. {1:<20} hasta el {2:<17} {3}","py.presence.0_1_2_autres_appareils_du":" · {0}://{1}:{2} (otros dispositivos de la red)","py.presence.0_ejecte":"{0} expulsado","py.presence.0_id_1_cle_2_ip":"{0} [id {1}, clave {2}, ip {3}]","py.presence.adresses_ip_dans_le_journal_masquees":"direcciones IP en el registro: enmascaradas (por defecto), en claro, o ausentes","py.presence.aucun_bannissement":"(ningún bloqueo)","py.presence.ban_ip":"bloqueado (IP)","py.presence.banned":"bloqueado","py.presence.banned_line":"{0} bloqueado ({1})","py.presence.bannissement_de_0_leve":"bloqueo de {0} levantado","py.presence.certificat_tls_wss":"certificado TLS (wss://)","py.presence.chat":"chat","py.presence.cle_0_ip_1":"clave {0} ip {1}","py.presence.cle_privee_tls":"clave privada TLS","py.presence.commande_inconnue_0_tape_aide":"comando desconocido: {0} (escribe «aide»)","py.presence.commandes_tape_les_ici_puis_entree":"comandos (escríbelos aquí y luego Intro):\n  liste                           visitantes conectados (n.º, nombre, rol, sala, duración, IP)\n  ejecter <n.º|nombre> [motivo]   desconecta al visitante (puede volver)\n  bannir <n.º|nombre> [minutos] [motivo]   expulsa y prohíbe su clave y su IP (IPv6: su prefijo /64; por defecto 60 min; 0 = definitivo)\n  bans                            bloqueos en curso\n  debannir <n.º de bans>          levanta un bloqueo\n  rooms                           salas conocidas: conectados, visitas, clave (mayúsculas/minúsculas exactas)\n  visits-key <sala> [off]         clave del registro de visitas de una sala (nueva clave, u off para quitarla; solo: lista)\n  creators                        creadores (archivo --creators releído): prefijo, estado, salas abiertas, paseantes, orígenes\n  oublier <seudónimo>             libera un seudónimo reservado (su propietario lo pierde; el primero que lo pide lo obtiene)\n  pseudos [filtro]                lista los seudónimos reservados (código #XXXX del propietario, última visita, caducidad)\n  orateurs                        por sala: orador, micrófonos del público, micrófonos silenciados por un DJ\n  orateur <n.º|nombre>            da la palabra a este visitante (en su sala)\n  orateur off <sala>              retira al orador de la sala\n  muet <sala> on|off              silencia o reactiva los micrófonos del público (hace falta un orador o un DJ)\n  version                         número de versión y revisión de este archivo\n  aide                            este mensaje\n  (un nombre con espacios: usa el n.º de «liste»)","py.presence.comportement_inapproprie":"comportamiento inapropiado","py.presence.connexions_simultanees_par_adresse_ip":"conexiones simultáneas por dirección IP (IPv6: por prefijo /64)","py.presence.debut":"inicio","py.presence.deconnexion":"desconexión","py.presence.definitif":"definitivo","py.presence.delai_mini_entre_deux_messages_d":"intervalo mínimo entre dos mensajes de un visitante (s)","py.presence.derniers_messages_rejoues_aux_nouveaux_arriv":"últimos mensajes reproducidos a los recién llegados (por defecto 200; 0 = ninguno); los más antiguos se piden por paquetes de 50 (mensaje history)","py.presence.derriere_un_reverse_proxy_en_tete":"detrás de un reverse proxy: cabecera que lleva la IP real del visitante (p. ej. X-Forwarded-For, CF-Connecting-IP); activar solo si el servidor solo es accesible a través de este proxy","py.presence.duree_0_min_1_02d_s":"duración {0} min {1:02d} s","py.presence.ejecte_par_l_hote":"expulsado por el anfitrión","py.presence.erreur_de_commande_0":"[error de comando] {0}","py.presence.ev.ban":"bloqueo","py.presence.ev.connect":"conexión","py.presence.ev.end":"fin","py.presence.ev.kick":"expulsión","py.presence.ev.name":"nombre","py.presence.ev.refuse":"rechazo","py.presence.ev.empty":"vacío","py.presence.ev.http":"petición http","py.presence.empty":"conexión abierta y luego cerrada sin petición ({0} desde la última línea de esta dirección; preconexión de un navegador, prueba de puerto o robot: sin peligro)","py.presence.http":"GET {1}, host {2}, agente {3}: no es una apertura de WebSocket ({4}) ({0} desde la última línea de esta dirección; navegador que abre la dirección del servidor, robot o prueba: sin peligro)","py.presence.ev.raw":"petición ilegible","py.presence.raw":"{1}, comienzo «{2}» ({0} desde la última línea de esta dirección; robot que sondea el puerto: sin peligro)","py.presence.rawkind.misc":"no es una petición HTTP","py.presence.rawkind.rdp":"sondeo del Escritorio remoto de Windows (RDP)","py.presence.rawkind.tls":"conexión cifrada (https) en un puerto sin cifrado","py.presence.ev.walk":"paseo","py.presence.fichier_de_bannissements_illisible_0_ignore":"[!] archivo de bloqueos ilegible ({0}): ignorado","py.presence.fichier_de_journal_tourne_chaque_nuit":"archivo de registro (rotado cada noche); ruta relativa = carpeta del script","py.presence.fichier_des_bannissements_chemin_relatif_dos":"archivo de los bloqueos; ruta relativa = carpeta del script","py.presence.help.host":"dirección de escucha (0.0.0.0 = todas las interfaces; 127.0.0.1 = solo esta máquina)","py.presence.help.maxtotal":"conexiones simultáneas en total, todas las salas juntas","py.presence.help.port":"puerto de escucha de los visitantes","py.presence.history_days":"días de mensajes releídos y conservados en --history-file al arrancar (por defecto 30; 0 = conservar todo)","py.presence.history_file":"archivo de historial del chat (una línea JSON por mensaje: hora, seudónimo, texto, sala; nunca la dirección IP): releído al arrancar para conservar el historial entre dos reinicios; desactivado por defecto. Son datos personales","py.presence.history_loaded":"historial: {0} mensaje(s) releído(s), {1} ignorado(s) o demasiado antiguo(s) ({2})","py.presence.history_write_error":"historial: escritura imposible ({0})","py.presence.jours_de_journal_conserves":"días de registro conservados","py.presence.leve":"levantado","py.presence.limite_de_connexions_par_ip":"límite de conexiones por IP","py.presence.list_line":"  n.º{0:<4} {1:<26} {2:<10} sala={3:<16} {4} min {5:02d} s   ip {6}","py.presence.log_line":"{0:<11} | sala={1} | {2}","py.presence.longueur_max_d_un_message_de":"longitud máxima de un mensaje de chat","py.presence.messages_max_par_fenetre_de_10":"mensajes máximos por ventana de 10 s y por visitante","py.presence.moderation_tape_aide_pour_la_liste":"moderación: escribe «aide» para la lista de comandos (liste, ejecter, bannir, bans, debannir, oublier, pseudos, rooms, visits-key, creators, orateurs, orateur, muet, version)","py.presence.nobody":"(nadie)","py.presence.noms_interdits_a_la_reservation_separes":"nombres prohibidos para la reserva, separados por comas (p. ej. admin,moderador)","py.presence.old_name":"anterior: {0}","py.presence.origines_autorisees_separees_par_des_virgule":"orígenes autorizados, separados por comas (por defecto: todos)","py.presence.personne_ne_correspond_a_0_tape":"nadie coincide con «{0}» (escribe «liste»)","py.presence.plusieurs_visiteurs_correspondent_utilise_le":"varios visitantes coinciden, usa el n.º:","py.presence.promeneur_0_dans_le_salon":"paseante ({0} en la sala)","py.presence.promeneurs_max_par_salon":"paseantes máximos por sala","py.presence.registre_des_noms_reserves_vide_en":"registro de los nombres reservados (vacío = solo en memoria); ruta relativa = carpeta del script","py.presence.registre_illisible_0_demarrage_a_vide":"[!] registro ilegible ({0}): arranque en vacío","py.presence.role.spectator":"espectador","py.presence.role.walker":"paseante","py.presence.salon_plein":"sala llena","py.presence.serveur_adresse_a_donner_a_presence":"servidor | dirección que dar a --presence-url: {0}://{1}:{2}","py.presence.serveur_adresses_a_donner_a_presence":"servidor | direcciones que dar a --presence-url: {0}://127.0.0.1:{1} (esta máquina)","py.presence.serveur_de_presence_glb2html_websocket":"presence_server.py {0}: servidor de presencia de glb2html (WebSocket): visitantes, chat, moderación.","py.presence.serveur_journal_0_registre_des_noms":"servidor | registro: {0} | registro de nombres: {1}","py.presence.serveur_n_utilise_jamais_0_0":"servidor | no uses nunca 0.0.0.0 en --presence-url: es una dirección de escucha, no un destino","py.presence.star_hint":"servidor | o {0}://*:{1}: el mismo nombre que la página que se conecta (aconsejado si tus páginas se abren desde varias direcciones: localhost, red, nombre público)","py.presence.serveur_presence_server_0_ecoute_sur":"servidor | presence_server {0} | escuchando en {1}:{2}  (Ctrl+C para detener)","py.presence.spectateurs_vue_globale_max_tous_salons":"espectadores (vista global) máximos, todas las salas","py.presence.spectator_paren":"(espectador)","py.presence.trop_de_messages_patiente_quelques_secondes":"Demasiados mensajes, espera unos segundos.","py.presence.trop_de_spectateurs":"demasiados espectadores","py.presence.un_nom_non_utilise_depuis_ce":"un nombre sin usar desde este número de días se libera","py.presence.until_date":"hasta el {0}","py.presence.usage_ban":"uso: bannir <n.º|nombre> [minutos] [motivo]","py.presence.usage_kick":"uso: ejecter <n.º|nombre> [motivo]","py.presence.usage_unban":"uso: debannir <n.º de «bans»>","py.presence.ev.forget":"seudónimo liberado","py.presence.forget_done":"seudónimo «{0}» liberado: el primer navegador que lo pida lo obtendrá","py.presence.forget_logged":"antiguo propietario #{0}","py.presence.forget_none":"ningún seudónimo reservado coincide con «{0}»","py.presence.forget_online":"(su antiguo propietario está conectado: su nombre mostrado no cambia antes de su próxima conexión)","py.presence.usage_forget":"uso: oublier <seudónimo>   (el seudónimo como quieras: mayúsculas, acentos y espacios no importan)","py.presence.names_head":"seudónimos reservados ({0}):","py.presence.names_line":"  {0} #{1}  última visita {2}, libre el {3} si no se usa{4}","py.presence.names_none":"(ningún seudónimo reservado)","py.presence.names_online":"(conectado)","py.presence.zone":"zona","py.presence.radio":"radio","py.presence.radio.ask":"título pedido para {0}","py.presence.radio.notlisted":"dirección fuera de --radios, sin título: {0}","py.presence.radio.title":"título «{0}»","py.presence.radio.none":"sin título: {0}","py.presence.radio.nometa":"el flujo no envía metadatos ICY (icy-metaint: {0})","py.presence.radio.short":"flujo cortado antes del bloque de metadatos ({0} bytes leídos de {1})","py.presence.radio.notitle":"bloque de metadatos sin StreamTitle: {0}","py.presence.radio.empty":"título vacío en el flujo (la radio no escribe ahí sus títulos)","py.presence.help.visits":"archivo del registro de visitas (una línea JSON por visita, sin IP; vacío = sin registro; ruta relativa a la carpeta del script)","py.presence.help.visits_days":"días de visitas conservados en este registro (0 = todos)","py.presence.help.visits_names":"anota también el seudónimo de los visitantes en el registro de visitas (paseantes, y visitantes en vista global si su página envía uno)","py.presence.help.visits_keys":"archivo de las claves de acceso al registro de visitas (solo huellas, ruta relativa a la carpeta del script)","py.presence.help.visits_keys_note":"archivo donde cada clave creada por «visits-key» se escribe también EN CLARO (fecha, sala, clave) para poder recuperarla; vacío (predeterminado): no se escribe nada; guárdalo en la máquina del servidor, legible solo por ti","py.presence.ev.visits":"visitas","py.presence.visits.rate":"demasiados intentos de clave","py.presence.visits.badkey":"clave rechazada","py.presence.visits.granted":"resumen enviado","py.presence.visits.yes":"sí","py.presence.visits.no":"no","py.presence.visits_on":"servidor: registro de visitas {0} (conservado {1} días, 0 = todos; seudónimos: {2})","py.presence.radios_on":"servidor: títulos de las radios para {0} dirección(es) de {1}, cada {2} s","py.presence.radios_off":"servidor: sin títulos de las radios (opción --radios ARCHIVO)","py.presence.radios.missing":"archivo de las radios ausente: {0} (sin títulos)","py.presence.radios.bad":"archivo de las radios ilegible: {0} ({1}); se conserva la lista anterior","py.presence.map_names_on":"servidor: los seudónimos se dan a los mapas que presentan la clave --map-names-key (como máximo 5 claves rechazadas por minuto y por dirección)","py.presence.help.map_names_key":"da el seudónimo de los paseantes y de los visitantes en vista global a los mapas abiertos con esta clave (carte.html#pseudos=CLAVE; al menos 8 caracteres)","py.presence.help.guide_key":"clave del guía de IA (orbia.py): solo él puede entrar con ella; no cuenta entre los visitantes ni en los límites, y nadie puede tomar su nombre (8 caracteres como mínimo)","py.presence.help.guide_name":"nombre del guía de IA (por defecto: Orbia)","py.presence.guide_key_short":"--guide-key: al menos {0} caracteres","py.presence.guide_on":"guía de IA: {0}, esperado con su clave","py.presence.ev.guide":"guía de IA","py.presence.help.max_names":"como máximo tantos seudónimos reservados en el registro (por defecto 10000): por encima, un recién llegado conserva un nombre con sufijo (#código), no reservado","py.presence.help.map_names":"opción antigua (1.3.1), sin efecto (un aviso lo dice): usar --map-names-key SECRET","py.presence.map_key_short":"--map-names-key: la clave debe tener al menos {0} caracteres","py.presence.map_names_old":"--map-names ya no existe: los seudónimos del mapa están protegidos por una clave (--map-names-key SECRET); no se da ningún seudónimo","py.presence.ev.mapnames":"seudónimos del mapa","py.presence.visits_write_err":"registro de visitas {0}: escritura imposible ({1})","py.presence.vkey.unreadable":"archivo de las claves de visitas ilegible: {0} (arranque sin clave)","py.presence.help.no_trust_creator":"exige la clave de la sala incluso a una página cuyo config.json declara \"Creator\" (por defecto, tal página controla DJ, luces, noche, moderación y registro de visitas de su sala como si tuviera la clave)","py.presence.objs.write":"objetos de la sala {0}: no se puede escribir ({1})","py.presence.help.objects_dir":"carpeta donde el servidor escribe, por sala, los objetos modificados que el creador conserva (movidos, borrados, fantasma, importados; los recién llegados los reciben); los cambios de los visitantes quedan en memoria y se olvidan cuando la sala se vacía; vacío: solo en memoria (se pierden al apagar); por defecto: presence_objets, junto al script","py.presence.help.avatar_max_mb":"tamaño máximo en MB del avatar personal de un visitante mostrado a los demás (por defecto 20, como máximo 100; 0: ningún avatar personal); en memoria durante su visita, nunca en el disco","py.presence.ev.avatar":"avatar","py.presence.avatar.size":"{0} MB","py.presence.help.import_max_mb":"tamaño máximo en MB de un GLB importado por un creador y compartido con los demás visitantes (por defecto 50, como máximo 50)","py.presence.help.import_room_mb":"total máximo de GLB importados guardados por sala, en MB (por defecto 2048)","py.presence.help.import_max_count":"número máximo de GLB importados guardados por sala (por defecto 500)","py.presence.help.creators":"archivo de los creadores autorizados (orígenes de sus páginas, prefijo de sala, límites; releído en caliente, ruta relativa a la carpeta del script); ausente: se acepta a todo el mundo","py.presence.help.radios":"archivo JSON: lista de las direcciones de flujos de radio cuyo título de pista lee el servidor para las páginas (zonas de radio); sin la opción, ningún título","py.presence.help.radios_every":"con --radios: segundos entre dos lecturas del título de un flujo escuchado (por defecto 30, mínimo 5)","py.presence.cr.bad":"creadores: entrada {0} ignorada (id ausente o no válido: letras, cifras, - y _, 32 como máximo)","py.presence.cr.badprefix":"creadores: entrada {0} ignorada (prefijo {1} no válido: letras, cifras, espacio, - y _, sin punto)","py.presence.cr.dup":"creadores: entrada {0} ignorada ({1} ya usado por una entrada anterior)","py.presence.cr.nulljson":"creadores: {0}: origen null escrito sin comillas, ignorado (escribir \"null\" entre comillas para una página abierta desde el disco)","py.presence.cr.origindup":"creadores: el origen {0} ya pertenece a {1}, ignorado para {2}","py.presence.cr.missing":"archivo de los creadores ausente: {0}; toda conexión se rechaza mientras no exista","py.presence.cr.unreadable":"archivo de los creadores ilegible: {0} ({1}); lista anterior conservada","py.presence.cr.loaded":"creadores: {0} leídos en {1}","py.presence.cr.on":"servidor: creadores {0} ({1}); una página de otro origen se rechaza","py.presence.cr.off":"ningún archivo de creadores (lanza el servidor con --creators ARCHIVO): se aceptan todas las páginas","py.presence.cr.none":"ningún creador válido en {0}: toda conexión se rechaza","py.presence.cr.line":"  {0:<16} prefijo: {1}   {2}   salas abiertas: {3}{4}   paseantes: {5}{6}","py.presence.cr.noprefix":"(ninguno: todas las demás salas)","py.presence.cr.active":"activo","py.presence.cr.suspended":"suspendido","py.presence.cr.max":" / {0} como máximo","py.presence.cr.origins":"      orígenes: {0}","py.presence.cr.noorigin":"(ninguno)","py.presence.cr.refuse.origin":"origen no declarado: {0}","py.presence.cr.refuse.off":"creador {0} suspendido","py.presence.cr.refuse.room":"sala {0} fuera de las salas de {1}","py.presence.cr.refuse.rooms":"{0}: ya {1} salas abiertas","py.presence.vkey.none":"ninguna clave del registro de visitas","py.presence.vkey.line":"  sala «{0}»: clave creada el {1}","py.presence.vkey.unknown":"ninguna clave para la sala «{0}»","py.presence.vkey.off":"clave de la sala «{0}» retirada","py.presence.vkey.note":"clave escrita también en claro en {0}","py.presence.vkey.note.err":"no se puede escribir la clave en {0}: {1}","py.presence.vkey.note.off":"clave retirada","py.presence.vkey.new":"clave del registro de visitas de la sala «{0}»: {1}\n  (mostrada una sola vez; dásela al creador con la dirección de su página seguida de #visits; la clave antigua ya no funciona)","py.presence.vkey.inactive":"atención: el registro de visitas está inactivo (lanza el servidor con --visits ARCHIVO)","py.presence.vkey.case":"atención: ninguna visita ni ningún visitante para la sala «{0}»; sala conocida con otra capitalización: {1}. La capitalización cuenta: rehaz visits-key con el nombre exacto (esta clave sigue siendo válida para «{0}»).","py.presence.rooms.none":"ninguna sala conocida (ni visitante conectado, ni visita registrada, ni clave)","py.presence.rooms.line":"  {0:<24} conectados: {1} ({2} de paseo)   visitas: {3}{4}   clave: {5}","py.presence.rooms.last":", última el {0}","py.presence.rooms.novisits":"  (registro de visitas inactivo: lanza el servidor con --visits ARCHIVO para contar las visitas)","py.presence.rooms.note":"  (mayúsculas/minúsculas exactas; una sala nunca visitada y sin clave no aparece: su nombre es el valor room de NOM.config.json, por defecto el nombre de la página)","py.presence.help.idle_walk":"minutos sin posición tras los cuales un paseante se vuelve mudo: ni contado ni mostrado a los demás, de vuelta en su primera posición (por defecto 3; 0 = nunca)","py.presence.idle_since":"mudo (ninguna posición desde hace {0} min): retirado de la visualización y de los recuentos","py.presence.idle_back":"de vuelta (posición recibida)","py.presence.idle_on":"paseante mudo tras {0:g} min sin posición (--idle-walk)","py.presence.idle_off":"paseantes mudos: nunca (--idle-walk 0)","py.presence.role.idle":"mudo","py.presence.dm":"MP","py.presence.help.no_dm":"desactiva los mensajes privados entre paseantes (mensaje «dm»)","py.presence.help.no_voice":"desactiva la voz: mensajes «rtc» (señalización) y modo orador","py.presence.help.ice":"dirección de un servidor STUN enviada a las páginas para la voz, de la forma stun:DIRECCIÓN:PUERTO (o stuns:); opción repetible, como máximo 4; ninguna por defecto","py.presence.ice_bad":"--ice: una dirección de la forma stun:DIRECCIÓN:PUERTO (o stuns:DIRECCIÓN:PUERTO), como máximo 4","py.presence.ev.speaker":"orador","py.presence.ev.mod":"moderación","py.presence.mod.badkey":"clave de la sala rechazada (moderación)","py.presence.mod.rate":"demasiados intentos de clave (moderación)","py.presence.mod.unban":"bloqueo de {0} levantado","py.presence.mod.by":"(desde la página, por {0})","py.presence.ban_room":"[sala {0}]","py.presence.help.no_mod":"desactiva la moderación desde la página (mensajes «mod»); la consola del servidor sigue disponible","py.presence.speaker.on":"palabra dada a {0}","py.presence.speaker.off":"fin del orador","py.presence.speaker.rate":"demasiados intentos de clave","py.presence.speaker.badkey":"clave rechazada","py.presence.speaker.mute":"micrófonos del público cortados","py.presence.speaker.unmute":"micrófonos del público restablecidos","py.presence.ev.sync":"lista","py.presence.sync.start":"inicio de la lista «{1}» de la zona «{0}»","py.presence.sync.pause":"pausa de la lista «{1}» de la zona «{0}»","py.presence.sync.resume":"reanudación de la lista «{1}» de la zona «{0}»","py.presence.sync.restore":"lista «{1}» de la zona «{0}» restablecida (en pausa)","py.presence.sync.stop":"detención de la lista «{1}» de la zona «{0}»","py.presence.help.live":"archivo JSON: lista de los flujos «en directo» (dirección del flujo como en la zona radio, u objeto {\"url\", \"status\"}); mientras un DJ esté conectado (punto de montaje Icecast con una fuente, leído en status-json.xsl), el micrófono de los visitantes de la zona radio está cortado; sin la opción, ningún silencio por DJ","py.presence.help.live_every":"con --live: segundos entre dos lecturas del estado de Icecast (por defecto 10, mínimo 5)","py.presence.live":"directo","py.presence.live.on":"DJ en directo: micrófonos cortados en la zona","py.presence.live.off":"fin del directo: micrófonos restablecidos","py.presence.live.err":"estado de Icecast ilegible ({0})","py.presence.live.missing":"archivo de flujos en directo ausente: {0} (ningún silencio por DJ)","py.presence.live.bad":"archivo de flujos en directo ilegible: {0} ({1}); se conserva la lista anterior","py.presence.live_on":"servidor: {0} flujo(s) en directo (micrófonos cortados durante un DJ) de {1}, estado leído cada {2} s","py.presence.live_off":"servidor: ningún silencio por DJ (opción --live ARCHIVO)","py.presence.spk.none":"(ninguna sala conectada)","py.presence.spk.who":"{0} (n.º {1})","py.presence.spk.line":"  {0:<24} orador: {1:<30} micrófonos del público: {2:<7} cortados por un DJ: {3}","py.presence.spk.cut":"cortados","py.presence.spk.free":"libres","py.presence.spk.room_none":"ninguna sala «{0}» (escribe «orateurs» para las salas conectadas)","py.presence.spk.room_many":"varias salas «{0}» solo se diferencian en las mayúsculas: escribe el nombre exacto","py.presence.spk.spectator":"«{0}» es espectador: no puede ser orador","py.presence.spk.usage":"uso: orateur [<n.º|nombre> | off <sala>]   (solo: lista de las salas)","py.presence.spk.usage_mute":"uso: muet <sala> on|off","py.presence.spk.nospeaker":"sala «{0}»: ningún orador ni DJ (da primero la palabra: orateur <n.º|nombre>)"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.presence.0_1_20_jusqu_au_2":"  {0}. {1:<20} jusqu'au {2:<17} {3}","py.presence.0_1_2_autres_appareils_du":" · {0}://{1}:{2} (autres appareils du réseau)","py.presence.0_ejecte":"{0} éjecté","py.presence.0_id_1_cle_2_ip":"{0} [id {1}, clé {2}, ip {3}]","py.presence.adresses_ip_dans_le_journal_masquees":"adresses IP dans le journal : masquées (défaut), en clair, ou absentes","py.presence.aucun_bannissement":"(aucun bannissement)","py.presence.ban_ip":"banni (IP)","py.presence.banned":"banni","py.presence.banned_line":"{0} banni ({1})","py.presence.bannissement_de_0_leve":"bannissement de {0} levé","py.presence.certificat_tls_wss":"certificat TLS (wss://)","py.presence.chat":"chat","py.presence.cle_0_ip_1":"clé {0} ip {1}","py.presence.cle_privee_tls":"clé privée TLS","py.presence.commande_inconnue_0_tape_aide":"commande inconnue : {0} (tape « aide »)","py.presence.commandes_tape_les_ici_puis_entree":"commandes (tape-les ici, puis Entrée) :\n  liste                           visiteurs connectés (n°, nom, rôle, salon, durée, IP)\n  ejecter <n°|nom> [raison]       déconnecte le visiteur (il peut revenir)\n  bannir <n°|nom> [minutes] [raison]   éjecte et interdit sa clé et son IP (IPv6 : son préfixe /64 ; défaut 60 min ; 0 = définitif)\n  bans                            bannissements en cours\n  debannir <n° de bans>           lève un bannissement\n  rooms                           salons connus : connectés, visites, clé (casse exacte)\n  visits-key <salon> [off]        clé du journal des visites d'un salon (nouvelle clé, ou off pour la retirer ; seul : liste)\n  creators                        créateurs (fichier --creators relu) : préfixe, état, salons ouverts, promeneurs, origines\n  oublier <pseudo>                libère un pseudo réservé (son propriétaire le perd ; le premier qui le demande l'obtient)\n  pseudos [filtre]                liste les pseudos réservés (code #XXXX du propriétaire, dernière venue, expiration)\n  orateurs                        par salon : orateur, micros du public, micros coupés par un DJ\n  orateur <n°|nom>                donne la parole à ce visiteur (dans son salon)\n  orateur off <salon>             retire l'orateur du salon\n  muet <salon> on|off             coupe ou rend les micros du public (il faut un orateur ou un DJ)\n  version                         numéro de version et révision de ce fichier\n  aide                            ce message\n  (un nom contenant des espaces : utilise le n° de « liste »)","py.presence.comportement_inapproprie":"comportement inapproprié","py.presence.connexions_simultanees_par_adresse_ip":"connexions simultanées par adresse IP (IPv6 : par préfixe /64)","py.presence.debut":"début","py.presence.deconnexion":"déconnexion","py.presence.definitif":"définitif","py.presence.delai_mini_entre_deux_messages_d":"délai mini entre deux messages d'un visiteur (s)","py.presence.derniers_messages_rejoues_aux_nouveaux_arriv":"derniers messages rejoués aux nouveaux arrivants (défaut 200 ; 0 = aucun) ; les plus anciens se demandent par paquets de 50 (message history)","py.presence.derriere_un_reverse_proxy_en_tete":"derrière un reverse proxy : en-tête portant l'IP réelle du visiteur (ex. X-Forwarded-For, CF-Connecting-IP) ; à n'activer que si le serveur n'est joignable que par ce proxy","py.presence.duree_0_min_1_02d_s":"durée {0} min {1:02d} s","py.presence.ejecte_par_l_hote":"éjecté par l'hôte","py.presence.erreur_de_commande_0":"[erreur de commande] {0}","py.presence.ev.ban":"bannissement","py.presence.ev.connect":"connexion","py.presence.ev.end":"fin","py.presence.ev.kick":"éjection","py.presence.ev.name":"nom","py.presence.ev.refuse":"refus","py.presence.ev.empty":"vide","py.presence.ev.http":"requête http","py.presence.empty":"connexion ouverte puis fermée sans requête ({0} depuis la dernière ligne de cette adresse ; préconnexion d'un navigateur, test de port ou robot : sans danger)","py.presence.http":"GET {1}, hôte {2}, agent {3} : ce n'est pas une ouverture de WebSocket ({4}) ({0} depuis la dernière ligne de cette adresse ; navigateur qui ouvre l'adresse du serveur, robot ou test : sans danger)","py.presence.ev.raw":"requête illisible","py.presence.raw":"{1}, début « {2} » ({0} depuis la dernière ligne de cette adresse ; robot qui sonde le port : sans danger)","py.presence.rawkind.misc":"ce n'est pas une requête HTTP","py.presence.rawkind.rdp":"sondage du Bureau à distance Windows (RDP)","py.presence.rawkind.tls":"connexion chiffrée (https) sur un port sans chiffrement","py.presence.ev.walk":"promenade","py.presence.ev.version":"version","py.presence.fichier_de_bannissements_illisible_0_ignore":"[!] fichier de bannissements illisible ({0}) : ignoré","py.presence.fichier_de_journal_tourne_chaque_nuit":"fichier de journal (tourné chaque nuit) ; chemin relatif = dossier du script","py.presence.fichier_des_bannissements_chemin_relatif_dos":"fichier des bannissements ; chemin relatif = dossier du script","py.presence.help.host":"adresse d'écoute (0.0.0.0 = toutes les interfaces ; 127.0.0.1 = cette machine seulement)","py.presence.help.maxtotal":"connexions simultanées au total, tous salons confondus","py.presence.help.port":"port d'écoute des visiteurs","py.presence.history_days":"jours de messages relus et conservés dans --history-file au démarrage (défaut 30 ; 0 = tout conserver)","py.presence.history_file":"fichier d'historique du chat (une ligne JSON par message : heure, pseudo, texte, salon ; jamais l'adresse IP) : relu au démarrage pour garder l'historique entre deux relances ; désactivé par défaut. Ce sont des données personnelles","py.presence.history_loaded":"historique : {0} message(s) relu(s), {1} ignoré(s) ou trop ancien(s) ({2})","py.presence.history_write_error":"historique : écriture impossible ({0})","py.presence.jours_de_journal_conserves":"jours de journal conservés","py.presence.leve":"levé","py.presence.limite_de_connexions_par_ip":"limite de connexions par IP","py.presence.list_line":"  n°{0:<4} {1:<26} {2:<10} salon={3:<16} {4} min {5:02d} s   ip {6}","py.presence.log_line":"{0:<11} | salon={1} | {2}","py.presence.longueur_max_d_un_message_de":"longueur max d'un message, dans le chat et en privé ; la page en montre 500 caractères au plus (200 avant la 1.16.100)","py.presence.messages_max_par_fenetre_de_10":"messages max par fenêtre de 10 s et par visiteur","py.presence.moderation_tape_aide_pour_la_liste":"modération : tape « aide » pour la liste des commandes (liste, ejecter, bannir, bans, debannir, oublier, pseudos, rooms, visits-key, creators, orateurs, orateur, muet, version)","py.presence.nobody":"(personne)","py.presence.noms_interdits_a_la_reservation_separes":"noms interdits à la réservation, séparés par des virgules (ex. admin,moderateur)","py.presence.old_name":"ancien : {0}","py.presence.origines_autorisees_separees_par_des_virgule":"origines autorisées, séparées par des virgules (défaut : toutes)","py.presence.personne_ne_correspond_a_0_tape":"personne ne correspond à « {0} » (tape « liste »)","py.presence.plusieurs_visiteurs_correspondent_utilise_le":"plusieurs visiteurs correspondent, utilise le n° :","py.presence.promeneur_0_dans_le_salon":"promeneur ({0} dans le salon)","py.presence.promeneurs_max_par_salon":"promeneurs max par salon","py.presence.registre_des_noms_reserves_vide_en":"registre des noms réservés (vide = en mémoire seulement) ; chemin relatif = dossier du script","py.presence.registre_illisible_0_demarrage_a_vide":"[!] registre illisible ({0}) : démarrage à vide","py.presence.role.spectator":"spectateur","py.presence.role.walker":"promeneur","py.presence.salon_plein":"salon plein","py.presence.serveur_adresse_a_donner_a_presence":"serveur | adresse à donner à --presence-url : {0}://{1}:{2}","py.presence.serveur_adresses_a_donner_a_presence":"serveur | adresses à donner à --presence-url : {0}://127.0.0.1:{1} (cette machine)","py.presence.serveur_de_presence_glb2html_websocket":"presence_server.py {0} : serveur de présence glb2html (WebSocket) : visiteurs, chat, modération.","py.presence.serveur_journal_0_registre_des_noms":"serveur | journal : {0} | registre des noms : {1}","py.presence.serveur_n_utilise_jamais_0_0":"serveur | n'utilise jamais 0.0.0.0 dans --presence-url : c'est une adresse d'écoute, pas une destination","py.presence.star_hint":"serveur | ou {0}://*:{1} : le même nom que la page qui se connecte (conseillé si tes pages sont ouvertes par plusieurs adresses : localhost, réseau, nom public)","py.presence.serveur_presence_server_0_ecoute_sur":"serveur | presence_server {0} | écoute sur {1}:{2}  (Ctrl+C pour arrêter)","py.presence.spectateurs_vue_globale_max_tous_salons":"spectateurs (vue globale) max, tous salons","py.presence.spectator_paren":"(spectateur)","py.presence.trop_de_messages_patiente_quelques_secondes":"Trop de messages, patiente quelques secondes.","py.presence.trop_de_spectateurs":"trop de spectateurs","py.presence.un_nom_non_utilise_depuis_ce":"un nom non utilisé depuis ce nombre de jours est libéré","py.presence.until_date":"jusqu’au {0}","py.presence.usage_ban":"usage : bannir <n°|nom> [minutes] [raison]","py.presence.usage_kick":"usage : ejecter <n°|nom> [raison]","py.presence.usage_unban":"usage : debannir <n° de « bans »>","py.presence.ev.forget":"pseudo libéré","py.presence.forget_done":"pseudo « {0} » libéré : le premier navigateur qui le demandera l'obtiendra","py.presence.forget_logged":"ancien propriétaire #{0}","py.presence.forget_none":"aucun pseudo réservé ne correspond à « {0} »","py.presence.forget_online":"(son ancien propriétaire est connecté : son nom affiché ne change pas avant sa prochaine connexion)","py.presence.usage_forget":"usage : oublier <pseudo>   (le pseudo comme tu veux : casse, accents et espaces sans importance)","py.presence.names_head":"pseudos réservés ({0}) :","py.presence.names_line":"  {0} #{1}  dernière venue {2}, libre le {3} si inutilisé{4}","py.presence.names_none":"(aucun pseudo réservé)","py.presence.names_online":"(connecté)","py.presence.zone":"zone","py.presence.radio":"radio","py.presence.radio.ask":"titre demandé pour {0}","py.presence.radio.notlisted":"adresse hors de --radios, pas de titre : {0}","py.presence.radio.title":"titre « {0} »","py.presence.radio.none":"pas de titre : {0}","py.presence.radio.nometa":"le flux n'envoie pas de métadonnées ICY (icy-metaint : {0})","py.presence.radio.short":"flux coupé avant le bloc de métadonnées ({0} octets lus sur {1})","py.presence.radio.notitle":"bloc de métadonnées sans StreamTitle : {0}","py.presence.radio.empty":"titre vide dans le flux (la radio n'y écrit pas ses titres)","py.presence.help.visits":"fichier du journal des visites (une ligne JSON par visite, sans IP ; vide = pas de journal ; chemin relatif au dossier du script)","py.presence.help.visits_days":"jours de visites conservés dans ce journal (0 = tous)","py.presence.help.visits_names":"note aussi le pseudo des visiteurs dans le journal des visites (promeneurs, et visiteurs en vue globale si leur page en envoie un)","py.presence.help.visits_keys":"fichier des clés d'accès au journal des visites (empreintes seulement, chemin relatif au dossier du script)","py.presence.help.visits_keys_note":"fichier où chaque clé créée par « visits-key » est aussi écrite EN CLAIR (date, salon, clé), pour la retrouver ; vide (défaut) : rien n'est écrit ; à garder sur la machine du serveur, lisible par toi seul","py.presence.ev.visits":"visites","py.presence.visits.rate":"trop d'essais de clé","py.presence.visits.badkey":"clé refusée","py.presence.visits.granted":"résumé envoyé","py.presence.visits.yes":"oui","py.presence.visits.no":"non","py.presence.visits_on":"serveur : journal des visites {0} (conservé {1} jours, 0 = tous ; pseudos : {2})","py.presence.radios_on":"serveur : titres des radios pour {0} adresse(s) de {1}, toutes les {2} s","py.presence.radios_off":"serveur : pas de titre des radios (option --radios FICHIER)","py.presence.radios.missing":"fichier des radios absent : {0} (aucun titre)","py.presence.radios.bad":"fichier des radios illisible : {0} ({1}) ; la liste précédente est gardée","py.presence.map_names_on":"serveur : les pseudos sont donnés aux cartes qui présentent la clé --map-names-key (5 clés refusées par minute et par adresse au plus)","py.presence.help.map_names_key":"donne le pseudo des promeneurs et des visiteurs en vue globale aux cartes ouvertes avec cette clé (carte.html#pseudos=CLÉ ; 8 caractères au moins)","py.presence.help.guide_key":"clé du guide IA (orbia.py) : lui seul peut entrer avec elle ; il ne compte ni dans les visiteurs ni dans les limites, et personne ne peut prendre son nom (8 caractères au moins)","py.presence.help.guide_name":"nom du guide IA (défaut : Orbia)","py.presence.guide_key_short":"--guide-key : {0} caractères au moins","py.presence.guide_on":"guide IA : {0}, attendu avec sa clé","py.presence.ev.guide":"guide IA","py.presence.help.max_names":"pseudos réservés au plus dans le registre (défaut 10000) : au-delà, un nouveau venu garde un nom suffixé (#code), non réservé","py.presence.help.map_names":"ancienne option (1.3.1), sans effet (un avertissement le dit) : utiliser --map-names-key SECRET","py.presence.map_key_short":"--map-names-key : la clé doit avoir {0} caractères au moins","py.presence.map_names_old":"--map-names n'existe plus : les pseudos de la carte sont protégés par une clé (--map-names-key SECRET) ; aucun pseudo n'est donné","py.presence.ev.mapnames":"pseudos de la carte","py.presence.visits_write_err":"journal des visites {0} : écriture impossible ({1})","py.presence.vkey.unreadable":"fichier des clés de visites illisible : {0} (démarrage sans clé)","py.presence.help.no_trust_creator":"exige la clé du salon même pour une page dont le config.json déclare « Creator » (par défaut, une telle page commande le DJ, les lumières, la nuit, la modération et le journal des visites de son salon comme si elle avait la clé)","py.presence.demo.on":"prend les commandes de la démonstration","py.presence.demo_on":"DJ de démonstration, premier arrivé premier servi : {0} (--dj-demo)","py.presence.help.dj_demo":"salons de démonstration, séparés par des virgules : un visiteur à la fois, sans clé, y commande lumières, écrans, musiques et radios, et tous le voient ; ni modération, ni micros, ni objets (la page doit avoir « djDemo » dans son config.json)","py.presence.objs.write":"objets du salon {0} : écriture impossible ({1})","py.presence.help.objects_dir":"dossier où le serveur écrit, par salon, les objets modifiés que le créateur garde (déplacés, effacés, fantômes, importés ; les arrivants les retrouvent) ; les modifications des visiteurs restent en mémoire et sont oubliées quand le salon se vide ; vide : en mémoire seulement (perdus à l'arrêt) ; défaut : presence_objets, à côté du script","py.presence.help.avatar_max_mb":"taille maximale, en Mo, de l'avatar personnel d'un visiteur montré aux autres (défaut 20, au plus 100 ; 0 : aucun avatar personnel) ; gardé en mémoire le temps de sa visite, jamais sur le disque","py.presence.ev.avatar":"avatar","py.presence.avatar.size":"{0} Mo","py.presence.help.import_max_mb":"taille maximale d'un GLB importé par un créateur et partagé avec les autres visiteurs, en Mo (défaut 50, au plus 50)","py.presence.help.import_room_mb":"total maximal des GLB importés gardés par salon, en Mo (défaut 2048)","py.presence.help.import_max_count":"nombre maximal de GLB importés gardés par salon (défaut 500)","py.presence.help.creators":"fichier des créateurs autorisés (origines de leurs pages, préfixe de salon, limites ; relu à chaud, chemin relatif au dossier du script) ; absent : tout le monde est accepté","py.presence.help.radios":"fichier JSON : liste des adresses de flux radio dont le serveur lit le titre du morceau pour les pages (zones radio) ; sans l'option, aucun titre","py.presence.help.radios_every":"avec --radios : secondes entre deux lectures du titre d'un flux écouté (défaut 30, 5 au moins)","py.presence.cr.bad":"créateurs : entrée {0} ignorée (id manquant ou invalide : lettres, chiffres, - et _, 32 au plus)","py.presence.cr.badprefix":"créateurs : entrée {0} ignorée (préfixe {1} invalide : lettres, chiffres, espace, - et _, sans point)","py.presence.cr.dup":"créateurs : entrée {0} ignorée ({1} déjà utilisé par une entrée précédente)","py.presence.cr.nulljson":"créateurs : {0} : origine null écrite sans guillemets, ignorée (écrire \"null\" entre guillemets pour une page ouverte depuis le disque)","py.presence.cr.origindup":"créateurs : l'origine {0} appartient déjà à {1}, ignorée pour {2}","py.presence.cr.missing":"fichier des créateurs absent : {0} ; toute connexion est refusée tant qu'il n'existe pas","py.presence.cr.unreadable":"fichier des créateurs illisible : {0} ({1}) ; liste précédente gardée","py.presence.cr.loaded":"créateurs : {0} lus dans {1}","py.presence.cr.on":"serveur : créateurs {0} ({1}) ; une page d'une autre origine est refusée","py.presence.cr.off":"aucun fichier de créateurs (lance le serveur avec --creators FICHIER) : toutes les pages sont acceptées","py.presence.cr.none":"aucun créateur valide dans {0} : toute connexion est refusée","py.presence.cr.line":"  {0:<16} préfixe : {1}   {2}   salons ouverts : {3}{4}   promeneurs : {5}{6}","py.presence.cr.noprefix":"(aucun : tous les autres salons)","py.presence.cr.active":"actif","py.presence.cr.suspended":"suspendu","py.presence.cr.max":" / {0} au plus","py.presence.cr.origins":"      origines : {0}","py.presence.cr.noorigin":"(aucune)","py.presence.cr.refuse.origin":"origine non déclarée : {0}","py.presence.cr.refuse.off":"créateur {0} suspendu","py.presence.cr.refuse.room":"salon {0} hors des salons de {1}","py.presence.cr.refuse.rooms":"{0} : déjà {1} salons ouverts","py.presence.vkey.none":"aucune clé de journal des visites","py.presence.vkey.line":"  salon « {0} » : clé créée le {1}","py.presence.vkey.unknown":"aucune clé pour le salon « {0} »","py.presence.vkey.off":"clé du salon « {0} » retirée","py.presence.vkey.note":"clé aussi écrite en clair dans {0}","py.presence.vkey.note.err":"impossible d'écrire la clé dans {0} : {1}","py.presence.vkey.note.off":"clé retirée","py.presence.vkey.new":"clé du journal des visites du salon « {0} » : {1}\n  (affichée une seule fois ; donne-la au créateur avec l'adresse de sa page suivie de #visits ; l'ancienne clé ne marche plus)","py.presence.vkey.inactive":"attention : le journal des visites est inactif (lance le serveur avec --visits FICHIER)","py.presence.vkey.case":"attention : aucune visite ni aucun visiteur pour le salon « {0} » ; salon connu avec une autre casse : {1}. La casse compte : refais visits-key avec le nom exact (cette clé reste valable pour « {0} »).","py.presence.rooms.none":"aucun salon connu (ni visiteur connecté, ni visite enregistrée, ni clé)","py.presence.rooms.line":"  {0:<24} connectés : {1} ({2} en promenade)   visites : {3}{4}   clé : {5}","py.presence.rooms.last":", dernière le {0}","py.presence.rooms.novisits":"  (journal des visites inactif : lance le serveur avec --visits FICHIER pour compter les visites)","py.presence.rooms.note":"  (casse exacte ; un salon jamais visité et sans clé n'apparaît pas : son nom est la valeur room de NOM.config.json, par défaut le nom de la page)","py.presence.help.idle_walk":"minutes sans position après lesquelles un promeneur devient muet : ni compté ni montré aux autres, de retour à sa première position (défaut 3 ; 0 = jamais)","py.presence.idle_since":"muet (aucune position depuis {0} min) : retiré de l'affichage et des comptes","py.presence.idle_back":"de retour (position reçue)","py.presence.idle_on":"promeneur muet après {0:g} min sans position (--idle-walk)","py.presence.idle_off":"promeneurs muets : jamais (--idle-walk 0)","py.presence.role.idle":"muet","py.presence.dm":"MP","py.presence.help.no_dm":"désactive les messages privés entre promeneurs (message « dm »)","py.presence.help.no_voice":"désactive la voix : messages « rtc » (signalisation) et mode orateur","py.presence.help.ice":"adresse d'un serveur STUN envoyée aux pages pour la voix, de la forme stun:ADRESSE:PORT (ou stuns:) ; option répétable, 4 au plus ; aucune par défaut","py.presence.ice_bad":"--ice : une adresse de la forme stun:ADRESSE:PORT (ou stuns:ADRESSE:PORT), 4 au plus","py.presence.ev.speaker":"orateur","py.presence.ev.mod":"modération","py.presence.mod.badkey":"clé du salon refusée (modération)","py.presence.mod.rate":"trop d'essais de clé (modération)","py.presence.mod.unban":"bannissement de {0} levé","py.presence.mod.by":"(depuis la page, par {0})","py.presence.ban_room":"[salon {0}]","py.presence.help.no_mod":"désactive la modération depuis la page (messages « mod ») ; la console du serveur reste disponible","py.presence.speaker.on":"parole donnée à {0}","py.presence.speaker.off":"fin de l'orateur","py.presence.speaker.rate":"trop d'essais de clé","py.presence.speaker.badkey":"clé refusée","py.presence.speaker.mute":"micros du public coupés","py.presence.speaker.unmute":"micros du public rendus","py.presence.ev.sync":"playlist","py.presence.sync.start":"départ de la liste « {1} » de la zone « {0} »","py.presence.sync.pause":"pause de la liste « {1} » de la zone « {0} »","py.presence.sync.resume":"reprise de la liste « {1} » de la zone « {0} »","py.presence.sync.restore":"remise en place de la liste « {1} » de la zone « {0} » (en pause)","py.presence.sync.stop":"arrêt de la liste « {1} » de la zone « {0} »","py.presence.help.live":"fichier JSON : liste des flux « direct » (adresse du flux comme dans la zone radio, ou objet {\"url\", \"status\"}) ; tant qu'un DJ y est branché (point de montage Icecast avec une source, lu dans status-json.xsl), le micro des visiteurs de la zone radio est coupé ; sans l'option, aucun muet de DJ","py.presence.help.live_every":"avec --live : secondes entre deux lectures du statut d'Icecast (défaut 10, 5 au moins)","py.presence.live":"direct","py.presence.live.on":"DJ en direct : micros coupés dans la zone","py.presence.live.off":"fin du direct : micros rendus","py.presence.live.err":"statut d'Icecast illisible ({0})","py.presence.live.missing":"fichier des flux direct absent : {0} (aucun muet de DJ)","py.presence.live.bad":"fichier des flux direct illisible : {0} ({1}) ; la liste précédente est gardée","py.presence.live_on":"serveur : {0} flux direct (micros coupés pendant un DJ) de {1}, statut lu toutes les {2} s","py.presence.live_off":"serveur : pas de muet de DJ (option --live FICHIER)","py.presence.spk.none":"(aucun salon connecté)","py.presence.spk.who":"{0} (n°{1})","py.presence.spk.line":"  {0:<24} orateur : {1:<30} micros du public : {2:<7} coupés par un DJ : {3}","py.presence.spk.cut":"coupés","py.presence.spk.free":"libres","py.presence.spk.room_none":"aucun salon « {0} » (tape « orateurs » pour les salons connectés)","py.presence.spk.room_many":"plusieurs salons « {0} » ne diffèrent que par la casse : écris le nom exact","py.presence.spk.spectator":"« {0} » est spectateur : il ne peut pas être orateur","py.presence.spk.usage":"usage : orateur [<n°|nom> | off <salon>]   (seul : liste des salons)","py.presence.spk.usage_mute":"usage : muet <salon> on|off","py.presence.spk.nospeaker":"salon « {0} » : pas d'orateur ni de DJ (donne d'abord la parole : orateur <n°|nom>)"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce","py.presence.0_1_20_jusqu_au_2":"  {0}. {1:<20} fino al {2:<17} {3}","py.presence.0_1_2_autres_appareils_du":" · {0}://{1}:{2} (altri dispositivi della rete)","py.presence.0_ejecte":"{0} espulso","py.presence.0_id_1_cle_2_ip":"{0} [id {1}, chiave {2}, ip {3}]","py.presence.adresses_ip_dans_le_journal_masquees":"indirizzi IP nel registro: mascherati (predefinito), in chiaro, o assenti","py.presence.aucun_bannissement":"(nessun bando)","py.presence.ban_ip":"bandito (IP)","py.presence.banned":"bandito","py.presence.banned_line":"{0} bandito ({1})","py.presence.bannissement_de_0_leve":"bando di {0} revocato","py.presence.certificat_tls_wss":"certificato TLS (wss://)","py.presence.chat":"chat","py.presence.cle_0_ip_1":"chiave {0} ip {1}","py.presence.cle_privee_tls":"chiave privata TLS","py.presence.commande_inconnue_0_tape_aide":"comando sconosciuto: {0} (scrivi «aide»)","py.presence.commandes_tape_les_ici_puis_entree":"comandi (scrivili qui, poi Invio):\n  liste                           visitatori connessi (n°, nome, ruolo, sala, durata, IP)\n  ejecter <n°|nome> [motivo]      disconnette il visitatore (può tornare)\n  bannir <n°|nome> [minuti] [motivo]   espelle e vieta la sua chiave e il suo IP (IPv6: il suo prefisso /64; predefinito 60 min; 0 = definitivo)\n  bans                            bandi in corso\n  debannir <n° di bans>           revoca un bando\n  rooms                           sale note: connessi, visite, chiave (maiuscole/minuscole esatte)\n  visits-key <sala> [off]         chiave del registro delle visite di una sala (nuova chiave, oppure off per toglierla; da solo: elenco)\n  creators                        creatori (file --creators riletto): prefisso, stato, sale aperte, passeggiatori, origini\n  oublier <pseudonimo>            libera uno pseudonimo riservato (il suo proprietario lo perde; il primo che lo chiede lo ottiene)\n  pseudos [filtro]                elenca gli pseudonimi riservati (codice #XXXX del proprietario, ultima visita, scadenza)\n  orateurs                        per sala: oratore, microfoni del pubblico, microfoni spenti da un DJ\n  orateur <n°|nome>               dà la parola a questo visitatore (nella sua sala)\n  orateur off <sala>              toglie l'oratore dalla sala\n  muet <sala> on|off              spegne o riaccende i microfoni del pubblico (serve un oratore o un DJ)\n  version                         numero di versione e revisione di questo file\n  aide                            questo messaggio\n  (un nome che contiene spazi: usa il n° di «liste»)","py.presence.comportement_inapproprie":"comportamento inappropriato","py.presence.connexions_simultanees_par_adresse_ip":"connessioni simultanee per indirizzo IP (IPv6: per prefisso /64)","py.presence.debut":"inizio","py.presence.deconnexion":"disconnessione","py.presence.definitif":"definitivo","py.presence.delai_mini_entre_deux_messages_d":"intervallo minimo tra due messaggi di un visitatore (s)","py.presence.derniers_messages_rejoues_aux_nouveaux_arriv":"ultimi messaggi riproposti ai nuovi arrivati (predefinito 200; 0 = nessuno); i più vecchi si richiedono a pacchetti di 50 (messaggio history)","py.presence.derriere_un_reverse_proxy_en_tete":"dietro un reverse proxy: intestazione che porta l'IP reale del visitatore (es. X-Forwarded-For, CF-Connecting-IP); da attivare solo se il server è raggiungibile solo tramite questo proxy","py.presence.duree_0_min_1_02d_s":"durata {0} min {1:02d} s","py.presence.ejecte_par_l_hote":"espulso dall'host","py.presence.erreur_de_commande_0":"[errore di comando] {0}","py.presence.ev.ban":"bando","py.presence.ev.connect":"connessione","py.presence.ev.end":"fine","py.presence.ev.kick":"espulsione","py.presence.ev.name":"nome","py.presence.ev.refuse":"rifiuto","py.presence.ev.empty":"vuoto","py.presence.ev.http":"richiesta http","py.presence.empty":"connessione aperta poi chiusa senza richiesta ({0} dall'ultima riga di questo indirizzo; preconnessione di un browser, test di porta o robot: senza pericolo)","py.presence.http":"GET {1}, host {2}, agente {3}: non è un'apertura di WebSocket ({4}) ({0} dall'ultima riga di questo indirizzo; browser che apre l'indirizzo del server, robot o test: senza pericolo)","py.presence.ev.raw":"richiesta illeggibile","py.presence.raw":"{1}, inizio «{2}» ({0} dall'ultima riga di questo indirizzo; robot che sonda la porta: senza pericolo)","py.presence.rawkind.misc":"non è una richiesta HTTP","py.presence.rawkind.rdp":"sondaggio del Desktop remoto di Windows (RDP)","py.presence.rawkind.tls":"connessione cifrata (https) su una porta senza cifratura","py.presence.ev.walk":"passeggiata","py.presence.fichier_de_bannissements_illisible_0_ignore":"[!] file dei bandi illeggibile ({0}): ignorato","py.presence.fichier_de_journal_tourne_chaque_nuit":"file di registro (ruotato ogni notte); percorso relativo = cartella dello script","py.presence.fichier_des_bannissements_chemin_relatif_dos":"file dei bandi; percorso relativo = cartella dello script","py.presence.help.host":"indirizzo di ascolto (0.0.0.0 = tutte le interfacce; 127.0.0.1 = solo questa macchina)","py.presence.help.maxtotal":"connessioni simultanee in totale, tutte le sale insieme","py.presence.help.port":"porta di ascolto dei visitatori","py.presence.history_days":"giorni di messaggi riletti e conservati in --history-file all'avvio (predefinito 30; 0 = conservare tutto)","py.presence.history_file":"file di cronologia della chat (una riga JSON per messaggio: ora, pseudonimo, testo, sala; mai l'indirizzo IP): riletto all'avvio per mantenere la cronologia tra due riavvii; disattivato per impostazione predefinita. Sono dati personali","py.presence.history_loaded":"cronologia: {0} messaggio/i riletto/i, {1} ignorato/i o troppo vecchio/i ({2})","py.presence.history_write_error":"cronologia: scrittura impossibile ({0})","py.presence.jours_de_journal_conserves":"giorni di registro conservati","py.presence.leve":"revocato","py.presence.limite_de_connexions_par_ip":"limite di connessioni per IP","py.presence.list_line":"  n°{0:<4} {1:<26} {2:<10} sala={3:<16} {4} min {5:02d} s   ip {6}","py.presence.log_line":"{0:<11} | sala={1} | {2}","py.presence.longueur_max_d_un_message_de":"lunghezza massima di un messaggio di chat","py.presence.messages_max_par_fenetre_de_10":"messaggi massimi per finestra di 10 s e per visitatore","py.presence.moderation_tape_aide_pour_la_liste":"moderazione: scrivi «aide» per l'elenco dei comandi (liste, ejecter, bannir, bans, debannir, oublier, pseudos, rooms, visits-key, creators, orateurs, orateur, muet, version)","py.presence.nobody":"(nessuno)","py.presence.noms_interdits_a_la_reservation_separes":"nomi vietati alla riserva, separati da virgole (es. admin,moderatore)","py.presence.old_name":"precedente: {0}","py.presence.origines_autorisees_separees_par_des_virgule":"origini autorizzate, separate da virgole (predefinito: tutte)","py.presence.personne_ne_correspond_a_0_tape":"nessuno corrisponde a «{0}» (scrivi «liste»)","py.presence.plusieurs_visiteurs_correspondent_utilise_le":"più visitatori corrispondono, usa il n°:","py.presence.promeneur_0_dans_le_salon":"passeggiatore ({0} nella sala)","py.presence.promeneurs_max_par_salon":"passeggiatori massimi per sala","py.presence.registre_des_noms_reserves_vide_en":"registro dei nomi riservati (vuoto = solo in memoria); percorso relativo = cartella dello script","py.presence.registre_illisible_0_demarrage_a_vide":"[!] registro illeggibile ({0}): avvio a vuoto","py.presence.role.spectator":"spettatore","py.presence.role.walker":"passeggiatore","py.presence.salon_plein":"sala piena","py.presence.serveur_adresse_a_donner_a_presence":"server | indirizzo da dare a --presence-url: {0}://{1}:{2}","py.presence.serveur_adresses_a_donner_a_presence":"server | indirizzi da dare a --presence-url: {0}://127.0.0.1:{1} (questa macchina)","py.presence.serveur_de_presence_glb2html_websocket":"presence_server.py {0}: server di presenza glb2html (WebSocket): visitatori, chat, moderazione.","py.presence.serveur_journal_0_registre_des_noms":"server | registro: {0} | registro dei nomi: {1}","py.presence.serveur_n_utilise_jamais_0_0":"server | non usare mai 0.0.0.0 in --presence-url: è un indirizzo di ascolto, non una destinazione","py.presence.star_hint":"server | oppure {0}://*:{1}: lo stesso nome della pagina che si connette (consigliato se le tue pagine sono aperte da più indirizzi: localhost, rete, nome pubblico)","py.presence.serveur_presence_server_0_ecoute_sur":"server | presence_server {0} | in ascolto su {1}:{2}  (Ctrl+C per fermare)","py.presence.spectateurs_vue_globale_max_tous_salons":"spettatori (vista globale) massimi, tutte le sale","py.presence.spectator_paren":"(spettatore)","py.presence.trop_de_messages_patiente_quelques_secondes":"Troppi messaggi, attendi qualche secondo.","py.presence.trop_de_spectateurs":"troppi spettatori","py.presence.un_nom_non_utilise_depuis_ce":"un nome non usato da questo numero di giorni viene liberato","py.presence.until_date":"fino al {0}","py.presence.usage_ban":"uso: bannir <n°|nome> [minuti] [motivo]","py.presence.usage_kick":"uso: ejecter <n°|nome> [motivo]","py.presence.usage_unban":"uso: debannir <n° di «bans»>","py.presence.ev.forget":"pseudonimo liberato","py.presence.forget_done":"pseudonimo «{0}» liberato: il primo browser che lo chiederà lo otterrà","py.presence.forget_logged":"precedente proprietario #{0}","py.presence.forget_none":"nessun pseudonimo riservato corrisponde a «{0}»","py.presence.forget_online":"(il suo precedente proprietario è connesso: il suo nome visualizzato non cambia prima della sua prossima connessione)","py.presence.usage_forget":"uso: oublier <pseudonimo>   (lo pseudonimo come vuoi: maiuscole, accenti e spazi non contano)","py.presence.names_head":"pseudonimi riservati ({0}):","py.presence.names_line":"  {0} #{1}  ultima visita {2}, libero il {3} se inutilizzato{4}","py.presence.names_none":"(nessun pseudonimo riservato)","py.presence.names_online":"(connesso)","py.presence.zone":"zona","py.presence.radio":"radio","py.presence.radio.ask":"titolo richiesto per {0}","py.presence.radio.notlisted":"indirizzo fuori da --radios, nessun titolo: {0}","py.presence.radio.title":"titolo «{0}»","py.presence.radio.none":"nessun titolo: {0}","py.presence.radio.nometa":"il flusso non invia metadati ICY (icy-metaint: {0})","py.presence.radio.short":"flusso interrotto prima del blocco di metadati ({0} byte letti su {1})","py.presence.radio.notitle":"blocco di metadati senza StreamTitle: {0}","py.presence.radio.empty":"titolo vuoto nel flusso (la radio non vi scrive i suoi titoli)","py.presence.help.visits":"file del registro delle visite (una riga JSON per visita, senza IP; vuoto = nessun registro; percorso relativo alla cartella dello script)","py.presence.help.visits_days":"giorni di visite conservati in questo registro (0 = tutti)","py.presence.help.visits_names":"annota anche lo pseudonimo dei visitatori nel registro delle visite (passeggiatori, e visitatori in vista globale se la loro pagina ne invia uno)","py.presence.help.visits_keys":"file delle chiavi di accesso al registro delle visite (solo impronte, percorso relativo alla cartella dello script)","py.presence.help.visits_keys_note":"file in cui ogni chiave creata da «visits-key» viene scritta anche IN CHIARO (data, sala, chiave) per ritrovarla; vuoto (predefinito): non si scrive nulla; da tenere sulla macchina del server, leggibile solo da te","py.presence.ev.visits":"visite","py.presence.visits.rate":"troppi tentativi di chiave","py.presence.visits.badkey":"chiave rifiutata","py.presence.visits.granted":"riepilogo inviato","py.presence.visits.yes":"sì","py.presence.visits.no":"no","py.presence.visits_on":"server: registro delle visite {0} (conservato {1} giorni, 0 = tutti; pseudonimi: {2})","py.presence.radios_on":"server: titoli delle radio per {0} indirizzo/i di {1}, ogni {2} s","py.presence.radios_off":"server: nessun titolo delle radio (opzione --radios FILE)","py.presence.radios.missing":"file delle radio assente: {0} (nessun titolo)","py.presence.radios.bad":"file delle radio illeggibile: {0} ({1}); l'elenco precedente viene mantenuto","py.presence.map_names_on":"server: gli pseudonimi vengono dati alle mappe che presentano la chiave --map-names-key (al massimo 5 chiavi rifiutate al minuto e per indirizzo)","py.presence.help.map_names_key":"dà lo pseudonimo dei passeggiatori e dei visitatori in vista globale alle mappe aperte con questa chiave (carte.html#pseudos=CHIAVE; almeno 8 caratteri)","py.presence.help.guide_key":"chiave della guida IA (orbia.py): solo lei può entrare con questa; non conta né tra i visitatori né nei limiti, e nessuno può prendere il suo nome (almeno 8 caratteri)","py.presence.help.guide_name":"nome della guida IA (predefinito: Orbia)","py.presence.guide_key_short":"--guide-key: almeno {0} caratteri","py.presence.guide_on":"guida IA: {0}, attesa con la sua chiave","py.presence.ev.guide":"guida IA","py.presence.help.max_names":"al massimo tanti pseudonimi riservati nel registro (predefinito 10000): oltre, un nuovo arrivato mantiene un nome con suffisso (#codice), non riservato","py.presence.help.map_names":"vecchia opzione (1.3.1), senza effetto (un avviso lo dice): usare --map-names-key SECRET","py.presence.map_key_short":"--map-names-key: la chiave deve avere almeno {0} caratteri","py.presence.map_names_old":"--map-names non esiste più: gli pseudonimi della mappa sono protetti da una chiave (--map-names-key SECRET); nessuno pseudonimo viene dato","py.presence.ev.mapnames":"pseudonimi della mappa","py.presence.visits_write_err":"registro delle visite {0}: scrittura impossibile ({1})","py.presence.vkey.unreadable":"file delle chiavi delle visite illeggibile: {0} (avvio senza chiave)","py.presence.help.no_trust_creator":"richiede la chiave della stanza anche per una pagina il cui config.json dichiara \"Creator\" (per impostazione predefinita una tale pagina comanda DJ, luci, notte, moderazione e registro visite della sua stanza come se avesse la chiave)","py.presence.objs.write":"oggetti della stanza {0}: scrittura impossibile ({1})","py.presence.help.objects_dir":"cartella in cui il server scrive, per stanza, gli oggetti modificati che il creatore conserva (spostati, eliminati, fantasma, importati; chi arriva li ritrova); le modifiche dei visitatori restano in memoria e vengono dimenticate quando la stanza si svuota; vuoto: solo in memoria (persi allo spegnimento); predefinita: presence_objets, accanto allo script","py.presence.help.avatar_max_mb":"dimensione massima in MB dell'avatar personale di un visitatore mostrato agli altri (predefinita 20, al massimo 100; 0: nessun avatar personale); in memoria durante la sua visita, mai su disco","py.presence.ev.avatar":"avatar","py.presence.avatar.size":"{0} MB","py.presence.help.import_max_mb":"dimensione massima in MB di un GLB importato da un creatore e condiviso con gli altri visitatori (predefinita 8, al massimo 50)","py.presence.help.import_room_mb":"totale massimo dei GLB importati conservati per stanza, in MB (predefinito 2048)","py.presence.help.import_max_count":"numero massimo di GLB importati conservati per stanza (predefinito 500)","py.presence.help.creators":"file dei creatori autorizzati (origini delle loro pagine, prefisso di sala, limiti; riletto a caldo, percorso relativo alla cartella dello script); assente: tutti sono accettati","py.presence.help.radios":"file JSON: elenco degli indirizzi dei flussi radio di cui il server legge il titolo del brano per le pagine (zone radio); senza l'opzione, nessun titolo","py.presence.help.radios_every":"con --radios: secondi tra due letture del titolo di un flusso ascoltato (predefinito 30, almeno 5)","py.presence.cr.bad":"creatori: voce {0} ignorata (id mancante o non valido: lettere, cifre, - e _, al massimo 32)","py.presence.cr.badprefix":"creatori: voce {0} ignorata (prefisso {1} non valido: lettere, cifre, spazio, - e _, senza punto)","py.presence.cr.dup":"creatori: voce {0} ignorata ({1} già usato da una voce precedente)","py.presence.cr.nulljson":"creatori: {0}: origine null scritta senza virgolette, ignorata (scrivere \"null\" tra virgolette per una pagina aperta dal disco)","py.presence.cr.origindup":"creatori: l'origine {0} appartiene già a {1}, ignorata per {2}","py.presence.cr.missing":"file dei creatori assente: {0}; ogni connessione viene rifiutata finché non esiste","py.presence.cr.unreadable":"file dei creatori illeggibile: {0} ({1}); elenco precedente mantenuto","py.presence.cr.loaded":"creatori: {0} letti in {1}","py.presence.cr.on":"server: creatori {0} ({1}); una pagina di un'altra origine viene rifiutata","py.presence.cr.off":"nessun file dei creatori (lancia il server con --creators FILE): tutte le pagine sono accettate","py.presence.cr.none":"nessun creatore valido in {0}: ogni connessione viene rifiutata","py.presence.cr.line":"  {0:<16} prefisso: {1}   {2}   sale aperte: {3}{4}   passeggiatori: {5}{6}","py.presence.cr.noprefix":"(nessuno: tutte le altre sale)","py.presence.cr.active":"attivo","py.presence.cr.suspended":"sospeso","py.presence.cr.max":" / {0} al massimo","py.presence.cr.origins":"      origini: {0}","py.presence.cr.noorigin":"(nessuna)","py.presence.cr.refuse.origin":"origine non dichiarata: {0}","py.presence.cr.refuse.off":"creatore {0} sospeso","py.presence.cr.refuse.room":"sala {0} fuori dalle sale di {1}","py.presence.cr.refuse.rooms":"{0}: già {1} sale aperte","py.presence.vkey.none":"nessuna chiave del registro delle visite","py.presence.vkey.line":"  sala «{0}»: chiave creata il {1}","py.presence.vkey.unknown":"nessuna chiave per la sala «{0}»","py.presence.vkey.off":"chiave della sala «{0}» ritirata","py.presence.vkey.note":"chiave scritta anche in chiaro in {0}","py.presence.vkey.note.err":"impossibile scrivere la chiave in {0}: {1}","py.presence.vkey.note.off":"chiave ritirata","py.presence.vkey.new":"chiave del registro delle visite della sala «{0}»: {1}\n  (mostrata una sola volta; dalla al creatore con l'indirizzo della sua pagina seguito da #visits; la vecchia chiave non funziona più)","py.presence.vkey.inactive":"attenzione: il registro delle visite è inattivo (lancia il server con --visits FILE)","py.presence.vkey.case":"attenzione: nessuna visita né alcun visitatore per la sala «{0}»; sala nota con un'altra capitalizzazione: {1}. La capitalizzazione conta: rifai visits-key con il nome esatto (questa chiave resta valida per «{0}»).","py.presence.rooms.none":"nessuna sala nota (né visitatore connesso, né visita registrata, né chiave)","py.presence.rooms.line":"  {0:<24} connessi: {1} ({2} in passeggiata)   visite: {3}{4}   chiave: {5}","py.presence.rooms.last":", ultima il {0}","py.presence.rooms.novisits":"  (registro delle visite inattivo: lancia il server con --visits FILE per contare le visite)","py.presence.rooms.note":"  (maiuscole/minuscole esatte; una sala mai visitata e senza chiave non compare: il suo nome è il valore room di NOM.config.json, per impostazione predefinita il nome della pagina)","py.presence.help.idle_walk":"minuti senza posizione dopo i quali un passeggiatore diventa muto: né contato né mostrato agli altri, di nuovo alla sua prima posizione (predefinito 3; 0 = mai)","py.presence.idle_since":"muto (nessuna posizione da {0} min): tolto dalla visualizzazione e dai conteggi","py.presence.idle_back":"tornato (posizione ricevuta)","py.presence.idle_on":"passeggiatore muto dopo {0:g} min senza posizione (--idle-walk)","py.presence.idle_off":"passeggiatori muti: mai (--idle-walk 0)","py.presence.role.idle":"muto","py.presence.dm":"MP","py.presence.help.no_dm":"disattiva i messaggi privati tra passeggiatori (messaggio «dm»)","py.presence.help.no_voice":"disattiva la voce: messaggi «rtc» (segnalazione) e modalità oratore","py.presence.help.ice":"indirizzo di un server STUN inviato alle pagine per la voce, della forma stun:INDIRIZZO:PORTA (o stuns:); opzione ripetibile, al massimo 4; nessuno predefinito","py.presence.ice_bad":"--ice: un indirizzo della forma stun:INDIRIZZO:PORTA (o stuns:INDIRIZZO:PORTA), al massimo 4","py.presence.ev.speaker":"oratore","py.presence.ev.mod":"moderazione","py.presence.mod.badkey":"chiave del salotto rifiutata (moderazione)","py.presence.mod.rate":"troppi tentativi di chiave (moderazione)","py.presence.mod.unban":"bando di {0} revocato","py.presence.mod.by":"(dalla pagina, da {0})","py.presence.ban_room":"[salotto {0}]","py.presence.help.no_mod":"disattiva la moderazione dalla pagina (messaggi «mod»); la console del server resta disponibile","py.presence.speaker.on":"parola data a {0}","py.presence.speaker.off":"fine dell'oratore","py.presence.speaker.rate":"troppi tentativi di chiave","py.presence.speaker.badkey":"chiave rifiutata","py.presence.speaker.mute":"microfoni del pubblico disattivati","py.presence.speaker.unmute":"microfoni del pubblico riattivati","py.presence.ev.sync":"playlist","py.presence.sync.start":"avvio della lista «{1}» della zona «{0}»","py.presence.sync.pause":"pausa della lista «{1}» della zona «{0}»","py.presence.sync.resume":"ripresa della lista «{1}» della zona «{0}»","py.presence.sync.restore":"lista «{1}» della zona «{0}» rimessa a posto (in pausa)","py.presence.sync.stop":"arresto della lista «{1}» della zona «{0}»","py.presence.help.live":"file JSON: elenco dei flussi «live» (indirizzo del flusso come nella zona radio, oppure oggetto {\"url\", \"status\"}); finché un DJ vi è collegato (punto di montaggio Icecast con una sorgente, letto in status-json.xsl), il microfono dei visitatori della zona radio è disattivato; senza l'opzione, nessun silenziamento per DJ","py.presence.help.live_every":"con --live: secondi tra due letture dello stato di Icecast (predefinito 10, almeno 5)","py.presence.live":"live","py.presence.live.on":"DJ in diretta: microfoni disattivati nella zona","py.presence.live.off":"fine della diretta: microfoni riattivati","py.presence.live.err":"stato di Icecast illeggibile ({0})","py.presence.live.missing":"file dei flussi live assente: {0} (nessun silenziamento per DJ)","py.presence.live.bad":"file dei flussi live illeggibile: {0} ({1}); l'elenco precedente viene mantenuto","py.presence.live_on":"server: {0} flusso/i live (microfoni disattivati durante un DJ) di {1}, stato letto ogni {2} s","py.presence.live_off":"server: nessun silenziamento per DJ (opzione --live FILE)","py.presence.spk.none":"(nessun salotto connesso)","py.presence.spk.who":"{0} (n.{1})","py.presence.spk.line":"  {0:<24} oratore: {1:<30} microfoni del pubblico: {2:<7} disattivati da un DJ: {3}","py.presence.spk.cut":"disattivati","py.presence.spk.free":"liberi","py.presence.spk.room_none":"nessun salotto «{0}» (digita «orateurs» per i salotti connessi)","py.presence.spk.room_many":"più salotti «{0}» differiscono solo per le maiuscole: scrivi il nome esatto","py.presence.spk.spectator":"«{0}» è spettatore: non può essere oratore","py.presence.spk.usage":"uso: orateur [<n.|nome> | off <salotto>]   (da solo: elenco dei salotti)","py.presence.spk.usage_mute":"uso: muet <salotto> on|off","py.presence.spk.nospeaker":"salotto «{0}»: nessun oratore né DJ (dai prima la parola: orateur <n.|nome>)"}}''')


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


ROOMS: dict[str, dict[int, "Peer"]] = {}
OBJ_HOLD: dict = {}      # 1.15.32 : salon -> {ref objet: pid du porteur} (verrou objtake / objdrop)
HISTORY: dict[str, collections.deque] = {}
HIST_N = 0              # numéro du dernier message enregistré (croissant, repris du fichier d'historique au démarrage)
HIST_MEM = 20000        # messages gardés en mémoire par salon quand --history-file est actif (les plus anciens restent dans le fichier)
PER_IP: dict[str, int] = {}
NEXT_ID = 1
OPTS = None
REG = None
LOG = logging.getLogger("presence")


# ----------------------------------------------------------------- utilitaires
def lan_ip():
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def here(path):
    """Chemin relatif -> relatif au dossier de ce script (et non au dossier de lancement)."""
    if not path:
        return path
    path = os.path.expanduser(path)
    return path if os.path.isabs(path) else os.path.join(os.path.dirname(os.path.abspath(__file__)), path)


def clean_name(s, fallback=""):
    s = re.sub(r"[\x00-\x1f<>#]", "", str(s or "")).strip()[:24]
    return s or fallback


def clean_text(s, limit):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s or ""))
    return re.sub(r"\s+", " ", s).strip()[:limit]


def peer_key(p):
    """1.12.29 : cle courte et stable d'un visiteur (empreinte de son identifiant interne, tronquee), publiee avec ses messages prives et (1.12.30) avec les donnees publiques du visiteur (arrivee, liste) :
    elle permet d'ignorer quelqu'un meme s'il change de pseudo ; sans uid persistant (anon-), elle change a chaque connexion"""
    return hashlib.sha256(("dm:" + p.uidh).encode()).hexdigest()[:12]


def clean_room(s):
    s = re.sub(r"[^\w .\-]", "", str(s or "")).strip()[:64]
    return s or "default"


SANS_NOM = {"visiteur", "visitor", "besucher", "visitante", "visitatore"}      # 1.17.7 : ce que les pages envoient, selon la langue, pour qui n'a pas choisi de pseudo


def norm_name(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())


def finite_list(v, n, lim=1e5, dec=2):
    if not isinstance(v, list) or len(v) != n:
        return None
    out = []
    for x in v:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or abs(x) > lim:
            return None
        out.append(round(float(x), dec))
    return out


def random_color():
    r, g, b = colorsys.hsv_to_rgb(random.random(), 0.65, 0.85)
    return (int(r * 255) << 16) | (int(g * 255) << 8) | int(b * 255)


def announced_color(v):
    """Couleur annoncée par le client dans « hello » (v33) : un entier entre 0 et 0xFFFFFF, sinon None (rejet silencieux : couleur tirée au hasard).
    Un ancien client n'envoie rien : même résultat. Les anciens serveurs ignorent simplement ce champ."""
    if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 0xFFFFFF:
        return None
    return v


def announced_av(v):
    """1.14.34 : type d'avatar annonce par le client (« hello » ou « av ») : un entier de 0 a 7 (type * 2 + variante), sinon None (rejet silencieux : quille par defaut).
    Un ancien client n'envoie rien : meme resultat. Les anciens clients et serveurs ignorent simplement ce champ."""
    if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 7:
        return None
    return v


def announced_cm(v):
    """1.16.74 : taille d'avatar annoncee (« hello » ou « avcm ») : un entier de 20 a 500 centimetres, sinon None (rejet silencieux : 175)."""
    return v if isinstance(v, int) and not isinstance(v, bool) and 20 <= v <= 500 else None


class FrFormatter(logging.Formatter):
    def format(self, record):
        return time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(record.created)) + " | " + record.getMessage()


def hist_add(room, pid, name, text):
    """v37 : enregistre un message (mémoire, et fichier d'historique si --history-file). Jamais d'adresse IP. Retourne l'entrée (n = numéro, t = heure en secondes)."""
    global HIST_N
    HIST_N += 1
    now = time.time()
    e = {"n": HIST_N, "t": int(now), "id": pid, "name": name, "text": text}
    keep = HIST_MEM if OPTS.history_file else OPTS.history
    if keep > 0:
        dq = HISTORY.setdefault(room, collections.deque(maxlen=keep))
        dq.append(e)
    if OPTS.history_file:
        try:
            line = json.dumps({"n": HIST_N, "t": int(now), "d": time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(now)), "room": room, "name": name, "text": text}, ensure_ascii=False, separators=(",", ":"))
            with open(OPTS.history_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError as ex:
            LOG.warning(_tr("py.presence.history_write_error", ex))
    return e


def hist_load():
    """v37 : relit --history-file au démarrage : ignore les lignes illisibles et les messages de plus de --history-days jours (0 = tout garder), puis réécrit le fichier sans eux."""
    global HIST_N
    path = OPTS.history_file
    if not path or not os.path.isfile(path):
        return
    limit = time.time() - OPTS.history_days * 86400 if OPTS.history_days > 0 else None
    kept, total = [], 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                d = json.loads(line)
                n, t, room, name, text = int(d["n"]), int(d["t"]), str(d["room"]), str(d["name"]), str(d["text"])
            except (ValueError, KeyError, TypeError):
                continue
            if limit is not None and t < limit:
                continue
            kept.append((n, t, room, name, text, line))
    kept.sort(key=lambda x: x[0])
    for n, t, room, name, text, _ in kept:
        HIST_N = max(HIST_N, n)
        HISTORY.setdefault(room, collections.deque(maxlen=HIST_MEM)).append({"n": n, "t": t, "id": 0, "name": name, "text": text})
    if len(kept) != total:
        tmp_path = path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write("".join(k[5] + "\n" for k in kept))
        os.replace(tmp_path, path)
    LOG.info(_tr("py.presence.history_loaded", len(kept), total - len(kept), path))


def setup_log():
    LOG.setLevel(logging.INFO)
    LOG.propagate = False
    handlers = [logging.StreamHandler()]
    if OPTS.log:
        handlers.append(logging.handlers.TimedRotatingFileHandler(OPTS.log, when="midnight", backupCount=OPTS.log_days, encoding="utf-8"))
    for h in handlers:
        h.setFormatter(FrFormatter())
        LOG.addHandler(h)
    logging.getLogger("websockets.server").addFilter(EmptyConnFilter())


# v51 : connexion TCP ouverte puis fermée sans requête (préconnexion d'un navigateur, test de port, robot) : websockets 14 et 15
# l'écrivent en trace complète (« opening handshake failed », EOFError) ; une ligne courte au journal, au plus une par minute et par adresse
EMPTY: dict = {}         # IP -> [instant de la dernière ligne écrite, connexions vides depuis]


def caused_by_eof(exc):
    for _ in range(10):
        if exc is None:
            return False
        if isinstance(exc, EOFError):
            return True
        exc = exc.__cause__ or exc.__context__
    return False


def caused_by_header(exc):
    """v52 : requete HTTP bien formee mais qui n'ouvre pas de WebSocket (InvalidUpgrade, « invalid Connection header: keep-alive », ...) : InvalidHeader et ses sous-classes"""
    try:
        from websockets.exceptions import InvalidHeader
    except Exception:
        return False
    for _ in range(10):
        if exc is None:
            return False
        if isinstance(exc, InvalidHeader):
            return True
        exc = exc.__cause__ or exc.__context__
    return False


def caused_by_message(exc):
    """requete illisible (pas du HTTP : sondage du Bureau a distance, connexion TLS sur un port sans chiffrement, octets quelconques) : InvalidMessage"""
    try:
        from websockets.exceptions import InvalidMessage
    except Exception:
        return False
    for _ in range(10):
        if exc is None:
            return False
        if isinstance(exc, InvalidMessage):
            return True
        exc = exc.__cause__ or exc.__context__
    return False


def raw_probe(exc):
    """(sorte, debut) d'une requete illisible, lus dans le message de websockets (« invalid HTTP request line: ... », octets deja echappes)"""
    msg, e = "", exc
    for _ in range(10):
        if e is None:
            break
        if isinstance(e, ValueError):
            msg = str(e)
            break
        e = e.__cause__ or e.__context__
    tail = msg.split("invalid HTTP request line: ", 1)[-1]
    start = re.sub(r"[\x00-\x1f\x7f|]+", " ", tail)[:60]
    kind = "rdp" if "mstshash" in msg.lower() else "tls" if tail.startswith(("\x16\x03", "\\x16\\x03")) else "misc"
    return kind, start


def conn_request():
    """v52 : (chemin, hote, agent) de la requete recue, lus dans la pile d'appels de websockets (variable connection) ; None si introuvable"""
    f = sys._getframe(1)
    while f is not None:
        c = f.f_locals.get("connection")
        rq = getattr(c, "request", None) if c is not None else None
        if rq is not None:
            try:
                h = rq.headers
                return tuple(re.sub(r"[\x00-\x1f\x7f]+", " ", str(v)).replace("|", "/")[:n] for v, n in ((rq.path, 80), (h.get("Host", "?"), 80), (h.get("User-Agent", "-"), 100)))
            except Exception:
                pass
        f = f.f_back
    return None


def empty_conn_ip():
    """adresse de l'appelant, lue dans la pile d'appels de websockets (variable connection) ; « ? » si introuvable.
    Derriere un relais (--proxy-header), l'adresse de l'en-tete quand la requete a ete lue, comme remote_ip ; sinon (connexion vide ou illisible : aucun en-tete lu) celle du relais"""
    f = sys._getframe(1)
    while f is not None:
        c = f.f_locals.get("connection")
        try:
            ra = getattr(c, "remote_address", None) if c is not None else None
            if ra:
                ip = str(ra[0])[:64]
                if OPTS is not None and OPTS.proxy_header:
                    h = getattr(getattr(c, "request", None), "headers", None)
                    v = h.get(OPTS.proxy_header) if h is not None else None
                    if proxy_ip(v):
                        ip = proxy_ip(v)
                return ip
        except Exception:
            pass
        f = f.f_back
    return "?"


class EmptyConnFilter(logging.Filter):
    def filter(self, record):
        ei = record.exc_info
        if not ei:
            return True
        eof = caused_by_eof(ei[1])
        hdr = not eof and caused_by_header(ei[1])
        raw = not eof and not hdr and caused_by_message(ei[1])
        if not (eof or hdr or raw):
            return True              # toute autre erreur de websockets reste affichée en entier
        try:
            ip, now = empty_conn_ip(), time.monotonic()
            kind, start = raw_probe(ei[1]) if raw else ("", "")
            if len(EMPTY) > 1000:
                EMPTY.clear()
            e = EMPTY.setdefault(ip if eof else ("http|" if hdr else "raw|" + kind + "|") + ip, [-1e9, 0])
            e[1] += 1
            if now - e[0] >= 60:
                ipl = f"ip {ip_for_log(ip) if ip != '?' else '?'}"
                if eof:
                    log(_tr("py.presence.ev.empty"), "-", ipl, _tr("py.presence.empty", e[1]))
                elif raw:   # requete illisible : une ligne par sorte (RDP, TLS, autre) au lieu de la trace
                    log(_tr("py.presence.ev.raw"), "-", ipl, _tr("py.presence.raw", e[1], _tr("py.presence.rawkind." + kind), start))
                else:   # v52 : requete HTTP ordinaire (navigateur qui ouvre l'adresse du serveur, robot, test) : la ligne dit laquelle
                    rq = conn_request() or ("?", "?", "-")
                    log(_tr("py.presence.ev.http"), "-", ipl, _tr("py.presence.http", e[1], rq[0], rq[1], rq[2], str(ei[1])[:100]))
                e[0], e[1] = now, 0
        except Exception:
            pass
        return False


def ip_group(ip):
    """cle de regroupement d'une adresse pour la limite par adresse et les bannissements : l'IPv4 telle quelle, l'IPv6 ramenee a son prefixe /64.
    Un abonne a plusieurs adresses IPv6 qui changent : compter ou bannir l'adresse exacte se contournait en changeant la fin de l'adresse."""
    try:
        a = ipaddress.ip_address(str(ip).split("%")[0])
    except ValueError:
        return ip
    if a.version == 6:
        if a.ipv4_mapped is not None:
            return str(a.ipv4_mapped)
        return str(ipaddress.ip_network((a, 64), strict=False))
    return str(a)


def ip_for_log(ip):
    if OPTS.log_ip == "raw":
        return ip
    if OPTS.log_ip == "none":
        return "-"
    return hashlib.sha256((REG.salt + ip).encode()).hexdigest()[:8]


def log(kind, room, who, extra=""):
    line = _tr("py.presence.log_line", kind, room, who)
    if extra:
        line += " | " + re.sub(r"[\r\n]+", " ", str(extra))
    LOG.info(re.sub(r"[\x00-\x1f\x7f]+", " ", line))   # aucun caractere de controle au journal (echappements de terminal venus d'une requete)


class Peer:
    __slots__ = ("guide", "ver", "ver_t", "id", "ws", "name", "color", "p", "yaw", "last", "ip", "chat_times", "spectator", "uidh", "t0", "zone_t", "room", "color_t", "av", "av_t", "gait", "cm", "cm_t", "dance", "dance_t", "hist_t",
                 "wall0", "walk_s", "walk0", "vname", "label", "name_t", "radio", "radio_t", "idle", "dm_times", "rtc_times", "live", "live_t", "dj", "djurls", "mod_t", "sync_t", "light_t", "lset_t", "lset_log", "radiocut_t", "obj_t", "door_t", "sit", "lie", "inc", "creator", "imp_t", "touched", "fly", "glb", "glbup", "glb_t", "glb_task")

    def __init__(self, pid, ws, name, color, ip, spectator, uidh, room):
        self.id, self.ws, self.name, self.color, self.ip = pid, ws, name, color, ip
        self.spectator, self.uidh, self.room = spectator, uidh, room
        self.p, self.yaw, self.last, self.zone_t, self.color_t, self.hist_t, self.name_t = None, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        self.av, self.av_t = 0, 0.0      # 1.14.34 : type d'avatar (0 = quille)
        self.gait = 0                          # 1.16.79 : 1 : marche souple choisie
        self.dance, self.dance_t = "", 0.0      # 1.16.77 : objet qui le fait danser
        self.cm, self.cm_t = 175, 0.0      # 1.16.74 : taille de l'avatar en centimetres
        self.guide = False        # 1.16.96 : guide IA (cle --guide-key) : montre a part, compte nulle part
        self.ver, self.ver_t = "", 0.0      # 1.16.94 : version affichee ("" : la region)
        self.creator, self.imp_t = False, 0.0      # 1.15.246 : la page a declare Creator (hello) ; heure de la derniere demande de GLB importe
        self.fly = False          # 1.16.71 : en vol (pos avec fly: true)
        self.glb, self.glbup, self.glb_t, self.glb_task = None, None, 0.0, None      # 1.16.71 : avatar personnel {h, size, tour, data} (en memoire, oublie au depart), envoi en cours, heure du dernier envoi commence, avatar en cours d'expedition vers cette page
        self.touched = set()      # 1.15.265 : objets modifies par cette page avant qu'elle se declare createur
        self.sit = False      # 1.16.10 : assis (pos avec sit: true)
        self.lie = False      # 1.16.46 : allonge (pos avec sit et lie: true)
        self.inc = None       # 1.16.51 : inclinaison [tangage, roulis] en radians
        self.door_t = 0.0     # 1.15.272 : heure du dernier message door
        self.obj_t = 0.0      # 1.15.30 : heure du dernier message obj (cadence propre, separee de pos)
        self.chat_times = []
        self.dm_times = []      # 1.12.29 : heures des derniers messages prives (cadence propre)
        self.rtc_times = []     # 1.13.14 : heures des derniers messages de signalisation de la voix (cadence propre)
        self.t0 = time.monotonic()
        self.wall0, self.walk_s, self.vname = time.time(), 0.0, ""      # v48 : journal des visites
        self.walk0 = None if spectator else self.t0
        self.label = ""      # pseudo d'affichage pour la carte d'un visiteur en vue globale (seulement avec --map-names-key)
        self.radio, self.radio_t = "", 0.0      # 1.10.34 : flux radio écouté (adresse autorisée), heure de la dernière demande
        self.djurls = ()      # 1.13.67 : flux en direct de ma zone (dits a la page, qui y verrouille le choix du flux)
        self.live, self.live_t, self.dj = set(), 0.0, False      # 1.13.21 : flux « direct » de la zone radio ou il se trouve, heure de la derniere demande, micro coupe par un DJ en direct
        self.mod_t = 0.0      # 1.13.24 : heure de la derniere demande de moderation (cadence propre)
        self.sync_t = 0.0      # 1.14.13 : heure de la derniere demande de playlist commune (cadence propre)
        self.lset_t, self.lset_log = 0.0, 0.0   # 1.17.23 : reglage d'un projecteur : derniere demande, derniere ligne au journal
        self.light_t = 0.0     # 1.15.34 : heure de la derniere demande projecteur (cadence propre)
        self.radiocut_t = 0.0  # 1.15.36 : heure de la derniere demande radio DJ (cadence propre ; 1.15.40 : distincte de radio_t, le titre radio)
        self.idle = False      # 1.10.37 : promeneur muet (aucune position depuis --idle-walk minutes) : ni compté ni montré, garde sa place

    def walk_mark(self, walking):
        """v48 : début ou fin de promenade (temps de promenade du journal des visites)"""
        now = time.monotonic()
        if walking and self.walk0 is None:
            self.walk0 = now
        elif not walking and self.walk0 is not None:
            self.walk_s += now - self.walk0
            self.walk0 = None

    def public(self):
        d = {"id": self.id, "name": self.name, "color": self.color, "k": peer_key(self)}   # 1.12.30 : cle stable (pour « ignorer » cote page)
        if self.guide:
            d["guide"] = 1         # 1.16.96 : la page le montre en sphere doree, « (IA) » apres le nom
        if self.av:
            d["av"] = self.av      # 1.14.34 : type d'avatar, seulement s'il n'est pas la quille
        if self.cm != 175:
            d["cm"] = self.cm      # 1.16.74
        if self.gait:
            d["gait"] = 1          # 1.16.79
        if self.dance:
            d["dance"] = self.dance      # 1.16.77
        if self.p is not None:
            d["p"], d["yaw"] = self.p, self.yaw
            if self.sit:
                d["sit"] = True
                if self.lie:
                    d["lie"] = True
                if self.inc:
                    d["inc"] = self.inc
            if self.fly:
                d["fly"] = True
        if self.glb:
            d["glb"] = glb_public(self.glb)      # 1.16.71 : la page demande le fichier si elle veut le montrer (avget)
        return d

    def who(self):
        return _tr("py.presence.0_id_1_cle_2_ip", self.name or '(spectateur)', self.id, self.uidh[:6], ip_for_log(self.ip))


# ----------------------------------------------------------------- registre des noms
GUIDE_NOMS: set = set()      # 1.16.96 : noms du guide IA, simplifies (avec --guide-key seulement)


class Registry:
    """Nom -> clé de navigateur (hachée). Persistant. Un nom inutilisé depuis --name-ttl-days est libéré.
    1.10.28 : au plus `limit` pseudos reserves (--max-names) : au-dela, un nouveau venu garde un nom suffixe (#code), non reserve."""

    def __init__(self, path, ttl_days, reserved, limit=10000):
        self.path, self.ttl, self.dirty, self.limit = path, ttl_days * 86400, False, max(0, int(limit))
        self.reserved = {norm_name(x) for x in reserved if norm_name(x)}
        self.salt, self.names, self.users = secrets.token_hex(8), {}, {}
        if path and os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    d = json.load(f)
                self.salt = d.get("salt") or self.salt
                self.names, self.users = d.get("names", {}), d.get("users", {})
            except (OSError, ValueError):
                print(_tr("py.presence.registre_illisible_0_demarrage_a_vide", path))
        self.dirty = True
        self.save()

    def hash(self, uid):
        return hashlib.sha256((self.salt + str(uid)).encode()).hexdigest()

    @staticmethod
    def code(uidh):
        return base64.b32encode(bytes.fromhex(uidh[:10]))[:4].decode()

    def save(self):
        if not self.path or not self.dirty:
            return
        d = os.path.dirname(os.path.abspath(self.path))
        fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"salt": self.salt, "names": self.names, "users": self.users}, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)
        self.dirty = False

    def resolve(self, uidh, requested, persistent=True):
        """Renvoie (nom affiché, nom réservé ?)."""
        now = time.time()
        base = clean_name(re.sub(r"#[A-Z2-7]{4}\s*$", "", str(requested or "")))      # 1.17.7 : « Paul#DWB6 » redemande par sa page reste « Paul » suffixe (le # seul etait enleve : il devenait « PaulDWB6 », reserve)
        key = norm_name(base)
        suffix = "#" + self.code(uidh)
        if key in SANS_NOM or key[:-4] in SANS_NOM and key[-4:] == suffix[1:].lower():      # 1.17.7 : « Visiteur » n'est le pseudo de personne
            return "Visiteur" + suffix, False
        if not base or not key or (GUIDE_NOMS and key in GUIDE_NOMS):      # 1.16.96 : personne ne prend le nom du guide IA, meme avec un suffixe
            return "Visiteur" + suffix, False
        owner = self.names.get(key)
        if owner and owner != uidh:
            u = self.users.get(owner)
            if not u or now - u.get("last", 0) > self.ttl:
                self.names.pop(key, None); self.users.pop(owner, None); owner = None; self.dirty = True; self.save()
        if owner == uidh:
            self.users.setdefault(uidh, {"name": base, "key": key, "first": now})["last"] = now
            self.users[uidh]["name"] = base
            self.dirty = True
            return base, True
        if owner is None and key not in self.reserved and persistent and (len(self.names) < self.limit or self.names.get(self.users.get(uidh, {}).get("key")) == uidh):
            prev = self.users.get(uidh, {}).get("key")
            if prev and prev != key and self.names.get(prev) == uidh:
                del self.names[prev]
            self.names[key] = uidh
            self.users[uidh] = {"name": base, "key": key, "first": self.users.get(uidh, {}).get("first", now), "last": now}
            self.dirty = True
            self.save()
            return base, True
        return base[:18] + suffix, False

    def forget(self, name):
        """commande « oublier » : libere un pseudo reserve. Renvoie (pseudo tel qu'ecrit, empreinte du proprietaire) ou None s'il n'est pas reserve."""
        key = norm_name(name)
        owner = self.names.get(key) if key else None
        if not owner:
            return None
        shown = self.users.get(owner, {}).get("name") or str(name).strip()
        self.names.pop(key, None)
        self.users.pop(owner, None)
        self.dirty = True
        self.save()
        return shown, owner

    def listing(self, filt=""):
        """pseudos reserves : liste de (pseudo tel qu'ecrit, empreinte du proprietaire, premiere venue, derniere venue), triee par pseudo ; filt : morceau du pseudo (simplifie)"""
        f = norm_name(filt)
        rows = []
        for key, owner in self.names.items():
            if f and f not in key:
                continue
            u = self.users.get(owner, {})
            rows.append((u.get("name") or key, owner, u.get("first", 0), u.get("last", 0)))
        return sorted(rows, key=lambda r: r[0].lower())


# ----------------------------------------------------------------- créateurs (v51)
CREATORS = None          # None : sans --creators (tout le monde est accepté) ; sinon la liste des créateurs valides du fichier
CR_STAT = {"mtime": None, "checked": 0.0}

# 1.10.34 : titre du morceau des zones radio. --radios FICHIER = liste JSON des adresses de flux autorisées (le serveur n'interroge jamais une autre
# adresse : une page ne peut pas lui faire lire n'importe quoi). La page envoie {t: "radio", url} en entrant dans une zone radio (url vide en sortant) ;
# le serveur lit le titre DANS le flux (en-tête Icy-MetaData: 1, bloc de métadonnées après icy-metaint octets, puis fermeture : Icecast, SHOUTcast),
# toutes les --radios-every secondes tant qu'au moins un visiteur écoute ce flux, et envoie {t: "radio", url, title} à chaque changement.
RADIOS_OK = []           # adresses autorisées (fichier --radios)
RADIOS_STAT = {"mtime": None, "checked": 0.0}
RADIOS = {}              # url -> {"title": str, "peers": {Peer}, "task": Task|None}
RADIO_MAX_META = 1 << 20     # icy-metaint au plus (1 Mo) : au-delà le flux est tenu pour sans titre


def radios_reload(force=False):
    """relit le fichier --radios s'il a changé (au plus une fois toutes les 2 s) ; fichier absent ou illisible : liste vide"""
    global RADIOS_OK
    if not OPTS.radios:
        return
    now = time.monotonic()
    if not force and now - RADIOS_STAT["checked"] < 2:
        return
    RADIOS_STAT["checked"] = now
    try:
        mt = os.path.getmtime(OPTS.radios)
    except OSError:
        if RADIOS_STAT["mtime"] != "missing" or force:
            print(_tr("py.presence.radios.missing", OPTS.radios))
        RADIOS_STAT["mtime"], RADIOS_OK = "missing", []
        return
    if mt == RADIOS_STAT["mtime"] and not force:
        return
    RADIOS_STAT["mtime"] = mt
    try:
        with open(OPTS.radios, encoding="utf-8") as f:
            lst = json.load(f)
        if not isinstance(lst, list):
            raise ValueError("liste attendue")
        RADIOS_OK = [u.strip() for u in lst if isinstance(u, str) and re.match(r"^https?://", u.strip(), re.I)]
    except (OSError, ValueError) as e:
        print(_tr("py.presence.radios.bad", OPTS.radios, e))


def radio_title_sync(url):
    """(titre courant du flux : StreamTitle des métadonnées ICY, ou '' ; raison : '' si tout va bien, sinon pourquoi il n'y a pas de titre) ; jamais d'exception"""
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"Icy-MetaData": "1", "User-Agent": "Web_3d-presence/" + version_tag().split(" ")[0], "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=8) as r:
            mi = r.headers.get("icy-metaint")
            if not mi or not mi.strip().isdigit() or int(mi) <= 0 or int(mi) > RADIO_MAX_META:
                return "", _tr("py.presence.radio.nometa", mi or "-")
            mi = int(mi)
            skipped = 0
            while skipped < mi:
                chunk = r.read(min(65536, mi - skipped))
                if not chunk:
                    return "", _tr("py.presence.radio.short", skipped, mi)
                skipped += len(chunk)
            n = r.read(1)
            if not n:
                return "", _tr("py.presence.radio.short", skipped, mi)
            meta = r.read(n[0] * 16).decode("utf-8", "replace")
    except Exception as e:
        return "", f"{type(e).__name__}: {e}"
    m = re.search(r"StreamTitle='(.*?)';", meta)
    if not m:
        return "", _tr("py.presence.radio.notitle", clean_text(meta, 80))
    titre = clean_text(m.group(1), 200)
    return (titre, "") if titre else ("", _tr("py.presence.radio.empty"))   # 1.10.36 : titre vide = la radio n'ecrit pas ses titres dans le flux


async def radio_poll(url):
    """relève le titre du flux tant qu'un visiteur l'écoute ; envoie le titre aux écoutants quand il change"""
    st = RADIOS[url]
    first = True
    try:
        while st["peers"]:
            title, why = await asyncio.to_thread(radio_title_sync, url)
            if title != st["title"] or first or why != st.get("why", ""):
                log(_tr("py.presence.radio"), "-", clean_text(url, 120), _tr("py.presence.radio.title", title) if title else _tr("py.presence.radio.none", why))
            st["why"] = why
            if title != st["title"] or first:
                st["title"] = title
                first = False
                for p in list(st["peers"]):
                    await send_safe(p.ws, json.dumps({"t": "radio", "url": url, "title": title}, ensure_ascii=False, separators=(",", ":")))
            await asyncio.sleep(OPTS.radios_every)
    finally:
        st["task"] = None
        if not st["peers"]:
            RADIOS.pop(url, None)


def radio_leave(peer):
    if peer.radio and peer.radio in RADIOS:
        RADIOS[peer.radio]["peers"].discard(peer)
    peer.radio = ""


async def radio_ask(peer, url):
    """la page entre (url) dans une zone radio ou en sort (url vide) : titre tout de suite si le flux est connu, puis à chaque changement"""
    radio_leave(peer)
    if not url:
        return
    radios_reload()
    log(_tr("py.presence.radio"), peer.room, peer.who(), _tr("py.presence.radio.ask", clean_text(url, 120)) if url in RADIOS_OK else _tr("py.presence.radio.notlisted", clean_text(url, 120)))
    if url not in RADIOS_OK:
        await send_safe(peer.ws, json.dumps({"t": "radio", "url": url}, ensure_ascii=False, separators=(",", ":")))
        return
    st = RADIOS.setdefault(url, {"title": "", "peers": set(), "task": None})
    st["peers"].add(peer)
    peer.radio = url
    if st["task"] is None or st["task"].done():
        st["task"] = asyncio.create_task(radio_poll(url))
    else:
        await send_safe(peer.ws, json.dumps({"t": "radio", "url": url, "title": st["title"]}, ensure_ascii=False, separators=(",", ":")))

# 1.13.21 : DJ en direct. --live FICHIER = liste JSON des flux « direct » (adresse du flux telle qu'elle est ecrite dans la zone radio ; un objet
# {"url": ..., "status": ...} donne une adresse de statut autre que ORIGINE/status-json.xsl). La page envoie {t: "live", urls: [...]} : les flux de la zone
# radio ou se trouve le visiteur, a portee, qu'il ecoute ou non (liste vide en sortant). Tant qu'un visiteur est dans une zone dont un flux est « direct »,
# le serveur lit status-json.xsl d'Icecast toutes les --live-every secondes : le flux est en direct quand un point de montage de meme chemin a une source
# connectee (le montage direct, replie sur le montage de base, n'apparait que lorsqu'un DJ est branche). Les visiteurs de la zone recoivent
# {t: "live", on: true|false} : leur page ferme le micro. Les radios de base ne sont jamais dans ce fichier : elles ne coupent rien.
LIVE_OK = {}             # adresse du flux direct -> adresse du statut (fichier --live)
LIVE_STAT = {"mtime": None, "checked": 0.0}
LIVE = {}                # adresse -> {"on": bool, "peers": {Peer}, "task": Task|None, "fails": int, "why": str}
LIVE_MAX_BYTES = 1 << 20     # statut lu : 1 Mo au plus


def live_reload(force=False):
    """relit le fichier --live s'il a change (au plus une fois toutes les 2 s) ; fichier absent ou illisible : plus aucun flux direct"""
    global LIVE_OK
    if not OPTS.live:
        return
    now = time.monotonic()
    if not force and now - LIVE_STAT["checked"] < 2:
        return
    LIVE_STAT["checked"] = now
    try:
        mt = os.path.getmtime(OPTS.live)
    except OSError:
        if LIVE_STAT["mtime"] != "missing" or force:
            print(_tr("py.presence.live.missing", OPTS.live))
        LIVE_STAT["mtime"], LIVE_OK = "missing", {}
        return
    if mt == LIVE_STAT["mtime"] and not force:
        return
    LIVE_STAT["mtime"] = mt
    try:
        import urllib.parse
        with open(OPTS.live, encoding="utf-8") as f:
            lst = json.load(f)
        if not isinstance(lst, list):
            raise ValueError("liste attendue")
        ok = {}
        for it in lst:
            u, st = (it, "") if isinstance(it, str) else ((it.get("url"), it.get("status")) if isinstance(it, dict) else (None, None))
            if not isinstance(u, str) or not re.match(r"^https?://", u.strip(), re.I):
                continue
            u = u.strip()
            if not isinstance(st, str) or not re.match(r"^https?://", st.strip(), re.I):
                sp = urllib.parse.urlsplit(u)
                st = sp.scheme + "://" + sp.netloc + "/status-json.xsl"
            ok[u] = st.strip()
        LIVE_OK = ok
    except (OSError, ValueError) as e:
        print(_tr("py.presence.live.bad", OPTS.live, e))


def live_status_sync(url, status):
    """(True si un point de montage du chemin de url a une source connectee, False sinon, None si le statut est illisible ; raison) ; jamais d'exception"""
    import urllib.request, urllib.parse
    try:
        req = urllib.request.Request(status, headers={"User-Agent": "Web_3d-presence/" + version_tag().split(" ")[0], "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            data = json.loads(r.read(LIVE_MAX_BYTES).decode("utf-8", "replace"))
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    src = (data.get("icestats") or {}).get("source") if isinstance(data, dict) and isinstance(data.get("icestats"), dict) else None
    if isinstance(src, dict):
        src = [src]
    if not isinstance(src, list):
        src = []
    mount = urllib.parse.urlsplit(url).path
    for s in src:
        if isinstance(s, dict) and isinstance(s.get("listenurl"), str) and urllib.parse.urlsplit(s["listenurl"]).path == mount:
            return True, ""
    return False, ""


async def live_push(peers):
    """prévient chaque visiteur de la liste de l'état voulu pour lui (en direct dans une de ses zones) quand il change"""
    for p in peers:
        urls = tuple(sorted(u for u in p.live if LIVE.get(u, {}).get("on")))[:8]
        dj = bool(urls)
        if dj != p.dj or urls != p.djurls:
            p.dj, p.djurls = dj, urls
            msg = {"t": "live", "on": dj}
            if dj:
                msg["urls"] = list(urls)      # 1.13.67 : les flux en direct (adresses telles que la page les a envoyees) : la page verrouille le choix du flux dessus
            await send_safe(p.ws, json.dumps(msg, separators=(",", ":")))


async def live_poll(url):
    """relève le statut tant qu'un visiteur est dans une zone de ce flux ; prévient les visiteurs quand le DJ arrive ou part"""
    st = LIVE[url]
    try:
        while st["peers"] and url in LIVE_OK:
            on, why = await asyncio.to_thread(live_status_sync, url, LIVE_OK[url])
            if on is None:
                st["fails"] += 1
                if why != st["why"]:
                    log(_tr("py.presence.live"), "-", clean_text(url, 120), _tr("py.presence.live.err", why))
                st["why"] = why
                on = st["on"] and st["fails"] < 2      # un statut illisible une fois : l'etat est garde ; deux fois de suite : micros rendus
            else:
                st["fails"], st["why"] = 0, ""
            if on != st["on"]:
                st["on"] = on
                log(_tr("py.presence.live"), "-", clean_text(url, 120), _tr("py.presence.live.on") if on else _tr("py.presence.live.off"))
                await live_push(list(st["peers"]))
            await asyncio.sleep(OPTS.live_every)
        if st["on"] and url not in LIVE_OK:      # flux retire du fichier : plus de direct
            st["on"] = False
            await live_push(list(st["peers"]))
    finally:
        st["task"] = None
        if not st["peers"]:
            LIVE.pop(url, None)


def live_leave(peer):
    for u in peer.live:
        if u in LIVE:
            LIVE[u]["peers"].discard(peer)
    peer.live, peer.dj, peer.djurls = set(), False, ()


async def live_ask(peer, urls):
    """la page dit quels flux a la zone radio ou se trouve le visiteur (liste vide : il n'est dans aucune) : seuls les flux de --live comptent"""
    live_reload()
    new = set(u for u in urls if u in LIVE_OK)
    for u in peer.live - new:
        if u in LIVE:
            LIVE[u]["peers"].discard(peer)
    for u in new - peer.live:
        st = LIVE.setdefault(u, {"on": False, "peers": set(), "task": None, "fails": 0, "why": ""})
        st["peers"].add(peer)
        if st["task"] is None or st["task"].done():
            st["task"] = asyncio.create_task(live_poll(u))
    peer.live = new
    await live_push([peer])

CR_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


def origin_norm(o):
    return str(o or "").strip().rstrip("/").lower()[:200]


def cr_int(v):
    return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 else 0


def creators_parse(d):
    """créateurs valides du fichier ; une entrée invalide est signalée dans la console et ignorée"""
    items = d.get("creators") if isinstance(d, dict) else None
    if not isinstance(items, list):
        raise ValueError("creators")
    out, ids, pres, owner = [], set(), set(), {}
    for i, e in enumerate(items, 1):
        if not isinstance(e, dict) or not CR_ID_RE.match(str(e.get("id") or "")):
            print(_tr("py.presence.cr.bad", i))
            continue
        cid = e["id"]
        pre = e.get("prefix", cid)
        pre = "" if pre is None else str(pre)
        if pre and (clean_room(pre) != pre or "." in pre):
            print(_tr("py.presence.cr.badprefix", i, pre))
            continue
        if cid.lower() in ids or pre.lower() in pres:
            print(_tr("py.presence.cr.dup", i, cid if cid.lower() in ids else pre or '""'))
            continue
        ids.add(cid.lower())
        pres.add(pre.lower())
        origins = []
        for o in e.get("origins") if isinstance(e.get("origins"), list) else []:
            if o is None:   # null JSON sans guillemets : une page ouverte depuis le disque envoie le texte "null"
                print(_tr("py.presence.cr.nulljson", cid))
                continue
            o = origin_norm(o)
            if not o or o in origins:
                continue
            if o in owner:
                print(_tr("py.presence.cr.origindup", o, owner[o], cid))
                continue
            owner[o] = cid
            origins.append(o)
        out.append({"id": cid, "prefix": pre, "plow": pre.lower(), "origins": origins, "maxWalkers": cr_int(e.get("maxWalkers")),
                    "maxRooms": cr_int(e.get("maxRooms")), "off": e.get("off") is True, "note": str(e.get("note") or "")})
    return out


def creators_reload(force=False):
    """relit le fichier des créateurs s'il a changé (au plus une fois toutes les 2 s, à l'arrivée d'une connexion) ;
    fichier absent : toute connexion refusée ; fichier illisible : la liste précédente est gardée"""
    global CREATORS
    if not OPTS.creators:
        return
    now = time.monotonic()
    if not force and now - CR_STAT["checked"] < 2:
        return
    CR_STAT["checked"] = now
    try:
        mt = os.path.getmtime(OPTS.creators)
    except OSError:
        if CR_STAT["mtime"] != "missing" or force:
            print(_tr("py.presence.cr.missing", OPTS.creators))
        CR_STAT["mtime"], CREATORS = "missing", []
        return
    if mt == CR_STAT["mtime"] and not force:
        return
    CR_STAT["mtime"] = mt
    try:
        with open(OPTS.creators, encoding="utf-8") as f:
            lst = creators_parse(json.load(f))
    except (OSError, ValueError) as e:
        if CREATORS is None:
            CREATORS = []
        print(_tr("py.presence.cr.unreadable", OPTS.creators, e))
        return
    CREATORS = lst
    print(_tr("py.presence.cr.loaded", len(lst), OPTS.creators))


def creator_by_origin(origin):
    o = origin_norm(origin)
    return next((c for c in CREATORS or () if o and o in c["origins"]), None)


def creator_of_room(room):
    """créateur à qui appartient un salon : celui dont le préfixe suivi d'un point commence le nom (sans tenir compte de la casse),
    sinon celui qui n'a pas de préfixe (l'hôte du serveur), sinon personne"""
    low, free = str(room).lower(), None
    for c in CREATORS or ():
        if c["prefix"] and low.startswith(c["plow"] + "."):
            return c
        if not c["prefix"] and free is None:
            free = c
    return free


def creator_rooms(cid):
    return [r for r, ps in ROOMS.items() if ps and (creator_of_room(r) or {}).get("id") == cid]


def creator_full(cr):
    """vrai si le créateur a atteint son nombre de promeneurs (valeur du fichier relu, tous ses salons)"""
    if cr is None:
        return False
    cur = next((c for c in CREATORS or () if c["id"] == cr["id"]), cr)
    return bool(cur["maxWalkers"]) and sum(len(walkers(r, True)) for r in creator_rooms(cur["id"])) >= cur["maxWalkers"]


def creators_command():
    """creators : créateurs du fichier (relu), préfixe, état, salons ouverts, promeneurs, origines"""
    if not OPTS.creators:
        print(_tr("py.presence.cr.off"))
        return
    creators_reload(force=True)
    if not CREATORS:
        print(_tr("py.presence.cr.none", OPTS.creators))
    for c in CREATORS or ():
        rooms = creator_rooms(c["id"])
        print(_tr("py.presence.cr.line", c["id"], c["prefix"] + "." if c["prefix"] else _tr("py.presence.cr.noprefix"),
                  _tr("py.presence.cr.suspended") if c["off"] else _tr("py.presence.cr.active"),
                  len(rooms), _tr("py.presence.cr.max", c["maxRooms"]) if c["maxRooms"] else "",
                  sum(len(walkers(r)) for r in rooms), _tr("py.presence.cr.max", c["maxWalkers"]) if c["maxWalkers"] else ""))
        print(_tr("py.presence.cr.origins", ", ".join(c["origins"]) or "-"))


async def refuse(ws, why, room, ip, detail):
    """v51 : refus d'un créateur (origine, suspendu, salon, salons) : message à la page, journal, fermeture 4003"""
    await send_safe(ws, json.dumps({"t": "refused", "why": why}))
    log(_tr("py.presence.ev.refuse"), room or "-", f"ip {ip_for_log(ip)}", detail)
    try:
        await ws.close(code=4003, reason=why)
    except Exception:
        pass


# ----------------------------------------------------------------- journal des visites (v48)
VKEYS: dict = {}         # salon -> {"salt", "hash", "added"} : empreinte de la clé d'accès, jamais la clé
VTRY: dict = {}          # IP -> instants des derniers essais de clé refusés (5 par minute au plus)
SPEAKERS: dict = {}      # 1.13.14 : salon -> id de l'orateur (mode orateur : la parole d'un seul visiteur, que tout le salon entend) ; absent : personne
DEMO_DJ: dict = {}       # 1.17.35 : salon de demonstration (--dj-demo) -> id du visiteur aux commandes ; a part de DJS : ni micros, ni objets, ni moderation
DEMO_T: dict = {}        # 1.17.35 : salon -> heure (monotonic) de la derniere commande du DJ de demonstration
DEMO_LIBRE = 120         # secondes sans commande : un autre visiteur peut prendre la place
DEMO_RAZ = 300           # secondes sans commande : la place est rendue, la salle reprend les reglages du createur
DJS: dict = {}           # 1.15.39 : salon -> id du DJ designe par le createur (comme l'orateur) ; absent : personne
SYNC: dict = {}         # 1.14.13 : salon -> {(zone, liste): {"t0": instant serveur (time.time), "end": instant de fin ou 0}} ; liste : "perm" (attente permanente) ou "live" (DJ)
SYNC_ZONES_MAX = 64     # 1.14.13 : etats de playlist commune par salon au plus
SYNC_LIVE_MAX_S = 43200  # 1.14.13 : un live sans duree annoncee s'arrete seul apres 12 h
LIGHT: dict = {}         # 1.15.34 : salon -> {zone : True} pour les projecteurs eteints par le DJ ; absent = allume (defaut)
LSET: dict = {}          # 1.17.23 : salon -> {zone : {c, i, b}} : projecteurs regles en direct par le DJ ; absent = reglages du createur
LSET_ZONES_MAX = 256   # 1.17.23 : projecteurs regles par salon au plus
LIGHT_ZONES_MAX = 64   # 1.15.34 : projecteurs eteints par salon au plus (comme SYNC)
RADIOCUT: dict = {}      # 1.15.36 : salon -> {zone : True} pour les radios coupees par le DJ ; absent = joue (defaut)
RADIOCUT_ZONES_MAX = 64   # 1.15.36 : radios coupees par salon au plus (comme LIGHT)
MUTED: dict = {}        # 1.13.19 : salon -> True quand l'orateur a coupe les micros du public (tombe avec l'orateur) ; absent : micros libres
VISIT_GAP = 120          # s : une reconnexion du même navigateur dans le même salon moins de 2 min après la fin = même visite
VISIT_RECENT_DAYS, VISIT_RECENT_MAX = 30, 1000
VKEY_ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def vkey_norm(k):
    return re.sub(r"[^A-Z0-9]", "", str(k or "").upper())[:32]


def vkey_hash(salt, key):
    return hashlib.sha256((salt + vkey_norm(key)).encode()).hexdigest()


def vkeys_load():
    VKEYS.clear()
    if OPTS.visits_keys and os.path.exists(OPTS.visits_keys):
        try:
            with open(OPTS.visits_keys, encoding="utf-8") as f:
                d = json.load(f)
            for room, e in (d.get("rooms") or {}).items():
                if isinstance(e, dict) and e.get("salt") and e.get("hash"):
                    VKEYS[clean_room(room)] = {"salt": str(e["salt"]), "hash": str(e["hash"]), "added": e.get("added", 0)}
        except (OSError, ValueError, AttributeError):
            print(_tr("py.presence.vkey.unreadable", OPTS.visits_keys))


def vkeys_save():
    if not OPTS.visits_keys:
        return
    d = os.path.dirname(os.path.abspath(OPTS.visits_keys))
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"rooms": VKEYS}, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OPTS.visits_keys)


def visit_write(peer):
    """écrit la visite qui se termine (appelé à la déconnexion) ; jamais d'IP, pseudo seulement avec --visits-names"""
    if not OPTS.visits:
        return
    peer.walk_mark(False)
    d = {"room": peer.room, "start": int(peer.wall0), "dur": int(time.monotonic() - peer.t0), "walk": int(peer.walk_s),
         "v": hashlib.sha256(("visit:" + peer.uidh).encode()).hexdigest()[:10]}
    if OPTS.visits_names and peer.vname:
        d["name"] = peer.vname
    try:
        with open(OPTS.visits, "a", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n")
    except OSError as e:
        print(_tr("py.presence.visits_write_err", OPTS.visits, e))


def visits_read(room=None):
    out = []
    if not OPTS.visits or not os.path.exists(OPTS.visits):
        return out
    limit = time.time() - OPTS.visits_days * 86400 if OPTS.visits_days > 0 else 0
    with open(OPTS.visits, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
                if not isinstance(d, dict) or (room is not None and d.get("room") != room):
                    continue
                d["start"], d["dur"], d["walk"] = int(d["start"]), max(0, int(d.get("dur", 0))), max(0, int(d.get("walk", 0)))
            except (ValueError, TypeError, KeyError):
                continue
            if d["start"] >= limit:
                out.append(d)
    return out


def visits_purge():
    """retire les visites plus anciennes que --visits-days (au démarrage, puis toutes les 6 h)"""
    if not OPTS.visits or OPTS.visits_days <= 0 or not os.path.exists(OPTS.visits):
        return
    limit = time.time() - OPTS.visits_days * 86400
    with open(OPTS.visits, encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    keep = []
    for line in lines:
        try:
            if int(json.loads(line)["start"]) >= limit:
                keep.append(line)
        except (ValueError, TypeError, KeyError):
            continue
    if len(keep) != len(lines):
        d = os.path.dirname(os.path.abspath(OPTS.visits))
        fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.writelines(keep)
        os.replace(tmp, OPTS.visits)


def visits_merge(rows):
    """visites d'UN salon, reconnexions du même navigateur (moins de VISIT_GAP s) fusionnées"""
    merged, last = [], {}
    for d in sorted(rows, key=lambda x: x["start"]):
        m = last.get(d["v"])
        if m is not None and d["start"] <= m["end"] + VISIT_GAP:
            m["end"] = max(m["end"], d["start"] + d["dur"])
            m["walk"] += d["walk"]
            m["name"] = d.get("name") or m["name"]
            continue
        m = {"start": d["start"], "end": d["start"] + d["dur"], "walk": d["walk"], "v": d["v"], "name": d.get("name") or ""}
        merged.append(m)
        last[d["v"]] = m
    return merged


def visits_summary(room):
    """résumé d'un salon : visites fusionnées (reconnexions), par jour, et liste des 30 derniers jours"""
    merged = visits_merge(visits_read(room))
    days = collections.OrderedDict()
    for m in merged:
        m["dur"] = m["end"] - m["start"]
        days.setdefault(time.strftime("%d/%m/%Y", time.localtime(m["start"])), []).append(m)
    rows = []
    for day, ms in reversed(days.items()):
        durs = sorted(x["dur"] for x in ms)
        n = len(durs)
        med = durs[n // 2] if n % 2 else (durs[n // 2 - 1] + durs[n // 2]) // 2
        rows.append({"date": day, "visits": n, "visitors": len({x["v"] for x in ms}), "total": sum(durs), "median": med,
                     "walked": sum(1 for x in ms if x["walk"] > 0)})
    since = time.time() - VISIT_RECENT_DAYS * 86400
    recent = [{"start": time.strftime("%d/%m/%Y %H:%M", time.localtime(m["start"])), "dur": m["dur"], "walk": m["walk"] > 0,
               **({"name": m["name"]} if OPTS.visits_names and m["name"] else {})}
              for m in reversed(merged) if m["start"] >= since]
    return {"t": "visits", "ok": True, "room": room, "visits": len(merged), "visitors": len({m["v"] for m in merged}),
            "keep": OPTS.visits_days, "names": bool(OPTS.visits_names), "days": rows,
            "recent": recent[:VISIT_RECENT_MAX], "recentAll": len(recent)}


def vkey_check(ip, room, key, cr=False):
    """1.13.14 : "" si la clé du salon est juste ; "rate" (5 essais refusés par minute et par IP, la clé n'est alors pas regardée) ou "key" sinon ;
    le journal est écrit par l'appelant. Commun au journal des visites et au mode orateur : une seule limite d'essais"""
    if cr is True and not getattr(OPTS, "no_trust_creator", False) and (objs_load(room) or room in ROOM_CR):
        return ""      # 1.15.246 : seulement pour un salon dont une page a declare Creator (hello) ; # 1.15.242 : la page declare Creator (config.json de la region) : comme si elle avait la cle du salon ; --no-trust-creator : la cle reste exigee
    now = time.time()
    ipk = ip_group(ip)
    tries = [x for x in VTRY.get(ipk, []) if now - x < 60]
    VTRY[ipk] = tries
    if len(tries) >= 5:
        return "rate"
    e = VKEYS.get(room)
    if not e or not hmac.compare_digest(e["hash"], vkey_hash(e["salt"], key)):
        tries.append(now)
        return "key"
    return ""


def visits_answer(ip, msg):
    """réponse à {"t": "visits", "room", "key"} : le résumé si la clé du salon est juste ; 5 clés refusées par minute et par IP au plus"""
    room = clean_room(msg.get("room"))
    if not OPTS.visits:
        return {"t": "visits", "ok": False, "why": "off"}
    why = vkey_check(ip, room, msg.get("key"), msg.get("cr"))
    if why == "rate":
        log(_tr("py.presence.ev.visits"), room, f"ip {ip_for_log(ip)}", _tr("py.presence.visits.rate"))
        return {"t": "visits", "ok": False, "why": "rate"}
    if why:
        log(_tr("py.presence.ev.visits"), room, f"ip {ip_for_log(ip)}", _tr("py.presence.visits.badkey"))
        return {"t": "visits", "ok": False, "why": "key"}
    log(_tr("py.presence.ev.visits"), room, f"ip {ip_for_log(ip)}", _tr("py.presence.visits.granted"))
    return visits_summary(room)


def rooms_command():
    """rooms : salons connus (connectés, fichier des visites, clés), casse exacte ; un salon jamais visité et sans clé n'y est pas"""
    per = {}
    for d in visits_read():
        if isinstance(d.get("room"), str):
            per.setdefault(d["room"], []).append(d)
    names = sorted(set(ROOMS) | set(per) | set(VKEYS), key=lambda r: (r.lower(), r))
    if not names:
        print(_tr("py.presence.rooms.none"))
    for r in names:
        peers = list(ROOMS.get(r, {}).values())
        merged = visits_merge(per.get(r, []))
        seen = _tr("py.presence.rooms.last", time.strftime("%d/%m/%Y", time.localtime(merged[-1]["start"]))) if merged else ""
        print(_tr("py.presence.rooms.line", r, len(peers), sum(1 for p in peers if not p.spectator), len(merged), seen,
                  _tr("py.presence.visits.yes") if r in VKEYS else _tr("py.presence.visits.no")))
    if not OPTS.visits:
        print(_tr("py.presence.rooms.novisits"))
    print(_tr("py.presence.rooms.note"))


def room_find(txt):
    """1.13.21 : (salon connu dont le nom est txt : casse exacte, sinon sans casse ; '' et la cle du message si introuvable ou ambigu)"""
    names = set(ROOMS) | set(SPEAKERS)
    if txt in names:
        return txt, ""
    low = [r for r in names if r.lower() == txt.lower()]
    if len(low) == 1:
        return low[0], ""
    return "", "py.presence.spk.room_many" if low else "py.presence.spk.room_none"


def speakers_command():
    """orateurs : par salon, l'orateur, les micros du public et les visiteurs dont le micro est coupe par un DJ en direct"""
    rooms = sorted((r for r, d in ROOMS.items() if d), key=lambda r: (r.lower(), r))
    if not rooms:
        print(_tr("py.presence.spk.none"))
    for r in rooms:
        sp = ROOMS[r].get(SPEAKERS.get(r, 0))
        who = _tr("py.presence.spk.who", sp.name or _tr("py.presence.spectator_paren"), sp.id) if sp else _tr("py.presence.nobody")
        print(_tr("py.presence.spk.line", r, who, _tr("py.presence.spk.cut") if MUTED.get(r) else _tr("py.presence.spk.free"), sum(1 for p in ROOMS[r].values() if p.dj)))


async def speaker_command(rest):
    """orateur : liste ; orateur <n°|nom> : donne la parole a ce visiteur (dans son salon) ; orateur off <salon> : retire l'orateur"""
    rest = rest.strip()
    if not rest:
        speakers_command()
        return
    first, _, tail = rest.partition(" ")
    if first.lower() == "off":
        room, why = room_find(tail.strip())
        if not room:
            print(_tr(why, tail.strip()) if tail.strip() else _tr("py.presence.spk.usage"))
            return
        await speaker_set(room, 0)
        log(_tr("py.presence.ev.speaker"), room, "-", _tr("py.presence.speaker.off"))
        print(room + " : " + _tr("py.presence.speaker.off"))
        return
    found = find_peers(rest)
    if not found:
        print(_tr("py.presence.personne_ne_correspond_a_0_tape", rest))
        return
    if len(found) > 1:
        print(_tr("py.presence.plusieurs_visiteurs_correspondent_utilise_le"), ", ".join(f"n°{p.id}" for p in found))
        return
    peer = found[0]
    if peer.spectator:
        print(_tr("py.presence.spk.spectator", peer.name or _tr("py.presence.spectator_paren")))
        return
    await speaker_set(peer.room, peer.id)
    log(_tr("py.presence.ev.speaker"), peer.room, "-", _tr("py.presence.speaker.on", peer.who()))
    print(peer.room + " : " + _tr("py.presence.speaker.on", peer.name))


async def mute_command(rest):
    """muet <salon> on|off : coupe ou rend les micros du public du salon (il faut un orateur, comme pour la case de la fenetre Voix)"""
    parts = rest.strip().rsplit(None, 1)
    if len(parts) != 2 or parts[1].lower() not in ("on", "off"):
        print(_tr("py.presence.spk.usage_mute"))
        return
    room, why = room_find(parts[0])
    if not room:
        print(_tr(why, parts[0]))
        return
    on = parts[1].lower() == "on"
    orateur = SPEAKERS.get(room, 0)
    if on and not orateur and not DJS.get(room):      # 1.15.40 : avec un DJ, pas besoin d'orateur
        print(_tr("py.presence.spk.nospeaker", room))
        return
    if on:
        MUTED[room] = True
    else:
        MUTED.pop(room, None)
    if orateur or DJS.get(room):
        await speaker_set(room, orateur)
    log(_tr("py.presence.ev.speaker"), room, "-", _tr("py.presence.speaker.mute") if on else _tr("py.presence.speaker.unmute"))
    print(room + " : " + (_tr("py.presence.speaker.mute") if on else _tr("py.presence.speaker.unmute")))


def vkey_note(room, texte):
    """1.14.32 : --visits-keys-note FICHIER : la cle creee par « visits-key » est aussi ecrite EN CLAIR (date, salon, cle) pour la retrouver ; rien sans cette option.
    Le fichier est cree en 0600 (lecture par le proprietaire seul, sous Linux) ; la cle n'est jamais ecrite au journal"""
    if not OPTS.visits_keys_note:
        return
    try:
        fd = os.open(OPTS.visits_keys_note, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            f.write(time.strftime("%d/%m/%Y %H:%M", time.localtime()) + " | " + room + " | " + texte + "\n")
        print(_tr("py.presence.vkey.note", OPTS.visits_keys_note))
    except OSError as e:
        print(_tr("py.presence.vkey.note.err", OPTS.visits_keys_note, e))


def vkey_command(rest):
    """visits-key SALON : nouvelle clé (remplace l'ancienne) ; visits-key SALON off : la retire ; visits-key : liste"""
    parts = rest.split()
    if not parts:
        if not VKEYS:
            print(_tr("py.presence.vkey.none"))
        for room, e in sorted(VKEYS.items()):
            print(_tr("py.presence.vkey.line", room, time.strftime("%d/%m/%Y", time.localtime(e.get("added") or 0))))
        return
    room = clean_room(parts[0])
    if len(parts) > 1 and parts[1].lower() in ("off", "non", "retirer", "remove"):
        if VKEYS.pop(room, None) is None:
            print(_tr("py.presence.vkey.unknown", room))
            return
        vkeys_save()
        print(_tr("py.presence.vkey.off", room))
        vkey_note(room, _tr("py.presence.vkey.note.off"))
        return
    key = "-".join("".join(secrets.choice(VKEY_ALPHA) for _ in range(4)) for _ in range(3))
    salt = secrets.token_hex(8)
    VKEYS[room] = {"salt": salt, "hash": vkey_hash(salt, key), "added": time.time()}
    vkeys_save()
    print(_tr("py.presence.vkey.new", room, key))
    vkey_note(room, key)
    if not OPTS.visits:
        print(_tr("py.presence.vkey.inactive"))
    # la casse du salon compte partout (clean_room la garde) : prévenir si ce nom n'existe qu'avec une autre casse
    known = set(ROOMS) | {d.get("room") for d in visits_read()}
    if room not in known:
        near = sorted(r for r in known if isinstance(r, str) and r != room and r.lower() == room.lower())
        if near:
            print(_tr("py.presence.vkey.case", room, ", ".join(near)))


# ----------------------------------------------------------------- modération (console du serveur)
BANS: list = []          # {"key": hash de clé, "ip": hash d'IP, "until": epoch (0 = définitif), "name", "reason", "added"}


def bans_load():
    BANS.clear()
    if OPTS.bans and os.path.exists(OPTS.bans):
        try:
            with open(OPTS.bans, encoding="utf-8") as f:
                BANS.extend(json.load(f))
        except (OSError, ValueError):
            print(_tr("py.presence.fichier_de_bannissements_illisible_0_ignore", OPTS.bans))


def bans_save():
    if not OPTS.bans:
        return
    d = os.path.dirname(os.path.abspath(OPTS.bans))
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(BANS, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OPTS.bans)


def is_banned(uidh, ip, room=None):
    """1.13.24 : un bannissement porteur de "room" (pose depuis la page par un createur) ne vaut que pour ce salon ; sans salon connu (premiere verification, avant le hello), il est ignore"""
    now = time.time()
    gone = [e for e in BANS if e.get("until") and e["until"] <= now]
    if gone:
        for e in gone:
            BANS.remove(e)
        bans_save()
    iph = {REG.hash("ip:" + ip), REG.hash("ip:" + ip_group(ip))}      # l'adresse exacte (anciens bannissements) ou son groupe (IPv6 : prefixe /64)
    for e in BANS:
        if e.get("room") and e["room"] != room:
            continue
        if (e.get("key") and e["key"] == uidh) or e.get("ip") in iph:
            return e
    return None


def all_peers():
    return [p for r in ROOMS.values() for p in r.values()]


def find_peers(target):
    if target.isdigit():
        return [p for p in all_peers() if p.id == int(target)]
    key = norm_name(target)
    return [p for p in all_peers() if p.name and key and norm_name(p.name) == key]


async def kick_peer(peer, reason, banned=False):
    await send_safe(peer.ws, json.dumps({"t": "banned" if banned else "kicked", "reason": reason}))
    try:
        await peer.ws.close(code=4002 if banned else 4001, reason=reason[:100])
    except Exception:
        pass


def mod_bans(room):
    """1.13.24 : bannissements encore valides poses depuis la page pour ce salon"""
    now = time.time()
    return [e for e in BANS if e.get("room") == room and (not e.get("until") or e["until"] > now)]


def mod_state(room, me, skip=None):
    """1.13.24 : reponse {t:'mod'} : les autres visiteurs du salon (id, pseudo, spectateur) et les bannissements du salon (at : identifiant, until : 0 = definitif)"""
    peers = [{"id": p.id, "name": p.name or "", "spectator": bool(p.spectator)} for p in sorted(ROOMS.get(room, {}).values(), key=lambda q: q.id) if p is not me and p is not skip]
    bans = [{"at": e.get("added", 0), "name": e.get("name", "?"), "until": e.get("until", 0), "reason": e.get("reason", "")} for e in mod_bans(room)]
    return {"t": "mod", "ok": True, "peers": peers, "bans": bans}


async def mod_request(peer, room, m):
    """1.13.24 : moderation depuis la page, avec la cle du salon (celle du journal des visites et du mode orateur) :
    {t:'mod', key, act:'list'} -> {t:'mod', ok, peers, bans} ; act 'kick' ou 'ban' avec to:id (ban : minutes, 0 = definitif, defaut 60 ; reason) ; act 'unban' avec at (identifiant d'une ligne de bans).
    Reste dans le salon de l'appelant : jamais un autre salon ; un bannissement pose ici ne vaut que pour ce salon ; la cle n'est jamais journalisee.
    Erreurs {t:'moderr', why} : off (--no-mod), key, rate, gone, self"""
    ws = peer.ws

    async def err(why):
        await send_safe(ws, json.dumps({"t": "moderr", "why": why}))
    if OPTS.no_mod:
        await err("off")
        return
    now = time.monotonic()
    if now - peer.mod_t < 0.3:
        await err("rate")
        return
    peer.mod_t = now
    key, act = m.get("key"), m.get("act")
    if not isinstance(key, str) or act not in ("list", "kick", "ban", "unban"):
        return
    why = vkey_check(peer.ip, room, key, m.get("cr"))
    if why:
        log(_tr("py.presence.ev.mod"), room, peer.who(), _tr("py.presence.mod.rate") if why == "rate" else _tr("py.presence.mod.badkey"))
        await err(why)
        return
    skip = None
    if act == "unban":
        at = m.get("at")
        if isinstance(at, bool) or not isinstance(at, (int, float)):
            return
        e = next((x for x in mod_bans(room) if x.get("added") == at), None)
        if e is None:
            await err("gone")
            return
        BANS.remove(e)
        bans_save()
        log(_tr("py.presence.ev.ban"), room, peer.who(), _tr("py.presence.mod.unban", e.get("name", "?")))
    elif act in ("kick", "ban"):
        to = m.get("to")
        if isinstance(to, bool) or not isinstance(to, int):
            return
        if to == peer.id:
            await err("self")
            return
        dest = ROOMS.get(room, {}).get(to)
        if dest is None:
            await err("gone")
            return
        ban = act == "ban"
        reason = clean_text(m.get("reason"), 80) or (_tr("py.presence.comportement_inapproprie") if ban else _tr("py.presence.ejecte_par_l_hote"))
        if ban:
            minutes = m.get("minutes", 60)
            if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or not math.isfinite(minutes):
                minutes = 60
            until = 0 if minutes <= 0 else time.time() + min(minutes, 525600) * 60
            BANS.append({"key": "" if dest.uidh.startswith("anon-") else dest.uidh, "ip": REG.hash("ip:" + ip_group(dest.ip)), "until": until, "room": room,
                         "name": dest.name or _tr("py.presence.spectator_paren"), "reason": reason, "added": time.time()})
            bans_save()
            log(_tr("py.presence.ev.ban"), room, dest.who(), f"{fmt_until(until)} : {reason} " + _tr("py.presence.mod.by", peer.who()))
            asyncio.create_task(kick_peer(dest, reason, banned=True))
        else:
            log(_tr("py.presence.ev.kick"), room, dest.who(), f"{reason} " + _tr("py.presence.mod.by", peer.who()))
            asyncio.create_task(kick_peer(dest, reason))
        skip = dest
    await send_safe(ws, json.dumps(mod_state(room, peer, skip), ensure_ascii=False, separators=(",", ":")))


def fmt_until(u):
    return _tr("py.presence.definitif") if not u else time.strftime("%d/%m/%Y %H:%M", time.localtime(u))


def names_command(filt):
    """pseudos [filtre] : liste les pseudos reserves (proprietaire par son code #XXXX, derniere venue, expiration)"""
    rows = REG.listing(filt)
    if not rows:
        print(_tr("py.presence.forget_none", filt.strip()) if filt.strip() else _tr("py.presence.names_none"))
        return
    online = {p.uidh for p in all_peers()}
    print(_tr("py.presence.names_head", len(rows)))
    for name, owner, first, last in rows:
        print(_tr("py.presence.names_line", name.ljust(24), Registry.code(owner), fmt_until(last) if last else "?", fmt_until(last + REG.ttl) if last else "?", (" " + _tr("py.presence.names_online")) if owner in online else ""))


def forget_command(name):
    """oublier <pseudo> : libere un pseudo reserve, sans arreter le serveur ni toucher au fichier du registre"""
    if not name.strip():
        print(_tr("py.presence.usage_forget"))
        return
    r = REG.forget(name)
    if not r:
        print(_tr("py.presence.forget_none", name.strip()))
        return
    shown, owner = r
    online = any(p.uidh == owner for p in all_peers())
    log(_tr("py.presence.ev.forget"), "-", shown, _tr("py.presence.forget_logged", Registry.code(owner)))
    print(_tr("py.presence.forget_done", shown) + ((" " + _tr("py.presence.forget_online")) if online else ""))


HELP = _tr("py.presence.commandes_tape_les_ici_puis_entree")
CONSOLE_SEQ = re.compile(r"\x1b\[M[\x20-\xff]{3}|\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?|\x1bO.|\x1b[@-Z\\-_]")   # CSI (reponses du terminal, fleches, molette), OSC, SS3, souris ancienne


def clean_console_line(line):
    """ligne tapee dans la console sans les sequences d'echappement que le terminal y envoie (reponses a tmux, fleches, molette) ni les autres caracteres de controle"""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", CONSOLE_SEQ.sub("", line))


def version_tag():
    """version, suivie de l'empreinte du fichier quand build.py l'a inscrite"""
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)


async def run_command(line):
    line = clean_console_line(line).strip()
    if not line:
        return
    cmd, _, rest = line.partition(" ")
    cmd, rest = cmd.lower(), rest.strip()
    if cmd in ("aide", "help", "?"):
        print("presence_server " + version_tag())
        print(HELP)
    elif cmd in ("version", "ver"):
        print("presence_server " + version_tag())
    elif cmd in ("liste", "list", "who", "l"):
        peers = sorted(all_peers(), key=lambda p: p.id)
        if not peers:
            print(_tr("py.presence.nobody"))
        for p in peers:
            dur = int(time.monotonic() - p.t0)
            print(_tr("py.presence.list_line", p.id, p.name or _tr("py.presence.spectator_paren"), _tr("py.presence.role.spectator") if p.spectator else (_tr("py.presence.role.idle") if p.idle else _tr("py.presence.role.walker")), p.room, dur // 60, dur % 60, p.ip))
    elif cmd in ("ejecter", "éjecter", "kick", "k", "bannir", "ban", "b"):
        ban = cmd in ("bannir", "ban", "b")
        target, _, tail = rest.partition(" ")
        if not target:
            print(_tr("py.presence.usage_ban") if ban else _tr("py.presence.usage_kick"))
            return
        found = find_peers(target)
        if not found:
            print(_tr("py.presence.personne_ne_correspond_a_0_tape", target))
            return
        if len(found) > 1:
            print(_tr("py.presence.plusieurs_visiteurs_correspondent_utilise_le"), ", ".join(f"n°{p.id}" for p in found))
            return
        peer = found[0]
        minutes = 60.0
        tail = tail.strip()
        if ban:
            first, _, after = tail.partition(" ")
            try:
                minutes = float(first.replace(",", "."))
                tail = after.strip()
            except ValueError:
                pass
        reason = tail or (_tr("py.presence.comportement_inapproprie") if ban else _tr("py.presence.ejecte_par_l_hote"))
        if ban:
            until = 0 if minutes <= 0 else time.time() + minutes * 60
            BANS.append({"key": "" if peer.uidh.startswith("anon-") else peer.uidh, "ip": REG.hash("ip:" + ip_group(peer.ip)), "until": until,
                         "name": peer.name or _tr("py.presence.spectator_paren"), "reason": reason, "added": time.time()})
            bans_save()
            log(_tr("py.presence.ev.ban"), peer.room, peer.who(), f"{fmt_until(until)} : {reason}")
            asyncio.create_task(kick_peer(peer, reason, banned=True))
            print(_tr("py.presence.banned_line", peer.name or _tr("py.presence.spectator_paren"), _tr("py.presence.definitif") if not until else _tr("py.presence.until_date", fmt_until(until))))
        else:
            log(_tr("py.presence.ev.kick"), peer.room, peer.who(), reason)
            asyncio.create_task(kick_peer(peer, reason))
            print(_tr("py.presence.0_ejecte", peer.name or _tr('py.presence.spectator_paren')))
    elif cmd in ("pseudos", "names", "noms"):
        names_command(rest)
    elif cmd in ("oublier", "forget", "liberer", "libérer"):
        forget_command(rest)
    elif cmd in ("rooms", "salons"):
        rooms_command()
    elif cmd in ("creators", "createurs", "créateurs"):
        creators_command()
    elif cmd in ("visits-key", "cle-visites"):
        vkey_command(rest)
    elif cmd in ("orateurs", "orateur", "speakers", "speaker"):      # 1.13.21
        await speaker_command(rest)
    elif cmd in ("muet", "mute"):      # 1.13.21
        await mute_command(rest)
    elif cmd == "bans":
        now = time.time()
        live = [e for e in BANS if not e.get("until") or e["until"] > now]
        if not live:
            print(_tr("py.presence.aucun_bannissement"))
        for i, e in enumerate(live, 1):
            print(_tr("py.presence.0_1_20_jusqu_au_2", i, e.get('name', '?'), fmt_until(e.get('until', 0)), e.get('reason', '')) + ((" " + _tr("py.presence.ban_room", e["room"])) if e.get("room") else ""))
    elif cmd in ("debannir", "unban"):
        now = time.time()
        live = [e for e in BANS if not e.get("until") or e["until"] > now]
        if not rest.isdigit() or not (1 <= int(rest) <= len(live)):
            print(_tr("py.presence.usage_unban"))
            return
        e = live[int(rest) - 1]
        BANS.remove(e)
        bans_save()
        log(_tr("py.presence.ev.ban"), "-", f"{e.get('name', '?')}", _tr("py.presence.leve"))
        print(_tr("py.presence.bannissement_de_0_leve", e.get('name', '?')))
    else:
        print(_tr("py.presence.commande_inconnue_0_tape_aide", cmd))


async def console_loop():
    loop = asyncio.get_running_loop()
    queue: asyncio.Queue = asyncio.Queue()
    if sys.stdin is None:
        return

    def reader():
        try:
            for line in sys.stdin:
                loop.call_soon_threadsafe(queue.put_nowait, line)
        except (OSError, ValueError):
            pass
        loop.call_soon_threadsafe(queue.put_nowait, None)

    threading.Thread(target=reader, daemon=True).start()
    while True:
        line = await queue.get()
        if line is None:
            return
        try:
            await run_command(line)
        except Exception as e:  # une commande ratée ne doit jamais arrêter le serveur
            print(_tr("py.presence.erreur_de_commande_0", e))


# ----------------------------------------------------------------- réseau
async def send_safe(ws, text):
    try:
        await ws.send(text)
    except Exception:
        pass


async def broadcast(room, msg, exclude=None):
    text = json.dumps(msg, separators=(",", ":"))
    peers = [p for p in ROOMS.get(room, {}).values() if p is not exclude]
    if peers:
        await asyncio.gather(*(send_safe(p.ws, text) for p in peers))


async def obj_cast(keys, msg, exclude=None):
    """1.16.94 : un message d'objet ne va qu'aux pages qui affichent une de ces versions (cle : salon, ou salon + \\0 + version)"""
    text = json.dumps(msg, separators=(",", ":"))
    peers = [p for p in ROOMS.get(keys[0].partition("\0")[0], {}).values() if p is not exclude and okey(p) in keys]
    if peers:
        await asyncio.gather(*(send_safe(p.ws, text) for p in peers))


def okey(peer):
    """1.16.94 : ou sont rangees les modifications d'objets que ce visiteur voit et fait : le salon, ou la version qu'il affiche"""
    return peer.room + "\0" + peer.ver if peer.ver else peer.room


def vkeys(room):
    return [room] + [room + "\0" + v for v in VERS.get(room, {})]


def obj_keys(peer, ref, m):
    """1.16.94 : un objet conduit se voit dans toutes les versions ou il existe (un GLB importe n'existe que la ou il a ete importe) ; sinon la version affichee seulement"""
    if m.get("drv") is not True:
        return [okey(peer)]
    ks = vkeys(peer.room)
    ici = [k for k in ks if ref in OBJ_IMP.get(k, {})]
    ks = ici or ks
    return ks if okey(peer) in ks else [okey(peer)]


async def hold_free(peer, ref=None):
    """libere les objets que ce visiteur tient (ou celui-la seulement) et le dit aux autres"""
    F: dict = {}
    for k in vkeys(peer.room):
        for r in [r for r, h in OBJ_HOLD.get(k, {}).items() if h == peer.id and (ref is None or r == ref)]:
            OBJ_HOLD[k].pop(r, None)
            F.setdefault(r, []).append(k)
    for r, ks in F.items():
        await obj_cast(ks, {"t": "objdrop", "id": peer.id, "ref": r}, exclude=peer)


def guides(room):
    """1.16.96 : le guide IA du salon (liste vide ou d'un seul)"""
    return [p for p in ROOMS.get(room, {}).values() if p.guide]


def walkers(room, idle=False):
    """promeneurs du salon ; sans idle, les promeneurs muets (1.10.37) n'en font pas partie (comptes, liste envoyee aux nouveaux, carte) ;
    avec idle=True, ils comptent (places de --max-per-room et des createurs : un muet garde la sienne tant qu'il est connecte) ; le guide IA (1.16.96) n'en fait jamais partie"""
    return [p for p in ROOMS.get(room, {}).values() if not p.spectator and not p.guide and (idle or not p.idle)]


# ----------------------------------------------------------------- 1.15.246 : objets partages d'un salon (place, taille, effaces, GLB importes)
OBJ_STATE: dict = {}     # salon -> {ref: [x, y, z, qx, qy, qz, qw, k] (k : taille relative a l'origine)} : derniere place de chaque objet deplace
OBJ_DEL: dict = {}       # salon -> {ref} : objets effaces
OBJ_IMP: dict = {}       # salon -> {ref: {"name", "size", "id"}} : GLB importes (le fichier est dans --objects-dir)
OBJ_GHOST: dict = {}     # salon -> {ref} : objets rendus fantomes (traversables), partages (1.15.255)
OBJ_SOLID: dict = {}     # salon -> {ref} : objets rendus solides de force, partages (1.15.262)
OBJ_DOOR: dict = {}      # salon -> {ref: {"v": reglage ou None (porte du fichier retiree), "p": [refs]}} : parties rendues ouvrables par le createur (1.16.5)
OBJ_KEEP: dict = {}      # salon -> {ref} : objets dont le createur garde la modification (disque, et region vide) ; les autres sont oublies quand le salon se vide (1.15.255)
DOORS: dict = {}         # 1.15.272 : salon -> {porte: heure de fermeture ou None} : portes ouvertes, pour les arrivants ; oubliees quand le salon se vide
DOORS_MAX = 512
OBJ_DANCE: dict = {}     # 1.16.77 : salon -> {ref: {"v": {"d": danse} ou None}} : objets qui font danser
OBJ_LUM: dict = {}       # 1.16.88 : salon -> {"lum:x,y,z": {"v": {"o": 0/1, "c": "#rrggbb", "i": force, "r": portee}}} : lampes reglees
OBJ_VEH: dict = {}       # 1.16.49 : salon -> {ref: {"v": reglage ou None (vehicule du fichier retire)}} : objets rendus pilotables par le createur
OBJ_UP: dict = {}        # (salon, ref) -> envoi en cours {"n", "got", "size", "pid", "name"}
OBJ_LOADED: set = set()
OBJ_DIRTY: set = set()
ROOM_CR: set = set()     # salons dont une page a declare « Creator » (hello) : seuls ceux-la peuvent employer cr: true
ROOM_NOIMP: dict = {}    # 1.15.280 : salon -> True : seul le createur importe des GLB (noImport de la page)
ROOM_NOEDIT: dict = {}   # salon -> True : les visiteurs ne modifient pas les objets (option --no-edit-objects de la page)
ROOM_NODRIVE: dict = {}  # salon -> True : les visiteurs ne conduisent pas les objets (option --no-drive-objects de la page)
DJ_T: dict = {}          # 1.16.89 : salon -> heure ou le DJ a ete designe
VERS: dict = {}          # 1.16.94 : salon -> {version: {"uid", "pid", "name", "ready", "gone"}} : sauvegardes restaurees, proposees aux autres ; leurs objets sont ranges comme ceux d'un salon, sous la cle salon + \0 + version, jamais sur le disque sauf les GLB importes (fichiers v~...)
VERS_MAX = 10            # versions ouvertes par salon
VERS_WAIT = 60           # secondes laissees a l'auteur pour revenir (coupure, F5) avant de fermer sa version
OBJ_POSE: dict = {}      # 1.17.13 : salon -> {ref: {uidh: pid, 0 s'il est parti}} : imports poses par une sauvegarde, et ceux qui y tiennent
POSE_GONE: dict = {}     # (salon, uidh) -> instant du depart
OBJ_MAX_REFS = 3000      # objets deplaces gardes par salon
AV_CHUNK = 16000         # 1.16.71 : octets d'avatar par message vers une page : petits morceaux, pour ne pas retarder les positions
AV_TOTAL = 512 * 1048576      # 1.16.71 : memoire occupee par tous les avatars personnels, tous salons confondus
OBJ_CHUNK = 40000        # octets de GLB par message (en base64 : environ 54 Ko, sous max_size)


def objs_safe(room):
    if "\0" in room:      # 1.16.94 : GLB d'une version restauree : temporaire
        return "v~" + hashlib.sha1(room.encode("utf-8")).hexdigest()[:16]
    return re.sub(r"[^A-Za-z0-9_-]", "_", room)[:40] + "_" + hashlib.sha1(room.encode("utf-8")).hexdigest()[:8]


def objs_path(room, ident=None, name=None):
    nm = ("." + re.sub(r"[^A-Za-z0-9_-]", "_", str(name))[:40]) if (ident is not None and name) else ""
    return os.path.join(OPTS.objects_dir, objs_safe(room) + (".json" if ident is None else "." + ident + nm + ".glb"))


def imp_path(room, e):
    """1.15.251 : le GLB importe porte le nom d'origine dans son nom de fichier ; l'ancien nom (sans) reste lu"""
    room = e.get("room", room)      # 1.16.94 : dans une version : GLB garde par le createur, celui de la region
    p = objs_path(room, e["id"], e.get("name"))
    return p if os.path.isfile(p) else objs_path(room, e["id"])


def inc_ok(i):
    """1.16.51 : inclinaison d'un avatar assis : [tangage, roulis] en radians, ou None"""
    if isinstance(i, list) and len(i) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and abs(x) <= 3.2 for x in i):
        return [round(float(x), 4) for x in i]
    return None


def dance_ok(v):
    """1.16.77 : objet qui fait danser : {d: nom de la danse} ; rend une copie sure ou None"""
    return {"d": v["d"]} if isinstance(v, dict) and isinstance(v.get("d"), str) and re.fullmatch(r"[A-Za-z0-9_-]{1,24}", v["d"]) else None


def light_ok(v):
    """1.16.88 : lampe reglee : {o: 0/1 eteinte ou allumee, c: "#rrggbb", i: force 0 a 3, r: portee 0.1 a 60 m}, chacun facultatif, un au moins ; rend une copie sure ou None ;
    1.16.89 : p : [x, y, z], place dans le repere de l'objet, seulement pour un objet qu'on fait eclairer"""
    if not isinstance(v, dict):
        return None
    out = {}
    if v.get("o") in (0, 1) and not isinstance(v.get("o"), bool):
        out["o"] = int(v["o"])
    if isinstance(v.get("c"), str) and re.fullmatch(r"#[0-9a-f]{6}", v["c"]):
        out["c"] = v["c"]
    for k, lo, hi in (("i", 0, 3), ("r", 0.1, 60)):
        x = v.get(k)
        if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and lo <= x <= hi:
            out[k] = round(float(x), 3)
    p = v.get("p")
    if isinstance(p, list) and len(p) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and abs(x) <= 1e6 for x in p):
        out["p"] = [round(float(x), 6) for x in p]
    return out or None


def light_bon(ref, v):
    """1.16.89 : une lampe de l'OAR (lum:x,y,z) n'a pas de place a elle ; un objet qu'on fait eclairer en a une"""
    return light_ref({"ref": ref}) is not None and (v is None or ("p" in v) != ref.startswith("lum:"))


def light_ref(m):
    """1.16.88 : place de la lampe dans la region, comme sa cle de NOM.lights.json ; 1.16.89 : ou reference de l'objet qu'on fait eclairer"""
    r = objs_clean_ref(m)
    return r if r and (not r.startswith("lum:") or re.fullmatch(r"lum:-?\d{1,6}\.\d\d,-?\d{1,6}\.\d\d,-?\d{1,6}\.\d\d", r)) else None


def veh_ok(v):
    """1.16.49 : objet pilotable : {t: car, moto, boat, fly, heli ou sub, f: [x, y, z] avant, m: 1 a 400 m/s, b: 0/1, s: place ou None, d: regard ou None} ; rend une copie sure ou None"""
    def v3(a, lim):
        return isinstance(a, list) and len(a) == 3 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and abs(x) <= lim for x in a)
    if not isinstance(v, dict) or v.get("t") not in ("car", "moto", "boat", "fly", "heli", "sub") or not v3(v.get("f"), 1.01):
        return None
    m, b = v.get("m"), v.get("b")
    if isinstance(m, bool) or not isinstance(m, (int, float)) or not 1 <= m <= 400 or isinstance(b, bool) or b not in (0, 1):
        return None
    s = list(v["s"]) if v3(v.get("s"), 1e5) else None
    return {"t": v["t"], "f": list(v["f"]), "m": m, "b": b, "s": s, "d": list(v["d"]) if s and v3(v.get("d"), 1.01) else None, "i": inc_ok(v.get("i")) if s else None}


def porte_ok(e):
    """1.16.5 : porte du createur : {v: [genre 0/1, cote -1/1, sens -1/1, angle 10 a 180, fermeture 0 a 600 s, numero des portes liees, bruit 0/1 (1.16.6, peut manquer), charniere : deux decalages en cm (1.16.54, peuvent manquer)] ou None, p: 30 references au plus} ; rend une copie sure ou None"""
    if not isinstance(e, dict):
        return None
    v, p = e.get("v"), e.get("p")
    p = [r for r in p if isinstance(r, str) and 0 < len(r) <= 300][:30] if isinstance(p, list) else []
    if v is None:
        return {"v": None, "p": []}
    if not isinstance(v, list) or len(v) not in (6, 7, 9) or not all(isinstance(x, int) and not isinstance(x, bool) for x in v):
        return None
    if v[0] not in (0, 1) or v[1] not in (-1, 1) or v[2] not in (-1, 1) or not 10 <= v[3] <= 180 or not 0 <= v[4] <= 600 or not 0 <= v[5] <= 4000000000 or (len(v) >= 7 and v[6] not in (0, 1)) or not all(-300 <= x <= 300 for x in v[7:]):
        return None
    return {"v": list(v), "p": p}


def objs_load(room):
    """lit le fichier du salon, une seule fois ; un fichier absent ou abime donne un salon vide"""
    if room in OBJ_LOADED:
        return
    OBJ_LOADED.add(room)
    st, dl, im, gh, so, pt, vh = {}, set(), {}, set(), set(), {}, {}
    da: dict = {}      # 1.16.77
    lu: dict = {}      # 1.16.88
    if OPTS.objects_dir:
        try:
            with open(objs_path(room), encoding="utf-8") as f:
                j = json.load(f)
            for ref, v in (j.get("objs") or {}).items():
                if isinstance(ref, str) and len(ref) <= 300 and isinstance(v, list) and len(v) == 8 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in v):
                    st[ref] = [float(x) for x in v]
            if j.get("cr") is True:
                ROOM_CR.add(room)
            if j.get("noedit") is True:
                ROOM_NOEDIT[room] = True
            if j.get("noimport") is True:
                ROOM_NOIMP[room] = True
            if j.get("nodrive") is True:
                ROOM_NODRIVE[room] = True
            dl = {r for r in (j.get("del") or []) if isinstance(r, str) and len(r) <= 300}
            gh = {r for r in (j.get("ghost") or []) if isinstance(r, str) and len(r) <= 300}
            so = {r for r in (j.get("solid") or []) if isinstance(r, str) and len(r) <= 300} - gh
            for ref, e in (j.get("door") or {}).items():
                e = porte_ok(e)
                if e is not None and len(ref) <= 300:
                    pt[ref] = e
            for ref, e in (j.get("veh") or {}).items():
                w = veh_ok(e.get("v")) if isinstance(e, dict) else None
                if len(ref) <= 300 and (w or (isinstance(e, dict) and e.get("v") is None)):
                    vh[ref] = {"v": w}
            for ref, e in (j.get("dance") or {}).items():      # 1.16.77
                w = dance_ok(e.get("v")) if isinstance(e, dict) else None
                if len(ref) <= 300 and (w or (isinstance(e, dict) and e.get("v") is None)):
                    da[ref] = {"v": w}
            for ref, e in (j.get("light") or {}).items():      # 1.16.88
                w = light_ok(e.get("v")) if isinstance(e, dict) else None
                if light_bon(ref, w) and (w or (isinstance(e, dict) and e.get("v") is None and not ref.startswith("lum:"))):
                    lu[ref] = {"v": w}
            for ref, e in (j.get("imp") or {}).items():
                if isinstance(ref, str) and isinstance(e, dict) and re.fullmatch(r"[0-9a-f]{12}", str(e.get("id", ""))) and os.path.isfile(imp_path(room, e)):
                    im[ref] = {"name": str(e.get("name", ""))[:60], "size": int(e.get("size", 0)), "id": e["id"]}
        except (OSError, ValueError, AttributeError, TypeError):
            pass
    OBJ_STATE[room], OBJ_DEL[room], OBJ_IMP[room], OBJ_GHOST[room], OBJ_SOLID[room], OBJ_DOOR[room], OBJ_VEH[room], OBJ_DANCE[room], OBJ_LUM[room] = st, dl, im, gh, so, pt, vh, da, lu
    OBJ_KEEP[room] = set(st) | set(dl) | set(gh) | set(so) | set(im) | set(pt) | set(vh) | set(da) | set(lu)      # 1.15.255 : ce qui vient du disque est garde


def objs_touch(room):
    """note la modification ; l'ecriture disque suit 2 s plus tard (regroupe les deplacements en rafale)"""
    if not OPTS.objects_dir or "\0" in room:      # 1.16.94 : une version ne va jamais sur le disque
        return
    if not OBJ_DIRTY:
        try:
            asyncio.get_running_loop().call_later(2.0, objs_flush)
        except RuntimeError:
            pass
    OBJ_DIRTY.add(room)


def objs_flush():
    if not OPTS.objects_dir:
        OBJ_DIRTY.clear()
        return
    for room in list(OBJ_DIRTY):
        OBJ_DIRTY.discard(room)
        try:
            os.makedirs(OPTS.objects_dir, exist_ok=True)
            path = objs_path(room)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                kp = OBJ_KEEP.get(room, set())      # 1.15.255 : seuls les objets gardes sont ecrits
                json.dump({"room": room, "cr": room in ROOM_CR, "noedit": bool(ROOM_NOEDIT.get(room)), "nodrive": bool(ROOM_NODRIVE.get(room)), "noimport": bool(ROOM_NOIMP.get(room)), "objs": {r: v for r, v in OBJ_STATE.get(room, {}).items() if r in kp}, "del": sorted(r for r in OBJ_DEL.get(room, ()) if r in kp), "ghost": sorted(r for r in OBJ_GHOST.get(room, ()) if r in kp), "solid": sorted(r for r in OBJ_SOLID.get(room, ()) if r in kp), "door": {r: e for r, e in OBJ_DOOR.get(room, {}).items() if r in kp}, "veh": {r: e for r, e in OBJ_VEH.get(room, {}).items() if r in kp}, "dance": {r: e for r, e in OBJ_DANCE.get(room, {}).items() if r in kp}, "light": {r: e for r, e in OBJ_LUM.get(room, {}).items() if r in kp}, "imp": {r: e for r, e in OBJ_IMP.get(room, {}).items() if r in kp}}, f, separators=(",", ":"))
            os.replace(tmp, path)
        except OSError as e:
            LOG.warning(_tr("py.presence.objs.write", room, e))


def doors_welcome(room):
    """1.15.272 : portes ouvertes du salon : [{k, c?}] (c : secondes avant la fermeture)"""
    now = time.monotonic()
    d = DOORS.get(room, {})
    for k in [k for k, e in d.items() if e is not None and e <= now]:
        del d[k]
    return [{"k": k, **({} if e is None else {"c": round(e - now, 1)})} for k, e in d.items()]


def objs_welcome(room):
    """ce que la page d'un arrivant recoit : places, objets effaces, GLB importes"""
    objs_load(room)
    return {"objs": {r: [round(x, 3) for x in v] for r, v in OBJ_STATE[room].items()}, "objdel": sorted(OBJ_DEL[room]),
            "objimp": [{"ref": r, "name": e["name"], "size": e["size"], **({"z": True} if r in OBJ_POSE.get(room, {}) else {})} for r, e in OBJ_IMP[room].items()],
            "objghost": sorted(OBJ_GHOST[room]), "objsolid": sorted(OBJ_SOLID[room]), "objdoor": OBJ_DOOR[room], "objveh": OBJ_VEH[room], "objdance": OBJ_DANCE[room], "objlight": OBJ_LUM[room], "objkeep": sorted(OBJ_KEEP.setdefault(room, set()))}


ORBE = ("import_orbe_", "import:import_orbe_")      # 1.16.82 : orbes de danse posees par le bouton de la page


async def keep_auto(room, peer, ref):
    """1.15.255 : une modification du createur est gardee d'office ; les pages en sont prevenues (case Garder cochee)"""
    if "\0" in room or ref.startswith(ORBE):      # 1.16.94 : rien n'est garde d'une version ; 1.16.82 : une orbe de danse n'est jamais gardee d'office (la case Garder reste possible)
        return
    if not peer.creator:
        if len(peer.touched) < OBJ_MAX_REFS:
            peer.touched.add(ref)
        return
    kp = OBJ_KEEP.setdefault(room, set())
    if ref in kp:
        return
    kp.add(ref)
    await obj_cast([room], {"t": "objkeep", "ref": ref, "keep": True})


def creator_declare(peer, room, m):
    """la page dit si elle est au createur (hello, ou message creator de la 1.15.265 quand la cle du salon est saisie ou effacee apres l'arrivee)"""
    peer.creator = m.get("creator") is True      # 1.15.246 : la page declare Creator (config.json) : le salon est note, cr: true y est accepte
    if peer.creator and room not in ROOM_CR:
        ROOM_CR.add(room)
        objs_touch(room)
    if peer.creator or room not in ROOM_CR:      # l'etat « objets non modifiables » vient du createur ; tant qu'aucun ne s'est declare, de la derniere page arrivee
        ne, nd, ni = m.get("noEdit") is True, m.get("noDrive") is True, m.get("noImport") is True
        if bool(ROOM_NOEDIT.get(room)) != ne or bool(ROOM_NODRIVE.get(room)) != nd or bool(ROOM_NOIMP.get(room)) != ni:
            ROOM_NOEDIT[room], ROOM_NODRIVE[room], ROOM_NOIMP[room] = ne, nd, ni
            objs_touch(room)


async def creator_late(peer, room, m):
    """1.15.265 : page devenue createur apres l'arrivee : ce qu'elle a deja modifie depuis sa connexion est garde, comme pour un createur declare des l'arrivee"""
    objs_load(room)
    creator_declare(peer, room, m)
    if not peer.creator:
        return
    refs, peer.touched = peer.touched, set()
    for ref in sorted(refs):
        if ref in OBJ_STATE[room] or ref in OBJ_DEL[room] or ref in OBJ_GHOST[room] or ref in OBJ_SOLID[room] or ref in OBJ_DOOR[room] or ref in OBJ_VEH[room] or ref in OBJ_DANCE[room] or ref in OBJ_LUM[room] or ref in OBJ_IMP[room]:
            await keep_auto(room, peer, ref)
            objs_touch(room)


def objs_purge(room):
    """1.15.255 : salon vide : ce que le createur n'a pas garde est oublie (places, effaces, fantomes, GLB importes et leur fichier)"""
    if room not in OBJ_LOADED:
        return
    kp = OBJ_KEEP.get(room, set()) | set(OBJ_POSE.get(room, {}))      # 1.17.13 : un objet pose attend une minute le retour de son auteur (pose_gone)
    st = OBJ_STATE.get(room, {})
    for r in [r for r in st if r not in kp]:
        st.pop(r, None)
    for s in (OBJ_DEL.get(room), OBJ_GHOST.get(room), OBJ_SOLID.get(room)):
        if s:
            s.difference_update([r for r in s if r not in kp])
    for r in [r for r in OBJ_DOOR.get(room, {}) if r not in kp]:
        OBJ_DOOR[room].pop(r, None)
    for r in [r for r in OBJ_DANCE.get(room, {}) if r not in kp]:
        OBJ_DANCE[room].pop(r, None)
    for r in [r for r in OBJ_LUM.get(room, {}) if r not in kp]:
        OBJ_LUM[room].pop(r, None)
    for r in [r for r in OBJ_VEH.get(room, {}) if r not in kp]:
        OBJ_VEH[room].pop(r, None)
    for r in [r for r in OBJ_IMP.get(room, {}) if r not in kp]:
        objs_import_drop(room, r)
    objs_touch(room)


def may_edit(peer, room, m=None):
    """vrai si ce visiteur peut modifier les objets du salon : tous, sauf salon en mode « objets non modifiables » (le createur garde la main) ;
    un objet conduit (drv: true) suit son propre drapeau : permis meme si les objets sont non modifiables, sauf salon « objets non conduisibles »"""
    if peer.creator:
        return True
    if isinstance(m, dict) and DJS.get(room) == peer.id:      # 1.16.79 : le DJ deplace et efface une orbe de danse importee
        ref = objs_clean_ref(m)
        if ref and ref.startswith(("import_", "import:import_")) and (OBJ_DANCE.get(room, {}).get(ref) or {}).get("v"):
            return True
    if isinstance(m, dict) and m.get("drv") is True:
        return not ROOM_NODRIVE.get(room)
    if DJS.get(room) and DJS[room] != peer.id and not (isinstance(m, dict) and m.get("t") == "obj" and OBJ_HOLD.get(okey(peer), {}).get(m.get("ref")) == peer.id and time.monotonic() - DJ_T.get(room, 0) < 5):
        return False      # 1.16.89 : un DJ est actif : les visiteurs ne modifient plus rien ; cinq secondes pour remettre a sa place l'objet tenu
    return not ROOM_NOEDIT.get(room)


# 1.16.94 : versions. Un visiteur restaure sa sauvegarde : le serveur ouvre un compartiment qui part de la region telle que son createur la garde ; la page y verse le contenu du fichier (verset, impup), puis verready la propose
# aux autres, qui choisissent (verview). Une version part avec son auteur. {t:'veropen'} -> verstate ou vererr ; {t:'verset', e: [[genre, ref, valeur]]} ; {t:'verready'} ; {t:'verview', ver} ('' : la region) ; {t:'verclose'}
def vers_list(room):
    n: dict = {}
    for p in ROOMS.get(room, {}).values():
        n[p.ver] = n.get(p.ver, 0) + 1
    return [{"id": v, "name": e["name"], "pid": e["pid"], "n": n.get(v, 0)} for v, e in VERS.get(room, {}).items() if e["ready"]]


async def vers_cast(room, new=None):
    await broadcast(room, {"t": "vers", "l": vers_list(room), **({"new": new} if new else {})})


async def vers_go(peer, ver, why="", name=""):
    """ce visiteur passe a cette version ('' : la region) : objets tenus rendus, envoi d'import abandonne, puis tout l'etat de la version"""
    await hold_free(peer)
    for k in [k for k, u in OBJ_UP.items() if u["pid"] == peer.id]:
        OBJ_UP.pop(k, None)
    peer.ver = ver
    held = {r: h for r, h in OBJ_HOLD.get(okey(peer), {}).items()}
    await send_safe(peer.ws, json.dumps({"t": "verstate", "ver": ver, "why": why, "name": name, "held": held, "doors": doors_welcome(peer.room), **objs_welcome(okey(peer))}, separators=(",", ":")))


async def vers_close(room, vid, why="closed"):
    e = VERS.get(room, {}).get(vid)
    if not e:
        return
    k = room + "\0" + vid
    for p in [p for p in ROOMS.get(room, {}).values() if p.ver == vid]:
        await vers_go(p, "", why, e["name"])
    VERS.get(room, {}).pop(vid, None)
    for r in list(OBJ_IMP.get(k, {})):
        objs_import_drop(k, r)
    for d in (OBJ_STATE, OBJ_DEL, OBJ_IMP, OBJ_GHOST, OBJ_SOLID, OBJ_DOOR, OBJ_VEH, OBJ_DANCE, OBJ_LUM, OBJ_KEEP, OBJ_HOLD):
        d.pop(k, None)
    OBJ_LOADED.discard(k)
    if not VERS.get(room):
        VERS.pop(room, None)
    await vers_cast(room)


async def vers_dj(room):
    for v in [v for v, e in VERS.get(room, {}).items() if not e["ready"]]:
        await vers_close(room, v, "dj")
    L = [p for p in ROOMS.get(room, {}).values() if p.ver]
    for p in L:
        await vers_go(p, "", "dj")
    if L:
        await vers_cast(room)


async def vers_quit(peer, room):
    """le visiteur part : sa version reste une minute, le temps d'une coupure ou d'un F5"""
    for v, e in list(VERS.get(room, {}).items()):
        if e["pid"] != peer.id:
            continue
        autre = next((p for p in ROOMS.get(room, {}).values() if p.uidh == e["uid"]), None)      # le meme, dans un autre onglet
        if not e["ready"]:
            await vers_close(room, v)
        elif autre:
            e["pid"] = autre.id
        else:
            e["gone"] = g = time.monotonic()
            e["pid"] = 0
            asyncio.get_running_loop().call_later(VERS_WAIT, lambda v=v, g=g: asyncio.ensure_future(vers_gone(room, v, g)))
    if VERS.get(room):
        await vers_cast(room)


async def vers_gone(room, vid, g):
    if VERS.get(room, {}).get(vid, {}).get("gone") == g:
        await vers_close(room, vid)


async def vers_back(peer, room):
    k = [e for e in VERS.get(room, {}).values() if e["uid"] == peer.uidh and not e["pid"]]
    for e in k:
        e["pid"], e["gone"] = peer.id, None
    if k:
        await vers_cast(room)


def vers_put(k, g, ref, v):
    """une ligne d'une sauvegarde, avec les memes controles que les messages d'objets"""
    if not isinstance(ref, str) or not 0 < len(ref) <= 300:
        return
    D = {"o": OBJ_STATE, "p": OBJ_DOOR, "v": OBJ_VEH, "a": OBJ_DANCE, "l": OBJ_LUM}
    S = {"d": OBJ_DEL, "g": OBJ_GHOST, "s": OBJ_SOLID}
    if g in S:
        if len(S[g][k]) < OBJ_MAX_REFS:
            S[g][k].add(ref)
            for x in ("g", "s"):
                if g in ("g", "s") and x != g:
                    S[x][k].discard(ref)
        return
    if g not in D or (ref not in D[g][k] and len(D[g][k]) >= OBJ_MAX_REFS):
        return
    if g == "o":
        if isinstance(v, list) and len(v) == 8 and finite_list(v[:3], 3, dec=4) and finite_list(v[3:7], 4, dec=4) and finite_list(v[7:], 1, dec=3) and 0.01 <= v[7] <= 100:
            objs_store(k, ref, finite_list(v[:3], 3, dec=4), finite_list(v[3:7], 4, dec=4), round(float(v[7]), 3))
        return
    if not isinstance(v, dict):
        return
    if g == "p":
        e = porte_ok(v)
        if e:
            D[g][k][ref] = e
        return
    w = {"v": veh_ok, "a": dance_ok, "l": light_ok}[g](v.get("v"))
    if (w or (v.get("v") is None and not ref.startswith("lum:"))) and (g != "l" or light_bon(ref, w)):
        D[g][k][ref] = {"v": w}


async def vers_msg(peer, room, m):
    t, now = m["t"], time.monotonic()
    e = VERS.get(room, {}).get(peer.ver) if peer.ver else None
    mienne = e is not None and e["pid"] == peer.id
    if t == "verset":
        if mienne and not e["ready"] and isinstance(m.get("e"), list):
            for x in m["e"][:2000]:
                if isinstance(x, list) and len(x) == 3 and isinstance(x[0], str):
                    vers_put(okey(peer), *x)
        return
    if t == "verready":
        if mienne and not e["ready"]:
            e["ready"] = True
            log(_tr("py.presence.ev.version"), room, peer.who())
            await vers_cast(room, peer.ver)
        return
    if now - peer.ver_t < 0.3:
        await send_safe(peer.ws, json.dumps({"t": "vererr", "why": "wait"}))
        return
    peer.ver_t = now
    if t == "verclose":
        for v in [v for v, x in VERS.get(room, {}).items() if x["pid"] == peer.id]:
            await vers_close(room, v)
        return
    if t == "verview":
        v = m.get("ver")
        if not isinstance(v, str) or v == peer.ver:
            return
        if v and (DJS.get(room) or not VERS.get(room, {}).get(v, {}).get("ready")):
            await send_safe(peer.ws, json.dumps({"t": "vererr", "why": "dj" if DJS.get(room) else "gone"}))
            return
        if mienne and not e["ready"]:
            await vers_close(room, peer.ver)
        if v:
            await vers_go(peer, v, "", VERS[room][v]["name"])
        elif peer.ver:
            await vers_go(peer, "")
        await vers_cast(room)
        return
    # veropen
    for v in [v for v, x in VERS.get(room, {}).items() if x["uid"] == peer.uidh]:      # une version par visiteur : la nouvelle remplace l'ancienne
        await vers_close(room, v)
    why = "dj" if DJS.get(room) else "noedit" if peer.spectator or not may_edit(peer, room) else "full" if len(VERS.get(room, {})) >= VERS_MAX else ""
    if why:
        await send_safe(peer.ws, json.dumps({"t": "vererr", "why": why}))
        return
    objs_load(room)
    vid = hashlib.sha1(os.urandom(16)).hexdigest()[:10]
    k, kp = room + "\0" + vid, OBJ_KEEP.get(room, set())
    for d in (OBJ_STATE, OBJ_DOOR, OBJ_VEH, OBJ_DANCE, OBJ_LUM):
        d[k] = {r: x for r, x in d[room].items() if r in kp}
    for d in (OBJ_DEL, OBJ_GHOST, OBJ_SOLID):
        d[k] = {r for r in d[room] if r in kp}
    OBJ_IMP[k] = {r: dict(x, room=room) for r, x in OBJ_IMP[room].items() if r in kp}
    OBJ_KEEP[k] = set()
    OBJ_LOADED.add(k)
    VERS.setdefault(room, {})[vid] = {"uid": peer.uidh, "pid": peer.id, "name": peer.name, "ready": False, "gone": None}
    await vers_go(peer, vid, "open", peer.name)


# 1.17.13 : objets poses par une sauvegarde. Les GLB d'un zip restaure « dans la region » sont des imports visibles de tous, mais ils partent avec celui qui les a poses, une minute apres lui, sauf ceux que le createur garde.
# {t:'impup', ..., z:true} : import pose ; {t:'pose', own:[ref], e:[[genre, ref, valeur]]} : je tiens a ces objets, et voici leurs places et reglages ; reponse {t:'posed', refs} ; {t:'poseoff'} : je retire les miens ;
# {t:'impoff', refs} : ces objets ont quitte la region
async def pose_msg(peer, room, m):
    if m["t"] == "poseoff":
        for ref, o in list(OBJ_POSE.get(room, {}).items()):
            if peer.uidh in o:
                o[peer.uidh] = 0
                if peer.creator and ref in OBJ_KEEP.get(room, set()):      # le createur retire les siens : ils ne sont plus gardes
                    OBJ_KEEP[room].discard(ref)
                    await obj_cast([room], {"t": "objkeep", "ref": ref, "keep": False})
        POSE_GONE[(room, peer.uidh)] = 0.0
        await pose_gone(room, peer.uidh, 0.0)
        return
    objs_load(room)
    D, mien = OBJ_POSE.get(room, {}), []
    if not peer.ver and may_edit(peer, room) and (peer.creator or not ROOM_NOIMP.get(room)):
        for ref in (m["own"] if isinstance(m.get("own"), list) else [])[:500]:
            if isinstance(ref, str) and ref in D:
                D[ref][peer.uidh] = peer.id
                mien.append(ref)
                if ref in OBJ_DEL[room]:      # efface entre-temps : le restaurer le fait revenir
                    OBJ_DEL[room].discard(ref)
                    await obj_cast([room], {"t": "objdel", "id": peer.id, "ref": ref, "del": False}, exclude=peer)
        for x in (m["e"] if isinstance(m.get("e"), list) else [])[:2000]:
            if not (isinstance(x, list) and len(x) == 3 and isinstance(x[0], str) and isinstance(x[1], str)) or peer.uidh not in D.get(x[1], {}):
                continue
            g, ref, v = x
            if g not in ("o", "g", "s", "l") and not (g in ("p", "v", "a") and peer.creator):      # portes, vehicules et danses : createur seulement, comme a la main
                continue
            if OBJ_HOLD.get(room, {}).get(ref) not in (None, peer.id):
                continue
            vers_put(room, g, ref, v)
            await keep_auto(room, peer, ref)
            if g == "o" and ref in OBJ_STATE[room]:
                s = OBJ_STATE[room][ref]
                r = {"t": "obj", "p": list(s[:3]), "q": list(s[3:7]), **({"s": s[7]} if len(s) > 7 else {})}
            elif g in ("g", "s"):
                r = {"t": "objghost", "ghost": ref in OBJ_GHOST[room], "solid": ref in OBJ_SOLID[room]}
            elif g == "p" and ref in OBJ_DOOR[room]:
                r = {"t": "objdoor", "v": OBJ_DOOR[room][ref]["v"], "p": OBJ_DOOR[room][ref]["p"]}
            else:
                n, d = {"v": ("objveh", OBJ_VEH), "a": ("objdance", OBJ_DANCE), "l": ("objlight", OBJ_LUM)}.get(g, ("", {}))
                if ref not in d.get(room, {}):
                    continue
                r = {"t": n, "v": d[room][ref]["v"]}
            await obj_cast([room], dict(r, id=peer.id, ref=ref), exclude=peer)
        objs_touch(room)
    await send_safe(peer.ws, json.dumps({"t": "posed", "refs": mien}))


async def pose_quit(peer, room):
    """le visiteur part : ses objets poses restent une minute, le temps d'une coupure ou d'un F5"""
    L = [o for o in OBJ_POSE.get(room, {}).values() if o.get(peer.uidh) == peer.id]
    autre = next((p for p in ROOMS.get(room, {}).values() if p.uidh == peer.uidh), None)      # le meme, dans un autre onglet
    for o in L:
        o[peer.uidh] = autre.id if autre else 0
    if L and not autre:
        POSE_GONE[(room, peer.uidh)] = g = time.monotonic()
        asyncio.get_running_loop().call_later(VERS_WAIT, lambda: asyncio.ensure_future(pose_gone(room, peer.uidh, g)))


def pose_back(peer, room):
    if POSE_GONE.pop((room, peer.uidh), None) is not None:
        for o in OBJ_POSE.get(room, {}).values():
            if peer.uidh in o:
                o[peer.uidh] = peer.id


async def pose_gone(room, uid, g):
    if POSE_GONE.get((room, uid)) != g:
        return
    POSE_GONE.pop((room, uid), None)
    D, kp, R = OBJ_POSE.get(room, {}), OBJ_KEEP.get(room, set()), []
    for ref in list(D):
        if D[ref].get(uid) == 0:
            del D[ref][uid]
        if not D[ref]:      # plus personne n'y tient
            del D[ref]
            if ref not in kp:
                R.append(ref)
    if not D:
        OBJ_POSE.pop(room, None)
    for ref in R:
        objs_import_drop(room, ref)
        for d in (OBJ_STATE, OBJ_DOOR, OBJ_VEH, OBJ_DANCE, OBJ_LUM, OBJ_HOLD):
            d.get(room, {}).pop(ref, None)
        for d in (OBJ_DEL, OBJ_GHOST, OBJ_SOLID):
            d.get(room, set()).discard(ref)
        for p in ROOMS.get(room, {}).values():
            p.touched.discard(ref)
    if R:
        objs_touch(room)
        await obj_cast([room], {"t": "impoff", "refs": R})


def vers_menage():
    """au demarrage : GLB de versions laisses par un arret brutal"""
    try:
        for f in os.listdir(OPTS.objects_dir) if OPTS.objects_dir else ():
            if re.fullmatch(r"v~[0-9a-f]{16}\..*\.glb", f):
                os.remove(os.path.join(OPTS.objects_dir, f))
    except OSError:
        pass


def objs_clean_ref(m):
    ref = m.get("ref")
    return ref if isinstance(ref, str) and ref and len(ref) <= 300 else None


def objs_store(room, ref, p, q, sc):
    objs_load(room)
    st = OBJ_STATE[room]
    if ref not in st and len(st) >= OBJ_MAX_REFS:
        return
    st[ref] = list(p) + list(q) + [sc if sc else 1.0]
    objs_touch(room)


def objs_import_drop(room, ref):
    e = OBJ_IMP.get(room, {}).pop(ref, None)
    if e and "room" not in e:
        try:
            os.remove(imp_path(room, e))
        except OSError:
            pass


RTC_MAX = 3000           # 1.13.14 : taille maximale (JSON) de la donnée d'un message rtc ; le serveur n'accepte que 4096 octets par message (max_size)
RTC_BURST = 200          # 1.13.14 : messages rtc par fenêtre de 10 s et par visiteur (une connexion de voix en envoie une dizaine)


def sync_list(room, now):
    """1.14.13 : etats de playlist commune du salon, [{zone, list, t0, ...}] ; les lives dont la duree annoncee est ecoulee sont retires (pas pendant une pause) ;
    1.14.15 : url (fichier distant du live), len (sa duree) et pause (secondes ecoulees quand le live est en pause) en plus"""
    d = SYNC.get(room)
    if not d:
        return []
    for k in [k for k, e in d.items() if e["end"] and not e.get("paused") and now > e["end"]]:
        if d[k].get("under"):      # 1.14.19 : une insertion (regie) finie : le live mis de cote revient, en pause, a sa position
            d[k] = d[k]["under"]
        else:
            del d[k]
    if not d:
        SYNC.pop(room, None)
        return []
    return [dict({"zone": k[0], "list": k[1]}, **sync_fields(e)) for k, e in d.items()]


def sync_fields(e):
    """1.14.15 : champs d'un etat de playlist commune envoyes aux pages : t0, et selon le cas url, len, pause"""
    r = {"t0": round(e["t0"], 3)}
    if e.get("url"):
        r["url"] = e["url"]
    if e.get("len"):
        r["len"] = round(e["len"], 3)
    if e.get("v"):
        r["v"] = e["v"]
    if e.get("paused"):
        r["pause"] = round(e["paused"] - e["t0"], 3)
    return r


def light_list(room):
    """1.15.34 : projecteurs eteints du salon, [{zone, off: True}] ; vide si aucun."""
    d = LIGHT.get(room)
    if not d:
        return []
    return [{"zone": z, "off": True} for z in sorted(d)]


def lset_list(room):
    """1.17.23 : projecteurs regles en direct dans le salon, [{zone, c?, i?, b?}] ; toujours une liste : la page sait ainsi que le serveur connait ce message."""
    return [dict(v, zone=z) for z, v in sorted(LSET.get(room, {}).items())]


def lset_clean(e):
    """1.17.23 : reglages valides d'un element de la demande : c '#rrggbb', i 0,05 a 20, b {on, v 0,05 a 50 m/s, p metres parcourus} ; b recoit l'heure du serveur (t)."""
    def nb(x, lo, hi):
        return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and lo <= x <= hi
    o, c, b = {}, e.get("c"), e.get("b")
    if isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        o["c"] = c.lower()
    if nb(e.get("i"), 0.05, 20):
        o["i"] = round(e["i"], 3)
    if isinstance(b, dict) and isinstance(b.get("on"), bool) and nb(b.get("v"), 0.05, 50) and nb(b.get("p"), 0, 1e6):
        o["b"] = {"on": b["on"], "v": round(b["v"], 3), "p": round(b["p"], 3), "t": round(time.time(), 3)}
    elif "b" in e and b is None:   # 1.17.26 : mouvement du createur ; couleur et force restent
        o["b"] = None
    return o


async def lset_request(peer, room, m):
    """1.17.23 : couleur, force et balayage des projecteurs, en direct. {t:'lightset', l:[{zone, c?, i?, b?} ou {zone, off:true}], key?}, 64 elements au plus, memes droits que light ;
    ce qui n'est pas donne reste ; off : retour aux reglages du createur ; tout le salon recoit {t:'lightset', l:[{zone, ...etat entier}]} ; erreurs : lighterr (key, rate, full) ; oublie quand le salon se vide."""
    now_m = time.monotonic()
    if now_m - peer.lset_t < 0.1:
        return
    peer.lset_t = now_m
    items, seen = [], set()
    for e in (m.get("l") if isinstance(m.get("l"), list) else [])[:64]:
        z = clean_text(e.get("zone"), 64) if isinstance(e, dict) and isinstance(e.get("zone"), str) else ""
        v = None if z and e.get("off") is True else (lset_clean(e) if z else {})
        if z and z not in seen and v != {}:
            seen.add(z)
            items.append((z, v))
    if not items:
        return
    key = m.get("key") if isinstance(m.get("key"), str) else ""
    why = "" if dj_ok(room, peer.id) else vkey_check(peer.ip, room, key, m.get("cr"))
    d = LSET.get(room, {})
    if not why and len(set(d) | {z for z, v in items if v}) > LSET_ZONES_MAX:
        why = "full"
    if why:
        await send_safe(peer.ws, json.dumps({"t": "lighterr", "zone": items[0][0], "why": why}))
        return
    d = LSET.setdefault(room, {})
    for z, v in items:
        if v is None:
            d.pop(z, None)
        else:
            d[z] = {k: x for k, x in dict(d.get(z, {}), **v).items() if x is not None}
            if not d[z]:
                d.pop(z)
    out = [dict(d.get(z, {}), zone=z) for z, v in items]
    if not d:
        LSET.pop(room, None)
    await broadcast(room, {"t": "lightset", "l": out, "now": round(time.time(), 3)})
    if now_m - peer.lset_log >= 5 or any(v is None for z, v in items):   # un curseur glisse envoie plusieurs messages par seconde : une ligne au plus toutes les 5 s
        peer.lset_log = now_m
        log(_tr("py.presence.ev.sync"), room, peer.who(), "lightset " + ",".join(z for z, v in items))


async def light_request(peer, room, m):
    """1.15.34 : projecteurs par le DJ. {t:'light', zone, op:'get'|'on'|'off', key?} (1.15.70 : ou zones:[...] avec on / off, un groupe) : get : reponse {t:'light', zone, off, now} a l'appelant seul ; on / off : avec la cle du salon (celle du journal des visites et du mode orateur), tout le salon recoit {t:'light', zone, off, now} ; erreurs {t:'lighterr', zone, why} : key, rate, full ; la cle n'est jamais journalisee ; un salon vide efface ses projecteurs eteints a la deconnexion du dernier visiteur (voir finally)."""
    now_m = time.monotonic()
    if now_m - peer.light_t < 0.2:
        return
    peer.light_t = now_m
    zone, op = clean_text(m.get("zone"), 64), m.get("op")
    zl = m.get("zones")   # 1.15.70 : groupe de projecteurs : {t:'light', zones:[...], op:'on'|'off', key?}, 64 au plus, d'un seul message (un message par projecteur serait jete par la cadence de 0,2 s)
    if isinstance(zl, list):
        zones = []
        for x in zl[:64]:
            x = clean_text(x, 64) if isinstance(x, str) else ""
            if x and x not in zones:
                zones.append(x)
        if not zones or op not in ("on", "off"):
            return
        zone = zones[0]
    else:
        zones = [zone]
    if not zone or op not in ("get", "on", "off"):
        return
    ws, now = peer.ws, time.time()
    d = LIGHT.get(room, set())
    if op == "get":
        await send_safe(ws, json.dumps({"t": "light", "zone": zone, "off": zone in d, "now": round(now, 3)}, separators=(",", ":")))
        return
    key = m.get("key")
    if not isinstance(key, str):
        key = ""
    if dj_ok(room, peer.id):
        why = ""      # 1.15.39 : le DJ designe fait sync (playlists / live) sans cle
    else:
        why = vkey_check(peer.ip, room, key, m.get("cr"))
    if why:
        await send_safe(ws, json.dumps({"t": "lighterr", "zone": zone, "why": why}))
        return
    if op == "off":
        if len(d | set(zones)) > LIGHT_ZONES_MAX:   # 1.15.70 : un groupe est refuse en entier s'il ne tient pas
            await send_safe(ws, json.dumps({"t": "lighterr", "zone": zone, "why": "full"}))
            return
        LIGHT.setdefault(room, set()).update(zones)
        for a, b in (("@jour", "@nuit"), ("@nuit", "@jour")):   # 1.17.34 : nuit imposee et jour impose s'excluent : le dernier ordre l'emporte
            if a in zones:
                LIGHT[room].discard(b)
        off = True
    else:
        if room in LIGHT:
            LIGHT[room].difference_update(zones)
            if not LIGHT[room]:
                LIGHT.pop(room, None)
        off = False
    for z in zones:   # 1.15.70 : un message par projecteur, comme avant : une page plus ancienne comprend aussi un groupe
        await broadcast(room, {"t": "light", "zone": z, "off": off, "now": round(now, 3)})
    log(_tr("py.presence.ev.sync"), room, peer.who(), "light " + ",".join(zones) + (" off" if off else " on"))


def radiocut_list(room):
    """1.15.36 : radios coupees du salon, [{zone, off: True}] ; vide si aucune."""
    d = RADIOCUT.get(room)
    if not d:
        return []
    return [{"zone": z, "off": True} for z in sorted(d)]


async def radiocut_request(peer, room, m):
    """1.15.36 : radios par le DJ, sans stream ni live. {t:'radiocut', zone, op:'get'|'on'|'off', key?} : get : reponse {t:'radiocut', zone, off, now} a l'appelant seul ; on / off : avec la cle du salon, tout le salon recoit {t:'radiocut', zone, off, now} ; off = coupee (silence), on = joue (defaut) ; erreurs {t:'radiocuterr', zone, why} : key, rate, full ; la cle n'est jamais journalisee ; un salon vide efface ses radios coupees a la deconnexion du dernier visiteur (voir finally)."""
    now_m = time.monotonic()
    if now_m - peer.radiocut_t < 0.2:
        return
    peer.radiocut_t = now_m
    zone, op = clean_text(m.get("zone"), 64), m.get("op")
    if not zone or op not in ("get", "on", "off"):
        return
    ws, now = peer.ws, time.time()
    d = RADIOCUT.get(room, set())
    if op == "get":
        await send_safe(ws, json.dumps({"t": "radiocut", "zone": zone, "off": zone in d, "now": round(now, 3)}, separators=(",", ":")))
        return
    key = m.get("key")
    if not isinstance(key, str):
        key = ""
    if dj_ok(room, peer.id):
        why = ""      # 1.15.39 : le DJ designe fait sync (playlists / live) sans cle
    else:
        why = vkey_check(peer.ip, room, key, m.get("cr"))
    if why:
        await send_safe(ws, json.dumps({"t": "radiocuterr", "zone": zone, "why": why}))
        return
    if op == "off":
        if zone not in d and len(d) >= RADIOCUT_ZONES_MAX:
            await send_safe(ws, json.dumps({"t": "radiocuterr", "zone": zone, "why": "full"}))
            return
        RADIOCUT.setdefault(room, set()).add(zone)
        off = True
    else:
        if room in RADIOCUT:
            RADIOCUT[room].discard(zone)
            if not RADIOCUT[room]:
                RADIOCUT.pop(room, None)
        off = False
    await broadcast(room, {"t": "radiocut", "zone": zone, "off": off, "now": round(now, 3)})
    log(_tr("py.presence.ev.sync"), room, peer.who(), "radiocut " + zone + (" off" if off else " on"))


async def sync_request(peer, room, m):
    """1.14.13 : playlist commune. {t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop', key?, len?, c?} :
    get : la liste permanente se cree au premier appel (t0 = maintenant) et tourne ensuite sans les visiteurs ; la reponse {t:'sync', zone, list, t0, now, c}
    (off:true si la liste live n'existe pas) n'est envoyee qu'a l'appelant ; start / stop : avec la cle du salon (celle du journal des visites et du mode orateur),
    (re)demarrent ou arretent la liste ; tout le salon, spectateurs compris, recoit {t:'sync', zone, list, t0, now} ou {..., off:true} ;
    len : duree totale annoncee d'un live (secondes) ; erreurs {t:'syncerr', zone, why} : key, rate, full ; la cle n'est jamais journalisee ;
    1.14.15 : start d'un live avec url (fichier http(s) distant, len obligatoire : sa duree) ; pause / resume d'un live (cle du salon) : l'etat porte pause (secondes
    ecoulees) tant qu'il est en pause, a la reprise t0 est decale de la duree de la pause ; erreurs url, len (start) et none (pas de live a mettre en pause) ;
    1.14.19 : start avec over:true (insertion, par exemple la regie) : le live en cours est mis de cote, fige a sa position ; restore (cle du salon) le remet, en pause ;
    un live insere qui finit seul (duree ecoulee) le remet aussi ; stop efface tout"""
    now_m = time.monotonic()
    if now_m - peer.sync_t < 0.2:
        return
    peer.sync_t = now_m
    zone, lst, op = clean_text(m.get("zone"), 64), m.get("list"), m.get("op")
    if not zone or lst not in ("perm", "live") or op not in ("get", "start", "stop", "pause", "resume", "restore"):
        return
    ws, now, k = peer.ws, time.time(), (zone, lst)
    c = m.get("c")
    sync_list(room, now)      # retire les lives echus
    d = SYNC.get(room, {})
    if op == "get":
        e = d.get(k)
        if e is None and lst == "perm":
            if len(d) >= SYNC_ZONES_MAX:
                await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "full"}))
                return
            e = SYNC.setdefault(room, {}).setdefault(k, {"t0": now, "end": 0})
        r = {"t": "sync", "zone": zone, "list": lst, "now": round(now, 3)}
        if e is None:
            r["off"] = True
        else:
            r.update(sync_fields(e))
        if isinstance(c, (int, float)) and not isinstance(c, bool) and math.isfinite(c):
            r["c"] = c
        await send_safe(ws, json.dumps(r, separators=(",", ":")))
        return
    key = m.get("key")
    if not isinstance(key, str):
        key = ""
    if dj_ok(room, peer.id):
        why = ""      # 1.15.39 : le DJ designe fait sync (playlists / live) sans cle
    else:
        why = vkey_check(peer.ip, room, key, m.get("cr"))
    if why == "rate":
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.speaker.rate"))
    elif why:
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.speaker.badkey"))
    if why:
        await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": why}))
        return
    if op == "start":
        if k not in d and len(d) >= SYNC_ZONES_MAX:
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "full"}))
            return
        ln = m.get("len")
        ln = float(ln) if isinstance(ln, (int, float)) and not isinstance(ln, bool) and math.isfinite(ln) and 0 < ln <= SYNC_LIVE_MAX_S else SYNC_LIVE_MAX_S
        url = m.get("url") if lst == "live" and m.get("url") else ""
        if url and DEMO_DJ.get(room) == peer.id:      # 1.17.35 : en demonstration, seulement les morceaux de la region : pas d'adresse choisie par un visiteur
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "url"}))
            return
        if url and (not isinstance(url, str) or len(url) > 600 or not re.match(r"^https?://[^\s]+$", url, re.I)):      # trop longue : refusee, jamais tronquee
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "url"}))
            return
        if url and ln == SYNC_LIVE_MAX_S:      # un fichier distant : sa duree est necessaire a la page (annoncee par le DJ)
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "len"}))
            return
        e = {"t0": now, "end": now + ln if lst == "live" else 0}
        if url:
            e["url"], e["len"], e["v"] = url, ln, round(now, 3)      # v : version du fichier (ne bouge pas a une reprise)
        old = d.get(k)
        if lst == "live" and m.get("over") is True:      # 1.14.19 : insertion (regie) : le live en cours est mis de cote, fige a sa position ; il revient avec « restore »
            e["over"] = True
            if not old:
                pass
            elif old.get("over"):
                if old.get("under"):
                    e["under"] = old["under"]      # une insertion remplace la precedente : ce qui etait dessous reste dessous
            else:
                if not old.get("paused"):
                    old["paused"] = now
                e["under"] = old
        SYNC.setdefault(room, {})[k] = e
        msg = dict({"t": "sync", "zone": zone, "list": lst, "now": round(now, 3)}, **sync_fields(e))
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.sync.start", zone, lst))
    elif op == "restore":      # 1.14.19 : fin d'une insertion : le live mis de cote revient en pause a sa position (le DJ clique Reprendre) ; sans insertion, l'etat courant est simplement redit
        e = d.get(k)
        if lst != "live" or e is None:
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "none"}))
            return
        if e.get("over"):
            if e.get("under"):
                e = d[k] = e["under"]
            else:
                del d[k]
                e = None
        if e is None:
            if not SYNC.get(room):
                SYNC.pop(room, None)
            msg = {"t": "sync", "zone": zone, "list": lst, "off": True, "now": round(now, 3)}
        else:
            msg = dict({"t": "sync", "zone": zone, "list": lst, "now": round(now, 3)}, **sync_fields(e))
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.sync.restore", zone, lst))
    elif op in ("pause", "resume"):      # 1.14.15 : pause du live : l'horloge s'arrete (position envoyee), a la reprise t0 est decale de la duree de la pause
        e = d.get(k)
        if lst != "live" or e is None:
            await send_safe(ws, json.dumps({"t": "syncerr", "zone": zone, "why": "none"}))
            return
        if op == "pause" and not e.get("paused"):
            e["paused"] = now
        elif op == "resume" and e.get("paused"):
            shift = now - e["paused"]
            e["t0"] += shift
            if e["end"]:
                e["end"] += shift
            e["paused"] = 0
        msg = dict({"t": "sync", "zone": zone, "list": lst, "now": round(now, 3)}, **sync_fields(e))
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.sync." + op, zone, lst))
    else:
        SYNC.get(room, {}).pop(k, None)
        if not SYNC.get(room):
            SYNC.pop(room, None)
        msg = {"t": "sync", "zone": zone, "list": lst, "off": True, "now": round(now, 3)}
        log(_tr("py.presence.ev.sync"), room, peer.who(), _tr("py.presence.sync.stop", zone, lst))
    await broadcast(room, msg)


async def speaker_set(room, pid):
    """1.13.14 : l'orateur du salon (pid ; 0 : personne) ; tout le salon, spectateurs compris, en est prévenu"""
    if pid:
        SPEAKERS[room] = pid
    else:
        SPEAKERS.pop(room, None)
        if not DJS.get(room):
            MUTED.pop(room, None)      # 1.13.19 : plus d'orateur : les micros du public sont rendus ; 1.15.40 : sauf s'il y a un DJ (il garde le muet qu'il a pose)
    msg = {"t": "speaker", "id": pid}
    if MUTED.get(room):
        msg["mute"] = True      # 1.13.19 : absent = micros libres
    await broadcast(room, msg)


async def speaker_clear(room, pid):
    """1.13.14 : le visiteur pid part ou devient spectateur : s'il était l'orateur, il n'y a plus d'orateur"""
    if SPEAKERS.get(room) == pid:
        await speaker_set(room, 0)


async def dj_set(room, pid):
    """1.15.39 : le DJ du salon (pid ; 0 : personne) ; tout le salon, spectateurs compris, en est prevenu"""
    if pid:
        await vers_dj(room)      # 1.16.94 : tout le monde revient a la region commune
        await demo_set(room, 0)      # 1.17.35 : un vrai DJ prend la place du visiteur aux commandes
        DJS[room] = pid
        DJ_T[room] = time.monotonic()
    else:
        DJS.pop(room, None)
        DJ_T.pop(room, None)
    await broadcast(room, {"t": "dj", "id": pid})
    if not pid and MUTED.get(room) and not SPEAKERS.get(room):      # 1.15.40 : plus de DJ ni d'orateur : les micros du public sont rendus
        await speaker_set(room, 0)


def dj_ok(room, pid):
    """1.17.35 : ce visiteur commande lumieres, ecrans, musiques et radios sans cle : DJ designe, ou visiteur aux commandes d'un salon de demonstration"""
    if DJS.get(room) == pid:
        return True
    if DEMO_DJ.get(room) == pid:
        DEMO_T[room] = time.monotonic()
        return True
    return False


async def demo_set(room, pid):
    """1.17.35 : visiteur aux commandes d'un salon de demonstration (0 : personne) ; tout le salon en est prevenu"""
    if pid:
        DEMO_DJ[room] = pid
        DEMO_T[room] = time.monotonic()
    elif DEMO_DJ.pop(room, None) is None:
        return
    await broadcast(room, {"t": "djdemo", "id": pid})


async def demo_request(peer, room, m):
    """1.17.35 : {t:'djdemo', on:true|false} : premier arrive, premier servi, dans les seuls salons de --dj-demo ; refus {t:'djdemo', id, why:'pris'} a l'appelant seul"""
    if room not in OPTS.dj_demo or peer.spectator or peer.guide:
        return
    h = DEMO_DJ.get(room, 0)
    if m.get("on") is not True:
        if h == peer.id:
            await demo_set(room, 0)
        return
    if h == peer.id:
        return
    if DJS.get(room) or (h and time.monotonic() - DEMO_T.get(room, 0) < DEMO_LIBRE):
        await send_safe(peer.ws, json.dumps({"t": "djdemo", "id": h, "why": "dj" if DJS.get(room) else "pris"}))
        return
    await demo_set(room, peer.id)
    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.demo.on"))


async def demo_raz(room):
    """1.17.35 : plus de commande depuis DEMO_RAZ secondes : place rendue, lumieres, ecrans, musiques et radios comme le createur les a mis"""
    DEMO_T.pop(room, None)
    await demo_set(room, 0)
    now = round(time.time(), 3)
    for z in sorted(LIGHT.pop(room, set())):
        await broadcast(room, {"t": "light", "zone": z, "off": False, "now": now})
    regles = sorted(LSET.pop(room, {}))
    if regles:
        await broadcast(room, {"t": "lightset", "l": [{"zone": z} for z in regles], "now": now})
    for z in sorted(RADIOCUT.pop(room, set())):
        await broadcast(room, {"t": "radiocut", "zone": z, "off": False, "now": now})
    for z, lst in sorted(SYNC.pop(room, {})):
        await broadcast(room, {"t": "sync", "zone": z, "list": lst, "off": True, "now": now})


async def demo_loop():
    while True:
        await asyncio.sleep(min(10, DEMO_RAZ / 3))
        for room in list(DEMO_T):
            if not DJS.get(room) and time.monotonic() - DEMO_T[room] > DEMO_RAZ:
                await demo_raz(room)


async def dj_clear(room, pid):
    """1.15.39 : le visiteur pid part ou devient spectateur : s'il etait le DJ, il n'y a plus de DJ"""
    if DJS.get(room) == pid:
        await dj_set(room, 0)
    if DEMO_DJ.get(room) == pid:
        await demo_set(room, 0)


async def idle_walker(peer, now):
    """1.10.37 : le promeneur n'a envoye aucune position depuis --idle-walk minutes (page en arriere-plan) : il devient muet"""
    minutes = int((now - max(peer.last, peer.walk0 or peer.t0)) // 60)
    peer.idle = True
    peer.walk_mark(False)
    await hold_free(peer)
    await broadcast(peer.room, {"t": "leave", "id": peer.id}, exclude=peer)
    log(_tr("py.presence.ev.walk"), peer.room, peer.who(), _tr("py.presence.idle_since", minutes))


async def idle_loop():
    """1.10.37 : controle periodique des promeneurs muets (jamais si --idle-walk 0)"""
    limite = OPTS.idle_walk * 60
    pas = max(1.0, min(20.0, limite / 3))
    while True:
        await asyncio.sleep(pas)
        now = time.monotonic()
        for room in list(ROOMS):
            for p in list(ROOMS.get(room, {}).values()):
                if not p.spectator and not p.guide and not p.idle and p.walk0 is not None and now - max(p.last, p.walk0) > limite:
                    await idle_walker(p, now)


MAP_NAMES_MAX = 20
MAP_KEY_MIN = 8
MTRY: dict = {}          # IP -> instants des cles de carte refusees (5 par minute au plus)


def map_names():
    """pseudos par salon pour la carte des mondes (seulement avec la bonne cle) : les promeneurs, du plus recent au plus ancien, puis les visiteurs en vue globale"""
    walk, view = {}, {}
    for room in ROOMS:
        w = [p.name for p in sorted(walkers(room), key=lambda p: -(p.walk0 or 0)) if p.name][:MAP_NAMES_MAX]
        v = [p.label for p in sorted((p for p in ROOMS[room].values() if p.spectator), key=lambda p: -p.id) if p.label][:MAP_NAMES_MAX]
        if w:
            walk[room] = w
        if v:
            view[room] = v
    return walk, view


def map_key_ok(ip, key):
    """vrai si la demande de la carte presente la bonne cle --map-names-key"""
    return key_ok(ip, key, OPTS.map_names_key, "py.presence.ev.mapnames")


def key_ok(ip, key, bonne, ev):
    """vrai si la cle presentee est la bonne ; 5 cles refusees par minute et par adresse au plus ; sans cle, rien n'est compte ; 1.16.96 : sert aussi au guide IA"""
    if not bonne or not key:
        return False
    now = time.time()
    ipk = ip_group(ip)
    tries = [x for x in MTRY.get(ipk, []) if now - x < 60]
    MTRY[ipk] = tries
    if len(tries) >= 5:
        log(_tr(ev), "", f"ip {ip_for_log(ip)}", _tr("py.presence.visits.rate"))
        return False
    good = hmac.compare_digest(hashlib.sha256(str(key)[:200].encode("utf-8")).digest(), hashlib.sha256(bonne.encode("utf-8")).digest())
    if not good:
        tries.append(now)
        log(_tr(ev), "", f"ip {ip_for_log(ip)}", _tr("py.presence.visits.badkey"))
    return good


def ws_origin(ws):
    """en-tête Origin de la connexion (donné par le navigateur ; « null » pour une page ouverte depuis le disque)"""
    try:
        req = getattr(ws, "request", None)
        headers = getattr(req, "headers", None) or getattr(ws, "request_headers", None)
        return str(headers.get("Origin") or "")[:200] if headers is not None else ""
    except Exception:
        return ""


def proxy_ip(v):
    """1.10.28 : la DERNIERE adresse de l'en-tete du relais (--proxy-header) : la seule ecrite par le relais de confiance ; un client peut
    envoyer lui-meme un en-tete, que nginx, Caddy ou Cloudflare completent en fin de liste (tailscale serve l'ecrase). '' sans adresse"""
    parts = [x.strip() for x in str(v or "").split(",") if x.strip()]
    return parts[-1][:64] if parts else ""


def remote_ip(ws):
    if OPTS is not None and OPTS.proxy_header:
        try:
            req = getattr(ws, "request", None)
            headers = getattr(req, "headers", None) or getattr(ws, "request_headers", None)
            v = headers.get(OPTS.proxy_header) if headers is not None else None
            if proxy_ip(v):
                return proxy_ip(v)
        except Exception:
            pass
    try:
        return str(ws.remote_address[0])
    except Exception:
        return "?"


async def become_walker(peer, requested_name):
    peer.name, _ = REG.resolve(peer.uidh, requested_name, persistent=not peer.uidh.startswith("anon-"))
    peer.spectator = False
    peer.p = None


async def handler(ws):
    global NEXT_ID
    peer, room, counted = None, None, False
    ip = remote_ip(ws)
    ipk = ip_group(ip)      # limite par adresse : l'IPv6 compte par prefixe /64
    try:
        eb = is_banned("", ip)
        if eb:
            await ws.send(json.dumps({"t": "banned", "reason": eb.get("reason", ""), "until": eb.get("until", 0)}))
            log(_tr("py.presence.ev.refuse"), "-", f"ip {ip_for_log(ip)}", _tr("py.presence.ban_ip"))
            return
        if PER_IP.get(ipk, 0) >= OPTS.max_per_ip:
            await ws.send(json.dumps({"t": "full"}))
            log(_tr("py.presence.ev.refuse"), "-", f"ip {ip_for_log(ip)}", _tr("py.presence.limite_de_connexions_par_ip"))
            return
        PER_IP[ipk] = PER_IP.get(ipk, 0) + 1
        counted = True
        cr = None
        if OPTS.creators:      # v51 : la page doit venir d'une origine déclarée par un créateur actif
            creators_reload()
            org = ws_origin(ws)
            cr = creator_by_origin(org)
            if cr is None or cr["off"]:
                await refuse(ws, "origin" if cr is None else "off", "-", ip,
                             _tr("py.presence.cr.refuse.origin", org or _tr("py.presence.cr.noorigin")) if cr is None else _tr("py.presence.cr.refuse.off", cr["id"]))
                return
        msg = json.loads(await asyncio.wait_for(ws.recv(), 10))
        if isinstance(msg, dict) and msg.get("t") == "visits":     # v48 : journal des visites, demandé par la page avec #visits
            await ws.send(json.dumps(visits_answer(ip, msg), ensure_ascii=False, separators=(",", ":")))
            return
        if isinstance(msg, dict) and msg.get("t") == "rooms":
            await ws.send(json.dumps({"t": "rooms", "rooms": {name: len(walkers(name)) for name in ROOMS if walkers(name)},
                                      "visitors": {name: n for name, n in ((name, sum(1 for p in peers_in.values() if not p.guide)) for name, peers_in in ROOMS.items()) if n},   # v47 : promeneurs et spectateurs, par salon
                                      "spectators": sum(1 for p in all_peers() if p.spectator),
                                      **(dict(zip(("names", "viewers"), map_names())) if map_key_ok(ip, msg.get("key")) else {})}, separators=(",", ":")))
            return
        if not isinstance(msg, dict) or msg.get("t") != "hello":
            return
        room = clean_room(msg.get("room"))
        if cr is not None:     # v51 : seulement un salon du créateur, et pas plus de salons ouverts que permis
            if (creator_of_room(room) or {}).get("id") != cr["id"]:
                await refuse(ws, "room", room, ip, _tr("py.presence.cr.refuse.room", room, cr["id"]))
                return
            if cr["maxRooms"] and not ROOMS.get(room) and len(creator_rooms(cr["id"])) >= cr["maxRooms"]:
                await refuse(ws, "rooms", room, ip, _tr("py.presence.cr.refuse.rooms", cr["id"], cr["maxRooms"]))
                return
        uid = str(msg.get("uid") or "")[:128]
        uidh = REG.hash(uid) if len(uid) >= 16 else "anon-" + secrets.token_hex(8)
        guide = msg.get("guide") is not None      # 1.16.96 : guide IA : {t:'hello', room, name, uid, guide: cle} ; il vient seulement s'il y a quelqu'un, un par salon
        if guide:
            why = "off" if not OPTS.guide_key else "key" if not key_ok(ip, msg.get("guide"), OPTS.guide_key, "py.presence.ev.guide") else "empty" if not any(not p.guide for p in ROOMS.get(room, {}).values()) else ""
            if why:
                await ws.send(json.dumps({"t": "guideerr", "why": why}))
                return
            for g in guides(room):      # l'ancien, dont la connexion n'est pas encore tombee
                await g.ws.close(4009, "replaced")      # 1.16.98 : code a part : deux orbia.py lances a la fois ne se chassent pas sans fin
            PER_IP[ipk] -= 1      # ne prend pas de place dans la limite par adresse
            counted = False
        spectator = bool(msg.get("spectator")) and not guide
        eb = is_banned(uidh, ip, room)
        if eb:
            await ws.send(json.dumps({"t": "banned", "reason": eb.get("reason", ""), "until": eb.get("until", 0)}))
            log(_tr("py.presence.ev.refuse"), room, _tr("py.presence.cle_0_ip_1", uidh[:6], ip_for_log(ip)), _tr("py.presence.banned"))
            return
        if spectator:
            if sum(1 for r in ROOMS.values() for p in r.values() if p.spectator) >= OPTS.max_spectators:
                await ws.send(json.dumps({"t": "full"}))
                log(_tr("py.presence.ev.refuse"), room, f"ip {ip_for_log(ip)}", _tr("py.presence.trop_de_spectateurs"))
                return
        elif guide:
            pass
        elif len(walkers(room, True)) >= OPTS.max_per_room or sum(len(r) for r in ROOMS.values()) >= OPTS.max_total or creator_full(cr):
            await ws.send(json.dumps({"t": "full"}))
            log(_tr("py.presence.ev.refuse"), room, f"ip {ip_for_log(ip)}", _tr("py.presence.salon_plein"))
            return
        pid, NEXT_ID = NEXT_ID, NEXT_ID + 1
        color = announced_color(msg.get("color"))
        peer = Peer(pid, ws, "", random_color() if color is None else color, ip, spectator, uidh, room)
        peer.av = announced_av(msg.get("av")) or 0
        peer.cm = announced_cm(msg.get("cm")) or 175
        peer.gait = 1 if msg.get("gait") == 1 else 0
        peer.guide = guide
        if guide:
            peer.name = peer.vname = OPTS.guide_name
        elif not spectator:
            peer.name, _ = REG.resolve(uidh, msg.get("name"), persistent=not uidh.startswith("anon-"))
            peer.vname = peer.name
        elif OPTS.map_names_key or OPTS.visits_names:
            nom_vue = clean_name(msg.get("name"))
            if OPTS.map_names_key:
                peer.label = nom_vue
            if OPTS.visits_names:
                peer.vname = nom_vue      # 1.10.13 : visiteur en vue globale : le pseudo que sa page envoie (non reserve), note au journal des visites ; remplace par le pseudo reserve s'il se met a marcher
        existing = [p.public() for p in walkers(room) + guides(room)]
        peers = ROOMS.setdefault(room, {})      # v51 : créé ici seulement (un refus plus haut ne laisse plus de salon vide)
        peers[pid] = peer
        objs_load(room)
        if not guide:
            creator_declare(peer, room, msg)
        await ws.send(json.dumps({"t": "welcome", "id": pid, "name": peer.name, "color": peer.color, "peers": existing,
                                  "history": list(HISTORY.get(room, ()))[-OPTS.history:] if OPTS.history > 0 else [], "role": "spectator" if spectator else "walker", "dm": not OPTS.no_dm, "maxchat": OPTS.max_chat,
                                  "voice": not OPTS.no_voice, "ice": [] if OPTS.no_voice else OPTS.ice, "speaker": SPEAKERS.get(room, 0), "dj": DJS.get(room, 0), **({"djdemo": {"id": DEMO_DJ.get(room, 0)}} if room in OPTS.dj_demo else {}), "mute": bool(MUTED.get(room)),
                                  "vers": vers_list(room), "pose": bool(OPTS.objects_dir),
                                  "now": round(time.time(), 3), "sync": sync_list(room, time.time()), "light": light_list(room), "lightset": lset_list(room), "radiocut": radiocut_list(room), "doors": doors_welcome(room), "avmax": OPTS.avatar_max_mb, **objs_welcome(room)},
                                 separators=(",", ":")))
        log(_tr("py.presence.ev.connect"), room, peer.who(), _tr("py.presence.ev.guide") if guide else "spectateur" if spectator else _tr("py.presence.promeneur_0_dans_le_salon", len(walkers(room))))
        if not spectator:
            await broadcast(room, dict(peer.public(), t="join"), exclude=peer)
        await vers_back(peer, room)      # 1.16.94 : l'auteur d'une version est revenu
        pose_back(peer, room)      # 1.17.13
        async for raw in ws:
            try:
                m = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(m, dict):
                continue
            t = m.get("t")
            if guide and t not in ("pos", "chat", "dm"):      # 1.16.96 : il bouge et il parle, rien d'autre : aucun pouvoir sur la region
                continue
            ok = okey(peer)      # 1.16.94 : ou vont les modifications d'objets : la region, ou la version affichee
            if t == "role":
                want_walker = bool(m.get("walker"))
                if want_walker and peer.spectator:
                    if len(walkers(room, True)) >= OPTS.max_per_room or creator_full(cr):
                        await send_safe(ws, json.dumps({"t": "full"}))
                        continue
                    await become_walker(peer, m.get("name"))
                    peer.walk_mark(True)
                    peer.vname = peer.name
                    await send_safe(ws, json.dumps({"t": "you", "name": peer.name}))
                    await broadcast(room, dict(peer.public(), t="join"), exclude=peer)
                    log(_tr("py.presence.ev.walk"), room, peer.who(), _tr("py.presence.debut"))
                elif not want_walker and not peer.spectator:
                    etait_muet, peer.idle = peer.idle, False
                    peer.spectator, peer.p = True, None
                    peer.walk_mark(False)
                    await speaker_clear(room, pid)
                    await dj_clear(room, pid)      # 1.15.39 : le DJ part aussi
                    await hold_free(peer)      # 1.15.40 : un spectateur ne tient plus d'objet (comme a la deconnexion et au promeneur muet)
                    live_leave(peer)      # 1.13.21 : un spectateur n'a pas de micro
                    if not etait_muet:      # 1.10.37 : les autres ont deja recu « leave » quand il est devenu muet
                        await broadcast(room, {"t": "leave", "id": pid}, exclude=peer)
                    log(_tr("py.presence.ev.walk"), room, peer.who(), _tr("py.presence.ev.end"))
                    peer.label = peer.name if OPTS.map_names_key else ""
                    peer.name = ""
            elif t == "color":
                # v34 : changement de couleur en cours de connexion ; valeur invalide ignorée sans bruit, au plus un changement toutes les 0,2 s
                c = announced_color(m.get("color"))
                now = time.monotonic()
                if c is None or now - peer.color_t < 0.2:
                    continue
                peer.color_t = now
                if c != peer.color:
                    peer.color = c
                    if not peer.spectator:
                        await broadcast(room, {"t": "color", "id": pid, "color": c}, exclude=peer)
            elif t == "av":
                # 1.14.34 : changement de type d'avatar en cours de connexion ; valeur invalide ignoree sans bruit, au plus un changement toutes les 0,2 s
                a = announced_av(m.get("av"))
                now = time.monotonic()
                if a is None or now - peer.av_t < 0.2:
                    continue
                peer.av_t = now
                gait = 1 if m.get("gait") == 1 else 0      # 1.16.79
                if a != peer.av or gait != peer.gait:
                    peer.av, peer.gait = a, gait
                    if not peer.spectator:
                        await broadcast(room, {"t": "av", "id": pid, "av": a, **({"gait": 1} if gait else {})}, exclude=peer)
            elif t == "avcm":      # 1.16.74 : changement de taille, meme cadence que la forme
                a = announced_cm(m.get("cm"))
                now = time.monotonic()
                if a is None or now - peer.cm_t < 0.2:
                    continue
                peer.cm_t = now
                if a != peer.cm:
                    peer.cm = a
                    if not peer.spectator:
                        await broadcast(room, {"t": "avcm", "id": pid, "cm": a}, exclude=peer)
            elif t == "sync":      # 1.14.13 : playlist commune (permise aux spectateurs : ils ecoutent aussi)
                await sync_request(peer, room, m)
            elif t == "light":     # 1.15.34 : projecteurs par le DJ (permis aux spectateurs : ils voient aussi)
                await light_request(peer, room, m)
            elif t == "lightset":  # 1.17.23 : couleur, force et balayage des projecteurs (permis aux spectateurs, comme light)
                await lset_request(peer, room, m)
            elif t == "radiocut":  # 1.15.36 : radios par le DJ, sans stream (permis aux spectateurs : ils ecoutent aussi)
                await radiocut_request(peer, room, m)
            elif t == "creator":      # 1.15.265 : {t:'creator', creator:bool, noEdit, noDrive} : cle du salon saisie ou effacee apres l'arrivee (permis aux spectateurs)
                if (m.get("creator") is True) != peer.creator:
                    await creator_late(peer, room, m)
            elif t in ("veropen", "verset", "verready", "verview", "verclose"):      # 1.16.94 : versions restaurees (permis aux spectateurs : la page affiche sa version avant de marcher)
                await vers_msg(peer, room, m)
            elif t == "impget":
                # 1.15.246 (permis aux spectateurs : ils voient aussi) : un visiteur demande le GLB importe de l'objet ref : il le recoit en morceaux (impdata)
                ref = objs_clean_ref(m)
                now = time.monotonic()
                if ref is None or now - peer.imp_t < 0.3:
                    continue
                peer.imp_t = now
                await import_send(peer, okey(peer), ref)
            elif t == "avget":      # 1.16.71 (permis aux spectateurs) : {t:'avget', id} : le fichier de l'avatar de ce visiteur, en morceaux (avdata) ; un seul a la fois par page
                src = m.get("id")
                if isinstance(src, bool) or not isinstance(src, int) or (peer.glb_task and not peer.glb_task.done()):
                    continue
                q = ROOMS.get(room, {}).get(src)
                if q is None or not q.glb or q.spectator:
                    await send_safe(ws, json.dumps({"t": "avdata", "id": src, "n": 0}))
                    continue
                peer.glb_task = asyncio.create_task(avatar_send(ws, src, q.glb))
            elif t == "mod":      # 1.13.24 : moderation depuis la page (cle du salon) ; permise aux spectateurs (un createur regarde souvent en vue globale)
                await mod_request(peer, room, m)
            elif peer.spectator and not (t == "speaker" and isinstance(m.get("key"), str) and isinstance(m.get("mute"), bool)):      # 1.15.45 : la regie (spectateur) coupe / rend les micros avec la cle du salon ; rien d'autre
                continue
            elif t == "pos":
                now = time.monotonic()
                if now - peer.last < 0.04:
                    continue
                p = finite_list(m.get("p"), 3)
                yaw = m.get("yaw", 0)
                if p is None or isinstance(yaw, bool) or not isinstance(yaw, (int, float)) or not math.isfinite(yaw):
                    continue
                peer.last, peer.p, peer.yaw, peer.sit = now, p, round(float(yaw), 2), m.get("sit") is True
                peer.lie = peer.sit and m.get("lie") is True
                peer.fly = not peer.sit and m.get("fly") is True      # 1.16.71
                peer.inc = inc_ok(m.get("inc")) if peer.sit else None
                if peer.idle:      # 1.10.37 : retour d'un promeneur muet : de nouveau compte et montre
                    peer.idle = False
                    peer.walk_mark(True)
                    await broadcast(room, dict(peer.public(), t="join"), exclude=peer)
                    log(_tr("py.presence.ev.walk"), room, peer.who(), _tr("py.presence.idle_back"))
                    continue
                await broadcast(room, {"t": "pos", "id": pid, "p": p, "yaw": peer.yaw, **({"sit": True} if peer.sit else {}), **({"lie": True} if peer.lie else {}), **({"inc": peer.inc} if peer.inc else {}), **({"fly": True} if peer.fly else {})}, exclude=peer)
            elif t == "obj":
                # 1.15.30 : presence objets : {t:'obj', ref, p:[x,y,z], q:[x,y,z,w]} : diffuse aux autres, comme pos
                now = time.monotonic()
                if now - peer.obj_t < 0.04:
                    continue
                ref = m.get("ref")
                if not isinstance(ref, str) or not ref or len(ref) > 300:
                    continue
                ks = obj_keys(peer, ref, m)      # 1.16.94 : la version affichee ; un objet conduit : toutes
                if any(OBJ_HOLD.get(k, {}).get(ref) not in (None, pid) for k in ks):
                    continue
                if not may_edit(peer, room, m):
                    continue
                p = finite_list(m.get("p"), 3, dec=4)      # 1.16.54 : au dixieme de mm et de degre
                q = finite_list(m.get("q"), 4, dec=4)
                if p is None or q is None:
                    continue
                k = m.get("s")      # 1.15.246 : taille relative a l'origine (facultative)
                k = round(float(k), 3) if isinstance(k, (int, float)) and not isinstance(k, bool) and math.isfinite(k) and 0.01 <= k <= 100 else None
                peer.obj_t = now
                for vk in ks:
                    objs_store(vk, ref, p, q, k)
                if room in ks:
                    await keep_auto(room, peer, ref)
                if peer.idle:
                    peer.idle = False
                    peer.walk_mark(True)
                    await broadcast(room, dict(peer.public(), t="join"), exclude=peer)
                    continue
                await obj_cast(ks, {"t": "obj", "id": pid, "ref": ref, "p": p, "q": q, **({"s": k} if k else {})}, exclude=peer)
            elif t == "objtake":
                # 1.15.32 : verrou : {t:'objtake', ref} : si libre, on note le porteur et on diffuse, sinon erreur taken
                ref = m.get("ref")
                if not isinstance(ref, str) or not ref or len(ref) > 300 or not may_edit(peer, room, m):
                    continue
                ks = obj_keys(peer, ref, m)
                if any(OBJ_HOLD.get(k, {}).get(ref) not in (None, pid) and OBJ_HOLD[k][ref] in ROOMS.get(room, {}) for k in ks):
                    await send_safe(ws, json.dumps({"t": "objtakeerr", "ref": ref, "why": "taken"}))
                    continue
                for k in ks:
                    OBJ_HOLD.setdefault(k, {})[ref] = pid
                await obj_cast(ks, {"t": "objtake", "id": pid, "ref": ref}, exclude=peer)
            elif t == "objdrop":
                # 1.15.32 : liberation : {t:'objdrop', ref} : seul le porteur libere
                ref = m.get("ref")
                if not isinstance(ref, str) or not ref or len(ref) > 300:
                    continue
                await hold_free(peer, ref)
            elif t == "objdel":
                # 1.15.246 : effacer / restaurer un objet : {t:'objdel', ref, del:bool} : note pour les arrivants, diffuse aux autres
                ref = objs_clean_ref(m)
                if ref is None or not isinstance(m.get("del"), bool) or not may_edit(peer, room, m):
                    continue
                objs_load(ok)
                dl = OBJ_DEL[ok]
                if m["del"]:
                    if ref not in dl and len(dl) >= OBJ_MAX_REFS:
                        continue
                    dl.add(ref)
                    if ref.startswith(ORBE):      # 1.16.82 : orbe effacee : rien n'en reste
                        objs_import_drop(ok, ref)
                        dl.discard(ref)
                        OBJ_DANCE[ok].pop(ref, None)
                        OBJ_LUM[ok].pop(ref, None)
                        OBJ_STATE[ok].pop(ref, None)
                        OBJ_KEEP.get(ok, set()).discard(ref)
                else:
                    dl.discard(ref)
                if m["del"]:
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objdel", "id": pid, "ref": ref, "del": m["del"]}, exclude=peer)
            elif t == "door":
                # 1.15.272 : porte ouverte ou fermee : {t:'door', k, open:bool, c?: secondes avant la fermeture} : notee pour les arrivants, diffusee aux autres. Ouvrir une porte n'est
                # pas modifier la region : permis meme avec --no-edit-objects ; pas de verrou, la derniere action gagne
                k, c, now = m.get("k"), m.get("c"), time.monotonic()
                if peer.spectator or not isinstance(k, str) or not 0 < len(k) <= 160 or not isinstance(m.get("open"), bool) or peer.door_t > now + 1.0:
                    continue
                peer.door_t = max(peer.door_t, now) + 0.03      # une trentaine d'un coup (plusieurs portes s'ouvrent a l'approche), puis 33 par seconde
                c = float(c) if isinstance(c, (int, float)) and not isinstance(c, bool) and 0 < c <= 600 else None
                d = DOORS.setdefault(room, {})
                if not m["open"]:
                    d.pop(k, None)
                elif k in d or len(d) < DOORS_MAX or len(doors_welcome(room)) < DOORS_MAX:
                    d[k] = None if c is None else now + c + 1.0
                await broadcast(room, {"t": "door", "id": pid, "k": k, "open": m["open"], **({"c": c} if c else {})}, exclude=peer)
            elif t == "objghost":
                # 1.15.255 : fantome partage : {t:'objghost', ref, ghost:bool, solid:bool} : note pour les arrivants, diffuse aux autres ; 1.15.262 : solid : solide de force
                ref = objs_clean_ref(m)
                if ref is None or not isinstance(m.get("ghost"), bool) or not may_edit(peer, room):
                    continue
                objs_load(ok)
                gs, so = OBJ_GHOST[ok], OBJ_SOLID[ok]
                solid = m.get("solid") is True and not m["ghost"]
                dest = gs if m["ghost"] else so if solid else None
                if dest is not None and ref not in dest and len(dest) >= OBJ_MAX_REFS:
                    continue
                gs.discard(ref)
                so.discard(ref)
                if dest is not None:
                    dest.add(ref)
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objghost", "id": pid, "ref": ref, "ghost": m["ghost"], "solid": solid}, exclude=peer)
            elif t == "objdoor":
                # 1.16.5 : partie rendue ouvrable (createur seulement) : {t:'objdoor', ref, v, p, file:bool} ; v null : redevient ordinaire (retenu si la porte est ecrite dans le fichier)
                ref, e = objs_clean_ref(m), porte_ok(m)
                if ref is None or e is None or not peer.creator:
                    continue
                objs_load(ok)
                pt = OBJ_DOOR[ok]
                if ref not in pt and len(pt) >= OBJ_MAX_REFS:
                    continue
                if e["v"] is None and m.get("file") is not True:
                    pt.pop(ref, None)
                else:
                    pt[ref] = e
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objdoor", "id": pid, "ref": ref, "v": e["v"], "p": e["p"]}, exclude=peer)
            elif t == "objveh":
                # 1.16.49 : objet rendu pilotable (createur seulement) : {t:'objveh', ref, v: reglage ou null, file:bool} ; null : redevient ordinaire (retenu si le reglage est ecrit dans le fichier)
                ref, v = objs_clean_ref(m), veh_ok(m.get("v"))
                if ref is None or not peer.creator or (v is None and m.get("v") is not None):
                    continue
                objs_load(ok)
                vh = OBJ_VEH[ok]
                if ref not in vh and len(vh) >= OBJ_MAX_REFS:
                    continue
                if v is None and m.get("file") is not True:
                    vh.pop(ref, None)
                else:
                    vh[ref] = {"v": v}
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objveh", "id": pid, "ref": ref, "v": v}, exclude=peer)
            elif t == "objdance":
                # 1.16.77 : objet qui fait danser (createur, ou DJ) : {t:'objdance', ref, v: {d} ou null, file:bool}, comme objveh
                ref, v = objs_clean_ref(m), dance_ok(m.get("v"))
                if ref is None or not (peer.creator or (v and DJS.get(room) == pid)) or (v is None and m.get("v") is not None):      # 1.16.79 : le DJ aussi, sauf pour retirer
                    continue
                objs_load(ok)
                da = OBJ_DANCE[ok]
                if ref not in da and len(da) >= OBJ_MAX_REFS:
                    continue
                if v is None and m.get("file") is not True:
                    da.pop(ref, None)
                else:
                    da[ref] = {"v": v}
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objdance", "id": pid, "ref": ref, "v": v}, exclude=peer)
            elif t == "objlight":
                # 1.16.88 : lampe reglee : {t:'objlight', ref:'lum:x,y,z', v: {o, c, i, r} ou null (reglages d'origine)} ; tout visiteur si les objets sont modifiables ; le createur et le DJ toujours
                ref, v = light_ref(m), light_ok(m.get("v"))
                if ref is None or not light_bon(ref, v) or (v is None and m.get("v") is not None) or not (may_edit(peer, room) or DJS.get(room) == pid):
                    continue
                objs_load(ok)
                lu = OBJ_LUM[ok]
                if v is None and (ref.startswith("lum:") or m.get("file") is not True):
                    lu.pop(ref, None)
                    if ref.startswith("lum:"):
                        OBJ_KEEP.get(ok, set()).discard(ref)
                elif ref not in lu and len(lu) >= OBJ_MAX_REFS:
                    continue
                else:
                    lu[ref] = {"v": v}
                    await keep_auto(ok, peer, ref)
                objs_touch(ok)
                await obj_cast([ok], {"t": "objlight", "id": pid, "ref": ref, "v": v}, exclude=peer)
            elif t == "dance":      # 1.16.77 : {t:'dance', ref} : il danse au gre de cet objet ; null : il s'arrete
                r, now = m.get("ref"), time.monotonic()
                if (r is not None and (not isinstance(r, str) or not 0 < len(r) <= 300)) or now - peer.dance_t < 0.2 or peer.spectator:
                    continue
                peer.dance_t = now
                if (r or "") != peer.dance:
                    peer.dance = r or ""
                    await broadcast(room, {"t": "dance", "id": pid, "ref": r}, exclude=peer)
            elif t == "objkeep":
                # 1.15.255 : case Garder (createur seulement) : {t:'objkeep', ref, keep:bool}
                ref = objs_clean_ref(m)
                if ref is None or peer.ver or not isinstance(m.get("keep"), bool) or not peer.creator or not may_edit(peer, room):
                    continue
                objs_load(room)
                if not (ref in OBJ_STATE[room] or ref in OBJ_DEL[room] or ref in OBJ_GHOST[room] or ref in OBJ_SOLID[room] or ref in OBJ_DOOR[room] or ref in OBJ_VEH[room] or ref in OBJ_DANCE[room] or ref in OBJ_LUM[room] or ref in OBJ_IMP[room]):
                    continue
                kp = OBJ_KEEP.setdefault(room, set())
                if m["keep"]:
                    kp.add(ref)
                else:
                    kp.discard(ref)
                objs_touch(room)
                await obj_cast([room], {"t": "objkeep", "id": pid, "ref": ref, "keep": m["keep"]}, exclude=peer)
            elif t in ("pose", "poseoff"):      # 1.17.13 : objets poses par une sauvegarde
                await pose_msg(peer, room, m)
            elif t == "avup":      # 1.16.71 : mon avatar personnel, en morceaux
                if OPTS.avatar_max_mb > 0:
                    await avatar_chunk(peer, room, m)
            elif t == "avoff":     # 1.16.71 : retour a une forme simple
                await avatar_off(peer, room)
            elif t == "impup":
                # 1.15.246 : GLB importe (1.15.280 : par tout visiteur, sauf noImport), envoye en morceaux : {t:'impup', ref, name, size, i, n, d (base64)}
                await import_chunk(peer, room, okey(peer), m)
            elif t == "chat":
                text = clean_text(m.get("text"), OPTS.max_chat)
                if not text:
                    continue
                now = time.monotonic()
                peer.chat_times = [x for x in peer.chat_times if now - x < 10]
                if peer.chat_times and now - peer.chat_times[-1] < OPTS.chat_gap:
                    continue
                if len(peer.chat_times) >= OPTS.chat_burst:
                    await send_safe(ws, json.dumps({"t": "notice", "text": _tr("py.presence.trop_de_messages_patiente_quelques_secondes")}))
                    continue
                peer.chat_times.append(now)
                garde = (OPTS.history > 0 or OPTS.history_file) and not (peer.guide and m.get("tmp") is True)      # 1.16.98 : la phrase d'accueil du guide IA n'encombre pas l'historique
                ent = hist_add(room, pid, peer.name, text) if garde else {"n": 0, "t": int(time.time())}
                log(_tr("py.presence.chat"), room, peer.who(), text)
                await broadcast(room, {"t": "chat", "id": pid, "name": peer.name, "text": text, "n": ent["n"], "ts": ent["t"]})
            elif t == "dm":
                # 1.12.29 : message prive {t:'dm', to:id, text} : le destinataire recoit {t:'dm', id, name, k, text, ts}, l'expediteur le meme avec self:true
                # (id, nom et cle du destinataire) ; erreurs {t:'dmerr', to, why} : off, rate, gone, self ; jamais diffuse, jamais garde, texte jamais journalise
                to = m.get("to")
                text = clean_text(m.get("text"), OPTS.max_chat)
                if not text or isinstance(to, bool) or not isinstance(to, int):
                    continue
                if OPTS.no_dm:
                    await send_safe(ws, json.dumps({"t": "dmerr", "to": to, "why": "off"}))
                    continue
                now = time.monotonic()
                peer.dm_times = [x for x in peer.dm_times if now - x < 10]
                if (peer.dm_times and now - peer.dm_times[-1] < OPTS.chat_gap) or len(peer.dm_times) >= OPTS.chat_burst:
                    await send_safe(ws, json.dumps({"t": "dmerr", "to": to, "why": "rate"}))
                    continue
                dest = ROOMS.get(room, {}).get(to)
                why = "self" if dest is peer else ("gone" if dest is None or dest.spectator else "")
                if why:
                    await send_safe(ws, json.dumps({"t": "dmerr", "to": to, "why": why}))
                    continue
                peer.dm_times.append(now)
                ts = int(time.time())
                log(_tr("py.presence.dm"), room, peer.who(), "-> " + dest.who())
                await send_safe(dest.ws, json.dumps({"t": "dm", "id": pid, "name": peer.name, "k": peer_key(peer), "text": text, "ts": ts}, separators=(",", ":")))
                await send_safe(ws, json.dumps({"t": "dm", "id": dest.id, "name": dest.name, "k": peer_key(dest), "text": text, "ts": ts, "self": True}, separators=(",", ":")))
            elif t == "rtc":
                # 1.13.14 : signalisation de la voix {t:'rtc', to:id, d:{...}} : le destinataire recoit {t:'rtc', id, d} (rien pour l'expediteur) ;
                # erreurs {t:'rtcerr', to, why} : off, rate, gone, self ; jamais diffuse, jamais garde, contenu jamais journalise
                to, d = m.get("to"), m.get("d")
                if isinstance(to, bool) or not isinstance(to, int) or not isinstance(d, dict):
                    continue
                if OPTS.no_voice:
                    await send_safe(ws, json.dumps({"t": "rtcerr", "to": to, "why": "off"}))
                    continue
                if len(json.dumps(d, ensure_ascii=False, separators=(",", ":"))) > RTC_MAX:
                    continue
                now = time.monotonic()
                peer.rtc_times = [x for x in peer.rtc_times if now - x < 10]
                if len(peer.rtc_times) >= RTC_BURST:
                    await send_safe(ws, json.dumps({"t": "rtcerr", "to": to, "why": "rate"}))
                    continue
                dest = ROOMS.get(room, {}).get(to)
                why = "self" if dest is peer else ("gone" if dest is None or dest.spectator else "")
                if why:
                    await send_safe(ws, json.dumps({"t": "rtcerr", "to": to, "why": why}))
                    continue
                peer.rtc_times.append(now)
                await send_safe(dest.ws, json.dumps({"t": "rtc", "id": pid, "d": d}, ensure_ascii=False, separators=(",", ":")))
            elif t == "speaker":
                # 1.13.14 : mode orateur {t:'speaker', key, to?:id} : avec la cle du salon (celle du journal des visites), l'orateur est le visiteur to, ou soi-meme sans to ;
                # {t:'speaker', key, off:true} arrete l'orateur ; {t:'speaker', off:true} sans cle, par l'orateur lui-meme ; le salon recoit {t:'speaker', id} (0 : personne) ;
                # erreurs {t:'speakererr', why} : off (--no-voice), key, rate, gone, nospeaker ; la cle n'est jamais journalisee ;
                # 1.13.19 : {t:'speaker', key, mute:true|false} coupe ou rend les micros du public (il faut un orateur) ; le salon recoit {t:'speaker', id, mute:true} (mute absent = libres)
                # 1.15.38 : le DJ peut aussi couper les micros sans etre orateur : la cle du salon suffit, l'orateur peut etre 0
                if OPTS.no_voice:
                    await send_safe(ws, json.dumps({"t": "speakererr", "why": "off"}))
                    continue
                if isinstance(m.get("mute"), bool) and DJS.get(room) == pid and m.get("key") is None:      # 1.15.39 : le DJ designe coupe / rend les micros sans cle
                    if m["mute"]:
                        MUTED[room] = True
                    else:
                        MUTED.pop(room, None)
                    await speaker_set(room, SPEAKERS.get(room, 0))
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.mute") if m["mute"] else _tr("py.presence.speaker.unmute"))
                    continue
                to, key = m.get("to"), m.get("key")
                if m.get("off") is True and key is None and SPEAKERS.get(room) == pid:
                    await speaker_set(room, 0)
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.off"))
                    continue
                if not isinstance(key, str) or isinstance(to, bool) or not (to is None or isinstance(to, int)):
                    continue
                why = vkey_check(peer.ip, room, key, m.get("cr"))
                if why == "rate":
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.rate"))
                elif why:
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.badkey"))
                if why:
                    await send_safe(ws, json.dumps({"t": "speakererr", "why": why}))
                    continue
                if m.get("off") is True:
                    await speaker_set(room, 0)
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.off"))
                    continue
                if isinstance(m.get("mute"), bool):      # 1.13.19 : micros du public coupes ou rendus ; 1.15.38 : la cle suffit, pas besoin d'orateur (DJ)
                    orateur = SPEAKERS.get(room, 0)
                    if m["mute"] and not orateur and not DJS.get(room):      # 1.15.40 : ni orateur ni DJ : le muet ne tiendrait pas (la page l'ignore), on le dit
                        await send_safe(ws, json.dumps({"t": "speakererr", "why": "nospeaker"}))
                        continue
                    if m["mute"]:
                        MUTED[room] = True
                    else:
                        MUTED.pop(room, None)
                    await speaker_set(room, orateur)
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.mute") if m["mute"] else _tr("py.presence.speaker.unmute"))
                    continue
                dest = peer if to is None else ROOMS.get(room, {}).get(to)
                if dest is None or dest.spectator:
                    await send_safe(ws, json.dumps({"t": "speakererr", "why": "gone"}))
                    continue
                await speaker_set(room, dest.id)
                log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.on", dest.who()))
            elif t == "dj":
                # 1.15.39 : designation DJ comme l'orateur {t:'dj', key, to?:id} : avec la cle du salon, le DJ est le visiteur to, ou soi-meme sans to (par defaut le createur) ;
                # {t:'dj', key, off:true} arrete le DJ ; {t:'dj', off:true} sans cle, par le DJ lui-meme (Fin DJ) ; le salon recoit {t:'dj', id} (0 : personne) ;
                # erreurs {t:'djerr', why} : key, rate, gone ; la cle n'est jamais journalisee ; pas besoin de voix (marche en http).
                if m.get("off") is True and m.get("key") is None and DJS.get(room) == pid:
                    await dj_set(room, 0)
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.off"))
                    continue
                to, key = m.get("to"), m.get("key")
                if not isinstance(key, str) or isinstance(to, bool) or not (to is None or isinstance(to, int)):
                    continue
                why = vkey_check(peer.ip, room, key, m.get("cr"))
                if why == "rate":
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.rate"))
                elif why:
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.badkey"))
                if why:
                    await send_safe(ws, json.dumps({"t": "djerr", "why": why}))
                    continue
                if m.get("off") is True:
                    await dj_set(room, 0)
                    log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.off"))
                    continue
                dest = peer if to is None else ROOMS.get(room, {}).get(to)
                if dest is None or dest.spectator:
                    await send_safe(ws, json.dumps({"t": "djerr", "why": "gone"}))
                    continue
                await dj_set(room, dest.id)
                log(_tr("py.presence.ev.speaker"), room, peer.who(), _tr("py.presence.speaker.on", dest.who()))
            elif t == "djdemo":
                await demo_request(peer, room, m)      # 1.17.35
            elif t == "history":
                # v37 : page plus ancienne de l'historique du salon : {t:'history', before: n, n: 50} -> {t:'history', msgs:[...], more:bool}
                now = time.monotonic()
                if now - peer.hist_t < 0.2:
                    continue
                peer.hist_t = now
                before, cnt = m.get("before"), m.get("n")
                if isinstance(before, bool) or not isinstance(before, (int, float)) or isinstance(cnt, bool) or not isinstance(cnt, (int, float)):
                    continue
                cnt = max(1, min(100, int(cnt)))
                older = [e for e in HISTORY.get(room, ()) if e["n"] < before]
                await send_safe(ws, json.dumps({"t": "history", "msgs": older[-cnt:], "more": len(older) > cnt}, separators=(",", ":")))
            elif t == "name":
                now = time.monotonic()
                if now - peer.name_t < 2.0:      # 1.10.28 : un changement de pseudo toutes les 2 s au plus (chaque pseudo nouveau reecrit le registre)
                    continue
                peer.name_t = now
                old = peer.name
                peer.name, _ = REG.resolve(peer.uidh, m.get("name"), persistent=not peer.uidh.startswith("anon-"))
                await send_safe(ws, json.dumps({"t": "you", "name": peer.name}))      # 1.17.7 : toujours une reponse, meme si le nom ne change pas (pseudo refuse une seconde fois)
                if peer.name != old:
                    await broadcast(room, {"t": "name", "id": pid, "name": peer.name}, exclude=peer)
                    log(_tr("py.presence.ev.name"), room, peer.who(), _tr("py.presence.old_name", old))
            elif t == "zone":
                now = time.monotonic()
                if now - peer.zone_t < 0.5:
                    continue
                peer.zone_t = now
                log(_tr("py.presence.zone"), room, peer.who(), f"{clean_text(m.get('type'), 12)} « {clean_text(m.get('label') or m.get('id'), 60)} »")
            elif t == "radio":      # 1.10.34 : titre du morceau d'une zone radio (adresses de --radios seulement)
                now = time.monotonic()
                if now - peer.radio_t < 1:
                    continue
                peer.radio_t = now
                await radio_ask(peer, str(m.get("url") or "").strip()[:600])
            elif t == "live":      # 1.13.21 : flux de la zone radio ou se trouve le visiteur (micro coupe pendant un DJ en direct, flux de --live seulement)
                now = time.monotonic()
                if peer.spectator or now - peer.live_t < 1 or not isinstance(m.get("urls"), list):
                    continue
                peer.live_t = now
                await live_ask(peer, [u.strip()[:600] for u in m["urls"][:8] if isinstance(u, str)])
    except (websockets.ConnectionClosed, asyncio.TimeoutError, ValueError):
        pass
    finally:
        if peer is not None and peer.glb_task:
            peer.glb_task.cancel()      # 1.16.71
        if peer is not None and room in ROOMS:
            radio_leave(peer)
            live_leave(peer)      # 1.13.21
            ROOMS[room].pop(peer.id, None)
            await hold_free(peer)
            for k in [k for k, u in OBJ_UP.items() if u["pid"] == peer.id]:      # 1.15.246 : envoi d'import interrompu : abandonne
                OBJ_UP.pop(k, None)
            await speaker_clear(room, peer.id)      # 1.13.14 : l'orateur part : plus d'orateur
            await dj_clear(room, peer.id)      # 1.15.39 : le DJ part : plus de DJ
            await vers_quit(peer, room)      # 1.16.94
            await pose_quit(peer, room)      # 1.17.13
            if not peer.spectator and not peer.idle:      # 1.10.37 : un muet a deja ete annonce parti
                await broadcast(room, {"t": "leave", "id": peer.id})
            dur = int(time.monotonic() - peer.t0)
            log(_tr("py.presence.deconnexion"), room, peer.who(), _tr("py.presence.duree_0_min_1_02d_s", dur // 60, dur % 60))
            if not peer.guide:
                visit_write(peer)
            if not any(not p.guide for p in ROOMS.get(room, {}).values()):      # 1.16.96 : plus personne d'autre : le guide s'en va aussi
                for g in guides(room):
                    asyncio.ensure_future(g.ws.close())
                if not ROOMS.get(room):      # 1.10.35 : deux deconnexions en meme temps (arret du serveur) : l'autre finally a pu supprimer le salon pendant le broadcast
                    ROOMS.pop(room, None)
                LSET.pop(room, None)       # 1.17.23 : salon vide : les projecteurs reprennent les reglages du createur
                LIGHT.pop(room, None)      # 1.15.34 : salon vide : les projecteurs eteints sont oublies (defaut allume au prochain salon)
                if room in OPTS.dj_demo:      # 1.17.35 : ecran et musique aussi
                    DEMO_T.pop(room, None)
                    SYNC.pop(room, None)
                RADIOCUT.pop(room, None)   # 1.15.36 : salon vide : les radios coupees sont oubliees (defaut joue au prochain salon)
                OBJ_HOLD.pop(room, None)
                DOORS.pop(room, None)      # 1.15.272
                objs_purge(room)      # 1.15.255 : salon vide : les modifications non gardees par le createur sont oubliees
                if not OPTS.history_file:
                    HISTORY.pop(room, None)
        if counted and PER_IP.get(ipk):
            PER_IP[ipk] -= 1
            if PER_IP[ipk] <= 0:
                del PER_IP[ipk]


# ----------------------------------------------------------------- 1.16.71 : avatars personnels (GLB d'un visiteur, montre aux autres le temps de sa visite, jamais ecrit sur le disque)
def glb_public(g):
    return {"h": g["h"], "size": g["size"], "tour": g["tour"]}


async def avatar_off(peer, room):
    peer.glbup = None
    if peer.glb:
        peer.glb = None
        if not peer.spectator and not peer.idle:
            await broadcast(room, {"t": "avglb", "id": peer.id}, exclude=peer)


async def avatar_chunk(peer, room, m):
    """{t:'avup', tour, size, i, n, d (base64)} : un morceau de l'avatar de ce visiteur ; complet : les autres recoivent {t:'avglb', id, glb: {h, size, tour}}"""
    i, n, size, tour, d = m.get("i"), m.get("n"), m.get("size"), m.get("tour"), m.get("d")
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (i, n, size, tour)) or not isinstance(d, str) or len(d) > 60000 or not 0 <= tour <= 3:
        return
    if size <= 0 or not 0 <= i < n <= size // OBJ_CHUNK + 2:
        return
    if i == 0:
        peer.glbup = None
        now = time.monotonic()
        if now - peer.glb_t < 0.5:
            return
        peer.glb_t = now
        autres = {p.glb["h"]: p.glb["size"] for p in all_peers() if p.glb and p is not peer}
        envois = sum(p.glbup["size"] for p in all_peers() if p.glbup and p is not peer)
        why = "size" if size > int(OPTS.avatar_max_mb * 1048576) else "full" if sum(autres.values()) + envois + size > AV_TOTAL else ""
        if why:
            await avatar_off(peer, room)      # l'ancien avatar ne reste pas a la place du nouveau
            await send_safe(peer.ws, json.dumps({"t": "averr", "why": why, "max": OPTS.avatar_max_mb}))
            return
        peer.glbup = {"n": n, "size": size, "tour": tour, "got": [], "have": 0}
    u = peer.glbup
    if u is None or u["n"] != n or u["size"] != size or i != len(u["got"]):
        return
    try:
        raw = base64.b64decode(d, validate=True)
    except (ValueError, TypeError):
        raw = b""
    u["have"] += len(raw)
    if not raw or u["have"] > size:
        peer.glbup = None
        return
    u["got"].append(raw)
    if len(u["got"]) < n:
        return
    peer.glbup = None
    data = b"".join(u["got"])
    if len(data) != size or data[:4] != b"glTF":
        await avatar_off(peer, room)
        await send_safe(peer.ws, json.dumps({"t": "averr", "why": "bad"}))
        return
    h = hashlib.sha1(data).hexdigest()[:16]
    for p in all_peers():      # le meme fichier chez deux visiteurs : une seule copie en memoire
        if p.glb and p.glb["h"] == h:
            data = p.glb["data"]
            break
    peer.glb = {"h": h, "size": size, "tour": tour, "data": data}
    log(_tr("py.presence.ev.avatar"), room, peer.who(), _tr("py.presence.avatar.size", round(size / 1048576, 1)))
    await send_safe(peer.ws, json.dumps({"t": "avok", "h": h}))
    if not peer.spectator and not peer.idle:
        await broadcast(room, {"t": "avglb", "id": peer.id, "glb": glb_public(peer.glb)}, exclude=peer)


async def avatar_send(ws, src, g):
    """expedie un avatar, en tache de fond : la page qui le recoit continue d'etre ecoutee"""
    n = max(1, -(-g["size"] // AV_CHUNK))
    try:
        for i in range(n):
            d = base64.b64encode(g["data"][i * AV_CHUNK:(i + 1) * AV_CHUNK]).decode("ascii")
            await ws.send(json.dumps({"t": "avdata", "id": src, "h": g["h"], "i": i, "n": n, "d": d}, separators=(",", ":")))
            await asyncio.sleep(0.002)
    except Exception:
        pass      # la page est partie


async def import_chunk(peer, room, ok, m):
    """un morceau de GLB importe ; le fichier est ecrit quand tous les morceaux sont la, puis les autres visiteurs sont prevenus"""
    ref = objs_clean_ref(m)
    dj = DJS.get(room) == peer.id and isinstance(m.get("size"), int) and m["size"] <= 200000      # 1.16.79 : l'orbe de danse du DJ
    if ref is None or not OPTS.objects_dir or not (dj or (may_edit(peer, room) and (peer.creator or not ROOM_NOIMP.get(room)))):      # 1.15.280 : tout visiteur importe, sauf noImport ou noEdit
        return
    mx = int(OPTS.import_max_mb * 1048576)
    i, n, size, d, name = m.get("i"), m.get("n"), m.get("size"), m.get("d"), clean_text(m.get("name"), 60)
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (i, n, size)) or not isinstance(d, str) or len(d) > 60000:
        return
    if not (0 < size <= mx) or not (0 <= i < n <= size // OBJ_CHUNK + 2):
        return
    objs_load(ok)
    key = (ok, ref)
    if i == 0:
        im = OBJ_IMP[ok]
        if m.get("z") is True and ref in im:      # 1.17.13 : deja la (un autre a pose le meme fichier) : son contenu ne change pas
            return
        if (ref not in im and len(im) >= OPTS.import_max_count) or sum(e["size"] for k in vkeys(room) for r, e in OBJ_IMP.get(k, {}).items() if "room" not in e and (k, r) != key) + size > int(OPTS.import_room_mb * 1048576):
            await send_safe(peer.ws, json.dumps({"t": "imperr", "ref": ref, "why": "full"}))
            return
        OBJ_UP[key] = {"n": n, "got": {}, "size": size, "pid": peer.id, "name": name, "have": 0, "z": m.get("z") is True and ok == room}
    u = OBJ_UP.get(key)
    if u is None or u["pid"] != peer.id or u["n"] != n or u["size"] != size:
        return
    try:
        raw = base64.b64decode(d, validate=True)
    except (ValueError, TypeError):
        OBJ_UP.pop(key, None)
        return
    if i in u["got"]:
        return
    u["got"][i] = raw
    u["have"] += len(raw)
    if u["have"] > size:
        OBJ_UP.pop(key, None)
        return
    if len(u["got"]) < n:
        return
    OBJ_UP.pop(key, None)
    data = b"".join(u["got"][k] for k in range(n))
    if len(data) != size or data[:4] != b"glTF":
        await send_safe(peer.ws, json.dumps({"t": "imperr", "ref": ref, "why": "bad"}))
        return
    ident = hashlib.sha1((ok + "\0" + ref).encode("utf-8")).hexdigest()[:12]
    try:
        os.makedirs(OPTS.objects_dir, exist_ok=True)
        with open(objs_path(ok, ident, u["name"]), "wb") as f:
            f.write(data)
    except OSError as e:
        LOG.warning(_tr("py.presence.objs.write", room, e))
        return
    OBJ_IMP[ok][ref] = {"name": u["name"], "size": size, "id": ident}
    if u["z"]:      # 1.17.13 : pose par une sauvegarde : part avec lui
        OBJ_POSE.setdefault(room, {})[ref] = {peer.uidh: peer.id}
    await keep_auto(ok, peer, ref)
    objs_touch(ok)
    await obj_cast([ok], {"t": "objimp", "id": peer.id, "ref": ref, "name": u["name"], "size": size, **({"z": True} if u["z"] else {})}, exclude=peer)


async def import_send(peer, room, ref):
    objs_load(room)
    e = OBJ_IMP.get(room, {}).get(ref)
    if not e:
        return
    try:
        with open(imp_path(room, e), "rb") as f:
            data = f.read()
    except OSError:
        return
    n = max(1, -(-len(data) // OBJ_CHUNK))
    for i in range(n):
        d = base64.b64encode(data[i * OBJ_CHUNK:(i + 1) * OBJ_CHUNK]).decode("ascii")
        await peer.ws.send(json.dumps({"t": "impdata", "ref": ref, "name": e["name"], "size": len(data), "i": i, "n": n, "d": d}, separators=(",", ":")))


async def flush_loop():
    n = 0
    while True:
        await asyncio.sleep(20)
        REG.save()
        n += 1
        if n % 1080 == 0:     # v48 : toutes les 6 h
            try:
                visits_purge()
            except OSError:
                pass


async def main():
    global OPTS, REG
    ap = argparse.ArgumentParser(description=_tr("py.presence.serveur_de_presence_glb2html_websocket", VERSION), add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"presence_server {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("--host", default="0.0.0.0", help=_tr("py.presence.help.host"))
    ap.add_argument("--port", type=int, default=8765, help=_tr("py.presence.help.port"))
    ap.add_argument("--max-per-room", type=int, default=50, help=_tr("py.presence.promeneurs_max_par_salon"))
    ap.add_argument("--max-spectators", type=int, default=100, help=_tr("py.presence.spectateurs_vue_globale_max_tous_salons"))
    ap.add_argument("--max-total", type=int, default=500, help=_tr("py.presence.help.maxtotal"))
    ap.add_argument("--max-per-ip", type=int, default=10, help=_tr("py.presence.connexions_simultanees_par_adresse_ip"))
    ap.add_argument("--max-chat", type=int, default=500, help=_tr("py.presence.longueur_max_d_un_message_de"))
    ap.add_argument("--chat-gap", type=float, default=0.7, help=_tr("py.presence.delai_mini_entre_deux_messages_d"))
    ap.add_argument("--chat-burst", type=int, default=5, help=_tr("py.presence.messages_max_par_fenetre_de_10"))
    ap.add_argument("--history", type=int, default=200, help=_tr("py.presence.derniers_messages_rejoues_aux_nouveaux_arriv"))
    ap.add_argument("--objects-dir", default="presence_objets", metavar="DIR", help=_tr("py.presence.help.objects_dir"))      # 1.15.246
    ap.add_argument("--import-room-mb", type=float, default=2048.0, metavar="MB", help=_tr("py.presence.help.import_room_mb"))
    ap.add_argument("--import-max-count", type=int, default=500, metavar="N", help=_tr("py.presence.help.import_max_count"))
    ap.add_argument("--import-max-mb", type=float, default=50.0, metavar="MB", help=_tr("py.presence.help.import_max_mb"))
    ap.add_argument("--avatar-max-mb", type=float, default=20.0, metavar="MB", help=_tr("py.presence.help.avatar_max_mb"))      # 1.16.71
    ap.add_argument("--no-dm", action="store_true", help=_tr("py.presence.help.no_dm"))
    ap.add_argument("--no-voice", action="store_true", help=_tr("py.presence.help.no_voice"))
    ap.add_argument("--no-mod", action="store_true", help=_tr("py.presence.help.no_mod"))      # 1.13.24
    ap.add_argument("--ice", action="append", metavar="stun:ADRESSE:PORT", help=_tr("py.presence.help.ice"))
    ap.add_argument("--identities", default="presence_identities.json", help=_tr("py.presence.registre_des_noms_reserves_vide_en"))
    ap.add_argument("--name-ttl-days", type=int, default=365, help=_tr("py.presence.un_nom_non_utilise_depuis_ce"))
    ap.add_argument("--max-names", type=int, default=10000, help=_tr("py.presence.help.max_names"))
    ap.add_argument("--idle-walk", type=float, default=3.0, metavar="MIN", help=_tr("py.presence.help.idle_walk"))
    ap.add_argument("--reserved", default="", help=_tr("py.presence.noms_interdits_a_la_reservation_separes"))
    ap.add_argument("--log", help=_tr("py.presence.fichier_de_journal_tourne_chaque_nuit"))
    ap.add_argument("--history-file", default="", metavar="FILE", help=_tr("py.presence.history_file"))
    ap.add_argument("--history-days", type=int, default=30, metavar="N", help=_tr("py.presence.history_days"))
    ap.add_argument("--log-days", type=int, default=30, help=_tr("py.presence.jours_de_journal_conserves"))
    ap.add_argument("--log-ip", choices=("hash", "raw", "none"), default="hash", help=_tr("py.presence.adresses_ip_dans_le_journal_masquees"))
    ap.add_argument("--proxy-header", help=_tr("py.presence.derriere_un_reverse_proxy_en_tete"))
    ap.add_argument("--bans", default="presence_bans.json", help=_tr("py.presence.fichier_des_bannissements_chemin_relatif_dos"))
    ap.add_argument("--origins", help=_tr("py.presence.origines_autorisees_separees_par_des_virgule"))
    ap.add_argument("--visits", default="", metavar="FILE", help=_tr("py.presence.help.visits"))
    ap.add_argument("--visits-days", type=int, default=365, metavar="N", help=_tr("py.presence.help.visits_days"))
    ap.add_argument("--visits-names", action="store_true", help=_tr("py.presence.help.visits_names"))
    ap.add_argument("--map-names-key", metavar="SECRET", help=_tr("py.presence.help.map_names_key"))
    ap.add_argument("--map-names", action="store_true", help=_tr("py.presence.help.map_names"))   # ancienne option (1.3.1) : sans effet, un avertissement le dit
    ap.add_argument("--visits-keys", default="presence_visits_keys.json", metavar="FILE", help=_tr("py.presence.help.visits_keys"))
    ap.add_argument("--visits-keys-note", default="", metavar="FILE", help=_tr("py.presence.help.visits_keys_note"))
    ap.add_argument("--dj-demo", default="", metavar="SALON", help=_tr("py.presence.help.dj_demo"))   # 1.17.35
    ap.add_argument("--no-trust-creator", action="store_true", help=_tr("py.presence.help.no_trust_creator"))   # 1.15.242
    ap.add_argument("--creators", default="", metavar="FILE", help=_tr("py.presence.help.creators"))
    ap.add_argument("--radios", default="", metavar="FILE", help=_tr("py.presence.help.radios"))
    ap.add_argument("--radios-every", type=int, default=30, metavar="N", help=_tr("py.presence.help.radios_every"))
    ap.add_argument("--live", default="", metavar="FILE", help=_tr("py.presence.help.live"))
    ap.add_argument("--live-every", type=int, default=10, metavar="N", help=_tr("py.presence.help.live_every"))
    ap.add_argument("--guide-key", metavar="SECRET", help=_tr("py.presence.help.guide_key"))      # 1.16.96
    ap.add_argument("--guide-name", default="Orbia", metavar="NAME", help=_tr("py.presence.help.guide_name"))
    ap.add_argument("--cert", help=_tr("py.presence.certificat_tls_wss"))
    ap.add_argument("--key", help=_tr("py.presence.cle_privee_tls"))
    OPTS = ap.parse_args()
    if OPTS.map_names_key is not None and len(OPTS.map_names_key) < MAP_KEY_MIN:
        ap.error(_tr("py.presence.map_key_short", MAP_KEY_MIN))
    if OPTS.guide_key is not None and len(OPTS.guide_key) < MAP_KEY_MIN:
        ap.error(_tr("py.presence.guide_key_short", MAP_KEY_MIN))
    OPTS.guide_name = clean_name(OPTS.guide_name, "Orbia")
    if OPTS.guide_key:
        GUIDE_NOMS.update(norm_name(OPTS.guide_name + x) for x in ("", "IA", "AI", "KI"))
        GUIDE_NOMS.discard("")
    OPTS.ice = [u.strip() for u in (OPTS.ice or []) if u.strip()]      # 1.13.14 : serveurs STUN envoyes aux pages (aucun par defaut)
    if len(OPTS.ice) > 4 or not all(re.fullmatch(r"stuns?:[A-Za-z0-9.:\[\]-]{1,200}", u) for u in OPTS.ice):
        ap.error(_tr("py.presence.ice_bad"))
    try:
        sys.stdout.reconfigure(line_buffering=True, errors="replace")
    except (AttributeError, ValueError):
        pass
    OPTS.log = here(OPTS.log)
    OPTS.identities = here(OPTS.identities)
    OPTS.bans = here(OPTS.bans)
    OPTS.history_file = here(OPTS.history_file) if OPTS.history_file else ""
    OPTS.visits = here(OPTS.visits) if OPTS.visits else ""
    OPTS.visits_keys = here(OPTS.visits_keys) if OPTS.visits_keys else ""
    OPTS.visits_keys_note = here(OPTS.visits_keys_note) if OPTS.visits_keys_note else ""
    OPTS.creators = here(OPTS.creators) if OPTS.creators else ""
    OPTS.objects_dir = here(OPTS.objects_dir) if OPTS.objects_dir else ""
    OPTS.avatar_max_mb = min(100.0, max(0.0, OPTS.avatar_max_mb)) if math.isfinite(OPTS.avatar_max_mb) else 20.0
    OPTS.import_max_mb = min(50.0, max(0.1, OPTS.import_max_mb)) if math.isfinite(OPTS.import_max_mb) else 50.0
    OPTS.import_room_mb = max(1.0, OPTS.import_room_mb) if math.isfinite(OPTS.import_room_mb) else 2048.0
    OPTS.import_max_count = max(1, OPTS.import_max_count)
    OPTS.radios = here(OPTS.radios) if OPTS.radios else ""
    OPTS.radios_every = max(5, OPTS.radios_every)
    OPTS.live = here(OPTS.live) if OPTS.live else ""
    OPTS.live_every = max(5, OPTS.live_every)
    OPTS.dj_demo = {clean_room(r) for r in OPTS.dj_demo.split(",") if r.strip()}
    OPTS.idle_walk = max(0.0, OPTS.idle_walk) if math.isfinite(OPTS.idle_walk) else 3.0
    REG = Registry(OPTS.identities or None, OPTS.name_ttl_days, [x for x in OPTS.reserved.split(",")], OPTS.max_names)
    setup_log()
    bans_load()
    hist_load()
    vkeys_load()
    creators_reload(force=True)
    radios_reload(force=True)
    live_reload(force=True)
    if OPTS.visits:
        try:
            visits_purge()
        except OSError:
            pass
    ctx = None
    if OPTS.cert:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(OPTS.cert, OPTS.key)
    origins = [o.strip() for o in OPTS.origins.split(",")] if OPTS.origins else None
    vers_menage()      # 1.16.94
    flusher = asyncio.create_task(flush_loop())
    console = asyncio.create_task(console_loop())
    demo = asyncio.create_task(demo_loop()) if OPTS.dj_demo else None   # noqa: F841
    idler = asyncio.create_task(idle_loop()) if OPTS.idle_walk > 0 else None
    stop = asyncio.Event()
    try:
        asyncio.get_running_loop().add_signal_handler(signal.SIGTERM, stop.set)
    except (NotImplementedError, AttributeError, RuntimeError):
        pass
    try:
        async with websockets.serve(handler, OPTS.host, OPTS.port, max_size=65536, origins=origins, ssl=ctx):
            scheme = "wss" if ctx else "ws"
            LOG.info(_tr("py.presence.serveur_presence_server_0_ecoute_sur", version_tag(), OPTS.host, OPTS.port))
            if OPTS.host in ("0.0.0.0", "::", ""):
                ip = lan_ip()
                LOG.info(_tr("py.presence.serveur_adresses_a_donner_a_presence", scheme, OPTS.port) + (_tr("py.presence.0_1_2_autres_appareils_du", scheme, ip, OPTS.port) if ip else ""))
                LOG.info(_tr("py.presence.serveur_n_utilise_jamais_0_0"))
                LOG.info(_tr("py.presence.star_hint", scheme, OPTS.port))     # v51 : « * » = le même nom que la page
            else:
                LOG.info(_tr("py.presence.serveur_adresse_a_donner_a_presence", scheme, OPTS.host, OPTS.port))
            LOG.info(_tr("py.presence.serveur_journal_0_registre_des_noms", OPTS.log or '(aucun : option --log)', OPTS.identities or '(en mémoire)'))
            if OPTS.visits:
                LOG.info(_tr("py.presence.visits_on", OPTS.visits, OPTS.visits_days, _tr("py.presence.visits.yes") if OPTS.visits_names else _tr("py.presence.visits.no")))
            LOG.info(_tr("py.presence.radios_on", len(RADIOS_OK), OPTS.radios, OPTS.radios_every) if OPTS.radios else _tr("py.presence.radios_off"))
            LOG.info(_tr("py.presence.live_on", len(LIVE_OK), OPTS.live, OPTS.live_every) if OPTS.live else _tr("py.presence.live_off"))
            LOG.info(_tr("py.presence.idle_on", OPTS.idle_walk) if OPTS.idle_walk > 0 else _tr("py.presence.idle_off"))
            if OPTS.dj_demo:
                LOG.info(_tr("py.presence.demo_on", ", ".join(sorted(OPTS.dj_demo))))
            if OPTS.guide_key:
                LOG.info(_tr("py.presence.guide_on", OPTS.guide_name))
            if OPTS.map_names_key:
                LOG.info(_tr("py.presence.map_names_on"))
            if OPTS.map_names:
                LOG.warning(_tr("py.presence.map_names_old"))
            if OPTS.creators:
                LOG.info(_tr("py.presence.cr.on", OPTS.creators, len(CREATORS or ())))
            print(_tr("py.presence.moderation_tape_aide_pour_la_liste"))
            await stop.wait()
    finally:
        flusher.cancel()
        console.cancel()
        objs_flush()
        if idler:
            idler.cancel()
        REG.save()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
