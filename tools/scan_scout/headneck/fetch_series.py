import sys, pandas as pd
from idc_index import IDCClient
c=IDCClient()
d=pd.concat([pd.read_csv('/root/w/neck2.csv')])
want=[('AP-RMFZ','Neck'),('EAY131-8784141',''),('EAY131-8895456',''),('EAY131-7978834',''),('EAY131-6622775','2_5mm'),('EAY131-6622775','1_25'),('TCGA-E3-A3E5',''),('C3N-02948','1.5'),('EAY131-5706286','AXL'),('TCGA-DE-A4MC','ST Axial')]
for p,k in want:
    for _,r in d[(d.p==p)&d.d.fillna('').str.contains(k,regex=False)].iterrows():
        print(p,r.d,r.u,flush=True)
        c.download_from_selection(seriesInstanceUID=[r.u],downloadDir='/root/w/dcm',dirTemplate='%PatientID/%SeriesInstanceUID',quiet=True)
