import pandas as pd

def create_price_df(data, year_col='Year', price_col='Price'):
    """Create a pandas DataFrame from a list of (year, price) tuples or list-like, ensuring Year is int and Price is float.

    Parameters:
    - data: iterable of (year, price)
    - year_col: name for year column
    - price_col: name for price column

    Returns:
    - pandas.DataFrame with specified column names and dtypes
    """
    df = pd.DataFrame(data, columns=[year_col, price_col])
    df[year_col] = df[year_col].astype(int)
    df[price_col] = pd.to_numeric(df[price_col], errors='raise').astype(float)
    return df
