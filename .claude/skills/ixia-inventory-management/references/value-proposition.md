# Value Proposition: MCP + Skill vs Traditional Automation

For leadership conversations. When the user asks "why this approach vs scripts / Ansible / Grafana / our existing automation", surface this doc.

## The one-sentence version

**Traditional automation gives your team tools. An MCP + Skill gives them a senior teammate.**

Scripts, playbooks, and dashboards automate *specific questions you anticipated*. An MCP + Skill system answers *any question an engineer can phrase*, consistently, with built-in domain judgment — and scales that judgment to every user without retraining.

## Side-by-side comparison

| Dimension | Traditional automation | MCP + Skill |
|---|---|---|
| **Interface** | CLI flags, script args, dashboard filters | Natural language, any phrasing |
| **Coverage** | Only pre-built questions | Any question over the same tool surface |
| **New question → answer** | Write a new script (hours–days) | Ask it (seconds) |
| **Onboarding cost** | Weeks of runbook reading + shadowing | Day-1 productive |
| **Consistency across users** | Depends on who wrote which script | Same senior-engineer behavior every time |
| **Institutional knowledge** | Trapped in individual engineers | Codified in the skill, versioned in git |
| **Ad-hoc investigations** | Manual SSH + eyeballing | One query, interpreted against thresholds |
| **Report formatting** | CSV dump, manual Excel work | Table / Excel / dashboard on request |
| **Error handling** | Script crashes or dumps raw errors | Semantic (retry, classify, flag) |
| **Maintenance burden** | N scripts × M edge cases | One skill + one MCP |
| **Auditability** | Depends on logging you built | Threshold source + tool calls are explicit in every answer |

## Four concrete scenarios your VP will recognize

### 1. The 9 AM "is everything OK?" question

**Traditional:**
- Engineer opens Grafana → checks fleet panel → clicks through any red tiles → SSHs to suspicious chassis → runs a handful of `IxOS` commands → writes a Slack update
- **Time: 10–20 minutes, every morning, every engineer.**

**MCP + Skill:**
- "Fleet health check"
- Skill calls `get_chassis_list`, runs `get_chassis_summary` + `get_chassis_performance` + `get_chassis_sensors` across the fleet with rate-limiting, interprets against thresholds, produces: count of green/yellow/red + table of anomalies + offer to drill into any flagged chassis.
- **Time: ~30 seconds, identical format every time, zero engineer effort wasted on the "everything's fine" 90% case.**

### 2. The "new test needs 40x 100G ports — do we have them?" question

**Traditional:**
- Check capacity spreadsheet (if maintained) → pull latest port inventory script → `grep`/`awk` for free 100G ports → manually aggregate by chassis → reply
- **Time: 15–30 minutes, and the spreadsheet is usually stale.**

**MCP + Skill:**
- "Find 40 free 100G ports across the fleet, grouped by chassis, prefer chassis with headroom."
- Skill runs `get_chassis_ports` + `get_chassis_performance`, filters by speed and state, ranks by CPU headroom, returns table.
- **Time: seconds. The question can be rephrased freely ("now exclude chassis on IxOS < 9.20") without writing new code.**

### 3. The quarterly license audit

**Traditional:**
- Someone hand-maintains a license tracker → runs a script that may or may not still work → manually reconciles → writes email to procurement
- **Time: hours per quarter, and misses the mid-quarter expiries that slip through.**

**MCP + Skill:**
- "License audit — anything expiring in the next 90 days?"
- Skill runs `get_chassis_licensing` fleet-wide, applies expiry thresholds, returns a table grouped by expiry band with chassis IP + serial.
- **Time: seconds. Run it weekly instead of quarterly — no marginal cost.**

### 4. The 2 AM "chassis 10.36.237.131 is acting weird" page

**Traditional:**
- On-call engineer opens three tools → SSHs in → tries to remember which sensor thresholds are concerning → escalates to senior engineer who knows this chassis family
- **Time to initial diagnosis: 20–45 minutes. Senior-engineer knowledge required.**

**MCP + Skill:**
- "Troubleshoot 10.36.237.131"
- Skill runs `get_chassis_summary` + `get_chassis_performance` + `get_chassis_sensors` + `get_chassis_cards`, interprets against thresholds, returns a prioritized list of findings with recommended next checks — behaving exactly as your best senior engineer would.
- **Time to initial diagnosis: under a minute. Junior engineers get senior-engineer judgment on day 1.**

## Where the leverage really compounds

Three things get qualitatively better, not just faster:

1. **Institutional knowledge stops being person-dependent.** When your senior lab admin takes vacation (or leaves), their judgment is still in the skill. New hires absorb it by using the tool.
2. **Questions that were previously "not worth asking" become free.** The 5-minute investigation becomes 5 seconds, so engineers actually ask. Better decisions, more often.
3. **Reporting stops being a monthly fire drill.** On-demand leadership reports mean no stale spreadsheets, no Friday-night scrambles, no "by the time it ships it's out of date."

## What traditional automation still wins at (honest trade-offs)

To keep the pitch credible, name these explicitly:

- **Scheduled execution** — cron jobs and CI pipelines still beat LLMs for "run this exact thing at 3 AM every day." The MCP itself can be driven by schedulers for deterministic paths; the skill adds value on interactive and exploratory work.
- **Sub-second hot paths** — the skill/LLM loop adds seconds of latency; for real-time dashboards, keep the existing Grafana/Prometheus stack.
- **Regulated write operations** — read-only inventory is a great first surface; write operations (reboots, config changes) deserve a separate, more carefully scoped tool.

**The strategy: keep traditional automation for deterministic/scheduled/real-time paths. Add MCP + Skill for interactive, exploratory, and reporting paths.** They compose — they don't compete.

## Adoption & risk profile

- **Read-only in v1** — this skill and the MCP it drives only *read* from chassis. No reboot, no firmware flash, no config mutation. Lowest-risk possible entry point.
- **Zero changes to existing infrastructure** — the MCP is a side-car. Existing scripts, dashboards, and runbooks keep working.
- **Git-versioned knowledge** — the skill's reference files, workflows, and thresholds live in source control. Changes go through review. This is *more* auditable than the status quo of tribal knowledge and ad-hoc scripts.
- **Rollback is trivial** — stop pointing Claude at the MCP. Engineers fall back to the old tools. No data migration, no schema changes.

## The one-chart VP pitch

If you need a single slide:

> Today, answering "what's happening in the lab?" requires three tools, a senior engineer, and 20 minutes. With MCP + Skill, it requires one sentence and 30 seconds — and every engineer gets the senior-engineer answer.
>
> Same MCP surface. Same chassis. New leverage.
