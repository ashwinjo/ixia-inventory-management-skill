> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Port Release

**When to run:** "Release my ports", "free ports on chassis X", "I'm done with ports 3/5 and 3/6".

**One-line summary:** Identify owned ports, confirm with user, release via `release_port_ownership`.

**Write operations used:** `release_port_ownership` (Low tier). Read `references/write-operations.md` before proceeding.

## Procedure

1. Call `get_chassis_ports(ip)` to identify currently owned ports.
2. If specific ports were mentioned, filter to those. Otherwise show all owned ports.
3. Present owned ports to user:

   | Card | Port | Speed | Owner |
   |---|---|---|---|
   | 3 | 5 | 100G | testuser |
   | 3 | 6 | 100G | testuser |

4. Confirm (Low tier per `references/write-operations.md`):
   > "I'll release N ports: [list]. Confirm? (Y/N)"

5. On confirmation, call `release_port_ownership(ip, card_number, port_number)` per port.
6. Verify: call `get_chassis_ports(ip)`. Confirm ports show as free.
7. Report: "Released N ports. All verified free."

## Failure modes & handling

| Situation | Handling |
|---|---|
| No owned ports found | Report none found. Do not call `release_port_ownership`. |
| Port already free | Skip it. Report it was already free. |
| Verify shows port still owned | Flag. Advise user to retry or check chassis state. |
| User declines | Acknowledge. Offer read-only port status view instead. |

## Common follow-ups

- "Full cleanup after test" -> `references/workflows/post-test-cleanup.md` (also runs health check)
- "Someone else needs this chassis" -> confirm all ports free via `get_chassis_ports` after release
