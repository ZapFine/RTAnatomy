from idc_index import IDCClient
import pandas as pd; pd.set_option('display.width',250)
c=IDCClient()
pats=['MSB-07414','MSB-06236','MSB-09498','MSB-01262','MSB-09513','C3N-02595','C3L-01248']
q=f'''select collection_id,PatientID,StudyDate,SeriesDescription,SeriesNumber,instanceCount,series_size_MB,SeriesInstanceUID,ManufacturerModelName from index where Modality='MR' and PatientID in ({','.join("'"+p+"'" for p in pats)}) and (lower(SeriesDescription) like '%t2%')'''
d=c.sql_query(q)
d=d[~d.SeriesDescription.str.contains('HASTE|haste|SSH|loc|trufi|FS|fs|FIESTA|FISP|MRCP',regex=True)|d.SeriesDescription.str.contains('SPC')]
d=d[~((d.PatientID=='MSB-06236')&(d.StudyDate!=pd.Timestamp('1960-01-07')) )] if False else d
d=d.drop_duplicates(['PatientID','SeriesDescription','StudyDate'])
d=d[~(d.SeriesDescription.str.contains('HASTE'))]
print(d.drop(columns='SeriesInstanceUID').to_string()); print(d.series_size_MB.sum())
d.to_csv('cand.csv',index=False)
c.download_from_selection(seriesInstanceUID=list(d.SeriesInstanceUID),downloadDir='/root/w/dcm',dirTemplate='%PatientID/%SeriesInstanceUID',quiet=True)
