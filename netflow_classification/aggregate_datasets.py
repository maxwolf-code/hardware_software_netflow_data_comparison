import numpy as np
import pandas as pd
from os import listdir    

prefix_path_1 = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision/comparision_samples/'
prefix_path_2 = '../../Datasets/HW-VM-Comparision/software_sim_comparision/comparision_samples/'

TARGET_IP = ['192.168.20.102', '192.168.20.101', '192.168.20.102', '192.168.20.102', '192.168.30.11', '192.168.20.102', '192.168.20.102']

NROWS=None
print(prefix_path_1)
file1_list = listdir(prefix_path_1)
file1_list1 = file1_list[:len(file1_list)//2]
file1_list2 = file1_list[len(file1_list)//2 : ]

df_1 = []
for path in file1_list1:
    print(path)
    path_tmp = prefix_path_1+path
    df_tmp = pd.read_csv(path_tmp, on_bad_lines='skip', index_col=0, header=0, nrows=NROWS, skipfooter=1, parse_dates=["FLOW_START"],engine='python') #skips bad lines with wrong number of cols
    df_tmp['sample'] = path.split('_')[-1].split('.')[0]
    df_1.append(df_tmp)
    #break
print(len(df_1))
df_1 = pd.concat(df_1)
print(df_1.shape)
print(df_1['Major_Label'].value_counts())
#print(df_1.columns)
#print(df_1["Date last seen"])

df_1.to_csv('../../Datasets/HW-VM-Comparision/hw_1.csv')
print(df_1.columns)
print(df_1[['IN_BYTES', 'IN_PKTS', 'OUT_BYTES', 'OUT_PKTS', 'FLOWS', 'BYTES_PER_SEC', 'PKTS_PER_SEC',
       'BYTES_PER_PKT','sample']].groupby('sample').mean())

df_tmp = df_1[df_1['IPV4_SRC_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_SRC_ADDR'].value_counts())
df_tmp = df_1[df_1['IPV4_DST_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_DST_ADDR'].value_counts())

df_1 = []
for path in file1_list2:
    print(path)
    path_tmp = prefix_path_1+path
    df_tmp = pd.read_csv(path_tmp, on_bad_lines='skip', index_col=0, header=0, nrows=NROWS, skipfooter=1, parse_dates=["FLOW_START"],engine='python') #skips bad lines with wrong number of cols
    df_tmp['sample'] = path.split('_')[-1].split('.')[0]
    df_1.append(df_tmp)
    #break
print(len(df_1))
df_1 = pd.concat(df_1)
print(df_1.shape)
print(df_1['Major_Label'].value_counts())

df_1.to_csv('../../Datasets/HW-VM-Comparision/hw_2.csv')
print(df_1[['IN_BYTES', 'IN_PKTS', 'OUT_BYTES', 'OUT_PKTS', 'FLOWS', 'BYTES_PER_SEC', 'PKTS_PER_SEC',
       'BYTES_PER_PKT','sample']].groupby('sample').mean())
df_tmp = df_1[df_1['IPV4_SRC_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_SRC_ADDR'].value_counts())
df_tmp = df_1[df_1['IPV4_DST_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_DST_ADDR'].value_counts())
#quit()

print(prefix_path_2)
file1_list = listdir(prefix_path_2)
file1_list1 = file1_list[:15]
file1_list2 = file1_list[15 : ]

df_2 = []
for path in file1_list1:
    if 'Run09' in path: #exclude Run09
        continue
    print(path)
    path_tmp = prefix_path_2+path
    df_tmp = pd.read_csv(path_tmp, on_bad_lines='skip', index_col=0, header=0, nrows=NROWS, skipfooter=1, parse_dates=["FLOW_START"], engine='python') #skips bad lines with wrong number of cols
    df_tmp['sample'] = path.split('_')[-1].split('.')[0]
    df_2.append(df_tmp)
    #break
print(len(df_2))
df_2 = pd.concat(df_2)
print(df_2.shape)
print(df_2['Major_Label'].value_counts())
#print(df_1.columns)

df_2.to_csv('../../Datasets/HW-VM-Comparision/sw_1.csv')
print(df_2[['IN_BYTES', 'IN_PKTS', 'OUT_BYTES', 'OUT_PKTS', 'FLOWS', 'BYTES_PER_SEC', 'PKTS_PER_SEC',
       'BYTES_PER_PKT','sample']].groupby('sample').mean())
df_tmp = df_2[df_2['IPV4_SRC_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_SRC_ADDR'].value_counts())
df_tmp = df_2[df_2['IPV4_DST_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_DST_ADDR'].value_counts())

df_2 = []
for path in file1_list2:
    if 'Run09' in path: #exclude Run09
        continue
    print(path)
    path_tmp = prefix_path_2+path
    df_tmp = pd.read_csv(path_tmp, on_bad_lines='skip', index_col=0, header=0, nrows=NROWS, skipfooter=1, parse_dates=["FLOW_START"], engine='python') #skips bad lines with wrong number of cols
    df_tmp['sample'] = path.split('_')[-1].split('.')[0]
    df_2.append(df_tmp)
    #break
print(len(df_2))
df_2 = pd.concat(df_2)
print(df_2.shape)
print(df_2['Major_Label'].value_counts())
#print(df_2["Date last seen"])


df_2.to_csv('../../Datasets/HW-VM-Comparision/sw_2.csv')
print(df_2[['IN_BYTES', 'IN_PKTS', 'OUT_BYTES', 'OUT_PKTS', 'FLOWS', 'BYTES_PER_SEC', 'PKTS_PER_SEC',
       'BYTES_PER_PKT','sample']].groupby('sample').mean())
df_tmp = df_2[df_2['IPV4_SRC_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_SRC_ADDR'].value_counts())
df_tmp = df_2[df_2['IPV4_DST_ADDR'].isin(TARGET_IP)]
print(df_tmp['IPV4_DST_ADDR'].value_counts())