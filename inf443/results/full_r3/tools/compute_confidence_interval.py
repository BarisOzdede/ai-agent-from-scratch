def compute_confidence_interval(estimate, stderr, df, alpha=0.05):
    """Compute two-sided (1-alpha) confidence interval for an estimate using t-distribution.

    Parameters
    ----------
    estimate : float
        The point estimate (e.g., slope).
    stderr : float
        Standard error of the estimate.
    df : int
        Degrees of freedom.
    alpha : float, optional
        Significance level (default 0.05 for 95% CI).

    Returns
    -------
    (lower, upper, t_crit)
        Lower and upper bounds of the confidence interval and the critical t value used.
    """
    from scipy.stats import t
    t_crit = t.ppf(1 - alpha/2, df)
    half_width = t_crit * stderr
    return estimate - half_width, estimate + half_width, t_crit
