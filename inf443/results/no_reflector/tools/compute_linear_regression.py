def compute_linear_regression(x, y):
    """Compute a linear least-squares fit for y versus x.

    Parameters
    ----------
    x : array-like
        Independent variable (e.g., years)
    y : array-like
        Dependent variable (e.g., counts)

    Returns
    -------
    slope : float
        Slope of the best-fit line (units of y per unit x)
    intercept : float
        Intercept of the best-fit line
    r_squared : float
        Coefficient of determination (R^2)
    y_pred : numpy.ndarray
        Predicted y values from the fit for the input x
    """
    import numpy as np
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    # Fit a first-degree polynomial (linear)
    p = np.polyfit(x_arr, y_arr, 1)
    slope = float(p[0])
    intercept = float(p[1])
    # Predicted values
    y_pred = np.polyval(p, x_arr)
    # R^2
    ss_res = np.sum((y_arr - y_pred) ** 2)
    ss_tot = np.sum((y_arr - np.mean(y_arr)) ** 2)
    r_squared = float(1 - ss_res / ss_tot) if ss_tot != 0 else 1.0
    return slope, intercept, r_squared, y_pred
