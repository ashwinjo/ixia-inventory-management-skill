> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Pre-Test Checklist

**When to run:** "Prep chassis for test", "is chassis ready?", "pre-test check", "can I use chassis X for my BGP test?", "check if chassis is available".

**One-line summary:** Run health, port availability, and license checks. Return a READY or NOT READY verdict with blocking issues listed.

**Write operations:** Optional — if user wants to reserve ports after a READY verdict, hand off to `references/workflows/port-reservation.md` (Low tier write).

## Before starting

If the user has not specified port count and speed, ask before running checks:
> "How many ports do you need, and at what speed? (e.g., 8x100G)"

Do not assume a default port requirement.

## Procedure

1. **Health gate:** Call `get_chassis_summary(ip)`.
   - If `chassisStatus` is not "Ready" or "OK" → **NOT READY**. Record blocking issue. Continue remaining checks anyway to surface all issues at once.
   - If CPU > 85% or mem free < 10% → flag as degraded (record warning, do not block).

2. **Port availability:** Call `get_chassis_ports(ip)`.
   - Filter for free/unowned ports matching the requested speed and count.
   - If insufficient free ports → **NOT READY**. Record blocking issue with current count and owner information.
   - Example blocking message: "Only 4 free 100G ports found, need 8. Ports 3/1-3/4 owned by: jsmith."

3. **License check:** Call `get_chassis_licensing(ip)`.
   - If any required feature license is expired or expiring within 7 days → **NOT READY**. Record blocking issue.
   - If a license expires within 30 days → record as warning (do not block).
   - If license data returns NA → record as warning (inconclusive, do not block on it).

4. Produce verdict:

   **Chassis [ip] — Pre-Test Checklist**

   | Check | Result | Status |
   |---|---|---|
   | Chassis health | Ready, CPU 45%, Mem 72% free | 🟢 |
   | Port availability (8x100G free) | 12 free 100G ports available | 🟢 |
   | Licensing | All features valid, expires 2026-09-15 | 🟢 |

   **Verdict: READY**

   Or for NOT READY:

   **Verdict: NOT READY**
   Blocking issues:
   - Port availability: Only 4 free 100G ports found, need 8. Ports 3/1-3/4 owned by: jsmith.
   - License: "IxNetwork Protocols" expired 2026-04-01.

5. If READY and user wants to reserve ports:
   > "Want me to reserve those [N] ports now?"
   On yes → hand off to `references/workflows/port-reservation.md`. Pass the identified free port list.

## Failure modes & handling

| Situation | Handling |
|---|---|
| Chassis unreachable (NA on get_chassis_summary) | NOT READY immediately. Skip port and license checks. Report unreachable. |
| User doesn't specify port count/speed | Ask before running checks: "How many ports, and at what speed?" |
| License data returns NA | Record as warning only. Do not block — the check is inconclusive. |
| All checks pass but chassis status is "Initializing" | NOT READY. Chassis is not stable for test use. |

## Common follow-ups

- "Reserve those ports" → `references/workflows/port-reservation.md`
- "When will chassis be ready?" → out of scope (requires state tracking). Offer to re-run the checklist in a few minutes.
- "Why does jsmith own those ports?" → `get_chassis_ports` ownership field already retrieved in step 2
