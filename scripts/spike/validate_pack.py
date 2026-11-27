"""The imputation pack against the full panel: a 1000 Genomes sample (public) left out of the reference, imputed from a
chip layout's positions with Beagle on the full panel and on the pack (build_pack.py), both scored against the sample's
own panel genotypes at the pack's positions (which hold every position the analysis reads).

    python scripts/spike/validate_pack.py                                   # HG00096, MyHeritage layout, chr1-22 and X
    python scripts/spike/validate_pack.py --sample HG00097 --layout gsa X   # a woman, 23andMe's chip, only the X

Layouts: myheritage (the measured rows of HG00096's imputed CSV), gsa (Illumina GSA v3: 23andMe v5) and omni (Illumina
OmniExpress-24: AncestryDNA), the last two from the public manifests in data/reference/chips/download, lifted to GRCh38.
The chip genotypes are the sample's own panel genotypes at those positions; a man's X between the PARs is written as
two copies, as chips write it and genome/impute.py passes it on. Haploid calls are scored on the 0/2 scale.
Writes D:/DNA-Analyzer-build/pack/validate/<sample>_<layout>/. Public data only."""
import argparse, glob, gzip, json, os, subprocess, sys, time
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
PACK = os.environ.get("DNA_PACK_DIR", r"D:\DNA-Analyzer-build\pack")
FULL = r"D:\DNA-Analyzer-reference\1kGP_high_coverage_GRCh38\bref3"
MAP = os.path.join(ROOT, "data", "reference", "imputation", "plink.chrchr{c}.GRCh38.map")
JAR = os.path.join(ROOT, "data", "reference", "imputation", "beagle.jar")
CSV = os.path.join(ROOT, "data", "output", "imputation", "HG00096", "1kgp_hc", "MyHeritage_raw_dna_data_HG00096.imputed.csv")
CHIPS = os.path.join(ROOT, "data", "reference", "chips", "download")
MANIFEST = {"gsa": "GSA-24v3-0-A1-manifest-file-csv.zip", "omni": "infinium-omniexpress-24-v1-3-a1-manifest-file-csv.zip"}
X_PARTS = [("chrX_par1", 1, 2781479), ("chrX", 2781480, 155701382), ("chrX_par2", 155701383, 156040895)]


def chip_positions(layout):
    """{chrom: set of GRCh38 positions} the layout measures."""
    pos = {}
    if layout == "myheritage":
        for line in open(CSV, encoding="utf-8"):
            if line[0] == "#" or line.startswith("RSID"):
                continue
            p = line.rstrip("\n").replace('"', "").split(",")
            if p[4] == "measured":
                pos.setdefault(p[1], set()).add(int(p[2]))
        return pos
    from genome import sample_person
    for c, rows in sample_person.layout(os.path.join(CHIPS, MANIFEST[layout])).items():
        pos[c] = {p38 for _, _, p38, _ in rows if p38}
    return pos


def parts(c):
    if c == "X":
        return [(n, a, b) for n, a, b in X_PARTS]
    return [(f"chr{c}", None, None)]


def truth_and_target(part, sample, chip, out):
    """The sample's panel genotypes at the pack's positions of one part ({pos: alt copies, 0-2, a man's X 0/2}), its
    alleles, and its chip calls as an unphased VCF."""
    truth, alleles, n = {}, {}, 0
    tgt = os.path.join(out, f"target.{part}.vcf")
    with gzip.open(os.path.join(PACK, f"{part}.vcf.gz"), "rt") as f, open(tgt, "w", newline="\n") as tv:
        tv.write("##fileformat=VCFv4.2\n##FORMAT=<ID=GT,Number=1,Type=String,Description=\"Genotype\">\n"
                 f"#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tTARGET\n")   # not the sample's name: Beagle excludes it
        si = None
        for line in f:
            if line.startswith("##"):
                continue
            if line.startswith("#CHROM"):
                si = line.rstrip("\n").split("\t").index(sample)
                continue
            p = line.rstrip("\n").split("\t")
            pos, ref, alt = int(p[1]), p[3], p[4]
            gt = p[si].split(":")[0].replace("|", "/").split("/")
            if "." in gt:
                continue
            copies = sum(int(x) for x in gt) * (2 if len(gt) == 1 else 1)
            truth[pos] = copies
            alleles[pos] = (ref, alt)
            if pos in chip and len(ref) == 1 and len(alt) == 1:
                tv.write(f"{p[0]}\t{pos}\t.\t{ref}\t{alt}\t.\tPASS\t.\tGT\t{('0/0', '0/1', '1/1')[copies]}\n")
                n += 1
    return truth, alleles, tgt, n


def beagle(c, part, ref, tgt, tag, out, sample, threads):
    dst = os.path.join(out, f"{tag}.{part}")
    if not os.path.exists(dst + ".vcf.gz"):
        with open(os.path.join(out, "exclude.txt"), "w") as f:
            f.write(sample + "\n")
        r = subprocess.run(["java", "-Xmx12g", "-jar", JAR, f"gt={tgt}", f"ref={ref}", f"map={MAP.format(c=c)}", f"out={dst}",
                            f"excludesamples={os.path.join(out, 'exclude.txt')}", f"nthreads={threads}", "gp=true"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"Beagle failed on {tag} {part}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    ds = {}
    with gzip.open(dst + ".vcf.gz", "rt") as f:
        for line in f:
            if line[0] == "#":
                continue
            p = line.rstrip("\n").split("\t")
            fmt, v = p[8].split(":"), p[9].split(":")
            gt = v[0].replace("|", "/").split("/")
            d = float(v[fmt.index("DS")]) if "DS" in fmt else sum(int(x) for x in gt)
            ds[(int(p[1]), p[3], p[4])] = d * (2 if len(gt) == 1 else 1)
    return ds


def score(rows):
    if not rows:
        return {}
    a = np.array(rows)
    t, d = a[:, 0], a[:, 1]
    het = t == 1
    return {"positions": len(a), "exact": round(float((np.rint(d) == t).mean()), 4),
            "r2": round(float(np.corrcoef(d, t)[0, 1] ** 2), 4) if t.std() > 0 else None,
            "non-ref found": round(float(((np.rint(d) > 0) & (t > 0)).sum() / max(1, (t > 0).sum())), 4),
            "het exact": round(float((np.rint(d[het]) == 1).mean()), 4) if het.any() else None}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chroms", nargs="*", default=[str(i) for i in range(1, 23)] + ["X"])
    ap.add_argument("--sample", default="HG00096")
    ap.add_argument("--layout", default="myheritage", choices=["myheritage", *MANIFEST])
    ap.add_argument("--threads", type=int, default=6)
    args = ap.parse_args()
    out = os.path.join(PACK, "validate", f"{args.sample}_{args.layout}")
    os.makedirs(out, exist_ok=True)
    chip = chip_positions(args.layout)
    rows = {(tag, grp): [] for tag in ("full", "pack") for grp in ("autosomes", "X", "autosomes imputed only", "X imputed only")}
    measured = {"autosomes": 0, "X": 0}
    for c in args.chroms:
        grp = "X" if c == "X" else "autosomes"
        for part, a, b in parts(c):
            t0 = time.time()
            truth, alleles, tgt, n = truth_and_target(part, args.sample, chip.get(c, set()), out)
            measured[grp] += n
            if not n:
                print(f"{part}: no chip positions, skipped", flush=True)
                continue
            pack_ref = os.path.join(PACK, f"{part}.bref3")
            for tag, ref in (("full", os.path.join(FULL, f"{part}.bref3")), ("pack", pack_ref)):
                ds = beagle(c, part, ref, tgt, tag, out, args.sample, args.threads)
                for pos, t in truth.items():
                    d = ds.get((pos, *alleles[pos]))
                    if d is not None:
                        rows[(tag, grp)].append((t, d))
                        if pos not in chip.get(c, ()):
                            rows[(tag, grp + " imputed only")].append((t, d))
            print(f"{part}: {len(truth):,} pack positions, {n:,} measured, {round(time.time() - t0)} s", flush=True)
    summary = {"sample": args.sample, "layout": args.layout, "chip positions measured": measured,
               **{f"{tag} {grp}": score(r) for (tag, grp), r in rows.items() if r}}
    print(json.dumps(summary, indent=1))
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
