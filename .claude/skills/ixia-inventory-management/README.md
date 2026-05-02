# ixia-inventory-management (Claude Skill)

Production-grade Claude skill for managing Ixia/IxNetwork chassis fleets. Layers domain knowledge, workflows, thresholds, and output conventions on top of the [`ixia-inventory-management-mcp`](https://github.com/ashwinjo/ixia-inventory-management-mcp) server.

## What it does

Turns raw MCP tool calls into named workflows with senior lab-admin judgment baked in:

| Workflow | Trigger |
|---|---|
| Fleet health check | "is everything OK?", daily standup, pre-shift |
| Capacity & utilization | "do we have 40x 100G free?" |
| License audit | compliance, renewals, EOL planning |
| Incident troubleshooting | "chassis X is slow/flaky/down" |
| Port reservation / release | "reserve 4x100G for my test" |
| Pre-test / post-test checklist | "prep chassis", "clean up after test" |

## Requirements

- `ixia-inventory-management-mcp` server running and connected to Claude
- (Optional) `thresholds.json` placed next to the MCP's `config.json` to override alert defaults

## Layout

```
ixia-inventory-management/
├── SKILL.md                          # Skill definition — triggers, workflow index, defaults
├── fixes.md                          # Live overrides applied every invocation
├── references/
│   ├── glossary.md                   # Ixia domain terms
│   ├── thresholds.md                 # Default SLOs + override format
│   ├── value-proposition.md          # Leadership-facing comparison doc
│   ├── write-operations.md           # Write-op tiers and confirmation rules
│   ├── ixos_rest_api_reference.md    # IxOS chassis REST API v2 endpoint catalog
│   └── workflows/                    # Step-by-step runbooks Claude follows at runtime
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
│   ├── ixos_api_caller.py            # IxOS REST reference implementation
│   ├── ixos_ssh_caller.py            # IxOS SSH/Paramiko reference implementation
│   └── validate-port-write.sh        # PreToolUse hook for port write safety
├── assets/
│   └── thresholds.example.json       # Copy, edit, drop next to config.json
└── tests/
    └── evals.json                    # 11 test prompts with expected behaviors
```

## Access path

Claude tries tools in this order — override by saying "use REST" or "via SSH":

1. **MCP** (`ixia-inventory-management-mcp`) — default for all reads and writes
2. **REST** — delegates to `ixosRESTApiLookup` skill
3. **SSH/CLI** — delegates to `ixosCLICommandLookup` skill

## Related skills

| Skill | Role |
|---|---|
| `ixosRESTApiLookup` | IxOS REST API script generation |
| `ixosCLICommandLookup` | IxOS SSH/CLI script generation |
