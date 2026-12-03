// Homepage: the Find / Paste toggle (arrow keys), product search from data/find.json, and the label card
// that updates in place for a chosen product or a pasted list. No data leaves the browser.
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
    const hn = document.querySelector('#card .hb-n'); if (hn) hn.textContent = items.length + ' ingredients';
    if ($('mini-tag')) $('mini-tag').textContent = example ? 'Example' : src ? 'Product' : 'Pasted list';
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


  const FOCUS = { 'mp-find': 'tf', 't-form': 'tt', 'mp-scan': 'scan-in' };
  const tabs = [...document.querySelectorAll('.mini-tabs [role=tab]')].map(b => [b.id, b.getAttribute('aria-controls'), FOCUS[b.getAttribute('aria-controls')]]);
  function pick(k, focus) {
    tabs.forEach(([t, p], n) => { const on = n === k; $(t).setAttribute('aria-selected', String(on)); $(t).tabIndex = on ? 0 : -1; $(p).hidden = !on; });
    if (focus) $(tabs[k][0]).focus();
  }
  window.HB_pick = id => { const k = tabs.findIndex(t => t[1] === id); if (k > -1) pick(k); };
  tabs.forEach(([t, , f], k) => {
    $(t).addEventListener('click', () => { pick(k); if (f !== 'scan-in') $(f).focus(); });
    $(t).addEventListener('keydown', ev => {
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { ev.preventDefault(); pick((k + (ev.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length, true); }
    });
  });

  let cat = null, sel = -1, shown = [];
  const inp = $('tf'), list = $('tf-list'), msg = $('hb-msg');
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
  // same list the full decoder uses (data/find.json: s slug, n name, b brand, i ingredients)
  const load = () => cat ? Promise.resolve(cat) : fetch(R + 'data/find.json').then(r => r.json()).then(j => (cat = j.map(p => Object.assign({ k: norm(p.b + ' ' + p.n) }, p)))).catch(() => (cat = []));
  const close = () => { list.hidden = true; list.innerHTML = ''; inp.setAttribute('aria-expanded', 'false'); sel = -1; };
  function show(q) {
    q = norm(q);
    shown = q.length > 1 ? cat.filter(p => q.split(' ').every(w => p.k.includes(w))).slice(0, 7) : [];
    list.innerHTML = shown.map((p, i) => `<li role="option" id="tf-o${i}" data-i="${i}"><b>${esc(p.n)}</b><span>${esc(p.b)} · ${p.i.length} ingredients</span></li>`).join('');
    list.hidden = !shown.length; inp.setAttribute('aria-expanded', String(!!shown.length)); sel = -1; msg.textContent = '';
  }
  // choosing a product reads its label right here on the page; the card links on to the full page
  const go = p => {
    close(); inp.value = p.n; msg.textContent = '';
    render(p.i, p, false);
    window.tgcTrack && tgcTrack('label_lookup', { product: p.n, brand: p.b });
    if (window.matchMedia && matchMedia('(max-width: 760px)').matches) $('card').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };
  inp.addEventListener('focus', load);
  inp.addEventListener('input', () => load().then(() => show(inp.value)));
  list.addEventListener('mousedown', ev => { const li = ev.target.closest('li[data-i]'); if (li) { ev.preventDefault(); go(shown[+li.dataset.i]); } });
  document.addEventListener('click', ev => { if (!inp.contains(ev.target) && !list.contains(ev.target)) close(); });
  inp.addEventListener('keydown', ev => {
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
      if (!shown.length) return; ev.preventDefault();
      sel = (sel + (ev.key === 'ArrowDown' ? 1 : -1) + shown.length) % shown.length;
      list.querySelectorAll('li').forEach((li, i) => li.setAttribute('aria-selected', String(i === sel)));
      inp.setAttribute('aria-activedescendant', 'tf-o' + sel);
    } else if (ev.key === 'Escape') { close(); }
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
    const items = C.split(t);
    if (!items.length) return $('tt').focus();
    render(items, null, false);
    window.tgcTrack && tgcTrack('label_pasted', { ingredients: items.length });
    if (window.matchMedia && matchMedia('(max-width: 760px)').matches) $('card').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  // One smart field (preview /home-draft/next/): a product name searches the catalog; a pasted list
  // (several commas, or several lines) is read as an ingredient list. No toggle, no second box.
  const sf = $('sf');
  if (sf) {
    const sl = $('sf-list'), hint = $('sf-hint'), hint0 = hint.innerHTML;
    let ss = [], si = -1;
    const isList = v => (v.match(/[,;\n]/g) || []).length >= 2;
    const grow = () => { sf.style.height = 'auto'; sf.style.height = Math.min(sf.scrollHeight, 220) + 'px'; };
    const sclose = () => { sl.hidden = true; sl.innerHTML = ''; sf.setAttribute('aria-expanded', 'false'); si = -1; };
    const sshow = q => {
      q = norm(q);
      ss = q.length > 1 ? cat.filter(p => q.split(' ').every(w => p.k.includes(w))).slice(0, 7) : [];
      sl.innerHTML = ss.map((p, i) => `<li role="option" id="sf-o${i}" data-i="${i}"><b>${esc(p.n)}</b><span>${esc(p.b)} · ${p.i.length} ingredients</span></li>`).join('');
      sl.hidden = !ss.length; sf.setAttribute('aria-expanded', String(!!ss.length)); si = -1;
    };
    const toCard = () => { if (window.matchMedia && matchMedia('(max-width: 760px)').matches) $('card').scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    const sgo = p => { sclose(); sf.value = p.n; grow(); render(p.i, p, false); hint.innerHTML = hint0; window.tgcTrack && tgcTrack('label_lookup', { product: p.n, brand: p.b }); toCard(); };
    const update = () => {
      grow();
      if (isList(sf.value)) { sclose(); hint.textContent = 'Looks like an ingredient list. Tap Read it to see what is in it.'; }
      else { hint.innerHTML = hint0; load().then(() => sshow(sf.value)); }
    };
    sf.addEventListener('focus', load);
    sf.addEventListener('input', update);
    sl.addEventListener('mousedown', ev => { const li = ev.target.closest('li[data-i]'); if (li) { ev.preventDefault(); sgo(ss[+li.dataset.i]); } });
    document.addEventListener('click', ev => { if (!sf.contains(ev.target) && !sl.contains(ev.target)) sclose(); });
    sf.addEventListener('keydown', ev => {
      if ((ev.key === 'ArrowDown' || ev.key === 'ArrowUp') && ss.length) {
        ev.preventDefault(); si = (si + (ev.key === 'ArrowDown' ? 1 : -1) + ss.length) % ss.length;
        sl.querySelectorAll('li').forEach((li, i) => li.setAttribute('aria-selected', String(i === si)));
        sf.setAttribute('aria-activedescendant', 'sf-o' + si);
      } else if (ev.key === 'Escape') sclose();
      else if (ev.key === 'Enter' && !ev.shiftKey && !isList(sf.value)) { ev.preventDefault(); $('smart').requestSubmit ? $('smart').requestSubmit() : $('smart').dispatchEvent(new Event('submit', { cancelable: true })); }
    });
    $('smart').addEventListener('submit', ev => {
      ev.preventDefault();
      const v = sf.value.trim();
      if (!v) { hint.textContent = 'Type a product name, or paste the ingredient list.'; return sf.focus(); }
      if (isList(v)) {
        const items = C.split(v);
        if (items.length < 2) { hint.textContent = 'That doesn’t look like a full list yet. Paste every ingredient, separated by commas.'; return; }
        render(items, null, false); hint.textContent = `Read ${items.length} ingredients from your list.`;
        window.tgcTrack && tgcTrack('label_pasted', { ingredients: items.length }); toCard(); return;
      }
      load().then(() => {
        if (!ss.length) sshow(v);
        const p = ss[Math.max(si, 0)];
        if (p) sgo(p); else hint.textContent = 'No match yet. Try the brand or a shorter name, or paste the ingredient list instead.';
      });
    });
  }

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
