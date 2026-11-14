"""Consistency checks that need no generator: the sheet against the paper's own Tables 1 and 2.

Run: python checks.py   (needs numpy and scipy)
The paper values below are copied from Table 1 and Table 2 of the article
(Poor outcome n = 88, Good outcome n = 110).
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(next(HERE.glob('Medicine-*.csv')), encoding='utf-8')))
P = [r for r in rows if r['Outcome'] == 'Poor']
G = [r for r in rows if r['Outcome'] == 'Good']


def col(rs, c):
    return np.array([float(r[c]) for r in rs])


print(f'1. Sheet: {len(rows)} rows, {len(P)} Poor then {len(G)} Good; Patient_ID '
      f'{rows[0]["Patient_ID"]}..{rows[-1]["Patient_ID"]}, '
      f'sequential: {[r["Patient_ID"] for r in rows] == [f"IAE{i:04d}" for i in range(1, 199)]}')

# ---- 2. mean +- SD rows of Table 1 ------------------------------------------------------
print('\n2. Table 1 "mean ± SD" rows: paper vs the sheet (Poor | Good)')
MEANSD = {'Weight_kg': ('11.3 ± 3.7', '13.5 ± 4.2', 3.65), 'Glucose_mmol_L': ('7.1 ± 2.4', '6.3 ± 1.9', 2.39),
          'Sodium_mmol_L': ('133.4 ± 4.1', '135.6 ± 3.7', 3.39)}
for c, (pp, pg, t_paper) in MEANSD.items():
    a, b = col(P, c), col(G, c)
    t = stats.ttest_ind(a, b).statistic
    print(f'   {c:15s} paper {pp:12s}| {pg:12s}  sheet {a.mean():6.2f} ± {a.std(ddof=1):4.2f} | '
          f'{b.mean():6.2f} ± {b.std(ddof=1):4.2f}   t: paper {t_paper}, sheet {abs(t):.2f}')

# ---- 3. median (IQR) rows ---------------------------------------------------------------
print('\n3. Table 1/2 "median (IQR)" rows: paper vs the sheet (Poor | Good), and the Mann-Whitney U')
MEDIAN = {'Age_months': ('20 (10–36)', '30 (18–52)', 3941.5), 'SBP_mmHg': ('92 (84–101)', '98 (89–106)', 3756.0),
          'DBP_mmHg': ('56 (49–64)', '61 (53–68)', 3820.0), 'ALT_U_L': ('47 (28–79)', '36 (21–58)', 4085.5),
          'Creatinine_umol_L': ('42 (35–58)', '39 (32–49)', 4148.0), 'TroponinT_ng_L': ('38 (22–88)', '24 (15–42)', 3620.0),
          'BNP_pg_mL': ('366 (180–822)', '204 (98–412)', 3502.0), 'GCS': ('7 (5–10)', '12 (10–14)', 2983.0),
          'Days_fever_to_admission': ('2.0 (1.0–3.0)', '2.0 (1.0–2.0)', 4456.0)}


def med(x):
    q1, m, q3 = np.percentile(x, [25, 50, 75])
    return f'{m:g} ({q1:g}–{q3:g})'


complete_separation = []
for c, (pp, pg, u_paper) in MEDIAN.items():
    a, b = col(P, c), col(G, c)
    u = stats.mannwhitneyu(a, b).statistic
    u_min = min(u, len(a) * len(b) - u)
    if u_min == 0:
        complete_separation.append(c)
    print(f'   {c:23s} paper {pp:15s}| {pg:15s}  sheet {med(a):15s}| {med(b):15s}  U: paper {u_paper:g}, sheet {u_min:g}')
print(f'   columns where no Poor value overlaps a Good value (U = 0): {complete_separation}')

# ---- 4. paper quartiles outside the sheet's range ---------------------------------------
print('\n4. Quartiles the paper reports that lie outside the sheet\'s min-max range for that group')
out = 0
for c, (pp, pg, _) in MEDIAN.items():
    for name, txt, rs in (('Poor', pp, P), ('Good', pg, G)):
        x = col(rs, c)
        nums = [float(s.replace('–', ' ').strip()) for s in txt.replace('(', ' ').replace(')', ' ').replace('–', ' ').split()]
        q1, q3 = nums[1], nums[2]
        bad = [q for q in (q1, q3) if q < x.min() or q > x.max()]
        if bad:
            out += 1
            print(f'   {c:23s}{name}: paper IQR {q1:g}–{q3:g}, sheet range {x.min():g}–{x.max():g}')
print(f'   {out} of {2 * len(MEDIAN)} column-groups have at least one paper quartile outside the sheet range')

# ---- 5. binary columns: counts and chi-square ------------------------------------------
print('\n5. Binary columns: counts of 1 in the sheet vs the paper (Poor, Good) and chi-square')
BIN = {'Abnormal_MRI': (63, 43, 19.65), 'ARDS': (21, 10, 8.37), 'Any_comorbidity': (38, 28, 7.06),
       'Neurological_disease': (11, 4, 5.59), 'Congenital_heart_disease': (9, 7, 0.89),
       'Chronic_lung_disease': (7, 5, 0.87), 'Seasonal_flu_vaccine': (2, 7, 1.97), 'Seizures': (57, 38, 15.36),
       'Impaired_consciousness': (76, 61, 20.38), 'EEG_abnormalities': (42, 28, 9.48), 'Septic_shock': (12, 4, 5.57),
       'Mechanical_ventilation': (48, 26, 17.98), 'Corticosteroid_therapy': (46, 30, 11.40), 'IVIG_therapy': (35, 19, 11.03)}
same = 0
for c, (kp, kg, chi_paper) in BIN.items():
    sp, sg = int(col(P, c).sum()), int(col(G, c).sum())
    same += (sp, sg) == (kp, kg)
    tab = np.array([[sp, len(P) - sp], [sg, len(G) - sg]])
    tab_paper = np.array([[kp, len(P) - kp], [kg, len(G) - kg]])
    print(f'   {c:25s} paper {kp:2d}, {kg:2d}  sheet {sp:2d}, {sg:2d}  chi2 paper {chi_paper:5.2f}; '
          f'from paper counts {stats.chi2_contingency(tab_paper, correction=False)[0]:5.2f} / '
          f'{stats.chi2_contingency(tab_paper)[0]:5.2f} (Yates); from sheet {stats.chi2_contingency(tab, correction=False)[0]:5.2f}')
print(f'   {same} of {len(BIN)} binary columns have exactly the paper\'s counts in both groups')

# ---- 6. rounding grids ------------------------------------------------------------------
print('\n6. Printed precision of each group')


def grid(x, step, shift=0.0):
    return bool(np.all(np.abs(np.round((x - shift) / step) * step + shift - x) < 1e-9))


for c in ('Weight_kg', 'Glucose_mmol_L'):
    print(f'   {c}: Poor on a 0.1 grid {grid(col(P, c), 0.1)}; Good = 0.1 grid + 0.05 {grid(col(G, c), 0.1, 0.05)} '
          f'(Good values on a plain 0.1 grid: {grid(col(G, c), 0.1)})')
print(f'   ALT_U_L: Poor = integer + 0.5 {grid(col(P, "ALT_U_L"), 1, 0.5)}; Good integer {grid(col(G, "ALT_U_L"), 1)}')
print(f'   Sodium_mmol_L: both groups on a 0.1 grid {grid(col(P, "Sodium_mmol_L"), 0.1) and grid(col(G, "Sodium_mmol_L"), 0.1)}')

# ---- 7. generator parameters vs the paper's summaries ----------------------------------
print('\n7. Normal-draw parameters recovered by replay.py vs the paper\'s Table 1 mean ± SD (Poor | Good)')
for c, par, paper in (('Weight_kg', '10.5 ± 3.7 | 13.5 ± 4.2 (+0.05)', '11.3 ± 3.7 | 13.5 ± 4.2'),
                      ('Glucose_mmol_L', '7.0 ± 2.4 | 6.8 ± 1.9 (+0.05)', '7.1 ± 2.4 | 6.3 ± 1.9'),
                      ('Sodium_mmol_L', '133.4 ± 4.1 | 135.6 ± 3.7', '133.4 ± 4.1 | 135.6 ± 3.7')):
    print(f'   {c:15s} generator {par:32s} paper {paper}')

# ---- 8. what the replay leaves open -----------------------------------------------------
ones = [(sum(float(r['Mechanical_ventilation']) for r in rs), len(rs)) for rs in (P, G)]
print(f'\n8. Mechanical_ventilation in the sheet: {ones[0][0]:g}/{ones[0][1]} Poor and {ones[1][0]:g}/{ones[1][1]} Good '
      f'(paper: 48/88 and 26/110); the counts are not fixed at the paper values (replay.py reproduces them as uniform thresholds)')
