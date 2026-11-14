"""Regenerate the supplementary spreadsheet medi-105-e46932-s001.xlsx (Sheet1) of
"Clinical characteristics, risk factors, and prognostic modeling for poor outcomes in children
with influenza-associated encephalopathy" from NumPy's legacy seeded generator (seed 42).

NumPy only.  Writes compare.csv (published, generated, diff for every column) and exits
non-zero unless every cell is reproduced at its printed precision.

Layout of the sheet: rows 1-88 are Outcome = Poor, rows 89-198 are Outcome = Good.  Every
variable is generated once for the Poor group and once for the Good group, in that order.

Stream bookkeeping.  The legacy generator is a Mersenne Twister that yields 32-bit words.
`randint` takes one word per accepted draw (masked rejection), `random_sample` two words,
`standard_normal` four words per pair of draws (polar method, with rejection).  Where the
program ran other draws that this script does not identify, the unknown words are skipped
with `skip()`, which reads raw 32-bit words.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 42
N_POOR, N_GOOD = 88, 110


def stream_at(word):
    """RandomState(42) advanced to absolute 32-bit word index `word` (raw words skipped)."""
    rs = np.random.RandomState(SEED)
    if word:
        rs.randint(0, 2**32, size=word, dtype=np.uint32)
    return rs


def skip(rs, words):
    rs.randint(0, 2**32, size=words, dtype=np.uint32)


MARKS = []   # (label, generator state): used to print the stream map (32-bit word index after each block)


def mark(label, rs):
    MARKS.append((label, rs.get_state()))


# --- read the published sheet ------------------------------------------------------------
csv_path = next(HERE.glob('Medicine-*.csv'))
with open(csv_path, encoding='utf-8') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == N_POOR + N_GOOD
assert [r['Outcome'] for r in rows] == ['Poor'] * N_POOR + ['Good'] * N_GOOD
COLS = list(rows[0])
PUB = {c: np.array([float(r[c]) for r in rows]) for c in COLS if c not in ('Patient_ID', 'Outcome')}

# GEN[col] = (generated values (exact, before rounding), step, shift): the published value is
# round((gen - shift) / step) * step + shift.
GEN = {}
INT = (1.0, 0.0)          # integers: step 1, no shift


def put(col, poor, good, step, shift_poor=0.0, shift_good=0.0):
    GEN[col] = (np.concatenate([poor, good]), step,
                np.concatenate([np.full(N_POOR, shift_poor), np.full(N_GOOD, shift_good)]))


def randint(rs, lo, hi_excl, n):
    return rs.randint(lo, hi_excl, size=n).astype(float)


# --- Program A: one stream, 32-bit words from index 6840 ---------------------------------
# Age, weight, SBP, DBP, glucose and sodium are drawn one after the other, Poor then Good.
# Words 0-6839 are used by draws that are not identified (see README, "Not explained").
rs = stream_at(6840)
age = (randint(rs, 10, 31, N_POOR), randint(rs, 12, 47, N_GOOD))
mark('Age_months', rs)
z_wt = (rs.standard_normal(N_POOR), rs.standard_normal(N_GOOD))
mark('Weight_kg', rs)
sbp = (randint(rs, 84, 101, N_POOR), randint(rs, 89, 106, N_GOOD))
mark('SBP_mmHg', rs)
dbp = (randint(rs, 49, 64, N_POOR), randint(rs, 53, 68, N_GOOD))
mark('DBP_mmHg', rs)
z_gl = (rs.standard_normal(N_POOR), rs.standard_normal(N_GOOD))
mark('Glucose_mmol_L', rs)
z_na = (rs.standard_normal(N_POOR), rs.standard_normal(N_GOOD))
mark('Sodium_mmol_L', rs)
put('Age_months', *age, 1.0)
# normal(10.5, 3.7) printed to 0.1; Good: normal(13.5, 4.2) printed to 0.1, plus 0.05
put('Weight_kg', 10.5 + 3.7 * z_wt[0], 13.5 + 4.2 * z_wt[1] + 0.05, 0.1, 0.0, 0.05)
put('SBP_mmHg', *sbp, 1.0)
put('DBP_mmHg', *dbp, 1.0)
put('Glucose_mmol_L', 7.0 + 2.4 * z_gl[0], 6.8 + 1.9 * z_gl[1] + 0.05, 0.1, 0.0, 0.05)
put('Sodium_mmol_L', 133.4 + 4.1 * z_na[0], 135.6 + 3.7 * z_na[1], 0.1)

# --- Program B: one stream, 32-bit words from index 13474 --------------------------------
rs = stream_at(13474)
alt = (randint(rs, 38, 58, N_POOR) + 0.5, randint(rs, 27, 47, N_GOOD))   # Poor: integer + 0.5
mark('ALT_U_L', rs)
bnp = (randint(rs, 350, 418, N_POOR), randint(rs, 180, 210, N_GOOD))
mark('BNP_pg_mL', rs)
gcs = (randint(rs, 5, 10, N_POOR), randint(rs, 11, 14, N_GOOD))
mark('GCS', rs)
trop = (randint(rs, 35, 42, N_POOR), randint(rs, 22, 26, N_GOOD))
mark('TroponinT_ng_L', rs)
creat = (randint(rs, 40, 45, N_POOR), randint(rs, 37, 42, N_GOOD))
mark('Creatinine_umol_L', rs)
put('ALT_U_L', *alt, 1.0, 0.5, 0.0)
put('BNP_pg_mL', *bnp, 1.0)
put('GCS', *gcs, 1.0)
put('TroponinT_ng_L', *trop, 1.0)
put('Creatinine_umol_L', *creat, 1.0)

# --- Program C: one stream; mechanical ventilation, then Days poor ------------------------
# 32-bit word 20675 is odd, so the doubles are not aligned to the start of the stream.
rs = stream_at(20675)
u_poor, u_good = rs.random_sample(N_POOR), rs.random_sample(N_GOOD)
mark('Mechanical_ventilation', rs)
P_MV = (48 / 88, 26 / 110)    # the Table 2 proportions (any value in the printed interval works)
put('Mechanical_ventilation', (u_poor < P_MV[0]).astype(float), (u_good < P_MV[1]).astype(float), 1.0)
skip(rs, 792)                  # words 21071-21862: not identified
days_poor = randint(rs, 1, 4, N_POOR)
mark('Days_fever_to_admission (Poor)', rs)

# Days from fever to admission, Good: choice([1, 2, 3], p=[0.2, 0.7, 0.1]) from the start of the stream
rs = stream_at(0)
days_good = rs.choice([1, 2, 3], size=N_GOOD, p=[0.2, 0.7, 0.1]).astype(float)
mark('Days_fever_to_admission (Good)', rs)
put('Days_fever_to_admission', days_poor, days_good, 1.0)

# --- Binary columns: np.random.seed(42); np.random.choice(n, k, replace=False) ------------
# One fresh seed per column and group; the rows chosen get 1.  k is the published count.
BINARY = ['Abnormal_MRI', 'ARDS', 'Any_comorbidity', 'Neurological_disease', 'Congenital_heart_disease',
          'Chronic_lung_disease', 'Seasonal_flu_vaccine', 'Seizures', 'Impaired_consciousness',
          'EEG_abnormalities', 'Septic_shock', 'Corticosteroid_therapy', 'IVIG_therapy']


def chosen(n, k):
    g = np.zeros(n)
    rs = np.random.RandomState(SEED)
    g[rs.choice(n, k, replace=False)] = 1.0
    if n == N_POOR and k == int(PUB['Abnormal_MRI'][:N_POOR].sum()):
        mark('Abnormal_MRI (Poor; every binary column starts at word 0)', rs)
    if n == N_GOOD and k == int(PUB['Abnormal_MRI'][N_POOR:].sum()):
        mark('Abnormal_MRI (Good; every binary column starts at word 0)', rs)
    return g


for c in BINARY:
    k_poor, k_good = int(PUB[c][:N_POOR].sum()), int(PUB[c][N_POOR:].sum())
    put(c, chosen(N_POOR, k_poor), chosen(N_GOOD, k_good), 1.0)

# --- compare -----------------------------------------------------------------------------
out = [{'row': i + 1, 'Patient_ID': r['Patient_ID'], 'Outcome': r['Outcome']} for i, r in enumerate(rows)]
tally = {}
for c in COLS:
    if c not in GEN:
        continue
    gen, step, shift = GEN[c]
    pub = PUB[c]
    printed = np.round((gen - shift) / step) * step + shift
    ok = np.abs(printed - pub) < 1e-9
    tally[c] = (int(ok.sum()), len(ok))
    for i, o in enumerate(out):
        d = pub[i] - gen[i]
        o[c + '_published'] = rows[i][c]
        o[c + '_generated'] = repr(float(gen[i]))
        o[c + '_diff'] = '0' if d == 0 else f'{d:.2e}'

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# stream map: the 32-bit word index the generator has reached after each block
ref = np.random.RandomState(SEED)
index = {}
for w in range(23000):
    st = ref.get_state()
    index[(st[1].tobytes(), st[2])] = w
    ref.randint(0, 2**32, size=1, dtype=np.uint32)
print('Stream map (32-bit words consumed from the seed, after each block):')
for label, st in MARKS:
    print(f'   after {label}: word {index[(st[1].tobytes(), st[2])]}')
print()

# parameter ranges that give identical values (informational)
for name, u, v in (('Poor', u_poor, PUB['Mechanical_ventilation'][:N_POOR]), ('Good', u_good, PUB['Mechanical_ventilation'][N_POOR:])):
    print(f'Mechanical_ventilation {name}: u < p reproduces the column for any p in '
          f'({u[v == 1].max():.4f}, {u[v == 0].min():.4f}]')
u_days = stream_at(0).random_sample(N_GOOD)
d = PUB['Days_fever_to_admission'][N_POOR:]
print('Days_fever_to_admission Good: draw u < t1 -> 1, u < t2 -> 2, else 3 reproduces the column for t1 in '
      f'({u_days[d == 1].max():.4f}, {u_days[d == 2].min():.4f}] and t2 in ({u_days[d == 2].max():.4f}, {u_days[d == 3].min():.4f}]\n')

for c, (k, n) in tally.items():
    print(f'{c}: {k} of {n} cells reproduced')
ok = sum(k for k, _ in tally.values())
n = sum(m for _, m in tally.values())
print(f'\n{ok} of {n} cells reproduced ({len(tally)} columns x {N_POOR + N_GOOD} rows).')
sys.exit(0 if ok == n else 1)
