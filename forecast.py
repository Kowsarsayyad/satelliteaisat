
import pandas as pd
def quick_forecast(df, horizon=7):
    df2 = df.copy(); df2['timestamp'] = pd.to_datetime(df2['timestamp'])
    ser = df2.set_index('timestamp')['ndvi'].asfreq('D').interpolate()
    return pd.DataFrame({'timestamp': ser.index[:horizon], 'forecast': ser.values[:horizon]})
