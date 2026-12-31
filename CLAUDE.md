# Urbex – anteckningar för Claude

Lugnt utforskarspel i förstaperson (urban exploring, inga fiender). Godot 4.8, GDScript, Forward+.
Tema: svensk militär bergrumsanläggning från 60–70-talet ("Anläggning 14"). All text i spelet och
kommentarer i koden är på svenska; identifierare på engelska. Användaren kör på Mac (Apple Silicon).

## Nivån genereras

`scenes/main.tscn` och `scenes/props/*.tscn` byggs av `python3 tools/build_level.py`. Skriptet
skriver över `main.tscn`, så ändra nivån där (rum, väggar, rekvisita, skyltar, lampor) i stället
för att handredigera scenen – eller sluta använda generatorn helt om användaren börjar bygga i
editorn. Fråga om det är oklart vilket som gäller.

- Ny modell: lägg den i `assets/models/<id>/<id>.gltf`, importera, kör
  `godot --headless --script tools/measure_models.gd` (uppdaterar `tools/model_sizes.json`),
  placera den sedan med `prop(...)` i `build_level.py`.
- Modeller och texturer kommer från Poly Haven (CC0). Håll all ny grafik och allt ljud fritt
  att använda även vid release.

## Testa

- `godot --headless --import` efter nya filer, sedan
  `godot --headless --fixed-fps 60 --script tools/test_walk.gd` – går genom dörrar, båda
  trapporna och startar generatorn. Alla rutter ska sluta med "OK".
- Efter import: kontrollera att `edit/loop_mode=2` står kvar i
  `audio/ambient_drone.wav.import` och `audio/generator_hum.wav.import`.

## Fällor som redan kostat tid

- Ficklampan får inte sitta exakt i kamerans position: Forward+ klipper då bort ljuset i
  rutor. Därav `flashlight_offset` i `scripts/player.gd`.
- `AnimatableBody3D` måste roteras själv. Flyttas den via en förälder står kollisionen kvar
  (dörren såg öppen ut men gick inte att gå igenom).
- `CharacterBody3D` kliver inte upp för trappsteg. Trappor har därför ramp-kollision
  (`scripts/stairs.gd`, `scripts/spiral_stairs.gd`) och synliga steg utan egen kollision.
- Allt som går att använda har `interact(player)` och `get_prompt()`; spelaren letar uppåt
  i trädet från det strålen träffar.
