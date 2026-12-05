def compute_ratios(heights, reference_height):
    """Compute ratios of each height to a reference height.

    Parameters
    ----------
    heights : list or iterable of numbers
        Mountain heights (or other values).
    reference_height : number
        Reference height to divide by.

    Returns
    -------
    list of floats
        Ratios heights[i] / reference_height in the same order as input.
    """
    if reference_height == 0:
        raise ValueError("reference_height must be non-zero")
    return [float(h) / float(reference_height) for h in heights]
