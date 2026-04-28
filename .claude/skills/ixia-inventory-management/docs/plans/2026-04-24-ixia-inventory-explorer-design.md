# Design: Ixia Inventory Explorer Skill v2

**Date:** 2026-04-24
**Status:** Approved
**Scope:** Extend ixia-inventory skill from 4 read-only workflows to 11 workflows covering port lifecycle, topology discovery, credential management, and pre/post-test operations. Add write operation support with universal confirm-execute-verify protocol.

---

## Problem Statement

v1 skill covered 7 read-only MCP tools across 4 workflows. The MCP server now exposes 16 tools including write operations (port ownership, port reboot, credential management). Lab admins need Claude to act as a full fleet operator — not just a dashboard.

---

## Architecture Decision: Option B — Modular Skill with Workflow Files

`SKILL.md` stays lean (routing, tool index, safety gates). Each workflow owns its procedure, output contract, and failure handling. Write operations share a single `write-operations.md` protocol — workflows reference it, never duplicate it.

---

## File Structure

```
ixia-inventory/
├── SKILL.md                              # Updated: 16 tools, routing table, write-op gate
├── references/
│   ├── glossary.md                       # Unchanged
│   ├── thresholds.md                     # Unchanged
│   ├── value-proposition.md              # Unchanged
│   ├── write-operations.md               # NEW: confirm-execute-verify protocol
│   └── workflows/
│       ├── fleet-health-check.md         # Updated: use get_all_chassis_summary
│       ├── capacity-report.md            # Updated: handoff to port-reservation
│       ├── license-audit.md              # Unchanged
│       ├── troubleshooting.md            # Updated: stuck-port branch
│       ├── port-reservation.md           # NEW
│       ├── port-release.md               # NEW
│       ├── stuck-port-recovery.md        # NEW
│       ├── topology-discovery.md         # NEW
│       ├── credential-management.md      # NEW
│       ├── pre-test-checklist.md         # NEW
│       └── post-test-cleanup.md          # NEW
├── scripts/
│   └── fleet_health_report.py            # Unchanged
├── assets/
│   └── thresholds.example.json           # Unchanged
└── tests/
    └── evals.json                        # Updated: ~15 new eval cases
```

---

## Tool Inventory (16 tools)

### Read Tools (9)

| Tool | Scope | Notes |
|---|---|---|
| `get_chassis_list` | fleet | Returns all configured chassis IPs |
| `get_all_chassis_summary` | fleet-parallel | Single call, server fans out in parallel — use for >3 chassis |
| `get_chassis_summary(ip)` | single | Hardware + OS + utilization snapshot |
| `get_chassis_performance(ip)` | single | Live CPU and memory utilization |
| `get_chassis_cards(ip)` | single | Slot-level card inventory |
| `get_chassis_ports(ip)` | single | Port status, ownership, link state, transceiver |
| `get_chassis_sensors(ip)` | single | Thermal, voltage, fan readings |
| `get_chassis_licensing(ip)` | single | License codes, expiry, validity |
| `get_lldp_peer_data(ip)` | single | Physical topology — DUT ports connected to chassis |
| `get_credentials_status` | global | Credential source and cache state |

### Write Tools (6)

| Tool | Tier | Reversible | Confirm style |
|---|---|---|---|
| `take_port_ownership(ip, card, port)` | Low | Yes | "I'll reserve [port]. Confirm?" |
| `release_port_ownership(ip, card, port)` | Low | Yes | "I'll free [port]. Confirm?" |
| `refresh_credentials` | Low | Yes | "I'll reload credentials. Confirm?" |
| `add_chassis_credentials(ip, user, pass)` | High | Overwrites | "This replaces credentials for [ip]. Confirm?" |
| `reboot_port(ip, card, port)` | High | Disruptive | "This will power-cycle [port]. Type YES to proceed." |
| `remove_chassis_credentials(ip)` | High | Irreversible | "This removes [ip] from the fleet permanently. Type YES to proceed." |

---

## Routing Table

| User intent | Workflow | Write? |
|---|---|---|
| Fleet health / "is everything OK" | fleet-health-check | No |
| Port availability / capacity planning | capacity-report | No |
| License compliance / renewals | license-audit | No |
| Chassis slow/down/flaky | troubleshooting | No |
| Reserve ports for a test | port-reservation | Yes (Low) |
| Release / free ports | port-release | Yes (Low) |
| Port stuck / needs reboot | stuck-port-recovery | Yes (High) |
| Physical wiring / LLDP topology | topology-discovery | No |
| Add/remove chassis, credential audit | credential-management | Yes (High) |
| Pre-test prep / checklist | pre-test-checklist | Optional (Low) |
| Post-test cleanup | post-test-cleanup | Yes (Low) |
| VP pitch / value comparison | value-proposition | No |

---

## Parallelism Rule (baked into SKILL.md)

| Scope | Strategy |
|---|---|
| 1 chassis | Individual tool calls |
| 2–3 chassis | Individual calls in parallel (multiple tool calls per response) |
| >3 chassis / fleet-wide | `get_all_chassis_summary` first; individual tools only for drill-down |

---

## Write Operation Protocol (centralized in write-operations.md)

All write workflows must read `references/write-operations.md` before acting. The universal protocol:

1. **Pre-check** — Read current state first. Never write blind.
2. **Confirm** — Show the user exactly what will change. Block until confirmed.
   - Low tier: "Confirm?" with Y/N
   - High tier: "Type YES to proceed" (case-sensitive match)
3. **Execute** — Call the write tool.
4. **Verify** — Read state again post-write. Confirm change took effect. Report result.

Credential secrets are never echoed at any phase, including confirmation prompts. Show chassis IP only.

---

## New Workflow Designs

### port-reservation.md
1. Call `get_chassis_ports(ip)` — identify free, unowned ports matching requested speed
2. Present candidate ports in a table (IP, card, port, speed, link state)
3. Confirm (Low tier)
4. Call `take_port_ownership` per port
5. Verify via `get_chassis_ports` — confirm ownership registered

### port-release.md
1. Call `get_chassis_ports(ip)` — list currently owned ports
2. Present owned ports to user for selection (or "release all")
3. Confirm (Low tier) — show exactly which ports will be freed
4. Call `release_port_ownership` per port
5. Verify via `get_chassis_ports` — confirm ports show as free

### stuck-port-recovery.md
1. Call `get_chassis_ports(ip)` — confirm port state (stuck/error)
2. Call `get_chassis_sensors(ip)` + `get_chassis_performance(ip)` — rule out broader chassis issue
3. Produce a findings summary with evidence before recommending reboot
4. Only escalate to `reboot_port` if evidence supports it (stuck state, no broader chassis issue)
5. Confirm (High tier) — "This will power-cycle [chassis:card/port]"
6. Call `reboot_port`
7. Wait, then call `get_chassis_ports` to verify port recovered

### topology-discovery.md
1. Call `get_lldp_peer_data(ip)`
2. Format as physical wiring table: chassis port → DUT hostname → DUT interface
3. Offer "want this for all chassis in the fleet?"
4. Read-only — no confirmation needed

### credential-management.md
Three sub-flows:

**Onboard:** add_chassis_credentials → get_chassis_summary to verify reachability
**Decommission:** confirm (High tier) → remove_chassis_credentials
**Audit:** get_credentials_status → report source, cache age, any missing chassis

Secrets never appear in any output. Confirm prompts show IP only.

### pre-test-checklist.md
Composite workflow — runs in this order:
1. `get_chassis_summary` — health gate (abort if red)
2. `get_chassis_ports` — port availability check
3. `get_chassis_licensing` — verify required features are valid
4. Summary verdict: READY / NOT READY with blocking issues listed
5. Optional: chain into port-reservation if ports need to be reserved

### post-test-cleanup.md
1. `get_chassis_ports` — list all owned ports on target chassis
2. Confirm bulk release (Low tier)
3. `release_port_ownership` per owned port
4. `get_chassis_summary` — mini health check post-cleanup
5. Report: ports freed, chassis state

---

## Updates to Existing Files

### SKILL.md
- Add 9 new tools to tool table (get_all_chassis_summary, get_lldp_peer_data, 6 write tools, get_credentials_status)
- Add write-op routing rule: "If request could mutate state, read references/write-operations.md before acting"
- Add parallelism routing rule
- Update workflow index to 11 entries
- Expand trigger phrases for new intents (port reserve/release, topology, credentials)

### fleet-health-check.md
- Replace individual-per-chassis loop with `get_all_chassis_summary` for fleet scope
- Keep individual tool calls only for drill-down on flagged chassis

### capacity-report.md
- Add section: "If user wants to reserve found ports, hand off to port-reservation workflow"

### troubleshooting.md
- Add stuck-port branch: if port-level issue detected, redirect to stuck-port-recovery.md

---

## Eval Coverage (evals.json additions)

~15 new cases covering:
- Port reservation (happy path, port already owned, no matching speed)
- Port release (owned ports, no owned ports)
- Stuck port recovery (reboot justified, reboot not justified)
- Topology discovery (single chassis, fleet-wide follow-up)
- Credential onboard/decommission/audit
- Pre-test checklist (READY and NOT READY outcomes)
- Post-test cleanup
- Write safety: user asks to reboot without evidence (skill must diagnose first)
- Credential safety: confirm prompt must not echo password

---

## Out of Scope (v2)

- Firmware upgrade
- Config push / IxOS configuration changes
- State persistence / delta queries ("what changed since yesterday")
- Streaming alerts
- Ticketing system integration (Jira, ServiceNow)
- Bulk reboot across multiple chassis
