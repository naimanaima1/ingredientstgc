// Draft homepage: the Find / Paste toggle (arrow keys), product search from data/catalog.json, and the
// hand-off to the product page or the label decoder. No data leaves the browser.
(function () {
  const R = window.HB_ROOT || '', $ = id => document.getElementById(id);
  const C = window.DX_CORE, ROOT = R;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const CHECKS = [
    ['Water binders', ['humectant']],
    ['Oils and butters', ['oil', 'butter']],
    ['Protein', ['protein', 'amino', 'peptide']],
    ['Silicones', ['silicone']],
    ['Cleanser', null],
    ['Fragrance', ['fragrance', 'allergen', 'essential']],
  ];
  let xs = [];

  function light(i) {
    const words = $('mini-words'), on = i !== null;
    words.classList.toggle('on', on);
    const cs = on ? CHECKS[i][1] : null;
    words.querySelectorAll('.mini-w').forEach(w => {
      const c = w.dataset.c.split(' ');
      w.classList.toggle('lit', on && (cs ? cs.some(x => c.includes(x)) : ['sulfate', 'strong', 'mild', 'cosurf', 'cleanser'].some(x => c.includes(x))));
    });
    $('mini-q').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.i === i)));
  }

  function render(items, src, example) {
    xs = C.read(items);
    
    $('btl-name').innerHTML = src ? `<a href="${ROOT}products/${src.s}/">${esc(src.n)}</a>` : 'Your label';
    $('mini-q').innerHTML = CHECKS.map(([name, cs], i) => {
      let yes, val;
      if (!cs) { const c = C.cleanser(xs); yes = c.rank > 0; val = c.label; }
      else { const s = C.stat(xs, cs); yes = s.count > 0; val = yes ? `Yes · ${s.count}` : 'No'; }
      return yes
        ? `<button type="button" class="mini-chip is-yes" data-i="${i}" aria-pressed="false"><b>${esc(name)}</b><span>${esc(val)}</span></button>`
        : `<span class="mini-chip is-no"><b>${esc(name)}</b><span>${esc(val === 'None' ? 'None' : 'No')}</span></span>`;
    }).join('');
    $('mini-words').innerHTML = xs.map(x => `<span class="mini-w ${x.fam ? 'f-' + x.fam : 'dx-none'}" data-c="${x.cats.join(' ')}" title="${esc(x.cats.map(c => C.CAT[c].n).join(', ') || 'Not sorted yet')}">${esc(x.t)}</span>`).join(' ');
    const sorted = xs.filter(x => x.cats.length).length;
    $('mini-foot').textContent = `${sorted} of ${xs.length} ingredients sorted. Tap a check to see them on the label.`;
    const key = src ? 'p:' + src.s : 't:' + items.join(', ');
    $('mini-full').href = ROOT + 'label-decoder/' + (src ? '#p=' + encodeURIComponent(src.s) : '#t=' + encodeURIComponent(items.join(', ')));
    $('mini-cmp').href = ROOT + 'label-decoder/#compare=' + encodeURIComponent(key);
    $('mini-q').querySelectorAll('button').forEach(b => b.addEventListener('click', () => light(b.getAttribute('aria-pressed') === 'true' ? null : +b.dataset.i)));
    const V = window.HB_VARIANT;
    if (V === 'few') {
      // only the four things people most often avoid get a colour; each chip carries its swatch
      const AVOID = [[2, 'k-prot'], [1, 'k-oil'], [3, 'k-sil'], [4, 'k-cln']];
      AVOID.forEach(([ci, k]) => {
        const cs = CHECKS[ci][1];
        $('mini-words').querySelectorAll('.mini-w').forEach(w => {
          const c = w.dataset.c.split(' ');
          if (cs ? cs.some(x => c.includes(x)) : ['sulfate', 'strong', 'mild', 'cosurf', 'cleanser'].some(x => c.includes(x))) w.classList.add(k);
        });
        const b = $('mini-q').querySelector(`[data-i="${ci}"]`); if (b) b.classList.add(k);
      });
      $('mini-foot').textContent = 'Colored: protein, oils and butters, silicones, cleansers. Tap a check to focus on it.';
    }
    const first = $('mini-q').querySelector('button');
    light(V === 'tap' && first ? +first.dataset.i : null);
  }


  const tabs = [['mt-find', 'mp-find', 'tf'], ['mt-paste', 't-form', 'tt']];
  function pick(k, focus) {
    tabs.forEach(([t, p], n) => { const on = n === k; $(t).setAttribute('aria-selected', String(on)); $(t).tabIndex = on ? 0 : -1; $(p).hidden = !on; });
    if (focus) $(tabs[k][0]).focus();
  }
  tabs.forEach(([t], k) => {
    $(t).addEventListener('click', () => { pick(k); $(tabs[k][2]).focus(); });
    $(t).addEventListener('keydown', ev => {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { ev.preventDefault(); pick((k + 1) % 2, true); }
    });
  });

  let cat = null, sel = -1, shown = [];
  const inp = $('tf'), list = $('tf-list'), msg = $('hb-msg');
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
  const load = () => cat ? Promise.resolve(cat) : fetch(R + 'data/catalog.json').then(r => r.json()).then(j => (cat = j.products.map(p => ({ s: p.slug, n: [p.brand, p.name].filter(Boolean).join(' '), k: norm([p.brand, p.name].join(' ')) }))));
  function show(q) {
    q = norm(q);
    shown = q ? cat.filter(p => q.split(' ').every(w => p.k.includes(w))).slice(0, 8) : [];
    list.innerHTML = shown.map((p, i) => `<li role="option" id="tf-o${i}" data-i="${i}">${esc(p.n)}</li>`).join('');
    list.hidden = !shown.length; inp.setAttribute('aria-expanded', String(!!shown.length)); sel = -1; msg.textContent = '';
  }
  const go = p => { location.href = R + 'products/' + p.s + '/'; };
  inp.addEventListener('focus', load);
  inp.addEventListener('input', () => load().then(() => show(inp.value)));
  list.addEventListener('mousedown', ev => { const li = ev.target.closest('li'); if (li) { ev.preventDefault(); go(shown[+li.dataset.i]); } });
  inp.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      if (!shown.length) return; ev.preventDefault();
      sel = (sel + (ev.key === 'ArrowDown' ? 1 : -1) + shown.length) % shown.length;
      list.querySelectorAll('li').forEach((li, i) => li.setAttribute('aria-selected', String(i === sel)));
      inp.setAttribute('aria-activedescendant', 'tf-o' + sel);
    } else if (ev.key === 'Escape') { list.hidden = true; }
  });
  $('mp-find').addEventListener('submit', ev => {
    ev.preventDefault();
    load().then(() => {
      if (!shown.length) show(inp.value);
      const p = shown[Math.max(sel, 0)];
      if (p) go(p); else msg.textContent = inp.value.trim() ? 'No match yet. Try the brand or a shorter name, or paste the list instead.' : 'Type a product name first.';
    });
  });
  $('t-form').addEventListener('submit', ev => {
    ev.preventDefault();
    const t = $('tt').value.trim();
    if (!t) return $('tt').focus();
    location.href = R + 'label-decoder/#t=' + encodeURIComponent(t);
  });

  const ex = window.MINI_EXAMPLE;
  if (C && ex) {
    render(ex.i, ex, true);
    if (window.HB_VARIANT !== undefined) {
      $('mini-full').href = R + 'products/' + ex.s + '/';
      $('mini-cmp').href = R + 'label-decoder/#compare';
    }
  }

  // rotating stat bar (draft): one stat at a time; static list if the visitor prefers reduced motion
  const rot = $('hb-rot');
  if (rot && !(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) {
    const its = [...rot.querySelectorAll('.hb-rot-i')]; let k = 0, paused = false;
    rot.classList.add('js-rot');
    rot.addEventListener('mouseenter', () => paused = true); rot.addEventListener('mouseleave', () => paused = false);
    setInterval(() => { if (paused) return; its[k].classList.remove('is-on'); k = (k + 1) % its.length; its[k].classList.add('is-on'); }, 3000);
  }
})();
