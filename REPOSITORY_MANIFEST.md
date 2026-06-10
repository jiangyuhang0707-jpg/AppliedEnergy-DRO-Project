# Repository Manifest

This file summarizes the public replication package prepared for GitHub release.

## Main manuscript files

- `main.tex`, `main.pdf`: main manuscript source and compiled PDF.
- `supplementary_material.tex`, `supplementary_material.pdf`: supplementary material.
- `sections/`: manuscript sections.
- `references.bib`, `main.bbl`: bibliography sources for compilation.

## Reproducibility files

- `data/full_dro_samplewise_summary.csv`: processed main sample-wise outputs.
- `data/uncertainty_samples_100.csv`: common uncertainty samples.
- `data/sensitivity_lowcp_samplewise_summary.csv`: sensitivity sample-wise outputs.
- `data/calibration_2024_capacity.csv`: calibration check data.
- `scripts/25_make_final_paper_figures_from_samplewise.py`: regenerates manuscript figures from processed outputs.
- `scripts/26_make_final_paper_tables_from_samplewise.py`: regenerates main tables.
- `scripts/31_make_calibration_validation_table.py`: regenerates Supplementary Table S1.
- `scripts/33_make_lowcp_sensitivity_tables.py`: regenerates Supplementary Table S2.

## Files deliberately removed before public release

LaTeX auxiliary files (`*.aux`, `*.log`, `*.out`, `main.abs`) and internal revision-note documents were removed from the public package.
