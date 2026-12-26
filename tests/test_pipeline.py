import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','src'))
from pipeline import generate,check
from datetime import datetime
def test_incidents_caught():
 days=generate(); base=sum(len(d) for d in days[:7])/7
 r12=check(days[12],base,datetime(2026,12,25)); assert not r12[r12.check=='row_count_vs_baseline'].passed.iloc[0]
 r13=check(days[13],base,datetime(2026,12,26,12)); assert not r13[r13.check=='duplicate_keys'].passed.iloc[0]
