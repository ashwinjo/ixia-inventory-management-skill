---
name: ixosCLICommandLookup
description: IxOS SSH/CLI script generation and command lookup for Ixia chassis. Use when: MCP tools and REST API are both unavailable, the required data or action is CLI-only (no REST equivalent), or the user explicitly requests SSH (e.g., "via SSH", "use the CLI", "give me an SSH script"). Can be invoked directly or delegated to by the ixia-inventory-management skill. Always calls get_credentials_status before generating any script.
---

## Step 0: Credential gate

**Query requests (read-only commands: `show ...`, `ping`, `ls`, etc.):** Skip this step entirely. Look up the command and return it directly.

**Script generation requests (any state-changing command or user asks for a runnable script):**

1. Call `get_credentials_status` (MCP) to get the list of chassis IPs with stored credentials.
2. If the target chassis IP is not in the returned `chassis_ips` list:
   > "No credentials found for `<ip>`. Add via `add_chassis_credentials` before proceeding."
   Stop. Do not generate a script.
3. Use the chassis IP returned by MCP as `IXIA_CHASSIS_IP` in generated scripts. All credentials must load from environment variables only:
   - `IXIA_CHASSIS_IP`
   - `IXIA_USERNAME`
   - `IXIA_PASSWORD`
   Never hardcode. Never echo into chat.

---

## Canonical reference script

**Path:** `.claude/skills/ixia-inventory-management/scripts/ixos_ssh_caller.py`

Read this file before generating any SSH script. All generated code must match its patterns:

| Pattern | Detail |
|---|---|
| Connection | `paramiko.SSHClient()` + `AutoAddPolicy()` + `ssh.connect(ip, username, password)` |
| Simple exec | `run_exec_command()` — `ssh.exec_command(cmd)`, read stdout/stderr, check exit status |
| Interactive shell | `run_shell_sequence()` — `invoke_shell()` + send `enter chassis\n` + each CLI command + drain until `#` prompt |
| ANSI stripping | `strip_ansi()` — always apply when parsing output programmatically |
| Fallback pattern | `license_check_try_exec_then_shell()` — try exec first, fall back to shell |

Do not invent alternate Paramiko flows or PTY/exec semantics.

---

## Command lookup

Before writing any CLI command or syntax, read:
`.claude/skills/ixia-inventory-management/references/ixos_ssh_cli_command_reference.md`

This is the authoritative CLI reference. Never guess a command name or argument.

**CLI help shortcut:** Appending `?` to any partial command (e.g. `show ?`, `set ixos ?`) shows available sub-commands directly on the chassis. Use when the reference is incomplete or IxOS version may differ.

---

## Transport selection

Pick **one** transport per script — do not mix:

### A — `exec_command` (no PTY)
Same semantics as `ssh user@chassis 'cmd'`. Use when:
- Command is valid in a non-interactive shell context
- Verify first: if `ssh user@chassis 'cmd'` fails from a laptop, use pattern B instead

```python
stdin, stdout, stderr = ssh.exec_command("show chassis status")
exit_status = stdout.channel.recv_exit_status()
output = stdout.read().decode()
```

### B — `invoke_shell` + scripted sends
Opens PTY, sends `enter chassis`, then each CLI line, drains until `#` prompt. Use when:
- Appliance exposes IxOS CLI only through an interactive login shell
- `exec_command` returns empty or fails non-interactively

```python
shell = ssh.invoke_shell()
shell.send("enter chassis\n")
# drain until prompt, then send each command
shell.send("show licenses\n")
# drain until prompt, collect output
```

---

## Script generation rules

1. **Match reference patterns** — use `connect`, `run_exec_command`, `run_shell_sequence`, `strip_ansi` from `ixos_ssh_caller.py`.
2. **Minimal scope** — include only helpers and commands needed for the task.
3. **Python 3 only** — `import paramiko` required.
4. **Strip ANSI** — always strip escape sequences before parsing output.
5. **Write operations** — CLI commands that change chassis state (`set ...`, `clear ownership`, `reboot port`) require confirmation per `.claude/skills/ixia-inventory-management/references/write-operations.md`.

---

## Output format

- Generated scripts go in a code block (Python)
- Include inline comments for transport choice, prompt detection, ANSI stripping
- If the script requires env vars, state them explicitly before the code block
- For write commands: show the exact confirmation prompt before the script
