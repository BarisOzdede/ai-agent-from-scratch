import pandas as pd

def compute_pct_change(df, year_col='Year', value_col='Price', round_decimals=4):
    """Compute year-over-year percent change for a numeric series in a DataFrame.

    Parameters:
    - df: pandas.DataFrame containing at least year_col and value_col
    - year_col: name of the year column
    - value_col: name of the numeric value column
    - round_decimals: decimals to round the percent change to

    Returns:
    - pandas.DataFrame copy with a new column 'Pct_Change' giving percent change (float),
      rounded to round_decimals. The first year (earliest year) will have NaN.
    """
    df2 = df.copy()
    df2 = df2.sort_values(by=year_col).reset_index(drop=True)
    vals = df2[value_col].astype(float)
    pct = vals.pct_change() * 100
    pct = pct.round(round_decimals)
    df2['Pct_Change'] = pct
    return df2
