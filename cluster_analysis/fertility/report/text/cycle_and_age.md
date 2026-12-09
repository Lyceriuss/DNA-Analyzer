# The female cycle and how it changes with age

Every number in these notes comes from a paper whose record (title, journal, abstract) is saved in
sources/cycle.json, fetched from PubMed by fetch.py. Citations read (first author year, PMID). The notes speak in
risk and evidence: what studies measured, in whom, and how large the effect was.

## In one page

A woman is born with all the eggs she will ever have. Each egg sits in a follicle, a small sac of support cells. From
puberty on, a group of follicles starts growing every month, one of them wins, releases its egg (ovulation), and
the empty follicle turns into a gland that prepares the womb lining. If no embryo arrives, the lining is shed and the
cycle starts again.

Two things decline with age, and they decline at different speeds:

- **The number of eggs** (the ovarian reserve). It falls from birth on, and faster after the mid-thirties. When about
  a thousand follicles are left, periods stop: that is the menopause, at around 50–51 on average.
- **The quality of the eggs**, mostly whether an egg divides its chromosomes correctly. Errors are least common in the
  late twenties and rise steeply in the late thirties and forties. These errors shape the curve of natural fertility
  over life (Gruhn 2019) and are the leading genetic cause of pregnancy loss (Hassold 2001).

The result, measured in large studies:

{{numbers:headline}}

Lifestyle and health conditions shift these odds by smaller amounts. Smoking brings the menopause earlier and lowers the
egg count; a high or very low body weight lowers the chance of conceiving each month; polycystic ovary syndrome,
endometriosis, thyroid disease and some infections act on specific steps. Moderate alcohol and caffeine have shown
little measurable effect in the larger recent studies. The rest of these notes go through each step in more detail.

## The cycle, step by step

### The control loop: brain, pituitary, ovary

The cycle is run by a feedback loop between three organs. In the hypothalamus, at the base of the brain, nerve cells
release gonadotropin-releasing hormone (GnRH) in pulses. The pulses are set by kisspeptin, made by neighbouring
neurons; puberty begins when this "kiss" between kisspeptin and the GnRH neurons reactivates the loop
(Spaziani 2021, PMID 33271219). The KNDy neurons (kisspeptin, neurokinin B and dynorphin) are the current model of the
pulse generator (PMID 38170643).

GnRH tells the pituitary to release two hormones: follicle-stimulating hormone (FSH), which grows follicles, and
luteinising hormone (LH), which triggers ovulation and keeps the corpus luteum working. The ovary answers with
oestradiol, inhibin and, after ovulation, progesterone, which feed back on the brain and the pituitary (in the figure, every ovarian hormone also signals back up the chain).

```mermaid
flowchart TB
  H["Hypothalamus<br/>kisspeptin sets GnRH pulses"] --> P["Pituitary<br/>FSH and LH"]
  P --> F["Growing follicles<br/>theca: androgens<br/>granulosa: oestradiol, inhibin"]
  F --> O["Ovulation<br/>LH surge"]
  O --> CL["Corpus luteum<br/>progesterone, oestradiol, inhibin A"]
  F --> E["Endometrium<br/>grows on oestradiol"]
  CL --> E2["Endometrium<br/>made receptive by progesterone"]
```

### Follicles: from a resting pool to one winner

The ovary holds a fixed number of non-growing follicles, established before birth; there is no adult stem cell supply
that refills it (Faddy 1992, PMID 1291557; Wallace 2010, PMID 20111701). Follicles leave the resting pool in a
steady trickle, most of them to die (atresia) rather than ovulate. Wallace and Kelsey found that the rate at which
follicles are recruited rises from birth to about age 14 and then falls towards the menopause (PMID 20111701).

Within each cycle, an FSH rise at the turn from one cycle to the next stimulates a cohort of growing follicles, which
release inhibin B. One dominant follicle is selected in the mid-follicular phase; as it grows it makes more and more
oestradiol and inhibin A for about a week before ovulation. Responsiveness to the gonadotropins, IGF binding proteins
and the follicle's blood supply decide which follicle wins. Two-thirds of women grow two follicle waves per cycle and a
third grow three; three-wave cycles are longer, with a later oestradiol rise and LH surge (Mihm 2011, PMID 20869180).

One model of selection: as soon as FSH crosses a threshold, one follicle is selected and starts making oestradiol,
which pushes FSH back below the threshold, so the window for a second follicle closes (Lyu 2026, PMID 42014065). This
is why one egg, not several, is released in most cycles.

Oestradiol is made by two cell types working together, the two-cell, two-gonadotropin model: LH drives the outer theca
cells to make androgens, and FSH drives the inner granulosa cells to convert those androgens into oestradiol
(Wu 2026, PMID 42477782).

### Ovulation

The LH surge follows a week of rising oestradiol from the dominant follicle (Mihm 2011, PMID 20869180). It remodels the follicle wall (plasmin and collagenase activity), thins its apex until it ruptures, and completes the
egg's maturation, which depends on the granulosa cells (Thibault 1988, PMID 3134395).

### The luteal phase and the lining of the womb

After ovulation the follicle becomes the corpus luteum, which makes progesterone, oestradiol and inhibin A in response
to LH pulses and peaks 6–7 days after ovulation. Without a pregnancy it regresses on its own; hCG from an implanting
embryo rescues it from about 8 days after conception. The lining of the womb (endometrium) grows on oestradiol,
changes under progesterone, and is shed when progesterone falls: menstruation is started by progesterone-responsive
decidual cells and carried out by prostaglandins, vasoconstriction and matrix metalloproteases from white blood cells
(Mihm 2011, PMID 20869180).

### How long the phases really are

Textbooks use a 28-day cycle with ovulation on day 14. Real cycles vary a lot. In 612,613 ovulatory cycles from
124,648 app users who tracked temperature and LH tests, the mean cycle was 29.3 days, the follicular phase 16.9 days
(95% range 10–30) and the luteal phase 12.4 days (95% range 7–17) (Bull 2019, PMID 31482137). In 80,000 Japanese
app users the follicular phase averaged 17.1 days and the luteal phase 11.8 (Mitake 2023, PMID 37192936). Mihm puts
normal cycle length at 26–35 days with about 5 days of bleeding (PMID 20869180).

{{chart:cycle|One cycle at the mean lengths measured in 612,613 app-tracked cycles (Bull 2019). The fertile window is the six days ending on ovulation day (Wilcox 1995); most successful embryos implant 8–10 days after ovulation (Wilcox 1999).}}

### The fertile window

In 221 women who collected daily urine while trying to conceive, conception happened only when intercourse fell in a
six-day window ending on the day of ovulation. The chance per cycle rose from 0.10 for intercourse five days before
ovulation to 0.33 on the day of ovulation itself (Wilcox 1995, PMID 7477165). The window moves: on every day from day
6 to day 21 of the cycle, at least 10% of women were in their fertile window, and only about 30% of women had a window
entirely within days 10–17. A late ovulation cannot be predicted from earlier cycles: 4–6% of women whose cycle had
not ended were potentially fertile in its fifth week (Wilcox 2000, PMID 11082086).

### Implantation and the first losses

In the same cohort, among pregnancies that lasted at least six weeks, hCG first appeared 6–12 days after ovulation,
and 84% implanted on day 8, 9 or 10. A quarter of all conceptions (48 of 189) ended in an early loss, and the later the
implantation, the higher the risk:

{{chart:implant|Share of conceptions ending in early loss by the day of implantation after ovulation, 189 conceptions (Wilcox 1999, PMID 10362823).}}

Only about 30% of conceptions reach a live birth; embryos are estimated to account for a third of implantation
failures and the receptivity of the endometrium for the other two-thirds (Craciunas 2019, PMID 30624659). Measures of
receptivity (lining thickness, pattern, blood-flow indices, molecular markers) are associated with pregnancy but
predict it poorly in an individual woman (PMID 30624659).

## How fast couples conceive

In 346 couples using natural family planning to time intercourse from their first cycle, the cumulative chance of
conceiving was 38% after one cycle, 68% after three, 81% after six and 92% after twelve. 10.4% did not conceive
(Gnoth 2003, PMID 12923157). Most couples who will conceive naturally do so within six timed cycles.

{{chart:ttp|Cumulative chance of conceiving by cycle, 346 couples timing intercourse (Gnoth 2003, PMID 12923157).}}

Across populations, a pooled 17.5% of people experience 12-month infertility at some point in life, and 12.6% at a
given time (Cox 2022, 133 studies, PMID 36483694). Infertility here means no pregnancy after a year of trying; it is
not sterility. In 782 European couples, outright sterility was about 1% and did not change with age; what rose with age
was the share needing longer than a year (Dunson 2004, PMID 14704244). Between 43% and 63% of the couples who had not
conceived in 12 cycles would conceive in the next 12, depending on age (PMID 14704244).

Stopping contraception does not delay fertility: in 22 studies of 14,884 women, 83.1% conceived within 12 months, with
no difference between hormonal methods and IUDs or by duration of pill use (Girum 2018, PMID 30062044).

## Age: the one factor that dominates

### The egg pool shrinks, and faster after the mid-thirties

Faddy's model of follicle counts at known ages fitted two exponential rates, not one: follicle numbers fall at 9.7% a
year until about 25,000 remain at age 37.5, then at 23.7% a year, reaching 1,000 at about 51, the threshold that
matches the median age of menopause. Had the earlier rate continued, menopause would come at 71 (Faddy 1992,
PMID 1291557). Wallace and Kelsey's larger model estimates that by 30, 95% of women have only 12% of their pre-birth
maximum left, and by 40 only 3%; age alone explains 81% of the variation in follicle numbers (PMID 20111701).

{{chart:follicles|Non-growing follicles by age, from Faddy's bi-exponential model: 25,000 at 37.5 years, then a faster decline to the 1,000 that marks the menopause (Faddy 1992, PMID 1291557). Log scale.}}

Faddy's model also shows what losing follicles early does: a 50% loss before 30 brings the menopause to about 44; a 90%
loss in childhood could bring it as early as 27 (PMID 1291557). This is the logic behind treatment damage to the ovary
(chemotherapy, surgery) shortening reproductive life.

### Measuring the reserve: AMH, FSH and their limits

Anti-Müllerian hormone (AMH) is made by growing follicles, so its level in blood tracks the size of the reserve. In
3,260 healthy women and girls AMH peaks at 24.5 years and then declines to the menopause; age alone explains 34% of
its variation (Kelsey 2011, PMID 21789206). The declining cohort of antral follicles first raises FSH, then makes the
cycle irregular; AMH tracks the cohort best (Broekmans 2009, PMID 19589949).

What AMH does not do is predict natural fertility. In 750 women aged 30–44 without known infertility, those with low AMH
(below 0.7 ng/mL) had the same chance of conceiving by 6 cycles (65% against 62%) and by 12 cycles (84% against 75%)
as women with normal AMH; high FSH and inhibin B were not predictive either (Steiner 2017, PMID 29049585). Ovarian
reserve tests predict how many eggs IVF stimulation will yield, not the chance of a natural pregnancy
(Broekmans 2009, PMID 19589949). For the menopause, a systematic review of 41 studies (28,858 women) found that lower
age-specific AMH goes with earlier menopause, but alone it cannot place the menopause more precisely than a window of
2–12 years in women under 40; very low AMH in a young woman flags a raised risk of premature ovarian insufficiency
(Nelson 2023, PMID 36651193).

### Egg quality: chromosome errors

An egg has to halve its chromosomes in two divisions (meiosis). When a pair is not separated correctly, the egg is aneuploid: an embryo from it has a missing or extra
chromosome and, except in rare cases (Down syndrome, trisomy 21; Edwards syndrome, trisomy 18; Turner syndrome,
monosomy X), it does not survive (Mikwar 2020, PMID 32800274). Aneuploidy is found in at least 5% of clinically
recognised pregnancies and is the leading genetic cause of pregnancy loss (Hassold 2001, PMID 11283700).

Errors follow a U-shaped curve with age. Following chromosome segregation in eggs from girls and women aged 9 to 43,
Gruhn and colleagues found whole-chromosome errors more common in young girls, and loss of the cohesion that holds
chromosome pairs together dominating as women age (Gruhn 2019, PMID 31604276). In 15,169 embryo biopsies from IVF,
aneuploidy was lowest at 26–30, above 40% at 23 and under, and rose predictably after 26; the share of women with no
normal embryo at all was 2–6% at 26–37, 33% at 42 and 53% at 44 (Franasiak 2014, PMID 24355045).

{{chart:euploid|Share of IVF patients whose embryos were all aneuploid, by age, 15,169 embryo biopsies (Franasiak 2014, PMID 24355045).}}

The causes, reviewed by Mikwar 2020 (PMID 32800274): recombination failure (too few crossovers to hold pairs
together), cohesin deterioration (the protein complex that holds the paired chromosomes together wears down with age), a weaker spindle assembly checkpoint, changes in histone and tubulin modifications, and mitochondrial
dysfunction. Mitochondrial DNA copy number and function fall with age in the ovary as in other tissues (Chiang 2020,
PMID 32896666).

### DNA repair and the pace of ovarian ageing

DNA double-strand breaks build up in the resting follicles with age, while the oocytes' expression of the repair genes
BRCA1, MRE11, RAD51 and ATM falls. Mice lacking Brca1 had fewer primordial follicles and poorer fertility; boosting
Brca1 improved oocyte survival; and young women carrying BRCA1 mutations had lower AMH than controls (Titus 2013,
PMID 23408054). DNA damage response genes are also the strongest theme in the genetics of menopause timing: see the
genetics notes.

The ovary itself ages around the eggs. Reviews describe a stiffening, fibrotic stroma (TGF-β/Smad, Wnt/β-catenin and
PI3K/Akt signalling, excess collagen and hyaluronan) that disturbs follicle growth and hormone production, which repeated
ovulation and inflammation may drive (Edepli 2026, PMID 41296685), and theca cells that turn senescent and
inflammatory with age (Wu 2026, PMID 42477782). Wang's review groups the mechanisms as telomeres, mitochondria,
oxidative stress, DNA damage, protein homeostasis, aneuploidy, apoptosis and autophagy within the ovary, plus changes
in the brain–pituitary loop (Wang 2023, PMID 37024976).

```mermaid
flowchart LR
  A["Fixed pool at birth"] --> B["Steady loss<br/>(recruitment, atresia)"]
  B --> C["Fewer follicles<br/>lower AMH, higher FSH"]
  C --> D["Shorter follicular phase<br/>then irregular cycles"]
  D --> M["Menopause<br/>about 1,000 follicles"]
  Q["Cohesin decay<br/>fewer crossovers<br/>DNA repair falls<br/>mitochondria decline"] --> R["More aneuploid eggs"]
  R --> S["Lower chance per cycle<br/>more miscarriage"]
```

### What this means per cycle and per year

Committee Opinion 589 (American College of Obstetricians and Gynecologists with the American Society for Reproductive
Medicine) states that fecundity falls gradually but significantly from about 32 and more rapidly after 37; their committee opinion sets the
evaluation point at 6 months of trying after 35, and sooner after 40 (Committee Opinion 589, PMID 24559617).

In the European natural family planning cohort, the share of couples not conceiving within a year was 8% for women
aged 19–26, 13–14% for 27–34 and 18% for 35–39, and the male partner's age mattered from the late thirties
(Dunson 2004, PMID 14704244).

{{chart:dunson|Share of couples not conceiving within 12 cycles, by the woman's age, adjusted for intercourse timing and frequency (Dunson 2004, PMID 14704244).}}

Leridon's simulation, combining monthly conception chances, miscarriage and age-related sterility, gives the chance of a
conception ending in a live birth:

{{chart:leridon|Chance of a conception ending in a live birth, by the woman's age when she starts trying (Leridon 2004, PMID 15205397).}}

The same model found that IVF makes up for only half of the births lost by postponing a first attempt from 30 to 35,
and for under 30% when postponing from 35 to 40 (PMID 15205397). Habbema's model asked how late a couple can start and
still reach a family size with a 90% chance: with IVF as an option, 35 for one child, 31 for two and 28 for three;
without IVF, 32, 27 and 23. Accepting a 75% chance or lower moves these ages 4–11 years later (Habbema 2015,
PMID 26185187).

### Miscarriage rises with age

In all 421,201 pregnancies in Norway in 2009–13, the risk of miscarriage was lowest at 25–29 (10%), rose rapidly after
30 and reached 53% at 45 and over. Each previous miscarriage raised the risk of the next: an age-adjusted odds ratio of
1.54 after one, 2.21 after two and 3.97 after three in a row (Magnus 2019, PMID 30894356).

### Cycles change before they stop

Cycles shorten with age before they become irregular. Mean cycle length fell by 0.18 days, and the follicular phase by
0.19 days, per year of age from 25 to 45, while the luteal phase stayed about the same (Bull 2019, PMID 31482137); in
Japanese app users the follicular phase was shorter at 40–49 (Mitake 2023, PMID 37192936). The Stages of Reproductive
Aging Workshop (STRAW+10) stages the transition by bleeding pattern and hormones: a late reproductive stage, an early
transition with persistent changes in cycle length, a late transition with long gaps, and the final menstrual period
(Harlow 2012, PMID 22344196). Through the transition, more cycles are anovulatory: in late perimenopause most cycles
(over 60%) had no ovulation, yet a quarter of cycles longer than 60 days still did, so conception remains possible
(O'Connor 2009, PMID 19568209).

### When the menopause comes

In 51,450 women from nine studies the median age at the final period was 50 (interquartile range 48–53); 2% reached it
before 40 and 7.6% at 40–44 (Mishra 2017, PMID 28119483). In a larger pooled cohort of 207,231 women, 1.9% had a
premature and 7.3% an early menopause (Zhu 2018, PMID 30481189). A first period at 11 or younger raised the risk of a
premature menopause (relative risk ratio 1.80), more so in women without children (PMID 28119483).

Premature ovarian insufficiency (POI), loss of ovarian function before 40, affects at least 1 in 100 women and 1 in
1,000 before 30 (Touraine 2024, PMID 39266563); the 2024 ESHRE guideline cites new data putting its prevalence at
3.5% (Panay 2024, PMID 39647506), and a meta-analysis of 31 studies found a pooled 3.7%, higher in countries with a
lower Human Development Index (Golezar 2019, PMID 30829083). Its causes include medical treatment (ovarian surgery,
chemotherapy), metabolic and autoimmune disease, infections and chromosomal and gene variants; in most women the cause
is not found (PMID 39266563).

## What shifts the odds

The factors below were measured in cohorts or trials. Effects are given as fecundability ratios (the chance of
conceiving per cycle relative to a reference group: 0.80 means 20% lower per cycle) or as odds and risk ratios.

{{chart:forest|Fecundability ratio per cycle against the reference group, with 95% confidence intervals: body weight against normal weight in 3,033 women (Boxem 2024, PMID 39298166) and weekly alcohol servings against none in 6,120 women (Mikkelsen 2016, PMID 27581754).}}

### Smoking

In 207,231 women, current smokers had about twice the risk of a premature menopause (relative risk ratio 2.05) and an
early one (1.80) compared with never smokers; former smokers had a much smaller excess (1.13 and 1.15). The risk rose
with intensity, duration and pack-years, and smoking for 15–20 years was the strongest predictor. Women who had quit
more than 10 years earlier had the same risk as never smokers (Zhu 2018, PMID 30481189). Reviews describe effects on
the reserve, steroid production, ovulation, the fallopian tubes and implantation (Dhage 2024, PMID 38756292).

### Body weight

In 3,033 Dutch women planning a pregnancy, each unit of BMI lowered fecundability by 2% (ratio 0.98); overweight women
had a ratio of 0.88 and women with obesity 0.72. Underweight (odds ratio 1.88), overweight (1.35) and obesity (1.67) all
raised the odds of subfertility, and overweight (1.49) and obesity (1.44) raised the odds of miscarriage. Obesity in
the male partner raised the odds of subfertility too (1.69) (Boxem 2024, PMID 39298166). Obesity acts on the brain–pituitary
loop, the ovary and egg, and the endometrium (Schon 2024, PMID 38704081). Higher BMI goes with a slightly
later menopause, underweight with a slightly earlier one (Tao 2015, PMID 25203893). In randomised trials of lifestyle
advice for women with infertility and obesity, the advice lowered BMI slightly (−1.3) but showed no clear effect on live
births (Boedt 2021, Cochrane, PMID 33914901).

### Alcohol, caffeine, diet and supplements

In 6,120 Danish women, fewer than 14 servings of alcohol a week showed no discernible effect on fecundability; at 14
or more the ratio was 0.82 with a wide interval (0.60–1.12). The study could not separate regular from binge drinking
(Mikkelsen 2016, PMID 27581754). Gaskins' review of diet and fertility concludes that the evidence for a harmful
effect of moderate alcohol and caffeine "seems less solid than it once did"; that supplemental folic acid goes with less
infertility, fewer losses and better treatment success; that long-chain omega-3 fats appear to help; that vitamin D
matters little outside deficiency; and that diets rich in seafood, poultry, whole grains, fruit and vegetables go with
better fertility (Gaskins 2018, PMID 28844822). Dairy and soy have not been consistently linked to poorer fertility
(PMID 28844822). A Cochrane review of 63 trials of antioxidants in subfertile women rated the evidence of benefit low to
very low (Showell 2020, PMID 32851663).

Folic acid before conception also protects the baby: in the MRC trial in 1,817 women with a previous pregnancy affected
by a neural tube defect, folic acid cut the risk by 72% (relative risk 0.28); the other vitamins tested had no
significant effect (MRC 1991, PMID 1677062).

### Stress, sleep and shift work

Salivary stress markers measured before conception (cortisol and alpha-amylase) were not associated with pregnancy loss
in 337 pregnancies (Lynch 2018, PMID 29490045). For night shift work, a review found the weight of evidence pointing to
night work as a risk factor for miscarriage, menstrual disturbances with imprecise effect sizes, and too little data on
time to pregnancy (Fernandez 2016, PMID 26854708).

### Conditions that act on specific steps

- **Polycystic ovary syndrome (PCOS)**: 10% of women of reproductive age by the Rotterdam criteria, 6% by the stricter
  NIH criteria (Bozdag 2016, PMID 27664216). It disturbs ovulation and carries metabolic and pregnancy risks; the 2023
  international guideline added AMH as an alternative to ultrasound for diagnosis in adults (Teede 2023,
  PMID 37580314).
- **Endometriosis**: about 5–10% of women of reproductive age, 176 million worldwide; lining-like tissue outside the
  womb causing inflammation, pain and infertility (Zondervan 2018, PMID 30026507). It acts through pelvic anatomy and
  adhesions, inflammation, the ovarian reserve and the receptivity of the endometrium (Bonavina 2022, PMID 36387918).
- **Thyroid disease**: thyroid disorders affect follicle growth, fertilisation and implantation; thyroid autoimmunity
  goes with a lower reserve; hyperthyroidism carries a higher miscarriage risk (Concepción-Zavaleta 2023,
  PMID 37866272).
- **Chlamydia**: in 5,704 Dutch women followed up to 8 years, tubal factor infertility occurred at 1.3 per 1,000
  person-years after a chlamydia infection against 0.2 without; a first infection before 20 carried the highest risk
  (Hoenderboom 2019, PMID 30606817).
- **Cancer treatment**: AMH fell significantly after BEACOPP (lymphoma) and FEC plus docetaxel (breast cancer), more so
  in older patients (Berjeb 2021, PMID 33307239).
- **Endocrine-disrupting chemicals**: a 2025 review finds strong support for a role of these chemicals in abnormal
  puberty, impaired fertility, premature menopause and PCOS, while noting that causality is hard to prove in humans
  (Parent 2025, PMID 40404936).

### Puberty is starting earlier

Breast development, the first sign of puberty in girls, began on average almost 3 months earlier per decade from 1977
to 2013 across 30 studies (Eckert-Lind 2020, PMID 32040143). Age at menarche matters for the end of reproductive life:
an early first period raises the risk of an early menopause (Mishra 2017, PMID 28119483).

## Preserving fertility: eggs frozen younger

Eggs frozen by vitrification and warmed later performed as well as fresh eggs in one centre's 128 cycles:
fertilisation 70% against 72%, and live birth or ongoing pregnancy 39% against 35%. Overall, 6.4% of warmed eggs
became a live-born child, and the authors give age-specific estimates of births per number of eggs frozen
(Doyle 2016, PMID 26604065). Because egg quality falls with age (Franasiak 2014, PMID 24355045), the age at which eggs
are frozen, not the age at which they are used, sets their chromosome error rate.

In UK IVF (91,035 women, 144,734 complete cycles), an updated model gives a 32-year-old with two years of infertility a
42% chance of a live birth in the first complete cycle and 77% over three (Ratna 2023, PMID 37632223).

## The cycle in more depth: the machinery

### The pulse generator in the brain

GnRH is released in pulses, and the pulses come from a small population of cells in the arcuate nucleus that make
kisspeptin, neurokinin B and dynorphin (KNDy cells): kisspeptin drives each pulse, neurokinin B starts the synchronised
burst and dynorphin ends it (Moore 2023, PMID 38170643; Uenoyama 2021, PMID 34566891). Nutrition and day length act on
this network (Nestor 2023, PMID 36990389). Estrogen feeds back on GnRH both ways, negatively most of the cycle and
positively before ovulation, through estrogen receptor α on kisspeptin neurons; this solved a decades-old question of
where the feedback acts (Uenoyama 2021, PMID 34502135). The body's circadian clocks take part in timing reproductive
cycles, and circadian disruption may impair fertility (Nied 2025, PMID 40339688). The same KNDy cells are the target of
the neurokinin-B genetics in the genetics notes (TACR3 in hypogonadotropic hypogonadism).

### From resting follicle to ovulation: months, not days

Follicle growth is a long process: the follicle that ovulates comes from a cohort of preantral follicles that began
differentiating their theca about 85 days earlier (Gougeon 1986, PMID 3558758). Several months pass before a newly
growing follicle reaches the preantral stage (0.15 mm), then another 70 days to 2 mm; the kit system controls the start
of growth (Gougeon 2010, PMID 20362973). The pathway that wakes resting follicles (PI3K–PTEN–Akt–Foxo3) was over-active in
a mouse model of endometriosis, depleting the reserve (Takeuchi 2019, PMID 31219551). AMH, from granulosa cells of
growing follicles, holds back the recruitment of resting follicles and lowers the sensitivity of growing ones to FSH
(Chen 2023, PMID 37410375; Yu 2022, PMID 35565634). Most growing follicles die by atresia, where oxidative stress in
granulosa cells is a key driver (Liu 2023, PMID 37298157).

The egg ovulated this month began its final growth months earlier. The CoQ10 regimen linked to pregnancy in one
meta-analysis ran for three months before stimulation (Shang 2024, PMID 39019217), a span comparable to that final
growth.

**The monthly start.** FSH starts to rise about four days before the period begins (median day −4), as estrogen falls
with the dying corpus luteum, and this timing did not change with reproductive age (Miro 2005, PMID 15471927). The
follicles recruited at the end of one cycle are those that grow in the next (le Nestour 1993, PMID 8345049). A short
follicular phase is an early sign of declining reproductive competence, from an earlier and higher FSH rise that
recruits and selects the lead follicle sooner (Cédrin-Durnerin 2003, PMID 14567886). The first hormonal sign of ovarian
ageing is a fall in inhibin B in the early follicular phase, letting FSH rise (Robertson 2002, PMID 12190835; Dasgupta
2006, PMID 16498368), and fertility is compromised long before cycles become irregular (Klein 1998, PMID 9917946).

**Selecting one follicle.** FSH and estradiol act together so that the selection of one dominant follicle suppresses the
selection of others, a stochastic process in one model (Lyu 2026, PMID 42014065); follicle development, recruitment and
selection hold clues to ovarian ageing (Macklon 1998, PMID 9871911).

**Holding and releasing the egg.** The egg waits in prophase of the first meiotic division, held by high cAMP inside it;
cGMP made by the granulosa cells (through NPPC and its receptor NPR2) diffuses into the egg to keep it arrested, and the
LH surge releases it (Liu 2013, PMID 23217677; Pei 2023, PMID 37784186). Ovulation itself resembles acute inflammation:
reactive oxygen species, immune cells and tissue remodelling lead to rupture (Chen 2025, PMID 41180501).

**The corpus luteum.** Its progesterone production depends entirely on LH, yet the fall in progesterone at the end of the
luteal phase is not explained by LH alone; StAR, the protein that brings cholesterol into the mitochondria, falls
(Devoto 2002, PMID 11900886). Without pregnancy the corpus luteum regresses; with pregnancy, hCG from the embryo rescues
it (Devoto 2009, PMID 18793774; Baird 2003, PMID 12533407).

### Phase lengths as they are, not as the textbook draws them

In three pooled cohorts of women without known subfertility, the mean cycle was 30.3 days (median 29), the follicular
phase 18.5 days (median 17) and the luteal phase 11.7 days (median 12). Within the same woman, cycle length varied by
more than 7 days in 43.0%, the follicular phase by more than 7 days in 41.7%, and the luteal phase by more than 3 days in
58.8%. Women over 30 had shorter cycles and shorter follicular phases than those under 30 (Najmabadi 2020,
PMID 32104920).

{{chart:phasevar|Share of women whose cycle features varied beyond a threshold between their own cycles (Najmabadi 2020, three cohorts).}}

Over a year of 676 ovulatory cycles in 53 women with normal cycles, the luteal phase was less variable than the
follicular phase, but 55% had at least one short luteal phase (under 10 days) and 17% at least one cycle without
ovulation (Henry 2024, PMID 39320898). Urinary LH of 15 mIU/ml or more fell within a day of ultrasound-dated ovulation in
70% of cycles (Leiva 2026, PMID 42935701). Daily temperature rhythms from 4,682 cycles have been modelled against the
chance of conception (Kiss 2026, PMID 41588649).

### Implantation: timing decides

In 189 natural conceptions, 75% lasted at least six weeks and 25% ended in early loss. In pregnancies that continued,
hCG first appeared 6 to 12 days after ovulation, and 84% implanted on day 8, 9 or 10. Later implantation meant more loss:
13% of conceptuses that implanted by day 9 were lost, 26% on day 10, 52% on day 11 and 82% after day 11 (Wilcox 1999,
PMID 10362823).

{{chart:implantday|Early pregnancy loss by day of implantation after ovulation (Wilcox 1999, 189 natural conceptions).}}

The endometrium is receptive only in a window, about days 20 to 24 of a cycle, through apposition, adhesion and
invasion (Achache 2006, PMID 16982667). In humans the endometrium decidualises every cycle whether or not an embryo
arrives, driven by the rise of progesterone and local cAMP; the decidual cells nourish and protect the embryo, and respond
to each embryo by either promoting implantation or facilitating early rejection (Gellersen 2014, PMID 25141152). Intercourse around implantation did not
lower fecundability (Stanford 2020, PMID 32756956).

The early embryo is fragile: about 50% of fertilised eggs arrest before implantation, and live imaging of human and
monkey embryos found the second mitotic divisions the most error-prone, with extra centrioles one cause (Li 2026,
PMID 42276044); errors also arise immediately before implantation (Abdelbaki 2026, PMID 41131150). The genetics notes
cover PLK4, the centriole gene whose maternal variants raise mitotic errors.

**The placenta.** Successful placentation needs trophoblast to remodel the spiral arteries of the uterus; when it
fails, the result is linked to pre-eclampsia (Staff 2022, PMID 32971013; Torres-Torres 2024, PMID 39062815).

### Menstruation

Progesterone withdrawal triggers menstruation: the endometrium either supports a pregnancy or sheds (Critchley 2020,
PMID 32031903). Shedding is an inflammatory event with an influx of immune cells (Berbic 2014, PMID 25247830; Critchley
2001, PMID 11895208), followed by scarless repair from endometrial stem and progenitor cells (Wang 2024, PMID 39456113);
an organoid model now reproduces the cycle in the lab (Nikolakopoulou 2026, PMID 42055004). Only 49% of 207 women
complaining of heavy periods lost 80 ml or more when measured, and taller, older women with more pregnancies lost more
(Higham 1999, PMID 10192489).

### Desire and behaviour

In a preregistered diary study of 390 women over 40 days, naturally cycling women showed robust ovulatory decreases in
food intake and increases in sexual desire and initiation of sex, changes diminished in women using hormonal
contraception (Schleifenbaum 2024, PMID 38636206). Almost all populations show seasonal variation in births, mostly from
seasonal variation in conception (Bronson 1995, PMID 7610233).

## A cycle, day by day

This timeline gathers the measured physiology from the sections above into one cycle, the backbone a module's cycle
view could follow. Days are counted from the first day of bleeding; every range is from the studies cited, and the
person's own cycle may differ.

| Days | What happens | What was measured | Source |
|---|---|---|---|
| About −4 to 1 | FSH begins to rise as the corpus luteum dies and estrogen falls; the next cohort of follicles is recruited | FSH rise at a median of 4 days before bleeding, unchanged with reproductive age | Miro 2005, PMID 15471927 |
| 1–6 | Menstruation: progesterone withdrawal triggers inflammatory shedding, then scarless repair | Mean bleeding 6.2 days; only 49% of women complaining of heavy periods lost 80 ml or more | Najmabadi 2020, PMID 32104920; Higham 1999, PMID 10192489 |
| 1–17 (median) | Follicular phase: one follicle is selected and grows under FSH; AMH holds others back | Follicular phase mean 18.5 days, median 17; varied by more than 7 days within 41.7% of women | Najmabadi 2020, PMID 32104920 |
| Months before | The ovulating follicle began its final growth | Cohort differentiated about 85 days earlier; 70 days from 0.15 to 2 mm | Gougeon 1986, PMID 3558758; Gougeon 2010, PMID 20362973 |
| Days 6–21 (any) | The fertile window: the six days ending on ovulation | At least 10% of women fertile on every day from 6 to 21; only about 30% wholly within days 10–17 | Wilcox 2000, PMID 11082086 |
| Ovulation (median about day 17) | LH surge, released by estrogen's positive feedback through kisspeptin neurons; meiosis resumes and the follicle ruptures | Chance per act 0.10 five days before to 0.33 on the day of ovulation | Uenoyama 2021, PMID 34502135; Wilcox 1995, PMID 7477165 |
| Ovulation + 0–1 | Urinary LH test turns positive | LH ≥15 mIU/ml within a day of ultrasound ovulation in 70% | Leiva 2026, PMID 42935701 |
| Luteal phase (about 12 days) | Corpus luteum makes progesterone; temperature rises; the endometrium decidualises | Luteal phase mean 11.7 days, median 12; 55% of women had at least one luteal phase under 10 days in a year | Najmabadi 2020; Henry 2024, PMID 39320898 |
| About cycle days 20–24 | Window of implantation | Apposition, adhesion and invasion | Achache 2006, PMID 16982667 |
| Ovulation + 6–12 | Implantation; hCG appears and rescues the corpus luteum | 84% implanted on day 8, 9 or 10; loss 13% by day 9, 82% after day 11 | Wilcox 1999, PMID 10362823 |
| End of luteal phase | Without pregnancy, the corpus luteum regresses and progesterone falls | StAR falls although LH does not explain the decline | Devoto 2002, PMID 11900886 |

**Across a year.** In 676 ovulatory cycles, 17% of women had at least one cycle without ovulation (Henry 2024,
PMID 39320898), and a cycle without ovulation was followed by an ovulatory cycle with lower estradiol and progesterone
(Hambridge 2013, PMID 23589536).

**Across life.** Cycles shorten and grow slightly more variable with age, then from about 40–44 lengthen and vary much
more (Cunningham 2024, PMID 38702411); women over 30 had shorter follicular phases than those under 30 (Najmabadi 2020).
A short follicular phase is an early sign of declining reproductive competence (Cédrin-Durnerin 2003, PMID 14567886).

**What this means for a cycle view.** The day numbers are medians and ranges, not a template: the fertile window can fall
anywhere from day 6 to day 21, and both phases vary within a woman from cycle to cycle. A module that draws the cycle as
distributions, and moves them with the person's genetics (FSHB for cycle length, the menopause score for the age at
which cycles start to change), follows the evidence.

## Archetypes of fertility: an overview

{{numbers:arch}}

The studies group women with fertility problems into recurring types, each with its own cause, prognosis and set of
treatments tested in trials. The groups overlap (a woman with PCOS can also have endometriosis, and every type ages), and
about a quarter to a third of couples have no cause found at all. These archetypes are the units the evidence is
organised in, and so the units a module can speak in.

{{chart:archetypes|The archetypes in this part, with the size of each group. Prevalence figures are from the studies cited in each section, measured in different populations, so they are not shares of one whole.}}

How common is infertility at all? A review of 133 studies from 1990 to 2021 found five different ways of measuring it
(time to pregnancy forwards or backwards, current duration, self-report, constructed measures). Pooled, the lifetime
prevalence of 12-month infertility was 17.5% and the period prevalence 12.6%, with individual studies ranging from 3.3%
to 39.7% (Cox 2022, PMID 36483694). Infertility is defined as no clinical pregnancy after 12 months of regular
unprotected intercourse; men are solely responsible for 20–30% of cases and contribute to half (Vander Borght 2018,
PMID 29555319).

### Ovulation disorders by hormone pattern

Ovulation disorders split by where the cycle fails. When the brain's drive is low, gonadotropins are low: functional
hypothalamic amenorrhea (Gordon 2017, PMID 28368518) and high prolactin, "among the most common causes of hypogonadotropic
hypogonadism" (Auriemma 2023, PMID 36974474). When the drive is normal but no follicle is selected, the cause is mostly
PCOS. When the ovary has run out, FSH is high: premature ovarian insufficiency. The treatments differ accordingly: for
low gonadotropins, FSH and LH or pulsatile GnRH replace the missing signal; in PCOS, oral drugs come first and low-dose
FSH second (Messinis 2005, PMID 16006478); with POI there are few follicles left to stimulate.

## Archetype 1: polycystic ovary syndrome (PCOS)

### What it is and how common

PCOS is defined by two of three features under the Rotterdam criteria: irregular or absent ovulation, androgen excess
(measured, or seen as excess hair or acne), and many small follicles on ultrasound. Older definitions require more:
the NIH criteria require both ovulation disorder and androgen excess. Which definition is used changes the count. In the
most complete review (92 studies, 157,181 women), the global prevalence in adult women was 12.1% by Rotterdam, 7.9% by
NIH and 12.7% by the Androgen Excess Society criteria (Neven 2026, PMID 41528735). An earlier pooled estimate across
35 studies was 9.2% overall, 5.5% by NIH and 11.5% by Rotterdam (Salari 2024, PMID 38922413).

The combinations of features make four phenotypes. Phenotype A has all three; B has androgen excess and ovulation
disorder; C has androgen excess and polycystic ovaries but ovulates; D has ovulation disorder and polycystic ovaries
without androgen excess. In 422 women stimulated for IVF with all embryos frozen, phenotype A made up 21.6%, C 7.8%, D
38.2%, and polycystic ovaries alone 32.5% (Mackens 2022, PMID 35039225).

### Two biological subtypes

Clustering 893 women with PCOS by their hormones and metabolism, without using the diagnostic labels, found two
reproducible subtypes: a **reproductive** subtype (higher LH and SHBG, lower BMI and insulin) and a **metabolic**
subtype (higher BMI, glucose and insulin, lower SHBG and LH). The reproductive subtype made up 21–23% and the
metabolic 37–39%, the rest in between. The subtypes had their own
genetic associations, which suggests they are biologically distinct (Dapas 2020, PMID 32574161). The genetics notes
cover the loci.

### What it does to fertility and pregnancy

The core fertility problem is irregular or absent ovulation, one of the defining features. Pregnancy carries more risk: across 104
studies and 106,690 pregnancies, women with PCOS had higher odds of miscarriage, gestational diabetes, gestational
hypertension, pre-eclampsia and caesarean section, and the excess remained when age and BMI were matched and when the
analysis was restricted to high-quality studies (Bahri Khomami 2024, PMID 38965226).

### What the trials show

| Treatment | What the trials found | Source |
|---|---|---|
| Letrozole against clomiphene | Cumulative live birth 27.5% against 19.1% (rate ratio 1.44, 1.10–1.87) in 750 women; more ovulation | Legro 2014, PMID 25006718 |
| Letrozole (Cochrane) | Higher live birth than clomiphene (odds ratio 1.68) with the same rate of OHSS; 42 RCTs, 7,935 women | Franik 2018, PMID 29797697 |
| Letrozole (Cochrane update) | After excluding trials with doubtful data, letrozole still improves live birth and pregnancy over SERMs; 41 RCTs | Franik 2022, PMID 36165742 |
| Letrozole safety | 2.15% of babies with malformations; no increase against clomiphene in 14 randomised trials | Pundir 2021, PMID 33374012 |
| Weight loss | In women with PCOS and obesity, ovulation returned in 19% without weight loss and in over half of those who lost weight; each 1% of weight lost raised the odds by 5.6% | Samarasinghe 2026, PMID 41808368 |
| Lifestyle programmes | Improve body composition, androgen excess and insulin resistance; no trial measured live birth | Moran 2011, PMID 21735412 |
| Metformin | May raise live birth against placebo (odds ratio 1.59) with more gastrointestinal side effects | Morley 2017, PMID 29183107 |
| Ovarian drilling | May lower live birth slightly against medical ovulation induction in clomiphene-resistant PCOS; 38 trials | Bordewijk 2020, PMID 32048270 |
| Gonadotropins | Little or no difference between kinds of FSH in live birth or multiple pregnancy | Weiss 2025, PMID 40193219 |
| IVF with all embryos frozen | Cumulative live birth about 70% whatever the phenotype | Mackens 2022, PMID 35039225 |
| Freezing all embryos | In PCOS, live birth 49.3% with frozen against 42.0% with fresh transfer, and less OHSS | Chen 2016, PMID 27509101 |
| Egg maturation in the lab (IVM) | Ongoing pregnancy 22.3% against 50.6% with standard IVF; no OHSS | Zheng 2022, PMID 34849920 |

In the trials, the strongest single result is letrozole over clomiphene for ovulation induction. In IVF, freezing all
embryos raised live birth after the first transfer (rate ratio 1.17), lowered pregnancy loss (22.0% against 32.7%) and
cut OHSS from 7.1% to 1.3% in women with PCOS (Chen 2016, PMID 27509101), while in ovulatory women without PCOS live
birth did not differ (48.7% against 50.2%; Shi 2018, PMID 29320646).

## Archetype 2: hypothalamic amenorrhea (the brain stops the cycle)

### What it is

Functional hypothalamic amenorrhea is a chronic loss of ovulation without an organic cause, "often associated with
stress, weight loss, excessive exercise, or a combination thereof"; it is diagnosed by excluding other causes (Gordon
2017, PMID 28368518). The brain lowers its GnRH pulses, the pituitary its LH and FSH, and the ovary falls quiet with low
estrogen, which also costs bone.

### The energy-deficient athlete

The International Olympic Committee's concept of Relative Energy Deficiency in Sport extends the "female athlete triad"
(low energy, absent periods, low bone density) to every system: low energy availability is usually defined as under
30 kcal per kg of fat-free mass a day (Elliott-Sale 2018, PMID 30008240). Across 59 studies, 44.2% of female athletes
had low energy availability (Gallant 2025, PMID 39485653).

### What works

The cause is the treatment: restoring energy balance, weight and lowering stress. Where the cycle does not return,
replacing the brain's signal works well: with a pump giving GnRH in pulses, the cumulative pregnancy rate is estimated at
70–100% after six cycles, with few multiple pregnancies, and about 2.8 cycles on average to a pregnancy (Gronier 2014,
PMID 25245838). Pulsatile GnRH is as effective as gonadotropins with a lower multiple pregnancy rate (Messinis 2005,
PMID 16006478). In women recovered from anorexia but still without periods, the ovary responded more strongly to GnRH
than in other forms, suggesting the weight at which the axis works had not yet been reached (Germain 2017,
PMID 27887708).

## Archetype 3: low egg reserve and poor response

### Definitions

These are women whose ovaries yield few eggs when stimulated. The ESHRE Bologna criteria define poor response by two of
three: advanced age or another risk factor, a previous poor response (three eggs or fewer), and an abnormal reserve test
(Ferraretti 2011, PMID 21505041). The later POSEIDON criteria split "low prognosis" patients into four groups by age
(under or over 35) and by whether the reserve tests are normal or low; an expert Delphi consensus found them clinically
sound and named cumulative live birth the preferred measure of success (Alviggi 2024, PMID 39385174).

### Prognosis

The reserve affects the number of eggs, and age affects their quality. In poor responders, live birth per cycle was 6.8%
under 40 and 2.1% over 40; age (odds ratio 0.90 per year) and the number of eggs retrieved (1.95) independently
predicted live birth (Lebovitz 2022, PMID 36180882). In women with low reserve tests, early miscarriage after IVF was
more common: 1.57 times with AMH under 1.1 ng/ml and 1.62 times with an antral follicle count under 5, and women with
three or more miscarriages had a higher risk of early menopause in UK Biobank (Yi 2023, PMID 37713654).

Natural fertility is another matter: in 750 women aged 30–44 without known infertility who had been trying for three
months or less, a low reserve on AMH or FSH was **not** linked to a lower chance of conceiving (Steiner 2017,
PMID 29049585). A low reserve shortens the reproductive span and lowers the IVF yield; in a given month it does not
predict natural conception.

### What the trials show

- **Add-ons in poor responders.** In network meta-analyses, DHEA and CoQ10 raised clinical pregnancy (Zhang 2020,
  PMID 32045470), and CoQ10 ranked first for live birth (Zhu 2023, PMID 37464357); testosterone was linked to more live
  births (odds ratio 2.19) in four studies (Conforti 2025, PMID 39332623). The supplements notes cover these.
- **Added LH.** In 939 poor responders, adding LH to FSH did not change the number of eggs (3.3 against 3.6) (Humaidan
  2017, PMID 28137754).
- **Natural-cycle IVF.** In women with a severely low reserve on a modified natural cycle, triggering ovulation at a
  smaller follicle size cut the rate of premature ovulation (Lawrenz 2024, PMID 38348612).

## Archetype 4: premature ovarian insufficiency (POI)

POI is the loss of ovarian function before 40. The 2024 ESHRE guideline reports new data putting its prevalence at
3.5%, higher than previously thought, and covers 40 clinical questions from diagnosis to bone, heart, brain, sexual
function, fertility and hormone therapy (Panay 2024, PMID 39647506). The causes, where found, are genetic (see the
genetics notes), autoimmune, or from cancer treatment; most cases have no cause found. Ovarian function is not always
gone for good: in a small early study, women with POF and signs of autoimmunity who were stimulated conceived in about
40% of cases within three cycles (Blumenfeld 1993, PMID 8458491). Women with menstrual disturbance before POI showed
smaller ovaries and fewer antral follicles than controls (Qin 2011, PMID 21602150).

### Egg donation

For POI and for women whose own eggs give little chance, donated eggs carry the donor's age. In a population cohort,
cumulative live birth was 44.7% with donors under 30 and 43.3% with donors aged 30–34, falling to 33.6% at 35–37 and
22.6% at 38–40, independent of the recipient's own age (Hogan 2019, PMID 31248619). The father's age also lowered live
birth gradually in donation cycles, with no single threshold (Fraire-Zamora 2026, PMID 42838517). The endometrium
itself ages at the molecular and cellular level, which may impair receptivity (Pathare 2023, PMID 37468438).

## Archetype 5: endometriosis and adenomyosis

### What it is

Endometriosis is endometrial-like tissue outside the uterus, a chronic inflammatory disease affecting about 190 million
women worldwide, with pain, infertility, fatigue and other conditions, and a long delay to diagnosis (Horne 2022,
PMID 36375827). The 2022 ESHRE guideline challenges laparoscopy with histology as the gold standard for diagnosis (Becker
2022, PMID 35350465). The proposed routes to infertility are abnormal follicle development, oxidative stress, altered
immune function and hormones in the follicle and the pelvis, and reduced receptivity of the endometrium (Gupta 2008,
PMID 18672121). In IVF, advanced disease lowers success, through surgical loss of reserve and possibly through lower
response, egg quality, fertilisation, embryo development and implantation (Somigliana 2023, PMID 37936154).

### Prognosis: the Endometriosis Fertility Index

The EFI, scored at surgery from age, years of infertility, previous pregnancy, the disease and how well the tubes and
ovaries work at the end of the operation, predicts natural conception after surgery. In an external validation the
12-month pregnancy rate without IVF was 45.5% overall, from 16.7% at scores 0–3 to 62.6% at 9–10, and each point raised
the chance by 31% (Tomassetti 2013, PMID 23462390). The "least function" score, the state of tubes and ovaries, was the
strongest part (Li 2017, PMID 28776545).

### What the trials show

| Question | Finding | Source |
|---|---|---|
| Surgery for mild to moderate disease | Moderate-quality evidence that laparoscopic surgery increases live birth or ongoing pregnancy | Duffy 2014, PMID 24696265 |
| Surgery against diagnostic laparoscopy (update) | Moderate-quality evidence that surgery increases viable pregnancy; no live birth data | Bafort 2020, PMID 33095458 |
| Network of treatments | Surgery (odds ratio 1.63) or GnRH agonist (1.68) against placebo raised pregnancy | Hodgson 2020, PMID 32106991 |
| Surgery before IVF for endometriomas or deep disease | No gain in live birth: endometriomas 0.89 (0.68–1.16), deep disease 1.82 (0.70–4.77); 22 studies | Riemma 2026, PMID 41447907 |
| Endometrioma surgery and reserve | AMH falls after cystectomy; less with sutures than with bipolar coagulation | Paik 2024, PMID 38504428 |
| Cystectomy or ablation | Ablation keeps more antral follicles, cystectomy may recur less; no difference in fertility | Romeo 2026, PMID 42424709 |
| Freeze-all in IVF | Higher live birth with frozen transfer (odds ratio 1.31) in endometriosis; no difference in adenomyosis | Han 2025, PMID 40438397 |

Pregnancy carries more risk in severe disease: placenta previa had odds 2.84 overall and 6.61 in stage III–IV disease
(Busnelli 2024, PMID 39049473).

### Adenomyosis

Adenomyosis, endometrial tissue within the muscle of the uterus, was linked to lower live birth after IVF (odds ratio
0.59, 0.37–0.92) and lower clinical and ongoing pregnancy (Cozzolino 2022, PMID 34981458), and in 17 observational
studies to lower clinical pregnancy (0.69) and more miscarriage (2.17) after assisted reproduction, and to more
pre-eclampsia and preterm birth (Nirgianakis 2021, PMID 33191131).

## Archetype 6: tubal factor

When the tubes are blocked, egg and sperm cannot meet. IVF bypasses the tubes: in women with tubal factor, delivery per
transfer was 28.9%, falling with age from 48.4% under 30 to 4.3% over 42, and the cumulative rate over four cycles
reached 77%, comparing well with the best results of tubal surgery (Benadiva 1995, PMID 7589651).

**Hydrosalpinx.** A tube blocked at its end fills with fluid. Removing such tubes before IVF raised ongoing pregnancy and
live birth (odds ratio 2.13, 1.24–3.65) (Johnson 2002, PMID 11870100), without harming the ovarian response (Lin 2013,
PMID 23706676). Aspiration with or without sclerotherapy is the alternative studied where surgery is difficult (Cohen
2018, PMID 29248666).

**Flushing the tubes.** In 1,119 infertile women, hysterosalpingography with oil-based contrast led to more ongoing
pregnancies (39.7% against 29.1%, rate ratio 1.37) and live births (38.8% against 28.1%) within six months than
water-based contrast (Dreyer 2017, PMID 28520519).

**Reopening blocked tubes.** After fluoroscopy-guided recanalisation, clinical pregnancy was 51.2% with natural
conception and 57.6% with IUI, not different (Karadag 2025, PMID 40890272).

## Archetype 7: the uterus (fibroids, septum, polyps, adhesions)

| Finding | What the studies show | Source |
|---|---|---|
| Submucosal fibroids (bulging into the cavity) | Lower fertility; removal seems to help | Pritts 2009, PMID 18339376 |
| Subserosal fibroids (on the outside) | No effect on fertility; removal no benefit | Pritts 2009, PMID 18339376 |
| Intramural fibroids (in the wall) | Even under 3 cm: clinical pregnancy odds 0.53, live birth 0.59; removal no benefit; more than one fibroid lowers fertility | Pritts 2024, PMID 38935974 |
| Hysteroscopic removal of submucous fibroids | Clinical pregnancy odds 2.44 (0.97–6.17), uncertain | Bosteels 2018, PMID 30521679 |
| Polyps before IUI | Removal may raise pregnancy (low-quality evidence) | Bosteels 2018, PMID 30521679 |
| Septate uterus: resection against waiting | Live birth 31% against 35% (relative risk 0.88) in 80 women | Rikken 2021, PMID 33793794 |
| Septate uterus: cohort | Live birth 53.0% after resection against 71.7% with expectant management | Rikken 2020, PMID 32353142 |
| Septum resection (Cochrane) | Little or no difference in live birth; miscarriage may be slightly higher after resection | Joosse 2025, PMID 41268817 |
| Routine hysteroscopy before IVF | Live birth 57% against 54% (relative risk 1.06) in 750 women with a normal ultrasound | Smit 2016, PMID 27132052 |

Asherman syndrome, scarring inside the cavity, damages the basal layer from which the lining regrows; no evidence-based
treatment restores it reproducibly (Hwang 2024, PMID 38250040), and stem-cell and bioengineered therapies are at the
experimental stage (Rodríguez-Eguren 2024, PMID 38796750).

## Archetype 8: unexplained infertility

When ovulation, tubes and semen test normal, the infertility is called unexplained: 10–20% of infertile couples,
depending on the population and the tests (Isaksson 2004, PMID 15346664), around 15% in another review (Aboulghar 2003,
PMID 12592415). It is "not an absolute condition but rather a relative inability to conceive", and many couples conceive
without treatment (Isaksson 2004).

**Prognosis first.** Models built from routine data predict the chance of a natural live birth; a synthesis of three
earlier models was the most reliable across centres (Hunault 2004, PMID 15192070), and the original model gave reliable
predictions in a Canadian population after its average rate was adjusted (Hunault 2002, PMID 12215324). An opinion
paper proposes deciding on treatment from the estimated chances of natural and treated conception (Shingshetty 2022,
PMID 36382011).

| Trial | Finding | Source |
|---|---|---|
| IUI with stimulation against waiting (poor prognosis) | Cumulative live birth 31% against 9% (risk ratio 3.41) | Farquhar 2018, PMID 29174128 |
| Fast track to IVF (FASTT) | Pregnancy hazard ratio 1.25; median time to pregnancy 8 against 11 months; per-cycle pregnancy 7.6% clomiphene/IUI, 9.8% FSH/IUI, 30.7% IVF; FSH/IUI added nothing | Reindollar 2010, PMID 19531445 |
| FASTT long-term | Only 6.6% never had a live birth during their reproductive years | Vaughan 2022, PMID 34620454 |
| ASRM guideline | For most couples, 3–4 cycles of oral stimulation with IUI, then IVF | ASRM 2020, PMID 32106976 |

## Archetype 9: thyroid, prolactin and weight

**Thyroid antibodies.** In 952 women with thyroid peroxidase antibodies and normal thyroid function, levothyroxine before
conception gave the same live birth rate as placebo (37.4% against 37.9%) (Dhillon-Smith 2019, PMID 30907987). In
pregnant women with subclinical hypothyroidism, levothyroxine lowered pregnancy loss (risk ratio 0.69) but not live birth
(Provinciatto 2024, PMID 38676741).

**Prolactin.** High prolactin is among the most common causes of low gonadotropins; the treatment of choice for
prolactinomas is a dopamine agonist (Auriemma 2023, PMID 36974474).

**Weight.** Across 18 studies, obesity lowered fecundability (ratio 0.76) and so did overweight (0.93) (Zhou 2024,
PMID 39054661); the effect held in women with regular cycles (Gesink Law 2007, PMID 17095518). Obesity is linked to
ovulation problems through the brain–ovary axis, and to effects on the egg and early embryo (spindle formation,
mitochondria) (Broughton 2017, PMID 28292619). BMI outside the normal range in women and in men was linked to longer
time to pregnancy and to miscarriage (Boxem 2024, PMID 39298166).

The large weight-loss trials before treatment did not raise births:

- **LIFESTYLE** (577 obese infertile women): six months of lifestyle intervention before treatment did not raise the
  rate of healthy term singleton births within 24 months (Mutsaerts 2016, PMID 27192672); healthy live birth was 27%
  against 35% with prompt treatment, at lower cost (van Oers 2017, PMID 28486704).
- **FIT-PLESE** (379 women with obesity and unexplained infertility): intensive weight loss did not improve fertility
  or births against exercise alone (Legro 2022, PMID 35041662).
- **In PCOS** the picture differs: weight loss before clomiphene gave better ovulation and live birth than immediate
  treatment (Legro 2016, PMID 27172435; Legro 2015, PMID 26401593).

## Archetype 10: recurrent pregnancy loss

The prognosis is better than many expect: of women referred to a tertiary centre for recurrent miscarriage, 66.7% had a
live birth within five years and 71.1% within fifteen, less often with higher age and more previous losses (Lund 2012,
PMID 22183209).

| Treatment | Finding | Source |
|---|---|---|
| Progesterone, unexplained recurrent loss (PROMISE, 836 women) | Live birth 65.8% against 63.3%; no evidence of benefit | Coomarasamy 2016, PMID 27225013 |
| Progesterone, bleeding in early pregnancy (PRISM, 4,153 women) | Live birth 75% against 72% (1.03, 1.00–1.07); an important subgroup effect | Coomarasamy 2019, PMID 31067371; 2020, PMID 32609084 |
| Progestogens, network meta-analysis | Little or no difference overall; vaginal micronised progesterone may raise live birth after one or more previous losses | Devall 2021, PMID 33872382 |
| Aspirin before conception (EAGeR, 1,078 women) | Live birth 58% against 53%, not significant; higher in women with one recent loss | Schisterman 2014, PMID 24702835 |
| Heparin with inherited thrombophilia (ALIFE2) | Live birth 72% against 71%; the investigators advise against screening for inherited thrombophilia | Quenby 2023, PMID 37271152 |
| Antiphospholipid syndrome: aspirin plus heparin | Live birth higher than aspirin alone (risk ratio 1.29) | Shi 2021, PMID 34160390 |
| Antiphospholipid syndrome: network | Aspirin plus heparin supported as first line | Yang 2021, PMID 33081590 |

Antiphospholipid syndrome, an autoimmune clotting condition, is the archetype within recurrent loss where the trials show
treatment working; inherited thrombophilia (factor V Leiden, prothrombin) is not.

## Trying naturally: what the studies show

{{numbers:works}}

### The fertile window

In 625 cycles of healthy women trying to conceive, conception occurred only when intercourse took place in a six-day
window ending on the day of ovulation; the chance per act ranged from 0.10 five days before ovulation to 0.33 on the day
itself, and the timing of intercourse did not influence the sex of the baby (Wilcox 1995, PMID 7477165). Re-analysing two
older studies with a correction for errors in dating ovulation gave the same six-day window (Dunson 1999, PMID 10402400).

When in the cycle is the window? It moves. On every day between day 6 and day 21, at least 10% of women were in their
fertile window, and only about 30% of women had the whole window within days 10 to 17, the days clinical guidelines named;
4–6% of women whose period had not yet come were potentially fertile in the fifth week (Wilcox 2000, PMID 11082086).

### Tracking

| Method | Finding | Source |
|---|---|---|
| Urine ovulation (LH) tests | Live birth risk ratio 1.36 (1.02–1.81): from 16% without to 16–28% with, moderate-quality evidence (one trial, 844 couples) | Gibbons 2023, PMID 37709293 |
| Web-based fertility-tracking software | 64% against 63% conceived within 12 cycles; fecundability ratio 0.97 (5,542 participants) | Wise 2023, PMID 36774978 |
| Fertility awareness methods | Track cervical fluid, basal temperature or hormones to identify ovulation, the cycle's "vital sign" | Duane 2022, PMID 35685421 |
| Lubricants | Some are toxic to sperm in the lab; a cohort found no effect on fecundity; unresolved | Mesen 2014, PMID 24717914 |

### Time and chance

Most pregnancies (80%) occur in the first six cycles with intercourse in the fertile phase; after twelve unsuccessful
cycles, nearly 55% of the remaining couples still have a live birth in the next 36 months without treatment, and after
48 months about 5% of couples are definitively infertile. In truly fertile couples the chance per cycle probably does not
fall with age: the cumulative chance falls because a larger share of couples is infertile (Gnoth 2005, PMID 15802321).
The decline in female fertility starts around 25–30, the median age at last birth in natural-fertility populations is
40–41, and men are solely responsible for 20–30% of infertility and contribute to 50% overall (Vander Borght 2018,
PMID 29555319).

Fertility after contraception returns quickly: 83.1% of 14,884 women were pregnant within 12 months of stopping, with no
difference by method or duration of the pill (Girum 2018, PMID 30062044); in one cohort return was delayed with
injectable medroxyprogesterone (75% against 97.8% with the pill) (Damtie 2023, PMID 37432916).

### Cycle features that mark fertility

In a North American preconception cohort, short cycles (under 25 days, fecundability ratio 0.81; 25–26 days, 0.92) and a
first period before 12 (0.87) were linked to lower fecundability (Wesselink 2016, PMID 27449569). Even in regularly
menstruating women, a cycle without ovulation was followed by an ovulatory cycle with 25% lower estradiol, 22% lower
progesterone and a lower LH peak, suggesting a longer-term subtle dysfunction (Hambridge 2013, PMID 23589536). Higher
homocysteine was linked to lower estradiol and luteal progesterone, and higher folate to higher luteal progesterone
(Michels 2017, PMID 28854586).

Across 19 million users of a period-tracking app, cycles got shorter and slightly more variable with age, then, from
about 40–44 (the menopausal transition), longer and much more variable (Cunningham 2024, PMID 38702411). In 4.9 million
tracked cycles from another app, a person's cycle-length variability was linked to the symptoms they logged (Li 2020,
PMID 32509976).

**The luteal phase.** Luteal phase deficiency, a luteal phase of 10 days or less, "has not been proven to be an
independent entity causing infertility or recurrent pregnancy loss" in the ASRM committee opinion, which notes it is
also found in fertile women and that there is no agreed diagnosis (ASRM 2021, PMID 33827766).

### Predicting natural conception

In a preconception cohort, machine-learning models predicted pregnancy with AUCs of 0.63–0.70; positive predictors were
having breastfed before and taking multivitamins or folic acid, negative ones the woman's age, BMI and a history of
infertility (Yland 2022, PMID 35024824). Fecundability was lower in non-Hispanic Black participants (0.60) than in
non-Hispanic White participants, unexplained by the measured factors (Wise 2025, PMID 40246287). Low sexual function
scores were linked to 27% lower fecundability (Loy 2021, PMID 34172036).

## Assisted reproduction: what works and for whom

### The numbers that drive IVF

In 400,135 cycles, live birth rose with the number of eggs up to about 15, plateaued at 15–20 and fell beyond 20; with 15
eggs, the predicted live birth per fresh cycle was 40% at 18–34, 36% at 35–37, 27% at 38–39 and 16% at 40 and over
(Sunkara 2011, PMID 21558332).

{{chart:eggs|Predicted live birth per fresh IVF cycle with 15 eggs, by age (Sunkara 2011, 400,135 cycles).}}

In 4,500 women aged 38 and over, cumulative live birth was 25.9% at 38–39, 16.4% at 40–41, 7% at 42–43 and 1.2% from
44, "clear evidence for futility" from 44 (Devesa 2018, PMID 30272168). In women 40 and over, each year lowered
pregnancy, and outcomes with own eggs were acceptable under 43 (Kim 2017, PMID 28795051). In poor responders, live birth
per cycle was 6.8% under 40 and 2.1% over (Lebovitz 2022, PMID 36180882).

{{chart:ivf40|Cumulative live birth after IVF with own eggs in women 38 and over (Devesa 2018, 4,500 women).}}

**Prediction.** The McLernon models predict cumulative live birth over complete IVF cycles: before treatment from age
(35 against 25: odds ratio 0.69) and BMI (35 against 25: 0.75), and after the first cycle also from the number of eggs
(15 against 9: 1.10) (McLernon 2022, PMID 34674824). Updated on 144,734 complete UK cycles, both models needed updating
and then predicted reasonably (Ratna 2023, PMID 37632223). Across 35 IVF prediction models, the externally validated
ones discriminated with c-statistics of 0.55–0.77 (Ratna 2020, PMID 31960915).

### Tested in large trials

| Practice | Trial result | Source |
|---|---|---|
| Freeze all embryos, ovulatory women | Live birth 48.7% against 50.2% fresh, no difference; less OHSS | Shi 2018, PMID 29320646 |
| Freeze all, single blastocyst | Singleton live birth 50% against 40% (1.26) | Wei 2019, PMID 30827784 |
| Freeze all, PCOS | Live birth 49.3% against 42.0% (1.17), OHSS 1.3% against 7.1% | Chen 2016, PMID 27509101 |
| Natural against programmed cycle for frozen transfer | Healthy live birth 41.6% against 40.6%; less pre-eclampsia (2.9% against 4.6%), early loss, placenta accreta and postpartum haemorrhage with a natural cycle | Wei 2026, PMID 41565309 |
| Programmed frozen transfer (no corpus luteum) | Pre-eclampsia odds 2.09 against natural cycles (12 studies) | Zhao 2023, PMID 37664838 |
| Single against double embryo transfer | Live birth per fresh cycle 27% against 42%, but a higher chance of a term singleton; repeat single transfers close the gap | McLernon 2010, PMID 21177530; Kamath 2020, PMID 32827168 |
| ICSI without male factor | Live birth 35% against 31% with conventional IVF (1.11, 0.93–1.32): no gain | Dang 2021, PMID 33894833 |
| PGT-A (embryo chromosome testing), good prognosis | Ongoing pregnancy per randomised woman 41.8% against 43.5% | Munné 2019, PMID 31551155 |
| PGT-A, three or more good blastocysts | Cumulative live birth 77.2% against 81.8%; conventional IVF non-inferior; less pregnancy loss with PGT-A (8.7% against 12.6%) | Yan 2021, PMID 34818479 |
| PGT-A (ASRM) | Value as routine screening for all IVF patients "has not been demonstrated" | ASRM 2024, PMID 38762806 |
| Endometrial scratching (1,364 women) | Live birth 26.1% in both groups | Lensen 2019, PMID 30673547 |
| Endometrial scratching (individual data, 4,112 women) | Live birth odds ratio 1.29 (1.02–1.64) | van Hoogenhuijze 2023, PMID 37336552 |
| Time-lapse culture and selection (1,731 couples) | Cumulative ongoing pregnancy 50.8%, 50.9% and 49.4%: no difference | Kieslinger 2023, PMID 37004670 |
| Assisted hatching | Live birth odds 1.19 (0.81–1.73): no evidence of benefit | Seif 2006, PMID 16437437 |
| Routine hysteroscopy | Live birth 57% against 54% (1.06) | Smit 2016, PMID 27132052 |
| Mitochondrial transfer from own ovary (AUGMENT) | Did not improve prognosis | Labarta 2019, PMID 30477915 |
| Platelet-rich plasma into the ovary | Antral follicle counts rose in uncontrolled studies; no randomised trial; "without a great impact on pregnancy rates" | Vahabi Dastjerdi 2024, PMID 38589612; Devenutto 2024, PMID 38838163 |

In women of advanced maternal age, a review of 151 studies found no advantage for any stimulation protocol,
gonadotropin, ICSI or PGT-A, and a potentially harmful effect for assisted hatching (Ganer Herman 2025, PMID 40803331).
The ESHRE stimulation guideline holds 121 recommendations, 46 of them new in 2025 (Ata 2026, PMID 41732035).

**The endometrium.** In 30,676 euploid single frozen transfers, live birth fell when the lining was under 7 mm
(Genovese 2025, PMID 40639807). In over 40,000 fresh cycles, thickness had a curved relation with live birth (Xu 2021,
PMID 35140680). Chronic endometritis, inflammation of the lining, was linked to lower live birth after IVF, and cure with
antibiotics raised it (Vitagliano 2022, PMID 36140651; Cheng 2022, PMID 35829835). A non-Lactobacillus-dominated
microbiota in the endometrial fluid was linked to implantation failure in one study (Moreno 2016, PMID 27717732).

**Recurrent implantation failure** is defined by ESHRE as transfer of embryos considered viable failing often enough "to
warrant consideration of further investigations and/or interventions", a secondary phenomenon of IVF (Cimadomo 2023,
PMID 37332387). Even euploid blastocysts fail; the features most linked to failure were embryo quality (inner cell mass,
trophectoderm) in mostly low-quality studies (Cimadomo 2023, PMID 37192834). Uterine natural killer cells were higher in
the endometrium of women with recurrent miscarriage and implantation failure (Von Woon 2022, PMID 35265977); a causal
link is not established (Sfakianoudis 2021, PMID 34680540). Intravenous immunoglobulin raised live birth in a pooled
analysis of 11 trials (odds ratio 2.24) (Gao 2025, PMID 40655495), a treatment whose results have been inconsistent
(Kofod 2025, PMID 40403511).

**Safety of stimulation.** OHSS is the main complication of stimulation, driven by VEGF and other cytokines that raise
capillary permeability (Le Gouez 2011, PMID 21398079); the British Fertility Society guideline sets out its risk factors
and prevention (Tsampras 2025, PMID 39698982).

## Fertility preservation and egg freezing

**Planned (elective) egg freezing.** Across 10 studies and 8,750 women, the mean age at freezing was 37.2 and 11.1%
returned to use their eggs; oocyte survival was 78.5% and live birth per returning woman 28%, 52% when frozen at 35 or
younger and 19% at 40 or older (Hirsch 2024, PMID 38654466). In a national US database, planned freezing rose from 4,153
women in 2014 to 16,436 in 2021, the mean age fell from 36.0 to 34.9, and only 5.7% returned within 5–7 years (Lee 2026,
PMID 40886784). In one large programme, live birth per returning woman was 50% at 35 or younger and 22.9% at 36 or
older, and "at least 8–10" mature eggs were needed for reasonable success (Cobo 2016, PMID 26688429). A counselling
model predicts the chance of one, two or three live births from age at retrieval and the number of mature eggs (Goldman
2017, PMID 28166330).

{{chart:freezing|Live birth per woman who returned to use eggs frozen electively, by age at freezing (Hirsch 2024, 10 studies; Cobo 2016).}}

**Before cancer treatment.** Live birth was 41% with frozen embryos, 32% with frozen eggs, 21% after IVF with transplanted
ovarian tissue and 33% spontaneously after ovarian tissue transplantation (Fraison 2023, PMID 36421038). GnRH agonists
during breast cancer chemotherapy raised the resumption of ovarian function (odds ratio 3.04), with spontaneous pregnancy
higher only in hormone-receptor-negative disease (Li 2022, PMID 35917530). Stimulation for fertility preservation at
diagnosis, or IVF after treatment, did not appear to worsen breast cancer outcomes (Arecco 2022, PMID 35220429).

## Pregnancy at later ages

At 40 or over, the odds of miscarriage were 2.32, of pre-eclampsia 1.49 and of gestational diabetes 1.88 in 76,158
pregnancies (Khalil 2013, PMID 23630102). Women of very advanced maternal age had a higher composite risk of
pre-eclampsia, growth restriction, stillbirth and abruption (1.38 against 20–34), and IVF did not add to it at that age
(Wu 2019, PMID 30606150). In Barcelona, 40 years was an adequate cut-off for advanced maternal age (Claramonte Nieto 2019,
PMID 31547808). Many women overestimate or misjudge these risks: in a UK survey of 5,482 women, three quarters did not
feel well informed about preserving fertility, and only 14.5% knew the miscarriage risk at 30 or over (Kasaven 2023,
PMID 37816663).

## Lifestyle in treatment

| Factor | In IVF | Source |
|---|---|---|
| Female smoking | Live birth per cycle odds 0.52, miscarriage 2.48 | Zhang 2018, PMID 30142473 |
| Female smoking (stricter comparison) | Live birth 0.85; attenuated to non-significance against strict never-smokers | Malasevskaia 2026, PMID 42570718 |
| Caffeine | Not associated with pregnancy or live birth in IVF | Rao 2022, PMID 36259227 |
| Caffeine in pregnancy | Pregnancy loss 1.40 at 350–699 mg a day and 1.72 at 700 or more | Chen 2016, PMID 26329421 |
| Emotional distress before treatment | Not associated with outcome (14 studies, 3,583 women) | Boivin 2011, PMID 21345903 |
| Air pollution | Exposure to PM2.5, SO2 and O3 linked to worse fresh-cycle outcomes in one Chinese study; no PM2.5 association in a US one | Wu 2023, PMID 37201423; Boulet 2019, PMID 31504508 |
| Weight | BMI 40–44: fecundability 0.61; 45 or more: 0.42 | McKinnon 2016, PMID 27125230 |

Many couples stop treatment before it succeeds: of 122,560 last cycles in the German registry, 37.3% ended with a birth
(Kreuzer 2018, PMID 30364331); 22% of women unsuccessfully treated with oral drugs or gonadotropins dropped out within
three months (Ben Messaoud 2024, PMID 37898958); in a UK survey, lack of success and psychological stress were common
reasons alongside funding (Rajkhowa 2006, PMID 16269448).

## Conditions beyond the ovary

Autoimmune disease raised the risk of miscarriage in pregnancy: Sjögren's syndrome 8.85, lupus 4.90, thyroid autoimmunity
2.77, systemic sclerosis 1.60 and coeliac disease 1.38 (Singh 2023, PMID 37997130). Diabetes affects reproduction from
puberty to menopause; women with type 1 diabetes historically had amenorrhoea from central hypogonadism (Thong 2020,
PMID 31635966). Eating disorders and disordered eating are present among women seeking fertility treatment (Hecht 2022,
PMID 34175997). After pelvic inflammatory disease, 40% of women not using contraception were involuntarily infertile
(Pavletic 1999, PMID 10371473). Reproductive history reflects later heart health: pre-eclampsia, stillbirth and preterm
birth doubled later cardiovascular disease, and gestational diabetes and POI raised it 1.5–1.9-fold (Okoth 2020,
PMID 33028606).

## The male partner

Male factor ranges from 20% to 70% of couple infertility by region, and 2.5% to 12% of men are infertile (Agarwal 2015,
PMID 25928197). Sperm counts fell by 0.87 million/ml a year between 1973 and 2018 in a global meta-regression (Levine
2023, PMID 36377604). The father's age had little effect in donor-egg cycles in most studies (Sagi-Dain 2015,
PMID 26215757).

## Menstrual health archetypes

Beyond fertility, the cycle defines several common types of experience, each with its own evidence.

| Archetype | What the studies show | Source |
|---|---|---|
| Heavy menstrual bleeding | Highly prevalent and a major cause of iron deficiency and anaemia; frequently normalised by women and clinicians | Munro 2023, PMID 36706856 |
| Iron deficiency | Heavy bleeding, pregnancy and the postpartum period are the main causes in women; underdiagnosed | Cappellini 2022, PMID 36075747 |
| Iron deficiency (all adults) | About 2 billion people worldwide, 14% of US adults | Auerbach 2025, PMID 40159291 |
| Period pain (dysmenorrhea) | Therapeutic exercise reduces pain intensity | Carroquino-Garcia 2019, PMID 31665789 |
| PMDD | 3.2% with a confirmed diagnosis, 7.7% provisional (44 studies, 50,659 women) | Reilly 2024, PMID 38199397 |
| PMDD mechanism | Abnormal sensitivity to neuroactive steroids (allopregnanolone acting at GABA-A receptors) in the luteal phase | Hantsoo 2020, PMID 32435664 |
| Hormonal trials in cycle-linked brain disorders | Combined pills with drospirenone best studied for PMDD and menstrual migraine | Barone 2023, PMID 37619655 |

**The cycle and the body.** Exercise performance may be "trivially reduced" in the early follicular phase compared with
other phases (78 studies) (McNulty 2020, PMID 32661839), and pill users may perform slightly worse on average than
naturally menstruating women, most likely by a trivial amount (Elliott-Sale 2020, PMID 32666247). Estradiol and
progesterone shift fuel use, connective tissue and fatigue, but effects on performance are small and inconsistent
(Natalucci 2026, PMID 41978194). Progesterone raises body temperature and changes sleep in the luteal phase (Baker 2002,
PMID 11896038).

**Hormonal contraception.** In nearly half a million Danish women, current or recent use of hormonal contraception was
linked to suicide attempts (relative risk 1.97), highest in adolescents (Skovlund 2018, PMID 29145752); lower-dose
levonorgestrel coils were linked to less depression than the 52 mg coil (Skovlund 2024, PMID 38476740). Pill users had
fewer ovarian cancers (odds ratio 0.73), more so with longer use (Havrilesky 2013, PMID 24423062). Fertility returns
after stopping, as described earlier (Girum 2018, PMID 30062044).

**Missing periods and bone.** Adolescence is a critical period for building bone; amenorrhea from low estrogen (high
prolactin, ovarian failure, dieting below the threshold of anorexia) costs bone (Gordon 2003, PMID 14501240). Among slender
athletes, 16–47% have disordered eating, a route to hypothalamic amenorrhea (Huhmann 2020, PMID 32139174).

## Puberty: earlier than it was

| Finding | Source |
|---|---|
| Breast development (the start of puberty) began almost 3 months earlier per decade from 1977 to 2013, worldwide | Eckert-Lind 2020, PMID 32040143 |
| Age at first period in Norway fell throughout 1840–2008: 0.14–0.20 years per decade to 1910, up to 0.30 in 1910–1950, 0.06–0.08 since | Bruserud 2025, PMID 41334879 |
| In Indonesia, from 14.43 to 13.63 years over the 40 years to 2010 | Wahab 2018, PMID 30256760 |
| Early menarche linked to metabolic syndrome (1.56, high certainty) and other later conditions (13 reviews, 6.8 million women) | Lee 2022, PMID 35929081 |
| Precocious puberty: before 8 in girls; more common in girls, usually idiopathic central | Cheuiche 2021, PMID 33745030 |
| GnRH-analogue treatment of precocious puberty: bone density dips during treatment and normalises after | Soliman 2023, PMID 38054666 |
| Puberty timing is highly heritable and polygenic, and shifted by obesity and endocrine disruptors | Lopez-Rodriguez 2021, PMID 34563408 |

## The menopause transition

**Timing.** Menopause is "early" before 45 and "premature" before 40; the global mean age of natural menopause is 48.8
years, with little geographic variation (Davis 2022, PMID 35624141).

**The hormones do not fall the same way in every woman.** In SWAN, estradiol followed four trajectories through the
transition (slow decline 26.9%, flat 28.6%, rise then slow decline 13.1%, rise then steep decline 31.5%) and FSH three
(low 10.6%, medium 48.7%, high 41.7%), shaped by BMI and ethnicity (Tepper 2012, PMID 22659249).

{{chart:swan|Estradiol trajectories through the menopause transition in SWAN: the share of women following each pattern (Tepper 2012).}}

**Symptoms.** The median total duration of hot flushes and night sweats was 7.4 years, persisting a median 4.5 years
after the last period (Avis 2015, PMID 25686030). Everyday discrimination was linked to more frequent symptoms in SWAN
(Reeves 2024, PMID 38595299).

**The body.** At the start of the transition the rate of fat gain doubled and lean mass began to fall, continuing until
two years after the final period; weight itself climbed linearly without accelerating (Greendale 2019, PMID 30843880). A
subgroup of women showed blood pressure trajectories consistent with a menopause contribution (Samargandy 2022,
PMID 35113663).

**Early menopause and health.** Early natural menopause was linked to higher all-cause mortality (hazard ratio 1.08)
(Huan 2021, PMID 33816624), and premature or early menopause to higher coronary heart disease, cardiovascular and overall
mortality (32 studies, 310,329 women) (Muka 2016, PMID 27627190). Surgical or other iatrogenic menopause was linked to
more cardiovascular disease, most consistently stroke (Armeni 2026, PMID 42826016). POI brings menopausal symptoms, lower
bone density and fractures, earlier cardiovascular disease, psychological effects and possibly earlier cognitive decline
(Sullivan 2016, PMID 27912889).

**Hormone therapy.** It treats hot flushes and genitourinary symptoms, protects bone, and in age-stratified analyses has
more favourable effects on coronary disease and mortality in women close to menopause than in women more than a decade
past it (Flores 2021, PMID 33858012). The Women's Health Initiative, in women aged 50–79, found it neither prevented
coronary disease nor gave a favourable balance overall; the timing of initiation appears to change that balance (Bassuk
2016, PMID 27085786).

**Pregnancy in the transition.** Occasional ovulation continues after 40 (Mendoza 2016, PMID 27013292); pregnancies over
40 carry higher risks for mother and fetus and more often end in miscarriage or abortion (Whitburn 2025, PMID 40934603).
A French guideline found no contraceptive method contraindicated by age alone (Lambert 2018, PMID 30424983).

## The frontier: slowing ovarian ageing

Ovarian ageing is a fall in egg number and quality, hormone changes and loss of granulosa cell function; mitochondria
drive it through energy loss, oxidative stress and damage to their own DNA (Zhang 2025, PMID 39980008), and through
inflammation set off by leaked mitochondrial DNA (Ju 2025, PMID 40993676). The ageing ovary becomes fibrotic and
inflamed, with shifts in its macrophages (Zhang 2025, PMID 40459236; Zhang 2020, PMID 31940276). In ageing mouse eggs,
cohesin is gradually depleted along the chromosomes during the long arrest before the first meiotic division, before
segregation fails (Lister 2010, PMID 20817533), and kinetochore attachments to the spindle are defective (Shomper 2014,
PMID 24553117).

What has been tried, and where:

| Approach | Evidence | Source |
|---|---|---|
| NAD+ precursor (NMN) | In aged mice, restored egg quality and fertility | Bertoldo 2020, PMID 32049001; Miao 2020, PMID 32755581 |
| NMN, ovary | In aged mice, restored mitochondrial function, reduced inflammation | Liang 2024, PMID 39355508 |
| Calorie restriction and rapamycin | In mice, preserved the primordial follicle reserve | Garcia 2019, PMID 31359237 |
| Metformin | Prevented ovarian ageing in mice | Qin 2019, PMID 31182682 |
| Senolytics | Did not improve reserve or fertility in mice (see the supplements notes) | Garcia 2024, PMID 38358579 |
| Senotherapeutics generally | "Largely at" the preclinical stage | Alsirhani 2026, PMID 42378907 |
| Platelet-rich plasma into the ovary | No randomised trial; reserve markers rise in uncontrolled studies | Vahabi Dastjerdi 2024, PMID 38589612 |
| All strategies in humans | "Few clinical studies with strong evidence" for any therapy that mitigates reproductive ageing | Winstanley 2024, PMID 39672895 |
| In vitro gametogenesis | Eggs from stem cells in mice; human cells reach the entry to meiosis | Nosaka 2025, PMID 40592343; Czukiewska 2025, PMID 40334729 |
| Uterus transplantation | 40 live births reported; very low certainty, high-risk pregnancies | Brännström 2025, PMID 39579025 |
| Uterus transplantation (US series) | 14 of 20 successful grafts, and all 14 gave birth | Testa 2024, PMID 39145955 |

## Reading the reserve and the cycle

**AMH by age.** AMH falls non-linearly with age (Tehrani 2014, PMID 24716733). In a Chinese population study the median
was 6.23 ng/ml at 20–24, 5.65 at 25–29, 4.55 at 30–32, 3.74 at 33–36, 2.78 at 37–39 and 1.09 at 40 and over (Du 2016,
PMID 26763552). A population-based set of age-specific percentiles and z-scores was published for 5,230 women (Machtinger
2026, PMID 41569034). Antral follicle counts fall in two phases, steep then moderate (Almog 2011, PMID 20869703; a
nomogram from 3,821 women, Balachandren 2024, PMID 39288480).

{{chart:amh|Median AMH (ng/ml) by age in a nationwide population sample of Chinese Han women (Du 2016).}}

**What AMH tells.** AMH and AFC predict an excessive response to stimulation equally well (sensitivity about 82%)
(Broer 2011, PMID 20667894). Undetectable AMH diagnosed menopause as well as raised FSH, and AMH is useful for studying
the age of menopause in populations (Nelson 2023, PMID 36651193). As a test for PCOS, AMH had a pooled sensitivity of 0.79
and specificity of 0.87, and the 2023 guideline accepts it in place of ultrasound in adults (van der Ham 2024,
PMID 38944177; Teede 2023, PMID 37580861). No test of ovarian reserve predicts pregnancy well; AMH and AFC may be better
than the others (Maheshwari 2009, PMID 19549453). A model of six factors (age, starting dose, BMI, AFC, IVF or ICSI and
AMH) predicted live birth to guide the FSH dose (Schouten 2025, PMID 39707165).

**Tracking ovulation.** Basal body temperature placed ovulation within a day of the LH peak in only 22.1% of ovulatory
cycles in one study (Bauman 1981, PMID 7308516); in another, 20% of ovulating women had a flat temperature curve
(Moghissi 1976, PMID 1001528). Apps predicted the day of ovulation correctly no better than 21% of the time; 34% of women
believed they had a 28-day cycle and 15% did (Johnson 2018, PMID 29749274). Wearable sensors detect phase shifts in skin
temperature, heart rate and breathing rate, enabling prediction of the fertile window (Goodale 2019, PMID 30998226).

## Pregnancy: what changes the odds after conception

**Miscarriage.** About 15.3% of recognised pregnancies miscarry; 10.8% of women have had one miscarriage, 1.9% two and
0.7% three or more. Risk factors include age under 20 or over 35, the man over 40, very low or high BMI (Quenby 2021,
PMID 33915094). The risk was lowest at 25–29 (10%) and reached 53% at 45 and over, and rose after previous miscarriages
(odds ratio 1.54 after one) (Magnus 2019, PMID 30894356). Mosaic embryos miscarried more often than euploid embryos (22.2%
against 8.9%) (Viotti 2023, PMID 37532168). Progesterone for threatened miscarriage did not raise live birth in the STOP
trial (82.4% against 84.2%) (McLindon 2023, PMID 36806843).

**Ectopic pregnancy.** The strongest risk factors are a previous ectopic pregnancy (odds ratio 9.03), pelvic inflammatory
disease and tubal surgery (Brim 2025, PMID 39602079; Ankum 1996, PMID 8641479).

**After IVF.** IVF singletons had more antepartum haemorrhage (2.49), congenital anomalies (1.67) and hypertensive
disorders (1.49) than spontaneous singletons (Pandey 2012, PMID 22611174), and more spontaneous preterm birth
(Cavoretto 2018, PMID 29114987).

| Pregnancy complication | What the studies show | Source |
|---|---|---|
| Pre-eclampsia | In high-risk women, aspirin cut preterm pre-eclampsia from 4.3% to 1.6% (odds ratio 0.38) | Rolnik 2017, PMID 28657417 |
| Gestational diabetes | Recurs in 50.7% of subsequent pregnancies | Pan 2025, PMID 41130422 |
| Hyperemesis gravidarum | 23.8% recurrence after a previous episode against 3.4% without | Fassett 2023, PMID 36163577 |
| Maternal age 40+ | Higher stillbirth, caesarean and maternal mortality (31 million women) | Saccone 2022, PMID 35044694 |
| Short interval (under 6 months) | Preterm birth 1.49, very preterm 1.82 | Wang 2022, PMID 36530890 |
| Interval after a miscarriage | Under 6 months: less further miscarriage (0.82) and preterm delivery (0.79) | Kangatharan 2017, PMID 27864302 |
| Extreme intervals | Under 6 or 60 months and over, against 18–23 months: more adverse outcomes (46.9 million pregnancies) | Ni 2023, PMID 37675816 |

**After the birth.** Full breastfeeding without supplements and without periods, up to six months after delivery, gives
about 98% protection from pregnancy (Kennedy 1992, PMID 1346183); suckling lowers GnRH, LH and FSH (Vekemans 1997,
PMID 9678098).

## Environment and diet

| Exposure | What the studies show | Source |
|---|---|---|
| PFAS | Higher PFNA linked to longer time to pregnancy in pooled data, but no consistent evidence overall | Jørgensen 2014, PMID 25533644 |
| Persistent organic pollutants | Female exposure to at least some may reduce fecundability (28 papers) | Kahn 2021, PMID 33147335 |
| Phthalates in IVF | Mono-n-butyl phthalate linked to lower normal fertilisation | Deng 2020, PMID 31706241 |
| Phthalates and omega-3 | Adverse links with live birth seen only in women with low omega-3 levels | Shen 2025, PMID 40326889 |
| BPA | Higher urinary BPA linked to fewer eggs, lower maturation and implantation | Lin 2021, PMID 33387880 |
| BPA and alternatives (lab) | 96% of in vitro studies found at least one adverse effect on the egg | Peters 2024, PMID 39277428 |
| Endocrine disruptors and fecundity | Evidence for BPA, phthalates, parabens and triclosan "remains unclear" | Mínguez-Alarcón 2017, PMID 28557831 |
| Cannabis | THC reaches the follicle; adverse effects on reproductive health suggested | Duval 2025, PMID 40925892; Lo 2022, PMID 35662548 |
| Alcohol under 14 servings a week | No discernible effect on fecundability | Mikkelsen 2016, PMID 27581754 |
| Sugar-sweetened drinks, 7+ a week | Fecundability 0.81 for women, 0.78 for men; sodas 0.75 and 0.67 | Hatch 2018, PMID 29384791 |
| Vitamin D sufficient | 28% higher likelihood of live birth than deficient, in couples seeking treatment | DiTosto 2025, PMID 39173703 |
| Folic acid in diet | Supplemental folic acid consistently linked to less infertility and pregnancy loss and better treatment success | Gaskins 2018, PMID 28844822 |
| Mediterranean diet | In 7 RCTs: less gestational diabetes (0.74) and preterm birth (0.45) | Yang 2023, PMID 37506751 |

## The male partner, in more detail

The fifth centiles of fertile men, the WHO reference limits, are a concentration of 16 million/ml, 30% progressive
motility and 4% normal forms (Campbell 2021, PMID 33528873). Varicocele repair raised pregnancy (odds ratio 1.82) and
live birth (2.80) in pooled studies (Birowo 2020, PMID 33204888), and live birth in oligospermic men before assisted
reproduction (Kirby 2016, PMID 27526630); repairing a subclinical varicocele was not clinically meaningful (Kohn 2018,
PMID 29774482). High sperm DNA fragmentation lowered clinical pregnancy in IVF (0.66) and IUI (0.47), only weakly in
ICSI (Wan 2026, PMID 41501955). Testosterone treatment risks azoospermia (McCoskey 2024, PMID 39067971); anabolic steroids
suppress the gonadal axis (Esposito 2023, PMID 35146992). Clomiphene raised sperm concentration (8.4 million/ml) in men
(Huijben 2023, PMID 36680549).

## The demographic frame

The average age at first birth has risen steadily in industrialised countries since the 1980s, and unintended
childlessness is a consequence of delayed childbearing (O'Brien 2019, PMID 29500731). Highly educated US women
postponed first births more (Nitsche 2021, PMID 33911992). The cost of a baby through IVF ranged from 66% of median
household income in Israel to 833% in parts of Africa, and predicted access (Silvestri 2026, PMID 42889946). Women know
less than they think: three quarters felt poorly informed about preserving fertility (Kasaven 2023, PMID 37816663), and
interventions raise knowledge of age-related decline in the short term (García 2018, PMID 30354690).

## Treatment over time: cycles, doses and choices

**Repeating IVF.** In 156,947 UK women, live birth was 29.5% in the first cycle, stayed above 20% up to the fourth, and
the prognosis-adjusted cumulative rate reached 65.3% by the sixth cycle (Smith 2015, PMID 26717030). Counting frozen
embryos from each retrieval, the optimal cumulative rate after three complete cycles rose from 44.6% (1992–1998) to 57.1%
(1999–2007), and to 82.4% after eight; multiple pregnancies fell (McLernon 2016, PMID 26783243). Of couples starting a
second complete cycle, 25.2% had a live birth from it (Ratna 2022, PMID 35866894). After IVF, natural conception still
happened: 17% of women whose treatment failed had a treatment-independent live birth within five years (ElMokhallalati
2019, PMID 31306480).

{{chart:repeat|Cumulative live birth by number of complete IVF cycles: optimal estimates after three and eight cycles, and the prognosis-adjusted estimate after six (McLernon 2016; Smith 2015).}}

**Low prognosis groups.** Over 18 months of treatment, low-prognosis women had a cumulative live birth of about 56%,
about 65% in younger unexpected poor and suboptimal responders; the differences between POSEIDON groups were mainly
age, reflecting egg quality (Leijdekkers 2019, PMID 31125412). In modified natural-cycle IVF, live birth per cycle was
similar across AMH percentiles (11.6%, 12.4%, 17.0%), so AMH did not predict it (Preaubert 2019, PMID 31272809). Where
AMH and FSH disagreed, low AMH with normal FSH gave lower live birth than normal AMH with high FSH (26% against 39%) (Ligon
2019, PMID 31056310).

**Dosing.** Raising the FSH dose in predicted poor responders did not raise cumulative live birth (42.4% against 44.8%)
(van Tilborg 2017, PMID 29121326); lowering it in predicted hyper-responders did not lower it (66.3% against 69.5%) and
reduced mild and moderate OHSS (Oudshoorn 2017, PMID 29121269). Mild stimulation gave similar live birth to conventional
stimulation per cycle and cumulatively (Datta 2021, PMID 33146690; Montoya-Botero 2021, PMID 33614987). Across 338 trials
of 59,086 women, short GnRH antagonist protocols may reduce OHSS without lowering live birth (Melo 2025, PMID 40590303).
A GnRH agonist trigger with freezing all embryos gave no OHSS in 123 women (Atkinson 2014, PMID 25476811).

**The embryo and the transfer.** Fresh blastocyst transfer gave more live births than cleavage-stage transfer (odds
ratio 1.27) (Glujovsky 2022, PMID 35588094), but cumulatively, with at least four embryos, there was no difference (58.9%
against 58.4%) (Cornelisse 2024, PMID 39284610). Progesterone luteal support helps; adding estrogen or hCG did not
(van der Linden 2011, PMID 21975790). A second large trial of ICSI without severe male factor found live birth 33.8%
against 36.6% with conventional IVF (Wang 2024, PMID 38330980). Children conceived by ICSI were similar in
neurodevelopment, growth, vision and hearing, with differences in some physical, metabolic and reproductive measures of
unclear meaning (Catford 2018, PMID 30296010). Frozen storage did not lower live birth: 37.3%, 34.9% and 35.2% after up
to 2, 13 and 97 months (Ueno 2018, PMID 29622403), and frozen eggs stored up to 11 years did as well as fresher ones
(Roger 2025, PMID 39753943).

**IUI and donor sperm.** Overall clinical pregnancy was 15.1% per IUI cycle and 35.9% per couple (Gubert 2019,
PMID 31508237). With donor sperm, the expected cumulative live birth was 66% under 35, 49% at 35–37, 54% at 38–39 and 28%
at 40–42, with a plateau after six cycles and no difference between single women and same-sex couples (Linara-Demakakou
2020, PMID 33046376). In female same-sex couples, IUI alone did as well as IUI with stimulation (George 2026,
PMID 42766951).

**Older couples.** In women 38–42 with unexplained infertility, two cycles of stimulation with IUI gave 21.6% (clomiphene)
and 17.3% (FSH) clinical pregnancy against 49.0% with immediate IVF, with 36% fewer cycles in the IVF arm; 84.2% of the
babies came from IVF (Goldman 2014, PMID 24796764).

**Twins.** Perinatal mortality is about four times higher for twins and six times for triplets than for singletons (ESHRE
Capri 2000, PMID 10920117); 1.7% of US births come from IVF (Kawwass 2018, PMID 30095760).

**Other routes.** Uterus transplantation gave live births in 55% of attempted and 79% of technically successful
transplants in one programme (Johannesson 2021, PMID 33416285). ESHRE's fertility preservation guideline covers cancer
and other groups, including transgender people (Anderson 2020, PMID 33225079). A decision aid lowered decisional conflict
in women considering egg freezing (Sandhu 2024, PMID 38876980).

## More about the main archetypes

**Endometriosis in numbers.** It affects about 10% of women of reproductive age, 9 million in the US (As-Sanie 2025,
PMID 40323608), 30–40% of women with painful periods and 50–60% of those with infertility (Martire 2025, PMID 40507748).
Reported times to diagnosis range from 0.3 to 12 years (De Corte 2025, PMID 39373298), driven by patients delaying care
and by providers (Li 2025, PMID 40766070). Irritable bowel syndrome is three times as common in women with endometriosis
(odds ratio 3.26) (Chiaffarino 2021, PMID 32949284).

**PCOS mechanisms.** PCOS is now seen as a neuroendocrine-metabolic disorder: faster GnRH pulses drive excess LH and
upset the LH/FSH balance (Cotellessa 2026, PMID 42809619). In mice, excess AMH before birth reprogrammed the fetus and
caused PCOS-like features in adulthood (Tata 2018, PMID 29760445). Almost all obese women with PCOS and more than half of
normal-weight ones are insulin resistant (Pasquali 2006, PMID 16728533). PCOS and excess weight disrupt reproduction
independently, and obesity worsens the androgen excess of PCOS (Vale-Fernandes 2025, PMID 40624700). PCOS may be passed
on epigenetically through developmental programming and the germline (Stener-Victorin 2025, PMID 39732517).

**Metabolism without obesity.** One month of a high-fat diet without weight change lowered LH, FSH, estrogen and
progesterone metabolites in normal-weight women with regular cycles (Kuhn 2026, PMID 41206369). Higher body fat by
skinfolds and total body fat lengthened time to pregnancy (Loy 2018, PMID 30285230).

**What sets the age of menopause.** Smoking brings menopause forward by about 1.5–2 years; nulliparity, short cycles and
removal of one ovary bring it earlier; parity and a first birth before 25 delay it (Biela 2002, PMID 12184031). In
108,887 women, more pregnancies and breastfeeding were linked to a lower risk of early menopause (Langton 2020,
PMID 31968114); in another cohort, lifetime lactation was not linked to menopause age after adjustment (Scime 2022,
PMID 36067386). Menopause averages 51 (range 40–60), with a strong mother–daughter correlation (Daan 2015, PMID 26278873).
Women whose last birth came late lived longer after reproduction in natural-fertility populations (Gagnon 2015,
PMID 25934597).

**Cancer treatment.** French guidelines propose fertility preservation counselling at 15–38 for treatments with
bifunctional alkylating agents over 6 g/m² cyclophosphamide-equivalent dose (Rives 2022, PMID 35932626). In paediatric
survivors, low AMH followed higher cyclophosphamide-equivalent doses and radiation to both ovaries (Elchuri 2016,
PMID 26924632); primordial oocytes are highly radiosensitive, with a mean lethal dose as low as 0.05–0.15 Gy in animal
models (Fukunaga 2026, PMID 41490211). Pausing endocrine therapy to attempt pregnancy after hormone-receptor-positive
breast cancer did not raise short-term breast cancer events (Partridge 2023, PMID 37133584). Carriers of BRCA variants,
especially BRCA1, had lower AMH (Turan 2021, PMID 33891474).

**Chronic conditions.** Chronic kidney disease raised the odds of pre-eclampsia eightfold (Al Khalaf 2022,
PMID 34736915); with stages 3–5, live birth was 98% but 56% of babies were preterm (Wiles 2021, PMID 33313680). In lupus,
most women can have successful pregnancies with planning (Andreoli 2017, PMID 27457513). Fertility in inflammatory bowel
disease is similar to the general population except with active disease or certain surgery (Nielsen 2024,
PMID 38458222). Women with epilepsy seeking pregnancy conceived as often and as fast as their peers (Pennell 2018,
PMID 29710218), though birth rates after 25 were lower in a population study (Farmen 2016, PMID 27547497). Women with
unexplained infertility have about three times the risk of coeliac disease (Krawczyk 2022, PMID 35156701).

**Mind and sleep.** In 16,521 couples, depression in either partner raised the risk of infertility by about 21% (Liao 2024,
PMID 38840940); each standard deviation of the woman's depression score lowered fecundability by 10% (Wu 2025,
PMID 41822185). Sleep disturbances were linked to infertility and poorer treatment outcomes (Li 2024, PMID 39707272).

**Cycle-based contraception.** Natural Cycles' typical-use Pearl Index ranged from 3.5 in former condom users to 8.1 in
former pill users (Bull 2019, PMID 30904873); another app's typical-use failure rate was 5.0% over 13 cycles (Jennings
2019, PMID 30880509).

**Vaccines.** COVID-19 vaccination did not change embryo quality or pregnancy in IVF couples (Dong 2022, PMID 35759062),
while menstrual changes after vaccination were reported in studies at moderate to high risk of bias (Payne 2024,
PMID 38857991).

## Archetype profiles for the module

Each profile gathers what the earlier sections say about one archetype, in the shape a module card needs: how common it
is, what marks it, what the person's DNA can add (from the genetics notes), the numbers that frame the prognosis, and
what the trials found. The sources are the ones cited above.

| Archetype | How common | What the DNA can add | Prognosis frame | Tested and helped | Tested and did not help |
|---|---|---|---|---|---|
| Age-related decline | Everyone | Menopause score (reserve track), PLK4/SMC1B (quality track) | Miscarriage 10% at 25–29, 53% at 45+; IVF with 15 eggs 40% at 18–34, 16% at 40+ | Egg freezing younger (52% live birth at ≤35, 19% at ≥40) | Add-ons for advanced age; PGT-A as routine |
| PCOS | 12% (Rotterdam) | PCOS score; FSHB; testosterone score | Cumulative live birth about 70% with freeze-all IVF | Letrozole over clomiphene; weight loss before clomiphene; freeze-all | Ovarian drilling over drugs; lifestyle before treatment in obese women generally |
| Hypothalamic amenorrhea | 44% low energy among female athletes | Not a genetic archetype in the notes | Pulsatile GnRH: 70–100% after six cycles | Restoring energy; pulsatile GnRH | — |
| Low reserve / poor response | Varies by definition | Menopause and AMH scores; MCM8, CHEK2 | Live birth per cycle 6.8% under 40, 2.1% over | CoQ10 and DHEA in some meta-analyses | Higher FSH doses; added LH |
| POI | 3.5% | FMR1 not readable; menopause score top 1% as risk as FMR1 premutation | About 40% conception within 3 cycles in an autoimmune subgroup (small study) | Egg donation (donor age decides) | — |
| Endometriosis | 10%; 50–60% of infertile women | Endometriosis score; FSHB | 45.5% natural pregnancy at 12 months after surgery, by EFI | Surgery in mild to moderate disease; freeze-all in IVF | Surgery before IVF for endometriomas |
| Adenomyosis | Not quantified in the notes | — | Live birth after IVF odds 0.59 | — | — |
| Tubal factor | Not quantified in the notes | — | IVF cumulative 77% over four cycles | Salpingectomy for hydrosalpinx; oil-based flushing | — |
| Uterine (fibroids, septum, polyps) | Not quantified in the notes | Fibroid score | Intramural fibroids under 3 cm: live birth odds 0.59 | Removing submucosal fibroids (uncertain), polyps before IUI | Septum resection; routine hysteroscopy; removing intramural fibroids |
| Unexplained | 10–20% of infertile couples | — | 55% of remaining couples conceive in 3 years | IUI with stimulation in poor prognosis; earlier IVF after 38 | FSH-IUI as a step before IVF |
| Recurrent pregnancy loss | 1.9% two losses, 0.7% three or more | Factor V Leiden, prothrombin (association, not a treatment target) | 66.7% live birth within 5 years | Aspirin plus heparin in antiphospholipid syndrome | Progesterone (unexplained loss), heparin (inherited thrombophilia), levothyroxine (antibodies) |
| Thyroid autoimmunity | Common | — | Miscarriage odds 2.77 in pregnancy | — | Levothyroxine for normal function |
| Weight-related | Obesity common | BMI genetics not in the notes | Fecundability 0.76 with obesity | Weight loss in PCOS | Lifestyle programmes before IVF (LIFESTYLE, FIT-PLESE) |
| Male factor | Contributes to 50% | Not in these notes | — | Varicocele repair in oligospermia | Antioxidants (MOXI), folic acid and zinc (FAZST), ICSI without male factor |

## Common beliefs and what the studies show

A consumer module will meet these beliefs in its users. Each row sets one against the evidence cited earlier in this
document.

| Belief | What the studies show | Source |
|---|---|---|
| A normal cycle is 28 days and ovulation is on day 14 | Mean cycle 30.3 days, follicular phase 18.5; only about 30% of women have the whole fertile window within days 10–17; 15% of women had a 28-day cycle while 34% believed they did | Najmabadi 2020, PMID 32104920; Wilcox 2000, PMID 11082086; Johnson 2018, PMID 29749274 |
| Apps know when you ovulate | Calendar-based apps predicted the day of ovulation correctly no better than 21% of the time | Johnson 2018, PMID 29749274 |
| A temperature chart shows ovulation | Basal temperature dated ovulation within a day of the LH peak in 22.1% of ovulatory cycles | Bauman 1981, PMID 7308516 |
| Ovulation tests make no difference | Probably raise live birth: 16% without against 16–28% with (one trial, moderate quality) | Gibbons 2023, PMID 37709293 |
| A low AMH means you cannot conceive naturally | In women 30–44 without known infertility, low AMH did not lower the chance of conceiving | Steiner 2017, PMID 29049585 |
| The pill harms later fertility | 83.1% pregnant within 12 months of stopping, no difference by method or duration | Girum 2018, PMID 30062044 |
| Most couples who fail in a year are infertile | Nearly 55% of couples still trying after 12 cycles have a live birth in the next 36 months without treatment | Gnoth 2005, PMID 15802321 |
| Stress causes IVF to fail | Pre-treatment distress was not associated with outcome in 14 studies | Boivin 2011, PMID 21345903 |
| Losing weight before IVF raises the chance of a baby | Two large trials of weight loss before treatment did not raise births | Mutsaerts 2016, PMID 27192672; Legro 2022, PMID 35041662 |
| More eggs are always better | Live birth rose up to about 15 eggs, plateaued to 20 and fell beyond | Sunkara 2011, PMID 21558332 |
| Testing embryos (PGT-A) raises the chance of a baby | Cumulative live birth 77.2% with against 81.8% without, among women with three or more good blastocysts | Yan 2021, PMID 34818479 |
| ICSI works better than IVF | Without severe male factor, live birth did not differ in two large trials | Dang 2021, PMID 33894833; Wang 2024, PMID 38330980 |
| Endometrial scratching helps implantation | Live birth 26.1% in both arms of the largest trial; a later individual-data analysis found odds 1.29 | Lensen 2019, PMID 30673547; van Hoogenhuijze 2023, PMID 37336552 |
| After recurrent miscarriage the chances are poor | 66.7% had a live birth within 5 years | Lund 2012, PMID 22183209 |
| Progesterone prevents miscarriage | No benefit in unexplained recurrent loss; a possible benefit only for bleeding women with previous losses | Coomarasamy 2016, PMID 27225013; Coomarasamy 2019, PMID 31067371 |
| Blood thinners prevent loss with inherited thrombophilia | Live birth 72% with heparin against 71% without | Quenby 2023, PMID 37271152 |
| Treating thyroid antibodies prevents loss | Levothyroxine gave the same live birth rate as placebo (37.4% against 37.9%) | Dhillon-Smith 2019, PMID 30907987 |
| A septum must be removed | Live birth 31% after resection against 35% with expectant management | Rikken 2021, PMID 33793794 |
| Freezing eggs guarantees a later baby | Live birth 28% per returning woman; 52% if frozen at 35 or younger, 19% at 40 or older; 11% return | Hirsch 2024, PMID 38654466 |
| Fertility drops suddenly at 35 | The decline is continuous, starting around 25–30; miscarriage rises steadily after 30 | Vander Borght 2018, PMID 29555319; Magnus 2019, PMID 30894356 |
| Waiting to try again after a miscarriage is safer | Conceiving within six months was linked to less miscarriage and preterm delivery | Kangatharan 2017, PMID 27864302 |
| Intercourse after ovulation can disturb implantation | Peri-implantation intercourse did not lower fecundability | Stanford 2020, PMID 32756956 |
| The timing of intercourse decides the baby's sex | No influence of timing on sex in 625 cycles | Wilcox 1995, PMID 7477165 |
| Heavy periods are just how periods are | Heavy bleeding is a major and often normalised cause of iron deficiency | Munro 2023, PMID 36706856 |

## What the module could show

These notes now cover the cycle, age, the archetypes studied, what has been tested, and the life course. Together they
suggest a module built on five ideas.

**1. An age frame around every result.** Every number a person sees should sit on the age curves: the chance of
conceiving per year, miscarriage by age (10% at 25–29, 53% at 45 and over; Magnus 2019), the follicle pool (Faddy 1992),
euploid embryos by age (Franasiak 2014) and IVF success by age (Sunkara 2011; Devesa 2018). A genetic result on its own
says little; placed on these curves it says where the person's biology leans.

**2. Two tracks, reserve and quality, kept apart.** Reserve (how many eggs: AMH, follicle count, the menopause score)
and quality (how many are chromosomally normal: age above all, PLK4 and SMC1B in the genetics notes) fall at different
speeds and answer different questions. Reserve predicts the IVF yield and the age of menopause, not the chance of a
natural pregnancy this year (Steiner 2017); quality sets miscarriage and IVF success.

**3. Archetypes as the unit of explanation.** The literature is organised by archetype (PCOS, hypothalamic amenorrhea,
low reserve, POI, endometriosis, adenomyosis, tubal, uterine, unexplained, recurrent loss, thyroid, weight, the male
partner), and each has its prevalence, prognosis and trial results (the profiles table). A module can show which
archetypes a person's genetics lean towards (the PCOS and endometriosis scores, the menopause score for low reserve and
POI, factor V Leiden and prothrombin for recurrent loss) and what is known about each, without diagnosing any.

**4. The evidence as tested, with its grade.** For every intervention the module mentions, the outcome that counts is
live birth, then the size of the effect and the certainty: letrozole over clomiphene, freezing all embryos in PCOS and
pulsatile GnRH show clear gains; PGT-A, routine hysteroscopy, ICSI without male factor, septum resection and
progesterone for unexplained recurrent loss do not. The "common beliefs" table is the material for short corrections.

**5. Variation, not norms.** Cycles average 29–30 days with wide variation within a woman (Najmabadi 2020); the fertile
window moves (Wilcox 2000); estradiol falls along four different paths through the menopause transition (Tepper 2012).
A module that shows the spread, not the textbook 28 days, matches what the studies measured.

**Honest limits.** Reserve tests did not predict natural conception in women without known infertility (Steiner
2017); prediction models for IVF discriminate modestly (c-statistics 0.55–0.77; Ratna 2020); most supplements and
add-ons rest on low-certainty evidence (Lundin 2023). The module should say what is not known as plainly as what is.
