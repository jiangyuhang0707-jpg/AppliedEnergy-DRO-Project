"""
24_run_samplewise_messageix_solve_loop_v1.py

Purpose
-------
Propagate uncertainty samples through actual MESSAGEix solves.

This is stronger than the earlier external DRO post-processing layer:
for each deterministic scenario and each uncertainty sample, the script rebuilds and
solves a MESSAGEix scenario with perturbed demand and renewable CAPEX values.

Important methodological scope
------------------------------
This is a sample-wise robust solve loop, not a conic SDP reformulation inside MESSAGEix.
It is suitable for reporting as a "sample-based MESSAGEix-DRO wrapper" or
"scenario-wise robust optimization wrapper". Do not describe it as a fully integrated
Wasserstein SDP unless a separate conic robust counterpart is implemented.

Run order
---------
1) Copy the updated input workbook to:
   01_processed_data/model_inputs/14_china_power_model_inputs_step3_irena_real_values.xlsx
2) Run:
   python 14_prepare_china_messageix_build_inputs_v3_gas.py
3) Run this script:
   python 24_run_samplewise_messageix_solve_loop_v1.py

Default
-------
To keep runtime manageable, this script uses the first 20 uncertainty samples.
Set MAX_SAMPLES = 100 below when the workflow has been tested.

Outputs
-------
03_results/full_dro_samplewise_solve/full_dro_samplewise_log.txt
03_results/full_dro_samplewise_solve/full_dro_samplewise_results.xlsx
03_results/full_dro_samplewise_solve/full_dro_samplewise_summary.csv
"""

from __future__ import annotations

from pathlib import Path
from datetime import datetime
import traceback
import pandas as pd

MODEL_NAME = "China_Power_DRO"
SCENARIO_PREFIX = "samplewise_dro"
MAX_SAMPLES = 100  # set to 100 after testing
SOLVER = None
SOLVE_OPTIONS = {}
TWH_PER_GWA = 8.76

TECH_GROUPS = {
    "coal_ppl": "coal",
    "gas_ccgt": "gas",
    "hydro": "hydro",
    "nuclear": "nuclear",
    "wind_onshore": "wind",
    "solar_pv": "solar",
}
CLEAN_GROUPS = {"hydro", "nuclear", "wind", "solar", "storage"}

CALIBRATION_BASE_TWH_2024 = {
    "hydro": 1425.7,
    "nuclear": 450.9,
    "wind_onshore": 997.0,
    "solar_pv": 839.0,
}
CALIBRATION_GROWTH = {
    "hydro": 0.005,
    "nuclear": 0.04,
    "wind_onshore": 0.08,
    "solar_pv": 0.12,
}

def find_project_root() -> Path:
    here = Path(__file__).resolve()
    if here.parent.name in {"scripts", "02_scripts"}:
        return here.parent.parent
    cwd = Path.cwd().resolve()
    if cwd.name in {"scripts", "02_scripts"}:
        return cwd.parent
    return cwd

def load_csvs(project_root: Path) -> dict[str, pd.DataFrame]:
    d = project_root / "01_processed_data" / "model_inputs" / "china_messageix_build_inputs"
    if not d.exists():
        raise FileNotFoundError(f"Prepared input folder not found: {d}. Run script 14 v3 first.")
    names = [
        "par_demand",
        "par_inv_cost",
        "par_fix_cost",
        "par_var_cost",
        "par_capacity_factor",
        "par_technical_lifetime",
        "par_output",
        "par_emission_factor",
        "par_bound_total_capacity_lo",
        "par_duration_time",
        "par_interestrate",
        "technology_metadata",
        "scenario_matrix",
        "carbon_price_paths",
    ]
    return {name: pd.read_csv(d / f"{name}.csv") for name in names}

def load_uncertainty_samples(project_root: Path) -> pd.DataFrame:
    workbook = project_root / "01_processed_data" / "model_inputs" / "14_china_power_model_inputs_step3_irena_real_values.xlsx"
    if workbook.exists():
        samples = pd.read_excel(workbook, sheet_name="15_uncertainty_samples_step3", header=1)
        samples = samples[samples["sample_id"].notna()].copy()
    else:
        csv_path = project_root / "data" / "uncertainty_samples_100.csv"
        if not csv_path.exists():
            raise FileNotFoundError(
                f"Cannot find uncertainty samples. Expected either {workbook} or {csv_path}."
            )
        samples = pd.read_csv(csv_path, encoding="utf-8-sig")
        # Public replication-package fallback: map year-specific sample columns to the
        # generic columns expected by the MESSAGEix solve loop. The processed outputs
        # used in the paper are included separately in data/.
        if "wind_capex_multiplier" not in samples.columns and "wind_cost_multiplier_2030" in samples.columns:
            samples["wind_capex_multiplier"] = samples["wind_cost_multiplier_2030"]
        if "solar_capex_multiplier" not in samples.columns and "solar_cost_multiplier_2030" in samples.columns:
            samples["solar_capex_multiplier"] = samples["solar_cost_multiplier_2030"]
        if "demand_growth_multiplier" not in samples.columns and "demand_growth_2030" in samples.columns:
            samples["demand_growth_multiplier"] = 1.0 + pd.to_numeric(samples["demand_growth_2030"], errors="coerce")
    for col in ["wind_capex_multiplier", "solar_capex_multiplier", "demand_growth_multiplier"]:
        samples[col] = pd.to_numeric(samples[col], errors="coerce")
    return samples.head(MAX_SAMPLES)

def create_activity_bounds(years: list[int]) -> pd.DataFrame:
    rows = []
    for year in years:
        step = year - 2024
        for tech, base_twh in CALIBRATION_BASE_TWH_2024.items():
            growth = CALIBRATION_GROWTH[tech]
            target_twh = base_twh * ((1 + growth) ** step)
            rows.append({
                "node_loc": "China",
                "technology": tech,
                "year_act": year,
                "mode": "standard",
                "time": "year",
                "value": target_twh / TWH_PER_GWA,
                "unit": "GWa",
                "target_generation_twh": target_twh,
                "note": f"Calibration lower bound: {tech}, 2024 base {base_twh} TWh, annual growth {growth:.1%}",
            })
    return pd.DataFrame(rows)

def ensure_units(mp, units: list[str], lines: list[str]) -> None:
    for unit in units:
        if unit is None or str(unit).strip() == "":
            continue
        unit = str(unit).strip()
        try:
            mp.add_unit(unit)
            lines.append(f"Unit registered: {unit}")
        except Exception as e:
            msg = repr(e)
            if "already" in msg.lower() or "duplicate" in msg.lower() or "exists" in msg.lower():
                lines.append(f"Unit already exists: {unit}")
            else:
                lines.append(f"Unit registration warning for {unit}: {msg}")

def add_set_safe(scen, set_name: str, values, lines: list[str]) -> None:
    if values is None:
        return
    if isinstance(values, (str, int, float)):
        values = [values]
    values = list(values)
    count = 0
    for v in values:
        try:
            scen.add_set(set_name, v)
            count += 1
        except Exception:
            pass
    lines.append(f"add_set {set_name}: attempted {len(values)}, added_or_existing {count}")

def add_par_logged(scen, name: str, df: pd.DataFrame, lines: list[str]) -> None:
    if df is None or df.empty:
        lines.append(f"Skipped empty parameter: {name}")
        return
    helper_cols = [
        "target_generation_twh", "note", "carbon_price_cny_tco2", "carbon_adder_cny_mwh",
        "eta_ICT_applied", "sample_id", "wind_multiplier_eff", "solar_multiplier_eff",
        "demand_multiplier_eff"
    ]
    df2 = df.drop(columns=[c for c in helper_cols if c in df.columns]).copy()
    scen.add_par(name, df2)
    lines.append(f"Added parameter {name}: {len(df2)} rows")

def value_column(df: pd.DataFrame) -> str:
    for c in ["lvl", "value", "mrg"]:
        if c in df.columns:
            return c
    numeric = df.select_dtypes(include="number").columns.tolist()
    if numeric:
        return numeric[-1]
    raise ValueError(f"No value column found. Columns={df.columns.tolist()}")

def safe_var(scen, name: str) -> pd.DataFrame:
    try:
        df = scen.var(name)
        if isinstance(df, pd.DataFrame):
            return df.copy()
        return pd.DataFrame({"raw": [repr(df)]})
    except Exception as e:
        return pd.DataFrame({"error": [repr(e)]})

def summarize_act(act: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    if act.empty or "error" in act.columns:
        return pd.DataFrame(), pd.DataFrame()
    val = value_column(act)
    df = act.copy()
    df["activity_gwa"] = pd.to_numeric(df[val], errors="coerce")
    tech_col = "technology" if "technology" in df.columns else "tec" if "tec" in df.columns else None
    year_col = "year_act" if "year_act" in df.columns else "year" if "year" in df.columns else None
    if tech_col is None or year_col is None:
        return pd.DataFrame({"error": [f"Cannot find technology/year columns in ACT: {df.columns.tolist()}"]}), pd.DataFrame()
    df["technology"] = df[tech_col].astype(str)
    df["year"] = pd.to_numeric(df[year_col], errors="coerce").astype("Int64")
    df["group"] = df["technology"].map(TECH_GROUPS).fillna("other")
    df["generation_twh"] = df["activity_gwa"] * TWH_PER_GWA
    by_tech = (
        df.groupby(["year", "technology", "group"], dropna=False)["generation_twh"]
        .sum().reset_index().sort_values(["year", "group", "technology"])
    )
    by_group = (
        df.groupby(["year", "group"], dropna=False)["generation_twh"]
        .sum().reset_index().sort_values(["year", "group"])
    )
    total = by_group.groupby("year")["generation_twh"].sum().rename("total_generation_twh")
    clean = by_group[by_group["group"].isin(CLEAN_GROUPS)].groupby("year")["generation_twh"].sum().rename("clean_generation_twh")
    fossil = by_group[by_group["group"].isin({"coal", "gas"})].groupby("year")["generation_twh"].sum().rename("fossil_generation_twh")
    wide = by_group.pivot(index="year", columns="group", values="generation_twh").reset_index()
    summary = wide.merge(total, on="year", how="left").merge(clean, on="year", how="left").merge(fossil, on="year", how="left")
    summary["clean_generation_twh"] = summary["clean_generation_twh"].fillna(0)
    summary["fossil_generation_twh"] = summary["fossil_generation_twh"].fillna(0)
    summary["clean_share"] = summary["clean_generation_twh"] / summary["total_generation_twh"]
    summary["fossil_share"] = summary["fossil_generation_twh"] / summary["total_generation_twh"]
    return by_tech, summary

def summarize_emiss(emiss: pd.DataFrame) -> pd.DataFrame:
    if emiss.empty or "error" in emiss.columns:
        return pd.DataFrame()
    val = value_column(emiss)
    df = emiss.copy()
    df["emissions"] = pd.to_numeric(df[val], errors="coerce")
    year_col = "year" if "year" in df.columns else "year_act" if "year_act" in df.columns else None
    node_col = "node" if "node" in df.columns else "node_loc" if "node_loc" in df.columns else None
    if year_col is None:
        return pd.DataFrame({"error": [f"Cannot find year column in EMISS: {df.columns.tolist()}"]})
    if node_col is not None:
        china = df[df[node_col].astype(str).eq("China")].copy()
        if not china.empty:
            df = china
    df["year"] = pd.to_numeric(df[year_col], errors="coerce").astype("Int64")
    return df.groupby("year", dropna=False)["emissions"].sum().reset_index().rename(columns={"emissions": "co2_emissions_model_unit"})

def summarize_cost(cost: pd.DataFrame) -> pd.DataFrame:
    if cost.empty or "error" in cost.columns:
        return pd.DataFrame()
    val = value_column(cost)
    df = cost.copy()
    df["cost_value"] = pd.to_numeric(df[val], errors="coerce")
    year_col = "year" if "year" in df.columns else "year_act" if "year_act" in df.columns else None
    if year_col is None:
        return pd.DataFrame({"cost_total": [df["cost_value"].sum()]})
    df["year"] = pd.to_numeric(df[year_col], errors="coerce").astype("Int64")
    return df.groupby("year", dropna=False)["cost_value"].sum().reset_index().rename(columns={"cost_value": "cost_model_unit"})

def get_eta_kappa(row: pd.Series) -> tuple[float, float]:
    eta = float(row["eta_ICT"]) if "eta_ICT" in row and pd.notna(row["eta_ICT"]) else (0.92 if str(row.get("digital_case","")).lower() in ["efficiencyonly","fulldigitalization"] else 1.0)
    kappa = float(row["kappa_SG"]) if "kappa_SG" in row and pd.notna(row["kappa_SG"]) else (0.60 if str(row.get("digital_case","")).lower() in ["uncertaintyonly","fulldigitalization"] else 1.0)
    return eta, kappa

def get_carbon_price_by_year(carbon: pd.DataFrame, carbon_price_case: str) -> dict[int, float]:
    c = carbon.copy()
    c["year"] = pd.to_numeric(c["year"], errors="coerce").astype(int)
    case_lower = carbon_price_case.lower()
    if "low" in case_lower:
        col = "low_cp_cny_tco2"
    elif "high" in case_lower:
        col = "high_cp_cny_tco2"
    else:
        col = "medium_cp_cny_tco2"
    c[col] = pd.to_numeric(c[col], errors="coerce").fillna(0.0)
    return dict(zip(c["year"], c[col]))

def apply_uncertainty_demand_capex_and_carbon(
    data: dict[str, pd.DataFrame],
    eta_ict: float,
    kappa_sg: float,
    sample: pd.Series,
    carbon_price_by_year: dict[int, float],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # kappa compresses deviation away from 1.0
    d_mult = 1.0 + kappa_sg * (float(sample["demand_growth_multiplier"]) - 1.0)
    wind_mult = 1.0 + kappa_sg * (float(sample["wind_capex_multiplier"]) - 1.0)
    solar_mult = 1.0 + kappa_sg * (float(sample["solar_capex_multiplier"]) - 1.0)

    demand = data["par_demand"].copy()
    demand["value"] = pd.to_numeric(demand["value"], errors="coerce") * eta_ict * d_mult
    demand["eta_ICT_applied"] = eta_ict
    demand["demand_multiplier_eff"] = d_mult

    inv_cost = data["par_inv_cost"].copy()
    inv_cost["value"] = pd.to_numeric(inv_cost["value"], errors="coerce")
    inv_cost["wind_multiplier_eff"] = 1.0
    inv_cost["solar_multiplier_eff"] = 1.0
    mask_w = inv_cost["technology"].astype(str).eq("wind_onshore")
    mask_s = inv_cost["technology"].astype(str).eq("solar_pv")
    inv_cost.loc[mask_w, "value"] = inv_cost.loc[mask_w, "value"] * wind_mult
    inv_cost.loc[mask_w, "wind_multiplier_eff"] = wind_mult
    inv_cost.loc[mask_s, "value"] = inv_cost.loc[mask_s, "value"] * solar_mult
    inv_cost.loc[mask_s, "solar_multiplier_eff"] = solar_mult

    var_cost = data["par_var_cost"].copy()
    var_cost["value"] = pd.to_numeric(var_cost["value"], errors="coerce")
    ef = data["par_emission_factor"].copy()
    fossil_efs = {}
    for tech, fallback in {"coal_ppl": 0.84, "gas_ccgt": 0.365}.items():
        sub = ef[ef["technology"].astype(str).eq(tech)]
        if sub.empty:
            fossil_efs[tech] = fallback
        else:
            fossil_efs[tech] = pd.to_numeric(sub["value"], errors="coerce").dropna().iloc[0] / 8.76

    var_cost["carbon_price_cny_tco2"] = 0.0
    var_cost["carbon_adder_cny_mwh"] = 0.0
    fossil_mask = var_cost["technology"].astype(str).isin(list(fossil_efs.keys()))
    for idx, row in var_cost[fossil_mask].iterrows():
        tech = str(row["technology"])
        year = int(row["year_act"])
        cp = float(carbon_price_by_year.get(year, 0.0))
        adder = cp * float(fossil_efs.get(tech, 0.0))
        var_cost.at[idx, "carbon_price_cny_tco2"] = cp
        var_cost.at[idx, "carbon_adder_cny_mwh"] = adder
        var_cost.at[idx, "value"] = var_cost.at[idx, "value"] + adder

    audit = pd.DataFrame([{
        "sample_id": int(sample["sample_id"]),
        "demand_multiplier_eff": d_mult,
        "wind_multiplier_eff": wind_mult,
        "solar_multiplier_eff": solar_mult,
        "eta_ICT": eta_ict,
        "kappa_SG": kappa_sg,
    }])
    return demand, inv_cost, var_cost, audit

def run_one(mp, message_ix, data, scenario_row, sample, timestamp, out_tables, lines):
    years = sorted(pd.to_numeric(data["par_demand"]["year"], errors="coerce").dropna().astype(int).unique().tolist())
    first_model_year = min(years)
    technologies = sorted(data["technology_metadata"]["technology"].dropna().astype(str).unique().tolist())
    activity_bounds = create_activity_bounds(years)

    scenario_id = str(scenario_row.get("scenario_id", f"scenario_{timestamp}")).replace(" ", "_")
    digital_case = str(scenario_row.get("digital_case", "NA"))
    carbon_price_case = str(scenario_row.get("carbon_price_case", "MediumCP"))
    eta_ict, kappa_sg = get_eta_kappa(scenario_row)
    carbon_price_by_year = get_carbon_price_by_year(data["carbon_price_paths"], carbon_price_case)

    demand_adj, inv_cost_adj, var_cost_adj, audit = apply_uncertainty_demand_capex_and_carbon(
        data, eta_ict, kappa_sg, sample, carbon_price_by_year
    )

    sample_id = int(sample["sample_id"])
    scenario_name = f"{SCENARIO_PREFIX}_{scenario_id}_s{sample_id}_{timestamp}"
    lines.append(f"Running {scenario_id}, sample={sample_id}, eta={eta_ict}, kappa={kappa_sg}, carbon={carbon_price_case}")

    scen = message_ix.Scenario(
        mp, model=MODEL_NAME, scenario=scenario_name, version="new",
        annotation=f"Sample-wise MESSAGEix-DRO solve: {scenario_id}; sample={sample_id}"
    )
    scen.add_horizon(year=years, firstmodelyear=first_model_year)
    try:
        scen.add_spatial_sets({"country": "China"})
    except Exception:
        add_set_safe(scen, "node", ["World", "China"], lines)
        try:
            scen.add_cat("node", "country", "China")
        except Exception:
            pass

    add_set_safe(scen, "commodity", ["electricity"], lines)
    add_set_safe(scen, "level", ["final"], lines)
    add_set_safe(scen, "technology", technologies, lines)
    add_set_safe(scen, "mode", ["standard"], lines)
    add_set_safe(scen, "time", ["year"], lines)
    add_set_safe(scen, "emission", ["CO2"], lines)

    add_par_logged(scen, "duration_time", data["par_duration_time"], lines)
    add_par_logged(scen, "interestrate", data["par_interestrate"], lines)
    add_par_logged(scen, "demand", demand_adj, lines)
    add_par_logged(scen, "inv_cost", inv_cost_adj, lines)
    add_par_logged(scen, "fix_cost", data["par_fix_cost"], lines)
    add_par_logged(scen, "var_cost", var_cost_adj, lines)
    add_par_logged(scen, "capacity_factor", data["par_capacity_factor"], lines)
    add_par_logged(scen, "technical_lifetime", data["par_technical_lifetime"], lines)
    add_par_logged(scen, "output", data["par_output"], lines)
    add_par_logged(scen, "emission_factor", data["par_emission_factor"], lines)
    if "par_bound_total_capacity_lo" in data and not data["par_bound_total_capacity_lo"].empty:
        add_par_logged(scen, "bound_total_capacity_lo", data["par_bound_total_capacity_lo"], lines)
    add_par_logged(scen, "bound_activity_lo", activity_bounds, lines)

    scen.commit(f"Sample-wise DRO solve {scenario_id} sample {sample_id}")
    if SOLVER is None:
        scen.solve(**SOLVE_OPTIONS)
    else:
        scen.solve(solver=SOLVER, **SOLVE_OPTIONS)
    lines.append(f"Solved {scenario_name}; has_solution={scen.has_solution()}")

    act = safe_var(scen, "ACT")
    emiss = safe_var(scen, "EMISS")
    cost = safe_var(scen, "COST_NODAL")
    by_tech, gen_summary = summarize_act(act)
    emiss_summary = summarize_emiss(emiss)
    cost_summary = summarize_cost(cost)

    if not gen_summary.empty:
        combined = gen_summary.copy()
        if not emiss_summary.empty:
            combined = combined.merge(emiss_summary, on="year", how="left")
        if not cost_summary.empty:
            combined = combined.merge(cost_summary, on="year", how="left")
        combined["scenario_id"] = scenario_id
        combined["digital_case"] = digital_case
        combined["carbon_price_case"] = carbon_price_case
        combined["eta_ICT"] = eta_ict
        combined["kappa_SG"] = kappa_sg
        combined["sample_id"] = sample_id
        combined["messageix_scenario"] = scenario_name
        # attach audit multipliers
        for col in ["demand_multiplier_eff","wind_multiplier_eff","solar_multiplier_eff"]:
            combined[col] = audit[col].iloc[0]
        out_tables["summary"].append(combined)

    if not by_tech.empty:
        by_tech["scenario_id"] = scenario_id
        by_tech["sample_id"] = sample_id
        out_tables["generation_by_technology"].append(by_tech)

def main() -> None:
    project_root = find_project_root()
    out_dir = project_root / "03_results" / "full_dro_samplewise_solve"
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / "full_dro_samplewise_log.txt"
    xlsx_path = out_dir / "full_dro_samplewise_results.xlsx"
    csv_path = out_dir / "full_dro_samplewise_summary.csv"

    lines = []
    out_tables = {"summary": [], "generation_by_technology": []}

    try:
        import ixmp
        import message_ix

        data = load_csvs(project_root)
        scenario_matrix = data["scenario_matrix"].copy()
        scenario_matrix = scenario_matrix[scenario_matrix["scenario_id"].notna()].copy()
        samples = load_uncertainty_samples(project_root)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        mp = ixmp.Platform()
        lines.append(f"Platform opened: {repr(mp)}")
        lines.append(f"Scenarios: {len(scenario_matrix)}; samples used: {len(samples)}")

        units = ["GWa", "GW", "CNY/kW", "CNY/kW/yr", "CNY/MWh", "GWa/GWa", "MtCO2/GWa", "y", "-"]
        for name, df in data.items():
            if isinstance(df, pd.DataFrame) and "unit" in df.columns:
                units += [u for u in df["unit"].dropna().astype(str).unique().tolist()]
        ensure_units(mp, sorted(set(units)), lines)

        for _, row in scenario_matrix.iterrows():
            for _, sample in samples.iterrows():
                run_one(mp, message_ix, data, row, sample, timestamp, out_tables, lines)

        try:
            mp.close_db()
            lines.append("Platform closed successfully.")
        except Exception as e:
            lines.append(f"Platform close warning: {repr(e)}")

    except Exception:
        lines.append("FAILED:")
        lines.append(traceback.format_exc())

    result_tables = {}
    for name, frames in out_tables.items():
        if frames:
            result_tables[name] = pd.concat(frames, ignore_index=True)
        else:
            result_tables[name] = pd.DataFrame({"note": ["empty"]})

    if not result_tables["summary"].empty and "note" not in result_tables["summary"].columns:
        result_tables["summary"].to_csv(csv_path, index=False, encoding="utf-8-sig")
        # robust metrics by scenario/year
        s = result_tables["summary"].copy()
        metrics = (
            s.groupby(["scenario_id","digital_case","carbon_price_case","year"], dropna=False)
            .agg(
                cost_mean=("cost_model_unit","mean"),
                cost_p95=("cost_model_unit", lambda x: x.quantile(0.95)),
                cost_max=("cost_model_unit","max"),
                co2_mean=("co2_emissions_model_unit","mean"),
                co2_p95=("co2_emissions_model_unit", lambda x: x.quantile(0.95)),
                co2_max=("co2_emissions_model_unit","max"),
                clean_share_mean=("clean_share","mean")
            ).reset_index()
        )
        result_tables["robust_metrics"] = metrics
        lines.append(f"Created summary CSV: {csv_path}")
    else:
        result_tables["robust_metrics"] = pd.DataFrame({"note": ["summary empty"]})

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        pd.DataFrame({"line": lines}).to_excel(writer, index=False, sheet_name="README")
        for name, df in result_tables.items():
            df.to_excel(writer, index=False, sheet_name=name[:31])

    log_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Created: {log_path}")
    print(f"Created: {xlsx_path}")
    print(f"Created: {csv_path}")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
