import numpy as np
import pandas as pd
def analyze_data(records):
    df=pd.DataFrame([dict(date=d,**{k:r[k] for k in ('emotion','score','category')}) for d,r in sorted(records.items())]); df['date']=pd.to_datetime(df.date); df['weekday']=df.date.dt.day_name(); df['month']=df.date.dt.strftime('%Y-%m'); df['moving_average']=df.score.rolling(3,min_periods=1).mean(); a=df.score.to_numpy(); return df,dict(mean=np.mean(a),std=np.std(a),max=np.max(a),min=np.min(a),counts=df.emotion.value_counts(),ratio=df.emotion.value_counts(normalize=True),by_type=df.groupby('category').score.mean(),by_day=df.groupby('weekday').score.mean(),by_month=df.groupby('month').score.mean())
