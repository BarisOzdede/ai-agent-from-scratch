import numpy as np

def compute_annual_growth_rates(populations):
    """Compute year-over-year annual growth rates in percent.

    Parameters
    ----------
    populations : array-like
        Sequence of population values in chronological order (one value per period).

    Returns
    -------
    numpy.ndarray
        Array of growth rates in percent with the same length as populations. The
        first element is numpy.nan (no prior year), and subsequent elements are
        (pop_t / pop_{t-1} - 1) * 100.
    """
    pops = np.asarray(populations, dtype=float)
    growth = np.empty_like(pops)
    growth[:] = np.nan
    if pops.size < 2:
        return growth
    growth[1:] = (pops[1:] / pops[:-1] - 1.0) * 100.0
    return growth
