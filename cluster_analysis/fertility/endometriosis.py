"""The person's endometriosis genetics, from the GWAS Catalog and the person's calls: the data of chapter 6 of the
fertility report, and of a daughter's range there (so it runs for male parents too).

    python -m cluster_analysis.fertility.endometriosis --dna <file> --out-dir <profile dir>   (profiles.py run --steps fertility)
      -> <profile dir>/endometriosis.json   (personal: stays in data/output)

For each study below: its lead variants (genome-wide significant, one per 500 kb, nutrition.clump), the risk allele
and odds ratio as the Catalog gives them, the European frequency from the 1000 Genomes site list, the nearest
protein-coding gene, and the person's copies with the confidence of the call. Nothing is written by hand: the study
list only chooses which Catalog studies to read.
"""
import argparse
import csv
import io
import json
import math
import os
import re
import sys
import zipfile

if not __package__:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from cluster_analysis.nutrition import nutrition as N  # noqa: E402
from genome.loader import imputed_path, read_calls  # noqa: E402

STUDIES = {   # which Catalog studies to read (choice only)
    "main": "GCST90841385",        # Koller 2026, European, the largest
    "stage34": "GCST90258639",     # Rahmioglu 2023, stage 3 or 4
    "rahmioglu": "GCST90258638",   # Rahmioglu 2023, all stages, for the replication column
}


def catalog_rows(accessions):
    out = []
    with zipfile.ZipFile(N.GWAS) as z:
        name = next(n for n in z.namelist() if n.endswith((".tsv", ".txt")))
        for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"), delimiter="\t"):
            if r["STUDY ACCESSION"] not in accessions:
                continue
            m = re.fullmatch(r"(rs\d+)-([ACGT])", (r["STRONGEST SNP-RISK ALLELE"] or "").strip())
            try:
                p, orr = float(r["P-VALUE"] or 1), float(r["OR or BETA"])
            except ValueError:
                continue
            if not m or p > N.GWS or not (r["CHR_POS"] or "").isdigit():
                continue
            ci = (r["95% CI (TEXT)"] or "").lower()
            # Koller 2026 gives signed betas ("unit increase/decrease"), Rahmioglu odds ratios: one signed log scale
            sign = -1 if "decrease" in ci else 1
            effect = sign * orr if "unit" in ci else (math.log(orr) if orr > 0 else None)
            try:
                raf = float(r["RISK ALLELE FREQUENCY"])
            except ValueError:
                raf = None
            out.append({"study": r["STUDY ACCESSION"], "rsid": m.group(1), "allele": m.group(2), "p": p, "or": None if "unit" in ci else orr, "effect": effect,
                        "ci": r["95% CI (TEXT)"], "raf": raf, "chrom": r["CHR_ID"], "pos38": int(r["CHR_POS"]),
                        "mapped": r["MAPPED_GENE"], "trait": r["DISEASE/TRAIT"], "sample": r["INITIAL SAMPLE SIZE"],
                        "pmid": r["PUBMEDID"], "author": r["FIRST AUTHOR"], "year": r["DATE"][:4]})
    return out


def leads():
    """The studies' lead variants, aligned to the forward strand, with their nearest genes."""
    rows = catalog_rows(set(STUDIES.values()))
    leads = {}
    for key, acc in STUDIES.items():
        mine = [r for r in rows if r["study"] == acc]
        # an odds ratio under 1 names the protective allele: keep the Catalog's allele and say so (or < 1)
        leads[key] = N.clump(mine)
    allrows = [r for v in leads.values() for r in v]
    pos = {(r["chrom"], r["pos38"]) for r in allrows}
    sites = N.panel_sites(pos)
    genes = N.nearest_genes(pos)
    for r in allrows:
        site = sites.get((r["chrom"], r["pos38"]))
        a = N.align(r["allele"], site, r["raf"])
        r["gene"] = genes.get((r["chrom"], r["pos38"])) or (r["mapped"] or "").split(",")[0].strip()
        if a:
            r["fwd"], r["eur"], r["ref"], r["alt"] = a
    return leads


def person(dna, out_dir, lead=None):
    lead = lead or leads()
    rsids = {r["rsid"] for v in lead.values() for r in v}
    calls = read_calls(imputed_path(dna) or dna, rsids, confidence=None)
    out = {"studies": {}}
    for key, acc in STUDIES.items():
        vs = []
        for r in lead[key]:
            v = dict(r)
            c = calls.get(r["rsid"])
            if c and "fwd" in r:
                d, tier = N.dosage((c[0], c[3]), r["fwd"], r["ref"], r["alt"])
                v.update(genotype=c[0], copies=d, tier=tier)
            vs.append(v)
        # the lead variants as a score: sum of ln(OR) x (copies - 2f), its SD from Hardy-Weinberg
        s = var = 0.0
        used = 0
        for v in vs:
            if v.get("copies") is None or v.get("eur") is None or v.get("effect") is None:
                continue
            w, f = v["effect"], v["eur"]
            s += w * (v["copies"] - 2 * f)
            var += 2 * f * (1 - f) * w * w
            used += 1
        meta = vs[0] if vs else {}
        out["studies"][key] = {"accession": acc, "trait": meta.get("trait"), "sample": meta.get("sample"),
                               "pmid": meta.get("pmid"), "author": meta.get("author"), "year": meta.get("year"),
                               "leads": vs, "used": used, "z": round(s / math.sqrt(var), 3) if var > 0 else None}
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "endometriosis.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(path, {k: (len(v["leads"]), v["used"], v["z"]) for k, v in out["studies"].items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dna", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    person(a.dna, a.out_dir)
