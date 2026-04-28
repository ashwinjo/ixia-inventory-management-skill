> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Fleet Health Check

**When to run:** daily standup, start-of-shift, "is everything OK?", pre-maintenance go/no-go, post-upgrade verification.

**One-line summary:** Get a red/yellow/green status for every chassis in the fleet, with anomalies surfaced.

## Procedure

1. Call `get_chassis_list` → receive list of chassis IPs.
2. Call `get_all_chassis_summary` (single tool call) — returns hardware + OS + utilization for
   all chassis in parallel from the MCP server. Extract per-chassis: `chassisStatus`,
   `cpu_pert_usage`, `mem_bytes`, `mem_bytes_total`, `IxOS`, `chassisSerial#`.

   For fleets of ≤3 chassis: use individual `get_chassis_summary(ip)` calls in parallel instead. For fleets of 4–50 chassis: always use `get_all_chassis_summary`. Do not fall back to individual per-chassis `get_chassis_summary` calls for any fleet larger than 3 chassis.

3. For any chassis flagged yellow or red by the summary: call `get_chassis_sensors(ip)`
   individually to get sensor detail. Do NOT call sensors fleet-wide unless specifically
   requested — triage with summary data first.

4. If any tool returns `"NA"` for a chassis:
   - Wait 5 seconds, retry that specific tool once
   - Still `"NA"` → mark chassis `🔴 unreachable`, keep its row in the output, continue
5. Apply thresholds from `references/thresholds.md` (or user override) to classify each chassis 🟢 / 🟡 / 🔴.
6. For fleets > 50 chassis, use `scripts/fleet_health_report.py` instead of hand-rolling the loop — it implements batching, retry, and threshold loading correctly.

## Output contract

Return in this exact order:

### 1. Headline

> Fleet: `N` chassis. 🟢 `X` healthy · 🟡 `Y` degraded · 🔴 `Z` critical/unreachable.
> Thresholds source: `defaults from thresholds.md` *(or path to override file)*

### 2. Anomaly table

Only rows that are 🟡 or 🔴. If all green, say so and skip the table.

| Status | IP | Serial | Chassis | IxOS | CPU | Mem free | Sensors | Notes |
|---|---|---|---|---|---|---|---|---|

- CPU/mem values with band emoji inline: `82% 🟡`
- "Notes" column: free-form explanation (`"unreachable after 1 retry"`, `"chassisStatus=Initializing"`, `"fan3=Warning"`)

### 3. Next-step offer

One of:
- "Drill into `<chassis>` for details?"
- "Export full fleet as Excel?"
- "Run this weekly — want me to outline how to schedule it?"

## Failure modes & handling

| Situation | Handling |
|---|---|
| >25% of fleet returns `"NA"` | Surface prominently — likely MCP or network issue, not chassis issue. Offer to check MCP health. |
| `get_chassis_list` itself fails | Halt. Report MCP unreachable. Do not attempt individual calls. |
| Single chassis `"NA"` on one tool but reachable on others | Use the tools that worked; note the partial-data flag for that row. |
| User asks during the loop "stop / cancel" | Return partial results with an explicit "stopped after N of M" note. |

## Common follow-ups

- "What changed since yesterday?" → requires state persistence not in v1. Respond: "v1 is stateless; I'd need a snapshot store for delta queries. That's on the roadmap."
- "Alert me when something goes red" → skill is request-response, not streaming. Suggest scheduling via cron + `scripts/fleet_health_report.py --alert-on red`.
- "Which ones need reboot?" → read-only skill. Suggest the findings, let a human decide.
