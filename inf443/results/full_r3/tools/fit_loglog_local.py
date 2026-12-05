def fit_loglog_local(x, y):
    """Fit linear model y = m*x + b to data x,y and return fit results.

    Returns dict with keys: m, b, stderr_m, stderr_b, cov_matrix, r_squared, residuals, rss
    """
    import numpy as np
    x = np.asarray(x)
    y = np.asarray(y)
    n = x.size
    m, b = np.polyfit(x, y, 1)
    y_pred = m*x + b
    residuals = y - y_pred
    rss = np.sum(residuals**2)
    df_resid = n - 2
    s2 = rss / df_resid
    X = np.vstack([x, np.ones_like(x)]).T
    XtX_inv = np.linalg.inv(X.T.dot(X))
    cov_matrix = s2 * XtX_inv
    stderr_m = float(np.sqrt(cov_matrix[0,0]))
    stderr_b = float(np.sqrt(cov_matrix[1,1]))
    ss_tot = np.sum((y - np.mean(y))**2)
    r_squared = 1 - rss/ss_tot
    return {
        'm': float(m),
        'b': float(b),
        'stderr_m': stderr_m,
        'stderr_b': stderr_b,
        'cov_matrix': cov_matrix,
        'r_squared': float(r_squared),
        'residuals': residuals,
        'rss': float(rss),
        'n': int(n)
    }
