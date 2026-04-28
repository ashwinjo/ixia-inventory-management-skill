> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Port Reservation

**When to run:** "Reserve ports", "take ownership of ports", "I need N ports for my test", "lock down ports on chassis X".

**One-line summary:** Find free ports matching the user's spec, confirm, and reserve them via `take_port_ownership`.

**Write operations used:** `take_port_ownership` (Low tier). Read `references/write-operations.md` before proceeding.

## Procedure

1. Call `get_chassis_ports(ip)` to get current port inventory.
2. Filter for ports matching requested speed and state = free/unowned.
3. Present candidate ports table to the user:

   | Card | Port | Speed | Link | Owner |
   |---|---|---|---|---|
   | 3 | 5 | 100G | Up | (free) |
   | 3 | 6 | 100G | Up | (free) |

4. Confirm (Low tier per `references/write-operations.md`):
   > "I'll reserve ports [list]. Confirm? (Y/N)"

5. On confirmation, call `take_port_ownership(ip, card_number, port_number)` for each port.
6. Verify: call `get_chassis_ports(ip)` again. Confirm each port now shows as owned.
7. Report: "Reserved N ports: [list]. Verified ownership registered."

## Failure modes & handling

| Situation | Handling |
|---|---|
| Port already owned | Report current owner. Do NOT call `take_port_ownership`. Offer to find an alternative free port. |
| No ports match requested speed | Report none found. Offer to search fleet-wide or suggest nearby speeds. |
| Ownership verify shows port still free | Flag as uncertain. Advise user to retry or check chassis directly. |
| User declines confirmation | Acknowledge. Do not retry. Offer read-only port status view instead. |

## Common follow-ups

- "Now run my test" -> out of scope for this skill (test execution is IxNetwork RestPy territory)
- "Release them when done" -> `references/workflows/post-test-cleanup.md` or `references/workflows/port-release.md`
- "Find ports across multiple chassis" -> run `get_chassis_list` first, then call `get_chassis_ports` per chassis to find candidates
