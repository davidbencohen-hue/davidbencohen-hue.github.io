#!/usr/bin/env python3
"""Check that every public discovery file returns HTTP 200 to search engines and AI crawlers."""
import json, re, sys, urllib.request
site = json.load(open("data/site.json"))
base = site["site"]["url"]
urls = re.findall(r"<loc>(.*?)</loc>", open("sitemap.xml").read())
urls += [f"{base}/{p}" for p in ("llms.txt", "llms-full.txt", "index.md", "robots.txt", "sitemap.xml", "apps.json", site["site"]["indexNowKey"] + ".txt")]
urls += [f"{base}/{a['slug']}/{f}" for a in site["apps"] if a.get("released") for f in ("index.md", "llms.txt")]
agents = ["Mozilla/5.0", "Googlebot/2.1", "bingbot/2.0", "OAI-SearchBot/1.0", "GPTBot/1.1", "ClaudeBot/1.0",
          "Claude-SearchBot/1.0", "PerplexityBot/1.0", "Applebot/0.1"]
bad = []
for u in sorted(set(urls)):
    for ua in agents:
        try:
            code = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": ua}), timeout=20).status
        except Exception as e:
            code = getattr(e, "code", str(e))
        if code != 200:
            bad.append(f"{code} {u} ({ua})")
print(f"Checked {len(set(urls))} URLs x {len(agents)} crawlers: {len(bad)} problem(s)")
print("\n".join(bad))
sys.exit(1 if bad else 0)
