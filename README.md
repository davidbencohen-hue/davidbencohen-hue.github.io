# davidbencohen.com

Generated from one file: **`data/site.json`**. Edit it (or a template), push, and the Build workflow regenerates:

- `/` home (iPadOS-style live Home Screen, `templates/home.html`) plus `/index.md`
- `/<app>/` landing pages with JSON-LD (MobileApplication, FAQPage, BreadcrumbList), Smart App Banner, `rel=alternate` (Markdown) and `rel=describedby` (llms.txt) links
- `/<app>/index.md`, `/<app>/llms.txt`, `/llms.txt`, `/llms-full.txt`, `/apps.json`
- `sitemap.xml` (lastmod only moves when a page really changes), `robots.txt` (AI search and AI training crawlers in separate groups; training follows `site.allowAiTraining`)
- the IndexNow key file

After each GitHub Pages deploy, **After deploy** pings IndexNow with the changed URLs and checks that every discovery file returns 200 to Google, Bing, OpenAI, Anthropic, Perplexity and Apple crawlers. It also runs weekly; a failure emails the repo owner.

Add an app: add an entry to `apps` with `"released": false` (noindex "coming soon" page), flip to `true` with its App Store facts when it ships. Privacy and support pages are hand-written and never touched by the build.

Run locally: `python3 scripts/build.py`.
