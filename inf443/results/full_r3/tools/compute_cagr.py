def compute_cagr(start_pop, end_pop, start_year, end_year):
    """Compute the compound annual growth rate (CAGR) between two population values.

    Parameters:
    - start_pop: numeric, population at start_year
    - end_pop: numeric, population at end_year
    - start_year: int, start year
    - end_year: int, end year

    Returns:
    - cagr: float, CAGR as a decimal (e.g., 0.0123 for 1.23% per year)

    Raises:
    - ValueError if end_year <= start_year or populations non-positive
    """
    if end_year <= start_year:
        raise ValueError('end_year must be greater than start_year')
    if start_pop <= 0 or end_pop <= 0:
        raise ValueError('populations must be positive')
    periods = end_year - start_year
    return (float(end_pop) / float(start_pop)) ** (1.0 / periods) - 1
