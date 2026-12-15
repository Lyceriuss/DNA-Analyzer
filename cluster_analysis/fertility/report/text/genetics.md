# What genetics does to female fertility

Every number in these notes comes from a paper whose record is saved in sources/genetics.json, fetched from PubMed
by fetch.py. Citations read (first author year, PMID). Whether DNA-Analyzer can read a variant comes from the
app's own imputability map (genome/imputability.py, measured on held-out 1000 Genomes people), saved in
sources/readability.json. The notes speak in risk and evidence: what studies measured, in whom, and how large the
effect was.

## In one page

Genes act on female fertility at three very different scales:

- **Whole chromosomes.** A missing or extra X chromosome (Turner syndrome) usually exhausts the ovaries early. Separately,
  a mother's genes influence how often her eggs and embryos end up with the wrong number of chromosomes.
- **Rare single-gene variants.** About a hundred genes can, when broken, stop puberty, empty the ovaries early, or arrest
  the egg or the early embryo: one review lists 107 for the ovaries alone (França 2022). Each is rare. Exome sequencing
  finds a known cause in 18.7% of women with premature ovarian insufficiency (Ke 2023). Many variants once thought to
  cause it on their own turn out to be harmless in large population studies (Shekari 2023).
- **Many common variants with small effects.** The timing of the first period and of the menopause, cycle length, the
  egg reserve (AMH), polycystic ovary syndrome, endometriosis and infertility itself are each shaped by tens to
  hundreds of variants. Summed into a polygenic score, they can separate women at the extremes: the top 1% for early
  menopause carry a risk of premature ovarian insufficiency similar to the best-known single-gene cause (Ruth 2021).

Twin studies put the inherited share of the variation at roughly half to three quarters for menopause timing, PCOS and
endometriosis.

{{chart:h2|Share of the variation explained by inherited factors, from twin and family studies.}}

What a consumer DNA file can read: common variants well, directly or by imputation; very rare variants poorly; repeat
expansions (FMR1) and chromosome counts not at all. The last part of these notes lists what DNA-Analyzer can read today,
with the measured accuracy.

| Scale | What it acts on | Examples |
|---|---|---|
| Common variants, small effects | Timing of menarche and menopause, AMH, cycle length, FSH, testosterone; PCOS, endometriosis, infertility | 1,080 menarche signals (Kentistou 2024), 290 menopause loci (Ruth 2021), PCOS 29 (Moolhuijsen 2026), endometriosis 42 (Rahmioglu 2023), infertility 25 (Venkatesh 2025) |
| Rare variants, large effects | Puberty, the egg reserve, the egg and early embryo | Hypogonadotropic hypogonadism genes, POI genes, FMR1 premutation, TUBB8, ZP1, ZP2, ZP3, NLRP5, PATL2 |
| Chromosomes | The ovary's lifespan; the embryo's chromosome count | Turner syndrome; PLK4 and SMC1B variants in the mother |


{{chart:loci|The number of known loci grows with the number of people studied. Genome-wide significant loci or signals against the number of people studied, per trait and study. Both axes log.}}

## Reproductive lifespan: when it starts and when it ends

### Menopause timing

Heritability of the age at natural menopause was 63% in 628 twin pairs (Snieder 1998, PMID 9626112) and 71–72% in
Dutch twins, 85–87% among sisters (de Bruin 2001, PMID 11527915).

In about 70,000 women, Day and colleagues found 44 regions with common variants and two with rare missense variants of
large effect. DNA damage response genes stood out, including the first common coding variant in BRCA1 linked to any
complex trait, and signals near genes for delayed puberty linked the start and the end of reproductive life. Mendelian
randomisation supported a causal effect of later menopause on breast cancer, about 6% more risk per year, probably
through longer exposure to sex hormones (Day 2015, PMID 26414677).

With about 200,000 women of European ancestry, Ruth and colleagues identified 290 genetic determinants of ovarian ageing.
Women in the top 1% of genetic susceptibility had a risk of premature ovarian insufficiency equal to that of carriers
of the FMR1 premutation. The loci implicate a broad range of DNA damage response processes, which act across the life
course to set both the size of the reserve and the speed at which it is used; manipulating these pathways in mice
increased fertility and extended reproductive life. In causal analyses, a longer reproductive life improved bone
health and lowered the risk of type 2 diabetes but raised the risk of hormone-sensitive cancers (Ruth 2021,
PMID 34349265).

Rare protein-coding variants in 106,973 UK Biobank women added genes with effects about five times larger than the
common ones: ETAA1, ZNF518A, PNPLA8, PALB2 and SAMHD1. Protein-truncating variants in ZNF518A brought the menopause
5.61 years earlier and the first period 0.56 years later. Damaging SAMHD1 variants extended reproductive life and raised
all-cause cancer risk in both sexes. In 8,089 sequenced trios, variants for earlier ovarian ageing went with more
maternally derived new mutations in the child, a finding not replicated in the deCODE data (Stankovic 2024,
PMID 39261734).

The cancer genes run both ways. The pathogenic CHEK2 c.1100delC variant goes with a later menopause: 51.8 years in 661
carriers against 50.3 in non-carrier relatives and 49.6 in unrelated women, 1.5–2.2 years later after adjustment; the
GWAS estimate had been 3.49 years (Schreurs 2026, PMID 41690710). For BRCA1 and BRCA2, Titus found lower AMH in young
BRCA1 carriers (PMID 23408054), but two meta-analyses found no overall difference in AMH, antral follicle count or
response to stimulation; carriers tended to have fewer primordial follicles and an earlier menopause (Cordeiro Mitchell
2020, PMID 32212026; Hu 2020, PMID 32498931).

Mendelian randomisation studies, reviewed by Zhang 2023 (PMID 37766689), find causal roles for higher BMI, early
menarche, early first birth and autoimmune thyroid disease in an earlier menopause, and an earlier menopause causing
osteoporosis, fractures and type 2 diabetes; a later one raises blood pressure and the risk of breast, endometrial and
some ovarian cancers.

### Puberty timing

The heritability of age at menarche was 45% in Snieder's twins (PMID 9626112). The first GWAS found variants near LIN28B
on chromosome 6: rs314280[T] delays menarche by 1.2 months per copy (Sulem 2009, PMID 19448622). In about 370,000 women,
Day found 389 independent signals, explaining 7.4% of the variation (about a quarter of the heritability), with rare
variants near the imprinted genes MKRN3 and DLK1 acting when inherited from the father; earlier puberty raised the
risk of breast and endometrial cancer independently of BMI (Day 2017, PMID 28436984).

The latest analysis, of about 800,000 women of several ancestries, found 1,080 signals explaining 11% of the variation.
Women in the top and bottom 1% of polygenic risk had about 11 and 14 times the risk of delayed and early puberty. Rare
loss-of-function variants in ZNF483 cancelled the effect of the polygenic score; GPR83, which amplifies the nutritional
sensor MC3R, was implicated; and signals shared with menopause timing at DNA damage response genes suggest the ovarian
reserve may signal to the brain to start puberty (Kentistou 2024, PMID 38951643).

### Which variants govern the reserve itself

AMH, the blood marker of the reserve, has its own genetics. In 3,344 women aged 44–48, one variant reached genome-wide
significance: rs16991615, a missense variant in MCM8 already known for menopause timing, with 0.26 standard deviations
higher AMH per copy. Each year of genetically earlier menopause went with 0.18 SD lower AMH (Ruth 2019,
PMID 30649302). In 7,049 women, four loci: MCM8, AMH itself, TEX41 and CDCA7. The strongest was a missense variant in
AMH (rs10417628), which may lower what some assays detect rather than the hormone itself; AMH and menopause timing
share most of their genetics (genetic correlation 0.82) (Verdiesen 2022, PMID 35274129).

A polygenic score for menopause timing predicted the response to IVF stimulation in 435 women: each standard deviation
towards a later menopause gave 0.95 more follicles, and only 31% of this ran through AMH; the score did not predict
ongoing pregnancy (van Zwol-Janssens 2026, PMID 42066436).

## Hormones and the cycle

### FSHB: one variant, many outcomes

The T allele of rs10835638 (c.-211G>T), in the promoter of the FSH beta subunit, lowers FSH. In 63,350 UK Biobank women
each copy lengthened the cycle by about a day, delayed the menopause by 0.13 years, raised the odds of having no
children (1.06) and lowered the odds of endometriosis (0.79). In a GWAS of cycle length, only variants near FSHB reached
significance (Ruth 2016, PMID 26732621). A larger cycle-length GWAS (44,871 women) confirmed FSHB and added GNRH1, PGR,
NR5A2 and INS-IGF2 (Laisk 2018, PMID 30202859).

FSHB also appears in twinning: rs11031006-G near FSHB raised the chance of a mother having non-identical twins by 18%
per copy and rs17293443-C in SMAD3 by 9%. The FSHB allele went with higher FSH, earlier menarche, earlier first child,
more children, lower PCOS risk and earlier menopause (Mbarek 2016, PMID 27132594): the same allele goes with both
more twins and an earlier menopause.

### Testosterone and the other sex hormones

Using 2,571 genetic associations in 425,097 UK Biobank participants, genetically higher testosterone in women raised the
risk of type 2 diabetes (odds ratio 1.37 per SD) and PCOS (1.51), and of breast and endometrial cancer; its genetics
differ between women and men (Ruth 2020, PMID 32042192).

### Infertility as a trait

The largest infertility GWAS (42,629 cases, 740,619 controls in seven cohorts) found 25 risk loci in women and men and up
to 269 loci for FSH, LH, oestradiol and testosterone. Women carrying rare testosterone-lowering variants in some genes
were at higher risk of infertility, yet there was no genome-wide genetic correlation between female infertility and the
hormones. Infertility was genetically correlated with endometriosis and PCOS, with little overlap with obesity, and
directional selection may explain why its risk alleles persist (Venkatesh 2025, PMID 40229599).

Genetic studies of reproductive behaviour point the same way: 12 loci for age at first birth and number of children in
about 250,000–343,000 people (Barban 2016, PMID 27798627), and 43 for number of children or childlessness in 785,604,
spanning puberty timing, sex hormones, endometriosis and menopause. Missense variants in ARHGAP27 went with more children
but a shorter reproductive life, a trade-off between intensity and length (Mathieson 2023, PMID 36864135).

## Conditions with a strong genetic part

### Polycystic ovary syndrome

PCOS affects 5–20% of women of reproductive age depending on the criteria, with heritability as high as 70%
(Mykhalchenko 2017, PMID 28602111). The largest European GWAS (10,074 cases, 103,164 controls) confirmed 11 loci and
added 3 (near PLGRKT, ZBTB16 and MAPRE1); the genetics were the same whichever diagnostic criteria were used. The
variants were tied to excess androgens, gonadotropin regulation and testosterone; Mendelian randomisation found causal
roles for BMI, fasting insulin, menopause timing, depression and male-pattern balding (Day 2018, PMID 30566500). A
bidirectional analysis found that higher BMI causes PCOS (odds ratio 2.03 in its main analysis), and PCOS raises BMI
slightly in turn (Fang 2024, PMID 38943662). Reviews of these studies add testosterone, fasting
insulin and SHBG as causes, and find no direct causal effect of PCOS on type 2 diabetes, coronary disease or stroke
(Zhu 2022, PMID 34669940).

### Endometriosis

Heritability was 51% in Treloar's 1999 Australian twin study (as reviewed by Montgomery 2026, PMID 42695929). The
largest GWAS (60,674 cases, 701,926 controls, European and East Asian) found 42 loci with 49 signals, explaining up to
5% of the variation; effects were largest for stage 3/4 disease driven by ovarian endometriosis, several genes act on
pain perception, and endometriosis shares genetics with 11 pain conditions including migraine and multisite chronic
pain, and with asthma and osteoarthritis (Rahmioglu 2023, PMID 36914876). By 2026, GWAS had mapped 80 risk factors, five
of them in genes regulating gonadotropin release and oestrogen action, the pathway current drugs target (Montgomery
2026, PMID 42695929). The FSH-lowering FSHB allele protects (Ruth 2016).

## Premature ovarian insufficiency and single-gene causes

### How much is monogenic

Whole-exome sequencing of 1,030 women with POI found pathogenic or likely pathogenic variants in 59 known POI genes in
18.7% of them, and an excess of loss-of-function variants in 20 more genes (in gonad development, meiosis, and follicle
growth and ovulation), for 23.5% in total; the genetic share was higher in women whose periods never started (Ke 2023,
PMID 36732629). França's review lists 107 genes, 34 of them in syndromes, most of the rest in ovarian development and
meiosis or DNA repair (França 2022, PMID 34794894).

Large population data temper this. In 104,733 UK Biobank women, 1.14% of whom reported a natural menopause before 40,
99.9% (13,699 of 13,708) of protein-truncating variants in previously reported POI genes were found in reproductively
healthy women: there was little support for any dominant single-copy effect. Only a few genes showed effects of one
broken copy: TWNK (1.54 years earlier menopause) and SOHLH2 (3.48 years). Most POI is likely oligogenic or polygenic
(Shekari 2023, PMID 37349538).

### FMR1: the best-known cause, revised

The FMR1 gene carries a CGG repeat. Women with a premutation (55–200 repeats) have been reported to develop
fragile X-associated POI in 20–30% of cases; in 1,668 women, the risk peaked at 70–100 repeats (highest at 85–89) and
was not significantly raised below 65 or above 120 (Allen 2021, PMID 33927378). In 92,000 UK Biobank women, only 6.9%
of 518 premutation carriers reported POI; risk rose continuously from about 36 repeats with no clear threshold, and
repeat length predicted POI less well than a polygenic score for menopause timing (AUC 0.60 against 0.64), with RAD52 a
possible modifier (Morbey 2026, PMID 42001465). Intermediate repeat lengths (45–54) showed a minimal effect on IVF
outcomes (Pastore 2019, PMID 30711457).

### Chromosomal: Turner syndrome

Turner syndrome affects about 1 in 2,500 girls: half have a 45,X karyotype, the rest mosaicism or a structurally altered
X. Germ cells are lost faster; about 30% of girls have some pubertal development, 10–20% a first period and 2–8% a
spontaneous pregnancy (Porcu 2023, PMID 38116311). In 480 French women, 5.6% had spontaneous pregnancies, predicted by a
spontaneous first period and a mosaic karyotype; 30.8% of these pregnancies miscarried against 15% in the general
population (Bernard 2016, PMID 26874361).

### Syndromic and other single genes

FOXL2 mutations cause blepharophimosis-ptosis-epicanthus inversus syndrome, an eyelid malformation with ovarian failure
(De Baere 2005, PMID 16208278). Variants in BMP15 and GDF9, oocyte growth factors, are rare causes (Laissue 2006,
PMID 16645022).

### When puberty does not start: hypogonadotropic hypogonadism

In normosmic congenital hypogonadotropic hypogonadism, where the brain–pituitary signal is missing, a gene diagnosis is
reached in 23.2% of patients worldwide: FGFR1 6.4%, GNRHR 4.3%, PROKR2 3.6%, TACR3 1.8%, CHD7 1.6%, KISS1R 1.4%,
GNRH1 1.4%, others under 1%; the leading gene differs by region (Patil 2022, PMID 35133534).

### When the egg or early embryo fails

A small group of genes acts inside the egg (Guerri 2019, PMID 31577258):

| Gene | What fails | Source |
|---|---|---|
| TUBB8 | The egg's spindle cannot form; maturation arrests at meiosis I. Dominant-negative mutations in 7 of 24 families | Feng 2016, PMID 26789871 |
| ZP1, ZP2, ZP3 | The zona pellucida, the egg's coat: degenerate eggs, empty follicles, failed IVF | Zhou 2019, PMID 30810869 |
| NLRP2, NLRP5, TLE6, PADI6, KHDC3L, OOEP | The subcortical maternal complex: maturation, fertilisation or early embryo arrest | Tong 2022, PMID 35946397 |
| PATL2, WEE2 | Egg degeneration and fertilisation failure | Liu 2024, PMID 39476306 |

These are found by sequencing women whose eggs or embryos repeatedly fail in IVF; each is very rare.

## The mother's genes and the embryo's chromosomes

Aneuploidy is the leading cause of pregnancy loss, often tracing to errors in the egg's divisions (Carioscia 2026). In IVF embryos, maternal
variants spanning PLK4, a gene for centriole duplication, were associated with aneuploidy of mitotic origin (errors in
the embryo's first divisions), and mothers with the high-risk genotype contributed fewer embryos reaching day 5
(McCoy 2015, PMID 25859044). In 139,416 tested embryos from 22,850 sets of parents, fewer crossovers went with
aneuploidy; a common haplotype spanning the meiotic cohesin SMC1B was associated with both crossover count and maternal
meiotic aneuploidy, as were C14orf39, CCNB1IP1 and RNF212 (Carioscia 2026, PMID 41565805). These are the first common
variants known to shift the egg's chromosome error rate, the process that drives the fall in fertility with age.

## Pregnancy loss

Inherited thrombophilia in 89 studies (30,254 people): factor V Leiden raised the odds of recurrent pregnancy loss to
2.44, the prothrombin G20210A variant to 2.08 and protein S deficiency to 3.45; antithrombin and protein C deficiency
showed no association. Only 39 studies controlled for confounders and heterogeneity was high (Liu 2021, PMID 33575779).

MTHFR is less clear. One meta-analysis of 124 studies found C677T associated with recurrent loss (odds ratio 1.43,
dominant model), along with A1298C, PAI-1 4G/5G and others (Wen 2023, PMID 37248348); another found the TT genotype
associated in Asian women (1.66) but not in women of European ancestry (1.27, interval 0.91–1.76) (Wu 2012,
PMID 22313097).

The ESHRE 2022 guideline on recurrent pregnancy loss holds 62 evidence-based recommendations, 80% of them resting on low
or very low quality evidence, and names investigations and treatments not to use for lack of evidence (Bender Atik
2023, PMID 36873081).

{{chart:forest|Odds ratios with 95% confidence intervals for genetic and related factors and the outcome named on each row.}}

Other associations: women with infertility had 3.5 times the odds of coeliac disease, and with unexplained infertility
6 times (Singh 2016, PMID 25564410). For implantation failure in IVF, single HLA-G polymorphisms were not associated in
the general population, with some associations by ancestry (Hu 2022, PMID 36532068). In pregnancy itself, low GDF15
before pregnancy raises the risk of hyperemesis gravidarum, the most severe form of pregnancy sickness (Fejzo 2024,
PMID 38092039).

## Response to fertility drugs

FSH receptor variants change the response to stimulation a little. In 368 young women given the same fixed dose,
carriers of the G allele of FSHR rs6166 had 1.47 fewer eggs retrieved and those with the A allele of rs1394205 1.69
fewer; the authors judged the effect of minimal clinical relevance, and the FSHB variant was too rare there to analyse
(Polyzos 2021, PMID 33889959). A meta-analysis of rs6166 found carriers of the S (Ser680) allele more likely to
hyper-respond (odds ratio 1.47) (Pabalan 2014, PMID 25526787). An LHCGR variant (rs2293275) has been used to choose LH supplementation in one retrospective study
(Ga 2021, PMID 34046009).

## What a consumer DNA file can read

A genotyping chip measures a few hundred thousand chosen positions; imputation fills in millions more from a reference
panel. Both work well for common variants and poorly for very rare ones. In 49,908 UK Biobank participants, chip calls
matched sequencing above 99% for common variants; for variants rarer than 1 in 100,000, only 16% of chip calls were
confirmed, and for BRCA1/2 pathogenic variants the chip had 34.6% sensitivity and a 4.2% positive predictive value
(Weedon 2021, PMID 33589468).

DNA-Analyzer measured its own accuracy for each position (chip read directly, or imputed and checked against held-out
1000 Genomes people). The variants named in these notes:

{{table:readable}}

All 16 are readable: 9 directly from the MyHeritage chip and 7 by imputation with measured r² from 0.82 to 1.00.
Outside reach: FMR1 repeat length (a count of repeats, not a single-letter variant; the panel carries none of it),
chromosome counts such as Turner syndrome, and the rare variants in POI and egg genes, which need sequencing.

## The genetics of each fertility archetype

{{numbers:gen}}

The cycle notes organise fertility problems into archetypes. Here each archetype gets its genetic side: what is
inherited, what the DNA can read, and where genetics stops.

### PCOS

Strongly genetic (heritability up to about 70%, see earlier), with 29 loci in Europeans (Moolhuijsen 2026,
PMID 42026183) and 94 across Chinese and European women (Zhao 2025, PMID 41188533). The genes point to the brain
(FSHB and LH), androgen production (DENND1A), AMH signalling and metabolism, and genetically higher BMI, insulin and
testosterone each raise the risk (Dobbie 2023, PMID 37015099; Ruth 2020, PMID 32042192). The reproductive and metabolic
subtypes have their own loci (Dapas 2020, PMID 32574161). PCOS genes act in men too (Zhu 2022, PMID 34969092), and a
look-alike, non-classic CAH, is a recessive single-gene condition (Falhammar 2015, PMID 26082286). FTO, the best-known
obesity gene, was not linked to PCOS itself but to BMI within PCOS in Korean women (Kim 2014, PMID 25086788). PCOS
susceptibility had no effect on childlessness, and its loci tend to delay menopause (Moolhuijsen 2026).

**What the DNA can say:** a PCOS score, the FSHB variants, a testosterone score and the BMI genetics (941 BMI-associated
SNPs in about 700,000 people; Yengo 2018, PMID 30124842).

### Hypothalamic amenorrhea

Not purely "functional": women with hypothalamic amenorrhea carried rare heterozygous variants in genes of congenital
GnRH deficiency (FGFR1, PROKR2, GNRHR, KAL1) (Caronia 2011, PMID 21247312), and more often than controls: 36.8% of
alleles against 27.2% (Delaney 2021, PMID 32870266). This suggests genetic susceptibility to
losing the cycle under diet, exercise or stress. Anorexia nervosa, one route to it, has eight loci and a twin heritability
of 50–60%, with metabolic as well as psychiatric genetic correlations (Watson 2019, PMID 31308545). Monogenic leptin and
leptin receptor deficiency cause severe obesity with hypogonadotropic hypogonadism (Dubern 2012, PMID 22627381;
Dehghani 2018, PMID 29545012).

**What the DNA can say:** little; the rare variants are not reliably called on arrays.

### Low reserve, early menopause and POI

The richest genetic archetype: 290 menopause loci (Ruth 2021), rare variants in DNA repair genes (Ward 2022), and
monogenic and chromosomal causes in a minority of POI (Qin 2015; Shekari 2023). Autoimmune POI has its own genetics: in
autoimmune polyendocrine syndrome type 1 (AIRE), 49.5% of patients had premature menopause (Garelli 2021,
PMID 34003463).

**What the DNA can say:** the menopause score, MCM8 and CHEK2; not FMR1, karyotype or rare POI genes.

### Endometriosis and adenomyosis

42 loci in 60,674 cases, explaining up to 5% of variance, with the largest effects for stage 3–4 (ovarian) disease and
genes linked to pain (Rahmioglu 2023, PMID 36914876). The lesions carry their own acquired mutations: somatic cancer
driver mutations (ARID1A, PIK3CA, KRAS, PPP2R1A) in 26% of deep infiltrating lesions, which almost never become cancer
(Anglesio 2017, PMID 28489996; Koppolu 2021, PMID 33805315). Endometriosis and adenomyosis share this biology: clones of
endometrial epithelial cells with somatic mutations survive outside the cavity or in the muscle (Bulun 2023,
PMID 36925057). Endometriosis shares genetics with depression, ADHD and bipolar disorder, and depression may raise its
risk (Li 2026, PMID 41578317).

**What the DNA can say:** an endometriosis score and the FSHB variant; the somatic mutations are in the lesions, not the
blood.

### Tubal factor

Tubal damage follows infection, and host genetics shapes the infection: about 40% of the variation in the course of
chlamydia infection depends on host factors, including HLA haplotypes linked to tubal infertility (Pintea-Trifu 2023,
PMID 37970191; Morré 2009, PMID 20011689). Complication rates of chlamydia have been overestimated (Paavonen 2012,
PMID 21284529).

**What the DNA can say:** not yet usefully.

### The uterus

Fibroids: 29 loci, somatic MED12 mutations in over 70%, the FH gene in hereditary leiomyomatosis, and a strong ancestry
gradient (Gallagher 2019; Li 2024; Gardie 2011; Baird 2003). Uterine malformations: MRKH and HNF1B (Thomson 2023).

**What the DNA can say:** a fibroid score; not FH or MED12.

### Unexplained infertility

By definition the tests found nothing, and genetics finds little too: the infertility GWAS found 25 loci (Venkatesh 2025, PMID 40229599)
and no genetic correlation between female infertility and reproductive hormones (Venkatesh 2024, PMID 38562841). Rare oocyte defects such as
recurrent spontaneous oocyte activation can lie behind some cases (Coskun 2022, PMID 35156150). In men, 40–60% of male
factor infertility remains unexplained, and routine tests (karyotype, CFTR, Y deletions) explain about 10% (Laan 2021,
PMID 34755838).

**What the DNA can say:** the scores for the conditions that may be hidden (endometriosis, PCOS), and nothing definitive.

### Recurrent pregnancy loss

About 60% of examined losses come from chromosomal abnormalities and copy number changes in the embryo, while the causes
of euploid loss remain largely unexplained (Nikitina 2026, PMID 41134463). Exome sequencing of couples with recurrent
loss reported a combined diagnostic yield of 34.9% across 24 studies from a population with high consanguinity
(Alshaer 2025, PMID 41768206), and candidate genes in a Chinese cohort (Xiang 2021, PMID 34925444). Balanced parental
translocations are found in a few percent of couples (Kochhar 2013). Undiagnosed coeliac disease was found in about 1% of
women with recurrent reproductive failure (Alecsandru 2020, PMID 31709662).

**What the DNA can say:** factor V Leiden and prothrombin (weak for loss), coeliac HLA (to rule out), not the embryo's
chromosomes.

### Thyroid autoimmunity

Thyroid antibodies have loci of their own (YES1, IRF8) and 176 loci for thyroid traits in pregnancy (Matana 2020; Wei
2024).

**What the DNA can say:** an emerging polygenic signal; no validated score in these notes.

### Weight

BMI is highly polygenic (941 SNPs in Yengo 2018) and causally raises the risks of PCOS, fibroids, heavy bleeding and
pre-eclampsia (Venkatesh 2022, PMID 35104295).

**What the DNA can say:** a BMI score that frames, but does not determine, weight.

### The male partner

Karyotype, CFTR and Y microdeletions explain about 10% of male infertility (Laan 2021); 25 infertility loci span both
sexes (Venkatesh 2025); biallelic CFAP43 and CFAP44 mutations cause malformed sperm tails (Tang 2017, PMID 28552195).

**What the DNA can say:** CFTR carrier variants where readable; little else.

| Archetype | What a consumer DNA file can read | What it cannot |
|---|---|---|
| Low reserve, early menopause, POI | Menopause score, MCM8, CHEK2 | FMR1 repeats, karyotype, rare POI genes |
| PCOS | PCOS score, FSHB, testosterone and BMI scores | Subtype assignment |
| Endometriosis | Endometriosis score, FSHB | Somatic mutations in the lesions |
| Uterine fibroids | Fibroid score | FH, MED12 |
| Recurrent pregnancy loss | Factor V Leiden, prothrombin (weak), coeliac HLA | Embryo chromosomes, parental translocations |
| Hypothalamic amenorrhea | Little | Rare GnRH-gene variants |
| Unexplained infertility | Scores for conditions that may be hidden | A cause |
| Tubal factor | Nothing usable yet | Infection susceptibility |

## Reading guide: the methods behind the results

These notes cite methods that a module's users will meet in its explanations. In plain terms:

**Genome-wide association study (GWAS).** Compares millions of common variants between people with and without a trait,
or along a measured trait, and finds the ones that differ more than chance allows. Ten years of GWAS discovered thousands
of variants and turned to biology and new drug targets (Visscher 2017, PMID 28686856). For height, 12,111 variants in 5.4
million people account for nearly all the heritability carried by common variants (Yengo 2022, PMID 36224396); the
reproductive traits are not yet that far.

**Heritability.** The share of the variation in a trait, within a population, that comes from genetic differences.
It is not the chance that a given person's trait is "genetic". GWAS variants usually explain only part of it, the
"missing heritability", for reasons that include rare variants, small effects and overestimated heritability (Marian
2012, PMID 22450721).

**Polygenic score.** Adds up a person's variants, each weighted by its GWAS effect, to place them on a distribution.
Polygenic scores capture part of a person's susceptibility; their clinical utility has yet to be established (Lewis
2020, PMID 32423490). They predict less well outside the ancestry they were built in (Martin 2019).

**Mendelian randomisation.** Uses variants that change an exposure (BMI, testosterone, smoking) as a natural experiment
to ask whether the exposure causes an outcome; reporting standards exist because the method has pitfalls (Skrivankova
2021, PMID 34702754).

**Penetrance.** The chance that someone carrying a variant develops the condition. Large biobanks have shown that many
variants thought to cause POI have almost none (Shekari 2023).

**Imputation.** Filling in variants a chip did not measure from a reference panel of sequenced people; accuracy depends
on the panel matching the person's ancestry, and is lower for rare variants (Vergara 2018, PMID 29637265; Yang 2024,
PMID 39738056). The app measures its own accuracy for every variant it reports (the readability table).

**Sequencing against arrays.** Exome and genome sequencing agree with high-density arrays at over 97% of common variants
(Linderman 2014, PMID 24758382); the problem is rare variants on arrays, not common ones (Weedon 2021).

**Communicating risk.** Visual aids and absolute risks improve understanding; numbers needed to treat can lessen it
(Zipkin 2014, PMID 25133362). Public knowledge of genetics is better for inheritance and causes of disease than for the
science behind tests (Haga 2013, PMID 23406207).

## Genetic archetypes: an overview

The genetics of fertility comes in layers, and each layer is read differently:

| Layer | What it is | Example | Can a consumer DNA file read it? |
|---|---|---|---|
| Polygenic | Thousands of common variants, each of small effect, summed into a score | Menopause timing (290 loci), menarche (1,080 signals), PCOS (29 loci) | Yes, as a score from the chip and imputation |
| Common variants of larger effect | Single common variants with measurable effects | FSHB rs10835638, factor V Leiden, prothrombin G20210A | Yes, directly or imputed (see the readability table) |
| Rare, single-gene | Rare variants that cause a condition largely on their own | POI genes, TUBB8, TACR3, CYP21A2 | Mostly not: rare variants on arrays are often false |
| Chromosomal | Whole or partial chromosomes missing, extra or rearranged | Turner syndrome (45,X), balanced translocations | No |
| Repeat expansions | A short sequence repeated too many times | FMR1 premutation (55–200 CGG repeats) | No |
| Mitochondrial | The separate DNA in mitochondria, passed from the mother | Mitochondrial disease variants | Partly, for some common variants only |
| The embryo's own | New mutations, recombination and chromosome errors in the egg or embryo | Aneuploidy, de novo mutations | Only indirectly, through the mother's variants |

The sections below take each layer in turn and end with a profile table of the genetic archetypes the module could
speak to.

## Reproductive lifespan: the deepest polygenic story

### Menopause timing and the DNA damage response

Ruth 2021 found 290 genetic determinants of age at natural menopause in about 200,000 women of European ancestry. The
common alleles were associated with the clinical extremes: women in the top 1% of genetic susceptibility had a risk of
premature ovarian insufficiency equal to that of FMR1 premutation carriers. The loci implicate a broad range of DNA
damage response processes, including loss-of-function variants in key DNA damage genes, acting across the life course to
shape the reserve and its rate of depletion. Manipulating these pathways in mice increased fertility and extended
reproductive life, and causal analyses indicated that a longer reproductive life in women improves bone health (Ruth
2021, PMID 34349265).

The biology underneath: double-strand breaks accumulate in primordial follicles with age, while expression of the repair
genes BRCA1, MRE11, RAD51 and ATM falls in single mouse and human oocytes; Brca1-deficient mice show a smaller reserve
(Titus 2013, PMID 23408054). The BRCA-related, ATM-mediated repair pathway is a strong candidate regulator of oocyte
ageing (Turan 2020, PMID 31822904; Oktay 2015, PMID 26224004).

**What a later or earlier menopause does to health.** A Mendelian randomisation phenome-wide study of 18,961 traits in
181,279 women found potential effects of menopause age on 221 traits, 55 of them directly related to menopause (hormone
therapy, gynaecological and menstrual conditions) (Magnus 2022, PMID 36057072). Menarche and menopause appear to cause
changes in epigenetic ageing of the blood (Lu 2018, PMID 29374233), and menopause itself accelerates the epigenetic clock
of blood: earlier menopause and removal of both ovaries were linked to faster epigenetic ageing, and two menopause SNPs
were associated with it by Mendelian randomisation (Levine 2016, PMID 27457926). In UK Biobank, the menopause score
predicted POI better than FMR1 repeat length (AUC 0.64 against 0.60) (Morbey 2026, PMID 42001465).

**Twins and families.** Menopause is strongly heritable; mothers and daughters correlate (Daan 2015, PMID 26278873). AMH
levels and age at menopause share most of their common genetics (genetic correlation 0.82), and the AMH GWAS found four
loci: MCM8, AMH (the missense variant rs10417628), TEX41 and CDCA7, most involved in the cell cycle (Verdiesen 2022,
PMID 35274129).

### Puberty timing

The largest study of age at menarche, in about 800,000 women of several ancestries, found 1,080 independent signals that
together explained 11% of the variance. Women in the top and bottom 1% of polygenic risk had about 11-fold and 14-fold
higher risks of delayed and precocious puberty. Rare loss-of-function variants in ZNF483 abolished the effect of the
polygenic score; 665 genes were implicated, including GPR83, which amplified the signal of the nutritional sensor MC3R;
and signals shared with menopause at DNA damage genes suggest the ovarian reserve may signal centrally to trigger puberty
(Kentistou 2024, PMID 38951643).

{{chart:menarche_extremes|Risk of delayed and precocious puberty for women at the extremes of the menarche polygenic score, against the rest (Kentistou 2024, about 800,000 women).}}

**Imprinted genes and precocious puberty.** Loss-of-function mutations in MKRN3, an imprinted gene expressed only from
the father's copy, cause central precocious puberty (Abreu 2013, PMID 23738509; Schreiner 2014, PMID 25011910); they were
present in 10.7% of one cohort of girls with precocious puberty (Magnotto 2023, PMID 36916482). A paternally inherited
DLK1 deletion caused familial precocious puberty (Dauber 2017, PMID 28324015). In 90 patients, (epi)genetic causes,
mostly Temple syndrome (chromosome 14 imprinting) and MKRN3, were found in 12.2% (Narusawa 2025, PMID 39324648).

**Puberty and body size.** Mendelian randomisation indicates that earlier menarche causes higher adult BMI, by 0.38 kg/m²
per year earlier (Gill 2018, PMID 29549348), and about a third of the effect of menarche on carotid thickening may run
through BMI and blood pressure (Meena 2024, PMID 38979809). MC4R variants, the most common cause of monogenic obesity, can
come with rapidly progressive puberty (Huang 2026, PMID 42147117).

### Age at first birth: biology and behaviour

A GWAS of age at first sex (387,338 people) and first birth (542,901) found 371 variants, with a polygenic score
predicting 5–6%. The heritability of age at first birth rose from 9% in women born in 1940 to 22% in those born in 1965.
The signals mix reproductive biology (FSHB, ESR1) and externalising behaviour, and suggest that PCOS may lead to a later
first birth (Mills 2021, PMID 34211149).

## The cycle and menstruation

| Trait | What the genetics shows | Source |
|---|---|---|
| Cycle length | 44,871 women: FSHB confirmed, new signals near GNRH1, PGR, NR5A2 and INS-IGF2 | Laisk 2018, PMID 30202859 |
| FSHB | A variant that lowers FSH lengthens cycles, delays menopause, and is linked to nulliparity and endometriosis | Ruth 2016, PMID 26732621 |
| Heavy menstrual bleeding | 84,633 cases: 36 signals (33 new) | Thibord 2025, PMID 40324064 |
| Painful periods | Pain severity linked near the nerve growth factor gene (NGF), replicated in Taiwan | Jones 2016, PMID 27454463; Lee 2022, PMID 35351958 |
| Primary dysmenorrhoea | About 90% of dysmenorrhoea has no underlying pathology; family history is a risk factor | Heger 2026, PMID 42455780 |
| PMDD | Cells from women with PMDD respond differently to ovarian steroids (the ESC/E(Z) gene complex) | Dubey 2017, PMID 28044059 |

## Conditions

### PCOS: from 3 loci to 29

The first European GWAS of PCOS by the NIH definition found three loci; the FSHB variant rs11031006 was linked to both
PCOS and LH levels, implicating neuroendocrine changes (Hayes 2015, PMID 26284813). In 544,513 people, the number of
loci grew from 16 to 29, with 31 associated plasma proteins. Many PCOS risk loci were linked to a **later** menopause,
reflecting more eggs; the polygenic score was linked to adverse cardiometabolic outcomes; and PCOS susceptibility had no
effect on childlessness (Moolhuijsen 2026, PMID 42026183).

The genes act outside the ovary too: in men, each standard deviation of the PCOS polygenic score raised the odds of
obesity (1.09), type 2 diabetes (1.08), coronary disease (1.03) and marked baldness (1.03) (Zhu 2022, PMID 34969092). Rare
non-coding variants in DENND1A, a regulator of ovarian androgen production, were linked to reproductive and metabolic
traits in PCOS families (Dapas 2019, PMID 31038695), and carriers were more likely to have the reproductive subtype (Dapas
2020, PMID 32574161). Twenty variants in or near AMH and AMHR2 reduced AMH signalling in women with PCOS (Gorsic 2019,
PMID 30786001).

{{chart:pcos_men|Odds per standard deviation of the PCOS polygenic score in men (Zhu 2022).}}

**A look-alike.** Non-classic congenital adrenal hyperplasia (21-hydroxylase deficiency) causes androgen excess and is
often misdiagnosed as PCOS; it is among the most frequent recessive disorders, from 0.1% in Caucasians to a few percent
in some groups (Falhammar 2015, PMID 26082286), with a reported 3.7% affected among Ashkenazi Jews from a 1985 study
(Hannah-Shmouni 2017, PMID 28541281). The classic form occurs in 1 in 15,000 births (Merke 2005, PMID 15964450); women with
CAH have reduced fecundity but can conceive (Maher 2023, PMID 36399318).

### Endometriosis, fibroids and their shared genes

Endometriosis runs in families: mothers and sisters of women with endometriosis had a 7.2-fold risk (Moen 1993,
PMID 8213105), and sisters 5.7-fold in a Japanese study (Kashima 2004, PMID 14698831). Genetic correlation and Mendelian
randomisation show a molecular basis for its links with pain, gynaecological, inflammatory, gastrointestinal and
psychological conditions (McGrath 2023, PMID 37159502; Montgomery 2026, PMID 42695929). Its polygenic score has been tested
to find women for laparoscopy (Kloeve-Mogensen 2021, PMID 36303976), but did not predict how the disease presents
(Svensson 2022, PMID 35659226).

Uterine fibroids: 29 loci in 35,474 cases, three of them (TERT, FGFR4, ATM) also linked to heavy bleeding; four loci were
shared with endometriosis, and a history of endometriosis at least doubled the risk of fibroids (Gallagher 2019,
PMID 31649266). Over 70% of fibroids carry somatic MED12 mutations, acquired in the uterine muscle rather than inherited
(Li 2024, PMID 39273004; Turunen 2014, PMID 24746821).

### Infertility itself

In up to 41,200 cases, 21 loci for infertility were found, 12 new for any reproductive condition. Endometriosis and
female infertility shared genetics (genetic correlation 0.585), as did PCOS and anovulatory infertility (0.403); up to
269 loci for FSH, LH, estradiol and testosterone were also found, yet infertility as a whole had no genetic correlation
with the hormones (Venkatesh 2024, PMID 38562841).

| Trait pair | Genetic correlation | Source |
|---|---|---|
| AMH level and age at menopause | 0.82 | Verdiesen 2022, PMID 35274129 |
| Endometriosis and female infertility | 0.585 | Venkatesh 2024, PMID 38562841 |
| PCOS and anovulatory infertility | 0.403 | Venkatesh 2024, PMID 38562841 |
| Female infertility and reproductive hormones | none detected | Venkatesh 2024, PMID 38562841 |

## Pregnancy genetics

| Outcome | What the genetics shows | Source |
|---|---|---|
| Sporadic miscarriage | 69,054 cases: one locus (rs146350366, odds 1.4) | Laisk 2020, PMID 33239672 |
| Three or more consecutive miscarriages | Three loci, odds ratios 1.7, 3.4 and 3.8; links to placental biology | Laisk 2020, PMID 33239672 |
| Parents' chromosomes in recurrent loss | Balanced rearrangements in 6.8% of couples; two thirds of their next pregnancies ended in a normal live birth | Kochhar 2013, PMID 22672580 |
| Pre-eclampsia | The first genome-wide locus was in the fetus, near FLT1 (the placental sFlt-1) | McGinnis 2017, PMID 28628106 |
| Pre-eclampsia and the immune system | Mothers with KIR AA genotype carrying a fetus with HLA-C2 were at greatly increased risk | Hiby 2004, PMID 15477349; Hiby 2010, PMID 20972337 |
| Hyperemesis gravidarum | Fetal GDF15 and maternal sensitivity to it drive the risk; low GDF15 before pregnancy raises it | Fejzo 2024, PMID 38092039 |
| Gestational diabetes | Five loci (MTNR1B, TCF7L2, CDKAL1, CDKN2A-B, HKDC1), four shared with type 2 diabetes | Pervjakova 2022, PMID 35220425 |
| Spontaneous twins | Four loci, including GNRH1 and FSHR; evidence of selection against twinning | Mbarek 2024, PMID 38052102 |

The RCOG guideline defines recurrent miscarriage as three or more first-trimester losses; it advises testing for
acquired thrombophilia (lupus anticoagulant, anticardiolipin antibodies), describes inherited thrombophilias as weakly
associated, and does not recommend routine testing for protein C, antithrombin or MTHFR (Regan 2023, PMID 37334488).
HLA alleles and HLA sharing between partners were associated with recurrent miscarriage, with a high degree of bias in
the studies (Meuleman 2015, PMID 25700963).

### Factor V Leiden beyond miscarriage: hormones and clotting

Factor V Leiden is present in about 5% of white people and is virtually absent in Africans and Asians (De Stefano 1998,
PMID 9763354). In young women, the pill raised the risk of venous thrombosis 3.8-fold, the mutation 7.9-fold, and both
together 34.7-fold (Vandenbroucke 1994, PMID 7968118). Across studies, pill use raised venous thrombosis about 3.4-fold
overall, and further in carriers of factor V Leiden or prothrombin G20210A (Manzoli 2012, PMID 22283630). Homozygous
carriers were 34 times more likely to develop a clot in pregnancy, and hormone therapy also showed a significant
association with factor V Leiden (Wu 2006, PMID 16595080). The combination of the pill with an inherited clotting defect
raised the odds of cerebral sinus thrombosis about 30-fold (de Bruijn 1998, PMID 9518910). Thrombosis is a rare
complication of IVF, about 0.2%, raised sharply by OHSS (Grandone 2025, PMID 40004587).

{{chart:fvl|Relative risk of venous thrombosis in young women by pill use and factor V Leiden, against women with neither (Vandenbroucke 1994). Log scale.}}

For a consumer module this is the most consequential single variant the chip reads: it bears on contraception, pregnancy
and IVF, not only on miscarriage.

## Monogenic and chromosomal archetypes

### Premature ovarian insufficiency: how much is genetic

POI is idiopathic in 74–90% of patients; known genetic causes involve the X chromosome (monosomy, trisomy, translocations,
deletions) or autosomal genes (Vujović 2012, PMID 23350261). Chromosomal abnormalities account for an estimated 10–13% of
POI, and cytogenetic, array and exome approaches together have found a genetic cause in about 20–25%; single genes such
as BMP15, PGRMC1, GDF9, FIGLA, NOBOX, NR5A1 and NANOS3 are each found in no more than 1–2% of a population (Qin 2015,
PMID 26243799). In a gene-panel cohort, pathogenic or likely pathogenic variants appeared in 19.3% of patients, but only
7.5% were clinically relevant; the 40 strongest genes alone diagnosed 4.4%, and in women with primary amenorrhea the rate
reached 15.4% (Sassi 2026, PMID 42953442).

{{chart:poi_yield|How often a genetic cause is found in premature ovarian insufficiency, by method (Qin 2015; Sassi 2026).}}

The gap between "a variant was found" and "the variant explains it" is the central lesson for a consumer product: most
rare variants in POI genes found in a person are not the cause.

### The single-gene and chromosomal causes, one by one

| Archetype | What the studies show | Source |
|---|---|---|
| FMR1 premutation | Only 6.9% of 518 carriers in UK Biobank reported POI; risk rose continuously from 36 repeats, with no useful threshold | Morbey 2026, PMID 42001465 |
| FMR1 carrier frequency | 1 in 600 women (0.17%) in one population screen | Ain 2024, PMID 39320553 |
| Turner syndrome | 1 in 2,500 newborn girls; about half 45,X, the rest mosaic or structural | Porcu 2023, PMID 38116311 |
| Turner and AMH | AMH much lower than controls; detectable AMH predicts spontaneous puberty | Bin-Abbas 2025, PMID 41030846 |
| Classic galactosemia (GALT) | Over 73% of girls had AMH below normal by 3 months of age | Spencer 2013, PMID 23690308 |
| Galactosemia and pregnancy | Pregnancy rates higher than in POI of other causes | van Erven 2017, PMID 28579413 |
| Perrault syndrome | Recessive: hearing loss with ovarian dysfunction; several genes, including CLPP and TWNK | Faridi 2022, PMID 34338890 |
| Ovarioleukodystrophy (EIF2B) | White-matter disease with ovarian failure | Escobar-Pacheco 2024, PMID 39139316 |
| Fanconi anemia genes | DNA crosslink repair; POI common in affected women | Zhao 2023, PMID 37669135 |
| MCM8, MCM9 | Damaging variants in 2% of 155 women with POI | Desai 2017, PMID 27802094 |
| STAG3 (meiotic cohesin) | A homozygous mutation caused POF in a family; also male meiotic arrest | Llano 2014, PMID 24608227 |
| BRCA1/2 and AMH | Young BRCA1 carriers seem to have lower AMH; meta-analyses disagree | Gasparri 2021, PMID 34627117; Cordeiro Mitchell 2020, PMID 32212026 |
| MRKH (no uterus) | Loss of HNF1B function identified as a cause | Thomson 2023, PMID 36282544 |
| Hypogonadotropic hypogonadism | GNRHR and TACR3 the first genes to screen; TAC3/TACR3 in 5.2% of normosmic cases | Topaloglu 2016, PMID 26680571; Francou 2011, PMID 22031817 |
| Kallmann syndrome | GnRH neurons fail to migrate with the olfactory neurons; anosmia with absent puberty | Kim 2008, PMID 18253056 |
| CHH inheritance | X-linked, dominant, recessive and oligogenic | Silveira 2025, PMID 41771294 |

### When the egg or embryo itself fails

| Gene group | What happens | Source |
|---|---|---|
| TUBB8 | Eggs arrest in meiosis I; found in a four-generation family | Feng 2016, PMID 26789871 |
| ZP1, ZP2, ZP3 | Abnormal zona pellucida, empty follicles | Luo 2020, PMID 32829425; Hou 2022, PMID 35595959 |
| Subcortical maternal complex (NLRP2, NLRP5, TLE6, PADI6, KHDC3L, OOEP) | Fertilisation failure and early embryonic arrest | Tong 2022, PMID 35946397 |
| NLRP7, KHDC3L | Recurrent hydatidiform moles; also early embryo arrest | Ji 2019, PMID 31220306; Han 2023, PMID 37148315 |
| Early embryonic arrest | Affects 40% of infertile patients in ART, by one review's count | Zhang 2024, PMID 39325344 |
| All genes of fertilisation failure and arrest | 233 articles reviewed | Wei 2024, PMID 37758324 |

### The male partner's genetics

| Archetype | What the studies show | Source |
|---|---|---|
| Azoospermia | 1% of men; genetic testing part of routine work-up | Cioppi 2021, PMID 33806855 |
| Y chromosome microdeletions | 3.31% of 4,714 infertile Chinese men | Chen 2023, PMID 38053137 |
| CBAVD (no vas deferens) | 1–2% of male infertility; a mild form of cystic fibrosis (CFTR) | Cai 2022, PMID 35222530 |
| Klinefelter syndrome | Sperm retrieval succeeded in 28.4% by micro-TESE | Chehrazi 2017, PMID 28670430 |
| Non-obstructive azoospermia panel | Likely or pathogenic variants in 6.1% | Riera-Escamilla 2025, PMID 40896145 |
| Validated monogenic causes | A systematic list of gene–disease relationships, updated 2020 | Houston 2021, PMID 34498060 |

### Carrier screening

The ACMG practice resource moved carrier screening from ethnicity-based tests (Tay-Sachs, sickle cell) and panethnic
cystic fibrosis and spinal muscular atrophy towards a tiered approach across many genes (Gregg 2021, PMID 34285390), with
a technical standard for laboratories (Guha 2024, PMID 38814327). In couples at high risk, exome-based carrier screening
had a higher yield after an affected pregnancy (Endrakanti 2025, PMID 40437349).

## The embryo's genetics

**New mutations.** In 1,548 Icelandic trios, de novo mutations from mothers rose by 0.37 per year of age, a quarter of the
1.51 per year from fathers; maternal mutation types changed with age and clustered in some regions, up to 50-fold on part
of chromosome 8p (Jónsson 2017, PMID 28959963).

{{chart:dnm|New mutations passed to a child per extra year of the parent's age (Jónsson 2017, 1,548 trios).}}

**Recombination.** A sequence-level genetic map found 35 loci affecting the recombination rate or crossover location,
pointing to synaptonemal complex genes (Halldorsson 2019, PMID 30679340). In 139,416 IVF embryos from 22,850 sets of
parents, crossovers were fewer in aneuploid embryos, and a common haplotype at the meiotic cohesin SMC1B was linked to
both crossover count and maternal meiotic aneuploidy (Carioscia 2026, PMID 41565805).

**Trisomy and age.** In 57,614 pregnancies the risk of trisomy 21 rose with maternal age and fell with gestation (Snijders
1999, PMID 10204206).

**Testing embryos.** After PGT for single-gene disorders or rearrangements, 53% of frozen transfers led to a pregnancy, and
outcomes followed egg yield and the number of embryos (Ben-Nagi 2019, PMID 31673687). Mosaicism was found in 12.2% of
PGT-A results against 0.9% at prenatal diagnosis, suggesting many false positives (Zhang 2025, PMID 41426978).

**Selecting embryos by polygenic score.** The expected gain from picking the top-scoring embryo is small: about 2.5 cm of
height or 2.5 IQ points with current scores, with wide intervals (Karavani 2019, PMID 31761530). The gain depends on the
strategy: excluding only very high-risk embryos achieves little, picking the lowest-risk embryo can cut relative risk
more given enough embryos (Lencz 2021, PMID 34635206). Many factors lower the scores' predictive power for embryos, with
unintended consequences (Turley 2021, PMID 34192436).

**Mitochondria.** Heteroplasmic mtDNA variants shift sharply between generations through a bottleneck, and selection and
maternal age influence transmission (Zhang 2018, PMID 29880721; Zaidi 2019, PMID 31757848). Mitochondrial donation by
pronuclear transfer gave 8 live births in 22 women with pathogenic mtDNA variants, with the variant 77–100% lower in the
babies than in the zygotes (Hyslop 2025, PMID 40673696; McFarland 2025, PMID 40689593).

**Imprinting and ART.** Conception by ART was associated with Angelman (odds ratio 4.7), Beckwith-Wiedemann (5.8),
Prader-Willi (2.2) and Silver-Russell syndromes (11.3) (Cortessis 2018, PMID 29696471); the absolute risks of these rare
disorders remain small.

## Pharmacogenetics of fertility treatment

| Gene | Finding | Source |
|---|---|---|
| FSHR rs1394205 | GG women had lower AMH and needed more FSH per egg | Čuš 2019, PMID 30406448 |
| FSHR, ESR2 | Linked to the number of mature eggs after FSH stimulation | Boudjenah 2012, PMID 22701696 |
| FSH response, all genes | Many polymorphisms influence response; optimal biomarkers not established | Altmäe 2011, PMID 21862569; Conforti 2019, PMID 31293516 |
| CYP2D6 and clomiphene | CYP2D6 metabolises clomiphene; non-responders had lower (E)-clomiphene levels in 42 women | Ji 2016, PMID 26839488 |
| CYP2D6, 3A4, 3A5 and clomiphene | Did not explain response in anovulatory PCOS | Robin 2021, PMID 34690927 |
| CYP2A6 | Metabolises letrozole among other drugs | Tanner 2017, PMID 29194389 |
| VEGF, VEGFR | Polymorphisms linked to OHSS | Nouri 2014, PMID 24851136 |
| PGR (PROGINS) | Not related to endometriosis-associated or idiopathic infertility | Gimenes 2010, PMID 21243274 |
| Factor V Leiden with hormones | Pill and hormone therapy raise clot risk further in carriers | Vandenbroucke 1994, PMID 7968118; Wu 2006, PMID 16595080 |
| MTHFR with folic acid in IVF | 677 heterozygotes had more good-quality embryos in one study | Laanpere 2011, PMID 21507721 |

## The ageing ovary at the molecular level

A single-cell atlas of young and old primate ovaries found antioxidant signalling disturbed in early oocytes and
granulosa cells with age, and granulosa cells from older women showed inactive antioxidant pathways, more reactive
oxygen species and apoptosis (Wang 2020, PMID 32004457). Human and mouse ovaries differ in how follicles are arranged and
age (Gaylord 2025, PMID 41066539). Epigenetic age can be measured in granulosa cells, and lower reserve was linked to a
faster pace of ageing there (Knight 2022, PMID 35944168; Herweck 2025, PMID 40651520); women with low reserve had a
distinctive follicular epigenetic profile not seen in their blood (Olsen 2021, PMID 33272626). In UK Biobank and
clinical data, low reserve and miscarriage shared genetic architecture (Yi 2023, PMID 37713654). Later menopause and a
longer reproductive span were linked to Alzheimer's disease in women, particularly APOE ε4 carriers (Bruno 2026,
PMID 41884619).

## Polygenic scores in practice

Current polygenic scores are several times more accurate in people of European ancestry than in others, a consequence of
the Eurocentric bias of GWAS (Martin 2019, PMID 30926966); a European twinning score only weakly predicted twinning rates
in 47 non-European populations (Mbarek 2024, PMID 38052102). Rare variants are a separate problem: 40% of variants in a
range of genes reported in consumer raw data were false positives (Tandy-Connor 2018, PMID 29565420), consistent with
the array study in the earlier section (Weedon 2021, PMID 33589468).

## Evolution and selection

Menopause, with its long post-reproductive life, is an evolutionary puzzle; the grandmother hypothesis proposes that
older women raised their fitness by helping raise grandchildren (Watkins 2021, PMID 34427800). There is evidence of
selection against dizygotic twinning (Mbarek 2024, PMID 38052102), and the persistence of infertility-risk alleles at
EBAG9 may be explained by recent directional selection (Venkatesh 2024, PMID 38562841).

## Genetic archetype profiles for the module

| Genetic archetype | Layer | What the chip can say | Strength of the evidence | Frame for the person |
|---|---|---|---|---|
| Early reproductive ageing | Polygenic (290 loci) | Menopause score; MCM8, CHEK2 | Strong; top 1% ≈ FMR1 premutation for POI | Reserve track: earlier end of the curve |
| Late reproductive ageing | Polygenic | Menopause score (later end), PCOS loci | Strong | Longer span; also linked to more PCOS risk loci |
| Early or late puberty | Polygenic (1,080 signals) | Menarche score | Strong; 11–14-fold at the extremes | Puberty timing and later BMI |
| PCOS-leaning | Polygenic (29 loci) | PCOS score, FSHB, testosterone score | Moderate; subtypes have their own loci | Cycle and metabolic track |
| Endometriosis-leaning | Polygenic (42 loci) | Endometriosis score | Moderate; 7-fold family risk | Pain and infertility track |
| Fibroid-leaning | Polygenic (29 loci) | Fibroid score | Moderate | Bleeding and uterine track |
| Long-cycle (low FSH) | Single common variant | FSHB rs10835638 | Strong for cycle length | Cycle variation |
| Clotting-prone | Single common variants | Factor V Leiden, prothrombin G20210A | Strong for thrombosis; weak for miscarriage | Contraception, pregnancy, IVF |
| Egg-quality-leaning | Single common variants | PLK4, SMC1B | Early research | Quality track |
| Monogenic POI or egg failure | Rare | Not reliably | Strong where found, rare | Outside what the chip can read |
| Chromosomal (Turner, translocations) | Chromosomal | No | Strong | Outside what the chip can read |
| FMR1 premutation | Repeat | No | Weaker than once thought | Outside what the chip can read |

## Variant cards: what each readable variant means

The readability table earlier lists the 19 named variants the app reads well. Here each gets a card: what it does, how
common it is, the size of its effect where measured, and what a person can take from it. Frequencies are the
alternative allele in the 1000 Genomes Europeans of the app's reference panel (the app's own measurement, from the
readability analysis); effects are from the cited studies.

| Variant | Gene | Panel frequency (alt) | What the studies found | What it can and cannot say |
|---|---|---|---|---|
| rs10835638 (−211G>T) | FSHB | 14.5% | The T allele lowers FSH; longer cycles, later menopause, nulliparity and less endometriosis (Ruth 2016, PMID 26732621); confirmed for cycle length in 44,871 women (Laisk 2018, PMID 30202859) | Explains part of why a person's cycles run long; not a diagnosis |
| rs11031006 | FSHB region | 14.1% | Linked to PCOS diagnosis and LH levels (Hayes 2015, PMID 26284813) | A PCOS-leaning signal; small alone |
| FSHR + FSHB together | FSHR, FSHB | — | About 20% of people carry alleles for lower FSH or lower FSHR activity; the combination matters more than either alone (Simoni 2014, PMID 24288354) | Read together, not singly |
| rs6166 (N680S) | FSHR | 55.1% | Its alleles modify the response to stimulation in IVF (Prodromidou 2023, PMID 35680725) | Clinical relevance alone limited (Simoni 2014) |
| rs6165 (A307T) | FSHR | 54.9% | In linkage with rs6166 | Moves with N680S |
| rs1394205 (−29G>A) | FSHR | 28.9% | GG: lower AMH and more FSH needed per egg (Čuš 2019, PMID 30406448) | Relevant only to IVF stimulation |
| rs2293275 (N312S) | LHCGR | 64.0% | No significant association with PCOS in a meta-analysis of 10 studies (Thomas 2024, PMID 39658874) | Little to say |
| rs16991615 | MCM8 | 6.7% | A previously reported AMH locus, confirmed in the AMH GWAS (Verdiesen 2022, PMID 35274129), and a menopause locus | Reserve track: a small push |
| rs10417628 | AMH | 98.3% (the rarer allele is 1.7%) | The strongest AMH-level signal, a missense variant in AMH itself (Verdiesen 2022) | May change the measured level rather than the reserve (see earlier) |
| rs314280 | LIN28B | 53.1% | 1.2 months later menarche per T allele (Sulem 2009, PMID 19448622) | A small push on puberty timing |
| rs555607708 (c.1100delC) | CHEK2 | 0.4% | Breast cancer odds 2.26; cumulative ER-positive breast cancer by 80 of 20% against 9% (Schmidt 2016, PMID 27269948); later menopause (Ruth 2021) | A cancer-risk variant first; reported in the cancer module's frame |
| rs2305957 | PLK4 | 68.5% | Linked to mitotic-origin embryo aneuploidy (McCoy 2015, see earlier) | Quality track; early research |
| rs17293443 | SMAD3 | 23.0% | A dizygotic twinning locus (Mbarek 2016, see earlier) | Twinning, not fertility as such |
| rs6025 (factor V Leiden) | F5 | 1.2% | Clot risk 2.97-fold heterozygous, 5.58 homozygous (Alnor 2024, PMID 39167180); with the pill 34.7-fold (Vandenbroucke 1994) | The most consequential: contraception, pregnancy, IVF |
| rs1799963 (G20210A) | F2 | 0.8% | Clot risk 2.21-fold heterozygous, 5.16 homozygous (Alnor 2024); prevalence 0–15.9% by group (Dziadosz 2016, PMID 27058219) | As factor V Leiden, smaller |
| rs1801133 (C677T) | MTHFR | 36.5% | Inconsistent for pregnancy loss; not recommended for routine testing (Regan 2023, PMID 37334488) | Folate metabolism; not a fertility verdict |
| rs1801131 (A1298C) | MTHFR | 31.2% | Mixed results for male infertility (Zhang 2017, PMID 28397035; Li 2024, PMID 39478547) | As above |
| rs4680 (Val158Met) | COMT | 50.0% | Met (A) makes a lower-activity form of the enzyme that inactivates catechol oestrogens (Gooden 2007, PMID 17636223) and shapes dopamine activity (Hsu 2024, PMID 39290829); small effects on pain thresholds across 31 samples and 4,631 people (Vetterlein 2023, PMID 36842714) | Dopamine and pain; small effects |
| rs1799971 (A118G) | OPRM1 | 16.2% | The endorphin receptor; G carriers needed less fentanyl for pain relief in labour, 838 women in six studies (Song 2013, PMID 23909491) | Pain relief; a small effect |
| rs53576 | OXTR | 64.9% | The oxytocin receptor; no effect on social behaviour in the pooled studies (Bakermans-Kranenburg 2014, PMID 23921259); a small link with general sociality, none with close relationships (Li 2015, PMID 26121678) | Little to say |

{{chart:thrombo|Odds of venous thrombosis by genotype in 107,130 adults (Alnor 2024). Log scale.}}

## Hormone genetics

**Testosterone in women.** 2,571 genome-wide associations in 425,097 UK Biobank participants showed that the genetics of
testosterone differs between the sexes; in women, a genetically 1 SD higher testosterone raised type 2 diabetes (odds
1.37) and PCOS (1.51), and breast and endometrial cancer, while in men it lowered type 2 diabetes (0.86) (Ruth 2020,
PMID 32042192). Mendelian randomisation studies have supported causal roles of AMH, SHBG, menopause age, adiposity and
insulin resistance in PCOS (Wang 2022, PMID 35094873; Zhu 2022, PMID 34669940).

**Insulin and PCOS.** By Mendelian randomisation, genetically higher fasting insulin raised the odds of PCOS
6.98-fold (Dobbie 2023, PMID 37015099).

{{chart:pcos_mr|Odds of PCOS per genetically predicted increase in fasting insulin (Dobbie 2023) and in testosterone (Ruth 2020); Mendelian randomisation, log scale.}}

**Thyroid.** A GWAS of 85,421 Chinese pregnancies found 176 loci for thyroid hormones, dysfunction and autoimmunity
(Wei 2024, PMID 39266554); loci in YES1 and IRF8 were linked to thyroid antibodies (Matana 2020, PMID 31794020). Thyroid
dysfunction and antibodies affect 0.5–18% of pregnant women (Wei 2024).

**Vitamin D.** Variants near GC (the vitamin D binding protein), DHCR7 (cholesterol synthesis) and CYP2R1 (hydroxylation)
affect vitamin D levels and identify people at substantially raised risk of insufficiency (Wang 2010, PMID 20541252; Ahn
2010, PMID 20418485).

**Prolactin.** Twelve SNPs were associated with higher prolactin in both blood and cerebrospinal fluid (Staley 2016,
PMID 27357110).

**Coeliac disease.** About 90% of people with coeliac disease carry HLA-DQ2.5; the rest mostly DQ8, DQ2.2 or DQ7.5
(Espino 2021, PMID 33707057). HLA testing has a high negative predictive value and a low positive predictive value (Brown
2019, PMID 31274511). Since women with unexplained infertility have about three times the risk of coeliac disease (see the
cycle notes), the absence of the risk HLA types is the informative result.

## What the risk factors do, by genetic proof

Mendelian randomisation uses genes as a natural experiment to separate cause from correlation.

| Exposure | Outcome | Finding | Source |
|---|---|---|---|
| Smoking initiation (genetic) | Pregnancy loss | Odds 1.31 per SD; moderate alcohol and coffee showed no causal effect | Yuan 2021, PMID 34187701 |
| Smoking (genetic) | Female reproductive diseases | Abnormal bleeding, ovarian cysts, inflammatory diseases | Li 2026, PMID 41847477 |
| Later menarche | Breast and endometrial cancer | Endometrial cancer odds 0.80, breast cancer 0.94 per SD | Lv 2023, PMID 37302123 |
| Later menarche | Breast cancer in the woman and her kin | Odds 0.896 per SD | Zhao 2024, PMID 38947899 |
| PCOS (genetic) | Invasive ovarian cancer | Odds 0.92: less | Harris 2019, PMID 31211375 |
| PCOS (genetic) | Psychiatric disorders | No genetic correlation; a link with depression likely through BMI | Jiang 2021, PMID 34051085 |
| Later first birth, menarche; higher estradiol and SHBG | Longevity | Raised; pre-eclampsia liability lowered it | Lou 2025, PMID 41406949 |
| Menopause age | Many traits | 221 potential effects across 18,961 traits | Magnus 2022, PMID 36057072 |
| Age at menopause, early menopause, POI | Shared genetics with heart disease, lipids, bone and diabetes | SNPs enriched in immune, mitochondrial and DNA repair genes | Louwers 2021, PMID 34691139 |

## How heritable each trait is

| Trait | Heritability | Source |
|---|---|---|
| Age at natural menopause | 0.71–0.72 in twins, 0.85–0.87 in sisters | de Bruin 2001, PMID 11527915 |
| Time to pregnancy, women | 28% genetic, 72% unique environment | Ahrenfeldt 2020, PMID 32624213 |
| Time to pregnancy, men | 4% genetic | Ahrenfeldt 2020, PMID 32624213 |
| Age at first birth | 26% genetic, 14% shared environment (UK twins born 1919–68) | Tropf 2015, PMID 26234944 |
| Age at first birth, by cohort | 9% (born 1940) to 22% (born 1965) | Mills 2021, PMID 34211149 |
| Chronic pelvic pain | 0.41 | Zondervan 2005, PMID 15685430 |
| Primary dysmenorrhoea | Relatively strongly genetic; linked to iron deficiency | Aouad 2022, PMID 35754341 |
| Menarche, cycle regularity, premenstrual symptoms | Heritable in two British twin samples | van den Akker 1987, PMID 3454517 |

{{chart:herit|Share of variation explained by genes (twin and family studies; ranges show the span of estimates).}}

The heritability of time to pregnancy, 28% in women, sets a ceiling on what any genetic score can say about how fast a
person will conceive; most of the variation is not genetic (Ahrenfeldt 2020).

## Beyond European ancestry

| Population | Finding | Source |
|---|---|---|
| Han Chinese, PCOS | Loci at 2p16.3 (LHCGR region), 2p21 (THADA) and 9q33.3 (DENND1A) | Chen 2011, PMID 21151128; Zhao 2012, PMID 22081247 |
| Chinese and European, PCOS | 94 loci (73 new), substantial genetic overlap between ancestries; AMH and PPARG pathways, granulosa cells central | Zhao 2025, PMID 41188533 |
| Multi-ancestry, PCOS | An integrated polygenic and phenotypic model improved detection in European and African ancestry | Joo 2020, PMID 31917831 |
| Japanese, endometriosis | WNT4, GREB1 and VEZT loci shared with Europeans | Nyholt 2012, PMID 23104006 |
| African descent, menarche | European variants replicated weakly (51.9% concordant); the score worked in the USA and Barbados but not Nigeria | Scannell Bryan 2022, PMID 34706928 |
| African-American, menarche | A dedicated GWAS of earlier menarche | Demerath 2013, PMID 23599027 |

## Sex chromosomes

| Archetype | Finding | Source |
|---|---|---|
| Triple X (47,XXX) | About 1 in 1,000 females; AMH 0.7 against 2.7 ng/ml in controls, 67% below the 2.5th percentile | Davis 2020, PMID 32578162 |
| Turner syndrome, pregnancy | 13.5% had spontaneous pregnancies; mosaic karyotypes predicted them | Calanchini 2020, PMID 32622407 |
| Turner syndrome, egg donation | About 10% of egg donation indications; aortic dissection a serious risk in pregnancy | Ohl 2008, PMID 18693058 |
| Turner with Y material | A Y cell line in about 5%, undetected by standard karyotype; linked to gonadoblastoma | Akcan 2021, PMID 34868795 |
| Skewed X inactivation | No association with recurrent loss at 80% or 90% skewing in one meta-analysis; an association at over 90% in another | Sui 2015, PMID 26096034; Su 2011, PMID 22014881 |

## Medicines around pregnancy: the genetic layer

The app's medicines module already reads CYP2D6 and CYP2C19. Several medicines used around fertility, pregnancy and
breastfeeding have CPIC guidelines:

| Medicine | Gene | Guideline or finding | Source |
|---|---|---|---|
| Ondansetron (used for pregnancy nausea) | CYP2D6 | CPIC: ultrarapid metabolisers may respond less | Bell 2017, PMID 28002639; Moore 2026, PMID 41979467 |
| SSRIs and SNRIs | CYP2D6, CYP2C19, CYP2B6 | CPIC dosing guidance | Bousman 2023, PMID 37032427 |
| Tamoxifen (after breast cancer) | CYP2D6 | CPIC; slow metabolisers had more uterine changes in one study | Goetz 2018, PMID 29385237; Blancas 2025, PMID 40214721 |
| Codeine while breastfeeding | CYP2D6 | Agencies caution against it after one neonatal death; one review argues the case is implausible | Zipursky 2020, PMID 32378749; Willmann 2009, PMID 19710640 |
| Valproate | — | Special risk of malformations and neurodevelopmental effects; lamotrigine and levetiracetam lower risk | Li 2022, PMID 35133310; Pack 2024, PMID 38748979 |
| Metformin | SLC22A1 (OCT1) | Variants may change response | Moazzami 2024, PMID 39610478 |

Fertility drugs themselves: clomiphene and gonadotropins were not linked to breast cancer (Beebeejaun 2021,
PMID 34148584), and ovulation induction did not raise ovarian cancer in most women, though nulliparous treated women
showed a higher risk (Yu 2023, PMID 36694251). BRCA carriers had the same ovarian response and IVF outcomes as controls
(Michaelson-Cohen 2026, PMID 42753940); 37% changed their family planning after learning their status, yet few used
fertility preservation or PGT (Nahshon 2023, PMID 37751121).

## The next generation

The father's age dominates the number of new mutations in a child (Kong 2012, PMID 22914163), and paternal-age-related
mutations have been quantified for five disorders (Taylor 2019, PMID 31292440). Children conceived by assisted
reproduction showed different DNA methylation at five CpG sites in cord blood (Caramaschi 2021, PMID 34136910). In mice,
eggs from androgen-exposed mothers passed PCOS-like traits to later generations, prevented by calorie restriction
(Liu 2025, PMID 39986273). Consanguinity is practised by up to 10% of the world's population (Oniya 2019,
PMID 30502592).

## How people respond to genetic risk

This decides how a module should present results.

- **Behaviour.** In 18 studies, communicating DNA-based risk did not change smoking (odds 0.92), diet, physical activity
  or other behaviours, nor motivation, and caused no depression or anxiety (Hollands 2016, PMID 26979548).
- **Carrier results.** In cystic fibrosis carrier screening of pregnant women, 22–28% found it hard to decline the
  test when offered (Clausen 1996, PMID 8828986); the psychosocial impact varies with the condition
  (Lewis 2011, PMID 20878544).
- **Interest.** Most patients felt positive about expanded carrier screening, yet 51% did not want it and many would not
  pay (Pereira 2019, PMID 30761454); before pregnancy it may cause less anxiety than during it (Cheng 2020,
  PMID 33304390).

The implication for a module: genetic results inform; they do not, on the evidence, change behaviour by themselves, and
the framing matters most for results a person did not expect, such as a clotting or carrier variant.

## Genotypes: how often each result occurs

For a result card, the share of people with the same genotype is part of the context ("one in five people carry this").
The table gives, for each readable variant, the frequency of the alternative allele in the 1000 Genomes Europeans of the
app's reference panel and the expected share of each genotype if the alleles combine at random (Hardy-Weinberg
proportions), together with the app's measured accuracy (r²) for reading it. These are the app's own computations from
its reference panel and its readability analysis, not literature values; frequencies differ by ancestry (factor V
Leiden is virtually absent in Africans and Asians; De Stefano 1998, PMID 9763354).

| Variant | Gene | Alleles (ref > alt) | Alt frequency | Two ref copies | One of each | Two alt copies | Accuracy (r², source) |
|---|---|---|---|---|---|---|---|
| rs1801131 | MTHFR A1298C | T > G | 31.2% | 47.3% | 42.9% | 9.74% | 1.00 (chip) |
| rs1801133 | MTHFR C677T | G > A | 36.5% | 40.3% | 46.3% | 13.31% | 1.00 (chip) |
| rs6025 | F5 (factor V Leiden) | C > T | 1.2% | 97.6% | 2.4% | 0.01% | 1.00 (chip) |
| rs2293275 | LHCGR N312S | T > C | 64.0% | 12.9% | 46.1% | 40.98% | 1.00 (chip) |
| rs6166 | FSHR N680S | C > T | 55.1% | 20.2% | 49.5% | 30.33% | 1.00 (chip) |
| rs6165 | FSHR A307T | C > T | 54.9% | 20.4% | 49.5% | 30.11% | 1.00 (imputed) |
| rs1394205 | FSHR −29G>A | C > T | 28.9% | 50.5% | 41.1% | 8.37% | 0.98 (imputed) |
| rs2305957 | PLK4 | A > G | 68.5% | 9.9% | 43.2% | 46.91% | 0.98 (imputed) |
| rs314280 | LIN28B | A > G | 53.1% | 22.0% | 49.8% | 28.18% | 1.00 (chip) |
| rs11031006 | FSHB region | G > A | 14.1% | 73.8% | 24.2% | 1.99% | 1.00 (imputed) |
| rs10835638 | FSHB −211G>T | G > T | 14.5% | 73.1% | 24.8% | 2.11% | 1.00 (chip) |
| rs1799963 | F2 (prothrombin G20210A) | G > A | 0.8% | 98.4% | 1.6% | 0.01% | 1.00 (chip) |
| rs17293443 | SMAD3 | T > C | 23.0% | 59.3% | 35.4% | 5.27% | 0.88 (imputed) |
| rs10417628 | AMH | T > C | 98.3% | 0.0% | 3.3% | 96.65% | 0.81 (imputed) |
| rs16991615 | MCM8 | G > A | 6.7% | 87.1% | 12.4% | 0.44% | 1.00 (chip) |
| rs555607708 | CHEK2 c.1100delC | AG > A | 0.4% | 99.2% | 0.8% | 0.00% | 0.96 (imputed) |

Reading the rare rows: about 2.4% of Europeans carry one copy of factor V Leiden and fewer than 1 in 5,000 carry two
copies by these proportions, while the CHEK2 deletion is carried by under 1% (the cancer-module frame applies). For the
common variants (FSHR, MTHFR, LIN28B), every genotype is frequent, which is itself the message: these are variations,
not defects.

## A worked example: reading one profile

To show how the layers combine, here is a made-up profile, not a real person's, read the way these notes suggest.

| Result | The made-up value | How the notes frame it |
|---|---|---|
| Menopause score | Bottom 8% · earlier menopause | Reserve track: towards the earlier end; the strong signal is at the extreme 1%, which this is not (Ruth 2021) |
| Menarche score | Top 30% · later first period | A small push; puberty timing is strongly polygenic and 11% explained (Kentistou 2024) |
| PCOS score | Top 12% · higher risk | Genetic lean only; PCOS is diagnosed from symptoms; BMI and insulin shift the risk (Dobbie 2023) |
| Endometriosis score | Average | No lean; family history carries more information (Moen 1993) |
| FSHB rs10835638 | One copy of T | Lower FSH: longer cycles on average (Ruth 2016) |
| Factor V Leiden | One copy | Threefold clot risk; most relevant to the combined pill, pregnancy and IVF (Alnor 2024; Vandenbroucke 1994) |
| MTHFR C677T | Two copies | Common (about 13% of Europeans by the table); not a fertility verdict (Regan 2023) |
| POI gene variant on the array | A rare call in a reported POI gene | Not reported as a result: likely a false call, and not penetrant if real (Weedon 2021; Shekari 2023) |

The profile would read as: a genetic lean towards an earlier end of reproductive life and towards PCOS, a factor V
Leiden result that matters for hormones and pregnancy more than for conceiving, and two common variants that need no
action word at all. Everything that needs sequencing, karyotyping or repeat sizing is named as outside what the file
can read.

## The lead variants behind the scores

When the PGS Catalog has no strong enough score, the module scores a trait from the lead variants of one GWAS Catalog
study (the rule in the app's fertility scores). These tables list the strongest of those variants for each trait, as
the GWAS Catalog records them: the mapped gene, the allele whose effect is given, the signed effect per copy and the
p-value. Effects for the timing traits are in years per allele; for the conditions they are the study's reported beta,
signed so that a positive value raises the risk. "yes" marks variants among the 19 named in the readability table.

### Age at natural menopause

Ruth 2021 (PMID 34349265; GWAS Catalog GCST90320256), 201,323 European ancestry individuals: 52 lead variants after clumping; the 16 with the largest effects (years per allele).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs62237617 | TTC28 | T | +1.28 | 5e-42 |  |
| rs16991615 | MCM8 | A | +0.932 | below 1e-300 | yes |
| rs540836853 | PCED1CP | T | +0.666 | 2e-12 |  |
| rs41272475 | FIRRM, SELE | G | +0.612 | 9e-18 |  |
| rs569145577 | LINC02076 | T | +0.488 | 5e-15 |  |
| rs139906882 | ZNRF3 | T | +0.447 | 3e-24 |  |
| rs11668344 | TMEM150B | A | +0.429 | below 1e-300 |  |
| rs77100210 | YBX3 | C | +0.386 | 8e-79 |  |
| rs3750243 | RPL12P48 - EIF4EBP1 | C | +0.376 | 5e-261 |  |
| rs78566820 | ATXN8OS - RNU6-54P | G | +0.372 | 3e-13 |  |
| rs45547534 | FANCM | A | +0.37 | 2e-26 |  |
| rs2277339 | PRIM1, HSD17B6 | T | +0.354 | 2e-136 |  |
| rs142239484 | ZCCHC2 | T | +0.328 | 6e-9 |  |
| rs72755295 | EXO1 | G | +0.324 | 1e-37 |  |
| rs148681796 | ING4 | T | +0.306 | 2e-11 |  |
| rs353478 | UIMC1 | C | +0.298 | 3e-268 |  |

### Age at first period

Perry 2014 (PMID 25231870; GWAS Catalog GCST002541), Up to 182,413 European ancestry females: 109 lead variants after clumping; the 16 with the largest effects (years per allele).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs7759938 | LIN28B-AS1 | C | +0.12 | 8e-110 |  |
| rs10453225 | LINC01505 | G | +0.09 | 6e-66 |  |
| rs10980921 | ECPAS - ZNF483 | C | +0.09 | 2e-23 |  |
| rs466639 | RXRG | C | +0.08 | 2e-24 |  |
| rs6747380 | CCDC85A | A | +0.07 | 6e-28 |  |
| rs1079866 | LINC01449 - INHBA | G | +0.07 | 9e-24 |  |
| rs4756059 | PHF21A - FBLIM1P2 | T | +0.07 | 5e-13 |  |
| rs17086188 | CAST | A | +0.07 | 4e-8 |  |
| rs13179411 | JADE2 | T | +0.06 | 3e-20 |  |
| rs2947411 | LINC01875 - TMEM18 | A | +0.06 | 2e-19 |  |
| rs9321659 | Y_RNA - MCHR2 | A | +0.06 | 3e-16 |  |
| rs4369815 | LINC01876 | T | +0.06 | 2e-10 |  |
| rs11715566 | LINC03051, LSAMP | T | +0.05 | 2e-27 |  |
| rs1461503 | JHY - BSX | C | +0.05 | 3e-26 |  |
| rs9635759 | LINC02073 - CA10 | A | +0.05 | 2e-24 |  |
| rs1364063 | CYB5B - NFAT5 | C | +0.05 | 6e-21 |  |

### Menstrual cycle length

Laisk 2018 (PMID 30202859; GWAS Catalog GCST006958), 44,871 European ancestry women: 5 lead variants after clumping; the 16 with the largest effects (as reported).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs11031006 | ARL14EP-DT | A | -0.16 | 4e-36 | yes |
| rs13261573 | DOCK5 | A | -0.07 | 1e-10 |  |
| rs6670899 | RNU6-778P - RNU6-716P | A | -0.05 | 7e-13 |  |
| rs11042596 | H19 - IGF2 | G | +0.04 | 5e-8 |  |
| rs471811 | PGR-AS1 | C | -0.03 | 3e-8 |  |

### Polycystic ovary syndrome

Day 2018 (PMID 30566500; GWAS Catalog GCST007089), 10,074 European ancestry cases, 103,164 European ancestry controls: 14 lead variants after clumping; the 16 with the largest effects (as reported).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs9696009 | DENND1A | A | +0.202 | 8e-11 |  |
| rs11225154 | YAP1 | A | +0.179 | 5e-11 |  |
| rs2178575 | ERBB4 | A | +0.166 | 3e-14 |  |
| rs11031005 | ARL14EP-DT | T | -0.159 | 9e-13 |  |
| rs1784692 | ZBTB16 | T | +0.144 | 2e-10 |  |
| rs804279 | GATA4 - NEIL2 | A | +0.128 | 4e-12 |  |
| rs8043701 | CASC22 - TOX3 | A | -0.127 | 1e-9 |  |
| rs13164856 | IRF1, CARINH | T | +0.123 | 1e-10 |  |
| rs1795379 | KRR1 - RPL10P13 | T | -0.117 | 2e-9 |  |
| rs10739076 | PLGRKT - CD274 | A | +0.11 | 3e-8 |  |
| rs7563201 | THADA | A | -0.108 | 4e-10 |  |
| rs853854 | MAPRE1 | T | -0.0975 | 2e-9 |  |
| rs2271194 | ERBB3 | A | +0.0971 | 5e-9 |  |
| rs7864171 | AOPEP | A | -0.0933 | 3e-8 |  |

### Endometriosis

Koller 2026 (PMID 42056605; GWAS Catalog GCST90841385), 99,407 European ancestry cases, 1,093,534 European ancestry controls: 62 lead variants after clumping; the 16 with the largest effects (as reported).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs1209731 | NME7 | T | -0.0571 | 7e-14 |  |
| rs55938609 | WNT4 | C | +0.0523 | 3e-44 |  |
| rs114760566 | CYCSP55 - HMGA1 | A | +0.0363 | 3e-9 |  |
| rs10517343 | KDR - RN7SL822P | A | -0.0329 | 6e-41 |  |
| rs58415480 | SYNE1 | C | -0.0309 | 6e-57 |  |
| rs1865573 | GREB1 | A | -0.0302 | 2e-37 |  |
| rs11031005 | ARL14EP-DT | T | +0.0287 | 2e-55 |  |
| rs11652557 | CEP112 | A | -0.0271 | 5e-10 |  |
| rs1537377 | CDKN2B-AS1 | T | -0.0259 | 2e-28 |  |
| rs10860864 | IGF1, LINC02456 | T | -0.024 | 3e-15 |  |
| rs635634 | ABO - Y_RNA | T | +0.0239 | 9e-17 |  |
| rs4762308 | VEZT | A | +0.0224 | 2e-27 |  |
| rs72617705 | PDLIM5 - BMPR1B-DT | T | +0.0222 | 2e-10 |  |
| rs10913186 | PAPPA2 | C | -0.0219 | 1e-8 |  |
| rs2967685 | NFILZ | T | +0.0216 | 4e-13 |  |
| rs11621587 | RIN3 | C | +0.0215 | 2e-11 |  |

### Uterine fibroids

Kim 2025 (PMID 40050615; GWAS Catalog GCST90461958), 53,711 European ancestry female cases, 380,441 European ancestry female controls: 96 lead variants after clumping; the 16 with the largest effects (as reported).

| Variant | Mapped gene | Effect allele | Effect | p-value | In the readability table |
|---|---|---|---|---|---|
| rs78378222 | TP53 | T | -0.64 | 3e-132 |  |
| rs117245733 | LINC00598 | A | +0.332 | 1e-50 |  |
| rs805698 | COL17A1 | T | -0.311 | 7e-49 |  |
| rs79648198 | LBX1-AS1 | T | +0.229 | 2e-11 |  |
| rs58525255 | KANK1 | A | -0.221 | 2e-32 |  |
| rs58415480 | SYNE1 | C | -0.2 | 3e-113 |  |
| rs144795249 | SLC25A35 - ARHGEF15 | A | -0.199 | 1e-9 |  |
| rs149775438 | ANKRD26P2 - STOML3 | A | -0.183 | 2e-9 |  |
| rs11571497 | RAD52, WNK1 | T | +0.182 | 3e-8 |  |
| rs11031728 | THEM7P - WT1 | C | -0.164 | 1e-52 |  |
| rs538679208 | C10orf95-AS1 | A | +0.161 | 4e-11 |  |
| rs74555131 | DEPDC5 | A | +0.153 | 2e-10 |  |
| rs7103852 | BET1L, CIMAP1A | A | -0.15 | 3e-28 |  |
| rs7895531 | SORCS1 | A | +0.149 | 2e-9 |  |
| rs78842933 | CAV2-DT, CAV2 | T | -0.146 | 9e-9 |  |
| rs61768001 | WNT4 | T | -0.146 | 7e-55 |  |

Several of these are the same genes the notes discuss from other angles: MCM8 and the DNA repair genes for menopause,
LIN28B and ZNF483 for menarche, DENND1A for PCOS, WNT4 for endometriosis and gestational length, and TP53 for fibroids.
The full lists are what the lead-variant scores add up.

## From these notes to the app

The module's first build step chose its scores by a fixed rule (the app's fertility/scores.py, 2026-11-30): a PGS
Catalog score developed in Europeans and evaluated on the trait, ranked by the share of the trait it explains; under
0.5% the trait falls back to the lead variants of its GWAS Catalog study. The result:

| Trait | Scored from | Share of the trait explained by the best Catalog score |
|---|---|---|
| Age at natural menopause | Lead variants of GCST90320256 (Ruth KS 2021), 52 leads | Catalog's best 0.3%, below the 0.5% bar |
| Age at first period | PGS Catalog PGS002627 (Weissbrod O 2022), 831,098 variants | 10.1% (Incremental R2 (full model when combined with BOLT-LMM vs. covariates alone)) |
| Menstrual cycle length | PGS Catalog PGS002128 (Privé F 2022), 414,081 variants | 3.5% (Partial Correlation (partial-r)) |
| Endometriosis | PGS Catalog PGS002077 (Privé F 2022), 534,802 variants | 0.9% (Partial Correlation (partial-r)) |
| Uterine fibroids | Lead variants of GCST90461958 (Kim J 2025), 96 leads | Catalog's best 0.4%, below the 0.5% bar |
| Polycystic ovary syndrome | Lead variants of GCST007089 (Day F 2018), 14 leads | no Catalog score |
| Testosterone level in women | PGS Catalog PGS003507 (Ding Y 2023), 979,739 variants | 6.0% (partial-R2) |

Female infertility and AMH had neither a Catalog score nor a GWAS study with signed leads, and are not scored. The 16
named single variants are read from the chip (9) or imputed with measured accuracy (7, r² 0.82–1.00; the readability
table). Out of reach of the file, and named as such in the module: FMR1 repeat length, the karyotype (Turner, triple X,
translocations), mitochondrial variants, SMN1 copy number, and rare variants in POI and egg genes.

## Rare variants in large populations: the penetrance correction

Exome sequencing of whole biobanks has changed what single-gene results mean.

**Menopause.** In 132,370 UK Biobank exomes, rare damaging variants in CHEK2, DCLRE1A and HELB were linked to later
menopause and in TOP3A and CLPB to earlier menopause; six of the seven genes act in DNA damage repair, and rare CHEK2
variants were also linked to fibroids and PCOS (Ward 2022, PMID 35493704). A rare HELB missense variant caused POI and
early menopause in a Chinese family and in a knock-in mouse (Pan 2025, PMID 41212051). The common-variant study before
Ruth 2021 found 44 regions in about 70,000 women, enrichment in delayed-puberty genes, the first common coding variant in
BRCA1 linked to any complex trait, and a causal effect of later menopause on breast cancer of about 6% per year (Day
2015, PMID 26414677).

**POI.** In 104,733 women, 1.14% reported menopause before 40. For nearly all heterozygous variants in previously reported
POI genes even modest penetrance was ruled out: 99.9% of protein-truncating variants (13,699 of 13,708) were found in
reproductively healthy women. TWNK (1.54 years earlier menopause) and SOHLH2 (3.48 years) showed haploinsufficiency
effects; most POI is likely oligogenic or polygenic (Shekari 2023, PMID 37349538).

{{chart:penetrance|Protein-truncating variants in reported POI genes: how many were found in women without POI (Shekari 2023, UK Biobank).}}

**Puberty and parent of origin.** 123 menarche signals at 106 loci were enriched in imprinted regions, with three loci
(DLK1-WDR25, MKRN3-MAGEL2, KCNK9) showing parent-of-origin effects matching their known parental expression (Perry 2014,
PMID 25231870).

## Pregnancy and the placenta: three genomes at work

| Trait | Finding | Source |
|---|---|---|
| Gestational duration, preterm birth | Maternal loci at EBF1, EEFSEC, AGTR2 and WNT4; the WNT4 variant alters estrogen receptor binding | Zhang 2017, PMID 28877031 |
| Gestational duration (meta-analysis) | 15 loci for duration, four for preterm birth, seven new, including HAND2 | Pasanen 2023, PMID 37871108 |
| Preterm birth heredity | 25–40%, mostly maternal | Hallman 2019, PMID 30353040 |
| Birth weight | 190 signals; maternal blood-pressure-raising alleles lower the baby's weight, but only the fetus's own inherited alleles raise its later blood pressure | Warrington 2019, PMID 31043758 |
| Placental weight | 40 signals, 26 fetal; fetal genetically higher placental weight caused pre-eclampsia and shorter gestation | Beaumont 2023, PMID 37798380 |
| Ectopic pregnancy | Two loci, MUC1 proposed | Pujol Gualdo 2023, PMID 37877466 |
| Hyperemesis gravidarum | Ten loci across ancestries: GDF15, IGFBP7, PGR, GFRAL, and new ones including FSHB and TCF7L2 | Fejzo 2026, PMID 41981316 |
| Hyperemesis frequency | 0.3–2% of pregnancies | Fejzo 2018, PMID 29563502 |
| Postpartum depression | Heritability 0.14; correlated with depression, bipolar and anxiety, with possibly unique components | Guintivano 2023, PMID 37849304 |
| Twinning per allele | Twin births rose 18% per copy of rs11031006-G (FSHB) and 9% per rs17293443-C (SMAD3); a twinning score was linked to having children and earlier first birth | Mbarek 2016, PMID 27132594 |

FSHB appears in cycle length, menopause, endometriosis, PCOS, twinning, nausea in pregnancy and age at first birth: one
hormone gene spanning the whole reproductive life.

## From genetics to medicines

The genetics and the medicines meet at the KNDy neurons (see the cycle notes). A variant near TACR3, the neurokinin-3
receptor, lowered the risk of hot flushes (odds 0.76 per allele) in primary care records (Ruth 2023, PMID 37784116),
consistent with earlier studies (Crandall 2017, PMID 28231077; Zhao 2021, PMID 33906203). Fezolinetant, a
neurokinin-3 receptor antagonist, reduced the frequency and severity of hot flushes in phase 3 trials (Lederman 2023,
PMID 36924778; Johnson 2023, PMID 36734148), including in women unsuitable for hormone therapy (Schaudig 2024,
PMID 39557487). Kisspeptin, upstream in the same circuit, triggered egg maturation in 95% of women at high risk of OHSS
(Abbara 2015, PMID 26192876) and raised LH pulsatility in women with hypothalamic amenorrhea, though repeated doses
caused desensitisation (Jayasena 2014, PMID 24517142; Jayasena 2009, PMID 19820030).

## Genetic conditions and reproduction

Women with inherited conditions now reach reproductive age in growing numbers, and each condition has its own
reproductive profile.

| Condition | Reproductive finding | Source |
|---|---|---|
| Cystic fibrosis (CFTR) | Most men and some women have reduced fertility; CFTR modulators changed fertility, pregnancy and lactation | Shteinberg 2021, PMID 34284004; Taylor-Cousar 2020, PMID 32825766 |
| Sickle cell disease | The ovary is an end organ; reserve declines faster | Pecker 2022, PMID 36485154 |
| Beta-thalassaemia major | Most women infertile from hypogonadotropic hypogonadism through iron overload; 1.5% of people worldwide are carriers | Roussou 2013, PMID 24396593; Castaldi 2016, PMID 27335221 |
| Hereditary haemochromatosis (HFE) | C282Y homozygotes 0.68% of women in UK Biobank; HFE genotypes shift iron status | Tamosauskaite 2019, PMID 30657865; Milman 2025, PMID 40322196 |
| Marfan syndrome | More gynaecological disorders and obstetric complications; pregnancy-related aortic dissection | Imbroane 2024, PMID 39470919; Smith 2017, PMID 28371362 |
| Ehlers-Danlos syndromes | Raised risk of almost all gynaecological and obstetric diagnoses, more fertility care | Imbroane 2026, PMID 41572880 |
| Hereditary leiomyomatosis (FH) | Germline FH mutations in 71.4% of families with suspected HLRCC: fibroids with kidney cancer risk | Gardie 2011, PMID 21398687 |
| Lynch syndrome (mismatch repair) | Lifetime endometrial cancer risk 40–60%, equal to or above colorectal | Meyer 2009, PMID 19078925 |
| Mitochondrial disease | Mitochondrial donation and PGT reduced transmission | Hyslop 2025, PMID 40673696 |
| FMR1 premutation, mid-range | Carriers with 70–90 repeats had the lowest reserve; AGG interruptions correlated with reserve | Lekovich 2018, PMID 29267266 |

**Fibroids across ancestries.** By 50, over 80% of Black women and nearly 70% of white women in the US had fibroids,
arising earlier in Black women (Baird 2003, PMID 12548202).

**Endometriosis and cancer.** Ovarian cancer is more common in women with endometriosis, especially endometrioid and
clear-cell types (Steinbuch 2024, PMID 38673891; Bogani 2025, PMID 40072346).

## Embryo technologies at the frontier

**Non-invasive testing.** Embryos release cell-free DNA into the culture medium, an alternative to biopsy (Bakalova
2025, PMID 40428374); for beta-thalassaemia, concordance with biopsy was 57.6% using medium alone and higher with
blastocoel fluid (Ou 2021, PMID 35126312).

**Editing.** Germline editing in human embryos meets hurdles such as loss of heterozygosity and mosaicism (Bekaert 2022,
PMID 35305903); the 2018 He Jiankui case, in which edited embryos became babies, is analysed in depth
(Greely 2019, PMID 31666967).

## A gene atlas by cycle step

Each step of the cycle, from the brain to the placenta, and the genes the evidence in these notes ties to it.

| Step | Genes with evidence | What variation does | Sources in these notes |
|---|---|---|---|
| GnRH neurons migrate (before birth) | ANOS1, FGFR1, CHD7 and others | Kallmann syndrome: no puberty, no sense of smell | Kim 2008; Kałużna 2021 |
| Pulse generator (KNDy) | KISS1, KISS1R, TAC3, TACR3 | Hypogonadotropic hypogonadism; hot flushes later in life | Young 2010; Ruth 2023 |
| GnRH and its receptor | GNRH1, GNRHR | Cycle length (GNRH1), twinning; CHH | Laisk 2018; Mbarek 2024; Topaloglu 2016 |
| Pituitary FSH | FSHB | Cycle length, menopause, PCOS, endometriosis, twinning, nausea | Ruth 2016; Hayes 2015; Mbarek 2016; Fejzo 2026 |
| FSH and LH receptors | FSHR, LHCGR | Response to stimulation; twinning (FSHR) | Čuš 2019; Mbarek 2024 |
| Puberty timing | LIN28B, MKRN3, DLK1, MC3R/GPR83, ZNF483 | Earlier or later menarche; precocious puberty | Sulem 2009; Abreu 2013; Kentistou 2024 |
| Resting follicle pool | DNA repair (CHEK2, BRCA1, HELB, MCM8), FOXL2, NOBOX, FIGLA | Menopause timing; POI | Ruth 2021; Ward 2022; Qin 2015 |
| Follicle growth | AMH, AMHR2, BMP15, GDF9, SMAD3 | AMH level, PCOS, POI, twinning | Verdiesen 2022; Gorsic 2019; Mbarek 2016 |
| Steroid production | DENND1A, CYP19A1, CYP21A2 | Androgen excess (PCOS, CAH) | Dapas 2019; Falhammar 2015 |
| Meiosis in the egg | SMC1B, STAG3, MCM8/9, TUBB8 | Aneuploidy, POI, maturation arrest | Carioscia 2026; Llano 2014; Feng 2016 |
| Fertilisation and the zona | ZP1, ZP2, ZP3 | Empty follicles, failed fertilisation | Luo 2020 |
| Early embryo | Maternal-effect genes (NLRP5, PADI6, KHDC3L, NLRP7); PLK4 | Embryo arrest, moles, mitotic aneuploidy | Tong 2022; Han 2023; McCoy 2015 |
| Endometrium | PGR, WNT4, GREB1 | Cycle length (PGR), endometriosis, gestational duration | Laisk 2018; Nyholt 2012; Zhang 2017 |
| Uterine muscle | MED12 (somatic), FH | Fibroids | Li 2024; Gardie 2011 |
| Implantation and placenta | FLT1 (fetal), KIR/HLA-C, KCNQ1 | Pre-eclampsia, placental growth | McGinnis 2017; Hiby 2004; Beaumont 2023 |
| Pregnancy symptoms | GDF15, GFRAL, IGFBP7 | Hyperemesis | Fejzo 2024 |
| Clotting | F5, F2 | Thrombosis with hormones and pregnancy | Vandenbroucke 1994; Alnor 2024 |

## Presenting genetic results: design guidance from the evidence

These follow from the studies above, and from the app's rule of risk and evidence without clinical advice.

1. **Scores as positions, with the share explained.** A menopause or PCOS score places a person on a distribution; how
   much of the trait it explains belongs next to it (11% for menarche, Kentistou 2024; heritability of time to pregnancy
   28%, Ahrenfeldt 2020), so a "Top 5%" is not read as a verdict.
2. **The extremes are where the signal is.** The menarche and menopause scores matter most at the top and bottom
   percent (11–14-fold for puberty; POI risk equal to FMR1 premutation for menopause).
3. **Single variants by consequence, not by gene.** Factor V Leiden and prothrombin speak to contraception, pregnancy and
   IVF clotting first (34.7-fold with the pill; Vandenbroucke 1994); their link to miscarriage is weak (RCOG 2023).
4. **Rare variants are not results.** Consumer arrays produce many false rare calls (Weedon 2021; Tandy-Connor 2018),
   and even true heterozygous variants in POI genes are almost never causal (Shekari 2023).
5. **Ancestry stated with every score.** Scores built in Europeans predict less well in others (Martin 2019; Scannell
   Bryan 2022).
6. **Expect information, not behaviour change.** Communicating genetic risk does not by itself change behaviour, and did
   not raise anxiety or depression in the trials (Hollands 2016).
7. **Name what DNA cannot read.** Chromosomes, FMR1 repeats, mitochondrial variants and most rare variants are out of
   reach of a consumer file; a module should say so where they would matter.

## Carriers: what a couple can pass on

Fertility does not end at conception; for a couple planning a child, the genetics that matter most may be the recessive
conditions both partners carry silently. The app's inheritance module already works on pairs.

**How common carrier couples are.** In 766 couples screened in IVF and the general population, 10.4% of individuals
carried a pathogenic variant in at least one tested gene; 22.6% of couples had one carrier partner and 2.6% were at
increased risk of an affected child (Capalbo 2021, PMID 34021342). In 2,010 Chinese couples screened across 1,736 genes,
5.3% were at increased risk (Xiao 2026, PMID 42026640); 38.5% of 2,530 individuals carried at least one pathogenic
variant, the commonest in hearing-loss genes and Wilson disease (Lu 2025, PMID 40553156). In 1,642 Thai exomes, 34%
carried a pathogenic variant in the 113 ACMG-recommended genes, 39% with G6PD (Chetruengchai 2024, PMID 38167091).
Detection probabilities differ greatly between unrelated and consanguineous couples (Schmidtke 2022, PMID 35661981);
couples of second cousins or closer and their children make up about 10.4% of the world's population (Dahdouh 2016,
PMID 26721321).

{{chart:carriers|Carrier findings in expanded screening (Capalbo 2021; Xiao 2026; Lu 2025).}}

| Condition | Carrier finding | Can the chip read it? | Source |
|---|---|---|---|
| Spinal muscular atrophy | 1.70% of 22,913 Chinese women (1 in 59); 2.6% in Saudi Arabia, global 1.25–2% | No: a copy-number change (SMN1) | Zhang 2024, PMID 38284446; Al Jumah 2022, PMID 36062320 |
| Sickle cell trait (HBB rs334) | Linked to venous thromboembolism and chronic kidney disease; pregnancy effects largely unknown | Yes, a single variant | Wilson 2020, PMID 32064587 |
| Haemoglobinopathies and thalassaemia | The commonest severe monogenic disorders; carrier screening before conception recognised in many countries | Partly | Traeger-Synodinos 2017, PMID 28110577 |
| G6PD deficiency (X-linked) | 400 million people; heterozygous women vary with X-inactivation | Some variants | Peters 2009, PMID 19546473; Wang 2014, PMID 24958328 |
| Ashkenazi Jewish panels | Up to 10 tests offered, with variable panels and prices | Founder variants partly | Leib 2005, PMID 15775754 |
| Cystic fibrosis | First panethnic screening recommendation | Common variants partly | Gregg 2021, PMID 34285390 |

**Cancer genes in the same panel.** Protein-truncating variants in ATM, BRCA1, BRCA2, CHEK2 and PALB2 were associated with
breast cancer in more than 113,000 women (Dorling 2021, PMID 33471991). They bear on fertility through reserve (BRCA1),
through decisions about preimplantation testing, and through the timing of risk-reducing surgery.

## Rare conditions behind primary amenorrhea

When periods never start, the causes in two hospital series were gonadal dysgenesis (24% and 33.3%), Müllerian anomalies
such as MRKH (36.7% in one), hypothalamic (23.3%) and pituitary causes (Jabeen 2019, PMID 30868785; Islam 2021,
PMID 34137542). Chromosomal abnormalities account for 10–13% of POI, 45,X the commonest cause of primary amenorrhea
(Barros 2020, PMID 33299945); among 100 Tunisian women with POF, 18 had chromosomal abnormalities (Ayed 2014,
PMID 25433561).

| Condition | What it is | Source |
|---|---|---|
| Swyer syndrome (46,XY gonadal dysgenesis) | Female body with an XY karyotype and streak gonads; presents as primary amenorrhea, sometimes from SRY mutations | Cherukuri 2022, PMID 36158407; Bannour 2025, PMID 40073224 |
| Complete androgen insensitivity (AR) | 46,XY, female body, primary amenorrhea; 1 in 20,000–64,000 | Mendoza 2013, PMID 22812659 |
| 17α-hydroxylase deficiency (CYP17A1) | Delayed puberty, primary amenorrhea and hypertension; 465 reported cases, about half XY | Willemsen 2025, PMID 39500362; Beştaş 2022, PMID 34724156 |
| Aromatase deficiency (CYP19A1) | Recessive; girls fail to develop at puberty and virilise | Bulun 2014, PMID 24485503 |
| McCune-Albright syndrome (GNAS) | Peripheral precocious puberty with recurrent ovarian cysts | Gesmundo 2006, PMID 16789619 |
| Combined pituitary hormone deficiency (PROP1) | Missing LH and FSH with other pituitary hormones | Wu 1998, PMID 9462743; Pfäffle 2011, PMID 21396574 |
| Familial pituitary adenoma (AIP, MEN1) | Pituitary adenomas affect about 1 in 1,000; germline AIP or MEN1 mutations are rare | Beckers 2013, PMID 23371967; Daly 2019, PMID 30822274 |

Karyotype abnormalities were found in 2.1% of patients with recurrent implantation failure, 2.5% of the women, above
the 0.6% of normo-ovulatory women (De Sutter 2012, PMID 24753890).

## Bleeding and clotting: the two sides of haemostasis

**Bleeding.** Von Willebrand disease is the most common inherited bleeding disorder, with heavy periods and postpartum
bleeding among its main signs (Seidizadeh 2024, PMID 39054329). Up to 50% of women presenting with heavy periods were
diagnosed with an inherited platelet disorder in the studies reviewed, and women with such disorders had a higher risk of
endometriosis (Gresele 2019, PMID 31477229).

**Clotting.** Pregnancy raises the risk of thromboembolism four- to five-fold, 80% of it venous, at 0.49–1.72 per 1,000
pregnancies; inherited thrombophilia is among the risk factors (James 2009, PMID 20008211). Sickle cell trait also raises
venous thromboembolism (Wilson 2020).

## Mosaic embryos and the egg count

In 1,000 mosaic embryo transfers, euploid embryos implanted more often (57.2%) than mosaic ones (46.5%; 41.8% for
whole-chromosome mosaicism), allowing a ranking for clinical use (Viotti 2021, PMID 33685629). The number of mature eggs
needed for at least one euploid blastocyst rose with age in 2,660 IVF cycles with PGT-A (Rodríguez-Varela 2024,
PMID 38848954).

## HPV and cervical genetics

Cervical cancer follows infection with high-risk HPV, and host genetics, mainly at the HLA locus, modifies the risk
(Ramachandran 2021, PMID 34680286; Beckhaus 2025, PMID 39891432; Takeuchi 2019, PMID 30412241).

## How often the key variants occur, by population

A result card that says "one in N people carry this" must say in whom. The frequencies below are from the studies cited
in these notes; the app's own European panel figures are in the genotype table.

| Variant or condition | Frequency reported | Population | Source |
|---|---|---|---|
| Factor V Leiden | About 5% carry it | White Europeans, Jews, Israeli Arabs, Indians | De Stefano 1998, PMID 9763354 |
| Factor V Leiden | Virtually absent | Africans, Asians, Amerindians | De Stefano 1998, PMID 9763354 |
| Factor V Leiden and prothrombin G20210A | 0.2% each | Thai population | Angchaisuksiri 2000, PMID 10996828 |
| Prothrombin G20210A | 0–15.9% across ethnic groups | 113 studies, 61,876 people | Dziadosz 2016, PMID 27058219 |
| CHEK2 c.1100delC | 0.5% of controls | European breast cancer studies | Schmidt 2016, PMID 27269948 |
| FMR1 premutation | 1 in 600 women (0.17%) | A population screen of reproductive-age women | Ain 2024, PMID 39320553 |
| Spinal muscular atrophy carriers | 1.70% (1 in 59); 2.6% | Chinese women; Saudi Arabia | Zhang 2024, PMID 38284446; Al Jumah 2022, PMID 36062320 |
| Non-classic CAH (affected) | 0.1% to a few percent; 3.7% reported in Ashkenazi Jews | Caucasians; specific groups | Falhammar 2015, PMID 26082286; Hannah-Shmouni 2017, PMID 28541281 |
| HFE C282Y homozygotes | 0.68% of women | UK Biobank, older participants | Tamosauskaite 2019, PMID 30657865 |
| Beta-thalassaemia carriers | About 1.5% of the world's population | Highest in Mediterranean, Arab and Asian origins | Castaldi 2016, PMID 27335221 |
| G6PD deficiency heterozygotes | 30.4% of pregnant women | Ghana | Mockenhaupt 2003, PMID 12581435 |
| Triple X (47,XXX) | About 1 in 1,000 females | General | Davis 2020, PMID 32578162 |
| Turner syndrome | About 1 in 2,500 newborn girls | General | Porcu 2023, PMID 38116311 |
| Consanguinity | Up to 10% of the world's population; about 63% in Pakistan | Global; Pakistan | Oniya 2019, PMID 30502592; Iqbal 2022, PMID 35421973 |

The spread is the point: the same variant can be common in one population and absent in another, so a module should
report frequencies with the population they come from, and treat its European reference as one population among many.

## Questions people ask, and what the evidence answers

These are the questions a fertility module will be asked about genetics. Each answer uses only findings cited in these
notes.

**Can my DNA tell me if I can get pregnant?** Not directly. The heritability of time to pregnancy is 28% in women and 4%
in men (Ahrenfeldt 2020, PMID 32624213), and the infertility GWAS found genetic risk loci but no score that predicts an
individual's fertility (Venkatesh 2025, PMID 40229599). What the DNA can do is place a person on the genetics of the
conditions and timings that shape fertility: menopause, puberty, PCOS, endometriosis, fibroids.

**Will I have an early menopause?** The menopause score is the strongest genetic predictor available; at the top 1% the
risk of POI equals that of FMR1 premutation carriers (Ruth 2021, PMID 34349265), and in UK Biobank the score predicted POI
better than FMR1 repeat length (AUC 0.64 against 0.60) (Morbey 2026, PMID 42001465). Smoking brings menopause forward by
about 1.5–2 years (Biela 2002, PMID 12184031), and genetic predisposition to smoking raised pregnancy loss (Yuan 2021,
PMID 34187701).

**My mother had an early menopause. Will I?** Menopause age is strongly heritable (0.71–0.72 in twins, 0.85–0.87 in
sisters; de Bruin 2001, PMID 11527915), and a family history of early menopause raises the risk of early menopause (de
Bruin 2001).

**Does my DNA say I have PCOS?** No; PCOS is diagnosed from symptoms and tests. The PCOS score says how many of the known
risk variants a person carries; PCOS is strongly genetic and the score is linked to cardiometabolic outcomes in women and
men (Moolhuijsen 2026, PMID 42026183; Zhu 2022, PMID 34969092). Genetically higher BMI raises PCOS risk steeply (2.76 per
SD; Dobbie 2023, PMID 37015099).

**Will my daughter have endometriosis?** Mothers and sisters of women with endometriosis had a 7.2-fold risk (Moen 1993,
PMID 8213105). The 42 loci explain up to 5% of the variance (Rahmioglu 2023, PMID 36914876), so a score shifts the odds
modestly.

**I carry factor V Leiden. What does that mean for me?** One copy raises the risk of venous thrombosis about threefold, two
copies about 5.6-fold (Alnor 2024, PMID 39167180); with the combined pill, the risk was about 35-fold higher than in women
with neither (Vandenbroucke 1994, PMID 7968118). Its link to miscarriage is weak, and heparin did not raise live birth in
women with recurrent loss and inherited thrombophilia (Quenby 2023, PMID 37271152).

**Should I worry about MTHFR?** Its links to pregnancy loss are inconsistent across ancestries (Wu 2012, PMID 22313097),
and the RCOG does not recommend routine testing for it (Regan 2023, PMID 37334488).

**Does a variant in a POI gene mean I will have POI?** Almost never: 99.9% of protein-truncating variants in reported POI
genes were found in women without POI (Shekari 2023, PMID 37349538), and consumer arrays often call rare variants that are
not there (Weedon 2021, PMID 33589468; Tandy-Connor 2018, PMID 29565420).

**Can genetics tell which of my embryos to choose?** For chromosome errors, embryo testing exists, and its value as a
routine test is debated (see the cycle notes). For polygenic traits, the expected gain is small, about 2.5 cm of height or
2.5 IQ points (Karavani 2019, PMID 31761530), and depends strongly on the selection strategy (Lencz 2021,
PMID 34635206).

**Does an older father matter?** Each extra year of the father's age adds 1.51 new mutations to a child, against 0.37 for
the mother (Jónsson 2017, PMID 28959963).

**Will knowing my genetic risk change what I do?** On the evidence, by itself it does not: DNA-based risk information did
not change smoking, diet or physical activity in 18 studies, and did not raise anxiety or depression (Hollands 2016,
PMID 26979548).

**Are these results valid for me if I am not of European ancestry?** Less so: current scores are several times more
accurate in Europeans (Martin 2019, PMID 30926966), and European menarche variants replicated weakly in women of African
descent (Scannell Bryan 2022, PMID 34706928).

## Glossary

| Term | Meaning in these notes |
|---|---|
| Allele | One version of a variant; everyone carries two, one from each parent |
| Variant (SNP) | A position in the DNA where people differ by one letter |
| Locus, signal | A region of the genome linked to a trait; one locus can hold several independent signals |
| GWAS | A study that scans common variants for links to a trait |
| Effect size | How much one copy of an allele shifts a trait (years, months, an odds ratio) |
| Odds ratio | How much the odds of an outcome change; 1 is no change |
| Heritability | The share of a trait's variation in a population due to genetic differences |
| Polygenic score | A weighted sum of a person's variants, placed on a population's distribution |
| Percentile, "Top N%" | Where a person's score sits among the reference people |
| Imputation | Filling in unmeasured variants from a reference panel |
| r² (imputation) | How well an imputed variant matches the true genotype; 1 is perfect |
| Penetrance | The chance that a carrier of a variant develops the condition |
| Mendelian randomisation | Using variants as a natural experiment to test cause and effect |
| Genetic correlation | How much two traits share their genetic influences |
| Monogenic | Caused largely by one gene |
| Polygenic | Shaped by many variants of small effect |
| Oligogenic | Caused by variants in a few genes together |
| Somatic mutation | A change acquired in some cells during life, not inherited |
| De novo mutation | A new change in a child not present in either parent |
| Mosaicism | Cells of different genetic make-up in one person or embryo |
| Aneuploidy | A missing or extra chromosome |
| Karyotype | The count and structure of a person's chromosomes |
| Carrier | A person with one copy of a recessive variant, usually unaffected |
| Founder variant | A variant common in one population because it descends from a shared ancestor |
| Imprinting | Genes expressed only from the mother's or only from the father's copy |
| Haploinsufficiency | One working copy of a gene is not enough |
| Ancestry portability | How well a score built in one population works in another |

## What did not hold up

Null and conflicting results matter as much as positive ones: they are what a module should not promote.

| Claim tested | What the studies found | Source |
|---|---|---|
| A genome-wide variant profile predicts ovarian response to FSH | No genomic predictors found in a proof-of-principle GWAS | van Disseldorp 2011, PMID 21316307 |
| CYP2D6, 3A4 and 3A5 genotypes predict clomiphene response | Concordance 36.7%, kappa below zero: no predictive value in anovulatory PCOS | Robin 2021, PMID 34690927 |
| LHCGR rs2293275 raises PCOS risk | No association in any genetic model across 10 studies | Thomas 2024, PMID 39658874 |
| The PROGINS progesterone receptor variant causes infertility | Not related to endometriosis-associated or idiopathic infertility | Gimenes 2010, PMID 21243274 |
| Skewed X inactivation causes recurrent miscarriage | No association at 80% or 90% skewing in one meta-analysis | Sui 2015, PMID 26096034 |
| Cumulus-cell mitochondrial DNA copy number picks the embryo that implants | No difference between implanted and non-implanted embryos in good-prognosis patients | Liu 2021, PMID 33771465 |
| FMR1 premutation is a strong, threshold cause of POI | 6.9% of carriers reported POI; no threshold with strong predictive power | Morbey 2026, PMID 42001465 |
| Heterozygous variants in reported POI genes cause POI | 99.9% of truncating variants found in women without POI | Shekari 2023, PMID 37349538 |
| Heparin helps women with inherited thrombophilia and recurrent loss | Live birth 72% against 71% | Quenby 2023, PMID 37271152 |
| Telling people their genetic risk changes their behaviour | No effect on smoking, diet, activity or other behaviours | Hollands 2016, PMID 26979548 |
| Polygenic embryo selection gives large gains | About 2.5 cm of height or 2.5 IQ points on average | Karavani 2019, PMID 31761530 |
| PCOS shares genetic roots with psychiatric disorders | No significant genetic correlations; a depression link likely through BMI | Jiang 2021, PMID 34051085 |

## What the module could show

These notes now cover the genetic layers of fertility, every reproductive GWAS, the monogenic and chromosomal archetypes,
the embryo, pharmacogenetics, carriers and the evidence on communicating results. They suggest a module built on six
ideas.

**1. Scores for timing and conditions, on the age frame.** The menopause score (290 loci) on the reserve track, the
menarche score (1,080 signals), and scores for PCOS, endometriosis and fibroids, each shown as "Top N% · direction" with
the share of the trait the score explains beside it. At the extremes the menopause score carries POI risk equal to the
FMR1 premutation (Ruth 2021), and the menarche score 11–14-fold risks of delayed or early puberty (Kentistou 2024).

**2. Single variants by consequence.** Factor V Leiden and prothrombin speak to contraception, pregnancy and IVF clotting
(34.7-fold with the pill; Vandenbroucke 1994); FSHB to cycle length, menopause and twinning; CHEK2 to breast cancer first
and menopause second; MCM8 and LIN28B as small pushes on timing. The variant cards set out what each can and cannot say.

**3. Carrier status as a couple result.** About 2.6–5.3% of couples are at increased risk of a recessive condition in
expanded screening (Capalbo 2021; Xiao 2026). The chip reads some carriers (sickle cell trait, some CFTR and founder
variants) but not others (SMA, FMR1); the module should say which.

**4. The egg-quality track as research.** PLK4 and SMC1B are the first common variants linked to embryo aneuploidy,
framed as early research.

**5. Leave out or flag.** MTHFR for pregnancy loss (inconsistent; not recommended for testing), single heterozygous
variants in reported POI genes (not penetrant), FSHR genotypes for drug dosing (limited clinical relevance), polygenic
embryo selection (small expected gain), and anything that needs sequencing, karyotyping or repeat sizing.

**6. Honest framing.** Heritability of time to pregnancy is 28% (Ahrenfeldt 2020); scores work best in the ancestry they
were built in (Martin 2019); genetic results inform but do not by themselves change behaviour (Hollands 2016).
