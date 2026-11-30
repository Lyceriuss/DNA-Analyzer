"""The full imputation panel as a pack in parts (cluster_analysis/updates.py, kind "panel"; scripts/release.py
write_parts and feed --panel): signed feed, part by part download and unpack, resume after a stop, a changed part
refused, the panel found by genome/panel_root.py once installed. A throwaway key in a temporary folder; nothing goes
to the network and the app's own data is untouched."""
import json
import os
import unittest
from unittest import mock

from cluster_analysis import updates
from genome import panel_root
from tests import test_updates as tu

release = tu.release


class PanelPartsTest(unittest.TestCase):
    setUp = tu.UpdatesTest.setUp
    tearDown = tu.UpdatesTest.tearDown

    def make_parts(self, ver, files, limit=40):
        src = os.path.join(self.tmp.name, "panel-src-" + ver)
        pairs = []
        for rel, body in files.items():
            p = os.path.join(src, *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(body)
            pairs.append((p, rel))
        with mock.patch.object(release, "PART_LIMIT", limit):
            return release.write_parts("panel", pairs, ver, self.rel)

    def make_feed(self, parts):
        args = mock.Mock(out=self.rel, app_version="9.9.9", windows=None, linux=None, knowledge=None, imputation=None,
                         references=None, panel=parts, notes="test", base_url=None, key=self.key_path, min_app=None)
        release.feed(args)
        return os.path.join(self.rel, "feed.json")

    FILES = {"bref3/chr1.bref3": b"a" * 30, "bref3/chr2.bref3": b"b" * 30, "bref3/chrX.bref3": b"x" * 30,
             "sites.vcf.gz": b"s" * 20, "pgs_ref/cancer/eur_dosage.npz": b"n" * 10}

    def test_parts_install_and_the_panel_is_found(self):
        parts = self.make_parts("2026-12-01", self.FILES)
        self.assertGreater(len(parts), 1)
        url = self.make_feed(parts)
        offer = updates.fetch_feed(url)["packs"]["panel"]
        self.assertEqual(len(offer["parts"]), len(parts))
        self.assertEqual(offer["unpacked"], sum(len(b) for b in self.FILES.values()))
        self.assertEqual(updates.install("panel", url=url, log=lambda m: None), "2026-12-01")
        target = os.path.join(self.app, *updates.FILE_PACKS["panel"].split("/"))
        for rel, body in self.FILES.items():
            self.assertEqual(open(os.path.join(target, *rel.split("/")), "rb").read(), body)
        self.assertEqual(updates.installed_version("panel"), "2026-12-01")
        self.assertIn("imputation", updates.record()["_stale"])
        self.assertFalse(os.path.exists(os.path.join(self.app, "data", "packs", "panel", "stage")))
        self.assertFalse([n for n in os.listdir(os.path.join(self.app, "data", "packs", "panel")) if n.endswith(".zip")])
        # genome/panel_root.py finds the installed copy
        with mock.patch.object(panel_root, "INSTALLED", target), mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DNA_PANEL_ROOT", None)
            self.assertEqual(panel_root.panel_root(), target)

    def test_a_stopped_install_resumes_after_the_parts_it_has(self):
        parts = self.make_parts("2026-12-01", self.FILES)
        url = self.make_feed(parts)
        real, calls = updates.unpack, []

        def stop_after_first(zpath, kind, stage):
            calls.append(zpath)
            if len(calls) == 2:
                raise KeyboardInterrupt   # the person quits half way
            return real(zpath, kind, stage)
        with mock.patch.object(updates, "unpack", stop_after_first), self.assertRaises(KeyboardInterrupt):
            updates.install("panel", url=url, log=lambda m: None)
        fetched = []
        real_dl = updates.download

        def count(u, dest, sha, progress=None):
            fetched.append(os.path.basename(u))
            return real_dl(u, dest, sha, progress)
        with mock.patch.object(updates, "download", count):
            updates.install("panel", url=url, log=lambda m: None)
        self.assertNotIn(os.path.basename(parts[0]), fetched)   # the first part was not fetched again
        self.assertEqual(updates.installed_version("panel"), "2026-12-01")

    def test_a_changed_part_is_refused_and_nothing_switches(self):
        parts = self.make_parts("2026-12-01", self.FILES)
        url = self.make_feed(parts)
        with open(parts[-1], "ab") as f:
            f.write(b"tampered")
        with self.assertRaises(updates.UpdateError):
            updates.install("panel", url=url, log=lambda m: None)
        self.assertIsNone(updates.installed_version("panel"))

    def test_not_enough_disk_is_said_before_any_download(self):
        url = self.make_feed(self.make_parts("2026-12-01", self.FILES))
        small = mock.Mock(free=10)
        with mock.patch.object(updates.shutil, "disk_usage", return_value=small), self.assertRaises(updates.UpdateError) as e:
            updates.install("panel", url=url, log=lambda m: None)
        self.assertIn("GB free", str(e.exception))

    def test_parts_must_be_one_version_in_order(self):
        a = self.make_parts("2026-12-01", self.FILES)
        b = self.make_parts("2026-12-02", self.FILES)
        with self.assertRaises(SystemExit):
            self.make_feed([a[0], b[1]])


if __name__ == "__main__":
    unittest.main()
