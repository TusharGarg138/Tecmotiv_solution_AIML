import time,pandas as pd
from api.main import one,batch
from api.schemas import Job
def job(): return Job(**pd.read_csv('future.csv').iloc[5].to_dict())
def test_batch_1000_benchmark():
    payload=[job() for _ in range(1000)]; t=time.perf_counter(); out=batch(payload); elapsed=time.perf_counter()-t
    assert len(out['predictions'])==1000; assert elapsed < 2.0, f'batch inference took {elapsed:.3f}s'
def test_single_response_contract():
    out=one(job()); assert set(out)=={'p_fail','decision','reasons','model_version'}; assert 0<=out['p_fail']<=1; assert len(out['reasons'])==3

def test_single_and_batch_reasons_use_same_shap_logic():
    current=job()
    single=one(current)
    batched=batch([current])['predictions'][0]
    assert single['reasons']==batched['reasons']
    assert all(isinstance(reason,str) and reason for reason in single['reasons'])
