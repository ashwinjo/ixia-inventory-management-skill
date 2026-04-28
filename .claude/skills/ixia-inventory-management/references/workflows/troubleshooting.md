> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Incident Troubleshooting

**When to run:** "chassis X is slow / flaky / broken / down", post-page triage, 2AM outage, engineer reports a specific chassis is misbehaving.

**One-line summary:** Give a single chassis the full diagnostic workup and return a prioritized findings list.

## Procedure

Given a target chassis IP:

1. **Reachability probe** — call `get_chassis_summary`.
   - `"NA"` → retry after 5s. Still `"NA"` → report as fully unreachable with escalation guidance, **stop here**. Do not attempt other tools.
2. **Gather** (in parallel where possible):
   - `get_chassis_summary` (controller state, versions, uptime, CPU/mem snapshot)
   - `get_chassis_performance` (detailed utilization)
   - `get_chassis_sensors` (thermal, fans, PSU)
   - `get_chassis_cards` (are all installed cards `"Ready"`?)
   - `get_chassis_ports` (port-level anomalies — only if user's symptom is port-related, else skip to save time)
   - `get_chassis_licensing` (check if degradation is actually a licensing failure)
3. **Correlate** — apply thresholds and cross-check:
   - High CPU + healthy memory + healthy sensors → likely workload, not hardware
   - High CPU + high memory + degraded performance → possible runaway process; IxOS version may be relevant
   - Healthy CPU/mem but sensor anomalies → hardware issue (fan, PSU, thermal) — escalate to on-site
   - Healthy hardware + failing licenses → feature unavailability, not a hardware problem
   - Cards not `"Ready"` → per-card issue; identify which slot
   - `IxOS REST` version incompatibility can masquerade as a chassis problem — check if MCP queries work at all before diagnosing the chassis itself
4. **Prioritize findings** by severity and actionability.

## Output contract

### Headline

> Chassis `<IP>` (serial `<...>`, `<chassisType>`, IxOS `<version>`): overall status `🟢 / 🟡 / 🔴`.

### Findings (ranked, most actionable first)

For each finding:

- **Severity** (🔴 / 🟡 / 🟢)
- **Finding** (one line, factual)
- **Evidence** (the specific tool + field that informed it)
- **Recommended action** (concrete next check or escalation)

### Raw metrics summary

Compact key/value block — CPU, mem free, uptime, IxOS, card count, failing sensors (if any), failing licenses (if any).

### Next-step offer

- "Want me to pull the same data for <peer chassis> to compare?"
- "Export this as a report for the ticket?"
- "Check if other chassis are showing similar symptoms?"

## Severity assignment rules

| Evidence | Severity |
|---|---|
| Chassis unreachable after retry | 🔴 |
| `chassisStatus = "Error"` | 🔴 |
| Sensor reporting `"Critical"` or `"Failed"` | 🔴 |
| CPU > 85% sustained OR mem free < 10% | 🔴 |
| Any card not `"Ready"` | 🔴 |
| Any license expired | 🔴 |
| `chassisStatus = "Initializing"` > 5 minutes | 🟡 |
| Sensor reporting `"Warning"` | 🟡 |
| CPU 70–85% or mem free 10–20% | 🟡 |
| IxOS version EOL | 🟡 |
| License expiring within 30 days | 🟡 |
| Everything within thresholds | 🟢 |

## Escalation language (for the "recommended action" column)

- **Network/connectivity issue** → "Verify L3 reachability and MCP `config.json` credentials; this is likely not a chassis problem."
- **Hardware (fan, PSU, thermal)** → "Schedule on-site inspection. Do not attempt remote remediation."
- **Software (CPU runaway, mem pressure)** → "Controller reboot may clear; coordinate maintenance window."
- **Version mismatch** → "Confirm IxOS REST version compatibility with client IxNetwork; this may be a client/server version skew, not a chassis fault."
- **Licensing** → "Route to license audit workflow + procurement. Not a hardware issue."

## Common follow-ups

- "Is this a known issue?" → this skill doesn't have a knowledge base of known issues; suggest cross-referencing with vendor release notes for the IxOS version.
- "Can you reboot it?" → read-only skill. Surface the recommendation, let a human decide.
- "Why is the CPU so high?" → MCP doesn't expose per-process breakdown. Suggest SSH session for `top` if the user needs root cause.
- "Port X/Y is stuck / in error state" → redirect to `references/workflows/stuck-port-recovery.md`.
  Do not attempt `reboot_port` from within the troubleshooting workflow — stuck-port-recovery
  handles the diagnostics, confirm, execute, verify sequence correctly.
