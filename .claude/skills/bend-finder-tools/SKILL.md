---
name: bend-finder-tools
description: Add, change or review punches, dies and holders in Bend Finder's built-in tool library (BUILTIN, HOLDERS, DHOLDERS in bend_component/index.html), and the tool-preference rules. Use when the user sends controller dimensions or screenshots for a new tool, or asks why a tool is or isn't picked.
---

# Bend Finder tool library

All built-in tools are hard-coded in `bend_component/index.html` (search for the names below).
Tools a user adds in the app's "Add or remove a tool" panel are only saved for their workspace in Neon
(`bf_kv`, key `tools`); to make a tool permanent for everyone, add it to `BUILTIN`.

## Where
| What | Name in the file |
|---|---|
| Punches and dies | `BUILTIN = { punch: [...], die: [...] }` |
| Dies built from inch dimensions | helper `oneV(name, Vin, A, hw1, hw2, Hin, s3, s4, f5, f6, maxLoad)` |
| Gooseneck-style punches | helper `gooseneck(name, A, H1, H2, L[8], neckIn, maxLoad)` |
| Punch holders | `HOLDERS` (NSCL, 80 mm, 1177 kN/m) |
| Die holder | `DHOLDERS` (Universal die holder, H 18.44) – applies to dies whose name starts with `ES` (`dhFor`) |
| Which tools are tried first | `PUNCH_PRIO`, `punchRank`, `prefMiss`, `dieAngMiss`, `isBig` |

## Tool object
- Punch: `{name, angle, height, maxLoad, mirror:false, outline}`
- Die: `{name, V, angle, height, maxLoad, outline, stem?}`
- `maxLoad` is **kN/m** (controller shows t/cm → ×980.7 ≈ kN/m). Units are **mm**; convert inches ×25.4.
- `outline` is text, one `x,y` per line (build with `ptsText([[x,y],...])`):
  - **Punch**: tip at `0,0`, y up, **+x toward the back/ram side**; list points around the profile, tip first.
  - **Die**: top shoulder plane at `y=0`, the V in use centred on `x=0`, body below (negative y).
  - Without an outline the tool still works for force/angle checks but **collision is not tested** (the app says so).
- `stem` (die): lower stem pushed into the table slot when there is no holder – raises the table top by that much.

## Adding a tool – procedure
1. Get from the user: name, type, angle, height, max load (and V for dies), plus the profile dimensions or a controller screenshot. Say which numbers you digitised from a picture (≈ ±1.5 mm) vs read exactly.
2. Add it to `BUILTIN` (use `oneV`/`gooseneck` when the dimensions fit those shapes). Keep names unique – the selection and the saved bends refer to tools **by name**; renaming breaks saved bends that use it.
3. Decide its priority: shop rule is BIU punches and ES dies first, the 9.75in gooseneck last. Edit `PUNCH_PRIO` only if the user wants a different order.
4. Test: run the app, pick the tool in 3 · Tooling, check the diagram (dimensions look right), run a part and confirm results; compare with the controller.
5. **Logic/dashboard change → also update the artifact** (use `artifact-streamlit-sync`).
6. Commit, push to `main`, reboot the Streamlit app.

## Known notes in the data
OZU-805 shows 31.50 t/cm on the controller (implausible for V12); 1180 kN/m is used. BIU-021 is digitised from a picture (approximate). Die outlines ignore shoulder radii.

## The engraved label beats the controller screen
The user's rule: the label on the die is from the manufacturer and wins; the controller screen can be wrong. When both exist, use the label for V, angle, height, radius R and max load (kN/m; "tons/ft" is converted as metric tons: t/ft × 9.80665 / 0.3048). Done so far: OZU-806 1287, OZU-827 1350, OZU-822 80° (not 90°) 1608, OZU-035 1500, OZU-352 800, OZU-322 and OZU-321 1200, OZU-353 800. OZU-805 has no label photo yet (controller values: 1180 kN/m, R0.99). ES-V16/22/35/50 radii come from the controller screen only. Test: `scripts/label_values_test.js`.
Punches (labels): BIU-023 86° R1 H163 650; BIU-021 28° R1 H163 700; BIU-226 45° R1 H163 400; BIU-004 60° R3 H98 1600. No label yet for 9.75in GooseNeck. A tool's R is shown in the dropdown and the tools table; it only becomes the part's inside radius in Bottomed mode (punch) – see bend-finder-flat-dimensions.
