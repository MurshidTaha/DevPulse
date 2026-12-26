from monitor import run

CONFIG = {"monitors":[{"id":"example","name":"Example","url":"https://example.com/","expected_status":200}],"failure_threshold":2,"timeout_seconds":5,"retention_days":14}


def observation(ok, latency=100):
    def check(monitor, timeout, now):
        return {"checked_at":now,"ok":ok,"status_code":200 if ok else 503,"latency_ms":latency,"error":None if ok else "Unexpected HTTP 503"}
    return check


def test_failure_threshold_and_recovery():
    state = run(CONFIG, {}, observation(True), "2026-12-26T10:00:00+00:00")
    state = run(CONFIG, state, observation(False), "2026-12-26T10:30:00+00:00")
    assert state["monitors"][0]["status"] == "degraded"
    state = run(CONFIG, state, observation(False), "2026-12-26T11:00:00+00:00")
    assert state["monitors"][0]["status"] == "down"
    assert len(state["monitors"][0]["incidents"]) == 1
    state = run(CONFIG, state, observation(False), "2026-12-26T11:30:00+00:00")
    assert len(state["monitors"][0]["incidents"]) == 1
    state = run(CONFIG, state, observation(True, 500), "2026-12-26T12:00:00+00:00")
    monitor = state["monitors"][0]
    assert monitor["status"] == "up"
    assert monitor["uptime_pct"] == 40
    assert monitor["p95_ms"] == 500
    assert monitor["incidents"][0]["resolved_at"] == "2026-12-26T12:00:00+00:00"


def test_retention_and_config_change():
    state = run(CONFIG, {}, observation(True), "2026-12-01T10:00:00+00:00")
    state = run(CONFIG, state, observation(True), "2026-12-26T10:00:00+00:00")
    assert len(state["monitors"][0]["history"]) == 1
    config = {**CONFIG, "monitors":[{**CONFIG["monitors"][0],"url":"https://example.org/"}]}
    state = run(config, state, observation(False), "2026-12-26T11:00:00+00:00")
    assert len(state["monitors"][0]["history"]) == 1
    assert state["monitors"][0]["uptime_pct"] == 0

def test_alert_planning():
    from alerts import plan_alerts
    monitor = {"id":"example","incidents":[{"resolved_at":None,"opened_at":"now"}]}
    opened, closed = plan_alerts([monitor], [])
    assert len(opened) == 1 and not closed
    issue = {"number":4,"title":"DevPulse incident: example"}
    assert plan_alerts([monitor],[issue]) == ([],[])
    assert plan_alerts([{"id":"example","incidents":[]}],[issue]) == ([],[issue])
