def compute_ratios(values, reference):
    """Compute ratios of each value to a reference value.

    Parameters
    ----------
    values : list or iterable of floats
        Numeric values (e.g., heights).
    reference : float
        Reference value to divide by (e.g., height of Mount Ararat).

    Returns
    -------
    list of floats
        Ratios values[i] / reference
    """
    return [float(v) / float(reference) for v in values]
