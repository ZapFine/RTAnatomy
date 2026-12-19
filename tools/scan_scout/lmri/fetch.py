import sys, pandas as pd
from idc_index import IDCClient
c=IDCClient()
d=pd.read_csv('/root/w/idc_spine_mr.csv')
ends=sys.argv[1:]
m=d[d.StudyInstanceUID.str[-8:].isin(ends)]
m=m[~m.SeriesDescription.fillna('').str.lower().str.contains('loc|scout|survey|scano|dwi')]
print(len(m), m.series_size_MB.sum())
c.download_from_selection(seriesInstanceUID=list(m.SeriesInstanceUID),downloadDir='/root/w/dcm',dirTemplate='%PatientID/%StudyInstanceUID/%SeriesInstanceUID',quiet=True)
