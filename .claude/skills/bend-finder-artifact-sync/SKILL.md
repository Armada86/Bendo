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

## Flat Dimensions layer
The tab, toggles, flat width, radius warning, gauge offset, calibration and per-step real gauge (plus the Save-bend fix `closest('#sbSaveBox')`) are applied by `skills-general/artifact-to-streamlit-port/reference/example_patch_flat_dimensions.py`:
- artifact build: `python patch_flat.py orig.html artifact_new.html` (`orig.html` = the artifact source before this layer, version 1795119907-fe5d)
- Streamlit build: `python patch_flat.py <(git show 803ade6:bend_component/index.html) bend_component/index.html`
Every substitution asserts it matched exactly once. To change a Flat feature: edit the patch, rebuild **both**, test both (`bend-finder-flat-dimensions/scripts`), push `main`, republish the artifact.
Both now carry all of it (artifact version 109, `main` aff2155 at the time of writing).

## Publishing the artifact – gotchas
- Before publishing, confirm the live artifact is unchanged: save its source (Artifact `read`) and `cmp` it with your baseline.
- A publish is refused until the live version counts as viewed; the refusal prints a diff (lines the live page has that yours lacks). If those are only the lines your patch replaces, republish – if the identical content is refused again, publish a byte-identical **copy under a new file name** with the same `url`.

Baseline: at the first port the artifact (updated 2026-11-19) and `main` differed only by plumbing.
