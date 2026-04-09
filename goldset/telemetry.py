from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from typing import Any

from .utils import read_jsonl


def _parse_ts(value: str) -> datetime:
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def compute_product_metrics(events_path: Path) -> dict[str, Any]:
    events = read_jsonl(events_path)
    if not events:
        return {}

    active_by_day: dict[str, set[str]] = defaultdict(set)
    suggestions = 0
    accepted = 0
    agent_users: set[str] = set()
    deployments = 0
    failed_deployments = 0
    lead_times: list[float] = []
    recovery_times: list[float] = []
    rework_count = 0

    latest = None
    for event in events:
        ts = _parse_ts(event["timestamp"])
        latest = max(latest, ts) if latest else ts
        user = str(event.get("user_id", "unknown"))
        day = ts.date().isoformat()

        if event.get("type") == "session" and bool(event.get("active", True)):
            active_by_day[day].add(user)

        if event.get("type") == "suggestion":
            suggestions += 1
            if bool(event.get("accepted", False)):
                accepted += 1

        if event.get("type") == "agent" and bool(event.get("used", True)):
            agent_users.add(user)

        if event.get("type") == "deployment":
            deployments += 1
            if bool(event.get("failed", False)):
                failed_deployments += 1
            if "lead_time_seconds" in event:
                lead_times.append(float(event["lead_time_seconds"]))
            elif "commit_timestamp" in event:
                lead_times.append((ts - _parse_ts(event["commit_timestamp"])).total_seconds())
            if "recovery_seconds" in event and event["recovery_seconds"] is not None:
                recovery_times.append(float(event["recovery_seconds"]))
            if bool(event.get("rework", False)):
                rework_count += 1

    dau = {day: len(users) for day, users in sorted(active_by_day.items())}
    wau = None
    if latest:
        start = (latest - timedelta(days=6)).date()
        week_users = set()
        for day, users in active_by_day.items():
            if datetime.fromisoformat(day).date() >= start:
                week_users.update(users)
        wau = len(week_users)

    active_users_total = len(set().union(*active_by_day.values())) if active_by_day else 0
    return {
        "adoption": {
            "daily_active_users": dau,
            "weekly_active_users_latest_7d": wau,
            "active_users_total": active_users_total,
            "acceptance_rate": (accepted / suggestions) if suggestions else None,
            "agent_adoption_rate": (len(agent_users) / active_users_total) if active_users_total else None,
        },
        "delivery": {
            "deployment_frequency_per_day": (deployments / len(dau)) if dau else None,
            "median_change_lead_time_seconds": median(lead_times) if lead_times else None,
            "change_fail_rate": (failed_deployments / deployments) if deployments else None,
            "median_failed_deployment_recovery_seconds": median(recovery_times) if recovery_times else None,
            "deployment_rework_rate": (rework_count / deployments) if deployments else None,
        },
    }

