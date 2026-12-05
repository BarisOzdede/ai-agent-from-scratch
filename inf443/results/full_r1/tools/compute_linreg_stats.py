def compute_linreg_stats(x, y):
    """
    Compute linear regression statistics for y versus x.

    Parameters
    ----------
    x : array-like
        Independent variable values.
    y : array-like
        Dependent variable values.

    Returns
    -------
    dict
        Dictionary containing keys: n, slope, intercept, r_value, r_squared,
        se_slope, se_intercept, p_value.

    Notes
    -----
    Uses scipy.stats.linregress and standard formulas for parameter uncertainties.
    """
    import numpy as _np
    from scipy import stats as _stats

    x = _np.asarray(x, dtype=float)
    y = _np.asarray(y, dtype=float)
    n = x.size
    if n < 3:
        raise ValueError("Need at least 3 data points for regression statistics.")

    lr = _stats.linregress(x, y)
    slope = float(lr.slope)
    intercept = float(lr.intercept)
    r_value = float(lr.rvalue)
    r_squared = r_value**2
    p_value = float(lr.pvalue)
    # Compute standard errors using regression residuals
    y_pred = slope * x + intercept
    residuals = y - y_pred
    sse = _np.sum(residuals**2)
    dof = n - 2
    sigma2 = sse / dof
    x_mean = _np.mean(x)
    Sxx = _np.sum((x - x_mean)**2)
    se_slope = _np.sqrt(sigma2 / Sxx)
    se_intercept = _np.sqrt(sigma2 * (1.0/n + x_mean**2 / Sxx))

    return {
        'n': int(n),
        'slope': slope,
        'intercept': intercept,
        'r_value': r_value,
        'r_squared': r_squared,
        'se_slope': float(se_slope),
        'se_intercept': float(se_intercept),
        'p_value': p_value
    }
