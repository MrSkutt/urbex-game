# Urbex

Ett lugnt utforskarspel i förstaperson: inga monster, ingen stress – bara övergivna platser, en ficklampa och det du hittar. Byggt i [Godot 4](https://godotengine.org) (gratis, öppen källkod).

![Korridoren med strömmen påslagen](docs/korridor.png)

## Kom igång

1. Ladda ner **Godot 4.6** eller nyare (standardversionen, inte .NET) från godotengine.org.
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
| Esc | Släpp muspekaren (klicka för att fånga den igen) |

## Prototypen

En liten bunker: korridor, logement, förråd, expedition och en maskinhall. Anläggningen är strömlös när du kommer – hittar du huvudbrytaren går lamporna igång.

## Projektstruktur

- `scenes/main.tscn` – bunkern. Väggar och inredning är CSG-lådor som går att flytta och skala direkt i editorn.
- `scenes/player.tscn`, `door.tscn`, `lamp.tscn`, `hud.tscn` – återanvändbara delar.
- `scripts/` – GDScript. Allt som går att interagera med har metoderna `interact(player)` och `get_prompt()`.
- `materials/` – procedurella material (brus-baserade, inga bildfiler).
- `audio/` – syntetiserade ljud, fria att använda.

## Bygga vidare

- **Ny dörr:** dra in `scenes/door.tscn` i scenen. Dörrens origo är gångjärnet; `open_angle` styr åt vilket håll den öppnas.
- **Ny lampa:** dra in `scenes/lamp.tscn`. Den tänds automatiskt när generatorn startas. Kryssa i `flicker` för ett trasigt lysrör.
- **Ny anteckning:** kopiera noden `Level/Props/Note` och ändra `title` och `text` i inspektorn.
- **Utseende:** dimma, omgivningsljus och efterbehandling ställs in på noden `WorldEnvironment`.
