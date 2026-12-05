def plot_with_linear_trend(years, counts, slope, intercept, r2=None, title=None):
    """
    Create a matplotlib scatter plot of years vs counts and overlay a linear trend line defined by slope and intercept.

    Parameters:
    - years: sequence of x-values (years)
    - counts: sequence of y-values (counts)
    - slope: slope of trend line
    - intercept: intercept of trend line
    - r2: optional float, R-squared value to display in legend/annotation
    - title: optional string for plot title

    Returns: matplotlib.figure.Figure object
    """
    import matplotlib.pyplot as _plt
    import numpy as _np

    x = _np.array(years)
    y = _np.array(counts)
    fig, ax = _plt.subplots(figsize=(10, 6))
    ax.scatter(x, y, color='C0', label='Participating nations')

    # Trend line across the x range
    x_line = _np.linspace(x.min(), x.max(), 200)
    y_line = slope * x_line + intercept
    ax.plot(x_line, y_line, color='C1', linestyle='-', linewidth=2, label=f'Linear fit: y = {slope:.4f}x + {intercept:.1f}')

    ax.set_xlabel('Year')
    ax.set_ylabel('Number of participating nations')
    if title is None:
        title = 'Participating nations at Summer Olympics (1960–2024) with linear trend'
    ax.set_title(title)
    # annotate slope/intercept and r2
    text = f'Slope = {slope:.4f}\nIntercept = {intercept:.2f}'
    if r2 is not None:
        text += f'\n$R^2$ = {r2:.4f}'
    ax.text(0.02, 0.98, text, transform=ax.transAxes, va='top', ha='left', bbox=dict(facecolor='white', alpha=0.8))
    ax.grid(True, linestyle='--', alpha=0.4)
    ax.legend()
    return fig
