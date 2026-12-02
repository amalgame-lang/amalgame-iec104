# amalgame-iec104

IEC 60870-5-104 for [Amalgame](https://github.com/amalgame-lang/Amalgame) : telecontrol over TCP, port 2404.

- **Client** : the controlling station, a SCADA. It keeps a link to a controlled station (an RTU, a substation, the remote unit of a pumping station). It holds the latest value of every point the station sends, with its quality and time tag, and sends commands.
- **Station** : a simulator, for tests and demos.

It runs on Linux, macOS / BSD and Windows (MinGW-w64). Pure C over BSD sockets / Winsock, with no lib60870.

```
[dependencies.iec104]
git = "github.com/amalgame-lang/amalgame-iec104"
tag = "v0.1.0"
```

## Client

```
import Amalgame.Iec104

let h: int = Iec104.Connect("192.168.1.50", 2404, 1, 2000)   // common address 1, timeout ms
Iec104.Interrogate(h, 5000)                                // every point, waited for
let f: float = Iec104.Value(h, 4001)                       // latest value of IOA 4001
if (Iec104.Quality(h, 4001) != 0) { ... }                  // invalid, not topical, substituted...
let t: int = Iec104.Time(h, 4001)                          // its time tag (Unix ms, UTC)
Iec104.Command(h, 6001, 50, 240.0)                         // float setpoint, confirmation awaited
```

**The link** is kept by a thread :
- STARTDT, then a general interrogation, on each connection and reconnection ;
- an S-frame after 8 I-frames, or after 1 s ;
- TESTFR after 20 s of silence ; with no answer within t1 (15 s), the link is dropped and reopened.

While the link is down, every point reads as « not topical » (NT, 64).

**Monitored types**, each also in its time-tagged form (30 to 37, CP56Time2a) :

| Type | Information |
|---|---|
| 1 | single point |
| 3 | double point |
| 5 | step position |
| 7 | bitstring |
| 9 | normalized measure |
| 11 | scaled measure |
| 13 | float measure |
| 15 | integrated total |

**Quality** : -1 never received ; otherwise the QDS bits :
- 0 good ;
- IV 128 invalid ;
- NT 64 not topical ;
- SB 32 substituted ;
- BL 16 blocked ;
- OV 1 overflow.

**Commands**, direct execute, their confirmation awaited :

| Type | Command |
|---|---|
| 45 | single |
| 46 | double |
| 48 | setpoint, normalized |
| 49 | setpoint, scaled |
| 50 | setpoint, float |

`Command` returns :
- 1 confirmed ;
- -2 refused, with `LastError` in words (« unknown information object address », « negative confirmation ») ;
- -1 no confirmation in time ;
- -4 bad argument.

`Points(h)` lists every point received, as JSON. It is used to discover a station.

## Station simulator

```
Iec104.ServerStart("127.0.0.1", 2404, 1)          // common address 1
Iec104.ServerSet(4001, 13, 72.5, 0)               // float measure, good ; a change goes out spontaneously
Iec104.ServerAddCommand(6001, 50)                 // a setpoint it accepts
let sp: float = Iec104.ServerGet(6001)            // what a client commanded
```

The simulator answers :
- STARTDT, STOPDT and TESTFR ;
- the general interrogation, with every point under COT 20 ;
- the clock synchronization and the counter interrogation ;
- the commands, with a confirmation and a termination.

It refuses, as a station does, an unknown address, a wrong type or a wrong common address.

## Tests

- `tests/iec104_smoke.am` : 21 checks, on Linux and Windows 11.
- `tests/interop.sh` : 13 checks against **lib60870** (MZ Automation), through the Python module c104, in both directions. It is used by the tests only, never distributed nor linked. It needs `PY`, a Python with c104.

## Licence

Apache 2.0.
