import json, os, pandas as pd
def audit(path='data/train.csv'):
    if not os.path.exists(path): raise FileNotFoundError(f'{path} not found. Add the supplied dataset before running audit.')
    df=pd.read_csv(path); out={'shape':list(df.shape),'columns':list(df.columns),'dtypes':df.dtypes.astype(str).to_dict(),'missing':df.isna().sum().to_dict(),'duplicates':int(df.duplicated().sum()),'target_distribution':df['failed'].value_counts(dropna=False).to_dict()}
    if 'job_start_ts' in df: out['date_range']=[str(df.job_start_ts.min()),str(df.job_start_ts.max())]
    os.makedirs('reports',exist_ok=True); json.dump(out,open('reports/data_audit.json','w'),indent=2,default=str); print(json.dumps(out,indent=2,default=str)); return out
if __name__=='__main__': audit()
