def calculate_cagr(beginning_value, ending_value, num_years):
    """
    Calculate Compound Annual Growth Rate (CAGR).
    
    Formula: CAGR = (Ending Value / Beginning Value)^(1/n) - 1
    
    Parameters:
    -----------
    beginning_value : float
        Starting value at beginning of period
    ending_value : float
        Ending value at end of period
    num_years : int or float
        Number of years in the period
    
    Returns:
    --------
    float
        CAGR as a decimal (e.g., 0.0116 for 1.16%)
    """
    cagr = (ending_value / beginning_value) ** (1 / num_years) - 1
    return cagr
