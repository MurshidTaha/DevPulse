"""Optional GitHub issue alerts for confirmed outages."""
import argparse
import json
import subprocess
from pathlib import Path

LABEL = "devpulse-incident"


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def plan_alerts(monitors, open_issues):
    active = {}
    for monitor in monitors:
        incident = next((item for item in monitor["incidents"] if item["resolved_at"] is None), None)
        if incident:
            active[f"DevPulse incident: {monitor['id']}"] = (monitor, incident)
    existing = {item["title"]: item for item in open_issues if item["title"].startswith("DevPulse incident: ")}
    opened = [(title, *entry) for title, entry in active.items() if title not in existing]
    closed = [item for title,item in existing.items() if title not in active]
    return opened, closed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--config", type=Path, default=Path("monitors.json"))
    parser.add_argument("--state", type=Path, default=Path("site/status.json"))
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    if not config.get("github_issue_alerts", False):
        print("GitHub issue alerts disabled.")
        return
    state = json.loads(args.state.read_text(encoding="utf-8-sig"))
    gh("label", "create", LABEL, "--repo", args.repo, "--color", "d73a4a", "--description", "DevPulse confirmed outage", "--force")
    issues = json.loads(gh("issue", "list", "--repo", args.repo, "--state", "open", "--label", LABEL, "--limit", "100", "--json", "number,title"))
    opened, closed = plan_alerts(state["monitors"], issues)
    for title, monitor, incident in opened:
        body = f"**{monitor['name']}**\n\nConfirmed outage: {incident['opened_at']}\n\nReason: {incident['reason']}\n\nMonitor: {monitor['url']}\n\nDevPulse will close this issue after recovery."
        gh("issue", "create", "--repo", args.repo, "--title", title, "--body", body, "--label", LABEL)
    for issue in closed:
        gh("issue", "close", str(issue["number"]), "--repo", args.repo, "--comment", "DevPulse no longer reports this incident as active.")
    print(f"Created {len(opened)} and closed {len(closed)} incident alerts.")


if __name__ == "__main__":
    main()
