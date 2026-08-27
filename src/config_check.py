import os
import pandas as pd
import numpy as np


# ==========================================================
# REQUIRED CSV COLUMNS
# ==========================================================

REQUIRED_COLUMNS = [
    "Date",
    "Inflow_m3",
    "pcp_m3",
    "StorageFlow_m3",
    "evap_m3"
]


# ==========================================================
# REQUIRED PARAMETERS
# ==========================================================

def check_required(config, section, parameter, errors):

    if parameter not in config[section]:

        errors.append(
            f"Missing required parameter: "
            f"{section}.{parameter}"
        )


# ==========================================================
# NUMBER CHECKS
# ==========================================================

def check_number(value, name, errors):

    if value is None:
        return

    if isinstance(value, bool) or not isinstance(
        value, (int, float)
    ):
        errors.append(
            f"{name} must be a number."
        )
        return

    if not np.isfinite(value):

        errors.append(
            f"{name} must be a finite number."
        )


def check_positive(value, name, errors):

    if value is None:
        return

    check_number(value, name, errors)

    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and np.isfinite(value)
        and value <= 0
    ):

        errors.append(
            f"{name} must be greater than zero."
        )


def check_non_negative(value, name, errors):

    if value is None:
        return

    check_number(value, name, errors)

    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and np.isfinite(value)
        and value < 0
    ):

        errors.append(
            f"{name} must be greater than or equal to zero."
        )


def check_fraction(value, name, errors):

    if value is None:
        return

    check_number(value, name, errors)

    if (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and np.isfinite(value)
    ):

        if value < 0 or value > 1:

            errors.append(
                f"{name} must be between 0 and 1."
            )


def check_year(value, name, errors):

    if value is None:
        return

    if isinstance(value, bool) or not isinstance(value, int):

        errors.append(
            f"{name} must be an integer year."
        )
        return

    if value < 1900 or value > 2200:

        errors.append(
            f"{name} must be a valid year."
        )


def check_year_range(start_year, end_year, name, errors):

    if (
        isinstance(start_year, int)
        and not isinstance(start_year, bool)
        and isinstance(end_year, int)
        and not isinstance(end_year, bool)
    ):

        if end_year <= start_year:

            errors.append(
                f"{name}: end_year must be greater "
                f"than start_year."
            )


# ==========================================================
# FLOW CHECK
# ==========================================================

def check_flow(flow, name, errors):

    """
    Validate a flow parameter represented as:

        {
            "value": 4.6,
            "unit": "m3/s"
        }
    """

    if flow is None:
        return

    # ------------------------------------------------------
    # Structure
    # ------------------------------------------------------

    if not isinstance(flow, dict):

        errors.append(
            f"{name} must contain "
            f"'value' and 'unit'."
        )

        return


    # ------------------------------------------------------
    # Value
    # ------------------------------------------------------

    if "value" not in flow:

        errors.append(
            f"{name} is missing 'value'."
        )

    else:

        check_non_negative(
            flow["value"],
            f"{name}.value",
            errors
        )


    # ------------------------------------------------------
    # Unit
    # ------------------------------------------------------

    if "unit" not in flow:

        errors.append(
            f"{name} is missing 'unit'."
        )

    elif flow["unit"] != "m3/s":

        errors.append(
            f"{name}.unit must be 'm3/s'."
        )


# ==========================================================
# RESERVOIR VOLUME VALIDATION
# ==========================================================

def check_reservoir_volumes(reservoir, errors):

    """
    Validate reservoir volume parameters and their
    physical ordering.

    The configuration contains:

        vol_nom_m3
        vol_min_fraction
        vol_mid_fraction
        vol_max_m3

    The actual minimum and technical minimum volumes
    are calculated as:

        vol_min = vol_min_fraction * vol_nom_m3
        vol_mid = vol_mid_fraction * vol_nom_m3

    Expected relationship:

        0 < vol_min < vol_mid < vol_nom < vol_max
    """

    vol_nom = reservoir.get("vol_nom_m3")
    vol_min_fraction = reservoir.get(
        "vol_min_fraction"
    )
    vol_mid_fraction = reservoir.get(
        "vol_mid_fraction"
    )
    vol_max = reservoir.get("vol_max_m3")


    # ------------------------------------------------------
    # Validate individual values first
    # ------------------------------------------------------

    check_positive(
        vol_nom,
        "reservoir.vol_nom_m3",
        errors
    )

    check_positive(
        vol_max,
        "reservoir.vol_max_m3",
        errors
    )

    check_fraction(
        vol_min_fraction,
        "reservoir.vol_min_fraction",
        errors
    )

    check_fraction(
        vol_mid_fraction,
        "reservoir.vol_mid_fraction",
        errors
    )


    # ------------------------------------------------------
    # Only calculate derived volumes if all required
    # values are valid numbers
    # ------------------------------------------------------

    valid_numbers = all(
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and np.isfinite(value)
        for value in [
            vol_nom,
            vol_min_fraction,
            vol_mid_fraction,
            vol_max
        ]
    )

    if not valid_numbers:
        return


    # ------------------------------------------------------
    # Calculate actual volumes
    # ------------------------------------------------------

    vol_min = (
        vol_min_fraction * vol_nom
    )

    vol_mid = (
        vol_mid_fraction * vol_nom
    )


    # ------------------------------------------------------
    # Check minimum volume
    # ------------------------------------------------------

    if vol_min <= 0:

        errors.append(
            "reservoir.vol_min_fraction results in "
            "a minimum volume greater than zero."
        )


    # ------------------------------------------------------
    # Check technical minimum
    # ------------------------------------------------------

    if vol_mid <= 0:

        errors.append(
            "reservoir.vol_mid_fraction results in "
            "a technical minimum volume greater than zero."
        )


    # ------------------------------------------------------
    # Check minimum < technical minimum
    # ------------------------------------------------------

    if vol_min >= vol_mid:

        errors.append(
            "Reservoir volume relationship is invalid: "
            "minimum volume must be smaller than "
            "technical minimum volume."
        )


    # ------------------------------------------------------
    # Check technical minimum < nominal
    # ------------------------------------------------------

    if vol_mid >= vol_nom:

        errors.append(
            "Reservoir volume relationship is invalid: "
            "technical minimum volume must be smaller "
            "than nominal volume."
        )


    # ------------------------------------------------------
    # Check nominal < maximum
    # ------------------------------------------------------

    if vol_nom >= vol_max:

        errors.append(
            "Reservoir volume relationship is invalid: "
            "nominal volume must be smaller than "
            "maximum volume."
        )


# ==========================================================
# CSV VALIDATION
# ==========================================================

def check_csv_data(path, required_columns, errors):

    # ------------------------------------------------------
    # File existence
    # ------------------------------------------------------

    if not os.path.isfile(path):

        errors.append(
            f"Input file not found: '{path}'"
        )

        return None


    # ------------------------------------------------------
    # Read CSV
    # ------------------------------------------------------

    try:

        df = pd.read_csv(path)

    except Exception as e:

        errors.append(
            f"Could not read file '{path}': {e}"
        )

        return None


    # ------------------------------------------------------
    # Required columns
    # ------------------------------------------------------

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        errors.append(
            f"File '{path}' is missing columns: "
            + ", ".join(missing_columns)
        )

        return None


    # ------------------------------------------------------
    # Empty file
    # ------------------------------------------------------

    if df.empty:

        errors.append(
            f"File '{path}' is empty."
        )

        return None


    # ------------------------------------------------------
    # NaN / missing values
    # ------------------------------------------------------

    for column in required_columns:

        nan_count = df[column].isna().sum()

        if nan_count > 0:

            errors.append(
                f"File '{path}' contains "
                f"{nan_count} missing/NaN value(s) "
                f"in column '{column}'."
            )


    # ------------------------------------------------------
    # Infinite values
    # ------------------------------------------------------

    numeric_columns = df[
        required_columns
    ].select_dtypes(
        include=np.number
    ).columns

    for column in numeric_columns:

        infinite_count = np.isinf(
            df[column]
        ).sum()

        if infinite_count > 0:

            errors.append(
                f"File '{path}' contains "
                f"{infinite_count} infinite value(s) "
                f"in column '{column}'."
            )


    # ------------------------------------------------------
    # Date validation
    # ------------------------------------------------------

    dates = pd.to_datetime(
        df["Date"],
        format="%d/%m/%Y",
        errors="coerce"
    )

    invalid_dates = dates.isna().sum()

    if invalid_dates > 0:

        errors.append(
            f"File '{path}' contains "
            f"{invalid_dates} invalid date value(s) "
            f"in column 'Date'. "
            f"Expected format: DD/MM/YYYY."
        )


    # ------------------------------------------------------
    # Duplicate dates
    # ------------------------------------------------------

    if dates.notna().all():

        duplicate_dates = dates.duplicated().sum()

        if duplicate_dates > 0:

            errors.append(
                f"File '{path}' contains "
                f"{duplicate_dates} duplicated date(s)."
            )


    # ------------------------------------------------------
    # Chronological order
    # ------------------------------------------------------

    if dates.notna().all():

        if not dates.is_monotonic_increasing:

            errors.append(
                f"File '{path}' dates are not in "
                f"chronological order."
            )


    # ------------------------------------------------------
    # Zero storage
    # ------------------------------------------------------

    zero_storage = (
        df["StorageFlow_m3"] == 0
    ).sum()

    if zero_storage > 0:

        errors.append(
            f"File '{path}' contains "
            f"{zero_storage} zero value(s) "
            f"in 'StorageFlow_m3'. "
            f"This would cause division by zero "
            f"when calculating precipitation and "
            f"evaporation volume ratios."
        )


    # ------------------------------------------------------
    # Negative physical quantities
    # ------------------------------------------------------

    non_negative_columns = [
        "Inflow_m3",
        "pcp_m3",
        "evap_m3",
        "StorageFlow_m3"
    ]

    for column in non_negative_columns:

        negative_count = (
            df[column] < 0
        ).sum()

        if negative_count > 0:

            errors.append(
                f"File '{path}' contains "
                f"{negative_count} negative value(s) "
                f"in column '{column}'."
            )


    return df


# ==========================================================
# SCENARIO VALIDATION
# ==========================================================

def check_scenario_files(
    scenario_name,
    scenario,
    errors
):

    # ------------------------------------------------------
    # Required files
    # ------------------------------------------------------

    if "land_use_2024" not in scenario:

        errors.append(
            f"Scenario '{scenario_name}' is missing "
            f"'land_use_2024'."
        )

        return


    if "land_use_2074" not in scenario:

        errors.append(
            f"Scenario '{scenario_name}' is missing "
            f"'land_use_2074'."
        )

        return


    path_2024 = scenario["land_use_2024"]
    path_2074 = scenario["land_use_2074"]


    # ------------------------------------------------------
    # Validate individual files
    # ------------------------------------------------------

    df_2024 = check_csv_data(
        path_2024,
        REQUIRED_COLUMNS,
        errors
    )

    df_2074 = check_csv_data(
        path_2074,
        REQUIRED_COLUMNS,
        errors
    )


    if df_2024 is None or df_2074 is None:
        return


    # ------------------------------------------------------
    # Compare number of rows
    # ------------------------------------------------------

    if len(df_2024) != len(df_2074):

        errors.append(
            f"Scenario '{scenario_name}': "
            f"the 2024 and 2074 files have "
            f"different numbers of rows "
            f"({len(df_2024)} vs {len(df_2074)})."
        )

        return


    # ------------------------------------------------------
    # Compare dates
    # ------------------------------------------------------

    dates_2024 = pd.to_datetime(
        df_2024["Date"],
        format="%d/%m/%Y",
        errors="coerce"
    )

    dates_2074 = pd.to_datetime(
        df_2074["Date"],
        format="%d/%m/%Y",
        errors="coerce"
    )

    if not dates_2024.equals(dates_2074):

        errors.append(
            f"Scenario '{scenario_name}': "
            f"the Date columns of the 2024 and "
            f"2074 files do not match."
        )


# ==========================================================
# INPUT DATA VALIDATION
# ==========================================================

def check_input_files(input_data, errors):

    # ------------------------------------------------------
    # Population
    # ------------------------------------------------------

    population_path = input_data.get(
        "population"
    )

    if population_path is None:

        errors.append(
            "Missing required parameter: "
            "input_data.population"
        )

    elif not os.path.isfile(population_path):

        errors.append(
            f"Population file not found: "
            f"'{population_path}'"
        )


    # ------------------------------------------------------
    # Scenarios
    # ------------------------------------------------------

    scenarios = input_data.get(
        "scenarios"
    )

    if scenarios is None:

        errors.append(
            "Missing required parameter: "
            "input_data.scenarios"
        )

        return


    if not isinstance(scenarios, dict):

        errors.append(
            "input_data.scenarios must be an object."
        )

        return


    # ------------------------------------------------------
    # Validate scenarios
    # ------------------------------------------------------

    for scenario_name, scenario in scenarios.items():

        if not isinstance(scenario, dict):

            errors.append(
                f"Scenario '{scenario_name}' "
                f"must be an object."
            )

            continue

        check_scenario_files(
            scenario_name,
            scenario,
            errors
        )


# ==========================================================
# MAIN CONFIGURATION VALIDATION
# ==========================================================

def validate_config(config):

    errors = []


    # ======================================================
    # REQUIRED STRUCTURE
    # ======================================================

    required_sections = [
        "reservoir",
        "demand",
        "extra_outflow",
        "extra_inflow",
        "operation",
        "input_data"
    ]

    for section in required_sections:

        if section not in config:

            errors.append(
                f"Missing required section: "
                f"'{section}'"
            )


    # Stop if major sections are missing

    if errors:

        raise ValueError(
            "Invalid configuration file:\n\n"
            + "\n".join(
                f"- {error}"
                for error in errors
            )
        )


    # ======================================================
    # REQUIRED RESERVOIR PARAMETERS
    # ======================================================

    for parameter in [
        "vol_nom_m3",
        "vol_min_fraction",
        "vol_mid_fraction",
        "vol_max_m3"
    ]:

        check_required(
            config,
            "reservoir",
            parameter,
            errors
        )


    # ======================================================
    # REQUIRED DEMAND PARAMETERS
    # ======================================================

    for parameter in [
        "city_demand_fraction",
        "reference_population",
        "reference_use_rate",
        "ecological_flow",
        "regular_hydropower_flow",
        "minimum_hydropower_flow"
    ]:

        check_required(
            config,
            "demand",
            parameter,
            errors
        )


    # ======================================================
    # REQUIRED EXTRA OUTFLOW PARAMETERS
    # ======================================================

    for parameter in [
        "start_year",
        "end_year",
        "flow"
    ]:

        check_required(
            config,
            "extra_outflow",
            parameter,
            errors
        )


    # ======================================================
    # REQUIRED EXTRA INFLOW PARAMETERS
    # ======================================================

    for parameter in [
        "start_year",
        "end_year",
        "slow_flow",
        "fast_flow"
    ]:

        check_required(
            config,
            "extra_inflow",
            parameter,
            errors
        )


    # ======================================================
    # REQUIRED OPERATION PARAMETERS
    # ======================================================

    for parameter in [
        "nominal_outflow_days",
        "maximum_outflow_days",
        "emergency_threshold_fraction"
    ]:

        check_required(
            config,
            "operation",
            parameter,
            errors
        )


    # ======================================================
    # REQUIRED INPUT DATA PARAMETERS
    # ======================================================

    check_required(
        config,
        "input_data",
        "population",
        errors
    )

    check_required(
        config,
        "input_data",
        "scenarios",
        errors
    )


    # ======================================================
    # RESERVOIR VALIDATION
    # ======================================================

    check_reservoir_volumes(
        config["reservoir"],
        errors
    )


    # ======================================================
    # DEMAND VALIDATION
    # ======================================================

    demand = config["demand"]

    check_fraction(
        demand.get("city_demand_fraction"),
        "demand.city_demand_fraction",
        errors
    )

    check_non_negative(
        demand.get("reference_population"),
        "demand.reference_population",
        errors
    )

    check_flow(
        demand.get("reference_use_rate"),
        "demand.reference_use_rate",
        errors
    )

    check_flow(
        demand.get("ecological_flow"),
        "demand.ecological_flow",
        errors
    )

    check_flow(
        demand.get("regular_hydropower_flow"),
        "demand.regular_hydropower_flow",
        errors
    )

    check_flow(
        demand.get("minimum_hydropower_flow"),
        "demand.minimum_hydropower_flow",
        errors
    )


    # ======================================================
    # EXTRA OUTFLOW VALIDATION
    # ======================================================

    extra_outflow = config["extra_outflow"]

    check_year(
        extra_outflow.get("start_year"),
        "extra_outflow.start_year",
        errors
    )

    check_year(
        extra_outflow.get("end_year"),
        "extra_outflow.end_year",
        errors
    )

    check_year_range(
        extra_outflow.get("start_year"),
        extra_outflow.get("end_year"),
        "extra_outflow",
        errors
    )

    check_flow(
        extra_outflow.get("flow"),
        "extra_outflow.flow",
        errors
    )


    # ======================================================
    # EXTRA INFLOW VALIDATION
    # ======================================================

    extra_inflow = config["extra_inflow"]

    check_year(
        extra_inflow.get("start_year"),
        "extra_inflow.start_year",
        errors
    )

    check_year(
        extra_inflow.get("end_year"),
        "extra_inflow.end_year",
        errors
    )

    check_year_range(
        extra_inflow.get("start_year"),
        extra_inflow.get("end_year"),
        "extra_inflow",
        errors
    )

    check_flow(
        extra_inflow.get("slow_flow"),
        "extra_inflow.slow_flow",
        errors
    )

    check_flow(
        extra_inflow.get("fast_flow"),
        "extra_inflow.fast_flow",
        errors
    )


    # ======================================================
    # OPERATION VALIDATION
    # ======================================================

    operation = config["operation"]

    check_positive(
        operation.get("nominal_outflow_days"),
        "operation.nominal_outflow_days",
        errors
    )

    check_positive(
        operation.get("maximum_outflow_days"),
        "operation.maximum_outflow_days",
        errors
    )

    check_fraction(
        operation.get("emergency_threshold_fraction"),
        "operation.emergency_threshold_fraction",
        errors
    )


    # ======================================================
    # INPUT FILE VALIDATION
    # ======================================================

    check_input_files(
        config["input_data"],
        errors
    )


    # ======================================================
    # REPORT ERRORS
    # ======================================================

    if errors:

        raise ValueError(
            "Invalid configuration or input data:\n\n"
            + "\n".join(
                f"- {error}"
                for error in errors
            )
        )

    return True