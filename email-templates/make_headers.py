import asyncio
from playwright.async_api import async_playwright
HEADERS = {
 "invoice":  ("INVOICE · MIDAS MEDIA", "Your monthly", "invoice"),
 "reminder": ("PAYMENT REMINDER", "A friendly", "reminder"),
 "welcome":  ("WELCOME ABOARD", "Welcome to", "Midas"),
 "quote":    ("YOUR PROPOSAL", "Your brand", "quote"),
}
TPL = """<!doctype html><html><head><style>
@font-face{font-family:Greconian;src:url(fonts/Greconian.ttf)}
@font-face{font-family:Montserrat;font-weight:500;src:url(fonts/Montserrat-Medium.ttf)}
html,body{margin:0;width:600px;height:210px;background:#0b1e46;overflow:hidden}
.wrap{position:relative;width:600px;height:210px}
.tex{position:absolute;inset:0;width:600px;height:210px}
.lock{position:absolute;left:36px;top:28px;height:38px}
.sub{position:absolute;left:69px;top:51px;font:500 7.2px Montserrat;letter-spacing:.26em;color:#e4bc6a}
.eye{position:absolute;left:36px;top:104px;font:500 10px Montserrat;letter-spacing:.3em;color:#e4bc6a;display:flex;align-items:center;gap:10px}
.eye i{display:inline-block;width:28px;height:1px;background:#e4bc6a}
h1{position:absolute;left:34px;top:122px;margin:0;font:400 40px/1.04 Greconian;color:#eef1f7;white-space:nowrap}
h1 b{font-weight:400;color:#e4bc6a}
.rule{position:absolute;left:0;right:0;bottom:0;height:4px;background:#e4bc6a}
</style></head><body><div class="wrap">
<svg class="tex" viewBox="0 0 600 210" preserveAspectRatio="none"><defs><pattern id="k" width="40.06" height="40.06" patternUnits="userSpaceOnUse"><path fill="#0f2451" transform="scale(.29378,-.29378)" d="M0 0V-122.742H13.636V-13.638H109.092V-81.828H68.182V-68.19H95.455V-27.276H27.273V-122.742H136.364V-109.104H40.91V-40.914H81.818V-54.552H54.545V-95.466H122.728V0Z"/></pattern></defs><rect width="600" height="210" fill="url(#k)"/></svg>
<img class="lock" src="lockup.svg"><div class="sub">MEDIA SOLUTIONS</div>
<div class="eye"><i></i>{eye}</div>
<h1>{a} <b>{b}</b></h1><div class="rule"></div></div></body></html>"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width":600,"height":210}, device_scale_factor=2)
        for k,(eye,a,bb) in HEADERS.items():
            open(f"build/h_{k}.html","w").write(TPL.replace("{eye}",eye).replace("{a}",a).replace("{b}",bb))
            await pg.goto(f"file://{__import__('os').path.abspath('build')}/h_{k}.html"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f"build/header-{k}.png")
        await b.close()
asyncio.run(main())
