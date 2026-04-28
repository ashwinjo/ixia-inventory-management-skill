> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Post-Test Cleanup

**When to run:** "Clean up after my test", "release everything on chassis X", "I'm done testing", "post-test cleanup".

**One-line summary:** Release all owned ports on the target chassis, then run a mini health check to confirm clean state.

**Write operations used:** `release_port_ownership` (Low tier). Read `references/write-operations.md` before proceeding.

## Procedure

1. Call `get_chassis_ports(ip)` → identify all currently owned ports.
2. If no owned ports found:
   - Report: "No ports currently owned on [ip]. Nothing to release."
   - Skip to step 6 (health check only).
3. Present owned ports list:

   | Card | Port | Speed | Owner |
   |---|---|---|---|
   | 3 | 5 | 100G | testuser |
   | 3 | 6 | 100G | testuser |

4. Confirm (Low tier per `references/write-operations.md`):
   > "I'll release N ports on [ip]: [card/port list]. Confirm? (Y/N)"

5. On confirmation:
   - Call `release_port_ownership(ip, card_number, port_number)` for each owned port.
   - Call `get_chassis_ports(ip)` to verify all released ports now show as free.
   - If any port still shows as owned after release: flag it explicitly — do not silently skip.

6. Mini health check: call `get_chassis_summary(ip)`.
   - Apply standard thresholds (CPU, memory, chassisStatus) from `references/thresholds.md`.
   - Note any anomalies.

7. Report:
   ```
   Post-test cleanup — [ip]
   Ports released: [list] (all verified free)
   Chassis health: 🟢 CPU 38%, Mem 74% free, Status: Ready
   ```

   If chassis health is red post-cleanup: highlight prominently. The test may have left the chassis in a bad state.

## Failure modes & handling

| Situation | Handling |
|---|---|
| No owned ports | Report "nothing to release". Still run the health check in step 6. |
| Port still owned after release attempt | Flag explicitly. Advise: retry or check chassis directly. Continue with other ports. |
| Chassis health is red post-cleanup | Highlight prominently. Offer to run `references/workflows/troubleshooting.md`. |
| User declines confirmation | Acknowledge. Do not release. Still offer the mini health check as a standalone action. |

## Common follow-ups

- "Why is CPU still high after cleanup?" → `references/workflows/troubleshooting.md`
- "Run my next test on this chassis" → `references/workflows/pre-test-checklist.md`
- "Release ports on multiple chassis" → repeat this workflow per chassis
