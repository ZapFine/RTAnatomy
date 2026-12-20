from idc_index import IDCClient
import pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',60)
c=IDCClient()
q="""select collection_id, PatientID, StudyInstanceUID, any_value(StudyDescription) sd, count(*) ns,
 string_agg(SeriesDescription, ' | ') sers, sum(series_size_MB) mb
from index where Modality='MR' and license_short_name like 'CC BY 4%' and collection_id not in ('upenn_gbm','icdc_glioma','remind')
 and (lower(StudyDescription) like '%brain%' or lower(StudyDescription) like '%head%' or lower(BodyPartExamined) in ('brain','head') or lower(SeriesDescription) like '%flair%')
group by 1,2,3 order by 1,2"""
d=c.sql_query(q); d.to_csv('brain_studies.csv',index=False)
for _,r in d.iterrows(): print(r.collection_id,r.PatientID,r.StudyInstanceUID[-8:],r.sd,r.ns,round(r.mb),'::',r.sers[:400])
