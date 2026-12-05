def perform_log_log_fit(x, y, logbase=10):
    """Compute a linear fit of log(y) vs log(x).

    Parameters
    ----------
    x : array-like
        Independent variable (positive values required).
    y : array-like
        Dependent variable (positive values required).
    logbase : float, optional
        Base of logarithm to use (default 10).

    Returns
    -------
    result : dict
        Dictionary with keys:
        - logx, logy : numpy arrays of log-transformed data
        - slope, intercept : best-fit slope and intercept
        - slope_err, intercept_err : 1-sigma uncertainties from covariance
        - r2 : coefficient of determination
        - fit_values : fitted logy values at logx
    """
    import numpy as _np
    x = _np.asarray(x, dtype=float)
    y = _np.asarray(y, dtype=float)
    if _np.any(x <= 0) or _np.any(y <= 0):
        raise ValueError("x and y must be positive for log transform")
    if logbase == _np.e:
        logx = _np.log(x)
        logy = _np.log(y)
    else:
        logx = _np.log10(x) / (_np.log10(logbase)) if logbase != 10 else _np.log10(x)
        logy = _np.log10(y) / (_np.log10(logbase)) if logbase != 10 else _np.log10(y)
    # linear fit with covariance
    p, cov = _np.polyfit(logx, logy, 1, cov=True)
    slope = float(p[0])
    intercept = float(p[1])
    slope_err = float(_np.sqrt(cov[0,0]))
    intercept_err = float(_np.sqrt(cov[1,1]))
    fit_values = slope*logx + intercept
    # R^2
    ss_res = _np.sum((logy - fit_values)**2)
    ss_tot = _np.sum((logy - _np.mean(logy))**2)
    r2 = 1 - ss_res/ss_tot
    return {
        'logx': logx,
        'logy': logy,
        'slope': slope,
        'intercept': intercept,
        'slope_err': slope_err,
        'intercept_err': intercept_err,
        'r2': r2,
        'fit_values': fit_values
    }
