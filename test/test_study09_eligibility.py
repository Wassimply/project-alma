"""Synthetic edge cases for the future blinded forms. No actual site data."""

import unittest

from research.study09.eligibility import (
    check_register,
    discovery,
    eligible_match,
    productivity,
    quality,
)

T0 = "2026-01-01T00:00:00Z"
T1 = "2026-02-01T00:00:00Z"
T2 = "2026-03-01T00:00:00Z"
T3 = "2026-04-01T00:00:00Z"


class Forms(unittest.TestCase):
    def test_strike_without_pump(self):
        entry = {"planned_limit_m": 40}
        log = {"attempt_status": "completed", "log_ref": "A", "reached_m": 50}
        self.assertEqual(discovery(entry, {**log, "first_strike_m": 40}), 1)
        self.assertIsNone(productivity({}, {"test_status": "untested"}))
        self.assertIsNone(discovery(entry, {**log, "first_strike_m": 41}))
        self.assertIsNone(discovery({}, log))
        self.assertEqual(discovery(entry, {**log, "confirmed_dry_to_m": 40}), 0)
        self.assertIsNone(discovery(entry, {**log, "confirmed_dry_to_m": 30}))
        self.assertIsNone(
            discovery(
                entry, {**log, "attempt_status": "cancelled", "first_strike_m": 3}
            )
        )
        self.assertIsNone(
            discovery(entry, {**log, "confirmed_dry_to_m": 40, "first_strike_m": 5})
        )
        with self.assertRaises(ValueError):
            discovery(entry, {**log, "first_strike_m": 51})

    def test_comparable_pump_duration(self):
        trial = {"min_rate_m3_h": 1, "min_duration_h": 3}
        pump = {
            "record_ref": "B",
            "test_status": "comparable",
            "duration_h": 3,
            "rate_m3_h": 1,
        }
        self.assertEqual(productivity(trial, pump), 1)
        self.assertEqual(productivity(trial, {**pump, "rate_m3_h": 0}), 0)
        self.assertIsNone(productivity(trial, {**pump, "duration_h": 2}))

    def test_quality_one_record_per_well(self):
        trial = {"max_tds_mg_l": 2000, "decision_utc": T0}
        first = {
            "sample_status": "tested",
            "report_ref": "C",
            "tds_method": "lab",
            "tds_mg_l": 2001,
            "collected_utc": T1,
            "assayed_utc": T2,
        }
        later = {**first, "tds_mg_l": 2000, "collected_utc": T2, "assayed_utc": T3}
        self.assertEqual(quality(trial, [later, first], {"lab"}), 0)
        self.assertEqual(quality(trial, [later], {"lab"}), 1)
        self.assertIsNone(
            quality(trial, [{**first, "tds_method": "converted_ec"}], {"lab"})
        )
        self.assertIsNone(quality(trial, [first, {**first, "tds_mg_l": 1999}], {"lab"}))

    def test_no_retries_or_postdecision_inputs(self):
        group = {"trial_key": "A", "choice_group": "g"}
        trial = {**group, "register_locked_utc": T0, "decision_utc": T1}
        rows = [
            {
                **group,
                "site_key": str(i),
                "retry_cluster": str(i),
                "tie_order": str(i),
                "inputs_available_utc": T0,
                "planned_start_utc": T2,
            }
            for i in range(4)
        ]
        check_register(trial, rows)
        for bad in [
            {"site_key": "1"},
            {"retry_cluster": "2"},
            {"inputs_available_utc": T3},
        ]:
            with self.assertRaises(ValueError):
                check_register(trial, rows[:-1] + [{**rows[-1], **bad}])

    def test_sensor_matching(self):
        match = {
            "masked": False,
            "unambiguous": True,
            "offset_m": 15,
            "tolerance_m": 15,
            "measured_utc": T0,
            "decision_utc": T1,
        }
        self.assertTrue(eligible_match(**match))
        for bad in [
            {"masked": True},
            {"unambiguous": False},
            {"measured_utc": T1},
            {"offset_m": 16},
        ]:
            self.assertFalse(eligible_match(**{**match, **bad}))
