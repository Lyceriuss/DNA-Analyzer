"""The fertility tab's data: the age frame, the variant cards and the limits of a DNA file.

    python -m cluster_analysis.fertility.module --dna <file> --out-dir <profile dir>     (profiles.py run --steps fertility)

module.json chooses; this reads the facts at build time:
  fer_frame.json    public: the age curves (chance, egg reserve, egg quality, treatment), each number found in its
                    study's abstract (Europe PMC) by the configured pattern, with the sentence it came from
  fer_outside.json  public: what a consumer DNA file cannot read, each with its study's sentence
  fer_meno.json     public: the parts of the egg reserve and menopause estimate (menopause.py)
  fer_meno_person   personal: the person's menopause and menarche scores for it
  fer_variants.json personal: per chosen variant, the person's genotype and how it was read, the study sentences
                    (located by an anchor phrase), and the GWAS Catalog's reproductive associations for that variant
                    with the person's copies of each associated allele
A pattern or anchor that no longer matches its abstract stops the build: a number is never shown without its source.
The polygenic scores come from the same step through nutrition.py (scores.json -> fer_tests, fer_findings).
"""
import argparse
import csv
import html
import io
import json
import os
import re
import sys
import zipfile

if not __package__:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from cluster_analysis import sources
from genome.loader import imputed_path, iter_calls

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CONFIG = os.path.join(HERE, "module.json")
GWAS_ZIP = os.path.join(ROOT, "data", "reference", "gwas_associations_ontology.zip")
GWS = 5e-8


def abstract(pmid):
    """Europe PMC's record of a paper (title, authors, year, journal, abstract as plain text), cached."""
    def fetch():
        r = sources._request("GET", "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                             params={"query": f"EXT_ID:{pmid} AND SRC:MED", "format": "json", "resultType": "core"})
        x = (r.get("resultList", {}).get("result") or [{}])[0]
        return {"title": x.get("title"), "authors": x.get("authorString"), "year": x.get("pubYear"),
                "journal": (x.get("journalInfo") or {}).get("journal", {}).get("title"), "abstract": x.get("abstractText") or ""}
    a = dict(sources._cached("europepmc_abstract_raw", pmid, fetch) or {})
    text = re.sub(r"</?h4>", "\n", a.get("abstract") or "")
    text = re.sub(r"</?(i|b|sup|sub|p|br|em|strong|span|ul|li)\b[^>]*>", "", text)
    a["text"] = re.sub(r"[ \t]+", " ", html.unescape(text))
    first = (a.get("authors") or "").split(",")[0].strip()
    surname = first.rsplit(" ", 1)[0] if " " in first else first
    return {"pmid": pmid, "study": f"{surname} {a.get('year')}".strip(), "title": a.get("title"),
            "journal": a.get("journal"), "text": a["text"]}


def sentence(text, anchor):
    """The whole sentence of text that contains anchor (literal, whitespace-insensitive)."""
    m = re.search(r"\s+".join(map(re.escape, anchor.split())), text)
    if not m:
        return None
    i = m.start()
    starts = [x.end() for x in re.finditer(r"(?:\.\s+(?=[A-Z(])|\n)", text) if x.end() <= i]
    start = starts[-1] if starts else 0
    end = re.search(r"\.(?=\s+[A-Z(]|\s*\n|\s*$)|\n", text[m.end():])
    stop = m.end() + end.end() if end else len(text)
    return re.sub(r"\s+", " ", text[start:stop]).strip()


def need(value, what):
    if value is None:
        raise SystemExit(f"fertility module: {what} no longer matches its source; update module.json")
    return value


def frame(cfg):
    rows = []
    for c in cfg["frame"]:
        a = abstract(c["pmid"])
        text = re.sub(r"\s+", " ", a["text"])
        m = need(re.search(c["pattern"], text, re.S), f"the pattern of {c['id']} (PMID {c['pmid']})")
        points = []
        for label, g in c["points"]:
            if isinstance(g, str):   # a range "1-2": both ends, the midpoint drawn
                lo, hi = (float(m.group(int(x))) for x in g.split("-"))
                points.append({"label": label, "value": (lo + hi) / 2, "text": f"{m.group(int(g.split('-')[0]))}–{m.group(int(g.split('-')[1]))}"})
            else:
                points.append({"label": label, "value": float(m.group(g)), "text": m.group(g)})
        rows.append({"id": c["id"], "track": c["track"], "track_name": cfg["tracks"][c["track"]], "name": c["name"],
                     "unit": c["unit"], "points": json.dumps(points, ensure_ascii=False),
                     "sentence": need(sentence(a["text"], c["anchor"]), f"the anchor of {c['id']}"),
                     "study": a["study"], "pmid": c["pmid"], "journal": a["journal"]})
    return rows


def outside(cfg):
    rows = []
    for o in cfg["outside"]:
        a = abstract(o["pmid"])
        rows.append({"id": o["id"], "name": o["name"], "sentence": need(sentence(a["text"], o["anchor"]), f"the anchor of {o['id']}"),
                     "study": a["study"], "pmid": o["pmid"]})
    return rows


def gwas_for(rsids, pattern):
    """The GWAS Catalog's genome-wide associations of these variants with reproductive traits: trait, allele, effect,
    p, study. One pass over the catalog file."""
    pat = re.compile(pattern, re.I)
    out = {r: [] for r in rsids}
    with zipfile.ZipFile(GWAS_ZIP) as z:
        name = next(n for n in z.namelist() if n.endswith((".tsv", ".txt")))
        for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"), delimiter="\t"):
            snp = (r.get("STRONGEST SNP-RISK ALLELE") or "").strip()
            m = re.fullmatch(r"(rs\d+)-([ACGT?])", snp)
            if not m or m.group(1) not in out:
                continue
            trait = r.get("DISEASE/TRAIT") or ""
            if not pat.search(trait + " " + (r.get("MAPPED_TRAIT") or "")):
                continue
            try:
                p = float(r["P-VALUE"] or 1)
            except ValueError:
                continue
            if p > GWS:
                continue
            ci = (r.get("95% CI (TEXT)") or "").lower()
            # the catalog's unit text: "[0.8-0.96] years decrease"; "unit" there means the study's own scale
            unit = re.search(r"(?<![a-z])(years?|months?|weeks?|days?|[a-z]+/[a-z]+)(?![a-z])", re.sub(r"\[[^\]]*\]", "", ci))
            try:
                size = float(r["OR or BETA"])
            except (ValueError, TypeError):
                size = None
            sign = 1 if "increase" in ci else -1 if "decrease" in ci else None
            kind = "beta" if sign else "or" if size else None
            out[m.group(1)].append({"trait": trait, "allele": m.group(2), "p": p, "kind": kind,
                                    "effect": size * sign if size is not None and sign else size, "unit": unit.group(1) if unit else "",
                                    "study": f"{(r.get('FIRST AUTHOR') or '').split()[0] if r.get('FIRST AUTHOR') else ''} {(r.get('DATE') or '')[:4]}".strip(),
                                    "pmid": r.get("PUBMEDID"), "accession": r.get("STUDY ACCESSION")})
    for rs in out:   # the strongest per trait and allele
        best = {}
        for x in sorted(out[rs], key=lambda x: x["p"]):
            best.setdefault((x["trait"].lower(), x["allele"]), x)
        out[rs] = sorted(best.values(), key=lambda x: x["p"])[:8]
    return out


FLIP = str.maketrans("ACGT", "TGCA")
READ = {"measured": "measured on the chip", "high": "imputed, high confidence", "medium": "imputed, medium confidence",
        "low": "imputed, low confidence", "untested": "imputed, accuracy untested",
        "not_excluded": "imputed: a \"does not carry it\" call imputation cannot rule out"}


def forward(allele, alleles):
    """The allele on the forward strand: older studies report some on the other strand (rs314280 T on an A/G site).
    None where it cannot be placed: not among the site's alleles either way, or a palindromic site (A/T, C/G)."""
    if not alleles or allele not in "ACGT":
        return None
    if set(alleles) in ({"A", "T"}, {"C", "G"}):
        return allele if allele in alleles else None
    if allele in alleles:
        return allele
    flipped = allele.translate(FLIP)
    return flipped if flipped in alleles else None


def copies(gt, allele):
    return sum(1 for a in gt if a == allele) if gt and len(gt) == 2 and allele else None


def variants(cfg, dna):
    want = {v["rsid"] for v in cfg["variants"]}
    path = imputed_path(dna) or dna
    calls = {rs: (gt, tier) for rs, _, _, gt, tier in iter_calls(path, want, confidence=None)}
    gw = gwas_for(want, cfg["gwas_traits"])
    vep = sources.ensembl_vep(sorted(want))
    rows = []
    for v in cfg["variants"]:
        gt, tier = calls.get(v["rsid"], (None, None))
        studies = []
        for pmid, anchor in v["studies"]:
            a = abstract(pmid)
            studies.append({"pmid": pmid, "study": a["study"], "sentence": need(sentence(a["text"], anchor), f"the anchor for {v['rsid']} in PMID {pmid}")})
        rec = vep.get(v["rsid"]) or {}
        als = rec.get("alleles") or []
        af = rec.get("eur_af") or {}
        # the alleles seen in Europeans: the reference and any alternative at 0.5% or more (a third allele listed by
        # Ensembl but absent here would otherwise hide a strand flip)
        site = [x for i, x in enumerate(als) if len(x) == 1 and (i == 0 or af.get(x, 0) >= 0.005)]
        assoc = []
        for x in gw[v["rsid"]]:
            fwd = forward(x["allele"], site)
            if fwd is None or x["effect"] is None:
                continue
            assoc.append({**x, "allele": fwd, "reported_allele": x["allele"], "copies": copies(gt, fwd)})
        rows.append({"rsid": v["rsid"], "gene": v["gene"], "name": v["name"], "track": v["track"],
                     "track_name": cfg["variant_tracks"][v["track"]], "genotype": gt, "read": tier, "read_text": READ.get(tier, "not in the file"),
                     "studies": json.dumps(studies, ensure_ascii=False), "gwas": json.dumps(assoc, ensure_ascii=False)})
    return rows


def write(out_dir, name, rows):
    with open(os.path.join(out_dir, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"wrote {os.path.join(out_dir, name + '.json')}: {len(rows)} rows")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dna", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    cfg = json.load(open(CONFIG, encoding="utf-8"))
    os.makedirs(a.out_dir, exist_ok=True)
    write(a.out_dir, "fer_frame", frame(cfg))
    write(a.out_dir, "fer_outside", outside(cfg))
    write(a.out_dir, "fer_variants", variants(cfg, a.dna))
    # the egg reserve and menopause estimate's parts (menopause.py; needs fer_tests and fer_findings, written before)
    from cluster_analysis.fertility import menopause
    write(a.out_dir, "fer_meno", menopause.build())
    write(a.out_dir, "fer_meno_person", menopause.person(a.out_dir))
    # the cycle and period pain estimate's parts (cycle.py; also reads fer_tests and fer_findings)
    from cluster_analysis.fertility import cycle
    write(a.out_dir, "fer_cycle", cycle.build())
    write(a.out_dir, "fer_cycle_person", cycle.person(a.out_dir, json.load(open(cycle.CONFIG, encoding="utf-8")), a.dna))


if __name__ == "__main__":
    main()
