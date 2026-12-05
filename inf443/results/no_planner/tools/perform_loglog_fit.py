import numpy as np

def perform_loglog_fit(x, y):
    """Perform a log10-log10 linear fit: fits log10(y) = m*log10(x) + b.

    Parameters:
    - x: array-like positive values
    - y: array-like positive values

    Returns:
    - m: slope
    - b: intercept
    - cov: 2x2 covariance matrix for [m, b]
    - m_err: standard error of slope
    - b_err: standard error of intercept
    - logx: array of log10(x)
    - logy: array of log10(y)
    - logy_pred: predicted log10(y) from the fit
    """
    x = np.asarray(x)
    y = np.asarray(y)
    if np.any(x <= 0) or np.any(y <= 0):
        raise ValueError("x and y must be positive for log10")
    logx = np.log10(x)
    logy = np.log10(y)
    # np.polyfit with cov=True returns (p, cov)
    p, cov = np.polyfit(logx, logy, 1, cov=True)
    m, b = p[0], p[1]
    # covariance matrix corresponds to coefficients [m, b]
    # standard errors are sqrt of diagonal
    m_err = np.sqrt(cov[0, 0])
    b_err = np.sqrt(cov[1, 1])
    logy_pred = m * logx + b
    return m, b, cov, m_err, b_err, logx, logy, logy_pred
