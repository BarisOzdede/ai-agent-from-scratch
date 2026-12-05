import numpy as np

def linear_regression(x, y):
    """Fit a linear regression y = m*x + b to numeric sequences x and y.

    Parameters
    ----------
    x : sequence of numeric
        Independent variable values (years, etc.).
    y : sequence of numeric
        Dependent variable values (counts, prices, etc.).

    Returns
    -------
    tuple
        (slope_m, intercept_b, r_squared)
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 1:
        raise ValueError("x and y must be one-dimensional sequences")
    if x.size != y.size:
        raise ValueError("x and y must have the same length")
    # Fit using polyfit
    m, b = np.polyfit(x, y, 1)
    y_pred = m * x + b
    # Compute R^2
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot != 0 else float('nan')
    return float(m), float(b), float(r2)
