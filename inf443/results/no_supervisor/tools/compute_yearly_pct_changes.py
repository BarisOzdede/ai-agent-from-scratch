def compute_yearly_pct_changes(prices):
    """Compute yearly percent changes from a chronological series of annual prices.

    Parameters
    ----------
    prices : list or array-like
        Chronological annual values (one per year).

    Returns
    -------
    list
        Yearly percent changes for years 2..N as percent (float), length N-1.
    """
    import numpy as np
    prices = np.array(prices, dtype=float)
    if prices.size < 2:
        return []
    pct_changes = (prices[1:] / prices[:-1] - 1) * 100.0
    return pct_changes.tolist()
