from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier,GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
try:
 from xgboost import XGBClassifier
except Exception: XGBClassifier=None
def model_set(seed=42):
    models={'dummy':DummyClassifier(strategy='prior'),'logistic':LogisticRegression(max_iter=200,random_state=seed)}
    if XGBClassifier: models['xgboost']=XGBClassifier(n_estimators=180,max_depth=5,learning_rate=.06,subsample=.85,colsample_bytree=.85,eval_metric='logloss',random_state=seed,n_jobs=2)
    else:
        models['gradient_boosting']=GradientBoostingClassifier(n_estimators=30,max_depth=3,learning_rate=.08,random_state=seed)
    models['extra_trees']=ExtraTreesClassifier(n_estimators=20,min_samples_leaf=5,random_state=seed,n_jobs=1); return models
