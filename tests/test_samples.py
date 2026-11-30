"""The sample family (cluster_analysis/samples.json, pipeline.samples and add_samples): three public 1000 Genomes
people added in order, the daughter with her parents, all imputed with the family left out of the panel, or lite
without the panel. pipeline.add is replaced, so nothing runs and no data is touched."""
import json
import os
import tempfile
import unittest
from unittest import mock

from cluster_analysis import pipeline


class SamplesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with open(pipeline.SAMPLES, encoding="utf-8") as f:
            self.fam = json.load(f)
        for p in self.fam["people"]:
            open(os.path.join(self.tmp.name, p["file"]), "w").write("# rsid\tchromosome\tposition\tgenotype\n")
        self.patches = [mock.patch.object(pipeline, "SAMPLE_DIR", self.tmp.name)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def test_the_family_is_a_mother_a_father_and_their_daughter(self):
        roles = {p["role"]: p for p in self.fam["people"]}
        self.assertEqual(set(roles), {"mother", "father", "daughter"})
        self.assertEqual(roles["daughter"]["parents"], [roles["mother"]["id"], roles["father"]["id"]])
        self.assertEqual(set(self.fam["exclude"]), {p["sample"] for p in self.fam["people"]})
        for p in self.fam["people"]:   # XX/XY naming, as every profile (CLAUDE.md)
            self.assertTrue(p["id"].startswith("XX_" if p["sex"] == "female" else "XY_"))

    def test_added_in_order_with_the_family_left_out_of_the_panel(self):
        with mock.patch.object(pipeline, "profiles", return_value=[]), \
                mock.patch.object(pipeline, "imputation_problems", return_value=[]), \
                mock.patch.object(pipeline, "add") as add:
            self.assertTrue(pipeline.samples()["available"])
            pipeline.add_samples()
        ids = [c.args[1] for c in add.call_args_list]
        self.assertEqual(ids, [p["id"] for p in self.fam["people"]])
        for c in add.call_args_list:
            self.assertFalse(c.args[3])                                   # with imputation
            self.assertEqual(c.kwargs["exclude"], self.fam["exclude"])
        self.assertEqual(add.call_args_list[-1].args[4], self.fam["people"][-1]["parents"])

    def test_lite_without_the_panel_and_skips_who_is_there(self):
        first = self.fam["people"][0]["id"]
        with mock.patch.object(pipeline, "profiles", return_value=[{"id": first}]), \
                mock.patch.object(pipeline, "imputation_problems", return_value=["no panel"]), \
                mock.patch.object(pipeline, "add") as add:
            pipeline.add_samples()
        self.assertNotIn(first, [c.args[1] for c in add.call_args_list])
        self.assertTrue(all(c.args[3] for c in add.call_args_list))      # lite

    def test_not_offered_without_the_files_or_when_all_are_added(self):
        with mock.patch.object(pipeline, "profiles", return_value=[{"id": p["id"]} for p in self.fam["people"]]):
            self.assertFalse(pipeline.samples()["available"])
        with mock.patch.object(pipeline, "SAMPLE_DIR", os.path.join(self.tmp.name, "missing")), \
                mock.patch.object(pipeline, "profiles", return_value=[]):
            self.assertFalse(pipeline.samples()["available"])
            with self.assertRaises(SystemExit):
                pipeline.add_samples()

    def test_a_run_keeps_its_exclusion_for_a_resume(self):
        src = os.path.join(self.tmp.name, "XX_NA12892.txt")
        with mock.patch.object(pipeline, "Run") as Run, mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DNA_IMPUTE_EXCLUDE", None)
            run = Run.return_value
            run.s = {"state": "failed", "started": "a", "updated": "b", "stages": [], "exclude": ["NA12892"]}
            run.stage.side_effect = RuntimeError("stop here")   # the first stage: far enough to see the environment
            with self.assertRaises(SystemExit):   # the pipeline reports a failed stage as an exit
                pipeline.add(src, "XX_NA12892")
            self.assertEqual(os.environ.get("DNA_IMPUTE_EXCLUDE"), "NA12892")


if __name__ == "__main__":
    unittest.main()
