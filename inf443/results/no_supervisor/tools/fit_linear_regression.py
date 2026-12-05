def fit_linear_regression(x, y):
    """
    Fit a linear regression y = slope * x + intercept to input sequences x and y.

    Parameters
    - x: sequence of numeric x values (list, numpy array, or pandas Series)
    - y: sequence of numeric y values (same length as x)

    Returns
    A dictionary with keys:
    - slope: float, fitted slope
    - intercept: float, fitted intercept
    - r2: float, coefficient of determination
    - model: sklearn.linear_model.LinearRegression fitted model
    - y_pred: numpy array of predicted y values at the input x
    """
    import numpy as _np
    from sklearn.linear_model import LinearRegression as _LR
    from sklearn.metrics import r2_score as _r2_score

    X = _np.array(x).reshape(-1, 1)
    y_arr = _np.array(y)
    model = _LR().fit(X, y_arr)
    slope = float(model.coef_[0])
    intercept = float(model.intercept_)
    y_pred = model.predict(X)
    r2 = float(_r2_score(y_arr, y_pred))
    return {"slope": slope, "intercept": intercept, "r2": r2, "model": model, "y_pred": y_pred}
