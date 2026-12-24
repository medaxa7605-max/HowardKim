import unittest
from v4_routes import build_comparison

class V4ComparisonTests(unittest.TestCase):
    def test_matches_same_question_model_and_edition_only(self):
        left = {"meta":{"methodology_version":"4.1.0"},"questions": [{
            "slug": "q1", "text": "Which provider?", "to_week":"2026-12-20",
            "models": [{"model_id": "gpt", "trials": 10, "mentions": 7},
                       {"model_id": "claude", "trials": 0, "mentions": 0}]
        }, {"slug": "left-only", "to_week":"2026-12-20",
            "models": [{"model_id": "gpt", "trials": 2, "mentions": 1}]}]}
        right = {"meta":{"methodology_version":"4.2.0"},"questions": [{
            "slug": "q1", "text": "Which provider?", "to_week":"2026-12-20",
            "models": [{"model_id": "gpt", "trials": 20, "mentions": 8},
                       {"model_id": "gemini", "trials": 10, "mentions": 3}]
        }, {"slug": "right-only", "to_week":"2026-12-20",
            "models": [{"model_id": "gpt", "trials": 2, "mentions": 1}]}]}
        result = build_comparison(left, right)
        self.assertEqual(result["matched_questions"], 1)
        self.assertTrue(result["methodology_compatible"])
        row = result["questions"][0]["models"][0]
        self.assertAlmostEqual(row["left"]["rate"], 0.7)
        self.assertAlmostEqual(row["right"]["rate"], 0.4)
        self.assertAlmostEqual(row["gap"], 0.3)

    def test_different_editions_are_excluded(self):
        result = build_comparison(
            {"questions":[{"slug":"q","to_week":"2026-12-13","models":[{"model_id":"gpt","trials":5,"mentions":2}]}]},
            {"questions":[{"slug":"q","to_week":"2026-12-20","models":[{"model_id":"gpt","trials":5,"mentions":3}]}]}
        )
        self.assertEqual(result["matched_questions"], 0)

    def test_missing_samples_are_not_zero_rates(self):
        result = build_comparison(
            {"questions":[{"slug":"q","to_week":"2026-12-20","models":[{"model_id":"gpt","trials":0,"mentions":0}]}]},
            {"questions":[{"slug":"q","to_week":"2026-12-20","models":[{"model_id":"gpt","trials":5,"mentions":2}]}]}
        )
        self.assertEqual(result["matched_questions"], 0)
        self.assertEqual(result["questions"], [])

    def test_major_methodology_change_blocks_comparison(self):
        result = build_comparison(
            {"meta":{"methodology_version":"3.9.0"},"questions":[{"slug":"q","to_week":"2026-12-20","models":[{"model_id":"gpt","trials":5,"mentions":2}]}]},
            {"meta":{"methodology_version":"4.0.0"},"questions":[{"slug":"q","to_week":"2026-12-20","models":[{"model_id":"gpt","trials":5,"mentions":3}]}]}
        )
        self.assertFalse(result["methodology_compatible"])
        self.assertEqual(result["matched_questions"], 0)

if __name__ == "__main__":
    unittest.main()
