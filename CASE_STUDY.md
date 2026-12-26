# DevPulse — Portfolio case study

**Live:** https://tahagillani-devpulse.static.hf.space/
**Source:** https://github.com/MurshidTaha/DevPulse

## Problem and solution

Developers need a simple way to see service health and identify confirmed
outages without constantly checking individual endpoints. DevPulse performs
periodic HTTPS probes, tracks latency and availability, confirms incidents
after consecutive failures, and provides a public status dashboard.

## Engineering

- Python standard-library HTTP client with concurrent checks and bounded
  timeouts. Config validation prevents malformed monitors.
- Persisted rolling observation history, p95 latency, threshold-based
  incident detection and recovery transitions.
- Deduplicated GitHub issue alerts open for confirmed failures and close
  when incidents resolve.
- GitHub Actions runs checks on a 30-minute schedule and persists state.
- Hugging Face Static Space serves a responsive dashboard that reads public
  observations from the repository. No paid hosting or database needed.

## Verification

Three automated tests pass for incident lifecycle, retention, configuration
changes and alert deduplication. GitHub Actions completed successfully and
generated real observations for tahagillani.me and DocuMind. Both endpoints
were operational in the initial six recorded checks. Browser verification
confirmed the public dashboard displayed both services, and a 390px mobile
viewport passed without horizontal overflow. Actual incident notification
behavior has been tested through the alert planner; no real outage has
occurred during the verified monitoring window.

![Live status dashboard](docs/dashboard.png)

The 100% figure shown is the observed success fraction of the initial
checks, not a long-term service availability guarantee.

## Trade-offs

The schedule is best effort and may be delayed. Public monitor configuration
and observations are visible to anyone. GitHub can disable inactive scheduled
workflows. The static dashboard avoids an always-running backend and paid
hosting, but private team accounts, high-frequency checks, persistent
databases, and additional alert channels are future extensions.
