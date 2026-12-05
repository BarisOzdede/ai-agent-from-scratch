def compute_cagr(start_value, end_value, periods):
    """Compute compound annual growth rate (CAGR) as a percentage.

    Parameters
    - start_value: initial numeric value
    - end_value: final numeric value
    - periods: number of periods (years)

    Returns
    - CAGR as percentage (float)
    """
    if start_value <= 0 or end_value <= 0:
        raise ValueError('start_value and end_value must be positive')
    if periods <= 0:
        raise ValueError('periods must be positive')
    return 100.0 * (end_value / start_value) ** (1.0 / periods) - 100.0
