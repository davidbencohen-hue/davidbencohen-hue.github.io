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
         "url": x.get("trackViewUrl", "").split("?")[0]}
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
json.dump(snap, open("data/appstore-snapshot.json", "w"), indent=1, sort_keys=True)
open("appstore-report.md", "w").write("\n".join(report))
print("\n".join(report) or "No App Store changes.")
