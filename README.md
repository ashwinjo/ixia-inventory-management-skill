# ixia-inventory (Claude Skill)

A production-grade skill that layers domain knowledge, workflows, thresholds, and output conventions on top of the [`ixia-inventory-management-mcp`](https://github.com/ashwinjo/ixia-inventory-management-mcp) server.

## What this skill does

Turns seven MCP tool calls into four named workflows with senior-engineer judgment baked in:

- **Fleet health check** — daily standup / pre-shift / post-upgrade
- **Capacity & utilization report** — "do we have 40x 100G free?"
- **License audit** — compliance, renewals, EOL planning
- **Incident troubleshooting** — "chassis X is slow/flaky/down"

Plus a first-class **value proposition** doc for leadership conversations.

## Requires

- The `ixia-inventory-management-mcp` server running and connected to Claude
- (Optional) `thresholds.json` placed next to the MCP's `config.json` to override defaults

## Layout

```
ixia-inventory/
├── SKILL.md                              # Triggering, workflow index, defaults
├── references/
│   ├── glossary.md                       # Ixia domain terms
│   ├── thresholds.md                     # Default SLOs + override format
│   ├── value-proposition.md              # VP-facing comparison
│   └── workflows/
│       ├── fleet-health-check.md
│       ├── capacity-report.md
│       ├── license-audit.md
│       └── troubleshooting.md
├── scripts/
│   └── fleet_health_report.py            # Deterministic aggregator (CI / cron)
├── assets/
│   └── thresholds.example.json           # Copy, edit, drop next to config.json
└── tests/
    └── evals.json                        # Test cases with expected behaviors
```

## Running the deterministic script (outside of Claude)

```bash
pip install requests
python scripts/fleet_health_report.py --server http://localhost:8888
python scripts/fleet_health_report.py --format json > fleet.json
python scripts/fleet_health_report.py --alert-on red  # exits 2 if any red
```

Exit codes: `0` healthy · `2` alert band hit · `3` MCP unreachable.

## Testing the skill

The `tests/evals.json` file lists 11 test prompts with expected behaviors. Run each against a Claude session that has both this skill loaded *and* the MCP server reachable, then review the outputs against the expected-behaviors checklist.

## v1 scope / out of scope

**In scope:** read-only inventory, health, capacity, licensing, troubleshooting.
**Out of scope for v1:** write operations (reboot, firmware upgrade, config change), state persistence / delta queries, streaming alerts, ticketing system integration.
