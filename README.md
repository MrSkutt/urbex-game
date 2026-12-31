# Urbex

Ett lugnt utforskarspel i förstaperson: inga monster, ingen stress – bara övergivna platser, en ficklampa och det du hittar. Byggt i [Godot 4](https://godotengine.org) (gratis, öppen källkod).

![Korridoren med strömmen påslagen](docs/korridor.png)
![Maskinhallen](docs/maskinhall.png)

## Kom igång

1. Ladda ner **Godot 4.8** eller nyare (standardversionen, inte .NET) från godotengine.org.
2. Hämta det här repot (grön knapp **Code → Download ZIP**, eller `git clone`).
3. Starta Godot, välj **Import**, peka på `project.godot` och öppna projektet.
4. Tryck **F5** (på Mac: **⌘B**) för att spela.

## Kontroller

| Tangent | Funktion |
|---|---|
| WASD / piltangenter | Gå |
| Mus | Titta |
| Shift | Spring |
| Mellanslag | Hoppa |
| F | Ficklampa av/på |
| E | Använd (dörrar, brytare, läsa) |
| F11 | Helskärm av/på |
| Esc | Släpp muspekaren (klicka för att fånga den igen) |

## Anläggning 14

En svensk militär bergrumsanläggning från 60-talet, lagd i malpåse 1971. Två plan:

- **Övre plan:** förläggning, förråd, expedition och maskinhall.
- **Nedre plan:** ledningscentral, skyddsfilter och arkiv.

Planen binds ihop av en rak betongtrappa och en spiraltrappa i stål. Anläggningen är strömlös när du kommer – hittar du huvudbrytaren går lamporna igång.

![Spiraltrappan](docs/spiraltrappa.png)
![Ledningscentralen](docs/ledningscentral.png)

## Projektstruktur

- `scenes/main.tscn` – bunkern. Väggar och inredning är CSG-lådor som går att flytta och skala direkt i editorn.
- `scenes/player.tscn`, `door.tscn`, `lamp.tscn`, `hud.tscn` – återanvändbara delar.
- `scripts/` – GDScript. Allt som går att interagera med har metoderna `interact(player)` och `get_prompt()`.
- `materials/` – material för väggar, golv och metall, byggda på fototexturer.
- `assets/models/`, `assets/textures/` – 3D-modeller och texturer från Poly Haven.
- `scenes/props/` – färdiga rekvisita-scener (modell + kollision) som går att dra rakt in i en nivå.
- `audio/` – syntetiserade ljud, fria att använda.

## Bygga vidare

- **Ny trappa:** lägg till en `StaticBody3D` och sätt skriptet `scripts/stairs.gd` (rak) eller `scripts/spiral_stairs.gd` (spiral). Antal steg, höjd, radie m.m. ställs in i inspektorn och trappan byggs om direkt i editorn.
- **Ny skylt:** kopiera en `Label3D` under `Level/Upper/Signs` och ändra texten.
- **Ny dörr:** dra in `scenes/door.tscn` i scenen. Dörrens origo är gångjärnet; `open_angle` styr åt vilket håll den öppnas.
- **Ny lampa:** dra in `scenes/lamp.tscn`. Den tänds automatiskt när generatorn startas. Kryssa i `flicker` för ett trasigt lysrör.
- **Ny anteckning:** kopiera noden `Level/Upper/Props/Note` och ändra `title` och `text` i inspektorn.
- **Ny rekvisita:** dra in en scen från `scenes/props/`, t.ex. `barrel_01.tscn`. Origo ligger i botten av modellen.
- **Utseende:** dimma, omgivningsljus och efterbehandling ställs in på noden `WorldEnvironment`.

## Tillgångar

Modeller och texturer kommer från [Poly Haven](https://polyhaven.com) och är licensierade under CC0 (fria att använda, även kommersiellt). Ljuden är syntetiserade för projektet.
