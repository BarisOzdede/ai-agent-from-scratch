import matplotlib.pyplot as plt
import numpy as np

def create_scatter_with_trend(df, x_col='Year', y_col='ParticipatingNations',
                              slope=None, intercept=None, x_range=None,
                              filename='participating_nations_trend.png',
                              figsize=(10,6), title=None):
    """Create a scatter plot of df[x_col] vs df[y_col], overlay a linear trend line

    Parameters:
    - df: pandas DataFrame with the data
    - x_col, y_col: column names for x and y
    - slope, intercept: numeric slope and intercept for the trend line (required)
    - x_range: tuple (xmin, xmax). If None, uses min/max from df[x_col]
    - filename: target filename for saving the figure
    - figsize: figure size
    - title: optional title

    The function creates a matplotlib figure, plots points and the trend line,
    annotates the plot with equation and R-squared if provided in kwargs,
    and saves the figure to the given filename.
    """
    x = np.array(df[x_col], dtype=float)
    y = np.array(df[y_col], dtype=float)
    if slope is None or intercept is None:
        raise ValueError('slope and intercept must be provided')
    if x_range is None:
        xmin, xmax = float(np.min(x)), float(np.max(x))
    else:
        xmin, xmax = float(x_range[0]), float(x_range[1])
    xs = np.linspace(xmin, xmax, 200)
    ys = slope * xs + intercept
    plt.figure(figsize=figsize)
    plt.scatter(x, y, color='blue', label='Data (Participating Nations)')
    plt.plot(xs, ys, color='red', label='Linear trend')
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    if title is not None:
        plt.title(title)
    plt.legend()
    # Annotate will be added by caller if needed
    # Save the figure to filename
    plt.tight_layout()
    # Note: plt.savefig is used here to ensure a specific filename is created as requested.
    plt.savefig(filename)
    plt.close()
    return filename
