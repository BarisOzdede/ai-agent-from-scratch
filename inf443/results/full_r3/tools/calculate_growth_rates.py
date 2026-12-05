def calculate_growth_rates(df, year_col='Year', pop_col='Population', round_decimals=4):
    """Calculate year-over-year growth rates (percent) for a dataframe with year and population columns.

    Parameters:
    - df: pandas DataFrame containing the data
    - year_col: name of the year column (int)
    - pop_col: name of the population column (numeric)
    - round_decimals: number of decimals to round the percent growth rates to

    Returns:
    - df_out: DataFrame copy with a new column 'GrowthRatePct' containing percent growth rates
      for each year compared to the previous year. The first year's GrowthRatePct will be NaN.
    """
    import pandas as pd
    df_out = df.copy()
    df_out = df_out.sort_values(year_col).reset_index(drop=True)
    pops = df_out[pop_col].astype(float)
    # compute pct change
    growth = pops.pct_change() * 100
    df_out['GrowthRatePct'] = growth.round(round_decimals)
    return df_out
