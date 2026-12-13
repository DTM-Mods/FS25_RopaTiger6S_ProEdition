"""Offline checks of the mod's data: modDesc.xml, the three vehicle XML files, their i3d files, the sound XML, the
images and the build settings, against docs/specs (MOD, STORE, CFG, TIGER, HDR, TRL, TINT, BELT). Standard library
plus pillow (for the tint textures' pixels).
Usage: python tests/test_data.py        exit code 0 = all passed"""
import fnmatch
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


MD = ET.parse(path("modDesc.xml")).getroot()
TIGER = ET.parse(path("tiger6S.xml")).getroot()
HDR = ET.parse(path("rrXL9", "rrXL9.xml")).getroot()
TRL = ET.parse(path("rrXLTrailer", "rrXLTrailer.xml")).getroot()
MK2 = ET.parse(path("rrXL9MK2", "rrXL9_MK2.xml")).getroot()
COMPAT = "scripts/RopaLegacySaveCompatibility.lua"
I3D = {"tiger": ET.parse(path("tiger6S.i3d")).getroot(),
       "hdr": ET.parse(path("rrXL9", "rrXL9.i3d")).getroot(),
       "trl": ET.parse(path("rrXLTrailer", "rrXLTrailer.i3d")).getroot()}
CROPS = "sugarBeet beetroot potato carrot parsnip greenBean pea spinach onion sugarCane peas"
ROPA = ["ROPA_YELLOW", "ROPA_BLUE", "ROPA_GRAY", "ROPA_GRAY1", "ROPA_DARKGRAY", "ROPA_BLACK1", "ROPA_BLACK2"]


def modignore():
    return [l.strip() for l in read(".modignore").splitlines() if l.strip() and not l.strip().startswith("#")]


IGNORED = modignore()


def shipped(rel):
    """True when the file exists and the build doesn't leave it out (.modignore)."""
    return os.path.isfile(path(rel)) and not any(fnmatch.fnmatch(rel, p) for p in IGNORED)


def dds(rel):
    """(width, height, mipmaps, fourcc) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(128)
    assert head[:4] == b"DDS ", rel
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    return w, h, mips, fourcc


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


def store(veh):
    return veh.find("storeData")


def attrs(el):
    return dict(el.attrib) if el is not None else None


def anim(veh, name):
    found = [a for a in veh.iter("animation") if a.get("name") == name]
    return found[0] if found else None


# ------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "Ropa Tiger S PRX", "MOD-010 the mod list title")
    check(MD.findtext("author") == "DTM Mods, PropaineX", "MOD-010 the author is 'DTM Mods, PropaineX'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_tiger6S.dds", "MOD-040 the mod icon is icon_tiger6S.dds")
    check(shipped(icon) and dds(icon) == (512, 512, 0, b"DXT1"), "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["tiger6S.xml", "rrXL9/rrXL9.xml", "rrXLTrailer/rrXLTrailer.xml", "rrXL9MK2/rrXL9_MK2.xml"],
          "MOD-050 four store items in order: Tiger, header, trailer, RRXL9 MK2")
    specs = [attrs(s) for s in MD.findall("specializations/specialization")]
    check(specs == [{"name": "windowTint", "className": "WindowTint", "filename": "scripts/WindowTint.lua"},
                    {"name": "proPaint", "className": "ProPaint", "filename": "scripts/ProPaint.lua"},
                    {"name": "proBeltMaterials", "className": "ProBeltMaterials",
                     "filename": "scripts/ProBeltMaterials.lua"},
                    {"name": "pipeBeltStop", "className": "PipeBeltStop", "filename": "scripts/PipeBeltStop.lua"}],
          "MOD-060 four specializations, each from its own script")
    types = {t.get("name"): t for t in MD.findall("vehicleTypes/type")}
    want = {"ropaTigerPro": ("combineDrivable", ["windowTint", "proPaint", "proBeltMaterials", "pipeBeltStop"]),
            "ropaHeaderPro": ("cutterFruitPreparer", ["proPaint", "proBeltMaterials"]),
            "ropaHeaderTrailerPro": ("dynamicMountAttacherTrailer", ["proPaint"])}
    check(sorted(types) == sorted(want), "MOD-070 three vehicle types")
    for name, (parent, sp) in want.items():
        t = types.get(name)
        check(t is not None and t.get("parent") == parent and t.get("className") == "Vehicle"
              and t.get("filename") == "$dataS/scripts/vehicles/Vehicle.lua"
              and [s.get("name") for s in t.findall("specialization")] == sp,
              "MOD-070 %s = %s + %s, class Vehicle" % (name, parent, sp))
    check(TIGER.get("type") == "ropaTigerPro" and HDR.get("type") == "ropaHeaderPro"
          and TRL.get("type") == "ropaHeaderTrailerPro", "MOD-070 the three vehicle XML files use these types")
    check(MD.find("l10n") is None and MD.find("inputBinding") is None and MD.find("actions") is None,
          "MOD-080 no l10n, input bindings or actions")
    extra = [s.get("filename") for s in MD.findall("extraSourceFiles/sourceFile")]
    check(extra == [COMPAT] and len(MD.findall("extraSourceFiles")) == 1,
          "MOD-080 SAVE-010 the only extra source file is the save compatibility script (got %s)" % extra)
    check(not os.path.isdir(path("translations")) and not os.path.isdir(path("l10n")), "MOD-080 no l10n folder")
    for f in ("WindowTint", "ProPaint", "ProBeltMaterials", "PipeBeltStop", "RopaLegacySaveCompatibility"):
        lua = read("scripts/%s.lua" % f)
        code = "\n".join(l.split("--")[0] for l in lua.splitlines())
        check("addConsoleCommand" not in code and "registerActionEvent" not in code and "InputAction" not in code,
              "MOD-080 %s adds no console commands and no key actions" % f)
        for word in ("InitEventClass", "streamWrite", "streamRead", "broadcastEvent", "sendEvent(",
                     "saveToXMLFile", "registerSavegameXMLPaths", "raiseDirtyFlags", "onWriteStream",
                     "onReadStream"):
            check(word not in code, "MOD-090 %s has no %s (no events or savegame data of its own)" % (f, word))
    for veh in (TIGER, HDR, TRL):
        check(veh.find("baseColorConfigurations") is not None, "MOD-090 colors are the game's configurations")
    check(TIGER.find("fillUnit/fillUnitConfigurations") is not None
          and TIGER.find("motorized/motorConfigurations") is not None
          and TIGER.find("designConfigurations") is not None, "MOD-090 tank, engine, tint are game configurations")


def tiger_template():
    t_price = int(store(TIGER).findtext("price"))
    hp_std, hp_pro = [int(m.get("hp")) for m in TIGER.findall("motorized/motorConfigurations/motorConfiguration")]
    vmax = int(store(TIGER).findtext("specs/maxSpeed"))
    work = int(TIGER.find("base/speedLimit").get("value"))
    caps = [int(c.find("fillUnits/fillUnit").get("capacity"))
            for c in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration")]
    h_price = int(store(HDR).findtext("price"))
    width = store(HDR).findtext("specs/workingWidth")
    h_work = int(HDR.find("base/speedLimit").get("value"))
    r_price = int(store(TRL).findtext("price"))
    return t_price, hp_std, hp_pro, vmax, work, caps, h_price, width, h_work, r_price


def test_description():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    blocks_en = d_en.strip().split("\n\n")[:4]
    blocks_de = d_de.strip().split("\n\n")[:4]
    keys_en = [[l.split(":")[0] for l in b.splitlines()] for b in blocks_en]
    check(keys_en == [["Tiger 6S ProEdition", "Category", "Price", "Power", "Max. speed", "Working speed", "Capacity"],
                      ["RR-XL 9x45 ProEdition", "Category", "Price", "Working width", "Working speed"],
                      ["RR-XL 9x45 header trailer ProEdition", "Category", "Price"],
                      ["RRXL9 MK2", "Category", "Price", "Working width", "Working speed"]],
          "MOD-100 the English description starts with the four vehicle templates in order")
    keys_de = [[l.split(":")[0] for l in b.splitlines()] for b in blocks_de]
    check(keys_de == [["Tiger 6S ProEdition", "Shopkategorie", "Preis", "Leistung", "Höchstgeschwindigkeit",
                       "Arbeitsgeschwindigkeit", "Kapazität"],
                      ["RR-XL 9x45 ProEdition", "Shopkategorie", "Preis", "Arbeitsbreite", "Arbeitsgeschwindigkeit"],
                      ["RR-XL 9x45 Schneidwerkswagen ProEdition", "Shopkategorie", "Preis"],
                      ["RRXL9 MK2", "Shopkategorie", "Preis", "Arbeitsbreite", "Arbeitsgeschwindigkeit"]],
          "MOD-100 the German description has the same blocks and lines")
    check(len(blocks_en) == len(blocks_de) == 4
          and blocks_en[0].splitlines()[0] == blocks_de[0].splitlines()[0] == store(TIGER).findtext("name")
          and blocks_en[1].splitlines()[0] == blocks_de[1].splitlines()[0] == store(HDR).findtext("name")
          and blocks_en[3].splitlines()[0] == blocks_de[3].splitlines()[0] == store(MK2).findtext("name"),
          "MOD-100 the block titles are the shop names")
    t_price, hp_std, hp_pro, vmax, work, caps, h_price, width, h_work, r_price = tiger_template()
    m_price = int(store(MK2).findtext("price"))
    m_width = store(MK2).findtext("specs/workingWidth")
    m_work = int(MK2.find("base/speedLimit").get("value"))

    def de_num(n):
        return "{:,}".format(n).replace(",", ".")

    want_en = [["Tiger 6S ProEdition", "Category: Beet Harvesters", "Price: ${:,}".format(t_price),
                "Power: %d hp (%d hp with the Tiger ProEdition engine)" % (hp_std, hp_pro),
                "Max. speed: %d kph" % vmax, "Working speed: %d kph" % work,
                "Capacity: {:,} l (Boosted tank {:,} l, Extreme tank {:,} l)".format(*caps)],
               ["RR-XL 9x45 ProEdition", "Category: Beet Harvester Headers", "Price: ${:,}".format(h_price),
                "Working width: %s m" % width, "Working speed: %d kph" % h_work],
               ["RR-XL 9x45 header trailer ProEdition", "Category: Beet Harvester Headers",
                "Price: ${:,}".format(r_price)],
               ["RRXL9 MK2", "Category: Beet Harvester Headers", "Price: ${:,}".format(m_price),
                "Working width: %s m" % m_width, "Working speed: %d kph" % m_work]]
    check([b.splitlines() for b in blocks_en] == want_en, "MOD-110 the English template figures match the data")
    want_de = [["Tiger 6S ProEdition", "Shopkategorie: Rübenroder", "Preis: %s €" % de_num(t_price),
                "Leistung: %d PS (%d PS mit dem Motor Tiger ProEdition)" % (hp_std, hp_pro),
                "Höchstgeschwindigkeit: %d km/h" % vmax, "Arbeitsgeschwindigkeit: %d km/h" % work,
                "Kapazität: %s l (Bunker Boosted %s l, Bunker Extreme %s l)" % tuple(de_num(c) for c in caps)],
               ["RR-XL 9x45 ProEdition", "Shopkategorie: Rübenroder-Schneidwerke", "Preis: %s €" % de_num(h_price),
                "Arbeitsbreite: %s m" % width.replace(".", ","), "Arbeitsgeschwindigkeit: %d km/h" % h_work],
               ["RR-XL 9x45 Schneidwerkswagen ProEdition", "Shopkategorie: Rübenroder-Schneidwerke",
                "Preis: %s €" % de_num(r_price)],
               ["RRXL9 MK2", "Shopkategorie: Rübenroder-Schneidwerke", "Preis: %s €" % de_num(m_price),
                "Arbeitsbreite: %s m" % m_width.replace(".", ","), "Arbeitsgeschwindigkeit: %d km/h" % m_work]]
    check([b.splitlines() for b in blocks_de] == want_de, "MOD-110 the German template figures match the data")
    check((t_price, hp_std, hp_pro, vmax, work, caps, h_price, width, h_work, r_price)
          == (699000, 796, 996, 40, 15, [43000, 57500, 63000], 79000, "5.5", 15, 9000),
          "MOD-110 the data behind the template: 699000, 796/996 hp, 40, 15, 43/57.5/63 m3, 79000, 5.5, 15, 9000")
    check((m_price, m_width, m_work) == (139000, "9.45", 15) and store(MK2).findtext("category") == "beetHarvesterCutters",
          "MOD-110 the MK2 data behind the template: 139000, 9.45 m, 15 km/h, Beet Harvester Headers")
    check("$" not in d_de.split("\nChangelog")[0], "MOD-110 the German prices are in euros")
    check(store(TIGER).findtext("category") == "beetHarvesters"
          and store(HDR).findtext("category") == store(TRL).findtext("category") == "beetHarvesterCutters",
          "MOD-110 the categories behind 'Beet Harvesters' and 'Beet Harvester Headers'")
    body = d_en.split("Changelog")[0]
    for words in ("sugar beet, beetroot, potatoes, carrots, parsnips, green beans, peas, spinach, onions and sugar cane",
                  "Normal 43 m³", "Boosted 57.5 m³", "Extreme 63 m³", "996 hp Tiger ProEdition engine",
                  "window tint (Light, Medium or Dark)", "side logo and rear logo", "main color theme",
                  "mechanical parts color", "rim color", "black color group (#1)",
                  "the trailer also has a rim color", "every player needs the mod",
                  "RRXL9 MK2: a wider header with folding wings, 21 rows over 9.45 m"):
        check(words in body, "MOD-121 the English description says '%s'" % words)
    check("field peas" in body and "elf Fr" in d_de and "Felderbsen" in d_de,
          "MOD-121 both descriptions include field peas and eleven crops")
    version = MD.findtext("version")
    for lang, text in (("en", d_en), ("de", d_de)):
        last = text.strip().split("\n\n")[-1]
        check(last.startswith("Changelog %s:" % version), "MOD-130 %s ends with the changelog of %s" % (lang, version))


def test_docs():
    version = MD.findtext("version")
    notes = re.findall(r"^## ([\d.]+)", read("PATCH_NOTES.md"), re.M)
    check(notes and notes[0] == version, "MOD-150 PATCH_NOTES.md lists the current version %s first" % version)
    readme = read("README.md")
    caps = [c.find("fillUnits/fillUnit").get("capacity")
            for c in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration")]
    names = [c.get("name") for c in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration")]
    want = ", ".join("%s %s m³" % (n, ("%g" % (float(c) / 1000))) for n, c in zip(names, caps))
    check(names == ["Normal", "Boosted", "Extreme"] and "three tanks (%s)" % want in readme,
          "MOD-160 the README names the three tanks with their sizes (%s)" % want)
    m = re.search(r"(\d+) hp Tiger ProEdition engine", readme)
    hp = {c.get("name"): c.get("hp") for c in TIGER.findall("motorized/motorConfigurations/motorConfiguration")}
    check(m is not None and m.group(1) == hp.get("Tiger ProEdition"), "MOD-160 the README's 996 hp engine")
    tints = [c.get("name").split(" ")[0] for c in TIGER.findall("designConfigurations/designConfiguration")][1:]
    check("(%s, %s or %s)" % tuple(tints) in readme, "MOD-160 the README's window tints Light, Medium or Dark")


def test_modhub_sheet():
    from PIL import Image
    sheet = read("modhub/README.md")
    title = en(MD.find("title"))
    rows = dict(re.findall(r"^\| ([^|]+?) \| ([^|]+?) \|$", sheet, re.M))
    check(all(rows.get("Title %s" % lang) == title for lang in ("English", "German", "French"))
          and all(re.search(r"^## Title %s\n```text\n%s\n```" % (lang, re.escape(title)), sheet, re.M)
                  for lang in ("English", "German", "French")),
          "MOD-170 the ModHub sheet gives modDesc's title for English, German and French")
    check(rows.get("Author") == MD.findtext("author"), "MOD-170 the ModHub sheet names modDesc's author")
    boxes = " ".join("`%s`" % d for d in MD.findtext("version").split("."))
    check(rows.get("Version") == boxes, "MOD-170 the ModHub sheet gives modDesc's version %s (got %s)"
          % (boxes, rows.get("Version")))
    for lang, text in (("English", en(MD.find("description"))), ("German", de(MD.find("description")))):
        body = text.strip().split("\n\nChangelog")[0].strip()
        m = re.search(r"^## Description %s\n```text\n(.*?)\n```" % lang, sheet, re.M | re.S)
        check(m is not None and m.group(1).strip() == body,
              "MOD-170 the ModHub sheet's %s description is modDesc's without the changelog" % lang)
    check(Image.open(path("modhub", "icon_512.png")).size == (512, 512), "MOD-170 the ModHub icon is 512x512")
    shots = sorted(f for f in os.listdir(path("modhub", "screenshots")) if f.endswith(".jpg"))
    check(shots == ["%d.jpg" % i for i in range(1, 7)]
          and all(Image.open(path("modhub", "screenshots", f)).size == (1600, 900) for f in shots),
          "MOD-170 six ModHub screenshots 1.jpg to 6.jpg, 1600x900")
    check(sheet.splitlines()[0] == "# ModHub upload: %s" % title, "MOD-180 the sheet's title line is modDesc's title")
    before = sheet.split("## Before uploading", 1)[-1]
    check("## Before uploading" in sheet and '("%s")' % title in before, "MOD-180 the notes name the mod by its title")
    check("textures and sounds are copied" not in before and "loaded from the game (`$data`), not copied" in before,
          "MOD-180 the notes say the identical textures load from the game, not copied into the mod")
    check("RRXL9 MK2" in before and "model of its own" in before, "MOD-180 the notes say the RRXL9 MK2 is a model of its own")


def test_zip():
    build = read(".github/workflows/build.yml")
    readme = read("README.md")
    check(re.findall(r"^\s*zip-name:\s*(\S+)", build, re.M) == ["FS25_Ropa_Tiger6S_PRX"]
          and "github.com/DTM-Mods/FS25_RopaTiger6S_ProEdition/releases" in readme
          and "Download `FS25_Ropa_Tiger6S_PRX.zip`" in readme,
          "MOD-201 zip-name FS25_Ropa_Tiger6S_PRX, the live name; the README tells players that name")
    text = read(".modignore")
    identical = [l.strip() for l in text.split("# identical")[1].splitlines()[1:] if l.strip()]
    check(len(identical) == 46, "MOD-210 46 textures identical to the game's are listed in .modignore")
    i3d_files = {k: [f.get("filename") for f in r.iter("File")] for k, r in I3D.items()}
    all_refs = [f for fs in i3d_files.values() for f in fs]
    for rel in identical:
        check(os.path.isfile(path(rel)) and not shipped(rel), "MOD-210 %s is left out of the zip" % rel)
        base = os.path.splitext(os.path.basename(rel))[0]
        game = [f for f in all_refs if os.path.splitext(os.path.basename(f))[0] == base]
        check(game and all(re.match(r"\$data/vehicles/ropa/(tiger6S|rrXL9|rrXLTrailer)/", f) for f in game),
              "MOD-210 %s is loaded from $data/vehicles/ropa" % rel)
    unused = ["tiger6DecalsInterior_normal.dds", "tiger6DecalsInterior_vmask.dds", "tiger6Decals_vmask.dds"]
    texts = [read(f) for f in ("tiger6S.i3d", "rrXL9/rrXL9.i3d", "rrXLTrailer/rrXLTrailer.i3d", "tiger6S.xml",
                               "rrXL9/rrXL9.xml", "rrXLTrailer/rrXLTrailer.xml", "sounds/tiger6S.xml")]
    for rel in unused:
        check(os.path.isfile(path(rel)) and not shipped(rel), "MOD-220 %s is left out of the zip" % rel)
        base = os.path.splitext(rel)[0]
        check(not any(base in t for t in texts), "MOD-220 no i3d or XML names %s" % base)


def test_files_shipped():
    names = []
    for k, root in I3D.items():
        for f in root.iter("File"):
            check(f.get("filename").startswith("$"), "MOD-230 the i3d names only game files: %s" % f.get("filename"))
    for veh, i3d, folder in ((TIGER, "tiger6S.i3d", ""), (HDR, "rrXL9/rrXL9.i3d", "rrXL9/"),
                             (TRL, "rrXLTrailer/rrXLTrailer.i3d", "rrXLTrailer/")):
        check(veh.findtext("base/filename") == i3d and shipped(i3d), "MOD-230 %s is loaded and shipped" % i3d)
        ext = ET.parse(path(i3d)).getroot().find("Shapes").get("externalShapesFile")
        check(shipped(folder + ext), "MOD-230 the shapes file %s is shipped" % (folder + ext))
        names.append(os.path.splitext(store(veh).findtext("image"))[0] + ".dds")
        for el in veh.iter():
            for k, v in el.attrib.items():
                if k in ("filename", "file", "dirt", "clean", "normal", "specular") and not v.startswith("$"):
                    names.append(v)
    snd = TIGER.find("base/sounds").get("filename")
    names.append(snd)
    for el in ET.parse(path(snd)).getroot().iter():
        for k, v in el.attrib.items():
            if k in ("filename", "file") and not v.startswith("$"):
                names.append(v)
    names += [s.get("filename") for s in MD.iter("specialization") if s.get("filename")]
    names += [s.get("filename") for s in MD.findall("extraSourceFiles/sourceFile")]
    for n in names:
        check(shipped(n), "MOD-230 %s is shipped" % n)
    check(sum(n.startswith("effects/belt/") for n in set(names)) == 24, "MOD-230 the 24 belt textures")
    check(sum(n.startswith("textures/windowTint") for n in set(names)) == 3, "MOD-230 the three tint textures")
    check({"sounds/tiger6S.xml", "sounds/tiger6S_loop.gls"} <= set(names), "MOD-230 the sound XML and engine loop")
    check(sum(n.endswith(".lua") for n in names) == 5 and COMPAT in names,
          "MOD-230 the five scripts: four specializations and the extra source file")


def git_files():
    import subprocess
    out = subprocess.run(["git", "ls-files", "-z"], cwd=PROJ, capture_output=True, check=True).stdout
    return [f for f in out.decode("utf-8").split("\0") if f]


DEV_DIRS = (".github/", "docs/", "tests/", "previews/", "modhub/", "screenshots/", "source/", "tools/")
GAME_EXT = (".xml", ".lua", ".i3d", ".shapes", ".anim", ".dds", ".ogg", ".wav", ".gls", ".gdm", ".grle")


def test_no_spaces():
    files = [f for f in git_files() if not f.startswith(DEV_DIRS) and f.endswith(GAME_EXT) and shipped(f)]
    check(len(files) > 50, "MOD-240 the shipped files were found (%d)" % len(files))
    spaced = [f for f in files if " " in f]
    check(spaced == [], "MOD-240 no shipped file has a space in its path: %s" % spaced)
    check(not any(f.startswith("RRXL9 MK2/") for f in git_files()),
          "MOD-240 the MK2 folder is rrXL9MK2/, not 'RRXL9 MK2/'")


# ------------------------------------------------------------------------------------------------------ MK2
def same_xml(a, b):
    def norm(e):
        if e is None:
            return None
        return e.tag, tuple(sorted(e.attrib.items())), (e.text or "").strip(), tuple(norm(c) for c in e)
    return a is not None and norm(a) == norm(b)


def test_mk2():
    s = store(MK2)
    check(s.findtext("name") == "RRXL9 MK2" and s.findtext("brand") == "ROPA"
          and s.findtext("category") == "beetHarvesterCutters", "MK2-010 RRXL9 MK2, ROPA, beetHarvesterCutters")
    check([f.text for f in s.iter("function")] == ["$l10n_function_cutter"]
          and MK2.findtext("base/typeDesc") == "$l10n_typeDesc_cutter", "MK2-010 the game's cutter texts")
    check(s.findtext("price") == "139000" and s.findtext("lifetime") == "600"
          and s.findtext("specs/workingWidth") == "9.45", "MK2-010 139,000, lifetime 600, 9.45 m")
    check([c.get("xmlFilename") for c in s.findall("specs/combination")] == ["tiger6S.xml"],
          "MK2-010 the shop suggests the Tiger")
    img = s.findtext("image")
    check(img == "rrXL9MK2/store_rrXL9_MK2.dds" and shipped(img) and dds(img) == (512, 512, 0, b"DXT5"),
          "MK2-020 the shop image rrXL9MK2/store_rrXL9_MK2.dds, shipped, 512x512 DXT5 without mipmaps")
    base = MK2.find("base")
    i3d = base.findtext("filename")
    check(MK2.get("type") == "ropaHeaderPro" and base.find("mapHotspot").get("type") == "CUTTER"
          and base.find("schemaOverlay").get("name") == "CUTTER" and i3d == "rrXL9MK2/rrXL9_MK2.i3d"
          and base.find("speedLimit").get("value") == "15", "MK2-030 a ropaHeaderPro CUTTER from rrXL9_MK2.i3d, 15 km/h")
    root = ET.parse(path(i3d)).getroot()
    refs = [f.get("filename") for f in root.iter("File")]
    check(shipped(i3d) and refs and all(f.startswith("$data/") for f in refs),
          "MK2-030 the i3d is shipped and names only game files")
    shapes = "rrXL9MK2/" + root.find("Shapes").get("externalShapesFile")
    check(shipped(shapes), "MK2-030 the shapes file %s is shipped" % shapes)
    check(MK2.find("cutter").get("fruitTypes") == HDR.find("cutter").get("fruitTypes") == CROPS,
          "MK2-041 the same eleven cutter crops as the header")
    check(MK2.find("fruitPreparer").get("fruitTypes") == HDR.find("fruitPreparer").get("fruitTypes")
          == "sugarBeet beetroot potato sugarCane", "MK2-041 the same four topped crops as the header")
    for block in ("baseColorConfigurations", "designColorConfigurations", "proPaint", "proBeltMaterials", "wearable",
                  "washable", "turnOnVehicle"):
        check(same_xml(MK2.find(block), HDR.find(block)), "MK2-050 the %s block is the header's" % block)
    confs = MK2.findall("foldable/foldingConfigurations/foldingConfiguration")
    parts = confs[0].find("foldingParts") if confs else None
    check(len(confs) == 1 and [p.get("animationName") for p in parts.findall("foldingPart")] == ["folding"]
          and anim(MK2, "folding") is not None, "MK2-060 one folding configuration with the animation folding")
    check(attrs(parts) is not None and parts.get("turnOnFoldMinLimit") == parts.get("turnOnFoldMaxLimit") == "0"
          and parts.get("loweringMinLimit") == parts.get("loweringMaxLimit") == "0"
          and parts.get("detachingMinLimit") == "0" and parts.get("detachingMaxLimit") == "0.01",
          "MK2-060 turned on and lowered only at folding 0, detached only at 0 to 0.01")
    morphs = {e.get("effectNode"): e for e in MK2.findall("cutter/fillEffect/effectNode")
              if e.get("effectClass") == "MorphPositionEffect"}
    check(set(morphs) == {"C_morphMesh", "L1_morphMesh", "R1_morphMesh"}
          and all(e.get("materialType") == "belt_cropDirt" and e.get("scrollSpeed") == "0.8" for e in morphs.values()),
          "MK2-066 center and both wing morph meshes use belt_cropDirt with scrollSpeed 0.8")
    work = ["rrXL9.xml", "rrXL9.i3d", "rrXL9.i3d.shapes", "rrXL9_MK2_motion.xml", "rrXL9_normal.dds", "rrXL9_vmask.dds",
            "rrXL9Additional_normal.dds", "rrXL9Additional_vmask.dds", "rrXL9Decals_diffuse.dds", "store_rrXL9.dds"]
    for f in work:
        check(os.path.isfile(path("rrXL9MK2", f)) and not shipped("rrXL9MK2/" + f), "MK2-070 rrXL9MK2/%s is left out" % f)
    ships = sorted(f for f in git_files() if f.startswith("rrXL9MK2/") and shipped(f))
    check(ships == sorted(["rrXL9MK2/rrXL9_MK2.xml", "rrXL9MK2/rrXL9_MK2.i3d", "rrXL9MK2/rrXL9_MK2.i3d.shapes",
                           "rrXL9MK2/store_rrXL9_MK2.dds"]),
          "MK2-070 the zip ships only the MK2's XML, i3d, shapes and shop image (got %s)" % ships)


# ------------------------------------------------------------------------------------------------------ STORE
def test_store():
    s = store(TIGER)
    check(s.findtext("name") == "Tiger 6S ProEdition" and s.findtext("brand") == "ROPA"
          and s.findtext("category") == "beetHarvesters", "STORE-010 Tiger 6S ProEdition, ROPA, beetHarvesters")
    check([f.text for f in s.iter("function")] == ["$l10n_function_combine", "$l10n_function_combineNeedsCutter"]
          and TIGER.findtext("base/typeDesc") == "$l10n_typeDesc_harvester", "STORE-010 the game's combine texts")
    check(s.findtext("price") == "699000" and s.findtext("lifetime") == "600", "STORE-020 699,000, lifetime 600")
    check(s.findtext("specs/power") == "796" and s.findtext("specs/maxSpeed") == "40", "STORE-020 796 hp, 40 km/h")
    defaults = [TIGER.find("fillUnit/fillUnitConfigurations/fillUnitConfiguration").get("price"),
                TIGER.find("motorized/motorConfigurations/motorConfiguration").get("price"),
                TIGER.find("designConfigurations/designConfiguration").get("price")]
    check(defaults == ["0", "0", "0"], "STORE-020 the price holds Normal tank, Tiger 6 XL engine and clear glass")
    check([c.get("xmlFilename") for c in s.findall("specs/combination")]
          == ["rrXL9/rrXL9.xml", "rrXLTrailer/rrXLTrailer.xml"], "STORE-020 combinations: header and trailer")
    s = store(HDR)
    check(s.findtext("name") == "RR-XL 9x45 ProEdition" and s.findtext("brand") == "ROPA"
          and s.findtext("category") == "beetHarvesterCutters", "STORE-030 RR-XL 9x45 ProEdition, ROPA, cutters")
    check([f.text for f in s.iter("function")] == ["$l10n_function_cutter"]
          and HDR.findtext("base/typeDesc") == "$l10n_typeDesc_cutter", "STORE-030 the game's cutter texts")
    check(s.findtext("price") == "79000" and s.findtext("lifetime") == "600"
          and s.findtext("specs/workingWidth") == "5.5", "STORE-040 79,000, lifetime 600, 5.5 m")
    check([c.get("xmlFilename") for c in s.findall("specs/combination")]
          == ["tiger6S.xml", "rrXLTrailer/rrXLTrailer.xml"], "STORE-040 combinations: Tiger and trailer")
    s = store(TRL)
    nm = s.find("name")
    check(nm.text == "RR-XL 9x45 %s ProEdition" and nm.get("params") == "$l10n_storeItem_headerTrailer"
          and s.findtext("brand") == "ROPA" and s.findtext("category") == "beetHarvesterCutters",
          "STORE-050 the trailer's name with the game's header trailer text, ROPA, cutters")
    check([f.text for f in s.iter("function")] == ["$l10n_function_cutterTrailer"]
          and TRL.findtext("base/typeDesc") == "$l10n_typeDesc_cutterTrailer", "STORE-050 the game's trailer texts")
    check(s.findtext("price") == "9000" and s.findtext("lifetime") == "600", "STORE-060 9,000, lifetime 600")
    check([c.get("xmlFilename") for c in s.findall("specs/combination")] == ["rrXL9/rrXL9.xml"],
          "STORE-060 combination: the header")
    for veh in (HDR, TRL):
        prices = {el.get("price") for el in veh.iter() if el.tag.endswith("Configuration") or
                  el.tag.endswith("Configurations")} - {None}
        check(prices == {"0"}, "STORE-040 STORE-060 every header and trailer option costs 0")


def test_store_images():
    for veh, img in ((TIGER, "store_tiger6S"), (HDR, "rrXL9/store_rrXL9"), (TRL, "rrXLTrailer/store_rrXLTrailer")):
        check(store(veh).findtext("image") == img + ".png", "STORE-070 the XML names %s.png" % img)
        check(not os.path.exists(path(img + ".png")) and shipped(img + ".dds"),
              "STORE-070 the mod ships %s.dds in place of the .png" % img)
        w, h, mips, fourcc = dds(img + ".dds")
        check((w, h, fourcc) == (512, 512, b"DXT5") and mips <= 1, "STORE-070 %s is 512x512 DXT5 without mipmaps" % img)
    want = ((TIGER, "0 -0.05 0", "-0.113 0 0"), (HDR, "0 -0.207 0", "1.043 0 0"), (TRL, "0 -0.018 0", "0.006 0 0"))
    for veh, t, r in want:
        s = store(veh)
        check(s.findtext("rotation") == "0" and s.findtext("shopTranslationOffset") == t
              and s.findtext("shopRotationOffset") == r, "STORE-080 shop placement %s / %s" % (t, r))
    check(store(TIGER).findtext("shopFoldingState") == "1", "STORE-080 the Tiger is shown with the bunker folded")
    check(store(TRL).find("shopLoadingDelay").get("initial") == "0.4", "STORE-080 the trailer loads after 0.4 s")


# ------------------------------------------------------------------------------------------------------ CFG
def test_tanks():
    confs = TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration")
    check([(c.get("name"), c.get("price"), c.find("fillUnits/fillUnit").get("capacity")) for c in confs]
          == [("Normal", "0", "43000"), ("Boosted", "15000", "57500"), ("Extreme", "20000", "63000")],
          "CFG-010 Normal 43,000 l (0), Boosted 57,500 l (15,000), Extreme 63,000 l (20,000)")
    check(all(c.get("isDefault") is None for c in confs), "CFG-010 Normal, the first, is the default")
    for c in confs:
        units = c.findall("fillUnits/fillUnit")
        check(len(units) == 3 and units[0].get("fillTypes") == CROPS and units[0].get("shopDisplayUnit") == "CUBICMETER",
              "CFG-021 %s: fill unit 1 holds the eleven crops, shown in m3" % c.get("name"))
        check(units[1].get("fillTypes") == "diesel" and units[1].get("capacity") == "1320"
              and units[1].get("showInShop") == "false" and units[1].get("showOnHud") == "false",
              "CFG-021 %s: 1,320 l diesel, not in shop or HUD" % c.get("name"))
        check(units[2].get("fillTypes") == "def" and units[2].get("capacity") == "95"
              and units[2].get("showInShop") == "false" and units[2].get("showOnHud") == "false",
              "CFG-021 %s: 95 l DEF, not in shop or HUD" % c.get("name"))


def peak_hp(motor):
    scale = float(motor.get("torqueScale"))
    max_rpm = float(motor.get("maxRpm"))
    best = 0
    for t in motor.findall("torque"):
        kw = scale * float(t.get("torque")) * float(t.get("normRpm")) * max_rpm * 2 * math.pi / 60
        best = max(best, kw / 0.73549875)
    return best


def test_engines():
    confs = TIGER.findall("motorized/motorConfigurations/motorConfiguration")
    check([(c.get("name"), c.get("hp"), c.get("price")) for c in confs]
          == [("Tiger 6 XL", "796", "0"), ("Tiger ProEdition", "996", "25000")],
          "CFG-100 two engines: Tiger 6 XL 796 hp (0) and Tiger ProEdition 996 hp (25,000)")
    std, pro = [c.find("motor") for c in confs]
    curve = lambda m: [attrs(t) for t in m.findall("torque")]
    check(curve(std) == curve(pro) and len(curve(std)) == 6, "CFG-110 the same torque curve")
    same = ("minRpm", "maxRpm", "maxForwardSpeed", "maxBackwardSpeed", "brakeForce", "lowBrakeForceScale",
            "lowBrakeForceSpeedLimit", "accelerationLimit")
    check(all(std.get(k) == pro.get(k) for k in same) and std.get("minRpm") == "850" and std.get("maxRpm") == "2200"
          and std.get("maxForwardSpeed") == "43" and std.get("maxBackwardSpeed") == "15",
          "CFG-110 the same rpm range 850-2200, speeds 43/15 and brakes")
    check(attrs(confs[0].find("transmission")) == attrs(confs[1].find("transmission"))
          and confs[0].find("transmission").get("name") == "$l10n_info_transmission_cvt", "CFG-110 the same CVT")
    check(std.get("torqueScale") == "3.359" and pro.get("torqueScale") == "4.2016", "CFG-110 torque scales")
    check(abs(peak_hp(std) - 796) < 1.5 and abs(peak_hp(pro) - 996) < 1.5,
          "CFG-110 the torque scale gives the named power (%.1f, %.1f hp)" % (peak_hp(std), peak_hp(pro)))
    check(abs(float(std.get("dampingRateScale")) * 996 / 796 - float(pro.get("dampingRateScale"))) < 0.01
          and pro.get("dampingRateScale") == "5.63", "CFG-110 damping rate scale 4.5 * 996/796 = 5.63")
    cons = TIGER.findall("motorized/consumerConfigurations/consumerConfiguration")
    check([c.get("consumerConfigurationIndex") for c in confs] == ["1", "2"], "CFG-120 each engine its consumers")
    use = [{c.get("fillType"): (c.get("fillUnitIndex"), c.get("usage")) for c in cc.findall("consumer")} for cc in cons]
    check(use == [{"diesel": ("2", "384"), "def": ("3", "27")}, {"diesel": ("2", "480"), "def": ("3", "33.8")}],
          "CFG-120 diesel 384/480 l/h, DEF 27/33.8 l/h")
    check(abs(384 * 996 / 796 - 480) < 1 and abs(27 * 996 / 796 - 33.8) < 0.05,
          "CFG-120 the ProEdition use is the Tiger 6 XL's scaled by 996 / 796")


def test_tint_and_logos():
    dc = TIGER.find("designConfigurations")
    check(dc is not None and dc.get("title") == "Window Tint", "CFG-200 the configuration 'Window Tint'")
    opts = dc.findall("designConfiguration")
    check([(o.get("name"), o.get("price")) for o in opts]
          == [("Clear", "0"), ("Light (35%)", "1500"), ("Medium (60%)", "1500"), ("Dark (80%)", "1500")],
          "CFG-200 Clear (0), Light (35%), Medium (60%), Dark (80%) at 1,500")
    check(opts[0].find("windowTint") is None and all(o.get("isDefault") is None for o in opts),
          "CFG-200 Clear, the default, has no tint texture")
    check([o.find("windowTint").get("filename") for o in opts[1:]]
          == ["textures/windowTint%s_diffuse.dds" % n for n in ("Light", "Medium", "Dark")],
          "CFG-200 the three tint textures")
    for tag, title, nodes in (("design2", "Rear Logo", ["decals02", "decals09"]), ("design3", "Side Logo",
                                                                                   ["decals01Back"])):
        c = TIGER.find(tag + "Configurations")
        check(c is not None and c.get("title") == title, "CFG-210 CFG-220 the configuration '%s'" % title)
        opts = c.findall(tag + "Configuration")
        check([(o.get("name"), o.get("price"), o.get("isDefault")) for o in opts]
              == [("On", "0", "true"), ("Off", "0", None)], "CFG-210 CFG-220 %s: On (default) and Off, no cost" % title)
        for o, vis in zip(opts, ("true", "false")):
            ch = [(x.get("node"), x.get("visibilityActive")) for x in o.findall("objectChange")]
            check(ch == [(n, vis) for n in nodes], "CFG-210 CFG-220 %s %s sets %s visible=%s" % (title, o.get("name"),
                                                                                              nodes, vis))


def color_opts(veh, tag):
    c = veh.find(tag + "Configurations")
    return c, [(o.get("name"), o.get("materialTemplateName"), o.get("isDefault")) for o in c.findall(tag + "Configuration")]


def palette(c):
    return (c.get("useDefaultColors") == "true" and c.get("price") == "0"
            and c.get("defaultColorMaterialTemplateName") == "calibratedPaint")


def test_colors():
    main = [("Stock", "ROPA_YELLOW", "true")] + [(None, n, None) for n in ROPA[1:]]
    for veh, who in ((TIGER, "Tiger"), (HDR, "header"), (TRL, "trailer")):
        c, opts = color_opts(veh, "baseColor")
        check(c.get("title") == "Main Color Theme" and palette(c), "CFG-300 %s: Main Color Theme, full palette" % who)
        check(opts == main, "CFG-300 %s: Stock ROPA_YELLOW (default) and the six other ROPA colors" % who)
        check(all(o.get("price") in (None, "0") for o in c), "CFG-300 %s: every main color is free" % who)
    c, opts = color_opts(TIGER, "designColor")
    check(c.get("title") == "Mechanical Parts" and palette(c), "CFG-310 the Tiger's Mechanical Parts, full palette")
    order = ["ROPA_BLACK1", "ROPA_YELLOW", "ROPA_BLUE", "ROPA_GRAY", "ROPA_GRAY1", "ROPA_DARKGRAY", "ROPA_BLACK2"]
    check(opts == [(None, "ROPA_BLACK1", "true")] + [(None, n, None) for n in order[1:]],
          "CFG-310 ROPA_BLACK1 (default) and the six other ROPA colors")
    for veh, who in ((HDR, "header"), (TRL, "trailer")):
        c, opts = color_opts(veh, "designColor")
        check(c.get("title") == "Color Group #1" and palette(c), "CFG-320 %s: Color Group #1, full palette" % who)
        check(opts == [("Stock", "ROPA_BLACK1", "true")] + [(None, n, None) for n in order[1:]],
              "CFG-320 %s: Stock ROPA_BLACK1 (default) and the six other ROPA colors" % who)
    c, opts = color_opts(TIGER, "rimColor")
    check(palette(c) and opts == [(None, "ROPA_YELLOW", "true")] + [(None, n, None) for n in ROPA[1:]],
          "CFG-330 the Tiger's rim color: ROPA_YELLOW (default) and the six others, full palette")
    hub = TIGER.find("wheels/hubMaterial")
    check(hub.get("materialTemplateName") == "ROPA_GRAY1" and hub.get("useRimColor") is None,
          "CFG-330 the Tiger's hubs stay ROPA_GRAY1")
    c, opts = color_opts(TRL, "rimColor")
    check(palette(c) and opts == [(None, "RIM_DEFAULT", "true")] + [(None, n, None) for n in ROPA],
          "CFG-340 the trailer's rim color: RIM_DEFAULT (default) and the seven ROPA colors")
    hub = TRL.find("wheels/hubMaterial")
    check(hub.get("materialTemplateName") == "ROPA_YELLOW" and hub.get("useRimColor") == "true",
          "CFG-340 the trailer's hubs follow the rim color")
    check(HDR.find("rimColorConfigurations") is None, "CFG-350 the header has no rim color")
    for veh in (HDR, TRL):
        check(all(veh.find(t) is None for t in ("fillUnit", "motorized", "designConfigurations",
                                                 "design2Configurations", "design3Configurations", "windowTint")),
              "CFG-350 the header and trailer have no tank, engine, tint or logo options")


# ------------------------------------------------------------------------------------------------------ TIGER
def test_tiger_body():
    base = TIGER.find("base")
    check(base.find("mapHotspot").get("type") == "HARVESTER" and base.find("schemaOverlay").get("name") == "HARVESTER",
          "TIGER-010 map hotspot and schema overlay HARVESTER")
    check(base.findtext("filename") == "tiger6S.i3d", "TIGER-010 built from tiger6S.i3d")
    check(base.find("speedLimit").get("value") == "15", "TIGER-020 speed limit 15")
    motors = [c.find("motor") for c in TIGER.findall("motorized/motorConfigurations/motorConfiguration")]
    check(all(m.get("maxForwardSpeed") == "43" and m.get("maxBackwardSpeed") == "15" for m in motors),
          "TIGER-020 43 km/h forward and 15 km/h backward")
    comps = base.findall("components/component")
    check([c.get("mass") for c in comps] == ["8100", "21435"], "TIGER-030 front 8,100 kg and back 21,435 kg")
    joints = base.findall("components/joint")
    check(len(joints) == 1 and joints[0].get("rotLimit") == "0 0 0" and joints[0].get("transLimit") == "0 0 0",
          "TIGER-030 one fixed component joint")
    check(attrs(base.find("size")) == {"width": "3.15", "length": "12.3", "height": "4.35", "lengthOffset": "0.97"},
          "TIGER-030 size 3.15 x 12.3 x 4.35 m, offset 0.97")
    max_mass = int(base.find("components").get("maxMass"))
    extreme = max(int(c.find("fillUnits/fillUnit").get("capacity"))
                  for c in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration"))
    need = 33600 + extreme / 1000 * 750 + 1400
    check(max_mass == 83000 and extreme == 63000 and need == 82250 and need <= max_mass,
          "TIGER-040 mass limit 83,000 kg holds 33.6 t + 63 m3 potatoes + 1.4 t = 82.25 t")
    pc = TIGER.find("powerConsumer")
    check(pc.get("ptoRpm") == "350" and pc.get("neededMaxPtoPower") == "10", "TIGER-050 power consumer 350 rpm, 10")


def test_tiger_wheels():
    confs = TIGER.findall("wheels/wheelConfigurations/wheelConfiguration")
    wc = TIGER.find("wheels/wheelConfigurations")
    check(len(confs) == 1 and confs[0].get("saveId") == "DEFAULT" and confs[0].get("price") == "0"
          and wc.get("tireCategories") == "HARVESTER TRACTOR"
          and attrs(wc.find("tireCombination")) == {"brand": "TRELLEBORG", "names": "TM3000"},
          "TIGER-100 one default wheel configuration, HARVESTER TRACTOR, Trelleborg TM3000")
    wheels = confs[0].findall("wheels/wheel")
    check([w.get("dimensions") for w in wheels] == ["800_70R38"] * 2 + ["1050_50R32"] * 4,
          "TIGER-100 front 800/70R38, middle and back 1050/50R32")
    check(all(w.get("hasTireTracks") == "true" and w.get("hasParticles") == "true" for w in wheels),
          "TIGER-100 all six leave tire tracks and particles")
    hubs = TIGER.findall("wheels/hubs/hub")
    check(len(hubs) == 6 and all(h.get("filename") == "$data/shared/wheels/hubs/hub_n10_19.xml"
                                 and h.get("scale") == "0.450 0.450 0.450" for h in hubs),
          "TIGER-110 six hub_n10_19 hubs at 0.45")
    check(TIGER.find("wheels/hubMaterial").get("materialTemplateName") == "ROPA_GRAY1", "TIGER-110 hubs ROPA_GRAY1")
    aa = TIGER.find("articulatedAxis")
    check(aa.get("componentJointIndex") == "1" and aa.get("rotMax") == "30" and aa.get("rotMin") == "-30",
          "TIGER-120 articulated joint 1, 30 degrees each way")
    ack = TIGER.find("wheels/ackermannSteeringConfigurations/ackermannSteering")
    check(ack is not None and ack.get("rotCenterNode") == "steeringCenterNode", "TIGER-120 Ackermann steering")
    cs = TIGER.find("crabSteering")
    modes = cs.findall("steeringMode")
    check([m.get("inputBindingName") for m in modes] == [None, "CRABSTEERING_ALLWHEEL", "CRABSTEERING_CRABLEFT",
                                                         "CRABSTEERING_CRABRIGHT"]
          and [m.get("name") for m in modes] == ["$l10n_action_steeringModeAllWheel",
                                                 "$l10n_action_steeringModeTurnSteering",
                                                 "$l10n_action_steeringModeCrabLeft",
                                                 "$l10n_action_steeringModeCrabRight"],
          "TIGER-130 four steering modes: all-wheel, turn, crab left, crab right")
    for m, sign, bar in ((modes[2], "15", "safetyBarLeft"), (modes[3], "-15", "safetyBarRight")):
        offs = [(w.get("index"), w.get("offset")) for w in m.findall("wheel")]
        check(offs == [("1", "0"), ("2", "0")] + [(str(i), sign) for i in range(3, 7)],
              "TIGER-130 crab: middle and back wheels turned %s degrees" % sign)
        check(m.find("animation").get("name") == bar and anim(TIGER, bar) is not None,
              "TIGER-130 crab mode swings %s out" % bar)
        f = m.find("folding")
        check(f.get("minLimit") == "0" and f.get("maxLimit") == "0", "TIGER-130 crab only with the bunker unfolded")
    check(cs.get("aiSteeringModeIndex") == "2", "TIGER-130 the AI drives in mode 2")
    comp = TIGER.findall("slopeCompensation/compensationNode")
    check(len(comp) == 3 and all(c.get("maxAngle") == "8" for c in comp)
          and [(c.get("wheel1"), c.get("wheel2")) for c in comp] == [("1", "2"), ("3", "4"), ("5", "6")],
          "TIGER-140 slope compensation on three axles, 8 degrees")
    parts = [(p.get("linkNode"), p.get("filename").split("/")[-1]) for p in TIGER.findall(
        "dynamicallyLoadedParts/dynamicallyLoadedPart")]
    maps = mapping_ids(TIGER)
    check(sorted(f for _, f in parts) == ["wheelChock03.i3d"] * 4 + ["wheelChockSupport01.i3d"] * 4
          and all(maps[n].startswith("1>") for n, _ in parts),
          "TIGER-150 four wheel chocks in four chock supports, on the back component")


def test_tiger_hitches():
    joints = TIGER.findall("attacherJoints/attacherJoint")
    front, back = joints
    check(len(joints) == 2 and front.get("jointType") == "cutter" and front.get("moveTime") == "2.5"
          and attrs(front.find("distanceToGround")) == {"lower": "0.91", "upper": "1.48"},
          "TIGER-200 front cutter joint, 0.91/1.48 m, 2.5 s")
    oc = [attrs(o) for o in front.findall("objectChange") if o.get("node") == "lightBar"]
    check(oc == [{"node": "lightBar", "visibilityActive": "false", "visibilityInactive": "true"}],
          "TIGER-200 the light bar hides while a header is attached")
    check(back.get("jointType") == "trailer" and back.get("rootNode") == "tiger6_back_component2"
          and back.get("allowsLowering") == "false" and back.get("canTurnOnImplement") == "false",
          "TIGER-210 back trailer hitch: no lowering, can't turn the trailer on")
    hoses = TIGER.findall("connectionHoses/target")
    check(sorted(h.get("type") for h in hoses) == ["airDoubleRed", "airDoubleYellow", "electric"]
          and all(h.get("attacherJointIndices") == "2" for h in hoses),
          "TIGER-220 electric and red/yellow air at the trailer hitch")


def test_tiger_lights():
    L = TIGER.find("lights")
    shared = [s.get("filename").split("/")[-1] for s in L.findall("sharedLight")]
    check(len(shared) == 25 and shared.count("workingLight08.xml") == 11 and shared.count("workingLight04.xml") == 6
          and shared.count("plateNumberLight01.xml") == 2 and "frontLight04_left.xml" in shared
          and "frontLight04_right.xml" in shared and "hellaRearLight01_left.xml" in shared
          and "sideMarker03_left.xml" in shared, "TIGER-300 25 shared lights, 11 square and 6 oval working lights")
    beacons = L.findall("beaconLights/beaconLight")
    check(len(beacons) == 3 and all(b.get("variationName") == "BLINK" for b in beacons), "TIGER-300 three beacons")
    high = L.find("realLights/high")
    check(len(high.findall("turnLightLeft")) == 2 and len(high.findall("turnLightRight")) == 2
          and high.find("brakeLight") is not None and high.find("reverseLight") is not None,
          "TIGER-300 turn, brake and reverse lights")
    check([s.get("lightTypes") for s in L.findall("states/state")] == ["0", "0 1", "0 1 2", "0 1 2 4"],
          "TIGER-310 four light states")
    check([p.get("position") for p in TIGER.findall("licensePlates/licensePlate")] == ["FRONT", "BACK"],
          "TIGER-320 license plates front and back")


def test_tiger_cab():
    e = TIGER.find("enterable")
    cams = e.findall("cameras/camera")
    check([c.get("node") for c in cams] == ["outdoorCamera", "indoorCamera"] and cams[0].get("transMin") == "8.5"
          and cams[0].get("transMax") == "40" and cams[1].get("useMirror") == "true"
          and cams[1].get("isInside") == "true", "TIGER-400 outdoor camera 8.5-40 m and indoor camera with mirrors")
    check(len(e.findall("mirrors/mirror")) == 5 and e.find("exitPoint") is not None, "TIGER-400 five mirrors, exit")
    check(len(TIGER.findall("wipers/wiper/state")) == 3, "TIGER-400 three wiper speeds")
    lad = TIGER.find("combine/ladder")
    check(attrs(lad) == {"animName": "ladderAnimation", "animSpeedScale": "-1", "foldMinLimit": "0.99",
                         "foldMaxLimit": "1"} and anim(TIGER, "ladderAnimation") is not None,
          "TIGER-410 the ladder folds with the bunker")
    snd = TIGER.find("base/sounds").get("filename")
    root = ET.parse(path(snd)).getroot()
    loop = [m for m in root.iter("motor") if m.get("file")]
    check(snd == "sounds/tiger6S.xml" and len(loop) == 1 and attrs(loop[0]) == {
        "template": "engineLarge", "file": "sounds/tiger6S_loop.gls", "volumeScale": "1.5"},
          "TIGER-420 the engine loop is the mod's tiger6S_loop.gls (engineLarge, 1.5)")
    sw = TIGER.find("drivable/steeringWheel")
    check(attrs(sw) == {"node": "steeringWheel", "indoorRotation": "540", "outdoorRotation": "30"},
          "TIGER-440 the steering wheel turns 540 degrees inside, 30 outside")
    pedals = {d.get("valueType"): d.get("node") for d in TIGER.findall("drivable/dashboards/dashboard")}
    check(pedals.get("accelerationAxis") == "gasPedal" and pedals.get("decelerationAxis") == "brakePedal",
          "TIGER-440 the gas and brake pedals follow the input")
    susp = TIGER.findall("suspensions/suspension")
    check(len(susp) == 2 and susp[0].get("node") == "seat" and susp[1].get("useCharacterTorso") == "true",
          "TIGER-440 the seat and the driver's upper body are suspended")


def test_tiger_engine():
    b = TIGER.find("motorized/brakeForce")
    check(attrs(b) == {"force": "18.5", "maxForce": "32", "maxForceMass": "79000"}, "TIGER-500 brake force 18.5/32")
    check(TIGER.findtext("motorized/motorStartDuration") == "4100", "TIGER-500 4.1 s to start")


def test_tiger_tank():
    for c in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration"):
        u = c.find("fillUnits/fillUnit")
        check(u.get("fillTypes") == CROPS and u.get("updateMass") == "true"
              and u.find("fillMassNode").get("node") == "tiger6_back_component2",
              "TIGER-601 %s tank: the eleven crops, mass on the back component" % c.get("name"))
    check(TIGER.find("fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits/fillUnit").get("fillTypes")
          == HDR.find("cutter").get("fruitTypes"), "TIGER-601 the tank holds the crops the header harvests")
    fp = TIGER.find("foldable/foldingConfigurations/foldingConfiguration/foldingParts")
    part = fp.findall("foldingPart")
    check(len(part) == 1 and part[0].get("animationName") == "foldBunker" and part[0].get("speedScale") == "0.7"
          and anim(TIGER, "foldBunker") is not None, "TIGER-610 the bunker folds with foldBunker at 0.7")
    check(fp.get("turnOnFoldMinLimit") == "0" and fp.get("turnOnFoldMaxLimit") == "0.02",
          "TIGER-610 turns on only unfolded (0 to 0.02)")
    pipe = TIGER.find("pipe")
    check(attrs(pipe.find("states")) == {"num": "2", "unloading": "2"}, "TIGER-620 two pipe states, unloading in 2")
    check(pipe.get("foldMinLimit") == "0" and pipe.get("foldMaxLimit") == "0", "TIGER-620 pipe only unfolded")
    check([t.get("node") for t in pipe.findall("unloadingTriggers/unloadingTrigger")] == ["trailerTrigger"],
          "TIGER-620 unloads into vehicles in trailerTrigger")
    tools = {m.get("node"): m for m in TIGER.findall("cylindered/movingTools/movingTool")}
    for node, axis, lo, hi in (("pipeArm1", "AXIS_PIPE2", "-80", "-40"), ("pipeArm3", "AXIS_PIPE", "-70", "0")):
        m = tools[node]
        r = m.find("rotation")
        check(m.find("controls").get("axis") == axis and r.get("rotMin") == lo and r.get("rotMax") == hi,
              "TIGER-630 %s on %s from %s to %s degrees" % (node, axis, lo, hi))
        check(m.get("freezingPipeStates") == "0 1" and m.get("foldMinLimit") == "0" and m.get("foldMaxLimit") == "0",
              "TIGER-630 %s only with the pipe out and the bunker unfolded" % node)
    controlled = [n for n, m in tools.items() if m.find("controls") is not None]
    check(sorted(controlled) == ["pipeArm1", "pipeArm3"], "TIGER-630 only the pipe arm and end are player controls")
    dn = TIGER.find("dischargeable/dischargeNode")
    check(dn.get("emptySpeed") == "1720" and dn.get("maxDistance") == "6" and dn.get("fillUnitIndex") == "1",
          "TIGER-640 unloads 1,720 l/s up to 6 m from fill unit 1")
    belts = [a.get("node") for a in pipe.findall("animationNodes/animationNode")]
    check(belts == ["unloadingBelt", "bunkerBelt01", "bunkerBelt02"], "TIGER-640 unloading and bunker belts scroll")
    comb = TIGER.find("combine")
    check(comb.get("allowThreshingDuringRain") == "true" and comb.find("chopper").get("available") == "false"
          and comb.find("swath").get("available") == "false", "TIGER-650 no chopper, no swath, works in rain")
    mats = [e.get("materialType") for e in comb.findall("fillEffect/effectNode") if e.get("materialType")]
    check(mats == ["belt_cropDirt", "belt_cropClean"], "TIGER-650 crop belts belt_cropDirt and belt_cropClean")
    vols = TIGER.findall("fillVolume/fillVolumeConfigurations/fillVolumeConfiguration/volumes/volume")
    check(len(vols) == 1 and vols[0].get("fillUnitIndex") == "1" and vols[0].get("maxAllowedHeapAngle") == "25",
          "TIGER-660 the tank shows a heap on fill unit 1, up to 25 degrees")
    check(len(TIGER.findall("fillVolume/loadInfos/loadInfo/node")) == 2
          and len(TIGER.findall("fillVolume/unloadInfos/unloadInfo/node")) == 3,
          "TIGER-660 two load points and three unload areas")


def test_tiger_ai_wear():
    ai = TIGER.find("ai")
    check(ai.find("agent").get("frontWheelNodes") == "leftFrontWheel rightFrontWheel", "TIGER-700 agent front wheels")
    check(attrs(ai.find("collisionTrigger")) == {"node": "aiCollisionNode", "width": "3.2", "height": "5.2"},
          "TIGER-700 collision trigger 3.2 x 5.2 m")
    check(ai.find("headlandTailAvoidance").get("enabled") == "true", "TIGER-700 headland tail avoidance")
    check(attrs(TIGER.find("wearable")) == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"},
          "TIGER-800 wear 480, x5, x2")
    check(attrs(TIGER.find("washable")) == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "4",
                                            "fieldMultiplier": "2"}, "TIGER-800 dirt 90, wash 1, x4, x2")


# ------------------------------------------------------------------------------------------------------ HDR
def test_header():
    base = HDR.find("base")
    check(base.find("mapHotspot").get("type") == "CUTTER" and base.find("schemaOverlay").get("name") == "CUTTER"
          and base.findtext("filename") == "rrXL9/rrXL9.i3d", "HDR-010 a CUTTER from rrXL9/rrXL9.i3d")
    check([c.get("mass") for c in base.findall("components/component")] == ["2500"], "HDR-010 one component 2,500 kg")
    check(attrs(base.find("size")) == {"width": "4.75", "length": "4.95", "height": "1.7", "lengthOffset": "0.47"}
          and base.find("speedLimit").get("value") == "15", "HDR-010 size 4.75 x 4.95 x 1.7 m, 15 km/h")
    j = HDR.findall("attachable/inputAttacherJoints/inputAttacherJoint")
    check(len(j) == 1 and j[0].get("jointType") == "cutter" and j[0].get("useFruitCutHeight") == "false"
          and attrs(j[0].find("distanceToGround")) == {"lower": "1.14", "upper": "1.5"},
          "HDR-020 a cutter joint, 1.14/1.5 m, not following the cut height")
    check(HDR.find("attachable/support").get("animationName") == "moveSupport" and anim(HDR, "moveSupport") is not None
          and HDR.find("attachable/lowerAnimation").get("name") == "lowerAnimation",
          "HDR-020 support moveSupport and lowering lowerAnimation")
    hoses = HDR.findall("connectionHoses/hose")
    check(sorted(h.get("type") for h in hoses) == ["hydraulicIn", "hydraulicIn", "hydraulicOut"]
          and all(h.get("length") == "1.5" for h in hoses), "HDR-030 two hydraulic inputs, one output, 1.5 m")
    pc = HDR.find("powerConsumer")
    check(pc.get("ptoRpm") == "540" and pc.get("neededMaxPtoPower") == "150", "HDR-030 power consumer 540 rpm, 150")
    sl = [s.get("filename").split("/")[-1] for s in HDR.findall("lights/sharedLight")]
    check(sorted(sl) == ["frontLight04_left.xml", "frontLight04_right.xml"] + ["workingLight09.xml"] * 6
          and [s.get("lightTypes") for s in HDR.findall("lights/sharedLight")][2:] == ["2"] * 6,
          "HDR-040 two front lights and six working lights (type 2)")
    check(HDR.find("lights/realLights/high/turnLightLeft") is not None
          and HDR.find("lights/realLights/high/turnLightRight") is not None, "HDR-040 front turn lights")


def test_header_harvest():
    c = HDR.find("cutter")
    check(c.get("fruitTypes") == CROPS, "HDR-101 the header harvests the eleven crops")
    check(HDR.find("fruitPreparer").get("fruitTypes") == "sugarBeet beetroot potato sugarCane",
          "HDR-110 it tops sugar beet, beetroot, potatoes and sugar cane")
    areas = HDR.findall("workAreas/workArea")
    check([(a.get("type"), a.get("functionName")) for a in areas]
          == [("fruitPreparer", "processFruitPreparerArea"), ("cutter", "processCutterArea"),
              ("haulmDrop", "processHaulmDropArea")], "HDR-120 three work areas: preparer, cutter, haulm drop")
    same = {tuple(sorted(attrs(a.find("area")).items())) for a in areas}
    check(len(same) == 1, "HDR-120 all three over the same ground")
    check(areas[0].get("disableBackwards") == "false", "HDR-120 the fruit preparer also works backwards")
    for a in areas[:2]:
        f = a.find("folding")
        check(f.get("minLimit") == "0" and f.get("maxLimit") == "0.1" and a.find("groundReferenceNode").get("index")
              == "1", "HDR-120 %s works only unfolded with ground contact" % a.get("type"))
    check(HDR.find("groundReferenceNodes/groundReferenceNode").get("threshold") == "0.4", "HDR-120 threshold 0.4")
    hd = areas[2]
    check(hd.get("requiresGroundContact") == "false" and hd.get("needsSetIsTurnedOn") == "false"
          and hd.get("requiresOwnedFarmland") == "false" and hd.find("folding") is None,
          "HDR-120 the haulm drop needs no ground contact, turning on or owned farmland")
    eff = [(e.get("effectType"), e.get("linkNode"), attrs(e.find("motionPathEffect")))
           for e in c.findall("effect/effectNode")]
    cut = {"textureFilename": "$data/effects/sugarcane/arrays/cutterArray1x14.dds", "numRows": "1", "rowLength": "14"}
    prep = {"textureFilename": "$data/effects/sugarcane/arrays/prepareFruitArray12x32.dds", "numRows": "12",
            "rowLength": "32"}
    check(eff == [("SUGARCANE_CUTTER", "sugarcaneCutterEffectLeft", cut),
                  ("SUGARCANE_CUTTER", "sugarcaneCutterEffectRight", cut),
                  ("SUGARCANE_PREPARE_FRUIT", "sugarcanePrepareEffectLeft", prep),
                  ("SUGARCANE_PREPARE_FRUIT", "sugarcanePrepareEffectRight", prep)],
          "HDR-130 two cane cutter and two cane topping effects with the game's textures")
    check(all(e.get("effectClass") == "TypedMotionPathEffect" for e in c.findall("effect/effectNode")),
          "HDR-130 the game's typed motion path effects")
    fe = [(e.get("effectClass"), e.get("materialType"), e.get("particleType")) for e in c.findall("fillEffect/effectNode")]
    check(fe == [("MorphPositionEffect", "belt_cropDirt", None), ("ParticleEffect", None, "PREPARE_FRUIT"),
                 ("ParticleEffect", None, "SOIL_HARVESTING")], "HDR-140 crop belt, chaff and soil particles")
    check(c.find("sounds/cut").get("template") == "cropCutting", "HDR-140 the cropCutting sound")
    t = HDR.find("turnOnVehicle")
    check(t.get("turnedOnByAttacherVehicle") == "true" and t.get("turnOffIfNotAllowed") == "true",
          "HDR-150 turned on by the Tiger, off when not allowed")
    snds = {s.tag: (s.get("template"), s.get("volumeScale")) for s in t.find("sounds")}
    check(snds == {"start": ("harvesterToolRopaStart", "1.3"), "work": ("harvesterToolRopaWork", "1.3"),
                   "stop": ("harvesterToolRopaStop", "1.3")}, "HDR-150 Ropa header sounds at 1.3")


def test_header_fold_ai_wear():
    fp = HDR.find("foldable/foldingConfigurations/foldingConfiguration/foldingParts")
    parts = fp.findall("foldingPart")
    check(len(HDR.findall("foldable/foldingConfigurations/foldingConfiguration")) == 1 and len(parts) == 1
          and parts[0].get("animationName") == "folding", "HDR-200 one folding configuration 'folding'")
    fold = anim(HDR, "folding")
    rot = {(p.get("node"), p.get("endRot")) for p in fold.findall("part")}
    check(("liftingUnit", "-90 0 0") in rot and ("rowDetectorArm1", "-148 0 0") in rot,
          "HDR-200 row detector arms swing up and the lifting unit turns 90 degrees")
    check(fp.get("turnOnFoldMinLimit") == "0" and fp.get("turnOnFoldMaxLimit") == "0.1", "HDR-200 turns on unfolded")
    srp = HDR.findall("speedRotatingParts/speedRotatingPart")
    check([attrs(p) for p in srp] == [{"node": "grabbingWheel", "radius": "0.421", "groundReferenceNodeIndex": "1",
                                       "foldMinLimit": "0", "foldMaxLimit": "0.1"}],
          "HDR-210 the depth wheel rolls with the ground while unfolded")
    rmp = HDR.findall("randomlyMovingParts/randomlyMovingPart")
    check([p.get("node") for p in rmp] == ["cutter%sRefRot" % n for n in ("12", "34", "56", "78", "09")]
          and all(p.get("rotMax") == "2" and p.get("isSpeedDependent") == "true" for p in rmp),
          "HDR-210 five lifting units shake up to 2 degrees, with speed")
    ai = HDR.find("ai")
    am, sm = ai.find("areaMarkers"), ai.find("sizeMarkers")
    check(all(x.get(k) for x in (am, sm) for k in ("leftNode", "rightNode", "backNode")),
          "HDR-300 area and size markers")
    check(attrs(ai.find("collisionTrigger")) == {"node": "aiCollisionNode", "width": "6.1", "height": "1.8"}
          and ai.find("overlap").get("value") == "0", "HDR-300 collision trigger 6.1 x 1.8, no overlap")
    ag = ai.find("agentAttachment")
    check(ag.get("width") == "4.7" and ag.get("height") == "3.4" and ag.get("length") == "3.2",
          "HDR-300 agent attachment 4.7 x 3.4 x 3.2")
    check(attrs(HDR.find("wearable")) == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"},
          "HDR-400 wear 480, x5, x2")
    check(attrs(HDR.find("washable")) == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "6",
                                          "fieldMultiplier": "2"}, "HDR-400 dirt 90, wash 1, x6, x2")


# ------------------------------------------------------------------------------------------------------ TRL
def test_trailer():
    base = TRL.find("base")
    check(base.find("mapHotspot").get("type") == "TOOL_TRAILED" and base.find("schemaOverlay").get("name") == "TOOL"
          and base.findtext("filename") == "rrXLTrailer/rrXLTrailer.i3d", "TRL-010 a trailed tool from its i3d")
    check(attrs(base.find("size")) == {"width": "3.03", "length": "11.35", "height": "2", "lengthOffset": "1.35"},
          "TRL-010 size 3.03 x 11.35 x 2 m, offset 1.35")
    check([c.get("mass") for c in base.findall("components/component")] == ["1200", "500", "500"],
          "TRL-020 frame 1,200 kg, dolly 500 kg, drawbar 500 kg")
    j = base.findall("components/joint")
    check([(x.get("component1"), x.get("component2"), x.get("rotLimit")) for x in j]
          == [("1", "2", "0 125 0"), ("2", "3", "20 0 0")], "TRL-020 dolly 125 degrees, drawbar 20 degrees")
    cp = base.find("components/collisionPair")
    check(attrs(cp) == {"component1": "1", "component2": "3", "enabled": "false"}, "TRL-020 frame and drawbar")
    confs = TRL.findall("wheels/wheelConfigurations/wheelConfiguration")
    wheels = confs[0].findall("wheels/wheel")
    tire = "$data/shared/wheels/tires/continental/contiCrossTracHS3/385_65R22_5.xml"
    check(len(confs) == 1 and confs[0].get("brand") == "CONTINENTAL" and len(wheels) == 4
          and all(w.get("filename") == tire and w.get("hasTireTracks") == "true" for w in wheels),
          "TRL-100 four Continental CrossTrac HS3 385/65 R22.5 with tire tracks")
    check(all(h.get("filename") == "$data/shared/wheels/hubs/hub_n6_1.xml" for h in TRL.findall("wheels/hubs/hub"))
          and len(TRL.findall("wheels/hubs/hub")) == 4, "TRL-100 hubs hub_n6_1")
    chocks = [(i, c.get("parkingNode")) for i, w in enumerate(wheels) for c in w.findall("wheelChock")]
    check(chocks == [(0, "wheelChock01"), (0, "wheelChock02")] and wheels[0].get("isLeft") == "true"
          and wheels[0].find("physics").get("repr") == "backLeftWheel", "TRL-100 two chocks on the left back wheel")
    j = TRL.findall("attachable/inputAttacherJoints/inputAttacherJoint")
    check(len(j) == 1 and j[0].get("jointType") == "trailer" and j[0].get("attacherHeight") == "0.9"
          and j[0].get("rootNode") == "rrXLTrailer_drawbar_component3", "TRL-110 trailer joint 0.9 m on the drawbar")
    check(TRL.find("attachable/support").get("animationName") == "moveSupport" and anim(TRL, "moveSupport") is not None
          and TRL.find("attachable/brakeForce").get("force") == "0.45", "TRL-110 support moveSupport, brake 0.45")
    hoses = TRL.findall("connectionHoses/hose")
    check([(h.get("type"), h.get("length")) for h in hoses]
          == [("airDoubleRed", "1.7"), ("airDoubleYellow", "1.7"), ("electric", "4.5")], "TRL-120 hoses 1.7/1.7/4.5 m")
    check(all(h.find("objectChange").get("visibilityActive") == "false"
              and h.find("objectChange").get("visibilityInactive") == "true" for h in hoses),
          "TRL-120 each shows its parked end while not connected")
    sl = [s.get("filename").split("/")[-1] for s in TRL.findall("lights/sharedLight")]
    check(sl.count("yellowRound_02.xml") == 4 and sl.count("redTriangle_01.xml") == 2
          and "sideMarker03_left.xml" in sl and "sideMarker03_right.xml" in sl and "rearLight08_left.xml" in sl
          and "rearLight08_right.xml" in sl and sl.count("plateNumberLight02.xml") == 2,
          "TRL-130 reflectors, triangles, side markers, rear and plate lights")
    high = TRL.find("lights/realLights/high")
    check(len(TRL.findall("lights/beaconLights/beaconLight")) == 1 and high.find("brakeLight") is not None
          and high.find("turnLightLeft") is not None and high.find("turnLightRight") is not None,
          "TRL-130 one beacon, brake and turn lights")
    plates = TRL.findall("licensePlates/licensePlate")
    check(len(plates) == 1 and plates[0].get("position") == "BACK" and plates[0].get("frame") == "false",
          "TRL-130 one back plate without frame")


def test_trailer_mount():
    d = TRL.find("dynamicMountAttacher")
    check(d.get("triggerNode") == "dynamicMountAttacher" and d.get("jointNode") == "cutterJointNode"
          and d.get("mountType") == "TYPE_AUTO_ATTACH_XYZ" and d.get("forceAcceleration") == "1500"
          and d.get("transferMass") == "true", "TRL-200 the game's dynamic mount for the header")
    check(d.find("animation").get("name") == "attachCutter" and anim(TRL, "attachCutter") is not None,
          "TRL-200 attachCutter plays when it mounts one")
    lp = d.find("lockPosition")
    check(attrs(lp) == {"xmlFilename": "rrXL9/rrXL9.xml", "jointNode": "cutterJointNode"},
          "TRL-210 locks a header whose path ends with rrXL9/rrXL9.xml")
    check(path(MD.find("storeItems/storeItem[2]").get("xmlFilename")).replace("\\", "/").endswith("rrXL9/rrXL9.xml"),
          "TRL-210 the mod's header path ends with rrXL9/rrXL9.xml")
    ag = TRL.find("ai/agentAttachment")
    check(ag.get("width") == "3.1" and ag.get("height") == "2" and ag.get("length") == "9"
          and ag.get("rotCenterWheelIndices") == "1 2" and ag.get("hasCollision") == "false",
          "TRL-300 agent attachment 3.1 x 2 x 9, around the back wheels, no collision")
    check(attrs(TRL.find("wearable")) == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"},
          "TRL-400 wear 480, x5, x2")
    check(attrs(TRL.find("washable")) == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "3",
                                          "fieldMultiplier": "2"}, "TRL-400 dirt 90, wash 1, x3, x2")


# ------------------------------------------------------------------------------------------------------ integrity
NODE_ATTRS = {"node", "linkNode", "repr", "driveNode", "startNode", "widthNode", "heightNode", "rootNode",
              "forceNode", "adapterNode", "leftNode", "rightNode", "backNode", "jointNode", "rotationNode",
              "translationNode", "referenceNode", "referencePoint", "referenceFrame", "localReferencePoint",
              "rotCenterNode", "triggerNode", "fillMassNode", "effectNode", "rotateNode", "aiReverserNode",
              "directionReferenceNode", "targetNode", "shadowFocusBox", "frontWheelNodes"}


def mapping_ids(veh):
    return {m.get("id"): m.get("node") for m in veh.iter("i3dMapping")}


def resolve(i3d, p):
    top = list(i3d.find("Scene"))
    comp, rest = p.split(">")
    node = top[int(comp)] if int(comp) < len(top) else None
    for i in (rest.split("|") if rest else []):
        kids = list(node) if node is not None else []
        node = kids[int(i)] if int(i) < len(kids) else None
    return node


def integrity(veh, i3d, who):
    maps = mapping_ids(veh)
    missing, used = [], 0
    for el in veh.iter():
        if el.tag == "i3dMapping":
            continue
        for k, v in el.attrib.items():
            if k in NODE_ATTRS and not re.match(r"^\d", v) and not v.startswith("$"):
                for name in v.split():
                    used += 1
                    if name not in maps:
                        missing.append("%s=%s" % (k, name))
    wrong = {}
    for name, p in maps.items():
        node = resolve(i3d, p)
        wrong[name] = node.get("name") if node is not None else None
    wrong = {k: v for k, v in wrong.items() if v != k}
    return used, missing, wrong, len(maps)


def test_integrity():
    used, missing, wrong, n = integrity(TIGER, I3D["tiger"], "Tiger")
    check(used > 200 and not missing, "TIGER-900 every node name has an i3d mapping (missing: %s)" % missing)
    check(n == 336 and wrong == {"decals01Back": "decals01"},
          "TIGER-910 every i3d mapping points to its node, except decals01Back -> decals01 (wrong: %s)" % wrong)
    back = list(I3D["tiger"].find("Scene"))[1]
    check(back.get("name") == "tiger6_back_component2" and resolve(I3D["tiger"], mapping_ids(TIGER)["decals01Back"])
          in list(back.iter()), "TIGER-910 decals01Back is on the back component")
    used, missing, wrong, n = integrity(HDR, I3D["hdr"], "header")
    check(used > 40 and not missing, "HDR-900 every node name of the header has an i3d mapping (missing: %s)" % missing)
    check(n == 120 and not wrong, "HDR-910 every i3d mapping of the header points to its node (wrong: %s)" % wrong)
    used, missing, wrong, n = integrity(TRL, I3D["trl"], "trailer")
    check(used > 40 and not missing, "TRL-900 every node name of the trailer has an i3d mapping (missing: %s)" % missing)
    check(n == 62 and not wrong, "TRL-910 every i3d mapping of the trailer points to its node (wrong: %s)" % wrong)


# ------------------------------------------------------------------------------------------------------ TINT / BELT data
def test_tint_textures():
    from PIL import Image
    for name, alpha in (("Light", 89), ("Medium", 153), ("Dark", 204)):
        rel = "textures/windowTint%s_diffuse.dds" % name
        w, h, mips, fourcc = dds(rel)
        check((w, h, fourcc) == (32, 32, b"DXT5"), "TINT-210 %s is 32x32 DXT5" % rel)
        im = Image.open(path(rel)).convert("RGBA")
        ext = im.getextrema()
        check(ext == ((16, 16), (20, 20), (16, 16), (alpha, alpha)),
              "TINT-210 %s is one color (16, 20, 16) with alpha %d (got %s)" % (name, alpha, ext))
        pct = int(re.search(r"\((\d+)%\)", [o.get("name") for o in TIGER.findall(
            "designConfigurations/designConfiguration") if o.get("name").startswith(name)][0]).group(1))
        check(round(alpha / 255 * 100) == pct, "TINT-210 %s's alpha matches its name (%d%%)" % (name, pct))


def belt_entries(veh):
    return [attrs(f) for f in veh.findall("proBeltMaterials/fillType")]


def test_field_peas():
    for veh, who in ((HDR, "regular header"), (MK2, "MK2")):
        check("peas" in veh.find("cutter").get("fruitTypes").split(),
              "HDR-101 MK2-041 %s harvests field peas separately from PEA" % who)
        check("peas" not in veh.find("fruitPreparer").get("fruitTypes").split(),
              "HDR-101 MK2-041 %s does not top field peas" % who)
    for cfg in TIGER.findall("fillUnit/fillUnitConfigurations/fillUnitConfiguration"):
        unit = cfg.find("fillUnits/fillUnit")
        check({"pea", "peas"} <= set(unit.get("fillTypes").split()),
              "TIGER-601 CFG-021 %s accepts PEA and PEAS" % cfg.get("name"))
    for veh in (TIGER, HDR, MK2):
        entries = {e["name"]: e for e in belt_entries(veh)}
        check("PEAS" in entries and all(entries["PEAS"][k] == entries["PEA"][k]
              for k in ("dirt", "clean", "normal", "specular")),
              "BELT-301 field peas reuse the four standard pea textures")


def test_belt_data():
    crops = {"CARROT": "carrot", "PARSNIP": "parsnip", "GREENBEAN": "greenbean", "PEA": "pea", "SPINACH": "spinach",
             "SUGARCANE": "sugarcane", "PEAS": "pea"}
    for veh, who in ((TIGER, "Tiger"), (HDR, "header"), (MK2, "MK2")):
        entries = belt_entries(veh)
        check([e["name"] for e in entries] == list(crops), "BELT-301 the %s lists the seven crops" % who)
        for e in entries:
            d = "effects/belt/%s/" % crops[e["name"]]
            check(all(e[k].startswith(d) for k in ("dirt", "clean", "normal", "specular"))
                  and "Dirt_diffuse" in e["dirt"] and "Clean_diffuse" in e["clean"]
                  and e["normal"].endswith("_normal.dds") and e["specular"].endswith("_specular.dds"),
                  "BELT-301 %s %s: four textures under %s" % (who, e["name"], d))
    check(belt_entries(TIGER) == belt_entries(HDR), "BELT-301 the Tiger and the header list the same textures")
    game = {"sugarBeet", "beetroot", "potato", "onion"}
    ours = {n.lower() for n in crops}
    tank = TIGER.find("fillUnit/fillUnitConfigurations/fillUnitConfiguration/fillUnits/fillUnit").get("fillTypes")
    check({c.lower() for c in tank.split()} == ours | {g.lower() for g in game} and not (ours & {g.lower() for g in game}),
          "BELT-301 the seven plus the game's four are exactly the tank's eleven crops")
    for e in belt_entries(TIGER):
        for k in ("dirt", "clean", "normal", "specular"):
            w, h, mips, fourcc = dds(e[k])
            want = b"DXT5" if k in ("dirt", "clean") else b"DXT1"
            check((w, h, mips, fourcc) == (512, 512, 8, want),
                  "BELT-310 %s is 512x512 %s with 8 mipmap levels" % (e[k], want.decode()))


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        try:
            t()
        except Exception as e:  # a crash in one test is a failure, the others still run
            FAILS.append("%s crashed: %r" % (t.__name__, e))
            print("FAIL %s crashed: %r" % (t.__name__, e))
    print("test_data: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
