import pandas as pd
import os


def m3s_to_m3day(flow_m3s):
    """Convert flow from m3/s to m3/day."""
    return flow_m3s * 60 * 60 * 24


def prepare_config(config):
    """
    Prepare model parameters from the user configuration file.
    """

    # ==========================================================
    # RESERVOIR
    # ==========================================================

    vol_nom = config["reservoir"]["vol_nom_m3"]

    vol_min = (
        config["reservoir"]["vol_min_fraction"]
        * vol_nom
    )

    vol_mid = (
        config["reservoir"]["vol_mid_fraction"]
        * vol_nom
    )

    vol_max = config["reservoir"]["vol_max_m3"]

    # ==========================================================
    # DEMAND
    # ==========================================================

    city_demand_frac = config["demand"]["city_demand_fraction"]

    ref_population = config["demand"]["reference_population"]

    ref_use_rate_day = (
        config["demand"]["reference_use_rate"]["value"]
        * 60 * 60 * 24
    )

    eco_demand_day = (
        config["demand"]["ecological_flow"]["value"]
        * 60 * 60 * 24
    )

    reg_erg_demand_day = (
        config["demand"]["regular_hydropower_flow"]["value"]
        * 60 * 60 * 24
    )

    min_erg_demand_day = (
        config["demand"]["minimum_hydropower_flow"]["value"]
        * 60 * 60 * 24
    )

    person_demand_day = (
        ref_use_rate_day
        / (ref_population * city_demand_frac)
    )

    # ==========================================================
    # EXTRA OUTFLOW
    # ==========================================================

    extra_outflow_start_year = (
        config["extra_outflow"]["start_year"]
    )

    extra_outflow_end_year = (
        config["extra_outflow"]["end_year"]
    )

    extra_outflow = (
        config["extra_outflow"]["flow"]["value"]
        * 60 * 60 * 24
    )

    extra_population = (
        extra_outflow
        * ref_population
        / ref_use_rate_day
    )

    # ==========================================================
    # EXTRA INFLOW
    # ==========================================================

    extra_inflow_start_year = (
        config["extra_inflow"]["start_year"]
    )

    extra_inflow_end_year = (
        config["extra_inflow"]["end_year"]
    )

    extra_inflow_slow = (
        config["extra_inflow"]["slow_flow"]["value"]
        * 60 * 60 * 24
    )

    extra_inflow_fast = (
        config["extra_inflow"]["fast_flow"]["value"]
        * 60 * 60 * 24
    )

    # ==========================================================
    # OPERATION
    # ==========================================================

    outflow_nom_days = (
        config["operation"]["nominal_outflow_days"]
    )

    outflow_max_days = (
        config["operation"]["maximum_outflow_days"]
    )

    emergency_threshold_fraction = (
        config["operation"]["emergency_threshold_fraction"]
    )

    # ==========================================================
    # MODEL PARAMETERS
    # ==========================================================

    params = {
        "vol_nom": vol_nom,
        "vol_min": vol_min,
        "vol_mid": vol_mid,
        "vol_max": vol_max,

        "city_demand_frac": city_demand_frac,
        "ref_population": ref_population,
        "ref_use_rate_day": ref_use_rate_day,
        "person_demand_day": person_demand_day,
        "eco_demand_day": eco_demand_day,
        "reg_erg_demand_day": reg_erg_demand_day,
        "min_erg_demand_day": min_erg_demand_day,

        "extra_outflow_start_year": extra_outflow_start_year,
        "extra_outflow_end_year": extra_outflow_end_year,
        "extra_outflow": extra_outflow,
        "extra_population": extra_population,

        "extra_inflow_start_year": extra_inflow_start_year,
        "extra_inflow_end_year": extra_inflow_end_year,
        "extra_inflow_slow": extra_inflow_slow,
        "extra_inflow_fast": extra_inflow_fast,

        "outflow_nom_days": outflow_nom_days,
        "outflow_max_days": outflow_max_days,
        "emergency_threshold_fraction": emergency_threshold_fraction,
    }

    return params

def resolve_config_paths(config, config_path):

    config_dir = os.path.dirname(
        os.path.abspath(config_path)
    )

    config["input_data"]["population"] = os.path.normpath(
        os.path.join(
            config_dir,
            config["input_data"]["population"]
        )
    )

    for scenario in config["input_data"]["scenarios"].values():

        scenario["land_use_2024"] = os.path.normpath(
            os.path.join(
                config_dir,
                scenario["land_use_2024"]
            )
        )

        scenario["land_use_2074"] = os.path.normpath(
            os.path.join(
                config_dir,
                scenario["land_use_2074"]
            )
        )

    return config


    # ==========================================================
    # DEMAND
    # ==========================================================

    city_demand_frac = config["demand"]["city_demand_fraction"]

    ref_population = config["demand"]["reference_population"]

    ref_use_rate_day = m3s_to_m3day(
        config["demand"]["reference_use_rate"]["value"]
    )

    eco_demand_day = m3s_to_m3day(
        config["demand"]["ecological_flow"]["value"]
    )

    reg_erg_demand_day = m3s_to_m3day(
        config["demand"]["regular_hydropower_flow"]["value"]
    )

    min_erg_demand_day = m3s_to_m3day(
        config["demand"]["minimum_hydropower_flow"]["value"]
    )

    # Demand per person
    person_demand_day = (
        ref_use_rate_day
        / (ref_population * city_demand_frac)
    )


    # ==========================================================
    # EXTRA OUTFLOW
    # ==========================================================

    extra_outflow_start_year = (
        config["extra_outflow"]["start_year"]
    )

    extra_outflow_end_year = (
        config["extra_outflow"]["end_year"]
    )

    extra_outflow = m3s_to_m3day(
        config["extra_outflow"]["flow"]["value"]
    )

    # Equivalent additional population
    extra_population = (
        extra_outflow
        * ref_population
        / ref_use_rate_day
    )


    # ==========================================================
    # EXTRA INFLOW
    # ==========================================================

    extra_inflow_start_year = (
        config["extra_inflow"]["start_year"]
    )

    extra_inflow_end_year = (
        config["extra_inflow"]["end_year"]
    )

    extra_inflow_slow = m3s_to_m3day(
        config["extra_inflow"]["slow_flow"]["value"]
    )

    extra_inflow_fast = m3s_to_m3day(
        config["extra_inflow"]["fast_flow"]["value"]
    )


    # ==========================================================
    # RESERVOIR OPERATION
    # ==========================================================

    outflow_nom_days = (
        config["operation"]["nominal_outflow_days"]
    )

    outflow_max_days = (
        config["operation"]["maximum_outflow_days"]
    )

    emergency_threshold_fraction = (
        config["operation"]["emergency_threshold_fraction"]
    )


    # ==========================================================
    # RETURN MODEL PARAMETERS
    # ==========================================================

    params = {
        "vol_nom": vol_nom,
        "vol_min": vol_min,
        "vol_mid": vol_mid,
        "vol_max": vol_max,

        "city_demand_frac": city_demand_frac,
        "ref_population": ref_population,
        "ref_use_rate_day": ref_use_rate_day,
        "person_demand_day": person_demand_day,
        "eco_demand_day": eco_demand_day,
        "reg_erg_demand_day": reg_erg_demand_day,
        "min_erg_demand_day": min_erg_demand_day,

        "extra_outflow_start_year": extra_outflow_start_year,
        "extra_outflow_end_year": extra_outflow_end_year,
        "extra_outflow": extra_outflow,
        "extra_population": extra_population,

        "extra_inflow_start_year": extra_inflow_start_year,
        "extra_inflow_end_year": extra_inflow_end_year,
        "extra_inflow_slow": extra_inflow_slow,
        "extra_inflow_fast": extra_inflow_fast,

        "outflow_nom_days": outflow_nom_days,
        "outflow_max_days": outflow_max_days,
        "emergency_threshold_fraction": emergency_threshold_fraction
    }

    return params

def calc_demand(vol, population, params):

    base_demand = (
        params["eco_demand_day"]
        + params["city_demand_frac"]
        * params["person_demand_day"]
        * population
    )

    if vol >= params["vol_mid"]:
        return base_demand + params["reg_erg_demand_day"]

    else:
        return base_demand + params["min_erg_demand_day"]

def calc_outflow(vol, params):

    emergency_threshold = (
        params["emergency_threshold_fraction"]
        * params["vol_max"]
    )

    if vol > emergency_threshold:

        return (
            vol - params["vol_nom"]
        ) / params["outflow_max_days"]

    elif vol > params["vol_nom"]:

        return (
            vol - params["vol_nom"]
        ) / params["outflow_nom_days"]

    else:
        return 0


def calc_extra_inflow(date, vol, params):

    if (
        vol < params["vol_mid"]
        and date.year > params["extra_inflow_start_year"]
        and date.year < params["extra_inflow_end_year"]
    ):

        return params["extra_inflow_fast"]

    elif (
        vol < params["vol_nom"]
        and date.year > params["extra_inflow_start_year"]
        and date.year < params["extra_inflow_end_year"]
    ):

        return params["extra_inflow_slow"]

    else:
        return 0

def evolve_one_day(
    date,
    vol,
    inflow,
    pcp_rate,
    evap_rate,
    population,
    params
):

    evap = evap_rate * vol
    pcp = pcp_rate * vol

    demand = calc_demand(
        vol,
        population,
        params
    )

    withdraw = 0
    unmet_demand = 0

    if vol > params["vol_min"]:
        unmet_demand = 0
        withdraw = demand

    else:
        unmet_demand = demand
        withdraw = 0

    outflow = calc_outflow(
        vol,
        params
    )

    extra_inflow = calc_extra_inflow(
        date,
        vol,
        params
    )

    inflow = inflow + extra_inflow

    vol = (
        vol
        + inflow
        + pcp
        - outflow
        - evap
        - withdraw
    )

    return {
        "vol": vol,
        "demand": demand,
        "outflow": outflow,
        "withdraw": withdraw,
        "unmet_demand": unmet_demand,
        "extra_inflow": extra_inflow
    }

def evolve_period(
    time,
    vol_init,
    inflow,
    pcp_rate,
    evap_rate,
    population,
    params
):

    vol = []
    pcp = []
    evap = []
    demand = []
    outflow = []
    withdraw = []
    unmet_demand = []
    extra_inflow = []

    for i in range(len(time)):

        vol.append(vol_init)

        pcp.append(
            vol_init * pcp_rate[i]
        )

        evap.append(
            vol_init * evap_rate[i]
        )

        corr_population = population[i]

        if (
            time[i].year >= params["extra_outflow_start_year"]
            and time[i].year < params["extra_outflow_end_year"]
        ):

            corr_population += params["extra_population"]

        evo = evolve_one_day(
            time[i],
            vol_init,
            inflow[i],
            pcp_rate[i],
            evap_rate[i],
            corr_population,
            params
        )

        demand.append(evo["demand"])
        outflow.append(evo["outflow"])
        withdraw.append(evo["withdraw"])
        unmet_demand.append(evo["unmet_demand"])
        extra_inflow.append(evo["extra_inflow"])

        vol_init = evo["vol"]

    df = pd.DataFrame({
        "time": time,
        "Inflow_m3": inflow,
        "Outflow_m3": outflow,
        "StorageFlow_m3": vol,
        "Demand_m3": demand,
        "Withdrawal_m3": withdraw,
        "Unmet_demand_m3": unmet_demand,
        "pcp_m3": pcp,
        "evap_m3": evap,
        "extra_inflow_m3": extra_inflow
    })

    return df

