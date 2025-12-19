import pandas as pd
from os import makedirs, listdir

##### Convert into nProbe Format #####


def convert_netflows(prefix_path):
    load_path = prefix_path + 'iterations_netflow_labels/'
    store_path = prefix_path + 'iterations_netflow_labels_nProbe/'
    makedirs(store_path, exist_ok=True)

    for nf in listdir(load_path):
        file_path = load_path+nf

        df = pd.read_csv(file_path, header=0, parse_dates=True)#, index_col=0)
        print(df)
        df['Duration'] = (df['Duration']*1000).astype(int) #convert seconds to milliseconds
        print(df['Duration'])

        ### Convert Protocol and Flags to numeric ###
        print(df['Proto'].value_counts())
        print(df['Flags'].value_counts())

        def proto_to_num(df_col):
            proto_dict = {
            'UDP' : 17,
            'TCP' : 6,
            'ICMP' : 1,
            'ICMP' : 2
            }
            for key, value in proto_dict.items():
                df_col = df_col.str.replace(key,str(value))
            return df_col.astype(int)

        df['Proto'] = proto_to_num(df['Proto'])

        def convert_flags(df_col):
            # . -> 0
            # letter = 1
            df_col = df_col.str.replace('[A-Z]','1', regex=True)
            df_col = df_col.str.replace('.','0', regex=False)
            df_col = df_col.apply(lambda x: int(x,2))
            return df_col

        df['Flags'] = convert_flags(df['Flags'])

        print(df['Proto'].value_counts())
        print(df['Flags'].value_counts())


        ### replace headers with nProbe names ####
        COLUMNS_DICT = {
            'Date first seen':'FLOW_START',
            'Src IP Addr':'IPV4_SRC_ADDR', 
            'Src Pt':'L4_SRC_PORT', 
            'Dst IP Addr':'IPV4_DST_ADDR', 
            'Dst Pt':'L4_DST_PORT',
            'Proto':'PROTOCOL', 
            #'L7_PROTO',
            'In Byte':'IN_BYTES', 
            'Out Byte':'OUT_BYTES', 
            'In Pkt':'IN_PKTS', 
            'Out Pkt':'OUT_PKTS',
            'Flags':'TCP_FLAGS', 
            'Duration':'FLOW_DURATION_MILLISECONDS', #CHECK if nfdump uses seconds+ms
            'Flows':'FLOWS',
            'BytesPerSec':'BYTES_PER_SEC', 
            'PktsPerSec':'PKTS_PER_SEC', 
            'BytesPerPkt': 'BYTES_PER_PKT',
            #'Label',
        }

        df = df.rename(columns=COLUMNS_DICT)
        print(df)
        csv_path = store_path+nf
        df.to_csv(csv_path, header=True, index=False)


if __name__ == '__main__':
    hw_runs = ['02', '08', '09', '10', '11', '12']
    for run in hw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision/Run'+str(run)+'/'
        convert_netflows(prefix_path)


    sw_runs = ['01', '02', '03', '04', '06', '07', '09']
    for run in sw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/software_sim_comparision/Run'+str(run)+'/'
        convert_netflows(prefix_path)