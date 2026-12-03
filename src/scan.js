// Label scanner (PREVIEW on /home-draft/scan/): reads the ingredient list from a photo right in the browser
// with Tesseract.js, then puts the text in the Paste box and reads it there, so the reader can check and fix it.
// The photo is never uploaded. The text reader (several MB) loads only when someone opens the Scan tab.
(function () {
  const $ = id => document.getElementById(id);
  const inp = $('scan-in'), st = $('scan-status');
  if (!inp) return;
  const R = window.HB_ROOT || '';
  const LIB = 'https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js';
  let lib = null, worker = null, known = null;

  const say = t => { st.textContent = t; st.hidden = !t; };
  const key = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '');

  function loadLib() {
    return lib || (lib = new Promise((ok, no) => {
      const s = document.createElement('script');
      s.src = LIB; s.async = true; s.onload = ok;
      s.onerror = () => { lib = null; no(new Error('load')); };
      document.head.appendChild(s);
    }));
  }

  // Every ingredient name the Library knows, to snap near-misses to the right spelling.
  function loadKnown() {
    if (known) return Promise.resolve(known);
    const m = new Map();
    const add = t => { if (t && t.length > 3) m.set(key(t), t); };
    return Promise.all([
      fetch(R + 'data/find.json').then(r => r.json()).then(j => j.forEach(p => p.i.forEach(add))).catch(() => {}),
      fetch(R + 'data/ingredients.json').then(r => r.json()).then(j => (j.ingredients || []).forEach(i => { add(i.inci_name); (i.aliases || []).forEach(add); })).catch(() => {})
    ]).then(() => (known = m));
  }

  function lev(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i]; let best = i;
      for (let j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (cur[j] < best) best = cur[j];
      }
      if (best > max) return max + 1;
      prev = cur;
    }
    return prev[b.length];
  }

  function correct(t) {
    const k = key(t);
    if (!known || known.has(k) || k.length < 6) return t;
    const max = k.length < 12 ? 1 : 2;
    let best = null, bd = max + 1;
    for (const [kk, name] of known) {
      const d = lev(k, kk, max);
      if (d < bd) { bd = d; best = name; if (d === 1 && max === 1) break; }
    }
    return best && bd <= max ? best : t;
  }

  // Common misreads on small print: | or 1 for l, 0 for o inside words, and a misread "Ingredients" heading.
  const fix = t => t
    .replace(/(^|\s)[l1|I]ngr[eéc]d[il1]ents?/gi, '$1Ingredients')
    .replace(/([A-Za-z])[|1]([a-z])/g, '$1l$2')
    .replace(/([a-z])!(?=[\s,.;)]|$)/gm, '$1l')
    .replace(/([a-z])0([a-z])/g, '$1o$2')
    .replace(/[“”«»]/g, '');

  // Shrink big photos, turn them grey and lift the contrast: the reader is faster and more accurate.
  function prep(file) {
    return new Promise((ok, no) => {
      const img = new Image(), url = URL.createObjectURL(file);
      img.onload = () => {
        const s = Math.min(1, 2000 / Math.max(img.naturalWidth, img.naturalHeight));
        const c = document.createElement('canvas');
        c.width = Math.round(img.naturalWidth * s); c.height = Math.round(img.naturalHeight * s);
        const x = c.getContext('2d');
        x.drawImage(img, 0, 0, c.width, c.height);
        const d = x.getImageData(0, 0, c.width, c.height), p = d.data;
        for (let i = 0; i < p.length; i += 4) {
          let g = 0.299 * p[i] + 0.587 * p[i + 1] + 0.114 * p[i + 2];
          g = Math.max(0, Math.min(255, (g - 128) * 1.5 + 128));
          p[i] = p[i + 1] = p[i + 2] = g;
        }
        x.putImageData(d, 0, 0);
        URL.revokeObjectURL(url); ok(c);
      };
      img.onerror = () => { URL.revokeObjectURL(url); no(new Error('image')); };
      img.src = url;
    });
  }

  const tab = $('mt-scan');
  if (tab) tab.addEventListener('click', () => { loadLib().catch(() => {}); loadKnown(); });
  if (tab && tab.getAttribute('aria-selected') === 'true') inp.addEventListener('focus', () => loadLib().catch(() => {}), { once: true });

  inp.addEventListener('change', async () => {
    const f = inp.files && inp.files[0];
    if (!f) return;
    say('Getting your photo ready…');
    try {
      const canvas = await prep(f);
      say('Loading the label reader (first time only)…');
      await loadLib();
      if (!worker) {
        worker = await window.Tesseract.createWorker('eng', 1, {
          logger: m => { if (m.status === 'recognizing text') say('Reading the label… ' + Math.round(m.progress * 100) + '%'); }
        });
      }
      say('Reading the label…');
      const { data } = await worker.recognize(canvas);
      await loadKnown();
      const C = window.DX_CORE;
      const items = C.split(fix(data.text || '')).map(correct);
      if (items.length < 2) {
        say('We couldn’t find an ingredient list in that photo. Try again closer, in brighter light, with just the list in the frame. Or use Paste a list.');
        return;
      }
      $('tt').value = items.join(', ');
      const rv = $('scan-review');
      rv.hidden = false;
      rv.textContent = `We read ${items.length} ingredients. Check them against the bottle, fix anything that looks off, then tap Read it again.`;
      say('');
      if (window.HB_pick) window.HB_pick('t-form');
      const form = $('t-form');
      if (form.requestSubmit) form.requestSubmit(); else form.dispatchEvent(new Event('submit', { cancelable: true }));
      if ($('mini-tag')) $('mini-tag').textContent = 'Scanned label';
      window.tgcTrack && window.tgcTrack('label_scanned', { ingredients: items.length });
    } catch (e) {
      say(e && e.message === 'load'
        ? 'The label reader didn’t load. Check your connection and try again, or use Paste a list and your phone’s Scan Text.'
        : 'Something went wrong reading that photo. Try another one, or use Paste a list.');
    } finally {
      inp.value = '';
    }
  });
})();
