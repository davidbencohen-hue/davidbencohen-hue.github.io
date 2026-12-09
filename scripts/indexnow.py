#!/usr/bin/env python3
"""Submit changed URLs to IndexNow (shared by Bing, Yandex, Seznam, Naver, Yep and others).
Usage: python3 scripts/indexnow.py            -> URLs in data/changed-urls.txt
       python3 scripts/indexnow.py --all      -> every URL in sitemap.xml"""
import json, re, sys, urllib.request, urllib.error
site = json.load(open("data/site.json"))["site"]
key, host = site["indexNowKey"], site["url"].split("//")[1].rstrip("/")
if "--all" in sys.argv:
    urls = re.findall(r"<loc>(.*?)</loc>", open("sitemap.xml").read())
else:
    urls = [u.strip() for u in open("data/changed-urls.txt") if u.strip()]
print(f"{len(urls)} URL(s) to submit", flush=True)
if not urls:
    sys.exit(0)
body = json.dumps({"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow accepted:", r.status, flush=True)
except urllib.error.HTTPError as e:
    print("IndexNow refused:", e.code, e.read()[:300], flush=True)
    sys.exit(1 if e.code not in (429,) else 0)
