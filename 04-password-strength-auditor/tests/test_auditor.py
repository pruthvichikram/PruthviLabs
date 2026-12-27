import unittest
from auditor import audit_password
class AuditorTests(unittest.TestCase):
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            audit_password("")
    def test_long_mixed_password_scores_better(self):
        weak = audit_password("12345678")
        strong = audit_password("Rivers!Orbit9_Mango#Cloud")
        self.assertGreater(strong["score"], weak["score"])
    def test_password_not_returned(self):
        result = audit_password("Sample!Password123")
        self.assertNotIn("password", result)
if __name__ == "__main__":
    unittest.main()
