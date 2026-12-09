# test_threat_detector.py
import csv
import os
import tempfile
import unittest

from threat_detector import ThreatDetector

BLACKLIST = ["192.168.1.105", "10.0.0.66", "172.16.0.99"]
HEADER = ["timestamp", "source_ip", "destination_ip", "port", "severity"]


class TestThreatDetector(unittest.TestCase):

    def setUp(self):
        """Fresh detector before each test."""
        self.detector = ThreatDetector(BLACKLIST)

    def write_csv(self, rows):
        """Write rows to a temporary CSV file and return its path.
        The file is deleted automatically after the test, even if it fails."""
        fd, path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)
            writer.writerows(rows)
        self.addCleanup(os.remove, path)
        return path

    def test_blacklist_lookup(self):
        """Blacklisted IPs are found in the hash table; others are not."""
        self.assertTrue(self.detector.is_blacklisted("192.168.1.105"))
        self.assertFalse(self.detector.is_blacklisted("192.168.1.1"))

    def test_blacklisted_entry_creates_alert(self):
        """A log entry from a blacklisted IP is pushed onto the alert queue."""
        path = self.write_csv([
            ["2026-12-08 12:00:00", "10.0.0.66", "10.0.0.1", "80", "HIGH"],
        ])
        self.detector.process_log(path)

        self.assertEqual(len(self.detector.alerts), 1)
        priority, message = self.detector.alerts.pop()
        self.assertEqual(priority, 2)          # HIGH = 2
        self.assertIn("10.0.0.66", message)

    def test_normal_entry_no_alert(self):
        """A non-blacklisted IP is counted but does not create an alert."""
        path = self.write_csv([
            ["2026-12-08 12:01:00", "192.168.1.20", "10.0.0.1", "443", "LOW"],
        ])
        self.detector.process_log(path)

        self.assertEqual(self.detector.total, 1)
        self.assertEqual(self.detector.blocked, 0)
        self.assertTrue(self.detector.alerts.is_empty())

    def test_critical_alert_comes_first(self):
        """Alerts come out most severe first, regardless of log order."""
        path = self.write_csv([
            ["2026-12-08 12:00:00", "10.0.0.66",   "10.0.0.1", "80", "LOW"],
            ["2026-12-08 12:00:30", "192.168.1.5", "10.0.0.1", "80", "LOW"],   # not blacklisted
            ["2026-12-08 12:01:00", "172.16.0.99", "10.0.0.1", "22", "CRITICAL"],
        ])
        self.detector.process_log(path)

        self.assertEqual(self.detector.total, 3)
        self.assertEqual(self.detector.blocked, 2)

        priority, message = self.detector.alerts.pop()
        self.assertEqual(priority, 1)          # CRITICAL = 1
        self.assertIn("172.16.0.99", message)


if __name__ == "__main__":
    unittest.main()