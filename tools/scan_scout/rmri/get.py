from idc_index import IDCClient
c=IDCClient(); d=c.index
a=d[(d.collection_id=='cmb_crc')&(d.Modality=='MR')]
w={'MSB-07414':['T2 COR SFOV (rectum)','T2 SAG SFOV (rectum)','T2 COR SPC ISO','T2 AXIAL SFOV (rectum)','T1 AXIAL PELVIS','T2 AXIAL HASTE PELVIS','ep2d_diff_b50_400_800_tra_TRACEW','ep2d_diff_b50_400_800_tra_ADC','T1 AX FS VIBE POST'],
'MSB-09498':['Sag T2','Cor T2','AX T2'],'MSB-01262':['SAG T2 BLADE','AX T2 BLADE','COR T2 BLADE'],'MSB-07059':['AX T2 BLADE','COR T2 BLADE']}
u=[]
for p,s in w.items():
    x=a[(a.PatientID==p)&a.SeriesDescription.isin(s)].drop_duplicates('SeriesDescription'); u+=list(x.SeriesInstanceUID)
    print(x[['PatientID','SeriesDescription','StudyInstanceUID','SeriesInstanceUID','license_short_name']].to_string())
c.download_from_selection(seriesInstanceUID=u,downloadDir='/root/rc/dcm',dirTemplate='%PatientID/%SeriesInstanceUID',quiet=True)
