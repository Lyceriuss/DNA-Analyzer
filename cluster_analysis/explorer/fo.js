  // The Fertility tab at a glance: one tile per estimate (period pain, the chance of a baby, menopause), computed as on
  // its own card from the same datasets and the shared answers, then one per condition and trait of the cycle the DNA
  // alone places. A tile leads down to its card.
  dash.draw('fe-overview', (el) => {
    el.replaceChildren();
    const who = gx.who();
    if (feSex(who) !== 'female') { el.closest('.gx-card').hidden = true; return; }
    el.closest('.gx-card').hidden = false;
    const rs = gx.rows('fer_cycle', 'fer_cycle_person', 'fer_meno', 'fer_meno_person');
    if (!rs) return;
    const [cr, cm, mr, mm] = rs;
    const a = fbAnswers(who);
    bmMake(el, 'h3', 'gx-h3', `${who} at a glance`);
    bmMake(el, 'p', 'ih-sub', `The estimates combine the studies' women with ${who}'s DNA and the answers below; the scores place ${who}'s DNA alone among Europeans. Each leads to its section further down, where every step is explained.`);
    const go = (id) => { const x = document.getElementById(id); if (x) x.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    const section = (title) => { bmMake(el, 'h4', 'fo-head', title); return bmMake(el, 'div', 'fo-grid'); };
    const tile = (grid, label, big, sub, target, cls) => {
      const t = bmMake(grid, 'button', 'fo-tile' + (cls ? ' ' + cls : ''));
      t.type = 'button';
      t.addEventListener('click', () => go(target));
      bmMake(t, 'span', 'fo-label', label);
      bmMake(t, 'span', 'fo-big', big);
      bmMake(t, 'span', 'fo-sub', sub);
      return t;
    };
    const est = section('Estimates');
    const cp = cr.length ? fcParts(cr) : null;
    if (cp && cp.pain) {
      const me = Object.fromEntries(cm.map((r) => [r.trait, r]));
      const steps = fcEstimate(cp, me, mm.find((r) => r.trait === 'menarche'), a);
      tile(est, 'Severe period pain', fmPct(steps[steps.length - 1].p), `chance in a year · women in their twenties ${fmPct(steps[0].p)}`, 'fe-cycle-card');
    }
    if (mr.length) {
      const age = a.age >= 20 && a.age <= 45 ? Math.round(a.age) : 35;
      const s = fmSummary(mr, mm, a, age);
      const at = a.age >= 20 && a.age <= 45 ? `starting to try now, at ${age}` : `starting to try at ${age}`;
      if (s.baby) {
        tile(est, 'A baby within a year', fmPct(s.baby.me1), `${at} · women in the studies ${fmPct(s.baby.pop1)}`, 'fe-meno-card');
        tile(est, 'A baby within four years', fmPct(s.baby.me4), `${at} · women in the studies ${fmPct(s.baby.pop4)}`, 'fe-meno-card');
      }
      tile(est, 'Menopause', s.est.median.toFixed(1), `estimated age · women in the study ${s.pop.median.toFixed(1)}`, 'fe-meno-card');
      tile(est, 'Menopause before 45', fmPct(s.est.b45), `women in the study ${fmPct(s.pop.b45)} · before 40: ${fmPct(s.est.b40)}`, 'fe-meno-card');
    }
    const sc = feScores() || [];
    const order = ['endometriosis', 'fibroids', 'pcos', 'heavy_bleeding', 'cycle', 'menarche', 'menopause', 'testosterone'];
    const dna = sc.filter((s) => order.includes(s.t.id)).sort((x, y) => order.indexOf(x.t.id) - order.indexOf(y.t.id));
    if (dna.length) {
      const g = section('From the DNA alone');
      for (const s of dna) {
        const [band, side] = bmBandOf(s.mk.score.percentile);
        const gi = s.sel.impact && s.sel.impact.pct;
        const lvl = gi != null && typeof ihImpactLevel === 'function' ? ihImpactLevel(gi)[0] : '';
        tile(g, s.m.name, band, `${side > 0 ? s.m.more : s.m.less}${lvl ? ' · ' + lvl.toLowerCase() : ''}`, 'fe-scores-card', 'fo-tile-dna');
      }
    }
  });
