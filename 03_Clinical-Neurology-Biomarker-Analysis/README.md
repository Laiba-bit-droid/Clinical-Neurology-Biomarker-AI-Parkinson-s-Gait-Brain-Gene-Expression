# Clinical Neurology & Biomarker Analysis: Parkinson's Gait & Brain Gene Expression

Clinical data-science analyses in Python (pandas, SciPy, scikit-learn) and an Excel case-report-form template.

## Repository structure
| File | Content |
|---|---|
| `parkinson_gait.py` | Gait analysis of PhysioNet Parkinson's disease recordings |
| `gene_expression_gtex.py` | Expression of epilepsy-associated ion-channel and receptor genes across human brain regions (GTEx) |
| `make_ecrf.py`, `Stroke_Followup_eCRF_Template.xlsx` | Stroke follow-up eCRF template and the script that builds it |
| `test_synthetic_gait.py`, `test_synthetic_genes.py` | Tests on synthetic data with a known planted effect (sanity checks, not results) |

## 1. Parkinson's gait (`parkinson_gait.py`)
**Question.** Is stride-to-stride variability higher in Parkinson's disease, and can gait features separate patients from controls?

**Data.** PhysioNet "Gait in Parkinson's Disease" (three contributing studies, Ga/Ju/Si): 100 Hz foot-force recordings, one text file per walk, 19 columns (time, 8 left sensors, 8 right sensors, total force left in column 18, total force right in column 19). Download the dataset from PhysioNet and pass its folder to the script.

**Methods.**
1. Heel strikes and toe-offs from total foot force (smoothed signal, 15% of the 95th-percentile force as threshold); implausible strides (outside 0.5-2x the median) removed.
2. Per-trial features: mean stride time, stride-time CV, stance percentage, swing-time CV, left-right asymmetry.
3. Subject-level comparison of patients and controls (Mann-Whitney U, Benjamini-Hochberg FDR).
4. Logistic regression with **subject-wise** 5-fold cross-validation (all trials of one person stay in one fold); permutation test that shuffles labels across subjects; accuracy reported per study.

**Outputs.** `gait_features_per_trial.csv`, `gait_results_summary.txt`, feature box plots, permutation histogram, coefficient plot.

```
python parkinson_gait.py --folder path/to/gaitpdb
```

## 2. Brain gene expression (`gene_expression_gtex.py`)
**Question.** Where in the human brain are epilepsy-associated channel and receptor genes expressed, and how do hippocampus and cortex differ?

**Data.** GTEx v8 median TPM per tissue (one file, about 18 MB, downloaded on the first run). The gene list (sodium, potassium, GABA-A, NMDA, HCN and calcium channel genes plus GAPDH and ACTB for comparison) is defined at the top of the script and can be edited.

**Methods.** `log2(median TPM + 1)` heatmap across GTEx brain regions; hippocampus minus mean of the two cortical samples for each gene. GTEx gives one median per tissue, so no significance tests are computed.

**Outputs.** `gene1_heatmap.png`, `gene2_hippocampus_vs_cortex.png`, `gene_selected_genes_median_tpm.csv`, `gene_results_summary.txt`.

```
python gene_expression_gtex.py
```

## 3. Stroke follow-up eCRF (`Stroke_Followup_eCRF_Template.xlsx`)
An Excel template for a stroke follow-up registry with four sheets: `Legend`, `eCRF_Entry`, `Data_Dictionary` and `Visit_Schedule`. It records consent, demographics, stroke type, onset and admission dates, admission NIHSS, risk factors, treatment, discharge and day-90 modified Rankin Scale and Barthel Index, recurrence, death and follow-up method. Drop-down lists, whole-number and date validation and formula checks (days from onset to admission, favourable 90-day outcome, age range) are built in. The workbook contains no patient data, only one invented example row. `make_ecrf.py` regenerates it.

## Setup
```
pip install -r requirements.txt
```

## Limitations
Observational public data and simple features; the gait files come from different studies and protocols; classification is estimated by cross-validation only; GTEx values are post-mortem bulk-tissue RNA levels from few donors and say nothing about protein or channel function; the gene list is hand-chosen and the eCRF is a template that would need a protocol, ethics approval and clinical review before use. Nothing here is clinical.

## References
- Goldberger AL, et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet. Circulation 101:e215-e220.
- The original gait studies listed on the PhysioNet dataset page.
- GTEx Consortium (2020). The GTEx Consortium atlas of genetic regulatory effects across human tissues. Science 369:1318-1330.
- Brott T, et al. (1989). Measurements of acute cerebral infarction: a clinical examination scale. Stroke 20:864-870.
- van Swieten JC, et al. (1988). Interobserver agreement for the assessment of handicap in stroke patients. Stroke 19:604-607.
- Mahoney FI, Barthel DW (1965). Functional evaluation: the Barthel Index. Md State Med J 14:61-65.
