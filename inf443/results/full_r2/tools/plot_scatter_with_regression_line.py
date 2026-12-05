def plot_scatter_with_regression_line(x, y, m, b, xmin, xmax, xlabel, ylabel, title, filename):
    """Create a scatter plot of x vs y with a linear regression line y = m*x + b.

    Parameters
    ----------
    x : sequence of numbers
        X data
    y : sequence of numbers
        Y data
    m : float
        Slope of regression line
    b : float
        Intercept of regression line
    xmin, xmax : numbers
        X-axis limits
    xlabel, ylabel, title : str
        Labels and title for the plot
    filename : str
        Path to save the figure (PNG)
    """
    import matplotlib.pyplot as plt
    import numpy as np

    fig, ax = plt.subplots(figsize=(8,5))
    ax.scatter(x, y, color='C0', label='Data')
    xs = np.linspace(xmin, xmax, 300)
    ys = m*xs + b
    ax.plot(xs, ys, color='C1', label=f'Linear fit: y={m:.6g}x+{b:.6g}')
    ax.set_xlim(xmin, xmax)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend()
    # Save the figure
    fig.tight_layout()
    plt.savefig(filename)
    plt.close(fig)
