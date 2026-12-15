"""Render a Midas Media invoice or quote (one A4 page) from JSON.

Usage: python3 render_invoice.py data.json out.pdf
Assets (template.html, lockup.svg, fonts/) sit next to this file.

Common keys:
  doc_type   "invoice" (default) or "quote"
  number, date, client, contact, email, client_ref, phone (optional)
  heading    optional; default "Your invoice" / "Your quote"; the last word is printed in gold
  lead       optional one-line summary under the heading
  items      [{"item": "Brand Starter", "details": "...", "qty": 1, "unit_price": 3250, "billing": "once"|"monthly"}]
             ("billing" only matters on quotes; invoices treat every line as payable now)
Invoice keys: due_date, period, bank_account_name, bank_name, bank_account_number, bank_branch
Quote keys:   valid_until, terms (list of short strings), accept_note (optional)
"""
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def pula(x):
    x = float(x)
    return "P{:,.2f}".format(x) if x != int(x) else "P{:,}".format(int(x))


def esc(s):
    return html.escape(str(s or ""))


def build_html(d):
    quote = d.get("doc_type", "invoice") == "quote"
    items = d["items"]
    once = monthly = 0.0
    rows = []
    for n, it in enumerate(items, 1):
        qty = float(it.get("qty", 1))
        amt = qty * float(it["unit_price"])
        is_monthly = quote and it.get("billing") == "monthly"
        if is_monthly:
            monthly += amt
        else:
            once += amt
        details = esc(it.get("details", ""))
        if qty != 1:
            q = int(qty) if qty == int(qty) else qty
            details += (" · " if details else "") + "{} × {}".format(q, pula(it["unit_price"]))
        amount = pula(amt) + ("<span style=\"font-weight:500\">/mo</span>" if is_monthly else "") if amt else "Included"
        rows.append('<tr><td class="n">{:02d}</td><td class="item">{}</td><td class="desc">{}</td><td class="amt">{}</td></tr>'
                    .format(n, esc(it.get("item", "")), details, amount))
    total = once + monthly
    words = (d.get("heading") or ("Your quote" if quote else "Your invoice")).split()
    heading_html = esc(" ".join(words[:-1])) + (" " if len(words) > 1 else "") + "<em>" + esc(words[-1]) + "</em>"
    if quote:
        lead = d.get("lead") or "Thank you for considering Midas Media."
    else:
        lead = d.get("lead") or ("{} for {}.".format(items[0].get("item", ""), d["period"]) if d.get("period") and len(items) == 1 else "Thank you for working with Midas.")
    billed = ["<b>{}</b>".format(esc(d.get("contact") or d["client"]))]
    if d.get("contact"):
        billed.append(esc(d["client"]))
    for k in ("phone", "email"):
        if d.get(k):
            billed.append(esc(d[k]))
    if d.get("client_ref"):
        billed.append("Client ref " + esc(d["client_ref"]))

    if quote:
        if once and monthly:
            big_total, big_sub = pula(once), '<div class="sub2">+ {}/month</div>'.format(pula(monthly))
            foot = ('<tr><td></td><td colspan="2">Once-off total</td><td>{}</td></tr>'
                    '<tr><td></td><td colspan="2" class="per">Then monthly</td><td>{}/mo</td></tr>').format(pula(once), pula(monthly))
        elif monthly:
            big_total, big_sub = pula(monthly) + "/mo", ""
            foot = '<tr><td></td><td colspan="2">Monthly total</td><td>{}/mo</td></tr>'.format(pula(monthly))
        else:
            big_total, big_sub = pula(once), ""
            foot = '<tr><td></td><td colspan="2">Total</td><td>{}</td></tr>'.format(pula(once))
        terms = "".join("<li>{}</li>".format(esc(t)) for t in d.get("terms", [])[:4])
        accept = d.get("accept_note") or ("To accept, simply reply to this email or WhatsApp <b>+267 76 513 917</b>. "
                                          "We'll confirm your start date and send your deposit invoice.")
        payment_html = ('<div class="bank rule-left"><h3>Terms</h3><ul class="terms dots">{}</ul></div>'
                        '<p class="due">This quote is valid until <b>{}</b>. {}</p>').format(
                            terms, esc(d["valid_until"]), accept if d.get("accept_note") is None else esc(accept))
        labels = dict(doc_name="Quote", lbl_no="Quote no.", eyebrow="Quote · " + esc(d["date"]), lbl_to="Prepared for",
                      lbl_date="Quote date", lbl_due="Valid until", lbl_total="Total", due_date=esc(d["valid_until"]),
                      from_html="<b>The Midas Media team</b><br>Midas Media Solutions")
    else:
        big_total, big_sub = pula(total), ""
        foot = '<tr><td></td><td colspan="2">Total due</td><td>{}</td></tr>'.format(pula(total))
        payment_html = """    <div class="bank rule-left">
      <h3>Banking details</h3>
      <div class="grid">
        <div class="label">Account name</div><div class="v">{a}</div>
        <div class="label">Bank</div><div class="v">{b}</div>
        <div class="label">Account no.</div><div class="v">{c}</div>
        <div class="label">Branch</div><div class="v">{br}</div>
        <div class="label">Reference</div><div class="v">{n}</div>
      </div>
    </div>

    <p class="due">Please pay by <b>{due}</b> and use <b>{n}</b> as your reference. Questions about this invoice? WhatsApp or call <b>+267 76 513 917</b>.</p>""".format(
            a=esc(d["bank_account_name"]), b=esc(d["bank_name"]), c=esc(d["bank_account_number"]), br=esc(d["bank_branch"]),
            n=esc(d["number"]), due=esc(d["due_date"]))
        labels = dict(doc_name="Invoice", lbl_no="Invoice no.", eyebrow="Invoice · " + esc(d.get("period", "")), lbl_to="Billed to",
                      lbl_date="Invoice date", lbl_due="Due date", lbl_total="Amount due", due_date=esc(d["due_date"]),
                      from_html="<b>Accounts Dept</b><br>Midas Media Solutions")
    vals = dict(labels)
    vals.update({
        "number": esc(d["number"]), "date": esc(d["date"]), "client": esc(d["client"]),
        "contact_line": (esc(d["contact"]) + "<br>") if d.get("contact") else "",
        "heading_html": heading_html, "lead": esc(lead), "rows": "".join(rows),
        "big_total": big_total, "big_sub": big_sub, "foot_rows": foot, "payment_html": payment_html,
        "billed_to_html": "<br>".join(billed), "layout": ("compact quote" if quote else ("compact" if len(items) > 3 else "")),
    })
    out = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    for k, v in vals.items():
        out = out.replace("{{" + k + "}}", v)
    return out, total


def render(d, pdf_path):
    if len(d["items"]) > 7:
        raise SystemExit("More than 7 line items will not fit on one page: split the document or group items.")
    from playwright.sync_api import sync_playwright
    page_html, total = build_html(d)
    tmp = os.path.join(HERE, "_doc.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(page_html)
    with sync_playwright() as p:
        kw = {"executable_path": "/usr/bin/google-chrome"} if os.path.exists("/usr/bin/google-chrome") else {}
        browser = p.chromium.launch(**kw)
        page = browser.new_page()
        page.goto("file://" + tmp)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(300)
        page.pdf(path=pdf_path, format="A4", print_background=True, prefer_css_page_size=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        browser.close()
    os.remove(tmp)
    return total


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    t = render(data, sys.argv[2])
    print("ok", sys.argv[2], pula(t))
