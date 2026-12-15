"""Render the Midas Media client rate card (one A4 page) from ratecard.json.

Usage: python3 render_ratecard.py ratecard.json out.pdf
Needs base/ (moonlight.css, fonts, logos) next to this file. A price of null prints "Quoted on request".
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
esc = lambda s: html.escape(str(s or ""))


def pula(x):
    return "P{:,}".format(int(x)) if float(x) == int(x) else "P{:,.2f}".format(float(x))


def price_html(it):
    if it.get("price") is None:
        return '<div class="price ask">Quoted on request</div>'
    per = '<span>/month</span>' if it.get("billing") == "monthly" else '<span>once-off</span>'
    return '<div class="price">{}{}</div>'.format(pula(it["price"]), per)


def build(d):
    groups = []
    for g in d["groups"]:
        rows = "".join(
            '<div class="svc"><div class="l"><h3>{}</h3><p>{}</p><p class="t">{}</p></div><div class="r">{}</div></div>'
            .format(esc(it["service"]), esc(it["desc"]), esc(it.get("terms", "")), price_html(it))
            for it in g["items"])
        groups.append('<section class="grp"><div class="gh"><div class="eyebrow">{}</div><div class="gn">{}</div></div>{}</section>'
                      .format(esc(g["name"]), esc(g.get("note", "")), rows))
    words = esc(d.get("title", "Rate card")).split()
    head = " ".join(words[:-1]) + (" " if len(words) > 1 else "") + "<em>" + words[-1] + "</em>"
    tex = ('<svg class="tex" viewBox="0 0 793.7 300" preserveAspectRatio="none"><defs><pattern id="k" width="40.06" height="40.06" patternUnits="userSpaceOnUse">'
           '<path style="fill:var(--tex)" transform="scale(.29378,-.29378)" d="M0 0V-122.742H13.636V-13.638H109.092V-81.828H68.182V-68.19H95.455V-27.276H27.273V-122.742H136.364V-109.104H40.91V-40.914H81.818V-54.552H54.545V-95.466H122.728V0Z"/>'
           '</pattern></defs><rect width="793.7" height="300" fill="url(#k)"/></svg>')
    return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Midas Media rate card</title>
<link rel="stylesheet" href="base/moonlight.css"><style>
html,body{{height:297mm}}
.band{{height:74mm}}
.top{{display:flex;justify-content:space-between;align-items:flex-start}}
.top .eff{{text-align:right}} .top .eff .v{{font-weight:600;font-size:9pt;margin-top:1.6mm;color:var(--starlight)}}
.band .eyebrow{{margin-top:11mm}}
h1.display{{font-size:36pt;margin-top:3mm}}
.band .lead{{margin-top:2.5mm}}
.body{{padding:7mm 18mm 0}}
.grp{{margin-bottom:5mm}}
.gh{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:2mm}}
.gn{{font-size:7pt;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--slate)}}
.svc{{display:grid;grid-template-columns:1fr 44mm;gap:6mm;padding:3.4mm 0;border-bottom:1px solid var(--navy-15)}}
.svc:last-child{{border-bottom:0}}
.svc h3{{font-weight:700;font-size:10.5pt;color:var(--navy)}}
.svc p{{font-size:8.2pt;line-height:1.5;color:var(--slate);margin-top:1mm}}
.svc p.t{{font-size:7.2pt;color:var(--ink-55)}}
.price{{text-align:right;font-weight:700;font-size:15pt;color:var(--navy)}}
.price span{{display:block;font-weight:600;font-size:6.4pt;letter-spacing:.24em;text-transform:uppercase;color:var(--gold-ink);margin-top:1mm}}
.price.ask{{font-size:9pt;color:var(--slate);padding-top:1.5mm}}
.offer{{display:flex;gap:4mm;align-items:center;background:var(--navy);color:var(--starlight);border-radius:5mm;padding:4mm 6mm;font-size:8.6pt;line-height:1.5}}
.offer b{{color:var(--gold)}}
.cta{{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:4mm}}
.cta .card{{padding:3.6mm 5mm}}
.fine{{font-size:6.8pt;color:var(--ink-55);margin-top:3mm;line-height:1.5}}
</style></head><body><div class="page">
<section class="band">{tex}
<div class="top"><div class="lockup"><img src="base/logos/lockup-on-navy.svg" alt="Midas Media Solutions"><div class="sub">MEDIA SOLUTIONS</div></div>
<div class="eff"><div class="label">Effective</div><div class="v">{eff}</div></div></div>
<div class="eyebrow">Services &amp; prices</div><h1 class="display">{head}</h1><p class="lead">{lead}</p></section>
<section class="body">{groups}
<div class="offer"><div><b>Launch offer.</b> {offer}</div></div>
<div class="cta"><div class="card"><div class="label">Call / WhatsApp</div><b>+267 76 513 917</b></div>
<div class="card"><div class="label">Email</div><b>info@midasmedia.co.bw</b></div></div>
<p class="fine">{fine}</p></section>
<footer class="foot"><span>Midas Media · Rate card</span><span class="r">Flynn Kagiso Holdings (Pty) Ltd t/a Midas Media Solutions · UIN BW00009286630</span></footer>
</div></body></html>""".format(tex=tex, eff=esc(d["effective"]), head=head, lead=esc(d["lead"]), groups="".join(groups),
                                offer=esc(d["offer"].replace("Launch offer: ", "")), fine=esc(d["fine"]))


def render(d, out):
    from playwright.sync_api import sync_playwright
    tmp = os.path.join(HERE, "_rc.html")
    open(tmp, "w", encoding="utf-8").write(build(d))
    with sync_playwright() as p:
        kw = {"executable_path": "/usr/bin/google-chrome"} if os.path.exists("/usr/bin/google-chrome") else {}
        b = p.chromium.launch(**kw); pg = b.new_page(); pg.goto("file://" + tmp)
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.pdf(path=out, format="A4", print_background=True, prefer_css_page_size=True, margin={k: "0" for k in ("top", "right", "bottom", "left")})
        b.close()
    os.remove(tmp)


if __name__ == "__main__":
    render(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
    print("ok", sys.argv[2])
