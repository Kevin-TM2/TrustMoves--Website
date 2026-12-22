// TrustMoves: counts enquiries from the website, shows trust details by the quote form, and asks before using cookies.
// Nothing is stored on a visitor's device, and Google's tag is not loaded, until they press Yes.
{
const TAG = '';  // Google Ads tag number, such as AW-123456789
const HOOK = 'https://hook.eu1.make.com/3satum7p82t704wibz739fop3pajbmxi';
const KEY = 'tm-cookies', FROM = 'tm-from';
const get = (s, k) => { try { return s.getItem(k); } catch { return null; } };
const put = (s, k, v) => { try { v === null ? s.removeItem(k) : s.setItem(k, v); } catch {} };
const own = /(^|\.)trustmoves\.co\.uk$/.test(location.hostname);
const live = own || /\.(workers|pages)\.dev$/.test(location.hostname);   // the workers.dev test link sends marked test entries

// Where this visitor came from. null means they came from another page of this site.
function found() {
  const q = new URLSearchParams(location.search), us = (q.get('utm_source') || '').toLowerCase(), um = (q.get('utm_medium') || '').toLowerCase(), camp = (q.get('utm_campaign') || '').slice(0, 60);
  if (/remarket|retarget/i.test(camp + um)) return { src: 'Remarketing', camp };
  if (q.get('gclid') || q.get('gbraid') || q.get('wbraid') || (us === 'google' && /cpc|ppc|paid/.test(um))) return { src: 'Google Ads', camp };
  if (us === 'google' || /gbp|gmb|maps/.test(us)) return { src: 'Google Maps', camp };
  let host = us; try { host = us || new URL(document.referrer).hostname; } catch {}
  if (!us && host && host === location.hostname) return null;
  const map = [['google.', 'Google search'], ['bing.', 'Bing'], ['facebook', 'Facebook'], ['instagram', 'Instagram'], ['yell.', 'Yell'], ['freeindex', 'FreeIndex'], ['bark.', 'Bark']];
  const hit = map.find(m => (host + '.').includes(m[0]));
  return { src: hit ? hit[1] : host ? 'Other listing' : 'Website', camp: camp || (hit ? '' : host.slice(0, 60)) };
}
const here = found();
let choice = get(localStorage, KEY);
function source() {
  if (here && here.src !== 'Website') return here;
  try { return JSON.parse(get(sessionStorage, FROM)) || here || { src: 'Website', camp: '' }; } catch { return { src: 'Website', camp: '' }; }
}

const sent = {};
function send(type, more) {
  if (!live || (sent[type] = (sent[type] || 0) + 1) > (type === 'quote' ? 5 : 1)) return;
  const s = source(), id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8).padEnd(6, '0');
  const d = { t: Date.now(), type, src: s.src, camp: s.camp, page: location.pathname.slice(0, 80), ...more };
  if (!own) d.test = true;
  const body = new URLSearchParams({ k: 'tm1', id, d: JSON.stringify(d) });
  if (!(navigator.sendBeacon && navigator.sendBeacon(HOOK, body))) fetch(HOOK, { method: 'POST', mode: 'no-cors', keepalive: true, body }).catch(() => {});
  if (window.gtag) window.gtag('event', { quote: 'generate_lead', call: 'call_tap', whatsapp: 'whatsapp_tap', email: 'email_tap' }[type]);
}
document.addEventListener('click', e => {
  const a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
  const h = a.getAttribute('href');
  if (h.startsWith('tel:')) send('call');
  else if (h.startsWith('mailto:')) send('email');
  else if (h.includes('wa.me/') && !a.closest('.qw-done')) send('whatsapp');
}, true);
// The quote form shows its thank-you panel once it has been filled in properly.
document.querySelectorAll('.qw').forEach(q => {
  const done = q.querySelector('.qw-done'); if (!done) return;
  let open = !done.hidden;
  new MutationObserver(() => {
    if (done.hidden === !open) return;
    open = !done.hidden; if (!open) return;
    const f = {}; done.querySelectorAll('.qw-summary li').forEach(li => { const b = li.querySelector('b'); if (b) f[b.textContent.trim()] = li.textContent.slice(b.textContent.length).trim().slice(0, 200); });
    send('quote', { f });
  }).observe(done, { attributes: true, attributeFilter: ['hidden'] });
});

function allow() {
  if (here && (here.src !== 'Website' || !get(sessionStorage, FROM))) put(sessionStorage, FROM, JSON.stringify(here));
  if (!/^(AW|GT|G)-[A-Z0-9]{5,16}$/.test(TAG) || window.gtag || !own) return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('consent', 'default', { ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted', analytics_storage: 'granted' });
  window.gtag('js', new Date()); window.gtag('config', TAG);
  document.head.append(Object.assign(document.createElement('script'), { async: true, src: 'https://www.googletagmanager.com/gtag/js?id=' + TAG }));
}
function refuse() {
  put(sessionStorage, FROM, null);
  document.cookie.split(';').map(c => c.split('=')[0].trim()).filter(n => /^(_gcl|_ga|_gac)/.test(n)).forEach(n => ['', '; domain=.trustmoves.co.uk', '; domain=' + location.hostname].forEach(d => { document.cookie = n + '=; path=/; max-age=0' + d; }));
  if (window.gtag) location.reload();
}

const css = document.createElement('style');
css.textContent = '.tmc{position:fixed;left:12px;right:12px;margin:auto;max-width:640px;z-index:90;background:#fff;color:#16213d;border:2px solid #2a5fd0;border-radius:14px;padding:16px;box-shadow:0 14px 34px #0a1a4047;font:400 16px/1.45 "Public Sans",system-ui,sans-serif}.tmc p{margin:0 0 12px}.tmc a{color:#1f4aab}.tmc div{display:grid;grid-template-columns:1fr 1fr;gap:10px}.tmc button{min-height:46px;border-radius:10px;border:2px solid #2a5fd0;background:#2a5fd0;color:#fff;font:700 16px "Public Sans",system-ui,sans-serif;cursor:pointer}.tmc button:focus-visible,.tmc-again:focus-visible{outline:3px solid #d6a400;outline-offset:2px}.tm-trust{list-style:none;margin:1.4rem 0 0;padding:0;display:grid;gap:.6rem}.tm-trust li{position:relative;padding:0 0 0 1.9rem;margin:0;line-height:1.4}.tm-trust li::before{content:"";position:absolute;left:.35rem;top:.15rem;width:.42rem;height:.85rem;border:solid #d6a400;border-width:0 3px 3px 0;transform:rotate(42deg)}.tm-trust b{font-weight:700}.tmc-again{background:none;border:0;padding:0;color:inherit;font:inherit;text-decoration:underline;cursor:pointer}';
document.head.append(css);
let box = null;
function place() {
  if (!box) return; let up = 12;
  document.querySelectorAll('.sticky-bar,.sd-sticky').forEach(b => { const r = b.getBoundingClientRect(); if (r.height && getComputedStyle(b).position === 'fixed') up = Math.max(up, innerHeight - r.top + 10); });
  box.style.bottom = up + 'px';
}
function ask() {
  if (box) return;
  const root = (document.querySelector('a[href$="privacy.html"]') || {}).href || '/privacy.html';
  box = document.createElement('section'); box.className = 'tmc'; box.setAttribute('aria-label', 'Cookie choice');
  box.innerHTML = '<p>Can we use cookies? They tell us how you found us' + (TAG ? ' and let us show you TrustMoves ads on Google later' : '') + '. The site works the same either way. <a>Privacy policy</a></p><div><button type="button">No thanks</button><button type="button">Yes, that\'s OK</button></div>';
  box.querySelector('a').href = root;
  const [no, yes] = box.querySelectorAll('button');
  const pick = v => { choice = v; put(localStorage, KEY, v); box.remove(); box = null; v === 'yes' ? allow() : refuse(); };
  no.onclick = () => pick('no'); yes.onclick = () => pick('yes');
  document.body.append(box); place();
}
addEventListener('resize', place);
// Trust details beside every quote form. Update the rating line when the Google number changes.
const quote = document.querySelector('#quote-form'), side = quote && quote.previousElementSibling;
if (side) {
  const ul = document.createElement('ul'); ul.className = 'tm-trust';
  ul.innerHTML = [['5.0 stars on Google', 'from 16 reviews, December 2026'], ['Fully insured', 'public liability and goods in transit'], ['No deposit', 'you pay after your move'], ['Find us on', 'Google, Yell, FreeIndex and Facebook']].map(x => '<li><b>' + x[0] + '</b> ' + x[1] + '</li>').join('');
  side.append(ul);
}
const base = document.querySelector('.footer-base p:last-child');
if (base) { const b = Object.assign(document.createElement('button'), { type: 'button', className: 'tmc-again', textContent: 'Cookie choice' }); b.onclick = ask; base.append(' · ', b); }
if (choice === 'yes') allow(); else if (choice !== 'no') ask();
}
