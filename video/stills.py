"""Writes cover.png and the four screenshots for the writeup. Needs the app on http://127.0.0.1:8137."""
from playwright.sync_api import sync_playwright
APP = 'http://127.0.0.1:8137/'
COVER = '''<!DOCTYPE html><meta charset="utf-8"><style>@font-face{font-family:Schibsted;src:url(/fonts/schibsted-var.woff2);font-weight:400 900}
*{box-sizing:border-box;margin:0}body{width:1600px;height:800px;background:#f1f5f2;font:600 44px/1.3 Schibsted;color:#17211d;display:grid;grid-template-columns:800px 1fr;align-items:center;padding:0 90px;gap:60px}
h1{font-size:136px;line-height:1;letter-spacing:-.035em;font-weight:790;white-space:nowrap}h2{font-size:52px;font-weight:600;color:#0c5a45;margin:22px 0 44px}p{font-weight:500;max-width:700px;text-wrap:balance}</style>
<div><h1>Double Bowl</h1><h2>A match that proves itself</h2><p>A sponsor doubles small gifts to the pets likely to wait longest, and learns how many it really caused.</p></div>
<svg viewBox="0 0 560 330" width="600" style="justify-self:end"><defs><path id="b" d="M10 40h240l-34 150a16 16 0 0 1-16 12H60a16 16 0 0 1-16-12z"/><clipPath id="c"><use href="#b"/></clipPath></defs>
<g id="one"><use href="#b" fill="#dbe4df"/><g clip-path="url(#c)"><rect y="78" width="260" height="140" fill="#0c5a45"/></g><path d="M4 40h252" stroke="#17211d" stroke-width="9" stroke-linecap="round"/></g>
<g transform="translate(296 0)"><use href="#b" fill="#dbe4df"/><g clip-path="url(#c)"><rect y="78" width="260" height="140" fill="#f0b429"/></g><path d="M4 40h252" stroke="#17211d" stroke-width="9" stroke-linecap="round"/></g>
<g font-family="Schibsted" text-anchor="middle" fill="#17211d"><text x="130" y="262" font-size="42" font-weight="750">RM10</text><text x="426" y="262" font-size="42" font-weight="750">RM10</text><text x="130" y="300" font-size="28" font-weight="500">from you</text><text x="426" y="300" font-size="28" font-weight="500">from the sponsor</text></g></svg>'''
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome'); c = b.new_context(viewport=dict(width=1600, height=800), reduced_motion='reduce'); g = c.new_page()
    c.route('**/__cover', lambda r: r.fulfill(content_type='text/html', body=COVER)); g.goto(APP + '__cover'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300); g.screenshot(path='cover.png'); c.close()
    c = b.new_context(viewport=dict(width=1280, height=760), device_scale_factor=2, reduced_motion='reduce'); g = c.new_page()
    def shot(name): g.wait_for_timeout(300); g.screenshot(path=name)
    g.goto(APP); g.wait_for_selector('#pets .pet'); g.click('[data-arm=match]'); g.evaluate('document.activeElement.blur(); scrollTo(0, 0)'); shot('1-give.png')
    g.goto(APP + 'rescuer.html'); g.wait_for_selector('#out .big'); shot('2-rescuer.png')
    g.goto(APP + 'sponsor.html'); g.evaluate('document.querySelector(".cols").scrollIntoView()'); shot('3-sponsor.png')
    g.click('#stress'); g.evaluate('document.activeElement.blur(); document.querySelector("#stress").closest("section").scrollIntoView()'); shot('4-stress-test.png')
    b.close()
