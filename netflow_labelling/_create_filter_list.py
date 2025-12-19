import json
import pandas as pd
from os import listdir
import datetime

def parse_json(file):
    # Open and read the JSON file
    print("READ:", file)
    with open(file, 'r') as f:
        data = json.load(f)

    # Print the data
    print(data)

    #turn to csv
    #start, end, name: run#_iteration#
    data = data[0]
    csv_list = []
    for iter_num in data.keys():
        print(iter_num)
        iter = data[iter_num]
        timestamps = iter['time']
        start, end = timestamps.split('#')
        csv_data = {'iteration':iter_num, 'start':start, 'end':end}
        print(csv_data)
        csv_list.append(csv_data)
    
    print("CSV LIST")
    #print(csv_list)
    df_data = pd.DataFrame(csv_list)
    print(df_data)
    return df_data


def create_list(prefix_path):
    run = prefix_path.split('/')[-2]+'/'
    print(run)
    #read iterations lists per user
    log_list = []
    #read all logs
    for user in range(1,5):
        user = 'SimUser00'+str(user)+'/'
        print(user)
        log_file = user

        file_list = listdir(prefix_path+log_file)
        matching = [s for s in file_list if any(xs in s for xs in ['_iterations.json'])]
        if len(matching) > 1:
            print("MULTIPLE JSONS FOUND!")
            quit()
        else:
            df_log = parse_json(prefix_path+log_file+matching[0])
            df_log['user'] = user[:-1]
            df_log['run'] = run[:-1]
            log_list.append(df_log)

    df_all = pd.concat(log_list)
    df_all = df_all.sort_values('iteration')
    df_all.start = pd.to_datetime(df_all.start, format='%Y-%m-%d %H:%M:%S')
    df_all.end = pd.to_datetime(df_all.end, format='%Y-%m-%d %H:%M:%S')
    print(df_all)

    #per iteration min start, max end to get all releveant netflows for all users
    run_list = []
    for iternum in df_all['iteration'].unique():
        print(iternum)
        df_filter = df_all[df_all['iteration']==iternum]
        #print(df_filter)

        run = df_filter['run'].unique()[0]
        start = df_filter['start'].min()
        end = df_filter['end'].max()
        csv_data = {'run':run,'iteration':iternum, 'start':start, 'end':end}
        #print(csv_data)
        run_list.append(csv_data)

    run_data = pd.DataFrame(run_list)
    print(run_data)
    run_data.to_csv(prefix_path+'netflow_timestamps.csv')

if __name__ == '__main__':
    run = 'Run08/'
    prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision_converted/hardware_sim_comparision/'+run
    create_list(prefix_path)