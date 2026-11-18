# Reproducing data in "Clinical characteristics, risk factors, and prognostic modeling for poor outcomes in children with influenza-associated encephalopathy: A retrospective cohort study" with a random number generator

**Summary**

- All 26 data columns of the supplementary spreadsheet `medi-105-e46932-s001.xlsx` (198 patient rows, 5,148 cells) are reproduced at their printed precision by NumPy's legacy generator `np.random.RandomState(42)`: normal draws (weight, glucose, sodium), `randint` (age, blood pressure, ALT, creatinine, troponin, BNP, GCS, days from fever) and `choice(n, k, replace=False)` or a uniform threshold (all binary columns).
- The paper presents the file as its patient data (supplemental digital content "IAE_patient_data") and describes a retrospective cohort drawn from hospital records. It does not say that any values were simulated.
- The sodium values use the means and SDs printed in Table 1 (133.4 ± 4.1 and 135.6 ± 3.7) as parameters; 13 of the 14 binary columns have exactly the counts printed in Tables 1 and 2.
- The sheet's own summaries do not match the paper's tests: for example the Mann-Whitney U values are far from Table 1 and 2 for all 9 median (IQR) variables, and three columns separate the two outcome groups completely (see "Supporting observations").

## Paper

Fei Xiao, Xingfeng Cheng, Yuanmei Shi, Hong Cheng, Hong Zhang, Hui Li, Kang Xu. "Clinical characteristics, risk factors, and prognostic modeling for poor outcomes in children with influenza-associated encephalopathy: A retrospective cohort study." *Medicine* 2026; 105(3): e46932.
DOI: [10.1097/MD.0000000000046932](https://doi.org/10.1097/MD.0000000000046932) · Europe PMC: [PMC12826272](https://europepmc.org/article/PMC/PMC12826272)

## Dataset

`medi-105-e46932-s001.xlsx`, sheet `Sheet1`, is transcribed unchanged to `Medicine-2026-PMC12826272-10.1097--md.0000000000046932-influenza-encephalopathy-children.csv`: one row per child (`IAE0001`-`IAE0198`), 88 rows with `Outcome` = Poor followed by 110 rows with Good, and 26 clinical columns.

What the paper says about these data:

- Table 1 caption: "Baseline characteristics of children with influenza-associated encephalopathy according to prognosis." Table 1 lists weight, glucose and sodium as "mean ± standard deviation" and age, blood pressure, ALT, creatinine, troponin-T and BNP as median (IQR).
- 2.1 Study design and setting: "All eligible cases were drawn from a consecutive series of admissions between January 2015 and December 2022".
- 2.3 Data collection and variables assessed: "Clinical and laboratory data were retrospectively retrieved from the hospital’s integrated electronic medical record system by trained data abstractors using a standardized data extraction template."
- Results 3.1: "lower serum sodium (133.4 ± 4.1 mmol/L, P = .001)".
- Article footnotes: "All data generated or analyzed during this study are included in this published article [and its supplementary information files]." and "Supplemental digital content “IAE_patient_data” is available for this article".
- No sentence in the Methods, captions or footnotes mentions simulation, random generation or synthetic data.

## Finding

```python
# sketch (pseudocode; replay.py is the exact recipe). One stream, seed 42, Poor group (n = 88)
# then Good group (n = 110), column after column:
np.random.seed(42)            # 32-bit words 0-6839 are consumed by draws that are not identified
age     = randint(10, 31, 88), randint(12, 47, 110)
weight  = round(normal(10.5, 3.7, 88), 1), round(normal(13.5, 4.2, 110), 1) + 0.05
sbp     = randint(84, 101, 88), randint(89, 106, 110)
dbp     = randint(49, 64, 88), randint(53, 68, 110)
glucose = round(normal(7.0, 2.4, 88), 1), round(normal(6.8, 1.9, 110), 1) + 0.05
sodium  = round(normal(133.4, 4.1, 88), 1), round(normal(135.6, 3.7, 110), 1)
# later in the same stream: ALT, BNP, GCS, troponin-T, creatinine; then mechanical ventilation, days
# each binary column, separately:  np.random.seed(42); rows = np.random.choice(n, k, replace=False)  -> 1
```

`replay.py` has the exact recipe for every column.

- **Ranges and distributions.** Sodium, weight and glucose are normal draws printed to 0.1. All other continuous columns are uniform integers over narrow, group-specific ranges: for example SBP is 84-100 (Poor) and 89-105 (Good), troponin-T is 35-41 and 22-25, BNP is 350-417 and 180-209, GCS is 5-9 and 11-13. ALT is an integer plus 0.5 in the Poor group and an integer in the Good group.
- **Binary columns.** For 13 columns the rows marked 1 are `np.random.choice(n, k, replace=False)` after a fresh `seed(42)`, with k equal to the count in the sheet; those counts equal Tables 1 and 2. Mechanical ventilation and days from fever (Good) are uniform thresholds: `u < p` with p in (0.5363, 0.5538] (Poor) and (0.2239, 0.2523] (Good), which contains 48/88 and 26/110; and `choice([1, 2, 3], p=[0.2, 0.7, 0.1])`.
- **Offsets.** In the Good group, weight and glucose are the printed grid plus 0.05; in the Poor group, ALT is plus 0.5. The replay checks both.
- **Derived columns.** None: each column is generated directly.
- The paper does not state that these values were simulated.

Run `python replay.py`; it writes `compare.csv` and prints `5148 of 5148 cells reproduced (26 columns x 198 rows).`

## Published vs generated values

Weight, glucose and sodium (generated shown rounded as printed) and five other columns; first and last rows of each group. All 26 columns and all rows are in `compare.csv`, with the exact generated value and `diff`.

<table>
<tr><th rowspan="2">row</th><th rowspan="2">Outcome</th><th colspan="2">Weight_kg</th><th colspan="2">Glucose_mmol_L</th><th colspan="2">Sodium_mmol_L</th><th colspan="2">Age_months</th><th colspan="2">SBP_mmHg</th><th colspan="2">ALT_U_L</th><th colspan="2">BNP_pg_mL</th><th colspan="2">Abnormal_MRI</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>Poor</td><td>7.3</td><td>7.3</td><td>5.1</td><td>5.1</td><td>136.3</td><td>136.3</td><td>23</td><td>23</td><td>89</td><td>89</td><td>55.5</td><td>55.5</td><td>366</td><td>366</td><td>1</td><td>1</td></tr>
<tr><td>2</td><td>Poor</td><td>14.1</td><td>14.1</td><td>6.1</td><td>6.1</td><td>133.1</td><td>133.1</td><td>27</td><td>27</td><td>89</td><td>89</td><td>39.5</td><td>39.5</td><td>384</td><td>384</td><td>0</td><td>0</td></tr>
<tr><td>3</td><td>Poor</td><td>11.4</td><td>11.4</td><td>5.6</td><td>5.6</td><td>136.6</td><td>136.6</td><td>26</td><td>26</td><td>87</td><td>87</td><td>53.5</td><td>53.5</td><td>415</td><td>415</td><td>0</td><td>0</td></tr>
<tr><td>87</td><td>Poor</td><td>8.4</td><td>8.4</td><td>6.7</td><td>6.7</td><td>130.6</td><td>130.6</td><td>29</td><td>29</td><td>92</td><td>92</td><td>54.5</td><td>54.5</td><td>411</td><td>411</td><td>1</td><td>1</td></tr>
<tr><td>88</td><td>Poor</td><td>3</td><td>3.0</td><td>10.2</td><td>10.2</td><td>133.9</td><td>133.9</td><td>17</td><td>17</td><td>88</td><td>88</td><td>52.5</td><td>52.5</td><td>364</td><td>364</td><td>1</td><td>1</td></tr>
<tr><td>89</td><td>Good</td><td>15.55</td><td>15.55</td><td>6.85</td><td>6.85</td><td>132.3</td><td>132.3</td><td>40</td><td>40</td><td>94</td><td>94</td><td>35</td><td>35.0</td><td>199</td><td>199</td><td>1</td><td>1</td></tr>
<tr><td>90</td><td>Good</td><td>21.75</td><td>21.75</td><td>5.45</td><td>5.45</td><td>134.4</td><td>134.4</td><td>37</td><td>37</td><td>91</td><td>91</td><td>36</td><td>36.0</td><td>189</td><td>189</td><td>0</td><td>0</td></tr>
<tr><td>91</td><td>Good</td><td>10.15</td><td>10.15</td><td>7.45</td><td>7.45</td><td>138.4</td><td>138.4</td><td>41</td><td>41</td><td>89</td><td>89</td><td>34</td><td>34.0</td><td>193</td><td>193</td><td>0</td><td>0</td></tr>
<tr><td>197</td><td>Good</td><td>16.25</td><td>16.25</td><td>4.65</td><td>4.65</td><td>137.5</td><td>137.5</td><td>42</td><td>42</td><td>94</td><td>94</td><td>38</td><td>38.0</td><td>190</td><td>190</td><td>1</td><td>1</td></tr>
<tr><td>198</td><td>Good</td><td>14.15</td><td>14.15</td><td>11.15</td><td>11.15</td><td>133.8</td><td>133.8</td><td>15</td><td>15</td><td>103</td><td>103</td><td>39</td><td>39.0</td><td>191</td><td>191</td><td>0</td><td>0</td></tr>
</table>


## Supporting observations (`python checks.py`)

1. **Table 1 parameters.** The sodium draws use exactly the printed mean ± SD (133.4 ± 4.1 and 135.6 ± 3.7). For weight (10.5 ± 3.7 and 13.5 ± 4.2) and glucose (7.0 ± 2.4 and 6.8 ± 1.9) the SDs equal the printed ones but two of the four means differ from Table 1 (11.3 and 6.3 printed for Poor weight and Good glucose; the other two are within 0.1).
2. **Binary counts.** 13 of 14 binary columns have exactly the Table 1/2 counts in both groups. Mechanical ventilation has 50/88 and 25/110 in the sheet against 48/88 and 26/110 in Table 2.
3. **Tests against the paper.** Recomputed from the sheet, the Mann-Whitney U values differ from the printed ones for all 9 median (IQR) variables (e.g. age 1890.5 vs 3941.5; GCS 0 vs 2983.0). Troponin-T, BNP and GCS have no overlap between Poor and Good (U = 0). The sodium t is 3.39, equal to the printed t; weight is 3.84 (printed 3.65) and glucose 1.85 (printed 2.39, P = .018).
4. **Quartiles outside the data.** For 16 of 18 column-groups at least one printed quartile lies outside the sheet's min-max range (e.g. BNP Poor "366 (180–822)" against a sheet range of 352-417).
5. **Printed precision.** Good weight and glucose are all odd multiples of 0.05, Poor weight and glucose multiples of 0.1; Poor ALT is all x.5. Sodium is on a 0.1 grid in both groups.
6. **The paper's χ² values.** The χ² printed for the binary rows do not equal those computed from the paper's own counts, with or without continuity correction (e.g. seizures 15.36 printed; 17.90 / 16.71 from 57/88 vs 38/110).
7. **Patient IDs** run `IAE0001`-`IAE0198` in row order.

## Not explained

- **Unidentified draws.** The generator was used for other draws before, between and after the columns above (apart from the separately reseeded blocks that use words 0-219): 32-bit words 0-6839, 9313-13473, 14845-20674, 21071-21862 and beyond 21983 are not accounted for. They could be columns not in the sheet (e.g. sex, which Table 1 reports) or discarded draws.
- **Why the parameters differ from Table 1** for Poor weight (10.5 vs 11.3) and Good glucose (6.8 vs 6.3), and why the Good weight and glucose and the Poor ALT carry a fixed offset (+0.05, +0.5).
- **Bounds.** For BNP (Poor), an upper bound anywhere from 417 to 419 gives the same values; others are fixed by the data range.
- **Table 3 and the figures** (outcome composition, regression results, ROC curve) are not in the sheet and were not compared.
- Whether the paper's tables were computed from this sheet. Observation 3 suggests that at least the median/U rows were not.

## Open checks

- Whether Figure 2A-E (proportions above clinical thresholds) and the ROC and calibration figures match this sheet.
- Whether the hospital's original records exist and match; an earlier version (thesis, preprint) was searched for in Europe PMC (by title and authors) and none was found; a 2025 paper from overlapping authors on D-dimer in influenza-associated encephalopathy was not compared.

## Technical notes

- NumPy's legacy `RandomState` yields 32-bit words. `randint` uses one word per accepted draw (masked rejection), `random_sample` two words, `standard_normal` four words per pair (polar method). `replay.py` prints a stream map; the blocks run contiguously from word 6840 through 9313 (age, weight, SBP, DBP, glucose, sodium), from 13474 through 14845 (ALT, BNP, GCS, troponin-T, creatinine) and from 20675 (mechanical ventilation, then days from fever, Poor, after 792 skipped words). Days from fever (Good) and the binary columns start at word 0.
- The detector's own labelling of the sodium block is `numpy_legacy:normal:even:w1`, seed 42, stream positions 3468-3555 (Poor) and 3556-3665 (Good) among the normal draws, counted after one word.
- Skipped words are read raw with `randint(0, 2**32, dtype=np.uint32)`.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | medi-105-e46932-s001.xlsx [Sheet1], column 'Sodium_mmol_L' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(135.6, 3.7, 3666)` | — | 3556–3665 | 110 of 110 |
| F1B2 | medi-105-e46932-s001.xlsx [Sheet1], column 'Sodium_mmol_L' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(133.4, 4.1, 3556)` | — | 3468–3555 | 88 of 88 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Medicine-2026-PMC12826272-10.1097--md.0000000000046932-influenza-encephalopathy-children.csv` | the supplementary sheet, transcribed unchanged |
| `replay.py` | regenerates every column with NumPy only, writes `compare.csv`, exits non-zero on a mismatch |
| `compare.csv` | published, generated (exact) and diff for every cell |
| `checks.py` | the sheet against Tables 1 and 2 (summaries, U and t statistics, counts, rounding grids) |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (article footnotes). "The authors have no funding and conflicts of interest to disclose."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
