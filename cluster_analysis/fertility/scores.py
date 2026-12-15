"""Polygenic scores for the fertility module's reproductive traits, chosen by a fixed rule.

    python -m cluster_analysis.fertility.scores                      # select -> cluster_analysis/fertility/scores.json
    python -m cluster_analysis.fertility.scores --only shbg          # select these traits again, keep the rest as written
    python -m cluster_analysis.fertility.scores --impact             # only the GWAS impact, into the scores.json written
    python -m genome.pgs_reference fetch <ids>                       # the scoring files (ids printed by select)
    python -m genome.pgs_reference build --set fertility <ids>       # once: the European reference for them (D:)
    python -m cluster_analysis.profiles run --steps fertility        # score each female profile -> fer_* files

score_traits.json chooses the traits. The rule picks the score, per trait:
  1. A PGS Catalog score qualifies when it is reported for that trait (the reported-trait pattern of
     score_traits.json, so "Length of menstrual cycle" and not "Irregular menstrual cycle/bleeding"), was developed in
     people of European ancestry only (variant or training samples: the ancestry of the reference the person is placed
     against), has a GRCh38 harmonised scoring file, and has been evaluated on the trait itself.
  2. Qualifying scores are ranked by the variance in the trait they explain, the best on-trait evaluation in the
     Catalog. Only measures of the score's own share count: partial r (squared), partial R², incremental R², R² with
     no covariates. A plain R² is used only for a score that reports none of these, and ranks after those that do:
     it can be the whole model's (one fibroid score: R² 0.19 with covariates, 0.004 for the score alone). Ties: more
     evaluations, then the larger development sample, then the lower PGS id.
  3. If the best explains less than MIN_R2 of the trait (or no score qualifies), the trait is scored from the lead
     variants of one GWAS Catalog study instead (nutrition.py: anchor_study, European, the most lead variants with a
     signed effect, then the largest), so a weak score never stands in for a strong GWAS. An odds ratio counts as a
     signed effect (ln OR): most of these traits are case-control studies, which report odds ratios without the
     "increase"/"decrease" the Catalog gives a beta.
  4. A trait with a sample pattern in score_traits.json (SHBG: women) is scored only from GWAS Catalog studies whose
     sample matches it, and the pattern goes into its marker so nutrition.py scores from the same studies. Its
     reported-trait pattern keeps out the PGS Catalog scores not reported for that sample, so a both-sexes score never
     stands in for a women-only study. Step 3's rule then picks among the matching studies.
Unlike the cancer rule there is no cap on the number of variants: the reference (genome/pgs_reference.py) scores
genome-wide scores on the same variants for the person and the 525 European founders, and a genome-wide score is often
the stronger one (signal over size). No score is chosen by hand: running this again picks the same ones until the
Catalogs change.
"""
import json
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TRAITS = os.path.join(HERE, "score_traits.json")
OUT = os.path.join(HERE, "scores.json")
API = "https://www.pgscatalog.org/rest"
H = {"User-Agent": "DNA-Analyzer (research; github.com/Lyceriuss/DNA-Analyzer)"}
MIN_R2 = 0.005            # half a percent of the trait's variance
OWN_SHARE = re.compile(r"partial|incremental|no covariates", re.I)


def get(url):
    for _ in range(5):
        r = requests.get(url, headers=H, timeout=60)
        if r.status_code in (429, 503):
            time.sleep(30)
            continue
        r.raise_for_status()
        time.sleep(0.7)  # the Catalog asks for at most 100 requests a minute
        return r.json()
    r.raise_for_status()


def paged(url):
    out = []
    while url:
        j = get(url)
        out += j["results"]
        url = j.get("next")
    return out


def ancestries(s):
    return sorted({x.get("ancestry_broad") for x in (s.get("samples_variants") or []) + (s.get("samples_training") or [])})


def eligible(s, reported):
    return (re.search(reported, s.get("trait_reported") or "", re.I) is not None
            and ancestries(s) == ["European"]
            and bool(((s.get("ftp_harmonized_scoring_files") or {}).get("GRCh38") or {}).get("positions")))


def development_size(s):
    return sum(x.get("sample_number") or 0 for x in (s.get("samples_variants") or []) + (s.get("samples_training") or []))


def variance_explained(perf):
    """(own, r2, metric): the best share of the trait the score explains across its evaluations. own is False when
    only a plain R² was reported."""
    best = {True: (0.0, None), False: (0.0, None)}
    for x in perf:
        pm = x.get("performance_metrics") or {}
        for m in (pm.get("effect_sizes") or []) + (pm.get("class_acc") or []) + (pm.get("othermetrics") or []):
            name, est = m.get("name_short") or "", m.get("estimate")
            if est is None:
                continue
            full = f"{name} {m.get('name_long') or ''}"
            if re.search(r"partial", full, re.I) and re.search(r"\br\b|correlation", full, re.I) and not re.search(r"R2|R²", name):
                r2, own = est * est, True
            elif re.search(r"R2|R²", name) and OWN_SHARE.search(full):
                r2, own = est, True
            elif name in ("R²", "R2"):
                r2, own = est, False
            else:
                continue
            if r2 > best[own][0]:
                best[own] = (r2, name)
    if best[True][1]:
        return True, *best[True]
    return False, *best[False]


def select(trait):
    scores = {}
    for t in trait["ids"]:
        for s in paged(f"{API}/score/search?trait_id={t}&include_children=0&limit=250"):
            scores[s["id"]] = s
    ranked = []
    for s in scores.values():
        if not eligible(s, trait["reported"]):
            continue
        perf = [x for x in paged(f"{API}/performance/search?pgs_id={s['id']}&limit=250")
                if re.search(trait["reported"], x.get("phenotyping_reported") or "", re.I)]
        if not perf:
            continue
        own, r2, metric = variance_explained(perf)
        if metric is None:
            continue
        pubs = len({(x.get("publication") or {}).get("id") for x in perf})
        ranked.append({"key": (not own, -r2, -len(perf), -development_size(s), s["id"]), "s": s, "r2": r2, "metric": metric,
                       "own": own, "pubs": pubs, "evals": len(perf)})
    ranked.sort(key=lambda r: r["key"])
    return ranked, len(scores)


def lead_study(trait):
    """The GWAS Catalog study nutrition.py would score the trait from (the same rule), for the printout."""
    sys.path.insert(0, ROOT)
    from cluster_analysis.nutrition import nutrition
    rows = nutrition.gwas_rows(set(trait["ids"]), odds=True)
    if trait.get("sample"):     # rule 4: only the studies of that sample (women only, say)
        rows = [r for r in rows if re.search(trait["sample"], r.get("sample") or "", re.I)]
    study, leads = nutrition.anchor_study(rows) if rows else (None, [])
    return study, leads


def impact(trait):
    """The trait's GWAS impact, the same way as every trait model's (inheritance/gwas_impact.py): the share of the
    differences between people the lead variants of its GWAS study explain, the sum of chi2/N over them, with the
    trait's place among all scored traits. Taken from the study nutrition.py would score the trait from (anchor_study),
    also for a trait scored from a PGS Catalog score: it says how much the trait's strongest variants explain, and the
    score's own share is reported beside it."""
    sys.path.insert(0, ROOT)
    import bisect
    from cluster_analysis.inheritance import gwas_impact
    study, leads = lead_study(trait)
    if not leads:
        return None
    ml = gwas_impact.mlogs({study})
    chis = [gwas_impact.chi2_of(ml[(study, l["rsid"])]) for l in leads if (study, l["rsid"]) in ml]
    n = gwas_impact.sample_size(leads[0].get("sample"))
    if not chis or not n:
        return None
    r2 = sum(chis) / n
    out = {"pct": round(100 * min(r2, 1.0), 2), "study": study, "leads": len(leads), "with_p": len(chis), "n": n,
           "case_control": bool(re.search(r"\bcases?\b", leads[0].get("sample") or "")),
           "author": leads[0].get("author"), "year": leads[0].get("year"), "pmid": leads[0].get("pmid"),
           "flag": "the strongest variants sum past half the variance, so the study's statistics don't fit this sum" if r2 >= 0.5 else None}
    ranked = sorted(v["r2_lead"] for v in gwas_impact.load().values() if not v.get("flag"))
    if ranked and not out["flag"]:
        out["rank_pct"] = round(100 * bisect.bisect_left(ranked, r2) / len(ranked), 1)
    return out


def add_impact():
    """--impact: the GWAS impact into the scores.json already written, without asking the PGS Catalog again."""
    conf = {t["id"]: t for t in json.load(open(TRAITS, encoding="utf-8"))["traits"]}
    data = json.load(open(OUT, encoding="utf-8"))
    for t in data["tests"]:
        t["selected"]["impact"] = impact(conf[t["id"]])
        i = t["selected"]["impact"] or {}
        print(f"{t['name']}: {i.get('pct')}% from {i.get('leads')} leads of {i.get('study')} ({i.get('author')} {i.get('year')}), higher than {i.get('rank_pct')}% of traits")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main():
    if "--impact" in sys.argv:
        return add_impact()
    conf = json.load(open(TRAITS, encoding="utf-8"))
    only = None
    if "--only" in sys.argv:    # select these traits again and keep the others as scores.json holds them
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        kept = {t["id"]: t for t in json.load(open(OUT, encoding="utf-8"))["tests"]}
    tests, ids = [], []
    for tr in conf["traits"]:
        if only is not None and tr["id"] not in only:
            if tr["id"] in kept:
                tests.append(kept[tr["id"]])
            continue
        ranked, seen = select(tr)
        for r in ranked[:5]:
            s, pub = r["s"], r["s"].get("publication") or {}
            print(f"  {tr['id']:13s} {s['id']} {s['variants_number']:>9,} variants  {pub.get('firstauthor')} "
                  f"{(pub.get('date_publication') or '')[:4]}  R² {r['r2']:.4f} ({r['metric']}{'' if r['own'] else ', plain'}),"
                  f" {r['evals']} evaluations")
        best = ranked[0] if ranked else None
        words = {"more": tr["more"], "less": tr["less"], "average": tr["average"]}
        test = {"id": tr["id"], "name": tr["name"], "group": "Fertility", "track": tr["track"], "sex": "female", "words": words}
        if best and best["r2"] >= MIN_R2:
            s, pub = best["s"], best["s"].get("publication") or {}
            ids.append(s["id"])
            test["markers"] = [{"id": s["id"].lower(), "name": s.get("trait_reported") or tr["name"], "traits": tr["ids"],
                                "higher": tr["higher"], "pgs_ref": s["id"]}]
            test["selected"] = {"kind": "pgs", "candidates": len(ranked), "in_catalog": seen, "r2": round(best["r2"], 4),
                                "metric": best["metric"], "evaluations": best["evals"], "variants": s["variants_number"],
                                "publication": {"author": pub.get("firstauthor"), "year": (pub.get("date_publication") or "")[:4],
                                                "pmid": pub.get("PMID")}}
            print(f"{tr['name']}: {s['id']}, R² {best['r2']:.3f} ({len(ranked)} of {seen} Catalog scores qualify)\n")
        else:
            study, leads = lead_study(tr)
            if not leads:
                print(f"{tr['name']}: no Catalog score of R² >= {MIN_R2} and no GWAS study with signed leads: left out\n")
                continue
            l0 = leads[0]
            test["markers"] = [{"id": tr["id"], "name": tr["name"], "traits": tr["ids"], "higher": tr["higher"]}]
            if tr.get("sample"):
                test["markers"][0]["sample"] = tr["sample"]
            test["selected"] = {"kind": "gwas", "candidates": len(ranked), "in_catalog": seen,
                                "best_catalog_r2": round(best["r2"], 4) if best else None, "study": study, "leads": len(leads),
                                "publication": {"author": l0.get("author"), "year": l0.get("year"), "pmid": l0.get("pmid")}}
            why = f"best Catalog score R² {best['r2']:.4f} < {MIN_R2}" if best else "no Catalog score qualifies"
            print(f"{tr['name']}: lead variants of {study} ({l0.get('author')} {l0.get('year')}, {len(leads)} leads); {why}\n")
        test["selected"]["impact"] = impact(tr)
        tests.append(test)
    data = {"about": "Polygenic scores for the fertility module's reproductive traits, read by nutrition.py --config "
                     "cluster_analysis/fertility/scores.json --prefix fer (profiles.py run --steps fertility). Written by "
                     "cluster_analysis/fertility/scores.py by a fixed rule (see its docstring) for the traits score_traits.json "
                     "chooses; don't edit by hand. A marker with pgs_ref is a PGS Catalog score placed by rank among the 1000 "
                     "Genomes European founders (genome/pgs_reference.py, set 'fertility'); one without is scored from the lead "
                     "variants of one GWAS Catalog study. odds_ratios: the GWAS Catalog's odds ratios count as signed "
                     "effects (ln OR), as most of these traits are case-control studies (nutrition.gwas_rows).",
            "odds_ratios": True,
            "tests": tests}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"Wrote {OUT}")
    if ids:
        print(f"\npython -m genome.pgs_reference fetch {' '.join(ids)}\n"
              f"python -m genome.pgs_reference build --set fertility {' '.join(ids)}")


if __name__ == "__main__":
    main()
