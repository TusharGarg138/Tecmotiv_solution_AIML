import argparse,os,json,joblib,numpy as np,pandas as pd
from .preprocessing import prepare_frame,CATS,NUMS
from .decision_engine import decide
def predict(inp,out):
 if not os.path.exists('models/champion_model.joblib'): raise FileNotFoundError('Run make run first.')
 df=pd.read_csv(inp); ids=df['job_id'].copy(); meta=json.load(open('models/model_metadata.json')); p=joblib.load('models/champion_model.joblib').predict_proba(prepare_frame(df))[:,1]; supported=np.ones(len(df),dtype=bool)
 for c in NUMS:
  lo,hi=meta['ranges'].get(c,(-np.inf,np.inf)); supported &= pd.to_numeric(df[c],errors='coerce').between(lo,hi).fillna(False).to_numpy()
 for c in CATS: supported &= df[c].notna().to_numpy() & df[c].astype(str).isin(meta['categories'].get(c,[])).to_numpy()
 pd.DataFrame({'job_id':ids,'p_fail':p,'decision':[decide(a,b) for a,b in zip(p,supported)]}).to_csv(out,index=False)
if __name__=='__main__':
 a=argparse.ArgumentParser(); a.add_argument('input'); a.add_argument('output'); x=a.parse_args(); predict(x.input,x.output)
