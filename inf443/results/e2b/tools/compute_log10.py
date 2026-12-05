import numpy as np

def compute_log10(values):
    """Return list of base-10 logarithms for an iterable of positive numeric values.

    Parameters
    ----------
    values : iterable of float
        Positive numbers to take log10 of.

    Returns
    -------
    list of float
        log10 of each input value.
    """
    vals = list(values)
    return np.log10(vals).tolist()
