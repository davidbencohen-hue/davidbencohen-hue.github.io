#!/usr/bin/env python3
"""Weekly: compare the live App Store (Apple's public lookup API) with data/site.json.
Writes data/appstore-snapshot.json and prints a Markdown report of anything that changed.
Exit code 0 always; the workflow opens an issue when the report is not empty."""
import hashlib, json, urllib.request
site = json.load(open("data/site.json"))
dev = site["site"]["developerUrl"].rstrip("/").split("id")[-1]
def look(q):
    with urllib.request.urlopen(f"https://itunes.apple.com/lookup?{q}&country=us", timeout=30) as r:
        return json.load(r)["results"]
live = {str(x["trackId"]): x for x in look(f"id={dev}&entity=software") if x.get("wrapperType") == "software"}
known = {a.get("appStoreId"): a for a in site["apps"] if a.get("appStoreId")}
try:
    old = json.load(open("data/appstore-snapshot.json"))
except FileNotFoundError:
    old = {}
snap, report = {}, []
for tid, x in live.items():
    s = {"name": x.get("trackName"), "version": x.get("version"), "price": x.get("formattedPrice"),
         "minOS": x.get("minimumOsVersion"), "genre": x.get("primaryGenreName"),
         "devices": sorted(set(d.split("-")[0] for d in x.get("supportedDevices", []))),
         "descriptionHash": hashlib.sha256((x.get("description") or "").encode()).hexdigest()[:12],
         "url": x.get("trackViewUrl", "").split("?")[0],
         # Shown on the site's App Store-style app pages.
         "seller": x.get("sellerName") or x.get("artistName"), "age": x.get("contentAdvisoryRating"),
         "sizeMB": round((int(x.get("fileSizeBytes") or 0)) / 1e6, 1), "languages": x.get("languageCodesISO2A", []),
         "releaseNotes": x.get("releaseNotes"), "versionDate": (x.get("currentVersionReleaseDate") or "")[:10],
         "rating": x.get("averageUserRating"), "ratings": x.get("userRatingCount")}
    snap[tid] = s
    if tid not in known:
        report.append(f"- **New app live:** {s['name']} ({s['url']}). Add it to data/site.json as released.")
        continue
    o = old.get(tid)
    if o:
        for k in ("name", "version", "price", "minOS", "genre", "devices", "descriptionHash"):
            if o.get(k) != s.get(k):
                report.append(f"- **{known[tid]['name']}** {k}: `{o.get(k)}` → `{s.get(k)}`")
for tid, a in known.items():
    if a.get("released") and tid not in live:
        report.append(f"- **{a['name']}** no longer appears on the App Store developer page.")
# Real screenshots from each live listing, kept in store/<slug>/ (replaced whenever the listing changes).
import os, urllib.request as ur
for tid, x in live.items():
    a = known.get(tid)
    if not a:
        continue
    d = os.path.join("store", a["slug"]); os.makedirs(d, exist_ok=True)
    want = [("iphone", u) for u in x.get("screenshotUrls", [])[:6]] + [("ipad", u) for u in x.get("ipadScreenshotUrls", [])[:4]]
    names = []
    for i, (kind, url) in enumerate(want):
        n = sum(1 for k, _ in want[:i] if k == kind) + 1
        name = f"{kind}-{n}.jpg"; names.append(name)
        big = url.rsplit("/", 1)[0] + ("/600x0w.jpg" if kind == "iphone" else "/1000x0w.jpg")
        try:
            ur.urlretrieve(big, os.path.join(d, name))
        except Exception as err:
            print("screenshot failed", a["slug"], name, err)
    for f in os.listdir(d):
        if f not in names:
            os.remove(os.path.join(d, f))
    print(a["slug"], "screenshots:", len(names))

json.dump(snap, open("data/appstore-snapshot.json", "w"), indent=1, sort_keys=True)
open("appstore-report.md", "w").write("\n".join(report))
print("\n".join(report) or "No App Store changes.")
