"""DevPulse public HTTPS monitoring and incident state."""
import argparse
import concurrent.futures
import datetime as dt
import json
import math
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def timestamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def validate_config(config):
    ids = set()
    monitors = config["monitors"]
    if not 1 <= len(monitors) <= 20:
        raise ValueError("Configure one to twenty endpoints.")
    for monitor in monitors:
        key = monitor["id"]
        url = urllib.parse.urlsplit(monitor["url"])
        if not re.fullmatch(r"[a-z0-9-]{1,40}", key) or key in ids:
            raise ValueError("Monitor IDs must be unique lowercase slugs.")
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
            raise ValueError("Monitors must use public HTTPS URLs without embedded credentials.")
        if not 100 <= monitor["expected_status"] <= 599:
            raise ValueError("Expected status must be a valid HTTP status.")
        ids.add(key)
    if not 1 <= config["failure_threshold"] <= 10:
        raise ValueError("Failure threshold must be between 1 and 10.")
    if not 1 <= config["timeout_seconds"] <= 60:
        raise ValueError("Timeout must be between 1 and 60 seconds.")
    if not 1 <= config["retention_days"] <= 90:
        raise ValueError("Retention must be between 1 and 90 days.")
    return config


def check(monitor, timeout, now):
    started = time.monotonic()
    code = None
    error = None
    request = urllib.request.Request(monitor["url"], headers={"User-Agent": "DevPulse/1.0 uptime monitor"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            code = response.status
    except urllib.error.HTTPError as exc:
        code = exc.code
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        error = type(exc).__name__
    return {
        "checked_at": now,
        "ok": code == monitor["expected_status"] and error is None,
        "status_code": code,
        "latency_ms": round((time.monotonic() - started) * 1000),
        "error": error if error else None if code == monitor["expected_status"] else f"Unexpected HTTP {code}",
    }


def apply_observation(previous, monitor, observation, threshold, cutoff):
    history = previous.get("history", []) + [observation]
    history = [entry for entry in history if entry["checked_at"] >= cutoff]
    failures = 0 if observation["ok"] else previous.get("consecutive_failures", 0) + 1
    incidents = [dict(item) for item in previous.get("incidents", [])]
    active = next((item for item in reversed(incidents) if item["resolved_at"] is None), None)
    if active and observation["ok"]:
        active["resolved_at"] = observation["checked_at"]
    elif active is None and failures >= threshold:
        incidents.append({
            "opened_at": observation["checked_at"],
            "resolved_at": None,
            "reason": observation["error"],
        })
    incidents = [item for item in incidents if item["resolved_at"] is None or item["resolved_at"] >= cutoff]
    latencies = sorted(entry["latency_ms"] for entry in history if entry["ok"])
    uptime = round(100 * sum(entry["ok"] for entry in history) / len(history), 2) if history else None
    status = "up" if observation["ok"] else "down" if failures >= threshold else "degraded"
    return {
        **monitor, "status": status, "consecutive_failures": failures,
        "latest": observation, "history": history, "incidents": incidents,
        "uptime_pct": uptime,
        "p95_ms": latencies[math.ceil(.95 * len(latencies)) - 1] if latencies else None,
    }


def run(config, previous, checker=check, now=None):
    validate_config(config)
    now = now or timestamp()
    cutoff = (dt.datetime.fromisoformat(now) - dt.timedelta(days=config["retention_days"])).isoformat(timespec="seconds")
    previous_by_id = {item["id"]: item for item in previous.get("monitors", [])}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        observations = list(pool.map(lambda monitor: checker(monitor, config["timeout_seconds"], now), config["monitors"]))
    monitors = []
    for monitor, observation in zip(config["monitors"], observations):
        old = previous_by_id.get(monitor["id"], {})
        if old.get("url") != monitor["url"] or old.get("expected_status") != monitor["expected_status"]:
            old = {}
        monitors.append(apply_observation(old, monitor, observation, config["failure_threshold"], cutoff))
    return {"generated_at": now, "retention_days": config["retention_days"], "monitors": monitors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "monitors.json")
    parser.add_argument("--state", type=Path, default=ROOT / "site" / "status.json")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    previous = json.loads(args.state.read_text(encoding="utf-8-sig")) if args.state.exists() else {}
    result = run(config, previous)
    args.state.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.state.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, args.state)
    for monitor in result["monitors"]:
        print(f"{monitor['name']}: {monitor['status']} ({monitor['latest']['latency_ms']} ms)")


if __name__ == "__main__":
    main()
