import unittest
from main import AGENTS, chat

class CoreTests(unittest.TestCase):
    def test_agents(self):
        self.assertEqual(len(AGENTS), 6)
    def test_invalid_agent(self):
        with self.assertRaises(ValueError):
            chat('UNKNOWN', 'hello')
    def test_empty_prompt(self):
        with self.assertRaises(ValueError):
            chat('JARVIS', ' ')

if __name__ == '__main__':
    unittest.main()
