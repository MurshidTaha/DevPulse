# DevPulse

Open-source uptime monitoring and public service status dashboard.

## Run locally

    python monitor.py
    python -m http.server 8080 --directory site

Open http://localhost:8080. Edit monitors.json to configure public HTTPS
endpoints and expected status, failure threshold, request timeout and retention.

## How it works

The runner probes up to five endpoints concurrently, records HTTP status and
latency, keeps a bounded history and opens incidents after consecutive failures.
A successful probe closes the active incident. Uptime represents the fraction
of retained successful checks, and p95 uses successful response latencies.
The browser reads the generated status.json. The GitHub Actions workflow
runs at minute 13 and 43 of every hour, persists the state in the repository,
and deploys a GitHub Pages site. Scheduled runs are best effort.

## Tests

    python -m pip install pytest
    python -m pytest -q

## Free hosting

GitHub standard runners for a public repository and GitHub Pages are used.
To deploy your own fork, enable GitHub Pages from GitHub Actions and enable
Actions in the fork. Use URLs you are authorized to monitor. The public
configuration and status history are visible to anyone; do not include
credentials or private endpoints. Alerts are represented as incidents
in the dashboard. Notification integrations are a future extension.

See PLAN.md for scope and design choices.
