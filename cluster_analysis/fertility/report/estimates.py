"""The Fertility tab's estimates in Python, for the printed report: the same model as explorer/fm.js and fc.js
(docs/architecture/fertility.md, "Egg reserve and menopause" and "Period pain and the cycle"), step for step, from the
same datasets (fer_meno, fer_meno_person, fer_cycle, fer_cycle_person). DNA only: the report has no answers from the
boxes, so every unanswered box leaves the studies' women unchanged, as on the tab."""
import json
import math

import numpy as np

STEP, LO, HI = 0.1, 18.0, 72.0
AGES = np.round(np.arange(LO, HI + STEP / 2, STEP), 4)


def erf(x):
    return math.erf(x)


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def pdf(x):
    return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)


def qnorm(p):
    from scipy.stats import norm
    return float(norm.ppf(min(1 - 1e-12, max(1e-12, p))))


def norm_(d):
    d = np.asarray(d, float)
    return d / (d.sum() or 1)


def quant(cdf, p):
    i = int(np.argmax(cdf >= p))
    return float(AGES[max(0, i)])


def by(cdf, age):
    i = int(round((age - LO) / STEP))
    return float(cdf[max(0, min(len(cdf) - 1, i))])


def band(bands, age):
    i = 0
    while i < len(bands) and age >= bands[i]:
        i += 1
    return i


def pchip(xs, ys):
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    dl = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [dl[0] if i == 0 else dl[n - 2] if i == n - 1 else (0 if dl[i - 1] * dl[i] <= 0 else (dl[i - 1] + dl[i]) / 2)
         for i in range(n)]
    for i in range(n - 1):
        if dl[i] == 0:
            m[i] = m[i + 1] = 0
            continue
        a, b = m[i] / dl[i], m[i + 1] / dl[i]
        q = a * a + b * b
        if q > 9:
            t = 3 / math.sqrt(q)
            m[i], m[i + 1] = t * a * dl[i], t * b * dl[i]

    def f(t):
        if t <= xs[0]:
            return ys[0] + m[0] * (t - xs[0])
        if t >= xs[-1]:
            return ys[-1] + m[-1] * (t - xs[-1])
        i = 0
        while t >= xs[i + 1]:
            i += 1
        u = (t - xs[i]) / h[i]
        return ((2 * u ** 3 - 3 * u ** 2 + 1) * ys[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i]
                + (-2 * u ** 3 + 3 * u ** 2) * ys[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1])
    return f


def population(pop):
    tot = sum(pop["counts"])
    sh = [n / tot for n in pop["counts"]]
    add = 0.5 if pop.get("whole_years") else 0
    pm, psd, edges = pop["premature_mean"] + add, pop["premature_sd"], pop["bands"]
    mids = [(e + edges[i + 1]) / 2 for i, e in enumerate(edges[:-1])]
    known = sh[0] * pm + sum(sh[i + 1] * m for i, m in enumerate(mids))
    last, tail = edges[-1], sh[-1]
    lam = 1 / max(0.5, (pop["mean"] + add - known) / tail - last)
    below = phi((edges[0] - pm) / psd)
    knots = [[pm - 2 * psd, sh[0] * phi(-2) / below], [pm, sh[0] * 0.5 / below]]
    c = 0
    for i, e in enumerate(edges):
        c += sh[i]
        knots.append([e, c])
    for k in (2, 5):
        knots.append([last + k / lam, 1 - tail * math.exp(-k)])
    L = pchip([a for a, _ in knots], [math.log(v / (1 - v)) for _, v in knots])
    F = lambda t: 1 / (1 + math.exp(-L(t)))
    return norm_([max(0, F(t + STEP / 2) - F(t - STEP / 2)) for t in AGES])


def genetic(base, z, r2):
    r, s = math.sqrt(r2), math.sqrt(1 - r2)
    cdf = np.cumsum(base)
    out = []
    for i, d in enumerate(base):
        L = qnorm(min(1 - 1e-9, max(1e-9, cdf[i] - d / 2)))
        out.append(d * (pdf((L - r * z) / s) / s) / pdf(L))
    return norm_(out)


def factor(dens, f, key):
    cat = f["categories"][key]
    out = []
    for i, d in enumerate(dens):
        b = band(f["bands"], AGES[i])
        mix = sum(w * f["categories"][k]["rrr"][b] for k, w in f["shares"].items())
        out.append(d * cat["rrr"][b] / mix)
    return norm_(out)


def mix(a, b, p):
    return norm_(p * np.asarray(a) + (1 - p) * np.asarray(b))


def smooth(d, sd=0.9):
    k = int(math.ceil(3 * sd / STEP))
    w = np.array([pdf((j - k) * STEP / sd) for j in range(2 * k + 1)])
    return norm_(np.convolve(d, w, mode="same"))


def stats(d):
    c = np.cumsum(d)
    return {"dens": d, "cdf": c, "drawn": smooth(d), "median": quant(c, 0.5), "p10": quant(c, 0.1),
            "p90": quant(c, 0.9), "b45": by(c, 45 - STEP), "b40": by(c, 40 - STEP)}


def shape(p, t):
    return ((1 + erf((t - p["b"] + p["c"] / 2) / (p["d"] * math.sqrt(2))))
            * (1 - erf((t - p["b"] - p["c"] / 2) / (p["e"] * math.sqrt(2)))) / 4)


def egg_pool(p, anm):
    """Non-growing follicles by age for a woman whose pool reaches the threshold at age anm."""
    a = math.log10(p["threshold"]) / shape(p, anm)
    return lambda t: 10 ** (a * shape(p, t))


def parts(meno_rows):
    by_id = {r["id"]: r for r in meno_rows}
    j = lambda i: json.loads(by_id[i]["data"]) if i in by_id else None
    factors = {r["id"]: json.loads(r["data"]) for r in meno_rows if r["kind"] == "factor"}
    return {"pool": j("pool"), "population": j("population"), "conception": j("conception"), "factors": factors, "rows": by_id}


def menopause(P, me, answers=None):
    """The steps of the menopause estimate: population, DNA (menopause score), first period from DNA, then any
    answers given ({"smoking": key, "bmi": key, "parity": key}), each as on the tab."""
    answers = answers or {}
    pop = population(P["population"])
    steps = [{"id": "population", "label": "Women in the study (Mishra 2017)", "d": pop}]
    d = pop
    mz = me.get("menopause")
    if mz:
        d = genetic(d, mz["z"], mz["r2"])
        steps.append({"id": "dna", "label": "With your menopause score", "d": d})
    f = P["factors"]
    mm = me.get("menarche")
    if f.get("menarche") and mm:
        share, r2 = f["menarche"]["shares"]["early"], mm["r2"]
        p = phi((qnorm(share) - math.sqrt(r2) * mm["z"]) / math.sqrt(1 - r2))
        d = mix(factor(d, f["menarche"], "early"), factor(d, f["menarche"], "13"), p)
        steps.append({"id": "menarche", "label": f"First period from your DNA ({round(p * 100)}% chance of 11 or younger)", "d": d, "p": p})
    for k in ("smoking", "bmi", "parity"):
        if answers.get(k) and f.get(k):
            d = factor(d, f[k], answers[k])
            steps.append({"id": k, "label": f[k]["categories"][answers[k]]["label"], "d": d})
    return [{**s, **stats(s["d"])} for s in steps]


def lin(pts, t, logit=False):
    xs = [a for a, _ in pts]
    ys = [math.log(v / (1 - v)) if logit else v for _, v in pts]
    n = len(xs)
    if t <= xs[0] or t >= xs[-1]:
        if not logit:
            return ys[0] if t <= xs[0] else ys[-1]
        i = 0 if t <= xs[0] else n - 2
    else:
        i = next(k for k in range(n - 1) if xs[k] <= t < xs[k + 1])
    y = ys[i] + (ys[i + 1] - ys[i]) * (t - xs[i]) / (xs[i + 1] - xs[i])
    return 1 / (1 + math.exp(-y)) if logit else y


class Chance:
    """P(live birth within months of starting to try at age), the Habbema/Leridon model as fm.js computes it."""

    def __init__(self, model):
        self.m = model
        k, f0 = model["kappa"], model["fecundability"]
        a, b = f0 * k, (1 - f0) * k
        n = 2000
        self.ps = (np.arange(n) + 0.5) / n
        w = np.exp((a - 1) * np.log(self.ps) + (b - 1) * np.log(1 - self.ps))
        self.w = w / w.sum()

    def __call__(self, age, months, sterile, ratio=1.0):
        ts = age + np.arange(months) / 12
        fert = np.array([1 - sterile(t) for t in ts])
        rate = np.array([ratio * lin(self.m["decline"], t) * (1 - lin(self.m["loss"], t)) for t in ts])
        h = self.ps[:, None] * rate[None, :]
        alive = np.cumprod(np.hstack([np.ones((len(self.ps), 1)), 1 - h[:, :-1]]), axis=1)
        got = (fert[None, :] * alive * h).sum(axis=1)
        return float(np.dot(self.w, got))


def sterile(model, pop_cdf=None, me_cdf=None):
    pop = lambda t: lin(model["sterility"], t, True)
    if me_cdf is None:
        return pop
    return lambda t: by(me_cdf, quant(pop_cdf, pop(t)))


def pain(cyc_rows, me, menarche):
    """Severe period pain in a year (Ju 2015), moved by the NGF variant, the endometriosis score and the first period
    score; the steps as on the tab's card."""
    by_id = {r["id"]: r for r in cyc_rows}
    P = json.loads(by_id["pain"]["data"])
    V = json.loads(by_id["variant"]["data"])
    F = P["factors"]
    logit = lambda p: math.log(p / (1 - p))
    expit = lambda x: 1 / (1 + math.exp(-x))
    p = P["overall"]
    steps = [{"id": "pop", "label": "Women aged 22–27 in the study (Ju 2015)", "p": p}]
    v = me.get("period_pain")
    if v:
        vs = json.loads(v["variants"]) if isinstance(v["variants"], str) else v["variants"]
        rz = sum(x["beta"] * (x["copies"] - 2 * x["freq"]) for x in vs) / V["sd"]
        p = phi((qnorm(p) + rz) / math.sqrt(1 - v["r2"]))
        x = vs[0]
        steps.append({"id": "ngf", "label": f"Variant near NGF: {x['copies']} of 2 copies of {x['allele']} ({x['rsid']})", "p": p})
    E = F.get("endometriosis")
    m = me.get("endometriosis")
    if E and m:
        K = E["yes"]["share"]
        pE = phi((qnorm(K) + math.sqrt(m["r2"]) * m["z"]) / math.sqrt(1 - m["r2"]))
        mine = pE * E["yes"]["pain"] + (1 - pE) * E["no"]["pain"]
        theirs = K * E["yes"]["pain"] + (1 - K) * E["no"]["pain"]
        p = expit(logit(p) + logit(mine) - logit(theirs))
        steps.append({"id": "endo", "label": f"Endometriosis score: {pE * 100:.1f}% chance of it by these ages, against {K * 100:.1f}%", "p": p, "pE": pE, "K": K})
    M = F.get("menarche")
    if M and menarche:
        share, r2 = M["early"]["share"], menarche["r2"]
        pe = phi((qnorm(share) - math.sqrt(r2) * menarche["z"]) / math.sqrt(1 - r2))
        rest = (M["mid"]["share"] * M["mid"]["pain"] + M["late"]["share"] * M["late"]["pain"]) / (M["mid"]["share"] + M["late"]["share"])
        mine = pe * M["early"]["pain"] + (1 - pe) * rest
        theirs = share * M["early"]["pain"] + (1 - share) * rest
        p = expit(logit(p) + logit(mine) - logit(theirs))
        steps.append({"id": "menarche", "label": f"First period score: {round(pe * 100)}% chance it came at 11 or younger, against {round(share * 100)}%", "p": p, "pe": pe})
    return steps
