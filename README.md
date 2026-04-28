# Ixia Inventory Management — Claude Code Integration

> **One sentence → senior-engineer answer.**
> AI-powered fleet intelligence for Ixia/IxNetwork lab infrastructure, built as a Claude Code skill + agent system backed by a Model Context Protocol (MCP) server.

---

## What this is

A production-grade Claude Code integration that turns natural-language queries into structured, threshold-aware lab reports — covering fleet health, port capacity, license compliance, physical topology, and incident diagnostics.

Traditional automation answers questions you anticipated. This system answers **any question an engineer can phrase**, with consistent senior-engineer judgment, zero runbook reading required.

The skill also **self-improves**: gaps discovered during execution are written to `fixes.md` and applied on every subsequent invocation. Structural fixes propagate permanently into `SKILL.md`.

```
"Fleet health check"
   → Scans all chassis in parallel
   → Applies CPU / memory / IxOS thresholds
   → Returns: 🟢 42 healthy · 🟡 3 degraded · 🔴 1 unreachable
   → Offers drill-down on flagged chassis

"Do I have 24 free 100G ports for my test?"
   → Scans port inventory fleet-wide
   → Filters by speed, state, ownership
   → Returns: YES — 31 available across 4 chassis + suggested allocation

"Troubleshoot 10.36.237.131 — it's failing my tests"
   → Runs full diagnostic chain (performance → sensors → ports → licensing → LLDP)
   → Returns: prioritized root-cause list with evidence + recommended actions
```

---

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                          Claude Code                             │
│                                                                  │
│  ┌──────────────────────┐  ┌─────────────────┐  ┌────────────┐  │
│  │        SKILL         │  │     AGENTS (7)  │  │ COMMANDS   │  │
│  │  ixia-inventory-mgmt │  │  fleet-health   │  │  /expiring │  │
│  │  ─ workflows         │  │  chassis-diag   │  │  _license  │  │
│  │  ─ thresholds        │  │  license-audit  │  │  _windows  │  │
│  │  ─ output format     │  │  port-ops       │  │            │  │
│  │  ─ domain knowledge  │  │  topology-map   │  │  /report   │  │
│  │  ─ safety guardrails │  │  capacity-plan  │  │  _down_    │  │
│  └──────────┬───────────┘  │  cred-auditor   │  │  unreachbl │  │
│             │              └────────┬────────┘  │            │  │
│             │                       │           │  /sensor   │  │
│             │                       │           │  _complia  │  │
│             └───────────────────────┘           │  nce       │  │
│                           │                     │            │  │
│                           │                     │  /mcp-serv │  │
│                           │                     │  er        │  │
└───────────────────────────┼─────────────────────┴────────────┘──┘
                            │
          ┌─────────────────┼──────────────────────┐
          ▼                 ▼                       ▼
┌──────────────────┐  ┌──────────────┐   ┌──────────────────┐
│ ixia-inventory   │  │  Linear MCP  │   │   Gmail MCP      │
│ management-mcp   │  │  Issue track │   │   Email reports  │
│  (Docker / HTTP) │  │  + alerts    │   │                  │
└────────┬─────────┘  └──────────────┘   └──────────────────┘
         │
         │              ┌──────────────────┐
         │              │  Excalidraw MCP  │
         │              │  Topology diagr. │
         │              └──────────────────┘
         │
┌────────┴───────────────────────────────────────────┐
│                  Ixia Chassis Fleet                │
│  IxOS REST API  ·  parallel chassis queries        │
│  10.36.x.x / 10.x.x.x / ...                       │
└────────────────────────────────────────────────────┘
```

---

## Skill: `ixia-inventory-management`

The core skill loaded into every Claude Code session. It provides:

- **Workflow routing** — maps user intent to the correct MCP tool sequence
- **Threshold interpretation** — CPU / memory / IxOS / license / sensor bands with 🟢🟡🔴 signaling
- **Output conventions** — tables (not prose), IP + serial on every row, units in headers
- **Safety guardrails** — read-only posture by default, write confirmation gates, no credential echoing
- **Domain knowledge** — Ixia-specific terminology (load modules, IxOS, chassis families)

### Access path escalation

The skill uses three access paths, in priority order:

| Priority | Path | When to use |
|---|---|---|
| ① Default | **MCP** (`ixia-inventory-management-mcp`) | All fleet reads, writes, and named workflows |
| ② Escalate | **IxOS REST** (`scripts/ixos_api_caller.py`) | MCP unavailable, persistent `"NA"`, or endpoint not exposed by MCP (e.g. `rgroups`) |
| ③ Last resort | **SSH / IxOS CLI** (`scripts/ixos_ssh_command_runner.py`) | REST unavailable, or task is CLI-only |

Never skip levels. Do not hand-roll REST or SSH when MCP is working.

### Self-learning via fixes.md

On every skill invocation, the agent reads `fixes.md` and applies all `ACTIVE` entries before any tool call. After execution, gaps are written back immediately:

```
Invoke skill → read fixes.md → apply ACTIVE fixes
     ↓
Execute workflow
     ↓
Gap found? → append FIX-NNN to fixes.md (ACTIVE)
     ↓
Structural? → patch SKILL.md / workflow file → mark PROPAGATED
     ↓
Global behavior? → patch ~/.claude/rules/*.md
```

Entries accumulate as institutional knowledge. Once propagated to `SKILL.md`, they're permanent.

### Workflows covered

| Workflow | Trigger phrases | Tools called |
|---|---|---|
| Fleet health check | "is everything OK?", "daily standup", "morning check" | `get_all_chassis_summary` → threshold eval |
| Capacity report | "N free 100G ports?", "port utilization", "available for my test" | `get_chassis_list` → `get_chassis_ports` (batched) |
| License audit | "expiring licenses", "compliance report", "90-day audit" | `get_chassis_list` → `get_chassis_licensing` (batched) |
| Incident troubleshoot | "chassis X is slow/down/flaky" | Full chain: summary → perf → sensors → ports → licensing → LLDP |
| Topology discovery | "what's connected?", "lab wiring map", "LLDP adjacency" | `get_lldp_peer_data` + Excalidraw MCP for diagrams |
| Port reservation | "take port 2/5 on X", "reserve for my test" | Pre-flight check → `take_port_ownership` |
| Port release | "free my ports", "release after test" | `release_port_ownership` |
| Stuck port recovery | "port stuck / error state / needs reboot" | `get_chassis_ports` → `reboot_port` (explicit confirm) |
| Credential audit | "are all chassis reachable?", "credential check" | `get_credentials_status` → probe all chassis |
| Pre-test checklist | "prep chassis X for test", "is chassis ready?" | Composite: health + ports + licensing |
| Post-test cleanup | "clean up after my test", "release everything" | Composite: owned ports → bulk release |

### MCP Tool Surface

| Tool | Type | Purpose |
|---|---|---|
| `get_chassis_list` | Read | All configured chassis IPs |
| `get_all_chassis_summary` | Read | Fleet-wide parallel snapshot |
| `get_chassis_summary` | Read | Single chassis: OS, uptime, utilization |
| `get_chassis_performance` | Read | Live CPU + memory |
| `get_chassis_cards` | Read | Installed load modules |
| `get_chassis_ports` | Read | Port state, ownership, speed, transceiver |
| `get_chassis_sensors` | Read | Temperature, fan, PSU readings |
| `get_chassis_licensing` | Read | License codes, expiry dates |
| `get_lldp_peer_data` | Read | Physical topology / adjacency |
| `get_credentials_status` | Read | Credential source + cache state |
| `take_port_ownership` | Write (Low) | Reserve port for test |
| `release_port_ownership` | Write (Low) | Free port |
| `reboot_port` | Write (High) | Power-cycle stuck port — explicit confirm required |
| `add_chassis_credentials` | Write (High) | Add/update chassis auth |
| `remove_chassis_credentials` | Write (High) | Remove chassis from fleet |
| `refresh_credentials` | Write (Low) | Force credential cache reload |

---

## Agents

Seven specialized subagents, each scoped to a focused task. They run with their own model selection, MCP access, and memory behavior — keeping complex fleet data out of the main conversation context.

| Agent | Model | Background | MCP Servers | Purpose |
|---|---|---|---|---|
| `fleet-health-scanner` | Haiku | ✅ | `ixia-inventory-management-mcp` | Fleet-wide health snapshot. Applies thresholds, returns anomalies only. Updates MEMORY.md with recurring offenders. |
| `chassis-troubleshooter` | Sonnet | ❌ | `ixia-inventory-management-mcp` | Deep incident diagnosis on a single chassis. Full 6-tool diagnostic chain, prioritized root-cause output. |
| `license-auditor` | Haiku | ✅ | `ixia-inventory-management-mcp` | License compliance across fleet. Sorted by urgency: expired → ≤30d → ≤90d → healthy. |
| `port-ops-agent` | Sonnet | ❌ | `ixia-inventory-management-mcp` | Port reservation, release, and reboot. Pre-flight validation + post-write verification. Hook-gated writes. |
| `topology-mapper` | Haiku | ✅ | `ixia-inventory-management-mcp`, `Excalidraw` | LLDP-based adjacency map. Renders Excalidraw network diagram on request. |
| `capacity-planner` | Haiku | ✅ | `ixia-inventory-management-mcp` | Port availability matrix. Filters by speed, state, ownership. Answers "do I have N free 100G ports?" |
| `credential-auditor` | Haiku | ✅ | `ixia-inventory-management-mcp` | Validates credentials and reachability across fleet. Auto-refreshes stale credential cache. |

### Agent invocation

```
@fleet-health-scanner          # background scan, anomalies only
@chassis-troubleshooter 10.36.237.131
@license-auditor               # fleet-wide compliance
@port-ops-agent reserve 10.36.237.45 card 2 port 5
@topology-mapper 10.36.237.45  # with diagram
@capacity-planner "24 x 100G free"
@credential-auditor
```

### `port-ops-agent` safety hooks

Pre-write validation runs automatically before any write MCP call:

```yaml
hooks:
  PreToolUse:
    - matcher: "mcp__ixia_inventory_management_mcp__reboot_port"
      command: "./scripts/validate-port-write.sh"
    - matcher: "mcp__ixia_inventory_management_mcp__take_port_ownership"
      command: "./scripts/validate-port-write.sh"
    - matcher: "mcp__ixia_inventory_management_mcp__release_port_ownership"
      command: "./scripts/validate-port-write.sh"
```

---

## Custom Commands

Slash commands that execute deterministic multi-step automations. These bypass LLM invocation (`disable-model-invocation: true`) — output is deterministic.

### `/expiring_license_windows [email]`

Buckets all fleet licenses into 15/30/45/60-day expiry windows. Sends email report. Creates Linear issue for anything in the ≤15-day bucket.

```
/expiring_license_windows noc@company.com

→ Scans N chassis (batched 10 at a time)
→ Buckets: EXPIRED · ≤15d · 16-30d · 31-45d · 46-60d · healthy
→ Sends email to noc@company.com
→ Opens Linear issue if EXPIRED or ≤15d bucket non-empty
   Title: "[Ixia Lab] URGENT: License expiry within 15 days — N chassis"
   Priority: Urgent · Labels: ixia-lab, license, infrastructure
```

### `/report_down_unreachable`

Fleet snapshot identifying all unreachable chassis. Creates one Linear issue per unreachable chassis with diagnostic context and a checklist.

```
/report_down_unreachable

→ get_all_chassis_summary (falls back to individual calls if needed)
→ Classifies: Unreachable (NA) · Degraded (CPU>85% / mem<10% / IxOS<9.20) · Healthy
→ For each Unreachable: retries once, gathers last known serial + IxOS
→ Creates Linear issue per chassis:
   Title: "[Ixia Chassis] Unreachable — <IP> — <date>"
   Priority: High · Contains diagnostic checklist
```

### `/sensor_compliance [chassis-ip]`

Evaluates all sensor readings (temperature, fan, PSU) against thresholds. Creates Linear issues for violations.

```
/sensor_compliance                    # fleet-wide
/sensor_compliance 10.36.237.45      # single chassis

→ Checks all sensors against threshold state strings (OK / Normal / Critical / Warning)
→ Optional numeric check: temp >45°C warning, >60°C critical
→ Creates one Linear issue per violating chassis (all sensors combined)
   Priority: Urgent (Critical) or High (Warning)
   Contains per-sensor remediation checklist
```

### `/mcp-server setup|health`

Manages the `ixia-inventory-management-mcp` Docker container.

```
/mcp-server setup   # build + start if needed, verify auth, print chassis list, check Claude Code MCP registration
/mcp-server health  # quick status: container / HTTP / auth / chassis count / credential source / recent errors
```

---

## MCP Servers

Four MCP servers wired into this skill:

| MCP | Purpose | Used by |
|---|---|---|
| `ixia-inventory-management-mcp` | Core chassis inventory REST API (Docker, `localhost:8888`) | All agents, all commands, skill |
| `linear` | Issue tracking — creates/updates issues on license expiry, chassis down, sensor violations | `/expiring_license_windows`, `/report_down_unreachable`, `/sensor_compliance` |
| `gmail` | Email delivery for license expiry reports | `/expiring_license_windows` |
| `Excalidraw` | Renders network topology diagrams from LLDP adjacency data | `topology-mapper` agent |

### MCP server configuration (`.mcp.json`)

```json
{
  "mcpServers": {
    "ixia-inventory-management-mcp": { ... },
    "linear": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-linear"]
    },
    "gmail": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-gmail"]
    }
  }
}
```

The Excalidraw MCP is a claude.ai built-in, available automatically in sessions.

---

## Repository layout

```
ixia-inventory-management/
├── .mcp.json                                   # MCP server wiring
├── .env                                        # API keys (gitignored)
├── scripts/
│   └── validate-port-write.sh                 # Pre-write safety hook script
│
├── .claude/
│   ├── agents/
│   │   ├── fleet-health-scanner.md            # Background health scanner
│   │   ├── chassis-troubleshooter.md          # Incident diagnostics
│   │   ├── license-auditor.md                 # Compliance auditor
│   │   ├── port-ops-agent.md                  # Port write operations
│   │   ├── topology-mapper.md                 # LLDP + Excalidraw
│   │   ├── capacity-planner.md                # Port availability
│   │   └── credential-auditor.md              # Reachability + auth
│   │
│   ├── commands/
│   │   ├── expiring_license_windows.md        # /expiring_license_windows
│   │   ├── report_down_unreachable.md         # /report_down_unreachable
│   │   ├── sensor_compliance.md               # /sensor_compliance
│   │   └── mcp-server.md                      # /mcp-server setup|health
│   │
│   └── skills/
│       └── ixia-inventory-management/
│           ├── SKILL.md                       # Skill entrypoint (self-learning bootstrap + gap reporting)
│           ├── fixes.md                       # Self-learning ledger (ACTIVE → PROPAGATED → RETIRED)
│           ├── README.md                      # Skill-level documentation
│           ├── references/
│           │   ├── glossary.md
│           │   ├── thresholds.md
│           │   ├── value-proposition.md
│           │   ├── write-operations.md
│           │   └── workflows/
│           │       ├── fleet-health-check.md
│           │       ├── capacity-report.md
│           │       ├── license-audit.md
│           │       ├── troubleshooting.md
│           │       ├── port-reservation.md
│           │       ├── port-release.md
│           │       ├── stuck-port-recovery.md
│           │       ├── credential-management.md
│           │       ├── pre-test-checklist.md
│           │       ├── post-test-cleanup.md
│           │       └── topology-discovery.md
│           ├── scripts/
│           │   └── fleet_health_report.py     # Standalone CLI aggregator
│           ├── assets/
│           │   └── thresholds.example.json
│           └── tests/
│               └── evals.json                 # 11 eval test cases
```

---

## Quick start

### 1. Start the MCP server

```bash
/mcp-server setup
```

This verifies Docker, generates an API key, starts the container, and registers the MCP with Claude Code.

### 2. Verify connectivity

```bash
/mcp-server health
```

Expected output:
```
=== ixia-inventory-management-mcp HEALTH ===
  Container:        running
  HTTP health:      🟢 OK
  Auth:             🟢 OK
  Chassis count:    12 configured
  Credential src:   config.json
  Cache age:        4 seconds
  Recent errors:    none
```

### 3. Run your first query

```
Fleet health check
```

The skill triggers automatically from natural language. No flags, no command syntax to memorize.

### 4. Override thresholds (optional)

Copy `assets/thresholds.example.json` to the MCP's `config.json` directory, edit to your environment's SLOs, and restart the MCP server.

> **Note:** Excel export (`scripts/export_inventory_xlsx.py`) is not yet implemented. For large reports, request raw JSON or a markdown table that can be pasted into a spreadsheet.

---

## Running the deterministic script (CI / cron)

The fleet health aggregator works standalone, independent of Claude:

```bash
pip install requests
python .claude/skills/ixia-inventory-management/scripts/fleet_health_report.py --server http://localhost:8888
python .claude/skills/ixia-inventory-management/scripts/fleet_health_report.py --format json > fleet.json
python .claude/skills/ixia-inventory-management/scripts/fleet_health_report.py --alert-on red  # exits 2 if red
```

Exit codes: `0` healthy · `2` alert threshold hit · `3` MCP unreachable.

---

## Value proposition

> "Traditional automation gives your team tools. An MCP + Skill gives them a senior teammate."

| Scenario | Traditional | This system |
|---|---|---|
| Morning fleet check | 10–20 min: Grafana → SSH → Slack update | ~30 seconds. Same format every time. |
| "Do we have 40 free 100G ports?" | 15–30 min: stale spreadsheet → script → manual grep | Seconds. Rephraseable without new code. |
| Quarterly license audit | Hours: hand-maintained tracker → reconcile → email | Seconds. Run weekly at zero marginal cost. |
| 2 AM incident on unknown chassis | 20–45 min: three tools + senior engineer on call | <1 min. Junior engineer gets senior judgment. |
| New engineer onboarding | Weeks of runbook shadowing | Day-1 productive via natural language |

### Where it compounds

1. **Institutional knowledge stops being person-dependent.** Senior admin on vacation? Knowledge is in the skill.
2. **Questions that were "not worth asking" become free.** 5-minute investigation → 5 seconds → engineers actually ask.
3. **Reporting is on-demand.** No stale spreadsheets, no Friday-night scrambles.

### Honest trade-offs

- **Scheduled execution**: cron/CI still wins for "run exactly this at 3 AM". Use `fleet_health_report.py` for that path.
- **Sub-second dashboards**: keep Grafana/Prometheus for real-time panels.
- **Regulated write paths**: read-only in v1 by default. Write agents (port-ops) are scoped and hook-gated.

---

## Thresholds (defaults)

| Metric | 🟢 Green | 🟡 Yellow | 🔴 Red |
|---|---|---|---|
| CPU | < 70% | 70–85% | > 85% |
| Memory free | > 20% | 10–20% | < 10% |
| License expiry | > 90 days | 30–90 days | < 30 days / expired |
| IxOS version | ≥ 9.20 | — | < 9.20 (EOL) |
| Sensor state | OK / Normal | Warning / Degraded | Critical / Fault / Failed |

Override by placing `thresholds.json` next to the MCP's `config.json`.

---

## Safety model

| Operation | Gate |
|---|---|
| All read operations | No confirmation needed |
| `take_port_ownership` | Show current state → explicit confirm |
| `release_port_ownership` | Show current owner → explicit confirm |
| `reboot_port` | Warn about active test impact → "confirm reboot" keyword required |
| `add_chassis_credentials` | High tier — redirect to human admin or credential-auditor agent |
| `remove_chassis_credentials` | High tier — human admin only |
| Credentials in output | Never echoed, even if present in API response |
| Chassis IPs in output | Suppressed from external-sharing contexts |

---

## v1 scope

**In:** read-only inventory, health, capacity, licensing, topology, troubleshooting, port reservation/release/reboot, credential audit, sensor compliance, Linear issue creation, email reports, direct IxOS REST (via `scripts/ixos_api_caller.py`), SSH/CLI access (via `scripts/ixos_ssh_command_runner.py`), self-learning via `fixes.md`.

**Out of scope:** firmware upgrades, config pushes, factory reset, streaming alerts, persistent state/delta queries across sessions, Excel export (not yet implemented).
