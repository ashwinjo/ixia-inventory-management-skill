# fixes.md — Ixia Skill Learned Corrections

**Read this file before executing any workflow or tool call.**
Apply every ACTIVE entry below before proceeding.
After execution, if you found a gap, append a new entry following the format below.

---

## Maintenance signal

If this file contains **10 or more ACTIVE entries**, surface this to the user unprompted:
> "fixes.md has accumulated N ACTIVE entries. Recommend a maintenance pass to propagate fixes into SKILL.md permanently."

---

## Protocol

### On skill invocation (BEFORE acting)
1. Read this file.
2. Scan all entries with status `ACTIVE`.
3. Apply each active fix during the current session — treat them as addenda to SKILL.md.

### When a gap is discovered (AFTER or DURING execution)
1. Identify: what went wrong, why, what the correct behavior is.
2. Append a new entry below (next sequential FIX-NNN number).
3. If the fix is structural (should always apply, not situational), also:
   - Edit the relevant section of `SKILL.md` or `references/workflows/*.md`
   - Mark the entry status as `PROPAGATED` and record where
4. If the fix patches a global agent behavior rule, also edit the relevant `rules/*.md` file in `~/.claude/`.

---

## Entry Format

```
### FIX-NNN · YYYY-MM-DD · STATUS
**Gap:** What failed or was missing during execution.
**Root cause:** Why it happened (tool contract misread, missing guard, wrong assumption, etc.).
**Fix:** Exact corrective behavior going forward.
**Propagated to:** `path/to/file.md` § Section name   ← only if STATUS = PROPAGATED
```

STATUS values:
- `ACTIVE` — apply this fix on every invocation until propagated
- `PROPAGATED` — already baked into SKILL.md or a workflow file; kept for audit trail
- `RETIRED` — no longer relevant (tool changed, workflow removed)

---

## Entries

<!-- New entries go below this line, newest last -->

### FIX-001 · 2026-04-30 · PROPAGATED
**Gap:** SKILL.md referenced `scripts/ixos_ssh_command_runner.py` throughout, but the canonical SSH reference script was renamed to `scripts/ixos_ssh_caller.py` and moved to the skills directory.
**Root cause:** Script renamed during skills directory migration; SKILL.md not updated.
**Fix:** All references to the SSH canonical script use `scripts/ixos_ssh_caller.py`. Same applies to the three-paths table and SSH/IxOS CLI section.
**Propagated to:** `SKILL.md` § Access path escalation order, SSH / IxOS CLI, Ways to get chassis information

### FIX-002 · 2026-04-30 · PROPAGATED
**Gap:** No explicit rule for how to obtain credentials when using REST (path 2) or SSH (path 3) directly.
**Root cause:** Credential lookup for direct access paths was undocumented.
**Fix:** Before generating any REST or SSH script, call `get_credentials_status` (MCP) to verify credentials exist for the target chassis. Actual credentials load from env vars (`IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD`). If no credentials found, prompt user to add via `add_chassis_credentials` before proceeding.
**Propagated to:** `SKILL.md` § Access path escalation order

### FIX-003 · 2026-04-30 · PROPAGATED
**Gap:** `references/ixos_rest_api_reference.md` and `references/ixos_ssh_cli_command_reference.md` existed but were never linked in SKILL.md. No instruction to consult them before writing endpoints or CLI commands.
**Root cause:** Reference files added to skills dir without updating SKILL.md pointers.
**Fix:** (1) Three-paths table now links both reference files inline. (2) REST section: read `references/ixos_rest_api_reference.md` before writing any endpoint path. (3) SSH section: read `references/ixos_ssh_cli_command_reference.md` before writing any CLI command. (4) `<partial-cmd> ?` on chassis shows available sub-commands interactively — surface this tip when generating SSH scripts.
**Propagated to:** `SKILL.md` § Ways to get chassis information, Direct IxOS REST when MCP is unavailable, SSH / IxOS CLI

