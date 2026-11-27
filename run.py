"""Huron ERP Reporting Lab (simulated Oracle-style GL/AP data): legacy-to-ERP migration with validation, AP ageing and GL trial-balance reports."""
import numpy as np, pandas as pd, duckdb, json
rng=np.random.default_rng(11)
def legacy(n=50000):
    v=pd.DataFrame({'vendor_id':range(800),'vendor_name':[f'Vendor {i}' for i in range(800)]})
    inv=pd.DataFrame({'invoice_id':range(n),'vendor_id':rng.integers(0,800,n),
        'amount':rng.lognormal(10,1,n).round(2),'inv_date':pd.Timestamp('2026-01-01')+pd.to_timedelta(rng.integers(0,300,n),'D'),
        'account':rng.choice(['5010-Travel','5020-IT','5030-Facilities','5040-Consulting'],n),'paid':rng.random(n)<.7})
    bad=rng.choice(n,600,replace=False); k=np.arange(600)%4
    inv.loc[bad[k==0],'vendor_id']=9999; inv.loc[bad[k==1],'amount']=-inv.loc[bad[k==1],'amount']
    inv.loc[bad[k==2],'account']=None; dup=inv.loc[bad[k==3]]
    return v,pd.concat([inv,dup],ignore_index=True),600
def migrate(v,inv):
    q="""select i.*, case when v.vendor_id is null then 'orphan_vendor' when amount<=0 then 'bad_amount'
         when account is null then 'missing_account' when row_number() over(partition by invoice_id order by invoice_id)>1 then 'duplicate' else 'ok' end status
         from inv i left join v using(vendor_id)"""
    return duckdb.sql(q).df()
def main():
    v,inv,n_bad=legacy(); m=migrate(v,inv); ok=m[m.status=='ok']; rej=m[m.status!='ok']
    src_total=round(inv.drop_duplicates('invoice_id').query('amount>0').amount.sum(),2)
    asof=pd.Timestamp('2026-10-31'); ap=ok[~ok.paid].copy(); d=(asof-ap.inv_date).dt.days
    ap['bucket']=pd.cut(d,[-1,30,60,90,10**4],labels=['0-30','31-60','61-90','90+'])
    ageing=(ap.groupby('bucket',observed=True).amount.sum()/1e7).round(2).to_dict()
    tb=(ok.groupby('account').amount.sum()/1e7).round(2).to_dict()
    out={'legacy_rows':len(inv),'migrated':len(ok),'rejected':len(rej),'injected_errors':n_bad,'rejects_by_type':rej.status.value_counts().to_dict(),
         'ap_ageing_cr':{str(k):v for k,v in ageing.items()},'gl_by_account_cr':tb,'open_ap_cr':round(ap.amount.sum()/1e7,2)}
    print(json.dumps(out,indent=1)); return out
if __name__=='__main__': main()
