
"""Data Observability & Pipeline Reliability MVP (synthetic data, seed 42).
Checks: freshness, null rate, duplicate keys, schema drift, row-count anomaly vs 7-day baseline."""
import os, random, sqlite3
from datetime import datetime, timedelta
import pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED={"order_id","customer_id","amount","region","created_at"}
def generate(seed=42):
    rng=random.Random(seed); days=[]
    for d in range(14):
        n=1000 if d<12 else (420 if d==12 else 980)  # day 12: volume drop incident
        rows=[dict(order_id=f"O{d}-{i}",customer_id=f"C{rng.randint(1,500)}",amount=round(rng.uniform(100,5000),2),
                   region=None if (d==13 and rng.random()<0.18) else rng.choice(["South","West","North","East"]),
                   created_at=datetime(2026,12,12)+timedelta(days=d)) for i in range(n)]
        if d==13: rows+=rows[:25]  # duplicates incident
        days.append(pd.DataFrame(rows))
    return days
def check(df, baseline_rows, now):
    res=[]
    age_h=(now-pd.to_datetime(df.created_at).max()).total_seconds()/3600
    res.append(("freshness_hours",round(age_h,1),age_h<=48))
    null_rate=float(df.region.isna().mean()); res.append(("region_null_rate",round(null_rate,3),null_rate<=0.05))
    dup=int(df.order_id.duplicated().sum()); res.append(("duplicate_keys",dup,dup==0))
    drift=sorted(EXPECTED-set(df.columns)); res.append(("schema_drift_missing",",".join(drift) or "none",not drift))
    ratio=len(df)/baseline_rows if baseline_rows else 1; res.append(("row_count_vs_baseline",round(ratio,2),0.8<=ratio<=1.2))
    return pd.DataFrame(res,columns=["check","value","passed"])
def main():
    days=generate(); baseline=sum(len(d) for d in days[:7])/7; now=datetime(2026,12,26,12,0)
    reports=[]
    for i,df in enumerate(days):
        r=check(df,baseline,now if i==13 else pd.to_datetime(df.created_at).max()+timedelta(hours=6)); r["day"]=i; reports.append(r)
    rep=pd.concat(reports); out=os.path.join(ROOT,"output"); os.makedirs(out,exist_ok=True)
    rep.to_csv(os.path.join(out,"check_results.csv"),index=False)
    con=sqlite3.connect(os.path.join(out,"observability.db")); rep.to_sql("checks",con,if_exists="replace",index=False); con.close()
    failed=rep[~rep.passed]
    html=f"""<html><head><title>Data Observability</title></head><body style="font-family:sans-serif">
    <h1>Data Observability &amp; Pipeline Reliability</h1><p>14 synthetic daily batches · {len(rep)} checks · {int(rep.passed.sum())} passed · {len(failed)} failed (injected incidents: day-12 volume drop, day-13 nulls + duplicates)</p>
    <h2>Failed checks</h2>{failed.to_html(index=False)}</body></html>"""
    open(os.path.join(out,"dashboard.html"),"w").write(html)
    print(f"checks={len(rep)} passed={int(rep.passed.sum())} failed={len(failed)}")
    print(failed.to_string(index=False))
if __name__=="__main__": main()
