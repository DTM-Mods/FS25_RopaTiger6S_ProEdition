-- Small stand-ins for the GIANTS engine and game globals the mod's four scripts use, for the offline tests
-- (tests/test_scripts.py). They record what the scripts do: log lines, schema registrations, event listeners,
-- materials made and set, nodes made, linked, hidden and deleted.
-- The scene is a table of nodes (NODES) and materials (MATERIALS); test_scripts.py fills it from the real i3d files,
-- the scenarios in tests/script_scenarios.lua build small scenes of their own.

-- ------------------------------------------------------------------ log
LOG = {}
local function fmt(f, ...)
    local args = {...}
    for i = 1, select("#", ...) do
        if args[i] == nil then args[i] = "nil" end
    end
    return string.format(f, unpack(args, 1, select("#", ...)))
end
Logging = {
    warning = function(f, ...) table.insert(LOG, {level = "warning", text = fmt(f, ...)}) end,
    info = function(f, ...) table.insert(LOG, {level = "info", text = fmt(f, ...)}) end,
    xmlWarning = function(xmlFile, f, ...) table.insert(LOG, {level = "xmlWarning", text = fmt(f, ...)}) end,
    error = function(f, ...) table.insert(LOG, {level = "error", text = fmt(f, ...)}) end,
}
function logged(level, pattern)
    local n = 0
    for _, l in ipairs(LOG) do
        if l.level == level and string.find(l.text, pattern, 1, true) then n = n + 1 end
    end
    return n
end

-- ------------------------------------------------------------------ GIANTS Lua helpers
function string.split(str, sep)
    local out, start = {}, 1
    while true do
        local i, j = string.find(str, sep, start, true)
        if i == nil then
            table.insert(out, string.sub(str, start))
            return out
        end
        table.insert(out, string.sub(str, start, i - 1))
        start = j + 1
    end
end

function string.getVector(str)
    local out = {}
    for token in string.gmatch(str, "%S+") do
        local v = tonumber(token)
        if v == nil then return nil end
        table.insert(out, v)
    end
    return out
end

Utils = {
    getFilename = function(filename, baseDir)
        if string.sub(filename, 1, 1) == "$" then return string.sub(filename, 2) end
        return (baseDir or "") .. filename
    end,
    overwrittenFunction = function(old, new)
        return function(self, ...) return new(self, old, ...) end
    end,
}

-- ------------------------------------------------------------------ schema and specializations
XMLValueType = {STRING = "STRING", BOOL = "BOOL", NODE_INDEX = "NODE_INDEX", FLOAT = "FLOAT", INT = "INT"}
SCHEMA = {}
local currentSpec = nil
Vehicle = {xmlSchema = {
    setXMLSpecializationType = function(self, name) currentSpec = name end,
    register = function(self, valueType, key, desc, default, required)
        SCHEMA[key] = {type = valueType, default = default, spec = currentSpec, required = required}
    end,
}}

SpecializationUtil = {
    hasSpecialization = function(spec, list)
        for _, s in ipairs(list) do if s == spec then return true end end
        return false
    end,
    registerEventListener = function(vt, name, spec) table.insert(vt.listeners, {name = name, spec = spec}) end,
    registerOverwrittenFunction = function(vt, name, fn) vt.overwritten[name] = fn end,
    registerFunction = function(vt, name, fn) vt.functions[name] = fn end,
}
function newVehicleType()
    return {listeners = {}, overwritten = {}, functions = {}}
end

Dischargeable = {DISCHARGE_STATE_OFF = 0, DISCHARGE_STATE_OBJECT = 1, DISCHARGE_STATE_GROUND = 2}

-- ------------------------------------------------------------------ XML files (values read by test_scripts.py)
-- PY_XML_GET(handle, key) -> string or nil, PY_XML_HAS(handle, key) -> bool are set by test_scripts.py.
function makeXml(handle)
    local x = {handle = handle}
    function x:getValue(key, default, components, mappings)
        local norm = string.gsub(key, "%(%d+%)", "(?)")
        local reg = SCHEMA[norm]
        if reg == nil then error("XML key not registered: " .. norm) end
        local raw = PY_XML_GET(self.handle, key)
        if raw == nil then return default end
        if reg.type == "BOOL" then return string.lower(raw) == "true" end
        if reg.type == "NODE_INDEX" then return mappings ~= nil and mappings[raw] or nil end
        return raw
    end
    function x:iterate(key, fn)
        local i = 0
        while PY_XML_HAS(self.handle, key .. "(" .. i .. ")") do
            if fn(i + 1, key .. "(" .. i .. ")") == false then break end
            i = i + 1
        end
    end
    return x
end

-- ------------------------------------------------------------------ scene: nodes and materials
ClassIds = {SHAPE = "SHAPE", TRANSFORM_GROUP = "TG"}
NODES, MATERIALS, NEXT_ID = {}, {}, 1
CALLS = {}      -- engine calls that change things: {fn = name, args = {...}}
local function newId() local id = NEXT_ID; NEXT_ID = NEXT_ID + 1; return id end
local function record(fn, ...) table.insert(CALLS, {fn = fn, args = {...}}) end
function callsOf(fn)
    local out = {}
    for _, c in ipairs(CALLS) do if c.fn == fn then table.insert(out, c.args) end end
    return out
end

function newNode(name, class, parent, materials)
    local id = newId()
    NODES[id] = {name = name, class = class or "TG", children = {}, materials = materials or {}, visible = true}
    if parent ~= nil then link(parent, id) end
    return id
end

function newMaterial(def)
    local id = newId()
    def = def or {}
    MATERIALS[id] = {diffuse = def.diffuse, custom = def.custom or {}, params = def.params or {},
                     shader = def.shader ~= false, from = def.from, normal = def.normal, gloss = def.gloss}
    return id
end

local function copyMaterial(m, change)
    local src = MATERIALS[m]
    local id = newId()
    local custom, params = {}, {}
    for k, v in pairs(src.custom) do custom[k] = v end
    for k, v in pairs(src.params) do params[k] = v end
    MATERIALS[id] = {diffuse = src.diffuse, custom = custom, params = params, shader = src.shader, from = m,
                     normal = src.normal, gloss = src.gloss}
    for k, v in pairs(change) do MATERIALS[id][k] = v end
    return id
end

function link(parent, child)
    local c = NODES[child]
    if c.parent ~= nil then
        local siblings = NODES[c.parent].children
        for i, s in ipairs(siblings) do if s == child then table.remove(siblings, i) break end end
    end
    table.insert(NODES[parent].children, child)
    c.parent = parent
end

function getHasClassId(node, cls) return NODES[node].class == cls end
function getNumOfChildren(node) return #NODES[node].children end
function getChildAt(node, i) return NODES[node].children[i + 1] end
function getName(node) return NODES[node].name end
function getNumOfMaterials(node) return #NODES[node].materials end
function getMaterial(node, i) return NODES[node].materials[i + 1] end
function setMaterial(node, materialId, i)
    record("setMaterial", node, materialId, i)
    NODES[node].materials[i + 1] = materialId
end
function getHasShaderParameter(node, name)
    for _, m in ipairs(NODES[node].materials) do
        if MATERIALS[m].shader then return true end
    end
    return false
end
function getMaterialDiffuseMapFilename(m) return MATERIALS[m].diffuse end
function getMaterialCustomMapFilename(m, name) return MATERIALS[m].custom[name] end
function getMaterialCustomParameter(m, name)
    local p = MATERIALS[m].params[name]
    if p == nil then return nil end
    return p[1], p[2], p[3], p[4]
end
function setMaterialDiffuseMapFromFile(m, file, a, b, c)
    record("setMaterialDiffuseMapFromFile", m, file, a, b, c)
    return copyMaterial(m, {diffuse = file})
end
function setMaterialNormalMapFromFile(m, file, a, b, c)
    record("setMaterialNormalMapFromFile", m, file, a, b, c)
    return copyMaterial(m, {normal = file})
end
function setMaterialGlossMapFromFile(m, file, a, b, c)
    record("setMaterialGlossMapFromFile", m, file, a, b, c)
    return copyMaterial(m, {gloss = file})
end

ROOT = nil
function getRootNode() return ROOT end
function createTransformGroup(name) record("createTransformGroup", name) return newNode(name, "TG") end
function setVisibility(node, v) NODES[node].visible = v end
function entityExists(node) return node ~= nil and NODES[node] ~= nil and not NODES[node].deleted end
function delete(node)
    record("delete", node)
    local n = NODES[node]
    if n.parent ~= nil and NODES[n.parent] ~= nil then
        local siblings = NODES[n.parent].children
        for i, s in ipairs(siblings) do if s == node then table.remove(siblings, i) break end end
    end
    local function kill(id)
        NODES[id].deleted = true
        for _, c in ipairs(NODES[id].children) do kill(c) end
    end
    kill(node)
end
function clone(node, a, b, c)
    record("clone", node)
    local function copy(id)
        local src = NODES[id]
        local mats = {}
        for i, m in ipairs(src.materials) do mats[i] = m end
        local new = newNode(src.name, src.class, nil, mats)
        for _, ch in ipairs(src.children) do link(new, copy(ch)) end
        return new
    end
    return copy(node)
end

-- ------------------------------------------------------------------ game managers
FILL_TYPES = {"SUGARBEET", "POTATO", "BEETROOT", "ONION", "CARROT", "PARSNIP", "GREENBEAN", "PEA", "SPINACH", "SUGARCANE", "PEAS"}
g_fillTypeManager = {
    getFillTypeIndexByName = function(self, name)
        for i, n in ipairs(FILL_TYPES) do if n == name then return i end end
        return nil
    end,
    getFillTypeNameByIndex = function(self, index) return FILL_TYPES[index] end,
}
function ft(name) return g_fillTypeManager:getFillTypeIndexByName(name) end

g_materialManager = {
    materials = {},
    getMaterial = function(self, fillType, typeName, index)
        local byType = self.materials[fillType]
        local list = byType and byType[typeName]
        return list and list[index]
    end,
    getMaterialTypeByName = function(self, name) return {name = name} end,
    addMaterial = function(self, fillType, materialType, index, materialId)
        record("addMaterial", fillType, materialType.name, index, materialId)
        self.materials[fillType] = self.materials[fillType] or {}
        self.materials[fillType][materialType.name] = self.materials[fillType][materialType.name] or {}
        self.materials[fillType][materialType.name][index] = materialId
    end,
}
-- a game belt material of one type for one crop
function gameBeltMaterial(cropName, typeName)
    local m = newMaterial({diffuse = "data/" .. cropName .. "_" .. typeName .. ".png"})
    g_materialManager.materials[ft(cropName)] = g_materialManager.materials[ft(cropName)] or {}
    g_materialManager.materials[ft(cropName)][typeName] = g_materialManager.materials[ft(cropName)][typeName] or {}
    g_materialManager.materials[ft(cropName)][typeName][1] = m
    return m
end

-- the game's belt effect class, before ProBeltMaterials.lua hooks it
EFFECT_RESULT = false
MorphPositionEffect = {setEffectTypeInfo = function(self, fillType, ...)
    record("originalSetEffectTypeInfo", self, fillType)
    return EFFECT_RESULT
end}

-- the game's color configurations: one material object per configuration name, recording where it paints
COLOR_MATERIALS = {}
APPLIED = {}
function colorMaterial(configName)
    local m = {config = configName}
    function m:applyToMaterial(node, slot, colorOnly)
        table.insert(APPLIED, {config = self.config, node = node, slot = slot, colorOnly = colorOnly})
    end
    COLOR_MATERIALS[configName] = m
    return m
end
VehicleConfigurationItemColor = {
    getMaterialByColorConfiguration = function(vehicle, configName) return COLOR_MATERIALS[configName] end,
}

-- ------------------------------------------------------------------ reset between scenarios
function resetWorld()
    NODES, MATERIALS, NEXT_ID, CALLS, LOG, APPLIED = {}, {}, 1, {}, {}, {}
    COLOR_MATERIALS = {}
    ROOT = newNode("root", "TG")
    g_materialManager.materials = {}
    EFFECT_RESULT = false
end
resetWorld()

function makeVehicle(t)
    local v = {xmlFile = t.xmlFile, configurations = t.configurations or {}, components = {}, i3dMappings = t.mappings or {},
               baseDirectory = t.baseDirectory or "MOD/", isServer = t.isServer, configFileName = t.configFileName or "test.xml"}
    for _, c in ipairs(t.components or {}) do table.insert(v.components, {node = c}) end
    v.rootNode = v.components[1] and v.components[1].node
    return v
end

FAILED = {}
CHECKS = 0
function check(ok, msg)
    CHECKS = CHECKS + 1
    if not ok then table.insert(FAILED, msg) end
end
