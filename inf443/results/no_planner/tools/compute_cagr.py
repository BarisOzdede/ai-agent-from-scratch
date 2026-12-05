def compute_cagr(start_value, end_value, periods):
    """Compute compound annual growth rate (CAGR).

    Parameters
    - start_value: numeric, initial value (>0)
    - end_value: numeric, final value
    - periods: int or float, number of periods (years)

    Returns
    - CAGR as a decimal (e.g., 0.05 for 5%)

    Raises ValueError if start_value <= 0 or periods <= 0.
    """
    if start_value <= 0:
        raise ValueError("start_value must be positive")
    if periods <= 0:
        raise ValueError("periods must be positive")
    return (end_value / start_value) ** (1.0 / periods) - 1.0
