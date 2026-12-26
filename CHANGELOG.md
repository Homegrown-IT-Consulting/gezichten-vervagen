# Changelog

Format: one block per version, newest first. `build.py` reads the newest released block for the
download page and uses its date as the (reproducible) timestamp of the release ZIP.
Changes for the next release are collected under `## Unreleased` (with `### nl`, `### en`, `### de`);
the Release workflow turns that block into `## X.Y.Z — YYYY-MM-DD` (see docs/RELEASING.md).

## 0.3.0 — 2026-12-26

### nl
- Privacyfix: bij een PNG- of WebP-afbeelding met doorzichtige delen kon in die delen een eerder geladen foto van dezelfde grootte verschijnen, ook in het geëxporteerde bestand. Doorzichtige delen worden nu wit. Heb je zulke afbeeldingen geëxporteerd, controleer die bestanden dan en exporteer ze opnieuw.
- Ongedaan maken (knop of Ctrl/Cmd+Z) voor het vervagen, verwijderen en tekenen van kaders en voor "Alles vervagen"/"Niets vervagen".
- Een foto kan uit de set worden verwijderd; de beeldgegevens worden vrijgegeven.
- "Opnieuw zoeken" per foto en voor alle foto's, met andere grondigheid of gevoeligheid. Handmatige kaders, vervaagde gezichten en je keuzes blijven behouden.
- Een beschadigd sessiebestand kan geen gezicht meer zichtbaar laten dat als vervaagd telt: ongeldige gegevens worden gemeld, de foto wordt opnieuw doorzocht en bij het exporteren om controle gevraagd. Kan een gezicht niet worden vervaagd, dan stopt de export met een melding.
- Het exportscherm waarschuwt nu voor foto's waarop geen gezichten zijn gevonden en voor zichtbare twijfelgevallen. Een klik opent die foto's. Heb je niet aangevinkt dat je ze hebt gecontroleerd, dan vraagt de tool eerst om bevestiging; exporteren blijft altijd mogelijk.

### en
- Privacy fix: with a PNG or WebP image that has transparent parts, an earlier photo of the same size could show up in those parts, also in the exported file. Transparent parts are now white. If you exported such images, check those files and export them again.
- Undo (button or Ctrl/Cmd+Z) for blurring, removing and drawing boxes and for "Blur all"/"Blur none".
- A photo can be removed from the set; its image data is released.
- "Search again" for one photo or all photos, with another thoroughness or sensitivity. Hand-drawn boxes, blurred faces and your choices are kept.
- A damaged session file can no longer leave a face visible that counts as blurred: invalid data is reported, the photo is searched again and the export asks you to check it. If a face cannot be blurred, the export stops with a message.
- The export screen now warns about photos in which no faces were found and about uncertain faces that are still visible. A click opens those photos. If you have not ticked that you checked them, the tool asks for confirmation first; you can always export.

### de
- Datenschutz-Korrektur: Bei PNG- oder WebP-Bildern mit transparenten Bereichen konnte dort ein zuvor geladenes Foto gleicher Größe erscheinen, auch in der exportierten Datei. Transparente Bereiche sind jetzt weiß. Falls Sie solche Bilder exportiert haben, prüfen Sie diese Dateien und exportieren Sie sie erneut.
- Rückgängig (Schaltfläche oder Strg/Cmd+Z) für das Verpixeln, Löschen und Aufziehen von Rahmen und für „Alle verpixeln“/„Keine verpixeln“.
- Ein Foto kann aus dem Satz entfernt werden; die Bilddaten werden freigegeben.
- „Neu suchen“ pro Foto oder für alle Fotos, mit anderer Gründlichkeit oder Empfindlichkeit. Manuelle Rahmen, verpixelte Gesichter und Ihre Auswahl bleiben erhalten.
- Eine beschädigte Sitzungsdatei kann kein Gesicht mehr sichtbar lassen, das als verpixelt zählt: Ungültige Daten werden gemeldet, das Foto wird neu durchsucht und beim Export zur Prüfung vorgelegt. Lässt sich ein Gesicht nicht verpixeln, bricht der Export mit einer Meldung ab.
- Der Exportbildschirm warnt jetzt vor Fotos, auf denen keine Gesichter gefunden wurden, und vor unsicheren Gesichtern, die noch sichtbar sind. Ein Klick öffnet diese Fotos. Ist nicht angehakt, dass Sie sie geprüft haben, fragt das Tool vorher nach; exportieren können Sie immer.

## 0.2.2 — 2026-12-13

### nl
- De tool past nu op smalle schermen (telefoon): de bovenbalk met stappen, taalkeuze en installatieknop loopt niet meer buiten het scherm, dus geen zijwaarts scrollen meer.

### en
- The tool now fits narrow screens (phones): the top bar with steps, language switch and install button no longer runs off the screen, so there is no sideways scrolling.

### de
- Das Tool passt jetzt auf schmale Bildschirme (Smartphones): Die obere Leiste mit Schritten, Sprachumschalter und Installationsschaltfläche läuft nicht mehr über den Bildschirm hinaus, ein seitliches Scrollen entfällt.

## 0.2.1 — 2026-12-12

### nl
- Onderaan de tool en op de startpagina staan nu het versienummer, de uitgiftedatum, de maker (Homegrown IT Consulting) en de licentie (EUPL-1.2, met een korte uitleg).
- De startpagina toont de wijzigingen per versie (NL/EN/DE); de tool linkt ernaar.
- Opgeruimde kop en voet in de tool: alleen icoon en naam bovenaan, drie vaste regels onderaan.
- Browservereisten verduidelijkt: Chrome, Edge of Brave aanbevolen; Firefox zou moeten werken; Safari nog niet getest.

### en
- The version number, release date, maker (Homegrown IT Consulting) and licence (EUPL-1.2, with a short explanation) now appear at the bottom of the tool and on the home page.
- The home page shows the changes per version (NL/EN/DE); the tool links to it.
- Tidier header and footer in the tool: only icon and name at the top, three standard lines at the bottom.
- Browser requirements clarified: Chrome, Edge or Brave recommended; Firefox should work; Safari not tested yet.

### de
- Unten im Tool und auf der Startseite stehen jetzt Versionsnummer, Veröffentlichungsdatum, Hersteller (Homegrown IT Consulting) und Lizenz (EUPL-1.2, mit kurzer Erklärung).
- Die Startseite zeigt die Änderungen pro Version (NL/EN/DE); das Tool verlinkt darauf.
- Aufgeräumte Kopf- und Fußzeile im Tool: oben nur Symbol und Name, unten drei Standardzeilen.
- Browser-Anforderungen präzisiert: Chrome, Edge oder Brave empfohlen; Firefox sollte funktionieren; Safari noch nicht getestet.

## 0.2.0 — 2026-12-01

### nl
- Lichte weergave: nieuw kleurenschema met betere leesbaarheid.
- Nu ook in het Duits (NL, EN en DE); standaardtaal blijft Nederlands.
- Algemeen inzetbaar: teksten niet langer gericht op schoolfoto's, maar op alle foto's met herkenbare personen (evenementen, vastgoed, zorg, bedrijf, vereniging).
- Emoji-pictogrammen vervangen door vectoriconen; kopbalk past nu ook op smalle schermen.
- Nieuwe naam: Blur Faces (bestand `blur-faces.html`).
- Nieuwe startpagina (NL/EN/DE) met demo, drie manieren om de tool te gebruiken, toepassingen, privacy en controle van je download.
- De tool is en blijft gratis; training en support zijn optioneel.

### en
- Light theme: new colour scheme with better legibility.
- Now also in German (NL, EN and DE); Dutch stays the default language.
- General use: wording no longer aimed at school photos, but at any photos with recognisable people (events, real estate, care, business, clubs).
- Emoji icons replaced by vector icons; the top bar now also fits narrow screens.
- New name: Blur Faces (file `blur-faces.html`).
- New home page (NL/EN/DE) with demo, three ways to use the tool, use cases, privacy and download verification.
- The tool is and stays free; training and support are optional.

### de
- Helles Design: neues Farbschema mit besserer Lesbarkeit.
- Jetzt auch auf Deutsch (NL, EN und DE); Standardsprache bleibt Niederländisch.
- Allgemein einsetzbar: Texte nicht mehr auf Schulfotos ausgerichtet, sondern auf alle Fotos mit erkennbaren Personen (Veranstaltungen, Immobilien, Pflege, Unternehmen, Vereine).
- Emoji-Symbole durch Vektorsymbole ersetzt; die Kopfleiste passt jetzt auch auf schmale Bildschirme.
- Neuer Name: Blur Faces (Datei `blur-faces.html`).
- Neue Startseite (NL/EN/DE) mit Demo, drei Nutzungswegen, Anwendungen, Datenschutz und Download-Prüfung.
- Das Tool ist und bleibt kostenlos; Schulung und Support sind optional.

## 0.1.0 — 2026-11-03

### nl
- Eerste publieke testversie: online gebruiken, installeren als app, of downloaden en meenemen.
- Ingebouwd beveiligingsbeleid: de pagina kan geen gegevens naar een server sturen, ook niet de gedownloade versie.
- Grote exports in Firefox en Safari worden in ZIP-delen van max. 400 MB verdeeld.
- Kaders verwijderen werkt nu ook met touch en met de Delete-toets.
- Melding wanneer je browser niet "Opslaan in map" ondersteunt of geen grafische versnelling heeft.
- Gepubliceerd onder de open source licentie EUPL-1.2.
- Downloads via GitHub Releases, met controleerbare herkomst.

### en
- First public test version: use it online, install it as an app, or download and take it with you.
- Built-in security policy: the page cannot send data to any server, including the downloaded copy.
- Large exports in Firefox and Safari are split into ZIP parts of max. 400 MB.
- Removing boxes now also works with touch and the Delete key.
- Notice when your browser can't "Save to folder" or has no graphics acceleration.
- Published under the open source licence EUPL-1.2.
- Downloads via GitHub Releases, with verifiable build provenance.
