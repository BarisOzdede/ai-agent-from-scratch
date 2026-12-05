def linear_trend_fit(x, y):
    """Compute a linear least-squares fit y = slope*x + intercept for numeric sequences x and y.

    Parameters
    ----------
    x : array-like of numbers
        Independent variable values.
    y : array-like of numbers
        Dependent variable values.

    Returns
    -------
    slope : float
        Best-fit slope (units of y per unit x).
    intercept : float
        Best-fit intercept.
    r_squared : float
        Coefficient of determination for the fit (between 0 and 1).
    """
    import numpy as _np
    x_arr = _np.asarray(x, dtype=float)
    y_arr = _np.asarray(y, dtype=float)
    if x_arr.size != y_arr.size:
        raise ValueError("x and y must have the same length")
    if x_arr.size < 2:
        raise ValueError("Need at least two data points for linear fit")
    # Perform linear fit
    slope, intercept = _np.polyfit(x_arr, y_arr, 1)
    # Compute R^2
    y_pred = slope * x_arr + intercept
    ss_res = _np.sum((y_arr - y_pred) ** 2)
    ss_tot = _np.sum((y_arr - _np.mean(y_arr)) ** 2)
    r_squared = 1.0 - ss_res / ss_tot if ss_tot != 0 else 1.0
    return float(slope), float(intercept), float(r_squared)
