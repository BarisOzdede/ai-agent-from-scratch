def compute_cagr(start_value, end_value, start_year, end_year):
    """Compute the compound annual growth rate (CAGR).

    Parameters
    ----------
    start_value : float
        Value at the start year (must be positive).
    end_value : float
        Value at the end year (must be positive).
    start_year : int
        Start year (e.g., 2010).
    end_year : int
        End year (e.g., 2024).

    Returns
    -------
    float
        CAGR as a decimal (e.g., 0.05 for 5%).

    Notes
    -----
    Uses the formula (end/start) ** (1/periods) - 1 where periods = end_year - start_year.
    """
    if start_year >= end_year:
        raise ValueError("start_year must be less than end_year")
    if start_value <= 0 or end_value <= 0:
        raise ValueError("start_value and end_value must be positive")
    periods = end_year - start_year
    return (end_value / start_value) ** (1.0 / periods) - 1
