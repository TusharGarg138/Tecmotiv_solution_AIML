import numpy as np
FN_COST=20.0; FP_COST=2.0; REVIEW_COST=4.0
ALERT_THRESHOLD=FP_COST/(FN_COST+FP_COST)
DOUBLE_FALSE_ALARM_THRESHOLD=(2*FP_COST)/(FN_COST+2*FP_COST)
def decide(p, supported=True):
    if not supported or p is None or not np.isfinite(p): return -1
    return int(float(p)>ALERT_THRESHOLD)
def expected_cost(p, decision):
    if decision==1:return 2*(1-p)
    if decision==0:return 20*p
    return 4.0
def realized_cost(y_true, decisions):
    return float(np.mean([REVIEW_COST if d==-1 else (FP_COST if d==1 and y==0 else FN_COST if d==0 and y==1 else 0.0) for y,d in zip(y_true,decisions)]))
