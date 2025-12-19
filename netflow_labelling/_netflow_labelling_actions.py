import pandas as pd
from datetime import datetime
import numpy as np
from os import makedirs, listdir


#TODO get labels from logs, append via start + duration; ips and ports?

### read log files ###

def label_netflows(prefix_path):
    log_file = 'command_labels.csv'

    df_log = pd.read_csv(prefix_path+log_file, parse_dates=['start', 'end'])
    df_log['start'] = pd.to_datetime(df_log['start'])
    df_log['end'] = pd.to_datetime(df_log['end'])
    print(df_log)

    #prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision_converted/hardware_sim_comparision/Run08/'
    nf_files = listdir(prefix_path+'iterations_netflow/')

    store_path = prefix_path+'iterations_netflow_labels/'
    makedirs(store_path, exist_ok=True)

    for nf in nf_files:
        nf_path = prefix_path+'iterations_netflow/'+nf
        df_nf = pd.read_csv(nf_path, header=0, parse_dates=True)#, index_col=0)
        print(df_nf)

        ### create the last seen timestamp for each netflow ###
        df_nf['Date last seen'] = pd.to_datetime(df_nf['Date first seen']) + pd.to_timedelta(df_nf['Duration'], unit='S') 
        print(df_nf)

        df_nf['Date first seen'] = pd.to_datetime(df_nf['Date first seen'])
        df_nf['Date last seen'] = pd.to_datetime(df_nf['Date last seen'])

        #print(df_nf.dtypes)
        #print(df_log.dtypes)

        #df_nf_labels = df_nf.copy()
        df_nf['Label'] = '---'
        df_nf['Major_Label'] = '---'

        actions_ip_dict = {
        'copy': '192.168.20.102',
        'mailing':'192.168.20.102',
        'peertube': '192.168.30.11',
        'mutillidae': '192.168.20.101',
        'encrypt': '192.168.20.102',
        'chatting': '192.168.20.102',
        'programming': None #no network traffic
        }

        for cmd in df_log.itertuples():
            #print(cmd)
            #win10_1 client ip
            filter_ip = (df_nf['Src IP Addr'].str.contains('192.168.10.1')) | (df_nf['Dst IP Addr'].str.contains('192.168.10.1')) 
            
            #timestamp filter
            filter_start = df_nf['Date first seen'] >= (cmd.start)
            filter_end = df_nf['Date last seen'] <= cmd.end
            
            #TODO add specific filters for specific behaviour, aka application server and data server
            for key,item in actions_ip_dict.items():
                if (item!=None) and (key in cmd.label):
                    print(key, cmd)
                    filter_ip1 = (df_nf['Src IP Addr'].str.contains('192.168.10.1')) & (df_nf['Dst IP Addr'].str.contains(item))
                    filter_ip2 = (df_nf['Src IP Addr'].str.contains(item)) & (df_nf['Dst IP Addr'].str.contains('192.168.10.1')) 
                    df_nf.loc[((filter_ip1 | filter_ip2) & filter_start & filter_end), 'Label'] = cmd.label
                    df_nf.loc[((filter_ip1 | filter_ip2) & filter_start & filter_end), 'Major_Label'] = cmd.label.split('_')[0] #apply the category of label
                #else:
                #    df_nf.loc[(filter_ip & filter_start & filter_end), 'Label'] = cmd.label
                #    df_nf.loc[(filter_ip & filter_start & filter_end), 'Major_Label'] = cmd.label.split('_')[0] #apply the category of label

        print(df_nf.Label.value_counts())
        #df_nf.drop(columns=['Date last seen'], inplace=True)
        print(store_path+nf)
        df_nf.to_csv(store_path+nf, index=False)
        #quit()

if __name__ == '__main__':
    hw_runs = ['02', '08', '09', '10', '11', '12']
    for run in hw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision/Run'+str(run)+'/'
        label_netflows(prefix_path)

    sw_runs = ['01', '02', '03', '04', '06', '07', '09']
    for run in sw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/software_sim_comparision/Run'+str(run)+'/'
        label_netflows(prefix_path)