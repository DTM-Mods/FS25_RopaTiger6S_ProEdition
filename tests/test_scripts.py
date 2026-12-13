"""Offline tests of the mod's five scripts (docs/specs: PAINT, TINT, BELT, PIPE, SAVE). Loads the real scripts, in
modDesc order, into Lua 5.1 (lupa; another Lua of lupa when 5.1 is missing) after tests/stubs.lua, runs the made-up
scenarios in tests/script_scenarios.lua, then runs the scripts on the real machines: the vehicle XML files and the
node trees and materials of their i3d files.

The engine stand-in for the i3d: every element below <Scene> is a node, a <Shape> a shape with the materials of its
materialIds; a material's diffuse map is its <Texture>, its custom maps and parameters are its <Custommap> and
<CustomParameter>; a shape "has the colorScale shader parameter" when one of its materials uses a custom shader.
Usage: python tests/test_scripts.py        (needs: pip install lupa)   exit code 0 = all passed"""
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
try:
    import lupa.lua51 as lupa_rt
except ImportError:  # lupa built without Lua 5.1: the default runtime (5.4/5.5, stricter)
    import lupa as lupa_rt

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(PROJ, "tests")
MOD = ET.parse(os.path.join(PROJ, "modDesc.xml")).getroot()
SCRIPTS = [s.get("filename") for s in MOD.findall("specializations/specialization")]
EXTRA = [s.get("filename") for s in MOD.findall("extraSourceFiles/sourceFile")]
# GIANTS Lua knows `continue`; same transformation as .github/ci/fs25_mod.py (line numbers stay)
CONTINUE_RE = re.compile(r"(?<![\w.:'\"])continue(?![\w])")

FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def lua_source(fn):
    with open(fn, encoding="utf-8") as fh:
        return CONTINUE_RE.sub("do end", fh.read())


# ------------------------------------------------------------------------------------------------ XML for the stubs
XMLS = []
KEY_PART = re.compile(r"^(\w+)(?:\((\d+)\))?$")


def xml_element(handle, key):
    root = XMLS[handle]
    elpath, _, attr = key.partition("#")
    parts = elpath.split(".")
    if parts[0] != root.tag:
        return None, attr
    el = root
    for part in parts[1:]:
        m = KEY_PART.match(part)
        if m is None:
            return None, attr
        kids = [c for c in el if c.tag == m.group(1)]
        i = int(m.group(2) or 0)
        if i >= len(kids):
            return None, attr
        el = kids[i]
    return el, attr


def py_xml_get(handle, key):
    el, attr = xml_element(int(handle), str(key))
    if el is None:
        return None
    return el.get(attr) if attr else el.text


def py_xml_has(handle, key):
    el, _ = xml_element(int(handle), str(key))
    return el is not None


def xml_from_string(text):
    XMLS.append(ET.fromstring(str(text)))
    return len(XMLS) - 1


def xml_from_file(rel):
    XMLS.append(ET.parse(os.path.join(PROJ, rel)).getroot())
    return len(XMLS) - 1


def new_runtime(before_scripts=""):
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    g = lua.globals()
    g.PY_XML_GET = py_xml_get
    g.PY_XML_HAS = py_xml_has
    g.xmlFromString = xml_from_string
    lua.execute(lua_source(os.path.join(TESTS, "stubs.lua")))
    if before_scripts:
        lua.execute(before_scripts)
    for rel in SCRIPTS:
        lua.execute(lua_source(os.path.join(PROJ, rel)))
    return lua


# ------------------------------------------------------------------------------------------------ the real machines
class Machine:
    """A vehicle XML and its i3d loaded into the Lua stand-ins."""

    def __init__(self, lua, xml_rel, i3d_rel, configurations):
        self.lua = lua
        self.g = lua.globals()
        self.xml = ET.parse(os.path.join(PROJ, xml_rel)).getroot()
        i3d = ET.parse(os.path.join(PROJ, i3d_rel)).getroot()
        files = {f.get("fileId"): f.get("filename") for f in i3d.iter("File")}
        self.mat_ids = {}
        self.mat_color = {}
        for m in i3d.iter("Material"):
            tex = m.find("Texture")
            custom = {c.get("name"): files.get(c.get("fileId")) for c in m.findall("Custommap")}
            params = {}
            for p in m.findall("CustomParameter"):
                vals = [float(x) for x in p.get("value").split()]
                params[p.get("name")] = lua.table_from(vals)
            d = {"diffuse": files.get(tex.get("fileId")) if tex is not None else None,
                 "custom": lua.table_from(custom), "params": lua.table_from(params),
                 "shader": m.get("customShaderId") is not None}
            self.mat_ids[m.get("materialId")] = self.g.newMaterial(lua.table_from(d))
            if "colorScale" in params:
                self.mat_color[self.mat_ids[m.get("materialId")]] = [float(x) for x in
                                                                     m.find("CustomParameter[@name='colorScale']")
                                                                     .get("value").split()]
        self.node_of = {}      # i3d element -> Lua node id
        self.names = {}        # Lua node id -> name
        self.component_of = {}  # Lua node id -> component index (0 based)
        comps = []
        for ci, el in enumerate(i3d.find("Scene")):
            comps.append(self.build(el, None, ci))
        mappings = {}
        top = list(i3d.find("Scene"))
        for mp in self.xml.iter("i3dMapping"):
            comp, rest = mp.get("node").split(">")
            el = top[int(comp)]
            for i in (rest.split("|") if rest else []):
                el = list(el)[int(i)]
            mappings[mp.get("id")] = self.node_of[el]
        self.mappings = mappings
        self.vehicle = self.g.makeVehicle(lua.table_from({
            "xmlFile": self.g.makeXml(xml_from_file(xml_rel)),
            "configurations": lua.table_from(configurations),
            "components": lua.table_from(comps),
            "mappings": lua.table_from(mappings),
            "baseDirectory": "MOD/",
            "configFileName": xml_rel}))

    def build(self, el, parent, ci):
        mats = []
        if el.tag == "Shape" and el.get("materialIds"):
            mats = [self.mat_ids[m.strip()] for m in el.get("materialIds").split(",")]
        node = self.g.newNode(el.get("name"), "SHAPE" if el.tag == "Shape" else el.tag, parent,
                              self.lua.table_from(mats))
        self.node_of[el] = node
        self.names[node] = el.get("name")
        self.component_of[node] = ci
        for c in el:
            self.build(c, node, ci)
        return node

    def material(self, node, slot):
        return self.g.getMaterial(node, slot)


def applied(g):
    out = []
    for a in g.APPLIED.values():
        out.append((a.config, int(a.node), int(a.slot), a.colorOnly))
    return out


def near(c, want):
    return all(abs(a - b) < 0.001 for a, b in zip(c[:3], want))


def paint_entries(xml):
    out = []
    for p in xml.findall("proPaint/paint"):
        out.append({"color": [float(x) for x in p.get("colorScale").split()], "config": p.get("configName", "baseColor"),
                    "nodes": p.get("nodes").split() if p.get("nodes") else None,
                    "skipFirst": p.get("skipFirst") == "true", "colorOnly": p.get("colorOnly") == "true"})
    return out


MACHINES = (("Tiger", "tiger6S.xml", "tiger6S.i3d"), ("header", "rrXL9/rrXL9.xml", "rrXL9/rrXL9.i3d"),
            ("trailer", "rrXLTrailer/rrXLTrailer.xml", "rrXLTrailer/rrXLTrailer.i3d"))


def test_paint_real():
    for who, xml_rel, i3d_rel in MACHINES:
        for options in (2, 1):
            lua = new_runtime()
            g = lua.globals()
            g.ProPaint.initSpecialization()
            for c in ("baseColor", "designColor", "rimColor"):
                g.colorMaterial(c)
            m = Machine(lua, xml_rel, i3d_rel, {"baseColor": options, "designColor": options})
            g.ProPaint.onLoadFinished(m.vehicle)
            got = applied(g)
            entries = paint_entries(m.xml)
            i3d_colors = list(m.mat_color.values())
            shapes = {n for n, name in m.names.items()}
            for e in entries:
                check(any(near(c, e["color"]) for c in i3d_colors),
                      "PAINT-330 %s: the colorScale %s is a material's colorScale in the i3d" % (who, e["color"]))
                for n in e["nodes"] or []:
                    check(n in m.names.values(), "PAINT-330 %s: the mesh %s is a shape in the i3d" % (who, n))
                hits = [a for a in got if a[0] == e["config"] and near(m.mat_color.get(m.material(a[1], a[2]), []),
                                                                       e["color"])
                        and (e["nodes"] is None or m.names[a[1]] in e["nodes"])]
                if options == 2 or not e["skipFirst"]:
                    check(len(hits) >= 1 and all(h[3] == e["colorOnly"] for h in hits),
                          "PAINT-330 %s, option %d: the entry %s (%s) paints at least one slot (%d)"
                          % (who, options, e["color"], e["config"], len(hits)))
                else:
                    check(not hits, "PAINT-310 PAINT-320 %s: Stock (option 1) leaves %s (%s) alone"
                          % (who, e["color"], e["config"]))
            if who == "Tiger":
                design = [a for a in got if a[0] == "designColor"]
                allowed = {n for e in entries if e["config"] == "designColor" for n in e["nodes"]}
                check(design and {m.names[a[1]] for a in design} <= allowed,
                      "PAINT-330 the Tiger's Mechanical Parts paints only the meshes it names (option %d)" % options)
                belts = {"loadingBelt", "unloadingBelt", "feederBelt", "bunkerBelt01", "bunkerBelt02", "bunkerBeltGround"}
                check(belts & {m.names[a[1]] for a in design} and "ropaTiger6Back_vis" in {m.names[a[1]] for a in design}
                      and "ropaTigerAdditional_vis" in {m.names[a[1]] for a in design},
                      "PAINT-300 Mechanical Parts reaches the belts, the main body and the extra parts (option %d)"
                      % options)


def test_paint_data():
    tiger, hdr, trl = (ET.parse(os.path.join(PROJ, x)).getroot() for _, x, _ in MACHINES)
    belts = "loadingBelt unloadingBelt feederBelt bunkerBelt01 bunkerBelt02 bunkerBeltGround"
    t = [dict(p.attrib) for p in tiger.findall("proPaint/paint")]
    check(t[:4] == [{"colorScale": "0.0399 0.0399 0.0399", "configName": "designColor", "colorOnly": "true", "nodes": belts},
                    {"colorScale": "0.012 0.012 0.012", "configName": "designColor", "colorOnly": "true", "nodes": belts},
                    {"colorScale": "0.15 0.15 0.15", "configName": "designColor", "colorOnly": "true",
                     "nodes": "ropaTiger6Back_vis"},
                    {"colorScale": "0.1027 0.1124 0.1353", "configName": "designColor", "colorOnly": "true",
                     "nodes": "ropaTigerAdditional_vis"}],
          "PAINT-300 the Tiger's Mechanical Parts entries: belts 0.0399 and 0.012, body 0.15, extra parts gray")
    yellow = [{"colorScale": "1.11 0.616 0", "configName": "baseColor", "colorOnly": "true", "skipFirst": "true"},
              {"colorScale": "0.9914 0.687 0", "configName": "baseColor", "colorOnly": "true", "skipFirst": "true"}]
    check(t[4:] == yellow, "PAINT-310 the Tiger's Main Color Theme: the two yellows, color only, not for Stock")
    h = [dict(p.attrib) for p in hdr.findall("proPaint/paint")]
    black = lambda a, b: [{"colorScale": a, "configName": "designColor", "colorOnly": "true", "skipFirst": "true"},
                          {"colorScale": b, "configName": "designColor", "colorOnly": "true", "skipFirst": "true"}]
    check(h[2:] == yellow, "PAINT-310 the header's Main Color Theme: the two yellows")
    check(h[:2] == black("0.012 0.012 0.012", "0.0316 0.0356 0.0461"), "PAINT-320 the header's Color Group #1 blacks")
    r = [dict(p.attrib) for p in trl.findall("proPaint/paint")]
    check(r[2:] == yellow[:1], "PAINT-310 the trailer's Main Color Theme: the first yellow")
    check(r[:2] == black("0.012 0.012 0.012", "0.0399 0.0399 0.0399"), "PAINT-320 the trailer's Color Group #1 blacks")


def test_tint_real():
    lua = new_runtime()
    g = lua.globals()
    g.WindowTint.initSpecialization()
    m = Machine(lua, "tiger6S.xml", "tiger6S.i3d", {"design": 4})
    before = {n: [m.material(n, i) for i in range(int(g.getNumOfMaterials(n)))] for n in m.names}
    g.WindowTint.onLoadFinished(m.vehicle)
    changed = {}
    for n, mats in before.items():
        for i, old in enumerate(mats):
            new = m.material(n, i)
            if new != old:
                changed[m.names[n]] = new
    want = {"windows_interior", "windowFront_interior", "rightWindow", "leftWindow", "frontWindow"}
    check(set(changed) == want, "TINT-200 the Dark tint changes exactly the five cab windows (%s)" % sorted(changed))
    copies = set(changed.values())
    check(len(copies) == 1 and g.MATERIALS[list(copies)[0]].diffuse == "MOD/textures/windowTintDark_diffuse.dds",
          "TINT-200 one shared copy with the Dark texture")
    check(len(list(g.LOG.values())) == 0, "TINT-200 no warning: the Tiger's glass is found")
    check(m.xml.find("windowTint").get("node") == "tiger6_front_component1"
          and m.component_of[m.mappings["tiger6_front_component1"]] == 0
          and m.mappings["tiger6_front_component1"] == int(m.vehicle.components[1].node),
          "TINT-200 the tint root is the front (cab) component")

    def is_glass(mat):
        d = g.MATERIALS[mat]
        return (d.diffuse is not None and "window_diffuse" in d.diffuse.lower() and d.custom["detailDiffuse"] is not None
                and "clear_diffuse" in d.custom["detailDiffuse"].lower())

    back_glass = [m.names[n] for n, mats in before.items() if m.component_of[n] == 1 and any(is_glass(x) for x in mats)]
    check(back_glass == ["oilWindow"] and not set(back_glass) & set(changed),
          "TINT-200 the glass on the back component (%s) stays clear" % back_glass)
    frame = [n for n in m.names if m.names[n] == "backWindows"]
    check(frame and before[frame[0]] == [m.material(frame[0], 0)], "TINT-200 the window frame backWindows stays")
    for design, tex in ((2, "Light"), (3, "Medium")):
        lua = new_runtime()
        g = lua.globals()
        g.WindowTint.initSpecialization()
        m = Machine(lua, "tiger6S.xml", "tiger6S.i3d", {"design": design})
        g.WindowTint.onLoadFinished(m.vehicle)
        files = [c.args[2] for c in g.CALLS.values() if c.fn == "setMaterialDiffuseMapFromFile"]
        check(files == ["MOD/textures/windowTint%s_diffuse.dds" % tex], "TINT-200 option %d tints with %s" % (design, tex))
    lua = new_runtime()
    g = lua.globals()
    g.WindowTint.initSpecialization()
    m = Machine(lua, "tiger6S.xml", "tiger6S.i3d", {"design": 1})
    g.WindowTint.onLoadFinished(m.vehicle)
    check(len(list(g.CALLS.values())) == 0, "TINT-200 Clear leaves the Tiger's glass alone")


def test_belts_real():
    lua = new_runtime()
    g = lua.globals()
    g.ProBeltMaterials.initSpecialization()
    for crop in ("SUGARBEET", "POTATO", "BEETROOT", "ONION"):
        for t in ("BELT_CROPDIRT", "BELT_CROPCLEAN"):
            g.gameBeltMaterial(crop, t)
    tiger = Machine(lua, "tiger6S.xml", "tiger6S.i3d", {})
    g.ProBeltMaterials.onLoad(tiger.vehicle)
    adds = [(g.FILL_TYPES[int(c.args[1])], c.args[2]) for c in g.CALLS.values() if c.fn == "addMaterial"]
    crops = ["CARROT", "PARSNIP", "GREENBEAN", "PEA", "SPINACH", "SUGARCANE", "PEAS"]
    check(adds == [(c, t) for c in crops for t in ("BELT_CROPDIRT", "BELT_CROPCLEAN")],
          "BELT-301 loading the Tiger registers dirt and clean materials for the seven crops")
    folder = {"CARROT": "carrot/carrot", "PARSNIP": "parsnip/parsnip", "GREENBEAN": "greenbean/greenbean",
              "PEA": "pea/pea", "SPINACH": "spinach/spinach", "SUGARCANE": "sugarcane/sugarCane", "PEAS": "pea/pea"}
    for c in crops:
        for t, part in (("BELT_CROPDIRT", "Dirt_diffuse"), ("BELT_CROPCLEAN", "Clean_diffuse")):
            mat = g.g_materialManager.getMaterial(g.g_materialManager, g.ft(c), t, 1)
            d = g.MATERIALS[mat]
            check(d.diffuse == "MOD/effects/belt/%s%s.dds" % (folder[c], part)
                  and d.normal == "MOD/effects/belt/%s_normal.dds" % folder[c]
                  and d.gloss == "MOD/effects/belt/%s_specular.dds" % folder[c],
                  "BELT-301 %s %s has the mod's textures" % (c, t))
    check(len([1 for l in g.LOG.values() if l.level != "info"]) == 0, "BELT-301 no warnings for the Tiger")
    holder = g.ProBeltMaterials.holderNode
    check(int(g.getNumOfChildren(holder)) == 14 and all(int(g.getNumOfChildren(g.getChildAt(holder, i))) == 0
                                                         for i in range(14)),
          "BELT-140 the Tiger's 14 materials sit on 14 childless hidden shapes")
    header = Machine(lua, "rrXL9/rrXL9.xml", "rrXL9/rrXL9.i3d", {})
    g.ProBeltMaterials.onLoad(header.vehicle)
    adds2 = [1 for c in g.CALLS.values() if c.fn == "addMaterial"]
    check(len(adds2) == 14, "BELT-120 BELT-301 loading the header after the Tiger makes nothing new")

    effect = lua.table_from({"node": g.getChildAt(g.ProBeltMaterials.holderNode, 0),
                             "materialType": "belt_cropClean"})
    check(g.ProBeltMaterials.applyToEffect(effect, g.ft("PEAS")),
          "BELT-301 the real material script applies the field pea belt material")


def test_no_safety_net():
    lua = new_runtime("MorphPositionEffect = nil")
    g = lua.globals()
    check(int(g.logged("warning", "ProBeltMaterials: MorphPositionEffect.setEffectTypeInfo not found, belt safety net "
                                  "not installed")) == 1 and g.MorphPositionEffect is None,
          "BELT-210 no setEffectTypeInfo: the warning, nothing installed")
    lua = new_runtime("MorphPositionEffect = {}")
    g = lua.globals()
    check(int(g.logged("warning", "belt safety net not installed")) == 1 and g.MorphPositionEffect.setEffectTypeInfo is None,
          "BELT-210 a MorphPositionEffect without setEffectTypeInfo: the warning, nothing installed")
    lua = new_runtime()
    g = lua.globals()
    check(int(g.logged("warning", "belt safety net not installed")) == 0, "BELT-210 with the game's class no warning")


# ------------------------------------------------------------------------------------------------ save compatibility
LEGACY = "FS25_RopaTiger6S_ProEdition"
COMPAT_WORLD = r"""
VehicleSystem = {}
ORIGINAL_CALLS = {}
function VehicleSystem.loadVehicleFromXML(self, xmlFile, key, a, b)
    table.insert(ORIGINAL_CALLS, {self = self, xmlFile = xmlFile, key = key, a = a, b = b})
    return "loaded", "second"
end
ORIGINAL_LOAD = VehicleSystem.loadVehicleFromXML
function isOriginal() return VehicleSystem.loadVehicleFromXML == ORIGINAL_LOAD end
STORE_ITEMS = {}
g_storeManager = {getItemByXMLFilename = function(self, f)
    if STORE_ITEMS[f] then return {xmlFilename = f} end
    return nil
end}
NetworkUtil = {convertFromNetworkFilename = function(f) return (string.gsub(f, "^%$moddir%$", "MODS/")) end}
function savedVehicle(filename)
    local v = {["vehicles.vehicle(3)#filename"] = filename, ["vehicles.vehicle(3)#modName"] = "OLD",
               ["vehicles.vehicle(3)#id"] = "7"}
    return {values = v, getValue = function(self, k) return self.values[k] end,
            setValue = function(self, k, val) self.values[k] = val end}
end
function loadSaved(filename)
    local xml = savedVehicle(filename)
    local r1, r2 = VehicleSystem.loadVehicleFromXML("SYSTEM", xml, "vehicles.vehicle(3)", "argA", "argB")
    return xml, r1, r2
end
"""


def compat_runtime(mod_name, store_items=()):
    lua = lupa_rt.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(lua_source(os.path.join(TESTS, "stubs.lua")))
    lua.execute(COMPAT_WORLD)
    g = lua.globals()
    g.g_currentModName = mod_name
    for item in store_items:
        g.STORE_ITEMS[item] = True
    for rel in EXTRA:
        lua.execute(lua_source(os.path.join(PROJ, rel)))
    return lua


def test_save_compat():
    check(EXTRA == ["scripts/RopaLegacySaveCompatibility.lua"], "SAVE-010 modDesc loads the script as its extra source")
    for name in (LEGACY, None, ""):
        g = compat_runtime(name).globals()
        check(g.isOriginal() is True,
              "SAVE-020 under the zip name (mod name %r) the game's loader stays its own" % name)
    new = "FS25_Ropa_Tiger6S_PRX"
    paths = ("tiger6S.xml", "rrXL9/rrXL9.xml", "rrXLTrailer/rrXLTrailer.xml")
    g = compat_runtime(new, ["MODS/%s/%s" % (new, p) for p in paths]).globals()
    check(g.isOriginal() is False, "SAVE-030 under another name the loader is wrapped")
    for p, saved in (("tiger6S.xml", "$moddir$%s/tiger6S.xml" % LEGACY),
                     ("rrXL9/rrXL9.xml", "$moddir$%s\\rrXL9\\rrXL9.xml" % LEGACY),
                     ("rrXLTrailer/rrXLTrailer.xml", "$moddir$%s/rrXLTrailer/rrXLTrailer.xml" % LEGACY)):
        xml, r1, r2 = g.loadSaved(saved)
        v = xml["values"]
        check(v["vehicles.vehicle(3)#filename"] == "$moddir$%s/%s" % (new, p)
              and v["vehicles.vehicle(3)#modName"] == new and v["vehicles.vehicle(3)#id"] == "7",
              "SAVE-030 %s of the old mod loads from the running mod (got %s)" % (saved, v["vehicles.vehicle(3)#filename"]))
        check(int(g.logged("info", "%s: loading existing Ropa '%s' from renamed mod '%s'" % (new, p, LEGACY))) == 1,
              "SAVE-030 the info line for %s" % p)
        check((r1, r2) == ("loaded", "second"), "SAVE-050 the game's result is returned for %s" % p)
    calls = list(g.ORIGINAL_CALLS.values())
    check(len(calls) == 3 and all(c.self == "SYSTEM" and c.key == "vehicles.vehicle(3)" and c.a == "argA"
                                  and c.b == "argB" for c in calls),
          "SAVE-050 every call goes on to the game's loader with the same arguments")
    for other in ("$moddir$FS25_SomeOtherMod/tiger6S.xml", "$moddir$%s/rrXL9MK2/rrXL9_MK2.xml" % LEGACY,
                  "$moddir$%s/rrXL9/other.xml" % LEGACY, "data/vehicles/ropa/tiger6S/tiger6S.xml", None):
        xml, r1, _ = g.loadSaved(other)
        check(xml["values"]["vehicles.vehicle(3)#filename"] == other
              and xml["values"]["vehicles.vehicle(3)#modName"] == "OLD" and r1 == "loaded",
              "SAVE-030 %r is left alone" % other)
    check(len(list(g.ORIGINAL_CALLS.values())) == 8, "SAVE-050 the left-alone vehicles load through the game's loader too")
    # SAVE-040 the old mod is loaded too / no replacement store item
    g = compat_runtime(new, ["MODS/%s/tiger6S.xml" % LEGACY, "MODS/%s/tiger6S.xml" % new]).globals()
    xml, _, _ = g.loadSaved("$moddir$%s/tiger6S.xml" % LEGACY)
    check(xml["values"]["vehicles.vehicle(3)#filename"] == "$moddir$%s/tiger6S.xml" % LEGACY
          and int(g.logged("info", "loading existing Ropa")) == 0,
          "SAVE-040 with the old mod loaded too, the vehicle stays with the old mod")
    g = compat_runtime(new, []).globals()
    xml, r1, _ = g.loadSaved("$moddir$%s/rrXL9/rrXL9.xml" % LEGACY)
    check(xml["values"]["vehicles.vehicle(3)#filename"] == "$moddir$%s/rrXL9/rrXL9.xml" % LEGACY and r1 == "loaded"
          and int(g.logged("error", "%s: cannot migrate existing Ropa 'rrXL9/rrXL9.xml': replacement store item is "
                                    "unavailable" % new)) == 1,
          "SAVE-040 no store item in the running mod: the error, nothing changed")
    # SAVE-070 the MK2's old folder 'RRXL9 MK2/' (1.3.1.0, live from 2026-11-22) -> 'rrXL9MK2/'
    g = compat_runtime(new, ["MODS/%s/rrXL9MK2/rrXL9_MK2.xml" % new]).globals()
    for saved in ("$moddir$%s/RRXL9 MK2/rrXL9_MK2.xml" % new, "$moddir$%s\\RRXL9 MK2\\rrXL9_MK2.xml" % new):
        xml, r1, r2 = g.loadSaved(saved)
        v = xml["values"]
        check(v["vehicles.vehicle(3)#filename"] == "$moddir$%s/rrXL9MK2/rrXL9_MK2.xml" % new
              and v["vehicles.vehicle(3)#modName"] == "OLD" and (r1, r2) == ("loaded", "second"),
              "SAVE-070 %r loads from the MK2's new folder, modName kept (got %s)" % (saved, v["vehicles.vehicle(3)#filename"]))
    check(int(g.logged("info", "%s: loading existing Ropa 'RRXL9 MK2/rrXL9_MK2.xml' from its new folder "
                               "'rrXL9MK2/rrXL9_MK2.xml'" % new)) == 2, "SAVE-070 the info line")
    for other in ("$moddir$%s/RRXL9 MK2/other.xml" % new, "$moddir$FS25_SomeOtherMod/RRXL9 MK2/rrXL9_MK2.xml",
                  "$moddir$%s/rrXL9MK2/rrXL9_MK2.xml" % new):
        xml, _, _ = g.loadSaved(other)
        check(xml["values"]["vehicles.vehicle(3)#filename"] == other, "SAVE-070 %r is left alone" % other)
    g = compat_runtime(new, []).globals()
    xml, r1, _ = g.loadSaved("$moddir$%s/RRXL9 MK2/rrXL9_MK2.xml" % new)
    check(xml["values"]["vehicles.vehicle(3)#filename"] == "$moddir$%s/RRXL9 MK2/rrXL9_MK2.xml" % new and r1 == "loaded"
          and int(g.logged("error", "%s: cannot move existing Ropa 'RRXL9 MK2/rrXL9_MK2.xml': store item "
                                    "'rrXL9MK2/rrXL9_MK2.xml' is unavailable" % new)) == 1,
          "SAVE-070 no MK2 store item: the error, nothing changed")
    g = compat_runtime(LEGACY, ["MODS/%s/rrXL9MK2/rrXL9_MK2.xml" % LEGACY]).globals()
    check(g.isOriginal() is True, "SAVE-070 under the old zip name nothing is hooked (SAVE-020)")
    with open(os.path.join(PROJ, EXTRA[0]), encoding="utf-8") as fh:
        code = "\n".join(l.split("--")[0] for l in fh.read().splitlines())
    check(not any(w in code for w in ("saveXMLFile", "saveToXMLFile", "createXMLFile", "io.open", "io.write")),
          "SAVE-050 the script writes no file")


def run_scenarios():
    lua = new_runtime()
    lua.execute(lua_source(os.path.join(TESTS, "script_scenarios.lua")))
    g = lua.globals()
    for msg in g.FAILED.values():
        FAILS.append(msg)
        print("FAIL " + msg)
    COUNT[0] += int(g.CHECKS)
    check(int(g.CHECKS) > 90, "the Lua scenarios ran (%d checks)" % int(g.CHECKS))


def main():
    for t in (run_scenarios, test_paint_real, test_paint_data, test_tint_real, test_belts_real, test_no_safety_net,
              test_save_compat):
        try:
            t()
        except Exception as e:  # a Lua error is a failure, the other tests still run
            FAILS.append("%s crashed: %s" % (t.__name__, e))
            print("FAIL %s crashed: %s" % (t.__name__, e))
    print("test_scripts: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
