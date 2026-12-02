"""The egg reserve and menopause estimate: every number read from its study at build time.

    python -m cluster_analysis.fertility.menopause --out-dir <profile dir>     (module.py runs it in the fertility step)

menopause.json chooses the studies and where each number sits (a table row, a sentence); this reads them:
  pool        Wallace & Kelsey 2010: the five parameters of the egg-pool curve (non-growing follicles by age), the
              1,000-follicle threshold for menopause, and the paper's own checks (12% left at 30, 3% at 40)
  population  Mishra 2017 (InterLACE, 51,450 women): the ages at natural menopause in six bands, their mean, the mean
              of the premature group
  factors     relative risk ratios per age band for each answer in the boxes, with each answer's share of the study's
              women: smoking (Zhu 2018, 207,231 women), BMI (Zhu 2018, 24,196), age at first period and children
              (Mishra 2017)
  conception  the monthly model of trying for a child (Habbema 2015: fecundability, pregnancy loss and sterility by
              age), the decline of fecundability with age (Steiner & Jukic 2016), and Leridon 2004's chances of a live
              birth within one and four years, to which the model's one free number is fitted; te Velde 2002 links
              the end of fertility to menopause; smoking's fecundability ratios (Wesselink 2019)
and for the person, from the fertility scores already written in out-dir (fer_tests, fer_findings): the menopause
score's z and the share of differences its read lead variants explain (sum of chi2/N over them, as gwas_impact.py),
and the menarche score's z with its evaluation's R².

Writes fer_meno.json (public: the parts above, each with its study's sentence) and fer_meno_person.json (personal).
The tab (explorer/fe.js) computes the estimate from these as the boxes change; docs/architecture/fertility.md has the
formulas.
"""
import argparse
import html
import io
import json
import math
import os
import re
import sys

if not __package__:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from cluster_analysis import sources
from cluster_analysis.fertility import module

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "menopause.json")
SCORES = os.path.join(HERE, "scores.json")
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
UA = {"User-Agent": "DNA-Analyzer (research; github.com/Lyceriuss/DNA-Analyzer)"}
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def need(value, what):
    if value is None or value == []:
        raise SystemExit(f"menopause: {what} no longer matches its source; update menopause.json")
    return value


def fulltext(pmcid):
    """The open full text (JATS XML) from Europe PMC, cached."""
    def fetch():
        from cluster_analysis.inheritance import impact   # its fetch waits on 429/503
        x = impact.fetch(f"{EPMC}/{pmcid}/fullTextXML", kind="text")
        if not x or x.lstrip().startswith("{"):   # not at Europe PMC: PubMed Central's copy
            x = impact.fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id="
                             f"{pmcid.replace('PMC', '')}&retmode=xml", kind="text")
        return x
    return need(sources._cached("europepmc_fulltext_xml", pmcid, fetch), f"the full text of {pmcid}")


def pdf_text(url):
    """The text of an open PDF (the authors' copy of a paper without open full text at Europe PMC), cached."""
    def fetch():
        import pdfplumber
        import requests
        r = requests.get(url, headers=UA, timeout=120)
        r.raise_for_status()
        with pdfplumber.open(io.BytesIO(r.content)) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    return need(sources._cached("open_pdf_text", url, fetch), f"the PDF {url}")


def plain(xml):
    body = re.search(r"<body.*?</body>", xml, re.S)
    t = re.sub(r"<xref[^>]*ref-type=\"bibr\"[^>]*>.*?</xref>", "", body.group(0) if body else xml, flags=re.S)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", t))


def tables(xml):
    """{label: [[cell text]]} for every table in the full text."""
    out = {}
    for t in re.findall(r"<table-wrap\b.*?</table-wrap>", xml, re.S):
        lab = re.search(r"<label>(.*?)</label>", t)
        cell = lambda c: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
        out[lab.group(1).strip() if lab else ""] = [[cell(c) for c in re.findall(r"<t[dh]\b.*?</t[dh]>", r, re.S)]
                                                    for r in re.findall(r"<tr\b.*?</tr>", t, re.S)]
    return out


def row(rows, pattern, after=None):
    """The first row whose cells, joined with " | ", match pattern (after the first row matching after)."""
    start = 0
    if after:
        start = next((i for i, r in enumerate(rows) if re.search(after, " | ".join(r))), None)
        need(start, f"the row {after}")
    return next((r for r in rows[start:] if re.search(pattern, " | ".join(r))), None)


def first_num(cell):
    m = NUM.search(cell.replace("−", "-"))
    return float(m.group(0)) if m else None


def pool(cfg):
    a = module.abstract(cfg["pmid"])
    t = plain(fulltext(cfg["pmcid"]))
    p = need(re.search(cfg["params"], t, re.S), "the egg-pool parameters")
    params = dict(zip("abcde", (float(x) for x in p.groups())))
    need(re.search(cfg["threshold"], t), "the menopause threshold")
    predicted = float(need(re.search(cfg["predicted"], t), "the predicted age at menopause").group(1))
    c = need(re.search(cfg["checks"]["pattern"], t), "the paper's checks")
    checks = [{"age": float(c.group(i)), "percent": float(c.group(j))} for i, j in cfg["checks"]["points"]]
    return {"id": "pool", "kind": "pool", "study": a["study"], "pmid": cfg["pmid"],
            "data": json.dumps({**params, "threshold": cfg["threshold_value"], "predicted": predicted, "checks": checks}),
            "sentence": need(module.sentence(t, cfg["hypothesis"]), "the paper's hypothesis")}


def population(cfg):
    a = module.abstract(cfg["pmid"])
    xml = fulltext(cfg["pmcid"])
    t = plain(xml)
    tab = need(tables(xml).get(cfg["table"]), f"{cfg['table']} of PMID {cfg['pmid']}")
    head = " ".join(" ".join(r) for r in tab[:2])
    counts = [int(re.sub(r"\D", "", x)) for x in re.findall(cfg["header"], head)]
    need(counts if len(counts) == len(cfg["bands"]) + 1 else None, "the population's band counts")
    mean = float(need(re.search(cfg["mean"], t), "the population's mean").group(1))
    pm = need(re.search(cfg["premature"], t), "the premature group's mean")
    need(re.search(cfg["whole_years"], t), "how age at menopause was reported")
    return {"id": "population", "kind": "population", "study": a["study"], "pmid": cfg["pmid"],
            "data": json.dumps({"bands": cfg["bands"], "counts": counts, "mean": mean,
                                "premature_mean": float(pm.group(1)), "premature_sd": float(pm.group(2)), "whole_years": True}),
            "sentence": need(module.sentence(t, "Mean age at FMP (Table III)"), "the population sentence")}


def shares(f, text):
    m = need(re.search(f["shares_pattern"], text, re.S), f"the shares of {f['id']}")
    s = {k: float(v) / 100 for k, v in zip(f["shares_of"], m.groups())}
    if f.get("rest"):
        s[f["rest"]] = round(1 - sum(s.values()), 4)
    return s


def factor(f):
    a = module.abstract(f["pmid"])
    n = len(f["bands"]) + 1
    cats = {}
    if f.get("pdf"):
        text = pdf_text(f["pdf"])
        lines = [x.strip() for x in text.splitlines()]
        for key, c in f["categories"].items():
            if c.get("reference"):
                cats[key] = [1.0] * n
                continue
            i = need(next((k for k, x in enumerate(lines) if x == c["block"]), None), f"the block {c['block']}")
            rr = []
            for label, line in zip(f["rows"], lines[i + 1:i + 1 + n]):
                need(line.startswith(label + " ") or None, f"the row {label} under {c['block']}")
                rr.append(1.0 if "Reference" in line else float(re.findall(r"(\d+\.\d+) \(", line)[-1]))
            cats[key] = rr
        share_text, sentence_text = text, re.sub(r"\s+", " ", text)
    else:
        xml = fulltext(f["pmcid"])
        tab = need(tables(xml).get(f["table"]), f"{f['table']} of PMID {f['pmid']}")
        for key, c in f["categories"].items():
            if c.get("reference"):
                cats[key] = [1.0] * n
                continue
            r = need(row(tab, c["row"], c.get("after")), f"the row {c['row']}")
            rr = [first_num(r[i]) for i in f["cells"]]
            need(None if None in rr else rr, f"the numbers of {c['row']}")
            if "insert_reference" in f:
                rr.insert(f["insert_reference"], 1.0)
            cats[key] = rr
        share_text = sentence_text = plain(xml)
    need(all(len(v) == n and v[f["reference_band"]] == 1.0 for v in cats.values()) or None, f"the bands of {f['id']}")
    sh = shares(f, share_text)
    return {"id": f["id"], "kind": "factor", "study": a["study"], "pmid": f["pmid"],
            "data": json.dumps({"name": f["name"], "bands": f["bands"], "shares": sh,
                                "categories": {k: {"label": c["label"], "rrr": cats[k], "of": c.get("of"), "range": c.get("range"),
                                                   "reference": bool(c.get("reference"))} for k, c in f["categories"].items()}},
                               ensure_ascii=False),
            "sentence": need(module.sentence(a["text"], f["sentence"]) or module.sentence(sentence_text, f["sentence"]), f"the sentence of {f['id']}"),
            "recovery": need(module.sentence(a["text"], f["recovery_sentence"]), "the recovery sentence") if f.get("recovery_sentence") else None}


def pairs(m, points):
    """[age, value] pairs from a match: points name the (value group, age group) pairs."""
    return [[float(m.group(ag)), float(m.group(vg))] for vg, ag in points]


# The chance of a live birth from trying, month by month (the Leridon model Habbema 2015 uses): a couple's monthly
# chance of conceiving p, the same all along for that couple and different between couples (Beta, mean f0,
# concentration kappa), falling with age by the decline ratios; a conception ends in a live birth unless lost
# (pregnancy loss by age); none once the woman is permanently sterile (sterility by age). The one free number, kappa,
# is fitted to Leridon's published chances (1 and 4 years from 30, 35, 40); the tab (fm.js) computes the same model,
# with the person's sterility ages moved by her menopause estimate.
def _interp(points, t, logit=False):
    xs = [a for a, _ in points]
    ys = [math.log(v / (1 - v)) if logit else v for _, v in points]
    if t <= xs[0] or t >= xs[-1]:
        if not logit:
            return ys[0] if t <= xs[0] else ys[-1]
        i = 0 if t <= xs[0] else len(xs) - 2   # log-odds: the end segment's slope continues
    else:
        i = next(k for k in range(len(xs) - 1) if xs[k] <= t < xs[k + 1])
    y = ys[i] + (ys[i + 1] - ys[i]) * (t - xs[i]) / (xs[i + 1] - xs[i])
    return 1 / (1 + math.exp(-y)) if logit else y


def chance(model, age, months, sterile=None):
    """P(live birth within months of starting to try at age). sterile(t): share sterile by age t (default: the model's)."""
    k, f0 = model["kappa"], model["fecundability"]
    sterile = sterile or (lambda t: _interp(model["sterility"], t, logit=True))
    a, b = f0 * k, (1 - f0) * k
    n = 2000
    ps = [(i + 0.5) / n for i in range(n)]
    w = [math.exp((a - 1) * math.log(p) + (b - 1) * math.log(1 - p)) for p in ps]
    sw = sum(w)
    ages = [age + m / 12 for m in range(months)]
    fert = [1 - sterile(t) for t in ages]
    rate = [_interp(model["decline"], t) * (1 - _interp(model["loss"], t)) for t in ages]
    import numpy as np
    p = np.array(ps)[:, None] * np.array(rate)[None, :]                  # monthly live-birth chance, couple x month
    alive = np.cumprod(np.hstack([np.ones((n, 1)), 1 - p[:, :-1]]), axis=1)   # no live birth before this month
    got = (np.array(fert)[None, :] * alive * p).sum(axis=1)
    return float(np.dot(w, got) / sw)


def conception(cfg):
    from scipy import optimize
    mc, dc, tc = cfg["model"], cfg["decline"], cfg["targets"]
    t = plain(fulltext(mc["pmcid"]))
    f0 = float(need(re.search(mc["fecundability"], t), "the model's fecundability").group(1)) / 100
    loss = [[a, v / 100] for a, v in pairs(need(re.search(mc["loss"], t), "the model's pregnancy loss"), mc["loss_points"])]
    ster = [[a, v / 100] for a, v in pairs(need(re.search(mc["sterility"], t), "the model's sterility"), mc["sterility_points"])]
    da = module.abstract(dc["pmid"])
    dt = re.sub(r"\s+", " ", da["text"])
    ref = need(re.search(dc["reference"], dt), "the decline's reference ages")
    same = need(re.search(dc["same"], dt), "the decline's unchanged ages")
    decline = [[(int(ref.group(1)) + int(ref.group(2)) + 1) / 2, 1.0], [(int(same.group(1)) + int(same.group(2)) + 1) / 2, 1.0]]
    decline += [[(int(lo) + int(hi) + 1) / 2, float(r)] for lo, hi, r in re.findall(dc["ratios"], dt)]
    need(decline if len(decline) >= 5 else None, "the decline ratios")
    ta = module.abstract(tc["pmid"])
    tt = re.sub(r"\s+", " ", ta["text"])
    one = pairs(need(re.search(tc["one_year"], tt), "Leridon's one-year chances"), tc["one_year_points"])
    four = need(re.search(tc["four_years"], tt), "Leridon's four-year chances")
    targets = [[a, 12, v / 100] for a, v in one] + [[a, 48, float(four.group(i + 1)) / 100] for i, (a, _) in enumerate(one)]
    model = {"fecundability": f0, "loss": loss, "sterility": ster, "decline": sorted(decline)}
    fit = optimize.minimize_scalar(lambda lk: sum((chance({**model, "kappa": math.exp(lk)}, a, m) - v) ** 2 for a, m, v in targets),
                                   bounds=(math.log(0.3), math.log(200)), method="bounded")
    model["kappa"] = round(math.exp(fit.x), 4)
    model["check"] = [{"age": a, "months": m, "study": v, "model": round(chance(model, a, m), 4)} for a, m, v in targets]
    worst = max(abs(c["model"] - c["study"]) for c in model["check"])
    need(model if worst < 0.03 else None, f"the model's fit to Leridon (worst {worst:.3f})")
    # smoking's own effect on the monthly chance (Wesselink 2019, PRESTO): fecundability ratios against never smokers,
    # from a proportional probabilities model, so they multiply each couple's monthly chance
    sc = cfg["smoking"]
    sa = module.abstract(sc["pmid"])
    st = re.sub(r"\s+", " ", sa["text"])
    heavy = need(re.search(sc["heavy"], st), "the smoking study's heavy and long row")
    model["smoking"] = {k: float(need(re.search(sc[k], st), f"the smoking study's {k} ratio").group(1))
                        for k in ("current", "occasional", "former")}
    model["smoking"]["heavy"] = {"perday": int(heavy.group(1)), "years": int(heavy.group(2)), "ratio": float(heavy.group(3))}
    model["smoking"]["study"] = sa["study"]
    return [{"id": "conception", "kind": "model", "study": "Habbema 2015", "pmid": mc["pmid"], "data": json.dumps(model),
             "sentence": need(module.sentence(t, mc["anchor"]), "the model's sentence")},
            {"id": "decline", "kind": "note", "study": da["study"], "pmid": dc["pmid"], "data": "{}",
             "sentence": need(module.sentence(da["text"], dc["anchor"]), "the decline's sentence")},
            {"id": "targets", "kind": "note", "study": ta["study"], "pmid": tc["pmid"], "data": "{}",
             "sentence": need(module.sentence(ta["text"], tc["anchor"]), "Leridon's sentence")},
            {"id": "conception_smoking", "kind": "note", "study": sa["study"], "pmid": sc["pmid"], "data": "{}",
             "sentence": need(module.sentence(sa["text"], sc["anchor"]), "the smoking study's sentence"),
             "recovery": need(module.sentence(sa["text"], sc["more"]), "the smoking study's heavy and long sentence")}]


def fertility_end(cfg):
    a = module.abstract(cfg["pmid"])
    return {"id": "fertility_end", "kind": "note", "study": a["study"], "pmid": cfg["pmid"], "data": "{}",
            "sentence": need(module.sentence(a["text"], cfg["anchor"]), "te Velde's sentence")}


def person(out_dir):
    """The person's menopause and menarche scores, and the share of differences the read menopause leads explain."""
    def load(name):
        p = os.path.join(out_dir, name + ".json")
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    sel = {t["id"]: t["selected"] for t in json.load(open(SCORES, encoding="utf-8"))["tests"]}
    tests = {t["id"]: json.loads(t["markers"])[0].get("score") or {} for t in load("fer_tests")}
    rows = []
    if tests.get("menopause", {}).get("z") is not None and sel["menopause"]["kind"] == "gwas":
        from cluster_analysis.inheritance import gwas_impact
        from cluster_analysis.fertility import scores
        study, n = sel["menopause"]["study"], sel["menopause"]["impact"]["n"]
        trait = next(t for t in json.load(open(scores.TRAITS, encoding="utf-8"))["traits"] if t["id"] == "menopause")
        leads = {l["rsid"] for l in scores.lead_study(trait)[1]}
        # the score's own lead variants the file read (fer_findings also lists the trait's other studies' variants)
        read = list({f["rsid"]: f for f in load("fer_findings")
                     if f["nutrient"] == "menopause" and f["rsid"] in leads and f.get("copies") is not None}.values())
        ml = gwas_impact.mlogs({study})
        r2 = sum(gwas_impact.chi2_of(ml[(study, f["rsid"])]) for f in read if (study, f["rsid"]) in ml) / n
        # the same leads' effects in years: their sum against the average European, a check on the copula's shift
        years = sum(f["beta"] * (f["copies"] - 2 * f["allele_freq"]) for f in read
                    if f.get("beta") is not None and f.get("allele_freq") is not None)
        # each read lead: its letter, the person's copies, the study's years per copy and what that adds against the
        # average European (copies minus twice the letter's frequency, times the years per copy)
        each = sorted(({"rsid": f["rsid"], "gene": f.get("gene"), "allele": f["allele"], "copies": f["copies"],
                        "per_copy": round(f["beta"], 3), "freq": round(f["allele_freq"], 3),
                        "years": round(f["beta"] * (f["copies"] - 2 * f["allele_freq"]), 3)}
                       for f in read if f.get("beta") is not None and f.get("allele_freq") is not None),
                      key=lambda v: v["years"])
        rows.append({"trait": "menopause", "z": tests["menopause"]["z"], "percentile": tests["menopause"].get("percentile"),
                     "r2": round(r2, 5), "read": len(read), "leads": sel["menopause"]["leads"], "years": round(years, 2),
                     "variants": json.dumps(each),
                     "study": f"{sel['menopause']['publication']['author']} {sel['menopause']['publication']['year']}"})
    if tests.get("menarche", {}).get("z") is not None and sel["menarche"]["kind"] == "pgs":
        m = tests["menarche"]
        rows.append({"trait": "menarche", "z": m["z"], "percentile": m.get("percentile"), "r2": sel["menarche"]["r2"],
                     "read": m.get("used"), "leads": m.get("variants"),
                     "study": f"{sel['menarche']['publication']['author']} {sel['menarche']['publication']['year']}"})
    return rows


def build(cfg=None):
    cfg = cfg or json.load(open(CONFIG, encoding="utf-8"))
    return ([pool(cfg["pool"]), population(cfg["population"])] + [factor(f) for f in cfg["factors"]]
            + [fertility_end(cfg["fertility_end"])] + conception(cfg["conception"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    module.write(a.out_dir, "fer_meno", build())
    module.write(a.out_dir, "fer_meno_person", person(a.out_dir))


if __name__ == "__main__":
    main()
