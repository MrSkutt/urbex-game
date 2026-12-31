import sys, os, json, math
"""Bygger scenes/main.tscn och scenes/props/*.tscn från beskrivningen nedan.
Kör: python3 tools/build_level.py   (skriver över main.tscn – ändringar gjorda i editorn försvinner)"""
HERE = os.path.dirname(os.path.abspath(__file__))
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
AABB = json.load(open(os.path.join(HERE, "model_sizes.json")))
def w(path, s):
    open(f"{R}/{path}", "w").write(s)
ext = {}; ext_lines = []
def E(type_, path):
    if path not in ext:
        ext[path] = str(len(ext) + 1)
        ext_lines.append(f'[ext_resource type="{type_}" path="res://{path}" id="{ext[path]}"]')
    return f'ExtResource("{ext[path]}")'
def M(name): return E("Material", f"materials/{name}.tres")
nodes = []; used = set()
def uniq(name, parent):
    n, i = name, 2
    while (parent, n) in used:
        n = f"{name}{i}"; i += 1
    used.add((parent, n)); return n
I = "1, 0, 0, 0, 1, 0, 0, 0, 1"
ROTY90 = "0, 0, 1, 0, 1, 0, -1, 0, 0"
ROTX90 = "1, 0, 0, 0, 0, -1, 0, 1, 0"
ROTZ90 = "0, -1, 0, 1, 0, 0, 0, 0, 1"
def roty(deg):
    a = math.radians(deg); c, s = round(math.cos(a), 4), round(math.sin(a), 4)
    return f"{c:g}, 0, {s:g}, 0, 1, 0, {-s:g}, 0, {c:g}"
def node(name, type_, parent, props=None, pos=None, basis=I, instance=None, groups=None):
    name = uniq(name, parent)
    head = f'[node name="{name}"'
    if type_: head += f' type="{type_}"'
    if parent is not None: head += f' parent="{parent}"'
    if groups: head += ' groups=[' + ", ".join(f'"{g}"' for g in groups) + ']'
    if instance: head += f' instance={instance}'
    s = head + ']\n'
    if pos is not None:
        s += f'transform = Transform3D({basis}, {pos[0]:g}, {pos[1]:g}, {pos[2]:g})\n'
    for k, v in (props or {}).items():
        s += f'{k} = {v}\n'
    nodes.append(s)
    return name if parent in (None, ".") else f"{parent}/{name}"
def box(name, parent, a, b, mat, collide=True):
    c = [(a[i] + b[i]) / 2 for i in range(3)]
    sz = [abs(a[i] - b[i]) for i in range(3)]
    p = {"size": f"Vector3({sz[0]:g}, {sz[1]:g}, {sz[2]:g})", "material": M(mat)}
    if collide: p["use_collision"] = "true"
    return node(name, "CSGBox3D", parent, p, c)
def cyl(name, parent, pos, r, h, mat, basis=I, collide=True):
    p = {"radius": f"{r:g}", "height": f"{h:g}", "sides": "16", "material": M(mat)}
    if collide: p["use_collision"] = "true"
    return node(name, "CSGCylinder3D", parent, p, pos, basis)

T = 0.15; DW, DH = 1.0, 2.1
door_scene = E("PackedScene", "scenes/door.tscn")
lamp_scene = E("PackedScene", "scenes/lamp.tscn")
def wall(name, axis, at, lo, hi, y0, y1, doors=(), parent="Level/Upper/Walls", open_angle=100, leaf=True, door_parent="Level/Upper/Doors"):
    """Vägg i planet x=at (längs z) eller z=at (längs x), från höjd y0 till y1.
    doors = mittpunkter för dörröppningar; leaf=False ger en öppning utan dörrblad."""
    def seg(a, b, ya, yb, nm):
        if b - a < 0.01 or yb - ya < 0.01: return
        if axis == "x": box(nm, parent, (at - T, ya, a), (at + T, yb, b), "concrete_wall")
        else:           box(nm, parent, (a, ya, at - T), (b, yb, at + T), "concrete_wall")
    cur = lo
    for d in sorted(doors):
        seg(cur, d - DW / 2, y0, y1, name)
        seg(d - DW / 2, d + DW / 2, y0 + DH, y1, name + "Lintel")
        cur = d + DW / 2
        if leaf:
            if axis == "x":
                node("Door", None, door_parent, {"open_angle": f"{open_angle:g}"}, (at, y0, d + DW / 2), ROTY90, door_scene)
            else:
                node("Door", None, door_parent, {"open_angle": f"{open_angle:g}"}, (d - DW / 2, y0, at), I, door_scene)
    seg(cur, hi, y0, y1, name)
def slab(name, parent, x0, x1, z0, z1, y0, y1, mat, holes=()):
    """Bjälklag med rektangulära hål (x0, x1, z0, z1)."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    def solid(xa, xb, za, zb):
        cx, cz = (xa + xb) / 2, (za + zb) / 2
        return not any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes)
    for i in range(len(zs) - 1):
        run = None
        for j in range(len(xs) - 1):
            if solid(xs[j], xs[j + 1], zs[i], zs[i + 1]):
                run = [xs[j], xs[j + 1]] if run is None else [run[0], xs[j + 1]]
            elif run:
                box(name, parent, (run[0], y0, zs[i]), (run[1], y1, zs[i + 1]), mat); run = None
        if run: box(name, parent, (run[0], y0, zs[i]), (run[1], y1, zs[i + 1]), mat)
os.makedirs(f"{R}/scenes/props", exist_ok=True)
made = {}
def prop_scene(mid, scale=1.0):
    key = (mid, scale)
    if key in made: return made[key]
    px, py, pz, sx, sy, sz, _ = AABB[mid]
    cx, cz = (px + sx / 2) * scale, (pz + sz / 2) * scale
    fname = mid.lower() + ("" if scale == 1.0 else "_large")
    w(f"scenes/props/{fname}.tscn", f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://assets/models/{mid}/{mid}.gltf" id="1"]

[sub_resource type="BoxShape3D" id="shape"]
size = Vector3({sx*scale:.3f}, {sy*scale:.3f}, {sz*scale:.3f})

[node name="{mid}" type="StaticBody3D"]

[node name="Model" parent="." instance=ExtResource("1")]
transform = Transform3D({scale:g}, 0, 0, 0, {scale:g}, 0, 0, 0, {scale:g}, {-cx:.3f}, {-py*scale:.3f}, {-cz:.3f})

[node name="Collision" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {sy*scale/2:.3f}, 0)
shape = SubResource("shape")
''')
    made[key] = E("PackedScene", f"scenes/props/{fname}.tscn")
    return made[key]
for mid in AABB: prop_scene(mid)
def prop(name, mid, pos, rot=0, scale=1.0, parent="Level/Upper/Props"):
    return node(name, None, parent, None, pos, roty(rot), prop_scene(mid, scale))
def sign(text, pos, rot, parent, size=56):
    """Målad skylt på väggen. rot 0 = läsbar från +Z, 90 = från +X, -90 = från -X, 180 = från -Z."""
    return node("Sign", "Label3D", parent, {"pixel_size": "0.004", "shaded": "true", "double_sided": "false",
        "modulate": "Color(1, 0.93, 0.6, 1)", "outline_modulate": "Color(0, 0, 0, 0)", "text": f'"{text}"',
        "font_size": str(size), "outline_size": "0"}, pos, roty(rot))
note_script = E("Script", "scripts/note.gd")
def note(parent, pos, rot, title, text):
    nt = node("Note", "StaticBody3D", parent, {"script": note_script, "title": f'"{title}"', "text": '"' + text.replace("\n", "\\n") + '"'}, pos, roty(rot))
    node("Collision", "CollisionShape3D", nt, {"shape": 'SubResource("note_shape")'}, (0, 0.03, 0))
    node("Clipboard", None, nt, None, (0, 0, 0), I, E("PackedScene", "assets/models/clipboard/clipboard.gltf"))
def lamp(name, pos, parent, **props):
    node(name, None, parent, {k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in props.items()} or None, pos, I, lamp_scene)

node("Main", "Node3D", None)
node("WorldEnvironment", "WorldEnvironment", ".", {"environment": 'SubResource("env")'})
node("Level", "Node3D", ".")
for lvl in ("Upper", "Lower"):
    node(lvl, "Node3D", "Level")
    for g in ["Walls", "Doors", "Lamps", "Props", "Signs"]:
        node(g, "Node3D", f"Level/{lvl}")
node("Stairs", "Node3D", "Level")
node("Audio", "Node3D", "Level")

H = 2.8; HC = 4.6          # takhöjd övre plan / maskinhall
LF = -4.0; LC = -1.4       # nedre planets golv och tak
STAIR = (1.4, 6.6, -18.05, -15.15)     # trapphusets hål i bjälklaget
SPIRAL = (-5.3, -2.2, -14.05, -10.95)  # spiraltrappans hål
SC = (-3.75, -12.5)                     # spiraltrappans centrum
UW, UD, UP, US, UL = [f"Level/Upper/{g}" for g in ("Walls", "Doors", "Props", "Signs", "Lamps")]
LW, LD, LP, LS, LL = [f"Level/Lower/{g}" for g in ("Walls", "Doors", "Props", "Signs", "Lamps")]

# ================= ÖVRE PLAN =================
slab("Floor", UW, -8, 7.5, -35, 1, -0.3, 0, "concrete_floor", [STAIR, SPIRAL])
box("Ceiling", UW, (-8, H, -24 + T), (7.5, H + 0.3, 1), "concrete_ceiling")
box("CeilingHall", UW, (-5.5, HC, -34.5), (5.5, HC + 0.3, -24 + T), "concrete_ceiling")
wall("CorridorStart", "z", 0, -1.25, 1.25, 0, H)
wall("CorridorLeft", "x", -1.25, -24, 0, 0, H, doors=[-17.5, -12.5, -7], open_angle=100)
wall("CorridorRightA", "x", 1.25, -15, 0, 0, H, doors=[-11], open_angle=-100)
wall("CorridorRightB", "x", 1.25, -18.2, -15, 0, H, doors=[-15.8], leaf=False)
wall("CorridorRightC", "x", 1.25, -24, -18.2, 0, H)
wall("HallFront", "z", -24, -5, 5, 0, HC, doors=[0], open_angle=100)
wall("BunkRoom", "x", -7.25, -10, -4, 0, H); wall("BunkRoom", "z", -4, -7.25, -1.25, 0, H); wall("BunkRoom", "z", -10, -7.25, -1.25, 0, H)
wall("Storage", "x", 6.25, -14, -8, 0, H); wall("Storage", "z", -8, 1.25, 6.25, 0, H); wall("Storage", "z", -14, 1.25, 6.25, 0, H)
wall("Office", "x", -6.25, -20, -15, 0, H); wall("Office", "z", -15, -6.25, -1.25, 0, H); wall("Office", "z", -20, -6.25, -1.25, 0, H)
wall("SpiralRoom", "x", -6.25, -15, -10, 0, H)
wall("Hall", "x", -5, -34, -24, 0, HC); wall("Hall", "x", 5, -34, -24, 0, HC); wall("Hall", "z", -34, -5, 5, 0, HC)
# Trapphuset går genom båda planen
wall("Stairwell", "x", 6.75, -18.2, -15, LF, H); wall("Stairwell", "z", -15, 1.25, 6.75, LF, H); wall("Stairwell", "z", -18.2, 1.25, 6.75, LF, H)

sign("FÖRLÄGGNING", (-1.09, 2.42, -7), 90, US); sign("FÖRRÅD", (1.09, 2.42, -11), -90, US)
sign("SPIRALTRAPPA\\nNEDRE PLAN", (-1.09, 2.42, -12.5), 90, US, 40); sign("TRAPPA\\nNEDRE PLAN", (1.09, 2.42, -15.8), -90, US, 40)
sign("EXPEDITION", (-1.09, 2.42, -17.5), 90, US); sign("MASKINHALL", (0, 2.42, -23.84), 0, US)
sign("SKYDDSDÖRR\\nHÅLLES STÄNGD", (0, 2.5, -0.16), 180, US, 36)
sign("ANL. 14\\nÖVRE PLAN", (1.09, 1.7, -2.2), -90, US, 44)
sign("RÖKNING\\nFÖRBJUDEN", (-4.84, 2.2, -29), 90, US, 48)

P = UP
box("BlastDoor", P, (-0.8, 0, -0.32), (0.8, 2.3, -0.15), "metal_rust")
cyl("BlastDoorWheel", P, (0, 1.2, -0.36), 0.28, 0.06, "metal_grey", ROTX90, False)
for x in (-1.0, 0.98):
    cyl("Pipe", P, (x, 2.55, -12), 0.06, 23.6, "metal_rust", ROTX90, False)
cyl("PipeThick", P, (0.78, 2.5, -12), 0.11, 23.6, "metal_green", ROTX90, False)
prop("FireExtinguisher", "korean_fire_extinguisher_01", (-0.9, 0, -22.9), 90)
prop("TrashCan", "metal_trash_can", (0.9, 0, -4.6), 20)
# Förläggning
prop("Bed", "old_bed_frame", (-6.6, 0, -5.3)); prop("Bed", "old_bed_frame", (-6.6, 0, -7.9)); prop("Bed", "old_bed_frame", (-3.4, 0, -9.35), 90)
prop("Locker", "drawer_cabinet", (-2.2, 0, -4.45), 180); prop("Locker", "drawer_cabinet", (-3.45, 0, -4.45), 180)
prop("Stool", "metal_stool_01", (-5.4, 0, -6.6), 30); prop("OilLamp", "vintage_oil_lamp", (-5.6, 0, -9.3))
prop("GasMask", "old_gas_mask", (-7.0, 0.75, -6.6), 90); prop("Crate", "wooden_crate_02", (-1.9, 0, -9.1), 8)
prop("Boots", "rubber_boots", (-5.9, 0, -4.5), 20); prop("Boots", "rubber_boots", (-5.7, 0, -4.45), -10)
prop("Suitcase", "vintage_suitcase", (-4.9, 0, -4.4), 5)
# Förråd
for z in (-9.0, -10.1, -11.2): prop("Rack", "worn_metal_rack", (5.75, 0, z), -90)
for z in (-12.5, -13.2): prop("Shelves", "steel_frame_shelves_02", (5.8, 0, z), -90)
prop("Barrel", "Barrel_01", (1.9, 0, -8.6), 40); prop("Barrel", "Barrel_02", (2.6, 0, -8.55), 130)
prop("Barrel", "barrel_03", (2.1, 0, -9.35), 250); prop("Barrel", "Barrel_01", (3.3, 0, -8.6), 200)
prop("MilitaryCrate", "wooden_military_crate", (2.3, 0, -13.3), 4); prop("MilitaryCrate", "old_military_crate", (2.3, 0.42, -13.3), -6)
prop("MilitaryCrate", "old_military_crate", (3.7, 0, -13.35), 12); prop("Crate", "wooden_crate_02", (4.6, 0, -8.75), 84)
prop("CardboardBox", "cardboard_box_01", (3.75, 0.36, -13.3), 25); prop("CardboardBox", "cardboard_box_01", (4.5, 0, -13.3), -15)
prop("HandTruck", "hand_truck", (1.75, 0, -11.9), 100)
for i in range(3): prop("CementBag", "cement_bag", (4.1 + 0.03 * i, 0.17 * i, -10.9), 8 * i - 5)
prop("Tyre", "old_tyre", (3.9, 0, -8.3), 0); prop("PropaneTank", "propane_tank", (1.75, 0, -10.2))
prop("Jerrycan", "metal_jerrycan_green", (2.5, 0, -10.3), 70); prop("AmmoBox", "ammo_box", (4.6, 0, -12.2), 35)
# Expedition
prop("Desk", "metal_office_desk", (-5.65, 0, -17.5), 90); prop("Chair", "SchoolChair_01", (-4.75, 0, -17.6), -110)
prop("Radio", "vintage_radio_transceiver", (-5.75, 0.79, -16.95), 80); prop("DeskLamp", "desk_lamp_arm_01", (-5.85, 0.79, -18.2), 120)
prop("FilingCabinet", "drawer_cabinet", (-2.2, 0, -15.45), 180); prop("FilingCabinet", "drawer_cabinet", (-3.45, 0, -15.45), 180)
prop("TrashCan", "metal_trash_can", (-5.8, 0, -19.3)); prop("Stool", "metal_stool_01", (-2.0, 0, -19.3))
prop("CardboardBox", "cardboard_box_01", (-3.2, 0, -19.4), 40); prop("Binder", "binder_notebook", (-5.4, 0.79, -18.0), 100)
prop("WallClock", "wall_clock", (-3.8, 1.9, -19.82), 180)
note(P, (-5.45, 0.79, -17.6), 70, "Driftjournal – anläggning 14",
     "12/3 -71  Elverket provkört 20 min. Går ojämnt men håller spänningen.\n\n19/3 -71  Dropp från taket i övre korridoren igen. Anmält för tredje gången.\n\n2/4 -71  Besked från staben: anläggningen läggs i malpåse. Vi låser och går på fredag.\n\nHuvudbrytaren sitter i ställverket längst in i maskinhallen. Utan ström är nedre plan kolsvart – ta med lampa.\n\n– Lundkvist, maskinist")
# Maskinhall
box("GeneratorPlinth", P, (-1.8, 0, -30.5), (1.8, 0.15, -28.5), "concrete_floor")
g = node("Generator", "Node3D", P, pos=(0, 0.15, -29.5))
box("Base", g, (-1.5, 0, -0.7), (1.5, 0.15, 0.7), "metal_rust")
box("Engine", g, (-1.3, 0.15, -0.55), (0.3, 1.35, 0.55), "metal_green")
box("Radiator", g, (-1.45, 0.15, -0.5), (-1.3, 1.25, 0.5), "metal_grey")
cyl("Alternator", g, (0.85, 0.7, 0), 0.48, 1.0, "metal_grey", ROTZ90)
cyl("Flywheel", g, (0.33, 0.7, 0), 0.55, 0.06, "metal_rust", ROTZ90, False)
cyl("Exhaust", g, (-0.9, 2.9, 0), 0.08, 3.1, "metal_rust", I, False)
cyl("AirFilter", g, (-0.3, 1.5, 0.2), 0.16, 0.3, "metal_grey", I, False)
prop("Compressor", "old_military_compressor", (3.9, 0, -30.5), 15); prop("DrillPress", "old_drill_press", (4.2, 0, -27.2), -90)
prop("WeldingCart", "portable_welding_cart", (-3.9, 0, -27.0), 60); prop("ToolCart", "tool_cart", (2.2, 0, -26.0), 170)
cyl("FuelTank", P, (-3.9, 0.75, -31), 0.6, 3.0, "metal_rust", ROTX90)
for z in (-32, -30): box("TankCradle", P, (-4.5, 0, z - 0.08), (-3.3, 0.35, z + 0.08), "metal_grey")
cyl("FuelPipe", P, (-2.2, 0.3, -30), 0.04, 2.6, "metal_rust", ROTZ90, False)
box("Workbench", P, (3.2, 0, -26.2), (4.8, 0.9, -25.5), "metal_grey")
prop("ToolChest", "metal_tool_chest", (3.7, 0.9, -25.85), 5); prop("Toolbox", "metal_toolbox", (4.45, 0.9, -25.8), -20)
prop("Multimeter", "retro_multimeter", (4.1, 0.9, -25.7), 200)
prop("Jerrycan", "metal_jerrycan_green", (-2.9, 0, -32.6), 20); prop("Jerrycan", "metal_jerrycan_green", (-2.5, 0, -32.8), 100)
prop("Barrel", "barrel_03", (4.3, 0, -33.2), 60); prop("Barrel", "Barrel_02", (-4.3, 0, -25.0), 10)
prop("Tyre", "old_tyre", (4.6, 0, -28.5), 90); prop("UtilityBox", "utility_box_01", (1.6, 0, -33.6), 0)
prop("PowerBox", "power_box_01", (3.0, 1.1, -33.8), 0)
sign("HUVUDBRYTARE", (3.2, 1.85, -33.84), 0, US, 36)
br = node("Breaker", "StaticBody3D", P, {
    "script": E("Script", "scripts/breaker.gd"), "switch_sound": E("AudioStream", "audio/switch.wav"),
    "hum_path": 'NodePath("../../../Audio/GeneratorHum")', "lever_path": 'NodePath("Lever")'}, (3.45, 1.35, -33.75))
node("Collision", "CollisionShape3D", br, {"shape": 'SubResource("breaker_shape")'}, (0, 0, 0))
node("Plate", "MeshInstance3D", br, {"mesh": 'SubResource("breaker_plate")', "surface_material_override/0": M("metal_grey")}, (0, 0, 0))
lv = node("Lever", "Node3D", br, pos=(0, 0, 0.03), basis="1, 0, 0, 0, 0.7071, -0.7071, 0, 0.7071, 0.7071")
node("Handle", "MeshInstance3D", lv, {"mesh": 'SubResource("breaker_lever")', "surface_material_override/0": M("metal_rust")}, (0, 0.14, 0))
node("Audio", "AudioStreamPlayer3D", br, {"unit_size": "5.0"}, (0, 0, 0))

for i, z in enumerate((-3, -9, -15, -21)):
    lamp("CorridorLamp", (0, H - 0.04, z), UL, **({"flicker": True} if i == 2 else {}))
lamp("BunkRoomLamp", (-4.2, H - 0.04, -7), UL); lamp("StorageLamp", (3.7, H - 0.04, -11), UL, flicker=True)
lamp("OfficeLamp", (-3.8, H - 0.04, -17.5), UL)
lamp("SpiralLamp", (-5.7, H - 0.04, -12.5), UL); lamp("StairwellLamp", (4.0, H - 0.04, -16.6), UL, energy=2.4)
for z in (-27, -31.5): lamp("HallLamp", (0, HC - 0.04, z), UL, energy=2.6)
node("EmergencyLight", "OmniLight3D", UL, {"light_color": "Color(1, 0.12, 0.08, 1)", "light_energy": "0.5",
     "omni_range": "7.0", "shadow_enabled": "true"}, (0, 2.45, -23.6))
box("EmergencyLamp", UP, (-0.12, 2.62, -23.85), (0.12, 2.74, -23.78), "lamp_red", False)

# ================= TRAPPOR =================
ST = "Level/Stairs"
stairs_script = E("Script", "scripts/stairs.gd")
box("UpperLanding", ST, (1.4, -0.3, -16.5), (2.1, 0, -15.15), "concrete_floor")
box("MidLanding", ST, (5.1, LF / 2 - 0.3, -18.05), (6.6, LF / 2, -15.15), "concrete_floor")
box("Spine", ST, (1.4, LF, -16.6), (5.1, 1.1, -16.5), "concrete_wall")
node("FlightUpper", "StaticBody3D", ST, {"script": stairs_script, "steps": "10", "width": "1.35", "material": M("concrete_floor")}, (2.1, 0, -15.825))
node("FlightLower", "StaticBody3D", ST, {"script": stairs_script, "steps": "10", "width": "1.45", "material": M("concrete_floor")}, (5.1, LF / 2, -17.325), roty(180))
node("SpiralStairs", "StaticBody3D", ST, {"script": E("Script", "scripts/spiral_stairs.gd"), "height": f"{-LF:g}",
     "step_material": M("metal_grey"), "rail_material": M("metal_rust")}, (SC[0], 0, SC[1]))

# ================= NEDRE PLAN =================
slab("Ceiling", LW, -8, 7.5, -28, -7, LC, -0.3, "concrete_ceiling", [STAIR, SPIRAL])
box("Floor", LW, (-8, LF - 0.3, -28), (7.5, LF, -7), "concrete_floor")
lw = dict(parent=LW, door_parent=LD)
wall("CorridorEnd", "z", -9, -1.25, 1.25, LF, LC, **lw)
wall("CorridorLeft", "x", -1.25, -22, -15, LF, LC, doors=[-18.5], open_angle=100, **lw)
wall("CorridorLeftSpiral", "x", -1.25, -15, -9, LF, LC, doors=[-13.9], leaf=False, **lw)
wall("CorridorRightStair", "x", 1.25, -22, -15, LF, LC, doors=[-17.3], leaf=False, **lw)
wall("CorridorRight", "x", 1.25, -15, -9, LF, LC, doors=[-11.5], open_angle=-100, **lw)
wall("ArchiveFront", "z", -22, -3, 3, LF, LC, doors=[0], open_angle=100, **lw)
wall("SpiralRoom", "x", -6.25, -15, -10, LF, LC, **lw); wall("SpiralRoom", "z", -10, -6.25, -1.25, LF, LC, **lw)
wall("Command", "z", -15, -7.25, -1.25, LF, LC, **lw); wall("Command", "x", -7.25, -21, -15, LF, LC, **lw); wall("Command", "z", -21, -7.25, -1.25, LF, LC, **lw)
wall("Filter", "x", 6.25, -14, -9, LF, LC, **lw); wall("Filter", "z", -9, 1.25, 6.25, LF, LC, **lw); wall("Filter", "z", -14, 1.25, 6.25, LF, LC, **lw)
wall("Archive", "x", -3, -27, -22, LF, LC, **lw); wall("Archive", "x", 3, -27, -22, LF, LC, **lw); wall("Archive", "z", -27, -3, 3, LF, LC, **lw)

sy = LF + 2.3
sign("LEDNINGSCENTRAL", (-1.09, sy, -18.5), 90, LS, 44); sign("SKYDDSFILTER", (1.09, sy, -11.5), -90, LS, 44)
sign("ARKIV", (0, sy, -21.84), 0, LS); sign("TRAPPA\\nÖVRE PLAN", (1.09, sy, -17.3), -90, LS, 36)
sign("SPIRALTRAPPA\\nÖVRE PLAN", (-1.09, sy, -13.9), 90, LS, 36); sign("NEDRE PLAN", (0, LF + 1.7, -9.16), 180, LS, 44)
sign("VID GASLARM:\\nSTÄNG VENTILER\\nSTARTA FLÄKT", (6.09, LF + 1.7, -11.5), -90, LS, 36)
sign("TYSTNAD\\nUNDER SAMBAND", (-7.09, LF + 2.1, -19.5), 90, LS, 36)

P = LP
for x in (-1.0, 0.98):
    cyl("Pipe", P, (x, LC - 0.22, -15.5), 0.06, 12.6, "metal_rust", ROTX90, False)
# Spiraltrappans rum
prop("Barrel", "Barrel_02", (-5.7, LF, -10.6), 30); prop("Crate", "wooden_crate_02", (-1.9, LF, -10.7), 80)
# Ledningscentral
prop("MapTable", "metal_office_desk", (-4.2, LF, -17.55), 0); prop("MapTable", "metal_office_desk", (-4.2, LF, -18.5), 180)
prop("Chair", "SchoolChair_01", (-4.8, LF, -16.7), 10); prop("Chair", "SchoolChair_01", (-3.6, LF, -19.4), 170)
prop("Chair", "SchoolChair_01", (-2.8, LF, -18.0), -80)
prop("Chalkboard", "standing_chalkboard_01", (-6.5, LF, -18.2), 90)
prop("Radio", "vintage_radio_transceiver", (-4.9, LF + 0.79, -18.5), 200); prop("Binoculars", "binoculars", (-3.5, LF + 0.84, -17.5), 40)
prop("Notepads", "office_notepads", (-4.4, LF + 0.79, -17.4), 15); prop("Binder", "binder_notebook", (-3.7, LF + 0.79, -18.6), -20)
prop("DeskLamp", "desk_lamp_arm_01", (-5.0, LF + 0.79, -17.6), -60)
prop("WallClock", "wall_clock", (-4.2, LF + 1.9, -20.82), 180)
prop("FilingCabinet", "drawer_cabinet", (-2.2, LF, -15.45), 180); prop("FilingCabinet", "drawer_cabinet", (-6.4, LF, -15.45), 180)
prop("Stool", "metal_stool_01", (-6.6, LF, -20.3))
note(P, (-3.9, LF + 0.79, -18.3), -15, "Sambandsorder nr 7",
     "HEMLIG\n\nPassning på ordinarie frekvens varje hel timme. Vid utebliven kontakt i tre pass: övergå till reservfrekvens och meddela vakthavande.\n\nKartbordet får inte lämnas obevakat. Lägeskartan förstörs enligt särskild order om anläggningen utryms.\n\nKaffe kokas INTE på sambandsutrustningen.\n\n– Kn Bergström")
# Skyddsfilter
for z in (-10.2, -12.0):
    f = node("FilterUnit", "Node3D", P, pos=(5.2, LF, z))
    box("Base", f, (-0.6, 0, -0.6), (0.6, 0.12, 0.6), "metal_rust")
    cyl("Drum", f, (0, 0.92, 0), 0.55, 1.6, "metal_green")
    cyl("Duct", f, (0, 2.16, 0), 0.16, 0.88, "metal_grey", I, False)
    cyl("Inlet", f, (-0.75, 0.5, 0), 0.12, 0.6, "metal_grey", ROTZ90, False)
cyl("DuctMain", P, (5.2, LC - 0.2, -11.5), 0.2, 4.6, "metal_grey", ROTX90, False)
box("FanHousing", P, (4.7, LF, -13.75), (5.7, LF + 0.9, -13.1), "metal_grey")
cyl("FanCrank", P, (4.55, LF + 0.6, -13.4), 0.2, 0.05, "metal_rust", ROTZ90, False)
prop("MedicalBox", "medical_box", (2.0, LF, -9.7), 30); prop("GasMask", "old_gas_mask", (2.8, LF + 0.75, -9.2), 0)
prop("Jerrycan", "metal_jerrycan_green", (1.8, LF, -13.4), 50); prop("Stool", "metal_stool_01", (3.6, LF, -13.2))
prop("Boots", "rubber_boots", (2.2, LF, -13.5), 80)
box("Shelf", P, (2.4, LF + 1.1, -13.84), (3.6, LF + 1.14, -13.55), "metal_grey")
note(P, (3.0, LF + 1.14, -13.7), 5, "Instruktion – skyddsfilter",
     "1. Vid flyglarm eller gaslarm stängs samtliga ventiler till det fria.\n\n2. Fläkten ställs om till FILTER. Saknas ström vevas fläkten för hand, två man, byte var tionde minut.\n\n3. Filtren räcker cirka 30 timmar vid full beläggning.\n\n4. Dörrar mellan planen hålls stängda.\n\nKontrollerat 1968-10-14. Nästa kontroll: ej angiven.")
# Arkiv
for z in (-23.2, -24.4, -25.6): prop("Rack", "worn_metal_rack", (-2.5, LF, z), 90)
for z in (-23.2, -24.4): prop("Rack", "worn_metal_rack", (2.5, LF, z), -90)
prop("CardboardBox", "cardboard_box_01", (1.9, LF, -26.2), 20); prop("CardboardBox", "cardboard_box_01", (2.3, LF + 0.36, -26.3), -30)
prop("CardboardBox", "cardboard_box_01", (2.5, LF, -25.7), 70); prop("MilitaryCrate", "wooden_military_crate", (0, LF, -26.4), 3)
prop("Projector", "filmstrip_projector_8mm", (0.1, LF + 0.42, -26.4), 100); prop("Suitcase", "vintage_suitcase", (-1.2, LF, -26.6), -10)
prop("AmmoBox", "ammo_box", (1.0, LF, -26.5), 60)

for z in (-12, -19): lamp("CorridorLamp", (0, LC - 0.04, z), LL, flicker=(z == -19))
lamp("CommandLamp", (-4.2, LC - 0.04, -18), LL); lamp("FilterLamp", (3.4, LC - 0.04, -11.5), LL)
lamp("ArchiveLamp", (0, LC - 0.04, -24.5), LL, flicker=True); lamp("SpiralLowerLamp", (-5.9, LC - 0.04, -14.4), LL, energy=1.0)
lamp("StairLowerLamp", (5.85, LF / 2 - 0.34, -16.6), LL, energy=1.2)

# ================= LJUD =================
A = "Level/Audio"
node("Ambient", "AudioStreamPlayer", A, {"stream": E("AudioStream", "audio/ambient_drone.wav"), "volume_db": "-12.0", "autoplay": "true"})
drip = E("AudioStream", "audio/drip.wav"); rs = E("Script", "scripts/random_sound.gd")
def dripper(name, pos, lo, hi):
    node(name, "AudioStreamPlayer3D", A, {"stream": drip, "volume_db": "-5.0", "unit_size": "5.0", "max_distance": "28.0", "script": rs,
         "min_interval": str(lo), "max_interval": str(hi)}, pos)
dripper("DripCorridor", (0.6, 0.1, -13.5), 1.5, 6.0); dripper("DripHall", (-3, 0.1, -27), 3.0, 9.0)
dripper("DripLower", (0.3, LF + 0.1, -20.5), 2.0, 7.0); dripper("DripStairwell", (6.0, LF + 0.1, -17.6), 4.0, 11.0)
node("GeneratorHum", "AudioStreamPlayer3D", A, {"stream": E("AudioStream", "audio/generator_hum.wav"), "unit_size": "6.0", "max_distance": "45.0"}, (0, 1, -29.5))

node("Player", None, ".", None, (0, 0.05, -1.6), I, E("PackedScene", "scenes/player.tscn"))
node("HUD", None, ".", None, None, I, E("PackedScene", "scenes/hud.tscn"))

subs = '''[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0, 0, 0, 1)
ambient_light_source = 2
ambient_light_color = Color(0.4, 0.47, 0.6, 1)
ambient_light_energy = 0.03
tonemap_mode = 2
ssao_enabled = true
ssao_intensity = 2.5
glow_enabled = true
glow_bloom = 0.05
volumetric_fog_enabled = true
volumetric_fog_density = 0.03
volumetric_fog_albedo = Color(0.8, 0.86, 0.92, 1)
adjustment_enabled = true
adjustment_saturation = 0.85

[sub_resource type="BoxShape3D" id="breaker_shape"]
size = Vector3(0.4, 0.6, 0.25)

[sub_resource type="BoxMesh" id="breaker_plate"]
size = Vector3(0.3, 0.5, 0.04)

[sub_resource type="BoxMesh" id="breaker_lever"]
size = Vector3(0.05, 0.3, 0.05)

[sub_resource type="BoxShape3D" id="note_shape"]
size = Vector3(0.3, 0.08, 0.38)
'''
w("scenes/main.tscn", "[gd_scene format=3]\n\n" + "\n".join(ext_lines) + "\n\n" + subs + "\n" + "\n".join(nodes))
print(len(nodes), "noder")
