> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: License Audit

**When to run:** compliance reviews, renewal planning, "what's expiring?", EOL coordination with procurement, before major test engagements.

**One-line summary:** List every license on every chassis, classify by expiry band, surface what needs action.

## Procedure

1. Call `get_chassis_list`.
2. For each chassis, in parallel batches of up to 10:
   - Call `get_chassis_licensing` → extract each license record: feature, type, expiry, status
   - Call `get_chassis_summary` → pair licensing with `chassisSerial#` and `IxOS` version (for cross-reference)
3. For each license record:
   - Compute `days_until_expiry` (today's date minus expiry)
   - Classify: 🟢 > 90d · 🟡 30–90d · 🔴 < 30d or expired
   - Distinguish **perpetual licenses** (no expiry — always green for license, but check *maintenance* expiry separately) from **subscription licenses** (hard expiry)
4. Roll up: worst license per chassis drives the chassis-level status.

## Output contract

### Headline

> `N` chassis, `L` total licenses. 🟢 `X` · 🟡 `Y` · 🔴 `Z`.
> Nearest expiry: `<feature>` on `<chassis IP>` in `<N>` days.

### By-chassis roll-up table

Show all 🟡 and 🔴 chassis. Green chassis collapsed to a count unless the user asks for full detail.

| Status | IP | Serial | Worst expiry | Feature | Days left | Type |
|---|---|---|---|---|---|---|

### License detail (on request or for 🔴 items)

| Chassis | Feature | Type | Expiry | Days left | Status |
|---|---|---|---|---|---|

### Next-step offer

- "Group by feature across the fleet? (often the same feature expires in waves)"
- "Export for procurement?"
- "Which licenses are only used on <N> or fewer chassis? (possible consolidation)"

## Interpretation rules

- **Perpetual license** with status = `"Active"` → 🟢 regardless of any date field.
- **Perpetual license** with status != `"Active"` → 🔴 (support/maintenance has lapsed or it's been invalidated).
- **Subscription license** → classify purely on `days_until_expiry`.
- **"NA"** from the licensing endpoint → do not assume licenses are fine. Mark that chassis as "license status unknown" and flag it as 🟡 until resolved.
- If the MCP returns a licensing record without a clear type field, default to subscription semantics (harsher) — better to over-flag than miss an expiry.

## Common follow-ups

- "Open tickets for all the red ones" → this skill is read-only; provide the list formatted for copy-paste into ServiceNow/Jira.
- "What's our license spend?" → MCP doesn't expose cost data. Suggest joining with procurement records offline.
- "Why is this license failing?" → route to troubleshooting workflow; `get_chassis_licensing` only reports state, not root cause.
