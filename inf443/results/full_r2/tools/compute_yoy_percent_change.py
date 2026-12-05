def compute_yoy_percent_change(years, annual_values):
    """Compute year-over-year percent change for ordered years and corresponding annual values.

    Parameters
    - years: iterable of years (ints) in ascending order
    - annual_values: iterable of annual values (floats or None) aligned with years

    Returns
    - list of tuples (year, yoy_percent_or_None) where the first year has None

    Formula: (value_t / value_t-1 - 1) * 100
    """
    result = []
    prev = None
    for y, val in zip(years, annual_values):
        if prev is None or val is None:
            result.append((y, None))
        else:
            result.append((y, (val / prev - 1) * 100))
        prev = val
    return result
