# ixosCLICommandLookup (Claude Skill)

Claude skill for generating IxOS SSH/CLI scripts against Ixia chassis. Last-resort path when both MCP and REST are unavailable, or when the required operation is CLI-only.

## When it activates

- MCP and REST both unavailable or persistently failing
- Required data or action has no REST equivalent (CLI-only operation)
- User explicitly asks: "via SSH", "use the CLI", "give me an SSH script"
- Delegated to by the `ixia-inventory-management` skill

## What it generates

Standalone Python 3 scripts using Paramiko SSH. All scripts:

- Connect via `paramiko.SSHClient()` with `AutoAddPolicy`
- Load credentials from env vars only (`IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD`)
- Strip ANSI escape sequences before parsing output
- Choose correct transport automatically:
  - `exec_command` — for commands that run cleanly in a non-interactive shell
  - `invoke_shell` — for IxOS CLI that requires an interactive login session (`enter chassis`)
- Match patterns from `scripts/ixos_ssh_caller.py`

## References used at runtime

| File | Purpose |
|---|---|
| `../ixia-inventory-management/scripts/ixos_ssh_caller.py` | Canonical Paramiko patterns |
| `../ixia-inventory-management/references/ixos_ssh_cli_command_reference.md` | Authoritative CLI command catalog |
| `../ixia-inventory-management/references/write-operations.md` | Confirmation tiers for state-changing commands |

## Credential gate

Read-only commands (`show ...`, `ping`, `ls`): no credential check — returns command directly.
Script generation or state-changing commands: checks `get_credentials_status` (MCP) first. Will not generate a script if the target chassis has no stored credentials.
