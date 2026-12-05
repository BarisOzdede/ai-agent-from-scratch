import pandas as pd

def compute_annual_growth_pct(df, year_col='year', pop_col='population'):
    """Compute annual growth percentage for a population series in a DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame
        DataFrame containing year and population columns.
    year_col : str
        Name of the year column.
    pop_col : str
        Name of the population column.

    Returns
    -------
    pandas.Series
        Annual growth rates in percent aligned with year t (first year NaN).
    """
    # Ensure a copy to avoid modifying original
    s = df[pop_col].astype(float)
    growth = s.pct_change() * 100
    growth.index = df.index
    return growth
