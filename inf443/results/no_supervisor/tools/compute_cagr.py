def compute_cagr(start_value, end_value, periods):
    """Compute compound annual growth rate (CAGR).

    Parameters
    ----------
    start_value : float
        Starting value (positive).
    end_value : float
        Ending value (positive).
    periods : int or float
        Number of compounding periods (e.g., years).

    Returns
    -------
    float
        CAGR as a decimal (e.g., 0.05 for 5%).
    """
    if start_value <= 0 or end_value <= 0 or periods <= 0:
        raise ValueError("start_value, end_value and periods must be positive")
    return (end_value / start_value) ** (1.0 / periods) - 1
