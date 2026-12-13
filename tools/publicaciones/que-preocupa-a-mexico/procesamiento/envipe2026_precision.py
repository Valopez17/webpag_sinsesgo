import pandas as pd, numpy as np
from pathlib import Path
from scipy.stats import norm
import sys
r=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
b=pd.read_csv(r/'envipe2026_base_maestra.csv',dtype={'cve_ent':str})
cols=b.variable.unique().tolist(); d=pd.read_csv(r/'TPer_Vic1.csv',usecols=['ID_PER','CVE_ENT','FAC_ELE','EST_DIS','UPM_DIS']+cols,encoding='latin1')
assert d.ID_PER.is_unique and d[cols].isin([0,1]).all().all() and d.FAC_ELE.gt(0).all()
assert d[['EST_DIS','UPM_DIS','CVE_ENT']].notna().all().all()
d['h']=d.CVE_ENT.astype(str)+'_'+d.EST_DIS.astype(str); d['u']=d.UPM_DIS.astype(str)
for c in cols:d[c]=d[c]*d.FAC_ELE
u=d.groupby(['h','u','CVE_ENT'])[['FAC_ELE']+cols].sum().reset_index(); nh=u.groupby('h').size(); print('n, strata, PSU, singleton',len(d),len(nh),len(u),sum(nh==1)); assert min(nh)>1

def var(z):
 g=pd.Series(z,index=u.index).groupby(u.h); return float((g.var(ddof=1)*g.size()).sum())
def influence(c,k):
 m=np.ones(len(u),bool) if k==0 else u.CVE_ENT.eq(k).to_numpy(); w=u.FAC_ELE.to_numpy(); y=u[c].to_numpy(); total=w[m].sum(); p=y[m].sum()/total; return p, np.where(m,(y-p*w)/total,0)
rows=[]
for _,a in b.iterrows():
 k=int(a.cve_ent); p,z=influence(a.variable,k); pn,zn=influence(a.variable,0); assert abs(p*100-a.porcentaje)<1e-8
 se=var(z)**.5*100; gap_se=var(z-zn)**.5*100; cv=se/(p*100)*100 if p else np.nan
 rows.append(dict(error_estandar_pp=se,ic95_inferior=max(0,p*100-1.96*se),ic95_superior=min(100,p*100+1.96*se),cv_pct=cv,precision='alta' if cv<15 else 'moderada' if cv<30 else 'baja' if np.isfinite(cv) else 'no calculable',brecha_ee_pp=gap_se,brecha_p=2*norm.sf(abs((p-pn)*100/gap_se)) if gap_se else np.nan))
b=pd.concat([b,pd.DataFrame(rows)],axis=1); b.to_csv(r/'envipe2026_base_validada.csv',index=False,encoding='utf-8-sig'); print(b[b.visible].precision.value_counts()); print(b[b.visible].error_estandar_pp.describe()); print(b[(b.cve_ent=='00') & b.visible][['problema','porcentaje','error_estandar_pp','ic95_inferior','ic95_superior']].to_string(index=False))
contr=[]
for k,c1,c2 in [(20,'AP4_2_10','AP4_2_05'),(3,'AP4_2_05','AP4_2_07')]:
 p,z=influence(c1,k); q,w=influence(c2,k); se=var(z-w)**.5*100; diff=(p-q)*100; contr.append((k,c1,c2,diff,se,2*norm.sf(abs(diff/se))))
print('contrasts',contr)
for k,c in [(3,'AP4_2_07'),(17,'AP4_2_05'),(27,'AP4_2_02'),(20,'AP4_2_10')]:
 print(b[(b.cve_ent==f'{k:02}') & (b.variable==c)][['entidad','problema','porcentaje','ic95_inferior','ic95_superior','brecha_p']].to_string(index=False))
