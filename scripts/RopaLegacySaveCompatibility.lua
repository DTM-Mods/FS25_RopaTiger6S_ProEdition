--- Keeps previously purchased Pro Edition vehicles when the mod ZIP is renamed.
-- Only the three original vehicle XML paths are redirected. Their complete
-- savegame entries (including IDs, attachments, configurations and contents)
-- stay with the game's normal loader. No save file is written by this script.

RopaLegacySaveCompatibility = {}
RopaLegacySaveCompatibility.LEGACY_MOD_NAME = "FS25_RopaTiger6S_ProEdition"
RopaLegacySaveCompatibility.currentModName = g_currentModName
RopaLegacySaveCompatibility.vehiclePaths = {
    ["tiger6S.xml"] = true,
    ["rrXL9/rrXL9.xml"] = true,
    ["rrXLTrailer/rrXLTrailer.xml"] = true
}

function RopaLegacySaveCompatibility.getReplacement(filename)
    local currentName = RopaLegacySaveCompatibility.currentModName
    if type(filename) ~= "string" or currentName == nil or currentName == ""
        or currentName == RopaLegacySaveCompatibility.LEGACY_MOD_NAME then
        return nil
    end

    local normalized = filename:gsub("\\", "/")
    local prefix = "$moddir$" .. RopaLegacySaveCompatibility.LEGACY_MOD_NAME .. "/"
    if normalized:sub(1, #prefix) ~= prefix then
        return nil
    end

    local relativePath = normalized:sub(#prefix + 1)
    if not RopaLegacySaveCompatibility.vehiclePaths[relativePath] then
        return nil
    end

    return "$moddir$" .. currentName .. "/" .. relativePath, normalized, relativePath
end

-- SAVE-070: the MK2's folder up to 1.3.1.0 (live on the server from 2026-11-22) -> its folder since 1.3.1.1
RopaLegacySaveCompatibility.movedPaths = {
    ["RRXL9 MK2/rrXL9_MK2.xml"] = "rrXL9MK2/rrXL9_MK2.xml"
}

function RopaLegacySaveCompatibility.getMoved(filename)
    local currentName = RopaLegacySaveCompatibility.currentModName
    if type(filename) ~= "string" or currentName == nil or currentName == ""
        or currentName == RopaLegacySaveCompatibility.LEGACY_MOD_NAME then
        return nil
    end
    local normalized = filename:gsub("\\", "/")
    local prefix = "$moddir$" .. currentName .. "/"
    if normalized:sub(1, #prefix) ~= prefix then
        return nil
    end
    local oldPath = normalized:sub(#prefix + 1)
    local newPath = RopaLegacySaveCompatibility.movedPaths[oldPath]
    if newPath == nil then
        return nil
    end
    return prefix .. newPath, oldPath, newPath
end

function RopaLegacySaveCompatibility.loadVehicleFromXML(self, superFunc, xmlFile, key, ...)
    local savedFilename = xmlFile:getValue(key .. "#filename")
    local moved, oldPath, newPath = RopaLegacySaveCompatibility.getMoved(savedFilename)
    if moved ~= nil then
        if g_storeManager:getItemByXMLFilename(NetworkUtil.convertFromNetworkFilename(moved)) ~= nil then
            xmlFile:setValue(key .. "#filename", moved)
            Logging.info("%s: loading existing Ropa '%s' from its new folder '%s'",
                RopaLegacySaveCompatibility.currentModName, oldPath, newPath)
        else
            Logging.error("%s: cannot move existing Ropa '%s': store item '%s' is unavailable",
                RopaLegacySaveCompatibility.currentModName, oldPath, newPath)
        end
        return superFunc(self, xmlFile, key, ...)
    end

    local replacement, legacyFilename, relativePath = RopaLegacySaveCompatibility.getReplacement(savedFilename)
    if replacement ~= nil then
        -- If both ZIPs are selected, leave the old mod's vehicles with that mod.
        -- This hook must not take over a working store item owned by another mod.
        local legacyItem = g_storeManager:getItemByXMLFilename(NetworkUtil.convertFromNetworkFilename(legacyFilename))
        if legacyItem == nil then
            local targetItem = g_storeManager:getItemByXMLFilename(NetworkUtil.convertFromNetworkFilename(replacement))
            if targetItem ~= nil then
                -- Update the loaded XML document only. Keep the same savegame
                -- key and every other attribute/child; the normal next save
                -- writes the new mod namespace from the actual loaded vehicle.
                xmlFile:setValue(key .. "#filename", replacement)
                xmlFile:setValue(key .. "#modName", RopaLegacySaveCompatibility.currentModName)
                Logging.info("%s: loading existing Ropa '%s' from renamed mod '%s'",
                    RopaLegacySaveCompatibility.currentModName, relativePath,
                    RopaLegacySaveCompatibility.LEGACY_MOD_NAME)
            else
                Logging.error("%s: cannot migrate existing Ropa '%s': replacement store item is unavailable",
                    RopaLegacySaveCompatibility.currentModName, relativePath)
            end
        end
    end

    return superFunc(self, xmlFile, key, ...)
end

-- extraSourceFiles runs before savegame vehicles load. Hook before the game's
-- first store lookup, rather than waiting for onLoad on a missing vehicle.
if g_currentModName ~= nil and g_currentModName ~= ""
    and g_currentModName ~= RopaLegacySaveCompatibility.LEGACY_MOD_NAME then
    VehicleSystem.loadVehicleFromXML = Utils.overwrittenFunction(
        VehicleSystem.loadVehicleFromXML, RopaLegacySaveCompatibility.loadVehicleFromXML)
end
