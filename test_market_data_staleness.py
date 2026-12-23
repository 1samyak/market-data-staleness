import unittest
from market_data_staleness import audit

class AuditTests(unittest.TestCase):
    def test_fresh(self):
        result = audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': 60, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T09:01:00+00:00'}]})
        self.assertEqual(result["issues"], [])
    def test_stale(self):
        result = audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': 60, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T09:00:00+00:00'}]})
        self.assertEqual(result["issues"][0]["type"], 'stale')
    def test_future(self):
        result = audit({'now': '2026-01-02T09:00:00+00:00', 'max_age_seconds': 60, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T09:01:00+00:00'}]})
        self.assertEqual(result["issues"][0]["type"], 'future_quote')
    def test_missing(self):
        result = audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': 60, 'quotes': [], 'expected_symbols': ['A']})
        self.assertEqual(result["issues"][0]["type"], 'missing')
    def test_override(self):
        result = audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': 60, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T09:00:00+00:00'}], 'symbol_overrides': {'A': 120}})
        self.assertEqual(result["issues"], [])
    def test_latest(self):
        result = audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': 60, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T09:01:00+00:00'}, {'symbol': 'A', 'timestamp': '2026-01-02T09:00:00+00:00'}]})
        self.assertEqual(result["issues"], [])
    def test_negative_limit(self):
        with self.assertRaises((ValueError, KeyError, TypeError)):
            audit({'now': '2026-01-02T09:02:00+00:00', 'max_age_seconds': -1, 'quotes': []})
    def test_offset(self):
        result = audit({'now': '2026-01-02T09:00:00+00:00', 'max_age_seconds': 0, 'quotes': [{'symbol': 'A', 'timestamp': '2026-01-02T14:30:00+05:30'}]})
        self.assertEqual(result["issues"], [])

if __name__ == "__main__":
    unittest.main()
