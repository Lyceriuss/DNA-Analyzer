  // Fertility: the person's reproductive genetics set on the age frame the studies give. Datasets from
  // cluster_analysis/fertility: fer_frame (age curves, each number from its abstract), fer_tests + fer_meta (the scores and
  // which score each trait uses), fer_variants (the chosen variants: genotype, study sentences, GWAS Catalog effects),
  // fer_outside (what a DNA file cannot read). Results are "Top N%" or "Bottom N%" with the trait's direction (CLAUDE.md).
  const feJ = (s, d) => { if (s == null || s === '') return d; if (typeof s !== 'string') return s; try { return JSON.parse(s); } catch (e) { return d; } };
  const feSvg = (parent, tag, attrs) => { const e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  const FE_TRACKS = [['reserve', 'Egg reserve'], ['timing', 'Puberty timing'], ['cycle', 'The cycle'], ['conditions', 'Conditions'], ['hormones', 'Hormones']];
  const feSex = (who) => {
    const d = dash.data('profiles');
    const p = d.status === 'ok' ? d.data.find((x) => x.id === who) : null;
    return p ? p.sex : null;
  };
  const feSource = (parent, study, pmid) => {
    const p = bmMake(parent, 'p', 'ih-src');
    p.append(`${study} · `);
    const a = bmMake(p, 'a', null, `PMID ${pmid}`);
    a.href = `https://pubmed.ncbi.nlm.nih.gov/${pmid}/`; a.target = '_blank'; a.rel = 'noopener';
    p.setAttribute('data-i18n-skip', '');
    return p;
  };
  // The person's scores, each with its trait's words and how the score was chosen
  const feScores = () => {
    const rs = gx.rows('fer_tests', 'fer_meta');
    if (!rs) return null;
    const [tests, meta] = rs;
    const byId = Object.fromEntries(meta.map((m) => [m.id, m]));
    const out = [];
    for (const t of tests) {
      const m = byId[t.id];
      const mk = feJ(t.markers, [])[0];
      if (!m || !mk || !mk.score || mk.score.percentile == null) continue;
      out.push({ t, m, mk, sel: feJ(m.selected, {}) });
    }
    return out;
  };

  dash.draw('fe-hero', (el) => {
    el.replaceChildren();
    const who = gx.who();
    const wrap = bmMake(el, 'div', 'ih-hero');
    const art = feSvg(bmMake(wrap, 'div', 'ih-hero-baby'), 'svg', { viewBox: '0 0 200 200', class: 'fe-art', role: 'img', 'aria-label': 'A follicle with its egg' });
    feSvg(art, 'circle', { cx: 100, cy: 100, r: 78, class: 'fe-follicle' });
    feSvg(art, 'circle', { cx: 100, cy: 100, r: 56, class: 'fe-antrum' });
    feSvg(art, 'circle', { cx: 118, cy: 86, r: 22, class: 'fe-egg' });
    feSvg(art, 'circle', { cx: 118, cy: 86, r: 8, class: 'fe-nucleus' });
    const mid = bmMake(wrap, 'div', 'ih-hero-text');
    bmMake(mid, 'span', 'gx-label', 'Fertility');
    bmMake(mid, 'h2', 'ih-hero-title', who).setAttribute('data-i18n-skip', '');
    if (feSex(who) !== 'female') {
      bmMake(mid, 'p', 'ih-hero-lede', `This tab reads the genetics of the female reproductive life: egg reserve, puberty, the cycle and the conditions that shape fertility. ${who}'s profile is male; male fertility is a theme under Clusters.`);
      return;
    }
    const sc = feScores() || [];
    const [vs] = gx.rows('fer_variants') || [];
    bmMake(mid, 'p', 'ih-hero-lede', `Estimates that combine large studies with ${who}'s DNA and answers: period pain, the chance of a baby, menopause and the egg reserve. ` +
      `Then where ${who}'s genes sit on ${sc.length} reproductive traits compared with Europeans, the age curves the studies measured, ` +
      `the single variants ${who}'s file reads well, and what no DNA file of this kind can read.`);
    const right = bmMake(wrap, 'div', 'ih-hero-cake fe-hero-list');
    bmMake(right, 'span', 'gx-label', 'In this tab');
    const ul = bmMake(right, 'ul', 'fe-toc');
    for (const t of ['At a glance, and the answers the estimates use', 'Period pain and the cycle', 'Menopause, egg reserve and the chance of a baby', 'The age frame: chance, reserve, quality, treatment', `${sc.length} scores by track`, `${vs ? vs.length : 0} variant cards`, 'What a DNA file cannot read', 'The cycle, gene by gene: each phase with the genes that run it']) bmMake(ul, 'li', null, t);
  });

  // The age frame: one small bar chart per curve, grouped by track; the bars carry the study's own numbers
  const feBars = (parent, pts, unit) => {
    const longest = Math.max(...pts.map((p) => String(p.label).length));
    const w = 300, rowH = 22, h = pts.length * rowH + 6, x0 = Math.min(150, Math.max(44, longest * 6 + 12)), x1 = w - 46;
    const max = Math.max(...pts.map((p) => p.value)) || 1;
    const svg = feSvg(parent, 'svg', { viewBox: `0 0 ${w} ${h}`, class: 'fe-bars', role: 'img' });
    pts.forEach((p, i) => {
      const y = 4 + i * rowH;
      const t = feSvg(svg, 'text', { x: x0 - 8, y: y + 13, class: 'fe-bar-label', 'text-anchor': 'end' }); t.textContent = p.label;
      feSvg(svg, 'rect', { x: x0, y, width: Math.max(2, (x1 - x0) * p.value / max), height: rowH - 8, rx: 3, class: 'fe-bar' });
      const v = feSvg(svg, 'text', { x: x0 + Math.max(2, (x1 - x0) * p.value / max) + 6, y: y + 13, class: 'fe-bar-value' });
      v.textContent = unit === '%' ? `${p.text}%` : p.text;
    });
    svg.setAttribute('aria-label', pts.map((p) => `${p.label}: ${p.text}${unit === '%' ? '%' : ' ' + unit}`).join('; '));
    return svg;
  };
  dash.draw('fe-frame', (el) => {
    el.replaceChildren();
    const [rows] = gx.rows('fer_frame') || [];
    if (!rows) return;
    if (!rows.length) { gx.emptyLine(el); return; }
    bmMake(el, 'h3', 'gx-h3', 'The age frame');
    bmMake(el, 'p', 'ih-sub', 'Every genetic result below sits on these curves. They are averages from large studies, not predictions for one person; each number is taken from the study\'s own abstract, linked under the chart.');
    const order = ['chance', 'quantity', 'quality', 'treatment'];
    const grid = bmMake(el, 'div', 'fe-frame-grid');
    for (const track of order) {
      const rs = rows.filter((r) => r.track === track);
      if (!rs.length) continue;
      const col = bmMake(grid, 'div', 'fe-track fe-track-' + track);
      bmMake(col, 'h4', 'fe-track-name', rs[0].track_name);
      for (const r of rs) {
        const box = bmMake(col, 'div', 'fe-curve');
        bmMake(box, 'p', 'fe-curve-name', r.name);
        feBars(box, feJ(r.points, []), r.unit);
        const det = bmMake(box, 'details', 'fe-quote');
        bmMake(det, 'summary', null, 'What the study says');
        bmMake(det, 'p', null, r.sentence).setAttribute('data-i18n-skip', '');
        feSource(box, r.study, r.pmid);
      }
    }
  });

  // The GWAS impact, worked out the same way as every other trait's (scores.py impact(), inheritance/gwas_impact.py):
  // a chip beside the result, and "How much this score says" first under "See the genes"
  const feImpact = (card, sel) => {
    const gi = sel.impact && sel.impact.pct;
    if (gi == null || typeof ihImpactLevel !== 'function') return;
    const imp = sel.impact, pub = sel.publication || {};
    ihImpactChip(card.querySelector('.ih-fbigrow'), gi);
    const open = card.querySelector('.ih-fopen');
    const box = document.createElement('div');
    box.className = 'ih-impact';
    open.querySelector('summary').after(box);
    bmMake(box, 'h5', null, 'How much this score says');
    const head = bmMake(box, 'div', 'ih-impact-head');
    const [level, cls] = ihImpactLevel(gi);
    bmMake(head, 'span', 'ih-impact-level ih-impact-' + cls, level);
    bmMake(head, 'span', 'ih-impact-big', `${gi < 0.1 ? '<0.1' : Math.round(gi * 10) / 10}%`);
    bmMake(head, 'span', null, `GWAS impact: the share of the differences between people that the ${imp.leads} strongest variants of ${imp.author} ${imp.year} explain. Worked out from each variant's strength in the study and the study's size, the same way for every trait. High impact is 8% and over, modest 3 to 8%, little under 3%.`);
    const sum = ((window.GX_SOURCES || {}).impact || {}).all;
    if (sum) {
      const cmp = bmMake(box, 'p', 'ih-impact-rep');
      if (imp.rank_pct != null) bmMake(cmp, 'b', null, `Higher than ${Math.min(99, Math.round(imp.rank_pct))}% of the ${Number(sum.traits).toLocaleString('en')} traits scored. `);
      cmp.append(`A typical trait's strongest variants explain ${sum.median}% (the median); half of all traits fall between ${sum.p25}% and ${sum.p75}%.`);
    }
    if (sel.kind === 'pgs') {
      const p = bmMake(box, 'p', 'ih-impact-rep');
      bmMake(p, 'b', null, 'The score used here: ');
      p.append(`${(sel.variants || 0).toLocaleString('en')} variants, which explained ${Math.round(sel.r2 * 1000) / 10}% of the trait in its own evaluation (${pub.author} ${pub.year}). The two figures come from different studies and measures, so they don't add up.`);
    }
    bmMake(box, 'p', 'ih-sub', (imp.case_control ? 'For a condition, the share is on the scale of the study’s own mix of cases and controls. ' : '') +
      (gi < 3 ? 'At this strength the scale says little about one person: many people at the low end are above average on the trait, and the other way round.'
        : gi < 8 ? 'At this strength the scale shifts the odds for one person, but people at the same place on it still differ a lot.'
          : 'At this strength the scale says a fair amount about one person, though people at the same place still differ.'));
  };

  dash.draw('fe-scores', (el) => {
    el.replaceChildren();
    const who = gx.who();
    if (feSex(who) !== 'female') { el.closest('.gx-card').hidden = true; return; }
    el.closest('.gx-card').hidden = false;
    const sc = feScores();
    if (!sc) return;
    el.id = 'fe-scores-card';
    bmMake(el, 'h3', 'gx-h3', 'Scores by track');
    if (!sc.length) { gx.emptyLine(el); return; }
    bmMake(el, 'p', 'ih-sub', `Each score places ${who} among 525 people of European ancestry in the 1000 Genomes Project. Beside it: how much of the trait the score explains in its own evaluation, or, where no strong enough score exists, the study whose lead variants make it.`);
    const grid = bmMake(el, 'div', 'ih-fgrid fe-sgrid');
    for (const [track, title] of FE_TRACKS) {
      const these = sc.filter((s) => s.m.track === track);
      for (const s of these) {
        const sel = s.sel || {};
        const explained = sel.kind === 'pgs'
          ? `The score explains ${Math.round(sel.r2 * 1000) / 10}% of the trait (${(sel.publication || {}).author || ''} ${(sel.publication || {}).year || ''}; ${(sel.variants || 0).toLocaleString('en')} variants).`
          : `Scored from ${sel.leads} lead variants of ${(sel.publication || {}).author || ''} ${(sel.publication || {}).year || ''}` +
            (sel.best_catalog_r2 != null ? `; the best catalogued score explained only ${Math.round(sel.best_catalog_r2 * 1000) / 10}%.` : '; no catalogued score exists.');
        const worse = s.m.higher === 'worse' ? 'higher' : s.m.higher === 'better' ? 'lower' : null;
        const sco = s.mk.score;
        const card = bmCard(grid, { pct: sco.percentile, top: sco.top, variants: sco.variants, used: sco.used }, who,
          { label: title, name: s.m.name, dirs: [s.m.more, s.m.less], worse, source: explained });
        feImpact(card, sel);
      }
    }
  });

  dash.draw('fe-variants', (el) => {
    el.replaceChildren();
    const who = gx.who();
    if (feSex(who) !== 'female') { el.closest('.gx-card').hidden = true; return; }
    el.closest('.gx-card').hidden = false;
    const [rows] = gx.rows('fer_variants') || [];
    if (!rows) return;
    bmMake(el, 'h3', 'gx-h3', 'Single variants');
    if (!rows.length) { gx.emptyLine(el); return; }
    bmMake(el, 'p', 'ih-sub', `The variants with replicated reproductive findings that ${who}'s file reads well, by what they bear on. Each card gives ${who}'s two letters, how they were read, the studies' own sentences, and the effects the GWAS Catalog records for each letter, with ${who}'s copies of it.`);
    const tracks = [...new Set(rows.map((r) => r.track_name))];
    for (const tn of tracks) {
      bmMake(el, 'h4', 'fe-group', tn);
      const grid = bmMake(el, 'div', 'fe-vgrid');
      for (const r of rows.filter((x) => x.track_name === tn)) {
        const card = bmMake(grid, 'div', 'ih-fcard fe-vcard');
        const head = bmMake(card, 'div', 'ih-fhead');
        bmMake(head, 'span', 'gx-label fe-rsid', `${r.gene} · ${r.rsid}`).setAttribute('data-i18n-skip', '');
        bmMake(head, 'h4', 'bm-name', r.name).setAttribute('data-i18n-skip', '');
        const gt = bmMake(card, 'p', 'fe-gt');
        if (r.genotype) {
          gt.append(`${who}: `);
          bmMake(gt, 'span', 'ih-gt', r.genotype.split('').join('/')).setAttribute('data-i18n-skip', '');
          bmMake(gt, 'span', 'ih-sub', ` · ${r.read_text}`);
        } else {
          bmMake(gt, 'span', 'ih-unread', `Not in ${who}'s file`);
        }
        const assoc = feJ(r.gwas, []);
        if (assoc.length) {
          const tbl = bmMake(card, 'table', 'gx-table ih-vtable fe-assoc');
          const hr = bmMake(bmMake(tbl, 'thead'), 'tr');
          for (const h of ['Trait', 'Letter', 'Effect per copy', `${who}'s copies`]) bmMake(hr, 'th', null, h);
          const tb = bmMake(tbl, 'tbody');
          let scale = false;
          for (const a of assoc) {
            const tr = bmMake(tb, 'tr');
            bmMake(tr, 'td', null, a.trait).setAttribute('data-i18n-skip', '');
            bmMake(tr, 'td', 'ih-mono', a.allele);
            const num = Number(a.effect.toPrecision(3));
            const eff = a.kind === 'or' ? `odds ×${num}` : `${num > 0 ? '+' : ''}${num}${a.unit ? ' ' + a.unit : ''}`;
            if (a.kind !== 'or' && !a.unit) scale = true;
            const td = bmMake(tr, 'td', 'ih-mono', eff); td.title = `${a.study}, PMID ${a.pmid}`;
            bmMake(tr, 'td', a.copies == null ? 'ih-unread' : 'ih-mono', a.copies == null ? 'not read' : String(a.copies));
          }
          if (scale) bmMake(card, 'p', 'ih-sub', "A number without a unit is on the study's own scale, as the GWAS Catalog records it. Hover a number for its study.");
        } else {
          bmMake(card, 'p', 'ih-sub', 'No genome-wide reproductive association in the GWAS Catalog; the studies below describe it.');
        }
        const det = bmMake(card, 'details', 'fe-quote');
        bmMake(det, 'summary', null, `What the studies say (${feJ(r.studies, []).length})`);
        for (const s of feJ(r.studies, [])) {
          bmMake(det, 'p', null, s.sentence).setAttribute('data-i18n-skip', '');
          feSource(det, s.study, s.pmid);
        }
      }
    }
  });

  dash.draw('fe-outside', (el) => {
    el.replaceChildren();
    const [rows] = gx.rows('fer_outside') || [];
    if (!rows) return;
    if (!rows.length) { el.closest('.gx-card').hidden = true; return; }
    bmMake(el, 'h3', 'gx-h3', 'What a DNA file of this kind cannot read');
    bmMake(el, 'p', 'ih-sub', 'A consumer chip with imputation reads common variants well. Some of what matters for fertility is out of its reach, and the studies say how much that matters.');
    const list = bmMake(el, 'div', 'fe-outside-list');
    for (const r of rows) {
      const item = bmMake(list, 'div', 'fe-outside-item');
      bmMake(item, 'h4', 'fe-outside-name', r.name);
      bmMake(item, 'p', null, r.sentence).setAttribute('data-i18n-skip', '');
      feSource(item, r.study, r.pmid);
    }
  });

  // The fertility report: a PDF of the person's fertility, written on this machine by the local server
  // (explorer/server.py, /api/fertility/report; cluster_analysis/fertility/report). Only for women's profiles and only
  // when the page is served by `explorer serve`: opened from disk there is no API and the card stays hidden.
  let feReportTimer = null;
  dash.draw('fe-report', (el) => {
    const card = el.closest('.gx-card');
    const who = gx.who();
    clearTimeout(feReportTimer);
    if (feSex(who) !== 'female' || location.protocol === 'file:') { el.replaceChildren(); card.classList.add('is-off'); return; }
    const when = (t) => new Date(t * 1000).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
    const secs = (s) => (s < 90 ? `${Math.max(1, Math.round(s))} s` : `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`);
    const draw = (st, msg) => {
      if (gx.who() !== who) return;
      el.replaceChildren();
      if (st.refused) { card.classList.add('is-off'); return; }
      card.classList.remove('is-off');
      bmMake(el, 'span', 'gx-label', 'Report');
      bmMake(el, 'h2', null, 'The fertility report');
      bmMake(el, 'p', 'gx-note', `A PDF of about a hundred pages: the cycle, the genes that run it, ${who}'s scores and archetypes, ` +
        'getting older and the chance of a baby, outside factors, endometriosis and IVF, with the technical appendix and the references. ' +
        'Every number about the research is checked against the abstract of the study it cites before the PDF is written. ' +
        'It is written on this computer and stays here.');
      const job = st.job;
      const running = job && job.state === 'running';
      const row = bmMake(el, 'div', 'fr-row fe-report-row');
      if (st.built && !running) {
        const a = bmMake(row, 'a', 'fr-go fe-report-open', 'Open the report');
        a.href = `/api/fertility/report.pdf?id=${encodeURIComponent(who)}&t=${st.built}`;
        a.target = '_blank'; a.rel = 'noopener';
      }
      const b = bmMake(row, 'button', st.built ? 'fr-ghost' : 'fr-go', running ? 'Writing the report…' : st.built ? 'Write it again' : 'Write the report');
      b.type = 'button';
      b.disabled = running || st.busy;
      b.addEventListener('click', async () => {
        b.disabled = true;
        try {
          const r = await fetch('/api/fertility/report', { method: 'POST', headers: { 'X-GX': '1', 'Content-Type': 'application/json' }, body: JSON.stringify({ id: who }) });
          const j = await r.json().catch(() => ({}));
          if (!r.ok) throw new Error(j.error || `The server answered ${r.status}.`);
          draw(j); poll();
        } catch (e) { draw(st, e.message); }
      });
      const info = bmMake(el, 'p', 'gx-note fe-report-info');
      if (running) {
        const last = (job.log || []).filter((x) => !/^\s/.test(x)).slice(-1)[0];
        info.textContent = `Writing: ${secs(Date.now() / 1000 - job.started)} so far; it usually takes under a minute.` + (last ? ` ${last}` : '');
      } else if (job && job.state === 'failed') {
        info.classList.add('fr-bad');
        info.textContent = `The report was not written: ${job.error || 'the build stopped.'}`;
        const lines = (job.log || []).filter((x) => /^\s+\S/.test(x));
        if (lines.length) {
          const d = bmMake(el, 'details', 'fe-quote');
          bmMake(d, 'summary', null, 'The numbers the check did not find in their studies');
          bmMake(d, 'pre', 'fe-report-log', lines.join('\n')).setAttribute('data-i18n-skip', '');
        }
      } else if (st.built) {
        const c = st.check;
        info.textContent = `Written ${when(st.built)}, ${(st.size / 1048576).toFixed(1)} MB.` +
          (c ? ` ${Number(c.found).toLocaleString('en-US')} numbers found in the studies they cite, ${c.problems} not found.` : '');
      } else if (st.busy) {
        info.textContent = 'Another report is being written; this one can start when it is done.';
      } else {
        info.textContent = `${who} has no report yet. Writing it takes about a minute.`;
      }
      if (msg) { const m = bmMake(el, 'p', 'gx-note fr-bad', msg); m.setAttribute('role', 'alert'); }
      if (running || st.busy) poll();
    };
    const load = async () => {
      try {
        const r = await fetch(`/api/fertility/report?id=${encodeURIComponent(who)}`, { cache: 'no-store' });
        if (!r.ok) throw new Error(String(r.status));
        draw(await r.json());
      } catch (e) { if (gx.who() === who) card.classList.add('is-off'); }   // no local server: no card (a class, not [hidden]: dash.js skips drawing inside [hidden])
    };
    const poll = () => { clearTimeout(feReportTimer); feReportTimer = setTimeout(load, 2000); };
    load();
  });
