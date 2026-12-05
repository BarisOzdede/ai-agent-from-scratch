def compute_linreg_stats_runner(x_list, y_list):
    """
    Compute linear regression statistics for y versus x (runner wrapper).

    Parameters
    ----------
    x_list : array-like
        Independent variable values (list or array).
    y_list : array-like
        Dependent variable values (list or array).

    Returns
    -------
    dict
        Dictionary containing keys: n, slope, intercept, r_value, r_squared,
        se_slope, se_intercept.
    """
    import numpy as np
    from scipy import stats
    x = np.array(x_list, dtype=float)
    y = np.array(y_list, dtype=float)
    lr = stats.linregress(x, y)
    slope = float(lr.slope)
    intercept = float(lr.intercept)
    r_value = float(lr.rvalue)
    r_squared = r_value**2
    y_pred = slope * x + intercept
    residuals = y - y_pred
    sse = np.sum(residuals**2)
    n = x.size
    dof = n - 2
    sigma2 = sse / dof
    x_mean = np.mean(x)
    Sxx = np.sum((x - x_mean)**2)
    se_slope = np.sqrt(sigma2 / Sxx)
    se_intercept = np.sqrt(sigma2 * (1.0/n + x_mean**2 / Sxx))
    return {
        'n': int(n),
        'slope': slope,
        'intercept': intercept,
        'r_value': r_value,
        'r_squared': r_squared,
        'se_slope': float(se_slope),
        'se_intercept': float(se_intercept)
    }
