import pandas as pd
from prophet import Prophet

def prepare_monthly_series(df, category=None):
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    if category:
        df = df[df['category'] == category]
    df['value'] = df.apply(lambda r: -r['amount'] if r['type'] == 'expense' else r['amount'], axis=1)
    monthly = df.resample('M', on='date')['value'].sum().reset_index()
    monthly.columns = ['ds', 'y']
    return monthly

def forecast_monthly(df, periods=3, category=None):
    series = prepare_monthly_series(df, category)
    if len(series) < 6:
        return None
    m = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    m.fit(series)
    future = m.make_future_dataframe(periods=periods, freq='M')
    forecast = m.predict(future)
    return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

def project_savings(df, months=6):
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    df['value'] = df.apply(lambda r: r['amount'] if r['type']=='income' else -r['amount'], axis=1)
    monthly = df.resample('M', on='date')['value'].sum().reset_index().rename(columns={'value':'savings'})
    monthly.columns = ['ds', 'savings']
    if len(monthly) < 6:
        avg = monthly['savings'].mean() if len(monthly)>0 else 0
        future = pd.date_range(start=monthly['ds'].max() + pd.offsets.MonthBegin(), periods=months, freq='M') if len(monthly)>0 else pd.date_range(periods=months, freq='M')
        return pd.DataFrame({"ds": future, "savings_pred": avg})
    m = Prophet(yearly_seasonality=True)
    monthly_prophet = monthly.rename(columns={'savings':'y'})
    m.fit(monthly_prophet)
    future = m.make_future_dataframe(periods=months, freq='M')
    forecast = m.predict(future)
    out = forecast[['ds','yhat']].rename(columns={'yhat':'savings_pred'})
    return out
