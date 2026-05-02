---
name: ixosRESTApiLookup
description: IxOS REST API script generation and endpoint lookup for Ixia chassis. Use when: MCP tools are unavailable or return persistent NA, a specific IxOS REST endpoint is needed that MCP does not expose (e.g., rgroups, resource groups, firmware update, bulk discovery), or the user explicitly requests REST (e.g., "use the REST API", "give me a script", "via REST"). Can be invoked directly or delegated to by the ixia-inventory-management skill. Always calls get_credentials_status before generating any script.
---

## Step 0: Credential gate

**Query requests (GET-only, read-only):** Skip this step entirely. Proceed directly to endpoint lookup and script generation.

**Script generation requests (any POST/PUT/DELETE, or user asks for a runnable script):**

1. Call `get_credentials_status` (MCP) to get the list of chassis IPs with stored credentials.
2. If the target chassis IP is not in the returned `chassis_ips` list:
   > "No credentials found for `<ip>`. Add via `add_chassis_credentials` before proceeding."
   Stop. Do not generate a script.
3. Use the chassis IP returned by MCP as `IXIA_CHASSIS_IP` in generated scripts. All credentials must load from environment variables only:
   - `IXIA_CHASSIS_IP`
   - `IXIA_USERNAME`
   - `IXIA_PASSWORD`
   Never hardcode. Never echo into chat.

---

## Canonical reference script

**Path:** `.claude/skills/ixia-inventory-management/scripts/ixos_api_caller.py`

Read this file before generating any REST script. All generated code must match its invariants:

| Invariant | Value |
|---|---|
| Auth endpoint | `POST https://{chassis}/platform/api/v1/auth/session` |
| Auth payload | `{"username": ..., "password": ...}` |
| Auth response | Store `apiKey` from response body |
| Request headers | `Content-Type: application/json` + `x-api-key: {apiKey}` |
| TLS | `verify=False` + `urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)` |
| Base URL | `https://{chassis}/chassis/api/v2/ixos` |
| Relative paths | Prefix with base URL |
| HTTP 202 | Poll `wait_for_async_operation` until `state` leaves `IN_PROGRESS` |

Do not invent alternate auth URLs, header names, or TLS patterns.

---

## Endpoint lookup

Before writing any path or method, read:
`.claude/skills/ixia-inventory-management/references/ixos_rest_api_reference.md`

This is the authoritative endpoint catalog. Never guess a path. Never invent an endpoint.

---

## Script generation rules

1. **Match reference patterns** — `authenticate()`, `http_request()`, `wait_for_async_operation()` from `ixos_api_caller.py`.
2. **Minimal scope** — Include only the operations needed for the task. Do not dump the entire reference file.
3. **Python 3 only** — No Python 2 compatibility branches.
4. **Dependencies** — `requests`, `urllib3`. Add `import paramiko` only if SSH is also needed (prefer not).
5. **Write operations** — Before emitting any script that mutates chassis state (port ownership, reboot, resource group change, firmware), apply confirmation tier rules from `.claude/skills/ixia-inventory-management/references/write-operations.md`.

---

## When user supplies a specific API call

User provides method + path (or full URL) + optional body/params (from DevTools, RestAPI Console, or docs):

1. Authenticate once using the reference pattern.
2. Execute the user's call with the same headers and TLS rules.
3. Resolve relative paths under `/chassis/api/v2/ixos`.
4. If response is **202** → poll async until completion or timeout.
5. Parse and print/return the JSON fields the user asked for.

Goal: any user-specified IxOS REST call that fits these transport rules works without inventing a parallel client.

---

## Worked example: resource groups (`rgroups`)

This endpoint is **not exposed by MCP** — always handled via direct REST.

```python
# 1. List definitions
GET https://{chassis}/chassis/api/v2/ixos/rgroups
# Returns collection; key fields: id, rgNumber, description, speed, type, cardNumber

# 2. Activate a configuration
POST https://{chassis}/chassis/api/v2/ixos/rgroups/{configuration_id}/operations/setcurrent
# Body: empty (unless docs specify otherwise)
# If 202 → poll async

# 3. Verify
GET https://{chassis}/chassis/api/v2/ixos/rgroups
# Confirm expected row shows intended type/active port fields for that rgNumber
```

Always GET first, show current vs target rows, confirm before POST (state-changing, High tier).

---

## Output format

- Generated scripts go in a code block (Python)
- Include inline comments for non-obvious steps (auth, 202 polling)
- If the script requires env vars, state them explicitly before the code block
