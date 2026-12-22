"""Sanity test on SYNTHETIC walking force signals with a planted higher stride variability in 'patients'. Not a result."""
import numpy as np
from parkinson_gait import build_table, run_analysis, FS
rng = np.random.default_rng(1)
def foot(n_strides, mean, cv, stance_frac):
    t_end = 0; sig_len = int((n_strides * mean * 1.3 + 5) * FS); f = np.zeros(sig_len)
    t = 1.0
    for _ in range(n_strides):
        stride = max(0.6, rng.normal(mean, cv * mean)); st = stance_frac * stride
        i0, i1 = int(t * FS), int((t + st) * FS)
        f[i0:i1] += 600 * np.sin(np.linspace(0, np.pi, i1 - i0)) ** 0.5
        t += stride
    return f + rng.normal(0, 5, f.size)
recs = []
for grp, cv in ((0, 0.025), (1, 0.05)):
    for s in range(30):
        for trial in range(2):
            m = rng.normal(1.1, 0.06); sf = 0.62 + 0.02 * grp
            recs.append(dict(subject=f"Ga{'Pt' if grp else 'Co'}{s:02d}", study="Ga", label=grp,
                             left=foot(100, m, cv, sf), right=foot(100, m, cv, sf)))
tab = build_table(recs)
for l in run_analysis(tab, n_perm=50, tag="synth_gait_"): print(l)
