-- Scenarios for the mod's four scripts, run by tests/test_scripts.py after tests/stubs.lua and the scripts.
-- xmlFromString(text) (set by test_scripts.py) gives an XML file for a made-up vehicle.

local function count(t) local n = 0 for _ in pairs(t) do n = n + 1 end return n end
local function listeners(spec)
    local vt = newVehicleType()
    spec.registerEventListeners(vt)
    local names = {}
    for _, l in ipairs(vt.listeners) do table.insert(names, l.name .. (l.spec == spec and "" or "?")) end
    return table.concat(names, " ")
end

-- =========================================================================================== WindowTint
WindowTint.initSpecialization()
check(WindowTint.prerequisitesPresent({}) == true, "TINT-010 no prerequisites")
check(listeners(WindowTint) == "onLoadFinished", "TINT-010 listens to onLoadFinished")
check(SCHEMA["vehicle.windowTint#diffuseMap"].type == "STRING" and SCHEMA["vehicle.windowTint#diffuseMap"].default == "window_diffuse"
    and SCHEMA["vehicle.windowTint#detailDiffuseMap"].default == "clear_diffuse"
    and SCHEMA["vehicle.windowTint#node"].type == "NODE_INDEX"
    and SCHEMA["vehicle.designConfigurations.designConfiguration(?).windowTint#filename"].type == "STRING"
    and SCHEMA["vehicle.windowTint#node"].spec == "WindowTint",
    "TINT-010 the window tint keys and their defaults")

local TINT_XML = [[<vehicle>%s<designConfigurations>
    <designConfiguration name="Clear"/>
    <designConfiguration name="Dark"><windowTint filename="%s"/></designConfiguration>
</designConfigurations></vehicle>]]

-- a cab with glass (two shapes, one nested, one in slot 1), a window frame, other materials, and a second component
local function tintScene(windowTintTag, tintFile, configurations, twiceSameComponent)
    resetWorld()
    local s = {}
    s.comp1 = newNode("cab", "TG")
    s.comp2 = newNode("body", "TG")
    s.glass = newMaterial({diffuse = "data/shared/Window_Diffuse.png", custom = {detailDiffuse = "data/detail/CLEAR_diffuse.png"}})
    s.frame = newMaterial({diffuse = "data/shared/window_diffuse.png", custom = {detailDiffuse = "data/detail/plasticPainted_diffuse.png"}})
    s.noDetail = newMaterial({diffuse = "data/shared/window_diffuse.png"})
    s.other = newMaterial({diffuse = "data/paint.png", custom = {detailDiffuse = "data/detail/clear_diffuse.png"}})
    s.glassA = newNode("glassA", "SHAPE", s.comp1, {s.glass})
    s.group = newNode("group", "TG", s.comp1)
    s.glassB = newNode("glassB", "SHAPE", s.group, {s.other, s.glass})
    s.frameShape = newNode("frame", "SHAPE", s.comp1, {s.frame, s.noDetail})
    s.bodyGlass = newNode("sightGlass", "SHAPE", s.comp2, {s.glass})
    local xml = makeXml(xmlFromString(string.format(TINT_XML, windowTintTag or "", tintFile or "textures/dark.dds")))
    local comps = {s.comp1, s.comp2}
    if twiceSameComponent then comps = {s.comp1, s.comp1} end
    s.vehicle = makeVehicle({xmlFile = xml, configurations = configurations or {design = 2}, components = comps,
        mappings = {cabNode = s.comp1}})
    return s
end

-- TINT-100 no design configuration, or Clear: nothing happens
local s = tintScene(nil, nil, {})
WindowTint.onLoadFinished(s.vehicle)
check(#CALLS == 0 and #LOG == 0, "TINT-100 without a design configuration nothing changes")
s = tintScene(nil, nil, {design = 1})
WindowTint.onLoadFinished(s.vehicle)
check(#CALLS == 0 and #LOG == 0 and getMaterial(s.glassA, 0) == s.glass, "TINT-100 Clear (no windowTint) changes nothing")

-- TINT-110 .. TINT-140 a tint on the whole vehicle
s = tintScene(nil, "textures/dark.dds", {design = 2})
local diffuseReads = {}
local realRead = getMaterialDiffuseMapFilename
getMaterialDiffuseMapFilename = function(m) diffuseReads[m] = (diffuseReads[m] or 0) + 1 return realRead(m) end
WindowTint.onLoadFinished(s.vehicle)
getMaterialDiffuseMapFilename = realRead
local copies = callsOf("setMaterialDiffuseMapFromFile")
local copy1 = copies[1] or {}
check(#copies == 1 and copy1[1] == s.glass and copy1[2] == "MOD/textures/dark.dds",
    "TINT-110 the tint file is taken relative to the mod's folder")
check(copy1[3] == true and copy1[4] == true and copy1[5] == false,
    "TINT-140 the glass is copied with setMaterialDiffuseMapFromFile(material, file, true, true, false)")
local tinted = getMaterial(s.glassA, 0)
check(tinted ~= s.glass and MATERIALS[tinted].diffuse == "MOD/textures/dark.dds", "TINT-140 the glass slot gets the tinted copy")
check(getMaterial(s.glassB, 1) == tinted and getMaterial(s.glassB, 0) == s.other,
    "TINT-140 every slot that used the glass gets the same copy, other slots stay")
check(getMaterial(s.bodyGlass, 0) == tinted, "TINT-120 without windowTint#node, glass on every component is tinted")
check(getMaterial(s.frameShape, 0) == s.frame and getMaterial(s.frameShape, 1) == s.noDetail,
    "TINT-130 a frame with another detail map, or a material without a detail map, is not glass")
check(getMaterial(s.glassB, 0) == s.other, "TINT-130 a material whose diffuse map isn't the window texture is not glass")
check(diffuseReads[s.glass] == 1, "TINT-130 each material is tested once (" .. tostring(diffuseReads[s.glass]) .. ")")
check(#LOG == 0, "TINT-150 no warning when glass was found")

-- TINT-120 only below windowTint#node
s = tintScene('<windowTint node="cabNode"/>', "textures/dark.dds", {design = 2})
WindowTint.onLoadFinished(s.vehicle)
check(getMaterial(s.glassA, 0) ~= s.glass and getMaterial(s.bodyGlass, 0) == s.glass,
    "TINT-120 with windowTint#node only the glass below that node is tinted")

-- TINT-130 the texts compared in lower case, from the XML
s = tintScene('<windowTint diffuseMap="PAINT" detailDiffuseMap="Clear_Diffuse"/>', "textures/dark.dds", {design = 2})
WindowTint.onLoadFinished(s.vehicle)
check(getMaterial(s.glassB, 0) ~= s.other and getMaterial(s.glassA, 0) == s.glass,
    "TINT-130 the diffuseMap and detailDiffuseMap texts come from the XML, compared in lower case")

-- TINT-140 the copy is never tinted again (a tint file whose name contains the glass text, the same node met twice)
s = tintScene(nil, "textures/window_diffuse_dark.dds", {design = 2}, true)
WindowTint.onLoadFinished(s.vehicle)
check(#callsOf("setMaterialDiffuseMapFromFile") == 1 and MATERIALS[getMaterial(s.glassA, 0)].from == s.glass,
    "TINT-140 the tinted copy itself is never tinted again")

-- TINT-150 no glass: warning
s = tintScene('<windowTint diffuseMap="nothing" detailDiffuseMap="none"/>', "textures/dark.dds", {design = 2})
WindowTint.onLoadFinished(s.vehicle)
check(logged("xmlWarning", "Window tint: no glass with diffuse map 'nothing' and detail diffuse map 'none' found") == 1
    and #callsOf("setMaterialDiffuseMapFromFile") == 0, "TINT-150 no glass found: the XML warning")

-- =========================================================================================== ProPaint
ProPaint.initSpecialization()
check(ProPaint.prerequisitesPresent({}) == true, "PAINT-010 no prerequisites")
check(listeners(ProPaint) == "onLoadFinished", "PAINT-010 listens to onLoadFinished")
local P = "vehicle.proPaint.paint(?)#"
check(SCHEMA[P .. "colorScale"].type == "STRING" and SCHEMA[P .. "skipFirst"].type == "BOOL"
    and SCHEMA[P .. "colorOnly"].type == "BOOL" and SCHEMA[P .. "configName"].type == "STRING"
    and SCHEMA[P .. "nodes"].type == "STRING" and SCHEMA[P .. "excludeNodes"].type == "STRING"
    and SCHEMA[P .. "detailMap"].type == "STRING" and SCHEMA[P .. "colorScale"].spec == "ProPaint",
    "PAINT-010 the paint keys and their types")

local RED, GREEN = {1, 0, 0}, {0, 1, 0}
local function paintScene(entries, configurations, materialsFor)
    resetWorld()
    for _, c in ipairs(materialsFor or {"baseColor", "designColor"}) do colorMaterial(c) end
    local s = {}
    s.comp = newNode("comp", "SHAPE", nil, {})
    s.red = newMaterial({params = {colorScale = {1, 0, 0, 1}}, custom = {detailDiffuse = "data/plasticPainted_diffuse.png"}})
    s.redNear = newMaterial({params = {colorScale = {1.0009, 0.0009, -0.0009}}})
    s.redFar = newMaterial({params = {colorScale = {1.0011, 0, 0}}})
    s.green = newMaterial({params = {colorScale = {0, 1, 0}}, custom = {detailDiffuse = "data/metal_diffuse.png"}})
    s.plain = newMaterial({})
    s.noShader = newMaterial({params = {colorScale = {1, 0, 0}}, shader = false})
    s.body = newNode("body", "SHAPE", s.comp, {s.red, s.green, s.plain})
    s.near = newNode("near", "SHAPE", s.comp, {s.redNear})
    s.far = newNode("far", "SHAPE", s.comp, {s.redFar})
    s.belt = newNode("belt", "SHAPE", s.comp, {s.red})
    s.unpainted = newNode("unpainted", "SHAPE", s.comp, {s.noShader})
    s.wheel = newNode("visualWheel", "SHAPE", s.comp, {s.red})
    s.rim = newNode("rim", "SHAPE", s.wheel, {s.red})
    s.comp2 = newNode("comp2", "TG")
    s.cab = newNode("cab", "SHAPE", s.comp2, {s.green})
    local xml = "<vehicle><proPaint>" .. table.concat(entries, "") .. "</proPaint></vehicle>"
    s.vehicle = makeVehicle({xmlFile = makeXml(xmlFromString(xml)), configurations = configurations or {},
        components = {s.comp, s.comp2}})
    return s
end
local function painted(s, node, slot)
    local out = {}
    for _, a in ipairs(APPLIED) do
        if a.node == node and a.slot == slot then table.insert(out, a) end
    end
    return out
end
local function one(s, node, slot, config)
    local p = painted(s, node, slot)
    return #p == 1 and p[1].config == config
end

-- PAINT-100 default configuration baseColor; configName picks another
s = paintScene({'<paint colorScale="1 0 0"/>', '<paint colorScale="0 1 0" configName="designColor" colorOnly="true"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(one(s, s.body, 0, "baseColor"), "PAINT-100 an entry without configName paints with baseColor")
check(one(s, s.body, 1, "designColor") and one(s, s.cab, 0, "designColor"), "PAINT-100 configName picks the configuration")
check(#painted(s, s.body, 2) == 0, "PAINT-210 a material without colorScale is not painted")
check(painted(s, s.body, 0)[1].colorOnly == false and painted(s, s.body, 1)[1].colorOnly == true,
    "PAINT-220 colorOnly is passed on, default false")
check(#painted(s, s.cab, 0) == 1, "PAINT-200 every component is walked")

-- PAINT-110 invalid entries
s = paintScene({'<paint colorScale="1 0"/>', '<paint configName="designColor"/>', '<paint colorScale="1 x 0"/>',
    '<paint colorScale="0 1 0"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(logged("xmlWarning", "Invalid colorScale '1 0' in 'vehicle.proPaint.paint(0)'") == 1,
    "PAINT-110 fewer than three numbers: the XML warning")
check(logged("xmlWarning", "Invalid colorScale 'nil' in 'vehicle.proPaint.paint(1)'") == 1,
    "PAINT-110 neither colorScale nor nodes: the XML warning")
check(logged("xmlWarning", "Invalid colorScale '1 x 0' in 'vehicle.proPaint.paint(2)'") == 1,
    "PAINT-110 a colorScale that isn't numbers: the XML warning")
check(#painted(s, s.body, 0) == 0 and one(s, s.body, 1, "baseColor") and #APPLIED == 2,
    "PAINT-110 invalid entries are skipped, the others still paint")

-- PAINT-115 an empty nodes list
s = paintScene({'<paint nodes=""/>', '<paint colorScale="1 0 0" nodes="  "/>', '<paint colorScale="0 1 0" nodes="body"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(logged("xmlWarning", "Empty nodes in 'vehicle.proPaint.paint(0)'") == 1
    and logged("xmlWarning", "Empty nodes in 'vehicle.proPaint.paint(1)'") == 1 and #LOG == 2,
    "PAINT-115 an empty or blank nodes list: the XML warning")
check(#APPLIED == 1 and one(s, s.body, 1, "baseColor"), "PAINT-115 the empty entries are skipped, the others still paint")

-- an entry with nodes and no colorScale matches every color on those shapes
s = paintScene({'<paint nodes="body"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(one(s, s.body, 0, "baseColor") and one(s, s.body, 1, "baseColor") and #APPLIED == 2 and #LOG == 0,
    "PAINT-210 an entry without colorScale (but with nodes) matches every color")

-- PAINT-120 skipFirst
for _, case in ipairs({{nil, 0}, {1, 0}, {2, 1}, {7, 1}}) do
    s = paintScene({'<paint colorScale="1 0 0" skipFirst="true"/>'}, {baseColor = case[1]})
    ProPaint.onLoadFinished(s.vehicle)
    check(#painted(s, s.body, 0) == case[2], "PAINT-120 skipFirst with option " .. tostring(case[1]))
end
s = paintScene({'<paint colorScale="1 0 0" skipFirst="true" configName="designColor"/>'}, {baseColor = 2, designColor = 1})
ProPaint.onLoadFinished(s.vehicle)
check(#APPLIED == 0, "PAINT-120 skipFirst looks at the entry's own configuration")
s = paintScene({'<paint colorScale="1 0 0" skipFirst="false"/>'}, {baseColor = 1})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.body, 0) == 1, "PAINT-120 without skipFirst the first option paints too")

-- PAINT-130 no material: skipped; nothing left: nothing walked
s = paintScene({'<paint colorScale="1 0 0" configName="rimColor"/>', '<paint colorScale="0 1 0"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.body, 0) == 0 and one(s, s.body, 1, "baseColor"), "PAINT-130 an entry whose configuration has no material is skipped")
s = paintScene({'<paint colorScale="1 0 0" configName="rimColor"/>'})
local walked = 0
local realChildren = getNumOfChildren
getNumOfChildren = function(n) walked = walked + 1 return realChildren(n) end
ProPaint.onLoadFinished(s.vehicle)
getNumOfChildren = realChildren
check(#APPLIED == 0 and walked == 0, "PAINT-130 no entry left: the nodes aren't walked")

-- PAINT-200 visualWheel and below left alone
s = paintScene({'<paint colorScale="1 0 0"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.wheel, 0) == 0 and #painted(s, s.rim, 0) == 0 and #painted(s, s.belt, 0) == 1,
    "PAINT-200 visualWheel and everything below it are left alone")

-- PAINT-210 matching
check(#painted(s, s.near, 0) == 1 and #painted(s, s.far, 0) == 0, "PAINT-210 each channel within 0.001")
check(#painted(s, s.unpainted, 0) == 0, "PAINT-210 a shape without the colorScale shader parameter is not painted")
s = paintScene({'<paint colorScale="1 0 0" nodes="belt  far"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.belt, 0) == 1 and #painted(s, s.body, 0) == 0, "PAINT-210 nodes limits the shapes")
s = paintScene({'<paint colorScale="1 0 0" excludeNodes="belt"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.belt, 0) == 0 and #painted(s, s.body, 0) == 1, "PAINT-210 excludeNodes leaves shapes out")
s = paintScene({'<paint colorScale="1 0 0" detailMap="plasticPainted"/>', '<paint colorScale="0 1 0" detailMap="plasticPainted"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(#painted(s, s.body, 0) == 1 and #painted(s, s.body, 1) == 0 and #painted(s, s.near, 0) == 0,
    "PAINT-210 detailMap: only materials whose detail diffuse map contains the text")
s = paintScene({'<paint colorScale="1 0 0" configName="designColor" nodes="belt"/>', '<paint colorScale="1 0 0"/>',
    '<paint colorScale="1 0 0" configName="designColor"/>'})
ProPaint.onLoadFinished(s.vehicle)
check(one(s, s.belt, 0, "designColor") and one(s, s.body, 0, "baseColor"), "PAINT-210 the first matching entry paints")

-- PAINT-220 collect first, paint afterwards
s = paintScene({'<paint colorScale="1 0 0"/>', '<paint colorScale="0 1 0"/>'})
local order, reads = {}, getMaterialCustomParameter
getMaterialCustomParameter = function(...) table.insert(order, "read") return reads(...) end
for _, m in pairs(COLOR_MATERIALS) do
    local apply = m.applyToMaterial
    m.applyToMaterial = function(self, ...) table.insert(order, "paint") return apply(self, ...) end
end
ProPaint.onLoadFinished(s.vehicle)
getMaterialCustomParameter = reads
local lastRead, firstPaint = 0, nil
for i, o in ipairs(order) do
    if o == "read" then lastRead = i elseif firstPaint == nil then firstPaint = i end
end
check(firstPaint ~= nil and firstPaint > lastRead and #APPLIED == 5, "PAINT-220 all slots are collected before any is painted")

-- =========================================================================================== ProBeltMaterials
ProBeltMaterials.initSpecialization()
check(ProBeltMaterials.prerequisitesPresent({}) == true, "BELT-010 no prerequisites")
check(listeners(ProBeltMaterials) == "onLoad", "BELT-010 listens to onLoad")
local B = "vehicle.proBeltMaterials.fillType(?)#"
check(SCHEMA[B .. "name"].type == "STRING" and SCHEMA[B .. "dirt"].type == "STRING" and SCHEMA[B .. "clean"].type == "STRING"
    and SCHEMA[B .. "normal"].type == "STRING" and SCHEMA[B .. "specular"].type == "STRING"
    and SCHEMA[B .. "name"].spec == "ProBeltMaterials", "BELT-010 the belt keys")

local function beltScene(entries, donors, shapes)
    resetWorld()
    local s = {donors = {}}
    for _, d in ipairs(donors or {{"SUGARBEET", "BELT_CROPDIRT"}, {"SUGARBEET", "BELT_CROPCLEAN"}}) do
        s.donors[d[1] .. d[2]] = gameBeltMaterial(d[1], d[2])
    end
    s.comp = newNode("comp", shapes == "none" and "TG" or "SHAPE", nil, {newMaterial({})})
    if shapes ~= "none" then
        s.group = newNode("group", "TG", s.comp)
        s.mid = newNode("mid", "SHAPE", s.group, {newMaterial({})})
        s.sub = newNode("sub", "TG", s.mid)
        if shapes ~= "noLeaf" then
            s.leaf = newNode("leaf", "SHAPE", s.sub, {newMaterial({})})
            s.leaf2 = newNode("leaf2", "SHAPE", s.comp, {newMaterial({})})
        end
    end
    local xml = "<vehicle><proBeltMaterials>" .. table.concat(entries, "") .. "</proBeltMaterials></vehicle>"
    s.vehicle = makeVehicle({xmlFile = makeXml(xmlFromString(xml)), components = {s.comp}, configFileName = "belt.xml"})
    return s
end
local CARROT = '<fillType name="CARROT" dirt="b/cDirt.dds" clean="b/cClean.dds" normal="b/c_n.dds" specular="b/c_s.dds"/>'
local function material(cropName, typeName) return g_materialManager:getMaterial(ft(cropName), typeName, 1) end

-- BELT-100 / BELT-130 / BELT-150 a crop gets both materials
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
local dirt, clean = material("CARROT", "BELT_CROPDIRT"), material("CARROT", "BELT_CROPCLEAN")
local dirtM, cleanM = MATERIALS[dirt] or {}, MATERIALS[clean] or {}
check(dirt ~= nil and clean ~= nil and dirt ~= clean, "BELT-100 the crop gets a BELT_CROPDIRT and a BELT_CROPCLEAN material")
check(dirtM.diffuse == "MOD/b/cDirt.dds" and cleanM.diffuse == "MOD/b/cClean.dds",
    "BELT-100 dirt and clean textures, relative to the mod's folder")
check(dirtM.normal == "MOD/b/c_n.dds" and dirtM.gloss == "MOD/b/c_s.dds"
    and cleanM.normal == "MOD/b/c_n.dds" and cleanM.gloss == "MOD/b/c_s.dds",
    "BELT-100 both with the normal and specular maps")
local adds = callsOf("addMaterial")
check(#adds == 2 and adds[1][1] == ft("CARROT") and adds[1][2] == "BELT_CROPDIRT" and adds[1][3] == 1 and adds[1][4] == dirt
    and adds[2][2] == "BELT_CROPCLEAN" and adds[2][4] == clean, "BELT-150 registered for the crop, the type and material index 1")
check(ProBeltMaterials.materials[ft("CARROT")].BELT_CROPDIRT == dirt and ProBeltMaterials.materials[ft("CARROT")].BELT_CROPCLEAN == clean,
    "BELT-150 the script remembers what it registered")
check(logged("info", "ProBeltMaterials: registered BELT_CROPDIRT belt material for CARROT (MOD/b/cDirt.dds)") == 1
    and logged("info", "ProBeltMaterials: registered BELT_CROPCLEAN belt material for CARROT (MOD/b/cClean.dds)") == 1,
    "BELT-150 the registration is logged")
local diff = callsOf("setMaterialDiffuseMapFromFile")
check(#diff == 2 and diff[1][1] == s.donors.SUGARBEETBELT_CROPDIRT and diff[2][1] == s.donors.SUGARBEETBELT_CROPCLEAN,
    "BELT-130 each copy starts from the game's material of the same type")
check(diff[1][3] == true and diff[1][4] == true and diff[1][5] == false, "BELT-130 diffuse map loaded with (true, true, false)")
local nrm, gls = callsOf("setMaterialNormalMapFromFile"), callsOf("setMaterialGlossMapFromFile")
check(#nrm == 2 and nrm[1][3] == true and nrm[1][4] == false and nrm[1][5] == false
    and #gls == 2 and gls[1][3] == true and gls[1][4] == false and gls[1][5] == false,
    "BELT-130 normal and specular (gloss) maps loaded with (true, false, false)")

-- BELT-140 the hidden holder
local holder = ProBeltMaterials.holderNode
check(holder ~= nil and getName(holder) == "proBeltMaterialHolder" and NODES[holder].parent == ROOT and NODES[holder].visible == false,
    "BELT-140 one invisible node proBeltMaterialHolder in the scene root")
check(#callsOf("createTransformGroup") == 1 and getNumOfChildren(holder) == 2, "BELT-140 made once, one shape per material")
local clones = callsOf("clone")
check(#clones == 2 and clones[1][1] == s.leaf and clones[2][1] == s.leaf,
    "BELT-140 the template is the first shape without children (depth first)")
check(getMaterial(getChildAt(holder, 0), 0) == dirt and getMaterial(getChildAt(holder, 1), 0) == clean,
    "BELT-140 each holder shape carries its material")

-- BELT-120 already there: nothing made (a second vehicle, and a game material)
ProBeltMaterials.onLoad(s.vehicle)
check(#callsOf("addMaterial") == 2 and #callsOf("clone") == 2, "BELT-120 an earlier vehicle's material is kept, nothing made")
s = beltScene({'<fillType name="ONION" dirt="b/oDirt.dds" clean="b/oClean.dds"/>'},
    {{"SUGARBEET", "BELT_CROPDIRT"}, {"SUGARBEET", "BELT_CROPCLEAN"}, {"ONION", "BELT_CROPDIRT"}})
ProBeltMaterials.onLoad(s.vehicle)
check(material("ONION", "BELT_CROPDIRT") == s.donors.ONIONBELT_CROPDIRT and #callsOf("addMaterial") == 1
    and callsOf("addMaterial")[1][2] == "BELT_CROPCLEAN", "BELT-120 a crop's game material of a type is kept, the other is made")
s = beltScene({'<fillType name="PEA" dirt="b/pDirt.dds"/>'})
ProBeltMaterials.onLoad(s.vehicle)
check(#callsOf("addMaterial") == 1 and callsOf("addMaterial")[1][2] == "BELT_CROPDIRT"
    and #callsOf("setMaterialNormalMapFromFile") == 0 and #callsOf("setMaterialGlossMapFromFile") == 0,
    "BELT-120 BELT-130 no clean texture: no clean material; no normal or specular: none loaded")

-- BELT-110 unknown fill type
s = beltScene({'<fillType name="TURNIP" dirt="b/t.dds" clean="b/t2.dds"/>', CARROT})
ProBeltMaterials.onLoad(s.vehicle)
check(logged("xmlWarning", "Unknown fill type 'TURNIP' in 'vehicle.proBeltMaterials.fillType(0)'") == 1
    and #callsOf("addMaterial") == 2, "BELT-110 an unknown fill type is skipped with the warning, the next entry still works")

-- BELT-130 donor order and no donor
s = beltScene({CARROT}, {{"ONION", "BELT_CROPDIRT"}, {"POTATO", "BELT_CROPDIRT"}, {"BEETROOT", "BELT_CROPDIRT"}})
ProBeltMaterials.onLoad(s.vehicle)
check(callsOf("setMaterialDiffuseMapFromFile")[1][1] == s.donors.POTATOBELT_CROPDIRT,
    "BELT-130 the donor is the first of sugar beet, potato, beetroot, onion that has one")
check(logged("warning", "ProBeltMaterials: no base game 'BELT_CROPCLEAN' material found to clone") == 1
    and #callsOf("addMaterial") == 1, "BELT-130 no game material of the type: warning, nothing made")
s = beltScene({CARROT}, {{"BEETROOT", "BELT_CROPDIRT"}, {"ONION", "BELT_CROPDIRT"}})
ProBeltMaterials.onLoad(s.vehicle)
check(callsOf("setMaterialDiffuseMapFromFile")[1][1] == s.donors.BEETROOTBELT_CROPDIRT, "BELT-130 beetroot comes before onion")

-- BELT-140 fallback template and no shape
s = beltScene({CARROT}, nil, "noLeaf")
ProBeltMaterials.onLoad(s.vehicle)
holder = ProBeltMaterials.holderNode
check(callsOf("clone")[1][1] == s.comp and getNumOfChildren(getChildAt(holder, 0)) == 0 and NODES[s.comp].children[1] == s.group,
    "BELT-140 no childless shape: the first shape is copied and the copy's children removed")
s = beltScene({CARROT}, nil, "none")
ProBeltMaterials.onLoad(s.vehicle)
check(logged("warning", "ProBeltMaterials: no shape found on 'belt.xml' to hold the belt materials") == 2
    and #callsOf("addMaterial") == 0 and ProBeltMaterials.materials[ft("CARROT")] == nil,
    "BELT-140 no shape: warning, the crop gets no material")
check(#callsOf("setMaterialDiffuseMapFromFile") == 0 and #callsOf("setMaterialNormalMapFromFile") == 0
    and #callsOf("setMaterialGlossMapFromFile") == 0 and #callsOf("clone") == 0,
    "BELT-145 no shape: no texture is loaded and no material copy is made")
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
holder = ProBeltMaterials.holderNode
delete(holder)
ProBeltMaterials.addMaterial(s.vehicle, ft("PEA"), "BELT_CROPDIRT", "MOD/b/p.dds")
check(ProBeltMaterials.holderNode ~= holder and entityExists(ProBeltMaterials.holderNode) and #callsOf("createTransformGroup") == 2,
    "BELT-140 a deleted holder is made again")

-- BELT-160 a new savegame
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
holder = ProBeltMaterials.holderNode
ProBeltMaterials.loggedFixes.x = true
g_materialManager.materials = {}
ProBeltMaterials.checkSession()
check(next(ProBeltMaterials.materials) == nil and next(ProBeltMaterials.loggedFixes) == nil and ProBeltMaterials.holderNode == nil,
    "BELT-160 a new material table: the script forgets its materials and logged fixes")
check(not entityExists(holder) and #callsOf("delete") == 1 and callsOf("delete")[1][1] == holder, "BELT-160 the holder node is deleted")
ProBeltMaterials.checkSession()
check(#callsOf("delete") == 1, "BELT-160 the same session: nothing forgotten again")
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
holder = ProBeltMaterials.holderNode
NODES[holder].name = "somethingElse"
g_materialManager.materials = {}
ProBeltMaterials.checkSession()
check(entityExists(holder) and #callsOf("delete") == 0, "BELT-160 a node with another name is not deleted")
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
holder = ProBeltMaterials.holderNode
delete(holder)
g_materialManager.materials = {}
ProBeltMaterials.checkSession()
check(#callsOf("delete") == 1, "BELT-160 a holder that no longer exists is not deleted again")

-- BELT-200 the safety net
s = beltScene({CARROT})
ProBeltMaterials.onLoad(s.vehicle)
dirt = material("CARROT", "BELT_CROPDIRT")
local otherMat = newMaterial({})
local beltNode = newNode("loadingAnimationDirt", "SHAPE", ROOT, {otherMat})
local effect = {materialType = "belt_cropDirt", node = beltNode}
EFFECT_RESULT = false
local before = #CALLS
local result = MorphPositionEffect.setEffectTypeInfo(effect, ft("CARROT"), "extra")
check(result == true and getMaterial(beltNode, 0) == dirt, "BELT-200 a belt without the crop's material gets it, success")
check(CALLS[before + 1].fn == "originalSetEffectTypeInfo" and CALLS[before + 1].args[2] == ft("CARROT"),
    "BELT-200 the game's setEffectTypeInfo runs first")
check(logged("info", "ProBeltMaterials: put the CARROT BELT_CROPDIRT material on belt effect 'loadingAnimationDirt'") == 1,
    "BELT-200 the fix is logged")
local sets = #callsOf("setMaterial")
result = MorphPositionEffect.setEffectTypeInfo(effect, ft("CARROT"))
check(result == true and #callsOf("setMaterial") == sets, "BELT-200 a belt that carries it already is left alone")
local beltNode2 = newNode("other", "SHAPE", ROOT, {otherMat})
MorphPositionEffect.setEffectTypeInfo({materialType = "BELT_CROPDIRT", node = beltNode2}, ft("CARROT"))
check(getMaterial(beltNode2, 0) == dirt and logged("info", "put the CARROT BELT_CROPDIRT material") == 1,
    "BELT-200 material type compared in upper case; logged once per crop and type")
for _, r in ipairs({true, false}) do
    EFFECT_RESULT = r
    check(MorphPositionEffect.setEffectTypeInfo({materialType = "belt_cropDirt", node = beltNode2}, ft("SUGARBEET")) == r
        and MorphPositionEffect.setEffectTypeInfo({materialType = "belt", node = beltNode2}, ft("CARROT")) == r
        and MorphPositionEffect.setEffectTypeInfo({node = beltNode2}, ft("CARROT")) == r
        and MorphPositionEffect.setEffectTypeInfo({materialType = "belt_cropDirt"}, ft("CARROT")) == r,
        "BELT-200 other crops, types, or no node: the game's result unchanged (" .. tostring(r) .. ")")
end
local gone = newNode("gone", "SHAPE", ROOT, {otherMat})
delete(gone)
EFFECT_RESULT = false
check(MorphPositionEffect.setEffectTypeInfo({materialType = "belt_cropDirt", node = gone}, ft("CARROT")) == false,
    "BELT-200 a deleted effect node is left alone")

-- =========================================================================================== PipeBeltStop
check(PipeBeltStop.prerequisitesPresent({Dischargeable}) == true and PipeBeltStop.prerequisitesPresent({}) == false,
    "PIPE-010 needs Dischargeable")
local vt = newVehicleType()
PipeBeltStop.registerOverwrittenFunctions(vt)
check(vt.overwritten.setDischargeState == PipeBeltStop.setDischargeState and count(vt.overwritten) == 1,
    "PIPE-010 overwrites setDischargeState")
local function discharge(isServer, state, noEventSend)
    local got
    local veh = {isServer = isServer}
    local ret = PipeBeltStop.setDischargeState(veh, function(self, st, nes)
        got = {self = self, state = st, noEventSend = nes}
        return "result"
    end, state, noEventSend)
    return got, ret, veh
end
local OFF, OBJ, GROUND = Dischargeable.DISCHARGE_STATE_OFF, Dischargeable.DISCHARGE_STATE_OBJECT, Dischargeable.DISCHARGE_STATE_GROUND
local got, ret, veh = discharge(true, OFF, true)
check(got.state == OFF and got.noEventSend == false and got.self == veh and ret == "result",
    "PIPE-020 on the server, OFF without event is sent with an event")
for _, c in ipairs({{false, OFF, true}, {true, OBJ, true}, {true, GROUND, true}, {true, OFF, false}, {true, OFF, nil},
        {false, OBJ, false}}) do
    got, ret = discharge(c[1], c[2], c[3])
    check(got.state == c[2] and got.noEventSend == c[3] and ret == "result",
        "PIPE-030 unchanged: server=" .. tostring(c[1]) .. " state=" .. c[2] .. " noEventSend=" .. tostring(c[3]))
end
