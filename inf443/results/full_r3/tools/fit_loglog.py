import numpy as np

def fit_loglog(x, y):
    """
    Fit y = m*x + b with least-squares using numpy.polyfit (degree=1) and return slope (m), intercept (b),
    standard errors for slope and intercept, covariance matrix, and R-squared.

    Parameters
    ----------
    x : array-like
        Independent variable (e.g., log10(a)).
    y : array-like
        Dependent variable (e.g., log10(P)).

    Returns
    -------
    result : dict
        Dictionary containing keys: slope, intercept, stderr_slope, stderr_intercept, cov, r_squared.
    """
    x = np.asarray(x)
    y = np.asarray(y)
    # Fit linear model
    coeffs, cov = np.polyfit(x, y, 1, cov=True)
    m, b = coeffs[0], coeffs[1]
    stderr = np.sqrt(np.diag(cov))
    stderr_m, stderr_b = stderr[0], stderr[1]
    # R-squared
    y_pred = m * x + b
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else np.nan
    return {
        'slope': float(m),
        'intercept': float(b),
        'stderr_slope': float(stderr_m),
        'stderr_intercept': float(stderr_b),
        'cov': cov.tolist(),
        'r_squared': float(r_squared)
    }
