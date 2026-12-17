import numpy as np,pandas as pd
from scipy.stats import ks_2samp
def psi(ref,new,bins=10):
    r=pd.to_numeric(ref,errors='coerce').dropna(); n=pd.to_numeric(new,errors='coerce').dropna(); edges=np.unique(np.quantile(r,np.linspace(0,1,bins+1))); edges[0]-=1e-9; edges[-1]+=1e-9
    a=np.histogram(r,edges)[0]/max(len(r),1); b=np.histogram(n,edges)[0]/max(len(n),1); a=np.clip(a,1e-6,None); b=np.clip(b,1e-6,None); return float(np.sum((b-a)*np.log(b/a)))
def categorical_psi(ref,new):
    a=ref.astype(str).value_counts(normalize=True); b=new.astype(str).value_counts(normalize=True); cats=set(a.index)|set(b.index); return float(sum((b.get(k,0)+1e-6-a.get(k,0)-1e-6)*np.log((b.get(k,0)+1e-6)/(a.get(k,0)+1e-6)) for k in cats))
def compare(reference,current,numerical,categorical):
    rows=[]
    for c in numerical:
        if c in reference and c in current: rows.append({'feature':c,'type':'numeric','psi':psi(reference[c],current[c]),'ks':float(ks_2samp(pd.to_numeric(reference[c],errors='coerce').dropna(),pd.to_numeric(current[c],errors='coerce').dropna()).statistic),'unseen':False})
    for c in categorical:
        if c in reference and c in current:
            a=reference[c].astype(str); b=current[c].astype(str); rows.append({'feature':c,'type':'categorical','psi':categorical_psi(a,b),'ks':np.nan,'unseen':bool(set(b)-set(a))})
    return pd.DataFrame(rows)
