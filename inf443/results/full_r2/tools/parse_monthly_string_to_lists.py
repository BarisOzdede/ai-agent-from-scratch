from datetime import datetime
import pandas as pd

def parse_monthly_string_to_lists(data_str):
    """Parse a CSV-style string of 'YYYY-MM-DD,value' lines into two lists:
    returns (dates_list_of_pandas_Timestamps, prices_list_of_floats)
    """
    lines = [ln.strip() for ln in data_str.strip().splitlines() if ln.strip()]
    dates = []
    prices = []
    for ln in lines:
        parts = ln.split(',')
        if len(parts) != 2:
            raise ValueError(f"Invalid line: {ln}")
        date = pd.to_datetime(parts[0])
        price = float(parts[1])
        dates.append(date)
        prices.append(price)
    return dates, prices
