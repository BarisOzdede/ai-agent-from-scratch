def compute_annual_averages(dates, prices):
    """Compute annual arithmetic mean of monthly prices.

    Parameters
    - dates: iterable of date-like objects (strings parseable by pandas.to_datetime or pd.Timestamp)
    - prices: iterable of numeric prices corresponding to dates

    Returns
    - dict mapping int year -> float annual average (mean of prices for that year)
    - list of years sorted ascending

    The function does not assume exactly 12 months per year; it computes mean of whatever months are present for each year.
    """
    import pandas as pd
    df = pd.DataFrame({'date': pd.to_datetime(dates), 'price': list(prices)})
    df['year'] = df['date'].dt.year
    years = sorted(df['year'].unique())
    annual_avgs = {int(y): float(df.loc[df['year']==y, 'price'].mean()) for y in years}
    return annual_avgs, years
