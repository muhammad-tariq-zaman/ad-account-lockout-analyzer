import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from collections import Counter
from main import load_lockouts, ranked, repeat_offenders


def lockout(username, workstation="WS-1", attempts=5):
    from datetime import datetime
    return {"username": username, "time": datetime(2026, 11, 22, 8, 0),
            "workstation": workstation, "attempts": attempts}


class TestAdAccountLockoutAnalyzer(unittest.TestCase):
    def test_repeat_offender_at_threshold(self):
        offenders = repeat_offenders([lockout("ali.ahmed"),
                                      lockout("ali.ahmed"),
                                      lockout("ali.ahmed")])
        self.assertEqual(len(offenders), 1)
        self.assertEqual(offenders[0]["username"], "ali.ahmed")
        self.assertEqual(offenders[0]["count"], 3)
        self.assertEqual(offenders[0]["attempts"], 15)

    def test_two_lockouts_is_not_a_repeat_offender(self):
        self.assertEqual(repeat_offenders([lockout("ali.ahmed"),
                                           lockout("ali.ahmed")]), [])

    def test_offender_workstations_deduplicated_and_sorted(self):
        offenders = repeat_offenders([
            lockout("ali.ahmed", "WS-014"),
            lockout("ali.ahmed", "WS-021"),
            lockout("ali.ahmed", "WS-014")])
        self.assertEqual(offenders[0]["workstations"],
                         ["WS-014", "WS-021"])

    def test_offenders_sorted_by_count_then_name(self):
        offenders = repeat_offenders([
            lockout("sara.khan"), lockout("sara.khan"), lockout("sara.khan"),
            lockout("ali.ahmed"), lockout("ali.ahmed"),
            lockout("ali.ahmed"), lockout("ali.ahmed")])
        self.assertEqual([o["username"] for o in offenders],
                         ["ali.ahmed", "sara.khan"])

    def test_ranked_sorts_by_count_then_name(self):
        self.assertEqual(ranked(Counter({"b": 1, "a": 1, "c": 2})),
                         [("c", 2), ("a", 1), ("b", 1)])

    def test_load_lockouts_reads_sample(self):
        lockouts, skipped = load_lockouts(
            os.path.join(os.path.dirname(__file__), "sample-lockouts.csv"))
        self.assertEqual(len(lockouts), 8)
        self.assertEqual(skipped, 0)
        self.assertEqual(sum(l["attempts"] for l in lockouts), 40)
        offenders = repeat_offenders(lockouts)
        self.assertEqual(len(offenders), 1)
        self.assertEqual(offenders[0]["username"], "ali.ahmed")
        self.assertEqual(offenders[0]["attempts"], 15)

    def test_invalid_rows_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("username,lockout_time,workstation,failed_attempts\n"
                    "a,not-a-date,WS-1,5\n"
                    "b,2026-11-22 08:00,WS-1,soon\n"
                    "c,2026-11-22 08:00,WS-1,5\n")
            path = f.name
        lockouts, skipped = load_lockouts(path)
        self.assertEqual(len(lockouts), 1)
        self.assertEqual(skipped, 2)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
