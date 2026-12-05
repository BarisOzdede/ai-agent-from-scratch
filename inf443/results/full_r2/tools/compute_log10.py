def compute_log10(values):
    """Compute base-10 logarithm of a list of numeric values.

    Parameters
    ----------
    values : iterable of float
        Numeric values to transform.

    Returns
    -------
    list of float
        log10 of each input value in the same order.
    """
    import math
    return [math.log10(v) for v in values]
