import unittest
from detector import analyze_url

class DetectorTests(unittest.TestCase):
    def test_https_normal_domain_low(self):
        r = analyze_url("https://example.com")
        self.assertEqual(r.score, 0)
        self.assertEqual(r.verdict, "Low")
    def test_http_and_login_raise_score(self):
        r = analyze_url("http://example.com/login")
        self.assertGreaterEqual(r.score, 13)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            analyze_url("")
if __name__ == "__main__":
    unittest.main()
