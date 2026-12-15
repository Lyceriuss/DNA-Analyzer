"""The fertility report's citation check: does every '(Author Year, PMID n)' name the paper PubMed holds at that PMID?

verify.py checks the numbers a study is cited for; this checks the study itself. Two places name a paper:

* citations.json, which maps "surname|year" to a PMID (what a bare "(Faddy 1992)" means), and
* the text itself, where "Author Year, PMID n" writes the PMID out.

Both are read, and each PMID's record is fetched through the lookup cache (pubmed.py) and compared with the name and
year cited. A citation whose record carries another author, or a year more than one out (PubMed dates an epub and its
issue differently), is reported. The run is offline once the records are cached.

Mismatches that are right are listed in cite_exceptions.json with the reason: a compound surname keyed on its last
word ("Vander Borght" as borght), a paper with no personal first author (ACOG, the MRC Vitamin Study), and the few
records whose own author field PubMed holds wrong. Anything else is a problem.

    python -m cluster_analysis.fertility.report.citecheck
"""
import glob
import json
import os
import re
import sys
import unicodedata

from . import pubmed

HERE = os.path.dirname(os.path.abspath(__file__))
CITATIONS = os.path.join(HERE, "citations.json")
EXCEPTIONS = os.path.join(HERE, "cite_exceptions.json")
# "Author 2019, PMID 31152673", "Author et al. 2019, PMID ...", "Author & Other 2002, PMID ..."
INLINE = re.compile(r"([A-ZÀ-ž][\w'’-]+(?:(?: &| and) [A-ZÀ-ž][\w'’-]+| et al\.?)?)"
                    r",?\s*((?:19|20)\d\d)[a-z]?,?\s*PMID:?\s*(\d+)")
SOURCES = ["text/*.md", "report.py", "endometriosis.py", "estimates.py", "charts.py"]


def fold(s):
    """A surname as it is compared: accents and apostrophes away, lower case."""
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().replace("'", "").replace("’", "")


def _agrees(cited, record_author):
    """Whether a cited surname is the record's first author: the whole name, or one word of a compound one."""
    a, b = fold(cited), fold(record_author)
    return bool(b) and (a == b or a in b.split() or b in a.split())


def citations():
    """Every citation to check: (key, surname, year, pmid, where)."""
    cj = json.load(open(CITATIONS, encoding="utf-8"))
    for scope in ("general", "endometriosis"):
        for key, pm in cj[scope].items():
            sur, yr = key.split("|")
            yield f"{scope}:{key}", sur, yr, str(pm), f"citations.json ({scope})"
    seen = {}
    for pat in SOURCES:
        for f in sorted(glob.glob(os.path.join(HERE, pat))):
            rel = os.path.relpath(f, HERE).replace("\\", "/")
            for ln, line in enumerate(open(f, encoding="utf-8").read().splitlines(), 1):
                for m in INLINE.finditer(line):
                    name, yr, pm = m.group(1), m.group(2), m.group(3)
                    sur = name.split()[0] if "et al" in name else name.split()[-1]
                    seen.setdefault((fold(sur), yr, pm), (sur, []))[1].append(f"{rel}:{ln}")
    for (sur_f, yr, pm), (sur, where) in seen.items():
        yield f"{sur_f}|{yr}|{pm}", sur, yr, pm, ", ".join(where[:3])


def check(report=print):
    """-> the problems found. Each citation's PMID is compared with the name and year it is cited under."""
    allow = json.load(open(EXCEPTIONS, encoding="utf-8"))["allowed"] if os.path.exists(EXCEPTIONS) else {}
    rows = list(citations())
    problems, ok, skipped = [], 0, 0
    for i, (key, sur, yr, pm, where) in enumerate(rows):
        if i % 100 == 0:
            report(f"  ... {i}/{len(rows)}")
        try:
            r = pubmed.record(pm)
        except Exception as e:                                  # a PMID PubMed does not hold is the worst case
            problems.append({"key": key, "pmid": pm, "where": where, "why": f"no PubMed record: {e!r}"[:160]})
            continue
        why = []
        if not _agrees(sur, r.get("first_author")):
            why.append(f"cited as {sur!r}, record's first author {r.get('first_author')!r}")
        ry = str(r.get("year") or "")
        if not (ry.isdigit() and abs(int(yr) - int(ry)) <= 1):
            why.append(f"cited as {yr}, record's year {ry!r}")
        if not why:
            ok += 1
        elif key in allow:
            skipped += 1
        else:
            problems.append({"key": key, "pmid": pm, "where": where, "why": "; ".join(why),
                             "title": (r.get("title") or "")[:120]})
    report(f"\n{len(rows)} citations: {ok} match, {skipped} allowed in cite_exceptions.json, {len(problems)} wrong")
    for p in problems:
        report(f"\n  {p['key']} -> PMID {p['pmid']}\n    {p['why']}\n    at {p['where']}")
    return problems


def main():
    return 1 if check() else 0


if __name__ == "__main__":
    sys.exit(main())
