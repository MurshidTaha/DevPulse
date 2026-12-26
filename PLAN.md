# DevPulse — Project 2 of 10

An API and website uptime monitoring platform for developers and small teams.

## Locked MVP

- Monitor configurable public HTTPS endpoints and expected HTTP status.
- Run bounded concurrent checks, record HTTP status, latency and timestamps.
- Track uptime, latest status, p95 latency and incident duration.
- Open an incident after two consecutive failures; resolve on recovery.
- Render a responsive public status dashboard with recent uptime and incidents.
- Provide a reusable configuration file, manual checks, scheduled monitoring,
  automated tests, CI and portfolio case study.
- Run locally or via GitHub Actions. Public dashboard hosted on GitHub Pages.

## Architecture and cost

Python standard library monitoring runner; JSON state retained for 14 days;
static HTML, CSS and JavaScript dashboard; GitHub Actions standard Linux runner
every 30 minutes and GitHub Pages. Config changes use a Git commit. Public
monitors and observations are visible in the repository. Credentials are not
needed for the demo. No payment, external database, or always-running hosting.

GitHub schedules are best effort, not a guaranteed SLA. A public repository
can have its scheduled workflows disabled after prolonged inactivity.
The production version could support private teams, persistent database,
real-time checks and configurable notification channels. Those are beyond
the MVP.

## Demo

Monitor Taha's existing portfolio and DocuMind public HTTPS endpoints.
Avoid excessive probing and send only ordinary GET requests. No user-supplied
URL input on the public demo.

## Implementation sequence

1. Monitor configuration and check runner.
2. Health state, incident tracking and metrics.
3. Dashboard and responsive layout.
4. Test success, failure, recovery, latency and retention.
5. Publish the GitHub repository, enable Pages, execute and verify monitoring.
6. Record a real screenshot and portfolio case study.

## Deployment decision

The initial GitHub Pages workflow succeeded, but the inherited custom domain
redirected to a 404 on the existing portfolio host. Use Hugging Face Static
Spaces for the UI, with live state loaded from the public GitHub repository.
GitHub Actions continues running the scheduled checks. Optional GitHub issue
alerts are enabled and tested for incident lifecycle and deduplication.

## Verified release

- Public dashboard renders both real services and their observations.
- Desktop and mobile browser checks passed; initial data showed six
  successful observations across two endpoints.
- GitHub workflow run 51961281375 passed, including alert synchronization.
- Scheduled workflow configured at minute 13 and 43 UTC; initial workflow
  runs were triggered by pushes. GitHub cron runs are best effort.
- Live URL: https://tahagillani-devpulse.static.hf.space/
- Cost: zero. Portfolio documentation and actual screenshot saved.
