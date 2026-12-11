#!/usr/bin/env python3
"""Weekly update helper for the Musk sites globe.

    python build.py            # check data.json, then embed it into index.html
    python build.py --zip      # same, then rebuild musk-globe.zip
    python build.py --check    # only check data.json, change nothing

Only the Python standard library is used (works on Windows, macOS, Linux).
"""
import json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA, HTML, ZIP = ROOT / "data.json", ROOT / "index.html", ROOT / "musk-globe.zip"
STATUSES = {"operating", "construction", "planned", "paused", "closed"}
FN = re.compile(r"\[(\d+)\]")

def check(d):
    errs, warns = [], []
    if d.get("schemaVersion") != 1: errs.append(f"schemaVersion must be 1 (got {d.get('schemaVersion')!r})")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d.get("lastUpdated", ""))): errs.append("lastUpdated must look like YYYY-MM-DD")
    companies = {c["id"]: {k["id"] for k in c["categories"]} for c in d.get("companies", [])}
    ids = set()
    for s in d.get("sites", []):
        sid = s.get("id", "?")
        if sid in ids: errs.append(f"duplicate site id {sid}")
        ids.add(sid)
        for k in ("name", "company", "status", "lat", "lng", "what", "sources"):
            if s.get(k) in (None, "", []): errs.append(f"site {sid}: missing {k}")
        if s.get("status") not in STATUSES: errs.append(f"site {sid}: bad status {s.get('status')!r}")
        if s.get("company") not in companies: errs.append(f"site {sid}: unknown company {s.get('company')!r}")
        if not (-90 <= float(s.get("lat", 0)) <= 90 and -180 <= float(s.get("lng", 0)) <= 180): errs.append(f"site {sid}: bad coordinates")
        for c in s.get("categories", []):
            cats = companies.get(s.get("company"), set())
            if c not in cats and not any(x.startswith(c + ":") for x in cats): errs.append(f"site {sid}: category {c!r} not defined for its company")
        for k, v in s.items():
            if isinstance(v, str):
                for n in FN.findall(v):
                    if int(n) > len(s.get("sources", [])): errs.append(f"site {sid}.{k}: footnote [{n}] but only {len(s.get('sources', []))} sources")
        for k in s.get("charts", []):
            if k not in d.get("charts", {}): errs.append(f"site {sid}: unknown chart {k}")
    for t in d.get("tunnels", []):
        if t.get("status") not in STATUSES: errs.append(f"tunnel {t.get('id')}: bad status")
        if not t.get("sources"): errs.append(f"tunnel {t.get('id')}: no sources")
        if not t.get("lines") and not t.get("point"): errs.append(f"tunnel {t.get('id')}: needs lines or point")
        if t.get("approx") is None: warns.append(f"tunnel {t.get('id')}: approx flag not set")
    for k, c in d.get("charts", {}).items():
        if not c.get("sources"): errs.append(f"chart {k}: no sources")
        for s in c.get("series", []):
            if len(s["values"]) != len(c["labels"]): errs.append(f"chart {k}/{s['name']}: {len(s['values'])} values vs {len(c['labels'])} labels")
    for p in d.get("projects", []):
        if not p.get("sources"): errs.append(f"project {p.get('project')}: no source")
        if p.get("siteId") and p["siteId"] not in ids: errs.append(f"project {p.get('project')}: unknown siteId {p['siteId']}")
    return errs, warns

def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    errs, warns = check(d)
    for w in warns: print("warning:", w)
    if errs:
        print("data.json has problems, index.html NOT changed:"); [print("  -", e) for e in errs]; sys.exit(1)
    print(f"data.json OK: {len(d['sites'])} sites, {len(d.get('tunnels', []))} tunnel projects, "
          f"{len(d.get('projects', []))} projects, {len(d.get('charts', {}))} charts, data as of {d['lastUpdated']}")
    if "--check" in sys.argv: return
    payload = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = HTML.read_text(encoding="utf-8")
    pat = re.compile(r'(<script id="embedded-data" type="application/json">)(.*?)(</script>)', re.S)
    if not pat.search(html): print("Could not find the embedded-data block in index.html"); sys.exit(1)
    html = pat.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
    HTML.write_text(html, encoding="utf-8", newline="\n")
    print(f"Embedded into index.html ({len(payload)//1024} KB of data).")
    if "--zip" in sys.argv:
        with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
            for name in ("index.html", "data.json", "build.py", "README.md"):
                z.write(ROOT / name, f"musk-globe/{name}")
        print(f"Wrote {ZIP.name}")

if __name__ == "__main__":
    main()
