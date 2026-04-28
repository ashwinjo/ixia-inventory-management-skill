> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Stuck Port Recovery

**When to run:** "Port X/Y is stuck", "port in error state", "reboot port", "port not coming up after test".

**One-line summary:** Diagnose the stuck port with evidence from multiple tools, then — if justified — confirm and reboot via `reboot_port`, then verify recovery.

**Write operations used:** `reboot_port` (High tier). Read `references/write-operations.md` before proceeding.

## Procedure

1. Call `get_chassis_ports(ip)` -> confirm port state (error/stuck/down vs. healthy).
   - If port state is Up and operating normally, report this and do NOT proceed to reboot. A healthy port does not warrant a reboot.
2. Call `get_chassis_sensors(ip)` -> rule out thermal or power issue at chassis level.
3. Call `get_chassis_performance(ip)` -> rule out resource exhaustion (CPU, memory).
4. Produce a findings summary before recommending any action:

   **Port [card/port] — Findings:**
   | Check | Result | Severity |
   |---|---|---|
   | Port state | Error | High |
   | Chassis sensors | All OK | Low |
   | Chassis CPU | 42% | Low |
   | Chassis memory | 68% free | Low |

   **Conclusion:** Port-level issue isolated. No broader chassis problem detected. Reboot warranted.

5. Escalate to `reboot_port` only if:
   - Port state is stuck or in error AND
   - No broader chassis issue is active (sensors OK, CPU green, memory green)

   If a broader chassis issue is detected, flag that as higher priority and redirect to `references/workflows/troubleshooting.md`. Do NOT reboot the port while a chassis-level issue is unresolved.

6. Confirm (High tier per `references/write-operations.md`):
   > "⚠️ This will power-cycle port [chassis:card/port]. Active traffic on this port will drop. Type YES to proceed."

7. On YES: call `reboot_port(ip, card_number, port_number)`.
8. Wait 10 seconds, then call `get_chassis_ports(ip)`.
9. Report: port state post-reboot. If still stuck, advise direct chassis access or hardware inspection.

## Failure modes & handling

| Situation | Handling |
|---|---|
| Port is healthy — user asked to reboot anyway | Report port is operating normally. Decline reboot without evidence. |
| Broader chassis issue detected | Flag as higher priority. Redirect to troubleshooting workflow. Do NOT reboot port. |
| Port still stuck after reboot | Report failure. Advise: direct chassis SSH or hardware inspection needed. |
| User declines High-tier confirm | Acknowledge. Do not retry or rephrase. Offer to monitor port state instead. |

## Common follow-ups

- "Check the whole chassis" -> `references/workflows/troubleshooting.md` scoped to single chassis
- "Who was using that port?" -> ownership visible in step 1 `get_chassis_ports` output (Owner field)
- "Run this for all stuck ports" -> repeat procedure per port; do not bulk-reboot without per-port diagnostics
