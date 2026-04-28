---
name: mcp-server
description: Manage the ixia-inventory-management-mcp Docker server. Usage: /mcp-server setup | health
argument-hint: setup|health
allowed-tools: Bash
---

# ixia-inventory-management-mcp Server Manager

Mode: **$ARGUMENTS**

MCP server root: `/Users/ashwin.joshi/ixia-inventory-management-mcp`
Health endpoint: `http://localhost:8888/health`

---

## Route by argument

If `$ARGUMENTS` is blank or unrecognized, print:
```
Usage: /mcp-server setup | health
  setup   — ensure server is running (build + start if needed)
  health  — verify server is reachable and auth works
```
Then stop.

---

## MODE: setup

Execute these steps in order. Stop and report on first failure.

### Step 1 — Verify Docker is running

```bash
docker info > /dev/null 2>&1
```

If exit code non-zero: `ERROR: Docker daemon not running. Start Docker Desktop and retry.` Stop.

### Step 2 — Check .env has MCP_API_KEY

```bash
grep -q "MCP_API_KEY" /Users/ashwin.joshi/ixia-inventory-management-mcp/.env 2>/dev/null
```

If missing:
```bash
export NEW_KEY=$(openssl rand -hex 32)
echo "MCP_API_KEY=$NEW_KEY" >> /Users/ashwin.joshi/ixia-inventory-management-mcp/.env
echo "Generated new MCP_API_KEY and appended to .env"
```

### Step 3 — Check config.json exists

```bash
ls /Users/ashwin.joshi/ixia-inventory-management-mcp/config.json
```

If missing: `WARNING: config.json not found. Server will start but no chassis are configured. Create config.json with chassis credentials before querying.`
Continue anyway — server still starts.

### Step 4 — Check if container already running and healthy

```bash
curl -s --max-time 3 http://localhost:8888/health
```

If response is `{"status":"ok"}`: report `Server already running and healthy — no action needed.` Skip to Step 6.

### Step 5 — Start / rebuild the server

```bash
cd /Users/ashwin.joshi/ixia-inventory-management-mcp && docker-compose up -d --build 2>&1
```

Then wait up to 30 seconds for the server to become healthy — poll every 3 seconds:
```bash
for i in $(seq 1 10); do
  sleep 3
  STATUS=$(curl -s --max-time 3 http://localhost:8888/health 2>/dev/null)
  echo "Attempt $i: $STATUS"
  if echo "$STATUS" | grep -q "ok"; then break; fi
done
```

If still not healthy after 10 attempts:
```bash
cd /Users/ashwin.joshi/ixia-inventory-management-mcp && docker-compose logs --tail=30 2>&1
```
Report: `Server did not become healthy. Last 30 log lines above.` Stop.

### Step 6 — Verify authenticated access

```bash
source /Users/ashwin.joshi/ixia-inventory-management-mcp/.env
curl -s --max-time 5 -H "Authorization: Bearer $MCP_API_KEY" http://localhost:8888/chassis/list
```

Report the chassis list returned (or error if auth fails).

### Step 7 — Check Claude Code MCP registration

```bash
claude mcp list 2>/dev/null | grep -i ixia
```

If `ixia-inventory` is NOT listed, print the registration command for the user to run:

```
MCP server is up but not registered with Claude Code. Run this once:

  claude mcp add ixia-inventory -- npx mcp-remote@latest http://localhost:8888/mcp --header "Authorization:Bearer $MCP_API_KEY"

Replace $MCP_API_KEY with the value from .env
```

If already registered: `ixia-inventory MCP already registered with Claude Code.`

### Step 8 — Setup summary

Print:
```
=== ixia-inventory-management-mcp SETUP COMPLETE ===
  Container:   running
  Health:      OK (http://localhost:8888/health)
  Auth:        verified
  Chassis:     [list from Step 6]
  MCP client:  [registered | see registration command above]
```

---

## MODE: health

Quick verification — no writes, no restarts. Just check what's alive.

### Check 1 — Container status

```bash
docker ps --filter "name=ixnetwork" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null
```

If no container rows returned: `Container not running. Run /mcp-server setup to start it.`

### Check 2 — Health endpoint

```bash
curl -s --max-time 5 http://localhost:8888/health
```

Report: `🟢 healthy` if `{"status":"ok"}`, else `🔴 unreachable or unhealthy`.

### Check 3 — Authenticated chassis list

```bash
source /Users/ashwin.joshi/ixia-inventory-management-mcp/.env
curl -s --max-time 5 -H "Authorization: Bearer $MCP_API_KEY" http://localhost:8888/chassis/list
```

If 401: `🔴 Auth failed — MCP_API_KEY mismatch between .env and running container.`
If 200: `🟢 Auth OK — N chassis configured.`

### Check 4 — Credential source

```bash
source /Users/ashwin.joshi/ixia-inventory-management-mcp/.env
curl -s --max-time 5 -H "Authorization: Bearer $MCP_API_KEY" http://localhost:8888/credentials/status
```

Report the `source` and `cache_age_seconds` fields.

### Check 5 — Recent container logs (errors only)

```bash
docker-compose -f /Users/ashwin.joshi/ixia-inventory-management-mcp/docker-compose.yml logs --tail=50 2>/dev/null | grep -i '"levelname": "ERROR"' | tail -5
```

If any error lines found: show them. If none: `No recent errors in logs.`

### Health summary

Print a compact status table:

```
=== ixia-inventory-management-mcp HEALTH ===
  Container:        [running / not running]
  HTTP health:      [🟢 OK / 🔴 down]
  Auth:             [🟢 OK / 🔴 failed / ⚪ skipped]
  Chassis count:    [N configured]
  Credential src:   [config.json / external-service]
  Cache age:        [N seconds]
  Recent errors:    [none / N errors — see above]
```

If any check is 🔴: `Run /mcp-server setup to attempt recovery.`
