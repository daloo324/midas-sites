"""Builds the Midas HTML email templates (invoice, reminder, welcome).

Placeholders in {curly} braces are filled by the scheduled jobs, the same ones the
plain-text Settings bodies use. Output: build/<name>.html (template) and
build/preview-<name>.html (filled with sample data).
"""
import json, pathlib

IMG = "https://midas-launch.pages.dev/email/v2"  # Moonlight headers (Dec 2026); new path so caches never serve the old ones
# Moonlight palette. GOLD is for navy grounds and fills only; on white or mist, gold text is GOLD_INK.
NAVY, NAVY2, GOLD, GOLD_INK, CREAM, INK, MUTED, LINE = "#0b1e46", "#13285a", "#e4bc6a", "#7d5a1c", "#e9edf3", "#0b1e46", "#4a5878", "#d6dce7"
PANEL = "#f4f6fa"  # soft panel behind banking details
FONT = "Montserrat, 'Helvetica Neue', Arial, sans-serif"

def shell(title, header, preheader, body):
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>{title}</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
body{{margin:0;padding:0;background:{CREAM};}}
a{{color:{GOLD_INK};}}
@media (max-width:620px){{.c{{width:100%!important}} .px{{padding-left:22px!important;padding-right:22px!important}} .st td{{display:block!important;width:100%!important;padding:0 0 14px!important}} .hd{{height:auto!important}}}}
</style></head>
<body style="margin:0;padding:0;background:{CREAM};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;">{preheader}&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{CREAM};">
<tr><td align="center" style="padding:28px 12px;">
<table role="presentation" class="c" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid {LINE};">
<tr><td style="background:{NAVY};line-height:0;"><img class="hd" src="{IMG}/header-{header}.png" width="600" height="210" alt="Midas Media Solutions" style="display:block;width:100%;max-width:600px;height:auto;border:0;"></td></tr>
<tr><td class="px" style="padding:34px 44px 8px;font-family:{FONT};color:{INK};font-size:15px;line-height:1.65;">
{body}
</td></tr>
<tr><td style="background:{NAVY};padding:26px 44px 24px;font-family:{FONT};" class="px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td style="font-size:13px;line-height:1.6;color:#dfe4ee;">
<div style="font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:{GOLD};font-weight:600;margin-bottom:6px;">Midas Media Solutions</div>
Consistent content. Stronger brands.<br>
<a href="https://wa.me/26776513917" style="color:#ffffff;text-decoration:none;">WhatsApp +267 76 513 917</a> &nbsp;·&nbsp; <a href="mailto:info@midasmedia.co.bw" style="color:#ffffff;text-decoration:none;">info@midasmedia.co.bw</a>
</td></tr>
<tr><td style="padding-top:16px;border-top:1px solid {NAVY2};font-size:10.5px;line-height:1.5;color:#a9b4cc;">
Flynn Kagiso Holdings (Pty) Ltd t/a Midas Media Solutions · UIN BW00009286630<br><span style="color:{GOLD};font-style:italic;">Everything we touch turns to gold.</span>
</td></tr></table>
</td></tr>
</table>
</td></tr></table>
</body></html>"""

def p(t, extra=""):
    return f'<p style="margin:0 0 16px;{extra}">{t}</p>'

def button(label, href):
    return f"""<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:6px 0 26px;"><tr>
<td style="border-radius:999px;background:{GOLD};"><a href="{href}" style="display:inline-block;padding:15px 30px;font-family:{FONT};font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:{NAVY};text-decoration:none;border-radius:999px;">{label} &rarr;</a></td>
</tr></table>"""

def stats(items):
    cells = "".join(f"""<td valign="top" style="padding:0 10px 0 0;width:33%;">
<div style="font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:{MUTED};font-weight:600;margin-bottom:6px;">{k}</div>
<div style="font-size:{'24px' if i==0 else '15px'};font-weight:700;color:{GOLD_INK if i==0 else NAVY};line-height:1.2;">{v}</div></td>""" for i,(k,v) in enumerate(items))
    return f"""<table role="presentation" class="st" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{CREAM};border-radius:12px;margin:6px 0 24px;">
<tr><td style="padding:20px 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{cells}</tr></table></td></tr></table>"""

def bank():
    rows = [("Account name","{bank_account_name}"),("Bank","{bank_name}"),("Account no.","{bank_account_number}"),("Branch","{bank_branch}"),("Reference","{number}")]
    trs = "".join(f"""<tr><td style="padding:4px 14px 4px 0;font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:{MUTED};white-space:nowrap;">{k}</td>
<td style="padding:4px 0;font-size:14px;font-weight:600;color:{NAVY};">{v}</td></tr>""" for k,v in rows)
    return f"""<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-left:3px solid {GOLD_INK};background:{PANEL};border-radius:0 10px 10px 0;margin:0 0 26px;">
<tr><td style="padding:18px 22px;"><div style="font-size:14px;font-weight:700;color:{NAVY};margin-bottom:8px;">Banking details</div>
<table role="presentation" cellpadding="0" cellspacing="0" border="0">{trs}</table></td></tr></table>"""

def signoff(who):
    return p(f'Kind regards,<br><strong style="color:{NAVY};">{who}</strong><br><span style="color:{MUTED};">Midas Media Solutions</span>', "margin-bottom:28px;")

INVOICE = shell("Invoice {number}", "invoice", "Invoice {number} for {period}: {amount}, due {due_date}.",
    p("Good day,")
  + p("Your Midas Media invoice for <strong>{period}</strong> is ready. Thank you for growing with us.")
  + stats([("Amount due","{amount}"),("Due date","{due_date}"),("Invoice no.","{number}")])
  + button("View &amp; download invoice","{invoice_link}")
  + bank()
  + p("Please use <strong>{number}</strong> as your payment reference. Questions about this invoice? Just reply to this email or WhatsApp us.", f"color:{MUTED};font-size:14px;")
  + signoff("Accounts Dept"))

REMINDER = shell("Reminder: invoice {number}", "reminder", "A quick reminder: invoice {number} for {amount} was due on {due_date}.",
    p("Good day,")
  + p("A quick reminder that invoice <strong>{number}</strong> was due on <strong>{due_date}</strong>. If you've already paid, thank you, and please ignore this note.")
  + stats([("Amount due","{amount}"),("Was due","{due_date}"),("Invoice no.","{number}")])
  + button("View invoice","{invoice_link}")
  + bank()
  + p("If something's holding up payment, just reply and let us know. We're happy to help.", f"color:{MUTED};font-size:14px;")
  + signoff("Accounts Dept"))

STEP = lambda n,t,d: f"""<tr><td valign="top" style="padding:0 14px 16px 0;width:38px;"><div style="width:34px;height:34px;border-radius:50%;background:{GOLD};color:{NAVY};font-weight:700;font-size:14px;line-height:34px;text-align:center;">{n}</div></td>
<td valign="top" style="padding:0 0 16px;"><div style="font-weight:700;color:{NAVY};font-size:15px;">{t}</div><div style="color:{MUTED};font-size:14px;">{d}</div></td></tr>"""

WELCOME = shell("Welcome to Midas Media, {client}", "welcome", "Welcome aboard, {client}. Here's what happens next.",
    p("Good day,")
  + p("Welcome to Midas Media. We're delighted to be working with <strong>{client}</strong> on your <strong>{service}</strong>.")
  + f'<div style="font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:{GOLD_INK};font-weight:600;margin:8px 0 14px;">What happens next</div>'
  + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom:10px;">'
  + STEP(1,"Kick-off call","We'll contact you within one working day to book a short kick-off call.")
  + STEP(2,"Your first invoice","It follows in a separate email. After that, invoices go out on the 1st of each month.")
  + STEP(3,"Your brand comes first","We start with your brand kit and send it for your sign-off before any content goes live.")
  + "</table>"
  + "{questionnaire_block}"
  + stats([("Your client ref","{client_ref}"),("Package","{service}"),("Talk to us","+267 76 513 917")]).replace("font-size:24px","font-size:20px")
  + p("Please quote your client reference whenever you contact us. Questions? WhatsApp, call or simply reply to this email.", f"color:{MUTED};font-size:14px;")
  + signoff("The Midas Media team"))

QUOTE = shell("Your quote from Midas Media", "quote", "Your quote {number} from Midas Media, valid until {valid_until}.",
    p("Good day,")
  + p("Thank you for telling us about <strong>{client}</strong>. Based on your brief, here's what we recommend to get your brand looking its best.")
  + stats([("Once-off","{once_total}"),("Then monthly","{monthly_total}"),("Valid until","{valid_until}")])
  + button("View your quote","{quote_link}")
  + f'<div style="font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:{GOLD_INK};font-weight:600;margin:8px 0 14px;">How to accept</div>'
  + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-bottom:10px;">'
  + STEP(1,"Say yes","Reply to this email or WhatsApp us on +267 76 513 917.")
  + STEP(2,"Deposit invoice","We confirm your start date and send your deposit invoice.")
  + STEP(3,"Kick-off","We book a short kick-off call and get started on your brand.")
  + "</table>"
  + p("Questions, or want something adjusted? Just reply. We're happy to tailor it to you. Quote reference: <strong>{number}</strong>.", f"color:{MUTED};font-size:14px;")
  + signoff("The Midas Media team"))

QUESTIONNAIRE_BLOCK = button("Complete your brand questionnaire","{questionnaire_link}")

SAMPLE = {"client":"Tembo Bar","contact":"Othusitse Tembo","client_ref":"MM-2026-005","service":"Brand Starter","number":"MMS-INV-2701-04",
 "period":"January 2027","amount":"P3,250","due_date":"11 January 2027","invoice_link":"https://drive.google.com/",
 "bank_account_name":"Flynn Kagiso Holdings (Pty) Ltd","bank_name":"FNB","bank_account_number":"[sample]","bank_branch":"Pilane (Mochudi) · 288767",
 "questionnaire_link":"https://midasmedia.co.bw/brief/", "once_total":"P2,500","monthly_total":"P3,250/month","valid_until":"29 December 2026","quote_link":"https://drive.google.com/"}

def fill(t, d):
    for k,v in d.items(): t = t.replace("{"+k+"}", v)
    return t

if __name__ == "__main__":
    out = pathlib.Path("build"); out.mkdir(exist_ok=True)
    for name, t in [("invoice",INVOICE),("reminder",REMINDER),("welcome",WELCOME),("quote",QUOTE)]:
        (out/f"{name}.html").write_text(t)
        d = dict(SAMPLE);
        if name=="welcome": t = t.replace("{questionnaire_block}", fill(QUESTIONNAIRE_BLOCK, d))
        (out/f"preview-{name}.html").write_text(fill(t, d))
        print(name, len(t), "chars")
    (out/"questionnaire_block.html").write_text(QUESTIONNAIRE_BLOCK)
