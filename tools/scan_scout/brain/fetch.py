import pandas as pd
from idc_index import IDCClient
c=IDCClient()
d=pd.read_csv('cand.csv')
m=d[((d.PatientID=='C3L-00629')&(d.StudyDate=='2000-04-23'))|(d.PatientID=='C3L-01330')]
m=m[~m.SeriesDescription.str.contains('DWI|ADC|Diffusio|Survey|T2\\*|GRE|DW ',regex=True)]
print(m[['PatientID','SeriesDescription','mb']].to_string())
c.download_from_selection(seriesInstanceUID=list(m.SeriesInstanceUID),downloadDir='/root/w/dcm',dirTemplate='%PatientID/%SeriesInstanceUID',quiet=True)
print(c.sql_query("select distinct PatientID, PatientAge, PatientSex from index where PatientID in ('C3L-00629','C3L-01330')"))
