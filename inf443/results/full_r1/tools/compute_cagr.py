def compute_cagr(start_value, end_value, periods):
    """Compute compound annual growth rate (CAGR) in percent.

    Parameters:
      - start_value: numeric initial value
      - end_value: numeric final value
      - periods: number of periods (years)

    Returns:
      CAGR as percent per period (float)

    Example:
      compute_cagr(100, 200, 10)  # => 7.177... percent
    """
    if periods <= 0:
        raise ValueError('periods must be positive')
    return 100.0 * ((end_value / start_value) ** (1.0 / periods) - 1.0)
