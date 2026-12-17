from __future__ import annotations
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PREDICTORS=['tenant_id','file_type','size_mb','protocol','source','region','job_start_ts','hour_of_day','day_of_week','concurrent_jobs','queue_depth','dest_latency_ms','chunk_size_mb','quota_warning']
LEAKAGE=['actual_duration_s','retry_count','partial_bytes_transferred','error_code']
CATS=['tenant_id','file_type','protocol','source','region','quota_warning']
NUMS=['size_mb','hour_of_day','day_of_week','concurrent_jobs','queue_depth','dest_latency_ms','chunk_size_mb']
def prepare_frame(df):
    x=df.copy(); missing=[c for c in PREDICTORS if c not in x]
    if missing: raise ValueError(f'Missing required columns: {missing}')
    ts=pd.to_datetime(x['job_start_ts'], errors='coerce')
    x['hour_of_day']=pd.to_numeric(x['hour_of_day'],errors='coerce').fillna(ts.dt.hour); x['day_of_week']=pd.to_numeric(x['day_of_week'],errors='coerce').fillna(ts.dt.dayofweek)
    x['hour_sin']=np.sin(2*np.pi*x['hour_of_day']/24); x['hour_cos']=np.cos(2*np.pi*x['hour_of_day']/24); x['dow_sin']=np.sin(2*np.pi*x['day_of_week']/7); x['dow_cos']=np.cos(2*np.pi*x['day_of_week']/7)
    x['log_size_mb']=np.log1p(pd.to_numeric(x['size_mb'],errors='coerce').clip(lower=0)); x['queue_per_concurrency']=pd.to_numeric(x['queue_depth'],errors='coerce')/(pd.to_numeric(x['concurrent_jobs'],errors='coerce').clip(lower=0)+1); x['latency_log']=np.log1p(pd.to_numeric(x['dest_latency_ms'],errors='coerce').clip(lower=0))
    return x
FEATURES=CATS+NUMS+['hour_sin','hour_cos','dow_sin','dow_cos','log_size_mb','queue_per_concurrency','latency_log']
def make_preprocessor():
    nums=[c for c in FEATURES if c not in CATS]
    return ColumnTransformer([('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),('onehot',OneHotEncoder(handle_unknown='ignore'))]),CATS),('num',Pipeline([('impute',SimpleImputer(strategy='median')),('scale',StandardScaler())]),nums)],sparse_threshold=0)
def supported_ranges(df): return {c:(float(pd.to_numeric(df[c],errors='coerce').min()),float(pd.to_numeric(df[c],errors='coerce').max())) for c in NUMS if c in df}
