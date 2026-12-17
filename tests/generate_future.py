import pandas as pd
df=pd.read_csv('data/train.csv').head(100).copy()
df=df[['job_id','tenant_id','file_type','size_mb','protocol','source','region','job_start_ts','hour_of_day','day_of_week','concurrent_jobs','queue_depth','dest_latency_ms','chunk_size_mb','quota_warning']]
df.loc[0,'tenant_id']='unseen-tenant'; df.loc[1,'file_type']='unknown-format'; df.loc[2,'size_mb']=999999.0; df.loc[3,'size_mb']=-5; df.loc[4,'tenant_id']=None
df.to_csv('future.csv',index=False)
