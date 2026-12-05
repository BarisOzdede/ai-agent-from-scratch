import numpy as np
import matplotlib.pyplot as plt

def plot_loglog_with_fit(x, y, labels, slope, intercept, stderr_slope, r_squared, filename='kepler_loglog_fit.png', figsize=(8,6), title=None, annotation_loc=(0.05,0.95)):
    """
    Create a scatter plot of x vs y with point labels, overlay best-fit line, and annotate with slope +/- stderr and R^2.

    Parameters
    ----------
    x : array-like
        Independent variable (e.g., log10(a)).
    y : array-like
        Dependent variable (e.g., log10(P)).
    labels : list of str
        Labels for each point.
    slope : float
        Slope of best-fit line.
    intercept : float
        Intercept of best-fit line.
    stderr_slope : float
        Standard error of the slope (for annotation).
    r_squared : float
        R-squared value of the fit.
    filename : str
        Path to save the figure.
    figsize : tuple
        Figure size in inches.
    title : str or None
        Plot title.
    annotation_loc : tuple
        Location for annotation in axes fraction coordinates.

    Returns
    -------
    filename : str
        The filename where the figure was saved.
    """
    x = np.asarray(x)
    y = np.asarray(y)
    fig, ax = plt.subplots(figsize=figsize)
    ax.scatter(x, y, color='C0')
    # Annotate points
    for xi, yi, lbl in zip(x, y, labels):
        ax.annotate(lbl, (xi, yi), textcoords='offset points', xytext=(5,3), fontsize=9)
    # Best-fit line
    x_line = np.linspace(x.min() - 0.1, x.max() + 0.1, 200)
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, color='C1', label=f'Best-fit: y = {slope:.6f} x + {intercept:.6f}')
    ax.set_xlabel('log10(a) [log10(AU)]')
    ax.set_ylabel('log10(P) [log10(years)]')
    if title is not None:
        ax.set_title(title)
    # Annotation
    ann_text = f'slope = {slope:.6f} ± {stderr_slope:.6f}\nR² = {r_squared:.6f}'
    ax.annotate(ann_text, xy=annotation_loc, xycoords='axes fraction', fontsize=10,
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    ax.legend()
    plt.tight_layout()
    plt.savefig(filename)
    return filename
