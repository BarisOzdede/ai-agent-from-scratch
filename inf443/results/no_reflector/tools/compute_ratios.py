def compute_ratios(heights, reference_height):
    """
    Compute ratios of a collection of heights to a reference height.

    Parameters
    - heights: dict or iterable of numeric heights or a dict mapping names->heights
    - reference_height: numeric reference height

    Returns
    - dict mapping the same keys (if input dict) or indices (if iterable) to ratio (float)
    """
    if isinstance(heights, dict):
        return {k: (float(v) / float(reference_height)) for k, v in heights.items()}
    else:
        return {i: (float(v) / float(reference_height)) for i, v in enumerate(heights)}
