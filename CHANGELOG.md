# Changelog

## v5.9 (2026-12-18)
### Added (literature round; every value below was read from the cited page, with its location stored in the entry)
- Carbonate ion ranges (nu1 to nu4; Elgayyar 2025, CC BY 3.0) and calcite 875, 712 and dolomite 880, 730 (Tkachenko and Niedzielski 2022, CC BY 4.0).
- Sulfate ion in water (nu3 1105, nu4 611 IR-active; nu1 983 and nu2 450 listed as inactive) and the sulfate minerals gypsum, anhydrite, barite, celestine, alunite, jarosite (Lane 2007; EMISSION spectra, so absorption positions may differ slightly).
- Phosphate rock P-O and O-P-O ranges, kaolinite, chrysotile, montmorillonite Si-O, goethite and hematite (Tkachenko and Niedzielski 2022; values compiled from soils, ores and minerals).
- In(OH)3 forming in an indium nitrate / 2-methoxyethanol sol (3226, 1647, 414; Riaz et al. 2025, CC BY 3.0). Its nitrate bands 1516 and 1296 agree with the Valdez values already in the database.
- Tin oxide precursor powder (490, 606, 924, 1102, 1612, 3358; Sharma et al., arXiv preprint, authors' assignments, confidence low).
- Mineral and ion entries are "pattern" species (`grp-` ids): they NAME your peaks but are never drawn, because not every band of each mineral was read.
### Not added, and why
- Sn(acac)2: no readable source with Sn(II) acac bands was found (only Sn(IV) acac compounds). Nothing entered.
- Metal-nitrate coordination (nu3 splitting for unidentate and bidentate): the relevant papers and a thesis were paywalled or unreadable, so no values were entered.
- Ammonia and ammonium in water: the table found was Raman/DFT, not IR. Nothing entered.
- Footer now reads v5.9.

## v2 (2026-12-17)
### Added
- Coverage map (periodic table shaded by entry count, tables by label, phase, confidence, IR activity, vibration), source status table.
- Optical constants section and `db/optical.json`: 116 refractiveindex.info pages (CC0), 2.5-200 um; converter `tools/convert_rii.py`
  (data version e6d15e36 of the database). Formula pages: Sellmeier type 1 checked against a tabulated page (Si 3.422 vs 3.4195 at about 2000 cm-1).
- `db/links.json` with link-only sources and per-species links; page shows them next to each species.
- `tools/convert_jarvis.py` and a synthetic test. The real JARVIS index is NOT built: figshare is not reachable from the build
  session, and the bulk dft_3d table only has max_ir_mode and min_ir_mode per material.
- 2-methoxyethanol: room-temperature gas entries (OH 3638, CH 2894 and 2934, C-O 1138, 1062, 1186) and a CCl4 solution set,
  from our readings of NIST WebBook spectra (spectra not stored; source key `nist-ir-readings`).
### Changed
- Liquid water: the two stretch entries (3277, 3490) became one broad band, range 3277-3490, maximum about 3400 (Bergonzi and Mercury 2014 gives 3400).
- Validator also checks links.json and optical.json.
### Not done
- RRUFF: link-only; nothing imported. NIST: link-only apart from the readings above.
- JARVIS per-mode spectra; refractiveindex.info pages with other formula types (18 skipped, listed in the file).
- No pure SnO2 or In2O3 pages exist under those names; ITO pages have no points in the IR window.

## v1 (2026-12-17)
### Added
- Page: periodic-table picker, species list with amounts, spectrum plot (absorbance or % transmittance,
  Gaussian / Lorentzian / pseudo-Voigt, reversed x axis, far-IR range, peak labels, per-component on/off),
  "at the cursor" readout with overlaps, peak table, peak finder, database browser, sources table,
  CSV and PNG export. "Your data" is a placeholder for v3.
- Data: 60 entries, 20 cited sources (see db/sources.json).
  - Water gas and liquid: UCI handout, Chaplin/LSBU, Univ. Sydney handout (secondary sources; confidence medium or low).
  - Nitrate (free ion): arXiv:1609.00473 values, with IR-activity statements from Goebbert et al. (nu1 inactive).
  - Ammonium: SSHADE record citing NIST WebBook (nu3, nu4); nu1 and nu2 listed as IR-inactive; nu4 range in ice.
  - Acac: Cr(III)/Mn(III) (18O study), Cu(II), lanthanides (Kerim 1977). No In(acac)3 value found yet.
  - 2-Methoxyethanol: jet-cooled gas phase (Zhou 2023). No liquid-phase value found yet.
  - Silica Si-O-Si: ranges from NBS 1958, Nanoscale Res. Lett. 2014 and two arXiv papers; assignment of the 800 band differs by source.
  - In2O3: 16 TO phonons (J. Appl. Phys. 129, 2021).
  - SnO2: Eu(TO), A2u(TO) from a Raman-based paper (low confidence); Raman-only modes listed as inactive.
### Not done / known gaps
- Sn-O and In-O in organometallic, hydroxide or film form; In-acac; 2-methoxyethanol in liquid; widths and measured strengths.
- Compared against NIST WebBook measured spectra for water, 2-methoxyethanol and acetylacetone: see docs/V1_TEST_REPORT.md (7 matches within 10 cm-1; liquid-water stretch, a combination band and missing C-O bands are the mismatches).

## v3
- Your data: load a CSV/TXT/DAT spectrum (cm⁻¹, µm or nm; absorbance, %T or T fraction). Files are read in the browser and never uploaded.
- Overlay on the plot, with the measured value in the cursor readout and an optional "scale simulation to my data" switch.
- Background: none, minimum, straight line, iterative polynomial baseline, or a background file with a scale factor.
- Peaks found in your spectrum (click a row to open the Peak finder at that position).
- Your own peaks (position, height, width, label), drawn dashed, added to the total, peak table and CSV export, labelled "user-defined".
- Spectrum CSV export gains `your_peaks` and `measured_processed` columns.

## v4
- New section 8: modelled spectra from the optical constants (n, k) in `db/optical.json`.
  - Transmission of a thin film on a substrate (Si, Ge, ZnSe, CaF2 and others) or free-standing: normal incidence, coherent film with interference fringes, thick incoherent substrate. Shown as transmittance or as film absorbance relative to the bare substrate.
  - ATR, single reflection, unpolarised (s and p averaged): choice of crystal, angle, sample page; critical angle and penetration depth shown.
  - Overlay of your loaded spectrum, CSV export, and a limits note per mode. Nothing is extrapolated outside a page's range.
- Checks: bare Si gives T = 0.537 (expected ≈ 0.54); a 1 µm SiO2 film on Si peaks near 1066 cm⁻¹.

## v5
- `tools/check_updates.py` reports whether refractiveindex.info has a newer commit than the data in the repo (changes nothing).
- `docs/UPDATES.md` describes the rule: updates go to the `data-updates` branch and a pull request; nothing is merged without the owner's approval.
- Pull request template with the checks every data change must pass.
- A monthly scheduled check opens or updates the pull request only when something is new.

## v5.1
- Peaks found in your spectrum are now matched automatically against every IR-active entry in the database (nearest first, with phase, label and distance). A candidate is not an identification.
- Peak picking rewritten: sensitivity setting (high / normal / low), threshold relative to a robust range so small bands next to a large O–H band are found, window set in cm⁻¹ instead of point count.
- Hints for common input mistakes: % transmittance loaded as absorbance, a file that covers only part of the range, or no peaks found.
- Link-only buttons to NIST WebBook (IR search by formula), SDBS and RRUFF. Their spectra are copyrighted or restricted, so they are not copied into the site.

## v5.2
- 20 new cited entries for the In(NO3)3 + acetylacetone + NH4OH + 2-methoxyethanol system, from Valdez et al., Inorg. Chem. 65, 12863 (2026), doi 10.1021/acs.inorgchem.6c00711 (CC-BY-NC-ND 4.0; only band positions and the authors' assignments, with citation): In(NO3)3 powder, in 2-MOE solution and as a film; In(acac)3 powder, solution and film; acac coordinated to In in the mixed solution; free AcAcH; NH4+ in the film. Species are kept apart by phase. Two presets: "In nitrate in 2-MOE (+ acac)" and "In nitrate film (+ NH4+)".
- USGS Spectral Library v7 (CC0 on the USGS release page): `tools/convert_usgs.py` builds `db/usgs_ir.json` (mid-IR reflectance spectra, overlay only). The data file is not included because the build environment cannot reach the USGS server; the converter was tested only on a synthetic folder laid out as I expect the real files to be, so check it on your download.
- ECOSTRESS (NASA/JPL) and SpectraBase are link-only (copyright notices, no redistribution licence); added to the sources table.
- Peak matching shows up to 6 candidates per peak.

## v5.3
- The peaks found in your spectrum are now marked and labelled on the main plot (section 2), with the nearest database match. Switch off under Your data.
- In the match list, species you switched on come first.

## v5.4
- Labels on the plot: choose the weakest peak to label (2, 5, 10 or 20 % of your strongest peak's height; default 5 %). The peak table still lists every peak found.
- When a spectrum is loaded, simulated peaks are labelled only where your spectrum has a peak (switch off to see all).

## v5.5
- "At the cursor" now works for your own spectrum: it shows the peak found near the cursor (position, height, prominence), the absorbance at the cursor, and the database candidates for that peak from all species (switched-on species first), even when no simulated species is switched on.

## v5.6
- The cursor readout can be frozen by clicking the plot; it now says so ("frozen: click the plot again to release") and a second click releases it and updates at once. Loading a new file releases it. Before, a single stray click silently stopped the readout following the pointer.
- Touch screens: horizontal drags on the plot move the cursor.
- The footer shows the version, so you can check which copy of the page you are running.

## v5.7
- Peak matching is now limited to species made only of the elements you picked in section 1 (all species if none are picked). A new setting under Your data, "Match my peaks against", switches back to every species. In all-species mode, a candidate measured for a different metal is marked "other metal: In" (or Cr, Mn, Cu...) and labelled "(?)" with the metal on the plot.
- The In-bound acac species now lists In as an element, and the lanthanide acac species lists Ln, so they no longer match when you picked Sn.
- "At the cursor" shows the list of found peaks with their nearest database entry as soon as a spectrum is loaded, before you move the pointer. Plot labels carry a hover tooltip with the same details.
- No data was added for Sn(acac)2: I found no readable source with Sn(II) acetylacetonate band positions.

## v5.8
- General functional-group ranges (C-H alkyl, methyl, vinyl/aromatic, alkynyl, aldehyde; C=C; C≡C; C=O; O-H free, H-bonded, acid; N-H amine, ammonium; C-O; C≡N; terminal M-H): 22 entries from the Wikipedia "Infrared spectroscopy correlation table" and "Transition metal hydride" pages, labelled "estimated", confidence low. Methyl values were read from the page text; the other ranges come from a fetch-tool summary of the page, so they are rough. They are used only to suggest assignments (up to 3 per peak, always after specific database entries) and never drawn in the simulation. They are limited by the elements you picked (M-H only appears in "every species" mode).
- Plot labels from group ranges read "group: ...".
