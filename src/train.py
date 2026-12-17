import os,json,joblib,numpy as np,pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split,GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,precision_score,recall_score,f1_score,confusion_matrix
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from .preprocessing import *
from .models import model_set
from .decision_engine import decide,expected_cost,realized_cost
from .data_audit import audit
def metrics(y,p):
 z=np.array([decide(v) for v in p]); yy=np.asarray(y); return {'roc_auc':roc_auc_score(y,p) if len(np.unique(y))>1 else np.nan,'pr_auc':average_precision_score(y,p),'brier':brier_score_loss(y,p),'ece':ece(yy,np.asarray(p)),'realized_cost':realized_cost(y,z),'alert_rate':float(np.mean(z==1)),'review_rate':float(np.mean(z==-1)),'precision':precision_score(y,z,zero_division=0),'recall':recall_score(y,z,zero_division=0),'f1':f1_score(y,z,zero_division=0),'confusion_matrix':confusion_matrix(y,z,labels=[0,1]).tolist()}
def ece(y,p,bins=10):
 edges=np.linspace(0,1,bins+1); total=0
 for lo,hi in zip(edges[:-1],edges[1:]):
  mask=(p>=lo)&(p<hi if hi<1 else p<=hi)
  if mask.any(): total += mask.mean()*abs(float(y[mask].mean())-float(p[mask].mean()))
 return float(total)
def reliability_plot(y,before,after):
 edges=np.linspace(0,1,11); plt.figure(figsize=(6,6)); plt.plot([0,1],[0,1],'k--',label='perfect calibration')
 for p,label,color in [(before,'before','#c0392b'),(after,'after','#147d92')]:
  xs=[]; ys=[]
  for lo,hi in zip(edges[:-1],edges[1:]):
   mask=(p>=lo)&(p<hi if hi<1 else p<=hi)
   if mask.any(): xs.append(float(p[mask].mean())); ys.append(float(y[mask].mean()))
  plt.plot(xs,ys,'o-',label=f'{label} (ECE={ece(y,p):.3f})',color=color)
 plt.xlabel('Mean predicted probability'); plt.ylabel('Observed failure rate'); plt.title('Reliability diagram'); plt.legend(); plt.tight_layout(); plt.savefig('reports/reliability_diagram.png'); plt.close()
def run(path='data/train.csv'):
 audit(path); df=pd.read_csv(path); y=df.pop('failed').astype(int); raw=df.copy(); X=prepare_frame(df); tr,va=train_test_split(np.arange(len(df)),test_size=.2,stratify=y,random_state=42); results=[]; pipes={}
 for name,est in model_set().items():
  pipe=Pipeline([('prep',make_preprocessor()),('model',est)]); pipe.fit(X.iloc[tr],y.iloc[tr]); p=pipe.predict_proba(X.iloc[va])[:,1]; results.append({'model':name,'split':'random',**metrics(y.iloc[va],p)}); pipes[name]=pipe
 # realistic temporal and tenant-held-out comparisons for the selected non-dummy family
 temporal_order=np.argsort(pd.to_datetime(raw.job_start_ts).to_numpy()); cut=int(.8*len(raw)); tt,vv=temporal_order[:cut],temporal_order[cut:]
 groups=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42); gt,gv=next(groups.split(raw,y,groups=raw.tenant_id))
 best_name=min([r for r in results if r['model']!='dummy'],key=lambda r:r['realized_cost'])['model']
 for split_name,a,b in [('temporal',tt,vv),('tenant_grouped',gt,gv)]:
  pipe=Pipeline([('prep',make_preprocessor()),('model',model_set()[best_name])]); pipe.fit(X.iloc[a],y.iloc[a]); results.append({'model':best_name,'split':split_name,**metrics(y.iloc[b],pipe.predict_proba(X.iloc[b])[:,1])})
 # Explicit leakage experiment: same logistic estimator, with post-completion fields added only for comparison.
 leak_raw=df.drop(columns=['job_id','job_start_ts']).copy(); leak_x=pd.get_dummies(leak_raw,columns=[c for c in leak_raw.columns if leak_raw[c].dtype=='object'],dtype=float).replace([np.inf,-np.inf],np.nan).fillna(0); leak_pipe=model_set()['logistic']; leak_pipe.fit(leak_x.iloc[tr],y.iloc[tr]); leak_p=leak_pipe.predict_proba(leak_x.iloc[va])[:,1]
 legitimate_p=pipes[best_name].predict_proba(X.iloc[va])[:,1]; pd.DataFrame([{'experiment':'legitimate','roc_auc':roc_auc_score(y.iloc[va],legitimate_p)},{'experiment':'with_post_completion_leakage','roc_auc':roc_auc_score(y.iloc[va],leak_p)}]).to_csv('reports/leakage_experiment.csv',index=False)
 champion=best_name; base=pipes[champion]; before=base.predict_proba(X.iloc[va])[:,1]; cal=CalibratedClassifierCV(base,method='sigmoid',cv='prefit'); cal.fit(X.iloc[va],y.iloc[va]); after=cal.predict_proba(X.iloc[va])[:,1]; background=base.named_steps['prep'].transform(X.iloc[tr]); background=np.asarray(background,dtype=float); sample_count=min(100,len(background)); cal.shap_background_=background[np.linspace(0,len(background)-1,num=sample_count,dtype=int)]; os.makedirs('models',exist_ok=True); os.makedirs('reports',exist_ok=True); joblib.dump(cal,'models/champion_model.joblib'); joblib.dump(base,'models/champion_uncalibrated.joblib')
 out=pd.DataFrame(results); out.to_csv('reports/model_comparison.csv',index=False); out.drop(columns=['confusion_matrix']).pivot(index='model',columns='split',values='realized_cost').plot(kind='bar',figsize=(9,5),title='Realized business cost by model and validation split'); plt.tight_layout(); plt.savefig('reports/model_comparison.png'); plt.close(); reliability_plot(y.iloc[va].to_numpy(),before,after); pd.DataFrame([{'stage':'before','brier':brier_score_loss(y.iloc[va],before),'ece':ece(y.iloc[va].to_numpy(),before)},{'stage':'after','brier':brier_score_loss(y.iloc[va],after),'ece':ece(y.iloc[va].to_numpy(),after)}]).to_csv('reports/calibration_metrics.csv',index=False); json.dump({'model_version':'v1.0','champion':champion,'predictors':PREDICTORS,'leakage_columns':LEAKAGE,'ranges':supported_ranges(X),'categories':{c:sorted(df[c].dropna().astype(str).unique().tolist()) for c in CATS}},open('models/model_metadata.json','w'),indent=2); open('reports/results_table.md','w').write(out.to_markdown(index=False)); print(out.to_string(index=False)); return results
if __name__=='__main__': run()
