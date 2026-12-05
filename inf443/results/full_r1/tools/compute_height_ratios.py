def compute_height_ratios(reference_height, heights, names=None):
    """Compute ratios of heights to a reference height.

    Parameters
    ----------
    reference_height : float
        The reference height (e.g., Mount Ararat height in meters).
    heights : sequence of float
        Heights of mountains in the same unit as reference_height.
    names : sequence of str, optional
        Names corresponding to the heights. If provided, the result will
        include the names.

    Returns
    -------
    list of dict
        Each dict has keys: 'name' (if names provided), 'height_m', 'ratio'
        where 'ratio' is rounded to two decimal places.
    """
    results = []
    for i, h in enumerate(heights):
        ratio = round(float(h) / float(reference_height), 2)
        entry = {"height_m": float(h), "ratio": ratio}
        if names is not None:
            entry["name"] = names[i]
        results.append(entry)
    return results
