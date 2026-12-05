def compute_annual_growth_rates(populations, years=None):
    """
    Compute annual growth rates from a sequence of population values.
    Parameters
    - populations: iterable of numeric population values in chronological order.
    - years: optional iterable of years corresponding to populations. If provided,
             must have same length as populations.
    Returns
    - tuple (years_out, growth_rates) where years_out are the years for which growth
      rates are computed (one fewer than populations, typically years[1:]) and
      growth_rates is a list of floats (decimal, e.g. 0.012 = 1.2%).
    """
    populations = list(populations)
    if years is None:
        years_out = list(range(1, len(populations)))
    else:
        years = list(years)
        if len(years) != len(populations):
            raise ValueError("years and populations must have the same length")
        years_out = years[1:]
    growth_rates = []
    for i in range(1, len(populations)):
        prev = populations[i-1]
        cur = populations[i]
        if prev is None:
            growth_rates.append(None)
        else:
            growth_rates.append((cur / prev) - 1)
    return years_out, growth_rates
