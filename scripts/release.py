"""Makes a release's data packs and its signed update feed (cluster_analysis/updates.py, docs/architecture/updates.md).

    python scripts/release.py keygen                      # once: the signing key (off the repo) + update_key.pub
    python scripts/release.py pack imputation [--version V] [--out DIR]
    python scripts/release.py pack references [--version V] [--out DIR]
    python scripts/release.py feed --out DIR --app-version 0.1.16 [--windows F] [--linux F]
                                   [--knowledge F] [--imputation F] [--references F] [--notes TEXT] [--base-url URL]

The private key is read from DNA_SIGNING_KEY (default D:/DNA-Analyzer-keys/update_key.pem) and never written inside
the repository; keygen refuses to put it there. A pack version defaults to today's date. The feed lists each file by
its name (relative to the feed, so feed.json, feed.json.sig and the files go into one GitHub release) or under
--base-url, with its size and sha256; feed.json.sig is the base64 Ed25519 signature over feed.json's bytes.
Packs and feed are written to --out (default D:/DNA-Analyzer-build/release/<app version>).
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from cluster_analysis import updates, version  # noqa: E402

KEY = os.environ.get("DNA_SIGNING_KEY", r"D:\DNA-Analyzer-keys\update_key.pem")
STORED = (".gz", ".zip", ".jar", ".npz", ".bgz")   # compressed already (bref3 is not: it deflates to a third)
REF_SKIP = ("grch37", "GRCh37", "imputation/panel", "imputation/pack", "imputation/sites", "pack.json")


def out_dir(a):
    d = a.out or os.path.join(r"D:\DNA-Analyzer-build\release", version.VERSION)
    os.makedirs(d, exist_ok=True)
    return d


def keygen(a):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    path = os.path.abspath(a.key or KEY)
    if os.path.normcase(path).startswith(os.path.normcase(ROOT)):
        sys.exit("The private key must live outside the repository (it is public).")
    if os.path.exists(path):
        sys.exit(f"{path} exists; delete it first if you really mean to replace the key (old feeds stop verifying).")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    k = Ed25519PrivateKey.generate()
    with open(path, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    with open(updates.PUBLIC_KEY, "wb") as f:
        f.write(k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    print(f"private key: {path} (keep it, back it up, never commit it)\npublic key: {updates.PUBLIC_KEY} (commit it)")


def sign(body, key_path=None):
    from cryptography.hazmat.primitives import serialization
    with open(key_path or KEY, "rb") as f:
        k = serialization.load_pem_private_key(f.read(), password=None)
    return base64.b64encode(k.sign(body)).decode("ascii")


def write_pack(kind, files, ver, dest, extra=None):
    """files: [(path on disk, path in the pack)] -> <dest>/<kind>-<ver>.zip with pack.json."""
    man = {"format": updates.FORMAT, "kind": kind, "version": ver, "built": datetime.date.today().isoformat(),
           **(extra or {}), "files": {}}
    for src, rel in files:
        man["files"][rel] = updates.sha256(src)
    zpath = os.path.join(dest, f"{kind}-{ver}.zip")
    with zipfile.ZipFile(zpath + ".part", "w", allowZip64=True) as z:
        z.writestr("pack.json", json.dumps(man, indent=1))
        for src, rel in files:
            z.write(src, rel, zipfile.ZIP_STORED if src.endswith(STORED) else zipfile.ZIP_DEFLATED)
    os.replace(zpath + ".part", zpath)
    size = os.path.getsize(zpath)
    print(f"{zpath}: {len(files)} files, {size / 1e6:,.0f} MB")
    return zpath


def pack_files(kind):
    root = os.path.join(ROOT, *updates.FILE_PACKS[kind].split("/"))
    if kind == "imputation":
        names = sorted(n for n in os.listdir(root) if n.endswith(".bref3") or n == "sites.vcf.gz")
        return [(os.path.join(root, n), n) for n in names], {}
    from genome import references
    out = []
    for e in references.entries():
        if e["tier"] not in ("impute", "analyse"):
            continue
        for f in references.files(e):
            f = os.path.abspath(f)
            if not os.path.normcase(f).startswith(os.path.normcase(root + os.sep)):
                continue   # the panel and Ensembl live outside data/reference (developer machines only)
            rel = os.path.relpath(f, root).replace(os.sep, "/")
            if not any(s in rel for s in REF_SKIP) and not rel.endswith(".lock.json"):
                out.append((f, rel))
    return sorted(set(out), key=lambda x: x[1]), {}


def pack(a):
    files, extra = pack_files(a.kind)
    if not files:
        sys.exit(f"no {a.kind} files found")
    write_pack(a.kind, files, a.version or datetime.date.today().isoformat(), out_dir(a), extra)


def entry(path, base):
    name = os.path.basename(path)
    return {"url": (base.rstrip("/") + "/" + name) if base else name, "size": os.path.getsize(path), "sha256": updates.sha256(path)}


def pack_version(path):
    with zipfile.ZipFile(path) as z:
        if "pack.json" in z.namelist():
            return json.loads(z.read("pack.json"))["version"]
        return json.loads(z.read("knowledge.json"))["version"]


def feed(a):
    d = out_dir(a)
    f = {"format": updates.FORMAT, "published": datetime.datetime.now().isoformat(timespec="seconds"),
         "app": {"version": a.app_version, "notes": a.notes or "", "min_app": None, **{
             plat: entry(p, a.base_url) for plat, p in (("windows", a.windows), ("linux", a.linux)) if p}},
         "packs": {}}
    for kind in ("knowledge", "imputation", "references"):
        p = getattr(a, kind)
        if p:
            f["packs"][kind] = {"version": pack_version(p), "min_app": a.min_app, "notes": a.notes or "", **entry(p, a.base_url)}
    body = json.dumps(f, indent=1).encode("utf-8")
    with open(os.path.join(d, "feed.json"), "wb") as w:
        w.write(body)
    with open(os.path.join(d, "feed.json.sig"), "w", encoding="ascii") as w:
        w.write(sign(body, a.key))
    with open(os.path.join(d, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as w:
        for p in [x for x in (a.windows, a.linux, a.knowledge, a.imputation, a.references) if x]:
            w.write(f"{updates.sha256(p)}  {os.path.basename(p)}\n")
    with open(os.path.join(d, "feed.json.sig"), encoding="ascii") as s:
        updates.verify(body, s.read())   # the app's own check, with update_key.pub
    print(f"{d}: feed.json, feed.json.sig, SHA256SUMS.txt (signature checked with {updates.PUBLIC_KEY})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("keygen")
    k.add_argument("--key")
    p = sub.add_parser("pack")
    p.add_argument("kind", choices=list(updates.FILE_PACKS))
    p.add_argument("--version")
    p.add_argument("--out")
    f = sub.add_parser("feed")
    f.add_argument("--app-version", default=version.VERSION)
    for n in ("windows", "linux", "knowledge", "imputation", "references", "notes", "base_url", "out", "key", "min_app"):
        f.add_argument("--" + n.replace("_", "-"), dest=n)
    a = ap.parse_args()
    {"keygen": keygen, "pack": pack, "feed": feed}[a.cmd](a)


if __name__ == "__main__":
    main()
