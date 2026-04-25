# Write Operations Protocol

All state-changing operations in this skill follow a three-phase protocol.
Read this file before executing any write workflow.

## Phase 1: Pre-Check (never write blind)

Before calling any write tool, read the current state with the appropriate read tool.

| Write tool | Pre-check tool |
|---|---|
| `take_port_ownership` | `get_chassis_ports(ip)` — confirm port is free and unowned |
| `release_port_ownership` | `get_chassis_ports(ip)` — confirm port is currently owned |
| `reboot_port` | `get_chassis_ports(ip)` + `get_chassis_sensors(ip)` + `get_chassis_performance(ip)` |
| `add_chassis_credentials` | `get_credentials_status` — check if chassis already configured (warn before overwriting) |
| `remove_chassis_credentials` | `get_credentials_status` — confirm chassis exists before attempting removal |
| `refresh_credentials` | `get_credentials_status` — confirm cache is stale before forcing a reload |

If the pre-check reveals the operation is not warranted (port already free, chassis not found, port is healthy), do NOT proceed to confirm. Report the current state and offer alternatives.

## Phase 2: Confirm (block until user approves)

Two confirmation tiers based on blast radius and reversibility.

### Low tier — reversible, single-resource

Apply to: `take_port_ownership`, `release_port_ownership`, `refresh_credentials`

Prompt format:
> "I'll [action] [resource]. Confirm? (Y/N)"

Proceed on Y or yes (case-insensitive). Halt on anything else.

### High tier — disruptive or irreversible

Apply to: `reboot_port`, `add_chassis_credentials` (overwrites existing), `remove_chassis_credentials`

Prompt format:
> "⚠️ [Consequence statement]. [Irreversibility note]. Type YES to proceed."

Proceed ONLY on exact string "YES" (case-sensitive). Halt on anything else — including "yes", "y", "ok", "sure".

Examples:
- `reboot_port`: "⚠️ This will power-cycle port [chassis:card/port]. Active traffic on this port will drop. Type YES to proceed."
- `add_chassis_credentials`: "⚠️ This will replace existing credentials for [ip]. Type YES to proceed."
- `remove_chassis_credentials`: "⚠️ This will permanently remove [ip] from the fleet. This cannot be undone. Type YES to proceed."

### Secrets in confirmation prompts

**Never echo passwords or usernames** — not even masked or starred. Confirmation prompts for credential operations show chassis IP only.

Correct:
> "⚠️ This will replace existing credentials for 10.36.237.10. Type YES to proceed."

Wrong (never do this):
> "I'll add credentials user=admin pass=*** for 10.36.237.10. Confirm?"

If the user declines confirmation at any tier, do NOT retry or rephrase the question. Acknowledge and offer read-only alternatives.

## Phase 3: Execute + Verify

Call the write tool, then immediately call the appropriate read tool to confirm the state changed as expected. Report the verified result.

| Write tool | Verify tool | What to confirm |
|---|---|---|
| `take_port_ownership` | `get_chassis_ports(ip)` | Port now shows as owned |
| `release_port_ownership` | `get_chassis_ports(ip)` | Port now shows as free |
| `reboot_port` | `get_chassis_ports(ip)` | Port exits error/stuck state |
| `add_chassis_credentials` | `get_chassis_summary(ip)` | Chassis is now reachable (not NA) |
| `remove_chassis_credentials` | `get_credentials_status` | Chassis no longer listed |
| `refresh_credentials` | `get_credentials_status` | Cache shows updated timestamp |

If the verify step does not confirm the expected state change, report the discrepancy explicitly. Do not assume success.

## Aborting

- Pre-check shows operation not warranted → report current state, offer alternatives, do not confirm
- User declines Low-tier confirm → acknowledge, offer read-only view
- User declines High-tier confirm → acknowledge, do not retry or rephrase
- Verify step shows unchanged state → report failure, advise direct chassis access or retry
