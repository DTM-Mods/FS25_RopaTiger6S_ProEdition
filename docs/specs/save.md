# Save compatibility (SAVE)
The extra source file `scripts/RopaLegacySaveCompatibility.lua` (since 1.3.1.1; built as 1.2.2.0, never released
before). It was written for a renamed zip: under another mod name it lets savegames that hold machines of
`FS25_RopaTiger6S_ProEdition` load them from the running mod. The released zip is `FS25_Ropa_Tiger6S_PRX.zip`
(MOD-201), so in the released mod the script moves machines saved under the old name into it, and MK2 headers
saved in the MK2's old folder `RRXL9 MK2/` into its new folder (SAVE-070).

- **SAVE-010** modDesc.xml loads the script as its only extra source file.
- **SAVE-020** While the mod runs under its zip name `FS25_RopaTiger6S_ProEdition` (or without a mod name), the script
  changes nothing: the game's `VehicleSystem.loadVehicleFromXML` stays the game's own.
- **SAVE-030** Under any other mod name it wraps `VehicleSystem.loadVehicleFromXML`. A savegame vehicle whose
  filename is `$moddir$FS25_RopaTiger6S_ProEdition/` followed by one of the three original machines (`tiger6S.xml`,
  `rrXL9/rrXL9.xml`, `rrXLTrailer/rrXLTrailer.xml`; backslashes count as slashes) is loaded from the same path in
  the running mod: the loaded XML's `filename` and `modName` of that vehicle are changed to the running mod's, and
  the info line "<mod>: loading existing Ropa '<path>' from renamed mod 'FS25_RopaTiger6S_ProEdition'" is logged.
  Every other filename (other mods, the RRXL9 MK2, another path) is left alone.
- **SAVE-040** When the old mod itself is loaded too (the store has its item), the vehicle stays with the old mod;
  when the running mod has no store item for that path, the script logs the error "<mod>: cannot migrate existing
  Ropa '<path>': replacement store item is unavailable" and changes nothing.
- **SAVE-050** Every call goes on to the game's loader with the same arguments, and its result is returned; the
  script writes no file.
- **SAVE-060** Loading a savegame with the zip renamed keeps every Ropa machine of the old mod. [manual]
- **SAVE-070** Under any other mod name than `FS25_RopaTiger6S_ProEdition` (so in the released PRX zip), a savegame
  vehicle whose filename is `$moddir$<running mod>/RRXL9 MK2/rrXL9_MK2.xml` (the MK2's folder up to 1.3.1.0, which
  the server ran from 2026-11-22; backslashes count as slashes) is loaded from `rrXL9MK2/rrXL9_MK2.xml` in the same
  mod: the loaded XML's `filename` is changed (its `modName` stays) and the info line "<mod>: loading existing Ropa
  'RRXL9 MK2/rrXL9_MK2.xml' from its new folder 'rrXL9MK2/rrXL9_MK2.xml'" is logged. Without that store item the
  error "<mod>: cannot move existing Ropa 'RRXL9 MK2/rrXL9_MK2.xml': store item 'rrXL9MK2/rrXL9_MK2.xml' is
  unavailable" is logged and nothing changes. Like every call, it goes on to the game's loader (SAVE-050).
- **SAVE-080** A savegame with an RRXL9 MK2 bought under 1.3.1.0 keeps it after the update. [manual]
