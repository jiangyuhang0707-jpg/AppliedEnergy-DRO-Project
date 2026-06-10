# AppliedEnergy-DRO-Project

Replication package for the manuscript:

**Robust Cost-Risk Assessment of China's Power-System Transition under Digitalization: A Sample-Wise Integrated Assessment Modelling Approach**

This repository is prepared for the public replication link reported in the manuscript submitted to *Applied Energy*.

Public repository URL: <https://github.com/jiangyuhang0707-jpg/AppliedEnergy-DRO-Project>

## Repository contents

```text
AppliedEnergy-DRO-Project/
  main.tex                         # main LaTeX manuscript
  main.pdf                         # compiled manuscript PDF
  supplementary_material.tex        # supplementary material source
  supplementary_material.pdf        # compiled supplementary PDF
  references.bib / main.bbl         # bibliography files
  sections/                         # manuscript sections
  tables/                           # manuscript LaTeX tables
  supplementary_tables/             # supplementary LaTeX tables
  figures/                          # manuscript figures, PDF/PNG/SVG where available
  data/                             # processed model outputs and reproducibility data
  scripts/                          # Python scripts for sample-wise workflow and figure/table reproduction
```

## Data included

The `data/` folder contains the processed files needed to reproduce the reported figures and tables:

- `full_dro_samplewise_summary.csv`: sample-wise model output summary used for main tables and figures.
- `uncertainty_samples_100.csv`: shared 100-sample uncertainty set.
- `calibration_2024_capacity.csv`: capacity calibration table for Supplementary Table S1.
- `sensitivity_lowcp_samplewise_summary.csv`: LowCP sensitivity sample-wise output summary.
- `sensitivity_lowcp_robust_metrics.xlsx`: processed LowCP sensitivity metrics.
- `sensitivity_scenario_design_lowcp.csv`: one-way sensitivity scenario design.

## Software requirements

Use Python 3.10 or later where possible. The figure/table reproduction scripts use standard scientific Python packages:

```bash
pip install -r requirements.txt
```

For full MESSAGEix re-solving, a working MESSAGEix/ixmp environment and the processed MESSAGEix input database are required. The public package contains the processed sample-wise outputs used to reproduce the manuscript figures and tables directly.

## Reproduce manuscript figures and tables from processed outputs

From the repository root:

```bash
python scripts/25_make_final_paper_figures_from_samplewise.py
python scripts/26_make_final_paper_tables_from_samplewise.py
python scripts/31_make_calibration_validation_table.py
python scripts/33_make_lowcp_sensitivity_tables.py
```

This will regenerate the paper figures in `figures/`, main LaTeX tables in `tables/`, and supplementary tables in `supplementary_tables/`.

## Optional: regenerate uncertainty samples

The paper-ready sample file is already included as `data/uncertainty_samples_100.csv`. To regenerate it from raw uncertainty envelopes, add:

```text
data/raw/atb_renewable_cost_envelope.csv
data/raw/china_demand_growth_envelope.csv
```

Then run:

```bash
python scripts/27_build_uncertainty_samples.py
```

## Optional: full MESSAGEix solve loop

The full sample-wise MESSAGEix solve loop is provided in:

```bash
python scripts/24_run_samplewise_messageix_solve_loop_v1.py
python scripts/32_run_lowcp_sensitivity_samplewise_solve.py
```

These scripts require the full MESSAGEix/ixmp setup and the processed MESSAGEix input CSV database described in the manuscript. The processed outputs from those solve loops are already included in `data/` for transparent figure/table reproduction.

## Citation

Please cite the associated manuscript when using this repository. A `CITATION.cff` file is provided for repository-level citation metadata.

## License

The code is released under the MIT License. Please check whether additional institutional or publisher requirements apply before final public release.
