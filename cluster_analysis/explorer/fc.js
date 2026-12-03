  // Cycle and period pain (cluster_analysis/fertility/cycle.py): the chance of severe period pain in a year, from the
  // women of Ju 2015, moved by the DNA (the period pain study's variant near NGF, the endometriosis score, the first
  // period score) and by the shared answers (fb.js). Every number comes from fer_cycle (public) and fer_cycle_person.
  const fcLogit = (p) => Math.log(p / (1 - p));
  const fcExpit = (x) => 1 / (1 + Math.exp(-x));
  // A shift on the liability scale (the Gaussian copula the menopause score uses): rz the shift in SDs, r2 its share
  const fcShift = (p, rz, r2) => fmPhi((fmQnorm(p) + rz) / Math.sqrt(1 - r2));
  // A study's categories: [{share, pain}]; the share with pain among all its women in them
  const fcMix = (cats) => { let s = 0, w = 0; for (const c of Object.values(cats)) { s += c.share * c.pain; w += c.share; } return s / w; };
  // The odds of pain in a category against the study's women as a whole (an unanswered box changes nothing)
  const fcOR = (cats, p) => Math.exp(fcLogit(p) - fcLogit(fcMix(cats)));
  // BMI from the study's adjusted odds ratios (each against normal weight): the normal weight's share with pain that
  // makes the mix the study's, then each category's share from its ratio
  const fcAdjusted = (cats) => {
    const target = fcMix(cats), ks = Object.keys(cats);
    let lo = -8, hi = 8;
    for (let i = 0; i < 60; i++) {
      const m = (lo + hi) / 2;
      const v = ks.reduce((s, k) => s + cats[k].share * fcExpit(m + Math.log(cats[k].or_adjusted || 1)), 0) / ks.reduce((s, k) => s + cats[k].share, 0);
      if (v < target) lo = m; else hi = m;
    }
    return Object.fromEntries(ks.map((k) => [k, fcExpit((lo + hi) / 2 + Math.log(cats[k].or_adjusted || 1))]));
  };
  const FC_AGES = [['22–23', 22, 24], ['24–25', 24, 26], ['26–27', 26, 28]];
  // The shared answers in Ju 2015's categories
  const fcMap = (a, F) => {
    const out = {};
    if (a.smoking === 'never' || a.smoking === 'former') out.smoking = a.smoking;
    else if (a.smoking === 'current') out.smoking = a.perday ? `current_${a.perday}` : 'current';
    if (a.children != null) out.parity = a.children >= 2 ? '2' : String(Math.round(a.children));
    if (a.menarche != null) out.menarche = a.menarche <= 11 ? 'early' : a.menarche >= 15 ? 'late' : 'mid';
    if (a.pill) out.pill = a.pill;
    if (a.endo) out.endometriosis = a.endo === 'yes' ? 'yes' : 'no';
    if (a.bmi != null && F.bmi) out.bmi = fbIn(a.bmi, Object.entries(F.bmi).map(([k, c]) => [k, ...c.range]));
    if (a.age != null) out.age = fbIn(a.age, FC_AGES);
    return out;
  };
  const FC_LABEL = {
    smoking: { never: 'Never smoked', former: 'Used to smoke', current: 'Smokes now', current_1: 'Smokes 1–9 a day', current_10: 'Smokes 10–19 a day', current_20: 'Smokes 20 or more a day' },
    parity: { 0: 'No children', 1: 'One child', 2: 'Two or more children' },
    menarche: { early: 'First period at 11 or younger', mid: 'First period at 12 to 14', late: 'First period at 15 or older' },
    pill: { yes: 'Uses the pill', no: 'Doesn\'t use the pill' },
    endometriosis: { yes: 'Diagnosed with endometriosis', no: 'Not diagnosed with endometriosis' },
    bmi: { under: 'BMI under 18.5', normal: 'BMI 18.5 to 25', over: 'BMI 25 to 30', obese: 'BMI 30 or more' },
  };
  const FC_FACTOR = { smoking: 'Smoking', parity: 'Children born', menarche: 'Age at first period', pill: 'The pill', endometriosis: 'Endometriosis', bmi: 'BMI' };

  const fcParts = (rows) => {
    const by = Object.fromEntries(rows.map((r) => [r.id, r]));
    return { pain: by.pain && feJ(by.pain.data, null), variant: by.variant && feJ(by.variant.data, null), rows: by };
  };

  // The estimate, step by step: [{id, group: 'pop' | 'dna' | 'answer', label, detail, p}]
  const fcEstimate = (parts, me, menarcheDna, answers) => {
    const P = parts.pain, F = P.factors, a = fcMap(answers, F);
    let p = P.overall;
    const steps = [{ id: 'pop', group: 'pop', label: `Women aged 22–27 in the study`, p }];
    const odds = (or) => { p = fcExpit(fcLogit(p) + Math.log(or)); };
    if (a.age) {
      odds(fcOR(P.ages, P.ages[a.age].pain));
      steps.push({ id: 'age', group: 'answer', label: `Aged ${a.age}`, detail: `${Math.round(P.ages[a.age].pain * 100)}% of the study's women aged ${a.age}`, p });
    }
    // DNA: the variant near NGF, on the study's 0–3 pain scale in its standard deviations
    const v = me.period_pain, V = parts.variant;
    if (v && V) {
      const vs = feJ(v.variants, []);
      const rz = vs.reduce((s, x) => s + x.beta * (x.copies - 2 * x.freq), 0) / V.sd;
      p = fcShift(p, rz, v.r2);
      const x = vs[0];
      steps.push({ id: 'ngf', group: 'dna', label: `Variant near NGF (${v.study})`, p,
        detail: vs.length === 1 ? `${x.copies} of 2 copies of ${x.allele} (${x.rsid}); Europeans carry ${(2 * x.freq).toFixed(1)} on average` : `${vs.length} variants` });
    }
    // DNA or answer: endometriosis
    const E = F.endometriosis;
    if (E && a.endometriosis) {
      odds(fcOR(E, E[a.endometriosis].pain));
      steps.push({ id: 'endo', group: 'answer', label: FC_LABEL.endometriosis[a.endometriosis], detail: `${Math.round(E[a.endometriosis].pain * 100)}% of the study's women ${a.endometriosis === 'yes' ? 'with' : 'without'} it had severe pain`, p });
    } else if (E && me.endometriosis) {
      const m = me.endometriosis, K = E.yes.share;
      const pE = fcShift(K, Math.sqrt(m.r2) * m.z, m.r2);
      const mine = pE * E.yes.pain + (1 - pE) * E.no.pain, theirs = K * E.yes.pain + (1 - K) * E.no.pain;
      odds(Math.exp(fcLogit(mine) - fcLogit(theirs)));
      steps.push({ id: 'endo', group: 'dna', label: 'Endometriosis score (DNA)', p, pE, K,
        detail: `a ${fmPct(pE)} chance of endometriosis by these ages, against ${fmPct(K)} of the study's women` });
    }
    // DNA or answer: first period
    const M = F.menarche;
    if (M && a.menarche) {
      odds(fcOR(M, M[a.menarche].pain));
      steps.push({ id: 'menarche', group: 'answer', label: FC_LABEL.menarche[a.menarche], detail: `${Math.round(M[a.menarche].pain * 100)}% of the study's women`, p });
    } else if (M && menarcheDna) {
      const share = M.early.share, r2 = menarcheDna.r2;
      const pe = fmPhi((fmQnorm(share) - Math.sqrt(r2) * menarcheDna.z) / Math.sqrt(1 - r2));
      const rest = (M.mid.share * M.mid.pain + M.late.share * M.late.pain) / (M.mid.share + M.late.share);
      const mine = pe * M.early.pain + (1 - pe) * rest, theirs = share * M.early.pain + (1 - share) * rest;
      odds(Math.exp(fcLogit(mine) - fcLogit(theirs)));
      steps.push({ id: 'menarche', group: 'dna', label: 'First period score (DNA)', p, detail: `a ${Math.round(pe * 100)}% chance it came at 11 or younger, against ${Math.round(share * 100)}% of the study's women` });
    }
    // The other answers
    for (const id of ['smoking', 'parity', 'pill', 'bmi']) {
      const cats = F[id], k = a[id];
      if (!cats || !k) continue;
      let pc;
      if (id === 'bmi') pc = fcAdjusted(cats)[k];
      else if (k === 'current') { const cs = Object.keys(cats).filter((c) => c.startsWith('current_')); pc = cs.reduce((s, c) => s + cats[c].share * cats[c].pain, 0) / cs.reduce((s, c) => s + cats[c].share, 0); }
      else pc = cats[k].pain;
      odds(fcOR(cats, pc));
      steps.push({ id, group: 'answer', label: FC_LABEL[id][k], p,
        detail: id === 'bmi' ? `odds ratio ${cats[k].or_adjusted} against normal weight, adjusted for the other factors` : `${Math.round(pc * 100)}% of the study's women` });
    }
    return steps;
  };

  // 100 women as dots: those with severe pain filled
  const fcDots = (parent, p, label) => {
    const box = bmMake(parent, 'div', 'fc-dots');
    const svg = feSvg(box, 'svg', { viewBox: '0 0 200 200', class: 'fc-dots-svg', role: 'img', 'aria-label': label });
    const n = Math.round(p * 100);
    for (let i = 0; i < 100; i++) feSvg(svg, 'circle', { cx: 10 + (i % 10) * 20, cy: 10 + Math.floor(i / 10) * 20, r: 7, class: i < n ? 'fc-dot-on' : 'fc-dot-off' });
    bmMake(box, 'span', 'fc-dots-label', label);
    return box;
  };

  // One small chart per factor: the share with pain in each of the study's categories, the person's marked
  const fcFactor = (parent, title, cats, mine, labels) => {
    const box = bmMake(parent, 'div', 'fc-factor');
    bmMake(box, 'h5', 'fc-factor-title', title);
    const max = Math.max(...Object.values(cats).map((c) => c.pain));
    for (const [k, c] of Object.entries(cats)) {
      const row = bmMake(box, 'div', 'fc-frow' + (mine && (k === mine || (mine === 'current' && k.startsWith('current_'))) ? ' fc-frow-me' : ''));
      bmMake(row, 'span', 'fc-flab', labels[k] || c.label);
      const tr = bmMake(row, 'span', 'fc-ftrack');
      bmMake(tr, 'span', 'fc-fbar').style.width = `${(c.pain / max) * 100}%`;
      bmMake(row, 'span', 'fc-fval', `${Math.round(c.pain * 100)}%`);
      bmMake(row, 'span', 'fc-fshare', `${Math.round(c.share * 100)}% of women`);
    }
    return box;
  };

  dash.draw('fe-cycle', (el) => {
    el.replaceChildren();
    const who = gx.who();
    if (feSex(who) !== 'female') { el.closest('.gx-card').hidden = true; return; }
    el.closest('.gx-card').hidden = false;
    const rs = gx.rows('fer_cycle', 'fer_cycle_person', 'fer_meno_person');
    if (!rs) return;
    const [rows, mine, meno] = rs;
    el.id = 'fe-cycle-card';
    bmMake(el, 'h3', 'gx-h3', 'Period pain and the cycle');
    if (!rows.length) { gx.emptyLine(el); return; }
    const parts = fcParts(rows);
    if (!parts.pain) { gx.emptyLine(el); return; }
    const me = Object.fromEntries(mine.map((r) => [r.trait, r]));
    const md = (meno || []).find((r) => r.trait === 'menarche');
    const answers = fbAnswers(who);
    const steps = fcEstimate(parts, me, md, answers);
    const pop = steps[0], est = steps[steps.length - 1];
    const P = parts.pain;
    bmMake(el, 'p', 'ih-sub', `How likely ${who} is to have severe period pain, from ${P.n.toLocaleString('en')} women in their twenties who were asked about it, moved by ${who}'s DNA and the answers above. Then what else the DNA says about the cycle.`);

    // The estimate
    const head = bmMake(el, 'div', 'fm-estimate fc-estimate');
    const num = bmMake(head, 'div', 'fm-est-num');
    bmMake(num, 'span', 'fm-est-label', `${who}'s chance of severe period pain in a year`);
    bmMake(num, 'span', 'fm-est-big', fmPct(est.p));
    bmMake(num, 'span', 'fm-est-range', '"sometimes" or "often", as the study asked');
    const cmp = bmMake(head, 'div', 'fm-est-cmp');
    const r = est.p / pop.p;
    bmMake(cmp, 'p', null, `Women aged 22–27 in the study: ${fmPct(pop.p)}. ${who}: ${r >= 1.1 ? `${r.toFixed(1)} times as likely` : r <= 0.9 ? `${(1 / r).toFixed(1)} times less likely` : 'about as likely'}.`);
    const dnaSteps = steps.filter((s) => s.group === 'dna'), ansSteps = steps.filter((s) => s.group === 'answer');
    const sumOf = (list) => list.reduce((s, st) => s + (st.p - steps[steps.indexOf(st) - 1].p), 0);
    const pts = (v) => `${v >= 0 ? '+' : '−'}${Math.abs(v * 100).toFixed(1)} points`;
    bmMake(cmp, 'p', null, ansSteps.length ? `Of the change, the DNA accounts for ${pts(sumOf(dnaSteps))} and the answers for ${pts(sumOf(ansSteps))}.`
      : `So far only the DNA moves it (${pts(sumOf(dnaSteps))}); the answers above add the rest.`);
    const dots = bmMake(head, 'div', 'fc-dots-pair');
    fcDots(dots, pop.p, `${Math.round(pop.p * 100)} in 100 women in the study`);
    fcDots(dots, est.p, `${Math.round(est.p * 100)} in 100 women like ${who}`);

    // Why: each step, in percentage points, DNA and answers apart
    const why = bmMake(el, 'div', 'fm-why');
    bmMake(why, 'h4', 'fm-ctitle', `Why ${fmPct(est.p)}`);
    bmMake(why, 'p', 'ih-sub fm-csub', `${fmPct(pop.p)} of the study's women had severe period pain. Each step moves ${who}'s chance from there, in percentage points. Unanswered boxes leave the study's women as they were; where the DNA can stand in for an answer (endometriosis, first period), it does until the box is filled.`);
    const moves = steps.slice(1).map((st, k) => ({ ...st, v: st.p - steps[k].p }));
    const scale = Math.max(0.02, ...moves.map((x) => Math.abs(x.v)));
    const bars = (list, title) => {
      if (!list.length) return;
      bmMake(why, 'h5', 'fm-why-sub', title);
      const box = bmMake(why, 'div', 'fm-bars');
      for (const x of list) {
        const row = bmMake(box, 'div', 'fm-bar-row');
        const lab = bmMake(row, 'div', 'fm-bar-lab');
        bmMake(lab, 'span', 'fm-bar-name', x.label);
        if (x.detail) bmMake(lab, 'span', 'fm-bar-detail', x.detail);
        const track = bmMake(row, 'div', 'fm-bar-track');
        bmMake(track, 'span', 'fm-bar-zero');
        const bar = bmMake(track, 'span', `fm-bar ${x.v > 0 ? 'fm-bar-earlier' : 'fm-bar-later'}`);
        const w = Math.min(50, Math.abs(x.v) / scale * 50);
        bar.style.width = `${w}%`; bar.style.left = x.v > 0 ? '50%' : `${50 - w}%`;
        bmMake(row, 'span', 'fm-bar-val', `${x.v < 0 ? '−' : '+'}${Math.abs(x.v * 100).toFixed(Math.abs(x.v) < 0.01 ? 2 : 1)} pt`);
      }
      const axis = bmMake(box, 'div', 'fm-bar-row fm-bar-axis');
      bmMake(axis, 'div', 'fm-bar-lab');
      const ta = bmMake(axis, 'div', 'fm-bar-track fm-bar-ends');
      bmMake(ta, 'span', null, 'less likely');
      bmMake(ta, 'span', null, 'more likely');
      bmMake(axis, 'span', 'fm-bar-val');
    };
    bars(moves.filter((x) => x.group === 'dna'), 'From the DNA');
    bars(moves.filter((x) => x.group === 'answer'), 'From the answers');
    if (!ansSteps.length) bmMake(why, 'p', 'ih-sub', 'No answers given yet: fill in the boxes above to add smoking, children, the pill, BMI and the rest.');
    const tot = bmMake(why, 'p', 'fm-why-total');
    tot.append(`${fmPct(pop.p)} ${est.p < pop.p ? '−' : '+'} ${Math.abs((est.p - pop.p) * 100).toFixed(1)} points = `);
    bmMake(tot, 'b', null, fmPct(est.p));
    if (answers.age != null && !fbIn(answers.age, FC_AGES)) { const n = bmMake(why, 'p', 'ih-sub', `The study's women were 22 to 27, so ${who}'s age (${answers.age}) isn't used: the estimate is for the twenties. ${parts.rows.review ? `${parts.rows.review.study}: "${parts.rows.review.sentence}"` : ''}`); n.setAttribute('data-i18n-skip', ''); }

    // What the study found, factor by factor
    const found = bmMake(el, 'div', 'fc-found');
    bmMake(found, 'h4', 'fm-ctitle', 'What the study found');
    bmMake(found, 'p', 'ih-sub fm-csub', `The share of the study's women with severe period pain in each group, and how many of the women were in it. ${who}'s group is marked. These are the raw shares; women in one group differ in other ways too, which the estimate treats as if each factor acted on its own (the study adjusted only BMI for the others).`);
    const grid = bmMake(found, 'div', 'fc-fgrid');
    const a = fcMap(answers, P.factors);
    fcFactor(grid, 'Age', P.ages, a.age, {});
    for (const id of ['endometriosis', 'smoking', 'pill', 'parity', 'menarche', 'bmi']) if (P.factors[id]) fcFactor(grid, FC_FACTOR[id], P.factors[id], a[id], FC_LABEL[id]);

    // The genes
    const genes = bmMake(el, 'div', 'fc-genes');
    bmMake(genes, 'h4', 'fm-ctitle', 'What the DNA says about period pain');
    const V = parts.variant, v = me.period_pain;
    if (V && v) {
      const vs = feJ(v.variants, []);
      const g = bmMake(genes, 'div', 'fc-gene');
      bmMake(g, 'h5', null, `Directly: the variant near NGF (${v.study})`);
      for (const x of vs) bmMake(g, 'p', 'fc-gene-line', `${who} has ${x.copies} of 2 copies of ${x.allele} at ${x.rsid} (near ${x.gene}). Europeans carry ${(2 * x.freq).toFixed(1)} on average.`);
      bmMake(g, 'p', 'ih-sub', `${parts.rows.variant.sentence} The study's ${V.n.toLocaleString('en')} women rated their pain from none (${V.counts.no.toLocaleString('en')}) through little (${V.counts.little.toLocaleString('en')}) and moderate (${V.counts.moderate.toLocaleString('en')}) to extreme (${V.counts.extreme.toLocaleString('en')}); on that scale 0.1 points is ${(0.1 / V.sd).toFixed(2)} of a standard deviation per copy. It is the only variant found so far, and explains ${(v.r2 * 100).toFixed(2)}% of the differences in pain between women.`).setAttribute('data-i18n-skip', '');
    }
    if (V && !v) {
      const g = bmMake(genes, 'div', 'fc-gene');
      bmMake(g, 'h5', null, `Directly: the variant near NGF (${parts.rows.variant.study})`);
      bmMake(g, 'p', 'ih-sub', `The one variant found so far for how severe period pain is isn't read in ${who}'s file (neither measured by the chip nor filled in from the reference panel), so it doesn't move the estimate. ${parts.rows.variant.sentence}`).setAttribute('data-i18n-skip', '');
    }
    const endo = steps.find((s) => s.id === 'endo' && s.group === 'dna');
    const me_e = me.endometriosis;
    if (me_e) {
      const g = bmMake(genes, 'div', 'fc-gene');
      bmMake(g, 'h5', null, 'Through endometriosis');
      const [band, side] = bmBandOf(me_e.percentile);
      const line = bmMake(g, 'p', 'fc-gene-line');
      bmMake(line, 'b', null, `${band} · ${side > 0 ? 'higher' : 'lower'} risk`);
      line.append(` on the endometriosis score (${me_e.study}).`);
      const E = P.factors.endometriosis;
      bmMake(g, 'p', 'ih-sub', `Endometriosis is the strongest single link in the study: ${Math.round(E.yes.pain * 100)}% of women with it had severe period pain, against ${Math.round(E.no.pain * 100)}% without. ` +
        (endo ? `${who}'s score puts her chance of endometriosis by these ages at ${fmPct(endo.pE)}, against ${fmPct(endo.K)} of the study's women. ` : `With endometriosis answered above, the score isn't used. `) +
        `The score explains ${(me_e.r2 * 100).toFixed(1)}% of the differences in endometriosis between women, so it moves the chance only a little.`);
      bmMake(g, 'p', 'ih-sub', parts.rows.variant ? parts.rows.variant.recovery : '').setAttribute('data-i18n-skip', '');
    }
    if (md) {
      const g = bmMake(genes, 'div', 'fc-gene');
      bmMake(g, 'h5', null, 'Through the first period');
      const [band, side] = bmBandOf(fmPhi(md.z) * 100);
      const line = bmMake(g, 'p', 'fc-gene-line');
      bmMake(line, 'b', null, `${band} · ${side > 0 ? 'later' : 'earlier'} first period`);
      line.append(` on the first period score (${md.study}).`);
      const M = P.factors.menarche;
      bmMake(g, 'p', 'ih-sub', `A first period at 11 or younger went with more period pain in the study (${Math.round(M.early.pain * 100)}% against ${Math.round(M.mid.pain * 100)}% at 12 to 14). ${answers.menarche != null ? `${who}'s answer (${answers.menarche}) is used instead of the score.` : `Until the age is given above, the score stands in for it.`}`);
    }

    // The rest of the cycle from the DNA: the scores of the cycle's traits
    const sc = (feScores() || []).filter((s) => ['cycle', 'timing'].includes(s.m.track) && s.t.id !== 'period_pain' || ['fibroids', 'pcos'].includes(s.t.id));
    if (sc.length) {
      const rest = bmMake(el, 'div', 'fc-rest');
      bmMake(rest, 'h4', 'fm-ctitle', 'The rest of the cycle in the DNA');
      bmMake(rest, 'p', 'ih-sub fm-csub', `Where ${who}'s scores sit among Europeans for the other traits of the cycle. Each is explained in full under "Scores by track" below.`);
      const list = bmMake(rest, 'div', 'fc-rest-list');
      for (const s of sc) {
        const [band, side] = bmBandOf(s.mk.score.percentile);
        const item = bmMake(list, 'div', 'fc-rest-item');
        bmMake(item, 'span', 'fc-rest-name', s.m.name);
        bmMake(item, 'span', 'fc-rest-band', `${band} · ${side > 0 ? s.m.more : s.m.less}`);
        const gi = s.sel.impact && s.sel.impact.pct;
        if (gi != null && typeof ihImpactLevel === 'function') bmMake(item, 'span', 'fc-rest-impact', `${ihImpactLevel(gi)[0]} (${gi < 0.1 ? '<0.1' : Math.round(gi * 10) / 10}%)`);
      }
    }

    // Sources, then the formulas
    const src = bmMake(el, 'details', 'fe-quote fm-sources');
    bmMake(src, 'summary', null, 'What the studies say');
    for (const id of ['pain', 'variant', 'review']) {
      const row = parts.rows[id];
      if (!row) continue;
      bmMake(src, 'p', null, row.sentence).setAttribute('data-i18n-skip', '');
      if (row.adjusted) bmMake(src, 'p', null, row.adjusted).setAttribute('data-i18n-skip', '');
      if (row.recovery) bmMake(src, 'p', null, row.recovery).setAttribute('data-i18n-skip', '');
      feSource(src, row.study, row.pmid);
    }
    const tech = bmMake(el, 'details', 'fe-quote fm-tech');
    bmMake(tech, 'summary', null, 'How the estimate is made');
    for (const t of [
      `The start: the share of Ju 2015's ${P.n.toLocaleString('en')} women (the Australian Longitudinal Study on Women's Health, aged 22 to 27) who answered "sometimes" or "often" to severe period pain in the last 12 months: ${fmPct(P.overall)}.`,
      'Each answer: the share with pain in the woman\'s group, as odds against the share among all the study\'s women (so an unanswered box changes nothing), multiplied in as if the factors acted independently. BMI uses the study\'s odds ratios adjusted for the other factors (Table 3), turned into shares that keep the study\'s overall mix; the other factors use the raw shares of Table 1. Smoking now without the cigarettes a day uses the three smoking groups together.',
      'The variant near NGF: Jones 2016 gives 0.1 points per copy on a 0–3 pain scale; the scale\'s standard deviation comes from how many of its women gave each level. The person\'s copies against the European average, times 0.1, divided by that SD, shift the liability L = Φ⁻¹(share with pain): share = Φ((L + shift)/√(1 − r²)), with r² the variant\'s χ²/N in the study.',
      'Endometriosis from DNA, when not answered: the chance of endometriosis by the study\'s ages, Φ((Φ⁻¹(K) + r·z)/√(1 − r²)), with K the share of the study\'s women with it and r² the score\'s own share in its evaluation; the shares with pain of women with and without it, mixed by that chance, against the same mix at K.',
      'First period from DNA, when not answered: the chance it came at 11 or younger from the first period score, as on the menopause card, with the shares with pain of the study\'s groups mixed by it.',
    ]) bmMake(tech, 'p', null, t);
  });
