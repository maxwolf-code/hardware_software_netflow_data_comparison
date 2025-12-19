import pandas as pd
from datetime import datetime

def aggregate_logs(prefix_path):
    log_list = []
    #read all logs
    for user in range(1,5):
        user = 'SimUser00'+str(user)
        print(user)
        log_file = user+'/command_labels.csv'

        df_log = pd.read_csv(prefix_path+log_file, parse_dates=['start', 'end'])
        log_list.append(df_log)

    #concat indivudial logs
    all_logs = pd.concat(log_list)
    all_logs.to_csv(prefix_path+'command_labels.csv', index=False)

if __name__ == '__main__':
    hw_runs = ['02', '08', '09', '10', '11', '12']
    for run in hw_runs:
        print(run)
        prefix_path = '../../Datasets/HW-VM-Comparision/hardware_sim_comparision/Run'+str(run)+'/'
        aggregate_logs(prefix_path)

    sw_runs = ['01', '02', '03', '04', '06', '07', '09']
    for run in sw_runs:
        print(run)
        prefix_path = '../../Datasets/HW-VM-Comparision/software_sim_comparision/Run'+str(run)+'/'
        aggregate_logs(prefix_path)



