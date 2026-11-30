"""The app's version, shown in the page and compared with the update feed (DNA_UPDATE_URL). The knowledge bundle and the
references carry their own versions (knowledge.py, genome/references.json)."""
import os

VERSION = "0.1.17"
NAME = "DNA-Analyzer"   # until the product name is chosen


def _key(v):
    return tuple(int(x) if x.isdigit() else 0 for x in str(v).split("."))


def check(url=None, timeout=10):
    """{"current", "latest", "newer", "url", "sha256", "notes"} from the signed update feed (cluster_analysis/updates.py),
    or None without one. A feed whose signature doesn't check raises; asking sends nothing but the request itself."""
    from cluster_analysis import updates
    url = url or updates.feed_url()
    feed = updates.fetch_feed(url)
    if not feed:
        return None
    app = feed.get("app") or {}
    f = app.get("windows" if os.name == "nt" else "linux") or {}
    return {"current": VERSION, "latest": app.get("version"), "newer": _key(app.get("version", "0")) > _key(VERSION),
            "url": updates._join(url, f["url"]) if f.get("url") else app.get("page"), "sha256": f.get("sha256"),
            "notes": app.get("notes")}
