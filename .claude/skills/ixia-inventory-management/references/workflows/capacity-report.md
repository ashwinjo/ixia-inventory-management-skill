> **Self-learning:** Before executing, use the Read tool on `{skill_base_dir}/fixes.md` and apply all ACTIVE entries. The skill base dir appears in the invocation header.

# Workflow: Capacity & Utilization Report

**When to run:** planning new tests, "do we have X ports free?", quarterly capacity review, "where's headroom to run more load?"

**One-line summary:** Aggregate port inventory + utilization across the fleet to answer "what's available and where?"

## Procedure

1. Call `get_chassis_list`.
2. For each chassis, in parallel batches of up to 10:
   - Call `get_chassis_cards` → extract card SKU, slot, port count, speed per card
   - Call `get_chassis_ports` → extract per-port state, speed, assignment status
   - Call `get_chassis_performance` → for CPU/memory headroom
3. Aggregate into two views (produce the one the user asked for, offer the other):
   - **By chassis** — per-chassis summary: total ports, free ports by speed, CPU/mem headroom
   - **By speed/SKU** — fleet-wide: how many 100G free, how many 400G free, etc., with chassis locations
4. If the user specified a target (e.g., "40x 100G ports"), additionally:
   - Solve for the minimum set of chassis that satisfies the need
   - Prefer chassis with CPU/mem headroom (don't pile load onto already-stressed chassis)
   - Warn if the target can't be met with currently free ports

## Output contract

### Headline

> Fleet: `N` chassis, `P` total ports. Free: `F_1G` × 1G, `F_10G` × 10G, `F_25G` × 25G, `F_100G` × 100G, `F_400G` × 400G.

### Body (pick based on question)

**"What's free?" → summary table:**

| Speed | Free | Used | Total | % free |
|---|---|---|---|---|

**"Where can I run X?" → recommended chassis ranked:**

| Rank | IP | Serial | Free <speed> ports | CPU | Mem free | Score |
|---|---|---|---|---|---|---|

Score = (free ports of target speed) × (1 - cpu/100) × (mem_free_pct/100) — bias toward chassis that are actually comfortable taking on more load.

**"Full inventory" → per-chassis breakdown:**

| IP | Serial | Cards | Ports by speed (free/total) | CPU | Mem |
|---|---|---|---|---|---|

### Next-step offer

- "Export as Excel for sharing?"
- "Filter to a specific IxOS version / card family?"
- "Reserve these for a test?" → "This skill is read-only; reservation needs to happen in your test-management system."

## Interpretation rules

- A port in state `"unassigned"` + link `"up"` is **free**.
- A port in state `"assigned"` is **used**, regardless of whether traffic is flowing.
- A port in state `"down"` with no assignment is **broken-or-unused** — flag separately, do not count as free.
- Do not count ports on cards with `chassisStatus != "Ready"` as free.
- If `get_chassis_ports` returns `"NA"` for a chassis, omit it from the aggregate and note at the end: "N chassis excluded due to unreachability."

## Common follow-ups

- "Reserve those ports for me" → hand off to `references/workflows/port-reservation.md`.
  Pass the candidate port list so the workflow skips the discovery step.

## Edge cases

| Situation | Handling |
|---|---|
| Fleet mixes multiple card vendors/SKUs with same nominal speed | Keep them grouped by speed for the summary view; break out by SKU on request. |
| Ports with non-standard speeds (e.g., breakout 4×25G on a 100G port) | Report as the operational speed, not the nominal. If the MCP doesn't expose breakout state, note this limitation. |
| User asks about "free bandwidth" (Gbps) instead of port count | Compute from free ports × speed. State both: "40 × 100G free = 4 Tbps of headroom." |
