import numpy as np

def fit_loglog_polyfit(x, y):
    """Fit log10(y) = m * log10(x) + b using np.polyfit with cov=True.

    Parameters
    ----------
    x : array-like
        Independent variable (positive values).
    y : array-like
        Dependent variable (positive values).

    Returns
    -------
    m : float
        Slope of the fit in log-log space.
    b : float
        Intercept of the fit in log-log space.
    cov : ndarray
        2x2 covariance matrix returned by np.polyfit.
    sigma_m : float
        1-sigma uncertainty of the slope (sqrt of covariance diagonal).
    sigma_b : float
        1-sigma uncertainty of the intercept.
    y_pred_log : ndarray
        Predicted log10(y) values from the fit.
    r2 : float
        Coefficient of determination R^2 for the fit on log10 values.
    """
    logx = np.log10(x)
    logy = np.log10(y)
    p, cov = np.polyfit(logx, logy, 1, cov=True)
    m, b = p[0], p[1]
    sigma_m = np.sqrt(cov[0,0])
    sigma_b = np.sqrt(cov[1,1])
    y_pred_log = m * logx + b
    ss_res = np.sum((logy - y_pred_log)**2)
    ss_tot = np.sum((logy - np.mean(logy))**2)
    r2 = 1 - ss_res/ss_tot
    return m, b, cov, sigma_m, sigma_b, y_pred_log, r2
