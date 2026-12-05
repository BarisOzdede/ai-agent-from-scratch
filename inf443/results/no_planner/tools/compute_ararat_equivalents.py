def compute_ararat_equivalents(base_height, heights_dict):
    """Compute the ratio of each mountain's height to base_height.

    Parameters
    ----------
    base_height : float
        Height of the base mountain in the same units as heights_dict values.
    heights_dict : dict
        Mapping from mountain name to height (float).

    Returns
    -------
    dict
        Mapping from mountain name to ratio (float = mountain_height / base_height).
    """
    return {name: (height / base_height) for name, height in heights_dict.items()}
