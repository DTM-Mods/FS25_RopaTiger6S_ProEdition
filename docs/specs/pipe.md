# Unloading belts stop (PIPE)
The specialization `pipeBeltStop` in `scripts/PipeBeltStop.lua`, used by the Tiger. The base game switches unloading
off without telling the other players when the tank runs empty, the vehicle is deactivated or the engine is turned
off, so on a server the players' pipe and bunker belts kept scrolling. This script makes the server send that "off".

## Behavior
- **PIPE-010** The specialization needs the game's Dischargeable specialization and overwrites `setDischargeState`.
- **PIPE-020** On the server, switching discharging off (`DISCHARGE_STATE_OFF`) without an event (`noEventSend`) is
  turned into a switch with an event, so every player hears it.
- **PIPE-030** Every other call (another state, an event already sent, or on a client) reaches the game unchanged, and
  the game's result is returned.
- **PIPE-040** On a dedicated server, when unloading ends (tank empty, engine off or getting out), the unloading and
  bunker belts stop for every player. [manual]
