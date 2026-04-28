---
name: report_down_unreachable
description: Snapshot all Ixia chassis health, identify down/unreachable chassis, and open a Linear issue for each affected chassis with diagnostic context.
disable-model-invocation: true
allowed-tools: Bash
---

# Down / Unreachable Chassis Report

Take a fleet-wide health snapshot, identify all chassis that are down or unreachable, and create a Linear issue for each one with relevant diagnostic context.

---

## Step 1 — Fleet-wide snapshot

Call `get_all_chassis_summary` — single call, server-side parallel.

If `get_all_chassis_summary` fails, fall back to:
1. `get_chassis_list`
2. `get_chassis_summary` for each chassis, batched 10 at a time

Record the snapshot timestamp.

---

## Step 2 — Classify chassis

For each chassis in the response:

| Classification | Criteria |
|----------------|----------|
| **Unreachable** | Any field returns "NA" or call times out |
| **Degraded** | CPU >85% OR memory free <10% OR IxOS <9.20 |
| **Healthy** | Responds, all fields within threshold |

Collect ALL Unreachable chassis for Linear issue creation.
Collect Degraded chassis for the report but do NOT create Linear issues for them (degraded ≠ down).

---

## Step 3 — For each Unreachable chassis: gather diagnostic context

For each unreachable chassis, attempt one retry of `get_chassis_summary` after a brief pause.

If still unreachable after retry, attempt `get_chassis_performance` — if this also returns "NA", the chassis is confirmed unreachable at the network/auth level.

Record:
- Last known IxOS version (from any prior data, if available — otherwise "Unknown")
- Last known serial number (if available from any partial response)
- Failure mode: "All API calls returned NA — chassis unreachable or credentials invalid"

---

## Step 4 — Build the snapshot report

```
FLEET HEALTH SNAPSHOT — <timestamp>
Total chassis: N | 🔴 Unreachable: X | 🟡 Degraded: Y | 🟢 Healthy: Z

UNREACHABLE CHASSIS (Linear issues will be created)
| # | Chassis IP | Last Known Serial | Last Known IxOS | Failure Mode |
|---|------------|-------------------|-----------------|--------------|

DEGRADED CHASSIS (no Linear issue — not down, but attention needed)
| Chassis IP | Serial | CPU% | Mem Free% | IxOS | Issues |
|------------|--------|------|-----------|------|--------|

HEALTHY — <N> chassis operating normally
```

Display this to the user before creating Linear issues.

---

## Step 5 — Create Linear issues

**One issue per unreachable chassis** (not a batch issue — individual tracking per chassis).

For each unreachable chassis, create a Linear issue with:

- **Title**: `[Ixia Chassis] Unreachable — <chassis IP> — <date>`
- **Priority**: High (not Urgent — unreachable chassis may be intentionally offline; engineer should investigate)
- **Labels**: `ixia-lab`, `chassis-down`, `infrastructure`
- **Description** (markdown):

```markdown
## Chassis Unreachable

**Chassis IP:** <ip>
**Last Known Serial:** <serial or "Unknown">
**Last Known IxOS:** <version or "Unknown">
**Detected At:** <timestamp>
**Failure Mode:** <failure description>

## Diagnostic steps

- [ ] Ping chassis IP: `ping <ip>`
- [ ] Verify chassis is powered on (check physical or KVM)
- [ ] Check IxNetwork Protocols connectivity from the Ixia Client
- [ ] Verify credentials: `/credential-auditor` or `get_credentials_status`
- [ ] If powered off intentionally, close this issue with reason
- [ ] If hardware fault suspected, escalate to lab hardware team

## Context

_Snapshot taken by /report_down_unreachable on <timestamp>_
_Run @chassis-troubleshooter <ip> once chassis responds for full diagnostic._
```

Use whichever Linear MCP tool is available in the session.

If no Linear MCP is connected: "No Linear MCP detected. Issue content for each chassis is shown above. Connect the Linear MCP server and re-run, or create manually."

---

## Step 6 — Final summary

Report back to user:
- Total chassis scanned, snapshot timestamp
- Count of unreachable chassis
- Count of Linear issues created (with issue URLs/IDs)
- Count of degraded chassis (not down — flagged for awareness)
- Any errors during issue creation

Note: Do NOT create Linear issues for degraded chassis. Recommend user run `@fleet-health-scanner` for ongoing degraded-chassis monitoring.
