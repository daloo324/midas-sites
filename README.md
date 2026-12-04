# midas-sites

Static sites for Midas Media Solutions, hosted on Cloudflare Pages.

| Folder | Cloudflare Pages project | Live address |
|---|---|---|
| `launch/` | midas-launch | https://launch.midasmedia.co.bw |
| `brief/` | midas-brief | https://brief.midasmedia.co.bw |

No build step: each project serves its folder as-is (build command empty, output directory = the folder).
`brief/` posts to Web3Forms (form "Midas Brand Discovery"), which emails each brief to info@midasmedia.co.bw for the onboarding job.

Until the CNAME records for launch./brief.midasmedia.co.bw are added at Hostinger, the launch page's survey button points to https://midas-brief.pages.dev/. Switch it to https://brief.midasmedia.co.bw/ once that address works.
