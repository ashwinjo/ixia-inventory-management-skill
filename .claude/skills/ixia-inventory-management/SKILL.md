---
name: ixia-inventory-management
description: Manage, monitor, and report on Ixia / IxNetwork chassis fleets through the ixia-inventory-management-mcp server. Use whenever the user mentions Ixia, IxNetwork, IxOS, a chassis, lab inventory, load modules, test ports, or anything involving Ixia hardware health, capacity, licensing, or troubleshooting — even if they don't say "Ixia" explicitly. Also triggers on phrases like "check my lab", "fleet health", "which chassis are down", "port utilization across the lab", "license expiry", "what's in the lab", "is X reachable", or requests for lab/chassis reports of any kind. Prefer this skill over generic REST/API reasoning whenever chassis IPs, serial numbers, card slots, or IxOS versions are in play.
---

## Self-learning bootstrap (run first, every invocation)

1. **Read `fixes.md`** — The skill invocation header shows `Base directory for this skill: <path>`. Use the Read tool on `<path>/fixes.md` before any tool call or workflow step.
2. Apply every entry with status `ACTIVE` — treat them as live overrides to the rules below.
3. If execution reveals a gap (wrong tool output, missing guard, incorrect threshold behavior, undocumented error, workflow ambiguity):
   - Count existing `FIX-NNN` entries in `fixes.md` to determine the next number (e.g., if last entry is `FIX-003`, write `FIX-004`).
   - Use the **Edit tool** to append the new entry after the last line of `fixes.md`. Do not rewrite the file.
   - If the fix is structural, also patch the relevant section of `SKILL.md` or the relevant `references/workflows/*.md` file, then mark the entry `PROPAGATED`.
   - If the fix applies to global agent behavior (output format, safety, API rules), also patch the relevant file under `~/.claude/rules/`.

This loop is what makes the skill improve over time. Do not skip it.

---

# Ixia Inventory Management

Operate Ixia/IxNetwork chassis fleets at scale. This skill layers domain knowledge, workflows, thresholds, and output conventions on top of the `ixia-inventory-management-mcp` server so every response behaves like a senior lab admin produced it.

**Primary users:** Network Engineers and Lab Administrators managing large fleets (tens to hundreds of chassis).

## When to use this skill

Trigger on any of the following — spoken in any phrasing, in any language:

- Questions about chassis health, reachability, or status
- Capacity/port utilization requests
- License expiry, compliance, or lifecycle questions
- "Is X broken / slow / down" style troubleshooting
- Fleet-wide reporting for leadership
- Anything referencing IxOS, IxNetwork Protocols, IxOS REST, load modules, or chassis serial numbers
- Onboarding questions from new engineers ("what chassis do we have?", "how do I check X?")
- "Reserve ports / take ownership / I need N ports for my test"
- "Release ports / free ports / clean up ports"
- "Port stuck / port in error / reboot port"
- "What's connected to this chassis / physical topology / LLDP"
- "Add chassis / onboard chassis / remove chassis from fleet"
- "Check credentials / credential audit / are credentials valid"
- "Prep chassis for test / pre-test check / is chassis ready?"
- "Post-test cleanup / release everything after my test"

If the user mentions an IP address in a lab context, assume it's a chassis IP and use this skill.

## Available MCP tools

### Read tools

| Tool | Purpose | Input |
|---|---|---|
| `get_chassis_list` | List all configured chassis IPs (rare — use only when IPs alone are needed with no hardware data; for fleet ops always prefer `get_all_chassis_summary`) | (none) |
| `get_all_chassis_summary` | Fleet-wide hardware + OS + utilization in one parallel call | (none) |
| `get_chassis_summary` | Hardware + OS + utilization snapshot | `{"ip": "..."}` |
| `get_chassis_performance` | Live CPU and memory utilization | `{"ip": "..."}` |
| `get_chassis_cards` | Installed cards (load modules) per chassis | `{"ip": "..."}` |
| `get_chassis_ports` | Port inventory, state, ownership, link, transceiver | `{"ip": "..."}` |
| `get_chassis_sensors` | Temperature, fan, PSU sensor readings | `{"ip": "..."}` |
| `get_chassis_licensing` | License codes, expiry dates, validity | `{"ip": "..."}` |
| `get_lldp_peer_data` | Physical topology — which DUT ports connect to chassis ports | `{"ip": "..."}` |
| `get_credentials_status` | Credential source and cache state | (none) |

### Write tools

**Before calling any write tool, read `references/write-operations.md`.**

| Tool | Purpose | Input | Tier |
|---|---|---|---|
| `take_port_ownership` | Reserve a port for test use | `{"ip": "...", "card_number": N, "port_number": N}` | Low |
| `release_port_ownership` | Free a port for others | `{"ip": "...", "card_number": N, "port_number": N}` | Low |
| `reboot_port` | Power-cycle a port to fix stuck states | `{"ip": "...", "card_number": N, "port_number": N}` | High |
| `add_chassis_credentials` | Add or update chassis credentials | `{"ip": "...", "username": "...", "password": "..."}` | High |
| `remove_chassis_credentials` | Remove chassis from the system | `{"ip": "..."}` | High |
| `refresh_credentials` | Force reload credentials (bypass 60s cache) | (none) | Low |

**Error semantics:** When a chassis is unreachable or returns an error, the MCP returns fields as `"NA"`. Treat `"NA"` as **connectivity issue, not hardware failure**. Retry once; if still `"NA"`, flag as unreachable and continue the batch. Never halt a fleet-wide operation because one chassis is `"NA"`.

## Tool call scope routing

Choose tool strategy based on how many chassis are in scope:

| Scope | Strategy |
|---|---|
| 1 chassis | Individual tool calls (`get_chassis_summary`, `get_chassis_ports`, etc.) |
| 2–3 chassis | Individual calls issued in parallel (multiple tool calls per response turn) |
| >3 chassis or fleet-wide | `get_all_chassis_summary` first — single call, server-side parallel. Use individual tools only for drill-down on flagged chassis. |

## Direct IxOS REST when MCP is unavailable

**Default:** Prefer the MCP read/write tools and the workflow index above. Do not hand-roll IxOS REST from scratch when MCP is available and sufficient.

**Canonical reference:** [`scripts/ixos_api_caller.py`](scripts/ixos_api_caller.py). All generated REST code must keep the **same invariants** as that file (session auth, headers, TLS handling, relative URL resolution under `https://{chassis}/chassis/api/v2/ixos`, **202** + async polling). Treat it like the SSH runner: **patterns from the reference**, **calls from the task** — including when the user supplies the API.

**REST endpoint lookup:** When searching for the correct endpoint, method, or path for an operation, read [`references/ixos_rest_api_reference.md`](references/ixos_rest_api_reference.md). This is the authoritative endpoint catalog — always consult it before guessing a path or inventing an endpoint.

**Use a runtime Python script when:** the `ixia-inventory-management-mcp` server is not configured or tools fail/unavailable, the user explicitly wants a standalone script, automation must run outside Cursor/MCP, or the user gives a **specific IxOS REST** (method + path/URL + optional body/params) to run.

**How to build the script:**

1. **Reference implementation** — Match [`scripts/ixos_api_caller.py`](scripts/ixos_api_caller.py): `POST https://{chassis}/platform/api/v1/auth/session` with the same payload shape as `authenticate`, store `apiKey`, send `Content-Type: application/json` and `x-api-key`, use `verify=False` on requests, prefix relative URIs with the IxOS base exactly as `IxRestSession.http_request` does (`get_ixos_uri()` + path when the URI does not start with `http`), and for **202 Accepted** responses follow `http_request` / `wait_for_async_operation` polling semantics. If the file is missing, reproduce from a prior read or this list — **do not** invent alternate auth URLs or header names.
2. **Generate at runtime** — Write a **Python 3** script to a workspace path (or temp file), then run it. Include minimal copied or inlined helpers from the reference (`authenticate`, `http_request` logic as needed) plus **only** the HTTP operations required for the task. Avoid dumping the entire reference unless the user asks.
3. **When the user supplies the API** — If they provide method, path (or full `https://...` URL), and optional JSON body / query parameters (e.g. from Developer Tools, RestAPI Console, or docs), **embed that call** in the generated script while keeping step (1) unchanged: authenticate once, then `requests` their URL with the same headers and TLS rules; resolve relative paths per `http_request` (relative segment → under `/chassis/api/v2/ixos`). If their operation returns **202**, include the same async polling loop as the reference until completion or timeout. Parse and print/return the JSON fields they care about. **Goal:** any user-specified IxOS REST that fits those transport rules should work without improvising a parallel client.
4. **Credentials** — Load chassis IP and username/password from environment variables (e.g. `IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD`) or other non-echoing secure input. Follow **Safety & privacy guardrails** in this skill: never print or paste passwords into chat or logs.
5. **Writes** — Before emitting any script that reserves ports, reboots, changes ownership, **switches resource group configuration** (`rgroups` / `setcurrent`), or otherwise mutates chassis state, apply the same confirmation and tier rules as [`references/write-operations.md`](references/write-operations.md). For operations not listed there, use **High tier** style confirmation (exact `YES`) when the change affects shared lab layout, active port mapping, or traffic-bearing resources.

**Dependencies:** Generated code should use `requests` and disable insecure-request warnings for self-signed chassis certs the same way as the reference (`urllib3`); target **Python 3 only** (omit Python 2 compatibility branches from the reference).

## Access path escalation order

Always start at the top; move down only when the upper path fails or lacks the required capability:

1. **MCP** (`ixia-inventory-management-mcp`) — default. Use for all fleet reads, writes, and named workflows.
2. **IxOS REST** — escalate when: MCP server is unavailable, MCP returns `"NA"` after 2 retries, or the required endpoint is not exposed by MCP (e.g., `rgroups`). Anchor all generated REST scripts on `scripts/ixos_api_caller.py`.
3. **SSH / IxOS CLI** — escalate when: REST is unavailable, or the data/action is CLI-only (no REST equivalent). Anchor all generated SSH scripts on `scripts/ixos_ssh_caller.py`.

Do not skip levels. Do not hand-roll REST or SSH when MCP is working.

**Credential lookup for paths 2 and 3:** Before generating any REST or SSH script, call `get_credentials_status` (MCP) to verify credentials exist and are valid for the target chassis. Load actual username/password from environment variables (`IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD`) — never hardcode or echo into chat. If `get_credentials_status` shows no credentials for the target chassis, prompt the user to add them via `add_chassis_credentials` before proceeding.

---

## Ways to get chassis information (three paths)

Information from an Ixia chassis can be obtained in three complementary ways:

| Path | When to use |
|---|---|
| **MCP** (`ixia-inventory-management-mcp`) | Default for fleet operations, standardized reads/writes, and workflows in this skill. |
| **IxOS REST** | MCP unavailable, MCP does not expose an endpoint, or the user gives a **specific REST** (method/path/body) — always anchor generated scripts on [`scripts/ixos_api_caller.py`](scripts/ixos_api_caller.py) and **Direct IxOS REST** below; look up endpoints in [`references/ixos_rest_api_reference.md`](references/ixos_rest_api_reference.md) before writing any path. |
| **SSH + IxOS CLI** | CLI-only output, debugging, or commands not wrapped by MCP/REST — generate **runtime Python** from [`scripts/ixos_ssh_caller.py`](scripts/ixos_ssh_caller.py) per **SSH / IxOS CLI** below; look up commands in [`references/ixos_ssh_cli_command_reference.md`](references/ixos_ssh_cli_command_reference.md). Use `<partial-cmd> ?` on chassis to discover sub-commands interactively. |

### SSH / IxOS CLI (Paramiko)

**Canonical reference:** [`scripts/ixos_ssh_caller.py`](scripts/ixos_ssh_caller.py). Do **not** invent alternate Paramiko flows — reuse its **`connect`**, **`run_exec_command`**, **`run_shell_sequence`**, and **`strip_ansi`** patterns (and the drain-until-prompt behavior inside `run_shell_sequence`) when generating code.

**CLI command lookup:** When searching for the correct CLI command or syntax for an operation, read [`references/ixos_ssh_cli_command_reference.md`](references/ixos_ssh_cli_command_reference.md). This is the authoritative CLI reference — always consult it before guessing a command name or argument.

**IxOS CLI help shortcut:** Appending `?` to any partial command (e.g. `show ?`, `set ixos ?`) displays available sub-commands and options directly on the chassis. Use this interactively to discover options when the reference is incomplete or the IxOS version may differ.

**How to build the script (same discipline as Direct IxOS REST):**

1. **Reference implementation** — Patterns must match [`scripts/ixos_ssh_caller.py`](scripts/ixos_ssh_caller.py): SSH via Paramiko, optional **`exec_command`** path vs scripted **`invoke_shell`** + `enter chassis` + CLI lines + read until chassis prompt. If that file is missing from the workspace, reproduce those helpers from a prior read — do not guess PTY vs exec semantics.
2. **Generate at runtime** — Write a **Python 3** script to a workspace path (or temp file), then run it. Paste or adapt **only** the helpers you need plus the **specific CLI commands** and parsing logic to extract the requested values from stdout/buffer text. Avoid copying the entire file unless the user asks for a full clone.
3. **Credentials** — Same as REST: `IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD` (or equivalents); never echo passwords into chat or logs (**Safety & privacy guardrails**).
4. **Writes** — Same confirmation/tier rules as REST-generated scripts (**references/write-operations.md**).

**Dependencies:** Generated code must `import paramiko`. Target **Python 3 only**.

**Mechanics (pick one transport — script stays unattended either way):**

**A — `exec_command` (single SSH exec, no PTY)** — Same semantics as `ssh user@chassis 'remote-command'`. Use **`stdin, stdout, stderr = ssh.exec_command(...)`** and read stdout/stderr; check exit status. Works only when the chassis sshd runs your command in a shell/context where it is valid. **Verify from a laptop first:** if non-interactive `ssh … 'cmd'` fails or returns nothing, use pattern B.

**B — `invoke_shell` + scripted sends** — Opens a PTY and programmatically sends `enter chassis`, then each CLI line ending with `\n`, draining output until the `#`-style prompt (same automation as an unattended terminal script — **no human in the loop**). Prefer this when the appliance exposes IxOS CLI only through a login shell.

Implementation helpers live in [`scripts/ixos_ssh_caller.py`](scripts/ixos_ssh_caller.py): **`run_exec_command`**, **`run_shell_sequence`**, plus **`license_check_try_exec_then_shell`** if you want to try exec first and fall back to shell.

Shared steps for both paths:

1. Use **Paramiko** (`paramiko.SSHClient()`, `AutoAddPolicy()` for host keys unless you pin keys in production).
2. `ssh.connect(chassis_ip, username=..., password=...)`.
3. Run **`exec_command`** or open **`invoke_shell`** as above.
4. Strip **ANSI escape sequences** from captured text when parsing programmatically.

**Credentials:** Same guardrails as REST — load from env or secure input; never print passwords to chat or logs (**Safety & privacy guardrails**).

**Writes:** Treat CLI commands that change chassis state (e.g. `set ...`) like other writes: confirm per [`references/write-operations.md`](references/write-operations.md) and tier rules.

### Worked example: resource groups (`rgroups`)

Use this pattern when the user wants to change resource group / “personality” via IxOS REST (e.g. behavior observed in chassis **Developer Tools** or RestAPI Console).

1. **List definitions** — After auth (same session as [`scripts/ixos_api_caller.py`](scripts/ixos_api_caller.py)), `GET /chassis/api/v2/ixos/rgroups` (full URL: `https://{chassis}/chassis/api/v2/ixos/rgroups`). The payload is a collection of group **configurations**.
2. **Interpret fields** — Each item includes at least:
   - `id` — **configuration ID** (integer). This is the path segment for `setcurrent`, *not* a substitute for carefully checking `rgNumber` and description together.
   - `rgNumber` — resource group index on the chassis.
   - `description`, `speed`, `type` (e.g. `Current`), `cardNumber`, `resourcePorts`, `activePorts` — use these to pick the correct row (e.g. “1 x 100G” at a given `rgNumber`).
3. **Activate a configuration** — `POST https://{chassis}/chassis/api/v2/ixos/rgroups/{configuration_id}/operations/setcurrent` where `{configuration_id}` is the chosen object’s `id`. Example: if the desired row has `"id": 1174`, `"rgNumber": 8`, `"description": "1 x 100G"`, that POST applies configuration **1174** for resource group **8** (matching what Developer Tools shows for “set current” on that definition). Body is typically empty unless the chassis API docs specify otherwise. If the server returns **202**, poll async completion the same way as `http_request` / `wait_for_async_operation` in the reference script.
4. **Verify** — `GET /rgroups` again and confirm the expected row shows the intended `type` / active port fields for that `rgNumber`.

**MCP note:** Fleet MCP tools may not expose `rgroups`; this flow is a normal **direct REST** task. Treat it as **state-changing**: always **GET first** to show the user the current and target rows, then confirm before POST.

## Workflow index

Read the referenced file before executing — each contains the exact tool sequence, output contract, and failure handling.

### Read-only workflows

| Workflow | Use when | Reference |
|---|---|---|
| Fleet health check | "is everything OK?", daily standup, pre-shift | `references/workflows/fleet-health-check.md` |
| Capacity & utilization | Port availability, planning for new tests | `references/workflows/capacity-report.md` |
| License audit | Compliance, renewals, EOL planning | `references/workflows/license-audit.md` |
| Incident troubleshooting | "X is slow/down/flaky", outage response | `references/workflows/troubleshooting.md` |
| Topology discovery | "What's connected to chassis X?", lab wiring map | `references/workflows/topology-discovery.md` |

### Write workflows (always read references/write-operations.md first)

| Workflow | Use when | Reference |
|---|---|---|
| Port reservation | "Reserve/take ports for my test" | `references/workflows/port-reservation.md` |
| Port release | "Free/release my ports" | `references/workflows/port-release.md` |
| Stuck port recovery | "Port stuck/error state, needs reboot" | `references/workflows/stuck-port-recovery.md` |
| Credential management | "Add/remove chassis", "check credentials" | `references/workflows/credential-management.md` |

### Composite workflows

| Workflow | Use when | Reference |
|---|---|---|
| Pre-test checklist | "Prep chassis for test", "is chassis ready?" | `references/workflows/pre-test-checklist.md` |
| Post-test cleanup | "Clean up after test", "release my ports" | `references/workflows/post-test-cleanup.md` |

For anything not covered by a named workflow, compose tool calls following the conventions below.

## Thresholds & SLOs

Defaults live in `references/thresholds.md`. Users can override by placing a `thresholds.json` next to the MCP's `config.json` — this skill's scripts pick it up automatically. **Never hardcode thresholds in responses; always reference the loaded values so users can audit them.**

Quick defaults (see thresholds.md for the full table and override format):

- CPU: `<70%` green · `70–85%` yellow · `>85%` red
- Memory free: `>20%` green · `10–20%` yellow · `<10%` red
- License expiry: `>90d` green · `30–90d` yellow · `<30d` red · expired = red
- IxOS version: `>=9.20` supported · `<9.20` EOL warning
- Sensor temperature: flagged if reported state is not `"OK"` / `"Normal"`

When interpreting numbers for the user, always state the band (e.g., "CPU 82% — yellow") not just the raw value.

## Output conventions

**Default format: markdown table.** Every row includes chassis IP *and* serial number for ticket traceability.

- Fleets of ≤15 chassis: full table inline
- Fleets of 16–50: summary counts + table of anomalies only + offer full export
- Fleets of >50: summary + top-N anomalies + always offer Excel export

**Units:**
- Memory in GiB (not bytes) to 1 decimal place
- Uptime in human-readable (`3d 4h 12m`)
- Percentages to 1 decimal place
- IPs and serials verbatim

**Color/status in text:** use `🟢 🟡 🔴` inline with the band name so it reads on any client.

**Excel export:** For any report over 50 rows or on explicit request, offer export as raw JSON or a markdown code block that can be pasted into a spreadsheet. `scripts/export_inventory_xlsx.py` and `assets/report_template.xlsx` are not yet implemented — do not reference them as available.

## Concurrency & rate limiting

For fleet-wide operations (any workflow that loops over `get_chassis_list`):

- Cap parallel chassis queries at **10 at a time** by default
- Insert a 200ms pause between batches for fleets over 100 chassis
- If the user asks for a fleet operation on >200 chassis, surface a progress plan first and ask for confirmation before firing

The deterministic aggregator script `scripts/fleet_health_report.py` already implements these limits — prefer calling it over hand-rolling loops for large fleets.

## Safety & privacy guardrails

- **Never echo credentials.** If `config.json` or `thresholds.json` contents come up, show only chassis IPs and redact username/password fields.
- **Chassis IPs are internal-network data.** Do not include them in content intended for external sharing (public blog, external email) unless the user explicitly confirms.
- **Read-only posture.** This skill is primarily read-only. Write operations (port ownership, port reboot, credential management) are available but gated behind mandatory confirmation — see `references/write-operations.md`. If the user asks to factory-reset, change a config, or upgrade firmware, respond: "Those actions require direct chassis access or a separate write-enabled tool." Do not attempt to simulate writes.
- **Serial numbers are asset identifiers** — include them in reports, but do not paste them into public issue trackers.

## Value proposition (for leadership / VP conversations)

When the user asks about the value of this approach vs. traditional automation (scripts, Ansible, Grafana, manual runbooks), read `references/value-proposition.md` and present the comparison. This is an explicit first-class output for leadership demos.

Trigger phrases: "why this vs scripts", "compare to our current automation", "pitch this", "business case", "ROI", "what's the value", "for my VP/director/lead".

## Domain glossary

If the user uses a term and you're unsure of its precise Ixia meaning (card, load module, chassis controller, IxOS vs IxNetwork Protocols, etc.), read `references/glossary.md`. Do not guess at domain terminology — Ixia's vocabulary is specific and engineers will spot bluffs immediately.

## Output shape for every response

**Precedence note:** This 4-part shape overrides the global "direct answers only" rule in `~/.claude/rules/output-format.md` for Ixia responses. The status summary and next-step offer are operationally required for lab admin context — they are not preamble.

1. **Answer first** — the direct answer to what was asked, in a table or short paragraph
2. **Status summary** — count of green/yellow/red if applicable
3. **Notable items** — anything flagged by thresholds, with chassis IP + serial
4. **Offer next step** — "Want this as Excel?", "Want me to drill into <chassis>?", "Want the raw JSON?"

Keep responses tight. Network engineers don't want walls of prose — they want the facts, flagged, with a next step.

---

## Gap reporting (run after every execution)

After completing a workflow or responding to a user query, evaluate:

1. Did any tool return unexpected structure or fields not documented in this skill?
2. Did any workflow step fail silently, require an undocumented workaround, or produce output inconsistent with the output conventions above?
3. Did any threshold, status value, or error code appear that isn't covered in `references/thresholds.md` or the error semantics section?
4. Did any user phrasing trigger this skill that isn't in the "When to use this skill" list?
5. Did you have to make an assumption that should be an explicit rule?
6. Did any write operation (port reboot, ownership change, credential update) execute without completing the mandatory pre-write confirmation step from `references/write-operations.md`?

If YES to any of the above:
- Append a `FIX-NNN` entry in `fixes.md` (status `ACTIVE`)
- If structural (always applies), also patch the relevant section of this file or a workflow reference, then mark the entry `PROPAGATED`
- If it belongs in global output/API/safety rules, patch `~/.claude/rules/*.md` instead

**Do not wait for the user to report the gap.** Write the fix proactively.
