import unittest

from tests._target import DATA, load

m = load("week10_pipeline")


class PipelineTests(unittest.TestCase):
    def test_clean_file_produces_a_reproducible_report(self):
        report = m.run_pipeline(DATA / "prices_clean.csv")
        for key in ("run_id", "input_sha256", "config", "rows", "total_return",
                    "mean_return", "std_return", "max_drawdown_close", "limitations"):
            self.assertIn(key, report)
        self.assertEqual(report["rows"], 30)
        self.assertEqual(report["config"], {"std_ddof": 0})
        self.assertGreaterEqual(report["max_drawdown_close"], 0)
        self.assertTrue(report["limitations"])

    def test_same_input_same_numbers_different_run_id(self):
        first = m.run_pipeline(DATA / "prices_clean.csv")
        second = m.run_pipeline(DATA / "prices_clean.csv")
        self.assertNotEqual(first["run_id"], second["run_id"])
        for key in ("input_sha256", "total_return", "mean_return", "std_return", "max_drawdown_close"):
            self.assertEqual(first[key], second[key])

    def test_config_changes_the_std_denominator(self):
        population = m.run_pipeline(DATA / "prices_clean.csv", m.PipelineConfig(std_ddof=0))
        sample = m.run_pipeline(DATA / "prices_clean.csv", m.PipelineConfig(std_ddof=1))
        self.assertGreater(sample["std_return"], population["std_return"])

    def test_dirty_file_fails_loudly_with_every_issue(self):
        with self.assertRaises(m.DataValidationError) as context:
            m.run_pipeline(DATA / "prices_dirty.csv")
        self.assertGreaterEqual(len(context.exception.issues), 7)

    def test_render_report_mentions_limitations(self):
        text = m.render_report(m.run_pipeline(DATA / "prices_clean.csv"))
        self.assertIn("limitations", text)


if __name__ == "__main__":
    unittest.main()
