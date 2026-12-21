"""Updates (cluster_analysis/updates.py, scripts/release.py): a feed signed with a throwaway key in a temporary
folder, then install, switch and roll back a files pack. Nothing goes to the network and the app's own data is untouched."""
import base64
import importlib.util
import json
import os
import tempfile
import unittest
import zipfile
from unittest import mock

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from cluster_analysis import updates, version

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("release", os.path.join(ROOT, "scripts", "release.py"))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class UpdatesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.app = os.path.join(t, "app")
        self.rel = os.path.join(t, "release")
        os.makedirs(self.rel)
        self.target = os.path.join(self.app, "data", "reference", "imputation", "pack")
        os.makedirs(self.target)
        for n, body in (("chr1.bref3", b"old one"), ("sites.vcf.gz", b"old sites")):
            open(os.path.join(self.target, n), "wb").write(body)
        self.key = Ed25519PrivateKey.generate()
        self.key_path = os.path.join(t, "key.pem")
        open(self.key_path, "wb").write(self.key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                               serialization.NoEncryption()))
        self.pub = os.path.join(t, "update_key.pub")
        open(self.pub, "wb").write(self.key.public_key().public_bytes(serialization.Encoding.PEM,
                                                                      serialization.PublicFormat.SubjectPublicKeyInfo))
        packs = os.path.join(self.app, "data", "packs")
        self.patches = [mock.patch.object(updates, "ROOT", self.app), mock.patch.object(updates, "PACKS", packs),
                        mock.patch.object(updates, "RECORD", os.path.join(packs, "installed.json")),
                        mock.patch.object(updates, "PUBLIC_KEY", self.pub)]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def make_pack(self, ver, files):
        src = os.path.join(self.tmp.name, "src-" + ver)
        os.makedirs(src)
        pairs = []
        for n, body in files.items():
            open(os.path.join(src, n), "wb").write(body)
            pairs.append((os.path.join(src, n), n))
        return release.write_pack("imputation", pairs, ver, self.rel)

    def make_feed(self, zpath, min_app=None):
        args = mock.Mock(out=self.rel, app_version="9.9.9", windows=None, linux=None, knowledge=None, imputation=zpath,
                         references=None, panel=None, notes="test", base_url=None, key=self.key_path, min_app=min_app)
        release.feed(args)
        return os.path.join(self.rel, "feed.json")

    def test_signed_feed_checks_and_a_changed_one_does_not(self):
        url = self.make_feed(self.make_pack("2026-12-01", {"chr1.bref3": b"new one"}))
        feed = updates.fetch_feed(url)
        self.assertEqual(feed["packs"]["imputation"]["version"], "2026-12-01")
        body = open(url, "rb").read().replace(b"2026-12-01", b"2026-12-02")
        with self.assertRaises(updates.UpdateError):
            updates.verify(body, open(url + ".sig").read())
        other = Ed25519PrivateKey.generate()   # signed, but not with our key
        with self.assertRaises(updates.UpdateError):
            updates.verify(open(url, "rb").read(), base64.b64encode(other.sign(open(url, "rb").read())).decode())
        sums = open(os.path.join(self.rel, "SHA256SUMS.txt")).read()
        self.assertIn("imputation-2026-12-01.zip", sums)

    def test_install_switches_and_rollback_restores(self):
        url = self.make_feed(self.make_pack("2026-12-01", {"chr1.bref3": b"new one", "chr2.bref3": b"added"}))
        st = updates.status(updates.fetch_feed(url))["kinds"]["imputation"]
        self.assertTrue(st["newer"] and st["fits"])
        updates.install("imputation", url=url, log=lambda *a: None)
        read = lambda n: open(os.path.join(self.target, n), "rb").read()
        self.assertEqual((read("chr1.bref3"), read("chr2.bref3"), read("sites.vcf.gz")), (b"new one", b"added", b"old sites"))
        self.assertEqual(updates.installed_version("imputation"), "2026-12-01")
        self.assertEqual(set(updates.record()["_stale"]), {"imputation", "analysis"})
        self.assertFalse(updates.status(updates.fetch_feed(url))["kinds"]["imputation"]["newer"])
        updates.rollback("imputation", log=lambda *a: None)
        self.assertEqual(read("chr1.bref3"), b"old one")
        self.assertFalse(os.path.exists(os.path.join(self.target, "chr2.bref3")))
        self.assertFalse(os.path.exists(os.path.join(self.target, "pack.json")))
        updates.recomputed()
        self.assertNotIn("_stale", updates.record())

    def test_an_installer_that_put_its_own_pack_back_wins(self):
        url = self.make_feed(self.make_pack("2026-12-01", {"chr1.bref3": b"new one"}))
        updates.install("imputation", url=url, log=lambda *a: None)
        with open(os.path.join(self.target, "pack.json"), "w") as f:     # what an app installer does
            json.dump({"kind": "imputation", "version": "2026-11-30", "files": {}}, f)
        self.assertEqual(updates.installed_version("imputation"), "2026-11-30")
        self.assertIsNone(updates.status()["kinds"]["imputation"]["previous"])
        with self.assertRaises(updates.UpdateError):
            updates.rollback("imputation", log=lambda *a: None)

    def test_a_changed_download_or_member_is_refused_and_nothing_moves(self):
        z = self.make_pack("2026-12-01", {"chr1.bref3": b"new one"})
        url = self.make_feed(z)
        with zipfile.ZipFile(z, "a") as zf:          # the zip changes after the feed was signed
            zf.writestr("extra.txt", "x")
        with self.assertRaises(updates.UpdateError):
            updates.install("imputation", url=url, log=lambda *a: None)
        self.assertEqual(open(os.path.join(self.target, "chr1.bref3"), "rb").read(), b"old one")
        bad = os.path.join(self.tmp.name, "bad.zip")   # a member that disagrees with its own pack.json
        with zipfile.ZipFile(bad, "w") as zf:
            zf.writestr("pack.json", json.dumps({"kind": "imputation", "version": "x", "files": {"a": "0" * 64}}))
            zf.writestr("a", "not that")
        with self.assertRaises(updates.UpdateError):
            updates.unpack(bad, "imputation", os.path.join(self.tmp.name, "stage"))

    def test_paths_outside_the_folder_are_refused(self):
        for name in ("../evil", "/abs", "C:/x", "a/../../b", ""):
            with self.assertRaises(updates.UpdateError, msg=name):
                updates._safe(name)
        self.assertEqual(updates._safe("sub/ok.txt"), "sub/ok.txt")

    def test_a_pack_for_a_newer_app_waits(self):
        url = self.make_feed(self.make_pack("2026-12-01", {"chr1.bref3": b"n"}), min_app="99.0.0")
        self.assertFalse(updates.status(updates.fetch_feed(url))["kinds"]["imputation"]["fits"])
        with self.assertRaises(updates.UpdateError):
            updates.install("imputation", url=url, log=lambda *a: None)

    def test_no_feed_no_request(self):
        with mock.patch.dict(os.environ, {"DNA_UPDATE_URL": ""}):
            self.assertIsNone(updates.fetch_feed())
        self.assertEqual(updates.installed_version("app"), version.VERSION)

    def test_server_runs_one_known_action_at_a_time(self):
        from cluster_analysis.explorer import server
        with mock.patch.object(server, "busy", lambda: None):
            for bad in (("bogus", None), ("install", "nothing")):
                with self.assertRaises(ValueError):
                    server.Updates.start(*bad)
            with mock.patch.dict(server.Updates.job, {"state": "running"}):
                with self.assertRaises(ValueError):
                    server.Updates.start("check")
        with mock.patch.object(server, "busy", lambda: "XY"):
            with self.assertRaises(ValueError):       # never while a person is being added
                server.Updates.start("recompute")
        self.assertIn("kinds", server.Updates.status())

    def test_recompute_reimputes_only_after_a_new_imputation_pack(self):
        people = [{"id": "A", "dna": "a.csv"}, {"id": "B", "dna": "b.csv", "lite": True}]
        with mock.patch("cluster_analysis.profiles.load", lambda: people):
            first = [c[2] for c in updates.recompute_commands(["imputation", "analysis"])]
            self.assertEqual(first, ["genome.impute", "cluster_analysis.profiles", "cluster_analysis.pipeline"])
            self.assertEqual([c[2] for c in updates.recompute_commands(["analysis"])], ["cluster_analysis.profiles", "cluster_analysis.pipeline"])
            self.assertEqual(updates.recompute_commands([]), [])

    def test_the_header_reads_the_app_from_the_signed_feed(self):
        exe = os.path.join(self.tmp.name, "DNA-Analyzer-9.9.9-setup.exe")
        with open(exe, "wb") as f:
            f.write(b"installer")
        args = mock.Mock(out=self.rel, app_version="9.9.9", windows=exe, linux=exe, knowledge=None, imputation=None,
                         references=None, panel=None, notes="n", base_url=None, key=self.key_path, min_app=None)
        release.feed(args)
        up = version.check(os.path.join(self.rel, "feed.json"))
        self.assertEqual((up["latest"], up["newer"]), ("9.9.9", True))
        self.assertTrue(up["url"].endswith("DNA-Analyzer-9.9.9-setup.exe"))
        self.assertEqual(up["sha256"], updates.sha256(exe))

    def test_keygen_refuses_the_repository(self):
        with self.assertRaises(SystemExit):
            release.keygen(mock.Mock(key=os.path.join(ROOT, "key.pem")))


    # --- automatic updates (the user, 2026-12-21) ---

    def app_feed(self, ver="9.9.9", body=b"installer"):
        exe = os.path.join(self.rel, f"DNA-Analyzer-{ver}-setup.exe")
        with open(exe, "wb") as f:
            f.write(body)
        args = mock.Mock(out=self.rel, app_version=ver, windows=exe, linux=None, knowledge=None, imputation=None,
                         references=None, panel=None, notes="n", base_url=None, app_base_url=self.rel, key=self.key_path,
                         min_app=None)
        release.feed(args)
        return os.path.join(self.rel, "feed.json"), exe

    def test_the_plan_takes_newer_packs_that_fit_and_the_panel_only_where_installed(self):
        url = self.make_feed(self.make_pack("2026-12-01", {"chr1.bref3": b"new"}))
        feed = updates.fetch_feed(url)
        self.assertEqual(updates.auto_plan(feed), ["imputation"])
        feed["packs"]["panel"] = {"version": "2026-12-01", "parts": []}
        self.assertEqual(updates.auto_plan(feed), ["imputation"])          # no panel here: not downloaded
        with mock.patch.object(updates, "installed_version", lambda k: "2026-11-30" if k == "panel" else None):
            self.assertIn("panel", updates.auto_plan(feed))
        waits = updates.fetch_feed(self.make_feed(self.make_pack("2026-12-02", {"chr1.bref3": b"n"}), min_app="99.0.0"))
        self.assertEqual(updates.auto_plan(waits), [])
        with mock.patch.dict(os.environ, {"DNA_UPDATE_URL": url, "DNA_AUTO_UPDATE": "0"}):
            self.assertFalse(updates.auto_enabled())
        with mock.patch.dict(os.environ, {"DNA_UPDATE_URL": url, "DNA_AUTO_UPDATE": ""}):
            self.assertTrue(updates.auto_enabled())

    def test_the_installer_is_downloaded_checked_and_only_on_windows(self):
        url, exe = self.app_feed()
        feed = updates.fetch_feed(url)
        with mock.patch.object(updates, "WINDOWS", False):
            self.assertIsNone(updates.app_offer(feed))
        with mock.patch.object(updates, "WINDOWS", True):
            path = updates.fetch_installer(feed, url=url, log=lambda *a: None)
            self.assertEqual(open(path, "rb").read(), b"installer")
            self.assertEqual(updates.ready_installer(feed), path)
            with open(path, "ab") as f:                                     # changed on disk since
                f.write(b"!")
            self.assertIsNone(updates.ready_installer(feed))
            with mock.patch.object(version, "VERSION", "9.9.9"):            # this app is that version already
                self.assertIsNone(updates.app_offer(feed))

    def test_the_installer_starts_detached_and_its_outcome_is_read_at_the_next_start(self):
        os.makedirs(updates.app_dir())
        exe = os.path.join(updates.app_dir(), "DNA-Analyzer-9.9.9-setup.exe")
        open(exe, "wb").write(b"x")
        with mock.patch("subprocess.Popen") as popen:
            updates.run_installer(exe, "9.9.9", os.path.join(self.app, "data", "logs"))
        cmd = popen.call_args[0][0]
        self.assertEqual(cmd[:4], ["cmd", "/c", "start", ""])               # not a child of the server's tree
        self.assertIn("/VERYSILENT", cmd)
        self.assertEqual(updates.failed_installs("9.9.9"), 1)
        out = updates.after_install()                                       # the app came back as the old version
        self.assertEqual((out["version"], out["ok"]), ("9.9.9", False))
        self.assertTrue(os.path.exists(exe))
        self.assertIsNone(updates.after_install())                          # the marker is read once
        with mock.patch("subprocess.Popen"):
            updates.run_installer(exe, "9.9.9", os.path.join(self.app, "data", "logs"))
        self.assertEqual(updates.failed_installs("9.9.9"), 2)
        with mock.patch.object(version, "VERSION", "9.9.9"):
            self.assertTrue(updates.after_install()["ok"])
        self.assertFalse(os.path.exists(exe))                               # done: the 1.9 GB file goes
        self.assertEqual(updates.failed_installs("9.9.9"), 0)

    def test_a_round_installs_recomputes_then_fetches_the_app_and_waits_while_working(self):
        from cluster_analysis.explorer import server
        A = server.AutoUpdate
        calls = []

        def start(what, kind=None, wait=False):
            calls.append((what, kind))
            if what == "install":
                updates._save_record({**updates.record(), "_stale": ["analysis"]})
            if what == "recompute":
                updates.recomputed()
            return True
        offer = {"version": "9.9.9", "url": "x", "sha256": "0"}
        with mock.patch.object(server.Updates, "refresh", lambda: None), \
                mock.patch.object(server.Updates, "feed", {"packs": {}}), mock.patch.object(server.Updates, "start", start), \
                mock.patch.object(updates, "auto_plan", lambda feed: ["references"]), \
                mock.patch.object(updates, "app_offer", lambda feed: offer), \
                mock.patch.object(updates, "ready_installer", lambda feed: None), \
                mock.patch.dict(A.state, {"installer": None}):
            with mock.patch.object(server.Lifetime, "working", lambda: True):
                self.assertEqual(A.tick(), A.RETRY)
                self.assertEqual(calls, [])
            with mock.patch.object(server.Lifetime, "working", lambda: False):
                self.assertEqual(A.tick(), A.EVERY)
            self.assertEqual(calls, [("install", "references"), ("recompute", None), ("download app", None)])
            self.assertEqual(A.state["installer"], "9.9.9")
            calls.clear()
            with mock.patch.object(server.Lifetime, "working", lambda: False), \
                    mock.patch.object(updates, "failed_installs", lambda v: 2):  # failed twice: not fetched again
                A.tick()
            self.assertNotIn(("download app", None), calls)

if __name__ == "__main__":
    unittest.main()
