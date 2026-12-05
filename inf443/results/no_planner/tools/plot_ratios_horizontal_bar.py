def plot_ratios_horizontal_bar(items, output_filename=None, title=None, xlabel=None):
    """
    Create a horizontal bar chart for given items and ratios.

    Parameters
    - items: list of tuples (name, ratio) in the order to display (top to bottom will be reversed with invert_yaxis)
    - output_filename: (optional) filename to save the figure (function will NOT save; the caller may save the returned fig)
    - title: optional chart title
    - xlabel: optional x-axis label

    Returns: (fig, ax, bars) where bars is the BarContainer for annotation
    """
    import matplotlib.pyplot as plt

    names = [n for n, r in items]
    ratios = [r for n, r in items]

    fig, ax = plt.subplots(figsize=(8, 4 + 0.4 * len(names)))
    y_pos = list(range(len(names)))
    bars = ax.barh(y_pos, ratios, align='center', color='skyblue')
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.invert_yaxis()  # highest first if items given sorted descending

    ax.set_xlabel(xlabel or f"Number of Mount Ararat equivalents")
    if title:
        ax.set_title(title)

    # Annotate each bar with its width (actual value) to 2 decimals
    for b in bars:
        ax.annotate(f"{b.get_width():.2f}",
                    xy=(b.get_width(), b.get_y() + b.get_height() / 2),
                    xytext=(3, 0), textcoords='offset points', va='center')

    fig.tight_layout()
    return fig, ax, bars
