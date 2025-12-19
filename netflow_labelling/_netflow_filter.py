import pandas as pd
import numpy as np
from datetime import datetime
from os import makedirs

COLUMNS =[ 'Date first seen', 
        'Src IP Addr', 'Src Pt', 'Dst IP Addr', 'Dst Pt',
       'Proto', 'Flags', 'In Byte', 'Out Byte', 'In Pkt', 'Out Pkt', 'Duration',
       'Flows', 'BytesPerSec', 'PktsPerSec', 'BytesPerPkt']
COLUMNS_INT = [ 
       'In Byte', 'Out Byte', 'In Pkt', 'Out Pkt',
       'Flows', 'BytesPerSec', 'PktsPerSec', 'BytesPerPkt']

NROWS = None
FOOTER_ROWS = 4


def _filter_netflows(prefix_path, data_paths):
    postfix = '.csv'
    #data_paths = [
    #                    #'nfdump_bi_netflows_hw',
    #                    'nfdump_bi_netflows_sw',
    #]

    store_path = prefix_path + 'iterations_netflow/'
    makedirs(store_path, exist_ok=True)
    path_1 = prefix_path+data_paths[0]+postfix

    df = pd.read_csv(path_1, on_bad_lines='skip', header=None, nrows=NROWS, skipfooter=FOOTER_ROWS, skiprows=1, names=COLUMNS, index_col=False)#, index_col='Date first seen') #skips bad lines with wrong number of cols
    #print(df_1.head())
    print("COLS",df.columns)
    print(df)
    #df_1['Date first seen'] = pd.to_datetime(df_1['Date first seen']) + pd.to_timedelta(2, unit='H') #NetFlows are UTC, Logs are UTC+2
    df.set_index('Date first seen', inplace=True)
    print(df)



    #### CONVERT TIMESTAMPS ####
    df.index = pd.to_datetime(df.index)

    ### Filter for given time interval ####
    print("NetFlows before time filter:",len(df))
    print(df)

    #read filter timestamps
    filters = pd.read_csv(prefix_path+'netflow_timestamps.csv', parse_dates=['start', 'end'])
    for row in filters.itertuples():
        print(row)

        df_1 = df[ df.index > row.start ] 
        df_1 = df_1[ df_1.index < row.end ]
        print("NetFlows after time filter:",len(df_1))
        print(df_1)
        #quit()

        ### Filter intra net data ###
        df_1 = df_1[(df_1['Src IP Addr'].str.contains('192.168'))]
        df_1 = df_1[(df_1['Dst IP Addr'].str.contains('192.168'))]

        ### Filter montoring net data ###
        df_1 = df_1[~(df_1['Src IP Addr'].str.contains('192.168.40'))]
        df_1 = df_1[~(df_1['Dst IP Addr'].str.contains('192.168.40'))]

        ### Filter windows clients ###
        df_1 = df_1[(df_1['Src IP Addr'].str.contains('192.168.10.1')) | (df_1['Dst IP Addr'].str.contains('192.168.10.1'))]

        print("### FILTERED DATA ###")
        print(df_1)

        ### strip spaces ###
        df_1['Src IP Addr'] = df_1['Src IP Addr'].str.strip()
        df_1['Dst IP Addr'] = df_1['Dst IP Addr'].str.strip()

        df_1['Proto'] = df_1['Proto'].str.strip()
        df_1['Flags'] = df_1['Flags'].str.strip()


        # Traverse data frame to detect mixed data types
        #for column in df_1.columns:
        #    print(column,':',pd.api.types.infer_dtype(df_1[column]))



        ##### Convert mixed dtypes, aka numerica abbreviations like M. or G. to numbers #####
        def replace_m_with_value(x):
                if type(x)==str and 'M'== x[-1]:
                    x = float(x[:-1]) * 10**6
                if type(x)==str and 'G'== x[-1]:
                    x = float(x[:-1]) * 10**9
                if type(x)==str and 'T'== x[-1]:
                    x = float(x[:-1]) * 10**12
                else: 
                    x = float(x)
                return int(x)
        def remove_numeric_abbreviations(df_col):   
            if df_col.dtypes == object:
                df_col =  df_col.str.strip()
                df_col = df_col.apply(lambda x: replace_m_with_value(x))
                #df_col = df_col.astype(np.int64)
            return df_col

        ### Ports to int ###
        df_1['Src Pt'] = df_1['Src Pt'].astype(int)
        df_1['Dst Pt'] = df_1['Dst Pt'].astype(int)

        for col in COLUMNS_INT:
            df_1[col] = remove_numeric_abbreviations(df_1[col])
            
        # Traverse data frame to detect mixed data types
        for column in df_1.columns:
            print(column,':',pd.api.types.infer_dtype(df_1[column]))


        print(df_1.describe())

        print(df_1['Src IP Addr'].value_counts())
        print(df_1['Dst IP Addr'].value_counts())

        #store filtered data
        df_1 = df_1.sort_index()
        df_1.to_csv(store_path+'bi_netflow_'+row.run+'_'+str(row.iteration)+'.csv')


if __name__ == '__main__':
    
    hw_runs = ['02', '08', '09', '10', '11', '12']
    for run in hw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision/Run'+str(run)+'/'
        _filter_netflows(prefix_path, ['nfdump_bi_netflows_hw'])

    sw_runs = ['01', '02', '03', '04', '06', '07', '09']
    for run in sw_runs:
        prefix_path = '../../Datasets/HW-VM-Comparision/software_sim_comparision/Run'+str(run)+'/'
        _filter_netflows(prefix_path, ['nfdump_bi_netflows_sw'])
