def compute_yoy_percent(years, annual_values):
    """Compute year-over-year percent changes for sequential years.

    Parameters:
    - years: iterable of years (integers or strings) of same length as annual_values
    - annual_values: iterable of numeric annual values

    Returns:
    - list of tuples (year, yoy_percent) for years from second entry to last, where
      yoy_percent = (value_this_year / value_prev_year - 1) * 100
    """
    years = list(years)
    vals = list(annual_values)
    if len(years) != len(vals):
        raise ValueError('years and annual_values must have same length')
    result = []
    for i in range(1, len(years)):
        y = int(years[i])
        prev = vals[i-1]
        cur = vals[i]
        yoy = (cur / prev - 1) * 100
        result.append((y, yoy))
    return result
