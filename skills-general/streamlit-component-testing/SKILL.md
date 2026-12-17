---
name: streamlit-component-testing
description: Headless-browser checks for a Streamlit app that hosts a custom HTML/JS component – results render, iframe height is stable, a second visit loads stored data, and a database save/load round trip works. Use after building or changing such an app, and whenever the user reports a blank, endlessly loading, or empty page.
---

# Testing a Streamlit component app

Chromium + Playwright are preinstalled in cloud sessions (`require('playwright')`; do not reinstall).

## Run
```bash
pip install streamlit "psycopg[binary]"                     # once
streamlit run app.py --server.headless true --server.port 8599 &   # sleep ~6
NODE_PATH=$(npm root -g) node scripts/<script>.js
pkill -f "streamlit run"
```
The component lives in an iframe whose URL contains the component name. Find it with
`pg.frames().find(f => f.url().includes('<component_name>'))`, then query elements inside it.
Edit the scripts: component name, element ids (`#out`, `#outTop`, `#t`, `#sbSave` …), port.

## What to check (the scripts do these)
1. `scripts/save_load_roundtrip.js` – page renders a result, a record saves ("Saved … to the database"), appears in the load list, no `pageerror`s.
2. `scripts/visits_and_height.js` – **three separate visits**; after the first, change an input so settings are stored. Prints the iframe `height` attribute and the verdict each time.
   **Height must be stable and roughly the content height. 20,000+ px or a changing number = the height feedback loop** (page measured with `documentElement.scrollHeight`; use `document.body.getBoundingClientRect().height`).
3. `scripts/height_over_time.js` – phone-width window, sample the height every 2.5 s, edit an input, sample again. Expect it to settle, move once for a legitimately longer page, then hold.
4. **Fidelity**: run the untouched original HTML (`file://…/orig.html`) the same way and compare the verdict / chosen tools / sequence text with the app's.

## Reading results
- Console errors like `ERR_TUNNEL_CONNECTION_FAILED` / "metrics config" come from Streamlit's telemetry being blocked by the sandbox proxy – ignore them.
- Without `DATABASE_URL` the app uses the in-memory store, so this proves the Python ↔ page protocol, **not** the real Neon connection. Say so; ask the user to confirm "Connected to Neon" in the sidebar after deploying.
- You cannot see the user's deployed app. If it misbehaves there, reproduce locally first; if you can't, ask for the Manage app → logs.

## More traps found while testing a multi-tab page
- Inputs on a hidden tab or inside a closed `<details>` cannot be filled: open the tab / summary first.
- Wait ~3 s after a change when a tool pick or sequence search runs; read results only after that.
- Test the page both as a plain `file://` build and inside Streamlit; and test the **unchanged default case** after every feature (same verdict as before).
- Console "NaN" attribute errors from drawings with blank inputs may already exist in the original – compare with the baseline before blaming your change.
- Example scripts for a tabbed page with a calibration box: `.claude/skills/bend-finder-flat-dimensions/scripts/` in the Bendo repo.
