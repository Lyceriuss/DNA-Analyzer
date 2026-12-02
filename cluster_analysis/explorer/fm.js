  // Egg reserve and menopause (Fertility tab): the person's estimate from DNA and the boxes, on the curves the studies
  // give. Data: fer_meno (public, cluster_analysis/fertility/menopause.py: every number read from its study) and
  // fer_meno_person (the person's menopause and menarche scores). The model, step by step (docs/architecture/fertility.md):
  //   1. the population's ages at natural menopause (Mishra 2017, six bands; reported in whole years, so a band of
  //      reported ages 45-49 is the true ages 45 to 50): flat within a band, a normal shape below 40 from the premature
  //      group's mean and SD, an exponential tail above 54 whose mean makes the overall mean the study's
  //   2. DNA, menopause score: a Gaussian copula. Each age has a liability L = Phi^-1(F(age)); given the score's z,
  //      L ~ N(r z, 1 - r^2), r^2 the share of differences the person's read lead variants explain
  //   3. each answer in the boxes (and the DNA guess of an early first period when the age isn't given): the study's
  //      relative risk ratio for each band of its own, divided by the mix of all answers in that study's women
  //   4. the egg pool: Wallace & Kelsey's curve; a woman's curve has the height that puts 1,000 follicles at her age
  //      at menopause (the paper's hypothesis), drawn for the median and the 10th and 90th percentiles
  const FM_STEP = 0.1, FM_LO = 18, FM_HI = 72;
  const FM_AGES = Array.from({ length: Math.round((FM_HI - FM_LO) / FM_STEP) + 1 }, (_, i) => FM_LO + i * FM_STEP);
  const fmErf = (x) => {   // Abramowitz and Stegun 7.1.26 (error under 1.5e-7)
    const s = x < 0 ? -1 : 1, a = Math.abs(x), t = 1 / (1 + 0.3275911 * a);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-a * a);
    return s * y;
  };
  const fmPhi = (x) => 0.5 * (1 + fmErf(x / Math.SQRT2));
  const fmPdf = (x) => Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI);
  const fmQnorm = (p) => {   // Acklam's inverse normal
    if (p <= 0) return -8; if (p >= 1) return 8;
    const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
    const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
    const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
    const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
    const q = p < 0.02425 ? Math.sqrt(-2 * Math.log(p)) : p > 1 - 0.02425 ? Math.sqrt(-2 * Math.log(1 - p)) : null;
    if (q == null) {
      const r = (p - 0.5), s = r * r;
      return (((((a[0] * s + a[1]) * s + a[2]) * s + a[3]) * s + a[4]) * s + a[5]) * r / (((((b[0] * s + b[1]) * s + b[2]) * s + b[3]) * s + b[4]) * s + 1);
    }
    const x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
    return p < 0.5 ? x : -x;
  };
  const fmNorm = (d) => { const s = d.reduce((a, b) => a + b, 0) || 1; return d.map((x) => x / s); };
  const fmCdf = (d) => { let s = 0; return d.map((x) => (s += x)); };
  const fmQuant = (cdf, p) => { const i = cdf.findIndex((c) => c >= p); return FM_AGES[Math.max(0, i)]; };
  const fmBy = (cdf, age) => { const i = Math.round((age - FM_LO) / FM_STEP); return cdf[Math.max(0, Math.min(cdf.length - 1, i))]; };
  const fmBand = (bands, age) => { let i = 0; while (i < bands.length && age >= bands[i]) i++; return i; };

  // A monotone cubic (Fritsch-Carlson) through points, extended straight beyond them
  const fmPchip = (xs, ys) => {
    const n = xs.length, h = [], dl = [];
    for (let i = 0; i < n - 1; i++) { h.push(xs[i + 1] - xs[i]); dl.push((ys[i + 1] - ys[i]) / h[i]); }
    const m = xs.map((_, i) => i === 0 ? dl[0] : i === n - 1 ? dl[n - 2] : (dl[i - 1] * dl[i] <= 0 ? 0 : (dl[i - 1] + dl[i]) / 2));
    for (let i = 0; i < n - 1; i++) {
      if (dl[i] === 0) { m[i] = m[i + 1] = 0; continue; }
      const a = m[i] / dl[i], b = m[i + 1] / dl[i], q = a * a + b * b;
      if (q > 9) { const t = 3 / Math.sqrt(q); m[i] = t * a * dl[i]; m[i + 1] = t * b * dl[i]; }
    }
    return (t) => {
      if (t <= xs[0]) return ys[0] + m[0] * (t - xs[0]);
      if (t >= xs[n - 1]) return ys[n - 1] + m[n - 1] * (t - xs[n - 1]);
      let i = 0; while (t >= xs[i + 1]) i++;
      const u = (t - xs[i]) / h[i];
      return (2 * u ** 3 - 3 * u ** 2 + 1) * ys[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u ** 2) * ys[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1];
    };
  };
  // 1. The population (Mishra 2017): a smooth curve through the study's own totals. The share with menopause by each
  // band edge is the study's exactly; below 40 two more points from the premature group (its mean, and two SDs below
  // it), above 54 two from an exponential tail whose mean makes the overall mean the study's. Between the points a
  // monotone cubic on the log-odds, so the curve has no steps at the band edges.
  const fmPopulation = (pop) => {
    const tot = pop.counts.reduce((a, b) => a + b, 0), sh = pop.counts.map((n) => n / tot);
    const add = pop.whole_years ? 0.5 : 0;   // a reported age is the whole years reached
    const pm = pop.premature_mean + add, psd = pop.premature_sd, edges = pop.bands;
    const mids = edges.slice(0, -1).map((e, i) => (e + edges[i + 1]) / 2);
    const known = sh[0] * pm + mids.reduce((s, m, i) => s + sh[i + 1] * m, 0);
    const last = edges[edges.length - 1], tail = sh[sh.length - 1];
    const lam = 1 / Math.max(0.5, (pop.mean + add - known) / tail - last);
    const below = fmPhi((edges[0] - pm) / psd);
    const knots = [[pm - 2 * psd, sh[0] * fmPhi(-2) / below], [pm, sh[0] * 0.5 / below]];
    let c = 0;
    edges.forEach((e, i) => { c += sh[i]; knots.push([e, c]); });
    for (const k of [2, 5]) knots.push([last + k / lam, 1 - tail * Math.exp(-k)]);
    const L = fmPchip(knots.map(([a]) => a), knots.map(([, v]) => Math.log(v / (1 - v))));
    const F = (t) => 1 / (1 + Math.exp(-L(t)));
    return fmNorm(FM_AGES.map((t) => Math.max(0, F(t + FM_STEP / 2) - F(t - FM_STEP / 2))));
  };
  // 2. The menopause score
  const fmGenetic = (base, z, r2) => {
    const r = Math.sqrt(r2), s = Math.sqrt(1 - r2), cdf = fmCdf(base);
    return fmNorm(base.map((d, i) => {
      const L = fmQnorm(Math.min(1 - 1e-9, Math.max(1e-9, cdf[i] - d / 2)));
      return d * (fmPdf((L - r * z) / s) / s) / fmPdf(L);
    }));
  };
  // 3. One answer: its band ratios over the mix of the study's women
  const fmFactor = (dens, f, key) => {
    const cat = f.categories[key];
    return fmNorm(dens.map((d, i) => {
      const b = fmBand(f.bands, FM_AGES[i]);
      let mix = 0;
      for (const [k, w] of Object.entries(f.shares)) mix += w * f.categories[k].rrr[b];
      return d * cat.rrr[b] / mix;
    }));
  };
  const fmMix = (a, b, p) => fmNorm(a.map((x, i) => p * x + (1 - p) * b[i]));
  const fmSmooth = (d, sd) => {   // the bands' steps smoothed (a Gaussian of sd years)
    const k = Math.ceil(3 * sd / FM_STEP), w = Array.from({ length: 2 * k + 1 }, (_, j) => fmPdf((j - k) * FM_STEP / sd));
    return fmNorm(d.map((_, i) => { let s = 0; for (let j = -k; j <= k; j++) { const x = d[i + j]; if (x != null) s += x * w[j + k]; } return s; }));
  };
  // The numbers from the curve itself; the smoothed one only for drawing (smoothing moves a little across the band edges)
  const fmStats = (d) => { const c = fmCdf(d); const sm = fmSmooth(d, 0.9); return { dens: d, cdf: c, drawn: fmCdf(sm), drawnDens: sm, median: fmQuant(c, 0.5), p10: fmQuant(c, 0.1), p90: fmQuant(c, 0.9), b45: fmBy(c, 45 - FM_STEP), b40: fmBy(c, 40 - FM_STEP) }; };

  // 4. The egg pool (Wallace & Kelsey 2010): log10 NGF = a/4 [1+erf((t-b+c/2)/(d sqrt2))] [1-erf((t-b-c/2)/(e sqrt2))]
  const fmShape = (p, t) => (1 + fmErf((t - p.b + p.c / 2) / (p.d * Math.SQRT2))) * (1 - fmErf((t - p.b - p.c / 2) / (p.e * Math.SQRT2))) / 4;
  const fmPool = (p, anm) => {   // the height a that puts the threshold at this age at menopause
    const a = Math.log10(p.threshold) / fmShape(p, anm);
    return (t) => Math.pow(10, a * fmShape(p, t));
  };

  // Smoking, as the study measured it: one row of its table, never two (each measure was its own model against never
  // smokers). Smokes now: cigarettes a day. Used to smoke: the years between quitting and menopause when the age at
  // quitting is given (the study's recovery rows; more than 15 years is taken as never smoking, as its sentence says
  // of more than 10), else cigarettes a day when smoking.
  const fmSmoking = (f, a, medianBefore) => {
    if (!a.smoking || a.smoking === 'never') return a.smoking === 'never' ? { key: 'never', label: 'Never smoked' } : null;
    const per = a.perday ? `_${a.perday}` : '';
    if (a.smoking === 'current') { const key = `current${per}`; return { key, label: f.categories[key].label }; }
    if (a.quit != null) {
      const years = medianBefore - a.quit;
      const y = `about ${Math.max(0, Math.round(years))} years before the estimated menopause`;
      if (years <= 0) return { key: 'current' + per, label: `Quit at ${a.quit}, after the estimated menopause: counted as smoking up to it` };
      if (years <= 5.5) return { key: 'quit_1', label: `Quit at ${a.quit}, ${y} (the study's 1–5 years)` };
      if (years <= 10.5) return { key: 'quit_6', label: `Quit at ${a.quit}, ${y} (the study's 6–10 years)` };
      if (years <= 15.5) return { key: 'quit_11', label: `Quit at ${a.quit}, ${y} (the study's 11–15 years)` };
      return { key: 'never', label: `Quit at ${a.quit}, ${y}: as never smokers (the study: more than 10 years after quitting)` };
    }
    const key = `former${per}`;
    return { key, label: f.categories[key].label };
  };

  // The estimate for the answers given: each step kept, so the table can say what moved it
  const fmEstimate = (parts, me, answers) => {
    const pop = fmPopulation(parts.population);
    const steps = [{ id: 'population', label: 'Women in the study', d: pop }];
    let d = pop;
    const mz = me.menopause;
    if (mz) { d = fmGenetic(d, mz.z, mz.r2); steps.push({ id: 'dna', label: 'With the menopause score (DNA)', d }); }
    const f = parts.factors;
    if (f.menarche) {
      if (answers.menarche) { d = fmFactor(d, f.menarche, answers.menarche); steps.push({ id: 'menarche', label: `First period at ${f.menarche.categories[answers.menarche].label}`, d }); }
      else if (me.menarche) {
        const share = f.menarche.shares.early, r2 = me.menarche.r2;
        const p = fmPhi((fmQnorm(share) - Math.sqrt(r2) * me.menarche.z) / Math.sqrt(1 - r2));
        d = fmMix(fmFactor(d, f.menarche, 'early'), fmFactor(d, f.menarche, '13'), p);
        steps.push({ id: 'menarche', label: `First period from DNA: ${Math.round(p * 100)}% chance it came at 11 or younger (${Math.round(share * 100)}% of women)`, d, p });
      }
    }
    if (f.smoking) {
      const sm = fmSmoking(f.smoking, answers, fmQuant(fmCdf(d), 0.5));
      if (sm) { d = fmFactor(d, f.smoking, sm.key); steps.push({ id: 'smoking', label: sm.label, d }); }
    }
    if (f.bmi && answers.bmi != null) {
      const key = Object.keys(f.bmi.categories).find((k) => { const r = f.bmi.categories[k].range; return r && answers.bmi >= r[0] && answers.bmi < r[1]; });
      if (key) { d = fmFactor(d, f.bmi, key); steps.push({ id: 'bmi', label: `BMI ${answers.bmi} (${f.bmi.categories[key].label})`, d }); }
    }
    if (f.parity && answers.parity) { d = fmFactor(d, f.parity, answers.parity); steps.push({ id: 'parity', label: `Children: ${f.parity.categories[answers.parity].label.toLowerCase()}`, d }); }
    return steps.map((s) => ({ ...s, ...fmStats(s.d) }));
  };

  // The chance of a live birth from trying, month by month (menopause.py chance(), the same model): a couple's monthly
  // chance p (Beta, mean fecundability, concentration kappa fitted to Leridon 2004), times the decline by age, times
  // the share of conceptions not lost; none once sterile. A woman's sterility ages move with her menopause estimate:
  // te Velde 2002 found the end of fertility as variable as menopause and about ten years before it, read here as
  // keeping the same rank, so her share sterile at age t is her chance of menopause by the age at which the same
  // share of the study's women had reached it.
  const fmLin = (pts, t, logit) => {
    const xs = pts.map(([a]) => a), ys = pts.map(([, v]) => logit ? Math.log(v / (1 - v)) : v), n = xs.length;
    let i;
    if (t <= xs[0] || t >= xs[n - 1]) { if (!logit) return t <= xs[0] ? ys[0] : ys[n - 1]; i = t <= xs[0] ? 0 : n - 2; }
    else i = xs.findIndex((x, k) => t >= x && t < xs[k + 1]);
    const y = ys[i] + (ys[i + 1] - ys[i]) * (t - xs[i]) / (xs[i + 1] - xs[i]);
    return logit ? 1 / (1 + Math.exp(-y)) : y;
  };
  const fmChanceOf = (model) => {
    const k = model.kappa, f0 = model.fecundability, a = f0 * k, b = (1 - f0) * k, n = 2000;
    const ps = Array.from({ length: n }, (_, i) => (i + 0.5) / n);
    const w = ps.map((p) => Math.exp((a - 1) * Math.log(p) + (b - 1) * Math.log(1 - p)));
    const sw = w.reduce((x, y) => x + y, 0);
    return (age, months, sterile, ratio = 1) => {   // ratio: a fecundability ratio on every couple's monthly chance
      const fert = [], rate = [];
      for (let m = 0; m < months; m++) {
        const t = age + m / 12;
        fert.push(1 - sterile(t));
        rate.push(ratio * fmLin(model.decline, t) * (1 - fmLin(model.loss, t)));
      }
      let total = 0;
      for (let i = 0; i < n; i++) {
        let alive = 1, got = 0;
        for (let m = 0; m < months; m++) { const h = ps[i] * rate[m]; got += fert[m] * alive * h; alive *= 1 - h; }
        total += w[i] * got;
      }
      return total / sw;
    };
  };
  const fmSterile = (model, popCdf, meCdf) => {   // the person's share sterile by age t
    const pop = (t) => fmLin(model.sterility, t, true);
    if (!meCdf) return pop;
    return (t) => fmBy(meCdf, fmQuant(popCdf, pop(t)));
  };
  // Smoking's own effect on the monthly chance (Wesselink 2019): one fecundability ratio against never smokers.
  // Smokes now: the study's 10+ a day for 10+ years row when both are given and reach it, else its current regular
  // smokers; used to smoke: its former smokers.
  const fmFecSmoking = (model, a) => {
    const s = model.smoking;
    if (!s || !['current', 'former'].includes(a.smoking)) return null;
    if (a.smoking === 'former') return { ratio: s.former, label: `× ${s.former.toFixed(2)} for former smokers (${s.study})` };
    const h = s.heavy;
    if (a.perday && +a.perday >= h.perday && a.years != null && a.years >= h.years)
      return { ratio: h.ratio, label: `× ${h.ratio.toFixed(2)} for ${h.perday} or more a day for ${h.years} years or more (${s.study})` };
    return { ratio: s.current, label: `× ${s.current.toFixed(2)} for current regular smokers (${s.study})` };
  };
  const fmAt = (arr, t) => arr[Math.max(0, Math.min(arr.length - 1, Math.round((t - FM_LO) / FM_STEP)))];

  const fmParts = (rows) => {
    const by = Object.fromEntries(rows.map((r) => [r.id, r]));
    const factors = {};
    for (const r of rows.filter((x) => x.kind === 'factor')) factors[r.id] = { ...feJ(r.data, {}), row: r };
    const j = (id) => by[id] && feJ(by[id].data, null);
    return { pool: j('pool'), population: j('population'), conception: j('conception'), factors, rows: by };
  };
  const fmKey = (who) => 'fm.answers.' + who;
  const fmLoad = (who) => {
    let a = {};
    try { a = JSON.parse(localStorage.getItem(fmKey(who))) || {}; } catch (e) { /* none kept */ }
    if (a.smoking && a.smoking.includes('_')) { const [s, n] = a.smoking.split('_'); a.smoking = s; a.perday = n; }   // 0.1.19 drafts
    return a;
  };
  const fmSave = (who, a) => { try { localStorage.setItem(fmKey(who), JSON.stringify(a)); } catch (e) { /* private window: not kept */ } };

  // One chart: its own age range, and a line that follows the pointer (or is dragged, or moved with the arrow keys)
  // with the values at it. series: [{at(t), cls, fill}] (fill: shaded down to the axis); gap: [low(t), high(t)]
  // shaded; bands: [{lo(t), hi(t), cls}]; spans: [{a, b, cls, label}] shaded across; marks: [{t, label, cls}] labelled
  // upright lines; y: {kind: 'pct' | 'log' | 'lin', ticks, fmt, max}; highlight: [from, to]; tip(t): the label at the line
  const FM_W = 700, FM_X0 = 52, FM_X1 = 688;
  let fmIds = 0;
  const fmPath = (pts) => pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`).join('');
  const fmChart = (parent, o) => {
    const H = o.height || 220, [lo, hi] = o.range, top = o.marks ? 30 : 10, bottom = H - 26;
    const X = (t) => FM_X0 + (t - lo) / (hi - lo) * (FM_X1 - FM_X0);
    const T = (x) => lo + (x - FM_X0) / (FM_X1 - FM_X0) * (hi - lo);
    const Y = o.y.kind === 'log'
      ? (v) => top + (o.y.top - Math.log10(Math.max(10 ** o.y.bottom, v))) / (o.y.top - o.y.bottom) * (bottom - top)
      : (v) => top + (1 - v / (o.y.max || 1)) * (bottom - top);
    const box = bmMake(parent, 'div', 'fm-chart');
    bmMake(box, 'h4', 'fm-ctitle', o.title);
    if (o.sub) bmMake(box, 'p', 'ih-sub fm-csub', o.sub);
    const svg = feSvg(box, 'svg', { viewBox: `0 0 ${FM_W} ${H}`, class: 'fm-svg', role: 'img', 'aria-label': o.title, tabindex: 0 });
    const gid = `fm-grad-${++fmIds}`;
    const defs = feSvg(svg, 'defs', {});
    const grad = feSvg(defs, 'linearGradient', { id: gid, x1: 0, x2: 0, y1: 0, y2: 1 });
    feSvg(grad, 'stop', { offset: '0%', class: 'fm-grad-top' });
    feSvg(grad, 'stop', { offset: '100%', class: 'fm-grad-bottom' });
    if (o.highlight) {
      const [a, b] = o.highlight;
      feSvg(svg, 'rect', { x: X(a), y: top, width: X(b) - X(a), height: bottom - top, class: 'fm-highlight' });
    }
    for (const sp of o.spans || []) {
      feSvg(svg, 'rect', { x: X(sp.a), y: top, width: X(sp.b) - X(sp.a), height: bottom - top, class: sp.cls || 'fm-span' });
      if (sp.label) feSvg(svg, 'text', { x: X(sp.a) + 6, y: top + 14, class: 'fm-span-label', 'text-anchor': 'start' }).textContent = sp.label;
    }
    for (const v of o.y.ticks || []) {
      feSvg(svg, 'line', { x1: FM_X0, x2: FM_X1, y1: Y(v), y2: Y(v), class: 'fm-grid' });
      feSvg(svg, 'text', { x: FM_X0 - 6, y: Y(v) + 4, class: 'fm-tick', 'text-anchor': 'end' }).textContent = o.y.fmt(v);
    }
    feSvg(svg, 'line', { x1: FM_X0, x2: FM_X1, y1: bottom, y2: bottom, class: 'fm-axis' });
    const step = (hi - lo) > 25 ? 5 : (hi - lo) > 12 ? 2 : 1;
    for (let t = Math.ceil(lo / step) * step; t <= hi; t += step) {
      feSvg(svg, 'line', { x1: X(t), x2: X(t), y1: bottom, y2: bottom + 4, class: 'fm-axis' });
      feSvg(svg, 'text', { x: X(t), y: H - 6, class: 'fm-tick', 'text-anchor': 'middle' }).textContent = t;
    }
    const ages = FM_AGES.filter((t) => t >= lo - 1e-9 && t <= hi + 1e-9);
    const line = (fn) => ages.map((t) => [X(t), Y(fn(t))]);
    const area = (a, b, cls, fill) => feSvg(svg, 'path', { d: fmPath(line(a)) + fmPath(line(b).reverse()).replace(/^M/, 'L') + 'Z', class: cls, ...(fill ? { fill } : {}) });
    for (const b of o.bands || []) area(b.lo, b.hi, b.cls);
    if (o.gap) area(o.gap[0], o.gap[1], 'fm-gap');
    for (const sr of o.series) if (sr.fill) area(sr.at, () => 0, 'fm-fill', `url(#${gid})`);
    for (const r of o.rules || []) {
      feSvg(svg, 'line', { x1: FM_X0, x2: FM_X1, y1: Y(r.v), y2: Y(r.v), class: 'fm-threshold' });
      feSvg(svg, 'text', { x: FM_X0 + 6, y: Y(r.v) + 14, class: 'fm-tick', 'text-anchor': 'start' }).textContent = r.label;
    }
    for (const sr of o.series) feSvg(svg, 'path', { d: fmPath(line(sr.at)), class: sr.cls });
    (o.marks || []).forEach((m, k) => {
      feSvg(svg, 'line', { x1: X(m.t), x2: X(m.t), y1: top - 4, y2: bottom, class: `fm-mark ${m.cls || ''}` });
      const left = o.marks.length > 1 && m.t === Math.min(...o.marks.map((x) => x.t));
      feSvg(svg, 'text', { x: X(m.t) + (left ? -6 : 6), y: 14 + (k % 2) * 0, class: `fm-mark-label ${m.cls || ''}`, 'text-anchor': left ? 'end' : 'start' }).textContent = m.label;
    });
    const g = feSvg(svg, 'g', { class: 'fm-marker' });
    const ml = feSvg(g, 'line', { y1: top, y2: bottom });
    const dots = o.series.map((sr) => feSvg(g, 'circle', { r: 4.5, class: sr.cls.includes('fm-line-me') ? 'fm-dot-me' : 'fm-dot-pop' }));
    const tipBg = feSvg(g, 'rect', { rx: 4, height: 18, class: 'fm-tip-bg' });
    const tip = feSvg(g, 'text', { class: 'fm-tip', 'text-anchor': 'middle' });
    const read = bmMake(box, 'p', 'fm-read');
    let at = o.age;
    const place = (t) => {
      t = Math.max(lo, Math.min(hi, Math.round(t * 2) / 2));
      at = t;
      const x = X(t);
      ml.setAttribute('x1', x); ml.setAttribute('x2', x);
      o.series.forEach((sr, k) => { dots[k].setAttribute('cx', x); dots[k].setAttribute('cy', Y(sr.at(t))); });
      tip.textContent = o.tip ? o.tip(t) : String(t);
      const w = tip.textContent.length * 6.4 + 12, tx = Math.max(FM_X0 + w / 2, Math.min(FM_X1 - w / 2, x));
      tip.setAttribute('x', tx); tip.setAttribute('y', bottom - 8);
      tipBg.setAttribute('x', tx - w / 2); tipBg.setAttribute('y', bottom - 21); tipBg.setAttribute('width', w);
      read.replaceChildren();
      o.read(read, t);
    };
    const move = (ev) => { const r = svg.getBoundingClientRect(); place(T((ev.clientX - r.left) / r.width * FM_W)); };
    svg.addEventListener('pointerdown', (ev) => { svg.setPointerCapture(ev.pointerId); move(ev); });
    svg.addEventListener('pointermove', move);
    svg.addEventListener('keydown', (ev) => {
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') { ev.preventDefault(); place(at + (ev.key === 'ArrowLeft' ? -0.5 : 0.5)); }
    });
    place(o.age);
    return box;
  };
  const fmPct = (v) => `${(v * 100).toFixed(v < 0.1 ? 1 : 0)}%`;
  const fmN = (v) => v >= 1000 ? `${Math.round(v / 100) * 100}`.replace(/\B(?=(\d{3})+(?!\d))/g, ',') : String(Math.round(v));

  dash.draw('fe-meno', (el) => {
    el.replaceChildren();
    const who = gx.who();
    if (feSex(who) !== 'female') { el.closest('.gx-card').hidden = true; return; }
    el.closest('.gx-card').hidden = false;
    const rs = gx.rows('fer_meno', 'fer_meno_person');
    if (!rs) return;
    const [rows, mine] = rs;
    bmMake(el, 'h3', 'gx-h3', 'Menopause, egg reserve and the chance of a baby');
    if (!rows.length) { gx.emptyLine(el); return; }
    const parts = fmParts(rows);
    const me = Object.fromEntries(mine.map((r) => [r.trait, r]));
    bmMake(el, 'p', 'ih-sub', `For women in the studies, and estimated for ${who} from DNA and the boxes below. Move along a chart to read it at each age.`);

    // The boxes
    const answers = fmLoad(who);
    const form = bmMake(el, 'div', 'fm-form');
    const field = (label, ctl, note) => { const l = bmMake(form, 'label', 'fm-field'); bmMake(l, 'span', 'fm-label', label); l.append(ctl); if (note) bmMake(l, 'span', 'fm-note', note); return l; };
    const changed = () => { fmSave(who, answers); redraw(); };
    const select = (key, opts) => {
      const s = document.createElement('select');
      for (const [v, t] of opts) { const o = document.createElement('option'); o.value = v; o.textContent = t; s.append(o); }
      s.value = answers[key] != null ? String(answers[key]) : '';
      s.addEventListener('change', () => { if (s.value) answers[key] = s.value; else delete answers[key]; changed(); });
      return s;
    };
    const number = (key, min, max, step, placeholder) => {
      const inp = document.createElement('input');
      inp.type = 'number'; inp.min = min; inp.max = max; inp.step = step; inp.placeholder = placeholder; inp.inputMode = 'decimal';
      if (answers[key] != null) inp.value = answers[key];
      inp.addEventListener('change', () => { const v = parseFloat(String(inp.value).replace(',', '.')); if (v >= min && v <= max) answers[key] = v; else delete answers[key]; changed(); });
      return inp;
    };
    const f = parts.factors;
    let perField, quitField, yearsField;
    if (f.smoking) {
      const st = select('smoking', [['', 'Not answered'], ['never', 'Never smoked'], ['current', 'Smokes now'], ['former', 'Used to smoke']]);
      field('Smoking', st);
      perField = field('Cigarettes a day', select('perday', [['', 'Not given'], ['1', '1–9'], ['10', '10–19'], ['20', '20 or more']]), 'when smoking');
      yearsField = field('Years smoked', number('years', 0, 60, 1, 'Not given'), 'for the chance of a baby');
      quitField = field('Age when you quit', number('quit', 10, 70, 1, 'Not given'), 'the study counts the years before menopause');
      const vis = () => { perField.hidden = !['current', 'former'].includes(answers.smoking); yearsField.hidden = answers.smoking !== 'current'; quitField.hidden = answers.smoking !== 'former'; };
      st.addEventListener('change', vis); vis();
    }
    if (f.bmi) field('BMI', number('bmi', 12, 60, 0.1, 'Not answered'), 'kg/m²');
    if (f.menarche) field('Age at first period', select('menarche', [['', me.menarche ? 'Not answered: estimated from DNA' : 'Not answered'], ...Object.entries(f.menarche.categories).map(([k, c]) => [k, c.label])]));
    if (f.parity) field('Children born', select('parity', [['', 'Not answered'], ...Object.entries(f.parity.categories).map(([k, c]) => [k, c.label])]), 'counted over life in the study');

    const out = bmMake(el, 'div', 'fm-out');
    const redraw = () => {
      out.replaceChildren();
      const steps = fmEstimate(parts, me, answers);
      const pop = steps[0], est = steps[steps.length - 1];
      const P = parts.pool;

      // 1. Menopause: when it is likely to come, the estimate on it, and why, under it
      const est10 = est.p10.toFixed(0), est90 = est.p90.toFixed(0);
      const head = bmMake(out, 'div', 'fm-estimate');
      const num = bmMake(head, 'div', 'fm-est-num');
      bmMake(num, 'span', 'fm-est-label', `${who}'s estimated age at menopause`);
      bmMake(num, 'span', 'fm-est-big', est.median.toFixed(1));
      bmMake(num, 'span', 'fm-est-range', `most likely between ${est10} and ${est90}`);
      const cmp = bmMake(head, 'div', 'fm-est-cmp');
      const d0 = est.median - pop.median;
      bmMake(cmp, 'p', null, `Women in the study: ${pop.median.toFixed(1)}. ${who}: ${Math.abs(d0).toFixed(1)} years ${d0 < 0 ? 'earlier' : 'later'}.`);
      const times = (a, b) => { const r = a / b, w = `women in the study (${fmPct(b)})`; return r >= 1.1 ? `, ${r.toFixed(1)} times that of ${w}` : r <= 0.9 ? `, ${(1 / r).toFixed(1)} times lower than ${w}` : `, about as for ${w}`; };
      const early = bmMake(cmp, 'p', 'fm-est-early');
      early.append('Chance it comes before 45: ');
      bmMake(early, 'b', null, fmPct(est.b45));
      early.append(`${times(est.b45, pop.b45)}. Before 40: `);
      bmMake(early, 'b', null, fmPct(est.b40));
      early.append(`${times(est.b40, pop.b40)}.`);
      const dens = (st) => (t) => fmAt(st.drawnDens, t) / FM_STEP;
      const ymax = 1.1 * Math.max(...FM_AGES.map((t) => Math.max(dens(est)(t), dens(pop)(t))));
      fmChart(out, {
        title: 'When menopause is likely to come', range: [38, 62], height: 250, age: Math.round(est.median * 2) / 2,
        sub: 'The higher the curve at an age, the more likely menopause comes then. Move along the chart to read the chance it has come by each age.',
        y: { kind: 'lin', max: ymax },
        spans: [{ a: est.p10, b: est.p90, cls: 'fm-span', label: `8 in 10 for ${who}: ${est10} to ${est90}` }],
        marks: [{ t: est.median, label: `${who} ${est.median.toFixed(1)}`, cls: 'fm-mark-me' }, { t: pop.median, label: `Women in the study ${pop.median.toFixed(1)}`, cls: 'fm-mark-pop' }],
        series: [{ at: dens(pop), cls: 'fm-line-pop' }, { at: dens(est), cls: 'fm-line-me', fill: true }],
        tip: (t) => `by ${t}: ${fmPct(fmBy(est.cdf, t - FM_STEP))}`,
        read: (p, t) => { bmMake(p, 'b', null, `By ${t}: `); p.append(`a ${fmPct(fmBy(est.cdf, t - FM_STEP))} chance menopause has come for ${who}, ${fmPct(fmBy(pop.cdf, t - FM_STEP))} for women in the study.`); },
      });

      // Why: what each step moved, then the genes behind the menopause score
      const why = bmMake(out, 'div', 'fm-why');
      bmMake(why, 'h4', 'fm-ctitle', `Why ${est.median.toFixed(1)}`);
      bmMake(why, 'p', 'ih-sub fm-csub', `Women in the study reach menopause at ${pop.median.toFixed(1)} (the middle of the curve). Each step below moves ${who}'s estimate from there. Smoking, an early first period and the genes act most on an early menopause: they move the middle age by a year or two at most, but can nearly double the chance of menopause before 40, so each step shows both.`);
      const moves = steps.slice(1).map((st, k) => {
        const b = steps[k];
        return { label: st.label, v: st.median - b.median, detail: `before 45: ${fmPct(b.b45)} → ${fmPct(st.b45)} · before 40: ${fmPct(b.b40)} → ${fmPct(st.b40)}` };
      });
      const m = me.menopause, vars = m ? feJ(m.variants, []) : [];
      const top = [...vars].sort((a, b) => a.years - b.years);
      const genes = [...top.slice(0, 5), ...top.slice(-5).reverse()].filter((v, k, a) => a.indexOf(v) === k && Math.abs(v.years) >= 0.01);
      const scale = Math.max(0.5, ...moves.map((x) => Math.abs(x.v)), ...genes.map((v) => Math.abs(v.years)));
      const bars = (rows) => {
        const list = bmMake(why, 'div', 'fm-bars');
        for (const r of rows) {
          const row = bmMake(list, 'div', 'fm-bar-row');
          const lab = bmMake(row, 'div', 'fm-bar-lab');
          bmMake(lab, 'span', 'fm-bar-name', r.label);
          if (r.detail) bmMake(lab, 'span', 'fm-bar-detail', r.detail);
          const track = bmMake(row, 'div', 'fm-bar-track');
          bmMake(track, 'span', 'fm-bar-zero');
          const bar = bmMake(track, 'span', `fm-bar ${r.v < 0 ? 'fm-bar-earlier' : 'fm-bar-later'}`);
          const wpc = Math.min(50, Math.abs(r.v) / scale * 50);
          bar.style.width = `${wpc}%`;
          bar.style.left = r.v < 0 ? `${50 - wpc}%` : '50%';
          bmMake(row, 'span', 'fm-bar-val', `${r.v < 0 ? '−' : '+'}${Math.abs(r.v).toFixed(Math.abs(r.v) < 0.1 ? 2 : 1)} y`);
        }
        const axis = bmMake(list, 'div', 'fm-bar-row fm-bar-axis');
        bmMake(axis, 'div', 'fm-bar-lab');
        const ta = bmMake(axis, 'div', 'fm-bar-track fm-bar-ends');
        bmMake(ta, 'span', null, 'earlier');
        bmMake(ta, 'span', null, 'later');
        bmMake(axis, 'span', 'fm-bar-val');
      };
      if (moves.length) bars(moves);
      const tot = bmMake(why, 'p', 'fm-why-total');
      tot.append(`${pop.median.toFixed(1)} ${d0 < 0 ? '−' : '+'} ${Math.abs(d0).toFixed(1)} years = `);
      bmMake(tot, 'b', null, est.median.toFixed(1));
      tot.append(`; before 45: ${fmPct(pop.b45)} → `);
      bmMake(tot, 'b', null, fmPct(est.b45));
      tot.append(`; before 40: ${fmPct(pop.b40)} → `);
      bmMake(tot, 'b', null, fmPct(est.b40));
      if (m) {
        bmMake(why, 'h5', 'fm-why-sub', 'The genes behind the menopause score');
        bmMake(why, 'p', 'ih-sub fm-csub', `${who}'s file reads ${m.read} of the ${m.leads} variants ${m.study} linked to age at menopause. Each moves it by a fraction of a year, and every woman carries a mix that pushes both ways. Added up, ${who}'s copies come to ${Math.abs(m.years).toFixed(1)} years ${m.years < 0 ? 'earlier' : 'later'} than the average European. Together these variants explain ${(m.r2 * 100).toFixed(1)}% of the differences between women, so the DNA moves the estimate by months, not years: most of what decides the age isn't in them. The ones that move ${who} most:`);
        bars(genes.map((v) => ({ label: `${v.gene ? v.gene.split(',')[0] : '–'} · ${v.rsid}`, detail: `${v.copies} of 2 copies of ${v.allele} (${v.per_copy > 0 ? '+' : '−'}${Math.abs(v.per_copy).toFixed(2)} y per copy; Europeans carry ${(2 * v.freq).toFixed(1)} on average)`, v: v.years })));
      }

      const popMid = fmPool(P, pop.median), meMid = fmPool(P, est.median);
      fmChart(out, {
        title: 'Egg reserve', range: [20, 55], height: 210, age: 35,
        sub: `Eggs left in one ovary. Menopause comes when about ${P.threshold.toLocaleString('en')} remain, so a later menopause means more eggs at every age. The band covers 8 in 10 of ${who}'s estimate.`,
        y: { kind: 'log', bottom: 2, top: 6, ticks: [100, 1000, 10000, 100000, 1000000], fmt: (v) => v >= 1e6 ? '1M' : v >= 1000 ? `${v / 1000}k` : String(v) },
        bands: [{ lo: fmPool(P, est.p10), hi: fmPool(P, est.p90), cls: 'fm-band-me' }],
        rules: [{ v: P.threshold, label: `about ${P.threshold.toLocaleString('en')} left: menopause` }],
        series: [{ at: popMid, cls: 'fm-line-pop' }, { at: meMid, cls: 'fm-line-me' }],
        read: (p, t) => { bmMake(p, 'b', null, `At ${t}: `); p.append(`about ${fmN(meMid(t))} eggs for ${who}, ${fmN(popMid(t))} for women in the study (${Math.round(100 * meMid(t) / popMid(t))}%).`); },
      });

      // 2. The chance of a baby, by the age trying starts: within one year and within four
      const C = parts.conception;
      if (C) {
        const ch = fmChanceOf(C), stPop = fmSterile(C), stMe = fmSterile(C, pop.cdf, est.cdf);
        const fs = fmFecSmoking(C, answers), ratio = fs ? fs.ratio : 1;
        const starts = []; for (let a = 30; a <= 45; a += 0.5) starts.push(a);
        const tab = (st, m, r = 1) => { const v = starts.map((a) => ch(a, m, st, r)); return (t) => fmLin(starts.map((a, i) => [a, v[i]]), t); };
        const p1 = tab(stPop, 12), m1 = tab(stMe, 12, ratio), p4 = tab(stPop, 48), m4 = tab(stMe, 48, ratio);
        const big = bmMake(out, 'p', 'fm-big fm-mid');
        big.append(`Starting to try at 38, ${who}'s estimated chance of a baby within a year: `);
        bmMake(big, 'b', null, fmPct(m1(38)));
        big.append('; within four years: ');
        bmMake(big, 'b', null, fmPct(m4(38)));
        big.append(` (women in the studies ${fmPct(p1(38))} and ${fmPct(p4(38))}).`);
        // what moves it: the menopause estimate (the end of fertility) and smoking's monthly chance, each on its own
        const why2 = bmMake(out, 'p', 'ih-sub fm-csub');
        const e1 = tab(stMe, 12)(38), e4 = tab(stMe, 48)(38);
        why2.append(`At 38, within a year and within four years: the menopause estimate (fertility ends about ten years before menopause) moves it ${fmPct(p1(38))} → ${fmPct(e1)} and ${fmPct(p4(38))} → ${fmPct(e4)}`);
        if (fs) why2.append(`; smoking's effect on the monthly chance, ${fs.label}, moves it on to ${fmPct(m1(38))} and ${fmPct(m4(38))}. Smoking also brings the end of fertility earlier, through the menopause estimate above.`);
        else why2.append('.');
        fmChart(out, {
          title: 'Chance of a baby, by the age you start trying', range: [30, 45], highlight: [35, 45], height: 240, age: 38,
          sub: 'A pregnancy that ends in a live birth, within one year (lower pair of lines) and within four years (upper pair) of starting to try.',
          y: { kind: 'pct', ticks: [0, 0.25, 0.5, 0.75, 1], fmt: (v) => `${v * 100}%` },
          bands: [{ lo: m1, hi: p1, cls: 'fm-gap' }, { lo: m4, hi: p4, cls: 'fm-gap' }],
          series: [{ at: p1, cls: 'fm-line-pop' }, { at: m1, cls: 'fm-line-me' }, { at: p4, cls: 'fm-line-pop' }, { at: m4, cls: 'fm-line-me' }],
          read: (p, t) => {
            bmMake(p, 'b', null, `Starting at ${t}: `);
            p.append(`within a year ${who} ${fmPct(m1(t))} (women in the studies ${fmPct(p1(t))}); within four years ${fmPct(m4(t))} (${fmPct(p4(t))}).`);
          },
        });
        const tbl = bmMake(out, 'table', 'gx-table fm-ages');
        const ages = [35, 37, 39, 41, 43, 45];
        const hr = bmMake(bmMake(tbl, 'thead'), 'tr');
        bmMake(hr, 'th', null, 'Starting to try at');
        for (const a of ages) bmMake(hr, 'th', 'ih-mono', String(a));
        const tb = bmMake(tbl, 'tbody');
        const rowOf = (label, fn, cls) => { const tr = bmMake(tb, 'tr', cls); bmMake(tr, 'td', null, label); for (const a of ages) bmMake(tr, 'td', 'ih-mono', fmPct(fn(a))); };
        rowOf(`${who}, within a year`, m1, 'fm-row-me');
        rowOf('Women in the studies, within a year', p1);
        rowOf(`${who}, within four years`, m4, 'fm-row-me');
        rowOf('Women in the studies, within four years', p4);
      }

      // The key, once
      const key = bmMake(out, 'div', 'fm-key');
      bmMake(key, 'span', 'fm-key-me', `${who}'s estimate`);
      bmMake(key, 'span', 'fm-key-pop', 'Women in the studies');
      bmMake(key, 'span', 'fm-key-gap', 'The difference');

    };
    redraw();

    // Sources, then the formulas
    const src = bmMake(el, 'details', 'fe-quote fm-sources');
    bmMake(src, 'summary', null, 'What the studies say');
    for (const id of ['targets', 'conception', 'decline', 'conception_smoking', 'fertility_end', 'pool', 'population', 'smoking', 'bmi', 'menarche', 'parity']) {
      const r = parts.rows[id] || (parts.factors[id] && parts.factors[id].row);
      if (!r) continue;
      bmMake(src, 'p', null, r.sentence).setAttribute('data-i18n-skip', '');
      if (r.recovery) bmMake(src, 'p', null, r.recovery).setAttribute('data-i18n-skip', '');
      feSource(src, r.study, r.pmid);
    }
    const tech = bmMake(el, 'details', 'fe-quote fm-tech');
    bmMake(tech, 'summary', null, 'How the estimate is made');
    const P = parts.pool;
    for (const t of [
      "The chance of a baby (the model Habbema 2015 uses, built by Leridon): each month a couple conceives with its own chance, on average 23% before 30, falling with age by the ratios Steiner & Jukic 2016 measured; a pregnancy ends in a live birth unless lost (the model's loss rates by age), and once a woman is permanently sterile (the model's rates by age) she no longer conceives. Couples differ: their monthly chances follow a Beta distribution whose spread is the one number fitted, to Leridon 2004's chances of a live birth within one and four years from 30, 35 and 40; the model then matches all six within about 2 points.",
      "Her own chance: te Velde 2002 found the end of fertility as variable as menopause and about ten years before it, read here as keeping the same rank: the share of her who is sterile at age t is her chance of menopause by the age at which the same share of the menopause study's women had reached it. Everything else in the model stays as for women in the studies.",
      "Smoking's own effect on conceiving (Wesselink 2019, 5,473 women trying for a child): a fecundability ratio, from a proportional probabilities model, multiplies every couple's monthly chance in every month of trying: current regular smokers, or the study's row for 10 or more cigarettes a day for 10 years or more when both boxes reach it; former smokers their own ratio. The ratios are against never smokers, and the model's women include smokers, so the change from them is slightly overstated. Smoking also acts through the menopause estimate (the end of fertility). Its effect on pregnancy loss is not included.",
      `Egg pool (Wallace & Kelsey 2010, 325 ovaries from eight studies): log10(eggs) = a/4 · [1 + erf((age − b + c/2)/(d√2))] · [1 − erf((age − b − c/2)/(e√2))], with a ${P.a}, b ${P.b}, c ${P.c}, d ${P.d}, e ${P.e}. Menopause is when about ${P.threshold.toLocaleString('en')} remain. Following the paper's hypothesis, a woman's curve keeps this shape and has the height that puts ${P.threshold.toLocaleString('en')} at her age at menopause.`,
      'Ages at natural menopause (Mishra 2017, 51,450 women in nine studies): a smooth curve through the study\'s own totals, the share with menopause by each band edge exactly the study\'s; below 40 two points from the premature group (its mean and two SDs below), above 54 two from an exponential tail whose mean gives the study\'s overall mean; between them a monotone cubic on the log-odds. Ages were reported in whole years, so half a year is added.',
      'The menopause score: a Gaussian copula. Each age has a liability L = Φ⁻¹(share of women with menopause by then); given the score\'s z, L follows N(r·z, 1 − r²), where r² is the share of differences the read lead variants explain (the sum of χ²/N over them, from the study\'s p-values and size).',
      'Each answer: the study\'s relative risk ratios for each of its own age bands (each band against 50–51), divided by the mix of all answers among that study\'s women, so that an unanswered box leaves the population as it is. Smoking and BMI: Zhu 2018 (InterLACE); age at first period and children: Mishra 2017. The ratios come from models that adjust for the other factors, and are combined here as if they act independently.',
      'Smoking uses one row of the study\'s table: smoking now, by cigarettes a day; used to smoke, by the years between quitting and the estimated menopause (1–5, 6–10, 11–15; more than 15 as never smoking, as the study found for more than 10), or by cigarettes a day when the age at quitting isn\'t given. Duration is not used: for current smokers the study counts the years up to menopause, so a later menopause means more years by definition.',
      'Age at first period from DNA, when not given: the chance it came at 11 or younger, Φ((Φ⁻¹(share) − r·z)/√(1 − r²)), with r² the menarche score\'s R² in its own evaluation; the two answers\' ratios mixed by that chance.',
      'The lines are drawn smoothed with a Gaussian of 0.9 years, so the steps of the answers\' age bands don\'t show; the numbers are read from the unsmoothed estimate.',
    ]) bmMake(tech, 'p', null, t);
  });
