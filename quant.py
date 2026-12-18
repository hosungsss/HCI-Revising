"""Recompute HCI manuscript results from a locked study-level CSV. No input file is written."""
import argparse,csv,hashlib,json
from itertools import combinations
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
Q='q1_design q2_sample q3_comparator q4_objective q5_clinical_ext q6_reporting'.split()
I='ind_tech ind_subj_wl ind_physio ind_psych ind_perf ind_clin'.split()
ORDER={'Direct':4,'SurgDirect':3,'AdjHCI':2,'ConceptSec':1}
EMP={'RCT','ProspCtrlObs','ExpSim','ObsTechEval'}
def p_adjust(p,mode):
    p=np.asarray(p,dtype=float); n=len(p); i=np.argsort(p); out=np.empty(n)
    k=p[i]*(n-np.arange(n)) if mode=='holm' else p[i]*n/(np.arange(n)+1)
    out[i]=np.clip(np.maximum.accumulate(k) if mode=='holm' else np.minimum.accumulate(k[::-1])[::-1],0,1)
    return out.tolist()
def desc(v):
    v=np.asarray(v); q=np.percentile(v,[25,50,75])
    return dict(n=len(v),mean=v.mean(),sd=v.std(ddof=1),q1=q[0],median=q[1],q3=q[2],min=v.min(),max=v.max(),zero=(v==0).sum(),one=(v==1).sum(),two=(v==2).sum())
def kw(d,g='evidence_group',v='total_6domain'):
    groups=[x[v].to_numpy() for _,x in d.groupby(g)]
    k,n=len(groups),sum(map(len,groups))
    if k<2 or n<=k:return dict(n=n,df=k-1,H=None,p=None,eta2=None)
    if np.ptp(np.concatenate(groups))==0:return dict(n=n,df=k-1,H=0.,p=1.,eta2=0.)
    h,p=stats.kruskal(*groups)
    return dict(n=n,df=k-1,H=h,p=p,eta2=max(0,(h-k+1)/(n-k)))
def spear(a,b):
    assert len(a)==len(b)
    if np.ptp(a)==0 or np.ptp(b)==0:return dict(rho=None,p=None,n=len(a))
    r,p=stats.spearmanr(a,b);return dict(rho=r,p=p,n=len(a))
def wil(a,b):
    if not np.any(np.subtract(a,b)):return dict(W=0.,p=1.,n=len(a))
    w,p=stats.wilcoxon(a,b);return dict(W=w,p=p,n=len(a))
def chunks(phi_obs,xc,yc,rng,n_perm):
    n=len(xc); exc=0
    for j in range(0,n_perm,10000):
        idx=np.argsort(rng.random((min(10000,n_perm-j),n)),axis=1)
        exc+=np.sum(np.abs((yc[idx]@xc)/n)>=abs(phi_obs)-1e-12)
    return (int(exc)+1)/(n_perm+1)
def pairs(d,perms,seed):
    rng=np.random.default_rng(seed); X=d[I].to_numpy(dtype=int); n=len(X); out=[]
    for i,j in combinations(range(len(I)),2):
        x,y=X[:,i],X[:,j]; a=int(x@y); b=int(x.sum())-a; c=int(y.sum())-a; dd=n-a-b-c
        _,p=stats.fisher_exact([[a,b],[c,dd]])
        phi=0.; perm=1.
        if x.std()>0 and y.std()>0:
            xc=(x-x.mean())/x.std(); yc=(y-y.mean())/y.std(); phi=float((xc@yc)/n)
            perm=chunks(phi,xc,yc,rng,perms) if perms else None
        out.append(dict(a=I[i],b=I[j],both=a,only_a=b,only_b=c,neither=dd,jaccard=a/(a+b+c) if a+b+c else 0.,phi=phi,fisher_p=p,permutation_p=perm))
    fq=p_adjust([r['fisher_p'] for r in out],'bh')
    # Project's published workbook applies BH to five-decimal p-values.
    fq_project=p_adjust([round(r['fisher_p'],5) for r in out],'bh')
    pq_project=p_adjust([round(r['permutation_p'],5) for r in out],'bh') if perms else [None]*len(out)
    for r,z,zp,pp in zip(out,fq,fq_project,pq_project):r.update(fisher_q_exact=z,fisher_q=float(np.round(zp,5)),permutation_q=float(np.round(pp,5)) if pp is not None else None)
    return out
def grouped(d,k):
    return {i:dict(desc(x.total_6domain),pct=len(x)/len(d)*100,without_design=desc(x.total_5domain_no_design)) for i,x in d.groupby(k)}
def clean(x):
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not np.isfinite(x):return None
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,list):return list(map(clean,x))
    return x
def run(path,perms=100000,seed=20261203,old=None):
    d=pd.read_csv(path,keep_default_na=False)
    assert len(d) and d.paper_id.is_unique and not (d.paper_id=='').any()
    for c,m in [(q,2) for q in Q]+[(i,1) for i in I]:
        d[c]=pd.to_numeric(d[c],errors='raise')
        assert d[c].isin(range(m+1)).all(),c
    d['year']=pd.to_numeric(d.year,errors='raise')
    for cols,v in [(Q,'total_6domain'),(Q[1:],'total_5domain_no_design')]:
        s=d[cols].sum(axis=1); assert (s==pd.to_numeric(d[v])).all(),f'stale totals: {v}';d[v]=s
    n=len(d);d['sample_adj']=np.where(d.q2_nr_flag=='NA_NonHuman',(d.total_6domain-d.q2_sample)/10,d.total_6domain/12)
    d['without_reporting']=d.total_6domain-d.q6_reporting
    direct=d.directness.map(ORDER)
    d['diversity']=d[I].sum(axis=1)
    assert direct.notna().all(),d.loc[direct.isna(),'directness'].unique()
    g=d.total_6domain
    q=d[Q].to_numpy(dtype=float)
    chi,p=stats.friedmanchisquare(*q.T)
    sens={'primary':kw(d),'S1':kw(d,v='total_5domain_no_design'),'S2':kw(d[d.study_design!='ReviewPersp']),'S2p':kw(d[d.study_design.isin(EMP)]),'S3':kw(d[d.study_design=='ExpSim']),'S4':kw(d,v='sample_adj'),'S6':kw(d,v='without_reporting')}
    mw=[]
    for (i,a),(j,b) in combinations(d.groupby('evidence_group'),2):
        u,p_raw=stats.mannwhitneyu(a.total_6domain,b.total_6domain,alternative='two-sided')
        mw.append(dict(a=i,b=j,n1=len(a),n2=len(b),U=u,p_raw=p_raw,abs_r_rb=abs(1-2*u/(len(a)*len(b)))))
    for r,p in zip(mw,p_adjust([round(r['p_raw'],4) for r in mw],'holm')):r['p_Holm']=round(p,4)
    ds=[dict(a=i,b=j,**spear(d[i],d[j])) for i,j in combinations(Q,2)]
    alpha=(len(Q)/(len(Q)-1))*(1-q.var(axis=0,ddof=1).sum()/q.sum(axis=1).var(ddof=1))
    eig=np.linalg.eigvalsh(np.nan_to_num(np.corrcoef(q,rowvar=False))).max()
    citc={x:np.corrcoef(d[x],d.total_6domain-d[x])[0,1] for x in Q}
    db=d[d.db_source.isin(['IEEE','ACM','IEEE Xplore','ACM DL'])]
    out=dict(n=n,input_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),analysis=dict(permutations=perms,seed=seed),sens=sens,
     design_kw=kw(d,'study_design'),design_kw_no_design=kw(d,'study_design','total_5domain_no_design'),direct_kw=kw(d,'directness'),direct_ordinal=spear(direct,g),year=spear(d.year,g),diversity=spear(d.diversity,g),
     year_distribution=dict(desc(d.year),n_since_2022=(d.year>=2022).sum()),mw=mw,domains={k:desc(d[k]) for k in Q+['total_6domain','total_5domain_no_design']},
     friedman=dict(chi2=chi,p=stats.friedmanchisquare(*q.T).pvalue,df=5,kendall_w=chi/(n*5)),wilcoxon_obj_vs_sample=wil(d.q4_objective,d.q2_sample),
     domain_spearman=ds,domain_spearman_avg=np.mean([t['rho'] for t in ds if t['rho'] is not None]),domain_spearman_sig=sum(t['p'] is not None and t['p']<.05 for t in ds),alpha=alpha,eig1=eig,eig1_pct=eig/len(Q)*100,citc=citc,
     groups=grouped(d,'evidence_group'),design=grouped(d,'study_design'),directness=grouped(d,'directness'),source=d.db_source.value_counts().to_dict(),source_group={k:x.evidence_group.value_counts().to_dict() for k,x in d.groupby('db_source')},eng_db_count=len(db),eng_db_indicators=db[I].sum().to_dict(),eng_db_tech_psych_both=(db.ind_tech*db.ind_psych).sum(),
     flag=d.q2_nr_flag.value_counts().to_dict(),flag_score=[dict(flag=k[0],score=k[1],n=v) for k,v in d.groupby(['q2_nr_flag','q2_sample']).size().items()],n_human=(d.q2_nr_flag!='NA_NonHuman').sum(),indicator=d[I].sum().to_dict(),group_indicator={k:x[I].sum().to_dict() for k,x in d.groupby('evidence_group')},pair=pairs(d,perms,seed))
    if old is not None:
        x=pd.read_csv(old,keep_default_na=False)
        join='source_key' if 'source_key' in x and 'source_key' in d else 'paper_id'
        assert x[join].is_unique and d[join].is_unique
        if join=='paper_id':
            # Versioned S45 is nonidentical in the original 45 and current ledger.
            x=x[x.paper_id!='S45']
        m=x[[join,'total_6domain']].merge(d[[join,'total_6domain']],on=join,suffixes=['_old','_current'])
        a=pd.to_numeric(m.total_6domain_old).to_numpy();b=m.total_6domain_current.to_numpy()
        out['historical_pair']=dict(match_key=join,ids=m[join].to_list(),old=desc(a),current=desc(b),n_up=(b>a).sum(),n_down=(b<a).sum(),n_equal=(b==a).sum(),wilcoxon=wil(a,b),spearman=spear(a,b))
    return clean(out)
def write_tables(result,out):
    out.mkdir(parents=True,exist_ok=True)
    (out/'quant.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    for k in ['mw','domain_spearman','flag_score','pair']:
        pd.DataFrame(result[k]).to_csv(out/(k+'.csv'),index=False,encoding='utf-8-sig')
    for k in ['domains','sens','groups','design','directness','group_indicator']:
        pd.DataFrame.from_dict(result[k],orient='index').to_csv(out/(k+'.csv'),encoding='utf-8-sig')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True,type=Path); p.add_argument('--outdir',required=True,type=Path)
    p.add_argument('--old',type=Path);p.add_argument('--n-perm',type=int,default=100000);p.add_argument('--seed',type=int,default=20261203)
    a=p.parse_args(); assert a.n_perm>=0; r=run(a.input,a.n_perm,a.seed,a.old);write_tables(r,a.outdir)
    print('n',r['n'],'primary',r['sens']['primary'],'permutations',a.n_perm,'output',a.outdir)


