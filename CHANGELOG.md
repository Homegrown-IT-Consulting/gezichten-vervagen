# Changelog

Format: one block per version, newest first. `build.py` reads the newest released block for the
download page and uses its date as the (reproducible) timestamp of the release ZIP.
Changes for the next release are collected under `## Unreleased` (with `### nl`, `### en`, `### de`);
the Release workflow turns that block into `## X.Y.Z — YYYY-MM-DD` (see docs/RELEASING.md).

## Unreleased

### nl
- Versienummer en uitgiftedatum staan nu onderaan de tool en op de startpagina.
- Onderaan de tool en op de startpagina: "Een tool van Homegrown IT Consulting", de licentie (EUPL-1.2, met een uitklapbare korte uitleg in de tool) en een link naar de lijst met wijzigingen.
- De startpagina toont de lijst met wijzigingen per versie (NL/EN/DE).
- De kop van de tool toont nu alleen het icoon en de naam; de voet is vereenvoudigd tot drie vaste regels (maker, versie met Changelog, licentie) met "Over deze tool" en de backend op een tweede rij.
- Browservereisten verduidelijkt: Chrome, Edge of Brave aanbevolen; Firefox zou moeten werken; Safari nog niet getest.

### en
- The version number and release date now appear at the bottom of the tool and on the home page.
- At the bottom of the tool and on the home page: "A tool by Homegrown IT Consulting", the licence (EUPL-1.2, with a short explanation dialog in the tool) and a link to the list of changes.
- The home page shows the changes per version (NL/EN/DE).
- The tool header now shows only the icon and name; the footer is simplified to three standard lines (maker, version with Changelog, licence) with "About this tool" and the backend on a second row.
- Browser requirements clarified: Chrome, Edge or Brave recommended; Firefox should work; Safari not tested yet.

### de
- Versionsnummer und Veröffentlichungsdatum stehen jetzt unten im Tool und auf der Startseite.
- Unten im Tool und auf der Startseite: „Ein Tool von Homegrown IT Consulting“, die Lizenz (EUPL-1.2, im Tool mit einem kurzen Erklärdialog) und ein Link zur Änderungsliste.
- Die Startseite zeigt die Änderungen pro Version (NL/EN/DE).
- Die Kopfzeile des Tools zeigt jetzt nur Icon und Name; die Fußzeile ist auf drei Standardzeilen (Hersteller, Version mit Changelog, Lizenz) vereinfacht, „Über dieses Tool“ und das Backend stehen in einer zweiten Zeile.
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
