// Read-only sweep of the live Library: every page in the sitemap, at phone and desktop width.
// Usage: node tools/sweep.mjs [base-url] [out-dir]
//   base-url defaults to https://library.thegoodcoil.com, out-dir to /tmp/sweep
// The route list comes from the site's own sitemap.xml (written by scripts/build.py), never typed by hand.
// It never submits a form or clicks anything that saves; it only loads pages, reads them and checks their links.
// Writes report.json (one row per page and width) and screenshots of the first page of each section.
import { chromium } from 'playwright-core';
import fs from 'fs';

const BASE = (process.argv[2] || 'https://library.thegoodcoil.com').replace(/\/$/, '');
const OUT = process.argv[3] || '/tmp/sweep';
const WIDTHS = [[390, 844, true], [1280, 860, false]];
const LEAKS = /\b(undefined|NaN|\[object Object\]|null null)\b|\{\{|\}\}|Traceback|TODO|FIXME|lorem ipsum/i;
fs.mkdirSync(OUT + '/shots', { recursive: true });

const sitemap = await (await fetch(BASE + '/sitemap.xml')).text();
const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1].replace('https://library.thegoodcoil.com', BASE));
const section = u => new URL(u).pathname.split('/').filter(Boolean)[0] || '(home)';
const firstOf = new Set(); const shotFor = new Set();
for (const u of urls) { const s = section(u); if (!firstOf.has(s)) { firstOf.add(s); shotFor.add(u); } }

const browser = await chromium.launch();
const rows = [], links = new Map();
async function visit(url, [w, h, mobile]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, isMobile: mobile, hasTouch: mobile });
  const page = await ctx.newPage();
  const errs = [], bad = [];
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 200)); });
  page.on('response', r => { if (r.status() >= 400 && new URL(r.url()).host === new URL(BASE).host) bad.push(r.status() + ' ' + r.url()); });
  let status = 0;
  try { status = (await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 }))?.status() || 0; } catch (e) { errs.push('load: ' + e.message.split('\n')[0]); }
  await page.waitForTimeout(400);
  const info = await page.evaluate(() => {
    const text = el => (el?.innerText || '').trim();
    const deep = [];
    const walk = root => root.querySelectorAll('*').forEach(el => { if (el.shadowRoot) { deep.push(el.shadowRoot); walk(el.shadowRoot); } });
    walk(document);
    const all = sel => [...document.querySelectorAll(sel), ...deep.flatMap(r => [...r.querySelectorAll(sel)])];
    const wide = all('body *').filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.right > innerWidth + 2 && getComputedStyle(el).position !== 'fixed'; })
      .slice(0, 3).map(el => el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : '') + ' →' + Math.round(el.getBoundingClientRect().right));
    return {
      title: document.title, desc: document.querySelector('meta[name=description]')?.content || '',
      canonical: document.querySelector('link[rel=canonical]')?.href || '', noindex: !!document.querySelector('meta[name=robots][content*=noindex]'),
      h1: all('h1').map(text), scrollX: document.documentElement.scrollWidth - innerWidth, wide,
      text: [document.body.innerText, ...deep.map(r => [...r.children].filter(c => !/^(STYLE|SCRIPT|TEMPLATE)$/.test(c.tagName)).map(text).join('\n'))].join('\n'),
      brokenImgs: all('img').filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).map(i => i.src),
      smallTaps: all('a,button,[role=button],summary,label[for]').filter(el => { const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2 && r.height < 24 && r.width < 24; }).length,
      links: all('a[href]').map(a => a.href).filter(h => h.startsWith(location.origin)),
    };
  });
  const leak = (info.text.match(LEAKS) || [])[0] || '';
  info.links.forEach(l => { const k = l.split('#')[0]; if (!links.has(k)) links.set(k, url); });
  if (shotFor.has(url)) await page.screenshot({ path: `${OUT}/shots/${section(url)}-${w}.png`, fullPage: true });
  rows.push({ url, w, status, title: info.title, desc: info.desc.length, canonical: info.canonical, noindex: info.noindex, h1: info.h1, scrollX: info.scrollX, wide: info.wide, leak, brokenImgs: info.brokenImgs, smallTaps: info.smallTaps, errs, bad });
  await ctx.close();
}
const jobs = urls.flatMap(u => WIDTHS.map(w => [u, w]));
let i = 0;
await Promise.all(Array.from({ length: 8 }, async () => { while (i < jobs.length) { const j = jobs[i++]; await visit(...j); if (i % 100 === 0) console.error(i + '/' + jobs.length); } }));
// Every internal link found, checked once
const linkRows = [];
await Promise.all([...links.keys()].map(async l => { try { const r = await fetch(l, { redirect: 'manual' }); if (r.status >= 400) linkRows.push({ link: l, status: r.status, from: links.get(l) }); } catch (e) { linkRows.push({ link: l, status: 'error', from: links.get(l) }); } }));
await browser.close();
fs.writeFileSync(OUT + '/report.json', JSON.stringify({ base: BASE, pages: urls.length, rows, brokenLinks: linkRows }, null, 1));
console.log(`swept ${urls.length} pages × ${WIDTHS.length} widths = ${rows.length} loads; ${links.size} internal links checked; ${linkRows.length} broken`);
