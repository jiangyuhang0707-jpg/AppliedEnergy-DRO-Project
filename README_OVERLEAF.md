# Overleaf-ready manuscript package

This package is prepared for direct upload to Overleaf.

## How to compile

1. Upload this ZIP to Overleaf as a new project.
2. Set `main.tex` as the main document.
3. Set compiler to `pdfLaTeX`.
4. Click Recompile.

## What is included in this final optimized version

- The main manuscript uses the risk-reduced title wording `MESSAGEix-DRO Wrapper`.
- The original CO2 persistence table is removed from the main text and kept as supplementary material to avoid large blank areas.
- Digitalization scenario design and parameter interpretation are combined into one compact table.
- Figures 2-5 use short axis labels for better readability in the Elsevier CAS single-column layout.
- A completed 2024 installed-capacity calibration table is included as `supplementary_tables/tableS1_calibration_validation.tex`.
- A completed LowCP one-way sensitivity table is included as `supplementary_tables/tableS2_lowcp_eta_kappa_sensitivity_2030.tex`.
- The main text now cites the sensitivity logic without overclaiming causal interpretation.
- `main_preview.pdf` is compiled from this package for quick checking.

## Key data outputs included

- `data/full_dro_samplewise_summary.csv`
- `data/sensitivity_lowcp_samplewise_summary.csv`
- `data/sensitivity_lowcp_robust_metrics.xlsx`
- `data/calibration_2024_capacity.csv`
- `data/calibration_validation_2024_filled.xlsx`

## Notes before journal submission

The manuscript now has both calibration and sensitivity support. If you want to make the submission even stronger, verify the coal and gas installed-capacity values directly against the latest official CEC annual report tables and keep a local copy or screenshot of the source table for auditability.

## Workflow figure update

This version includes the refined MESSAGEix-DRO workflow figure in `figures/messageix_dro_workflow_refined.pdf` and inserts it in Section 3.1 of the main manuscript. The figure is placed close to the first methodological discussion, following the Applied Energy convention of placing figures near their related text rather than at the end of the manuscript.
