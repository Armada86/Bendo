---
name: bend-finder-artifact-sync
description: Bend Finder-specific checklist for keeping the "Bend Finder" Claude artifact and this Streamlit app identical in logic and dashboard. Use after any change to bend_component/index.html logic, tools or layout, or when asked whether the artifact matches main.
---

# Bend Finder: artifact ↔ Streamlit sync

General procedure: `skills-general/artifact-streamlit-sync`. Bend Finder specifics:

- The artifact is titled **Bend Finder** (find it with the Artifact tool, `action: list`). Republish to the **same URL**; never create a second one.
- Streamlit page: `bend_component/index.html` on `main`; deployed app runs from `main`, `app.py`.

## Differences that are intentional (do not sync)
| Artifact | Streamlit |
|---|---|
| localStorage / artifact db for settings, tools, saved bends | Neon via `rpc` / `kvSave` (`bf_kv`, `bf_bends`) |
| "Start from a photo of the drawing" (Claude vision, no key needed) | removed (needs a paid API key outside Claude); `#photoBox` stays hidden |
| – | bridge script, theme handling, `__setH`, `window.__boot` wrapper |

## Checklist after a logic/dashboard change
1. Apply the change to both files (edit only the logic lines, not the bridge/storage lines).
2. `diff` the artifact HTML against `bend_component/index.html`; every hunk must be in the table above.
3. Test headless (`streamlit-component-testing`): same default-part verdict/tools/sequence in both; plus any case the change affects.
4. Republish the artifact (same URL, same file path); push to `main`; ask the user to reboot the Streamlit app.
5. Tell the user what changed and where. If the artifact was edited meanwhile, merge – never overwrite.

Baseline: at the first port the artifact (updated 2026-11-19) and `main` differed only by plumbing.
