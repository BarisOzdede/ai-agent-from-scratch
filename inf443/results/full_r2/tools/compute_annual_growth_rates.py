def compute_annual_growth_rates(years, populations, decimals=4):
    """Compute annual growth rates in percent for a time series.

    Parameters
    - years: iterable of year labels (length N)
    - populations: iterable of population values (length N)
    - decimals: number of decimal places to round the percent values

    Returns
    - list of tuples (year, population, growth_rate_percent_or_None) of length N.
      The first entry has growth_rate = None because no prior year exists.
    """
    if len(years) != len(populations):
        raise ValueError("years and populations must have the same length")
    out = []
    for i, (y, p) in enumerate(zip(years, populations)):
        if i == 0:
            out.append((y, p, None))
        else:
            prev = populations[i-1]
            gr = 100.0 * (p / prev - 1.0)
            gr = round(gr, decimals)
            out.append((y, p, gr))
    return out
