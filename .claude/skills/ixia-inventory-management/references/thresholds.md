# Thresholds & SLOs

All interpretations of "healthy / degraded / critical" in this skill derive from this table. Defaults are conservative; override for your environment.

## Default thresholds

### CPU utilization (`cpu_pert_usage`)

| Band | Range | Meaning |
|---|---|---|
| 🟢 green | `< 70%` | Normal |
| 🟡 yellow | `70% – 85%` | Elevated — investigate if sustained |
| 🔴 red | `> 85%` | Critical — likely impacting tests |

### Memory (`mem_bytes` free / `mem_bytes_total`)

Computed as `mem_bytes / mem_bytes_total` (the MCP returns `mem_bytes` as free memory).

| Band | Free % | Meaning |
|---|---|---|
| 🟢 green | `> 20%` | Normal |
| 🟡 yellow | `10% – 20%` | Pressure — may impact concurrent test load |
| 🔴 red | `< 10%` | Critical — risk of OOM |

### License expiry

Days until earliest license or maintenance expiry per chassis:

| Band | Days | Meaning |
|---|---|---|
| 🟢 green | `> 90` | Normal |
| 🟡 yellow | `30 – 90` | Begin renewal process |
| 🔴 red | `< 30` or expired | Action required |

### IxOS version

| Version | Status | Action |
|---|---|---|
| `>= 9.30` | 🟢 current | None |
| `9.20.x` | 🟡 supported | Plan upgrade within 12 months |
| `< 9.20` | 🔴 EOL | Upgrade required |

*(Override this table as vendor support matrices evolve.)*

### Sensors

Flag any sensor where the reported state is not one of: `"OK"`, `"Normal"`, `"Nominal"`. Temperature sensors additionally flagged if numeric value exceeds per-card-family limits (maintain in `references/hardware-models.md` once you add that — out of scope for v1).

### Chassis reachability

- MCP returns `"NA"` → retry once after 5 seconds
- Still `"NA"` → mark `🔴 unreachable`, continue fleet operation
- Reachable but `chassisStatus != "Ready"` → mark 🟡 or 🔴 based on the status value (`"Initializing"` = yellow, `"Error"` / `"Unknown"` = red)

## Override mechanism

Place a file named `thresholds.json` in the **same directory as the MCP's `config.json`**. This skill's scripts look for it there automatically. If present, its values **replace** the defaults above (shallow merge at the top level).

### Schema

```json
{
  "cpu": { "green_max": 70, "yellow_max": 85 },
  "memory_free_pct": { "green_min": 20, "yellow_min": 10 },
  "license_expiry_days": { "green_min": 90, "yellow_min": 30 },
  "ixos_version": {
    "current_min": "9.30",
    "supported_min": "9.20",
    "eol_max": "9.19"
  },
  "sensor_ok_states": ["OK", "Normal", "Nominal"],
  "reachability": {
    "retry_count": 1,
    "retry_delay_sec": 5
  }
}
```

### Partial overrides

Only include the keys you want to change — the rest fall back to defaults. Example: override only CPU and license thresholds:

```json
{
  "cpu": { "green_max": 60, "yellow_max": 80 },
  "license_expiry_days": { "green_min": 120, "yellow_min": 60 }
}
```

### Audit trail

When responding to the user, **always state which thresholds were used** if interpretation was applied:

> "Using defaults from `thresholds.md` (no `thresholds.json` override detected)."

or:

> "Using overrides from `/path/to/thresholds.json` (CPU green_max=60)."

This gives engineers a clear paper trail when reports are scrutinized.
