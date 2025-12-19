import netflow_labelling._log_preprocessing as _log_preprocessing
import netflow_labelling._aggregate_logs as _aggregate_logs
import netflow_labelling._create_filter_list as _create_filter_list
import netflow_labelling._netflow_filter as _netflow_filter
import netflow_labelling._netflow_labelling_actions as _netflow_labelling_actions
import netflow_labelling._netflow_nfdump_to_nProbe as _netflow_nfdump_to_nProbe
from os import listdir

#prefix_path ='../../Datasets/HW-VM-Comparision/hardware_sim_comparision/'
prefix_path ='../../Datasets/HW-VM-Comparision/software_sim_comparision/'


for run in listdir(prefix_path):
    if 'Run' in run:
        prefix_path_run = prefix_path+run+'/'
        print(prefix_path_run)
        _log_preprocessing.process_logs(prefix_path_run)
        _aggregate_logs.aggregate_logs(prefix_path_run)
        _create_filter_list.create_list(prefix_path_run)
        _netflow_filter._filter_netflows(prefix_path_run)
        _netflow_labelling_actions._label_netflows(prefix_path_run)
        _netflow_nfdump_to_nProbe.convert_netflows(prefix_path_run)
