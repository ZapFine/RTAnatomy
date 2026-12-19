import sys, pandas as pd
from idc_index import IDCClient
c=IDCClient(); d=c.index
for p in sys.argv[1:]:
    a=d[(d.PatientID==p)]
    ct=a[(a.Modality=='CT')].sort_values('instanceCount').iloc[-1]
    uids=[ct.SeriesInstanceUID]+a[(a.Modality=='SEG')&(a.StudyInstanceUID==ct.StudyInstanceUID)].SeriesInstanceUID.tolist()
    print(p,ct.SeriesDescription,ct.PatientAge,uids,flush=True)
    c.download_from_selection(seriesInstanceUID=uids,downloadDir='/root/w/dcm',dirTemplate='%PatientID/%Modality',quiet=True)
    print('done',p,flush=True)
