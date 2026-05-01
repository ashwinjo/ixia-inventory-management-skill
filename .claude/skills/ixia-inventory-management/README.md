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
ixia-inventory-management/
├── SKILL.md                              # Triggering, workflow index, defaults
├── fixes.md                              # Live overrides applied every invocation
├── references/
│   ├── glossary.md                       # Ixia domain terms
│   ├── thresholds.md                     # Default SLOs + override format
│   ├── value-proposition.md              # VP-facing comparison
│   ├── write-operations.md               # Write-op tiers and confirmation rules
│   ├── ixos_rest_api_reference.md        # Full IxOS chassis API v2 endpoint list
│   └── workflows/
│       ├── fleet-health-check.md
│       ├── capacity-report.md
│       ├── license-audit.md
│       ├── troubleshooting.md
│       ├── port-reservation.md
│       ├── port-release.md
│       ├── stuck-port-recovery.md
│       ├── credential-management.md
│       ├── topology-discovery.md
│       ├── pre-test-checklist.md
│       └── post-test-cleanup.md
├── scripts/
│   ├── fleet_health_report.py            # Deterministic aggregator (CI / cron)
│   ├── ixos_api_caller.py                # IxOS REST reference implementation
│   ├── ixos_ssh_command_runner.py        # IxOS SSH/Paramiko reference implementation
│   └── validate-port-write.sh           # PreToolUse hook for port write safety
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
