// Draft homepage: the Find / Paste toggle (arrow keys), product search from data/catalog.json, and the
// hand-off to the product page or the label decoder. No data leaves the browser.
(function () {
  const R = window.HB_ROOT || '', $ = id => document.getElementById(id);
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
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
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
})();
