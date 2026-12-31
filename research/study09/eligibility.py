"""Conservative field evidence rules for the proposed trial, independent of model scores.

These helpers classify adjudicated inputs. They cannot replace original log review.
None of the retrospective pilots is silently promoted to a primary outcome here.
"""

from datetime import datetime, timezone
from math import isfinite


def _number(value):
    if value in (None, ""):
        return None
    number = float(value)
    if not isfinite(number) or number < 0:
        raise ValueError("Expected a finite nonnegative measurement")
    return number


def _utc(text):
    timestamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("Time zone required")
    return timestamp.astimezone(timezone.utc)


def discovery(register, log):
    """1 = confirmed by the planned limit, 0 = documented dry to it, None = unresolved."""
    if log["attempt_status"] not in ("completed", "stopped") or not log.get("log_ref"):
        return None
    if log.get("missing_reason") in {"conflict", "no_log", "cancelled"}:
        return None
    limit = _number(register.get("planned_limit_m"))
    reached = _number(log.get("reached_m"))
    strike = _number(log.get("first_strike_m"))
    dry = _number(log.get("confirmed_dry_to_m"))
    if not limit or reached is None:
        return None
    if any(depth is not None and depth > reached for depth in (strike, dry)):
        raise ValueError("Evidence exceeds the logged drilling depth")
    if strike is not None and dry is not None and strike <= dry:
        return None
    if strike is not None and strike <= limit:
        return 1
    if dry is not None and dry >= limit:
        return 0
    return None


def productivity(trial, pump):
    """An inadequate duration or absent pump test leaves flow unverified."""
    if pump.get("test_status") != "comparable" or not pump.get("record_ref"):
        return None
    rate = _number(pump.get("rate_m3_h"))
    duration = _number(pump.get("duration_h"))
    required = _number(trial.get("min_rate_m3_h"))
    hours = _number(trial.get("min_duration_h"))
    if not required or not hours or not duration or duration < hours or rate is None:
        return None
    return int(rate >= required)


def quality(trial, samples, independent_methods):
    """Use the earliest eligible lab measurement for one well, never an EC conversion."""
    limit = _number(trial.get("max_tds_mg_l"))
    if not limit or not trial.get("decision_utc"):
        return None
    eligible = []
    for row in samples:
        if row.get("sample_status") != "tested" or not row.get("report_ref"):
            continue
        if row.get("tds_method") not in independent_methods or row.get(
            "missing_reason"
        ):
            continue
        if not row.get("collected_utc") or not row.get("assayed_utc"):
            continue
        collected = _utc(row["collected_utc"])
        if not _utc(trial["decision_utc"]) < collected <= _utc(row["assayed_utc"]):
            continue
        value = _number(row.get("tds_mg_l"))
        if value is not None:
            eligible.append((collected, value))
    if not eligible:
        return None
    first = min(date for date, _ in eligible)
    readings = {value for date, value in eligible if date == first}
    return int(readings.pop() <= limit) if len(readings) == 1 else None


def check_register(trial, rows):
    """Fail closed for repeated sites, linked retries and post-decision features."""
    sites, clusters, priorities = set(), set(), set()
    locked, deadline = map(_utc, (trial["register_locked_utc"], trial["decision_utc"]))
    if locked > deadline:
        raise ValueError("Register closed too late")
    for record in rows:
        if any(record[k] != trial[k] for k in ("trial_key", "choice_group")):
            raise ValueError("Wrong trial or choice group")
        for field, seen in (
            ("site_key", sites),
            ("retry_cluster", clusters),
            ("tie_order", priorities),
        ):
            key = record[field]
            if not key or key in seen:
                raise ValueError(f"Resolve missing or duplicate {field} before ranking")
            seen.add(key)
        if (
            not _utc(record["inputs_available_utc"])
            <= deadline
            < _utc(record["planned_start_utc"])
        ):
            raise ValueError("Invalid order of observations, decision and fieldwork")
    if len(sites) < 4:
        raise ValueError("Fewer than four candidates can only be described")


def eligible_match(
    *, masked, unambiguous, offset_m, tolerance_m, measured_utc, decision_utc
):
    """A dated pre-decision sensor reading requires a unique and verifiable link."""
    if masked or not unambiguous or not measured_utc or not decision_utc:
        return False
    offset, tolerance = _number(offset_m), _number(tolerance_m)
    return (
        offset is not None
        and tolerance is not None
        and offset <= tolerance
        and _utc(measured_utc) < _utc(decision_utc)
    )
