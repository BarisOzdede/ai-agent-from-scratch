def linear_regression_fit(x, y):
    """
    Compute a linear fit (degree-1) using numpy.polyfit.

    Parameters
    ----------
    x : array-like
        Independent variable values.
    y : array-like
        Dependent variable values.

    Returns
    -------
    slope : float
        Slope (a) of the fitted line.
    intercept : float
        Intercept (b) of the fitted line.
    y_pred : numpy.ndarray
        Predicted y values at the input x points.
    r_squared : float
        Coefficient of determination computed as 1 - SSE/SST.
    """
    import numpy as np

    x = np.array(x, dtype=float)
    y = np.array(y, dtype=float)

    coeffs = np.polyfit(x, y, 1)
    slope = float(coeffs[0])
    intercept = float(coeffs[1])

    y_pred = slope * x + intercept

    sse = float(np.sum((y - y_pred) ** 2))
    sst = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 - sse / sst if sst != 0 else float('nan')

    return slope, intercept, y_pred, r_squared
