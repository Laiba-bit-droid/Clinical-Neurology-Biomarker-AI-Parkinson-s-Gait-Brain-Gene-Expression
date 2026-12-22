"""
Project 5, part B: Expression of ion-channel and epilepsy-associated genes across human brain regions (GTEx v8 median TPM)

Why GTEx and not the full Allen Human Brain Atlas: the Allen microarray files are large and need extra tools;
GTEx publishes one small file of median expression per tissue (about 18 MB). Both are post-mortem bulk-tissue datasets.

  H1: several epilepsy-associated channel genes are expressed in hippocampus and cortex.
  H2: expression differs between hippocampus and cortex for some genes (descriptive log2 fold-change, no p-values:
      GTEx medians are one number per tissue, so tests across samples are not possible from this file).

Run:  python gene_expression_gtex.py            (downloads the file once, needs internet)
      python gene_expression_gtex.py --file GTEx_..._gene_median_tpm.gct.gz
"""
import argparse, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

URL = ("https://storage.googleapis.com/gtex_analysis_v8/rna_seq_data/"
       "GTEx_Analysis_2017-06-05_v8_RNASeQCv1.1.9_gene_median_tpm.gct.gz")

# Hand-picked list (edit freely). Epilepsy association is from the literature; VERIFY each gene before claiming it.
GENES = {
    "Sodium channels (epilepsy-associated)": ["SCN1A", "SCN2A", "SCN8A"],
    "Potassium channels (epilepsy-associated)": ["KCNQ2", "KCNQ3", "KCNT1"],
    "GABA-A receptor (epilepsy-associated)": ["GABRA1", "GABRB3", "GABRG2"],
    "NMDA receptor (epilepsy-associated)": ["GRIN2A", "GRIN2B"],
    "HCN / calcium channels": ["HCN1", "CACNA1A", "CACNA1G", "CACNA1H"],
    "Comparison (housekeeping-like)": ["GAPDH", "ACTB"],
}
CORTEX = ["Brain - Cortex", "Brain - Frontal Cortex (BA9)"]
HIPPO = "Brain - Hippocampus"


def load_gtex(path_or_url=None):
    src = path_or_url or URL
    local = "gtex_median_tpm.gct.gz"
    if path_or_url is None and os.path.exists(local): src = local
    df = pd.read_csv(src, sep="\t", skiprows=2)
    if path_or_url is None and not os.path.exists(local):
        df.to_csv(local, sep="\t", index=False, compression="gzip")      # cache for next time
    return df

def brain_matrix(df, genes):
    """genes x brain-regions table of median TPM (duplicate symbols: keep the highest)."""
    brain = [c for c in df.columns if c.startswith("Brain - ")]
    sub = df[df["Description"].isin(genes)].groupby("Description")[brain].max()
    return sub.reindex([g for g in genes if g in sub.index]), [g for g in genes if g not in sub.index]

def analyse(df, tag="gene"):
    flat = [g for lst in GENES.values() for g in lst]
    M, missing = brain_matrix(df, flat)
    out = []
    if missing: out.append("Genes not found (check symbols): " + ", ".join(missing))
    L = np.log2(M + 1)
    # heatmap of log2(TPM+1)
    fig, ax = plt.subplots(figsize=(9, 6))
    im = ax.imshow(L.values, aspect="auto", cmap="viridis")
    ax.set_yticks(range(len(L))); ax.set_yticklabels(L.index, fontsize=7)
    ax.set_xticks(range(L.shape[1])); ax.set_xticklabels([c.replace("Brain - ", "") for c in L.columns], rotation=75, ha="right", fontsize=7)
    plt.colorbar(im, label="log2(median TPM + 1)"); plt.tight_layout(); plt.savefig(f"{tag}1_heatmap.png", dpi=200); plt.close()
    # hippocampus versus cortex
    cortex_cols = [c for c in CORTEX if c in L.columns]
    if HIPPO in L.columns and cortex_cols:
        lfc = (L[HIPPO] - L[cortex_cols].mean(axis=1))           # difference of log2(TPM+1)
        fig, ax = plt.subplots(figsize=(6, 5))
        lfc.sort_values().plot.barh(ax=ax, color="0.6"); ax.axvline(0, c="k", lw=0.5)
        ax.set_xlabel("log2(TPM+1): hippocampus minus cortex"); plt.tight_layout(); plt.savefig(f"{tag}2_hippocampus_vs_cortex.png", dpi=200); plt.close()
        out.append("Hippocampus minus cortex (difference in log2(TPM+1)), highest first: " +
                   ", ".join(f"{g} {v:+.2f}" for g, v in lfc.sort_values(ascending=False).items()))
        out.append("Median TPM in hippocampus: " + ", ".join(f"{g} {M.loc[g, HIPPO]:.1f}" for g in M.index))
    top = L.mean(axis=1).sort_values(ascending=False)
    out.append("Highest average brain expression: " + ", ".join(f"{g} ({np.expm1(v):.0f} TPM)" for g, v in top.head(5).items()))
    M.to_csv(f"{tag}_selected_genes_median_tpm.csv")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--file", default=None)
    lines = analyse(load_gtex(ap.parse_args().file))
    open("gene_results_summary.txt", "w").write("\n".join(lines)); print("\n".join(lines))
