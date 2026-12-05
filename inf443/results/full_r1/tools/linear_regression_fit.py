import numpy as np

def linear_regression_fit(years, values):
    """Fit a linear model values = a * years + b using numpy.polyfit.

    Parameters
    ----------
    years : array-like of shape (n,)
        Years (independent variable).
    values : array-like of shape (n,)
        Observed values (dependent variable).

    Returns
    -------
    dict
        Dictionary with keys: 'slope', 'intercept', 'r_squared', 'predicted' where
        'predicted' is a numpy array of fitted values for the input years.
    """
    years = np.asarray(years, dtype=float)
    values = np.asarray(values, dtype=float)
    if years.ndim != 1 or values.ndim != 1:
        raise ValueError("years and values must be 1-D arrays")
    if years.size != values.size:
        raise ValueError("years and values must have the same length")
    # Fit linear model
    coeffs = np.polyfit(years, values, 1)
    slope = float(coeffs[0])
    intercept = float(coeffs[1])
    predicted = slope * years + intercept
    # R^2
    ss_res = np.sum((values - predicted) ** 2)
    ss_tot = np.sum((values - np.mean(values)) ** 2)
    r_squared = 1.0 - ss_res / ss_tot if ss_tot != 0 else 1.0
    return {'slope': slope, 'intercept': intercept, 'r_squared': r_squared, 'predicted': predicted}
