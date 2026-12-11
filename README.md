# Musk Company Sites – 3D globe

This is a stand-alone web page. It shows every Tesla, SpaceX/Starlink, xAI/SpaceXSI, Neuralink, Boring Company and X site on a 3D Earth with live satellite imagery. You can zoom from the whole planet down to individual buildings.

## Opening it

You need an internet connection. The globe engine (CesiumJS), the chart library (Chart.js), and the satellite and street map tiles (Esri) all load from the web. On each open the page also tries to fetch the latest site data (see [Weekly feed](#weekly-feed)).

**Download and double-click**

1. Download the repository zip: https://github.com/jcourtem1/musk-globe/archive/refs/heads/main.zip (or the green **Code → Download ZIP** button on the repo page). You can also download `index.html` on its own.
2. Unzip the archive if you downloaded the zip.
3. Double-click `index.html`. Chrome or Edge on Windows is the combination this page is written for.

That is enough. `index.html` contains a copy of the site data, so the globe still opens when the weekly feed cannot be reached. A double-clicked file cannot read a neighbouring `data.json`; the page uses the remote feed, then the embedded copy.

**GitHub Pages**

If GitHub Pages is enabled for this repository (Settings → Pages → Deploy from branch `main`, folder `/ (root)`), the same page is at https://jcourtem1.github.io/musk-globe/. Turning Pages on is a repository setting. Nothing in this repo enables it.

## Weekly feed

`data.json` on the `main` branch is the weekly feed. It is updated weekly. It carries `schemaVersion`, `lastUpdated`, sites, tunnels, chart series, timeline, and sources.

When the page opens, it fetches that file from:

https://raw.githubusercontent.com/jcourtem1/musk-globe/main/data.json

That address is `FEED_URL` at the top of `index.html`. The request is a simple GET with no custom headers, so it works for a page opened from `file://` as well as from GitHub Pages. `raw.githubusercontent.com` responds with `Access-Control-Allow-Origin: *`.

The top bar always shows the data date and which source loaded, for example **Data as of 2026-12-10 · from remote feed**.

Load order:

1. **Remote feed** (`FEED_URL` above). This is what a normal open uses.
2. **`data.json` next to `index.html`.** Browsers only allow this when the page is served from a local web server, for example `python -m http.server` in this folder and then http://localhost:8000. A double-clicked file cannot read neighbouring files.
3. **The copy embedded in `index.html`.** This always works, including when you double-click the file and the remote feed cannot be reached.

You can also click **Load data file…** and pick a downloaded `data.json`. The browser remembers it and keeps using it whenever it is newer than the other sources. Click **(forget)** in the top bar to stop using it.

## Updating the data

Edit `data.json`, then rebuild the embedded copy:

```
python build.py          # checks data.json and embeds it into index.html
python build.py --check  # only checks, changes nothing
python build.py --zip    # also rebuilds musk-globe.zip
```

`build.py` uses only the Python standard library. It refuses to embed data that has:

- missing sources
- a footnote such as `[3]` pointing to a source that doesn't exist
- an unknown status or category
- a chart whose values don't match its labels

Commit the updated `data.json` and `index.html` to `main`. The next time someone opens the app, it fetches the new `data.json`.

## Using it

- **Left panel**
  - Companies: tick or untick each one, or use **All** / **None**.
  - Click the ▶ arrow next to a company to filter by category, such as Tesla vehicle factories, Cybercab, Optimus, Megapack, SpaceX launch pads, Starlink, or xAI data centers that are built, under construction or planned.
  - Status filters: Operating, Under construction, Planned, and Paused/closed.
  - Map style: Satellite + labels, Satellite only, or Streets.
- **Clicking a dot** flies the camera to that site and opens the detail panel. The panel shows:
  - what the site does, its status, dates, floor and land area, employees, capacity and latest news
  - its upcoming projects
  - charts
  - numbered source links
  - labels on every figure that is an *estimate*, a *target/plan* or *unconfirmed*

  Missing figures show **"Not disclosed"**; nothing is made up.
- **Zooming in close** to a site opens its panel automatically. You can turn this off in the left panel.
- **Boring Company tunnels** are drawn on the ground:
  - solid line = operating
  - dashed line = under construction
  - dotted line = planned

  Zoom into Las Vegas, Nashville, Dubai or Hawthorne to see them. Each tunnel's panel says where its route geometry came from and marks approximate routes.
- Top bar:
  - **Charts**: every chart on one screen.
  - **Timeline**: the 21 upcoming projects.
  - **News & notes**: the news items that were checked, plus the gaps, estimates and rumors.

## Data notes

- **Sources:**
  - Every figure has a numbered source link in its panel.
  - Chart sources appear under each chart.
- **Tunnel routes:**
  - The operating Las Vegas tunnels and the Hawthorne test tunnel come from OpenStreetMap (© OpenStreetMap contributors, ODbL). Mappers traced them, so they are not surveyed.
  - The Paradise Rd/airport connector, the Music City Loop and the Dubai Loop are **approximate**. They are drawn along the streets or stations the sources name.
  - Approved routes that have no published geometry are listed but not drawn: the Vegas 68-mile network, the full Dubai route, the UAE 150+ km and Austin–San Antonio.
- **Imagery:**
  - Esri World Imagery. Capture dates vary, so recent construction may not show yet.
  - No Cesium Ion account or token is used. The small "Cesium ion" logo in the corner is just the engine's branding.
