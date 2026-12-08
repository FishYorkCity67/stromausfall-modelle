# Stromausfall – 3D-Modelle

Low-Poly-Modelle für das Browser-Spiel „Stromausfall“ auf Erik Byte: eine deutsche Schule im Dunkeln,
die man mit der Taschenlampe durchsucht. Alle Modelle sind mit Blender-Python (bmesh) von Grund auf
gebaut, ohne fremde oder KI-erzeugte Meshes und ohne Bildtexturen. Die Farbe steckt im Material,
die kleinen Fasen an den Kanten sorgen im Lichtkegel für Glanzkanten.

Für das Spiel reicht eine Datei:

```
https://raw.githubusercontent.com/FishYorkCity67/stromausfall-modelle/main/models.json
```

## Dateien

| Pfad | Inhalt |
|---|---|
| `models.json` | alle Modelle in einer Datei (höchstens 2,5 MB) |
| `models/<id>.json` | jedes Modell einzeln, gleicher Aufbau wie ein Eintrag in `models.json` |
| `glb/<id>.glb` | dieselben Modelle als glTF-Binärdatei zum Ansehen (glTF-üblich mit Y oben) |
| `previews/<id>.png` | Vorschaubilder 512 × 512 (Eevee, Taschenlampen-Licht) |
| `blender/stromausfall_modelle.blend` | Blender-Datei, jedes Modell in einer eigenen Collection mit dem Namen der id |
| `scripts/` | Bau-, Export- und Prüfskripte (siehe unten) |

## Format

### Achsen und Einheiten

- Alle Koordinaten in den JSON-Dateien sind **Blender-Achsen**: X nach rechts, Y nach hinten, **Z nach oben**,
  der Boden ist Z = 0. Das Spiel rechnet selbst um: Spiel (x, y, z) = Blender (x, z, −y).
- 1 Blender-Einheit = 1 m. In `pos` stehen **Millimeter** als ganze Zahlen (1000 = 1 m).

### Ursprung und Ausrichtung (`art`)

| `art` | Ursprung | Ausrichtung |
|---|---|---|
| `frei` | auf dem Boden, in der Mitte der Grundfläche | Vorderseite zeigt nach −Y. Am Schülertisch sitzt man auf der −Y-Seite, die Stuhllehne ist bei +Y. |
| `wand` | Z = 0, mittig in X, auf der Wandebene Y = 0 | Das Ding liegt bei Y < 0, die Rückseite genau auf Y = 0. Es gibt keine Fläche, die in die Wand (+Y) zeigt. |
| `zarge` | wie `wand` | Die Türzarge sitzt mittig auf der Wandebene (Y −0,07 … +0,07). |
| `scharnier` | am Scharnier, unten | Bewegliche Teile (Türblatt, Spindtür, Kabinentür). Geschlossen läuft das Blatt von dort entlang +X; zum Öffnen um die senkrechte Achse durch den Ursprung drehen. |
| `decke` | auf dem Boden unter dem Ding | Die Oberkante liegt auf Z = 3,0 (Deckenhöhe 3 m). |

### Aufbau von `models.json`

```json
{"version":1,"spiel":"stromausfall","models":{
"stuhl":{"id":"stuhl","name":"Schulstuhl","groesse":[0.42,0.464,0.862],"dreiecke":264,"art":"frei",
         "box":[-210,-232,0,210,232,862],"teile":[{"mat":"plastik","farbe":"#e07b39","emit":0.0,
         "pos":[…],"nor":[…],"uv":[…],"idx":[…]}, …]},
…}}
```

Pro Modell:

| Feld | Bedeutung |
|---|---|
| `id`, `name` | Kennung und deutscher Anzeigename |
| `groesse` | `[B, T, H]` in Metern = Ausdehnung in X, Y, Z |
| `dreiecke` | Anzahl der Dreiecke |
| `art` | siehe Tabelle oben (zusätzliches Feld) |
| `box` | `[x0, y0, z0, x1, y1, z1]` in mm (zusätzliches Feld) |
| `punkte` | nur bei manchen Modellen: Andockpunkte in mm, z. B. bei `tuer_zarge` der Punkt `tuer_blatt` (dort sitzt der Ursprung des Türblatts) und bei `spind` der Punkt `spind_tuer` |
| `teile` | ein Eintrag pro Material (höchstens 6) |

Pro Teil:

| Feld | Bedeutung |
|---|---|
| `mat` | einer der 12 Materialnamen unten |
| `farbe` | Grundfarbe `#rrggbb` (sRGB) |
| `emit` | Leuchtstärke 0 … 2; nur bei `leuchtend` größer 0 (die Deckenlampe hat 0, weil sie erst leuchtet, wenn der Strom zurückkommt) |
| `pos` | `x, y, z, x, y, z, …` in mm |
| `nor` | Normale pro Ecke, `nx, ny, nz, …` als −127 … 127. Glatte und flache Schattierung ist darin schon enthalten. |
| `uv` | `u, v, …` mal 1000 |
| `idx` | je drei Indizes ein Dreieck, von außen gesehen gegen den Uhrzeigersinn |

Pro Teil gibt es höchstens 65.000 Ecken, die Indizes passen also in ein `Uint16Array`.

### Materialien

| Name | UV |
|---|---|
| `holz`, `metall`, `lack`, `plastik`, `keramik`, `chrom`, `stoff` | in Metern (Box-Projektion): 1000 = 1 m |
| `glas`, `leuchtend`, `tafel`, `schild` | 0 … 1 über die ganze Fläche |
| `buecher` | u in Metern, v 0 … 1 über 0,32 m Höhe |

In der Blender-Datei heißen die Materialien `name.variante` (z. B. `metall.anthrazit`); exportiert wird
nur der Teil vor dem Punkt.

## Modelle

<!-- MODELLE -->
54 von 68 Modellen, zusammen 18.265 Dreiecke, `models.json` 1,05 MB.

### Fenster und Türen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fenster.png" width="128" alt="Fenstermodul"> | **Fenstermodul**<br>`fenster` | 402 / 900 | 2,50 × 0,24 × 1,70 | glas, lack, metall, plastik |
| <img src="previews/tuer_zarge.png" width="128" alt="Stahlzarge"> | **Stahlzarge**<br>`tuer_zarge` | 72 / 200 | 1,24 × 0,14 × 2,22 | lack, plastik |
| <img src="previews/tuer_blatt.png" width="128" alt="Klassenzimmertür"> | **Klassenzimmertür**<br>`tuer_blatt` | 288 / 300 | 1,05 × 0,19 × 2,12 | chrom, glas, holz, metall, plastik |
| <img src="previews/deckenlampe.png" width="128" alt="Rasterleuchte"> | **Rasterleuchte**<br>`deckenlampe` | 98 / 120 | 1,29 × 0,29 × 0,09 | leuchtend, metall |
| <img src="previews/heizkoerper.png" width="128" alt="Heizkörper"> | **Heizkörper**<br>`heizkoerper` | 357 / 400 | 1,70 × 0,10 × 0,51 | chrom, metall, plastik |
| <img src="previews/tuer_schild.png" width="128" alt="Türschild"> | **Türschild**<br>`tuer_schild` | 42 / 1200 | 0,44 × 0,01 × 0,11 | metall, schild |
| <img src="previews/stahltuer.png" width="128" alt="Notausgangstür"> | **Notausgangstür**<br>`stahltuer` | 184 / 1200 | 1,10 × 0,12 × 2,15 | lack, metall, plastik |
| <img src="previews/glastuer.png" width="128" alt="Glastür (Haupteingang)"> | **Glastür (Haupteingang)**<br>`glastuer` | 254 / 1200 | 2,10 × 0,13 × 2,45 | chrom, glas, metall |
| <img src="previews/notausgang_schild.png" width="128" alt="Notausgang-Schild"> | **Notausgang-Schild**<br>`notausgang_schild` | 44 / 1200 | 0,60 × 0,05 × 0,15 | leuchtend, plastik, schild |
| <img src="previews/notausgang_haengend.png" width="128" alt="Notausgang-Schild (hängend)"> | **Notausgang-Schild (hängend)**<br>`notausgang_haengend` | 168 / 1200 | 0,60 × 0,05 × 0,57 | leuchtend, metall, plastik, schild |

### Flur

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/spind.png" width="128" alt="Spind"> | **Spind**<br>`spind` | 166 / 260 | 0,50 × 0,42 × 1,86 | chrom, metall |
| <img src="previews/spind_tuer.png" width="128" alt="Spindtür"> | **Spindtür**<br>`spind_tuer` | 114 / 120 | 0,48 × 0,04 × 1,76 | lack, metall, plastik, schild |
| <img src="previews/bank.png" width="128" alt="Flurbank"> | **Flurbank**<br>`bank` | 244 / 1200 | 1,60 × 0,40 × 0,46 | holz, metall |
| <img src="previews/garderobe.png" width="128" alt="Garderobe"> | **Garderobe**<br>`garderobe` | 858 / 1200 | 1,80 × 0,12 × 0,10 | chrom, holz, plastik |
| <img src="previews/jacke.png" width="128" alt="Jacke"> | **Jacke**<br>`jacke` | 382 / 1200 | 0,44 × 0,14 × 0,65 | metall, stoff |
| <img src="previews/pinnwand.png" width="128" alt="Pinnwand"> | **Pinnwand**<br>`pinnwand` | 254 / 1200 | 1,60 × 0,03 × 0,95 | holz, metall, plastik, schild |
| <img src="previews/feuerloescher.png" width="128" alt="Feuerlöscher"> | **Feuerlöscher**<br>`feuerloescher` | 484 / 1200 | 0,19 × 0,20 × 0,62 | chrom, lack, metall, plastik |
| <img src="previews/muelleimer.png" width="128" alt="Mülleimer"> | **Mülleimer**<br>`muelleimer` | 232 / 1200 | 0,32 × 0,32 × 0,40 | lack, plastik |

### Klassenzimmer

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/schueler_tisch.png" width="128" alt="Schülertisch"> | **Schülertisch**<br>`schueler_tisch` | 224 / 260 | 1,30 × 0,60 × 0,75 | holz, metall, plastik |
| <img src="previews/stuhl.png" width="128" alt="Schulstuhl"> | **Schulstuhl**<br>`stuhl` | 264 / 300 | 0,42 × 0,46 × 0,86 | metall, plastik |
| <img src="previews/tafel.png" width="128" alt="Tafel"> | **Tafel**<br>`tafel` | 198 / 1200 | 4,00 × 0,12 × 1,32 | metall, stoff, tafel |
| <img src="previews/lehrerpult.png" width="128" alt="Lehrerpult"> | **Lehrerpult**<br>`lehrerpult` | 218 / 1200 | 1,40 × 0,75 × 0,76 | chrom, holz, metall, plastik |
| <img src="previews/wanduhr.png" width="128" alt="Wanduhr"> | **Wanduhr**<br>`wanduhr` | 234 / 1200 | 0,38 × 0,06 × 0,38 | lack, plastik, schild |
| <img src="previews/schrank.png" width="128" alt="Klassenschrank"> | **Klassenschrank**<br>`schrank` | 158 / 1200 | 2,00 × 0,50 × 1,09 | chrom, holz, metall |

### Fachräume

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/laborbank.png" width="128" alt="Laborbank (Bio)"> | **Laborbank (Bio)**<br>`laborbank` | 680 / 1200 | 2,60 × 0,80 × 1,20 | chrom, lack, metall, plastik |
| <img src="previews/hocker.png" width="128" alt="Laborhocker"> | **Laborhocker**<br>`hocker` | 418 / 1200 | 0,34 × 0,34 × 0,62 | holz, metall, plastik |
| <img src="previews/skelett.png" width="128" alt="Skelett"> | **Skelett**<br>`skelett` | 1453 / 1500 | 0,48 × 0,54 × 1,87 | metall, plastik |
| <img src="previews/aquarium.png" width="128" alt="Aquarium"> | **Aquarium**<br>`aquarium` | 660 / 1200 | 2,00 × 0,60 × 1,60 | glas, holz, leuchtend, plastik |
| <img src="previews/monitor.png" width="128" alt="Monitor"> | **Monitor**<br>`monitor` | 148 / 1200 | 0,48 × 0,18 × 0,41 | chrom, leuchtend, metall, plastik |
| <img src="previews/tastatur.png" width="128" alt="Tastatur"> | **Tastatur**<br>`tastatur` | 444 / 1200 | 0,40 × 0,16 × 0,02 | plastik |
| <img src="previews/pc.png" width="128" alt="PC"> | **PC**<br>`pc` | 152 / 1200 | 0,20 × 0,45 × 0,45 | chrom, leuchtend, metall, plastik |
| <img src="previews/serverschrank.png" width="128" alt="Serverschrank"> | **Serverschrank**<br>`serverschrank` | 824 / 1200 | 0,80 × 0,85 × 2,00 | leuchtend, metall, plastik |
| <img src="previews/tisch_gross.png" width="128" alt="Konferenztisch-Modul"> | **Konferenztisch-Modul**<br>`tisch_gross` | 280 / 1200 | 2,00 × 1,00 × 0,76 | holz, metall, plastik |
| <img src="previews/kaffeemaschine.png" width="128" alt="Kaffeemaschine"> | **Kaffeemaschine**<br>`kaffeemaschine` | 522 / 1200 | 0,33 × 0,41 × 0,46 | chrom, keramik, leuchtend, metall, plastik |
| <img src="previews/theke.png" width="128" alt="Küchenzeile"> | **Küchenzeile**<br>`theke` | 422 / 1200 | 2,00 × 0,61 × 1,18 | chrom, holz, lack, metall, plastik |
| <img src="previews/postfaecher.png" width="128" alt="Lehrer-Postfächer"> | **Lehrer-Postfächer**<br>`postfaecher` | 238 / 1200 | 2,00 × 0,35 × 0,90 | holz, plastik, schild |

### Mensa

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/mensa_tisch.png" width="128" alt="Mensatisch"> | **Mensatisch**<br>`mensa_tisch` | 156 / 1200 | 2,40 × 0,80 × 0,76 | holz, metall, plastik |
| <img src="previews/mensa_bank.png" width="128" alt="Mensabank"> | **Mensabank**<br>`mensa_bank` | 188 / 1200 | 2,30 × 0,30 × 0,46 | holz, metall, plastik |
| <img src="previews/essensausgabe.png" width="128" alt="Essensausgabe"> | **Essensausgabe**<br>`essensausgabe` | 676 / 1200 | 2,00 × 0,70 × 1,41 | chrom, glas, metall, plastik |
| <img src="previews/getraenkeautomat.png" width="128" alt="Getränkeautomat"> | **Getränkeautomat**<br>`getraenkeautomat` | 976 / 1200 | 0,90 × 0,81 × 1,85 | lack, leuchtend, metall, plastik |
| <img src="previews/tablett.png" width="128" alt="Tablett"> | **Tablett**<br>`tablett` | 156 / 1200 | 0,40 × 0,28 × 0,02 | plastik |

### Bibliothek

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/buecherregal.png" width="128" alt="Bücherregal"> | **Bücherregal**<br>`buecherregal` | 204 / 500 | 1,00 × 0,44 × 1,95 | buecher, holz, plastik, schild |
| <img src="previews/lesetisch.png" width="128" alt="Lesetisch"> | **Lesetisch**<br>`lesetisch` | 178 / 1200 | 1,80 × 0,80 × 0,76 | holz, metall, plastik |

### Verlorene Sachen

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/handy.png" width="128" alt="Handy"> | **Handy**<br>`handy` | 240 / 400 | 0,082 × 0,160 × 0,012 | leuchtend, plastik |
| <img src="previews/schluessel.png" width="128" alt="Schlüsselbund"> | **Schlüsselbund**<br>`schluessel` | 388 / 400 | 0,173 × 0,081 × 0,006 | chrom, metall, plastik, schild |
| <img src="previews/federmaeppchen.png" width="128" alt="Federmäppchen"> | **Federmäppchen**<br>`federmaeppchen` | 247 / 400 | 0,241 × 0,080 × 0,085 | holz, lack, metall, plastik, stoff |
| <img src="previews/turnbeutel.png" width="128" alt="Turnbeutel"> | **Turnbeutel**<br>`turnbeutel` | 344 / 400 | 0,36 × 0,43 × 0,05 | plastik, stoff |
| <img src="previews/taschenrechner.png" width="128" alt="Taschenrechner"> | **Taschenrechner**<br>`taschenrechner` | 388 / 400 | 0,090 × 0,160 × 0,020 | leuchtend, plastik |
| <img src="previews/brille.png" width="128" alt="Brille"> | **Brille**<br>`brille` | 340 / 400 | 0,128 × 0,027 × 0,044 | chrom, lack, plastik |
| <img src="previews/trinkflasche.png" width="128" alt="Trinkflasche"> | **Trinkflasche**<br>`trinkflasche` | 348 / 400 | 0,068 × 0,068 × 0,235 | lack, plastik |
| <img src="previews/kopfhoerer.png" width="128" alt="Kopfhörer"> | **Kopfhörer**<br>`kopfhoerer` | 324 / 400 | 0,200 × 0,084 × 0,168 | metall, plastik, stoff |
| <img src="previews/cap.png" width="128" alt="Kappe"> | **Kappe**<br>`cap` | 332 / 400 | 0,188 × 0,287 × 0,112 | stoff |
| <img src="previews/ball.png" width="128" alt="Fußball"> | **Fußball**<br>`ball` | 360 / 400 | 0,216 × 0,220 × 0,220 | plastik |
| <img src="previews/batterie.png" width="128" alt="Batterie (Typ D)"> | **Batterie (Typ D)**<br>`batterie` | 240 / 400 | 0,100 × 0,046 × 0,045 | chrom, lack, metall |

Noch nicht fertig (14): `kabine`, `kabinen_tuer`, `toilette`, `waschbecken`, `spiegel`, `handtuchspender`, `regal_metall`, `karton_s`, `karton_m`, `karton_l`, `werkbank`, `werkzeugkasten`, `farbeimer`, `putzeimer`
<!-- /MODELLE -->

## Skripte

Gebaut und geprüft mit Blender 5.2.

| Skript | Aufgabe |
|---|---|
| `scripts/spez.py` | Vorgaben pro Modell: Name, Block, `art`, Dreiecksgrenze, erwartete Maße |
| `scripts/bau.py` | Baukasten: Quader mit Fase, Profile entlang Pfaden, Drehkörper, UVs, Materialien |
| `scripts/modelle_*.py` | die Modelle, ein Bauplan pro id |
| `scripts/build_models.py` | baut die Modelle in Blender in ihre Collections |
| `scripts/export_models.py` | schreibt `models.json`, `models/`, `glb/` und `previews/` |
| `scripts/check_models.py` | prüft `models.json` ohne Blender (Format, Grenzen, Maße, Ausrichtung) |
| `scripts/pruefbilder.py` | Kontrollbilder beim Bauen: Nachbau aus `models.json`, Ansicht von hinten, Türen an ihren Andockpunkten |
| `scripts/readme.py` | schreibt die Modellliste in diese README |

```
blender -b blender/stromausfall_modelle.blend --python scripts/build_models.py -- --speichern
blender -b blender/stromausfall_modelle.blend --python scripts/export_models.py
python scripts/check_models.py
python scripts/readme.py
```

Gebaut mit Blender + Claude Code.
