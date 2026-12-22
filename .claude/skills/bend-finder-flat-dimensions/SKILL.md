---
name: bend-finder-flat-dimensions
description: How the "Flat Dimensions" tab of Bend Finder works – flat blank, bend lines, back-gauge numbers, flat sheet width, Out/In and Crit toggles, K-factor per material, radius, calibration from a measured part, gauge offset, and the real back gauge shown on each Bend Finder step. Use when changing or debugging any of these, when a bent part does not match the dimensions, or when the user asks which gauge number to dial.
---

# Bend Finder – Flat Dimensions

All code is JavaScript in `bend_component/index.html` (find by function name). It was added on top of the original
artifact by `skills-general/artifact-to-streamlit-port/reference/example_patch_flat_dimensions.py`
(run it on the artifact source for the artifact build, and on the Streamlit base page for the component).
**Edit that patch script, rebuild both outputs, then publish** – never hand-edit only one side.

## What the user sees
- Two tabs on top: **Bend Finder** | **Flat Dimensions**.
- Profile table in Bend Finder: per row **Out/In** (is the typed length an outside or inside dimension; default Out) and **Crit** (critical dimension). Stored as `rows[i].io` (`'i'`) and `rows[i].crit`.
- **Flat sheet width** (`#fd_W`, Profile section). Leave exactly one length empty → it is calculated and filled in green italic (`rows[i].auto`). All lengths filled → the width is only a check. Two or more empty → message.
- Inputs live in the Bend Finder tab, "Material & Methods" section (first box): the **inside radius `#reqR` is required** (no 0.16·V guess any more; Bend Finder and the Flat tab both ask for it), and the flat length comes from one of two methods chosen in `#fdMethod`: **K-factor** (`#kShow`) or **bend deduction** (`#bdShow` mm for one bend + `#baShow` the angle it was measured on, default 90°). Stored per material in hidden inputs `#fk_*`, `#fb_*`, `#fa_*` (saved with the state/project); `syncK()` mirrors them into the visible boxes. In bend-deduction mode `fdModel` solves the equivalent K = ((2(R+t)·tan(θ/2) − BD)/θ − R)/t for the stated angle and then uses it for every angle (error if K falls outside 0–1). The Flat tab shows the summary line, results (flat pattern SVG, back-gauge table, legs table, Copy summary) and the **calibration box** (`#calBox`; it also reports the equivalent BD at 90° and, in bend-deduction mode, offers "Use bend deduction"). No gauge offset (`off:0`).
- Bend Finder steps show the **real back gauge** chip; the SVG label "BG x mm" uses it.

## Geometry (all in mm internally; `fdModel()`)
α = 180 − included angle. Outside setback `so = (R+t)·tan(α/2)`, inside setback `si = R·tan(α/2)`, bend allowance `BA = α·(R + K·t)`.
Straight part of leg i `s_i = typed length − setbacks at its bend ends` (outside setback if the row is Out, inside if In).
Bend line j (from edge 1) `pos_j = Σ s_(≤j) + Σ BA_(<j) + BA_j/2`; gauge from edge 2 = `W − pos_j`; spacing = `pos_j − pos_(j−1)`; `W = Σ s + Σ BA`.
Inside gap between two legs = straight web + 2R. For 90° bends only the combination `0.2146·R − 0.7854·K·t` matters – **R and K cannot be separated from one part**.
Bend Finder's own engine ignores Out/In (lengths "as typed", sharp corners) – intentional; only the Flat tab uses them.

## Real back gauge per step (`realGauge`, `gaugeChip`, `fdStepMap`)
Finger touches the back side: start of profile if "start at BACK", else the end.
- No bend on that side formed yet → flat edge: gauge = edge→bend line (same as the Flat table).
- Nearest formed bend on that side `v` → finger stops against its outside face: `|pos_v ∓ BA_v/2 − pos_j| + so_v` (≈70.0 mm for the 3-leg channel when bend 1 is formed first). Approximate for bends ≠ 90° (same outer-sharp assumption as `gaugeOf`).
- Dial value = needed value (no gauge offset). If the radius is the automatic guess the chip is amber.
- Bend Finder's old sharp number (`gaugeOf`) is only for the finger-collision drawing; do not show it as the dial value.
- The Flat table's "Bend Finder step" column uses `lastPlan`; `calc()` calls `renderFD()` again at its end so it is never one calc behind. Typing in `kShow` or `reqR` calls `later()` so the steps refresh.

## Calibration (`renderCal`)
Inputs: measured leg lengths (each measured the way its Out/In says), real blank width, optionally the gauges used and from which edge.
`K = ((W_blank − Σ(M_i − set_i)) / Σα − R) / t` for the radius in use. Landed bend position from the measured legs; the per-bend offset δ (landed − gauge, edge 1 or edge 2) is only a diagnostic now – there is no button to apply it. "Use K" writes `#fk_<mat>`, saves, re-renders, `later()`.
UI pattern: rows are rebuilt only when the signature (leg count, unit, Out/In) changes, so typing is never interrupted; results live in a separate `#calOut`.

## Regression numbers (channel from the user's drawing)
t 3.18, Aluminium K 0.40, R 1.016, row 1 = 101.60 Out, row 2 = 66.04 In + Crit, row 3 empty, width 206.10:
leg 3 = 41.70; B1 99.20 from edge 1; B2 39.30 from edge 2 (166.80 from edge 1); spacing 67.60; BA 3.59; critical-leg K sensitivity ±0.25 mm.
Bend Finder (auto): step 1 = bend 2 (start FRONT) dial 39.30 from edge 2; step 2 = bend 1 (start BACK) dial 99.20 from edge 1.
Manual bend 1 then bend 2 (start BACK) → step 2 gauge 70.00 to formed bend 1.
Calibration with measured 101.74 / 64.16 (In) / 43.5, blank 206, R 1.016 → K 0.384; gauges 98.22 and 163.85 from edge 1 → constant offset +1.09 mm.
Default 7-leg part must still give "✔ Sequence found" with 6 steps.

## Field lesson (why the radius warning exists)
The user's first test part came out with the web 1.9 mm narrow because the app silently used the automatic radius 0.16·V35 = 5.6 mm while the part really bent with ≈1 mm. Always make the radius source visible, and tell the user that the calibrated K is only valid with the same radius.

## Testing (scripts/ – run with `NODE_PATH=$(npm root -g) node script.js <file:///path/to/page.html> <out.png>`)
`flat_width_test.js` (width → auto leg, two blanks, typing over it, clearing), `calibration_test.js` (radius warning, calibration, offset, apply buttons), `step_gauge_test.js` (step chips, SVG labels, Flat-table step column, manual formed-leg case), `streamlit_flat_roundtrip.js <dir>` (full Streamlit run: save bend, reload, load, persistence of K and offset, iframe height).
Open the Flat tab before filling its inputs; open the `<details>` before touching K or calibration fields; allow ~3 s after a change for the auto tool pick. NaN console warnings from the profile preview with two blank legs also happen in the original – ignore.

## Export PDF
`#pjPdf` (second row of the Projects bar) builds an A4 report (steps list only the back gauge and red alarms, `onlyAlarms` in `PDF_JS`) in the browser with jsPDF 2.5.1 (loaded from cdnjs on click): part and material, profile table and diagram, tools, every step card (drawings, checks, real back gauge) and the Flat sheet page (diagram, gauge and leg tables). Code: `PDF_JS` in `patch_flat.py`. SVGs are rasterised to JPEG with the `var(--x)` colours replaced by a light palette; text is passed through `pdfClean` (jsPDF's built-in fonts are WinAnsi only). The artifact saves through the `downloads` capability (declare `{sample:{images:true}, downloads:true}` when republishing); Streamlit and the fallback use a Blob + `<a download>`. Tests: `scripts/pdf_export_test.js`, `scripts/streamlit_pdf_export_test.js` (route the cdnjs URL to a local npm copy; the container cannot reach cdnjs).

## Nothing shows until a project is open
A fresh page (and a page after Delete) shows only the title and the Projects bar: `<body class="nopj">` plus the CSS rule `body.nopj>*:not(h1):not(#pjBar):not(#pjModal):not(script){display:none!important}`. `pjRefresh()` toggles the class from `pj.key`, disables Save and Export PDF while no project is open, and re-runs `calc()` / `renderFD()` when the page is revealed (SVG measuring does not work while hidden). Tests that type into fields must open a project first, e.g. `evaluate(()=>pjOpened('t','T'))`; see `scripts/only_menu_when_no_project_test.js`.

## Dialogs inside the Streamlit iframe
The Projects dialog is `position:fixed` inside the component iframe, whose height follows the page. With nothing shown but the menu the iframe is only ~230 px tall and the dialog was clipped. `pjDialog()` therefore sets `document.body.style.minHeight='700px'` while a dialog is open and `pjClose()` clears it; `.pjbox` scrolls inside itself (`max-height:calc(100vh - 90px)`). Test: `scripts/streamlit_modal_phone_test.js`.

## Inside radius follows the bend type
- Technically the part's inside radius is NOT the die shoulder radius. Air bending: set by the V opening (~0.16 × V, factor per material in `fr_*`, edited in `#rFac`). Bottomed: the tip radius of the punch (`R` on the punch). The user can also type it.
- Material section: `#rMode` (air / bot / typ), `#rFac` (factor, air only), `#reqR` (locked when automatic, note in `#reqRnote`). `syncDieR()` (called from `readParams` and at the end of `applyTools`) computes it and sets `rAuto`/`rSrc`; `comboParams` gives every candidate pair its own radius (air: factor × that die's V; bottomed: that punch's R), so Auto calculate and the Flat tab use the radius of the pair it picks.
- Old saved projects without `rMode` load as "I type the radius" and keep their typed value (`sbApply`).
- Tool radii live in the tool data: dies `DIE_R` (inside the BUILTIN IIFE), punches `PR` just before the HOLDERS comment. They show in the Die/Punch dropdowns and in the tools table (R column). User-added tools get an optional radius box. A punch with no `R` (9.75in GooseNeck) needs a typed radius in Bottomed mode.
- Label values beat the controller screen. Punch labels: BIU-023 86° R1 H163 650; BIU-021 28° R1 H163 700; BIU-226 45° R1 H163 400; BIU-004 60° R3 H98 1600. Dies: see bend-finder-tools.
- Tests: `scripts/bend_type_test.js`, `scripts/streamlit_bend_type_test.js` (restart streamlit before the Streamlit tests: the in-memory store keeps old projects between runs).

## Equations page
- The "Equations" button (`#eqBtn`, top right of the title row) opens `#eqPage`, a read-only page (no inputs) that lists every formula: symbols, inside radius, flat dimensions, force and tool limits, geometry, sequence cost. `eqToggle()` adds `body.eqopen`, which hides the rest of the app; the nopj rule keeps `#eqPage` allowed so it also opens with no project open.
- **If a formula, threshold or weight in the code changes, change the matching line in `#eqPage` in the same step** (force `evalBend`/`quickForce`, V/t limits, 0.85/0.8 warnings, 0.7·V flange, `stageGeom`, `plan` cost weights, `fdModel`). Every number on the page was checked against the code when it was written.
- Tests: `scripts/equations_page_test.js` (artifact build), `scripts/streamlit_equations_test.js` (frame grows to ~4000 px and shrinks back).

## K suggestion from the generic table
- Under the K-factor box (K mode only) `#kSug` shows a suggestion from the user's generic K table: `K_TBL` (air bending / bottoming × aluminium soft / aluminium medium / steel hard × R/t rows ≤1, ≤3, >3) in `kSuggest()`, called at the end of `syncK()`. Inputs: material (`#mat`), thickness, inside radius, bend type (`#rMode`: bottomed uses the bottoming rows, air and typed use air bending; typed says "assumed").
- Column: `#kCls` (project setting, default Automatic): aluminium → soft, stainless and mild steel → steel hard, brass/bronze/custom have no column until the user picks one. It never changes K by itself: the "Use K = …" button copies the value into the K box of the selected material. Coining rows of the table are not used (no coining mode).
- The table is also on the Equations page ("Suggested K from the generic table"). Change both together.
- Tests: `scripts/k_suggestion_test.js` (artifact build), `scripts/streamlit_k_suggestion_test.js`.
