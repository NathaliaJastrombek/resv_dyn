**RESV_DYN**

`resv_dyn` is an open-source Python algorithm for dynamic reservoir modelling under combined climatic and anthropogenic pressures.

The algorithm was developed to represent reservoir characteristics and operational processes that may not be adequately represented by conventional reservoir modelling approaches. It integrates dynamic changes in land use and land cover, progressive water demand growth, and pumped inflows from non-tributary rivers.

The software was developed and evaluated using the Riogrande II and La Fe reservoirs in the Aburrá Valley, Colombia.

<u>KEY FEATURES</u>

`resv_dyn` allows the simulation of reservoir behaviour considering:

- Annual land-use and land-cover changes;
- Progressive water demand growth;
- Reservoir precipitation and evaporation;
- Tributary inflows;
- Pumped inflows from non-tributary rivers;
- Dynamic reservoir operation according to water level;
- Hydropower generation scenarios;
- Alternative pumping and recovery strategies;
- Combined climatic and anthropogenic scenarios.

<u>REQUIREMENTS</u>

The software was developed and tested using:

*Python 3.12*
*pandas 2.2.3*

Additional Python dependencies, if required, are listed in the project files.

<u>EXAMPLES</u>

The examples folder contains two reservoir modelling applications:

1. RIOGRANDE II RESERVOIR

The Riogrande II Reservoir example includes two hydropower generation scenarios, with the hydropower operation varying according to the reservoir water level. In this case, there is no extra inflow or outflow to consider, so the years depicted in the *config_riogrande.json* are only to run the code, without affecting the results.

To run the example, open a Python terminal in the `src` folder and execute: *python main.py ../examples/config_riogrande.json*

2. LA FE RESERVOIR

The La Fe Reservoir example represents a reservoir operated with a pumping system from a non tributary watershed. Two pumping recovery strategies are considered, with the pumping operation varying according to the reservoir water level. The flow used to generate the hydropower energy is the same that passes through the water treatment plant, so the flow is considered only one time, `reference_use_rate` and considered as zero in `regular_hydropower_flow` and `minimum_hydropower_flow`.

To run the example, open a Python terminal in the `src` folder and execute: *python main.py  ../examples/config_lafe.json*

<u>MODELLING OTHER RESERVOIR</u>

The algorithm can be adapted to simulate other reservoirs.

Reservoir-specific parameters and operational characteristics can be modified in a copy of the *config.json* file.

The model requires daily reservoir inflow, precipitation and evaporation data, following the structure defined in the raw_data dataset. Also, the program requires a annual population projection.

In the examples presented in this repository, these data were obtained from the SWAT+ model. However, these data do not necessarily need to be generated using SWAT+. Observational data or outputs from other hydrological or climate models can also be used, provided that they follow the required structure and temporal resolution of the raw_data dataset.

<u>CONFIGURATION</u>

The model is configured through a *JSON* file. The configuration file contains reservoir characteristics, water demand parameters, operational rules, and paths to the input datasets.

- Reservoir parameters

| Parameter          | Description                                                  | Unit |
| ------------------ | ------------------------------------------------------------ | ---- |
| `vol_nom_m3`       | Principal operating volume of the reservoir                  | m³   |
| `vol_min_fraction` | Fraction of the principal operating volume that represents the dead volume of the reservoir | -    |
| `vol_mid_fraction` | Fraction of the principal operating volume that represents the technical minimum volume of the reservoir | -    |
| `vol_max_m3`       | Maximum operating volume of the reservoir. This volume should not be exceeded | m³   |

- Water demand parameters

| Parameter                 | Description                                                  | Unit |
| ------------------------- | ------------------------------------------------------------ | ---- |
| `city_demand_fraction`    | Fraction of the city's population supplied by the reservoir. | -    |
| `reference_use_rate`      | Water treatment flow rate corresponding to the reference population | m³/s |
| `reference_population`    | Population corresponding to the reference use rate           | hab  |
| `ecological_flow`         | Flow required to maintain the ecological functioning of the river downstream of the reservoir | m³/s |
| `regular_hydropower_flow` | Flow diverted for hydropower generation when the reservoir volume is equal to or greater than the principal operating volume | m³/s |
| `minimum_hydropower_flow` | Flow diverted for hydropower generation when the reservoir volume is equal to or greater than the technical minimum volume and below the principal operating volume | m³/s |



- Operational rules

| Parameter                      | Description                                                  | Unit |
| ------------------------------ | ------------------------------------------------------------ | ---- |
| `extra_outflow.start_year`     | Year in which the extra outflow is implemented               | -    |
| `extra_outflow.end_year`       | Year in which the extra outflow is discontinued              | -    |
| `extra_outflow.flow`           | Additional outflow from the reservoir. Examples include water supply to a new city and/or diversion for hydropower generation | m³/s |
| `extra_inflow.start_year`      | Year in which the additional inflow from pumping is implemented | -    |
| `extra_inflow.end_year`        | Year in which the additional inflow from pumping is discontinued | -    |
| `extra_inflow.slow_flow`       | Additional inflow from pumping when the reservoir volume is below the principal operating volume | m³/s |
| `extra_inflow.fast_flow`       | Additional inflow from pumping when the reservoir volume is below the technical minimum volume | m³/s |
| `nominal_outflow_days`         | Number of days over which the reservoir volume above the principal operating volume is released under normal operating conditions | days |
| `maximum_outflow_days`         | Number of days over which the reservoir volume above the principal operating volume is released under emergency conditions | days |
| `emergency_threshold_fraction` | Fraction of the maximum reservoir volume above which the maximum outflow rate is applied | -    |



- Paths to input datasets

| Parameter       | Description                                                  | Unit |
| --------------- | ------------------------------------------------------------ | ---- |
| `population`    | Path to the *.csv* file containing the population projections by year | -    |
| `land_use_2024` | Path to the watershed-modeling results obtained using the 2024 land-use and land-cover map under the corresponding climate scenario | -    |
| `land_use_2074` | Path to the watershed-modeling results obtained using the 2074 land-use and land-cover map under the corresponding climate scenario | -    |

Climate scenarios

- Historical: historical climate scenario based on observed climate data.
- Reference: reference scenario based on the repetition of the historical climate record from 2024 to 2074.
- Moderate: moderate climate change scenario based on the SSP2-4.5 pathway from CMIP6.
- Extreme: extreme climate change scenario based on the SSP5-8.5 pathway from CMIP6.

<u>MODEL INPUTS AND OUTPUT</u>

The main model inputs include:

- Population projection;
- Reservoir characteristics and parameters;
- Inflow data;
- Precipitation;
- Evaporation;
- Water demand;
- Land-use and land-cover information;
- Operational rules;
- Hydropower generation scenarios, when applicable;
- Pumping scenarios, when applicable.

For each simulated scenario, `resv_dyn` produces:

- Daily reservoir simulation results; 
- Monthly aggregated reservoir simulation results. 
- The output files include variables describing reservoir storage, inflow, outflow, water demand, withdrawal, unmet demand, precipitation, evaporation, and additional inflows, when applicable. Results are automatically exported as `.csv` files to the `results/<reservoir>/` directory.

<u>DOCUMENTATION</u>

A detailed description of the theoretical framework, model formulation, methodology, validation, and applications of `resv_dyn` is presented in the following preprint:

Dynamic Reservoir Modelling for Water Security under Climatic and Anthropogenic Pressures in Aburrá Valley

https://doi.org/10.31223/X56B3V

The article provides the scientific background and detailed description of 
the `resv_dyn` algorithm, including:

- Problem definition and motivation;
- Model formulation and methodology;
- Conceptual framework and modelling workflow;
- Validation of the algorithm using the Riogrande II Reservoir;
- Application to the La Fe Reservoir;
- Simulation of climatic and anthropogenic scenarios;
- Discussion of the model's applicability and limitations.

<u>CITATION</u>

If you use `resv_dyn` in your research, please cite the associated publication:

Jastrombek, N., Aguirre Ramirez, N. J., Vélez Macías, F. J. (2026). Dynamic Reservoir Modeling for Water Security under Climatic and Anthropogenic Pressures in Aburrá Valley. EarthArXiv. https://doi.org/10.31223/X56B3V

<u>CONTACT</u>

For questions, suggestions, or information about the software, please open an issue in this repository.