def compute_annual_growth_rates_from_series(values):
    """Compute year-over-year percentage changes from a sequence of numeric values.

    Returns a list where the first element is None (no previous year), and subsequent
    elements are percentage changes ((v_t/v_{t-1}-1)*100).
    """
    if not values:
        return []
    out = [None]
    for i in range(1, len(values)):
        prev = values[i-1]
        cur = values[i]
        out.append((cur/prev - 1.0) * 100.0)
    return out
