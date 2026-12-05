import numpy as np

def compute_predicted_periods(m, b, a_array):
    """Compute predicted orbital periods P_pred = 10**(m*log10(a) + b).

    Parameters:
    - m: slope
    - b: intercept
    - a_array: array-like of semi-major axes (AU)

    Returns:
    - numpy array of predicted periods (same length as a_array)
    """
    a = np.asarray(a_array, dtype=float)
    log10a = np.log10(a)
    log10P = m * log10a + b
    return 10 ** (log10P)
