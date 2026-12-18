"""End-to-end journeys in a real browser (optional).
Setup:  pip install playwright && python3 -m playwright install chromium
Run:    python3 tests/e2e.py
"""
import pathlib, sys, time
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
BAKERY = '[data-s="1"]'
fails = []
def ok(c, msg):
    print(('PASS  ' if c else 'FAIL  ') + msg)
    if not c: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1280, 'height': 900})
    errs, dialogs, reqs = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('dialog', lambda d: (dialogs.append(d.message), d.dismiss()))
    pg.on('request', lambda r: reqs.append(r.url))
    pg.goto(URL); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("navigator.clipboard.writeText=async t=>{window.__c=t}")

    # 1. Empty state
    pg.click('#go'); ok(pg.is_visible('#err') and not pg.is_visible('#out'), 'empty input shows a message, not a blank result')
    pg.fill('#in', 'asdf qwerty'); pg.click('#go'); ok(pg.is_visible('#none'), 'unrecognised text shows the "could not recognise" help')

    # 2. Main journey: sample -> review -> resolve -> readiness
    pg.click(BAKERY); ok('6 of 9' in pg.inner_text('#rd'), 'bakery sample: 6 of 9 confirmed')
    card = [i for i in range(9) if 'Definition of done' in pg.locator('.card').nth(i).inner_text()][0]
    pg.locator('.card').nth(card).locator('input').fill('Client signs off the homepage')
    ok('7 of 9' in pg.inner_text('#rd') and 'added by you' in pg.inner_text('#brief'), 'typing an answer resolves the card and updates the brief')
    pg.click('#go'); ok(pg.locator('.card').nth(card).locator('input').input_value() == 'Client signs off the homepage', 'analysing the same text twice keeps typed answers')

    # 3. Languages
    for lang, needle in (('hn', 'Aapne'), ('hi', 'आपने')):
        pg.select_option('#ql', lang); pg.click('#ce'); t = pg.evaluate('window.__c')
        ok(t.startswith('Subject:') and needle in t and 'You said' not in t, f'{lang}: email and questions are in the chosen language')
    pg.select_option('#ql', 'en'); pg.click('#ce'); ok('You said' in pg.evaluate('window.__c'), 'en: email is in English')
    pg.select_option('#ql', 'auto')

    # 4. Answer-back, twice, and a vague reply
    pg.click('[data-s="0"]'); pg.click('#ab summary')
    pg.fill('#rp', 'We need it live by 20 February, budget is ₹50,000. We are done when you approve the homepage.'); pg.click('#rb')
    ok('Resolved from the client' in pg.inner_text('#rr') and 'from client reply' in pg.inner_text('#brief'), 'reply resolves cards using the client\'s words')
    pg.click('#rb'); ok('Nothing new' in pg.inner_text('#rr') or 'already' in pg.inner_text('#rr'), 'matching the same reply twice is harmless')
    pg.fill('#rp', 'whatever works'); pg.click('#rb'); ok('Nothing new' in pg.inner_text('#rr') or 'already' in pg.inner_text('#rr'), 'vague reply changes nothing')

    # 5. Export
    with pg.expect_download() as d: pg.click('#dm')
    md = open(d.value.path(), encoding='utf-8').read()
    ok(md.startswith('# Project brief') and md.count('|') > 20 and '## Questions for the client' in md, 'markdown file downloads with table and questions')
    pg.evaluate("window.print=()=>{}"); pg.click('#pp'); pg.emulate_media(media='print')
    ok(pg.is_visible('#pv') and not pg.is_visible('#tool'), 'print view shows only the brief'); pg.emulate_media(media='screen')

    # 5b. Hosted-page behaviour: downloads/print may be blocked, and the app must say so
    ok(pg.evaluate("document.querySelector('#pv').innerText.includes('Key decisions')"), 'print view is already filled (Ctrl+P works without clicking)')
    pg.evaluate("window.claude={use:async()=>null}"); pg.click('#dm'); pg.wait_for_timeout(200)
    ok('not available' in pg.inner_text('#xs'), 'download blocked by host: shows a clear message')
    pg.evaluate("window.claude={use:async()=>({save:async o=>{window.__s=o}})}"); pg.click('#dm'); pg.wait_for_timeout(200)
    ok(pg.evaluate("window.__s && window.__s.filename") == 'project-brief.md' and '# Project brief' in pg.evaluate("window.__s.data"), 'download via host capability saves the markdown')
    pg.evaluate("delete window.claude; window.print=()=>{}"); pg.click('#pp'); pg.wait_for_timeout(1000)
    ok('Printing did not open' in pg.inner_text('#xs'), 'print blocked by host: shows a clear message')

    # 6. Refresh and Clear
    pg.reload(); pg.wait_for_timeout(200); ok(pg.is_visible('#out') and 'from client reply' in pg.inner_text('#brief') and 'Resolved from' in pg.inner_text('#rr') + pg.inner_text('#cards'), 'refresh restores the request, answers and reply')
    ok(pg.locator('#cards input').first.count() == 1, 'cards rebuilt after refresh')
    # Keyboard only: Tab to a highlight, press Enter, its card flashes
    pg.press('body', 'Home'); pg.focus('#req mark'); pg.keyboard.press('Enter')
    ok(pg.locator('.card.flash').count() == 1, 'highlights work from the keyboard')

    pg.click('#clr'); pg.reload(); pg.wait_for_timeout(200); ok(not pg.is_visible('#out') and pg.input_value('#in') == '', 'Clear removes saved state, refresh stays empty')

    # 7. Bad input: injection, huge, odd characters
    for name, t in (('html', '<img src=x onerror=alert(1)> need a website'), ('huge', 'build ' * 3000), ('emoji', '🙂 need a website by 5/3 🙂')):
        st = time.time(); pg.fill('#in', t); pg.click('#go'); dt = time.time() - st
        ok(dt < 10, f'{name} input handled in {dt:.2f}s')
    pg.fill('#in', '<img src=x onerror=alert(1)> need a website'); pg.click('#go')
    ok(pg.locator('#req img').count() == 0 and not dialogs, 'HTML in the request is shown as text, never run')

    # 8. Phone layout
    m = b.new_page(viewport={'width': 390, 'height': 844}); m.goto(URL); m.click(BAKERY)
    ok(m.evaluate('document.documentElement.scrollWidth') <= 390, 'no sideways scrolling at phone width')

    # 9. Keyboard-only journey: no mouse, only Tab / Enter / typing
    k = b.new_page(viewport={'width': 1280, 'height': 900}); kerr = []; k.on('pageerror', lambda e: kerr.append(str(e)))
    k.goto(URL); k.evaluate("localStorage.clear()"); k.reload(); k.wait_for_timeout(200)
    k.evaluate("navigator.clipboard.writeText=async t=>{window.__c=t}")
    def tab_to(js, limit=80):
        for _ in range(limit):
            k.keyboard.press('Tab')
            if k.evaluate(f"(()=>{{const a=document.activeElement;return !!a&&({js})}})()"): return True
        return False
    ok(tab_to("a.id==='in'"), 'keyboard: Tab reaches the request box')
    k.keyboard.type('We need a website by 5 March. Budget 10k. Should look modern.'); k.keyboard.press('Control+Enter'); k.wait_for_timeout(300)
    ok(k.is_visible('#out'), 'keyboard: Ctrl+Enter analyses the request')
    before = k.inner_text('#rd')
    ok(tab_to("a.matches('#cards input') && a.closest('.card').innerText.includes('Missing')"), 'keyboard: Tab reaches a Missing card')
    ok(k.evaluate("getComputedStyle(document.activeElement).outlineStyle!=='none'||getComputedStyle(document.activeElement).boxShadow!=='none'"), 'keyboard: the focused field has a visible focus style')
    k.keyboard.type('Client signs off'); k.wait_for_timeout(200)
    ok(k.inner_text('#rd') != before, 'keyboard: typing an answer updates readiness')
    ok(tab_to("a.id==='ce'"), 'keyboard: Tab reaches Copy as email'); k.keyboard.press('Enter'); k.wait_for_timeout(200)
    ok(k.evaluate('window.__c||""').startswith('Subject:'), 'keyboard: Enter copies the email')
    ok(tab_to("a.matches('#ab summary')"), 'keyboard: Tab reaches the answer-back section'); k.keyboard.press('Enter')
    ok(tab_to("a.id==='rp'"), 'keyboard: Tab reaches the reply box'); k.keyboard.type('We are done when the client approves the homepage.')
    ok(tab_to("a.id==='rb'"), 'keyboard: Tab reaches Match reply'); k.keyboard.press('Enter'); k.wait_for_timeout(200)
    ok('Resolved' in k.inner_text('#rr'), 'keyboard: Enter matches the reply')
    ok(tab_to("a.id==='dm'"), 'keyboard: Tab reaches Download .md')
    ok(not kerr, 'keyboard journey: no JavaScript errors')

    ok(not errs, 'no JavaScript errors'); ok(all(u.startswith(('file:', 'data:')) for u in reqs), 'no network requests (works offline)')
    b.close()
print('\n%d failed' % len(fails) if fails else '\nAll end-to-end checks passed'); sys.exit(1 if fails else 0)
