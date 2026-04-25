---
name: ixia-inventory
description: Manage, monitor, and report on Ixia / IxNetwork chassis fleets through the ixia-inventory-management-mcp server. Use whenever the user mentions Ixia, IxNetwork, IxOS, a chassis, lab inventory, load modules, test ports, or anything involving Ixia hardware health, capacity, licensing, or troubleshooting — even if they don't say "Ixia" explicitly. Also triggers on phrases like "check my lab", "fleet health", "which chassis are down", "port utilization across the lab", "license expiry", "what's in the lab", "is X reachable", or requests for lab/chassis reports of any kind. Prefer this skill over generic REST/API reasoning whenever chassis IPs, serial numbers, card slots, or IxOS versions are in play.
---

# Ixia Inventory Management

Operate Ixia/IxNetwork chassis fleets at scale. This skill layers domain knowledge, workflows, thresholds, and output conventions on top of the `ixia-inventory-management-mcp` server so every response behaves like a senior lab admin produced it.

**Primary users:** Network Engineers and Lab Administrators managing large fleets (tens to hundreds of chassis).

## When to use this skill

Trigger on any of the following — spoken in any phrasing, in any language:

- Questions about chassis health, reachability, or status
- Capacity/port utilization requests
- License expiry, compliance, or lifecycle questions
- "Is X broken / slow / down" style troubleshooting
- Fleet-wide reporting for leadership
- Anything referencing IxOS, IxNetwork Protocols, IxOS REST, load modules, or chassis serial numbers
- Onboarding questions from new engineers ("what chassis do we have?", "how do I check X?")
- "Reserve ports / take ownership / I need N ports for my test"
- "Release ports / free ports / clean up ports"
- "Port stuck / port in error / reboot port"
- "What's connected to this chassis / physical topology / LLDP"
- "Add chassis / onboard chassis / remove chassis from fleet"
- "Check credentials / credential audit / are credentials valid"
- "Prep chassis for test / pre-test check / is chassis ready?"
- "Post-test cleanup / release everything after my test"

If the user mentions an IP address in a lab context, assume it's a chassis IP and use this skill.

## Available MCP tools

### Read tools

| Tool | Purpose | Input |
|---|---|---|
| `get_chassis_list` | List all configured chassis IPs | (none) |
| `get_all_chassis_summary` | Fleet-wide hardware + OS + utilization in one parallel call | (none) |
| `get_chassis_summary` | Hardware + OS + utilization snapshot | `{"ip": "..."}` |
| `get_chassis_performance` | Live CPU and memory utilization | `{"ip": "..."}` |
| `get_chassis_cards` | Installed cards (load modules) per chassis | `{"ip": "..."}` |
| `get_chassis_ports` | Port inventory, state, ownership, link, transceiver | `{"ip": "..."}` |
| `get_chassis_sensors` | Temperature, fan, PSU sensor readings | `{"ip": "..."}` |
| `get_chassis_licensing` | License codes, expiry dates, validity | `{"ip": "..."}` |
| `get_lldp_peer_data` | Physical topology — which DUT ports connect to chassis ports | `{"ip": "..."}` |
| `get_credentials_status` | Credential source and cache state | (none) |

### Write tools

**Before calling any write tool, read `references/write-operations.md`.**

| Tool | Purpose | Input | Tier |
|---|---|---|---|
| `take_port_ownership` | Reserve a port for test use | `{"ip": "...", "card_number": N, "port_number": N}` | Low |
| `release_port_ownership` | Free a port for others | `{"ip": "...", "card_number": N, "port_number": N}` | Low |
| `reboot_port` | Power-cycle a port to fix stuck states | `{"ip": "...", "card_number": N, "port_number": N}` | High |
| `add_chassis_credentials` | Add or update chassis credentials | `{"ip": "...", "username": "...", "password": "..."}` | High |
| `remove_chassis_credentials` | Remove chassis from the system | `{"ip": "..."}` | High |
| `refresh_credentials` | Force reload credentials (bypass 60s cache) | (none) | Low |

**Error semantics:** When a chassis is unreachable or returns an error, the MCP returns fields as `"NA"`. Treat `"NA"` as **connectivity issue, not hardware failure**. Retry once; if still `"NA"`, flag as unreachable and continue the batch. Never halt a fleet-wide operation because one chassis is `"NA"`.

## Tool call scope routing

Choose tool strategy based on how many chassis are in scope:

| Scope | Strategy |
|---|---|
| 1 chassis | Individual tool calls (`get_chassis_summary`, `get_chassis_ports`, etc.) |
| 2–3 chassis | Individual calls issued in parallel (multiple tool calls per response turn) |
| >3 chassis or fleet-wide | `get_all_chassis_summary` first — single call, server-side parallel. Use individual tools only for drill-down on flagged chassis. |

## Workflow index

Read the referenced file before executing — each contains the exact tool sequence, output contract, and failure handling.

### Read-only workflows

| Workflow | Use when | Reference |
|---|---|---|
| Fleet health check | "is everything OK?", daily standup, pre-shift | `references/workflows/fleet-health-check.md` |
| Capacity & utilization | Port availability, planning for new tests | `references/workflows/capacity-report.md` |
| License audit | Compliance, renewals, EOL planning | `references/workflows/license-audit.md` |
| Incident troubleshooting | "X is slow/down/flaky", outage response | `references/workflows/troubleshooting.md` |
| Topology discovery | "What's connected to chassis X?", lab wiring map | `references/workflows/topology-discovery.md` |

### Write workflows (always read references/write-operations.md first)

| Workflow | Use when | Reference |
|---|---|---|
| Port reservation | "Reserve/take ports for my test" | `references/workflows/port-reservation.md` |
| Port release | "Free/release my ports" | `references/workflows/port-release.md` |
| Stuck port recovery | "Port stuck/error state, needs reboot" | `references/workflows/stuck-port-recovery.md` |
| Credential management | "Add/remove chassis", "check credentials" | `references/workflows/credential-management.md` |

### Composite workflows

| Workflow | Use when | Reference |
|---|---|---|
| Pre-test checklist | "Prep chassis for test", "is chassis ready?" | `references/workflows/pre-test-checklist.md` |
| Post-test cleanup | "Clean up after test", "release my ports" | `references/workflows/post-test-cleanup.md` |

For anything not covered by a named workflow, compose tool calls following the conventions below.

## Thresholds & SLOs

Defaults live in `references/thresholds.md`. Users can override by placing a `thresholds.json` next to the MCP's `config.json` — this skill's scripts pick it up automatically. **Never hardcode thresholds in responses; always reference the loaded values so users can audit them.**

Quick defaults (see thresholds.md for the full table and override format):

- CPU: `<70%` green · `70–85%` yellow · `>85%` red
- Memory free: `>20%` green · `10–20%` yellow · `<10%` red
- License expiry: `>90d` green · `30–90d` yellow · `<30d` red · expired = red
- IxOS version: `>=9.20` supported · `<9.20` EOL warning
- Sensor temperature: flagged if reported state is not `"OK"` / `"Normal"`

When interpreting numbers for the user, always state the band (e.g., "CPU 82% — yellow") not just the raw value.

## Output conventions

**Default format: markdown table.** Every row includes chassis IP *and* serial number for ticket traceability.

- Fleets of ≤15 chassis: full table inline
- Fleets of 16–50: summary counts + table of anomalies only + offer full export
- Fleets of >50: summary + top-N anomalies + always offer Excel export

**Units:**
- Memory in GiB (not bytes) to 1 decimal place
- Uptime in human-readable (`3d 4h 12m`)
- Percentages to 1 decimal place
- IPs and serials verbatim

**Color/status in text:** use `🟢 🟡 🔴` inline with the band name so it reads on any client.

**Excel export:** For any report over 50 rows or on explicit request, produce an `.xlsx` using `scripts/export_inventory_xlsx.py` (see scripts/ directory) or the platform's xlsx skill. Template in `assets/report_template.xlsx`.

## Concurrency & rate limiting

For fleet-wide operations (any workflow that loops over `get_chassis_list`):

- Cap parallel chassis queries at **10 at a time** by default
- Insert a 200ms pause between batches for fleets over 100 chassis
- If the user asks for a fleet operation on >200 chassis, surface a progress plan first and ask for confirmation before firing

The deterministic aggregator script `scripts/fleet_health_report.py` already implements these limits — prefer calling it over hand-rolling loops for large fleets.

## Safety & privacy guardrails

- **Never echo credentials.** If `config.json` or `thresholds.json` contents come up, show only chassis IPs and redact username/password fields.
- **Chassis IPs are internal-network data.** Do not include them in content intended for external sharing (public blog, external email) unless the user explicitly confirms.
- **Read-only posture.** This skill is primarily read-only. Write operations (port ownership, port reboot, credential management) are available but gated behind mandatory confirmation — see `references/write-operations.md`. If the user asks to factory-reset, change a config, or upgrade firmware, respond: "Those actions require direct chassis access or a separate write-enabled tool." Do not attempt to simulate writes.
- **Serial numbers are asset identifiers** — include them in reports, but do not paste them into public issue trackers.

## Value proposition (for leadership / VP conversations)

When the user asks about the value of this approach vs. traditional automation (scripts, Ansible, Grafana, manual runbooks), read `references/value-proposition.md` and present the comparison. This is an explicit first-class output for leadership demos.

Trigger phrases: "why this vs scripts", "compare to our current automation", "pitch this", "business case", "ROI", "what's the value", "for my VP/director/lead".

## Domain glossary

If the user uses a term and you're unsure of its precise Ixia meaning (card, load module, chassis controller, IxOS vs IxNetwork Protocols, etc.), read `references/glossary.md`. Do not guess at domain terminology — Ixia's vocabulary is specific and engineers will spot bluffs immediately.

## Output shape for every response

1. **Answer first** — the direct answer to what was asked, in a table or short paragraph
2. **Status summary** — count of green/yellow/red if applicable
3. **Notable items** — anything flagged by thresholds, with chassis IP + serial
4. **Offer next step** — "Want this as Excel?", "Want me to drill into <chassis>?", "Want the raw JSON?"

Keep responses tight. Network engineers don't want walls of prose — they want the facts, flagged, with a next step.
