import matplotlib.pyplot as plt
import numpy as np

def create_scatter_with_trend_annotated(df, x_col='Year', y_col='ParticipatingNations',
                                       slope=None, intercept=None, r_squared=None,
                                       x_range=None, filename='participating_nations_trend.png',
                                       figsize=(10,6), title=None,
                                       annotation_loc=(0.02, 0.95)):
    """Create a scatter plot, overlay a linear trend line, annotate with equation and R-squared,
    and save to filename.

    Parameters:
    - df: pandas DataFrame
    - x_col, y_col: column names
    - slope, intercept: numeric
    - r_squared: numeric (optional)
    - x_range: (xmin, xmax)
    - filename: output filename
    - figsize: figure size
    - title: optional title
    - annotation_loc: tuple (x_rel, y_rel) for annotation in axes fraction coordinates

    Returns the filename.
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
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(x, y, color='blue', label='Data (Participating Nations)')
    ax.plot(xs, ys, color='red', label='Linear trend')
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    if title is not None:
        ax.set_title(title)
    ax.legend()
    # Annotation text
    slope_r = round(float(slope), 3)
    intercept_r = round(float(intercept), 3)
    if r_squared is None:
        r_txt = ''
    else:
        r_txt = f" R^2={round(float(r_squared), 4)}"
    eq_text = f"Trend: Participating = {slope_r}*Year + {intercept_r}{r_txt}"
    ax.annotate(eq_text, xy=annotation_loc, xycoords='axes fraction', fontsize=10,
                horizontalalignment='left', verticalalignment='top', bbox=dict(boxstyle='round', fc='w', alpha=0.8))
    plt.tight_layout()
    plt.savefig(filename)
    plt.close()
    return filename
