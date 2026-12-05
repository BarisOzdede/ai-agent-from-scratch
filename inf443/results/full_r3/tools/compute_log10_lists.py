def compute_log10_lists(a_list, P_list):
    """Compute base-10 logarithms of lists of semi-major axes and periods.

    Parameters
    ----------
    a_list : list of float
        Semi-major axes in AU.
    P_list : list of float
        Periods in years.

    Returns
    -------
    dict with keys 'log10_a' and 'log10_P' containing lists of floats.
    """
    import math
    log10_a = [math.log10(float(x)) for x in a_list]
    log10_P = [math.log10(float(p)) for p in P_list]
    return {'log10_a': log10_a, 'log10_P': log10_P}
