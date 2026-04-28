> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Topology Discovery

**When to run:** "What's connected to chassis X?", "which DUT ports map to chassis ports?", "show me the lab wiring", "LLDP topology", "physical connectivity map".

**One-line summary:** Call `get_lldp_peer_data` to produce a physical wiring map of chassis ports to DUT interfaces.

**Write operations:** None. Read-only.

## Procedure

### Single chassis

1. Call `get_lldp_peer_data(ip)`.
2. Format as wiring table:

   | Chassis Port | Link State | DUT Hostname | DUT Interface |
   |---|---|---|---|
   | 1/1 | Up | core-router-01 | Ethernet1/1 |
   | 1/2 | Up | core-router-01 | Ethernet1/2 |
   | 2/1 | Down | (no LLDP peer) | — |

   Include ALL ports — do not omit ports with no LLDP peer. Show "(no LLDP peer)" for unconnected ports.

3. Offer: "Want the full fleet wiring map?"

### Fleet-wide

1. Call `get_chassis_list` → enumerate all chassis IPs.
2. For ≤3 chassis: call `get_lldp_peer_data(ip)` in parallel (multiple tool calls per response turn).
   For >3 chassis: call `get_all_chassis_summary` first to skip unreachable chassis, then call `get_lldp_peer_data` only for reachable chassis in batches of 10.
3. Aggregate all results into one table, grouped by chassis IP + serial number.

## Output contract

Every row includes: chassis IP, chassis serial, card/port, link state, DUT hostname, DUT interface.
Chassis IP and serial on every row (not just the first row per chassis) — required for ticket traceability.

## Failure modes & handling

| Situation | Handling |
|---|---|
| `get_lldp_peer_data` returns NA | Mark chassis as unreachable. Continue fleet sweep. Do not halt. |
| No LLDP peers on any port | Report "No LLDP peers detected. Verify LLDP is enabled on the connected DUT." |
| Partial data (some ports have peers, some don't) | Show all ports — missing peers shown as "(no LLDP peer)" |
| DUT hostname not available via LLDP | Show DUT IP or MAC if available; otherwise show "(unknown peer)" |

## Common follow-ups

- "Export this as Excel" → output conventions apply (offer xlsx for >50 rows)
- "Which chassis connects to [DUT hostname]?" → filter the aggregated table by DUT hostname column
- "Is this chassis connected to the right DUT?" → compare LLDP table against expected topology
