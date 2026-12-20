from idc_index import IDCClient
import pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',40)
c=IDCClient()
q="""select PatientID, StudyInstanceUID, StudyDate, SeriesInstanceUID, SeriesDescription, instanceCount n, round(series_size_MB) mb, Manufacturer
from index where PatientID in ('C3L-00629','C3L-01330') and Modality='MR' order by StudyDate, SeriesDescription"""
d=c.sql_query(q); d.to_csv('cand.csv',index=False)
print(d.drop(columns=['StudyInstanceUID','SeriesInstanceUID']).to_string())
print(c.sql_query("select column_name from (describe index)").column_name.tolist())
