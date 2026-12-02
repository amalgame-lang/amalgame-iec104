# Changelog

## v0.1.0 — 2026-12-02

First version.

- Client (controlling station) : `Connect`, `IsUp`, `Interrogate`, `Value`, `Quality`, `Type`, `Age`, `Time`, `Points`, `Command`, `LastError`, `Close`. The link is kept by a thread : STARTDT, general interrogation on each (re)connection, S-frames, TESTFR, reconnection. Monitored types 1-15 and 30-37 (CP56Time2a) ; commands 45, 46, 48, 49, 50, confirmation awaited.
- Station simulator : `ServerStart`, `ServerSet` (spontaneous changes), `ServerAddCommand`, `ServerGet` (NaN until commanded), `ServerCommandCount` ; general and counter interrogation, clock sync, commands confirmed and terminated, refusals as a station does.
- Tests :
  - `tests/iec104_smoke.am` 22/22 (Linux, Windows 11) ;
  - `tests/interop.sh` 13/13 against lib60870 (c104), both ways.
