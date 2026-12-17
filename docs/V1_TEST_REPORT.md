# v1 test against NIST WebBook measured IR spectra (2026-12-17)

Method: for each species that NIST has an IR spectrum for, the JCAMP-DX file was read in a browser, band positions
were picked from it by a peak-picking script, and they were compared with the v1 entries. Only the comparison
numbers are written here. No NIST spectrum or data table is stored in this repo (NIST data compilation is
copyrighted; link-only).

NIST coverage found: water (liquid, Coblentz, 4 cm-1; gas, NIST MSDC), 2-methoxyethanol (gas, MSDC; 10 % in CCl4,
Coblentz), acetylacetone free ligand (vapor, gas). Nothing found for the other v1 species under the CAS numbers
tried (Cr/Mn/Cu acac, NaNO3, KNO3, NH4NO3, NH4Cl, SiO2, quartz, In2O3, SnO2). Those CAS numbers were typed from
memory and not verified, so "nothing found" is not proof that NIST has no spectrum.

## Matches (within 10 cm-1)
| Species | v1 entry | NIST measured | Difference |
|---|---|---|---|
| Water, gas | ν1 3657.05 | line group near 3650 | about 7 |
| Water, gas | ν3 3755.93 | line group near 3750 | about 6 |
| Water, liquid | ν2 bend 1643.5 | maximum 1637.7 | 6 |
| Water, liquid | libration L2 686.3 | maximum 691.8 | 5 |
| 2-Methoxyethanol | OH stretch 3635 (jet) | gas 3638 | 3 |
| 2-Methoxyethanol | CH 2898 | gas 2894 | 4 |
| 2-Methoxyethanol | CH 2933 | gas 2934 | 1 |

## Does not match, or cannot be tested
- Water, liquid, ν1 3277 and ν3 3490: the neat-liquid stretch is saturated (transmittance at the floor) from about 3296 to
  3459 cm-1. NIST cannot resolve two peaks there, and v1 draws two narrow ones. The honest picture is one broad band
  centred near 3380. v1 now flags them as broad (display width 150 cm-1), but still lists two positions.
- Water, liquid, ν2 + libration combination: v1 2127.5, NIST maximum 2156.8 (+29). A weak, very broad band; the maximum
  moves with baseline and path length. Treat v1's value as approximate.
- Water, liquid, libration L1 395.5: NIST's scan starts at 388.7, so this band sits on the edge. Not testable.
- Water, gas ν2 1594.75: the NIST gas spectrum is rotational lines; no band origin can be read. Not testable.
- 2-Methoxyethanol: v1 has no C-O stretch. NIST gas shows strong bands near 1138 and 1062 (also about 1186). Gap.
- 2-Methoxyethanol, 2840, 2959 and 2974 shoulders: not resolved in the NIST spectrum (resolution too coarse). Not testable.
- 2-Methoxyethanol in liquid or solution: v1 only has the jet-cooled gas OH at 3635. In 10 % CCl4 NIST shows a band at
  3455 (H-bonded, saturated) and a weaker one at 3602. Using the gas value for a liquid would be wrong by about 180 cm-1.
  The v1 note already warns about this, but there is no liquid entry yet.
- Acetylacetone: v1 has metal complexes only. The free ligand in NIST has its strongest band near 1615-1622 and another
  near 1719-1726; v1's complex values are 1570-1577 (C=O) and 1520 (C=C). The difference is expected (chelation), but it
  is not a test of the v1 numbers.
- Nitrate, ammonium, silica, In2O3, SnO2: no NIST spectrum, so not tested here. They need another measured source
  (a RRUFF file you load yourself, or your own spectra).

## Method caveats
- Peak picking was automatic and the NIST spectra are old, digitised and low resolution. Differences under about 10 cm-1
  should not be over-read.
- Solution and gas conditions differ from the sources behind v1 (jet-cooled molecules, 25 C liquid, etc.).

## Follow-ups
1. Add C-O stretches and liquid/solution OH for 2-methoxyethanol from a cited source.
2. Replace the two liquid-water stretch entries by one broad band range once a source with a band maximum is found.
3. Test nitrate, ammonium, silica, In2O3 and SnO2 against measured spectra you provide.
