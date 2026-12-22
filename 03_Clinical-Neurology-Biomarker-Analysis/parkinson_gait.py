"""
Project 5, part A: Gait in Parkinson's disease (PhysioNet "Gait in Parkinson's Disease", Hausdorff et al.)

Data format assumed (check against the dataset page): text files such as GaPt03_01.txt / GaCo01_01.txt,
19 columns sampled at 100 Hz: time, 8 left-foot sensors, 8 right-foot sensors,
total force left (column 18), total force right (column 19). Pt = patient, Co = control.

  H1: stride-time variability (CV) is higher in people with Parkinson's disease than in controls.
  H2: gait features classify patients versus controls above chance with SUBJECT-WISE cross-validation
      (all trials of one person stay in the same fold, otherwise accuracy is inflated).

Run:  python parkinson_gait.py --folder path/to/gaitpdb
"""
import argparse, glob, os, re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.stats import false_discovery_control
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score

FS = 100  # Hz
FEATURES = ["stride_time_s", "stride_cv_pct", "stance_pct", "swing_cv_pct", "asymmetry_pct"]
LABELS = {"stride_time_s": "Mean stride time (s)", "stride_cv_pct": "Stride-time CV (%)",
          "stance_pct": "Stance (% of stride)", "swing_cv_pct": "Swing-time CV (%)",
          "asymmetry_pct": "Left-right stride asymmetry (%)"}


# ------------------------------------------------------------ signal processing
def contacts(force, fs=FS):
    """Heel-strike and toe-off sample indices from total vertical force."""
    f = pd.Series(force).rolling(5, center=True, min_periods=1).mean().values
    thr = 0.15 * np.percentile(f, 95)
    on = (f > thr).astype(int)
    d = np.diff(on)
    return np.where(d == 1)[0] + 1, np.where(d == -1)[0] + 1

def foot_cycles(force, fs=FS):
    """Stride, stance and swing times (s) for one foot, with implausible strides removed."""
    hs, to = contacts(force, fs)
    stride, stance = [], []
    for i in range(len(hs) - 1):
        t_off = to[(to > hs[i]) & (to < hs[i + 1])]
        if len(t_off):
            stride.append((hs[i + 1] - hs[i]) / fs); stance.append((t_off[0] - hs[i]) / fs)
    stride, stance = np.array(stride), np.array(stance)
    if len(stride) < 10: return None
    keep = (stride > 0.5 * np.median(stride)) & (stride < 2.0 * np.median(stride))   # drop turns/pauses
    return stride[keep], stance[keep], (stride - stance)[keep]

def trial_features(left, right, fs=FS):
    L, R = foot_cycles(left, fs), foot_cycles(right, fs)
    if L is None or R is None: return None
    stride = np.r_[L[0], R[0]]; stance = np.r_[L[1], R[1]]; swing = np.r_[L[2], R[2]]
    return dict(stride_time_s=stride.mean(), stride_cv_pct=100 * stride.std() / stride.mean(),
                stance_pct=100 * (stance / stride).mean(), swing_cv_pct=100 * swing.std() / swing.mean(),
                asymmetry_pct=100 * abs(L[0].mean() - R[0].mean()) / stride.mean(), n_strides=len(stride))


# ------------------------------------------------------------ data
def parse_name(path):
    m = re.match(r"(Ga|Ju|Si)(Pt|Co)(\d+)_(\d+)", os.path.basename(path))
    if not m: return None
    study, grp, sid, _ = m.groups()
    return dict(study=study, label=1 if grp == "Pt" else 0, subject=f"{study}{grp}{sid}")

def load_folder(folder):
    recs = []
    for p in sorted(glob.glob(os.path.join(folder, "*.txt"))):
        info = parse_name(p)
        if info is None: continue
        data = np.loadtxt(p)
        if data.ndim != 2 or data.shape[1] < 19: continue
        recs.append(dict(info, left=data[:, 17], right=data[:, 18]))
    return recs

def build_table(recs):
    rows = []
    for r in recs:
        f = trial_features(r["left"], r["right"])
        if f: rows.append(dict(subject=r["subject"], study=r["study"], label=r["label"], **f))
    return pd.DataFrame(rows)


# ------------------------------------------------------------ analysis
def grouped_cv_predict(X, y, groups, n_splits=5):
    oof = np.zeros(len(y))
    for tr, te in GroupKFold(n_splits).split(X, y, groups):
        m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced"))
        m.fit(X[tr], y[tr]); oof[te] = m.predict_proba(X[te])[:, 1]
    return oof

def run_analysis(tab, n_perm=200, tag="gait", seed=0):
    out = []
    subj = tab.groupby("subject").agg(label=("label", "first"), study=("study", "first"), **{f: (f, "mean") for f in FEATURES})
    out.append(f"{len(tab)} trials from {len(subj)} subjects ({int(subj.label.sum())} patients, {int((1 - subj.label).sum())} controls)")
    # H1 and feature comparison at subject level
    ps = []
    for f in FEATURES:
        a, b = subj.loc[subj.label == 1, f], subj.loc[subj.label == 0, f]
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided"); ps.append(p)
        out.append(f"{LABELS[f]}: patients median {a.median():.2f} (IQR {a.quantile(.25):.2f}-{a.quantile(.75):.2f}), "
                   f"controls {b.median():.2f} ({b.quantile(.25):.2f}-{b.quantile(.75):.2f}), Mann-Whitney p={p:.4f}")
    padj = false_discovery_control(ps, method="bh")
    out.append("FDR-adjusted p: " + ", ".join(f"{f}={q:.4f}" for f, q in zip(FEATURES, padj)))
    fig, ax = plt.subplots(1, len(FEATURES), figsize=(3 * len(FEATURES), 3.4))
    for a, f in zip(ax, FEATURES):
        a.boxplot([subj.loc[subj.label == 0, f], subj.loc[subj.label == 1, f]])
        a.set_xticklabels(["control", "PD"]); a.set_title(LABELS[f], fontsize=8)
    plt.tight_layout(); plt.savefig(f"{tag}1_features.png", dpi=200); plt.close()
    # H2: subject-wise cross-validation
    X, y, g = tab[FEATURES].values, tab.label.values, tab.subject.values
    oof = grouped_cv_predict(X, y, g)
    acc = ((oof > 0.5) == y).mean(); auc = roc_auc_score(y, oof)
    out.append(f"Subject-wise 5-fold CV: accuracy {acc:.2f}, AUC {auc:.2f}")
    for st, sub in tab.assign(oof=oof).groupby("study"):
        if sub.label.nunique() == 2:
            out.append(f"  study {st}: accuracy {((sub.oof > 0.5) == sub.label).mean():.2f}, AUC {roc_auc_score(sub.label, sub.oof):.2f}")
    # permutation test: shuffle labels ACROSS subjects
    rng = np.random.default_rng(seed); subjects = subj.index.values; lab = subj.label.values
    null = []
    for _ in range(n_perm):
        mp = dict(zip(subjects, rng.permutation(lab)))
        yp = tab.subject.map(mp).values
        null.append(((grouped_cv_predict(X, yp, g) > 0.5) == yp).mean())
    null = np.array(null); p_perm = (1 + (null >= acc).sum()) / (1 + n_perm)
    out.append(f"Permutation null mean {null.mean():.2f}; p = {p_perm:.3f}")
    fig, a = plt.subplots(figsize=(4.5, 3.5)); a.hist(null, bins=20, color="0.7"); a.axvline(acc, c="C3", label="observed")
    a.set_xlabel("Accuracy"); a.legend(); plt.tight_layout(); plt.savefig(f"{tag}2_permutation.png", dpi=200); plt.close()
    m = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000, class_weight="balanced")).fit(X, y)
    fig, a = plt.subplots(figsize=(5, 3)); a.barh([LABELS[f] for f in FEATURES], m[-1].coef_[0])
    a.set_xlabel("Standardised logistic coefficient (positive = more PD-like)"); plt.tight_layout()
    plt.savefig(f"{tag}3_coefficients.png", dpi=200); plt.close()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--folder", required=True)
    tab = build_table(load_folder(ap.parse_args().folder))
    tab.to_csv("gait_features_per_trial.csv", index=False)
    lines = run_analysis(tab)
    open("gait_results_summary.txt", "w").write("\n".join(lines)); print("\n".join(lines))
