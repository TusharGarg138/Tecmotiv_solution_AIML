import json,os,pandas as pd
from src.drift import compare
from src.preprocessing import NUMS,CATS
def main(reference='data/train.csv',current=None):
    if current is None: raise ValueError('Usage requires a later unlabeled CSV: drift_report.py reference.csv current.csv')
    r=compare(pd.read_csv(reference),pd.read_csv(current),NUMS,CATS); r['severity']=r.apply(lambda x:'high' if bool(x.get('unseen')) or x.get('psi',0)>.25 else ('medium' if x.get('psi',0)>.1 else 'low'),axis=1); os.makedirs('reports',exist_ok=True); r.to_csv('reports/drift_report.csv',index=False); json.dump({'summary':'Unlabeled drift warning; does not establish accuracy decline.','high_features':r.loc[r.severity=='high','feature'].tolist()},open('reports/drift_summary.json','w'),indent=2)
if __name__=='__main__':
 import sys
 if len(sys.argv)!=3: raise SystemExit('Usage: python drift_report.py reference.csv current.csv')
 main(sys.argv[1],sys.argv[2])
