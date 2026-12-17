import pandas as pd
from src.drift import psi,categorical_psi,compare
def test_identical_numeric_psi_zero():
    a=pd.Series([1,2,3,4,5]); assert psi(a,a)==0
def test_shifted_numeric_detected():
    a=pd.Series(range(100)); b=pd.Series(range(100,200)); assert psi(a,b)>.25
def test_new_category_flagged():
    r=compare(pd.DataFrame({'x':['a','a','b']}),pd.DataFrame({'x':['a','c']}),[],['x']); assert bool(r.iloc[0]['unseen'])
