import json
import unittest

from evals.run import ROOT, select_cases


class EvalCaseTests(unittest.TestCase):
    def test_model_selection_keeps_rejections_on_their_configured_provider(self):
        corpus = json.loads((ROOT / "evals/cases.json").read_text())
        mesh_cases = {"generate-original-mesh", "generate-trellis2-high-bbox"}
        rejections = {"generate-high-wrong-provider", "generate-bbox-wrong-provider"}

        for provider, expected in (
            ("triposr", {"generate-original-mesh"} | rejections),
            ("trellis2-mlx", {"generate-trellis2-high-bbox"}),
        ):
            with self.subTest(provider=provider):
                selected = select_cases(corpus, "native", provider, include_model=True)
                cases = [case for case in selected if case["id"] in mesh_cases | rejections]
                self.assertEqual({case["id"] for case in cases}, expected)
                self.assertEqual(len({case["arguments"]["path"] for case in cases}), len(cases))

        with self.assertRaisesRegex(ValueError, "No model evaluation case.*triposg"):
            select_cases(corpus, "native", "triposg", include_model=True)
