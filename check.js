// BriefReady checks. No dependencies: run with `node tests/check.js` (or `npm test`).
// Loads the app's own script from index.html, so the tests always run the shipped code.
const fs = require('fs'), vm = require('vm'), path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const code = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).join('\n');
const dummy = new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.iterator ? function* () {} : k === Symbol.toPrimitive ? () => '' : dummy),
  apply: () => dummy, construct: () => dummy, set: () => true });
const ctx = vm.createContext({ document: dummy, window: dummy, navigator: dummy, localStorage: dummy,
  matchMedia: () => dummy, setTimeout: () => 0, requestAnimationFrame: () => 0, console });
vm.runInContext(code, ctx);
const run = t => { const F = vm.runInContext('analyse(' + JSON.stringify(t) + ')', ctx);
  return { F, type: vm.runInContext('curType', ctx) }; };
const get = (F, label) => F.find(f => f.label === label);
const REQ = {
  bakery: 'Hi, we run a small bakery in Raipur. We need a website with about, menu and contact pages, plus online ordering. Our photos are ready and we will write the text ourselves. Launch by 15 January, budget around ₹40,000. Should look clean and professional.',
  vague: 'Build a modern website quickly.',
  gym: 'Need an app for my gym ASAP. Something simple that members can use to book classes.',
  hinglish: 'Mujhe apni dukaan ke liye ek website chahiye, jaldi. Pages: home, about aur contact. Photos hum denge. Budget 30000 rupaye, 20 January tak.',
  hindi: 'वेबसाइट चाहिए, जल्दी। बजट 20000 है।',
  poster: 'Please design a poster. Budget is 5k. PDF and Instagram.',
  blog: 'Need a blog post about AI, 500 words, weekly.',
  aboutTrap: 'Tell me about your process. We need a website for our dentist clinic.',
  hedged: 'I want a website, not too expensive, maybe by next week or so.',
  mobile: 'We need an iOS and Android app with login and payments by 3/6. I will provide the logo. Make it modern.',
  nonsense: 'asdf qwerty',
  dateYear: 'We need a website by 5th March 2027.',
  dateIso: 'Need a website before 2027-03-05.',
  dateComma: 'Need an app by March 5, 2027, budget 10k.',
  overlap: 'We need a website, a website with a shop, and an app. Launch by 1 May.',
  dupPages: 'Need a website with home, home, about us and about us pages by 3/6 and 4/6.',
  logo: 'Please design a logo and a business card for my law firm. Need PNG and PDF, budget 8,000 rupees, by 12 April.',
  series: 'We want 8 blog posts about solar panels, one every week, friendly tone. Our team will send the photos.',
  foodApp: 'Build a food delivery app for Android and iOS with login, payments and order tracking. Budget ₹2 lakh, launch in 3 months.',
  hinglishApp: 'Hamein ek app chahiye gym ke liye, classes book karne ke liye. Budget 50k, 1 March tak.',
  messy: 'hey!! so basically we kinda need like a site?? idk maybe modern, whenever works' };
let pass = 0, fail = 0;
const ok = (c, msg) => { c ? pass++ : (fail++, console.log('FAIL  ' + msg)); };
// 1. Guarantees: quote integrity, no assumption leaks, determinism (every request)
for (const [name, t] of Object.entries(REQ)) {
  const { F } = run(t);
  for (const f of F) {
    for (const q of f.quotes || []) ok(t.slice(q.start, q.end) === q.text, `${name}/${f.label}: quote "${q.text}" is not at its stored position`);
    if (f.status === 'M') ok(!(f.quotes || []).length, `${name}/${f.label}: Missing item carries a quote`);
    if (f.status === 'C') ok((f.quotes || []).length > 0, `${name}/${f.label}: Confirmed without a quote`);
  }
  ok(JSON.stringify(run(t).F) === JSON.stringify(F), `${name}: result is not deterministic`);
}
// 2. Project types
for (const [name, type] of [['bakery', 'website'], ['gym', 'app'], ['poster', 'design'], ['blog', 'content'], ['mobile', 'app']])
  ok(run(REQ[name]).type === type, `${name}: expected type ${type}`);
// 3. Behaviour we fixed after testing
let r = run(REQ.bakery).F;
ok(get(r, 'Budget').status === 'C' && get(r, 'Budget').quotes[0].text === 'budget around ₹40,000', 'bakery: budget quote must not include trailing punctuation');
ok(get(r, 'Pages').status === 'C', 'bakery: pages in a list should be Confirmed');
ok(get(run(REQ.aboutTrap).F, 'Pages').status === 'M', '"Tell me about your process" must not count as a page');
ok(get(run(REQ.hedged).F, 'Timeline').status === 'U', 'hedged date must be Unclear');
ok(get(run(REQ.gym).F, 'Core features').quotes[0].text === 'book classes', 'gym: feature evidence should be "book classes"');
r = run(REQ.hinglish).F;
for (const l of ['Timeline', 'Pages', 'Content provider', 'Budget']) ok(get(r, l).status === 'C', `hinglish: ${l} should be Confirmed`);
ok(run(REQ.nonsense).F.every(f => f.status !== 'C'), 'nonsense input must confirm nothing');
// 3b. Dates: full quote including the year, ISO dates, hedged dates
const tq = (n) => get(run(REQ[n]).F, 'Timeline');
ok(tq('dateYear').status === 'C' && tq('dateYear').quotes[0].text === 'by 5th March 2027', 'date quote keeps the full year');
ok(tq('dateIso').status === 'C' && tq('dateIso').quotes[0].text === 'before 2027-03-05', 'ISO dates are recognised');
ok(tq('dateComma').quotes[0].text === 'by March 5, 2027', 'month-day-year dates are quoted in full');
ok(tq('overlap').quotes[0].text === 'by 1 May' && run(REQ.overlap).F[0].quotes.length > 0, 'repeated deliverable phrases still give valid quotes');
for (const [n, ty] of [['logo', 'design'], ['series', 'content'], ['foodApp', 'app'], ['hinglishApp', 'app']]) ok(run(REQ[n]).type === ty, `${n}: expected type ${ty}`);
ok(run(REQ.messy).F.filter(f => f.status === 'C').length <= 1, 'a messy, vague message confirms almost nothing');
// 4. Answer-back loop: only the client's own words, only open items
const setF = (t, l) => vm.runInContext(`F=analyse(${JSON.stringify(t)});txt=${JSON.stringify(t)};LSEL=${JSON.stringify(l || 'auto')};0`, ctx);
setF(REQ.vague);
const reply = 'We need it live by 20 February, budget is ₹50,000, pages are home, menu and contact. Something like apple.com would be great.';
const rm = vm.runInContext(`replyMatches(${JSON.stringify(reply)})`, ctx);
ok(rm.length >= 3, 'reply should resolve several open items');
for (const m of rm) for (const [a, b] of m.spans) ok(reply.slice(a, b) && m.text.includes(reply.slice(a, b)), `reply match "${m.text}" is not the client's words`);
ok(!rm.some(m => vm.runInContext(`done(F[${m.i}])`, ctx)), 'reply must not touch items that are already confirmed');
ok(vm.runInContext(`replyMatches('whatever works, asap')`, ctx).length === 0, 'a vague reply must resolve nothing');
// 5. Question language: Hinglish and Hindi
setF(REQ.vague, 'hn'); ok(vm.runInContext('F.filter(f=>!done(f)).map(qText).every(q=>!/^(What|Which|Who|How|Do) /.test(q))', ctx), 'hinglish questions should not be English');
ok(vm.runInContext('qText(F[1])', ctx).startsWith('Aapne'), 'hinglish vague question prefix');
setF(REQ.vague, 'hi'); ok(/[\u0900-\u097F]/.test(vm.runInContext('qText(F[2])', ctx)), 'hindi questions use Devanagari');
setF(REQ.hindi); ok(vm.runInContext('lang()', ctx) === 'hi', 'Devanagari request is detected as Hindi'); 
setF(REQ.hinglish); ok(vm.runInContext('lang()', ctx) === 'hn', 'Hinglish request is detected as Hinglish');
setF(REQ.bakery); ok(vm.runInContext('lang()', ctx) === 'en', 'English request stays English');
console.log(`${pass} checks passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
