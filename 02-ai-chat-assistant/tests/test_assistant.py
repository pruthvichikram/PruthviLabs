import unittest
from assistant import local_reply
class AssistantTests(unittest.TestCase):
    def test_linux_topic(self):
        self.assertIn("Linux", local_reply("Tell me about Linux"))
    def test_fallback(self):
        self.assertIn("basic questions", local_reply("Tell me a joke"))
if __name__ == "__main__":
    unittest.main()
