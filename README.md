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
which the hosted dashboard reads from the public repository. Scheduled runs are best effort.

## Tests

    python -m pip install pytest
    python -m pytest -q

## Free hosting

GitHub standard runners for a public repository and a Hugging Face Static Space are used.
To deploy your own fork, enable Actions and host the site folder with a
data-status-url attribute on its dashboard script pointing to your public
status.json URL. Use URLs you are authorized to monitor. The public
configuration and status history are visible to anyone; do not include
credentials or private endpoints. Confirmed incidents appear on the dashboard and open deduplicated GitHub
issues when github_issue_alerts is enabled. Recovery closes the corresponding issue.

See PLAN.md for scope and design choices.

## Live demo

https://tahagillani-devpulse.static.hf.space/

![Live dashboard](docs/dashboard.png)

The deployment has been verified in a real browser. See CASE_STUDY.md for
architecture, measured outcomes, and limitations.
