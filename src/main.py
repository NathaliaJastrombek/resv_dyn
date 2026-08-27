import os
import json
import numpy as np
import pandas as pd
import argparse

from resv_dyn import prepare_config, resolve_config_paths, evolve_period
from config_check import validate_config

def parse_arguments():

    parser = argparse.ArgumentParser(
        description="Dynamic reservoir simulation model"
    )

    parser.add_argument(
        "config",
        help="Path to the JSON configuration file"
    )

    return parser.parse_args()

def load_config(path):

    try:

        with open(path, "r", encoding="utf-8") as file:
            config = json.load(file)

    except FileNotFoundError:

        raise FileNotFoundError(
            f"Configuration file not found: {path}"
        )

    except json.JSONDecodeError as e:

        raise ValueError(
            f"Invalid JSON file '{path}'. "
            f"Line {e.lineno}, column {e.colno}."
        )

    return config

def get_model_name(config_path):

    filename = os.path.basename(config_path)

    filename_without_extension = os.path.splitext(
        filename
    )[0]

    if not filename_without_extension.startswith("config_"):

        raise ValueError(
            "Configuration file must follow the naming "
            "convention 'config_XXXX.json'."
        )

    model_name = filename_without_extension.replace(
        "config_",
        "",
        1
    )

    if not model_name:

        raise ValueError(
            "Could not determine model name from "
            f"configuration file: {filename}"
        )

    return model_name


# interpolate and filter total population
def interpolate_population_to_time(df, time_index):
    # Ensure 'Year' is int, set as index
    df['Year'] = df['Year'].astype(int)
    df = df.set_index('Year')

    # Convert index to datetime (Jan 1 of each year)
    df.index = pd.to_datetime(df.index.astype(str) + "-01-01")

    # Resample to daily and interpolate
    df_daily = df.resample('D').interpolate(method='linear')

    # Reindex to match the provided time_index
    df_daily = df_daily.reindex(pd.to_datetime(time_index)).interpolate(method='linear')

    # Add total population column
    df_daily['total_population'] = df_daily.sum(axis=1)

    return df_daily


def merge_scenarios(path1, path2):
    df2474 = pd.read_csv(path1)
    df2 = pd.read_csv(path2)

    inflow1 = df2474['Inflow_m3'].to_numpy()
    inflow2 = df2['Inflow_m3'].to_numpy()
    dim = len(inflow1)

    if dim != len(inflow2):
        raise ValueError("Input files must have the same number of rows")

    if not all(df2474['Date'] == df2['Date']):
        raise ValueError("Date columns do not match")

    if dim == 1:
        inflow = inflow1  # or inflow2 or average
    else:
        r = np.linspace(0, 1, dim)
        inflow = (1 - r) * inflow1 + r * inflow2

    df = pd.DataFrame({
        'time': pd.to_datetime(df2474['Date'], format='%d/%m/%Y'),
        'pcp_vol_ratio': df2474['pcp_m3'] / df2474['StorageFlow_m3'],
        'evap_vol_ratio': df2474['evap_m3'] / df2474['StorageFlow_m3'],
        'pcp_m3': df2474['pcp_m3'],
        'Inflow_m3': inflow
    })

    return df

def accumulate_monthly(df, time_column='time'):
    # Ensure time column is datetime
    keys_to_avg = 'StorageFlow_m3'
    df = df.copy()
    df[time_column] = pd.to_datetime(df[time_column])

    # Set time column as index
    df.set_index(time_column, inplace=True)

    # Build aggregation rule per column
    agg_dict = {}
    for col in df.select_dtypes(include='number').columns:
        if col in keys_to_avg:
            agg_dict[col] = 'mean'
        else:
            agg_dict[col] = 'sum'

    # Resample by month and apply aggregation
    df_monthly = df.resample('M').agg(agg_dict)

    # Optional: reset index if you want 'time' back as a column
    df_monthly = df_monthly.reset_index()

    return df_monthly

# path24, path74: SWAT reservoir ouput file
# pathPop: Population projection data
def process_data(path1, path2, path_population, params):

    # Load reservoir data
    df1 = pd.read_csv(path1)
    df1["time"] = pd.to_datetime(
        df1["Date"],
        format="%d/%m/%Y"
    )

    df2 = pd.read_csv(path2)
    df2["time"] = pd.to_datetime(
        df2["Date"],
        format="%d/%m/%Y"
    )

    # Initial reservoir volume
    vol_init = df1["StorageFlow_m3"].iloc[0]

    # Merge scenarios
    df_input = merge_scenarios(
        path1,
        path2
    )

    # Load population
    population_data = pd.read_csv(
        path_population
    )

    population = interpolate_population_to_time(
        population_data,
        df_input["time"]
    )

    # Run reservoir model
    dfevo = evolve_period(
        df_input["time"].tolist(),
        vol_init,
        df_input["Inflow_m3"].tolist(),
        df_input["pcp_vol_ratio"].tolist(),
        df_input["evap_vol_ratio"].tolist(),
        population["total_population"].tolist(),
        params
    )

    # Monthly aggregation
    dfevo_monthly = accumulate_monthly(
        dfevo
    )

    return {
        "input": df_input,
        "daily": dfevo,
        "monthly": dfevo_monthly
    }

def export_data(df, path):
    df.to_csv(path, index=False)

def export_results(data, scenario_name, model_name, output_dir="results"):

    os.makedirs(output_dir, exist_ok=True)

    daily_path = os.path.join(
        output_dir,
        f"{model_name}_{scenario_name}_daily.csv"
    )

    monthly_path = os.path.join(
        output_dir,
        f"{model_name}_{scenario_name}_monthly.csv"
    )

    export_data(data["daily"], daily_path)
    export_data(data["monthly"], monthly_path)

    print("Results exported:")
    print(f"  {daily_path}")
    print(f"  {monthly_path}")

def main():

    # ==========================================================
    # LOAD MODEL CONFIGURATION
    # ==========================================================

    args = parse_arguments()

    config_path = args.config

    model_name = get_model_name(config_path)

    config = load_config(config_path)

    config = resolve_config_paths(
        config,
        config_path
    )

    config_dir = os.path.dirname(os.path.abspath(args.config))

    validate_config(config)

    params = prepare_config(config)

    input_data = config["input_data"]

    population_path = input_data["population"]

    scenarios = input_data["scenarios"]


    # ==========================================================
    # RUN MODEL
    # ==========================================================

    results = {}

    for scenario_name, scenario in scenarios.items():

        print(f"Running scenario: {scenario_name}")

        results[scenario_name] = process_data(
            scenario["land_use_2024"],
            scenario["land_use_2074"],
            population_path,
            params
        )

    # ==========================================================
    # EXPORT RESULTS
    # ==========================================================

    # Export results
    output_dir = os.path.join(config_dir, "results")

    for scenario_name, data in results.items():

        export_results(
            data,
            scenario_name,
            model_name,
            output_dir
        )

    print("\nModel simulations completed.")


if __name__ == "__main__":
    main()