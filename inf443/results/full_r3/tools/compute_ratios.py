def compute_ratios(heights, divisor, round_decimals=3):
    """Compute the ratio of each height to a divisor.

    Parameters
    ----------
    heights : iterable of numeric
        Heights (or values) to divide by divisor.
    divisor : numeric
        The divisor value.
    round_decimals : int, optional
        Number of decimals to round the ratios to. Default is 3.

    Returns
    -------
    list of floats
        Ratios rounded to the specified number of decimals.
    """
    ratios = [round(float(h) / float(divisor), round_decimals) for h in heights]
    return ratios
