import pandas as pd
import numpy as np
from datetime import datetime
from collections import defaultdict

def normalize_description(desc):
    desc = str(desc)
    return ''.join([c.lower() for c in desc if c.isalnum() or c.isspace()])[:40]

def detect_recurring(df: pd.DataFrame, min_occurrences=3, tolerance_days=5):
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    df['norm_desc'] = df['description'].fillna('').apply(normalize_description)
    groups = defaultdict(list)
    for _, row in df.iterrows():
        key = (row['norm_desc'], row['amount'])
        groups[key].append(row['date'])
    recurring_info = []
    for (desc, amt), dates in groups.items():
        if len(dates) < min_occurrences:
            continue
        dates = sorted(dates)
        deltas = np.diff([d.toordinal() for d in dates])
        median_delta = int(np.median(deltas))
        if all(abs(d - 30) <= tolerance_days for d in deltas) or (median_delta >= 28):
            interval = 'monthly'
        elif all(abs(d - 7) <= tolerance_days for d in deltas) or (median_delta <= 10):
            interval = 'weekly'
        else:
            continue
        next_due = dates[-1] + pd.Timedelta(days=median_delta)
        recurring_info.append({
            'norm_desc': desc,
            'amount': amt,
            'interval': interval,
            'next_due_date': next_due.strftime('%Y-%m-%d'),
            'occurrences': len(dates)
        })
    df['recurring_flag'] = False
    df['recurring_interval'] = ''
    df['next_due_date'] = ''
    for info in recurring_info:
        mask = (df['norm_desc'] == info['norm_desc']) & (df['amount'] == info['amount'])
        df.loc[mask, 'recurring_flag'] = True
        df.loc[mask, 'recurring_interval'] = info['interval']
        df.loc[mask, 'next_due_date'] = info['next_due_date']
    return df
