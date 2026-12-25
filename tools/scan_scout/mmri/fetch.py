from idc_index import IDCClient
import pandas as pd
c=IDCClient(); m=pd.read_pickle('m.pkl')
a=m[(m.collection_id=='cmb_pca')&m.PatientID.isin(['MSB-04780','MSB-06094','MSB-08309','MSB-06178'])&m.SeriesDescription.fillna('').str.contains('T2')]
b=m[(m.collection_id=='cmb_crc')]
print(b[['PatientID','PatientSex','SeriesDescription','instanceCount','series_size_MB']].drop_duplicates(['PatientID','SeriesDescription']).to_string()[:7000])
a[['PatientID','SeriesDescription','SeriesInstanceUID','StudyInstanceUID']].to_csv('a.csv')
c.download_from_selection(downloadDir='dcm',seriesInstanceUID=list(a.SeriesInstanceUID),dirTemplate='%PatientID/%SeriesInstanceUID')
