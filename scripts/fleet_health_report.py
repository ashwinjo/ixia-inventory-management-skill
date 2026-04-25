#!/usr/bin/env python3
"""
Fleet health aggregator for the ixia-inventory-management-mcp server.

Deterministic, batched, rate-limited fleet sweep. Called by the skill for
fleets >50 chassis, or any time consistent exit codes / structured output
are needed (CI, cron, alerting).

Talks to the FastAPI server's REST endpoints directly (the same endpoints
exposed as MCP tools). By default, assumes the server is at
http://localhost:8888, overridable via --server.

Usage:
    python fleet_health_report.py
    python fleet_health_report.py --server http://ixia-mcp.lab:8888
    python fleet_health_report.py --thresholds /path/to/thresholds.json
    python fleet_health_report.py --format json
    python fleet_health_report.py --alert-on red   # exit 2 if any red
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import logging
import sys
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

import requests


# -------- Defaults (mirror references/thresholds.md) --------

DEFAULT_THRESHOLDS: dict[str, Any] = {
    "cpu": {"green_max": 70, "yellow_max": 85},
    "memory_free_pct": {"green_min": 20, "yellow_min": 10},
    "license_expiry_days": {"green_min": 90, "yellow_min": 30},
    "ixos_version": {
        "current_min": "9.30",
        "supported_min": "9.20",
        "eol_max": "9.19",
    },
    "sensor_ok_states": ["OK", "Normal", "Nominal"],
    "reachability": {"retry_count": 1, "retry_delay_sec": 5},
    "concurrency": {"batch_size": 10, "inter_batch_pause_sec": 0.2},
}


# -------- Data shapes --------

@dataclass
class ChassisHealth:
    ip: str
    serial: str = "NA"
    chassis_type: str = "NA"
    ixos: str = "NA"
    status: str = "NA"
    cpu_pct: float | None = None
    mem_free_pct: float | None = None
    reachable: bool = True
    sensor_anomalies: list[str] = field(default_factory=list)
    band: str = "green"  # green | yellow | red | unreachable
    notes: list[str] = field(default_factory=list)


# -------- Threshold loading (defaults + optional override) --------

def load_thresholds(path: Path | None) -> tuple[dict[str, Any], str]:
    """Return (merged thresholds, audit-trail string)."""
    if path is None or not path.exists():
        return DEFAULT_THRESHOLDS, "defaults (no thresholds.json found)"
    try:
        user = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        logging.warning("Could not read thresholds override %s: %s", path, exc)
        return DEFAULT_THRESHOLDS, f"defaults (override at {path} failed to parse)"
    merged = {**DEFAULT_THRESHOLDS, **user}  # shallow merge; top-level keys replace
    return merged, f"overrides loaded from {path}"


# -------- MCP REST client --------

class IxiaClient:
    """Thin wrapper over the FastAPI endpoints exposed by the MCP server."""

    def __init__(self, base_url: str, timeout: int = 15, retries: int = 1, retry_delay: int = 5):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.retry_delay = retry_delay
        self.session = requests.Session()

    def list_chassis(self) -> list[str]:
        resp = self.session.get(f"{self.base_url}/chassis/list", timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()
        # Tolerate a few plausible response shapes
        if isinstance(data, list):
            return [str(x) for x in data]
        if isinstance(data, dict):
            for key in ("chassis", "ips", "list"):
                if key in data and isinstance(data[key], list):
                    return [str(x) for x in data[key]]
            return list(data.keys())  # {ip: {...}} style
        return []

    def _post_with_retry(self, path: str, ip: str) -> dict[str, Any] | None:
        for attempt in range(self.retries + 1):
            try:
                resp = self.session.post(
                    f"{self.base_url}{path}",
                    json={"ip": ip},
                    timeout=self.timeout,
                )
                if resp.status_code == 200:
                    return resp.json()
            except requests.RequestException as exc:
                logging.debug("Request failed for %s %s: %s", path, ip, exc)
            if attempt < self.retries:
                time.sleep(self.retry_delay)
        return None

    def summary(self, ip: str) -> dict[str, Any] | None:
        return self._post_with_retry("/chassis/summary", ip)

    def sensors(self, ip: str) -> dict[str, Any] | None:
        return self._post_with_retry("/chassis/sensors", ip)

    def performance(self, ip: str) -> dict[str, Any] | None:
        return self._post_with_retry("/chassis/performance", ip)


# -------- Classification --------

def is_na(value: Any) -> bool:
    return value is None or (isinstance(value, str) and value.strip().upper() == "NA")


def classify_cpu(cpu: float | None, thresholds: dict) -> str:
    if cpu is None:
        return "unknown"
    c = thresholds["cpu"]
    if cpu < c["green_max"]:
        return "green"
    if cpu < c["yellow_max"]:
        return "yellow"
    return "red"


def classify_mem(mem_free_pct: float | None, thresholds: dict) -> str:
    if mem_free_pct is None:
        return "unknown"
    m = thresholds["memory_free_pct"]
    if mem_free_pct > m["green_min"]:
        return "green"
    if mem_free_pct > m["yellow_min"]:
        return "yellow"
    return "red"


BAND_RANK = {"green": 0, "yellow": 1, "red": 2, "unreachable": 3}


def worst_band(*bands: str) -> str:
    return max(bands, key=lambda b: BAND_RANK.get(b, 0))


def assess(ip: str, client: IxiaClient, thresholds: dict) -> ChassisHealth:
    health = ChassisHealth(ip=ip)
    summary = client.summary(ip)

    if summary is None or all(is_na(v) for v in summary.values()):
        health.reachable = False
        health.band = "unreachable"
        health.notes.append("unreachable after retry")
        return health

    health.serial = str(summary.get("chassisSerial#", "NA"))
    health.chassis_type = str(summary.get("chassisType", "NA"))
    health.ixos = str(summary.get("IxOS", "NA"))
    health.status = str(summary.get("chassisStatus", "NA"))

    cpu = summary.get("cpu_pert_usage")
    if not is_na(cpu):
        try:
            health.cpu_pct = float(cpu)
        except (TypeError, ValueError):
            pass

    mem_free = summary.get("mem_bytes")
    mem_total = summary.get("mem_bytes_total")
    if not is_na(mem_free) and not is_na(mem_total):
        try:
            total = float(mem_total)
            if total > 0:
                health.mem_free_pct = (float(mem_free) / total) * 100.0
        except (TypeError, ValueError, ZeroDivisionError):
            pass

    # Sensor sweep
    sensors = client.sensors(ip)
    if sensors and isinstance(sensors, (list, dict)):
        ok_states = {s.lower() for s in thresholds["sensor_ok_states"]}
        sensor_items = sensors if isinstance(sensors, list) else sensors.get("sensors", [])
        for s in sensor_items or []:
            if not isinstance(s, dict):
                continue
            state = str(s.get("state") or s.get("status") or "").lower()
            if state and state not in ok_states:
                health.sensor_anomalies.append(
                    f"{s.get('name', 'unknown')}={s.get('state', s.get('status', '?'))}"
                )

    # Band resolution
    status_band = "green"
    if health.status and health.status.lower() == "error":
        status_band = "red"
    elif health.status and health.status.lower() not in ("ready", "ok"):
        status_band = "yellow"
        health.notes.append(f"chassisStatus={health.status}")

    sensor_band = "red" if health.sensor_anomalies else "green"
    if health.sensor_anomalies:
        health.notes.append(f"sensors: {', '.join(health.sensor_anomalies[:3])}")

    health.band = worst_band(
        classify_cpu(health.cpu_pct, thresholds),
        classify_mem(health.mem_free_pct, thresholds),
        status_band,
        sensor_band,
    )
    return health


# -------- Fleet sweep --------

def sweep(client: IxiaClient, thresholds: dict) -> list[ChassisHealth]:
    ips = client.list_chassis()
    batch_size = thresholds["concurrency"]["batch_size"]
    pause = thresholds["concurrency"]["inter_batch_pause_sec"]
    results: list[ChassisHealth] = []

    for i in range(0, len(ips), batch_size):
        batch = ips[i : i + batch_size]
        with cf.ThreadPoolExecutor(max_workers=batch_size) as pool:
            for h in pool.map(lambda ip: assess(ip, client, thresholds), batch):
                results.append(h)
        if i + batch_size < len(ips):
            time.sleep(pause)

    return results


# -------- Output formatters --------

BAND_EMOJI = {"green": "🟢", "yellow": "🟡", "red": "🔴", "unreachable": "⚫"}


def fmt_table(results: list[ChassisHealth], audit: str) -> str:
    counts = {"green": 0, "yellow": 0, "red": 0, "unreachable": 0}
    for r in results:
        counts[r.band] = counts.get(r.band, 0) + 1

    out = [
        f"Fleet: {len(results)} chassis. "
        f"🟢 {counts['green']} · 🟡 {counts['yellow']} · 🔴 {counts['red']} · ⚫ {counts['unreachable']}",
        f"Thresholds source: {audit}",
        "",
    ]

    anomalies = [r for r in results if r.band != "green"]
    if not anomalies:
        out.append("All chassis healthy.")
        return "\n".join(out)

    header = f"{'Band':<6} {'IP':<16} {'Serial':<14} {'Type':<12} {'IxOS':<10} {'CPU':>6} {'MemFree':>8}  Notes"
    out.append(header)
    out.append("-" * len(header))
    for r in anomalies:
        cpu_s = f"{r.cpu_pct:.1f}%" if r.cpu_pct is not None else "NA"
        mem_s = f"{r.mem_free_pct:.1f}%" if r.mem_free_pct is not None else "NA"
        notes = "; ".join(r.notes) or ""
        out.append(
            f"{BAND_EMOJI[r.band]:<6} {r.ip:<16} {r.serial:<14} {r.chassis_type:<12} "
            f"{r.ixos:<10} {cpu_s:>6} {mem_s:>8}  {notes}"
        )
    return "\n".join(out)


def fmt_json(results: list[ChassisHealth], audit: str) -> str:
    payload = {
        "thresholds_source": audit,
        "fleet_size": len(results),
        "counts": {
            band: sum(1 for r in results if r.band == band)
            for band in ("green", "yellow", "red", "unreachable")
        },
        "chassis": [asdict(r) for r in results],
    }
    return json.dumps(payload, indent=2, default=str)


# -------- CLI --------

def main() -> int:
    parser = argparse.ArgumentParser(description="Ixia fleet health aggregator")
    parser.add_argument("--server", default="http://localhost:8888",
                        help="Base URL of the ixia-inventory-management-mcp server")
    parser.add_argument("--thresholds", type=Path,
                        default=Path("thresholds.json"),
                        help="Path to thresholds override JSON (optional)")
    parser.add_argument("--format", choices=("table", "json"), default="table")
    parser.add_argument("--alert-on", choices=("yellow", "red"),
                        help="Exit non-zero if any chassis is at/above this band")
    parser.add_argument("--timeout", type=int, default=15)
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)s %(message)s",
    )

    thresholds, audit = load_thresholds(args.thresholds)
    client = IxiaClient(
        base_url=args.server,
        timeout=args.timeout,
        retries=thresholds["reachability"]["retry_count"],
        retry_delay=thresholds["reachability"]["retry_delay_sec"],
    )

    try:
        results = sweep(client, thresholds)
    except requests.RequestException as exc:
        print(f"ERROR: could not reach MCP server at {args.server}: {exc}", file=sys.stderr)
        return 3

    output = fmt_json(results, audit) if args.format == "json" else fmt_table(results, audit)
    print(output)

    if args.alert_on:
        threshold_rank = BAND_RANK[args.alert_on]
        if any(BAND_RANK.get(r.band, 0) >= threshold_rank for r in results):
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
