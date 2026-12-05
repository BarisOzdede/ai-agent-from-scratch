import matplotlib.pyplot as plt

def plot_annual_price(years, prices, cagr_percent, filename):
    """Create a line chart of annual prices vs years and save to filename.

    Parameters
    - years: sequence of years (numeric)
    - prices: sequence of prices (numeric)
    - cagr_percent: scalar percent value (e.g., 5.1234 for 5.1234%) to annotate
    - filename: output PNG filename
    """
    fig, ax = plt.subplots(figsize=(10,6))
    ax.plot(years, prices, marker='o', linestyle='-')
    ax.set_title('Annual Average Price (USD/oz)')
    ax.set_xlabel('Year')
    ax.set_ylabel('Annual Average Price (USD/oz)')
    ax.grid(True, linestyle='--', alpha=0.5)
    # annotate CAGR
    ax.annotate(f"CAGR (2010–2024): {cagr_percent:.4f}%", xy=(0.02, 0.95), xycoords='axes fraction',
                fontsize=10, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    fig.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close(fig)
