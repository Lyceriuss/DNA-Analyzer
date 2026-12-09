"""The fertility report's number check: every number the report prints beside a citation must be in the cited
studies' abstracts (PubMed, through the lookup cache), or be listed with its reason in derived.json, or be marked as
the person's own result or a value a database gives at build time (you() in report.py, where it is written). Run by
report.build before the PDF is written; a number that fails stops the build.

What counts as found: the number itself; the same value rounded to the printed decimals ("66.94%" printed "67%",
"31 090 631 women" printed "31 million"); a share written the other way (0.544 / 54.4%); a number the abstract
spells out ("Seventy studies", "eight of nine"). A unit is a paragraph, a list item or a table row, or a figure with
its caption and drawn labels; its citations are the studies its numbers are looked for in.

Not counted as numbers: the years and PMIDs of citations, calendar years, accession numbers and variant names
(rs6166, GCST…, c.-211G>T), "chapter 3", the "100" of "N in 100", licence versions, and a chart's axis ticks (an
evenly spaced run of three or more values, or four or more number labels in a row that only rise).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DERIVED = os.path.join(HERE, "derived.json")
SEP = ",     "          # thousands separators PubMed and the report use
NUM = re.compile(r"(?<![\w.\x03])(\d{1,3}(?:[" + SEP + r"]\d{3})+(?!\d)|\d+(?:\.\d+)?)(\s*million)?")
MARK = re.compile(r"\x03[^\x04]*\x04")
PROSE = "\x05"      # starts a text written by hand (text/*.md): a number in it with no citation is a problem
CITE = re.compile(r"\(([^()]*?(?:19|20)\d\d[^()]*?)\)")
# a citation without brackets (a table's study column, "the curve fitted by Faddy 1992"), and a calendar year
AUTHOR_YEAR = re.compile(r"\b[A-ZÀ-Ž][\w'’-]+(?: [A-Z]{1,3})?(?: et al\.?)?,? (?:19|20)\d\d[a-z]?\b")
YEAR = re.compile(r"(?<![\d.,])(?:19[0-9]\d|20[0-3]\d)(?![\d.,%])")
NOT_DATA = re.compile(r"\x01[\d,]+\x02|PMID:?\s*\d+|GCST\d+|PGS\d+|rs\d+|\b[A-Z]+\d+[A-Z\d]*\b|CC BY(?:-[A-Z]+)* \d\.\d"
                      r"|[cp]?\.?[−-]?\d+[ACGT]>[ACGT]|[A-Z][a-z]{2}\d+[A-Z][a-z]{2}|\b[A-Z]\d+[A-Z]\b"
                      r"|\b[Cc]hapters? \d+(?:\s*(?:and|,|to)\s*\d+)*|\b(?:in|of|Of|[Aa]mong) 100\b|GO:\d+|\b\d+ kb\b"
                      r"|\d+(?:\.\d+)?\s*×\s*10\S*|\b\d+(?=[a-zπ(√Σ])|(?<=[a-z]/)\d+")    # 5×10-8; a formula's 2f, 3(…)

_UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
          "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
          "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}


def words_to_numbers(text):
    """'Three thousand ninety-six' -> 3096, 'Seventy' -> 70, 'eight' -> 8, in an abstract's text."""
    w = r"(?:%s)" % "|".join(list(_UNITS) + list(_TENS) + ["hundred", "thousand"])
    pat = re.compile(r"\b%s(?:[\s-]+(?:and[\s-]+)?%s)*\b" % (w, w), re.I)

    def value(m):
        total = cur = 0
        for t in re.split(r"[\s-]+", m.group(0).lower()):
            if t == "and":
                continue
            if t in _UNITS:
                cur += _UNITS[t]
            elif t in _TENS:
                cur += _TENS[t]
            elif t == "hundred":
                cur = (cur or 1) * 100
            elif t == "thousand":
                total += (cur or 1) * 1000
                cur = 0
        return f"{m.group(0)} {total + cur}"
    return pat.sub(value, text)


def numbers_of(text):
    """The numbers of an abstract, as floats."""
    flat = words_to_numbers(text).replace("·", ".").replace("−", "-")
    flat = re.sub(r"(?<=\d)[" + SEP + r"](?=\d{3}(?!\d))", "", flat)
    out = {float(x) for x in re.findall(r"\d+(?:\.\d+)?", flat)}
    return out | {float(x) * 1e6 for x in re.findall(r"(\d+(?:\.\d+)?)\s*million", flat)}


def found(n, nums, scale=1):
    """Whether the printed number n (a string; times scale for "million") is a value of the abstract."""
    v = float(n) * scale
    dec = len(n.split(".")[1]) if "." in n else 0
    tol = 0.5 * 10 ** -dec * scale + 1e-9
    for x in nums:
        for y in (x, x * 100, x / 100):
            if abs(y - v) <= tol:
                return True
    return False


def ticks(labels):
    """The axis ticks among a drawing's labels (strings, in drawing order)."""
    pure = [re.fullmatch(r"\s*[+]?([−-]?[\d" + SEP + r"]*\d(?:\.\d+)?)\s*[%×]?\s*", s) for s in labels]
    out = set()
    run = []
    for m in pure + [None]:                      # four or more number labels in a row, only rising: an axis
        v = float(re.sub(r"[" + SEP + r"]", "", m.group(1)).replace("−", "-")) if m else None
        if v is not None and (not run or v > run[-1]):
            run.append(v)
            continue
        if len(run) >= 4:
            out |= set(run) | {abs(x) for x in run}     # the check reads "-42" as 42
        run = [v] if v is not None else []
    vs = sorted({float(re.sub(r"[" + SEP + r"]", "", m.group(1)).replace("−", "-")) for m in pure if m})
    for i, a in enumerate(vs):                   # an evenly spaced run from 0 (or of four)
        for b in vs[i + 1:]:
            step, r = b - a, [a]
            while any(abs(x - (r[-1] + step)) < 1e-9 for x in vs):
                r.append(r[-1] + step)
            if len(r) >= 3 and (a == 0 or len(r) >= 4):
                out |= set(r) | {abs(x) for x in r}
    for i, a in enumerate(vs):                   # a log axis: three or more powers of one base (1,000 / 10,000 / ...)
        for b in vs[i + 1:]:
            if a <= 0 or b / a < 2:
                continue
            r = [a]
            while any(abs(x - r[-1] * (b / a)) < 1e-6 * x for x in vs):
                r.append(r[-1] * (b / a))
            if len(r) >= 3:
                out |= set(r) | {abs(x) for x in r}
    return out


def units(used_text, figures):
    """The report's text as checkable units: each paragraph, list item and table row of a text, and each figure
    with its caption and drawn labels."""
    for t in used_text:
        kind = "prose" if (t or "").startswith(PROSE) else "text"
        t = re.sub(r"<[^>]+>", "", (t or "").lstrip(PROSE))
        for block in re.split(r"\n\s*\n|\n(?=\s*[-*|] )|\n(?=\|)|\n(?=#)", t):
            if block.strip() and not block.strip().startswith("```mermaid"):   # drawn as a figure, checked there
                yield {"kind": kind, "text": block.strip(), "drawn": []}
    for cap, drawn in figures:
        yield {"kind": "figure", "text": cap or "", "drawn": list(drawn)}


def clean(t):
    t = MARK.sub(" ", t)
    t = CITE.sub(" ", t)
    t = NOT_DATA.sub(" ", t)
    return YEAR.sub(" ", AUTHOR_YEAR.sub(" ", t))


def nums_in(t):
    return [(re.sub(r"[" + SEP + r"]", "", m.group(1)), 1e6 if m.group(2) else 1) for m in NUM.finditer(t)]


def check(used_text, figures, resolve, abstract):
    """-> (problems, stats); stats["uncited_units"] lists the texts with numbers and no citation.
    resolve(text) gives the PMIDs a text cites; abstract(pmid) the record's title and abstract."""
    derived = json.load(open(DERIVED, encoding="utf-8")) if os.path.exists(DERIVED) else {"numbers": []}
    allowed = {(d["pmid"], d["number"]) for d in derived["numbers"]}
    plain = derived.get("prose", [])      # numbers written text may give without a source: definitions, day counts
    cache, seen, uncited, problems = {}, set(), [], []
    stats = {"checked": 0, "found": 0, "derived": 0, "yours": 0, "ticks": 0, "uncited": 0}
    for u in units(used_text, figures):
        text = u["text"]
        stats["yours"] += len(MARK.findall(text)) + sum(len(MARK.findall(s)) for s in u["drawn"])
        pms = resolve(MARK.sub(" ", " ".join([text] + list(u["drawn"]))))
        drawn = [clean(s) for s in u["drawn"]]
        tick = ticks(drawn)
        nums = nums_in(clean(text))
        for s in drawn:
            for n, sc in nums_in(s):
                if sc == 1 and float(n) in tick:
                    stats["ticks"] += 1
                else:
                    nums.append((n, sc))
        if not nums:
            continue
        if not pms and u["kind"] == "prose":
            nums = [(n, sc) for n, sc in nums
                    if not any(d["text"] in text and n in d["numbers"] for d in plain)]
        if not nums:
            continue
        if not pms and u["kind"] == "prose":
            problems.append({"number": ", ".join(n for n, _ in nums[:8]), "pmids": [], "kind": "prose, no citation",
                             "text": text[:240], "drawn": []})
            continue
        if not pms:
            stats["uncited"] += len(nums)
            uncited.append({"kind": u["kind"], "numbers": [n for n, _ in nums][:12], "text": text[:240],
                            "drawn": u["drawn"][:12]})
            continue
        for pm in pms:
            if pm not in cache:
                cache[pm] = numbers_of(abstract(pm))
        for n, sc in dict.fromkeys(nums):
            key = (n, sc, tuple(pms), text[:80])
            if key in seen:
                continue
            seen.add(key)
            stats["checked"] += 1
            if any(found(n, cache[pm], sc) for pm in pms):
                stats["found"] += 1
            elif any((pm, n) in allowed for pm in pms):
                stats["derived"] += 1
            else:
                problems.append({"number": n + (" million" if sc > 1 else ""), "pmids": pms, "kind": u["kind"],
                                 "text": text[:800], "drawn": u["drawn"][:24]})
    stats["uncited_units"] = uncited
    return problems, stats
