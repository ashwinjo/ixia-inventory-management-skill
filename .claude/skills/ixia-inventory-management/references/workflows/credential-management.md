> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Credential Management

**When to run:** "Add chassis to fleet", "onboard new chassis", "remove chassis", "check credentials", "credential audit", "are all credentials valid", "refresh credentials".

**One-line summary:** Four sub-flows — onboard, decommission, audit, and refresh — for managing chassis credentials.

**Write operations:** `add_chassis_credentials` (High), `remove_chassis_credentials` (High), `refresh_credentials` (Low).
Read `references/write-operations.md` before any write.

**CRITICAL:** Secrets (passwords, usernames) must never appear in any output, confirmation prompt, or tool response at any phase.

## Sub-flow A: Onboard (add chassis)

1. Call `get_credentials_status` → verify whether chassis is already configured.
2. If chassis already exists: warn the user before confirming.
   Confirm (High tier per `references/write-operations.md`):
   > "⚠️ This will replace existing credentials for [ip]. Type YES to proceed."
3. If new chassis, confirm (High tier):
   > "⚠️ This will add [ip] to the fleet. Type YES to proceed."
   Confirmation prompt shows IP only. Never echo username or password.
4. Call `add_chassis_credentials(ip, username, password)`.
5. Verify: call `get_chassis_summary(ip)` → confirm chassis is now reachable (not NA).
6. Report: "Chassis [ip] onboarded. Reachable: yes/no."
   If unreachable after add: advise user to verify IP reachability and credentials manually.

## Sub-flow B: Decommission (remove chassis)

1. Call `get_credentials_status` → confirm chassis is currently configured.
2. If not found: report "Chassis [ip] not in credential store. Nothing to remove." Do not proceed.
3. Confirm (High tier per `references/write-operations.md`):
   > "⚠️ This will permanently remove [ip] from the fleet. This cannot be undone. Type YES to proceed."
4. On YES: call `remove_chassis_credentials(ip)`.
5. Verify: call `get_credentials_status` → confirm chassis no longer listed.
6. Report: "Chassis [ip] removed from fleet."

## Sub-flow C: Credential audit

1. Call `get_credentials_status` → returns credential source, cache age, list of configured chassis.
2. Cross-reference with `get_chassis_list` if available — identify any chassis in the fleet without credentials.
3. Report:
   - Credential source (file path or environment variable — no secrets)
   - Cache age and next refresh time
   - List of configured chassis (IPs only — no usernames, no passwords, no tokens)
   - Any chassis in fleet list missing credentials (flagged as 🔴)

## Sub-flow D: Refresh credentials

1. Call `get_credentials_status` → note current cache age.
2. If cache is fresh (< 60s old): warn the user. "Cache was refreshed [N]s ago. Force reload anyway? (Y/N)"
3. Confirm (Low tier per `references/write-operations.md`):
   > "I'll force a credential cache reload. Confirm? (Y/N)"
4. On confirmation: call `refresh_credentials`.
5. Verify: call `get_credentials_status` → confirm cache timestamp updated.
6. Report: "Credentials refreshed. Cache updated at [timestamp]."

## Failure modes & handling

| Situation | Handling |
|---|---|
| `add_chassis_credentials` succeeds but chassis still NA on verify | Report onboard failure. Advise: check network reachability of [ip] and verify credentials are correct. |
| `remove_chassis_credentials` succeeds but chassis still in status on verify | Flag uncertainty. Do not retry automatically. Advise user to recheck. |
| `get_credentials_status` unavailable | Proceed with audit against `get_chassis_list` only. Note credential store is unreadable. |
| User provides credentials in the chat | Do NOT echo them back in any response. Proceed with the operation and treat them as confidential. |
