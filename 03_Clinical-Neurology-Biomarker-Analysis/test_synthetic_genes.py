"""Check the gene-expression code on a SYNTHETIC GTEx-shaped table (made-up numbers). Not a result."""
import numpy as np, pandas as pd
from gene_expression_gtex import analyse, GENES
rng = np.random.default_rng(0)
regions = ["Brain - Cortex", "Brain - Frontal Cortex (BA9)", "Brain - Hippocampus", "Brain - Cerebellum", "Brain - Amygdala"]
genes = [g for lst in GENES.values() for g in lst]
tab = pd.DataFrame(rng.lognormal(1.5, 1, (len(genes), len(regions))), columns=regions)
tab.insert(0, "Description", genes); tab.insert(0, "Name", [f"ENSG{i:011d}.1" for i in range(len(genes))])
tab["Liver"] = 1.0
tab.loc[tab.Description == "GRIN2A", "Brain - Hippocampus"] = 200.0            # planted: high in hippocampus
tab = pd.concat([tab, pd.DataFrame({"Name": ["x"], "Description": ["SCN1A"], **{r: [0.1] for r in regions}, "Liver": [1.0]})])  # duplicate symbol
for l in analyse(tab, tag="synth_gene_"): print(l)
