# Ixia / IxNetwork Glossary

Reference for domain terminology used across this skill. When responding to users, use these exact terms — Ixia's vocabulary is specific and engineers notice imprecise language.

## Platform hierarchy

- **Chassis** — the physical rack-mounted unit (e.g., XGS12, XGS2, AresOne-M, Novus). Hosts a chassis controller + slots for load modules.
- **Chassis controller** — the embedded CPU/OS running the chassis; runs IxOS. Identified by `controllerSerial#` in the MCP response.
- **Load module (aka "card")** — hot-swappable test interface card inserted into a chassis slot. Different SKUs offer different port counts and speeds (1G, 10G, 25G, 40G, 100G, 400G).
- **Port** — a single test interface on a load module. Each port can be assigned to a session.
- **Slot** — physical position on the chassis where a load module lives.

## Software stack

Ixia exposes three distinct version fields — they are *not* the same thing and the MCP returns all three:

- **`IxOS`** — the operating system running on the chassis controller. Governs hardware management, sensor polling, licensing enforcement.
- **`IxNetwork Protocols`** — the protocol emulation layer version. Must generally be compatible with the IxOS on the chassis and with the client-side IxNetwork GUI.
- **`IxOS REST`** — the REST API shim version. This MCP talks to `IxOS REST`. Incompatibility here is the most common cause of `"NA"` responses on otherwise-healthy chassis.

When the user asks about "version", clarify which one they mean. For upgrade planning, the IxOS version is primary; the other two usually move with it.

## Chassis state fields

- **`chassisStatus`** — expected value `"Ready"`. Anything else (`"Initializing"`, `"Error"`, `"Unknown"`) is actionable.
- **`chassisSerial#` / `controllerSerial#`** — asset identifiers. Always include in output for ticket traceability. These are *different* serials — `chassisSerial#` is the chassis, `controllerSerial#` is the controller card inside it.
- **`physicalCards#`** — number of load modules currently installed (not the chassis's max capacity).

## Hardware lineage (quick reference)

| Family | Typical use | Current status (2026) |
|---|---|---|
| XGS12 / XGS2 / XGS12-HS | General-purpose, widely deployed | Supported |
| Novus (NTO/etc.) | Network packet broker — different product, don't confuse | Separate product line |
| AresOne-M / AresOne-S | Modern high-speed (400G) | Current generation |
| IxLoad chassis (Athena) | L4-7 application testing | Supported |
| Older XG chassis (pre-XGS) | Legacy | EOL — flag for refresh |

When in doubt about a model, reference by the `chassisType` field returned by the MCP rather than guessing.

## Licensing terminology

- **Perpetual license** — tied to the chassis serial, no expiry, but may have a **maintenance contract** with its own expiry.
- **Subscription license** — has a concrete expiry date; loss of license = loss of feature access.
- **Feature license** — per-protocol or per-capability (e.g., BGP, OpenFlow, specific emulation suites).
- **Port license** — limits how many ports can be simultaneously used.

When auditing, distinguish license expiry from maintenance expiry — both matter but for different reasons.

## Terms to avoid / commonly confused

- **"Chassis" vs "controller"** — the chassis is the box; the controller is the CPU inside it. They have different serials.
- **"IxNetwork" (product) vs "IxNetwork Protocols" (version field)** — the former is the client software; the latter is a version field on the chassis.
- **"Port down" vs "Port not licensed" vs "Port not assigned"** — three different conditions, all reported differently. Check both port state and licensing before calling a port "broken."
- **"Reachable" vs "Ready"** — the MCP can reach a chassis (no `"NA"`) but still report `chassisStatus != "Ready"`. These are separate checks.
