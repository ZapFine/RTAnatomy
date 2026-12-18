import sys, pandas as pd
from idc_index import IDCClient
c=IDCClient(); d=c.index; d=d[d.Modality=='CT']
want=[('C3L-06707','963748'),('C3N-03232','330855'),('C3L-06706','666074'),('C3N-02324','658532'),('C3N-02040','852363'),('C3L-04495','644153')]
want=[w for w in want if not sys.argv[1:] or w[0] in sys.argv[1:]]
for p,k in want:
    r=d[(d.PatientID==p)&d.SeriesInstanceUID.str.endswith(k)].iloc[0]
    print(p,r.SeriesDescription,r.SeriesInstanceUID,r.series_size_MB,flush=True)
    c.download_from_selection(seriesInstanceUID=[r.SeriesInstanceUID],downloadDir='/root/w/dcm',dirTemplate='%PatientID/%SeriesInstanceUID',quiet=True)
