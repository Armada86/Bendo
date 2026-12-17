---
name: artifact-streamlit-sync
description: Keep an artifact and its Streamlit port in step. Use whenever the logic or dashboard of a ported app is changed (in either place), when the user asks whether the artifact matches main/Streamlit, or before telling the user the two are in sync.
---

# Keep artifact and Streamlit app in sync

Rule from the user: **any change to the logic or the dashboard must be made in both places.**
Platform plumbing is deliberately different and must NOT be copied across.

## Same in both (must match)
Calculations, data tables (e.g. tool libraries), layout, wording, styling, checks, rankings – everything in the page that is not plumbing.

## Different on purpose (never sync)
- Storage: artifact uses browser/artifact storage; Streamlit uses the database via the bridge.
- Claude-only features (e.g. `claude.use('sample')`) stay in the artifact; they are removed or replaced in Streamlit.
- Streamlit-only code: bridge script, theme attribute handling, frame-height measuring, `window.__boot` wrapper, `ARGS`/`rpc`/`kvSave`.

## Procedure
1. Make the change in the Streamlit page (`<component>/index.html`) **or** the artifact – whichever the user asked for.
2. Read the artifact (`Artifact` action `read`; the result saves the HTML locally; read it fully before republishing). Note its version – if it changed since the last port, someone edited it: merge, don't overwrite.
3. Diff: `diff orig.html <component>/index.html`. Every hunk must be plumbing from the list above. Anything else is drift.
4. Apply the logic/dashboard change to the other side by editing only those lines (artifact: use `edits` on a republish of the same file path, or Edit then publish to the same URL – never a new URL).
5. If the artifact was edited, refresh the baseline `orig.html` and re-run the port's patch script; confirm the output equals the committed component (comments aside).
6. Re-test the Streamlit side (`streamlit-component-testing`), push to `main`, republish the artifact, and tell the user what changed in each place.

## Adding a whole feature
Prefer a **patch layer**: one script that applies the feature to either the artifact source or the Streamlit page, each replacement asserting it matched exactly once (see `artifact-to-streamlit-port/reference/example_patch_flat_dimensions.py`). Build both outputs from it, so the two sides cannot drift. Keep the script in the repo – scratch folders disappear.

## If nothing changed
Say so plainly (as at the first sync: artifact untouched since the copy, diff = plumbing only) – do not republish for the sake of it.
