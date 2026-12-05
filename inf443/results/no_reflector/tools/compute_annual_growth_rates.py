import pandas as pd
import numpy as np

def compute_annual_growth_rates(years, populations):
    """Compute a DataFrame with annual growth percentages.

    Parameters
    - years: iterable of years (ints)
    - populations: iterable of population values (ints or floats), same length as years

    Returns
    - pandas.DataFrame with columns ['year', 'population', 'annual_growth_pct'] where the first year's annual_growth_pct is np.nan
    """
    years = list(years)
    populations = list(populations)
    if len(years) != len(populations):
        raise ValueError('years and populations must have the same length')
    df = pd.DataFrame({'year': years, 'population': [int(x) for x in populations]})
    df['annual_growth_pct'] = np.nan
    for i in range(1, len(df)):
        prev = df.at[i-1, 'population']
        curr = df.at[i, 'population']
        df.at[i, 'annual_growth_pct'] = 100.0 * (curr / prev - 1.0)
    return df
