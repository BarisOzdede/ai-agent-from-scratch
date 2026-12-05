import pandas as pd

def compute_annual_averages(dates, prices):
    """Compute annual arithmetic average price for each year.

    Parameters
    - dates: iterable of date strings in YYYY-MM or YYYY-MM-DD format
    - prices: iterable of numeric prices corresponding to the dates

    Returns
    - pandas DataFrame with columns ['Year','Annual_Avg'] sorted by Year ascending
    """
    df = pd.DataFrame({'date': pd.to_datetime(list(dates)), 'price': list(prices)})
    df['Year'] = df['date'].dt.year
    annual = df.groupby('Year', as_index=False)['price'].mean()
    annual = annual.rename(columns={'price': 'Annual_Avg'})
    annual = annual.sort_values('Year').reset_index(drop=True)
    return annual
