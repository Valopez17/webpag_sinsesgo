import pandas as pd
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
labels={5:'Inseguridad',10:'Salud',4:'Aumento de precios',2:'Desempleo',7:'Escasez de agua',8:'Corrupción',3:'Narcotráfico',1:'Pobreza',11:'Falta de castigo a delincuentes',9:'Educación',13:'Difusión de información falsa o engañosa a través de internet',12:'Violencia o delitos cometidos a través de internet',6:'Desastres naturales',14:'Otro',15:'Ninguno',99:'No especificado'}
cols=[f'AP4_2_{i:02}' for i in labels]
d=pd.read_csv(root/'TPer_Vic1.csv',usecols=['ID_PER','CVE_ENT','NOM_ENT','FAC_ELE','EDAD','EST_DIS','UPM_DIS']+cols,encoding='latin1')
assert d.ID_PER.is_unique and d.CVE_ENT.nunique()==32 and d.EDAD.min()>=18 and d.FAC_ELE.gt(0).all()
assert d[cols].isin([0,1]).all().all()
print('Distribucion numero de respuestas:',d[cols].sum(axis=1).value_counts().sort_index().to_dict())
rows=[]
for k,g in [(0,d)]+list(d.groupby('CVE_ENT')):
 for i,c in zip(labels,cols):
  n=int((g[c]*g.FAC_ELE).sum()); total=int(g.FAC_ELE.sum()); rows.append(dict(anio=2026,cve_ent=f'{k:02}',entidad='Nacional' if k==0 else g.NOM_ENT.iloc[0],codigo=i,variable=c,problema=labels[i],n_muestra=len(g),n_menciones=int(g[c].sum()),poblacion_total=total,poblacion_menciona=n,porcentaje=100*n/total,visible=i not in [14,15,99]))
a=pd.DataFrame(rows); nat=a[a.cve_ent=='00'].set_index('codigo').porcentaje; a['diferencia_nacional_pp']=a.porcentaje-a.codigo.map(nat); a['ranking_entidad']=a[a.visible].groupby('cve_ent').porcentaje.rank(ascending=False,method='min').astype('Int64'); a.to_csv(root/'envipe2026_base_maestra.csv',index=False,encoding='utf-8-sig')
b=a[a.visible].pivot(index='problema',columns='entidad',values='porcentaje').reindex([labels[i] for i in list(labels)[:13]]); b=b[['Nacional']+sorted(set(b.columns)-{'Nacional'})]; b.round(1).to_csv(root/'envipe2026_matriz.csv',encoding='utf-8-sig'); print(b.round(1).to_string()); print('top1',a[(a.visible)&(a.ranking_entidad==1)].groupby('problema').size()); print('extremos',a[(a.visible)&(a.cve_ent!='00')].sort_values('porcentaje').groupby('problema').agg(min=('porcentaje','min'),max=('porcentaje','max')))
