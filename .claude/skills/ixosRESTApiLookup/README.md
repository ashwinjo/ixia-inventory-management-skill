# ixosRESTApiLookup (Claude Skill)

Claude skill for generating IxOS REST API scripts against Ixia chassis. Fallback path when MCP tools are unavailable or when a specific REST endpoint isn't exposed via MCP (e.g., resource groups, firmware update, bulk discovery).

## When it activates

- MCP returns persistent `NA` for a chassis
- User explicitly asks: "use the REST API", "give me a script", "via REST"
- Required endpoint not in MCP (e.g., `rgroups`, firmware operations)
- Delegated to by the `ixia-inventory-management` skill

## What it generates

Standalone Python 3 scripts using the IxOS chassis REST API v2. All scripts:

- Authenticate via `POST /platform/api/v1/auth/session`
- Use `x-api-key` header for subsequent calls
- Load credentials from env vars only (`IXIA_CHASSIS_IP`, `IXIA_USERNAME`, `IXIA_PASSWORD`)
- Handle HTTP 202 async polling automatically
- Match patterns from `scripts/ixos_api_caller.py`

## References used at runtime

| File | Purpose |
|---|---|
| `../ixia-inventory-management/scripts/ixos_api_caller.py` | Canonical auth + request patterns |
| `../ixia-inventory-management/references/ixos_rest_api_reference.md` | Authoritative endpoint catalog |
| `../ixia-inventory-management/references/write-operations.md` | Confirmation tiers for state-changing calls |

## Credential gate

Read-only (GET) requests: no credential check required.
Any script generation or state-changing call: checks `get_credentials_status` (MCP) first. Will not generate a script if the target chassis has no stored credentials.
