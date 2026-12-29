# DevPulse

Developer-owned GitHub and service monitoring dashboard by Muhammad Taha.

## GitHub workspace

Connect any public GitHub username, select one of its repositories, and monitor workflow runs, CI success, commits, pull requests and open work. For private repositories, provide a fine-grained read-only personal access token with selected repository access and read permissions for metadata, Actions, contents, pull requests and issues. The token lives only in memory, is sent directly to GitHub's REST API, and disappears on disconnect or reload. Public unauthenticated GitHub requests have rate limits; use an appropriately scoped token if necessary. No server account or subscription is required.

The workspace does not load the developer's own repository by default. Refresh on demand or enable 60-second polling while the page is open. Only the selected repository is queried for its activity. Restricted endpoints show an unavailable state without hiding the remaining data.

## Service monitoring

Run `python monitor.py`, then `python -m http.server 8080 --directory site` for your own monitor feed. Edit `monitors.json` to configure public HTTPS endpoints, expected status, failures and retention. The Service status tab accepts any compatible public HTTPS `status.json` URL. The example feed is optional. GitHub Actions checks every 30 minutes on a best-effort schedule and records confirmed outages/recoveries. Use your own fork for your own scheduled monitors. Do not put credentials or private endpoints in public monitor configurations.

## Verification

Run `python -m pytest -q` and `node --test tests/github.test.mjs` (Node.js 22+). Browser test: `python browser_smoke.py` (Playwright and Chrome). The optional `DEVPULSE_LIVE_TEST=1` uses the already-authenticated local GitHub CLI session in the local browser. Three Python monitoring tests, two API contract tests, a real authenticated GitHub browser connection, independent synthetic public/private account connections and responsive checks passed. The shared public test environment hit GitHub's unauthenticated rate limit; the interface correctly displays a retry/authentication message.

## Live deployment

https://tahagillani-devpulse.static.hf.space/

![GitHub workspace on an authorized public repository](docs/github-workspace.png)
