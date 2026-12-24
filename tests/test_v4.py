import unittest
from v4_routes import build_comparison

class V4ComparisonTests(unittest.TestCase):
    def test_matches_same_question_and_model_only(self):
        left = {"questions": [{
            "slug": "q1", "text": "Which provider?",
            "models": [{"model_id": "gpt", "trials": 10, "mentions": 7},
                       {"model_id": "claude", "trials": 0, "mentions": 0}]
        }, {"slug": "left-only", "models": [{"model_id": "gpt", "trials": 2, "mentions": 1}]}]}
        right = {"questions": [{
            "slug": "q1", "text": "Which provider?",
            "models": [{"model_id": "gpt", "trials": 20, "mentions": 8},
                       {"model_id": "gemini", "trials": 10, "mentions": 3}]
        }, {"slug": "right-only", "models": [{"model_id": "gpt", "trials": 2, "mentions": 1}]}]}
        result = build_comparison(left, right)
        self.assertEqual(result["matched_questions"], 1)
        self.assertEqual(len(result["questions"][0]["models"]), 1)
        row = result["questions"][0]["models"][0]
        self.assertAlmostEqual(row["left"]["rate"], 0.7)
        self.assertAlmostEqual(row["right"]["rate"], 0.4)
        self.assertAlmostEqual(row["gap"], 0.3)

    def test_missing_samples_are_not_zero_rates(self):
        result = build_comparison(
            {"questions": [{"slug":"q", "models":[{"model_id":"gpt","trials":0,"mentions":0}]}]},
            {"questions": [{"slug":"q", "models":[{"model_id":"gpt","trials":5,"mentions":2}]}]}
        )
        self.assertEqual(result["matched_questions"], 0)
        self.assertEqual(result["questions"], [])

if __name__ == "__main__":
    unittest.main()
