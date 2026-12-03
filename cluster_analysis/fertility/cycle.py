"""The cycle and period pain estimate: every number read from its study at build time.

    python -m cluster_analysis.fertility.cycle --out-dir <profile dir> --dna <file>   (module.py runs it in the fertility step)

cycle.json chooses the study and where each number sits; this reads them:
  pain    Ju 2015 (Australian Longitudinal Study on Women's Health, 9,688 women aged 22–27): the share with severe
          period pain sometimes or often in the last year, overall, by age, and by each answer in the boxes (smoking,
          children, age at first period, the pill, endometriosis, BMI), with each answer's share of the women; for BMI
          also the study's adjusted odds ratios
  variant Jones 2016 (11,891 women, pain rated 0 to 3): how many gave each level, for the scale's standard deviation
  review  Ju 2014 (a review of 15 large studies): what eases period pain over life, for women outside Ju 2015's ages
and for the person, from the fertility scores already written in out-dir (fer_tests, fer_findings):
  the endometriosis score's z and the share of differences it explains (scores.json); and from the DNA file, the
  person's copies of the period pain study's lead variants (Jones 2016, near NGF) with the share of differences they
  explain (sum of chi2/N over them, as gwas_impact.py).

Writes fer_cycle.json (public: the parts above, each with its study's sentence) and fer_cycle_person.json
(personal). The tab (explorer/fc.js) computes the estimate from these as the boxes change; docs/architecture/
fertility.md has the formulas.
"""
import argparse
import json
import os
import re
import sys

if not __package__:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from cluster_analysis.fertility import menopause, module

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "cycle.json")
need = menopause.need


def under(rows, heading, pattern):
    """The first row matching pattern after the row matching heading: [label, share %, prevalence %, ...]."""
    return need(menopause.row(rows, pattern, after=heading), f"the row {pattern} under {heading}")


def nums(r):
    return [menopause.first_num(c) for c in r[1:]]


def pain(cfg):
    a = module.abstract(cfg["pmid"])
    xml = menopause.fulltext(cfg["pmcid"])
    text = menopause.plain(xml)
    tabs = menopause.tables(xml)
    t1 = need(tabs.get(cfg["table"]), f"{cfg['table']} of {cfg['pmcid']}")
    joined = "\n".join(" | ".join(r) for r in t1)
    overall = float(need(re.search(cfg["overall"], joined), "the overall share with period pain").group(1)) / 100
    n = int(need(re.search(cfg["sample"], joined), "the study's size").group(1).replace(",", ""))

    def block(spec):
        out = {}
        for key, pat in spec["rows"].items():
            share, prev = nums(under(t1, spec["heading"], pat))[:2]
            out[key] = {"share": round(share / 100, 4), "pain": round(prev / 100, 4), "label": under(t1, spec["heading"], pat)[0]}
        return out

    factors = {}
    for f in cfg["factors"]:
        cats = block(f)
        if f.get("ranges"):
            for k, r in f["ranges"].items():
                cats[k]["range"] = r
        if f.get("adjusted"):
            adj = f["adjusted"]
            t3 = need(tabs.get(adj["table"]), f"{adj['table']} of {cfg['pmcid']}")
            for k, pat in adj["rows"].items():
                r = under(t3, adj["heading"], pat)
                v = nums(r)
                cats[k]["or_adjusted"] = v[adj["column"] - 1] if len(v) >= adj["column"] and v[adj["column"] - 1] is not None else 1.0
        factors[f["id"]] = cats
    ages = block(cfg["ages"])
    data = {"overall": overall, "n": n, "ages": ages, "factors": factors}
    return {"id": "pain", "kind": "model", "study": a["study"], "pmid": cfg["pmid"], "data": json.dumps(data),
            "sentence": need(module.sentence(text, cfg["outcome"]), "the outcome's sentence"),
            "adjusted": need(module.sentence(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml)), cfg["adjusted_sentence"]),
                             "the adjusted sentence (a table note)")}


def variant(cfg):
    """The period pain study's scale (Jones 2016: pain rated on four levels, 0 to 3): how many women gave each level, read
    from its GWAS Catalog sample, so that the effect per copy (in points) can be put in the scale's standard deviations."""
    from cluster_analysis.fertility import scores
    tr = next(t for t in json.load(open(scores.TRAITS, encoding="utf-8"))["traits"] if t["id"] == cfg["trait"])
    study, leads = scores.lead_study(tr)
    need(leads or None, "the period pain study's lead variants")
    l0 = leads[0]
    counts = {lvl: int(n.replace(",", "")) for n, lvl in re.findall(cfg["scale"], l0.get("sample") or "")}
    need(counts if set(counts) == set(cfg["levels"]) else None, "the period pain study's four levels")
    n = sum(counts.values())
    mean = sum(i * counts[l] for i, l in enumerate(cfg["levels"])) / n
    sd = (sum((i - mean) ** 2 * counts[l] for i, l in enumerate(cfg["levels"])) / n) ** 0.5
    a = module.abstract(l0["pmid"])
    return {"id": "variant", "kind": "model", "study": a["study"], "pmid": l0["pmid"],
            "data": json.dumps({"gwas": study, "levels": cfg["levels"], "counts": counts, "n": n, "mean": round(mean, 4),
                                "sd": round(sd, 4)}),
            "sentence": need(module.sentence(a["text"], cfg["anchors"][0]), "the period pain study's effect sentence"),
            "recovery": need(module.sentence(a["text"], cfg["anchors"][1]), "the period pain study's second sentence")}


def review(cfg):
    a = module.abstract(cfg["pmid"])
    return {"id": "review", "kind": "note", "study": a["study"], "pmid": cfg["pmid"], "data": "{}",
            "sentence": need(module.sentence(a["text"], cfg["anchor"]), "the review's sentence")}


def calls_of(dna, leads):
    """The person's copies of each lead variant, read as nutrition.py reads them: the imputed file, the panel's alleles
    and European frequency, the effect allele placed on the forward strand, measured or high-confidence calls only.
    Read here, not from fer_findings: those keep one variant per locus across all of a trait's studies, so another
    study's variant at the same locus can stand in place of the anchor study's."""
    from cluster_analysis.nutrition import nutrition
    from genome.loader import imputed_path, iter_calls
    calls = {rs: (gt, tier, chrom, pos) for rs, chrom, pos, gt, tier in
             iter_calls(imputed_path(dna), {l["rsid"] for l in leads}, confidence=None)}
    sites = nutrition.panel_sites({(c, p) for _, _, c, p in calls.values() if p})
    out = []
    for l in leads:
        c = calls.get(l["rsid"])
        a = c and nutrition.align(l["allele"], sites.get((c[2], c[3])), raf=l.get("raf"))
        if not a or c[1] not in nutrition.FINDING_TIERS:
            continue
        copies = nutrition.dosage(c[:2], a[0], a[2], a[3])[0]
        if copies is not None:
            out.append({"lead": l, "allele": a[0], "freq": a[1], "copies": copies, "confidence": c[1]})
    return out


def person(out_dir, cfg, dna=None):
    """The endometriosis score and the period pain lead variants, for the person."""
    def load(name):
        p = os.path.join(out_dir, name + ".json")
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    sel = {t["id"]: t for t in json.load(open(menopause.SCORES, encoding="utf-8"))["tests"]}
    tests = {t["id"]: json.loads(t["markers"])[0].get("score") or {} for t in load("fer_tests")}
    rows = []
    e = cfg["endometriosis"]["trait"]
    if tests.get(e, {}).get("z") is not None and e in sel:
        s = sel[e]["selected"]
        r2 = s["r2"] if s["kind"] == "pgs" else (s.get("impact") or {}).get("pct", 0) / 100
        pub = s.get("publication") or {}
        rows.append({"trait": e, "z": tests[e]["z"], "percentile": tests[e].get("percentile"), "r2": r2,
                     "metric": s.get("metric") or "sum of χ²/N over the lead variants",
                     "study": f"{pub.get('author')} {pub.get('year')}"})
    v = cfg["variant"]["trait"]
    if dna and v in sel and sel[v]["selected"]["kind"] == "gwas":
        from cluster_analysis.fertility import scores
        from cluster_analysis.inheritance import gwas_impact
        s = sel[v]["selected"]
        tr = next(t for t in json.load(open(scores.TRAITS, encoding="utf-8"))["traits"] if t["id"] == v)
        study, leads = scores.lead_study(tr)
        n = (s.get("impact") or {}).get("n")
        ml = gwas_impact.mlogs({study})
        each = [{"rsid": x["lead"]["rsid"], "gene": x["lead"].get("gene"), "allele": x["allele"], "copies": x["copies"],
                 "confidence": x["confidence"], "freq": round(x["freq"], 3), "beta": x["lead"]["beta"],
                 "r2": round(gwas_impact.chi2_of(ml[(study, x["lead"]["rsid"])]) / n, 5)}
                for x in calls_of(dna, leads) if x["lead"].get("beta") is not None and (study, x["lead"]["rsid"]) in ml]
        if each and n:
            rows.append({"trait": v, "variants": json.dumps(each), "r2": round(sum(x["r2"] for x in each), 5),
                         "study": f"{s['publication']['author']} {s['publication']['year']}", "pmid": s["publication"]["pmid"]})
    return rows


def build(cfg=None):
    cfg = cfg or json.load(open(CONFIG, encoding="utf-8"))
    return [pain(cfg["pain"]), variant(cfg["variant"]), review(cfg["review"])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--dna", help="the person's DNA file (for the period pain variant's calls)")
    a = ap.parse_args()
    cfg = json.load(open(CONFIG, encoding="utf-8"))
    module.write(a.out_dir, "fer_cycle", build(cfg))
    module.write(a.out_dir, "fer_cycle_person", person(a.out_dir, cfg, a.dna))


if __name__ == "__main__":
    main()
