---
name: bend-finder-logic-map
description: Map of where Bend Finder's calculation logic lives (checks, geometry, sequence search, tool suggestion, drawing) in bend_component/index.html, and what to edit to change a rule. Use before changing how bends are checked, how sequences are ranked, or how tools are picked.
---

# Bend Finder logic map

Everything is JavaScript in `bend_component/index.html` (one file). It is the **original artifact logic, unchanged**;
Python only stores data. Find functions by name (line numbers drift).

## Checking one bend
- `evalBend(p, idx, formed, flip)` – all checks for one bend on one side: punch/die/machine force, V opening (6–12× thickness), flange length (≈0.7·V), angle vs springback, open height vs daylight, throat, "bigger part goes to the FRONT" rule, ram clearance, machine bed, floor, back gauge/support, punch and die collision. Returns checks with level `ok|warn|fail|na`.
- Formula: air bend `F = t²·2·TS / (1.4·V)` kN/m; min flange 0.7·V; air radius 0.16·V.
- `stageGeom`, `chain` – cross-section of the part at a stage; `sampleHits` – collision sampling against outlines.
- `MACH` – machine section dimensions (ram, bed block, table) for the MVD C500-6100; `ramLow`, `bedHitAt`, `floorY`.
- `bgOK`, `supportOK`, `gaugeOf`, `FINGER` – back-gauge finger vs support ledge.
- `makeEv` – caches `evalBend` results by (bend, formed-mask, side).

## Finding the sequence
- `plan(p, ev)` – layered search over all orders × front/back; cost = warnings×10 + "bigger part at back" 25 + flip 4 / turn-around 1 + a preference for end bends first. Up to 10 bends. Rule-breaking fallback: `p.relax`.
- `calc()` – reads inputs (`readParams`), runs `plan`, builds verdict, steps and the dashboard HTML.

## Finding the tools
- `suggestTools` → `suggestToolsCore` – tries every punch × die: `quickOk`/`quickForce` prefilter, then `plan`; ranks by punch priority, 90°-die preference, ES-die preference, warnings, angle margin, turn-overs, V/t closeness to 8.
- `comboParams` – loads one punch+die pair into the params. `computeMulti` – plan with the fewest tool changes when no single pair works.
- `autoPick` / `maybeRepick` – apply the best pair automatically (on open, on profile/material change, "Auto recalculate").
- Tool data and priority: see the `bend-finder-tools` skill.

## Flat dimensions and real gauges
Everything about the flat blank, bend lines, calibration and the per-step back gauge lives in the separate skill `bend-finder-flat-dimensions` (`fdModel`, `renderFD`, `fdAuto`, `renderCal`, `realGauge`). `gaugeOf` here is the sharp-corner finger position used only for the collision drawing – the dial value shown to the user is `realGauge`. The engine ignores the Out/In and Crit marks.

## Drawing
`drawStage` (before/after panels), `sheetSvg`, `drawProfile` (preview), `renderToolDiagram`, `breakMark` (long legs).

## Rules of thumb
- Change ranking → `plan` cost terms or `suggestToolsCore` sort. Change a limit → `evalBend` (and `quickOk` if it is a prefilter).
- After **any** logic/dashboard edit: update the artifact too (`artifact-streamlit-sync`), test (`streamlit-component-testing`), push to `main`, reboot the app.
- The Flat Dimensions features are added by `reference/example_patch_flat_dimensions.py`; change them there and rebuild both pages.
- Never touch the bridge code (`ARGS`, `rpc`, `kvSave`, `__boot`, `__setH`) when changing logic.
