"""Fill a Midas email template.

Usage: python3 -I fill_email.py <template.html> <values.json> <out.html>
values.json maps placeholder names (without braces) to plain-text values,
e.g. {"client": "Tembo Bar", "amount": "P3,250"}. Values are HTML-escaped.
For welcome.html, pass "questionnaire_link" to include the questionnaire button,
or leave it out / empty to drop the button.
Exits non-zero if any {placeholder} is left unfilled.
"""
import html, json, os, re, sys

tpl_path, vals_path, out_path = sys.argv[1:4]
t = open(tpl_path, encoding="utf-8").read()
vals = json.load(open(vals_path, encoding="utf-8"))
here = os.path.dirname(os.path.abspath(tpl_path))
if "{questionnaire_block}" in t:
    link = (vals.get("questionnaire_link") or "").strip()
    block = open(os.path.join(here, "questionnaire_block.html"), encoding="utf-8").read() if link else ""
    t = t.replace("{questionnaire_block}", block)
for k, v in vals.items():
    t = t.replace("{" + k + "}", html.escape(str(v), quote=True))
left = sorted(set(re.findall(r"\{[a-z_]+\}", t)))
if left:
    sys.exit("Unfilled placeholders: " + ", ".join(left))
open(out_path, "w", encoding="utf-8").write(t)
print(f"ok {len(t)} chars -> {out_path}")
