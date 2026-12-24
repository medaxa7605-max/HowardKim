import unittest
from stark_v9.agents import AGENTS, get_agent, public_agents, system_message

class AgentRegistryTests(unittest.TestCase):
    def test_registry_has_eighteen_unique_ids(self):
        self.assertEqual(len(AGENTS), 18)
        self.assertEqual(len({a.id for a in AGENTS}), 18)

    def test_known_agent_lookup(self):
        self.assertEqual(get_agent("JARVIS").name, "J.A.R.V.I.S.")
        self.assertEqual(get_agent("DUM-E").name, "DUM-E")

    def test_unknown_agent_rejected(self):
        with self.assertRaises(KeyError):
            get_agent("NOT-AN-AGENT")

    def test_public_registry_does_not_expose_prompts(self):
        records = public_agents()
        self.assertEqual(len(records), 18)
        self.assertNotIn("system_prompt", records[0])

    def test_system_prompt_contains_common_safety_rules(self):
        prompt = system_message(get_agent("ULTRON"))
        self.assertIn("Never claim an action", prompt)
        self.assertIn("defensive", prompt.lower())

if __name__ == "__main__":
    unittest.main()
