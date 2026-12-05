import numpy as np

def fit_linear_trend(df, x_col='Year', y_col='ParticipatingNations'):
    """Fit a linear trend (least-squares) to y vs x from a DataFrame.

    Returns a dict with keys: slope, intercept, r_squared, x_vals, y_vals, y_pred.
    All calculations are parameterized; no hard-coded data.
    """
    x = np.array(df[x_col], dtype=float)
    y = np.array(df[y_col], dtype=float)
    # Fit linear model
    slope, intercept = np.polyfit(x, y, 1)
    # Predictions
    y_pred = slope * x + intercept
    # R-squared
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r_squared = 1 - ss_res / ss_tot if ss_tot != 0 else float('nan')
    return {
        'slope': float(slope),
        'intercept': float(intercept),
        'r_squared': float(r_squared),
        'x_vals': x,
        'y_vals': y,
        'y_pred': y_pred
    }
