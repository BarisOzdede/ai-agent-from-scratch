def calculate_annual_growth_rate(values):
    """
    Calculate year-over-year percentage change (annual growth rate).
    
    Parameters:
    -----------
    values : array-like
        Series of values (e.g., population, revenue)
    
    Returns:
    --------
    array
        Annual growth rates as percentages. First element is NaN.
    """
    import numpy as np
    values = np.array(values)
    growth_rates = np.diff(values) / values[:-1] * 100
    return np.insert(growth_rates, 0, np.nan)
