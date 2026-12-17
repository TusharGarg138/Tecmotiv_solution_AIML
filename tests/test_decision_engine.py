from src.decision_engine import decide,ALERT_THRESHOLD
def test_threshold(): assert decide(ALERT_THRESHOLD-1e-6)==0 and decide(ALERT_THRESHOLD+1e-6)==1
def test_unsupported(): assert decide(.9,False)==-1
