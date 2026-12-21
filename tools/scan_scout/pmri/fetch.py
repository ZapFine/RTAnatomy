import pandas as pd,sys
from idc_index import IDCClient
c=IDCClient()
d=pd.read_csv('pmub_t2.csv')
d['age']=d.PatientAge.str[:3].astype(float)
a=d[d.SeriesDescription.str.contains('tra_p2')].sort_values('age').head(4)
b=d[(~d.SeriesDescription.str.contains('p2'))&(d.age<=58)].sample(5,random_state=1)
m=pd.concat([a,b]); print(m[['PatientID','age','SeriesDescription','ManufacturerModelName','series_size_MB']].to_string())
m.to_csv('cand.csv',index=False)
c.download_from_selection(seriesInstanceUID=list(m.SeriesInstanceUID),downloadDir='/root/w/dcm',dirTemplate='%PatientID',quiet=True)
