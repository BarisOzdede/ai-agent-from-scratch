def compute_ratios(heights, divisor):
    """Compute ratios of each numeric height in heights divided by divisor.

    Parameters
    ----------
    heights : iterable of numbers
        Heights (or other numeric values) to be divided by divisor.
    divisor : number
        The divisor value.

    Returns
    -------
    list of float
        The computed ratios in the same order as heights.
    """
    return [float(h) / float(divisor) for h in heights]
