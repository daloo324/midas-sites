# midas-sites

Static sites for Midas Media Solutions, hosted on Cloudflare Pages.

| Folder | Cloudflare Pages project | Live address |
|---|---|---|
| `launch/` | midas-launch | https://launch.midasmedia.co.bw |
| `brief/` | midas-brief | https://brief.midasmedia.co.bw |
| `website/` | midasmedia | https://midasmedia.pages.dev (temporary) |

No build step: each project serves its folder as-is (build command empty, output directory = the folder).
`brief/` posts to Web3Forms (form "Midas Brand Discovery"), which emails each brief to info@midasmedia.co.bw for the onboarding job.

Until the CNAME records for launch./brief.midasmedia.co.bw are added at Hostinger, the launch page's survey button points to https://midas-brief.pages.dev/. Switch it to https://brief.midasmedia.co.bw/ once that address works.

`website/` is a temporary static build of daloo324/midasmedia2026 (commit 0e41eb8), built with `output: "export"`. It is marked noindex so Google doesn't index it twice. Remove it once the developer puts the real site on midasmedia.co.bw.

`email-templates/` holds the source of the branded client emails (invoice, reminder, welcome). The jobs read them from midas-email-templates.zip in the Drive System folder; after editing, rebuild with make_emails.py, re-zip and replace that file. Header images are served from `launch/email/v2/` (Moonlight, Dec 2026; the old-brand ones stay in `launch/email/` for emails already sent). Rebuild headers with make_headers.py (needs fonts/ and lockup.svg in build/).

`document-renderer/` is the source of midas-invoice-bundle.zip (invoice and quote PDFs). It links the shared Moonlight document base, `base/moonlight.css`, which every Midas PDF uses. Fonts are not committed; the zip in the Drive System folder includes them under base/fonts/.

`ratecard-renderer/` is the source of midas-ratecard-bundle.zip (the one-page client rate card). Edit ratecard.json, then render with the same base/ folder.

All pages and documents use the Moonlight palette (Dec 2026): navy #0b1e46, gold #e4bc6a (on navy only), gold-ink #7d5a1c (gold on light grounds), mist #e9edf3, starlight #eef1f7, slate #4a5878. Headings Greconian, body Montserrat.
