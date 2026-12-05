def compute_cagr(start_value, end_value, periods, decimals=4):
    """Compute Compound Annual Growth Rate (CAGR).

    Parameters
    - start_value: initial numeric value (>0)
    - end_value: final numeric value (>0)
    - periods: number of periods (years)
    - decimals: decimal places to round the percent

    Returns
    - cagr_percent (rounded to decimals) as float
    """
    if periods <= 0:
        raise ValueError("periods must be positive")
    cagr = (end_value / start_value) ** (1.0 / periods) - 1.0
    return round(100.0 * cagr, decimals)
