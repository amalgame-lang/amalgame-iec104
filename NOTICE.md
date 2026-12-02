# NOTICE — amalgame-iec104

## Authorship

Copyright 2026 Bastien Mouget. Part of the
[Amalgame](https://github.com/amalgame-lang/Amalgame) ecosystem.
External contributions are paused at the ecosystem level; see the
main repo's `CONTRIBUTING.md` for the policy.

AI tools (Anthropic Claude) were used during development. Per the
project's authorship policy, AI is treated as a tool, not a
co-author at law.

## Protocol reference

Implements IEC 60870-5-104 (telecontrol over TCP/IP, with the application
layer of IEC 60870-5-101 and the formats of IEC 60870-5-4), from the
public descriptions of the protocol. No third-party code : neither lib60870
nor any other IEC 60870-5 library is used. c104 (a Python module over
lib60870, GPLv3) is used by the tests only, as an independent
implementation to check against ; it is not distributed, nor linked.

## Licence

Apache License 2.0. See `LICENSE` for the full text.
