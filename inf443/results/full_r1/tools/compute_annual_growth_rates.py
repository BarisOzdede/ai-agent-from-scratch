def compute_annual_growth_rates(years, populations):
    """Compute annual growth rates in percent given sequences of years and populations.

    Returns a pandas.DataFrame with columns:
      - year: the year for the growth rate (from the second input year onward)
      - annual_growth_percent: the growth rate for that year in percent

    Parameters:
      - years: sequence-like of years (length N)
      - populations: sequence-like of population values (length N)

    Example:
      compute_annual_growth_rates([2000,2001,2002], [1000,1010,1020])

    """
    import numpy as np
    import pandas as pd
    yrs = list(years)
    pops = np.array(populations, dtype=float)
    if len(yrs) != len(pops):
        raise ValueError('years and populations must have same length')
    growth_rates = 100.0 * (pops[1:] / pops[:-1] - 1.0)
    return pd.DataFrame({'year': yrs[1:], 'annual_growth_percent': growth_rates})
